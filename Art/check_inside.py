"""Stands everywhere you can walk to, looks all round at head height, and fails if anything shows its back (Unreal would not draw it), if a house front
is seen from behind through an open end or roof, or if you can see down past the edge of the ground to nothing.
  python3 Art/check_inside.py [--map surface] [--spots 2500] [--rays 90]"""
import sys, math, random, bisect
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import kit, closed, check_routes as CR
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree
def main():
    LR = CR.LR; vs, fs, first, names, Ms = [], [], [], [], []
    for n, x, y, z, a, s in LR.P:
        if n in ("Water", "Sky_Dome", "Cobble_Back") or n.startswith(("Fx_", "Ooze_", "Litter_", "Trace_", "Fit_", "Blight_")): continue
        me = kit.get(n); M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, "Z") @ Matrix.Scale(s, 4); b = len(vs); Ms.append(M); first.append(len(fs)); names.append((n, (round(x, 1), round(y, 1), round(z, 1)))); vs += [M @ v.co for v in me.vertices]; fs += [tuple(b + i for i in f.vertices) for f in me.polygons]
    T = BVHTree.FromPolygons(vs, fs); r = random.Random(4); seen = CR.walk((*LR.START[:3],) if CR.SURFACE else (0, 1, .1)); spots = [(k[0] * CR.G, k[1] * CR.G, v[0]) for k, v in seen.items()]; r.shuffle(spots); spots = spots[:kit.opt("--spots", 2500)]; bad = {}; total = 0
    hollow = {}; under = {}; turned = [(M_.to_3x3().inverted()) for M_ in Ms]
    def what(i): j = bisect.bisect_right(first, i) - 1; me = kit.get(names[j][0]); return names[j], me.materials[me.polygons[i - first[j]].material_index].name
    for x, y, z in spots:
        for eye in (1.0, 1.65):
            for _ in range(kit.opt("--rays", 90) // 2):
                q = r.uniform(-.75, .95); a = r.uniform(0, 2 * math.pi); c = math.sqrt(1 - q * q); d = V((c * math.cos(a), c * math.sin(a), q)); o = V((x, y, z + eye)); wet = False
                for _ in range(8):
                    at, nrm, i, far = T.ray_cast(o, d)
                    if at is None:
                        if d.z < (-.2 if o.z > 7 else -.02) and not wet and all(T.ray_cast(o + V(e), d)[0] is None for e in ((.02, 0, 0), (-.02, 0, 0), (0, .02, 0), (0, -.02, 0), (0, 0, .02))): k = tuple(round(t / 2) * 2 for t in o); under.setdefault(k, (tuple(round(t, 2) for t in o), tuple(round(t, 2) for t in d)))
                        break
                    total += 1; who, mat = what(i)
                    if mat in ("M_Pane", "M_Water"): o = at + d * 1e-3; wet = wet or mat == "M_Water"; continue
                    if nrm.dot(d) > .03: k = (who[0], mat); b = bad.setdefault(k, [0, set(), None]); b[0] += 1; b[1].add(who[1]); b[2] = b[2] or tuple(round(t, 2) for t in (x, y, z, *at))
                    j = bisect.bisect_right(first, i) - 1
                    if who[0].startswith(closed.FRONT + closed.ROOFS) and not who[0].startswith(closed.NOT + ("Ground",)):
                        l = turned[j] @ d; e = Ms[j].inverted() @ o; hitat = Ms[j].inverted() @ at
                        if l.y < -.05 and hitat.y > .3 and not (0 < e.y < 1.2 and abs(e.x) < 2) and not (0 < e.y < (14.5 if who[0].endswith("_Clear") else 6.6) and T.ray_cast(o, V((0, 0, 1)), 9)[0]): b = hollow.setdefault(who, [0, tuple(round(t, 2) for t in (*o, *at))]); b[0] += 1
                    break
    for k, (n, where, eg) in sorted(bad.items(), key=lambda q: -q[1][0])[:40]: print(f"{n:6d}  {k[0]:26s}{k[1]:14s}{len(where)} of them, seen from {eg[:3]} at {eg[3:]}")
    n = sum(b[0] for b in bad.values()); print(f"{len(spots)} places, {total} looks, {n} at the back of a face")
    for k, b in sorted(hollow.items(), key=lambda q: -q[1][0])[:25]: print(f"  hollow: {k} seen from behind {b[0]} times, e.g. from {b[1][:3]} at {b[1][3:]}")
    for k, b in list(under.items())[:12]: print("  under the map: from", b[0], "looking", b[1])
    print(len(hollow), "fronts seen from behind;", len(under), "places you can see under the map from"); return n > 6 or len(hollow) or len(under)
if __name__ == "__main__": sys.exit(main() > 0)
