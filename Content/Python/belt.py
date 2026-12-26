"""What hangs on your belt besides guns and bandages: the knife, dynamite, the medkit, the tonic and keys. Plain numbers, no Unreal; metres and seconds."""
import math

import loot
import quests                                                          # (first, so its things keep their numbers)

#         name, how many you can have, price in the square, what it fetches if you sell it, room if it has to go in your pack, where it turns up
THINGS = [("Dynamite", 3, 30, 15, .5, loot.WORKS | loot.PIT | loot.TUNNELS), ("Medkit", 1, 35, 18, 1., loot.SHOPS | loot.CATHEDRAL | loot.WORKS | loot.STATION | loot.EXCHANGE | loot.ringed("medicine")), ("Tonic", 2, 15, 7, .25, loot.HOMES | loot.PUB | loot.SHOPS | loot.STATION | loot.EXCHANGE | loot.ringed("medicine")), ("Key", 3, 12, 5, .1, loot.HOMES | loot.PUB | loot.GRAVEYARD | loot.TUNNELS | loot.STATION | loot.ringed("keys"))]
DYNAMITE, MEDKIT, TONIC, KEY = range(4)
START = [1, 1, 1, 1]                                                   # so you can try each of them
MOST, PRICE = [t[1] for t in THINGS], [t[2] for t in THINGS]
FIRST = quests.FIRST + len(quests.QUESTS)                              # in the pack they are numbered on from the quest things
loot.also([(name, worth, room, .2, 0) for name, _, _, worth, room, _ in THINGS])

MEDKIT_TIME, TONIC_TIME = 5.5, 30.                                     # to patch yourself up completely; how long you don't tire for
LOCKED, LOCKS = ("wardrobe", "counter", "workbench", "altar", "suitcase", "bed", "safe"), 8   # what can be locked, and how many are on a trip
LOCK_TIME, LOCK_LOUD = 1.2, 5.


def scatter(places, r):
    """Puts belt things in some of the places to search, and locks a few of the best. Whatever you were asked for is never behind a lock."""
    for s in places:
        s.locked = False
        able = [i for i, t in enumerate(THINGS) if t[5] & s.where]
        if able and r.random() < (.22 if s.where & loot.ringed("medicine") else .10):
            s.inside.append(FIRST + r.choice(able))
    asked = {q[0] for q in loot.REQUESTS}
    able = [s for s in places if s.kind in LOCKED and not asked & set(s.inside)]
    for s in r.sample(able, min(LOCKS, len(able))):
        s.locked = True
        good = [i for i in range(len(loot.LOOT)) if loot.WORTH[i] >= 40 and loot.WHERE[i] & s.where] or [loot.NAMES.index("Pocket watch"), loot.NAMES.index("Gold sovereign")]
        s.inside = [r.choice(good) for _ in range(2)]
    open_ = [s for s in places if not s.locked]
    for s in r.sample(open_, min(len(open_), max(0, 2 - sum(s.inside.count(FIRST + KEY) for s in open_)))):   # always a couple of keys to find
        s.inside.append(FIRST + KEY)


# ---- the knife
STAB_REACH, STAB_HARM, STAB_WIND, STAB_AGAIN = 1.9, 45., 8., .75       # how far, what it does to one that knows you are there, stamina, seconds between
STAB_BIG = 120.                                                        # what it does to the big one in the church in its sleep


def stab(everyone, me, yaw, hard=1.):
    """Who you would hit: (which, how much it hurts), or None. One that hasn't noticed you dies of it. hard: how much harder than usual you stab."""
    best = None
    for h in everyone:
        dx, dy, dz = h.at[0] - me[0], h.at[1] - me[1], h.at[2] - me[2]
        d = math.hypot(dx, dy)
        if h.alive and d < STAB_REACH and abs(dz) < 1.3 and (d < .4 or (dx * math.cos(yaw) + dy * math.sin(yaw)) / d > .55) and (best is None or d < best[0]):
            best = (d, h)
    return best and (best[1], STAB_HARM * hard if best[1].sees is not None else min(best[1].health, STAB_BIG if best[1].boss else 9999.))


# ---- dynamite
FUSE, SPEED, UP, BLAST, HARM, LOUD = 3.2, 11., 3.2, 7.5, 340., 140.    # seconds; how it leaves your hand; how far it reaches, m; at the middle of it; how far it is heard
YOURS = .27                                                            # how much of that you take yourself


class Stick:
    """One in the air or on the ground. hit(a, b) is the first thing in the way: (place, which way it faces) or None; wet(a, b): is that through water."""
    def __init__(self, at, way):
        self.at, self.v, self.left, self.turn, self.still = at, (way[0] * SPEED, way[1] * SPEED, way[2] * SPEED + UP), FUSE, 0., False

    def tick(self, dt, hit, wet):
        """Returns "bang", "out" (it went in the river), "knock" when it hits something, or None."""
        self.left -= dt
        if self.left <= 0.:
            return "bang"
        if self.still:
            return None
        self.v = (self.v[0], self.v[1], self.v[2] - 9.8 * dt)
        to = tuple(p + v * dt for p, v in zip(self.at, self.v))
        if wet(self.at, to):
            return "out"
        self.turn += dt * 500. * min(1., math.hypot(*self.v) / 6.)
        h = hit(self.at, to)
        if not h:
            self.at = to
            return None
        at, face = h
        into = sum(v * f for v, f in zip(self.v, face))
        self.at = tuple(p + f * .04 for p, f in zip(at, face))
        if into >= 0.:                                                 # already coming away from it
            return None
        self.v = tuple((v - into * f) * .55 - into * f * .30 for v, f in zip(self.v, face))
        if face[2] > .6 and math.hypot(*self.v) < 1.2:
            self.still = True
        return "knock" if into < -1.5 else None


def blast(at, who, clear):
    """What it does to somebody whose middle is at who. clear: nothing solid in between."""
    d = math.dist(at, who)
    return HARM * (1. - d / BLAST) ** 1.2 if d < BLAST and clear else 0.


# ---- how they look in your hand: places as in guns.py, from your eye. GRIP is how a thing sits in the fist
GRIP = {"Knife": (.6, 0., -1.8, 42., 0., 0.), "Dynamite": (-.4, 0., -2.2, 68., 0., 0.)}
MOVES = {"Knife": {"time": .52, "hits": .17, "keys": [(0., (22., 24., -36., 10., 10., 0.)), (.08, (24., 22., -14., 14., 14., 10.)), (.17, (46., 5., -12., -26., -14., -12.)), (.27, (42., 0., -16., -30., -20., -16.)), (.52, (22., 18., -46., -10., 0., 0.))]},
         "Dynamite": {"time": .62, "hits": .36, "keys": [(0., (28., 18., -40., -10., 0., 0.)), (.18, (32., 15., -14., 8., 0., 0.)), (.28, (22., 17., -8., 30., 0., 0.)), (.36, (46., 10., -8., -22., 0., 0.)), (.62, (34., 16., -46., -30., 0., 0.))]}}


def moved(name, t):
    keys = MOVES[name]["keys"]
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t <= b:
            k = max(0., (t - a) / (b - a))
            k = k * k * (3 - 2 * k)
            return tuple(x + (y - x) * k for x, y in zip(p, q))
    return keys[-1][1]
