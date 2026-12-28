"""Finds furniture and clutter that is stuck into something else.
  python3 Art/check_overlap.py"""
import sys, math
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import kit; LR = kit.district(kit.opt("--map", "lantern_row"))
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree
PROP = ("Table", "Chair", "Bed", "Wardrobe", "Bar", "Crate", "Suitcase", "Pram", "Ichor_Portable", "Ichor_Tank", "Minecart", "IchorLamp_Post", "Boiler", "Flywheel", "Coal_Bin", "Workbench", "Machine_Lathe", "Lift_Cage", "Lift_Rails", "Tank_Large", "Barrel", "Tent", "Stall", "Statue_Plinth", "Counter", "Locomotive", "Wagon", "Yard_Crane", "Shelf", "Ichor_Case", "Bench", "Map_Table", "Mast", "Pew", "Tomb", "Altar", "Bell", "Gravestone", "Ichor_Stand", "Barge")
SKIP = ("Ground", "Water", "Kerb", "Papers", "St_Litter", "Ex_Litter", "St_Coal", "St_Ballast", "Rubble", "Planks_Fallen", "Tools", "Rail", "Int_Floor", "Blackout", "Sky_Dome", "Cave_", "Fx_", "Ooze_", "Litter_", "Trace_", "Fit_", "Blight_", "Water_Tile", "Canal", "Minster_Floor", "Sill", "Gun_", "Growth", "Works_Water")
kit.scene(); A = []
for n, x, y, z, a, s in LR.P:
    if n.startswith(SKIP) and not n.startswith("Railing"): continue
    me = kit.get(n); M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, "Z") @ Matrix.Scale(s, 4); prop = n.startswith(PROP); vs = [v.co.copy() for v in me.vertices]
    if prop: c = sum(vs, V()) / len(vs); vs = [c + (v - c) * .96 + V((0, 0, .03)) for v in vs]  # touching is fine, sinking in is not
    vs = [M @ v for v in vs]; lo = [min(v[i] for v in vs) for i in range(3)]; hi = [max(v[i] for v in vs) for i in range(3)]; A.append((n, prop, lo, hi, vs, [tuple(f.vertices) for f in me.polygons], (x, y, z)))
T = {}; tree = lambda i: T.setdefault(i, None) or T.__setitem__(i, BVHTree.FromPolygons(A[i][4], A[i][5])) or T[i]; bad = 0
for i, a in enumerate(A):
    if not a[1]: continue
    for j, b in enumerate(A):
        if i == j or (b[1] and j < i) or any(a[2][k] > b[3][k] or b[2][k] > a[3][k] for k in range(3)): continue
        o = tree(i).overlap(tree(j))
        if o: bad += 1; print(f"{a[0]} at {tuple(round(q, 1) for q in a[6])} is stuck in {b[0]} at {tuple(round(q, 1) for q in b[6])}  ({len(o)})")
print(bad, "overlaps"); sys.exit(bool(bad))
