"""Can you ever see something that has been switched off? Looks about from places all over the underground, and says what it can see in
districts that Content/Python/districts.py leaves dark from there.  python3 Art/check_districts.py"""
import sys, math, random
sys.argv = sys.argv[:1]; HERE = __file__.rsplit("/", 1)[0]; sys.path[:0] = [HERE, HERE + "/../Content/Python"]
import kit, lantern_row as LR, districts as D
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
vs, fs, who = [], [], []
for n, x, y, z, a, s in LR.P:
    if n.startswith(("Fx_", "Bl_Blood", "Bl_Scum", "Ooze_", "Litter_", "Trace_", "Fit_", "Blight_", "Water", "Cobble_Back")): continue
    me = kit.get(n); M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, "Z") @ Matrix.Scale(s, 4); b = len(vs); vs += [(M @ v.co).to_tuple() for v in me.vertices]; w = (D.of(x, -y, z), n)
    for f in me.polygons:
        if f.material_index < len(me.materials) and me.materials[f.material_index].name.startswith("M_Pane"): continue
        fs.append(tuple(b + i for i in f.vertices)); who.append(w)
T = BVHTree.FromPolygons(vs, fs); r = random.Random(5); spots = {}
for l in open(HERE + "/../Content/Data/underground_sound.tsv"):
    q = l.split("\t")
    if q[0] != "n": break
    p = V(map(float, q[1:4])); spots.setdefault(D.of(p.x, -p.y, p.z), []).append(p)
print({k: len(v) for k, v in spots.items()}); bad = {}; looks = 0
for d, q in spots.items():
    for p in r.sample(q, min(len(q), 1500)):
        see = D.seen(p.x, -p.y, p.z); eye = p + V((0, 0, 1.6))
        aims = [V((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .4))).normalized() for _ in range(60)] + [(r.choice(spots[e]) + V((0, 0, r.uniform(.2, 3))) - eye).normalized() for e in spots if e not in see for _ in range(60)]
        for a in aims:
            looks += 1; hit, _, i, far = T.ray_cast(eye, a, 400)
            if hit is not None and who[i][0] not in see: bad.setdefault((d, who[i][0]), []).append((round(far), who[i][1], tuple(round(c, 1) for c in p)))
for k, q in bad.items(): print(f"  from {k[0]} into {k[1]}: {len(q)} times, nearest {min(q)}, e.g. {q[:3]}")
print(looks, "looks,", sum(map(len, bad.values())), "into the dark"); sys.exit(bool(bad))
