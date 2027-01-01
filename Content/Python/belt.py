"""What hangs on your belt besides guns and bandages: the knife and what you swing instead of it, dynamite, bear traps, the medkit, the tonic and keys. Plain numbers, no Unreal; metres and seconds."""
import math

import loot
import parasite as P
import quests                                                          # (first, so its things keep their numbers)

#         name, how many you can have, price in the square, what it fetches if you sell it, room if it has to go in your pack, where it turns up
THINGS = [("Dynamite", 3, 30, 15, .5, loot.WORKS | loot.PIT | loot.TUNNELS), ("Medkit", 1, 35, 18, 1., loot.SHOPS | loot.CATHEDRAL | loot.WORKS | loot.STATION | loot.EXCHANGE | loot.ringed("medicine")), ("Tonic", 2, 15, 7, .25, loot.HOMES | loot.PUB | loot.SHOPS | loot.STATION | loot.EXCHANGE | loot.ringed("medicine")), ("Key", 3, 12, 5, .1, loot.HOMES | loot.PUB | loot.GRAVEYARD | loot.TUNNELS | loot.STATION | loot.ringed("keys")),
          ("Cavalry sabre", 1, 0, 22, 4., 0), ("Sledgehammer", 1, 0, 18, 5., 0), ("Fire axe", 1, 0, 20, 4., 0),   # price 0: nobody sells these. Where they turn up is in finds.py
          ("Spear", 1, 45, 20, 5., 0), ("Sword cane", 1, 70, 30, 2.5, 0), ("Bear trap", 3, 25, 10, 3., loot.WORKS | loot.PIT | loot.TUNNELS | loot.GRAVEYARD),
          ("Rapier", 1, 95, 40, 3., 0), ("Machete", 1, 40, 18, 2.5, 0), ("Bone katana", 1, 0, 75, 3., 0),
          ("Parasite", 2, 45, 22, 1., loot.PIT | loot.TUNNELS | loot.CATHEDRAL)]   # (new ones go on the end: a save keeps them by number)
DYNAMITE, MEDKIT, TONIC, KEY, SABRE, SLEDGE, AXE, SPEAR, CANE, TRAP, RAPIER, MACHETE, KATANA, PARASITE = range(14)
START = [1, 1, 1, 1, 0, 0, 0, 1, 0, 2, 0, 0, 0, 1]                                 # so you can try them; a sabre, a hammer, an axe or the bone katana you have to find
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
MELEE = {SABRE: Blade("Sabre", 2.5, 70., 190., 11., .10, 4., 0., .35, "Stab", .85), SLEDGE: Blade("Sledge", 2.3, 140., 320., 26., .45, 12., 1.6, .55, "Stab", .60), AXE: Blade("Axe", 2.2, 95., 250., 17., .25, 6., .6, .55, "Stab", .70),
         SPEAR: Blade("Spear", 3.1, 72., 210., 14., .22, 4., 0., .80, "Stab", .90), CANE: Blade("Cane", 2.4, 66., 260., 5., .06, 1.5, 0., .50, "Stab", 1.25),
         RAPIER: Blade("Rapier", 2.8, 68., 280., 8., .12, 2.5, 0., .70, "Stab", 1.10), MACHETE: Blade("Machete", 2.1, 72., 200., 10., .14, 4., 0., .40, "Stab", .90), KATANA: Blade("Katana", 2.6, 105., 290., 12., .18, 3., 0., .35, "Stab", .80)}   # the spear: from out of its reach. The cane: hardly heard, and hardly tires you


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
BANGS = {"Dynamite": (HARM, BLAST, LOUD), "Parasite": (P.HARM, P.REACH, P.LOUD)}   # whatever goes off: how hard, how far it reaches, how far it is heard
YOURS = .27                                                            # how much of that you take yourself


class Stick:
    """One in the air or on the ground. hit(a, b) is the first thing in the way: (place, which way it faces) or None; wet(a, b): is that through water."""
    def __init__(self, at, way):
        self.way_out = at, way                                         # where it left the hand, and which way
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


# ---- what these do to another player, who has 100. Three cuts with the knife, two with anything better, and the heaviest all but kill
PLAYER = {"Knife": 38., "Sabre": 55., "Sledge": 90., "Axe": 72., "Spear": 62., "Cane": 45., "Rapier": 58., "Machete": 56., "Katana": 78., "Hurl": 85., "Trap": 40.}   # Hurl: the spear, thrown. In the head it kills
ARM = 6.                                                               # m between two players past which the host doesn't believe in a stab
STUCK = 3.                                                             # seconds a trap holds a player

# ---- the spear, thrown. It stays in whatever it hits, and you can have it back
THROW, LIFT, THROW_WIND, THROWN, THROWN_BIG, LASTS = 21., 1.0, 18., 140., 230., 8.   # m/s, and how much of that upwards; stamina; what it does to an ordinary one (who has 130) and to a big one, in the body; seconds before it is lost
STICKS = 1.6                                                           # m off the ground: any higher and you couldn't reach it, so it drops out


class Flung:
    """The point of a spear in the air. meet(a, b) is the first thing in the way, as held.py's trace: (how far, which way it faces, what it is made of, the thing), or None."""
    def __init__(self, at, way, speed=THROW, lift=LIFT):
        self.at, self.v, self.left, self.spent = at, (way[0] * speed, way[1] * speed, way[2] * speed + lift), LASTS, False   # spent: it has done what it will, and is only falling

    way = property(lambda self: tuple(c / (math.sqrt(sum(q * q for q in self.v)) or 1.) for c in self.v))

    def tick(self, dt, meet):
        """Returns None while it flies, "lost" after too long, or (where, what meet said)."""
        self.left -= dt
        if self.left <= 0.:
            return "lost"
        self.v = (self.v[0], self.v[1], self.v[2] - 9.8 * dt)
        to = tuple(p + v * dt for p, v in zip(self.at, self.v))
        h = meet(self.at, to)
        if not h:
            self.at = to
            return None
        self.at = tuple(p + w * h[0] for p, w in zip(self.at, self.way))
        return self.at, h

    def slip(self, face):
        """It has come off something and drops."""
        self.at = tuple(p + f * .10 for p, f in zip(self.at, face))
        self.v, self.spent = (face[0] * 1.2, face[1] * 1.2, min(0., face[2])), True


def speared(big, head):
    """What a thrown spear does. head: how much worse than a body shot (hollowed.part)."""
    return 9999. if head > 1. and not big else THROWN_BIG * min(1.5, head) if big else THROWN


# ---- bear traps. They know nothing of whose foot it is, except yours: you know where you put it
SET_AT, JAWS, BITE, BITE_BIG, HOLDS, SNAP, SET_LOUD, OUT, LAID = 1.0, .45, 65., 120., 8., 30., 7., 5, 20   # m in front of you; how near a foot has to come; what it does to one (half its health) and to a big one; seconds it holds one; how far the snap is heard, and setting it; how many can be out at once; and with everybody's that you can see


class Snare:
    def __init__(self, at, yaw):
        self.at, self.yaw, self.shut, self.who = at, yaw, False, None

    def treads(self, a, b):
        """Does somebody going from a to b put a foot in it?"""
        if self.shut or abs(b[2] - self.at[2]) > .5:
            return False
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = dx * dx + dy * dy
        k = max(0., min(1., ((self.at[0] - a[0]) * dx + (self.at[1] - a[1]) * dy) / n)) if n > 1e-9 else 0.
        return math.hypot(a[0] + dx * k - self.at[0], a[1] + dy * k - self.at[1]) < JAWS


def level_for(floor, at):
    """Would one lie flat here? floor(x, y, z): the height of the ground, or None. Returns the place, or None."""
    z = [floor(at[0] + x, at[1] + y, at[2]) for x, y in ((0., 0.), (.22, 0.), (-.22, 0.), (0., .22), (0., -.22))]
    return (at[0], at[1], max(z)) if None not in z and max(z) - min(z) < .05 and abs(z[0] - at[2]) < .3 else None


# ---- how they look in your hand: places as in guns.py, from your eye. GRIP is how a thing sits in the fist
GRIP = {"Parasite": (6., 0., 3., 0., 180., 0.), "Knife": (.6, 0., -1.8, 42., 0., 0.), "Dynamite": (-.4, 0., -2.2, 68., 0., 0.),
        "Sabre": (.4, 0., -1.6, 48., 0., 0.), "Sledge": (.4, 0., -1.6, 58., 0., 0.), "Axe": (.4, 0., -1.6, 58., 0., 0.),
        "Spear": (.4, 0., -1.6, 58., 0., 0.), "Hurl": (.4, 0., -1.6, 58., 0., 0.), "Cane": (.4, 0., -1.6, 48., 0., 0.), "Rapier": (.4, 0., -1.6, 48., 0., 0.), "Machete": (.4, 0., -1.6, 48., 0., 0.), "Katana": (.4, 0., -1.6, 52., 0., 0.), "Trap": (5., -17., -1., 0., 90., 0.)}
MODEL = {"Hurl": "Spear"}                                             # the same thing, held another way
HAFT = {"Sledge": -16., "Axe": -16., "Spear": 40., "Katana": -10.5}                                   # how far down the haft the left hand holds it
MOVES = {"Parasite": {"time": .70, "hits": .40, "keys": [(0., (28., 16., -42., -10., 0., 0.)), (.20, (34., 12., -20., 6., 0., 0.)), (.30, (30., 12., -17., 14., 0., 0.)), (.40, (50., 8., -16., -18., 0., 0.)), (.70, (34., 14., -48., -30., 0., 0.))]},
         "Knife": {"time": .52, "hits": .17, "keys": [(0., (22., 24., -36., 10., 10., 0.)), (.08, (24., 22., -14., 14., 14., 10.)), (.17, (46., 5., -12., -26., -14., -12.)), (.27, (42., 0., -16., -30., -20., -16.)), (.52, (22., 18., -46., -10., 0., 0.))]},
         "Dynamite": {"time": .62, "hits": .36, "keys": [(0., (28., 18., -40., -10., 0., 0.)), (.18, (32., 15., -14., 8., 0., 0.)), (.28, (22., 17., -8., 30., 0., 0.)), (.36, (46., 10., -8., -22., 0., 0.)), (.62, (34., 16., -46., -30., 0., 0.))]},
         "Sabre": {"time": .56, "hits": .20, "keys": [(0., (26., 26., -40., 10., 0., 0.)), (.11, (34., 23., -13., 18., -4., 10.)), (.20, (46., 9., -12., 2., -10., -25.)), (.30, (44., -8., -18., 4., -14., -40.)), (.56, (30., -6., -52., 0., -10., -20.))],
             "tips": [(0., (48., 0.)), (.11, (52., 26.)), (.20, (4., -4.)), (.30, (-28., -48.)), (.56, (-30., -40.))]},
         "Sledge": {"time": 1.25, "hits": .62, "keys": [(0., (32., 20., -46., 10., 0., 0.)), (.24, (36., 16., -20., 14., 0., 0.)), (.48, (30., 12., -8., 24., 0., 0.)), (.56, (36., 10., -6., 14., 0., 0.)), (.63, (48., 5., -15., 2., -4., 0.)), (.74, (47., 4., -19., 2., -4., 0.)), (.92, (45., 5., -19., 2., -4., 0.)), (1.25, (32., 12., -56., 0., 0., 0.))],
             "tips": [(0., (56., 0.)), (.24, (62., 0.)), (.48, (84., 0.)), (.56, (56., 0.)), (.63, (4., 0.)), (.74, (-12., 0.)), (.92, (-10., 0.)), (1.25, (-10., 0.))]},
         "Spear": {"time": .74, "hits": .30, "keys": [(0., (16., 20., -44., 0., 0., 0.)), (.16, (12., 18., -21., 0., -4., 0.)), (.30, (44., 12., -15., 0., -4., 0.)), (.40, (45., 12., -15.5, 0., -4., 0.)), (.56, (20., 17., -24., 0., -4., 0.)), (.74, (16., 20., -48., 0., 0., 0.))],
             "tips": [(0., (14., -4.)), (.16, (5., -4.)), (.30, (3., -2.)), (.40, (3., -2.)), (.56, (6., -4.)), (.74, (14., -4.))]},
         "Hurl": {"time": .78, "hits": .44, "keys": [(0., (18., 26., -40., 0., 0., 0.)), (.20, (6., 25., 3., 16., 0., 0.)), (.34, (0., 25., 5., 20., 0., 0.)), (.44, (40., 14., 2., -14., -4., 0.)), (.56, (46., 6., -16., -46., -8., 0.)), (.78, (30., 10., -50., -50., 0., 0.))],
             "tips": [(0., (10., -6.)), (.20, (-12., -5.)), (.34, (-16., -5.)), (.44, (12., 0.)), (.78, (12., 0.))]},
         "Cane": {"time": .60, "hits": .30, "keys": [(0., (30., 0., -34., 0., 0., -50.)), (.08, (31., 3., -17., 0., 0., -50.)), (.18, (26., 27., -14., 0., 0., -30.)), (.30, (54., 7., -10., 0., -4., -10.)), (.38, (55., 6., -10.5, 0., -4., -10.)), (.60, (30., 20., -46., 0., 0., 0.))],
             "tips": [(0., (6., -78.)), (.08, (4., -78.)), (.18, (6., -26.)), (.30, (3., 0.)), (.38, (3., 0.)), (.60, (30., -10.))]},
         "Rapier": {"time": .58, "hits": .24, "keys": [(0., (28., 26., -42., 10., 0., 0.)), (.11, (22., 24., -15., 6., 0., -10.)), (.24, (56., 8., -11., 0., -4., -10.)), (.32, (57., 7., -11.5, 0., -4., -10.)), (.58, (30., 20., -46., 0., 0., 0.))],
             "tips": [(0., (34., -6.)), (.11, (6., -8.)), (.24, (3., -1.)), (.32, (3., -1.)), (.58, (30., -8.))]},
         "Machete": {"time": .54, "hits": .20, "keys": [(0., (26., 26., -40., 10., 0., 0.)), (.11, (32., 24., -8., 22., -4., 10.)), (.20, (46., 9., -13., 2., -10., -25.)), (.30, (43., -7., -21., 0., -14., -40.)), (.54, (30., -6., -52., 0., -10., -20.))],
             "tips": [(0., (54., 0.)), (.11, (66., 22.)), (.20, (6., -4.)), (.30, (-24., -40.)), (.54, (-30., -36.))]},
         "Katana": {"time": .74, "hits": .28, "keys": [(0., (32., 20., -44., 10., 0., 0.)), (.16, (32., 16., -9., 20., 0., 8.)), (.28, (46., 6., -14., 2., -6., -14.)), (.40, (44., -3., -20., 2., -10., -26.)), (.74, (32., 2., -56., 0., -6., -10.))],
             "tips": [(0., (56., 0.)), (.16, (74., 16.)), (.28, (4., -6.)), (.40, (-26., -30.)), (.74, (-24., -24.))]},
         "Trap": {"time": 1.7, "hits": 1.35, "keys": [(0., (34., 17., -46., 0., 0., 0.)), (.30, (42., 17., -19., 0., 0., 0.)), (.85, (43., 17., -20., -4., 0., 0.)), (1.35, (48., 17., -34., -22., 0., 0.)), (1.7, (36., 17., -62., -22., 0., 0.))]},
         "Axe": {"time": .86, "hits": .38, "keys": [(0., (32., 22., -46., 10., 0., 0.)), (.14, (36., 20., -18., 14., 0., 6.)), (.28, (32., 18., -9., 20., 0., 14.)), (.38, (47., 7., -14., 2., -8., -12.)), (.50, (45., -1., -19., 3., -10., -20.)), (.86, (32., 4., -56., 0., -6., -8.))],
             "tips": [(0., (54., 0.)), (.14, (62., 10.)), (.28, (72., 20.)), (.38, (-10., -6.)), (.50, (-32., -20.)), (.86, (-24., -16.))]}}


#         where the left hand goes by itself: the stick the blade came out of, and the other side of a trap
LEFTS = {"Cane": [(0., (22., 6., -36., 0., 0., 0.)), (.08, (22., 6., -19., 0., 0., 0.)), (.18, (18., -6., -21., 0., 0., 0.)), (.38, (16., -10., -24., 0., 0., 0.)), (.60, (16., -10., -50., 0., 0., 0.))],
         "Trap": [(0., (26., -17., -48., 0., 0., 0.)), (.30, (34., -17., -21., 0., 0., 0.)), (.85, (35., -17., -22., 0., 0., 0.)), (1.35, (40., -17., -36., -18., 0., 0.)), (1.7, (28., -17., -64., -18., 0., 0.))]}
SHEATH = (23.1, 0., 2.7, 4., -78., 0.)                                 # how the stick sits in it


def moved(name, t, what="keys"):
    return placed(MOVES[name][what], t)


def placed(keys, t):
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
    if name in LEFTS:
        return placed(LEFTS[name], t)
    if name not in HAFT:
        return None
    import guns                                                        # (it can't be fetched any sooner: it needs the pages that need this file)
    at = lambda p, q: tuple(o + q[0] * a + q[1] * b + q[2] * c for o, a, b, c in zip(p[:3], *guns.spun(*p[3:])))
    hand, grip = moved(name, t), gripped(name, t)
    return guns.palm(*at(hand, at(grip, (HAFT[name], 0., 0.))), max(0., min(40., grip[0 + 3] * .5)), 24., 0.)
