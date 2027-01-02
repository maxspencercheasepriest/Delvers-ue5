"""The Hollowed and the big one when several of you are down there: one lot of them, which hunts everybody. Plain numbers, no Unreal, checked by Scripts/test_flock.py.

One game runs them, the keeper's (versus.Match.keep picks whose), by hollowed.py and boss.py as if it were alone, only with more than one of you to choose from. Ten times a second it
says where they are, and the others' games move theirs to match (follow). What you do to one of them is worked out by your own game and told to the keeper: the ordinary ones fall
at once if that ought to kill them, but the big one dies only when the keeper says so, because there is a price on it.
When the keeper dies, leaves or goes up somebody else takes over from where they all stand. If even the host goes quiet, which it does while it loads a map, everybody runs their own
until it is back."""
import math
import struct

import boss as BO
import factions
import hollowed as H
import loot
import net
import sound_map as SM
from sound_map import far

EVERY, WHOLE = .1, 2.                                                  # seconds between herds, and between those that tell of every one of them
REACH = 150.                                                           # m from somebody, past which one of them is only in the whole herds
QUIET = 1.5                                                            # seconds without the host until you run your own
SNAP, CATCH = 5., 9.                                                   # m it may be out before it is simply put right; how fast it is made up otherwise, a second
STALE = .6                                                             # seconds in which what you have just done to one isn't undone by older news
MOVES, CLOSE = .6, 50.                                                 # somebody else has to be this much nearer before it turns from whom it sees; how far off it looks for anybody at all
GRUDGE = 4.                                                            # seconds it goes for whoever hurt it
ACTS = (None, "roar", "tell", "charge", "dazed", "under", "rise", "leap", "dive", "swell", "reap")
AIR = ("rise", "leap", "dive")
HEARD = ("call", "breath", "wind", "roar", "hurt", "tell", "crash", "surface", "swim", "splash", "swell", "burst", "douse")
SEES, WINDS, BACK, ANGRY, CAUGHT, REELS = (1 << i for i in range(6))

HEAD = struct.Struct("<fBBB")                                          # when, which Delve, is it all of them, how many
ONE = struct.Struct("<BhhhbHBBBB")                                     # which, where (STEP), yaw, health (tenths), act, mood and whom it is after, flags, pace (twentieths)
STEP = .03
NOBODY = 15


def write(h, who):
    c = lambda v: max(-32767, min(32767, int(round(v / STEP))))
    flags = SEES * (h.sees is not None) | WINDS * (h.wind > 0.) | BACK * (h.intent.speed < 0.) | ANGRY * bool(getattr(h.mind, "angry", False)) | CAUGHT * (h.caught > 0.) | REELS * (h.reeling > 0.)
    return ONE.pack(h.i, *map(c, h.at), int(round(((h.yaw + math.pi) % math.tau - math.pi) / math.pi * 127.)), max(1, min(65535, int(round(h.health * 10.)))), ACTS.index(h.act) if h.act in ACTS else 0,
                    h.mind.mood | (NOBODY if who is None else who) << 3, flags, max(0, min(255, int(round(h.pace * 20.)))))


def pack(when, n, whole_, ones):
    return HEAD.pack(when, n & 255, whole_, len(ones)) + b"".join(ones)


def records(d):
    return [ONE.unpack_from(d, HEAD.size + k * ONE.size) for k in range(HEAD.unpack_from(d)[3])]


def whole(d):
    """Is it all of them? None if these bytes make no sense."""
    return bool(HEAD.unpack_from(d)[2]) if len(d) >= HEAD.size and len(d) == HEAD.size + HEAD.unpack_from(d)[3] * ONE.size and math.isfinite(HEAD.unpack_from(d)[0]) else None


which = lambda d: HEAD.unpack_from(d)[1]


def near(d, at, reach=REACH):
    """The same with only those near a place, or None if there are none."""
    when, n, all_, _ = HEAD.unpack_from(d)
    got = [d[k:k + ONE.size] for k in range(HEAD.size, len(d), ONE.size) if math.dist([v * STEP for v in ONE.unpack_from(d, k)[1:4]], at) < reach]
    return pack(when, n, all_, got) if got else None


def prey_of(who, s, sound, p=None):
    """One of the others, as the Hollowed see them. s: a net.State."""
    p = p or H.Prey()
    fast = math.hypot(*s.v[:2])
    p.who, p.at, p.yaw, p.moving = who, s.at, math.radians(s.yaw), fast > .2
    p.gait = SM.STILL if not p.moving else SM.CROUCH if s.flags & net.CROUCH else SM.SPRINT if fast > 4.2 else SM.WALK
    p.lantern, p.hurt, p.swims = bool(s.flags & net.LIT), bool(s.flags & net.HURT), bool(s.flags & net.SWIM)
    p.gone = bool(s.flags & (net.SWIM | net.DEAD | net.SAFE))
    p.shade = factions.COAT if s.flags & net.COAT else 1.
    p.light = sound.light(s.at)
    return p


class Shared(H.Hunt):
    def __init__(self, sound, world, seed, match, born=lambda h: None):
        """born(h): one of them has been put in the world."""
        super().__init__(sound, world, seed)
        self.match, self.n, self.born = match, match.delve.n, born
        self.was, self.sent, self.full, self.clock, self.step = False, 0., 0., 0., 0.
        self.prey, self.crowd, self.by, self.out, self.late = {}, [], {}, [], set()   # prey: {who: Prey}; by: {which: who did it last}; out: what to tell the others; late: those you killed without your own game knowing at the time
        self.goal_, self.met_ = {}, False                                # goal_: {which: where it is going to be: [at, v, yaw, pace, ahead, age]}
        match.tidings.clear()

    me = property(lambda self: self.match.me)
    over = property(lambda self: self.match.ended or self.match.delve.n != self.n)
    alone = property(lambda self: self.over or self.match.end.silent > QUIET)
    keeping = property(lambda self: self.match.delve.keeper == self.me and not self.over)
    runs = property(lambda self: self.keeping or self.alone)
    bare = property(lambda self: self.keeping and self.clock > .7 and not self.all and not self.match.herd)   # nobody has put any of them down there yet, and it is for you to do

    def mine(self, h):
        """Was it you who killed it?"""
        return self.by.get(h.i, self.me) == self.me

    # ---- bodies
    def body(self, i, at):
        """One of them that somebody else put down there, or None if this map hasn't got it."""
        seed = self.r.randrange(1 << 30)
        kind = next((b for b in BO.ALL if b.body == i), None)
        if kind:
            h = kind(at, seed)
            if kind is BO.Lighterman:
                h.landings(self.map, self.world)
        elif i < loot.BODIES:
            h = H.Hollowed(i, at, seed)
        else:
            return None
        self.all.append(h)
        self.born(h)
        return h

    def release(self, spots):
        super().release({i: p for i, p in (spots.items() if isinstance(spots, dict) else enumerate(spots)) if i not in self.match.delve.dead})
        for h in self.all:
            self.born(h)

    # ---- whom it is after
    def whom(self, h, prey):
        if not self.keeping:
            return prey
        now = getattr(h, "prey", None)
        if now is not None and h.clock > self.step and self.prey.get(now.who) is now and not now.gone:   # it makes up its mind when it thinks
            return now
        able = sorted(((far(h.at, p.at), k, p) for k, p in enumerate(self.crowd) if not p.gone))
        if not able:
            h.prey = prey
            return prey
        old = next((q for q in able if q[2] is now), None)
        if old and (getattr(h, "grudge", 0.) > self.clock or h.sees is not None and able[0][0] > old[0] * MOVES):
            return now
        close = [q for q in able if q[0] < CLOSE] or able[:1]
        if h.sees is not None or len(close) == 1:
            h.prey = close[0][2]
        else:                                                          # it looks at each of you in turn
            h.turn_ = (getattr(h, "turn_", -1) + 1) % len(close)
            h.prey = close[h.turn_][2]
        return h.prey

    def round_(self, h, prey):
        return self.crowd if self.keeping and self.crowd else [prey]

    def blow(self, what, h, prey):
        if getattr(prey, "who", self.me) == self.me:
            super().blow(what, h, prey)
        else:
            self.match.say({"is": "struck", "to": prey.who, "i": h.i, "what": what, "harm": round(h.ram if what == "ram" else h.harm, 1)})

    # ---- what you do
    def noise(self, at, carry, by=None):
        if self.runs:
            super().noise(at, carry, by)
        elif by is None and carry > 2.:                                # (what the Hollowed themselves do is the keeper's to hear)
            self.match.say({"is": "noise", "at": [round(v, 1) for v in at], "carry": round(carry, 1)})

    def summon(self, at, reach, spots):
        if self.runs:
            super().summon(at, reach, spots)
        else:
            self.match.say({"is": "summon", "at": [round(v, 1) for v in at], "reach": round(reach, 1)})

    def reel(self, h, seconds):
        if self.runs:
            super().reel(h, seconds)
        else:
            self.match.say({"is": "daze", "i": h.i, "how": "reel", "s": round(seconds, 2)})

    def catch_leg(self, h, seconds):
        if self.runs:
            return super().catch_leg(h, seconds)
        self.match.say({"is": "daze", "i": h.i, "how": "leg", "s": round(seconds, 2)})
        return not h.boss

    def hurt(self, h, much):
        if not h.alive:
            return False
        if self.keeping or self.over:
            self.by[h.i] = self.me
            self.out.append(["hurt", h.i, h.at, self.me])
            if self.me in self.prey:
                h.prey, h.grudge = self.prey[self.me], self.clock + GRUDGE
            if not super().hurt(h, much):
                return False
            self.fell(h, self.me)
            return True
        much = h.takes(much)
        dead = not h.boss and h.health <= much
        self.match.say({"is": "bite", "i": h.i, "much": round(much, 1), "kill": dead})
        h.stale = self.clock + STALE
        if not h.boss:
            h.health -= much
            h.stung = True
        if dead:
            self.by[h.i] = self.me
        self.said.append(("die" if dead else "hurt", h.at, h))
        return dead

    def fell(self, h, by):
        """The keeper: one of them is dead, and everybody has to know."""
        if not self.over:
            w = {"is": "fell", "i": h.i, "at": [round(v, 2) for v in h.at], "by": by}
            self.match.say(w)
            if not self.match.hosting:                                 # (the host doesn't tell you what you have just said)
                self.match.delve.dead[h.i], self.match.delve.fell[h.i] = w["at"], self.match.now
                self.match.todo.append(w)

    def risen(self, i):
        """There is another of them in place of one that died (refill.py), so its body is wanted."""
        for h in [h for h in self.all if h.i == i and not h.alive]:
            self.all.remove(h)
        self.by.pop(i, None)
        self.goal_.pop(i, None)
        self.late.discard(i)
        wake = getattr(self.world, "wake", None)
        if wake and all(h.i != i for h in self.all):
            wake(i)

    # ---- what the others say
    def told(self, w):
        what = w["is"]
        if what == "rise":
            self.risen(w["i"])
            return
        if what == "boss":
            for b in BO.ALL:
                if all(h.i != b.body or not h.alive for h in self.all):
                    self.risen(b.body)
            getattr(self.world, "another", lambda b: None)(BO.KINDS[w["boss"]])
            return
        h = next((h for h in self.all if h.i == w.get("i")), None)
        if what in ("noise", "summon") and self.keeping:
            (H.Hunt.noise if what == "noise" else lambda s, at, far_: H.Hunt.summon(s, at, far_, None))(self, tuple(w["at"]), w["carry" if what == "noise" else "reach"])
        elif what == "daze" and self.keeping and h:
            (H.Hunt.reel if w["how"] == "reel" else H.Hunt.catch_leg)(self, h, min(30., w["s"]))
        elif what == "bite" and self.keeping and h and h.alive:
            by = w["by"]
            h.health = min(h.health - w["much"], 0. if w.get("kill") is True and not h.boss else h.health)
            h.stung = True
            self.by[h.i] = by
            if by in self.prey:
                h.prey, h.grudge = self.prey[by], self.clock + GRUDGE
            self.out.append(["hurt", h.i, h.at, by])
            if h.alive:
                self.said.append(("hurt", h.at, h))
                return
            h.fall(self)
            self.said.append(("die", h.at, h))
            self.fell(h, by)
        elif what == "struck" and w["to"] == self.me and h:
            if w["what"] == "ram":
                h.ram = w["harm"]
            self.said.append(("ram" if w["what"] == "ram" else "strike", h.at, h))
        elif what == "heard" and not self.runs:
            for name, i, at, by in w["all"]:
                h = i if name == "douse" else next((h for h in self.all if h.i == i and h.alive), None)
                if name in HEARD and h is not None and by != self.me:
                    self.said.append((name, tuple(at), h))
        elif what == "fell" and h and h.alive:
            self.by[h.i] = w["by"]
            h.at, h.health = tuple(w["at"]), 0.
            if w["by"] == self.me:
                self.late.add(h.i)
            self.said.append(("die", h.at, h))

    # ---- every frame
    def tick(self, dt, prey, seconds=.002):
        self.clock += dt
        self.step = dt
        prey.who = self.me
        if not self.over:
            while self.match.tidings:
                self.told(self.match.tidings.popleft())
            others = {n: s for n, s in self.match.others().items() if s.flags & net.DOWN and not s.flags & net.DEAD}
            self.prey = {self.me: prey, **{n: prey_of(n, s, self.map, self.prey.get(n)) for n, s in others.items()}} if self.keeping else {self.me: prey}
            self.crowd = list(self.prey.values())
        else:
            self.prey, self.crowd = {self.me: prey}, [prey]
        if not self.runs:
            self.was = False
            return self.follow(dt, prey, seconds)
        if not self.was:
            self.take_over()
            self.was = True
        self.match.herds.clear()
        said = super().tick(dt, prey, seconds)
        if self.keeping:
            self.tell(dt, said, others)
        else:
            self.out = []
        return said

    def tell(self, dt, said, others):
        """What the others need to know of what has just happened, and where everything is."""
        for what, at, h in said:
            if what in HEARD and what != "hurt":
                self.out.append([what, h if what == "douse" else h.i, at, None])
        me = [p.at for p in self.crowd if p.who != self.me]
        out = [[w, i, [round(v, 1) for v in at], by] for w, i, at, by in self.out if any(math.dist(at, p) < (40. if w in ("breath", "hurt", "wind") else 200.) for p in me)]
        self.out = []
        for k in range(0, len(out), 12):
            self.match.say({"is": "heard", "all": out[k:k + 12]})
        if self.clock - self.sent < EVERY:
            return
        self.sent = self.clock
        all_ = self.clock - self.full >= WHOLE or self.full == 0.
        if not all_ and not others:
            return
        self.full = self.clock if all_ else self.full
        names = {id(p): n for n, p in self.prey.items()}
        ones = [write(h, names.get(id(getattr(h, "prey", None)))) for h in self.all if h.alive and (all_ or any(math.dist(h.at, p) < REACH for p in me))]
        if ones and (all_ or len(ones)):
            self.match.drive(pack(self.match.now % 4096., self.n, all_, ones), all_)

    def take_over(self):
        """From here on they are yours to run. They go on from where they are, as near as can be told."""
        if self.match.herd and not self.over:
            self.hear(self.match.herd, self.prey[self.me], True)
        for h in self.all:
            h.path, h.goal, h.asking, h.clock, h.wind = [], None, False, .01 * (h.i % 10), 0.
            h.intent = H.Intent(h.at)
            h.feet.forget()
            h.mind.timer = 4. + 6. * self.r.random()
            h.mind.clue = getattr(h.mind, "clue", None) or h.at
            if h.boss:
                h.act = "under" if h.act in AIR + ("under",) else None
                h.left, h.mind.rest = 0., 3.
                if h.mind.mood != H.DORMANT:
                    h.mind.clue, h.mind.lost = self.nearest(h.at), 0.
            elif h.mind.mood in (H.STALK, H.RUSH, H.RETREAT):
                h.mind.clue = self.nearest(h.at)
        self.goal_ = {}

    def nearest(self, at):
        return min((p.at for p in self.crowd), key=lambda p: far(p, at))

    # ---- following somebody else's
    def hear(self, d, prey, old=False):
        """Takes in one herd. old: only those there is no body for yet."""
        for i, x, y, z, yaw, health, act, mood, flags, pace in records(d):
            if i in self.match.delve.dead:
                continue
            at = (x * STEP, y * STEP, z * STEP)
            h = next((h for h in self.all if h.i == i), None)
            if h is None:
                h = self.body(i, at)
                if h is None:
                    continue
                h.yaw = yaw / 127. * math.pi
            elif old or not h.alive:
                continue
            g, pace = self.goal_.get(i), pace / 20.
            v = (0., 0., 0.)
            if g and 0. < g[5] < .5 and far(g[0], at) < SNAP:
                v = tuple((p - q) / max(.05, g[5]) for p, q in zip(at, g[0]))
            self.goal_[i] = [at, v, yaw / 127. * math.pi, pace, -1. if flags & BACK else 1., 0.]
            if getattr(h, "stale", -1.) < self.clock or h.boss:
                h.health = health / 10.
            h.act = ACTS[act] if act < len(ACTS) else None
            h.mind.mood = mood & 7
            h.sees = far(at, prey.at) if flags & SEES and mood >> 3 == self.me else None
            h.wind, h.caught, h.reeling = .2 * bool(flags & WINDS), .5 * bool(flags & CAUGHT), .5 * bool(flags & REELS)
            if h.boss:
                h.mind.angry = bool(flags & ANGRY)

    def follow(self, dt, prey, seconds):
        self.jobs.run(seconds)
        if not self.met_:                                              # what was known before you came
            self.met_ = True
            if self.match.herd:
                self.hear(self.match.herd, prey, True)
        while self.match.herds:
            self.hear(self.match.herds.popleft(), prey)
        for h in self.all:
            if not h.alive:
                h.dead += dt
                continue
            g = self.goal_.get(h.i)
            if hasattr(h, "foe"):
                h.foe = prey.at                                        # it is what you do to it that your game works out
            if not g:
                continue
            g[5] += dt
            on = min(g[5], .25)
            to = tuple(p + v * on for p, v in zip(g[0], g[1]))
            h.pace = g[3] if g[5] < 1. else 0.
            k = 1. if far(h.at, to) > SNAP else min(1., dt * CATCH)
            h.at = tuple(p + (q - p) * k for p, q in zip(h.at, to))
            turn = (g[2] - h.yaw + math.pi) % math.tau - math.pi
            h.yaw += turn * min(1., dt * 12.)
            if far(h.at, prey.at) < H.NEAR and h.pace > .12 and h.act is None:
                fast = math.hypot(*g[1][:2])
                ahead = tuple(p + v / max(.1, fast) * 2. for p, v in zip(h.at, g[1])) if fast > .1 else h.at
                h.feet.feel(self.world.floor, h.at, [ahead])
            else:
                h.feet.forget()
            h.feet.tread(dt, h.pace, g[4])
        said, self.said = self.said, []
        return said
