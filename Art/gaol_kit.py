"""The pieces the Gaol is made of: a gatehouse and a wall you can walk along, a cell block three tiers high round an open hall, and what the lowest cells were dug into.
The ground, the gatehouse, the block, the diggings and the cave share one origin: where the passage from the railway comes out. X runs along the line and Y away from it.
Everything else stands with its front at -Y and its floor at z = 0. kit.py adds them to its own; gaol.py lays them out."""
import math
from math import sin, cos, pi

WALL, WALK, EDGE = 15., 4.1, 35.                # the wall: its outer face, how high you walk along it, and how far it goes each way
Y0, PITCH, CELLS, TIER = 36., 2.8, 12, 3.       # the block: where it begins, how wide a cell is, how many in a row, and how high a tier
Y1 = Y0 + PITCH * CELLS + .4
VOID, FRONT, BACK = 2.85, 4.4, 8.4               # out from the middle of the hall: the edge of the galleries, the fronts of the cells, the outer wall
UP1, UP2 = (40., 44.8), (52., 56.8)             # the iron stairs: the first on the left up to the first gallery, the second on the right up to the second
CROSS = {1: 48.6, 2: 62.}                       # the bridges over the hall
DEEP = -4.8                                     # the floor of the diggings
PATH = [(0, 69.8, 0, 1.5, 2.7), (0, 72, -.95, 1.5, 2.7), (0, 75, -2.55, 1.5, 2.8), (0, 78, -4.15, 1.6, 2.9), (0, 79.4, DEEP, 1.8, 3.0), (0, 81.4, DEEP, 3.8, 3.6), (.4, 85, DEEP, 5.4, 3.85), (2, 88, DEEP, 4.4, 3.7), (5.4, 89.6, DEEP, 2.4, 3.2), (10, 89.6, DEEP, 1.6, 2.8), (15, 88.4, DEEP, 1.6, 2.8), (19.4, 85.4, DEEP, 1.7, 2.8), (21.6, 81.4, DEEP, 1.7, 2.8), (22, 77.6, DEEP, 1.6, 2.8), (22, 76, -4.0, 1.5, 2.7), (22, 72, -1.87, 1.5, 2.7), (22, 68.0, 0, 1.5, 2.7)]  # the diggings, from the hall down and round and up: x, y, floor, half as wide, how high
HOLES = [(-1.9, 1.9, 69.9, 78.4), (20.1, 23.9, 68.2, 77.4)]     # where they come up through the ground
SHUT = {(-1, 0, 2), (-1, 0, 5), (-1, 0, 9), (1, 0, 1), (1, 0, 4), (1, 0, 8), (-1, 1, 1), (-1, 1, 6), (-1, 1, 7), (1, 1, 0), (1, 1, 5), (1, 1, 10), (-1, 2, 0), (-1, 2, 4), (-1, 2, 8), (1, 2, 3), (1, 2, 6), (1, 2, 11)}     # cells nobody unlocked: side, tier, number
def cell(q, i): return q * (FRONT + BACK) / 2, Y0 + .2 + PITCH * (i + .5)


def add(k):
    V, piece = k.V, k.piece; N = k.mathutils.noise.noise; wall, flat, window, roof, steps, stack = (k.built[n] for n in ("wall", "flat", "window", "roof", "steps", "stack"))
    B, S, W = (("Brick", 99),), (("MossStone", 99),), (("TileGreen", 1.3), ("Brick", 99))

    def rail(p, pts, h=1.0):
        for a, b in zip(pts, pts[1:]):
            a, b = V(a), V(b); n = max(1, round((b - a).length / 1.4)); [p.beam(a.lerp(b, i / n), a.lerp(b, i / n) + V((0, 0, h)), .04, "Iron", bev=.003) for i in range(n + 1)]; [p.beam(a + V((0, 0, z)), b + V((0, 0, z)), .035, "Iron", bev=.003) for z in (h * .35, h * .68, h)]
    def bars(p, way, c, u0, u1, z0, z1, gap=.14):
        at = (lambda u, z: (u, c, z)) if way == "x" else (lambda u, z: (c, u, z)); n = max(2, round((u1 - u0) / gap)); [p.beam(at(u0 + (u1 - u0) * i / n, z0), at(u0 + (u1 - u0) * i / n, z1), .028, "Iron", bev=.002) for i in range(1, n)]; [p.beam(at(u0, z), at(u1, z), .05, "Iron", .02, bev=.002) for z in ((z0 + z1) / 2,)]
    def door(p, w=.95, h=2.1):
        """A cell door, hinge at the origin, shut along +X."""
        p.box((w / 2, 0, h / 2), (w, .09, h), "Planks", bev=.008, shade=.6); [p.box((w / 2, 0, z), (w + .01, .11, .09), "Iron", bev=.006) for z in (.25, 1.05, h - .22)]; p.box((w / 2, -.055, 1.5), (.2, .03, .14), "Iron", bev=.01); p.box((w - .13, -.07, 1.0), (.14, .06, .22), "Iron", bev=.012)
        for x in (.12, .34, .56, .78): [p.lathe((x, -.052, z), [(.018, 0), (.018, .01), (0, .02)], "Iron", 6) for z in (.6, 1.3, 1.75)]
        for z in (.25, 1.05, h - .22):                                      # the straps carry on round the pin they hang from, and are bolted through
            p.tube([(-.012, 0, z - .075), (-.012, 0, z + .075)], .026, "Iron", 9); p.tube([(-.012, 0, z + .075), (-.012, 0, z + .10)], [.030, .012], "Iron", 9); [p.lathe((x, s * .054, z), [(.020, 0), (.016, .010), (0, .016)], "Iron", 7) if s > 0 else p.tube([(x, -.054, z), (x, -.066, z)], .016, "Iron", 7) for s in (-1, 1) for x in (.09, w / 2, w - .09)]
        [p.box((w / 2, s * .050, .78), (.36, .018, .20), "Iron", bev=.005, shade=.8) for s in (-1, 1)]; p.box((w / 2, -.066, .685), (.40, .05, .02), "Iron", bev=.004); [p.tube([(w / 2 + u, -.062, .90), (w / 2 + u + .05, -.062, .90)], .010, "Iron", 7) for u in (-.15, .10)]   # the hatch his food came through
        g = [(w - .13 + .055 * sin(i * pi / 6), -.108, .93 - .055 * cos(i * pi / 6)) for i in range(13)]; p.tube(g, .010, "Iron", 7); p.tube([(w - .13, -.09, .985), (w - .13, -.12, .985)], .013, "Iron", 7); p.box((w - .13, -.102, 1.045), (.018, .006, .034), "Dark", bev=.001, shade=.2)   # a ring to pull it by, and the keyhole
        p.tube([(w - .30, -.075, 1.22), (w + .015, -.075, 1.22)], .017, "Iron", 8); [p.box((w - u, -.062, 1.22), (.035, .05, .07), "Iron", bev=.005) for u in (.24, .07)]; p.tube([(w - .20, -.075, 1.22), (w - .20, -.125, 1.20)], .010, "Iron", 7)   # the bolt
    k.built["gaol_rail"], k.built["bars"] = rail, bars

    # ---------------------------------------------------------------- the ground and the cave
    @piece
    def Go_Ground(p):
        flat(p, -26, 26, -4.7, 4, 0, "Cobble", .55, holes=[(-1.3, 1.3, -9, -.2)]); flat(p, -40, 40, 4, WALL, 0, "Cobble", .6); flat(p, -50, 50, WALL, Y0, 0, "Cobble", .7); flat(p, -50, 50, Y0, 98, 0, "Earth", .5, holes=[(-BACK, BACK, Y0, Y1)] + HOLES)
    @piece
    def Go_Way(p): k.K["Do_Way"](p)
    @piece
    def Go_Cave(p):
        """The living cave over the gaol. Same origin as the ground."""
        n, m, A, C, T = 130, 36, 49., 50., 38.; g = {}; O = 45.
        for j in range(m + 1):
            for i in range(n):
                a, h = 2 * pi * i / n, (j / m) * pi / 2; q = V((A * cos(a) * cos(h), C * sin(a) * cos(h), -1.5 + T * sin(h) ** .85)); f = k.cave_noise(*(q + V((60, 310, 0))), 25.); s = k.smooth01(1 - abs(N(V((q.x / 5 + 71, q.y / 5, q.z / 40 + 3)))) * 2.6) * (1 - k.smooth01((j / m - .9) / .1)); w = q * (1 - .10 * f - .035 * s); g[i, j] = (V((w.x, w.y + O, w.z)), .15 + .9 * f * (.35 + .65 * s))
        close = k.pierce(p, k.exits_kit.over("Go_Cave"), 2.55, 8.)  # where the lift goes up
        for j in range(m):
            for i in range(n):
                q = [(i, j), ((i + 1) % n, j), ((i + 1) % n, j + 1), (i, j + 1)][:3 if j == m - 1 else 4]; c = sum((g[t][0] for t in q), V((0, 0, 0))) / len(q)
                if abs(c.x) < 2.7 and c.y < 6 and c.z < 5 or k.ways_kit.opened("Go_Cave", c) or k.far_kit.opened("Go_Cave", c): continue  # the way in from the railway
                uv = [((i + a) / n * 34, (j + b) / m * 8) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))][:len(q)]; o = c + (c - V((0, O, 10))) * 2; p.face([g[t][0] for t in q], "CaveFlesh", [g[t][1] for t in q], True, uv, out=o)
        close()
    @piece
    def Fx_GaolHaze(p): [p._add([(-46, -2, z), (46, -2, z), (46, 92, z), (-46, 92, z)], "FxCeiling", 1, False, [(0, 0), (.5, 0), (.5, .5), (0, .5)]) for z in (20, 27)]

    # ---------------------------------------------------------------- the gatehouse and the wall
    @piece
    def Go_Gate(p):
        """The gatehouse, 12 m by 8, and the wall to either side. Through the arch into the yard; the porter's lodge on the left, the stair to the gate room and the wall walk on the right."""
        r = p.rnd; y0, y1 = WALL - 3, WALL + 5; T = 8.8; H = WALK; arch = (-1.5, 1.5, 0, 3.4)
        wall(p, "x", y0 + .3, -6, 6, 0, T, [arch, (-4.4, -3.7, 1.4, 2.6), (3.7, 4.4, 1.4, 2.6)] + [(x - .4, x + .4, H + 1., H + 2.5) for x in (-4, -1.4, 1.4, 4)], S, B, .6, 0); wall(p, "x", y1 - .3, -6, 6, 0, T, [arch] + [(x - .5, x + .5, H + 1., H + 2.5) for x in (-3.4, 0, 3.4)], S, B, .6, 0)
        for x, z0, z1 in ((-4.05, 1.4, 2.6), (4.05, 1.4, 2.6), (-4, H + 1., H + 2.5), (-1.4, H + 1., H + 2.5), (1.4, H + 1., H + 2.5), (4, H + 1., H + 2.5)): bars(p, "x", y0 + .2, x - .4, x + .4, z0, z1, .16)
        for x in (-3.4, 0, 3.4): bars(p, "x", y1 - .2, x - .5, x + .5, H + 1., H + 2.5, .16)
        for q in (-1, 1): wall(p, "y", q * 5.7, y0 + .6, y1 - .6, 0, T, [(WALL + .5, WALL + 1.6, H, H + 2.1)], *((S, B) if q < 0 else (B, S)), .6, 0); wall(p, "y", q * 1.75, y0 + .6, y1 - .6, 0, H - .2, [(y0 + (3.6 if q < 0 else 1.2), y0 + (4.7 if q < 0 else 2.3), 0, 2.2)], *((B, S) if q < 0 else (S, B)), .5, 0)
        st = (2.05, 3.2, y0 + 1.6, y1 - 1.4); hole = [st]; flat(p, -5.4, 5.4, y0 + .6, y1 - .6, H, "Planks", .6, holes=hole); flat(p, -5.4, 5.4, y0 + .6, y1 - .6, H - .2, "Planks", .4, False, holes=hole); steps(p, st[0], st[1], st[2], st[3], H, 0, "Stone"); p.box((st[1] + .04, (st[2] + st[3]) / 2, H - .1), (.08, st[3] - st[2], .22), "Planks", bev=.006); rail(p, [(st[1] + .06, st[2], H), (st[1] + .06, st[3], H), (st[0], st[3], H)])
        [flat(p, *sorted((q * 1.99, q * 5.41)), y0 + .6, y1 - .6, .04, "Stone", .6) for q in (-1, 1)]; flat(p, -5.4, 5.4, y0 + .6, y1 - .6, T - .2, "Planks", .4, False); flat(p, -6, 6, y0, y1, T, "Stone", .6)
        for x, y, a, b in ((0, y0 + .15, 12.2, .5), (0, y1 - .15, 12.2, .5), (-5.9, (y0 + y1) / 2, .5, 8), (5.9, (y0 + y1) / 2, .5, 8)): p.box((x, y, T + .12), (a + .2, b + .1, .3), "Stone", bev=.04)
        for i in range(9): t = pi * (i + .5) / 9; p.box((-1.75 * cos(t), y0 - .06, 2.35 + 1.55 * sin(t)), (.62, .3, .42), "Stone", (0, 90 - math.degrees(t) + 180, 0), .03, shade=.8)
        p.box((0, y0 - .1, 4.55), (5.6, .14, .7), "Stone", bev=.03); p.text("HER MAJESTY'S GAOL", (0, y0 - .18, 4.42), .36)
        for q in (-1, 1): k.turned(p, lambda: ([p.beam((w, 0, .1), (w, 0, 3.2), .05, "Iron", bev=.004) for w in (i * .21 for i in range(7))], [p.beam((0, 0, z), (1.28, 0, z), .08, "Iron", .03) for z in (.3, 1.7, 3.0)]), 78 if q < 0 else -82, (q * 1.42, y0 + (.7 if q < 0 else -.1), 0))
        # the wall
        for q in (-1, 1):
            a, b = 6 * q, EDGE * q; x0, x1 = min(a, b), max(a, b); wall(p, "x", WALL + .2, x0, x1, 0, WALK + 1.2, [], S, S, .4, 0); wall(p, "x", WALL + 1.6, x0, x1, 0, WALK, [], S, S, .4, 0); flat(p, x0, x1, WALL + .35, WALL + 1.85, WALK, "Stone", .6); p.box(((a + b) / 2, WALL + .2, WALK + 1.26), (x1 - x0, .56, .16), "Stone", bev=.03); p.box(((a + b) / 2, WALL + 1.72, WALK - .06), (x1 - x0, .5, .14), "Stone", bev=.03)
            wall(p, "y", b - .2 * q, WALL, WALL + 1.8, 0, WALK + 1.2, [], S, S, .4, 0); rail(p, [(x, WALL + 1.78, WALK) for x in (a, b - .4 * q)], .95)

    # ---------------------------------------------------------------- the cell block
    @piece
    def Go_Block(p):
        """The block: cells on three tiers down both sides of an open hall, iron galleries, two stairs and two bridges. 17 m by 34."""
        r = p.rnd; top = 3 * TIER + .1
        wall(p, "x", Y0 + .2, -BACK - .2, BACK + .2, 0, top + .4, [(-1.1, 1.1, 0, 2.8), (-1.6, 1.6, 4., 8.)], S, W, .4, 0); window(p, "x", Y0 + .2, (-1.6, 1.6, 4., 8.), "pane", .4, (5, 7)); bars(p, "x", Y0 + .05, -1.6, 1.6, 4., 8., .22)
        wall(p, "x", Y1 - .2, -BACK - .2, BACK + .2, 0, top + .4, [(-1.4, 1.4, 0, 2.6)], W, S, .4, 0)
        cy = [cell(1, i)[1] for i in range(CELLS)]
        for q in (-1, 1):
            out = [(y - .35, y + .35, t * TIER + 1.75, t * TIER + 2.35) for t in range(3) for y in cy]; wall(p, "y", q * (BACK), Y0 + .4, Y1 - .4, 0, top + .4, out, *((S, B) if q < 0 else (B, S)), .4, 0)
            for a, b, c, d in out: bars(p, "y", q * BACK, a, b, c, d, .14); p.face([(q * (BACK + .1), a, c), (q * (BACK + .1), b, c), (q * (BACK + .1), b, d), (q * (BACK + .1), a, d)], "Glass", .5, both=True)
            for t in range(3):
                z = t * TIER; doors = [(y - .48, y + .48, z, z + 2.1) for y in cy]; wall(p, "y", q * FRONT, Y0 + .4, Y1 - .4, z, z + TIER, doors, *((B, W) if q < 0 else (W, B)), .3, z)
                for i, y in enumerate(cy):
                    if (q, t, i) in SHUT: k.turned(p, lambda: door(p), 90 if q > 0 else -90, (q * (FRONT - .06), y - .48 * q, z))
                    elif r.random() < .8: k.turned(p, lambda: door(p), (90 if q > 0 else -90) + 173, (q * (FRONT - .2), y - .48 * q, z))
                    p.box((q * (FRONT - .17), y, z + 2.32), (.03, .3, .2), "Plate", bev=.004); k.turned(p, lambda: p.text(f"{'AB'[q > 0]}{t + 1}.{i + 1}", (0, 0, 0), .11, "Paper"), -90 * q, (q * (FRONT - .195), y, z + 2.28))
                for i in range(1, CELLS): y = Y0 + .2 + PITCH * i; wall(p, "x", y, *sorted((q * (FRONT + .15), q * (BACK - .2))), z, z + TIER - .12, [], B, B, .16, z)
                flat(p, *sorted((q * (FRONT - .15), q * (BACK - .2))), Y0 + .4, Y1 - .4, z + (.02 if not t else 0), "Stone", .55); flat(p, *sorted((q * (FRONT - .15), q * (BACK - .2))), Y0 + .4, Y1 - .4, z + TIER - .12, "Brick", .4, False)
                if t:
                    flat(p, *sorted((q * VOID, q * (FRONT - .15))), Y0 + .4, Y1 - .4, z, "Plate", .5); flat(p, *sorted((q * VOID, q * (FRONT - .15))), Y0 + .4, Y1 - .4, z - .06, "Plate", .35, False); p.beam((q * VOID, Y0 + .4, z - .1), (q * VOID, Y1 - .4, z - .1), .06, "Iron", .22, bev=.004)
                    gaps = [(CROSS[t] - .65, CROSS[t] + .65)] + ([(UP1[1], UP1[1] + 1.05)] if (q, t) == (-1, 1) else [(UP2[0] - 1.05, UP2[0])] if (q, t) == (1, 1) else [(UP2[1], UP2[1] + 1.05)] if (q, t) == (1, 2) else []); u = Y0 + .4
                    for a, b in sorted(gaps) + [(Y1 - .4, 0)]: rail(p, [(q * VOID, u, z), (q * VOID, a, z)]) if a - u > .3 else None; u = b
                    for i in range(CELLS + 1): y = Y0 + .4 + (Y1 - Y0 - .8) * i / CELLS; p.beam((q * (FRONT - .15), y, z - .55), (q * VOID, y, z - .12), .05, "Iron", bev=.004)
        flat(p, -FRONT, FRONT, Y0 - .1, Y1 + .1, .02, "Stone", .65)
        for t, y in CROSS.items(): z = t * TIER; flat(p, -VOID, VOID, y - .65, y + .65, z, "Plate", .5); flat(p, -VOID, VOID, y - .65, y + .65, z - .06, "Plate", .35, False); [(rail(p, [(-VOID, y + s * .62, z), (VOID, y + s * .62, z)]), p.beam((-VOID, y + s * .6, z - .12), (VOID, y + s * .6, z - .12), .06, "Iron", .2)) for s in (-1, 1)]
        for q, (a, b), z in ((-1, UP1, 0), (1, UP2, TIER)):  # the stairs
            x0, x1 = sorted((q * VOID, q * (VOID - 1.05))); n = 15
            for i in range(n): p.box(((x0 + x1) / 2, a + (b - a) * (i + .5) / n, z + TIER * (i + 1) / n - .03), (1.05, (b - a) / n + .05, .06), "Plate", bev=.004, shade=.55)
            for x in (x0 + .03, x1 - .03): p.beam((x, a, z - .02), (x, b, z + TIER - .12), .05, "Iron", .22, bev=.004)
            i = x1 if q < 0 else x0; o = x0 if q < 0 else x1; rail(p, [(i, a, z + .05), (i, b, z + TIER)]); [(flat(p, x0, x1, c, c + 1.05, h, "Plate", .5), flat(p, x0, x1, c, c + 1.05, h - .06, "Plate", .35, False)) for c, h in ((b, z + TIER),) + (((a - 1.05, z),) if z else ())]; rail(p, [(i, b, z + TIER), (i, b + 1.05, z + TIER), (o, b + 1.05, z + TIER)]); rail(p, [(o, a - 1.05, z), (i, a - 1.05, z), (i, a, z)]) if z else None
        flat(p, -BACK, BACK, Y0 + .3, Y1 - .3, top, "Planks", .4, False); [p.beam((-FRONT, Y0 + 1.6 + i * PITCH, top - .16), (FRONT, Y0 + 1.6 + i * PITCH, top - .16), .18, "Planks", .3, bev=.01, shade=.5) for i in range(CELLS)]; roof(p, -BACK, BACK, Y0, Y1, top + .4, 3.4, 5.); [stack(p, q * 5, y, top + 1.6, 2.6) for q in (-1, 1) for y in (Y0 + 8, Y1 - 9)]
        [p.beam((-VOID, 57.4 + i * .8, 2 * TIER - .02), (VOID, 57.4 + i * .8, 2 * TIER - .02), .01, "Iron", bev=0) for i in range(4)]
        p.box((0, Y0 - .06, 3.35), (4.4, .12, .5), "Stone", bev=.02); p.text("SILENCE", (0, Y0 - .13, 3.2), .34)
    @piece
    def Go_Porch(p):
        """Brick lean-tos over the two ways down to the diggings."""
        x0, x1, y0, y1 = HOLES[0]; H = 3.1; [wall(p, "y", x, Y1, y1 + .4, -1, H, [], *((S, B) if x < 0 else (B, S)), .3, 0) for x in (x0 - .15, x1 + .15)]; wall(p, "x", y1 + .25, x0 - .3, x1 + .3, -1, H, [], B, S, .3, 0); p.box((0, (Y1 + y1) / 2 + .2, H + .06), (x1 - x0 + 1., y1 - Y1 + 1.2, .14), "Slate", (0, 0, 0), .02)
        x0, x1, y0, y1 = HOLES[1]; [wall(p, "y", x, y0 - .9, y1 + .4, -1, H, [], *((S, B) if x < 22 else (B, S)), .3, 0) for x in (x0 - .15, x1 + .15)]; wall(p, "x", y1 + .25, x0 - .3, x1 + .3, -1, H, [], B, S, .3, 0); wall(p, "x", y0 - 1.05, x0 - .3, x1 + .3, 0, H, [(21.3, 22.7, 0, 2.3)], S, B, .3, 0); p.box((22, (y0 + y1) / 2 - .3, H + .06), (x1 - x0 + 1., y1 - y0 + 2.2, .14), "Slate", (0, 0, 0), .02); flat(p, x0, x1, y0 - .9, y0 + .1, .02, "Stone", .6)
    @piece
    def Go_Diggings(p):
        """What the lowest cells were dug into: down from the hall, a chamber in the bone, and up again by the punishment block. Same origin as the ground."""
        n = 14; pts = []
        for a, b in zip(PATH, PATH[1:]): m = max(1, round(math.dist(a[:2], b[:2]) / 1.1)); pts += [[u + (v - u) * i / m for u, v in zip(a, b)] for i in range(m)]
        pts.append(list(PATH[-1])); rings = []
        for i, (x, y, z, w, h) in enumerate(pts):
            a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]; d = V((b[0] - a[0], b[1] - a[1], 0)).normalized(); s = V((-d.y, d.x, 0)); ring = []
            for j in range(n + 1):
                t = pi * j / n; e = 1 + .16 * N(V((x * .55 + j * .3, y * .55, z + j * .4))) * (0 if j in (0, n) else 1); ring.append(V((x, y, z)) + s * (w * cos(t) * e * (1.12 if 0 < j < n else 1.)) + V((0, 0, h * sin(t) ** .7 * e)))
            rings.append((ring, V((x, y, z + h * .4))))
        u = 0
        for (A, ca), (C, cb) in zip(rings, rings[1:]):
            L = (cb - ca).length; c = (ca + cb) / 2
            for j in range(n):
                q = [A[j], A[j + 1], C[j + 1], C[j]]; m = sum(q, V((0, 0, 0))) / 4
                if m.x < -2.5 and abs(m.y - 85) < 1.5 and m.z < DEEP + 1.9: continue  # where they broke through into the Gullet: ways_kit.py
                p.face(q, "CaveBone", [.35 + .5 * abs(N(v * .5)) for v in q], True, [(u / 3, j / n * 3), (u / 3, (j + 1) / n * 3), ((u + L) / 3, (j + 1) / n * 3), ((u + L) / 3, j / n * 3)], both=True)
            q = [A[0], C[0], C[-1], A[-1]]; p.face(q, "Earth", .5, out=c - V((0, 0, 30)), both=False); u += L
        for i, (x, y, z, w, h) in enumerate(pts):  # ribs of it standing out of the walls
            if i % 3 or i in (0, len(pts) - 1) or z > DEEP + .1: continue
            ring = rings[i][0]; c = rings[i][1]; p.tube([v.lerp(c, .035) for v in ring], [.1 + .16 * abs(cos(pi * j / n)) for j in range(n + 1)], "CaveBone", 8, .9)
        r = p.rnd
        for (x0, y0, z0), (x1, y1, z1) in (((0, 70.4, 0), (0, 79.4, DEEP)), ((22, 68.6, 0), (22, 77.6, DEEP))):  # boards pegged across the slopes to tread on
            for i in range(18): f = (i + .5) / 18; p.box((x0 + r.uniform(-.05, .05), y0 + (y1 - y0) * f, z0 + (z1 - z0) * f + .01), (2.0, .16, .1), "Planks", (0, 0, r.uniform(-3, 3)), .01, shade=.6)
    @piece
    def Go_Cage(p):
        """Bars across a hollow in the bone, 2.6 m, its gate hanging open."""
        [p.beam((-1.3 + i * .16, 0, 0), (-1.3 + i * .16, 0, 2.5), .035, "Iron", bev=.003) for i in range(17) if not 5 <= i <= 10]; [p.beam((a, 0, z), (b, 0, z), .06, "Iron", .03) for z in (.2, 1.3, 2.3) for a, b in ((-1.3, -.55), (.4, 1.3))]; p.beam((-1.3, 0, 2.5), (1.3, 0, 2.5), .07, "Iron")
        k.turned(p, lambda: ([p.beam((i * .16, 0, .06), (i * .16, 0, 2.2), .035, "Iron", bev=.003) for i in range(7)], [p.beam((0, 0, z), (.96, 0, z), .06, "Iron", .03) for z in (.2, 1.3, 2.15)]), -78, (-.55, 0, 0))

    # ---------------------------------------------------------------- the yard
    @piece
    def Go_Wheel(p):
        """The treadwheel, where men climbed eight hours a day to grind nothing. A shed 13 m by 5 with the wheel in its back half."""
        W2 = 6.5; wall(p, "x", 4.8, -W2, W2, 0, 4.4, [], B, B, .3, 0); [wall(p, "y", x, 2.2, 4.65, 0, 4.4, [], B, B, .3, 0) for x in (-W2 + .15, W2 - .15)]; [p.beam((x, .1, 0), (x, .1, 3.5), .16, "Planks") for x in (-W2 + .1, -2.2, 2.2, W2 - .1)]; p.beam((-W2, .1, 3.5), (W2, .1, 3.5), .16, "Planks", .22)
        f = [(-W2 - .2, -.3, 3.55), (W2 + .2, -.3, 3.55), (W2 + .2, 5.1, 4.75), (-W2 - .2, 5.1, 4.75)]; p.face(f, "Slate", .6, both=True); [p.beam((x, -.2, 3.5), (x, 4.9, 4.62), .1, "Planks", .14) for x in (-5.2, -2.6, 0, 2.6, 5.2)]; R, cy, cz = 1.35, 3.1, 1.55; n = 24
        p.tube([(-5.9, cy, cz), (5.9, cy, cz)], .09, "Iron", 10); P = lambda t, a=R: (cy + a * cos(t), cz + a * sin(t))
        for i in range(n): t, u = 2 * pi * i / n, 2 * pi * (i + 1) / n; a, b, c = P(t), P(u), P(t, R - .2); p.box((0, (a[0] + c[0]) / 2, (a[1] + c[1]) / 2), (10.6, .22, .035), "Planks", (math.degrees(t), 0, 0), .004, shade=p.rnd.uniform(.5, .8)); [p.beam((x, *a), (x, *b), .07, "Iron", .05, bev=.003) for x in (-5.3, -2.65, 0, 2.65, 5.3)]
        for x in (-5.3, 0, 5.3): [p.beam((x, cy, cz), (x, *P(2 * pi * i / 8)), .05, "Iron", bev=.003) for i in range(8)]
        for i in range(9): x = -5.3 + i * 1.325; p.box((x, 1.45, 1.75), (.05, .7, 1.9), "Planks", bev=.006, shade=.6)
        p.beam((-5.4, 1.15, 2.35), (5.4, 1.15, 2.35), .06, "Planks"); p.box((0, 1.3, .3), (10.8, .7, .1), "Planks", bev=.01, shade=.6); [p.box((x, 1.3, .13), (.12, .6, .26), "Planks", bev=.01) for x in (-5, -2.5, 0, 2.5, 5)]
    @piece
    def Go_Governor(p):
        """The governor's office, 8 m by 6, one room with the prisoners' property store behind it."""
        W2, D, H = 4., 6., 3.4; b = [(-.6, .6, .1, 2.4), (-3.2, -1.8, 1., 2.6), (1.8, 3.2, 1., 2.6)]; wall(p, "x", .2, -W2, W2, 0, H, b, B, W, .4, .1); [window(p, "x", .2, h, "pane", .4, (3, 4)) for h in b[1:]]; [(p.box(((h[0] + h[1]) / 2, -.05, h[2] - .08), (1.8, .22, .16), "Stone", bev=.02), p.box(((h[0] + h[1]) / 2, -.04, h[3] + .14), (1.8, .16, .28), "Stone", bev=.02)) for h in b[1:]]
        wall(p, "x", D - .2, -W2, W2, 0, H, [], W, B, .4, .1); [wall(p, "y", x, .4, D - .4, 0, H, [], *((B, W) if x < 0 else (W, B)), .4, .1) for x in (-W2 + .2, W2 - .2)]; wall(p, "x", 3.7, -W2 + .4, W2 - .4, 0, H, [(1.6, 2.7, .1, 2.3)], W, B, .2, .1); flat(p, -W2 + .4, W2 - .4, .3, D - .4, .1, "Planks", .65); p.box((0, .2, .04), (1.4, .5, .12), "Stone", bev=.02); flat(p, -W2 + .4, W2 - .4, .3, D - .4, H - .1, "Planks", .4, False); roof(p, -W2, W2, 0, D, H, 2., 2.); stack(p, -2.6, 3, H + .8, 2.); p.box((0, -.08, 2.85), (2.6, .1, .4), "Stone", bev=.02); p.text("GOVERNOR", (0, -.14, 2.75), .24)

    # ---------------------------------------------------------------- what is in the cells
    @piece
    def Go_Bunk(p):
        """A plank bed on chains, 1.9 m, with what passes for a mattress. Its long side is to the wall at +Y."""
        p.box((0, .3, .45), (1.9, .66, .05), "Planks", bev=.008, shade=.6); p.box((.03, .3, .53), (1.8, .6, .1), "Cloth", (0, 0, 1), .04, shade=.6); p.box((-.7, .32, .62), (.4, .46, .1), "Cloth", (0, 0, 6), .04, shade=.75); [p.tube([(x, 0, .46), (x, .62, 1.15)], .012, "Iron", 5) for x in (-.8, .8)]
    @piece
    def Go_Pail(p): p.lathe((0, 0, 0), [(.13, 0), (.17, .3), (.18, .3), (.165, .28), (.12, .03), (0, .03)], "Plate", 14); p.tube([(-.17, 0, .28), (-.14, 0, .42), (0, 0, .48), (.14, 0, .42), (.17, 0, .28)], .008, "Iron", 5)
    @piece
    def Go_Oakum(p):
        """Old rope to be picked apart, and the heap that was."""
        r = p.rnd; [p.tube([(r.gauss(0, .22), r.gauss(0, .2), .02 + j * .02 + r.uniform(0, .08)) for _ in range(6)], .022, "Cloth", 6, r.uniform(.5, .8)) for j in range(9)]; p.box((.55, 0, .1), (.35, .3, .2), "Planks", bev=.01)
    @piece
    def Go_Press(p):
        """Pigeonholes for what the prisoners came in with, some still tied up in their bundles. 2 m wide."""
        r = p.rnd; p.box((0, .42, 1.0), (2.0, .04, 2.0), "Planks", bev=.004, shade=.5); [p.box((x, .21, 1.0), (.04, .42, 2.0), "Planks", bev=.006, shade=.65) for x in (-.98, -.49, 0, .49, .98)]; [p.box((0, .21, z), (2.0, .42, .04), "Planks", bev=.006, shade=.65) for z in (.02, .42, .82, 1.22, 1.62, 1.98)]
        for i in range(4):
            for j in range(5):
                if r.random() < .55: p.box((-.735 + i * .49, .2, .14 + j * .4), (r.uniform(.24, .36), .28, r.uniform(.14, .24)), "Cloth", (0, 0, r.uniform(-15, 15)), .06, shade=r.uniform(.4, .8)); p.box((-.735 + i * .49, .04, .16 + j * .4), (.09, .004, .05), "Paper", (0, 0, 0), 0)
    @piece
    def Go_Keys(p):
        """The key board, half its hooks empty. Hangs on a wall at y = 0."""
        r = p.rnd; p.box((0, -.02, 0), (1.1, .04, .7), "Panel", bev=.01)
        for i in range(9):
            for j in range(3): x, z = -.46 + i * .115, .22 - j * .22; p.tube([(x, -.04, z), (x, -.07, z), (x, -.075, z + .015)], .005, "OldBrass", 5); (p.tube([(x + .018 * cos(t), -.07, z - .02 + .018 * sin(t)) for t in (pi * u / 4 for u in range(9))], .004, "Iron", 5), p.beam((x, -.07, z - .038), (x, -.07, z - .11), .007, "Iron", bev=0)) if r.random() < .5 else None
    @piece
    def Go_Shackles(p):
        """Irons on a ring in the wall at y = 0."""
        p.tube([(.07 * cos(t), -.03, 1.3 + .07 * sin(t)) for t in (pi * i / 6 for i in range(13))], .014, "Iron", 6)
        for q in (-1, 1): c = [(q * .02 + q * .3 * t, -.05 - .04 * sin(pi * t), 1.22 - .75 * t) for t in (i / 12 for i in range(13))]; [p.tube([a, b], .012 if i % 2 else .02, "Iron", 5) for i, (a, b) in enumerate(zip(c, c[1:]))]; p.tube([(q * .34 + .05 * cos(t), -.06 + .05 * sin(t), .44) for t in (pi * i / 5 for i in range(10))], .015, "Iron", 6)
    def scraps(p, many):
        r = p.rnd
        for _ in range(many):
            x, y, a, t = r.uniform(-1.6, 1.6), r.uniform(-1.6, 1.6), r.uniform(0, 180), r.random()
            if t < .35: q = [V((x, y, .012))]; [q.append(q[-1] + V((r.uniform(-.2, .2), r.uniform(-.2, .2), 0))) for _ in range(4)]; p.tube(q, .011, "Cloth", 5, .7)
            elif t < .6: k.loose(p, x, y, r, "gaol")
            elif t < .8: p.box((x, y, .03), (r.uniform(.06, .2), r.uniform(.05, .11), .06), "Brick", (0, 0, a), .008, shade=.7)
            elif t < .92: p.lathe((x, y, 0), [(.06, 0), (.075, .05), (.07, .05), (.05, .01), (0, .01)], "Plate", 10)
            else: p.tube([(x + .06 * cos(i), y + .06 * sin(i), .012) for i in range(6)], .01, "Iron", 5)
    @piece
    def Go_Litter_A(p): scraps(p, 24)
    @piece
    def Go_Litter_B(p): scraps(p, 14)

    # ---------------------------------------------------------------- what has got in
    # ---------------------------------------------------------------- the front, all the way up into the ceiling
    _cave = []
    def ceiling(x, y, low=.3):
        """How high the cave is over a place, or nothing if that is outside it."""
        if not _cave: from mathutils.bvhtree import BVHTree; me = k.get("Go_Cave"); _cave.append(BVHTree.FromPolygons([v.co[:] for v in me.vertices], [tuple(f.vertices) for f in me.polygons]))
        h = _cave[0].ray_cast(V((x, y, low)), V((0, 0, 1))); return None if h[0] is None or h[1].z > .97 and h[0].z < 1 else h[0].z
    TOP, G0, G1 = 8.8, WALL - 3, WALL + 5
    def along(face, step=.5):
        """A line round one face of the front, half a metre at a time unless you say: where, and which way is out of the wall."""
        q = [(-40, WALL), (-6, WALL), (-6, G0), (6, G0), (6, WALL), (40, WALL)] if face < 0 else [(-40, WALL + .4), (-6, WALL + .4), (-6, G1), (6, G1), (6, WALL + .4), (40, WALL + .4)]; got = []
        for (x0, y0), (x1, y1) in zip(q, q[1:]):
            n = max(2, round(math.dist((x0, y0), (x1, y1)) / step)); got += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
        out = []
        for i, (x, y) in enumerate(got):  # which way is out, turning gently at the corners
            e = round(1 / step); a, b = got[max(0, i - e)], got[min(len(got) - 1, i + e)]; d = V((b[0] - a[0], b[1] - a[1], 0)).normalized(); o = V((d.y, -d.x, 0)) * (1 if face < 0 else -1); out.append((V((x, y, 0)), o))
        return out
    @piece
    def Go_Front(p):
        """What stands on the gatehouse and the wall: sheer stone, up and up until the cave has it. Same origin as the ground. It goes on a little past the ceiling, where nobody can see."""
        r = p.rnd; top = max(ceiling(x, y) or 0 for x in (-6, -3, 0, 3, 6) for y in (G0, G1)) + 1.2; slits = [(x - .35, x + .35, z, z + 1.7) for z in (11.2, 15.4, 19.6) for x in (-3.6, 0, 3.6) if (x, z) != (0, 19.6)]
        for y, h in ((G0 + .3, slits), (G1 - .3, slits[:3])): wall(p, "x", y, -6, 6, TOP, top, h, S, B, .6, 0); [bars(p, "x", y - .1, *q, .17) for q in h]
        for q in (-1, 1): wall(p, "y", q * 5.7, G0 + .6, G1 - .6, TOP, top, [], *((S, B) if q < 0 else (B, S)), .6, 0)
        for z in (14.2, 18.4, 22.6): p.box((0, G0 - .02, z), (12.4, .3, .34), "Stone", bev=.04); p.box((0, G1 + .02, z), (12.4, .3, .34), "Stone", bev=.04); [p.box((q * 6.02, (G0 + G1) / 2, z), (.3, 8.3, .34), "Stone", bev=.04) for q in (-1, 1)]
        for q in (-1, 1):
            for z0, z1, w in ((0, 9.4, 1.0), (9.4, 17, .75), (17, top, .5)): p.box((q * 5.6, G0 - w / 2 + .1, (z0 + z1) / 2), (1.1, w, z1 - z0), "MossStone", bev=.04, shade=.8); p.box((q * 5.6, G0 - w / 2 + .06, z1), (1.3, w + .16, .24), "Stone", (14, 0, 0), .03) if z1 < top else None
        n = 9; X = [6 + (EDGE - 6) * i / n for i in range(n + 1)] + [EDGE + 5]
        for q in (-1, 1):
            for a, b in zip(X, X[1:]):
                h = [ceiling(q * u, WALL + v) for u in (a, (a + b) / 2, b) for v in (0, .4)]; h = [c for c in h if c]
                if not h: continue
                x0, x1 = sorted((q * a, q * b)); m = (x0 + x1) / 2; t = max(h) + 1.2
                if a >= EDGE: wall(p, "x", WALL + .2, x0, x1, 0, t, [(x0 + .1, x1, 0, 2.7)] if q < 0 else [], S, S, .4, 0); continue  # on the left you can still squeeze round the end
                if t < WALK + 3.2: continue
                holes = [(m - .5, m + .5, WALK + 1.36, WALK + 2.5)] if t > WALK + 4 else []; holes += [(m - .3, m + .3, 10.6, 12.2)] if t > 16 and r.random() < .7 else []
                wall(p, "x", WALL + .2, x0, x1, WALK + 1.2, t, holes, S, S, .4, 0); [bars(p, "x", WALL + .2, *h, .16) for h in holes[1:]]; [bars(p, "x", WALL + .1, *h, .25) for h in holes[:1]]
                for z in (9.4, 14.2, 18.4): (p.box((m, WALL + .2, z), (x1 - x0, .62, .28), "Stone", bev=.03) if z < t - 3 else None)
            for a in X[2:-1:2]:
                t = ceiling(q * a, WALL - .4) or 0
                if t > 5: [p.box((q * a, WALL - w / 2 + .1, (z0 + min(z1, t + 1)) / 2), (1.0, w, min(z1, t + 1) - z0), "MossStone", bev=.04, shade=.8) for z0, z1, w in ((0, 7, .9), (7, 14, .65), (14, 40, .4)) if t > z0]
        for q in (-1, 1): p.box((q * 5.75, G1 - .25, (TOP + top) / 2), (.6, .6, top - TOP), "MossStone", bev=.04, shade=.8)   # the back corners; the buttresses have the front ones
    def grown(u, x, z, top, face):
        """How far the cave stands out of the stone here, or how far behind its face where it is still wall, so that the edge is a line of its own and not a row of steps. u: along the face."""
        ax = abs(x); f = z / max(1, top); t = -.02 + .95 * N(V((u * .13, z * .10, face * 4))) + .5 * N(V((u * .37, z * .2, 9 + face))) + .55 * k.smooth01((ax - 12) / 20) + .75 * k.smooth01((f - .55) / .45) + .28 * k.smooth01(1 - z / 4.5) * (ax > 7)
        keep = [(-3.4, 3.4, -1, 5.7), (-5.4, -3, 1, 3), (3, 5.4, 1, 3)] + [(a - .9, a + .9, WALK + .5, WALK + 3) for a in (-4, -1.4, 1.4, 4)] + [(a - .75, a + .75, b - .4, b + 2.1) for a in (-3.6, 0, 3.6) for b in (11.2, 15.4)] + [(q - .6, q + .6, WALK - .4, WALK + 2.6) for q in (-6, 6)] if ax < 6.6 else [(-41, -34.6, -1, 3), (-10.8, -8, -1, 1.6), (-19, -17, 2.6, 4.4), (17, 19, 2.6, 4.4), (-99, 99, WALK - (.3 if face > 0 else -.8), WALK + (2.6 if face > 0 else 2.9))]
        for a, b, lo, hi in keep: t = min(t, 1.6 * max(a - x, x - b, lo - z, z - hi))
        return (max(-.36, t) if t <= 0 else 1.25 * t / (1 + .45 * t) + .10 * min(1, t * 4) * N(V((u * 1.3, z * .5, 3)))), t
    @piece
    def Go_Swallowed(p):
        """The living half of the front: cave that has come through the stone from the ceiling to the ground, both faces of it. Same origin as the ground."""
        for face in (-1, 1):
            q = along(face, .27); cols = []
            for i, (c, o) in enumerate(q):
                top = ceiling(*(c + o * .3).xy)
                if top is None: cols.append(None); continue
                col = []; m = 110
                for j in range(m + 1):
                    z = -.1 + (top + .5) * (j / m); d, t = grown(i * .27, c.x, z, top, face); e = c + o * (d + 3.6 * min(1.2, max(0, 1 - (top - z) / max(.4, min(3.4, top - WALK - 2.7)))) ** 3 + (1.4 if face > 0 and abs(c.x) > 6.05 and z < WALK else 0)); tt = ceiling(e.x, e.y) if j > m - 15 else None; col.append((V((e.x, e.y, min(z, tt + .4) if tt else z)), t if j < m - 9 else 1.))
                cols.append(col)
            for i, (a, b) in enumerate(zip(cols, cols[1:])):
                for j in range(110) if a and b else ():
                    f = [a[j], b[j], b[j + 1], a[j + 1]]
                    if max(t for _, t in f) <= -.6 or (f[2][0] - f[0][0]).length > 4: continue
                    s = [.5 + .32 * N(V((h[0].x * .35, h[0].y * .35, h[0].z * .35))) + .12 * min(1, max(0, h[1])) for h in f]; p.face([h[0] for h in f], "CaveFlesh", s, True, [((i + e) * .27 / 9, h[0].z / 9) for e, h in zip((0, 1, 1, 0), f)], out=sum((h[0] for h in f), V((0, 0, 0))) / 4 - q[i][1] * 4)
    def growth(name, vox=.07, keep=.42):
        def wrap(fn): fn.__name__ = name; piece(fn); k.MELT[name] = (vox, keep); return fn
        return wrap
    @growth("Go_Growth_Front", .13, .35)
    def swallow(p):
        """The veins it holds the front with: out of the ceiling and down the stone. Same origin as the ground."""
        r = p.rnd
        for face, many in ((-1, 46), (1, 26)):
            q = along(face)
            for s in range(many):
                i = int((s + r.uniform(.1, .9)) / many * len(q)); c, o = q[i]; t = ceiling(*(c + o * .5).xy)
                if t is None or t < 7: continue
                L = min(t - (6.8 if face > 0 else 5.6), r.uniform(4, 9) + (6 if r.random() < .3 else 0)) if abs(c.x) < 9 or face > 0 or r.random() < .45 else t; w = r.uniform(.16, .4); ph = r.uniform(0, 99); lean = r.uniform(-.12, .12); n = 14; pts = []
                for j in range(n + 1):
                    f = j / n; k_ = min(len(q) - 1, max(0, round(i + (lean * L * f + 1.3 * N(V((ph, f * 2.6, 0)))) * 2))); a, b = q[k_]; zz = t + .4 - (L + .4) * f; pts.append(a + b * (2.0 * (1 - f) ** 5 + .06 + max(0, grown(k_ * .5, a.x, zz, t, face)[0])) + V((0, 0, t + .4 - (L + .4) * f)))
                p.tube(pts, [w * (1.1 - f / n) + .025 for f in range(n + 1)], "Growth", 8)
                for _ in range(2):
                    j = r.randint(4, 10); a = pts[j]; e = r.choice((-1, 1)); m = 7; l = r.uniform(1.2, 3); side = V((-o.y, o.x, 0)) * e; p.tube([a + side * (l * u / m * .8) + V((0, 0, max(-l * u / m - .2 * sin(u), 6.4 - a.z if face > 0 else -99))) for u in range(m + 1)], [w * (1 - j / n) * (1.05 - u / m) + .02 for u in range(m + 1)], "Growth", 7)
    @growth("Go_Growth_Hall")
    def hall(p):
        """It has come up out of the diggings through the end of the hall, and climbed the galleries towards the light. Origin on the hall floor at the foot of the end wall, looking back along -Y."""
        r = p.rnd
        for i in range(15):
            q = r.choice((-1, 1)); x = q * r.uniform(1.6, 2.9); top = r.uniform(3.5, 8.8); c = [V((x, -.1, -.3))]
            for j in range(1, 9): t = j / 8; c.append(V((x + q * .5 * t + .35 * N(V((i * 3., t * 3, 1))), -.15 - .35 * abs(N(V((i, t * 2, 5)))) - (max(0, t - .7) * r.uniform(2, 9)), top * min(1, t * 1.25) - max(0, t - .85) * 2)))
            w = r.uniform(.09, .24); p.tube(c, [w * (1.2 - .85 * j / 8) for j in range(9)], "Growth", 8)
        for i in range(8): x = r.uniform(-2.6, 2.6); L = r.uniform(3, 9); x += (1.9 if x > 0 else -1.9) * (abs(x) < 1.5); p.tube([V((x + .7 * N(V((i * 2., t * 3, 9))), -L * t, .05 + .07 * sin(t * 9 + i))) for t in (j / 9 for j in range(10))], [.2 * (1.1 - t) + .03 for t in (j / 9 for j in range(10))], "Growth", 8)
    @growth("Go_Growth_Bone")
    def bone(p):
        """What sits in the chamber in the bone. 3 m across."""
        r = p.rnd; [p.lathe((r.gauss(0, .5), r.gauss(0, .4), -.2), [(.6, 0), (.8, .4), (.55, 1.0), (.2, 1.4), (0, 1.45)], "Growth", 10) for _ in range(6)]
        for i in range(14): a = 2 * pi * i / 14 + r.uniform(-.2, .2); L = r.uniform(1.4, 4.2); up = r.uniform(.3, 1.8); p.tube([(cos(a) * L * t, sin(a) * L * t * .8, .5 * (1 - t) + up * sin(pi * t) + .02) for t in (j / 7 for j in range(8))], [.2 * (1.15 - t) + .02 for t in (j / 7 for j in range(8))], "Growth", 8)
