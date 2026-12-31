"""Finds the trimmings (ornaments.py) that would run into a sign, a lamp, a stair, a beam or another wall, or that stand where nobody can see them, and writes them down to be left out.
  python3 Art/ornaments_fit.py [--map surface]"""
import collections, math, sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import kit, ornaments as OR, ornament_halls as OH
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree
m = kit.opt("--map", "lantern_row"); open(OR.OFF[m], "w").close(); LR = kit.district(m); kit.scene()
SOFT = ("Growth", "Kerb", "Ground_", "Litter_", "Rubble", "Awning", "Quay", "Int_", "Sill", "Podium", "Planks", "Works_Fill", "Cave_", "Chimney")   # nothing to mind if these touch
FRONTS = ("Wall_", "Shop", "Door_", "Cornice", "StringCourse", "Roof_", "House_", "Blackout", "End_Pier", "Pilaster", "Downpipe")   # what the trimmings are fixed to
EDGES = ("Cornice", "Roof", "Or_Quoins", "Or_Pilaster", "Or_Plinth", "Chimney", "Downpipe")   # these run on into the next wall round a corner, as they should
own = OR.LAID[m]; made = {id(q) for q in own}; T = lambda q: Matrix.Translation(q[1:4]) @ Matrix.Rotation(math.radians(q[4]), 4, "Z") @ Matrix.Scale(q[5], 4)
def soup(P):
    vs, fs, who = [], [], []
    for q in P:
        if q[0] not in kit.K: continue
        me = kit.get(q[0]); M = T(q); b = len(vs); vs += [M @ v.co for v in me.vertices]; fs += [tuple(b + i for i in f.vertices) for f in me.polygons]; who += [q] * len(me.polygons)
    return BVHTree.FromPolygons(vs, fs), who
NOTHING = ("Fx_", "Far_", "Fit_", "Trace_", "Ooze_", "Litter_", "Sky_Dome", "Water", "Cave_Veins", "Cave_Webs", "Cave_Sacs", "Papers", "Break_", "Blight_")
rest = [q for q in LR.P if id(q) not in made and not q[0].startswith(NOTHING + SOFT) and "Cave" not in q[0] and "Growth" not in q[0]]; tree, who = soup(rest); box, cache = {}, {}; why = collections.Counter(); off = []
HALLS = {t: h[:3] if h[2] == "_" else h for h, v in OH.HOSTS.items() for t in v}   # what is made for one building: how the names of that building's pieces begin
def ends():
    """Where the wall stops at one side of the line that a trimming marks: R if it is the right one as you face it, L if the left."""
    walls, _ = soup([q for q in LR.P if id(q) not in made and q[0].startswith(("Wall_", "Shop", "Door_", "House_", "End_Pier", "Ground_Arch", "Wy_SmokeDoor"))]); got = {}
    for q in OR.trim([q for q in LR.P if id(q) not in made], m):
        if not q[0].startswith(("Or_Quoins", "Or_Pilaster")): continue
        M = T(q); D = M.to_3x3() @ V((0, 1, 0)); there = []
        for x in (-.35, .35): there.append(all((lambda h: h[0] is not None and abs(h[3] - .6) < .14)(walls.ray_cast(M @ V((x, -.6, z)), D, .8)) for z in (1.1, 2.0, 2.9)))
        if there[0] != there[1]: got[OR.key(*q[:5]) + " %d" % (round(q[4]) % 360)] = "R" if there[0] else "L"
    with open(OR.CORNERS[m], "w") as f: f.writelines(sorted(f"{k} {v}\n" for k, v in got.items()))
    print(len(got), "at the end of a wall")
ends(); own = OR.round_corners(OR.trim([q for q in LR.P if id(q) not in made], m), m)
def small(n):
    """The piece's shape, as a tree of its own."""
    if n not in cache: me = kit.get(n); cache[n] = [v.co.copy() for v in me.vertices], [tuple(f.vertices) for f in me.polygons]
    return cache[n]
def seen(q):
    """Is there open air in front of it?"""
    M = T(q); vs = small(q[0])[0]; z = sum(v.z for v in vs) / len(vs); y = min(v.y for v in vs); far = 0
    if q[0] in HALLS or q[0].startswith(("Roof", "Chimney", "Cornice")): return True
    for x in (-1.2, 0, 1.2):
        for dx in (-.6, 0, .6): h = tree.ray_cast(M @ V((x, y - .02, z)), (M.to_3x3() @ V((dx, -1, 0))).normalized(), 6.); far += h[0] is None or h[3] > 1.6
    return far >= 3
def belongs(q, w):
    """May trimming q touch piece w: is it what q is fixed to?"""
    n = w[0]; t = math.radians(q[4])
    if q[0] in HALLS and (q[0] in OH.HOSTS.get(n, ()) or n.startswith((HALLS[q[0]],) + FRONTS)): return True   # made for that building, and may touch the rest of it and what it is built up against
    if n.startswith(SOFT): return True
    if not n.startswith(FRONTS): return False
    if q[0].startswith(EDGES) or q[0].startswith("Or_Flank") and n.startswith(("House_", "Roof_")): return True
    return abs((w[4] - q[4] + 90) % 180 - 90) < 1 and abs((w[2] - q[2]) * math.cos(t) - (w[1] - q[1]) * math.sin(t)) < 1.6
for q in own:
    if not seen(q): off.append(q); why["hidden"] += 1; continue
    vs, fs = small(q[0]); M = T(q); hit = {who[j] for _, j in BVHTree.FromPolygons([M @ v for v in vs], fs).overlap(tree)}; hit = {w[0] for w in hit if not belongs(q, w)}
    if hit and q[0] in HALLS: print(q[0], [round(v) for v in q[1:4]], sorted({(w[0], *(round(v, 1) for v in (T(q).inverted() @ V(w[1:4])))) for w in {who[j] for _, j in BVHTree.FromPolygons([M @ v for v in vs], fs).overlap(tree)} if not belongs(q, w)}))   # worth a look: a whole front goes
    if hit: off.append(q); why.update((q[0], n) for n in sorted(hit)[:2])
with open(OR.OFF[m], "w") as f: f.writelines(sorted({OR.key(*q[:5]) + "\n" for q in off}))
print(len(own), "trimmings,", len(off), "left out"); print(why.most_common(40)); print(collections.Counter(q[0] for q in own if q not in off))
