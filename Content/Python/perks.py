"""Levels, and what the mystic can teach. A Delver's own level goes when they die; yours never does, and decides what there is to learn. Plain numbers, no Unreal."""
import random

TOP = 50                                                               # the highest level, a Delver's and yours
#         what a trip is worth, in experience. A Delver only gets any of it by coming back; the first three count towards your own level even if they don't
FELLED, BIG, SEARCHED = 30, 400, 5                                     # for each Hollowed, for one of the three big ones, for each thing gone through
OUT, SHILLINGS, FETCHED = 100, 2, 80                                   # for getting out, for every so many shillings' worth in your pack, for each thing somebody asked for

#        key, name, what it does (as short as the tile is), points, your own level before the mystic will teach it
ALL = [("wind", "Second Wind", "Get your breath back almost twice as fast", 2, 1),
       ("hands", "Quick Hands", "Search half as fast again", 3, 1),
       ("quiet", "Soft Hands", "Searching is heard half as far", 2, 1),
       ("swim", "River Born", "Swim twice as long before you tire", 1, 1),
       ("binder", "Field Dressing", "Bandages and medkits take half the time", 4, 1),
       ("steady", "Steady Aim", "Shots stray a third less, and guns kick less", 4, 3),
       ("mule", "Broad Back", "Room for 4 more in your pack", 4, 6),
       ("healer", "Good Stitches", "A bandage mends 75, not 45", 5, 9),
       ("picks", "Lockpicks", "Open locks without a key, slowly and not quietly", 5, 12),
       ("thick", "Thick Skin", "Blows hurt you a sixth less", 6, 16),
       ("mends", "Slow Mending", "Left alone, you heal by yourself up to 50", 6, 20),
       ("notyet", "Not Yet", "Once a trip, a blow that would kill you doesn't", 8, 25)]
KEYS = [p[0] for p in ALL]                                             # (also() adds the factions')
COST, RANK = {p[0]: p[3] for p in ALL}, {p[0]: p[4] for p in ALL}
SIDE_COST = (3, 5, 7)                                                  # a faction's three, in the order it opens them
#        how much each of them changes
WIND, HANDS, QUIET, SWIM, BINDER, STEADY, KICK, MULE, HEALER, THICK = .55, 1.5, .5, 2., .5, .67, .8, 4., 75., .84
MENDS, MENDS_TO, MENDS_AFTER = .6, 50., 8.                             # health a second, how far, and how long after the last blow
PICK_TIME, PICK_LOUD = 7., 9.                                          # seconds; how far off it is heard, m
LEFT = 25.                                                             # health after the blow that didn't

SCRAPPERS = 5                                                          # that you can have at once
NAMES = ["Ada Finch", "Tom Garrow", "Bess Marlow", "Ned Pike", "Ruth Calloway", "Jory Teague", "Hal Sykes", "Minnie Crook", "Old Pascoe", "Sal Whitlock", "Dunstan Rook", "Effie Lamb", "Wat Tranter", "Clem Ashdown", "Ivy Stroud", "Gil Hobday", "Nan Fairweather", "Kit Larkin", "Moss Everard", "Peg Thursby"]
GIFTS = ["wind", "hands", "quiet", "swim", "binder"]                   # one of these is what a Scrapper can already do


def step(level, yours=False):
    """What it takes to get from this level to the next."""
    return 100 + 20 * level if yours else 40 + 6 * level


def level(xp, yours=False):
    """(level, how far towards the next from 0 to 1, how much more it takes)."""
    n = 1
    while n < TOP and xp >= step(n, yours):
        xp -= step(n, yours)
        n += 1
    return (n, xp / float(step(n, yours)), step(n, yours) - xp) if n < TOP else (n, 1., 0)


def also(keys):
    """A faction's three, in the order it opens them. What opens them is how you stand with it, not your level."""
    for key, much in zip(keys, SIDE_COST):
        COST[key], RANK[key] = much, 0


def points(who):
    """What somebody has left to spend: one for every level, the first too. What a Scrapper came with was free."""
    return level(who["xp"])[0] + who.get("gift", 0) - sum(COST[k] for k in who["perks"])


def fresh():
    return {"xp": 0, "perks": [], "new": []}                           # new: learnt since they last went down, so it can still be taken back


def scrapper(have, r=random):
    """Somebody new, who isn't one of those you have. The number is whose name it is."""
    able = [i for i in range(len(NAMES)) if all(q["id"] != i for q in have)]
    knows = r.choice(GIFTS)
    return dict(fresh(), id=r.choice(able), perks=[knows], gift=COST[knows], been=[0, 0])


def earned(felled, big, searched, out=False, worth=0, fetched=0):
    """[(what for, how much)]: what a trip comes to, in the order the menu shows it."""
    return [felled * FELLED + big * BIG, searched * SEARCHED, worth // SHILLINGS if out else 0, OUT + fetched * FETCHED if out else 0]


def tidy(q):
    """What was read from a file, made safe: {xp, perks, new}, or a clean start."""
    try:
        perks = [k for k in dict.fromkeys(q.get("perks") or []) if k in COST]
        return {"xp": max(0, int(q["xp"])), "perks": perks, "new": [k for k in q.get("new") or [] if k in perks]}
    except Exception:
        return fresh()
