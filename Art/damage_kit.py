"""Real broken brickwork, set on to brick walls: holes with crooked stumps of brick round them, cracks that climb the joints with the bricks beside them pushed out, and walls
that have shed bricks on to the floor. The walls themselves aren't cut: the middle of a hole is a dark sheet just off the wall, and what stands out round it makes it look deep.
kit.py adds these to its own. Each piece's origin is on the face of the wall, with the wall behind it (+Y) and up +Z; for those that reach the floor it is at the floor.
  python3 Art/damage_kit.py        finds places for them and writes Art/scars.tsv, which the layouts read. Run it when walls have moved, then lay the maps out again"""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
LONG, HIGH = .228, .076                                 # a brick and its joint, metres
#        piece          how wide and high the wall must be clear, how high its middle may be over the floor (None: it stands on it), how often
SCARS = {"Break_Small": ((.9, .6), (.7, 2.6), 3), "Break_Wide": ((1.7, .95), (1.0, 2.6), 2), "Break_Tall": ((1.0, 1.3), (1.1, 2.4), 2), "Break_Crack": ((1.5, 2.3), (1.5, 2.2), 3), "Break_Low": ((1.7, .8), None, 3), "Break_Foot": ((1.2, .6), None, 2)}
APART, MANY = 6.5, {"lantern_row": 190, "surface": 24}  # metres between them, and how many at the most


def scars(m):
    """What a layout adds: [(piece, x, y, z, yaw, size)]."""
    with open(HERE + "/scars.tsv") as f: return [(q[1], *map(float, q[2:])) for q in (l.rstrip("\n").split("\t") for l in f) if q[0] == m]


def add(k):
    piece = k.piece

    def brick(p, x, z, out, long=LONG - .012, high=HIGH - .012, turn=(0, 0, 0), shade=None, deep=.07):
        """One brick whose face stands out from the wall by out."""
        p.box((x, deep / 2 - out, z), (long, deep, high), "Brick", rot=turn, bev=.009, shade=shade if shade else p.rnd.uniform(.5, 1.1), wob=.007)

    def hole(p, wide, high, low=0., foot=False):
        """A ragged hole, wide by high, its middle at the origin (or its foot on the floor)."""
        r, z0 = p.rnd, high / 2 if foot else 0.; many = int(high / HIGH / 2) + 2; seed = r.random() * 50; N = k.mathutils.noise.noise
        def out_of(x, z):                               # under 1 is gone
            a = math.atan2(z, x); return math.hypot(x / (wide / 2), z / (high / 2)) + .42 * N(k.V((math.cos(a) * 1.4 + seed, math.sin(a) * 1.4, 0))) + (0 if not foot or z > 0 else -.25)
        for j in range(-many, many + 1):
            z = (j + .5) * HIGH
            if foot and z + z0 < .03: continue
            shift = LONG / 2 * (j % 2); n = int(wide / LONG / 2) + 2
            for i in range(-n, n + 1):
                x = i * LONG + shift; g = out_of(x, z)
                if g < .74:                             # gone: dark, and now and then the brick behind
                    p.face([(x - LONG / 2, -.003, z + z0 - HIGH / 2), (x + LONG / 2, -.003, z + z0 - HIGH / 2), (x + LONG / 2, -.003, z + z0 + HIGH / 2), (x - LONG / 2, -.003, z + z0 + HIGH / 2)], "Brick", .09, out=(x, 5, z))
                    if r.random() < .5: brick(p, x + r.uniform(-.03, .03), z + z0, r.uniform(.005, .010), shade=r.uniform(.10, .22), turn=(0, r.uniform(-3, 3), 0))
                elif g < 1.12:                          # the edge: stumps, pushed out and crooked
                    half = r.random() < .45; long = LONG * (r.uniform(.4, .7) if half else 1) - .012; side = 1 if x > 0 else -1
                    if half: p.face([(x - LONG / 2, -.003, z + z0 - HIGH / 2), (x + LONG / 2, -.003, z + z0 - HIGH / 2), (x + LONG / 2, -.003, z + z0 + HIGH / 2), (x - LONG / 2, -.003, z + z0 + HIGH / 2)], "Brick", .09, out=(x, 5, z))
                    brick(p, x + side * (LONG - .012 - long) / 2, z + z0, r.uniform(.008, .034), long, turn=(r.uniform(-4, 4), r.uniform(-4, 4), r.uniform(-7, 7)))
                elif g < 1.35 and r.random() < .5: brick(p, x, z + z0, r.uniform(.006, .018), turn=(0, r.uniform(-1.5, 1.5), r.uniform(-3, 3)))

    def heap(p, wide, many):
        """What has come down, on the floor in front."""
        r = p.rnd
        for i in range(many):
            t = abs(r.gauss(0, .5)); x, y = r.gauss(0, wide * .28), -.09 - t * .55; up = max(0., .10 - t * .16) * r.random(); long = LONG * r.choice((1, 1, .6, .45))
            p.box((x, y, .032 + up), (long, .105, .065), "Brick", rot=(r.uniform(-14, 14) * (up > .03), r.uniform(-20, 20) * (up > .03), r.uniform(0, 180)), bev=.01, shade=r.uniform(.45, 1.), wob=.012)
        for i in range(many):
            s = r.uniform(.02, .05); p.box((r.gauss(0, wide * .36), -.05 - abs(r.gauss(0, .4)), s * .3), (s * 1.5, s, s * .8), "Brick", rot=(r.uniform(-20, 20), r.uniform(-20, 20), r.uniform(0, 180)), bev=.004, shade=r.uniform(.4, .9), wob=s * .2)

    @piece
    def Break_Small(p): hole(p, .62, .34)
    @piece
    def Break_Wide(p): hole(p, 1.25, .60)
    @piece
    def Break_Tall(p): hole(p, .62, .95)
    @piece
    def Break_Low(p): hole(p, 1.2, .62, foot=True); heap(p, 1.3, 15)
    @piece
    def Break_Foot(p): hole(p, .75, .40, foot=True); heap(p, .9, 8)
    @piece
    def Break_Crack(p):
        r, x, way = p.rnd, -.3, 1
        for j in range(-14, 15):
            z = j * HIGH; gap = .012 + .024 * math.cos(j / 15 * math.pi / 2) * r.uniform(.6, 1.2); step = LONG / 2 * r.choice((0, 1, 1, 1)) * way
            if r.random() < .22: way = -way if abs(x) < .35 else (-1 if x > 0 else 1)
            p.face([(x - gap / 2, -.004, z), (x + gap / 2, -.004, z), (x + gap / 2, -.004, z + HIGH), (x - gap / 2, -.004, z + HIGH)], "Brick", .09, out=(x, 5, z))
            a, b = sorted((x, x + step))
            if step: p.face([(a - gap / 2, -.0045, z + HIGH - gap * .35), (b + gap / 2, -.0045, z + HIGH - gap * .35), (b + gap / 2, -.0045, z + HIGH + gap * .35), (a - gap / 2, -.0045, z + HIGH + gap * .35)], "Brick", .09, out=(x, 5, z))
            for s in (-1, 1):
                if r.random() < .62: long = LONG * r.choice((1, 1, .5)) - .012; brick(p, x + s * (gap / 2 + long / 2 + .003), z + HIGH / 2, r.uniform(.006, .026), long, turn=(0, r.uniform(-2, 2), s * r.uniform(-5, 2)))
            x += step


def places(m):
    """Looks for bare brick you can walk up to, with nothing on it or in front of it."""
    sys.path.insert(0, HERE)
    import numpy as np, read_fbx as R, weather_map as WM
    import bpy; from mathutils import Vector as V
    from mathutils.bvhtree import BVHTree
    from scipy.spatial import cKDTree
    r = random.Random(4); P = [p for p in (WM.Piece(q) for q in WM.rows(m)) if WM.there(p.name) and not p.name.startswith(("Fx_", "Sky_", "Break_", "Litter_", "Trace_", "Blight_", "Cave_"))]; stand = np.array([l.split()[1:4] for l in open(WM.MAPS[m]) if l[0] == "n"], float); tree = cKDTree(stand[:, :2])
    trees = {}
    def bvh(n):
        if n not in trees: g = R.model(n); trees[n] = BVHTree.FromPolygons(g["v"].tolist(), g["t"].tolist()), [g["names"][i] for i in g["m"]]
        return trees[n]
    # every bit of steep brick on the map, by how big it is
    spots, sizes = [], []
    for i, p in enumerate(P):
        g = R.model(p.name)
        if "Brick" not in g["names"] or p.name.startswith(("Rubble", "Roof", "Chimney")): continue
        a, b, c = (p.out(g["v"][g["t"][:, j]]) for j in range(3)); x = np.cross(b - a, c - a); L = np.linalg.norm(x, axis=1); ok = (g["m"] == g["names"].index("Brick")) & (L > .08) & (abs(x[:, 2]) < .02 * L)
        for t in np.flatnonzero(ok): spots.append((a[t], b[t], c[t], x[t] / L[t])); sizes.append(L[t] / 2)
    sizes = np.cumsum(sizes); got, why = [], {}
    centre = np.array([p.out((p.lo + p.hi) / 2) for p in P]); reach = np.array([np.linalg.norm(p.hi - p.lo) / 2 * p.k for p in P])
    for go in range(60000):
        if len(got) >= MANY[m]: break
        a, b, c, n = spots[int(np.searchsorted(sizes, r.random() * sizes[-1]))]; u, w = r.random(), r.random(); u, w = (1 - u, 1 - w) if u + w > 1 else (u, w); q = a + (b - a) * u + (c - a) * w
        if any(np.linalg.norm(q - o[1]) < APART for o in got): continue
        name = r.choices(list(SCARS), [s[2] for s in SCARS.values()])[0]; (wide, high), over, _ = SCARS[name]; near = stand[tree.query_ball_point((q + n * 1.)[:2], .8)]; near = near[(near[:, 2] < q[2] + .1) & (near[:, 2] > q[2] - 3.2)] if len(near) else near
        if not len(near): continue
        floor = near[:, 2].max(); size = r.uniform(.88, 1.15)
        if over: q[2] = floor + r.uniform(*over)
        else:
            if np.ptp(near[:, 2]) > .03: continue
            q[2] = floor
        side = np.array([-n[1], n[0], 0.]); lift = 0 if over else high / 2; tests = [(s * wide / 2 * size, t * high / 2 * size + lift * size) for s in (-1, -.5, 0, .5, 1) for t in (-1, -.5, 0, .5, 1)]
        if not over: tests = [(s, max(t, .05)) for s, t in tests]
        c_ = [i for i in np.flatnonzero(np.linalg.norm(centre - q, axis=1) < reach + 2.5)]; good = True
        for s, t in tests:
            o = q + side * s + [0, 0, t] + n * .8; best, mat = 9., None
            for i in c_:
                p = P[i]; e = p.into(np.array([o, o - n])); d = V(e[1] - e[0]); hit = bvh(p.name)[0].ray_cast(V(e[0]), d.normalized(), 2.)
                if hit[0] is not None and hit[3] * p.k < best: best, mat = hit[3] * p.k, bvh(p.name)[1][hit[2]]
            if mat != "Brick" or abs(best - .8) > .006: good = False; break
        if good: got.append((name, q.copy(), math.degrees(math.atan2(n[0], -n[1])) % 360, size))      # the front of a piece looks along -Y
    print(m, len(got), "after", go + 1, "tries"); return [f"{m}\t{n}\t{q[0]:.3f}\t{q[1]:.3f}\t{q[2]:.3f}\t{a:.2f}\t{s:.3f}\n" for n, q, a, s in got]


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(2) as pool: found = sum(pool.map(places, MANY), [])
    with open(HERE + "/scars.tsv", "w") as f: f.writelines(found)
