"""The ways out in the south of the ring, each made of what its district had: the Gardens' ascending room, the hoist that brought the Gaol its stone, the trap the star of the Theatre rose
through, and the Infirmary's furnace chimney. And the shafts that those and the pit's old lift go up. exits.py puts them on the map, Content/Data/exits.tsv tells the game where you stand, and trip.py what each one does."""
import math
from math import sin, cos, pi


def over(cave):
    """Where a lift goes up through a cave's roof, in the cave's own metres."""
    import exits, ways_kit; layout, n = {"Go_Cave": ("gaol", "Out_Hoist"), "Ga_Cave": ("gardens", "Out_Room"), "Th_Cave": ("theatre", "Out_Trap")}[cave]; q = ways_kit.stands(layout, cave).inverted() @ ways_kit.V((*exits.WHERE[n][:2], 0)); return q.x, q.y


def add(k):
    piece, V = k.piece, k.V
    def bell(p, x, y, h=1.9):
        """A bell on a post, to call with."""
        p.box((x, y, h / 2), (.12, .12, h), "Planks", bev=.012, shade=.7); p.beam((x, y, h - .06), (x, y - .34, h - .06), .05, "Iron"); p.lathe((x, y - .28, h - .36), [(.13, 0), (.115, .03), (.08, .14), (.06, .2), (0, .23)], "OldBrass", 14); p.tube([(x, y - .28, h - .4), (x, y - .28, h - .78)], .008, "Cloth", 5)
    def bag(p, c, s, r):
        """A sandbag hung by its neck: c is the knot."""
        p.lathe(c - V((0, 0, .52 * s)), [(.02, 0), (.13 * s, .03 * s), (.165 * s, .16 * s), (.14 * s, .32 * s), (.05 * s, .44 * s), (.035 * s, .47 * s), (.07 * s, .54 * s)], "Canvas", 10, r.uniform(.5, .75))
    # ---------------------------------------------------------------- the shafts the four lifts go up: Content/Python/lifts.py moves the cages
    def lining(p, z0, z1, R, mats, square=False, bulge=.75, built=7., seed=0.):
        """The inside of a shaft: masonry where people began it, then the living rock they gave up on, which only ever swells away from the cage. Dark at the top. Seen from inside only."""
        n, m = 40, round((z1 - z0) / .8); N = k.mathutils.noise.noise; low, wet = mats; g = {}
        for j in range(m + 1):
            z = z0 + (z1 - z0) * j / m
            for i in range(n):
                a = 2 * pi * i / n; d = V((cos(a), sin(a), 0)); r = R / max(abs(d.x), abs(d.y)) if square else R; q = d * r + V((0, 0, z)); f = k.cave_noise(q.x + 60 + seed, q.y, z, 3.4); fine = abs(N(V((d.x * 2.2 + seed, d.y * 2.2, z * .5))))
                edge = z0 + built + 2.4 * N(V((d.x * 1.4 + seed, d.y * 1.4, 3.))); t = k.smooth01((z - edge) / 1.2)
                g[i, j] = q + d * t * bulge * (.12 + .88 * (1 - f)), t, (.75 * (1 - t) + t * (.2 + .95 * f * (.5 + fine))) * (1 - k.smooth01((z - z1 + 16) / 13) * .97)
        for j in range(m):
            for i in range(n):
                e = (i + 1) % n; c = [g[i, j], g[e, j], g[e, j + 1], g[i, j + 1]]; o = sum((q[0] for q in c), V()) / 4; rock = sum(q[1] for q in c) / 4 > .3; w = 4 if rock else 2
                p.face([q[0] for q in c], wet if rock else low, [q[2] for q in c], True, [((i + u) * round(2 * pi * R / w) / n, (z0 + (z1 - z0) * (j + v) / m) / w) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))], out=V((o.x * 9, o.y * 9, o.z)), both=False)
        p.face([g[i, m][0] for i in range(n)], low, .01, out=(0, 0, z1 + 9), both=False)
    def lip(p, z0, R, mat, high=5., deep=.5):
        """Where a round shaft comes out through the roof of the cave: a collar of masonry hanging out of the flesh, with an iron ring to it."""
        n = 40; ring = lambda r, z: [V((r * cos(2 * pi * i / n), r * sin(2 * pi * i / n), z)) for i in range(n)]; A, B, C = ring(R, z0), ring(R + deep, z0), ring(R + deep, z0 + high)
        for i in range(n):
            e = (i + 1) % n; u = 2 * pi * (R + deep) / n; p.face([A[i], A[e], B[e], B[i]], mat, .6, out=(0, 0, z0 + 9), both=False); p.face([B[i], B[e], C[e], C[i]], mat, .7, False, [(i * u / 2, 0), ((i + 1) * u / 2, 0), ((i + 1) * u / 2, high / 2), (i * u / 2, high / 2)], out=(0, 0, z0 + high / 2), both=False)
        for z in (z0 + .12, z0 + 1.5): p.tube([*ring(R + deep + .02, z), ring(R + deep + .02, z)[0]], .09, "Iron", 6)
    def fittings(p, z0, z1, R, seed=0, square=False):
        """What you pass on the way up: iron rings, a ladder nobody has used, and roots that came in where the masonry stops."""
        r = p.rnd; n = 40; at = lambda a, s=0.: V((cos(a), sin(a), 0)) * ((R + s) / (max(abs(cos(a)), abs(sin(a))) if square else 1))
        for z in range(round(z0) + 3, round(z1) - 8, 6): q = [at(2 * pi * i / n, -.03) + V((0, 0, z)) for i in range(n + 1)] if not square else [V((x * (R - .03), y * (R - .03), z)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]; p.tube(q, .06, "Iron", 6)
        a = pi / 2 + .5; c, d = at(a, -.14), V((-sin(a), cos(a), 0)) if not square else V((1, 0, 0)); top = z1 - 14
        for q in (-.2, .2): p.tube([c + d * q + V((0, 0, z0 + .5)), c + d * q + V((0, 0, top))], .022, "Iron", 5)
        for i in range(int((top - z0 - .5) / .33)):
            if r.random() > .12: p.tube([c - d * .2 + V((0, 0, z0 + .6 + i * .33)), c + d * .2 + V((0, 0, z0 + .6 + i * .33))], .013, "Iron", 5)
        for i in range(5):  # these stay against the wall
            b = i * 2 * pi / 5 + seed + .3; z = z0 + r.uniform(3, 9); k.cord(p, [at(b + j * .28 * (-1) ** i, .02) + V((0, 0, z + j * 2.6)) for j in range(int((z1 - 12 - z) / 2.6))], [.05, .13, .08, .14, .05] if square else [.07, .2, .13, .22, .08], mat="CaveFlesh", n=8, step=.6)
    def grille(p, w, z, thick, bars):
        """An open iron roof, so that you can see where you are going."""
        for q in (-1, 1): p.beam((-w, q * (w - thick / 2), z), (w, q * (w - thick / 2), z), thick, "Iron", bev=.01); p.beam((q * (w - thick / 2), -w, z), (q * (w - thick / 2), w, z), thick, "Iron", bev=.01)
        p.beam((-w, 0, z), (w, 0, z), thick, "Iron", bev=.01); [p.tube([(-w + 2 * w * (i + 1) / (bars + 1), -w, z), (-w + 2 * w * (i + 1) / (bars + 1), w, z)], .014, "Iron", 6) for i in range(bars)]
    def rails(p, x, z0, z1, r=.05): [p.tube([(q * x, 0, z0), (q * x, 0, z1)], r, "Iron", 8) for q in (-1, 1)]
    SHAFTS = {"Out_Shaft_Lift": (41.7, 95., 1.85, ("Brick", "CaveFlesh"), True, .3), "Out_Shaft_Hoist": (24.6, 82., 2.3, ("MossStone", "CaveFlesh"), False, .75), "Out_Shaft_Trap": (30.6, 88., 2.3, ("Brick", "CaveFlesh"), False, .75), "Out_Shaft_Room": (37.6, 92., 2.5, ("TileGreen", "CaveFlesh"), False, .75)}   # from the floor: where it starts and ends, how wide, what of
    def shaft(n):
        z0, z1, R, mats, square, bulge = SHAFTS[n]; seed = len(n) * 7.3
        def make(p):
            lining(p, z0, z1, R, mats, square, bulge, 8., seed); fittings(p, z0, z1, R, seed, square)
            if not square: lip(p, z0, R, mats[0])
            rails(p, {"Out_Shaft_Lift": 1.62, "Out_Shaft_Hoist": 1.16, "Out_Shaft_Trap": 1.3, "Out_Shaft_Room": 1.45}[n], z0 if square else z0 - .5, z1)
        make.__name__ = n; make.__doc__ = "The shaft over one of the lifts. Origin on the floor under the middle of it."; piece(make)
    [shaft(n) for n in SHAFTS]
    # ---------------------------------------------------------------- the old lift in the pit
    @piece
    def Lift_Rails(p):
        """What stays when the pit's lift is away: the guide rails, the stops, and a bell to ring for it. Origin as the cage's."""
        for x in (-1.624, 1.624): p.box((x, 0, 21), (.16, .2, 42.), "Iron", bev=.01); [p.beam((x * 1.1, 0, z * 3), (x * 1.1, 0, z * 3 + .1), .3, "Plate") for z in range(1, 14)]
        for x in (-1.624, 1.624): p.beam((x, .1, 1.4), (x, 1.5, 0), .1, "Iron"); p.box((x, 0, .06), (.5, .5, .12), "Plate", bev=.01)
        for q in (-1, 1): p.box((q * .9, 0, .05), (.3, 1.9, .1), "Planks", bev=.01)
        bell(p, 2.15, -1.2)
    @piece
    def Lift_Car(p):
        """The cage of the pit's lift, which lifts.py moves."""
        k.lift_cage(p, 48., rails=False)
    # ---------------------------------------------------------------- the Gardens' ascending room
    @piece
    def Out_Room(p):
        """The Gardens' ascending room, a penny a ride: a cast iron tower that goes up 40 m into the roof of the cave, with a round canopy over the landing. You walk in from -Y. Origin on the lawn under the middle."""
        r = p.rnd; B, H = 1.95, 39.; n = 13; h = H / n
        for x in (-1, 1):
            for y in (-1, 1):
                p.lathe((x * B, y * B, 0), [(.34, 0), (.34, .16), (.2, .3), (.16, .5), (.11, .7), (.1, 3.0), (.17, 3.1), (.17, 3.2), (.1, 3.3)], "Iron", 14); p.tube([(x * B, y * B, 3.2), (x * B, y * B, H)], .09, "Iron", 8)
        for j in range(1, n + 1):
            z = j * h
            for q in (-1, 1):
                p.beam((-B, q * B, z), (B, q * B, z), .09, "Iron", .14); p.beam((q * B, -B, z), (q * B, B, z), .09, "Iron", .14)
                if j < n:
                    for a, b in (((-B, q * B), (B, q * B)), ((q * B, -B), (q * B, B))): p.beam((*a, z), (*b, z + h), .035, "Iron"); p.beam((*b, z), (*a, z + h), .035, "Iron")
            for t in range(4):  # a pierced arch in every opening
                M = k.Matrix.Rotation(t * pi / 2, 3, "Z")
                if j % 2: p.tube([M @ V((-B + .1 + (2 * B - .2) * i / 12, -B, z - .75 + .7 * sin(pi * i / 12))) for i in range(13)], .025, "Gilt" if j < 3 else "Iron", 6, .6)
        rails(p, 1.45, 0, H); [p.beam((q * 1.45, 0, j * h), (q * B, 0, j * h), .07, "Iron") for q in (-1, 1) for j in range(1, n + 1)]
        for i in range(12):  # the canopy: iron ribs, with some of the glass still in
            a, b = 2 * pi * i / 12, 2 * pi * (i + 1) / 12; c = lambda t, R, z: V((R * cos(t), R * sin(t), z)); p.beam(c(a, 2.72, 3.55), c(a, 4.1, 2.75), .06, "Iron"); p.beam(c(a, 4.1, 2.75), c(b, 4.1, 2.75), .06, "Iron", .12); p.beam(c(a, 2.72, 3.55), c(b, 2.72, 3.55), .07, "Iron"); p.lathe(c(a, 4.1, 2.8), [(.03, 0), (.06, .06), (.03, .14), (.01, .24)], "Gilt", 8, .7)
            if r.random() < .6: p.face([c(a, 2.75, 3.56), c(b, 2.75, 3.56), c(b, 4.08, 2.79), c(a, 4.08, 2.79)], "Pane", .7)
            if i % 3 == 0: d = c(a + pi / 12, 4.0, 0); p.lathe(d, [(.16, 0), (.16, .1), (.07, .2), (.055, 2.6), (.1, 2.72)], "Iron", 10)
        for q in (-1, 1): p.tube([(q * B, -B - .1, 1.05), (q * 2.6, -3.2, 1.05), (q * 2.6, -3.2, 0)], .035, "OldBrass", 7); p.tube([(q * 2.28, -2.65, 1.05), (q * 2.28, -2.65, 0)], .03, "OldBrass", 7)
        for q in (-1, 1): p.box((q * B, 0, .55), (.06, 2 * B - .3, 1.0), "Panel", bev=.01, shade=.6)
        p.box((0, B, .55), (2 * B - .3, .06, 1.0), "Panel", bev=.01, shade=.6); bell(p, 2.75, -2.2)
    @piece
    def Out_Room_Car(p):
        """The ascending room itself: a little iron and gilt parlour 2.4 m across, with a bench and a dome. lifts.py moves it. Open to -Y; origin on the lawn under its middle."""
        W = 1.2; H = 2.55; p.box((0, 0, .09), (2 * W + .1, 2 * W + .1, .14), "Iron", bev=.015); p.box((0, 0, .17), (2 * W, 2 * W, .02), "TileFloor", bev=.004, shade=.8); grille(p, W + .08, H + .05, .12, 5)
        for x in (-W, W):
            for y in (-W, W): p.lathe((x, y, .16), [(.06, 0), (.06, .1), (.035, .16), (.035, 2.2), (.07, 2.3), (.07, 2.4)], "Gilt", 10, .75)
        for a, b in (((-W, W), (W, W)), ((-W, -W), (-W, W)), ((W, -W), (W, W)), ((-W, -W), (-.55, -W)), ((.55, -W), (W, -W))):
            a, b = V((*a, 0)), V((*b, 0)); L = (b - a).length; m = max(2, round(L / .16)); up = V((0, 0, 1)); p.beam(a + up * .55, b + up * .55, .035, "Panel", .76, bev=.006, shade=.8); p.beam(a + up * .96, b + up * .96, .06, "OldBrass", .05); p.beam(a + up * 2.2, b + up * 2.2, .035, "Gilt", .05, shade=.7)
            for i in range(m + 1): q = a.lerp(b, i / m); p.tube([q + up * .96, q + up * 2.2], .011, "OldBrass", 5); (p.tube([q + up * 2.2, a.lerp(b, (i + .5) / m) + up * 2.42, a.lerp(b, (i + 1) / m) + up * 2.2], .011, "Gilt", 5, .7) if i < m else None)
        p.box((0, W - .28, .62), (2 * W - .3, .46, .08), "Cloth", bev=.03, shade=.7); p.box((0, W - .28, .4), (2 * W - .4, .36, .36), "Panel", bev=.01, shade=.6)
        n = 16; prof = [(1.2, 0), (1.12, .22), (.9, .5), (.55, .74), (.2, .86)]; at = lambda i, q: V((q[0] * cos(2 * pi * i / n), q[0] * sin(2 * pi * i / n), H + .1 + q[1]))
        for i in range(n): p.tube([at(i, q) for q in prof], .02, "Gilt", 5, .7)
        for q in prof[:4]: p.tube([at(i, q) for i in range(n + 1)], .018, "Gilt", 5, .7)
        p.lathe((0, 0, H + .94), [(.22, 0), (.22, .06), (.08, .12), (.05, .4), (.1, .46), (.03, .6)], "Gilt", 12, .8); [p.tube([(x, 0, H + 1.4), (x, 0, H + 47.)], .02, "Iron", 5) for x in (-.05, .05)]
        for q in (-1, 1): p.box((q * 1.33, 0, H + .05), (.2, .26, .16), "Iron", bev=.02); p.box((q * 1.33, 0, .12), (.2, .26, .16), "Iron", bev=.02)
        p.box((0, 0, H - .06), (.26, .26, .1), "Lamp", bev=.03)
    @piece
    def Out_Hoist_Car(p):
        """The hoist's cage, which lifts.py moves. Open to -Y; origin on the ground under its middle."""
        W, H = .98, 2.45; p.box((0, 0, .07), (2 * W + .06, 2 * W + .06, .1), "Planks", bev=.01, shade=.75); grille(p, W + .04, H, .08, 9)
        for x in (-W, W):
            for y in (-W, W): p.box((x, y, H / 2), (.08, .08, H), "Iron", bev=.008)
        for i in range(1, 13):
            q = -W + 2 * W * i / 13
            for a in ((q, W), (-W, q), (W, q)): p.tube([(*a, .1), (*a, H)], .016, "Iron", 5)
        for z in (.95, 1.75): [p.box(c, s, "Iron", bev=.006) for c, s in (((0, W, z), (2 * W, .03, .07)), ((-W, 0, z), (.03, 2 * W, .07)), ((W, 0, z), (.03, 2 * W, .07)))]
        for i in range(7): q = -W - .02 - .001 * i; y = -W - .05 - i * .05; p.tube([(q, y, .1), (q, y, H - .3)], .015, "Iron", 5)  # its gate, folded back
        for x in (-.62, .6): p.tube([(x, -.35, H), (x, 0, H + .3), (x, .35, H)], .03, "Iron", 6)
        [p.tube([(x, 0, H + .3), (x * .4, 0, H + 1.4), (x * .4, 0, H + 47.)], .022, "Iron", 5) for x in (-.62, .6)]
        for q in (-1, 1): p.box((q * 1.06, 0, H), (.16, .22, .14), "Iron", bev=.02); p.box((q * 1.06, 0, .12), (.16, .22, .14), "Iron", bev=.02)
        p.tube([(.3, .3, H), (.3, .3, H - .12)], .008, "Iron", 4); p.lathe((.3, .3, H - .42), [(.06, 0), (.07, .03), (.06, .2), (.03, .28), (0, .3)], "Lamp", 10)
    @piece
    def Out_Hoist(p):
        """The Gaol's stone hoist, without its cage: a timber tower 13 m high, and iron rails that go on up into the rock. You walk in from -Y. Origin on the ground under the cage."""
        r = p.rnd; T, B, S = 13., 2.05, 1.5; leg = lambda x, y, z: V((x * (B + (S - B) * z / T), y * (B + (S - B) * z / T), z))
        for x in (-1, 1):
            for y in (-1, 1): p.beam(leg(x, y, -.1), leg(x, y, T), .28, "Planks", .28, bev=.02, shade=.65); p.box((x * B, y * B, .12), (.62, .62, .24), "MossStone", bev=.03)
        zs = [0, 3.1, 6.4, 9.7, T]
        for a, b in zip(zs, zs[1:]):
            for side in range(4):
                c = lambda q, z: leg(*((q, -1) if side == 0 else (q, 1) if side == 1 else (-1, q) if side == 2 else (1, q)), z)
                p.beam(c(-1, b), c(1, b), .2, "Planks", .22, bev=.015, shade=.6)
                if side or a: p.beam(c(-1, a + .15), c(1, b - .1), .13, "Planks", .1, bev=.01, shade=.55); (p.beam(c(1, a + .15), c(-1, b - .1), .13, "Planks", .1, bev=.01, shade=.5) if (side + round(a)) % 2 else None)
        rails(p, 1.16, 0, 24.8, .045); [p.beam((q * 1.16, 0, z), (q * leg(1, 0, z).x, 0, z), .09, "Planks") for q in (-1, 1) for z in zs[1:]]
        wheel = T + .4  # beside the tower, out of the cage's way
        for y in (-.35, .35):
            c = V((-2.25, y, wheel)); p.tube([c + V((.62 * cos(a), 0, .62 * sin(a))) for a in (2 * pi * i / 24 for i in range(25))], .05, "Iron", 6); [p.beam(c, c + V((.6 * cos(a), 0, .6 * sin(a))), .04, "Iron") for a in (pi * i / 3 for i in range(6))]
            p.tube([(-2.88, y, wheel), (-3.3, y, .75)], .02, "Canvas", 5, .5); p.tube([(-1.63, y, wheel), (-1.75, y, 25.2)], .022, "Canvas", 5, .5)  # and up through the roof of the cave
        p.tube([(-2.25, -.6, wheel), (-2.25, .6, wheel)], .06, "Iron", 8); [(p.beam((-S, y, T), (-2.45, y, wheel), .12, "Planks"), p.beam((-1.65, y, T - 2.2), (-2.25, y, wheel), .1, "Planks")) for y in (-.6, .6)]
        # the winch, with the rope still on it
        for y in (-.95, .95): p.beam((-3.9, y, 0), (-3.3, y, .85), .16, "Planks"); p.beam((-2.7, y, 0), (-3.3, y, .85), .16, "Planks")
        p.tube([(-3.3, -1.2, .75), (-3.3, 1.3, .75)], .05, "Iron", 8); p.tube([(-3.3, -.8, .75), (-3.3, .8, .75)], .26, "Planks", 14, .7); [p.tube([(-3.3 + .29 * cos(a), y0 + .02 * a / pi, .75 + .29 * sin(a)) for a in (pi * i / 6 for i in range(60))], .02, "Canvas", 4, .5) for y0 in (-.6, .15)]
        c = V((-3.3, 1.3, .75)); p.tube([c + V((.55 * cos(a), 0, .55 * sin(a))) for a in (2 * pi * i / 18 for i in range(19))], .04, "Iron", 6); [p.beam(c, c + V((.72 * cos(a), 0, .72 * sin(a))), .035, "Iron") for a in (2 * pi * i / 6 for i in range(6))]
        bell(p, 1.75, -2.5)
    @piece
    def Out_Trap_Car(p):
        """The star's trap itself: a platform 2.2 m square with a gilt star, which lifts.py moves up its four ropes. Origin on the stage under its middle."""
        W = 1.1; p.box((0, 0, .07), (2 * W, 2 * W, .1), "Planks", bev=.012, shade=.95); [p.beam((q * W, -W, .09), (q * W, W, .09), .07, "OldBrass", .13, bev=.01) for q in (-1, 1)]; [p.beam((-W, q * W, .09), (W, q * W, .09), .07, "OldBrass", .13, bev=.01) for q in (-1, 1)]
        for i in range(5):  # the star
            a, b, c = (V((R * cos(t), R * sin(t), .1235)) for R, t in ((.72, pi / 2 + 2 * pi * i / 5), (.29, pi / 2 + 2 * pi * (i + .5) / 5), (.29, pi / 2 + 2 * pi * (i - .5) / 5))); p.face([V((0, 0, .1235)), c, a, b], "Gilt", .8, out=(0, 0, -9), both=False)
        for x in (-1, 1):
            for y in (-1, 1): p.lathe((x * W, y * W, .04), [(.06, 0), (.06, .2), (.03, .26)], "OldBrass", 8); p.tube([(x * W, y * W, .2), (x * W, y * W, 1.02)], .022, "OldBrass", 7)
        p.tube([(-W, W, 1.0), (W, W, 1.0)], .025, "OldBrass", 7); [p.tube([(q * W, -W, 1.0), (q * W, W, 1.0)], .025, "OldBrass", 7) for q in (-1, 1)]
        for x in (-1, 1):
            for y in (-1, 1): p.tube([(x * W, y * W, .3), (x * .12, y * .12, 4.4)], .014, "Canvas", 5, .6)
        [p.tube([(x, 0, 4.4), (x, 0, 50.)], .018, "Canvas", 5, .55) for x in (-.06, .06)]; p.lathe((0, 0, 4.3), [(.1, 0), (.12, .08), (.1, .16)], "Iron", 10); p.tube([(0, 0, 4.3), (0, 0, 2.95)], .008, "Iron", 4); p.lathe((0, 0, 2.65), [(.07, 0), (.08, .03), (.07, .2), (.03, .28), (0, .3)], "Lamp", 10)
    @piece
    def Out_Trap(p):
        """The star's trap without its platform: four guide ropes from the stage up to the roof of the cave, sandbags to outweigh whoever stands on it, and a hatch cut in the roof to let it through. Origin on the stage under its middle."""
        r = p.rnd; W, T = 1.1, 13.9
        for x in (-1, 1):
            for y in (-1, 1): p.tube([(x * W, y * W, .0), (x * W, y * W, 31.2)], .016, "Canvas", 6, .6); p.lathe((x * W, y * W, 0), [(.06, 0), (.06, .04), (.03, .08)], "OldBrass", 8)
        p.box((0, 0, .008), (2.5, 2.5, .012), "Iron", bev=.002, shade=.5)
        for q in (-1, 1): p.box((q * 1.62, 0, 15.3), (.14, 3.38, 3.3), "Planks", bev=.01, shade=.5); p.box((0, q * 1.62, 15.3), (3.1, .14, 3.3), "Planks", bev=.01, shade=.5)  # the hatch, up through the slates
        for i in range(9): x = -.95 + .24 * i; z = 3.0 + r.uniform(-.3, 1.0); y = W + .55 + r.uniform(-.06, .06); p.tube([(x, y, z - .05), (x, y, T)], .013, "Canvas", 5, .5); bag(p, V((x, y, z)), 1.25, r)
        p.beam((-1.5, W + .55, T - .1), (1.5, W + .55, T - .1), .14, "Planks", .2)
        x, y = 1.75, .9; p.box((x, y, .55), (.36, .3, 1.1), "Panel", bev=.02, shade=.7); p.tube([(x, y - .1, 1.1), (x, y - .1, 1.32), (x, y - .2, 1.42)], .03, "OldBrass", 8); p.lathe((x, y - .24, 1.38), [(.03, 0), (.05, .04), (.09, .1)], "OldBrass", 12)  # the prompter's speaking tube
        bell(p, 1.75, 1.4)
    @piece
    def Out_Stack(p):
        """The Infirmary's furnace chimney: a square foot with the ash door off, an iron ladder inside, and a round stack above that goes out through the roof of the cave. 31 m tall. Front at y = 0."""
        r = p.rnd; F, T = 4.6, 31.; p.wall(4., F, (0, 1.5, 0, 2.25, False), "Brick", .45); p.box((0, 3.575, F / 2), (4., .45, F), "Brick", bev=.001, shade=.75); [p.box((x, 1.9, F / 2), (.45, 2.92, F), "Brick", bev=.001, shade=.75) for x in (-1.775, 1.775)]
        for z, w in ((.18, .16), (F - .1, .22), (F + .12, .1)): [p.box(c, s, "Stone", bev=.03, shade=.8) for c, s in (((0, 3.8 + w / 2, z), (4 + 2 * w, w, .3)), ((-2 - w / 2, 1.9, z), (w, 3.8, .3)), ((2 + w / 2, 1.9, z), (w, 3.8, .3)), *([((0, -w / 2, z), (4 + 2 * w, w, .3))] if z > 1 else [((q * 1.42, -w / 2, z), (1.3, w, .3)) for q in (-1, 1)]))]
        n = 24; c = V((0, 1.9, 0)); ring = lambda R, z: [c + V((R * cos(2 * pi * i / n), R * sin(2 * pi * i / n), z)) for i in range(n)]; rad = lambda z: 1.72 - .55 * (z - F) / (T - F); zs = [F + (T - F) * j / 9 for j in range(10)]
        for a, b in zip(zs, zs[1:]):
            A, B, I, J = ring(rad(a), a), ring(rad(b), b), ring(rad(a) - .32, a), ring(rad(b) - .32, b)
            for i in range(n):
                e = (i + 1) % n; uv = [(i / 4, a / 2), ((i + 1) / 4, a / 2), ((i + 1) / 4, b / 2), (i / 4, b / 2)]; p.face([A[i], A[e], B[e], B[i]], "Brick", .8, True, uv, out=c + V((0, 0, a)), both=False); p.face([I[i], I[e], J[e], J[i]], "Brick", .22, True, uv, both=False, out=(I[i] + I[e]) / 2 * 2 - V((0, 1.9, a)))
        sq = [V((x, y, F)) for x, y in ((-2, 0), (2, 0), (2, 3.8), (-2, 3.8))]; A = ring(1.40, F); O = ring(3.2, F); flat = [V((max(-2, min(2, v.x)), max(0, min(3.8, v.y)), F)) for v in O]
        for i in range(n): e = (i + 1) % n; p.face([flat[i], flat[e], A[e], A[i]], "Stone", .6, both=True)  # the shoulder
        for z in (F + 1.2, 13., 21.): p.tube([*ring(rad(z) + .02, z), ring(rad(z) + .02, z)[0]], .05, "Iron", 6)
        for x in (-.28, .28): p.tube([(x, 2.62, 0), (x, 2.62, 24)], .028, "Iron", 7)
        for i in range(78): p.tube([(-.28, 2.62, .3 + i * .3), (.28, 2.62, .3 + i * .3)], .016, "Iron", 6)
        p.beam((-.95, -.04, 2.33), (.95, -.04, 2.33), .12, "Iron", .2); p.box((-1.35, -.32, .62), (1.15, .06, 1.3), "Plate", (12, 0, -8), .01, shade=.6)  # the ash door, off its hinges
        for _ in range(26): a = r.uniform(0, 2 * pi); d = r.uniform(0, 1.1); w = r.uniform(.05, .2); p.box((d * cos(a), -.7 + d * sin(a) * .7, w * .25), (w * 1.5, w, w * .6), "Earth" if r.random() < .6 else "Brick", (r.uniform(-25, 25), r.uniform(-25, 25), r.uniform(0, 180)), .008, shade=.4)
        p.lathe((1.35, -.8, -.02), [(.75, 0), (.5, .22), (.2, .42), (0, .46)], "Earth", 14, .35); p.face([(-1.4, .4, .015), (1.4, .4, .015), (1.4, 3.3, .015), (-1.4, 3.3, .015)], "Earth", .3, both=False)
