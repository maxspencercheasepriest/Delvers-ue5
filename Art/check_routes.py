"""Walks the real geometry with a man-sized shape (35 cm steps up, 1.8 m tall, 60 cm wide; stricter with --wide) and reports where he can get to.
  python3 Art/check_routes.py [plan.npz]"""
import sys, collections
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import kit, perches; LR = kit.district(kit.opt("--map", "lantern_row"))
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree
import math
SURFACE = hasattr(LR, "inside"); kit.scene(); vs, fs = [], []
for n, x, y, z, a, s in LR.P:
    if n in ("Water", "Water_Tile", "Do_Water", "Wy_Water", "Works_Water", "Works_Roof", "Canal_Ichor", "Growth_Minster", "Minster_Roof", "Cathedral_Front") or n.startswith(("Fx_", "Far_", "Bl_Blood", "Bl_Scum", "Ooze_", "Litter_", "Trace_", "Fit_", "Break_", "Blight_", "Growth_Span", "Growth_Shaft", "Papers", "Te_Washing", "In_Litter", "In_Sacs", "In_Lamp", "Ga_Litter", "Do_Litter", "Go_Litter", "Th_Litter", "Ga_Sacs", "Ga_Pond", "Ga_Lily", "St_Litter", "Ex_Litter", "St_Coal", "St_Ballast", "Roof", "Chimney")) or n == "Sky_Dome": continue
    me = kit.get(n); M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, "Z") @ Matrix.Scale(s, 4); b = len(vs); vs += [M @ v.co for v in me.vertices]; fs += [tuple(b + i for i in f.vertices) for f in me.polygons]
for (x, y, z), (a, c, d) in LR.BLOCK:  # the unseen edges
    b = len(vs); vs += [V((x + i * a / 2, y + j * c / 2, z + k * d / 2)) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]; fs += [tuple(b + i for i in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
T = BVHTree.FromPolygons(vs, fs); G = .25; DOWN, UP = V((0, 0, -1)), V((0, 0, 1)); DIRS = [V((1, 0, 0)), V((-1, 0, 0)), V((0, 1, 0)), V((0, -1, 0))]
def floor_at(x, y, z):
    h = [T.ray_cast(V((x + a, y + b, z + .36)), DOWN, .75)[0] for a, b in ((0, 0), (.07, .07), (-.07, -.07), (.07, -.07), (-.07, .07))]; h = [q.z for q in h if q]; return max(h) if h else None  # feet span small gaps
WIDE = "--wide" in sys.argv; LONG = [V((math.cos(i * math.pi / 4), math.sin(i * math.pi / 4), 0)) for i in range(8)]  # --wide: room for the 68 cm wide body you have in Unreal, so nothing you have to squeeze past
def fits(x, y, z):
    if not SURFACE and z < LR.BL.B.TOP - 1.15 and LR.BL.inside(x, y, z): return False  # over your head in the Bloodmere: you would swim there, and the Hollowed never go
    if WIDE and any(T.ray_cast(V((x, y, z + h)), d, .34)[0] for h in (.6, 1.1, 1.6) for d in LONG): return False
    if WIDE:  # and for its head: on a stair the body rides on the step above, and it is as wide at the top as at the bottom
        up = [T.ray_cast(V((x, y, z + .37)) + d * .25, DOWN, .7)[0] for d in LONG[::2]]; top = max([z] + [q.z for q in up if q]) + 1.88
        if any(T.ray_cast(V((x, y, z + .6)) + d, UP, top - z - .6)[0] for d in [V((0, 0, 0))] + [q * .25 for q in LONG[::2]]): return False
    if T.ray_cast(V((x, y, z + .4)), UP, 1.4)[0]: return False
    return not any(T.ray_cast(V((x, y, z + h)), d, .28)[0] for h in (.5, 1.0, 1.6) for d in DIRS)
def walk(start):
    x, y, z = start; k = (round(x / G), round(y / G)); f = floor_at(k[0] * G, k[1] * G, z); assert f is not None and fits(k[0] * G, k[1] * G, f), "bad start"
    seen = {(*k, round(f / .4)): (f, None)}; q = collections.deque(seen)
    while q:
        c = q.popleft(); z = seen[c][0]
        for i, d in enumerate(DIRS):
            nx, ny = c[0] + int(d.x), c[1] + int(d.y); X, Y = nx * G, ny * G
            if not ((-96 if SURFACE else -140) < X < (80 if SURFACE else 640) and (-32 if SURFACE else -640) < Y < (40 if SURFACE else 60)): continue
            f = floor_at(X, Y, z)
            if f is None:  # two short steps of a stair in one stride
                m = floor_at((c[0] + d.x / 2) * G, (c[1] + d.y / 2) * G, z); f = None if m is None else floor_at(X, Y, m)
            if f is None or not fits(X, Y, f): continue
            n = (nx, ny, round(f / .4))
            if n in seen or (nx, ny, n[2] + 1) in seen or (nx, ny, n[2] - 1) in seen or T.ray_cast(V((c[0] * G, c[1] * G, max(z, f) + .5)), d, G)[0]: continue
            seen[n] = (f, c); q.append(n)
    return seen
PLACES = LR.PLACES if SURFACE else {"pub, bar": (6.5, 9.5, .14), "pub, first floor": (4, 8, 4), "pub, second floor": (8.5, 8, 8), "Merrick, second floor": (13, 8, 8), "Merrick, first floor": (15.6, 8.2, 4), "lodging house, ground": (21, 8.2, .14), "lodging house, first floor": (22, 7.8, 4),
          "footbridge": (18, 0, 8), "viaduct deck, near end": (2, -7.5, 8), "viaduct deck, far end": (40, -7.5, 8), "iron stair, half way": (39.8, -3.6, 4), "lodging balcony": (22, 5.4, 4), "pub balcony": (2, 5.4, 8), "street, far end": (41, 1, 0), "street, near end": (-6, 0, 0), "back alley, near end": (-5, -10.5, 0), "back alley, far end": (39, -10.5, 0), "lookout": (45.5, 4, 8), **LR.TW.PLACES, **LR.TM.PLACES, **LR.UC.PLACES, **LR.LG.PLACES, **LR.EX.PLACES, **LR.TE.PLACES, **LR.IN.PLACES, **LR.GA.PLACES, **LR.DO.PLACES, **LR.GO.PLACES, **LR.TH.PLACES, **LR.WY.PLACES, **LR.BL.PLACES, **LR.OUT.PLACES, **LR.PE.PLACES}
def reached(seen, p): return any(abs(k[0] * G - p[0]) < .8 and abs(k[1] * G - p[1]) < .8 and abs(v[0] - p[2]) < .5 for k, v in seen.items())
if __name__ == "__main__":
    seen = walk((*LR.START[:3],) if SURFACE else (0, 1, .1)); bad = [n for n, p in PLACES.items() if not reached(seen, p)]
    for n in PLACES: print(("  reached  " if n not in bad else "  BLOCKED  ") + n)
    out = [(round(k[0] * G, 1), round(k[1] * G, 1), round(v[0], 1)) for k, v in seen.items() if any(abs(k[0] * G - c[0]) < s[0] / 2 and abs(k[1] * G - c[1]) < s[1] / 2 and abs(v[0] - c[2]) < s[2] / 2 for c, s in LR.BLOCK) or (not LR.inside(k[0] * G, k[1] * G, v[0]) if SURFACE else not (-9 < k[0] * G < 47.2 and -13.6 < k[1] * G < 13 or -90.4 < k[0] * G <= -9 and -17.4 < k[1] * G < 13.4 or LR.UC.inside(k[0] * G, k[1] * G, v[0]) or LR.TM.inside(k[0] * G, k[1] * G, v[0]) or LR.EX.inside(k[0] * G, k[1] * G, v[0]) or LR.TE.inside(k[0] * G, k[1] * G, v[0]) or LR.IN.inside(k[0] * G, k[1] * G, v[0]) or LR.GA.inside(k[0] * G, k[1] * G, v[0]) or LR.DO.inside(k[0] * G, k[1] * G, v[0]) or LR.GO.inside(k[0] * G, k[1] * G, v[0]) or LR.TH.inside(k[0] * G, k[1] * G, v[0]) or LR.WY.inside(k[0] * G, k[1] * G, v[0]) or LR.BL.inside(k[0] * G, k[1] * G, v[0]) or LR.LG.inside(k[0] * G, k[1] * G, v[0]) or perches.inside(k[0] * G, k[1] * G, v[0])))]
    print(len(seen), "standing spots;", len(out), "outside the map", out[:6]); bad += ["ESCAPE"] if out else []
    print("could not get to:", bad) if bad else None
    if len(sys.argv) > 1 and sys.argv[1].endswith("npz"): import numpy as np; np.savez(sys.argv[1], p=np.array([(k[0] * G, k[1] * G, v[0]) for k, v in seen.items()]))
    sys.exit(bool(bad))
