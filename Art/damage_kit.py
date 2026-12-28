"""Real broken brickwork, set on to brick walls: holes with crooked stumps of brick round them, cracks that climb the joints with the bricks beside them pushed out, and walls
that have shed bricks on to the floor. The walls themselves aren't cut: the middle of a hole is a dark sheet just off the wall, and what stands out round it makes it look deep.
kit.py adds these to its own. Each piece's origin is on the face of the wall, with the wall behind it (+Y) and up +Z; for those that reach the floor it is at the floor.
  python3 Art/damage_kit.py        finds places for them and writes Art/scars.tsv, which the layouts read. Run it when walls have moved, then lay the maps out again"""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
LONG, HIGH = .228, .076                                 # a brick and its joint, metres
#        piece          on what, how wide and high it must be clear, how high its middle may be over the floor (None: it stands on it), how often
SCARS = {"Break_Small": ("Brick", (.9, .6), (.7, 2.6), 3), "Break_Wide": ("Brick", (1.7, .95), (1.0, 2.6), 2), "Break_Tall": ("Brick", (1.0, 1.3), (1.1, 2.4), 2), "Break_Crack": ("Brick", (1.5, 2.3), (1.5, 2.2), 3),
         "Break_Low": ("Brick", (1.7, .8), None, 3), "Break_Foot": ("Brick", (1.2, .6), None, 2)}
SPLIT = {f"Break_Split{n}_{i}": (n, (1.0, 2.5), (1.35, 2.3), 1) for n in ("Ashlar", "MossStone", "GreatStone") for i in "AB"}
TIES = {"Break_Tie_S": ("Brick", (.75, .9), (3.0, 4.6), 2), "Break_Tie_X": ("Brick", (.75, .75), (3.0, 4.6), 2), "Break_Tie_O": ("Brick", (.6, .6), (3.0, 4.6), 1)}
RUBBLE = {"Break_Rubble_A": ("Brick", (1.6, .5), None, 1), "Break_Rubble_B": ("Brick", (2.1, .5), None, 1)}
FLOORS = {"Break_Setts_A": ("Cobble", (1.7, 1.7), None, 1), "Break_Setts_B": ("Cobble", (1.3, 1.3), None, 1)}
ROOMS = {"Break_Ceiling_A": ("Planks", (2.3, 1.6), None, 1), "Break_Ceiling_B": ("Planks", (1.8, 1.4), None, 1)}
#        which, which way the surface looks, how many metres between them, how many at the most on each map
KINDS = [(SCARS, 0, 6.5, {"lantern_row": 190, "surface": 24}), (SPLIT, 0, 9., {"lantern_row": 70, "surface": 6}), (TIES, 0, 7., {"lantern_row": 60, "surface": 14}), (RUBBLE, 0, 9., {"lantern_row": 60, "surface": 6}),
         (FLOORS, 1, 11., {"lantern_row": 70, "surface": 10}), (ROOMS, -1, 7., {"lantern_row": 40, "surface": 4})]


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

    CUT = {"Ashlar": .95, "MossStone": .8, "GreatStone": .9}
    def split(p, mat):
        """A wall of cut stone that has moved: a crack from top to bottom, wider in the middle, with the stone on each side of it spalled and one side a little proud."""
        r, V = p.rnd, k.V; n = 26; x, way = r.uniform(-.2, .2), 1; mid = []
        for i in range(n + 1):
            t = i / n; mid.append((x, -1.15 + 2.3 * t, (.004 + .030 * math.sin(math.pi * t) ** 1.3) * r.uniform(.6, 1.35)))
            if i % 6 in (0, 1): x += r.uniform(.05, .11) * way        # along a bed joint
            else: x += r.uniform(-.022, .022)
            if i % 6 == 1 and (r.random() < .45 or abs(x) > .3): way = -1 if x > 0 else 1
        for (a, z, g), (b, y, h) in zip(mid, mid[1:]): p.face([(a - g, -.003, z), (a + g, -.003, z), (b + h, -.003, y), (b - h, -.003, y)], mat, .07, out=(a, 5, z))
        for side in (-1, 1):                                        # flakes lifted along it, thick at the crack and gone at their far edge
            for (a, z, g), (b, y, h) in zip(mid, mid[1:]):
                if r.random() < .25: continue
                far = r.uniform(.03, .13); up = r.uniform(.006, .022) * (1.3 if side > 0 else .7); q = [(a + side * g, -up, z), (a + side * (g + far), -.0015, z + r.uniform(-.02, .02)), (b + side * (h + far * r.uniform(.6, 1.1)), -.0015, y), (b + side * h, -up, y)]
                p.face(q, mat, CUT[mat] * r.uniform(.75, 1.1), out=((a + b) / 2, 5, (z + y) / 2)); p.face([q[0], q[3], (q[3][0], .002, q[3][2]), (q[0][0], .002, q[0][2])], mat, .35, out=(a + side * .2, 0, z))
        for _ in range(5):                                          # and bits of it on the ledge of the crack
            a, z, g = r.choice(mid); w = r.uniform(.03, .08); p.box((a + r.choice((-1, 1)) * (g + w * .5), -.006, z), (w, .03, w * r.uniform(.6, 1.4)), mat, rot=(r.uniform(-9, 9), r.uniform(-30, 30), r.uniform(-9, 9)), bev=.004, shade=r.uniform(.5, .9), wob=.006)
    for mat in CUT:
        for i in "AB":
            def make(p, mat=mat): split(p, mat)
            make.__name__ = f"Break_Split{mat}_{i}"; piece(make)

    def bolt(p):
        """The end of the iron rod that goes right through the house, and the nut on it."""
        p.tube([(0, .02, 0), (0, -.10, 0)], .019, "Iron", 8); p.tube([(0, -.045, 0), (0, -.078, 0)], .042, "Iron", 6)
    def strap(p, pts, wide=.075, thick=.03):
        for a, b in zip(pts, pts[1:]): p.beam(k.V((a[0], -.028, a[1])), k.V((b[0], -.028, b[1])), thick, "Iron", h=wide)
    @piece
    def Break_Tie_S(p): bolt(p); a = [(.19 * math.sin(t * .82 * math.pi), .36 * t) for t in [i / 7 for i in range(-7, 8)]]; p.tube([(x, -.028, z) for x, z in a], .030, "Iron", 8)
    @piece
    def Break_Tie_X(p): bolt(p); [strap(p, [(-.27 * s, -.27), (.27 * s, .27)], thick=.026 + .008 * (s > 0)) for s in (-1, 1)]
    @piece
    def Break_Tie_O(p): bolt(p); p.tube([(0, .004, 0), (0, -.022, 0), (0, -.040, 0)], [.215, .21, .10], "Iron", 24)

    def rubble(p, wide, high):
        """Bricks, stone and mortar that have slid down against the foot of a wall and been left."""
        r = p.rnd; V = k.V; N = k.mathutils.noise.noise; seed = r.random() * 50; nx, ny = 12, 5
        def at(i, j): u, v = i / nx * 2 - 1, j / ny; return V((u * wide / 2 * (1 - .25 * v), .01 - v * .62 * (1 - .55 * u * u) - .02, max(-.01, high * (1 - abs(u) ** 2.2) * (1 - v) ** 1.5 * (.8 + .45 * N(V((u * 3 + seed, v * 3, 0)))) - .008 * (v > .9))))
        for i in range(nx):
            for j in range(ny): p.face([at(i, j), at(i, j + 1), at(i + 1, j + 1), at(i + 1, j)], "Earth", r.uniform(.55, .7), True, out=(0, .5, -3))
        for _ in range(int(wide * 17)):
            i, j = r.uniform(.6, nx - .6), abs(r.gauss(0, 2.2)) % (ny + .8); q = at(i, min(j, ny)); q.y -= max(0, j - ny) * .15; q.z = max(q.z, 0) + .018; whole = r.choice((1, 1, .6, .45)); m = "Brick" if r.random() < .82 else "Stone"
            p.box(q, (LONG * whole, .105, .068), m, rot=(r.uniform(-28, 28), r.uniform(-28, 28), r.uniform(0, 180)), bev=.01, shade=r.uniform(.45, 1.), wob=.012)
        for _ in range(int(wide * 22)): q = at(r.uniform(0, nx), r.uniform(1, ny)); s = r.uniform(.018, .05); p.box((q.x * 1.1, q.y - r.uniform(0, .12), max(q.z, 0) + s * .3), (s * 1.5, s, s * .8), r.choice(("Brick", "Stone")), rot=(r.uniform(-20, 20), r.uniform(-20, 20), r.uniform(0, 180)), bev=.004, shade=r.uniform(.4, .95), wob=s * .2)
    @piece
    def Break_Rubble_A(p): rubble(p, 1.5, .21)
    @piece
    def Break_Rubble_B(p): rubble(p, 2.0, .26)

    def setts(p, R):
        """Where a street has given way: a muddy hollow with a ragged edge, the rows of setts beside it tipped and heaved, a few gone astray. Nothing stands higher than 7 cm."""
        r, V, N = p.rnd, k.V, k.mathutils.noise.noise; seed = r.random() * 50; W, D = .19, .125; n = 28; long = r.uniform(1.15, 1.45)
        def out_of(x, y): a = math.atan2(y, x); return math.hypot(x / long, y * long) / R + .55 * N(V((math.cos(a) * 1.5 + seed, math.sin(a) * 1.5, 0))) + .2 * N(V((x * 5 + seed, y * 5, 3)))
        def rim(a, f):
            t = .1
            while t < 3 * R and out_of(math.cos(a) * t, math.sin(a) * t) < f: t += .03
            return V((math.cos(a) * t, math.sin(a) * t, .003))
        ring = [(rim(a, .4), rim(a, .82)) for a in (2 * math.pi * i / n for i in range(n))]
        for (a, c), (b, d) in zip(ring, ring[1:] + ring[:1]): p.face([V((0, 0, .004)), a, b], "Earth", .40, True, out=(0, 0, -3)); p.face([a, b, d, c], "Earth", .52, True, out=(0, 0, -3))
        m = int(2.6 * R / D)
        for j in range(-m, m + 1):
            for i in range(-m, m + 1):
                x, y = (i + .5 * (j % 2)) * W, j * D; g = out_of(x, y)
                if not .60 < g < 1.12 or r.random() < (.45 if g < .72 else .12 if g < .95 else .6): continue
                sunk = g < .72; tip = 15 if sunk else 8 if g < .95 else 3; p.box((x + r.uniform(-.012, .012), y + r.uniform(-.01, .01), r.uniform(-.030, -.008) if sunk else r.uniform(-.022, .012)), (W - r.uniform(.02, .05), D - r.uniform(.015, .03), .07), "Stone", rot=(r.uniform(-tip, tip), r.uniform(-tip, tip), r.uniform(-1, 1) * tip), bev=.016, shade=r.uniform(.42, .72), wob=.009)
        for _ in range(int(6 * R)): q = rim(r.uniform(0, 6.3), r.uniform(.2, 1.3)); p.box((q.x, q.y, .026), (r.uniform(.11, .17), r.uniform(.08, .11), .072), "Stone", rot=(r.uniform(-22, 22), r.uniform(-14, 14), r.uniform(0, 180)), bev=.016, shade=r.uniform(.45, .75), wob=.008)
    @piece
    def Break_Setts_A(p): setts(p, .78)
    @piece
    def Break_Setts_B(p): setts(p, .56)

    def fallen(p, wide, deep):
        """A boarded ceiling that has let go: the dark over it, the joists still across, ends of boards hanging. The ceiling is at the origin and the room is under it (-Z). Boards run along X."""
        r = p.rnd; N = k.mathutils.noise.noise; W = .15; n = int(deep / W / 2) + 1; seed = r.random() * 50
        for j in range(-n, n + 1):
            y = j * W; f = 1 - (abs(y) / (deep / 2)) ** 2
            if f <= .02: continue
            a, b = (s * wide / 2 * f ** .5 * (.72 + .5 * abs(N(k.V((j * .7 + seed, s * 3, 0))))) for s in (-1, 1)); p.face([(a, y - W / 2, -.004), (b, y - W / 2, -.004), (b, y + W / 2, -.004), (a, y + W / 2, -.004)], "Planks", .05, out=(0, y, 5))
            for e, s in ((a, 1), (b, -1)):                          # what is left of each board, sprung and snapped
                L = r.uniform(.06, .20); drop = r.uniform(3, 14)
                if r.random() < .28: L, drop = r.uniform(.3, .6), r.uniform(32, 72)
                c, q = math.cos(math.radians(drop)), math.sin(math.radians(drop))
                p.box((e + s * L * c / 2, y + r.uniform(-.008, .008), -.013 - L * q / 2), (L, W - .012, .018), "Planks", rot=(r.uniform(-4, 4), s * drop, r.uniform(-2, 2)), shade=r.uniform(.5, .95), bev=.003, wob=.006)
                for _ in range(2): l = r.uniform(.05, .15); p.box((e + s * (L * c + l * c / 2), y + r.uniform(-.055, .055), -.013 - L * q - l * q / 2), (l, r.uniform(.012, .03), .010), "Planks", rot=(0, s * drop + r.uniform(-7, 7), r.uniform(-6, 6)), shade=r.uniform(.8, 1.2), bev=.002, wob=.004)
        for x in [i * .42 for i in range(-3, 4)]:
            half = deep / 2 * max(0, 1 - (abs(x) / (wide / 2)) ** 2) ** .5 * .92
            if half > .15: p.box((x, 0, -.010), (.07, 2 * half, .02), "Planks", shade=.26, bev=.004, wob=.006)
    @piece
    def Break_Ceiling_A(p): fallen(p, 2.1, 1.35)
    @piece
    def Break_Ceiling_B(p): fallen(p, 1.6, 1.2)
    def boards(p, many):
        """What came down from it."""
        r = p.rnd
        for i in range(many): L = r.uniform(.4, 1.25); up = r.uniform(0, .05) * (i % 3); p.box((r.gauss(0, .3), r.gauss(0, .28), .012 + up), (L, .138, .02), "Planks", rot=(r.uniform(-3, 3), math.degrees(math.asin(min(.9, up / L * 1.6))), r.gauss(0, 32)), shade=r.uniform(.5, .95), bev=.003, wob=.008)
        for _ in range(many * 5): p.box((r.gauss(0, .45), r.gauss(0, .42), .008), (r.uniform(.05, .3), r.uniform(.01, .04), .012), "Planks", rot=(r.uniform(-6, 6), r.uniform(-4, 4), r.uniform(0, 180)), shade=r.uniform(.6, 1.2), bev=.002, wob=.004)
    @piece
    def Break_Boards_A(p): boards(p, 9)
    @piece
    def Break_Boards_B(p): boards(p, 6)


def places(m):
    """Looks for bare surfaces of the right kind with nothing on them or in front of them. Walls and floors have to be ones you can walk up to."""
    sys.path.insert(0, HERE)
    import numpy as np, rays, time
    M = rays.Map(m, ("Break_",)); r = random.Random(4); got, t0 = [], time.time(); UP = np.array([0, 0, 1.])
    for kinds, way, apart, many in KINDS:
        ours, tries = [], 0
        for of in sorted({v[0] for v in kinds.values()}):
            some = {n: v for n, v in kinds.items() if v[0] == of}; T, N, A = M.patches((of,), way, skip=("Rubble", "Roof", "Chimney", "House_Band", "Cornice", "Do_Ship", "St_Carriage", "Bed_")); most = len(ours) + many[m] * len(some) / len(kinds)
            for go in range(24000):
                if len(ours) >= most or not len(A): break
                i = int(np.searchsorted(A, r.random() * A[-1])); (a, b, c), n = T[i], N[i]; u, w = r.random(), r.random(); u, w = (1 - u, 1 - w) if u + w > 1 else (u, w); q = a + (b - a) * u + (c - a) * w
                if any(np.linalg.norm(q - o[1]) < apart for o in ours) or any(np.linalg.norm(q - o[1]) < 2.4 for o in got): continue
                name = r.choices(list(some), [s[3] for s in some.values()])[0]; _, (wide, high), over, _ = some[name]; size = r.uniform(.88, 1.15); tries += 1
                if way:                                          # a floor or a ceiling: any way round for the one, along the boards for the other
                    f = M.floor(q, .7)
                    if not f or way > 0 and (abs(f[0] - q[2]) > .04 or f[1] > .05) or way < 0 and not 2.5 < q[2] - f[0] < 5.5: continue
                    turn = r.uniform(0, 360) if way > 0 else 90 * r.randrange(2); a = math.radians(turn); right, up = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0]); box = np.array([-wide, wide, -high, high]) / 2 * size
                    if way < 0:                                  # which way its boards run, from the piece that it is on
                        h = M.hit(q - UP * .5, UP, 1.)
                        if not h: continue
                    if not M.flat(q, UP * way, right, up, box, (of,), .012, 1.9 if way > 0 else .6): continue
                    ours.append((name, q.copy(), turn, size))
                    if way < 0:
                        h = M.hit(q - UP * .6, -UP, 6.)
                        if h and h[2][2] > .98 and h[1] in ("Planks", "Stone", "Slate", "TileFloor", "Carpet", "Brick", "Ashlar") and M.flat(np.array([q[0], q[1], q[2] - .6 - h[0]]), UP, right, up, box * .6, (h[1],), .015, 1.9): ours.append((name.replace("Ceiling", "Boards"), np.array([q[0], q[1], q[2] - .6 - h[0] + .002]), r.uniform(0, 360), size))
                    continue
                f = M.floor(q + n)
                if not f or f[0] < q[2] - 6 or not over and f[1] > .03: continue
                q[2] = f[0] + r.uniform(*over) if over else f[0]
                side = np.array([-n[1], n[0], 0.]); lift = 0 if over else high * size
                if M.flat(q, n, side, UP, (-wide / 2 * size, wide / 2 * size, .05 if lift else -high / 2 * size, lift or high / 2 * size), (of,), .006, .8): ours.append((name, q.copy(), math.degrees(math.atan2(n[0], -n[1])) % 360, size))      # the front of a piece looks along -Y
        got += ours; print(m, list(kinds)[0], len(ours), "of", tries, "tries,", int(time.time() - t0), "s", flush=True)
    return [f"{m}\t{n}\t{q[0]:.3f}\t{q[1]:.3f}\t{q[2]:.3f}\t{a:.2f}\t{s:.3f}\n" for n, q, a, s in got]


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(2) as pool: found = sum(pool.map(places, ("lantern_row", "surface")), [])
    with open(HERE + "/scars.tsv", "w") as f: f.writelines(found)
