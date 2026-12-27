"""The pieces the Exchange is made of. kit.py adds them to its own; exchange.py lays them out. Origins are at street level unless it says."""
import math
from mathutils import Vector as V
from mathutils.noise import noise as N
pi, sin, cos = math.pi, math.sin, math.cos
SPAN, RISE = 6.0, 4.6                 # half the width of the arcade, and how high its glass goes above the shops
DOME, LIFT = 11.6, 9.0                # the dome over the trading floor: how wide (half), how high


def add(k):
    """k: the kit module."""
    piece = k.piece

    # ---------------------------------------------------------------- floors and walls
    @piece
    def Ex_Floor(p):
        """4 m of polished floor, light and dark metre squares."""
        for i in range(4):
            for j in range(4): dark = (i + j) % 2; p.box((-1.5 + i, -1.5 + j, -.05), (.995, .995, .1), "Slate" if dark else "Stone", bev=.004, shade=p.rnd.uniform(.5, .7) if dark else p.rnd.uniform(.85, 1.1))
    @piece
    def Ex_Way(p):
        """8 m of paving with the stair from the railway coming up through it, walled on three sides. The stair climbs towards +Y."""
        x0, x1, y0, y1 = -2.3, .3, -2.4, 2.4
        for a, b, c, d in ((-4, x0, -4, 4), (x1, 4, -4, 4), (x0, x1, -4, y0), (x0, x1, y1, 4)): p.face([(a, c, 0), (b, c, 0), (b, d, 0), (a, d, 0)], "Cobble", .85, both=False)
        for x in (x0 - .16, x1 + .16): p.box((x, 0, -.04), (.32, 5.1, 1.92), "Stone", bev=.03); p.box((x, 0, .98), (.44, 5.2, .14), "Stone", bev=.03); [p.box((x, y, .6), (.46, .46, 1.36), "Stone", bev=.04) for y in (-2.45, 2.45)]
        p.box((-1, y0 - .16, .26), (2.9, .32, 1.32), "Stone", bev=.03); p.box((-1, y0 - .16, .98), (3.0, .44, .14), "Stone", bev=.03); p.box((-1, y1 + .14, -.05), (2.6, .34, .16), "Stone", bev=.03)
        for x in (x0 - .16, x1 + .16): p.beam((x, y1 + .05, 1.2), (x, y1 + .05, 3.5), .12, "Iron")
        p.beam((x0 - .3, y1 + .05, 3.5), (x1 + .3, y1 + .05, 3.5), .12, "Iron", .16); k.turned(p, lambda: k.board(p, 2.9, (("CIRCLE LINE", .34),), "Slate"), 180, (-1, y1 + .16, 3.14))
    def great(p, words):
        """16 m wide and 9 m tall, with a 12 m opening through it. Front at y = 0, .8 m thick."""
        for q in (-1, 1):
            p.box((q * 7, .4, 4.5), (2, .8, 9), "Ashlar", bev=.01, shade=.85); p.box((q * 7, .4, .5), (2.2, 1.1, 1), "Stone", bev=.05); p.box((q * 7, .4, 7.5), (2.2, 1.1, .4), "Stone", bev=.05)
            for y in (-.1, .9): p.box((q * 7, y, 4.2), (1.1, .14, 5.6), "Stone", bev=.04, shade=.9)
        p.box((0, .4, 8.45), (12.02, .8, 1.1), "Ashlar", bev=.01, shade=.85); p.box((0, .4, 8.92), (16.2, 1.3, .24), "Stone", bev=.05); p.box((0, .4, 7.94), (12, .96, .16), "Stone", bev=.03)
        if words: p.text(words, (0, -.04, 8.44), .74)
    @piece
    def Ex_Arch(p): great(p, None)
    @piece
    def Ex_Gate(p): great(p, "THE EXCHANGE")
    @piece
    def Ex_End(p):
        """The end of a row of shops: 4.6 m of wall, 9 m tall."""
        p.wall(4.6, 9, (0, 1.7, 1.0, 3.0, True), "Brick", .5); p.arch(0, .85, 3.0, .28, .08, .3, 11); p.face([(-.95, .4, .9), (.95, .4, .9), (.95, .4, 4), (-.95, .4, 4)], "Brick", .5, both=True); p.box((0, .1, .95), (2.0, .4, .12), "Stone", bev=.03)
        p.box((0, 0, 4.4), (4.6, .2, .24), "Stone", bev=.04); p.box((0, .1, 8.85), (4.7, .7, .3), "Stone", bev=.05); [p.box((q * 2.1, -.04, 4.4), (.4, .2, 8.8), "Stone", bev=.03) for q in (-1, 1)]
        p.box((0, 0, 6.3), (2.6, .12, 2.2), "Planks", bev=.02, shade=.6); p.box((0, -.05, 6.3), (2.4, .05, 2.0), "Slate", bev=.01, shade=.4)
        for t, s, z in (("SILKS", .4, 6.95), ("CLOCKS", .4, 6.45), ("CURIOS", .4, 5.95), ("LOANS", .3, 5.52)): p.text(t, (0, -.09, z), s)
    @piece
    def Ex_Lead(p):
        """4 m of flat roof behind the front of a shop, 7 m deep, with a low wall at the back. Origin on the front, at roof level."""
        p.box((0, 3.45, .12), (4, 6.9, .2), "Plate", bev=.002, shade=.7); p.box((0, 6.75, .5), (4, .3, 1.0), "Brick", bev=.01, shade=.8); p.box((0, 6.75, 1.03), (4, .44, .1), "Stone", bev=.02); p.box((-1.98, 3.4, .25), (.06, 6.5, .06), "Plate")
    @piece
    def Ex_HallDoor(p):
        """4 m of the great hall's wall with a plain door through it to the lane."""
        p.wall(4, 9, (0, 1.6, 0, 2.6, False), "Stone", .4, reveal="Stone"); [p.box((q * 1.4, -.03, 1.2), (1.0, .08, 2.4), "Panel", bev=.01) for q in (-1, 1)]; p.box((0, -.04, 2.76), (2.1, .2, .3), "Stone", bev=.03); p.box((0, .44, 2.76), (2.1, .2, .3), "Stone", bev=.03)
        p.box((2, -.14, 4.4), (.5, .5, 8.8), "Stone", bev=.03); p.box((2, -.16, .4), (.66, .66, .8), "Stone", bev=.04); p.box((2, -.16, 7.6), (.66, .66, .3), "Stone", bev=.04); p.box((0, -.12, 8.5), (4, .5, .4), "Stone", bev=.05); p.box((0, .2, -.03), (1.6, .5, .06), "Stone")
        k.board_at(p, 1.7, (("TO THE LANE", .2),), (0, -.1, 3.3)) if hasattr(k, "board_at") else p.text("TO THE LANE", (0, -.02, 3.2), .24)
    @piece
    def Ex_Portico(p):
        """8 m of the great hall's wall with the way into the bank: a tall arch between columns. Looks right from both sides."""
        p.wall(8, 9, (0, 3.2, 0, 4.0, True), "Stone", .4, reveal="Stone"); p.arch(0, 1.6, 4.0, .4, .1, .6, 17)
        for q in (-1, 1):
            for x in (2.3, 3.5): p.lathe((q * x, -.5, 0), [(.36, 0), (.36, .3), (.28, .4), (.27, 3.0), (.23, 6.2), (.34, 6.4), (.34, 6.6)], "Stone", 18); p.box((q * x, -.5, .12), (.84, .84, .24), "Stone", bev=.03)
            p.box((q * 2.9, .46, 3), (1.6, .1, 6), "Panel", bev=.02, shade=.8)
        p.box((0, -.42, 6.95), (8, .96, .7), "Stone", bev=.04); p.box((0, -.46, 7.4), (8.2, 1.1, .22), "Stone", bev=.05); p.text("CITY & ICHOR BANK", (0, -.93, 6.94), .5); p.box((0, -.1, 8.5), (8, .5, .4), "Stone", bev=.05)

    # ---------------------------------------------------------------- glass
    def on(i, n, a, b, d=0.): t = pi * i / n; return cos(t) * (a - d), sin(t) * (b - d)
    def vault(p, broken):
        r = p.rnd; n = 14; p.sheet = .012; q = lambda i, d=0.: on(i, n, SPAN, RISE, d)
        for x in (-2, 0): [p.beam((x, *q(i)), (x, *q(i + 1)), .16 if x else .08, "Iron", .22 if x else .1, bev=.01) for i in range(n)]
        for i in range(1, n): y, z = q(i); p.beam((-2, y, z), (2, y, z), .06, "Iron", .1)
        for e in (-1, 1): p.box((0, e * (SPAN + .1), 0), (4, .5, .34), "Iron", bev=.03); p.beam((-2, e * SPAN, -1.2), (-2, e * (SPAN - 1.0), 1.9), .08, "Iron", .12)
        for i in range(n):
            for j in range(4):
                x = -2 + j
                if (broken and math.hypot((i - 8) / 4.5, (j - 1.5) / 2.6) + .3 * N(V((i * .7, j * .7, 1))) < 1) or r.random() < .12: continue
                p.face([(x, *q(i)), (x + 1, *q(i)), (x + 1, *q(i + 1)), (x, *q(i + 1))], "Glass", r.uniform(.6, 1.4))
    @piece
    def Ex_Vault(p):
        """4 m of the arcade's glass roof, along X. Origin in the middle, at the top of the shop fronts."""
        vault(p, False)
    @piece
    def Ex_VaultBroken(p): vault(p, True)
    @piece
    def Ex_Fan(p):
        """The glass that closes the end of the arcade's roof. Across X."""
        r = p.rnd; n = 14; p.sheet = .012; q = lambda i, f: (cos(pi * i / n) * SPAN * f, sin(pi * i / n) * RISE * f)
        for f in (.35, .7, 1.): [p.beam((q(i, f)[0], 0, q(i, f)[1]), (q(i + 1, f)[0], 0, q(i + 1, f)[1]), .22 if f == 1 else .08, "Iron", .1) for i in range(n)]
        for i in range(1, n): a, b = q(i, .35), q(i, 1.); p.beam((a[0], 0, a[1]), (b[0], 0, b[1]), .07, "Iron")
        for a, b in ((0, .35), (.35, .7), (.7, 1.)):
            for i in range(n): r.random() < .15 or p.face([(x, .02, z) for x, z in ([q(i, a), q(i, b), q(i + 1, b), q(i + 1, a)] if a else [(0, 0), q(i, b), q(i + 1, b)])], "Glass", r.uniform(.6, 1.3), both=True)
    @piece
    def Ex_Dome(p):
        """The roof of the trading floor: a flat ring of plaster with a ribbed glass dome over it, stove in at one side. 24 m square. Origin in the middle, at the wall heads."""
        r = p.rnd; n, m, H = 32, 8, 12.25; p.sheet = .012
        q = lambda i, j: V((cos(2 * pi * i / n) * cos(j / m * pi / 2) * DOME, sin(2 * pi * i / n) * cos(j / m * pi / 2) * DOME, .5 + sin(j / m * pi / 2) * LIFT))
        def edge(i):
            a = 2 * pi * i / n; c, s = cos(a), sin(a); f = H / max(abs(c), abs(s)); return V((c * f, s * f, .02))
        for i in range(n):
            a, b = q(i, 0), q(i + 1, 0); lo = lambda v: V((v.x, v.y, .02)); p.face([lo(a), edge(i), edge(i + 1), lo(b)], "Panel", .8, both=True); p.box(((a + b) / 2 - V((0, 0, .25))), (2.35, .5, .6), "Stone", (0, 0, math.degrees(2 * pi * (i + .5) / n) + 90), .03)
        hole = lambda i, j: math.hypot(((i - 27 + 16) % n - 16) / 5.5, (j - 3.2) / 3.0) + .3 * N(V((i * .8, j * .8, 2))) < 1
        for i in range(n):
            for j in range(m - 1):
                a, b, c, d = q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1); gone = hole(i, j)
                if not gone or r.random() < .35: p.beam(a, d, .2 if i % 4 == 0 else .09, "Iron", .16)
                if not gone: p.beam(a, b, .08, "Iron")
                if gone or r.random() < .1: continue
                p.face([a, b, c, d], "Glass", r.uniform(.6, 1.4))
        p.lathe((0, 0, .5 + sin((m - 1) / m * pi / 2) * LIFT), [(2.35, -.1), (2.4, .2), (2.2, .3), (2.1, 1.3), (1.6, 1.9), (.4, 2.4), (.08, 2.6), (.04, 3.6)], "Iron", 20)

    # ---------------------------------------------------------------- the trading floor
    @piece
    def Ex_Rostrum(p):
        """Where the prices were called: a round stand in the middle of the floor, three steps up, with a brass rail and a great clock on a post."""
        for i in range(3): p.lathe((0, 0, 0), [(3.0 - i * .4, i * .2), (3.0 - i * .4, i * .2 + .18), (2.96 - i * .4, i * .2 + .2), (.01, i * .2 + .2)], "Stone" if i % 2 else "Slate", 28)
        for i in range(18):
            if i in (0, 1, 9, 10): continue
            a, b = 2 * pi * i / 18, 2 * pi * (i + 1) / 18; A, B = V((cos(a) * 2.0, sin(a) * 2.0, .6)), V((cos(b) * 2.0, sin(b) * 2.0, .6)); p.tube([A, A + V((0, 0, 1.0))], .025, "OldBrass", 8); p.tube([A + V((0, 0, 1.0)), B + V((0, 0, 1.0))], .03, "OldBrass", 8); p.tube([B, B + V((0, 0, 1.0))], .025, "OldBrass", 8)
        p.lathe((0, 0, .6), [(.5, 0), (.5, .3), (.22, .5), (.14, 1.0), (.12, 3.6), (.2, 3.7), (.2, 3.8)], "Iron", 16)
        for a in range(4):
            def dial():
                p.box((0, -.42, 5.0), (1.1, .1, 1.1), "Iron", bev=.04); n = 20; p.face([(cos(2 * pi * i / n) * .44, -.48, 5.0 + sin(2 * pi * i / n) * .44) for i in range(n)], "Paper", .8, both=False)
                for h, L, w in ((-50, .36, .03), (62, .24, .045)): t = math.radians(h); p.beam((0, -.495, 5.0), (sin(t) * L, -.495, 5.0 + cos(t) * L), w, "Dark", .01)
                [p.box((sin(i * pi / 6) * .39, -.49, 5.0 + cos(i * pi / 6) * .39), (.03, .012, .07), "Dark", (0, math.degrees(i * pi / 6), 0), .002) for i in range(12)]
            k.turned(p, dial, a * 90, (0, 0, 0))
        p.box((0, 0, 5.0), (.8, .8, 1.0), "Iron"); p.lathe((0, 0, 5.55), [(.6, 0), (.5, .1), (.2, .4), (.04, .6), (.03, 1.0)], "OldBrass", 12)
    @piece
    def Ex_Prices(p):
        """The board of prices, 7 m wide, that hung over the far end of the floor. Front at y = 0, foot at z = 0."""
        p.box((0, .1, 1.8), (7.2, .16, 3.6), "Planks", bev=.03, shade=.6); p.box((0, 0, 1.75), (6.9, .06, 3.3), "Slate", bev=.01, shade=.35); p.text("TODAY'S PRICES", (0, -.05, 3.1), .36)
        for i, (a, b) in enumerate((("ICHOR, REFINED", "\u00a34 1s"), ("ICHOR, RAW", "\u00a31 9s"), ("BONE, WHITE", "12s"), ("TALLOW", "3s 6d"), ("LIVES", "2d"))): z = 2.5 - i * .5; p.text(a, (-1.6, -.05, z), .27, "Paper"); p.text(b, (2.3, -.05, z), .27, "Paper"); p.box((0, -.035, z - .24), (6.4, .01, .015), "Paper")
    @piece
    def Ex_Desk(p):
        """A broker's stand-up desk, papers and all: 2.4 m."""
        p.box((0, 0, .55), (2.4, .7, 1.1), "Panel", bev=.02, shade=.8); p.box((0, -.02, 1.16), (2.5, .86, .06), "Planks", (4, 0, 0), .015); p.box((0, .36, 1.36), (2.5, .1, .4), "Planks", bev=.02)
        for i in range(7): p.box((p.rnd.uniform(-1.0, 1.0), p.rnd.uniform(-.25, .1), 1.215), (.21, .3, .008), "Paper", (4, 0, p.rnd.uniform(0, 90)), .001, shade=p.rnd.uniform(.6, 1))
        for x in (-.7, .6): p.lathe((x, .3, 1.55), [(.05, 0), (.03, .05), (.02, .3), (.09, .34), (.02, .5)], "OldBrass", 10)

    # ---------------------------------------------------------------- the bank
    @piece
    def Ex_VaultWall(p):
        """8 m of the bank's back wall, 9 m tall and 1 m thick, with the round way into the vault. The bank is at -y."""
        n, R, C = 36, 1.45, 1.25; ring = [(cos(2 * pi * i / n) * R, max(.0, C + sin(2 * pi * i / n) * R)) for i in range(n + 1)]
        def out(x, z):  # the same direction, on the edge of the 8 by 9 wall
            dx, dz = x, z - C; f = min(4 / abs(dx) if abs(dx) > 1e-6 else 1e9, (9 - C) / dz if dz > 1e-6 else C / -dz if dz < -1e-6 else 1e9); return dx * f, C + dz * f
        A = [math.atan2(9 - C, 4), math.atan2(9 - C, -4), math.atan2(-C, -4) % (2 * pi), math.atan2(-C, 4) % (2 * pi)]; t = sorted([2 * pi * i / n for i in range(n)] + A) + [2 * pi]
        pt = lambda a: (cos(a) * R, max(0., C + sin(a) * R))
        for a, b in zip(t, t[1:]):
            (x0, z0), (x1, z1) = pt(a), pt(b); ends = [out(cos(q) * R, C + sin(q) * R) for q in (a, b)]
            if b - a < 1e-6: continue
            for y, o in ((0, -99), (1.0, 99)): p.face([(x0, y, z0), (x1, y, z1), (ends[1][0], y, ends[1][1]), (ends[0][0], y, ends[0][1])], "GreatStone", .8, out=(0, -o, 4)) if abs((ends[1][0] - x0) * (ends[0][1] - z1) - (ends[1][1] - z0) * (ends[0][0] - x1)) > 1e-5 else None
            p.face([(x0, 0, z0), (x0, 1.0, z0), (x1, 1.0, z1), (x1, 0, z1)], "Plate", .9, out=(x0 * 9, .5, C + (z0 - C) * 9))
        for y in (-.06, 1.06):
            for i in range(n):
                (a, b), (c, d) = ring[i], ring[i + 1]
                if b > .02 or d > .02: p.beam((a * 1.1, y, max(.06, C + (b - C) * 1.1)), (c * 1.1, y, max(.06, C + (d - C) * 1.1)), .3, "Iron", .16, bev=.02)
        for i in range(14): a = pi * (i - .5) / 12; z = C + sin(a) * 1.6; (p.lathe((cos(a) * 1.6, -.16, z), [(.05, -.04), (.05, .04), (.01, .05)], "OldBrass", 8) if z > .2 else None)
        p.box((0, -.05, 8.5), (8, .5, .4), "Stone", bev=.05); p.box((0, -.05, 3.4), (4.4, .1, .6), "Slate", bev=.02, shade=.5); p.text("STRONG ROOM", (0, -.12, 3.4), .4)
    @piece
    def Ex_VaultDoor(p):
        """The door of the vault, 2.9 m across and half a metre thick, standing open. It faces -y, with its wheel and bolts on that side. Origin on the floor under its middle."""
        c = 1.5
        def disc(r, y0, y1, mat, shade=1., n=40):
            q = lambda i, y: (cos(2 * pi * i / n) * r, y, c + sin(2 * pi * i / n) * r); p.face([q(i, y0) for i in range(n)], mat, shade, out=(0, 9, c)); p.face([q(i, y1) for i in range(n)], mat, shade, out=(0, -9, c)); [p.face([q(i, y0), q(i + 1, y0), q(i + 1, y1), q(i, y1)], mat, shade, True, out=(0, (y0 + y1) / 2, c)) for i in range(n)]
        disc(1.46, -.05, .3, "Plate", .8); disc(1.32, -.25, -.05, "Gunmetal"); disc(1.0, -.32, -.25, "Plate", 1.1); disc(.5, -.40, -.32, "OldBrass")
        for i in range(12): a = 2 * pi * i / 12; p.beam((cos(a) * .55, -.36, c + sin(a) * .55), (cos(a) * 1.22, -.36, c + sin(a) * 1.22), .09, "Bright"); p.tube([(cos(a) * 1.25, -.15, c + sin(a) * 1.25), (cos(a) * 1.5, -.15, c + sin(a) * 1.5)], .06, "Bright", 10)
        n = 24; [p.beam((cos(2 * pi * i / n) * .42, -.62, c + sin(2 * pi * i / n) * .42), (cos(2 * pi * (i + 1) / n) * .42, -.62, c + sin(2 * pi * (i + 1) / n) * .42), .05, "OldBrass") for i in range(n)]; [p.beam((0, -.58, c), (cos(a) * .42, -.62, c + sin(a) * .42), .04, "OldBrass") for a in (.3, 1.35, 2.4, 3.44, 4.5, 5.5)]; p.tube([(0, -.4, c), (0, -.68, c)], .07, "OldBrass", 12)
        for z in (.8, 2.2): p.box((-1.55, .1, z), (.5, .3, .34), "Iron", bev=.04)
        p.tube([(-1.75, .1, .02), (-1.75, .1, 3.0)], .11, "Iron", 14); p.box((0, .1, .03), (.8, .5, .06), "Iron")
    @piece
    def Ex_Strong(p):
        """Inside the vault: 8 m square and 3.4 m high, lined with riveted plate. Origin in the middle of the side you come in by; it runs back along +Y."""
        for a, b, c, d, o in (((-4, 0, 0), (4, 0, 0), (4, 8, 0), (-4, 8, 0), (0, 4, -9)), ((-4, 0, 3.4), (4, 0, 3.4), (4, 8, 3.4), (-4, 8, 3.4), (0, 4, 99)), ((-4, 0, 0), (-4, 8, 0), (-4, 8, 3.4), (-4, 0, 3.4), (-99, 4, 1)), ((4, 0, 0), (4, 8, 0), (4, 8, 3.4), (4, 0, 3.4), (99, 4, 1)), ((-4, 8, 0), (.2, 8, 0), (.2, 8, 3.4), (-4, 8, 3.4), (0, 99, 1)), ((1.8, 8, 0), (4, 8, 0), (4, 8, 3.4), (1.8, 8, 3.4), (0, 99, 1)), ((.2, 8, 2.15), (1.8, 8, 2.15), (1.8, 8, 3.4), (.2, 8, 3.4), (0, 99, 1))): p.face([a, b, c, d], "Plate", .75, out=o)
        for q in (-1, 1): p.box((q * 3.9, 4, 3.25), (.2, 8, .3), "Iron", bev=.02)
        for y in (.1, 2.7, 5.3, 7.9): p.box((0, y, 3.28), (8, .18, .24), "Iron", bev=.02)
    @piece
    def Ex_Boxes(p):
        """3.6 m of deposit boxes, some of them forced. Front at y = 0, .5 m deep."""
        r = p.rnd; p.box((0, .3, 1.25), (3.6, .4, 2.5), "Iron", bev=.01, shade=.5); p.box((0, .2, 2.55), (3.7, .6, .1), "Iron", bev=.02); p.box((0, .2, .06), (3.7, .6, .12), "Iron", bev=.02)
        for i in range(9):
            for j in range(8):
                x, z = -1.6 + i * .4, .28 + j * .29; f = r.random()
                if f < .10: p.box((x, .11, z), (.34, .02, .24), "Dark", bev=.001); p.box((x - .17, -.06, z), (.02, .32, .24), "Plate", (0, 0, r.uniform(-25, 15)), .003)
                elif f < .16: p.box((x, -.08, z), (.33, .40, .22), "Plate", (r.uniform(0, 6), 0, 0), .006, shade=.9)
                else: p.box((x, .08, z), (.37, .06, .26), "Plate", bev=.01, shade=r.uniform(.8, 1.2)); p.box((x + .11, .04, z), (.03, .02, .05), "OldBrass", bev=.004); p.box((x - .05, .045, z + .05), (.12, .008, .05), "Paper", bev=.001, shade=.6)
    @piece
    def Ex_Bullion(p):
        """A low iron rack with what is left of the bank's gold."""
        r = p.rnd; p.box((0, 0, .1), (1.6, .8, .2), "Planks", bev=.02, shade=.7)
        for z, n, m in ((0, 5, 3), (1, 4, 2), (2, 2, 1)):
            for i in range(n):
                for j in range(m): r.random() < .2 and z or p.box(((i - (n - 1) / 2) * .28, (j - (m - 1) / 2) * .24, .24 + z * .085), (.25, .11, .08), "Gilt", (0, 0, r.uniform(-4, 4)), .015, shade=r.uniform(.8, 1.1))
    for n, w, rows, mat in (("Jeweller", 6.4, (("HALLAM & DAUGHTER", .42), ("JEWELLERS", .22)), "Slate"), ("Draper", 6.0, (("MADAME ORRIN", .42), ("SILKS \u00b7 MOURNING WEAR", .22)), "Planks"), ("Chemist", 5.6, (("PURL'S PHARMACY", .42), ("ICHOR TAKEN AS DIRECTED", .2)), "Slate"), ("Coffee", 5.6, (("THE BROKER'S CUP", .42), ("COFFEE \u00b7 CREDIT", .22)), "Planks")):
        def sign(p, w=w, rows=rows, mat=mat): k.board(p, w, rows, mat)
        sign.__name__ = "Ex_" + n; piece(sign)

    # ---------------------------------------------------------------- what it stands in
    @piece
    def Ex_Cave(p):
        """The living cave round the Exchange, and the bare ground under it. Origin at street level under the middle of the roof. X runs away from the railway."""
        n, m, A, B, H = 150, 40, 73., 54., 46.; g = {}; where = k.ways_kit.stands("exchange", "Ex_Cave")
        for j in range(m + 1):
            for i in range(n):
                a, h = 2 * pi * i / n, (j / m) * pi / 2; q = V((A * cos(a) * cos(h), B * sin(a) * cos(h), -1 + H * sin(h) ** .85)); f = k.cave_noise(*q, 27.); s = 1 - abs(N(V((q.x / 5, q.y / 5, q.z / 40 + 9)))) * 2.6; s = k.smooth01(s) * (1 - k.smooth01((j / m - .9) / .1)); g[i, j] = (q * (1 - .10 * f - .035 * s), .15 + .9 * f * (.35 + .65 * s))
        for j in range(m):
            for i in range(n):
                q = [(i, j), ((i + 1) % n, j), ((i + 1) % n, j + 1), (i, j + 1)][:3 if j == m - 1 else 4]
                if any(k.ways_kit.within(w, where @ (sum((g[t][0] for t in q), V((0, 0, 0))) / len(q)), 1.4) for w in ("Smoke", "Post")): continue  # the Smoke Gallery and the Post Tube go out through it
                uv = [((i + a) / n * 36, (j + b) / m * 8) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))][:len(q)]; p.face([g[t][0] for t in q], "CaveFlesh", [g[t][1] for t in q], True, uv, out=sum((g[t][0] for t in q), V()) / len(q) * 3)
        x0, x1 = 4 - 62, 21 - 62  # (the stair from the railway comes up here, and the Robbers' Cut goes down through it further on)
        way = lambda x, y: (where @ V((x, y, -.35)))
        def sheet(a, b, c, d, size=0):  # in one piece, but left open where the Smoke Gallery and the Post Tube go down through it outside the cave
            q = [way(x, y) for x, y in ((a, c), (b, c), (b, d), (a, d))]; lo, hi = [min(v[j] for v in q) for j in (0, 1)], [max(v[j] for v in q) for j in (0, 1)]
            if any(lo[0] < x1 and hi[0] > x0 and lo[1] < y1 and hi[1] > y0 for x0, x1, y0, y1 in ((382, 416, -118, -106), (284, 302, -204, -185))):
                if max(b - a, d - c) > .4:
                    (x, y) = ((a + b) / 2, (c + d) / 2); [sheet(*r) for r in (((a, x, c, d), (x, b, c, d)) if b - a > d - c else ((a, b, c, y), (a, b, y, d)))]; return
                v = way((a + b) / 2, (c + d) / 2)
                if v.x > 382 and k.ways_kit.within("Smoke", v, .5) or v.y < -185 and k.ways_kit.within("Post", v, .5): return
            p.face([(a, c, -.35), (b, c, -.35), (b, d, -.35), (a, d, -.35)], "Earth", .5, both=False)
        for a, b, c, d in ((-A, x0, -B, B), (x1, 32.2, -B, B), (35.8, A, -B, B), (32.2, 35.8, -B, 36.5), (32.2, 35.8, 41.4, B), (x0, x1, -B, -8), (x0, x1, 0, B)): sheet(a, b, c, d)
    @piece
    def Fx_ExchangeHaze(p):
        """Smoke lying over the glass. Same origin as Ex_Cave."""
        [p._add([(-70, -50, z), (70, -50, z), (70, 50, z), (-70, 50, z)], "FxCeiling", 1, False, [(0, 0), (.6, 0), (.6, .45), (0, .45)]) for z in (27, 34)]
