"""Checks that everything lying about underfoot lies on something: no corner more than a little way above the floor, and none over a drop.
  python3 Art/check_litter.py [start of the names, such as Litter_Terraces]      reads the exported models if --fbx is given, or makes them"""
import sys, math
want = next((a for a in sys.argv[1:] if a.startswith("Litter_")), "Litter_"); FBX = "--fbx" in sys.argv; sys.argv = sys.argv[:1]; sys.path.insert(0, __file__.rsplit("/", 1)[0])
import bpy, kit, lantern_row as LR
from mathutils import Matrix, Vector as V
import litter_kit as LK
kit.scene(); DOWN = V((0, 0, -1)); total, bad = 0, []
from mathutils.bvhtree import BVHTree
def ground():
    vs, fs = [], []
    for n, x, y, z, a, s in LR.P:
        if n not in kit.K or n.startswith(LK.AIR) or n.startswith(LK.WET): continue
        me = kit.get(n); M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, "Z") @ Matrix.Scale(s, 4); b = len(vs); vs += [M @ v.co for v in me.vertices]; fs += [tuple(b + i for i in f.vertices) for f in me.polygons]
    return BVHTree.FromPolygons(vs, fs)
T = ground()
for n, x, y, z, *_ in LR.P:
    if not n.startswith(want): continue
    if FBX:
        was = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f"{kit.HERE}/Meshes/SM_{n}.fbx"); o = next(q for q in bpy.data.objects if q not in was); me = o.data; W = o.matrix_world.copy()
    else: me, W = kit.get(n), Matrix()
    v = [W @ q.co + V((x, y, z)) for q in me.vertices]; up = list(range(len(v)))
    def top(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    for e in me.edges: up[top(e.vertices[0])] = top(e.vertices[1])
    lumps = {}
    for i in range(len(v)): lumps.setdefault(top(i), []).append(v[i])
    for q in lumps.values():
        if len(q) < 3: continue
        total += 1; low = []
        for p in q: h = T.ray_cast(p + V((0, 0, .06)), DOWN, 3)[0]; low.append(p.z - h.z if h else 9)
        # (each face of a brick counts as a thing, so this allows for the top of the tallest)
        if min(low) > .12 or max(low) > .36: bad.append((round(min(low), 3), round(max(low), 3), n, [round(c, 1) for c in q[0]]))
bad.sort(key=lambda b: -b[1]); print(total, "things,", len(bad), "not lying on the ground"); [print(*b) for b in bad[:25]]; sys.exit(bool(bad))
