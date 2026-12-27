"""Looks at every piece from all round, as Unreal would, and fails if the first thing hit is the back of a face.
  python3 Art/check_faces.py"""
import sys, math, random
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import kit, weapons, weapons_more as MORE
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
OPEN = {"SM_Door_Open", "SM_Door_Open_Clear", "SM_Door_Recessed", "SM_Door_Boarded", "SM_Viaduct", "SM_Ground_Arch", "SM_Wall_Doorway", "SM_Delve_Portal", "SM_Delve_Collar", "SM_Depot_Centre", "SM_Depot_Bay"}  # nobody sees these from underneath
def score(me, rays=2600):
    vs = [v.co for v in me.vertices]; fs = [tuple(f.vertices) for f in me.polygons]; T = BVHTree.FromPolygons(vs, fs); lo = V([min(v[i] for v in vs) for i in range(3)]); hi = V([max(v[i] for v in vs) for i in range(3)]); c, R = (lo + hi) / 2, (hi - lo).length * .75 + .01; r = random.Random(1); hit = bad = 0; where = {}
    skip = {i for i, m in enumerate(me.materials) if m.name in ("M_Pane", "M_Water")}
    for _ in range(rays):
        z = r.uniform(.03 if me.name.startswith(('SM_Ground', 'SM_Kerb')) or me.name in OPEN else -1, 1); a = r.uniform(0, 2 * math.pi); q = math.sqrt(1 - z * z); o = c + V((q * math.cos(a), q * math.sin(a), z)) * R; t = V([r.uniform(lo[i], hi[i]) for i in range(3)]); d = (t - o).normalized(); h = T.ray_cast(o, d); n = 0
        while h[0] and me.polygons[h[2]].material_index in skip and n < 6: h = T.ray_cast(h[0] + d * 1e-4, d); n += 1
        if not h[0]: continue
        hit += 1
        if me.polygons[h[2]].normal.dot(d) > .02: bad += 1; k = me.materials[me.polygons[h[2]].material_index].name; where[k] = where.get(k, 0) + 1
    return bad / max(1, hit), where
if __name__ == "__main__":
    kit.scene(); worst = []
    for n in [k for k in kit.K if not k.startswith(('Cave_', 'Fx_', 'Ooze_')) and k not in ('Tunnel', 'St_Tunnel', 'St_TunnelDoor', 'St_Side', 'St_SideName', 'St_SideBills', 'St_Cave', 'St_Pad', 'Ex_Cave', 'Ex_Strong', 'Ex_Way', 'Shaft', 'Sky_Dome', 'Canal_Ichor', 'Pend', 'Range_Hall')] + list(weapons.PARTS) + list(MORE.PARTS):
        me = weapons.build(n) if n in weapons.PARTS else MORE.build(n) if n in MORE.PARTS else kit.get(n); f, w = score(me); worst.append((f, n, w))
    worst.sort(key=lambda q: -q[0]); fail = [q for q in worst if q[0] > .01]
    for f, n, w in worst[:14]: print(f"{f:6.1%}  {n}  {w}")
    print(len(worst), "pieces,", len(fail), "with faces the wrong way round"); sys.exit(bool(fail))
