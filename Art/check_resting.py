"""Finds things that float: every loose object must have something within 3.5 cm under it, at three or more of its lowest points.
  python3 Art/check_resting.py [--map surface]"""
import sys, math
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import kit; LR = kit.district(kit.opt("--map", "lantern_row"))
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree
LOOSE = ("Crate", "Barrel", "Table", "Chair", "Bed_Iron", "Wardrobe", "Suitcase", "Pram", "Ichor_Portable", "Ichor_Tank", "Ichor_Stand", "Coal_Bin", "Workbench", "Machine_Lathe", "Tank_Large", "Pew", "Tomb", "Bench", "Counter", "Shelf_Goods", "Boiler", "Bar", "Tent", "Stall", "Map_Table", "Rubble", "Minecart", "Tools_Dropped", "Planks_Fallen", "Papers", "Gravestone", "IchorLamp_Post", "Statue", "Column_Iron", "Gun_Stand", "Scales", "Bell")
WET = ("Water", "Water_Tile", "Works_Water", "Sky_Dome")
kit.scene(); vs, fs, own, A = [], [], [], []
for i, (n, x, y, z, a, s) in enumerate(LR.P):
    if n in WET or n.startswith(("Cave_", "Fx_", "Ooze_", "Litter_", "Trace_", "Fit_", "Blight_")): continue
    me = kit.get(n); M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, "Z") @ Matrix.Scale(s, 4); b = len(vs); w = [M @ v.co for v in me.vertices]; vs += w; fs += [tuple(b + k for k in f.vertices) for f in me.polygons]; own += [i] * len(me.polygons)
    if n.startswith(LOOSE) and n != "Barge": A.append((i, n, w))
T = BVHTree.FromPolygons(vs, fs); bad = []
def gap(p, i):
    """How far below p the nearest thing that isn't part of object i is."""
    o, far = p + V((0, 0, .12)), 0.
    for _ in range(40):
        at, _, f, d = T.ray_cast(o, V((0, 0, -1)), 6)
        if at is None: return 0. if T.ray_cast(p, V((0, 0, 1)), .6)[0] else 9.  # sunk in, or over nothing
        if own[f] != i: return p.z - at.z
        o = at - V((0, 0, 1e-4))
    return 9.
for i, n, w in A:
    if n == "Minecart": M = Matrix.Translation(LR.P[i][1:4]) @ Matrix.Rotation(math.radians(LR.P[i][4]), 4, "Z"); w = [M @ V((a, b, .08)) for a in (-.5, .5) for b in (-.5, .5)]  # where the wheels touch
    lo = min(v.z for v in w); feet = [v for v in w if v.z < lo + (.12 if n.startswith("Rubble") else .02)]; feet = feet[::max(1, len(feet) // 24)]; g = sorted(gap(v, i) for v in feet); q = g[min(2, len(g) - 1)]
    if q > .036: bad.append((q, n, tuple(round(t, 2) for t in LR.P[i][1:4])))
for q, n, at in sorted(bad, reverse=True): print(f"{q * 100:6.1f} cm up   {n} at {at}" if q < 9 else f"  nothing under  {n} at {at}")
print(len(A), "loose things,", len(bad), "floating"); sys.exit(bool(bad))
