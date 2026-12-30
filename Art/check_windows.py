"""Finds windows you can't see through although there is somewhere you can go on both sides of them. Those should be clear glass.
  python3 Art/check_windows.py [--map surface]"""
import sys, math, bisect, random
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import kit, closed, check_routes as CR
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree
DULL = ("M_Window", "M_Room", "M_Glass")
def main():
    LR = CR.LR; vs, fs, panes = [], [], []; seen = CR.walk((*LR.START[:3],) if CR.SURFACE else (0, 1, .1)); G = CR.G
    near = {}; [near.setdefault((k[0] // 4, k[1] // 4), []).append(V((k[0] * G, k[1] * G, v[0]))) for k, v in seen.items()]
    def stood(p, c, d):
        """Can you stand within a metre or so of p, on the side of the pane that d points to?"""
        i, j = round(p.x / G) // 4, round(p.y / G) // 4
        return any(abs(q.z - p.z) < 2.2 and (q - c).dot(d) > .3 for a in (-1, 0, 1) for b in (-1, 0, 1) for q in near.get((i + a, j + b), ()))
    for n, x, y, z, a, s in LR.P:
        if n in ("Water", "Sky_Dome", "Cobble_Back") or n.startswith(("Blackout", "Fx_", "Ooze_", "Litter_", "Trace_", "Fit_", "Blight_")): continue
        me = kit.get(n); M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, "Z") @ Matrix.Scale(s, 4); b = len(vs); w = [M @ v.co for v in me.vertices]; vs += w; big = {}
        for f in me.polygons:
            m = me.materials[f.material_index].name.split(".")[0]
            if m in DULL and f.area * s * s > .1:
                c = sum((w[i] for i in f.vertices), V()) / len(f.vertices); d = (M.to_3x3() @ f.normal).normalized(); k = tuple(round(t, 0) for t in c)
                if k not in big or big[k][0] < f.area: big[k] = (f.area, c, d, m)
            elif m not in DULL + ("M_Pane",): fs.append(tuple(b + i for i in f.vertices))
        panes += [(n, (round(x, 1), round(y, 1), round(z, 1)), a, c, d, m) for _, c, d, m in big.values()]
    rooms = {(round(x, 1), round(y, 1), round(z), round(a) % 360) for n, x, y, z, a, s in LR.P if n == "Int_Back"}
    panes = [q for q in panes if not q[0].startswith(closed.FRONT) or (*q[1][:2], round(q[1][2]), round(q[2]) % 360) in rooms]  # a front with no room behind it is only a front
    T = BVHTree.FromPolygons(vs, fs); r = random.Random(2); bad = {}
    for n, at, a, c, d, m in panes:
        got = []
        for side in (1, -1):
            hits = 0
            for _ in range(60):
                e = V((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); e = e if e.dot(d) * side > 0 else -e
                if e.z > -.05: e.z = -e.z - .05
                p = T.ray_cast(c + d * side * .12, e, 25)[0]; hits += p is not None and stood(p, c, d * side)
            got.append(hits)
        if min(got) >= 6: bad.setdefault((n, m), set()).add((at, a))
    for (n, m), w in sorted(bad.items()): print(f"{n:28s}{m:10s}{len(w):3d}  {sorted(w)[:6]}")
    print(len(panes), "dull panes,", sum(len(w) for w in bad.values()), "of them with map on both sides"); return bool(bad)
if __name__ == "__main__": sys.exit(main())
