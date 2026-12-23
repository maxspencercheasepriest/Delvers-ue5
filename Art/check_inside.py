"""Stands everywhere you can walk to, looks all round at head height, and fails if anything shows its back (Unreal would not draw it).
  python3 Art/check_inside.py [--map surface] [--spots 2500] [--rays 90]"""
import sys, math, random, bisect
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import kit, check_routes as CR
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree
def main():
    LR = CR.LR; vs, fs, first, names = [], [], [], []
    for n, x, y, z, a, s in LR.P:
        if n in ("Water", "Sky_Dome", "Cobble_Back"): continue
        me = kit.get(n); M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, "Z") @ Matrix.Scale(s, 4); b = len(vs); first.append(len(fs)); names.append((n, (round(x, 1), round(y, 1), round(z, 1)))); vs += [M @ v.co for v in me.vertices]; fs += [tuple(b + i for i in f.vertices) for f in me.polygons]
    T = BVHTree.FromPolygons(vs, fs); r = random.Random(4); seen = CR.walk((*LR.START[:3],) if CR.SURFACE else (0, 1, .1)); spots = [(k[0] * CR.G, k[1] * CR.G, v[0]) for k, v in seen.items()]; r.shuffle(spots); spots = spots[:kit.opt("--spots", 2500)]; bad = {}; total = 0
    def what(i): j = bisect.bisect_right(first, i) - 1; me = kit.get(names[j][0]); return names[j], me.materials[me.polygons[i - first[j]].material_index].name
    for x, y, z in spots:
        for eye in (1.0, 1.65):
            for _ in range(kit.opt("--rays", 90) // 2):
                q = r.uniform(-.75, .95); a = r.uniform(0, 2 * math.pi); c = math.sqrt(1 - q * q); d = V((c * math.cos(a), c * math.sin(a), q)); o = V((x, y, z + eye))
                for _ in range(8):
                    at, nrm, i, far = T.ray_cast(o, d)
                    if at is None: break
                    total += 1; who, mat = what(i)
                    if mat in ("M_Pane", "M_Water") : o = at + d * 1e-3; continue
                    if nrm.dot(d) > .03: k = (who[0], mat); b = bad.setdefault(k, [0, set(), None]); b[0] += 1; b[1].add(who[1]); b[2] = b[2] or tuple(round(t, 2) for t in (x, y, z, *at))
                    break
    for k, (n, where, eg) in sorted(bad.items(), key=lambda q: -q[1][0])[:40]: print(f"{n:6d}  {k[0]:26s}{k[1]:14s}{len(where)} of them, seen from {eg[:3]} at {eg[3:]}")
    n = sum(b[0] for b in bad.values()); print(f"{len(spots)} places, {total} looks, {n} at the back of a face"); return n
if __name__ == "__main__": sys.exit(main() > 0)
