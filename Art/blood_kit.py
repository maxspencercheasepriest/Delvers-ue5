"""The Bloodmere: a river of blood out of the beast, right across the middle of the map, which opens into a lake. Every way between the north (the Old Town, Lowgate, the Exchange,
the Terraces) and the south (the Infirmary, the Gardens, the Docks, the Gaol, the Theatre) is broken where it meets it, so to get from one to the other you have to get into it.
kit.py adds the pieces to its own; blood.py lays them out; ways_kit.py and infirmary.py leave out what was washed away (GAPS).
Layouts' metres, heights as in the map (the railway's floor is -8). The blood stands at TOP. You can wade the fords, which are .75 deep; off their edges it is over your head."""
import math
import bpy  # (mathutils comes with it)
from mathutils import Vector as V
from mathutils.noise import noise as N

TOP, FORD, LIP, BED = -9., -9.75, -10.4, -13.5     # the blood; the floor of a ford; where a ford's edge ends and drops away; the bottom
#        the middle of it, from where it comes out of the beast to where it goes back in: x, y, half as wide, how high the roof is over the blood
SPINE = [(278., -237., 6., 5.5), (308., -221., 9., 6.6), (331., -207., 7., 5.4), (352., -192.5, 9.5, 6.4), (374., -172., 11., 5.8), (395., -159., 17.5, 6.6), (423., -171., 7.5, 6.4), (443., -178.5, 8., 8.6), (466., -183., 12., 11.),
         (489., -197., 22., 16.), (518., -198., 41., 20.), (556., -200.5, 37., 20.), (598., -190., 35., 19.), (632., -180., 22., 12.), (648., -176., 8., 5.)]
#        what was washed away: from and to, in metres along each way (ways_kit.WAYS), and along the railway's fourth tunnel in whole lengths of it (infirmary.py)
GAPS = {"Post": (52.5, 73.), "Cut": (18.5, 41.5), "Cleft": (17.5, 95.), "Dead": (67., 147.5)}
LINE = range(1, 4)
#        what stands out of the bottom, each a path: x, y, half as wide, height. Its edges slope off to LIP and then drop
SHOALS = {"north shore": [(446., -171.4, 2.2, -8.5), (457., -172.6, 2., -8.9), (468., -173.6, 2., -8.6), (479., -177., 2.6, -8.2)],
          "north-east shore": [(486., -174.4, 2.2, -8.6), (495.7, -167.2, 2., -8.9), (507.8, -161.8, 2., -8.5), (520., -160.6, 2.2, -9.3), (532., -161.5, 2., -8.6), (545., -162.9, 2.4, -8.5), (556., -163.5, 2.4, -8.3)],
          "south shore": [(452.5, -186., 2.2, -8.5), (463., -190.8, 2., -8.8), (471.5, -204.4, 2., -8.7), (480.2, -213.9, 2.2, -9.2), (490.2, -224., 2.2, -8.6), (499., -230.6, 2., -8.9), (508., -235., 2.6, -8.)],
          "south-east shore": [(521., -236., 2.4, -8.3), (534., -235.7, 2., -8.8), (548., -235.3, 2.2, -8.6), (561., -235.1, 2.2, -9.2), (575., -231.4, 2.4, -8.5), (590., -226., 2.4, -8.3)],
          "first ford": [(480., -178., 2.6, -8.6), (488., -184., 2.4, FORD), (496., -189.5, 2.4, FORD), (502.5, -193.5, 2.6, -8.9)],
          "first island": [(505., -195., 5., -8.2), (509.5, -196.6, 4.2, -8.35)],
          "second ford": [(513., -198., 2.6, -8.9), (518., -200.6, 2.4, FORD), (524., -203., 2.6, -9.)],
          "great island": [(530., -204.5, 7.5, -7.9), (540., -207., 6.5, -8.)],
          "long ford": [(543., -210., 2.6, -8.8), (550., -215.5, 2.4, FORD), (552.5, -223., 2.4, FORD), (549.5, -230.5, 2.4, FORD), (546.5, -234.5, 2.4, -8.8)],
          "north ford": [(534., -199., 2.6, -8.9), (537.5, -191., 2.4, FORD), (538.5, -184.5, 2.6, -8.9)], "north island": [(539., -181., 4.2, -8.3), (542., -177.5, 3.4, -8.4)], "north-east ford": [(543., -175., 2.4, -8.9), (546.5, -169., 2.4, FORD), (547., -164., 2.4, -8.7)],
          "last island": [(517., -221., 4.6, -8.4)], "last ford": [(515.5, -225., 2.4, -8.9), (512., -230.5, 2.4, FORD), (509., -234.5, 2.4, -8.6)],
          "half way": [(576.5, -192., 5.4, -8.2), (580.5, -198., 4.6, -8.3)], "east ford": [(585., -193.5, 2.6, -8.9), (592., -190., 2.4, FORD), (600., -187., 2.4, FORD), (606., -185., 2.6, -8.9)], "east island": [(609., -184.5, 3.8, -8.4)],
          "far ford": [(612., -183.8, 2.4, -8.9), (618., -182., 2.4, FORD), (625., -180.6, 2.6, -8.9)], "far island": [(631., -180., 6.4, -8.), (637., -178.4, 5., -8.1)],
          "ledge": [(330., -201.8, 1.6, -9.5), (334., -200., 1.6, -9.5)], "second ledge": [(384., -180., 1.8, -9.5), (392., -175.6, 1.8, -9.5), (401., -174.4, 1.8, -9.5)], "third ledge": [(379., -151., 1.8, -9.5), (388., -144.6, 1.8, -9.5), (400., -145., 1.8, -9.5)]}
CURRENT = {0: 95., 1: 95., 2: 95., 3: 95., 4: 80., 5: 70., 6: 95., 7: 70., 8: 40., 9: 18., 10: 12., 11: 14., 12: 24., 13: 40.}   # how fast it runs along each length of SPINE, cm a second
sm = lambda t: (lambda q: q * q * (3 - 2 * q))(min(1., max(0., t)))


def nearest(x, y, path):
    """(how far off a path, which length of it, how far along that) for a place."""
    best = None
    for i, (a, b) in enumerate(zip(path, path[1:] or path)):
        dx, dy = b[0] - a[0], b[1] - a[1]; L = dx * dx + dy * dy; t = min(1., max(0., ((x - a[0]) * dx + (y - a[1]) * dy) / L)) if L else 0.; d = math.hypot(x - a[0] - dx * t, y - a[1] - dy * t)
        if best is None or d < best[0]: best = d, i, t
    return best
def between(path, i, t, k): a, b = path[i], path[min(i + 1, len(path) - 1)]; return a[k] + (b[k] - a[k]) * t
def inside(x, y):
    """How far in from the foot of its wall a place is, and how high the roof is there over the blood at the middle. Less than nothing is rock."""
    best = (-1e9, 0.)
    for i, (a, b) in enumerate(zip(SPINE, SPINE[1:])):
        dx, dy = b[0] - a[0], b[1] - a[1]; t = min(1., max(0., ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy))); e = t * t * (3 - 2 * t); w = a[2] + (b[2] - a[2]) * e; best = max(best, (w - math.hypot(x - a[0] - dx * t, y - a[1] - dy * t), a[3] + (b[3] - a[3]) * e, w))
    return best
def wall(x, y): return inside(x, y)[0] + 1.3 * N(V((x / 9., y / 9., 3.))) + .6 * N(V((x / 3.4, y / 3.4, 8.)))
_mouths = []
def mouths():
    """Where each broken end is: its name, the middle of its floor, which way is out into the lake, half its width, its height."""
    if not _mouths:
        import ways_kit as W
        for n, (a, b) in GAPS.items():
            for s, q, side in ((a, 1, "north"), (b, -1, "south")): c, wide, high, d = W.WAYS[n].at(s); _mouths.append((n + " " + side, V((c.x, c.y, c.z - 8.)), V((d.x, d.y, 0)).normalized() * q, wide, high))
        import infirmary as I
        for k, q, side in ((LINE[0], 1, "north"), (LINE[-1], -1, "south")): x, y, h = I.on_line(k, 0, -4. * q); t = math.radians(h); _mouths.append(("Line " + side, V((x, y, -8.)), V((math.cos(t), math.sin(t), 0)) * q, 3.85, 5.25))
    return _mouths
_paths = []
def paths():
    """SHOALS, and a way down from each mouth to the ford across to the other."""
    if not _paths:
        M = {m[0]: m for m in mouths()}; _paths.extend(SHOALS.values())
        for n in ("Post", "Cut", "Dead", "Line"):
            (_, a, u, w, _), (_, b, v, _, _) = M[n + " north"], M[n + " south"]; w = min(w, 2.6) + .5; A, B = a + u * (3.5 if n != "Cut" else 2.), b + v * (3.5 if n != "Cut" else 2.); C, D = A + (B - A) * .22, B + (A - B) * .22
            _paths.append([(a.x - u.x * 2, a.y - u.y * 2, w, a.z - .07), (A.x, A.y, w, a.z - .12), (C.x, C.y, w, FORD), (D.x, D.y, w, FORD), (B.x, B.y, w, b.z - .12), (b.x - v.x * 2, b.y - v.y * 2, w, b.z - .07)])
        for n, to in (("Cleft north", (480., -177.)), ("Cleft south", (508., -235.))):
            _, a, u, w, _ = M[n]; A = a + u * 2.5; z = SHOALS["first ford" if "north" in n else "south shore"][0 if "north" in n else -1][3]; _paths.append([(a.x - u.x * 2, a.y - u.y * 2, w + .5, a.z - .07), (A.x, A.y, w + .5, a.z - .12), (*to, 2.6, z)])
        for n, to in (("Line north", SHOALS["north shore"][0]), ("Line south", SHOALS["south shore"][0]), ("Dead north", SHOALS["north-east shore"][-1]), ("Dead south", SHOALS["south-east shore"][-1])): _, a, u, w, _ = M[n]; A = a + u * 2.5; _paths.append([(A.x, A.y, 2.4, a.z - .12), to])
        _paths.append([(480., -177., 2.4, -8.5), SHOALS["north-east shore"][0]]); _paths.append([SHOALS["south shore"][-1], SHOALS["south-east shore"][0]])
    return _paths
def ground(x, y):
    """How high the bottom is."""
    z = BED + .5 * N(V((x / 7., y / 7., 1.)))
    for path in paths():
        d, i, t = nearest(x, y, path); out = d - between(path, i, t, 2) - .5 * N(V((x / 3., y / 3., 5.))); top = between(path, i, t, 3)
        if out > 14.: continue
        slope = .42; far = max(0., (top - LIP) / slope); z = max(z, top if out <= 0 else top - out * slope if out < far else LIP - (out - far) * 3.2)
    return z + (.05 * N(V((x / 1.3, y / 1.3, 2.))) if z > LIP else 0.)

def washed(x, y, more=3.):
    """Whether a place is in it, or so near that another district's ground must stop short of it (terraces_kit.py, infirmary_kit.py)."""
    return inside(x, y)[0] > -more
def length_at(x, y):
    """Which length of SPINE a place belongs to."""
    return max(range(len(SPINE) - 1), key=lambda i: (lambda q: between(SPINE, i, q[2], 2) - q[0])(nearest(x, y, SPINE[i:i + 2])))
def origin(i): a, b = SPINE[i], SPINE[i + 1]; return V(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, TOP))
FINE, STEP, SHEET = 1., .5, 3.                     # how wide the squares of its walls, its bottom and its blood are


def hollow():
    """Its walls and roof: (places, squares of them, the length of SPINE each square is in, and how much of each place is flesh). Worked out as how far into the open air every
    point of a grid is, so that the mouths of the ways run into the walls without a join."""
    import numpy as np
    X, Y, Z = (np.arange(a, b + .01, FINE) for a, b in ((268., 664.), (-246., -132.), (-15., 23.))); air = np.full((len(X), len(Y), len(Z)), -9., np.float32); u = (Z - TOP - .6)
    for i, x in enumerate(X):
        for j, y in enumerate(Y):
            d, high, wide = inside(x, y)
            if d < -4.: continue
            e = d + 1.3 * N(V((x / 9., y / 9., 3.))) + .6 * N(V((x / 3.4, y / 3.4, 8.)))
            for k, z in enumerate(Z):
                h = u[k] / (high * (1 + .16 * N(V((x / 11., y / 11., 20.)))))
                if h > 1.5: break
                f = e - wide * .8 * (1 - math.sqrt(1 - h * h)) if 0 < h < 1 else e - wide * .8 - (h - 1) * high if h >= 1 else e
                if abs(f) < 4.: q = V((x, y, z)); f += (1.1 * N(q / 5.) + .9 * abs(N(q / 2.6 + V((9, 0, 0)))) - .3) * (.4 + .6 * sm((z - TOP) / 3.))
                air[i, j, k] = max(-9., min(9., f))
    for _, a, d, wide, high in mouths():
        for i in np.nonzero(abs(X - a.x) < 16)[0]:
            for j in np.nonzero(abs(Y - a.y) < 16)[0]:
                s = (X[i] - a.x) * d.x + (Y[j] - a.y) * d.y; v = abs((X[i] - a.x) * d.y - (Y[j] - a.y) * d.x)
                if not -2 < s < 12 or v > wide + 4: continue
                for k, z in enumerate(Z):
                    h = z - a.z; r = math.hypot(v / (wide + 1.3), max(0., h - high * .45) / (high * .55 + 1.3)); g = min((1 - r) * (wide + 1.3), s + .9, 11. - s); air[i, j, k] = max(air[i, j, k], g)
    n = air.shape; on = air > 0; at, places = {}, []
    near = on[:-1, :-1, :-1].astype(int) + on[1:, :-1, :-1] + on[:-1, 1:, :-1] + on[1:, 1:, :-1] + on[:-1, :-1, 1:] + on[1:, :-1, 1:] + on[:-1, 1:, 1:] + on[1:, 1:, 1:]
    C = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]; E = [(p, q) for p in range(8) for q in range(p + 1, 8) if sum(x != y for x, y in zip(C[p], C[q])) == 1]
    for i, j, k in zip(*np.nonzero((near > 0) & (near < 8))):
        v = [float(air[i + a, j + b, k + c]) for a, b, c in C]; m = [[C[p][t] + (C[q][t] - C[p][t]) * v[p] / (v[p] - v[q]) for t in range(3)] for p, q in E if (v[p] > 0) != (v[q] > 0)]
        w = [sum(e[t] for e in m) / len(m) for t in range(3)]; at[i, j, k] = len(places); places.append(V((X[i] + w[0] * FINE, Y[j] + w[1] * FINE, Z[k] + w[2] * FINE)))
    squares = []; MO = mouths()
    for t in range(3):
        b, c = [q for q in range(3) if q != t]; hi = [slice(None)] * 3; lo = list(hi); hi[t], lo[t] = slice(1, None), slice(None, -1)
        for p in zip(*np.nonzero(on[tuple(hi)] != on[tuple(lo)])):
            if p[b] == 0 or p[c] == 0 or p[b] == n[b] - 1 or p[c] == n[c] - 1: continue
            q = []
            for db, dc in ((-1, -1), (0, -1), (0, 0), (-1, 0)): g = list(map(int, p)); g[b] += db; g[c] += dc; q.append(at.get(tuple(g)))
            if None in q: continue
            way = V((0, 0, 0)); way[t] = 1. if on[tuple(x + (y == t) for y, x in enumerate(p))] else -1.   # towards the air
            a = [places[x] for x in q]
            if (a[2] - a[0]).cross(a[3] - a[1]).dot(way) < 0: q.reverse()
            c_ = sum(a, V((0, 0, 0))) / 4
            if not any(-12 < (s_ := (c_ - m[1]).xy.dot(m[2].xy)) < -.1 and abs((c_.x - m[1].x) * m[2].y - (c_.y - m[1].y) * m[2].x) < m[3] + (1.25 if s_ > -2.2 else .3) and c_.z < m[1].z + m[4] + 1.25 for m in MO): squares.append(q)   # (what would shut the mouths of the ways again)
    flesh = [sm((.50 + .75 * N(w / 6.) + .3 * N(w / 2.) + .35 * (1 - sm((w.x - 290) / 130.)) + .25 * sm((3. - (w.z - TOP)) / 3.) - .36) / .4) for w in places]
    return places, squares, [length_at(*(sum((places[i] for i in q), V((0, 0, 0))) / len(q)).xy) for q in squares], flesh
_skin = []
def skin(): _skin.append(hollow()) if not _skin else None; return _skin[0]
_tree = []
def rock():
    """The same, to feel for the walls with."""
    from mathutils.bvhtree import BVHTree
    _tree.append(BVHTree.FromPolygons(skin()[0], skin()[1])) if not _tree else None; return _tree[0]


def add(k):
    piece = k.piece; flat = k.built["flat"]; cos, sin, pi = math.cos, math.sin, math.pi
    def rock_face(p, q, o, shade, raw):
        d = (q[1] - q[0]).cross(q[2] - q[0]); ax = max(range(3), key=lambda i: abs(d[i])); p.v += [v - o for v in q]; n = len(p.v); p.f.append(tuple(range(n - len(q), n))); p.m.append("MineRock"); p.sm.append(True)
        p.c.append(list(zip(shade, raw))); p.uv.append([(v[(ax + 1) % 3] / 3.5, v[(ax + 2) % 3] / 3.5) for v in q])
    def walls(p, i):
        """Length i of its walls and roof, seen from inside."""
        places, squares, which, flesh = skin(); o = origin(i)
        tone = lambda w: (.48 + .42 * sm(.5 + .9 * N(w / 2.2))) * (.34 + .66 * sm((w.z - TOP - .15) / .8)) * (1 - .35 * sm((w.z - TOP - 5) / 12.))   # dark where the blood has stood
        for q, j in zip(squares, which):
            if j == i: w = [places[t] for t in q]; rock_face(p, w, o, [tone(v) for v in w], [flesh[t] for t in q])
    def bottom(p, i):
        """Length i of its bottom: the shores, the fords and the deep. You walk on this."""
        o = origin(i); a, b = SPINE[i], SPINE[i + 1]; w = max(a[2], b[2]) + 5; x0, x1, y0, y1 = (math.floor(min(a[0], b[0]) - w), math.ceil(max(a[0], b[0]) + w), math.floor(min(a[1], b[1]) - w), math.ceil(max(a[1], b[1]) + w)); h = {}
        M = [m for m in mouths() if math.dist(m[1].xy, o.xy) < w + 40]
        def at(u, v):
            if (u, v) not in h: x, y = x0 + u * STEP, y0 + v * STEP; h[u, v] = V((x, y, ground(x, y)))
            return h[u, v]
        def here(x, y): return inside(x, y)[0] > -2.6 or any(-1.6 < (x - m[1].x) * m[2].x + (y - m[1].y) * m[2].y < 8 and abs((x - m[1].x) * m[2].y - (y - m[1].y) * m[2].x) < m[3] + 2.4 for m in M)
        for u in range(round((x1 - x0) / STEP)):
            for v in range(round((y1 - y0) / STEP)):
                x, y = x0 + (u + .5) * STEP, y0 + (v + .5) * STEP
                if not here(x, y) or length_at(x, y) != i: continue
                q = [at(u, v), at(u + 1, v), at(u + 1, v + 1), at(u, v + 1)]; rock_face(p, q, o, [(.42 + .4 * sm(.5 + N(c / 1.7))) * (.45 + .55 * sm((c.z - TOP) / .5)) for c in q], [sm(.45 + .8 * N(c / 4.) + .5 * sm((TOP + .25 - c.z) / .5) - .15) for c in q])
    def blood(p, i):
        """Length i of the blood itself. Nothing to bump into."""
        o = origin(i); a, b = SPINE[i], SPINE[i + 1]; w = max(a[2], b[2]) + 4; S = SHEET
        for u in range(math.floor((min(a[0], b[0]) - w) / S), math.ceil((max(a[0], b[0]) + w) / S)):
            for v in range(math.floor((min(a[1], b[1]) - w) / S), math.ceil((max(a[1], b[1]) + w) / S)):
                x, y = (u + .5) * S, (v + .5) * S
                if washed(x, y, 3.6) and length_at(x, y) == i: p.face([(u * S - o.x, v * S - o.y, 0), ((u + 1) * S - o.x, v * S - o.y, 0), ((u + 1) * S - o.x, (v + 1) * S - o.y, 0), (u * S - o.x, (v + 1) * S - o.y, 0)], "BloodWater", 1, both=False)
    for i in range(len(SPINE) - 1):
        for name, make, doc in (("Bl_Rock", walls, "The Bloodmere's walls and roof"), ("Bl_Bed", bottom, "The Bloodmere's shores and bottom"), ("Bl_Blood", blood, "The blood")):
            def fn(p, make=make, i=i): make(p, i)
            fn.__name__ = f"{name}_{i + 1}"; fn.__doc__ = f"{doc}, length {i + 1}. Origin on the blood, half way along it."; piece(fn)
    def cast(a, d, far=60.): h = rock().ray_cast(V(a), V(d).normalized(), far); return h[0], h[1]
    @piece
    def Bl_Mouths(p):
        """Broken masonry and rock round the end of every way it washed out. Origin where the blood stands, in the middle of the lake."""
        o = origin(9); r = p.rnd; u = V((0, 0, 1))
        for name, a, d, wide, high in mouths():
            e = V((-d.y, d.x, 0)); m = 20; line = name.startswith("Line"); t = max(1.3, high - min(wide, 1.35) * .85) if not line else 1.4; mat = "MossStone" if line or name.startswith(("Post", "Dead")) else "CaveRock"
            ring = [e * wide - u * .5] + [e * (wide * cos(pi * j / m)) + u * (t + (high - t) * sin(pi * j / m)) for j in range(m + 1)] + [-e * wide - u * .5]; mid = u * high * .42
            tears = [(0., .0), (.45, .28), (1.2, .1), (2.9, -.9)]   # how far out from the edge, and how far towards the blood
            rows = [[a + v + (v - mid).normalized() * out + d * (on + (.34 * N(V((j * .7, out * 2, a.x))) if out else 0)) - o for j, v in enumerate(ring)] for out, on in tears]
            for n, (A, B) in enumerate(zip(rows, rows[1:])):
                for j in range(len(A) - 1): p.face([A[j], A[j + 1], B[j + 1], B[j]], mat if n < 2 else "CaveRock", .55 if n < 2 else .35, n == 2, out=a - o + mid - d * 9, both=False)
            sleeve = [[a + v + (v - mid).normalized() * .36 + d * on - o for v in ring] for on in (.04, -.5, -1.9)]   # behind the join, so that nothing shows through it
            for A, B in zip(sleeve, sleeve[1:]):
                for j in range(len(A) - 1): p.face([A[j], A[j + 1], B[j + 1], B[j]], mat, .3, both=True)
            p.box(a - d * .1 - u * .28 - o, (.34, 2 * wide + .8, .52), "Stone" if mat == "MossStone" else "CaveRock", (0, 0, math.degrees(math.atan2(d.y, d.x))), .02, shade=.42)   # and a sill where its floor stops
            if mat == "MossStone":  # stones that hang on round the edge
                for j in range(1, len(ring) - 1, 1):
                    if r.random() < .7: v = ring[j]; q = a + v + (v - mid).normalized() * r.uniform(.1, .5) + d * r.uniform(.1, .5) - o; p.box(q, (r.uniform(.3, .6), r.uniform(.3, .6), r.uniform(.22, .36)), "Brick" if r.random() < .5 else "Stone", (r.uniform(-25, 25), r.uniform(-25, 25), r.uniform(0, 90)), .02, shade=r.uniform(.4, .8), wob=.02)
    @piece
    def Bl_Ribs(p):
        """What holds the lake's roof up: ribs of the beast, out of the blood on both sides and up over the middle. Origin as Bl_Mouths."""
        o = origin(9); r = p.rnd
        for i, (x, y, turn) in enumerate(((484, -193, 62), (499, -197, 74), (516, -198, 84), (535, -198.7, 90), (554, -199.4, 88), (575, -195.4, 78), (596, -190.5, 76), (616, -185, 72))):
            t = math.radians(turn); d = V((cos(t), sin(t), 0)); c = V((x, y, 0))
            for q in (-1, 1):
                hits = [cast(c + V((0, 0, TOP + 1.3)), d * q * cos(a) + V((0, 0, sin(a))))[0] for a in (pi / 2 * (j / 16) for j in range(17 if (i, q) not in ((2, 1), (4, -1), (6, 1)) else 10))]
                if None in hits[:9]: continue
                mid = c + V((0, 0, TOP + 1.3)); hits = [h for h in hits if h]
                pts = [hits[0] + V((0, 0, -4.5)) - d * q * .1, hits[0] + V((0, 0, -2.)) - d * q * .5] + [h + (mid - h).normalized() * (.34 + .16 * N(V((j * .5, i, q)))) for j, h in enumerate(hits)]   # it lies along the wall the whole way, half grown over
                pts = [(pts[max(0, j - 1)] + pts[j] * 2 + pts[min(len(pts) - 1, j + 1)]) / 4 - o for j in range(len(pts))]; line = k.curve(pts, .6); m = len(line) - 1
                p.tube(line, [(.8 if i in (0, 7) else 1.25) * (.92 - .5 * (j / m)) * (1 + .22 * N(V((j * .35, i, q * 3)))) * (1. if len(hits) > 10 or j < m - 2 else .35 + .3 * (m - j)) for j in range(m + 1)], "CaveBone", 14, .6)
    @piece
    def Bl_Veins(p):
        """Cords as thick as a man over its walls and roof, going the way the blood goes. Origin as Bl_Mouths."""
        o = origin(9); r = p.rnd
        for i in range(64):
            s = r.uniform(0, len(SPINE) - 1.5) if i < 30 else r.uniform(8, 13); n = int(s); f = s - n; c = V((between(SPINE, n, f, 0), between(SPINE, n, f, 1), TOP + 1.5)); a = r.uniform(.12, pi - .12); q = []; w = r.uniform(.09, .34)
            for _ in range(r.randint(9, 22)):
                n = min(len(SPINE) - 2, int(s)); f = s - n; c = V((between(SPINE, n, f, 0), between(SPINE, n, f, 1), TOP + 1.5)); d = V((SPINE[n + 1][0] - SPINE[n][0], SPINE[n + 1][1] - SPINE[n][1], 0)); L = d.length; d.normalize(); e = V((-d.y, d.x, 0))
                h, nm = cast(c, e * cos(a) + V((0, 0, sin(a))))
                if h and (not q or (h - o - q[-1]).length < 5.): q.append(h - o + (c - h).normalized() * w * .3)
                elif q: break
                s += 1.7 / L; a = min(pi - .08, max(.08, a + .16 * N(V((i, s * 5, 0)))))
                if s > len(SPINE) - 1.2: break
            if len(q) > 4: k.cord(p, q, [w * .25] + [w] * 3 + [w * .2], "HeartFlesh", 10, .22, .35)
    @piece
    def Bl_Source(p):
        """Where it comes from: a wound in the beast's side, and the blood pouring out of it. Origin on the blood at the foot of it, looking along +X."""
        r = p.rnd
        for j in range(5):  # sheets of it, one in front of another
            w, h = 2.9 - j * .42, 3.9 - j * .55; n, m = 14, 12; g = [[V((.15 + j * .28 + 1.1 * (1 - v / m) ** 2 + .18 * N(V((u * .6, v * .25, j * 9))), w * (u / n * 2 - 1) * (.72 + .28 * v / m * 0 + .28 * (1 - v / m)), -.3 + (h + .3) * v / m)) for u in range(n + 1)] for v in range(m + 1)]
            for v in range(m): [p.face([g[v][u], g[v][u + 1], g[v + 1][u + 1], g[v + 1][u]], "OozeBlood", .9, True, [(z / m * 3., y / n * 2.) for z, y in ((v, u), (v, u + 1), (v + 1, u + 1), (v + 1, u))], out=(-9, 0, 2), both=False) for u in range(n)]
        for j in range(11): a = pi * j / 10; c = V((.2, cos(a) * 3.3, .2 + sin(a) * 4.2)); k.cord(p, [c + V((-1.6, cos(a) * 1.1, sin(a) * .9)), c, c + V((.9, -cos(a) * .5, -sin(a) * .5 - .2)), c + V((1.3, -cos(a) * .8, -1.3 - sin(a)))], [.5, .42, .28, .05], "HeartFlesh", 12, .3, .35)
    @piece
    def Bl_Pier(p):
        """What is left of one of the railway's brick piers, 2.6 m by 2, its top broken off at 2.4 m. Origin where the blood stands."""
        r = p.rnd; p.box((0, 0, -1.9), (2.6, 2., 4.2), "Brick", bev=.02, shade=.5); p.box((0, 0, .25), (2.9, 2.3, .3), "Stone", bev=.04, shade=.5)
        for j in range(6): z = .4 + j * .36; f = 1 - .09 * j; p.box((r.uniform(-.2, .2) * j / 3, r.uniform(-.1, .1) * j / 3, z + .18), (2.5 * f, 1.9 * f, .37), "Brick", (0, 0, r.uniform(-3, 3)), .02, shade=r.uniform(.5, .75), wob=.05)
    @piece
    def Bl_Rails(p):
        """The railway's last two rails, hanging out over nothing with the sleepers still on them. 6 m along X, from the broken end at X = 0. Origin on the floor of the tunnel."""
        r = p.rnd; drop = lambda x: .09 - .16 * max(0., x - .6) ** 1.6
        for q in (-.72, .72): p.tube([(x, q + .05 * sin(x * 1.3) * q, drop(x) * (1 if q > 0 else .62)) for x in (i * .3 for i in range(21 if q > 0 else 15))], .05, "Iron", 7, .7)
        for i in range(5): x = .4 + i * .74; p.box((x, 0, (drop(x) + drop(x) * .62) / 2 - .09), (.24, 2.4, .13), "Planks", (6 * i, 14 * i * .6, r.uniform(-4, 4)), .012, shade=r.uniform(.3, .5))
    @piece
    def Bl_Jetty(p):
        """A landing stage somebody put together out of doors and sleepers. 5 m along X from the shore, 1.7 wide. Origin on the shore, .5 m over the blood."""
        r = p.rnd
        for i in range(19): p.box((.13 + i * .265, r.uniform(-.05, .05), .03 + r.uniform(-.008, .008)), (.24, 1.7 + r.uniform(-.1, .1), .05), "Planks", (r.uniform(-1, 1), 0, r.uniform(-2, 2)), .006, shade=r.uniform(.4, .8))
        for q in (-.62, .62): p.beam((0, q, -.06), (5., q, -.06), .12, "Planks", .12, shade=.5); [p.beam((x, q * 1.25, -2.4), (x, q * 1.2, .5 + r.uniform(0, .5)), .15, "Planks", .15, shade=.45) for x in (1.6, 3.3, 4.85)]
    @piece
    def Bl_Scum(p):
        """A skin of clotted blood on the surface, in rags. 5 m across, and nothing to bump into."""
        r = p.rnd
        for j in range(9):
            a, d = r.uniform(0, 6.3), r.uniform(0, 1.9); c = V((d * cos(a), d * sin(a), .012 + j * .002)); R_ = r.uniform(.3, .95); n = 14; ring = [c + V((cos(2 * pi * i / n), sin(2 * pi * i / n), 0)) * R_ * (.7 + .6 * N(V((cos(2 * pi * i / n) * 1.5, sin(2 * pi * i / n) * 1.5, j)))) for i in range(n)]
            for i in range(n): p.face([c + V((0, 0, .02)), ring[i], ring[(i + 1) % n]], "Gut", r.uniform(.12, .3), True, both=False)


if __name__ == "__main__":   # how much of each way is inside it, to set GAPS by
    import ways_kit as W
    for n, w in W.WAYS.items():
        s = [i * .5 for i in range(int(w.long * 2)) if (lambda c: inside(c.x, c.y)[0] > 0)(w.at(i * .5)[0])]; print(n, round(w.long, 1), (s[0], s[-1]) if s else None)
