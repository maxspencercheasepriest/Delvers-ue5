"""The rest of the Delve that several of you share: lamps, weapons that lie about, broken glass, blasts, bear traps, the grate, and the lifts and the train.
Each such thing has a name and one value, which the host keeps (versus.Delve.things) so that whoever comes later finds it as it is. Nobody has to wait for the host: your own game does it at once and says so.
No Unreal. loop.py, dark.py, finds.py, panes.py and kitbag.py say what you did; Things does here what the others did.

  lamp7            0 out, 1 lit, 2 broken, 3 mended and lit (refill.py)
  findMusket0      None: gone. Or [what, where, yaw, [loaded, spare, turned] or None] for one that somebody has put down
  glass0.3         [where, which way the glass faces, which way it was hit, how wide a hole]
  bang0.1          [where, a place just clear of it, "Dynamite" or "Parasite"]
  trap0.2          None: gone. Or [where, yaw, has it shut, whose it is]
  waylift          [state, seconds left of it]
  grate            is it open?
None for a window or a blast: there is new glass in it."""
import collections
import math
import random
import re

import belt as B
import finds
import guns as G
import trip as T

NAME = re.compile(r"(lamp|find|glass|bang|trap|way|grate)[A-Za-z0-9.]{0,18}")
PANES, BANGS = 120, 20                                                 # how many holes and blasts of each of yours are remembered
STATES = ("idle", "coming", "open", "leaving")


def number(v):
    if type(v) not in (int, float) or not math.isfinite(v):
        raise ValueError(v)
    return float(v)


def place(v):
    x, y, z = v
    return [number(x), number(y), number(z)]


def checked(k, v):
    """The value, if it makes sense. It may come from anybody."""
    m = NAME.fullmatch(k)
    if not m:
        raise ValueError(k)
    kind = m.group(1)
    if kind == "lamp":
        if int(k[4:]) < 0 or type(v) is not int or v not in (0, 1, 2, 3):
            raise ValueError(v)
    elif kind == "find" and v is not None:
        what, at, yaw, rounds = v
        if what not in G.GUNS and what not in finds.KEPT:
            raise ValueError(what)
        if (rounds is None) == (what in G.GUNS) or rounds and (len(rounds) != 3 or any(type(n) is not int or not 0 <= n < 1000 for n in rounds)):
            raise ValueError(rounds)
        return [what, place(at), number(yaw), rounds]
    elif kind == "glass" and v is not None:
        at, face, way, wide = v
        return [place(at), place(face), place(way), max(1., min(300., number(wide)))]
    elif kind == "bang" and v is not None:
        at, up, what = v
        if what not in B.BANGS:
            raise ValueError(what)
        return [place(at), place(up), what]
    elif kind == "trap" and v is not None:
        at, yaw, shut, whose = v
        if type(whose) is not int:
            raise ValueError(whose)
        return [place(at), number(yaw), shut is True, whose]
    elif kind == "way":
        state, left = v
        if state not in STATES:
            raise ValueError(state)
        return [state, number(left)]
    elif kind == "grate" and type(v) is not bool:
        raise ValueError(v)
    return v


def later(k, v, seconds):
    """What to tell somebody new about it, that long after it was said."""
    return [v[0], round(v[1] - seconds, 2)] if k[:3] == "way" else v


def set_going(w, state, left):
    """Puts a way out where its timetable has got to. left may have run out some time ago."""
    for _ in range(4):
        if left > 0. or state == "idle":
            break
        state, left = {"coming": ("open", left + w.WAITS), "open": ("leaving", left + w.LEAVES) if hasattr(w, "LEAVES") else ("idle", 0.), "leaving": ("idle", 0.)}[state]
    w.state, w.left = state, max(0., left)


class Things:
    def __init__(self, loop, match):
        self.loop, self.match, self.n, self.many, self.ready = loop, match, match.delve.n, collections.Counter(), False
        self.places, self.holes = {}, {}                               # places: {name: (what, where, yaw)} of the weapons there were at the start; holes: {name: (where, how far round)} of what has been broken
        self.base = random.randrange(10 ** 6)                          # (as share.py's: another number each time you come down)
        self.todo = collections.deque()                                # what there is to do about what the others did: (name, value, who, has it only just happened)

    on = property(lambda self: self.ready and not self.match.ended and self.match.delve.n == self.n)

    def begin(self):
        """Everything is where it was when the Delve was made. Now for whatever has happened since."""
        for i, f in enumerate(self.loop.finds.all):
            f.key = "find%s%d" % (f.what, i)
            self.places[f.key] = f.what, tuple(f.at), f.yaw
        self.match.marks.clear()
        now = self.match.now
        self.todo.extend((k, later(k, v, now - when), by, False) for k, (v, when, by) in self.match.delve.things.items())
        self.ready = True

    def name(self, kind, most=None):
        """For something new of yours."""
        k = self.many[kind]
        self.many[kind] += 1
        return "%s%d.%d" % (kind, self.match.me or 0, self.base + (k % most if most else k))

    def say(self, k, v):
        if self.on:
            self.match.thing(k, v)
            self.hole(k, v)

    def both(self, k, v):
        """Something comes back or is cleared away (refill.py): here too."""
        kind = NAME.match(k).group(1)
        getattr(self, "do_" + kind)(k, v, self.match.me, False)
        self.say(k, v)

    def hole(self, k, v):
        if v and k[:4] in ("glas", "bang"):
            self.holes[k] = (tuple(v[0]), .15) if k[:5] == "glass" else (tuple(v[1]), 6. * B.BANGS[v[2]][1] / B.BLAST)

    # ---- what you did
    def lamp(self, k):
        d = self.loop.dark
        self.say("lamp%d" % k, 2 if k in d.broken else int(bool(self.loop.hunt.map.lit[k])))

    def laid(self, f):
        """You have put a weapon down, or it is stuck where you threw it."""
        if self.on:
            f.key = self.name("find")
            self.say(f.key, [f.what, [round(c, 3) for c in getattr(f, "under", f.at)], round(f.yaw, 1), [int(f.rounds[q]) for q in ("loaded", "spare", "turned")] if f.gun else None])

    def gone(self, f):
        if getattr(f, "key", None):
            self.say(f.key, None)

    def glass(self, at, face, way, wide):
        r = lambda v: [round(c, 3) for c in v]
        self.say(self.name("glass", PANES), [r(at), r(face), r(way), wide])

    def bang(self, at, up, what):
        self.say(self.name("bang", BANGS), [[round(c, 2) for c in at], [round(c, 2) for c in up], what])

    def trap(self, q):
        """Put down, or shut, whoever's it is."""
        if self.on:
            if not getattr(q, "key", None):
                q.key, q.whose = self.name("trap"), self.match.me
            self.say(q.key, [[round(c, 3) for c in q.at], round(q.yaw, 1), q.shut, q.whose])

    def taken_up(self, q):
        if getattr(q, "key", None):
            self.say(q.key, None)

    def way(self, w):
        self.say("way" + w.name, [w.state, round(w.left, 2)])

    def grate(self):
        self.say("grate", True)

    def fling(self, what, at, way):
        """Something has left your hand. They see it go, and it does nothing until you say so."""
        if self.on:
            self.match.say({"is": "fling", "what": what, "at": [round(c, 2) for c in at], "way": [round(c, 3) for c in way]})

    # ---- what the others did
    def tick(self):
        if not self.on:
            return
        m = self.match.marks
        while m:
            self.todo.append((*m.popleft(), True))
        for _ in range(4):                                             # (a few at a time: a lamp means looking through the whole map for its light)
            if not self.todo:
                break
            k, v, by, live = self.todo.popleft()
            kind = NAME.match(k).group(1) if k != "fling" else k
            getattr(self, "do_" + kind)(k, v, by, live)
            if v:
                self.hole(k, v)
            if kind == "lamp":
                break

    def do_lamp(self, k, v, by, live):
        l, k = self.loop, int(k[4:])
        lit = l.hunt.map.lit
        if k >= len(lit):
            return
        if v == 3:
            l.dark.mend(k)
        if k in l.dark.broken or v == 3:
            return
        at = l.hunt.map.lamps[k][0]
        if v == 2:
            l.dark.put(k, False)
            l.dark.broken.add(k)
            if live:
                l.play_at("Hit_Glass", at, .9)
        elif bool(v) != bool(lit[k]):
            l.dark.put(k, bool(v))
            if live:
                l.play_at("Search_1", at, .4, 1.1 if v else 1.4)

    def do_find(self, k, v, by, live):
        d = self.loop.finds
        f = next((f for f in d.all if getattr(f, "key", None) == k), None)
        if v is None:
            if f:
                d.gone(f, False)
        else:
            what, at, yaw, rounds = v
            if f and f.what == what and math.dist(f.at, at) < .05:
                return
            if f:                                                      # (what was there at the start has been taken, and this has come in its place)
                d.gone(f, False)
            f = d.lay(what, (tuple(at), yaw), rounds and dict(zip(("loaded", "spare", "turned"), rounds)), False)
            if f:
                f.key = k

    def do_glass(self, k, v, by, live):
        l = self.loop
        if v is None:
            self.heal(k)
        elif l.held.panes.copy(*v, live) and live:
            l.play_at("Hit_Glass", v[0], .9)

    def heal(self, k):
        if k in self.holes:
            self.loop.held.panes.heal(*self.holes.pop(k))

    def do_bang(self, k, v, by, live):
        if v is None:
            self.heal(k)
            return
        l, (at, up, what) = self.loop, v
        if live and l.bag:
            harm, reach, loud = B.BANGS[what]
            l.bag.bang(tuple(at), tuple(up), harm, reach, loud, what, by)
        else:
            l.held.panes.quiet = "old"
            l.held.panes.blast(tuple(up), 6. * B.BANGS[what][1] / B.BLAST)
            l.held.panes.quiet = None

    def do_trap(self, k, v, by, live):
        if self.loop.bag:
            self.loop.bag.theirs_now(k, v, live)

    def do_fling(self, k, v, by, live):
        if self.loop.bag:
            self.loop.bag.ghost(*v)

    def do_grate(self, k, v, by, live):
        l = self.loop
        w = next((w for w in l.ways if w.name == "tunnel"), None)
        if w and w.open != v:
            w.open, w.done = v, 0.
            if live and v:
                l.play_at("Hollow_Crash", w.at, .8)

    def do_way(self, k, v, by, live):
        l, (state, left) = self.loop, v
        w = next((w for w in l.ways if w.name == k[3:]), None)
        if not w or w.name == "tunnel":
            return
        if not live:
            set_going(w, state, left)
        elif state == "coming" and w.state in ("idle", "coming"):
            w.left = left if w.state == "idle" else min(w.left, left)
            w.state = state
        elif state == "leaving" and isinstance(w, T.Lift) and w.state != "leaving":
            w.state, w.left, w.go = "open", left, True                 # (and whoever else is standing in it goes too)
