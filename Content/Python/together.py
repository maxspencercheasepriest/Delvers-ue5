"""Hosting, joining and leaving a match, from the menu's "Play together" or from a .bat file. No Unreal. The line is net.py, the rules are versus.py, the others' bodies are mates.py.
A .bat file says what to do as the game starts: DELVERS_NET=host, or DELVERS_NET=join:100.101.102.103. DELVERS_NEAR=1: all teams start side by side."""
import json
import math
import os
import time

import net
import versus

SLOW = 6.                                                              # seconds the host may take to answer before the menu says what could be wrong
RETRY = 2.                                                             # started by a .bat file, it goes on asking: the other copy may still be loading
TYPED = {**{n: str(i) for i, n in enumerate(("Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine"))}, **{"NumPad" + n: str(i) for i, n in enumerate(("Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine"))},
         "Period": ".", "Decimal": "."}                                # the keys an address is typed with, by Unreal's names
RUB, LONG = "BackSpace", 15
SQUARE, DELVE, KILLED, _, WAITING = range(5)                                       # where somebody is, as menu_layout.TOGETHER has it
WHY = (("version", "version"), ("full", "full"), ("stopped", "stopped"))   # what the reasons net.py gives are called in menu_layout.NOTES


class Together:
    def __init__(self, keep, version, say=lambda text: None, clock=time.monotonic):
        """keep: the file the last address is kept in. say(text): writes down what went wrong, for Claude to read."""
        self.keep, self.version, self.say, self.clock = keep, version, say, clock
        self.match, self.note, self.typed, self.own, self.asked, self.held, self.again = None, "typing", "", None, 0., None, None
        try:
            with open(keep) as f:
                old = json.load(f)["address"]
            self.typed = old if net.address(old) else ""
        except Exception:
            pass                                                       # never joined anybody yet

    mode = property(lambda self: "off" if not self.match else "host" if self.match.hosting else "joined" if self.match.ready else "asking")
    on = property(lambda self: bool(self.match) and self.match.ready)

    def begin(self, environ):
        """What a .bat file asked for."""
        what, _, to = environ.get("DELVERS_NET", "").partition(":")
        if what == "host":
            self.host(environ.get("DELVERS_NEAR") == "1")
        elif what == "join" and net.address(to):
            self.typed, self.again = to, 0.
            self.join()

    def host(self, near=False):
        self.leave()
        try:
            self.match = versus.Match(net.Host(self.version, clock=self.clock), near=near, group=versus.groups(os.environ))
        except OSError as why:
            self.say("Hosting a match did not work: %r" % why)
            self.note = "taken" if getattr(why, "errno", 0) in (98, 10048, 10013) else "broken"
            return
        except Exception as why:
            self.say("Hosting a match did not work: %r" % why)
            self.note = "broken"
            return
        self.own = net.mine()
        self.note = "none" if not self.own else "tail" if net.tailscale(self.own) else "home"

    def join(self):
        to = net.address(self.typed)
        if not to:
            self.note = "wrong"
            return
        again = self.again
        self.leave()
        self.again = again
        try:
            self.match = versus.Match(net.Join(to, self.version, {}, clock=self.clock))
        except Exception as why:
            self.say("Joining a match did not work: %r" % why)
            self.note = "broken"
            return
        self.note, self.asked = "asking", self.clock()
        try:
            os.makedirs(os.path.dirname(self.keep), exist_ok=True)
            with open(self.keep, "w") as f:
                json.dump({"address": self.typed}, f)
        except OSError:
            pass

    def leave(self):
        if self.match:
            self.match.leave()
        self.match, self.note, self.again = None, "typing", None

    def press(self, act):
        """One of the menu's buttons."""
        if act in ("host", "join", "leave"):
            getattr(self, act)()
        elif self.on and act in ("near", "far"):
            self.match.together(act == "near")
        elif self.on and act in ("groups", "any"):
            self.match.grouped(act == "groups")
        elif self.on and act in ("wait", "unwait"):
            self.match.line_up(act == "wait")
        elif self.on and act[:4] == "team":
            self.match.choose(int(act[4:]))

    def type(self, down):
        """Keys, while the address can be typed. down(name): is it down?"""
        now = {k for k in (*TYPED, RUB) if down(k)}
        new = now - self.held if self.held is not None else set()      # (one that was down when the screen opened is not typed)
        self.held = now
        if self.mode != "off":
            return
        for k in sorted(new):
            self.typed = self.typed[:-1] if k == RUB else (self.typed + TYPED[k])[:LONG]
            self.note = "typing"

    def shown(self):
        """For menu_layout.together."""
        m, q = self.match, self.mode
        where = {}
        if self.on:
            for n in m.roster:
                s = m.end.mine if n == m.me else m.end.states.get(n)
                where[n] = SQUARE if not s or not s.flags & net.DOWN else KILLED if s.flags & net.DEAD else DELVE
                if n in m.queue and where[n] == SQUARE and m.need > 1:
                    where[n] = WAITING
        return {"mode": q + (":near" * m.near + ":any" * (m.need < 2) if q == "host" else ""), "address": (self.own or "") if q == "host" else self.typed, "note": "in" if q == "joined" else self.note,
                "who": {n: t for n, (t, _) in m.roster.items()} if self.on else {}, "me": m.me if self.on else None, "where": where,
                "queue": (len(m.queue), m.need, math.ceil(m.left), m.waiting) if self.on and m.queue and m.need > 1 else None}

    def tick(self, dt):
        """Every frame, whatever else is going on. Gives back versus.Match's words."""
        if not self.match:
            if self.again is not None and self.clock() > self.again and net.address(self.typed):
                self.join()
            return []
        out = self.match.tick(dt)
        if self.mode == "asking" and self.note == "asking" and self.clock() - self.asked > SLOW:
            self.note = "slow"
        for w in out:
            if w["is"] == "over":
                again = self.again
                self.leave()
                self.note = next((n for word, n in WHY if word in w["why"]), "lost")
                self.again = self.clock() + RETRY if again is not None and self.note not in ("version", "full") else None
        return out
