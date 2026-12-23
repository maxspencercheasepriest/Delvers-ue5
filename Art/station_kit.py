"""The pieces Lowgate Station and the Circle Line are made of. kit.py adds them to its own; lowgate.py lays them out.
Everything on the line has its origin at the level of the track bed, 1 m below the platforms, and runs along X."""
import math
from mathutils import Matrix, Vector as V
from mathutils.noise import noise as N
pi, sin, cos = math.pi, math.sin, math.cos
BORE, SPRING, GAUGE = 3.85, 1.4, 2.3  # the tunnel's half width, where its arch starts, and how far each track is from the middle
SPAN, RISE = 20.0, 10.0               # half the width of the great roof, and how high it goes above its wall heads


def add(k):
    """k: the kit module."""
    piece, P = k.piece, k.P

    def moved(p, fn, at=(0, 0, 0), turn=0.):
        """Whatever fn adds, turned about the upright and put somewhere else."""
        n = len(p.v); fn(); M = Matrix.Translation(at) @ Matrix.Rotation(math.radians(turn), 4, "Z"); p.v[n:] = [M @ v for v in p.v[n:]]

    # ---------------------------------------------------------------- the line
    def bed(p, half, wide):
        """Ballast and two tracks."""
        r = p.rnd; p.box((0, 0, -.16), (2 * half, 2 * wide, .32), "Earth", bev=.001, shade=.62)
        for y in (-GAUGE, GAUGE):
            n = round(2 * half / .8)
            for i in range(n): p.box((-half + (i + .5) * 2 * half / n, y, .02), (.26, 2.5, .14), "Planks", (0, 0, r.uniform(-2, 2)), .02, wob=.01, shade=r.uniform(.55, .9))
            for q in (-.74, .74): p.box((0, y + q, .2), (2 * half, .08, .06), "Iron", bev=.012, shade=1.3); p.box((0, y + q, .14), (2 * half, .03, .12), "Iron"); p.box((0, y + q, .1), (2 * half, .15, .02), "Iron")
        for i in range(int(half * 9)): a = r.uniform(.05, .13); p.box((r.uniform(-half + .2, half - .2), r.choice((-1, 1)) * r.uniform(0, wide - .3), .02), (a, a * .8, a * .7), "Stone", (r.uniform(0, 40), r.uniform(0, 40), r.uniform(0, 90)), .015, shade=r.uniform(.4, .7))

    def tube(p, half=4.06, door=False):
        A = k.vault_ring(BORE, SPRING, 24); run = 0; bed(p, half, BORE + .1)
        for (a, b), (c, d) in zip(A, A[1:]):
            w = math.hypot(c - a, d - b); m = "MossStone" if max(b, d) <= SPRING + .01 else "Brick"; T = k.MATS[m][0]; o = V((0, (a + c) * 5, 1.5 + ((b + d) / 2 - 1.5) * 9)); g = lambda z: .75 * (.5 + .5 * k.smooth01(z / 1.6)) * (1 - .35 * k.smooth01((z - 3.6) / 1.6))  # soot on the crown
            xs = [-half, -1.72, 1.72, half]
            for i in range(3):
                if door and i == 1 and (a + c) / 2 < 0 and min(b, d) < 2.9: continue
                x0, x1 = xs[i], xs[i + 1]; p.face([(x0, a, b), (x1, a, b), (x1, c, d), (x0, c, d)], m, [g(b), g(b), g(d), g(d)], True, [(x0 / T, run / T), (x1 / T, run / T), (x1 / T, (run + w) / T), (x0 / T, (run + w) / T)], out=o)
            run += w
        for i in range(23): a = pi * (i + .5) / 23; p.box((-half + .3, cos(a) * (BORE - .06), SPRING + sin(a) * (BORE - .06)), (.5, .54, .24), "Stone", (math.degrees(a) - 90, 0, 0), .02, wob=.006, shade=.7)
        for q in (-1, 1): [p.box((-half + .3, q * (BORE - .06), .24 + i * .47), (.5, .24, .46), "Stone", bev=.02, wob=.006, shade=.7) for i in range(3)]
        for z, r in ((1.75, .035), (1.88, .035), (2.02, .05)): p.tube([(-half, BORE - .07, z), (0, BORE - .1, z - .05), (half, BORE - .07, z)], r, "Iron", 7, cap=False)
        [p.box((x, BORE - .06, 1.88), (.06, .18, .5), "Iron") for x in (-half + .2, 0)]

    def doorway(p):
        def f(): p.wall(3.9, 3.1, (0, 2.54, 0, 1.3, True), "MossStone", 1.26); p.arch(0, 1.27, 1.3, .3, .06, .4, 13)
        moved(p, f, (0, -BORE + .1, 0), 180); p.box((0, -BORE - .55, -.1), (2.6, 1.3, .2), "MossStone", bev=.01, shade=.6)

    @piece
    def St_Tunnel(p): tube(p)
    @piece
    def St_TunnelDoor(p):
        """The same, with a way in through the wall at -Y."""
        tube(p, door=True); doorway(p)
    @piece
    def St_TunnelEnd(p):
        """Closes a tunnel off. Front at y = 0."""
        p.wall(8.2, 5.6, None, "MossStone", .6)
    @piece
    def St_Bed(p): bed(p, 4., 4.)
    @piece
    def St_Pad(p):
        """Rubble fill under 8 m of platform, so there is nothing to see down the joints."""
        p.face([(-4.6, -4, .5), (4.6, -4, .5), (4.6, 4, .5), (-4.6, 4, .5)], "Earth", .5, both=False)
    @piece
    def St_Portal(p):
        """8 m of the station's end wall with the tunnel running out through it. Front at y = 0."""
        p.wall(8, 10, (0, 2 * BORE - .02, 0, SPRING, True), "Brick", .9); p.arch(0, BORE, SPRING, .62, .1, .5, 27); p.box((0, -.05, 7.0), (8, .3, .3), "Stone", bev=.04); p.box((0, -.04, 9.82), (8, .5, .36), "Stone", bev=.05)
    @piece
    def St_End(p):
        """8 m of end wall above a platform or a bay. Front at y = 0."""
        p.wall(8, 10, None, "Brick", .5); p.box((0, -.05, 7.0), (8, .3, .3), "Stone", bev=.04); p.box((0, -.04, 9.82), (8, .5, .36), "Stone", bev=.05); [p.box((q * 3.8, -.08, 5), (.4, .4, 10), "Brick", bev=.02) for q in (-1, 1)]

    # ---------------------------------------------------------------- the train
    def carriage(p, lit):
        """Twelve metres of Circle Line saloon: doors in both sides near each end, and through both ends."""
        r = p.rnd; L, W, F, H = 6., 1.35, 1.05, 3.0; doors = (-4.3, 4.3); D = .58
        p.box((0, 0, F - .06), (2 * L, 2 * W, .12), "Planks", bev=.01, shade=.8); [p.box((0, q * .95, F - .24), (2 * L, .14, .26), "Iron") for q in (-1, 1)]
        for x in (-4.1, 4.1):
            [k.wheel(p, x + e, q * .76, .4, 8) for e in (-.8, .8) for q in (-1, 1)]; [p.box((x, q * .96, .52), (2.3, .12, .3), "Iron", bev=.03) for q in (-1, 1)]
        for q in (-1, 1):
            gaps = [-L] + [x + s * D for x in doors for s in (-1, 1)] + [L]
            for i in range(0, 6, 2):
                a, b = gaps[i], gaps[i + 1]; m, w = (a + b) / 2, b - a
                p.box((m, q * (W - .04), F + .45), (w, .08, .9), "Panel", bev=.01, shade=1.05); p.box((m, q * (W + .005), F + .91), (w, .03, .05), "Gilt", bev=.004); p.box((m, q * (W + .005), F + .12), (w, .03, .05), "Gilt", bev=.004)
                n = max(1, round(w / 1.05)); s = w / n
                for j in range(n + 1): x = a + s * j; p.box((min(max(x, a + .05), b - .05), q * (W - .04), F + 1.32), (.1, .09, .86), "Panel", bev=.01)
                for j in range(n):
                    if lit or r.random() < .4: x = a + s * j; y = q * (W - .04); p.face([(x + .05, y, F + .92), (x + s - .05, y, F + .92), (x + s - .05, y, F + 1.72), (x + .05, y, F + 1.72)], "Pane", .8, both=False); p.face([(x + .05, y - .004, F + 1.72), (x + s - .05, y - .004, F + 1.72), (x + s - .05, y - .004, F + .92), (x + .05, y - .004, F + .92)], "Pane", .8, both=False)
            p.box((0, q * (W - .04), H - .14), (2 * L, .1, .36), "Panel", bev=.01); p.text("CIRCLE LINE", (0, -W - .012, H - .15), .22) if q < 0 else moved(p, lambda: p.text("CIRCLE LINE", (0, -W - .012, H - .15), .22), turn=180)
            for x in doors:
                p.box((x, q * (W + .11), F - .05), (1.3, .34, .08), "Planks", bev=.015); [p.box((x + s * (D + .02), q * (W - .02), F + .95), (.06, .13, 1.9), "Planks", bev=.01) for s in (-1, 1)]; p.box((x + D + .5, q * (W - .13), F + .93), (.95, .035, 1.82), "Panel", bev=.008)
                p.tube([(x - D - .06, q * (W + .05), F + .5), (x - D - .06, q * (W + .09), F + .6), (x - D - .06, q * (W + .09), F + 1.2), (x - D - .06, q * (W + .05), F + 1.3)], .015, "OldBrass", 7)
            p.box((0, q * (W - .33), F + .43), (6.9, .46, .1), "Cloth", bev=.04); p.box((0, q * (W - .14), F + .75), (6.9, .1, .5), "Cloth", bev=.04); p.box((0, q * (W - .3), F + .2), (6.9, .34, .4), "Planks", bev=.01, shade=.6)
            [p.box((x, q * (W - .33), F + .62), (.06, .46, .4), "Planks", bev=.015) for x in (-3.48, -1.16, 1.16, 3.48)]
        for e in (-1, 1):  # the ends, with a doorway through
            for q in (-1, 1): p.box((e * (L - .04), q * .93, F + .97), (.08, .84, 1.94), "Panel", bev=.01); p.tube([(e * L, q * .7, .95), (e * (L + .22), q * .7, .95), (e * (L + .27), q * .7, .95)], [.06, .06, .17], "Iron", 12)
            p.box((e * (L - .04), 0, H - .06), (.08, 1.1, .22), "Panel", bev=.01); p.box((e * (L + .1), 0, F - .05), (.34, .9, .07), "Plate", bev=.01)
        m = 10; z = lambda a: H + .03 + .46 * sin(a); y = lambda a: (W + .1) * cos(a)
        for i in range(m):
            a, b = pi * i / m, pi * (i + 1) / m; p.face([(-L - .12, y(b), z(b)), (L + .12, y(b), z(b)), (L + .12, y(a), z(a)), (-L - .12, y(a), z(a))], "Plate", .55, out=(0, 0, 1), both=True); p.face([(-L, y(a) * .90, z(a) - .04), (L, y(a) * .90, z(a) - .04), (L, y(b) * .90, z(b) - .04), (-L, y(b) * .90, z(b) - .04)], "Planks", .8, out=(0, 0, 99))
        for e in (-1, 1): p.face([(e * L, y(pi * i / m) * .97, z(pi * i / m)) for i in range(m + 1)], "Panel", .8, out=(0, 0, 3.2)); p.face([(e * (L - .05), y(pi * i / m) * .97, z(pi * i / m)) for i in range(m + 1)], "Panel", .6, out=(e * 99, 0, 3.2))
        for x in (-4.3, 0, 4.3): p.lathe((x, 0, 3.12), [(.03, 0), (.1, .03), (.1, .1), (.05, .16), (.04, .36)], "Lamp" if lit else "Glass", 12); p.tube([(x, 0, 3.24), (x, 0, 3.27)], .13, "OldBrass", 14)
        for q in (-1, 1): p.tube([(-3.4, q * .62, 2.86), (3.4, q * .62, 2.86)], .016, "OldBrass", 7); [p.box((x, q * .62, 2.74), (.03, .012, .24), "Strap" if "Strap" in k.MATS else "Cloth", bev=.004) for x in [-3 + i * .75 for i in range(9)]]
    @piece
    def St_Carriage(p): carriage(p, True)
    @piece
    def St_CarriageDead(p): carriage(p, False)
    @piece
    def St_Step(p):
        """Wooden steps up to a carriage from the ballast: 1 m up along +Y. Origin at the top edge."""
        for i in range(4): z = .25 * (i + 1); y = -.32 * (4 - i) + .16; p.box((0, y, z - .025), (1.1, .34, .05), "Planks", bev=.01); [p.box((q * .5, y, (z - .05) / 2), (.07, .3, z - .05), "Planks", bev=.01, shade=.7) for q in (-1, 1)]

    # ---------------------------------------------------------------- the great roof
    def on(i, n=24, d=0.): a = pi * i / n; return (cos(a) * (SPAN - d), sin(a) * (RISE - d))
    def roof(p, broken):
        r = p.rnd; n = 24; p.sheet = .012
        for i in range(n):  # the rib at the near edge: two chords and the bracing between
            (a, b), (c, d) = on(i), on(i + 1); (e, f), (g, h) = on(i, d=.8), on(i + 1, d=.8)
            p.beam((-4, a, b), (-4, c, d), .22, "Iron", .16, bev=.02); p.beam((-4, e, f), (-4, g, h), .16, "Iron", .12, bev=.02); p.beam((-4, a, b), (-4, g, h), .07, "Iron"); p.beam((-4, e, f), (-4, a, b), .07, "Iron")
        for i in range(1, n): y, z = on(i, d=.05); p.beam((-4, y, z), (4, y, z), .10, "Iron", .2)
        for q in (-1, 1): p.box((0, q * (SPAN - .1), -.1), (8, .5, .3), "Iron", bev=.03); p.beam((-4, q * SPAN * .985, -2.6), (-4, q * (SPAN - 2.6), 2.9), .16, "Iron", .22); p.box((-4, q * (SPAN - .22), -1.4), (.34, .34, 2.8), "Iron", bev=.03)
        for i in range(n):
            (a, b), (c, d) = on(i), on(i + 1)
            for j in range(8):
                x0, x1 = -4 + j, -3 + j; low = i < 4 or i >= n - 4
                hole = broken and math.hypot((i - n / 2) / 5.5, (j - 3.5) / 5.5) + .25 * N(V((i * .6, j * .6, 3))) < 1 or r.random() < (.10 if low else .22)
                if j: p.beam((x0, a, b), (x0, c, d), .04, "Iron", .07, bev=.004) if not (hole and broken and r.random() < .5) else None
                if hole:
                    if not low and r.random() < .5: t = r.uniform(.2, .7); p.face([(x0 + .03, a, b), (x1 - .03, a, b), (x0 + (x1 - x0) * t, a + (c - a) * r.uniform(.2, .6), b + (d - b) * r.uniform(.2, .6))], "Glass", .8, both=True)
                    continue
                p.face([(x0, a, b), (x1, a, b), (x1, c, d), (x0, c, d)], "Corrugated" if low else "Glass", r.uniform(.5, .8) if low else r.uniform(.6, 1.4))
    @piece
    def St_Roof(p):
        """8 m of the arched roof, 40 m across. Origin in the middle, at the height of the wall heads."""
        roof(p, False)
    @piece
    def St_RoofBroken(p): roof(p, True)
    @piece
    def St_Fan(p):
        """The glazed screen that closes the end of the roof. Across X, middle at the origin."""
        r = p.rnd; n = 24; ring = lambda i, f: (cos(pi * i / n) * SPAN * f, sin(pi * i / n) * RISE * f); p.sheet = .012; F = (.0, .3, .55, .8, 1.)
        for f in F[1:]: [p.beam((ring(i, f)[0], 0, ring(i, f)[1]), (ring(i + 1, f)[0], 0, ring(i + 1, f)[1]), .14 if f < 1 else .34, "Iron", .16) for i in range(n)]
        for i in range(0, n + 1): a, b = ring(i, .3), ring(i, 1.); p.beam((a[0], 0, a[1]), (b[0], 0, b[1]), .10 if i % 3 else .2, "Iron", .12)
        p.box((0, 0, .1), (2 * SPAN, .4, .4), "Iron", bev=.04)
        for a, b in zip(F, F[1:]):
            for i in range(n):
                if r.random() < .2: continue
                q = [ring(i, a), ring(i, b), ring(i + 1, b), ring(i + 1, a)] if a else [(0, 0), ring(i, b), ring(i + 1, b)]; p.face([(x, .02, z) for x, z in q], "Glass", r.uniform(.6, 1.3), both=True)

    # ---------------------------------------------------------------- walls and platform things
    def sidewall(p, what):
        """8 m of the long wall, 9 m tall, from the platform up. Front at y = 0."""
        p.box((0, .3, -.21), (5.4, 1.0, .4), "Stone", bev=.01, shade=.7)  # the floor of the arch
        p.wall(8, 9, (0, 5.0, 0, 3.6, True), "Brick", .55); p.arch(0, 2.5, 3.6, .4, .08, .4, 21); p.face([(-2.6, .5, 0), (2.6, .5, 0), (2.6, .5, 6.2), (-2.6, .5, 6.2)], "Brick", .55, both=False)
        p.box((0, .44, .75), (5, .1, 1.5), "Ashlar", bev=.01, shade=.9); p.box((0, .42, 1.55), (5, .16, .12), "Stone", bev=.03); [p.box((q * 3.25, -.05, .6), (1.5, .14, 1.2), "Stone", bev=.03, shade=.8) for q in (-1, 1)]
        for q in (-1, 1): p.box((q * 3.95, -.12, 4.3), (.34, .5, 8.6), "Brick", bev=.02); p.box((q * 3.95, -.14, .3), (.44, .64, .6), "Stone", bev=.04); p.box((q * 3.95, -.16, 6.3), (.44, .64, .4), "Stone", bev=.04)
        p.box((0, -.05, 6.9), (8, .3, .26), "Stone", bev=.04); p.box((0, -.06, 8.8), (8, .6, .4), "Stone", bev=.05)
        if what == "name":
            p.box((0, .38, 2.7), (4.3, .1, 1.1), "Planks", bev=.02, shade=.7); p.box((0, .33, 2.7), (4.1, .04, .9), "Slate", bev=.01, shade=.45); p.text("LOWGATE", (0, .30, 2.7), .78)
        if what == "bills":
            for x, z, w, h, rows in ((-1.45, 2.75, 1.5, 2.0, (("LAST", .3), ("TRAINS", .3), ("TO THE", .16), ("SURFACE", .24))), (.35, 2.6, 1.6, 1.7, (("ICHOR", .36), ("CURES", .3), ("ALL", .3))), (1.85, 2.7, 1.0, 1.5, (("HAVE YOU", .15), ("SEEN", .24), ("NELL?", .24)))):
                a = p.rnd.uniform(-3, 3); p.box((x, .37, z), (w, .02, h), "Paper", (0, a, 0), .002, shade=p.rnd.uniform(.6, 1.)); y = z + h * .34
                for s, t in rows: p.text(s, (x, .35, y), t, "Dark"); y -= h * .8 / len(rows)
    @piece
    def St_Side(p): sidewall(p, None)
    @piece
    def St_SideName(p): sidewall(p, "name")
    @piece
    def St_SideBills(p): sidewall(p, "bills")
    @piece
    def St_Arch(p):
        """4 m of wall, 4 m tall, with an open arch through it that looks right from both sides."""
        p.wall(4, 4, (0, 2.7, 0, 2.1, True), "Brick", .5); p.arch(0, 1.35, 2.1, .3, .07, .3, 15); moved(p, lambda: p.arch(0, 1.35, 2.1, .3, .07, .3, 15), (0, .5, 0), 180); [p.box((q * 1.53, .25, 1.05), (.36, .7, 2.1), "Stone", bev=.03) for q in (-1, 1)]; p.box((0, .25, -.06), (2.7, .6, .14), "Stone", bev=.01, shade=.7)
    @piece
    def St_Frieze(p):
        """The 1 m between the upper windows and the roof, 8 m long, seen from both sides."""
        p.box((0, .25, .5), (8, .5, 1), "Brick", bev=.002, shade=.8); p.box((0, -.05, .8), (8, .6, .4), "Stone", bev=.05); p.box((0, -.03, .1), (8, .36, .2), "Stone", bev=.04)
    @piece
    def St_Booking(p): k.board(p, 7.4, (("BOOKING HALL", .56),), "Slate")
    @piece
    def St_Tea(p): k.board(p, 3.6, (("REFRESHMENTS", .36), ("TEA \u00b7 PIES \u00b7 BRANDY", .18)))
    @piece
    def St_Waiting(p): k.board(p, 3.4, (("WAITING ROOM", .36),))
    @piece
    def St_WayOut(p): k.board(p, 3.2, (("WAY OUT", .46),), "Slate")
    @piece
    def St_Clock(p):
        """Platform clock on an iron post, with a face each way along the platform. It stopped at ten past eleven."""
        p.lathe((0, 0, 0), [(.3, 0), (.3, .1), (.2, .2), (.12, .5), (.09, .9), (.075, 3.2), (.14, 3.3), (.14, 3.4)], "Iron", 18); p.tube([(-.16, 0, 3.95), (.16, 0, 3.95)], .56, "Iron", 36)
        for q in (-1, 1):
            f = lambda a, d, e=0: V((q * (.17 + e), cos(a) * d, 3.95 + sin(a) * d)); p.tube([(q * .15, 0, 3.95), (q * .175, 0, 3.95)], .49, "Window", 36); [p.beam(f(i * pi / 6, .38, .01), f(i * pi / 6, .46, .01), .03 if i % 3 else .05, "Dark", .01) for i in range(12)]
            for h, d, w in ((11 + 10 / 60, .27, .05), (2., .40, .03)): a = pi / 2 - q * h * pi / 6; p.beam(f(a + pi, .06, .02), f(a, d, .02), w, "Dark", .01)
            p.tube([f(i * pi / 18, .52) for i in range(37)], .035, "Gilt", 7)
        p.lathe((0, 0, 4.5), [(.14, 0), (.1, .1), (.04, .2), (.06, .28), (.0, .42)], "Gilt", 12)
    @piece
    def St_Kiosk(p):
        """Bookstall, 4 m by 2.4 m, open along the front. Front at y = 0."""
        p.box((0, 1.2, .06), (4, 2.4, .12), "Planks"); p.box((0, 2.36, 1.4), (4, .08, 2.8), "Planks", bev=.01, shade=.8); [p.box((q * 1.96, 1.2, 1.4), (.08, 2.4, 2.8), "Panel", bev=.01) for q in (-1, 1)]; p.box((-.45, .3, .5), (3.0, .5, 1.0), "Panel", bev=.02); p.box((-.45, .26, 1.03), (3.1, .7, .06), "Planks", bev=.02)
        p.box((0, 1.0, 2.86), (4.3, 3.2, .1), "Slate", (4, 0, 0), .02); p.box((0, -.32, 2.58), (4.2, .08, .5), "Planks", bev=.02, shade=.6); p.text("BOOKSTALL", (0, -.38, 2.58), .36); [p.box((q * 1.96, -.1, 1.4), (.1, .1, 2.8), "Planks", bev=.02) for q in (-1, 1)]
        r = p.rnd
        for z in (.5, .95, 1.4, 1.85):
            p.box((0, 2.18, z), (3.8, .3, .04), "Planks"); x = -1.8
            while x < 1.75:
                w = r.uniform(.03, .08); h = r.uniform(.2, .32)
                if r.random() < .7: p.box((x, 2.2, z + .02 + h / 2), (w, .2, h), r.choice(("Cloth", "Panel", "Planks", "Paper")), (0, r.uniform(-4, 4), 0), .004)
                x += w + .012
        for i in range(12): p.box((r.uniform(-1.8, .9), r.uniform(.05, .45), 1.075 + r.uniform(0, .03)), (.22, .3, .02), "Paper", (0, 0, r.uniform(-25, 25)), .002, shade=r.uniform(.5, 1))
    @piece
    def St_Trolley(p):
        """Porter's trolley with somebody's whole life on it."""
        p.box((0, 0, .5), (2.2, 1.0, .08), "Planks", bev=.015); [p.tube([(x, q * .46, .24), (x, q * .54, .24)], .24, "Iron", 20) for x in (-.75, .75) for q in (-1, 1)]; [p.tube([(1.1, q * .42, .5), (1.2, q * .42, 1.3), (1.2, 0, 1.36)], .025, "Iron", 8) for q in (-1, 1)]; [p.box((x, 0, .36), (.08, .9, .22), "Iron") for x in (-.75, .75)]
        r = p.rnd
        for x, y, z, a, b, c in ((-.55, .02, .54, .9, .7, .5), (.45, -.1, .54, .8, .6, .34), (-.5, .05, 1.04, .7, .5, .26), (.42, -.05, .88, .6, .42, .4), (-.55, 0, 1.30, .5, .36, .2)):
            t = r.uniform(-6, 6); p.box((x, y, z + c / 2), (a, b, c), r.choice(("Panel", "Cloth", "Planks")), (0, 0, t), .03); [p.box((x + e * a * .28, y, z + c / 2), (.05, b + .015, c + .015), "Strap" if "Strap" in k.MATS else "OldBrass", (0, 0, t), .004) for e in (-1, 1)]
    @piece
    def St_Semaphore(p):
        """Signal post, 5.6 m, both arms at danger."""
        p.lathe((0, 0, 0), [(.24, 0), (.24, .3), (.13, .4), (.10, 5.2), (.16, 5.25), (.05, 5.4), (0, 5.7)], "Iron", 14); [p.box((.17, 0, .4 + i * .3), (.3, .025, .025), "Iron") for i in range(16)]; [p.box((.32, 0, 2.7), (.025, .04, 4.9), "Iron") for _ in (0,)]
        for z in (4.9, 3.9): p.box((-.62, -.12, z), (1.2, .03, .24), "Cloth", bev=.004); p.box((-1.0, -.137, z), (.12, .01, .24), "Paper", bev=.001); p.box((.02, -.14, z), (.3, .06, .3), "Iron", bev=.02); p.box((.12, .12, z), (.2, .2, .3), "Iron", bev=.02); p.tube([(.12, .01, z), (.12, .03, z)], .07, "Lamp", 12)
    @piece
    def St_SignalBox(p):
        """Signal cabin on a brick base: 5 m by 3.6 m, floor 4 m up, open windows all round. The doorway is in the end at -X. Origin in the middle, at platform level."""
        L, W, F = 2.5, 1.8, 4.0; p.box((0, 0, F / 2 - .1), (2 * L, 2 * W, F - .2), "Brick", bev=.02, shade=.8); p.box((0, 0, .25), (2 * L + .2, 2 * W + .2, .5), "Stone", bev=.04); p.box((0, 0, F - .1), (2 * L + .3, 2 * W + .3, .2), "Planks", bev=.02)
        p.box((0, -W - .02, 2.2), (2.2, .1, .55), "Slate", bev=.01, shade=.5); p.text("LOWGATE", (0, -W - .08, 2.2), .4); moved(p, lambda: (p.box((0, -W - .02, 2.2), (2.2, .1, .55), "Slate", bev=.01, shade=.5), p.text("LOWGATE", (0, -W - .08, 2.2), .4)), turn=180)
        for q in (-1, 1): p.box((0, q * (W - .05), F + .42), (2 * L, .1, .84), "Planks", bev=.01); p.box((0, q * (W - .05), F + .88), (2 * L, .2, .08), "Planks", bev=.02); [p.box((-L + .05 + i * (2 * L - .1) / 4, q * (W - .05), F + 1.35), (.1, .1, 2.7), "Planks", bev=.01) for i in range(5)]
        p.box((L - .05, 0, F + .42), (.1, 2 * W, .84), "Planks", bev=.01); p.box((L - .05, 0, F + .88), (.2, 2 * W, .08), "Planks", bev=.02); p.box((L - .05, 0, F + 1.35), (.1, .1, 2.7), "Planks", bev=.01)
        for q in (-1, 1): p.box((-L + .05, q * 1.2, F + .42), (.1, 1.2, .84), "Planks", bev=.01); p.box((-L + .05, q * 1.2, F + .88), (.2, 1.2, .08), "Planks", bev=.02); p.box((-L + .05, q * .65, F + 1.35), (.12, .1, 2.7), "Planks", bev=.01); p.box((-L + .05, q * 1.2, F + 2.5), (.1, 1.2, .4), "Planks", bev=.01)
        p.box((-L + .05, 0, F + 2.4), (.1, 1.3, .6), "Planks", bev=.01); p.box((0, 0, F + 2.72), (2 * L + .1, 2 * W + .1, .1), "Planks", bev=.01, shade=.7)
        for q in (-1, 1): p.box((0, q * 1.02, F + 3.15), (2 * L + .9, 2.45, .08), "Slate", (-q * 23, 0, 0), .01)
        for e in (-1, 1): p.face([(e * (L + .02), -W, F + 2.76), (e * (L + .02), W, F + 2.76), (e * (L + .02), 0, F + 3.55)], "Planks", .8, out=(0, 0, F + 3))
        for i in range(9): x = -1.1 + i * .3; t = p.rnd.choice((-.22, .2)); p.beam((x, W - .55, F), (x, W - .55 + t, F + 1.15), .035, "Bright", .06); p.tube([(x, W - .55 + t, F + 1.12), (x, W - .55 + t * 1.2, F + 1.3)], .024, "OldBrass", 8)
        p.box((.1, W - .55, F + .1), (2.9, .5, .2), "Iron", bev=.03); p.box((L - .35, -.6, F + .4), (.5, .9, .8), "Panel", bev=.02)
    @piece
    def St_Growth(p):
        """What came through the roof: a trunk that hangs from the cave above, spreading over the platform and both lines. Origin at platform level under the hole."""
        r = p.rnd
        for i in range(7):
            a = i * 2 * pi / 7 + r.uniform(-.2, .2); top = (cos(a) * r.uniform(5, 9), sin(a) * r.uniform(5, 9), 37); mid = (cos(a + .9) * .8, sin(a + .9) * .7, 8.5); low = (cos(a + 1.6) * .8, sin(a + 1.6) * .8, 1.3)
            k.strand(p, top, mid, 1.0, .5, 0, r, .22, .9, 5); k.strand(p, mid, low, .55, .62, 0, r, .4, .35, 3); e = r.uniform(2.8, 3.7); k.strand(p, low, (cos(a + 1.7) * e * 1.3, sin(a + 1.7) * e * .95, .05), .6, .14, -.5, r, .4, .3, 2)
        for i in range(6): a = r.uniform(0, 2 * pi); k.strand(p, (cos(a) * r.uniform(1, 3), sin(a) * r.uniform(1, 3), r.uniform(11, 15)), (cos(a) * r.uniform(8, 13), sin(a) * r.uniform(8, 12), 19.5), .34, .2, 1.4, r, .4, .4, 2)
        for i in range(18): a, z = r.uniform(0, 2 * pi), r.uniform(.4, 9); k.blob(p, (cos(a) * .9, sin(a) * .9, z), r.uniform(.35, .8), 1.2)
    @piece
    def St_Sacs(p):
        """Ichor sacs on the trunk, glowing."""
        r = p.rnd
        for i in range(13): a, z = i * 2.4, .9 + i * .72; k.sac(p, V((cos(a) * 1.35, sin(a) * 1.3, z)), r.uniform(.22, .42), 1.3)
    @piece
    def St_Cave(p):
        """The living cave the station stands in, seen through its roof. Origin under the middle of the hall, at the level of the wall heads."""
        n, m, A, B, H = 120, 34, 58., 42., 30.; g = {}
        for j in range(m + 1):
            for i in range(n):
                a, h = 2 * pi * i / n, (j / m) * pi / 2; q = V((A * cos(a) * cos(h), B * sin(a) * cos(h), -1 + H * sin(h) ** .85)); f = k.cave_noise(*q, 13.); s = 1 - abs(N(V((q.x / 5, q.y / 5, q.z / 40)))) * 2.6; s = k.smooth01(s) * (1 - k.smooth01((j / m - .9) / .1)); g[i, j] = (q * (1 - .10 * f - .035 * s), .15 + .9 * f * (.35 + .65 * s))
        for j in range(m):
            for i in range(n):
                q = [(i, j), ((i + 1) % n, j), ((i + 1) % n, j + 1), (i, j + 1)][:3 if j == m - 1 else 4]; uv = [((i + a) / n * 30, (j + b) / m * 6) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))][:len(q)]; p.face([g[t][0] for t in q], "CaveFlesh", [g[t][1] for t in q], True, uv, out=sum((g[t][0] for t in q), V()) / len(q) * 3)
    @piece
    def Fx_StationHaze(p):
        """Smoke lying between the glass roof and the top of the cave. Same origin as St_Cave."""
        [p._add([(-55, -39, z), (55, -39, z), (55, 39, z), (-55, 39, z)], "FxCeiling", 1, False, [(0, 0), (.5, 0), (.5, .4), (0, .4)]) for z in (15, 21)]
    k.MELT["St_Growth"] = (.12, .28)
    k.BOTH["St_Portal"] = "Brick"
