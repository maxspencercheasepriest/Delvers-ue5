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

    def tube(p, half=4.06, door=False, vent=False):
        A = k.vault_ring(BORE, SPRING, 24); run = 0; bed(p, half, BORE + .1)
        for (a, b), (c, d) in zip(A, A[1:]):
            w = math.hypot(c - a, d - b); m = "MossStone" if max(b, d) <= SPRING + .01 else "Brick"; T = k.MATS[m][0]; o = V((0, (a + c) * 5, 1.5 + ((b + d) / 2 - 1.5) * 9)); g = lambda z: .75 * (.5 + .5 * k.smooth01(z / 1.6)) * (1 - .35 * k.smooth01((z - 3.6) / 1.6))  # soot on the crown
            xs = [-half, -1.72, 1.72, half]
            for i in range(3):
                if door and i == 1 and (a + c) / 2 < 0 and min(b, d) < 2.9: continue
                if vent and i == 1 and max(abs(a), abs(c)) < 1.5 and b > SPRING: continue
                x0, x1 = xs[i], xs[i + 1]; p.face([(x0, a, b), (x1, a, b), (x1, c, d), (x0, c, d)], m, [g(b), g(b), g(d), g(d)], True, [(x0 / T, run / T), (x1 / T, run / T), (x1 / T, (run + w) / T), (x0 / T, (run + w) / T)], out=o)
            run += w
        for i in range(23): a = pi * (i + .5) / 23; p.box((-half + .3, cos(a) * (BORE + .05), SPRING + sin(a) * (BORE + .05)), (.5, .54, .2), "Stone", (math.degrees(a) - 90, 0, 0), .02, wob=.006, shade=.7)
        for q in (-1, 1): [p.box((-half + .3, q * (BORE + .04), .24 + i * .47), (.5, .2, .46), "Stone", bev=.02, wob=.006, shade=.7) for i in range(3)]
        for z, r in ((1.75, .035), (1.88, .035), (2.02, .05)): p.tube([(-half, BORE - .07, z), (0, BORE - .1, z - .05), (half, BORE - .07, z)], r, "Iron", 7, cap=False)
        [p.box((x, BORE - .06, 1.88), (.06, .18, .5), "Iron") for x in (-half + .2, 0)]

    def doorway(p):
        A = [q for q in k.vault_ring(BORE, SPRING, 24) if q[0] < 0]; low = [(a, b) for (a, b), (c, d) in zip(A, A[1:]) if min(b, d) < 2.9]; low = sorted({*low, min((q for q in A if q[1] > max(z for _, z in low)), key=lambda q: q[1])}, key=lambda q: q[1]); (yt, zt), back = low[-1], -BORE + .12  # where the curve of the tunnel was cut away for it
        for q in (-1.72, 1.72): p.face([(q, y, z) for y, z in low] + [(q, back, zt), (q, back, low[0][1])], "MossStone", .6, both=True)
        p.face([(-1.74, yt, zt), (1.74, yt, zt), (1.74, back, zt), (-1.74, back, zt)], "MossStone", .55, both=True); p.box((0, yt - .04, zt - .1), (3.6, .22, .24), "Stone", bev=.02, shade=.7)
        def f(): p.wall(3.9, zt + .1, (0, 2.54, 0, 1.3, True), "MossStone", 1.26); p.arch(0, 1.27, 1.3, .3, .06, .4, 13)
        moved(p, f, (0, -BORE + .1, 0), 180); p.box((0, -BORE - .55, -.1), (2.6, 1.3, .2), "MossStone", bev=.01, shade=.6)

    @piece
    def St_Tunnel(p): tube(p)
    @piece
    def St_TunnelVent(p):
        """The same, with an opening in the crown, 3.4 m by 2.9. What is above it is in ways_kit.py."""
        tube(p, vent=True)
    @piece
    def St_TunnelDoor(p):
        """The same, with a way in through the wall at -Y."""
        tube(p, door=True); doorway(p)
    @piece
    def St_TunnelEnd(p):
        """Closes a tunnel off. Front at y = 0."""
        p.wall(8.2, 5.6, None, "MossStone", .6)
    @piece
    def St_TunnelDark(p):
        """Where a tunnel goes on further than anyone can walk: black, 1.5 m past the end of the last piece. Front at y = 0."""
        p.face([(-4.4, 1.5, -.4), (4.4, 1.5, -.4), (4.4, 1.5, 6), (-4.4, 1.5, 6)], "Dark", 0., out=(0, 9, 3), both=False); [p.face([(q * 4.1, -.1, -.4), (q * 4.1, 1.5, -.4), (q * 4.1, 1.5, 6), (q * 4.1, -.1, 6)], "Dark", 0., out=(q * 9, .5, 3), both=False) for q in (-1, 1)]
        for z in (0, 5.6): p.face([(-4.4, -.1, z), (4.4, -.1, z), (4.4, 1.5, z), (-4.4, 1.5, z)], "Dark", 0., out=(0, .5, 30 if z else -30), both=False)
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
        for q in (-1, 1):  # what hangs underneath: truss rods, the battery box, the gas for the lamps, the brakes
            p.tube([(-2.75, q * .80, F - .3), (-1.3, q * .80, .40), (1.3, q * .80, .40), (2.75, q * .80, F - .3)], .024, "Iron", 7, .8); [p.box((x, q * .80, .58), (.08, .07, .36), "Iron", bev=.01) for x in (-1.3, 1.3)]; p.tube([(-1.3, q * .80, .40), (1.3, q * .80, F - .32)], .012, "Iron", 5)
            for x in (-4.1, 4.1): [p.box((x + e, q * .80, .46), (.09, .13, .34), "Iron", (0, 10 * (1 if e > 0 else -1), 0), .02, shade=.7) for e in (-.32, .32)]; p.tube([(x - .32, q * .62, .34), (x + .32, q * .62, .34)], .02, "Iron", 6)
        p.box((-.55, -.98, .60), (1.15, .42, .38), "CarriageWood", bev=.02, shade=.6); [p.box((x, -1.2, .60), (.06, .02, .36), "Iron", bev=.004) for x in (-.95, -.15)]; p.box((-.55, -.98, .39), (1.2, .46, .03), "Iron", bev=.006)
        p.tube([(-.9, 1.0, .58), (-.85, 1.0, .58), (.85, 1.0, .58), (.9, 1.0, .58)], [.05, .19, .19, .05], "Plate", 14, .7); [p.tube([(x, 1.0, .58), (x + .04, 1.0, .58)], .205, "Iron", 14) for x in (-.5, .46)]
        p.tube([(1.55, 0, .62), (2.0, 0, .62)], .17, "Iron", 12, .8); p.tube([(-3.8, 0, .50), (3.8, 0, .50)], .022, "Iron", 6); [p.beam((x, -.62, .36), (x, .62, .36), .05, "Iron") for x in (-3.78, -4.42, 3.78, 4.42)]; p.tube([(-5.9, -.35, .72), (5.9, -.35, .72)], .025, "Iron", 7)
        for e in (-1, 1): p.tube([(e * 5.9, -.35, .72), (e * 6.12, -.35, .70), (e * 6.18, -.35, .50), (e * 6.12, -.33, .34)], .03, "Iron", 7, .5); p.box((e * 6.1, 0, .72), (.3, .1, .14), "Iron", bev=.02); p.tube([(e * 6.22, 0, .70), (e * 6.24, .03, .54), (e * 6.22, 0, .40)], .022, "Iron", 6)
        for q in (-1, 1):
            gaps = [-L] + [x + s * D for x in doors for s in (-1, 1)] + [L]
            for i in range(0, 6, 2):
                a, b = gaps[i], gaps[i + 1]; m, w = (a + b) / 2, b - a
                p.box((m, q * (W - .04), F + .45), (w, .08, .9), "CarriageWood", bev=.01, shade=1.05); p.box((m, q * (W + .005), F + .91), (w, .03, .05), "Gilt", bev=.004); p.box((m, q * (W + .005), F + .12), (w, .03, .05), "Gilt", bev=.004)
                n = max(1, round(w / 1.05)); s = w / n
                for j in range(n + 1): x = a + s * j; p.box((min(max(x, a + .05), b - .05), q * (W - .04), F + 1.32), (.1, .09, .86), "CarriageWood", bev=.01)
                for j in range(n):
                    if not lit and q > 0:  # the side against the wall of the tunnel: blinds down
                        x = a + s * j; h = r.choice((0, 0, .06, .2)); p.box((x + s / 2, q * (W - .04), F + 1.32 + h / 2), (s - .1, .012, .84 - h), "Canvas", bev=.002, shade=r.uniform(.3, .5)); p.box((x + s / 2, q * (W - .055), F + .92 + h), (s - .12, .03, .03), "Planks", bev=.004); continue
                    if lit or r.random() < .4: x = a + s * j; y = q * (W - .04); p.face([(x + .05, y, F + .92), (x + s - .05, y, F + .92), (x + s - .05, y, F + 1.72), (x + .05, y, F + 1.72)], "Pane", .8, both=False); p.face([(x + .05, y - .004, F + 1.72), (x + s - .05, y - .004, F + 1.72), (x + s - .05, y - .004, F + .92), (x + .05, y - .004, F + .92)], "Pane", .8, both=False)
            p.box((0, q * (W - .04), H + .005), (2 * L, .1, .07), "CarriageWood", bev=.01); [p.box(((a + b) / 2, q * (W - .04), H - .175), (b - a, .1, .29), "CarriageWood", bev=.01) for a, b in zip(gaps[::2], gaps[1::2])]  # over the doors there is 1.9 m to walk under
            p.text("CIRCLE LINE", (0, -W - .012, H - .15), .22) if q < 0 else moved(p, lambda: p.text("CIRCLE LINE", (0, -W - .012, H - .15), .22), turn=180)
            for x in doors:
                p.box((x, q * (W + .11), F - .05), (1.3, .34, .08), "Planks", bev=.015); [p.box((x + s * (D + .02), q * (W - .02), F + .95), (.06, .13, 1.9), "Planks", bev=.01) for s in (-1, 1)]; p.box((x + (0 if q > 0 and not lit else D + .5), q * (W - (.05 if q > 0 and not lit else .13)), F + .93), (1.14 if q > 0 and not lit else .95, .035, 1.86), "CarriageWood", bev=.008)
                p.tube([(x - D - .06, q * (W + .05), F + .5), (x - D - .06, q * (W + .09), F + .6), (x - D - .06, q * (W + .09), F + 1.2), (x - D - .06, q * (W + .05), F + 1.3)], .015, "OldBrass", 7)
            p.box((0, q * (W - .33), F + .43), (6.9, .46, .1), "Cloth", bev=.04); p.box((0, q * (W - .14), F + .75), (6.9, .1, .5), "Cloth", bev=.04); p.box((0, q * (W - .3), F + .2), (6.9, .34, .4), "Planks", bev=.01, shade=.6)
            [p.box((x, q * (W - .33), F + .62), (.06, .46, .4), "Planks", bev=.015) for x in (-3.48, -1.16, 1.16, 3.48)]
        for e in (-1, 1):  # the ends, with a doorway through
            for q in (-1, 1): p.box((e * (L - .04), q * .93, F + .97), (.08, .84, 1.94), "CarriageWood", bev=.01); p.tube([(e * L, q * .7, .95), (e * (L + .22), q * .7, .95), (e * (L + .27), q * .7, .95)], [.06, .06, .17], "Iron", 12)
            p.box((e * (L - .04), 0, H + .005), (.08, 1.1, .09), "CarriageWood", bev=.01); p.box((e * (L + .1), 0, F - .05), (.34, .9, .07), "Plate", bev=.01)
        m = 10; z = lambda a: H + .03 + .46 * sin(a); y = lambda a: (W + .1) * cos(a)
        for i in range(m):
            a, b = pi * i / m, pi * (i + 1) / m; p.face([(-L - .12, y(b), z(b)), (L + .12, y(b), z(b)), (L + .12, y(a), z(a)), (-L - .12, y(a), z(a))], "Plate", .55, out=(0, 0, 1), both=True); p.face([(-L, y(a) * .90, z(a) - .04), (L, y(a) * .90, z(a) - .04), (L, y(b) * .90, z(b) - .04), (-L, y(b) * .90, z(b) - .04)], "Planks", .8, out=(0, 0, 99))
        for e in (-1, 1): p.face([(e * L, y(pi * i / m) * .97, z(pi * i / m)) for i in range(m + 1)], "CarriageWood", .8, out=(0, 0, 3.2)); p.face([(e * (L - .05), y(pi * i / m) * .97, z(pi * i / m)) for i in range(m + 1)], "CarriageWood", .6, out=(e * 99, 0, 3.2))
        for x in (-4.3, 0, 4.3): p.lathe((x, 0, 3.12), [(.03, 0), (.1, .03), (.1, .1), (.05, .16), (.04, .36)], "Lamp" if lit else "Glass", 12); p.tube([(x, 0, 3.24), (x, 0, 3.27)], .13, "OldBrass", 14)
        for q in (-1, 1): p.tube([(-3.4, q * .62, 2.86), (3.4, q * .62, 2.86)], .016, "OldBrass", 7); [p.box((x, q * .62, 2.74), (.03, .012, .24), "Strap" if "Strap" in k.MATS else "Cloth", bev=.004) for x in [-3 + i * .75 for i in range(9)]]
    @piece
    def St_Carriage(p): carriage(p, True)
    @piece
    def St_CarriageDead(p): carriage(p, False)
    @piece
    def St_Engine(p):
        """The engine that brings the train in: the goods engine with a great lamp and a plough on the front. Origin level with the carriages', so they can be put in line."""
        k.K["Locomotive"](p); p.v[:] = [v + V((0, 0, .23)) for v in p.v]
        p.tube([(3.86, 0, 3.0), (4.16, 0, 3.0)], .27, "Iron", 22); p.tube([(4.16, 0, 3.0), (4.2, 0, 3.0)], [.30, .30], "OldBrass", 22); p.tube([(4.19, 0, 3.0), (4.215, 0, 3.0)], .24, "Lamp", 22)
        p.tube([(3.6, 0, 2.33), (3.66, 0, 2.33)], .64, "Dark", 28); p.tube([(3.66, 0, 2.33), (3.70, 0, 2.33)], .09, "Iron", 14); [p.box((3.67, .02, 2.33 + z), (.03, 1.16, .07), "Iron", bev=.008) for z in (-.24, .24)]; p.beam((3.71, 0, 2.33), (3.71, -.16, 2.12), .03, "Bright")
        for q in (-1, 1): p.face([(3.95, 0, .22), (3.95, 0, .95), (3.7, q * 1.15, .95), (3.7, q * 1.15, .22)], "Iron", .9, out=(0, 0, .6), both=True); p.tube([(3.72, q * .85, 1.35), (3.86, q * .85, 1.35)], .1, "Lamp", 12)
    @piece
    def St_Flight(p):
        """Steps up on to a platform from the track, 1 m high. They run along its edge, because there is a rail not a metre out. The platform is at y = 0 and behind it; you come up along +X."""
        for i in range(5): p.box((-1.0 + .3 * (i + .5) if i < 4 else .65, -.4, .1 * (i + 1)), (.3 if i < 4 else .9, .78, .2 * (i + 1)), "Brick", bev=.006, shade=.7); p.box((-1.0 + .3 * (i + .5) - .015 if i < 4 else .64, -.4, .2 * (i + 1) - .03), (.33 if i < 4 else .92, .8, .06), "Stone", bev=.012)
        # no handrail: with only 80 cm between the platform and the rail, it is in the way of your shoulders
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
        """Lowgate's signal box: 8 m by 3.8 m, the locking room below in brick, the frame and its levers above behind a band of sliding windows, a hipped slate roof.
        The operating floor is 4 m up and its door is in the end at -X. The levers are along the +Y side. Origin in the middle, at platform level."""
        r = p.rnd; L, W, F, T = 4.0, 1.9, 4.0, 6.75
        # the locking room: brick on a stone foot, blind arched windows with iron frames
        p.box((0, 0, F / 2 - .1), (2 * L - .1, 2 * W - .1, F - .2), "Brick", bev=.02, shade=.8); p.box((0, 0, .25), (2 * L + .16, 2 * W + .16, .5), "Stone", bev=.04)
        [p.box((e * (L - .12), q * (W - .12), 2.0), (.42, .42, 3.7), "Stone", bev=.03) for e in (-1, 1) for q in (-1, 1)]
        def low():
            for x in (-2.4, 0, 2.4):
                n = 9; q = [(x + cos(pi * i / n) * .55, -W + .02, 2.2 + sin(pi * i / n) * .55) for i in range(n + 1)]; p.face([(x + .55, -W + .02, 1.1), *q, (x - .55, -W + .02, 1.1)][::-1], "Glass", .5, out=(x, 9, 2), both=False)
                p.arch(x, .55, 2.2, .2, W + .08, .3, 9); p.box((x, -W, 1.04), (1.5, .24, .14), "Stone", bev=.03); [p.box((x + d, -W - .02, 1.75), (.04, .05, 1.5), "Iron") for d in (-.27, 0, .27)]; [p.box((x, -W - .02, z), (1.08, .05, .04), "Iron") for z in (1.5, 1.95, 2.35)]
        low(); moved(p, low, turn=180)
        # the floor, its iron brackets, and a cleaning walk along each long side
        p.box((0, 0, F - .1), (2 * L + .1, 2 * W + .1, .2), "Planks", bev=.02)
        for q in (-1, 1):
            [p.beam((x, q * W, F - .75), (x, q * (W + .5), F - .16), .06, "Iron", .08) for x in (-3.6, -1.2, 1.2, 3.6)]; p.box((0, q * (W + .3), F - .12), (2 * L, .56, .06), "Planks", bev=.01, shade=.7)
            p.tube([(-L, q * (W + .54), F + .85), (L, q * (W + .54), F + .85)], .022, "Iron", 7); [p.tube([(x, q * (W + .54), F - .1), (x, q * (W + .54), F + .85)], .018, "Iron", 6) for x in (-3.98, -2, 0, 2, 3.98)]
        # above: boarding to the sill, then sashes, some slid open, and small panes over them
        def side(x0, x1, y, doors=0):
            """One wall along X, at y, looking out towards -Y, from x0 to x1."""
            w = x1 - x0; n = round(w / 1.0); s = w / n
            for i in range(int(w / .2)): p.box((x0 + .1 + i * w / int(w / .2), y + .04, F + .42), (w / int(w / .2) - .008, .06, .84), "CarriageWood", bev=.006, shade=r.uniform(.8, 1.1))
            p.box(((x0 + x1) / 2, y + .05, F + .87), (w, .2, .08), "Planks", bev=.02); p.box(((x0 + x1) / 2, y + .05, F + 2.13), (w, .12, .09), "CarriageWood", bev=.01); p.box(((x0 + x1) / 2, y + .05, T - .06), (w, .16, .14), "CarriageWood", bev=.01)
            for i in range(n + 1): p.box((min(max(x0 + i * s, x0 + .06), x1 - .06), y + .05, F + 1.8), (.12, .13, 1.86), "CarriageWood", bev=.01)
            for i in range(n):
                a, b = x0 + i * s + .06, x0 + (i + 1) * s - .06; shut = i % 2 == 0 and r.random() < .75
                for u0, u1, z0, z1, on in ((a, b, F + .92, F + 2.08, shut), (a, b, F + 2.18, T - .14, r.random() < .8)):
                    m = (u0 + u1) / 2; p.box((m, y + .05, (z0 + z1) / 2), (.03, .04, z1 - z0), "CarriageWood", bev=.004) if on or z0 > F + 2 else None
                    if on: p.face([(u0, y + .05, z0), (u1, y + .05, z0), (u1, y + .05, z1), (u0, y + .05, z1)], "Pane", .8, both=True); (p.box((m, y + .05, (z0 + z1) / 2), (u1 - u0, .04, .03), "CarriageWood", bev=.004) if z0 < F + 2 else None)
        side(-L, L, -W); moved(p, lambda: side(-L, L, -W), turn=180); moved(p, lambda: side(-W, W, -L), turn=90)
        def end():
            for a, b in ((-W, -.62), (.62, W)): side(a, b, -L)
            p.box((0, -L + .05, F + 2.42), (1.24, .12, .66), "CarriageWood", bev=.01); [p.box((q * .6, -L + .05, F + 1.05), (.1, .15, 2.1), "Planks", bev=.01) for q in (-1, 1)]
            p.box((-1.12, -L + .16, F + 1.03), (1.02, .04, 2.0), "CarriageWood", bev=.01, shade=.8); p.tube([(-.72, -L + .22, F + .95), (-.72, -L + .22, F + 1.15)], .02, "OldBrass", 7)
        moved(p, end, turn=-90)
        # the roof: hipped, deep eaves, a cowl on the ridge and a chimney for the stove
        E, H, G = .62, 1.35, 1.9; a = [V((-L - E, -W - E, T)), V((L + E, -W - E, T)), V((L + E, W + E, T)), V((-L - E, W + E, T))]; m, n = V((-G, 0, T + H)), V((G, 0, T + H)); T0 = 2.0
        for q in ((a[0], a[1], n, m), (a[1], a[2], n), (a[2], a[3], m, n), (a[3], a[0], m)):
            u = (q[1] - q[0]).normalized(); w = (q[2] - q[0]) - u * (q[2] - q[0]).dot(u); w.normalize(); uv = [((v - q[0]).dot(u) / T0, (v - q[0]).dot(w) / T0) for v in q]; p.face(q, "Slate", .8, uv=uv, out=(0, 0, T), both=False)
        p.face([(-L - E, -W - E, T), (L + E, -W - E, T), (L + E, W + E, T), (-L - E, W + E, T)], "Planks", .6, out=(0, 0, T + 9), both=False)
        for x, y in ((0, 1), (1, 2), (2, 3), (3, 0)): p.beam(a[x], a[y], .1, "Iron", .14)
        for x, y in ((a[0], m), (a[3], m), (a[1], n), (a[2], n), (m, n)): p.beam(x, y, .14, "Iron", .08)
        for x in (-G, G): p.lathe((x, 0, T + H), [(.1, 0), (.06, .12), (.12, .22), (.03, .4), (.02, .95), (0, 1.0)], "Iron", 10)
        p.box((3.1, -.9, T + .95), (.5, .5, 1.5), "Brick", bev=.02); p.box((3.1, -.9, T + 1.72), (.62, .62, .12), "Stone", bev=.03); p.lathe((3.1, -.9, T + 1.78), [(.13, 0), (.1, .4), (.12, .42), (.08, .42)], "Brick", 12)
        def board(): p.box((0, -W - .6, T - .18), (3.4, .06, .56), "Slate", bev=.01, shade=.5); p.box((0, -W - .6, T - .18), (3.52, .05, .66), "Planks", bev=.02); p.box((0, -W - .625, T - .18), (3.36, .04, .5), "Slate", bev=.01, shade=.45); p.text("LOWGATE", (0, -W - .66, T - .18), .42)
        board(); moved(p, board, turn=180)
        # inside. The frame: twenty levers in their quadrant, the third one pulled over and polished by use
        y = W - .62; p.box((0, y, F + .12), (4.6, .56, .24), "Iron", bev=.03); [p.box((0, y + d, F + .26), (4.5, .05, .06), "Iron", bev=.01) for d in (-.2, .2)]
        for i in range(20):
            x = -2.1 + i * .221; t = .26 if i in (3, 8, 9, 15) else -.10; h = (x, y + t * .9, F + 1.12); p.beam((x, y, F + .1), h, .03, "Bright" if i != 6 else "OldBrass", .065); p.tube([(x, h[1], F + 1.08), (x, y + t * 1.12, F + 1.36)], .022, "Bright", 8); p.beam((x + .02, y + t * .55 - .03, F + .62), (x + .02, y + t * .85 - .03, F + .98), .012, "Bright")
            p.box((x, y + t * .5 - .03, F + .55), (.05, .012, .3), ("Cloth", "Cloth", "Dark", "Gilt", "Paper")[i * 7 % 5], bev=.002); p.box((x, y - .3, F + .26), (.12, .02, .09), "OldBrass", bev=.004)
        # the block shelf over it, with its bells and instruments, and the plan of the line
        p.box((0, W - .3, F + 2.02), (5.2, .34, .05), "Planks", bev=.01); [p.beam((x, W - .3, F + 2.0), (x, W - .3, F + 2.7), .03, "Iron") for x in (-2.5, 0, 2.5)]
        for i, x in enumerate((-2.2, -1.45, -.7, .1, .85, 1.6, 2.25)):
            if i % 3 == 1: p.box((x, W - .3, F + 2.12), (.26, .2, .14), "CarriageWood", bev=.01); p.lathe((x, W - .3, F + 2.2), [(.02, 0), (.02, .06), (.11, .07), (.10, .13), (.05, .18), (0, .19)], "OldBrass", 14)
            else: p.box((x, W - .3, F + 2.24), (.34, .22, .4), "CarriageWood", bev=.02); p.tube([(x, W - .41, F + 2.28), (x, W - .425, F + 2.28)], .12, "Paper", 18); p.beam((x, W - .43, F + 2.2), (x + .05 * (i % 2 * 2 - 1), W - .43, F + 2.37), .014, "Dark", .008); p.tube([(x, W - .415, F + 2.28), (x, W - .43, F + 2.28)], [.14, .125], "OldBrass", 18, cap=False)
        # stove, desk with the train register, stool, lamp, lockers
        p.lathe((3.1, -.9, F), [(.24, 0), (.24, .05), (.18, .08), (.24, .16), (.27, .4), (.22, .7), (.24, .74), (.1, .8)], "Iron", 16); p.tube([(3.1, -.9, F + .78), (3.1, -.9, T + .1)], .07, "Iron", 12)
        p.box((-1.3, -W + .42, F + .5), (1.5, .56, 1.0), "CarriageWood", bev=.02); p.box((-1.3, -W + .42, F + 1.04), (1.6, .64, .06), "Planks", (6, 0, 0), .015); p.box((-1.45, -W + .4, F + 1.09), (.56, .38, .03), "Paper", (6, 0, 4), .004); p.box((-.9, -W + .4, F + 1.09), (.2, .28, .02), "Paper", (6, 0, -14), .002)
        p.box((1.1, -W + .34, F + .24), (1.9, .44, .48), "Planks", bev=.02, shade=.8); p.lathe((-.2, -.7, F), [(.18, 0), (.16, .04), (.03, .08), (.03, .5), (.19, .52), (.19, .58), (0, .59)], "Planks", 14)
    @piece
    def St_Growth(p):
        """What came through the roof: a trunk that hangs from the cave above and has slumped to one side, spreading over the platform and both lines. Origin at platform level under the hole.
        Nothing in it repeats: a few great limbs, wiry ones round them, knots where it has healed and swellings that have burst, and ends torn off in the air."""
        r = p.rnd; lean = lambda z: V((1.5 * sin(z * .16) + .35 * sin(z * .55 + 1), -1.1 * sin(z * .12 + .4), 0))
        def limb(a0, turn, off, r0, r1, z0, z1, z2=37.):
            """One limb wandering down from z1 to z0, its thickness changing without any rhythm."""
            n = int((z1 - z0) / .30); ph = r.uniform(0, 99); pts, rad = [], []
            for i in range(n + 1):
                f = i / n; z = z1 + (z0 - z1) * f; up = max(0., (z - 10) / 27); a = a0 + turn * f + .9 * N(V((f * 3.1, ph, 0))); d = off * (.55 + .9 * abs(N(V((f * 5.3, ph, 7))))) + up ** 1.5 * (6 + 4 * abs(sin(ph)))
                pts.append(lean(min(z, 12)) + V((cos(a) * d, sin(a) * d, z)))
                w = 1 + .75 * N(V((f * 7.7, ph, 3))) + .55 * max(0, N(V((f * 17., ph, 5)))) ; rad.append(max(.025, (r0 + (r1 - r0) * f) * max(.35, w)))
            p.tube(pts, rad, "Growth", 11); return pts, rad
        big = [limb(.3, 2.6, .75, .95, .52, .4, 37), limb(2.6, 1.3, .9, .6, .74, .2, 37), limb(4.4, 3.4, .55, .42, .30, .3, 37)]
        for i in range(4): limb(r.uniform(0, 6.3), r.uniform(-3, 4), r.uniform(.7, 1.3), r.uniform(.14, .3), r.uniform(.08, .22), r.uniform(.2, 1.2), 37)
        for i in range(6): limb(r.uniform(0, 6.3), r.uniform(-2, 5), r.uniform(1.0, 1.7), .06, .035, r.uniform(2.2, 9.5), 37)  # thin ones, some of them torn off half way down
        for a, e, w in ((.4, 5.2, .62), (1.5, 2.6, .30), (2.2, 4.1, .24), (3.3, 6.0, .44), (3.9, 2.2, .52), (5.1, 3.4, .20), (5.6, 4.6, .34)):  # roots, no two alike
            q, ph, b = [], r.uniform(0, 99), lean(1.2)
            for i in range(13): f = i / 12; d = .5 + (e - .5) * f; t = a + .8 * N(V((f * 2.2, ph, 0))); q.append(V((b.x + cos(t) * d, b.y + sin(t) * d * .8, max(.03, 1.9 * (1 - f) ** 2.6 + .30 * max(0, N(V((f * 6, ph, 4))))))))
            p.tube(q, [max(.03, w * (1 - f / 13) ** .8 * (1 + .8 * N(V((f * .9, ph, 2))))) for f in range(13)], "Growth", 10)
        for z, a, w, d in ((1.0, .8, .95, .5), (2.3, 3.6, .50, .9), (3.1, 5.4, 1.15, .7), (4.0, 2.0, .34, 1.1), (6.2, 1.1, .82, .8), (6.9, 4.3, .42, 1.2), (9.6, 3.0, 1.3, .6), (10.4, 5.2, .55, 1.1)):  # knots
            c = lean(z) + V((cos(a) * d, sin(a) * d, z)); k.blob(p, c, w, r.uniform(.8, 1.5)); [k.blob(p, c + V((r.gauss(0, w * .6), r.gauss(0, w * .6), r.gauss(0, w * .6))), w * r.uniform(.2, .5), r.uniform(.8, 1.4)) for _ in range(r.randint(1, 4))]
        for i in range(9):  # strings of it hanging from where it is torn
            z, a = r.uniform(5, 13), r.uniform(0, 6.3); c = lean(min(z, 12)) + V((cos(a) * 1.1, sin(a) * 1.1, z)); g = r.uniform(.8, 3.6); o = V((cos(a), sin(a), 0)) * r.uniform(.5, 1.9); q = [c + o * sin(f / 9 * 1.5) - V((0, 0, g * (f / 9) ** 1.7)) for f in range(10)]; p.tube(q, [r.uniform(.05, .12) * (1 - f / 13) + (.09 if f == 8 and i % 3 == 0 else 0) for f in range(10)], "Growth", 8)
        for a, e, z in ((.6, 12.5, 18.4), (2.0, 8, 19.5), (2.9, 11, 18.9), (4.6, 13, 17.4), (5.3, 7.5, 19.6)): k.strand(p, lean(11) + V((cos(a), sin(a), r.uniform(9.5, 14))), (cos(a + .3) * e, sin(a + .3) * e * .95, z), r.uniform(.12, .42), r.uniform(.05, .2), r.uniform(.4, 2.2), r, .3, .7, r.randint(0, 3))
    @piece
    def St_Sacs(p):
        """Ichor sacs on the trunk, glowing: three clutches of them, all sizes, and long stretches with none."""
        r = p.rnd; lean = lambda z: V((1.5 * sin(z * .16) + .35 * sin(z * .55 + 1), -1.1 * sin(z * .12 + .4), 0))
        for z, a, n in ((1.7, 5.9, 5), (5.1, 2.7, 9), (8.3, .4, 4)):
            for i in range(n): s = .62 * r.random() ** 1.8 + .09; b = a + r.gauss(0, .55); h = z + r.gauss(0, .55); k.sac(p, lean(h) + V((cos(b) * 1.35, sin(b) * 1.3, h)), s, r.uniform(1.0, 1.9))

    # ---------------------------------------------------------------- what the passengers left, and what the company put up for them
    def poster(p, i, framed):
        """One of eight posters, 1.25 m by 2 m, a corner of it coming away. Its middle is the origin; the wall is at y = 0."""
        r = p.rnd; c, w = i % 4, i // 4; n, m = 6, 10; g = {}; cx, cz = r.choice((-1, 1)), r.choice((-1, 1)); far = 0 if framed else r.uniform(.18, .36)
        for a in range(n + 1):
            for b in range(m + 1): x, z = a / n - .5, b / m - .5; t = max(0, far - math.hypot((cx * .5 - x) * 1.25, (cz * .5 - z) * 2)) if far else 0; g[a, b] = (V((x * 1.25 - cx * t * .35, -.014 - t * .9 * t - (.006 * abs(N(V((x * 5, z * 5, i)))) if not framed else 0), z * 2.0 - cz * t * .25)), ((c + (a / n)) / 4, 1 - (w * 1024 + 819 * (1 - b / m)) / 2048))
        for a in range(n):
            for b in range(m): q = [g[a, b], g[a + 1, b], g[a + 1, b + 1], g[a, b + 1]]; p.face([v for v, _ in q], "Posters", 1., False, [u for _, u in q])
        if framed: p.box((0, .02, 0), (1.42, .05, 2.17), "Planks", bev=.01, shade=.6); [p.box((q * .68, -.02, 0), (.1, .06, 2.2), "CarriageWood", bev=.015) for q in (-1, 1)]; [p.box((0, -.02, q * 1.05), (1.46, .06, .1), "CarriageWood", bev=.015) for q in (-1, 1)]
    for i in range(8):
        for framed in (False, True):
            def one(p, i=i, framed=framed): poster(p, i, framed)
            one.__name__ = f"St_Poster_{i + 1}" + ("_Framed" if framed else ""); piece(one)
    @piece
    def St_Hoarding(p):
        """A stand of posters on the platform, 3.4 m wide, two on each side."""
        [p.box((x, 0, 1.45), (.14, .14, 2.9), "Iron", bev=.02) for x in (-1.62, 0, 1.62)]; [p.box((x, 0, .05), (.3, .9, .1), "Iron", bev=.03) for x in (-1.62, 0, 1.62)]; p.box((0, 0, 1.6), (3.2, .06, 2.3), "Planks", bev=.01, shade=.6); p.box((0, 0, 2.86), (3.5, .2, .16), "Iron", bev=.03)
        for s, (a, b) in ((0, (0, 5)), (180, (3, 6))):
            for x, i in ((-.8, a), (.8, b)): moved(p, lambda: moved(p, lambda: poster(p, i, False), (x, -.035, 1.6)), turn=s)
    @piece
    def St_GreatClock(p):
        """The station's great clock, 2.6 m across with a face each way along the platforms, hung from the roof on four rods. It stopped at ten past eleven. Origin in its middle; the rods go up 8.6 m."""
        R = 1.18; n = 48
        for q in (-1, 1):
            f = lambda a, d, e=0.: V((q * (.30 + e), cos(a) * d, sin(a) * d)); p.tube([(q * .26, 0, 0), (q * .30, 0, 0)], R, "Paper", n, 1.6); p.tube([f(2 * pi * i / n, R + .05) for i in range(n + 1)], .075, "OldBrass", 9); p.tube([f(2 * pi * i / n, R * .60, .006) for i in range(n + 1)], .010, "Dark", 5); p.tube([f(2 * pi * i / n, R * .97, .006) for i in range(n + 1)], .010, "Dark", 5)
            for i in range(60): a = i * pi / 30; p.beam(f(a, R * .90, .008), f(a, R * .96, .008), .035 if i % 5 == 0 else .012, "Dark", .008)
            for i, t in enumerate(("XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI")): a = pi / 2 - q * i * pi / 6; moved(p, lambda: p.text(t, (q * cos(a) * R * .75, 0, sin(a) * R * .75), .25, "Dark", squash=.7), (q * .312, 0, 0), 90 * q)
            for h, d, w in ((11 + 10 / 60, .62, .10), (2., 1.0, .06)): a = pi / 2 - q * h * pi / 6; p.beam(f(a + pi, .22, .03), f(a, d, .03), w, "Dark", .02); c = f(a, d * .72, .03); p.tube([c + V((-.01, 0, 0)), c + V((.01, 0, 0))], w * 1.1, "Dark", 14)
            p.tube([f(0, 0, .02), f(0, 0, .07)], .08, "OldBrass", 14)
        p.tube([(-.28, 0, 0), (.28, 0, 0)], R + .10, "Iron", n, cap=False); p.box((0, 0, R + .24), (.5, 1.1, .3), "Iron", bev=.05); p.box((0, 0, -R - .2), (.4, .8, .22), "Iron", bev=.05); p.lathe((0, 0, -R - .75), [(0, 0), (.07, .1), (.12, .26), (.05, .38), (.1, .46)], "OldBrass", 14)
        for y in (-.42, .42): [p.tube([(x, y, R + .3), (x, y * 1.6, 8.6)], .028, "Iron", 8) for x in (-.18, .18)]
        for q in (-1, 1): p.tube([(0, q * (R + .12) * cos(.5), (R + .12) * sin(.5)), (0, q * 1.7, 1.05), (0, q * 1.62, 1.5), (0, q * 1.35, 1.42), (0, q * .5, R + .3)], .035, "Iron", 8)
        p.box((0, 0, 4.4), (.12, 1.5, .1), "Iron", bev=.02)
    # ---------------------------------------------------------------- underfoot. All of it lies flat enough to walk over
    def leaf(p, x, y, w, h, mat, cell=None):
        """A sheet of paper on the ground, a little creased. cell: which poster it is a torn piece of."""
        r = p.rnd; a = r.uniform(0, 2 * pi); c, s, n = cos(a), sin(a), 3; z = .006 + r.random() * .008; fold = r.uniform(.004, .035); g = {}
        for i in range(n + 1):
            for j in range(n + 1): u, v = (i / n - .5) * w * (1 - (.18 * r.random() if cell is not None else 0)), (j / n - .5) * h * (1 - (.18 * r.random() if cell is not None else 0)); g[i, j] = (x + u * c - v * s, y + u * s + v * c, z + fold * (abs(i / n - .4) ** 1.5 + r.random() * .15))
        sh = r.uniform(.28, .62) if mat == "Paper" else r.uniform(.5, .95); u0, v0 = r.random() * .6, r.random() * .6
        for i in range(n):
            for j in range(n):
                uv = [((cell % 4 + u0 + .4 * p_ / n) / 4, 1 - (cell // 4 * 1024 + 819 * (1 - v0 - .4 * q_ / n)) / 2048) for p_, q_ in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))] if cell is not None else None
                p.face([g[i, j], g[i + 1, j], g[i + 1, j + 1], g[i, j + 1]], mat, sh, True, uv, both=True)
    def shards(p, n, R, big=.16):
        """Broken roof glass."""
        r = p.rnd
        for _ in range(n): x, y, a, w = r.gauss(0, R * .4), r.gauss(0, R * .4), r.uniform(0, 6.3), r.uniform(.03, big); t = r.uniform(0, .02); p.face([(x + cos(a + b) * w * k_, y + sin(a + b) * w * k_, .006 + t * i) for i, (b, k_) in enumerate(((0, 1), (2.0, .7), (3.9, .9)))], "Glass", r.uniform(.6, 1.2), both=True)
    def grit(p, n, R, mats=("Stone",), lo=.012, hi=.05):
        r = p.rnd
        for _ in range(n): w = lo + (hi - lo) * r.random() ** 2.5; p.box((r.gauss(0, R * .42), r.gauss(0, R * .42), w * .3), (w * r.uniform(.8, 1.5), w, w * .7), r.choice(mats), (r.uniform(-20, 20), r.uniform(-20, 20), r.uniform(0, 180)), w * .2, shade=r.uniform(.5, 1))
    def bottle(p, x, y, s=1.):
        """On its side, where it rolled."""
        a = p.rnd.uniform(0, 6.3); d = V((cos(a), sin(a), 0)); o = V((x, y, .036 * s)); p.tube([o, o + d * .15 * s, o + d * .19 * s, o + d * .27 * s], [.036 * s, .036 * s, .014 * s, .014 * s], "Glass", 9)
    @piece
    def St_Litter_A(p):
        """What a crowd drops: tickets, handbills torn from the walls, a glove, a hat somebody stood on. 3 m across."""
        r = p.rnd
        for _ in range(24): k.loose(p, r.gauss(0, .75), r.gauss(0, .6), r, "station", cell=r.choice(("ticket_0", "ticket_0", "ticket_2", "ticket_5")))
        for _ in range(9): leaf(p, r.gauss(0, .8), r.gauss(0, .7), r.uniform(.2, .34), r.uniform(.2, .4), "Posters", r.randrange(8))
        for _ in range(7): k.loose(p, r.gauss(0, .8), r.gauss(0, .7), r, "station")
        p.lathe((.5, -.35, 0), [(.01, .002), (.17, .002), (.18, .012), (.10, .02), (.105, .06), (.09, .085), (0, .08)], "Dark", 18); p.tube([(-.6, .3, .015), (-.52, .33, .022), (-.43, .33, .018)], [.03, .042, .036], "Walnut", 8); [p.tube([(-.43, .33 + d, .016), (-.34, .33 + d * 2.0, .012)], .010, "Walnut", 6) for d in (-.026, -.009, .009, .026)]; grit(p, 26, 1.4)
    @piece
    def St_Litter_B(p):
        """Newspapers, bottles, a shoe, a broken umbrella. 3 m across."""
        r = p.rnd
        for x, y in ((-.5, .2), (.6, .4), (.1, -.6)):
            for _ in range(5): k.loose(p, x + r.gauss(0, .16), y + r.gauss(0, .16), r, "station", cell=r.choice(("news_0", "news_1", "news_2", "column")))
        for _ in range(5): bottle(p, r.gauss(0, .8), r.gauss(0, .6), r.uniform(.8, 1.1))
        for i in range(8): a = i * pi / 4 + r.gauss(0, .12); p.tube([(.75, -.4, .03), (.75 + cos(a) * .2, -.4 + sin(a) * .2, .07), (.75 + cos(a) * .42, -.4 + sin(a) * .42, .012)], .004, "Iron", 5)
        p.tube([(.75, -.4, .03), (.2, -.15, .02)], .009, "Planks", 6); p.box((-.75, -.35, .035), (.25, .08, .05), "Dark", (0, 0, 35), .02); shards(p, 14, 1.4, .06); grit(p, 30, 1.5)
    @piece
    def St_Litter_C(p):
        """Under the broken roof: glass, slate, flakes of rust and dirt. 4 m across."""
        r = p.rnd; shards(p, 90, 2.0, .20); grit(p, 90, 2.0, ("Stone", "Iron", "Slate"), .015, .09)
        for _ in range(5): p.box((r.gauss(0, .9), r.gauss(0, .9), .02), (r.uniform(.4, 1.1), .025, .03), "Iron", (r.uniform(-1, 1), 0, r.uniform(0, 180)), .004)
        for _ in range(8): p.box((r.gauss(0, .9), r.gauss(0, .9), .012), (r.uniform(.12, .3), r.uniform(.1, .2), .012), "Slate", (r.uniform(-4, 4), r.uniform(-4, 4), r.uniform(0, 180)), .002)
    @piece
    def St_Coal(p):
        """Coal shaken off a tender. 2.4 m across."""
        grit(p, 150, 1.2, ("Dark",), .02, .13)
    @piece
    def St_Ballast(p):
        """Loose stones, clinker and oily rag along the line, 7 m by 1.6 m."""
        r = p.rnd
        for _ in range(170): w = .03 + .10 * r.random() ** 2; p.box((r.uniform(-3.5, 3.5), r.gauss(0, .42), w * .25), (w * r.uniform(.8, 1.5), w, w * .8), r.choice(("Stone", "Stone", "Dark", "Slate")), (r.uniform(-25, 25), r.uniform(-25, 25), r.uniform(0, 180)), w * .22, shade=r.uniform(.4, .9))
        for _ in range(3): leaf(p, r.uniform(-3, 3), r.gauss(0, .4), .3, .4, "Cloth")
        p.tube([(-1.2, .5, .02), (-.5, .62, .02)], .013, "Iron", 7); p.box((1.4, -.4, .03), (.16, .10, .05), "Iron", (0, 0, 30), .01)
    @piece
    def Ex_Litter_A(p):
        """Share certificates and ledgers, thrown down the day the prices stopped. 3 m across."""
        r = p.rnd
        for _ in range(22): k.loose(p, r.gauss(0, .8), r.gauss(0, .65), r, "exchange")
        for x, y, a in ((-.5, -.3, 20), (.55, .25, -50), (.1, .7, 80)): p.box((x, y, .02), (.32, .24, .035), "Walnut", (0, 0, a), .006, shade=.7); p.box((x, y, .022), (.30, .245, .026), "Paper", (0, 0, a), .002)
        moved(p, lambda: (p.box((-.13, 0, .022), (.25, .34, .03), "Paper", (0, 7, 0), .004), p.box((.13, 0, .022), (.25, .34, .03), "Paper", (0, -7, 0), .004), p.box((0, 0, .005), (.54, .36, .008), "Walnut", bev=.002)), (.75, -.6, 0), 35); grit(p, 14, 1.4)
    @piece
    def Ex_Litter_B(p):
        """A top hat, a cane, pens, coppers nobody stopped for, torn bills. 3 m across."""
        r = p.rnd
        for _ in range(20): x, y = r.gauss(0, .7), r.gauss(0, .6); p.tube([(x, y, .002), (x, y, .006)], .015, "OldBrass", 9)
        for _ in range(14): k.loose(p, r.gauss(0, .8), r.gauss(0, .7), r, "exchange")
        for _ in range(5): leaf(p, r.gauss(0, .8), r.gauss(0, .7), .3, .36, "Posters", r.randrange(8))
        p.lathe((-.55, .25, 0), [(.01, .002), (.16, .002), (.165, .014), (.10, .018), (.095, .10), (.105, .13), (0, .132)], "Dark", 20); p.tube([(.1, -.5, .014), (.95, -.2, .014)], .012, "Dark", 7); p.tube([(.95, -.2, .014), (.99, -.185, .014)], .02, "OldBrass", 9); bottle(p, -.3, -.6); shards(p, 10, 1.3, .06); grit(p, 18, 1.4)
    def bag(p, c, d, kind, a, tip=0.):
        """One piece of luggage: c the middle of its underside, d its size, a which way it faces."""
        r = p.rnd; x, y, z = c; L, W, H = d; o = lambda q, s, m, b=.02, sh=1.: p.box((x + math.cos(math.radians(a)) * q[0] - math.sin(math.radians(a)) * q[1], y + math.sin(math.radians(a)) * q[0] + math.cos(math.radians(a)) * q[1], z + q[2]), s, m, (0, 0, a), b, shade=sh)
        if kind == "trunk":
            o((0, 0, H * .36), (L, W, H * .72), "CarriageWood", .02, r.uniform(.6, 1)); o((0, 0, H * .87), (L + .01, W + .01, H * .24), "CarriageWood", .05, r.uniform(.6, .9)); [o((q * L * .33, 0, H * .5), (.05, W + .03, H + .015), "Planks", .008) for q in (-1, 0, 1)]; [o((q * L / 2, w * W / 2, H * v), (.07, .07, .07), "OldBrass", .02) for q in (-1, 1) for w in (-1, 1) for v in (.04, .96)]; o((0, -W / 2, H * .70), (.12, .03, .13), "OldBrass", .01)
        elif kind == "case":
            o((0, 0, H / 2), (L, W, H), r.choice(("Cloth", "Canvas", "Planks")), .035, r.uniform(.5, .9)); [o((q * L * .3, 0, H / 2), (.045, W + .016, H + .016), "Walnut", .006) for q in (-1, 1)]; [o((q * L * .47, w * W * .46, H / 2), (.06, .06, H + .012), "Walnut", .02) for q in (-1, 1) for w in (-1, 1)]; o((0, -W / 2 - .015, H * .8), (.2, .03, .03), "Walnut", .01)
        elif kind == "hat": p.lathe((x, y, z), [(.01, 0), (W / 2, .0), (W / 2, H * .72), (W / 2 + .012, H * .72), (W / 2 + .012, H), (.01, H + .004)], "Paper" if r.random() < .5 else "Cloth", 22, r.uniform(.6, 1.)); p.tube([(x + cos(i * pi / 11) * (W / 2 + .014), y + sin(i * pi / 11) * (W / 2 + .014), z + H * .4) for i in range(23)], .008, "Cloth", 5)
        elif kind == "carpet":
            n = 9; [o((0, 0, H * (i + .5) / n), (L * (1 - .35 * abs(i / n - .35) ** 1.5), W * (1 - .75 * (i / n) ** 2.2), H / n + .012), "Cloth", .02, .6 + .35 * (i % 3 == 1)) for i in range(n)]; o((0, 0, H), (L * .72, .05, .04), "OldBrass", .01); p.tube([(x + math.cos(math.radians(a)) * L * .22 * cos(t * pi / 8), y + math.sin(math.radians(a)) * L * .22 * cos(t * pi / 8), z + H + .17 * sin(t * pi / 8)) for t in range(9)], .014, "Walnut", 7)
    @piece
    def St_Luggage_A(p):
        """A family's boxes, stacked and waiting: 2.6 m across."""
        for q in (((-.6, .1, 0), (1.05, .6, .62), "trunk", 6), ((.55, .15, 0), (.95, .56, .55), "trunk", -9), ((-.62, .1, .64), (.75, .46, .24), "case", 14), ((-.58, .12, .89), (.60, .40, .20), "case", -4), ((.5, .15, .57), (.0, .40, .24), "hat", 0), ((.95, -.45, 0), (.62, .22, .44), "case", 30), ((-.2, -.5, 0), (.55, .30, .38), "carpet", 12), ((.52, .15, .82), (.0, .30, .18), "hat", 0)): bag(p, *q)
        p.tube([(.02, -.32, .03), (.30, -.1, .86)], .016, "Dark", 7); p.tube([(.30, -.1, .86), (.33, -.08, .94), (.38, -.06, .93), (.37, -.07, .87)], .013, "Planks", 7)
    @piece
    def St_Luggage_B(p):
        """Dropped at a run: cases on their sides, one burst, a bird cage and a child's bear."""
        for q in (((-.7, .2, 0), (.72, .46, .22), "case", 40), ((.2, .5, 0), (.66, .24, .46), "case", -20), ((.75, -.2, 0), (.95, .55, .55), "trunk", 62), ((-.2, -.45, 0), (.5, .28, .36), "carpet", 75), ((-1.05, -.45, 0), (0, .38, .22), "hat", 0)): bag(p, *q)
        c = V((-.35, .1, 0)); n = 14; [p.tube([c + V((cos(2 * pi * i / n) * .19, sin(2 * pi * i / n) * .19, .03)), c + V((cos(2 * pi * i / n) * .19, sin(2 * pi * i / n) * .19, .34)), c + V((cos(2 * pi * i / n) * .12, sin(2 * pi * i / n) * .12, .47)), c + V((0, 0, .52))], .005, "OldBrass", 5) for i in range(n)]; p.lathe(tuple(c), [(.01, 0), (.21, 0), (.21, .04), (.01, .04)], "OldBrass", 18); p.tube([c + V((0, 0, .5)), c + V((.03, 0, .58)), c + V((0, 0, .62)), c + V((-.03, 0, .58)), c + V((0, 0, .5))], .008, "OldBrass", 6)
        b = V((.25, -.35, .0)); bear = lambda o, w, s=1.: p.lathe(tuple(b + V(o) - V((0, 0, w * s))), [(max(.004, w * sin(pi * i / 8)), w * s * (1 - cos(pi * i / 8))) for i in range(9)], "Cloth", 12, .8)
        bear((0, 0, .11), .10, 1.15); bear((0, -.01, .28), .078); [bear((q * .06, 0, .35), .03) for q in (-1, 1)]; [bear((q * .11, -.04, .15), .036, 1.5) for q in (-1, 1)]; [bear((q * .07, -.12, .04), .042) for q in (-1, 1)]
    @piece
    def St_Luggage_C(p):
        """Two trunks on end and a hat box, against a wall."""
        for q in (((-.45, 0, 0), (.62, .55, 1.05), "trunk", 3), ((.35, .02, 0), (.9, .5, .5), "trunk", -5), ((.3, .02, .52), (.7, .44, .22), "case", 8), ((.95, -.1, 0), (0, .42, .26), "hat", 0), ((.9, -.1, .27), (0, .34, .2), "hat", 0), ((-.42, 0, 1.07), (.5, .32, .16), "case", 24)): bag(p, *q)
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
