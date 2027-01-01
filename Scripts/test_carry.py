"""How far guns, deaths and the river are heard.  python3 Scripts/test_carry.py"""
import math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "Content", "Python"))
import carry as C, districts as D, loot as L, water as W
n = [0, 0]
def ok(name, good, note=""): n[0] += 1; n[1] += not good; print(("ok    " if good else "FAIL  ") + name, "" if good else note)
ok("every passage says what it joins", set(C.JOINS) == set(D.LINES) | {t for t in D.TRACKS if t not in D.WITH}, str(set(C.JOINS) ^ (set(D.LINES) | {t for t in D.TRACKS if t not in D.WITH})))
places = set(D.HALLS) | {C.WORKS, C.ROW, C.MINSTER, C.BELOW}; ok("and they are real places", {e for q in C.JOINS.values() for e in q} <= places and places <= set(C.NEXT))
def spot(name):
    (x, y), turn, (a, b), _, _ = D.HALLS[name]; u, t = (a + b) / 2, math.radians(turn); return x + u * math.cos(t), y + u * math.sin(t), -5.
mid = {**{h: spot(h) for h in D.HALLS}, C.WORKS: (-50., 0., 1.), C.ROW: (20., 0., 1.), C.MINSTER: (100., 0., 6.)}
ok("each middle is in its own place", all(C.area(*p) == h for h, p in mid.items()), str({h: C.area(*p) for h, p in mid.items()}))
bad = []
for a, p in mid.items():
    for b, q in mid.items():
        v, dull = C.heard(p, q)
        if not (v > .5 and not dull if a == b else 0. < v <= C.QUIET[0] and dull if b in C.NEXT[a] and math.dist(p, q) < 250. else v == 0.): bad.append((a, b, round(v, 2)))
ok("clear here, quiet next door, nothing beyond", not bad, str(bad))
ok("clear from end to end of a district", C.heard(mid["Gaol"], tuple(a + b for a, b in zip(mid["Gaol"], (40., 15., 0.))))[0] > .8)
ok("somebody just over the line isn't suddenly far away", C.heard((79., 0., 1.), (82., 0., 1.))[0] > .9)
ok("above ground it is all one place", C.heard((0., 0., 0.), (90., 0., 0.), False)[0] > .6)
s = W.Swimmer("LanternRow"); ok("the river: full beside it, nothing 22 m off, nothing down the mine", s.loud(6000., 0., 0.) == 1. and s.loud(5600. - 2200., 0., 0.) == 0. and s.loud(6000., 0., -2800.) == 0. and s.loud(20000., 20000., 0.) == 0.)
print(n[0], "checks,", n[1], "failed"); sys.exit(bool(n[1]))
