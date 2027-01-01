"""How far you hear a gun, an explosion and somebody dying: clearly all over the district you are in, quietly in the ones next to it, and not at all beyond.
It is only about what you hear. What the Hollowed hear is sound_map.py's business, with the numbers in loop.py's LOUD.
Plain numbers in Unreal's directions (metres), no Unreal, so Scripts/test_carry.py can check it."""
import math
import districts
import loot as L

WORKS, ROW, MINSTER, BELOW = "The Works", "Lantern Row", "The Minster", "Below"   # what districts.py calls the Old Town is really four places
#        a passage: the two places it joins. Those are next to each other, and each is next to the passage
JOINS = {"Line1": (ROW, "Lowgate"), "Line2": ("Lowgate", "Exchange"), "Line3": ("Exchange", "Terraces"), "Line4": ("Terraces", "Infirmary"), "Line5": ("Infirmary", "Gardens"),
         "Line6": ("Gardens", "Docks"), "Line7": ("Docks", "Gaol"), "Line8": ("Gaol", "Theatre"),
         "Dead Road": ("Infirmary", "Docks"), "Gullet": ("Gaol", "Gardens"), "Mourners Way": (MINSTER, "Lowgate"), "Robbers Cut": ("Exchange", "Infirmary"), "Cleft": ("Terraces", "Gardens"),
         "Scenery Canal": ("Theatre", "Docks"), "The Main": ("Lowgate", "Terraces"), "Smoke Gallery": ("Exchange", "Terraces"), "Navvies Crossing": ("Infirmary", "Gardens"),
         "Convicts Walk": ("Docks", "Gaol"), "Post Tube": ("Exchange", "Theatre"), "Dead Line": ("Terraces", "Gaol"),
         "Bloodmere": ("Terraces", "Infirmary")}
LONG = ("Post Tube", "Dead Line")                                      # so long that what they join are not next to each other
TOUCH = [(WORKS, ROW), (ROW, MINSTER), (BELOW, WORKS), (BELOW, ROW), (BELOW, MINSTER), (BELOW, "Line1"),
         ("Bloodmere", "Exchange"), ("Bloodmere", "Gardens"), *(("Bloodmere", n) for n in ("Line3", "Line4", "Line5", "Robbers Cut", "Cleft", "Post Tube", "Dead Line"))]   # no passage between, only a street or a floor
CLEAR = 1., .55, 160.                                                  # in the same place: how loud beside you, and how loud this many metres off and from there on
QUIET = .24, 280.                                                      # next door: how loud at most, and from how many metres off it is nothing
NEAR = 25., 70.                                                        # closer than the first a wall makes no difference, whatever district it is in; past the second it makes all of it


def area(x, y, z):
    """Which of the places that matter here somewhere is in."""
    d = districts.of(x, y, z)
    if d != districts.OLD:
        return d
    p = L.place(x, y, z)
    return BELOW if p == L.TUNNELS else WORKS if p in (L.WORKS, L.PIT) else MINSTER if p in (L.CATHEDRAL, L.GRAVEYARD) else ROW


def _next():
    out = {}
    for a, b in TOUCH + [(a, b) for p, (a, b) in JOINS.items() if p not in LONG] + [(p, e) for p, ends in JOINS.items() for e in ends]:
        out.setdefault(a, set()).add(b)
        out.setdefault(b, set()).add(a)
    return out


NEXT = _next()


def heard(at, ear, under=True):
    """(how loud, 0 to 1; whether it is the dull sort that has come round corners). under: False above ground, which is all one place."""
    d = math.dist(at, ear)
    clear = CLEAR[0] + (CLEAR[1] - CLEAR[0]) * min(1., d / CLEAR[2])
    a, b = (area(*at), area(*ear)) if under else (ROW, ROW)
    if a == b:
        return clear, False
    wall = min(1., max(0., (d - NEAR[0]) / (NEAR[1] - NEAR[0])))
    far = QUIET[0] * max(0., 1. - d / QUIET[1]) if b in NEXT.get(a, ()) else 0.
    return clear * (1. - wall) + far * wall, wall > .5
