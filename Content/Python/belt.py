"""What hangs on your belt besides guns and bandages: the knife, dynamite, the medkit, the tonic and keys. Plain numbers, no Unreal; metres and seconds."""
import math

import loot
import quests                                                          # (first, so its things keep their numbers)

#         name, how many you can have, price in the square, what it fetches if you sell it, room if it has to go in your pack, where it turns up
THINGS = [("Dynamite", 3, 30, 15, .5, loot.WORKS | loot.PIT | loot.TUNNELS), ("Medkit", 1, 35, 18, 1., loot.SHOPS | loot.CATHEDRAL | loot.WORKS | loot.STATION | loot.EXCHANGE | loot.ringed("medicine")), ("Tonic", 2, 15, 7, .25, loot.HOMES | loot.PUB | loot.SHOPS | loot.STATION | loot.EXCHANGE | loot.ringed("medicine")), ("Key", 3, 12, 5, .1, loot.HOMES | loot.PUB | loot.GRAVEYARD | loot.TUNNELS | loot.STATION | loot.ringed("keys")),
          ("Cavalry sabre", 1, 0, 22, 4., 0), ("Sledgehammer", 1, 0, 18, 5., 0), ("Fire axe", 1, 0, 20, 4., 0),
          ("Parasite", 2, 45, 22, 1., loot.PIT | loot.TUNNELS | loot.CATHEDRAL)]   # price 0: nobody sells these. Where they turn up is in finds.py
DYNAMITE, MEDKIT, TONIC, KEY, SABRE, SLEDGE, AXE = range(7)
START = [1, 1, 1, 1, 0, 0, 0, 1]                                      # so you can try each of them; the big weapons you have to find
PARASITE = next(i for i, t in enumerate(THINGS) if t[0] == "Parasite")   # you let it go and steer it: parasite.py
SHOP = [i for i, t in enumerate(THINGS) if t[2]]                       # what can be bought
MOST, PRICE = [t[1] for t in THINGS], [t[2] for t in THINGS]
FIRST = quests.FIRST + len(quests.QUESTS)                              # in the pack they are numbered on from the quest things
loot.also([(name, worth, room, .2, 0) for name, _, _, worth, room, _ in THINGS])

MEDKIT_TIME, TONIC_TIME = 5.5, 30.                                     # to patch yourself up completely; how long you don't tire for
LOCKED, LOCKS = ("wardrobe", "counter", "workbench", "altar", "suitcase", "bed", "safe"), 8   # what can be locked, and how many are on a trip
LOCK_TIME, LOCK_LOUD = 1.2, 5.


CRATE = .25                                                            # how often a crate has one of these in it, wherever it is
IN_CRATES = [FIRST + DYNAMITE] * 3 + [FIRST + MEDKIT, FIRST + TONIC, loot.BANDAGE, loot.BANDAGE]


def scatter(places, r):
    """Puts belt things in some of the places to search, and locks a few of the best. Whatever you were asked for is never behind a lock."""
    for s in places:
        s.locked = False
        if s.kind == "crate" and r.random() < CRATE:
            s.inside.append(r.choice(IN_CRATES))
            continue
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


class Blade:
    """Something to hit them with. reach, m; harm to one that knows you are there; big: the same to a big one asleep; wind: stamina; again: seconds between; loud: how far a blow is heard, m; daze: how long it stops an ordinary one, s."""
    def __init__(self, name, reach, harm, big, wind, again, loud=3., daze=0., arc=.55, sound="Stab", pitch=1.):
        self.name, self.reach, self.harm, self.big, self.wind, self.again, self.loud, self.daze, self.arc, self.sound, self.pitch = name, reach, harm, big, wind, again, loud, daze, arc, sound, pitch


KNIFE = Blade("Knife", STAB_REACH, STAB_HARM, STAB_BIG, STAB_WIND, .25)
#        An ordinary Hollowed has 130 (hollowed.HEALTH): the knife takes three, the sabre two quick ones, the axe two, the sledgehammer one, slowly
MELEE = {SABRE: Blade("Sabre", 2.5, 70., 190., 11., .10, 4., 0., .35, "Stab", .85), SLEDGE: Blade("Sledge", 2.3, 140., 320., 26., .45, 12., 1.6, .55, "Stab", .60), AXE: Blade("Axe", 2.2, 95., 250., 17., .25, 6., .6, .55, "Stab", .70)}


def blade(have):
    """What V swings: the one on your belt, or the knife. have: how many of each of THINGS."""
    return next((b for i, b in MELEE.items() if have[i]), KNIFE)


def room_for(have, i):
    """Will one more go on your belt? Only one thing to hit them with hangs there at a time."""
    return have[i] < MOST[i] and not (i in MELEE and any(have[k] for k in MELEE))


def stab(everyone, me, yaw, what=KNIFE, more=1.):
    """Who you would hit: (which, how much it hurts), or None. One that hasn't noticed you dies of it. more: how much harder than usual you hit."""
    best = None
    for h in everyone:
        dx, dy, dz = h.at[0] - me[0], h.at[1] - me[1], h.at[2] - me[2]
        d = math.hypot(dx, dy)
        if h.alive and d < what.reach and abs(dz) < 1.3 and (d < .4 or (dx * math.cos(yaw) + dy * math.sin(yaw)) / d > what.arc) and (best is None or d < best[0]):
            best = (d, h)
    return best and (best[1], what.harm * more if best[1].sees is not None else min(best[1].health, what.big * more if best[1].boss else 9999.))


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


def blast(at, who, clear, harm=HARM, reach=BLAST):
    """What it does to somebody whose middle is at who. clear: nothing solid in between."""
    d = math.dist(at, who)
    return harm * (1. - d / reach) ** 1.2 if d < reach and clear else 0.


# ---- how they look in your hand: places as in guns.py, from your eye. GRIP is how a thing sits in the fist
GRIP = {"Parasite": (6., 0., 3., 0., 180., 0.), "Knife": (.6, 0., -1.8, 42., 0., 0.), "Dynamite": (-.4, 0., -2.2, 68., 0., 0.),
        "Sabre": (.4, 0., -1.6, 48., 0., 0.), "Sledge": (.4, 0., -1.6, 58., 0., 0.), "Axe": (.4, 0., -1.6, 58., 0., 0.)}
HAFT = {"Sledge": -16., "Axe": -16.}                                   # how far down the haft the left hand holds it
MOVES = {"Parasite": {"time": .70, "hits": .40, "keys": [(0., (28., 16., -42., -10., 0., 0.)), (.20, (34., 12., -20., 6., 0., 0.)), (.30, (30., 12., -17., 14., 0., 0.)), (.40, (50., 8., -16., -18., 0., 0.)), (.70, (34., 14., -48., -30., 0., 0.))]},
         "Knife": {"time": .52, "hits": .17, "keys": [(0., (22., 24., -36., 10., 10., 0.)), (.08, (24., 22., -14., 14., 14., 10.)), (.17, (46., 5., -12., -26., -14., -12.)), (.27, (42., 0., -16., -30., -20., -16.)), (.52, (22., 18., -46., -10., 0., 0.))]},
         "Dynamite": {"time": .62, "hits": .36, "keys": [(0., (28., 18., -40., -10., 0., 0.)), (.18, (32., 15., -14., 8., 0., 0.)), (.28, (22., 17., -8., 30., 0., 0.)), (.36, (46., 10., -8., -22., 0., 0.)), (.62, (34., 16., -46., -30., 0., 0.))]},
         "Sabre": {"time": .56, "hits": .20, "keys": [(0., (26., 26., -40., 10., 0., 0.)), (.11, (34., 23., -13., 18., -4., 10.)), (.20, (46., 9., -12., 2., -10., -25.)), (.30, (44., -8., -18., 4., -14., -40.)), (.56, (30., -6., -52., 0., -10., -20.))],
             "tips": [(0., (48., 0.)), (.11, (52., 26.)), (.20, (4., -4.)), (.30, (-28., -48.)), (.56, (-30., -40.))]},
         "Sledge": {"time": 1.25, "hits": .62, "keys": [(0., (32., 20., -46., 10., 0., 0.)), (.24, (36., 16., -20., 14., 0., 0.)), (.48, (30., 12., -8., 24., 0., 0.)), (.56, (36., 10., -6., 14., 0., 0.)), (.63, (48., 5., -15., 2., -4., 0.)), (.74, (47., 4., -19., 2., -4., 0.)), (.92, (45., 5., -19., 2., -4., 0.)), (1.25, (32., 12., -56., 0., 0., 0.))],
             "tips": [(0., (56., 0.)), (.24, (62., 0.)), (.48, (84., 0.)), (.56, (56., 0.)), (.63, (4., 0.)), (.74, (-12., 0.)), (.92, (-10., 0.)), (1.25, (-10., 0.))]},
         "Axe": {"time": .86, "hits": .38, "keys": [(0., (32., 22., -46., 10., 0., 0.)), (.14, (36., 20., -18., 14., 0., 6.)), (.28, (32., 18., -9., 20., 0., 14.)), (.38, (47., 7., -14., 2., -8., -12.)), (.50, (45., -1., -19., 3., -10., -20.)), (.86, (32., 4., -56., 0., -6., -8.))],
             "tips": [(0., (54., 0.)), (.14, (62., 10.)), (.28, (72., 20.)), (.38, (-10., -6.)), (.50, (-32., -20.)), (.86, (-24., -16.))]}}


def moved(name, t, what="keys"):
    keys = MOVES[name][what]
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t <= b:
            k = max(0., (t - a) / (b - a))
            k = k * k * (3 - 2 * k)
            return tuple(x + (y - x) * k for x, y in zip(p, q))
    return keys[-1][1]


def gripped(name, t):
    """How it sits in your fist at that moment: your wrist does most of a swing."""
    return GRIP[name][:3] + moved(name, t, "tips") + (0.,) if "tips" in MOVES[name] else GRIP[name]


def other(name, t):
    """Where your left hand goes, from your eye, to hold the end of the haft. None if it takes only one hand."""
    if name not in HAFT:
        return None
    import guns                                                        # (it can't be fetched any sooner: it needs the pages that need this file)
    at = lambda p, q: tuple(o + q[0] * a + q[1] * b + q[2] * c for o, a, b, c in zip(p[:3], *guns.spun(*p[3:])))
    hand, grip = moved(name, t), gripped(name, t)
    return guns.palm(*at(hand, at(grip, (HAFT[name], 0., 0.))), max(0., min(40., grip[0 + 3] * .5)), 24., 0.)
