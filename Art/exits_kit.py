"""The ways out in the south of the ring, each made of what its district had: a pleasure balloon in the Gardens, the hoist that brought the Gaol its stone, the trap the star of the Theatre rose
through, and the Infirmary's furnace chimney. exits.py puts them on the map, Content/Data/exits.tsv tells the game where you stand, and trip.py what each one does."""
import math
from math import sin, cos, pi


def add(k):
    piece, V = k.piece, k.V
    def bell(p, x, y, h=1.9):
        """A bell on a post, to call with."""
        p.box((x, y, h / 2), (.12, .12, h), "Planks", bev=.012, shade=.7); p.beam((x, y, h - .06), (x, y - .34, h - .06), .05, "Iron"); p.lathe((x, y - .28, h - .36), [(.13, 0), (.115, .03), (.08, .14), (.06, .2), (0, .23)], "OldBrass", 14); p.tube([(x, y - .28, h - .4), (x, y - .28, h - .78)], .008, "Cloth", 5)
    def bag(p, c, s, r):
        """A sandbag hung by its neck: c is the knot."""
        p.lathe(c - V((0, 0, .52 * s)), [(.02, 0), (.13 * s, .03 * s), (.165 * s, .16 * s), (.14 * s, .32 * s), (.05 * s, .44 * s), (.035 * s, .47 * s), (.07 * s, .54 * s)], "Canvas", 10, r.uniform(.5, .75))
    @piece
    def Out_Balloon(p):
        """The Gardens' captive balloon, still on its ropes: 9 m across and 15.6 m to the crown, with a wicker basket you step into from -Y. Origin on the grass under the middle."""
        r = p.rnd; n, m, R = 24, 16, 4.5; mid = 10.9; prof = []
        for j in range(m + 1):  # a globe above, drawn in to a neck below
            t = pi * j / m; z = mid - R * cos(t); w = R * sin(t); f = j / m
            if f < .5: g = (1 - f / .5); w = max(.42, R * sin(t) * (1 - .30 * g * g)); z = mid - R * cos(t) - 1.3 * g ** 3
            prof.append((w if j < m else .02, z))
        rim = lambda j, i: V((prof[j][0] * (1 + (.022 if i % 2 else 0) * (1 - abs(2 * j / m - 1))) * cos(2 * pi * i / (2 * n)), prof[j][0] * (1 + (.022 if i % 2 else 0) * (1 - abs(2 * j / m - 1))) * sin(2 * pi * i / (2 * n)), prof[j][1]))
        for i in range(2 * n):
            stripe = (i // 4) % 2
            for j in range(m): p.face([rim(j, i), rim(j, i + 1), rim(j + 1, i + 1), rim(j + 1, i)], "Cloth" if stripe else "Canvas", (.75 if stripe else .85) * r.uniform(.94, 1.05), True, [(i / 4, j / 2), ((i + 1) / 4, j / 2), ((i + 1) / 4, (j + 1) / 2), (i / 4, (j + 1) / 2)], out=(0, 0, mid), both=j == 0)
        p.lathe((0, 0, mid - .16), [(R * 1.012, 0), (R * 1.025, .16), (R * 1.012, .32)], "Gilt", 48, .5)
        hoop = 4.0; p.tube([(.75 * cos(a), .75 * sin(a), hoop) for a in (2 * pi * i / 20 for i in range(21))], .045, "Planks", 7)
        for i in range(n):  # the net, and its lines gathered down to the hoop
            a = 2 * pi * i / n; q = [rim(j, 2 * i) * 1. + V((cos(a), sin(a), 0)) * .025 for j in range(m, m // 2 - 1, -1)]; p.tube([*q, V((.75 * cos(a), .75 * sin(a), hoop))], .013, "Canvas", 4, .5)
        W, D, H = .98, .82, 1.08; base = .16; p.box((0, 0, base), (2 * W, 2 * D, .1), "Planks", bev=.01, shade=.7)  # the basket
        for x0, y0, x1, y1 in ((-W, D, W, D), (-W, -D, -W, D), (W, -D, W, D), (-W, -D, -.48, -D), (.48, -D, W, -D)):
            L = math.dist((x0, y0), (x1, y1)); s = max(2, round(L / .14))
            for i in range(s + 1): x, y = x0 + (x1 - x0) * i / s, y0 + (y1 - y0) * i / s; p.tube([(x, y, base), (x, y, base + H)], .012, "Planks", 5, .8)
            for j in range(12): z = base + .08 + j * (H - .1) / 11; q = [(x0 + (x1 - x0) * i / s, y0 + (y1 - y0) * i / s, z) for i in range(s + 1)]; ox, oy = (y1 - y0) / L * .02, (x1 - x0) / L * .02; p.tube([(x + ox * (-1) ** (i + j), y + oy * (-1) ** (i + j), z) for i, (x, y, z) in enumerate(q)], .034, "Planks", 5, .95 if j % 3 else .7)
            p.beam((x0, y0, base + H), (x1, y1, base + H), .09, "Cloth", .08, bev=.03, shade=.6)
        for x in (-W, W):
            for y in (-D, D): p.tube([(x, y, base + H), (x * .56, y * .62, hoop)], .018, "Canvas", 5, .5)
        for i in range(10): x, y = ((-1) ** i * (W + .13), -.6 + .3 * (i // 2)) if i < 8 else (-.4 + .8 * (i - 8), D + .13); bag(p, V((x, y, base + H - .1)), .8, r)
        for i in range(6):  # tied down
            a = 2 * pi * i / 6 + pi / 6; e = V((5.2 * cos(a), 5.2 * sin(a), 0)); p.tube([V((.75 * cos(a), .75 * sin(a), hoop)).lerp(e, t) - V((0, 0, .25 * sin(pi * t))) for t in (0, .2, .4, .6, .8, 1)], .017, "Canvas", 5, .45); p.beam(e + V((0, 0, .35)), e - V((0, 0, .2)), .09, "Iron")
        p.tube([(.1, .3, prof[0][1] + .2), (.3, 1.4, 4.6), (.9, 2.3, 2.2), (1.7, 2.8, .4), (2.6, 3.0, .12), (3.4, 3.1, .12)], .10, "Canvas", 9, .45)  # the hose from the gas main
        p.lathe((3.6, 3.1, 0), [(.26, 0), (.26, .08), (.15, .12), (.15, .62), (.2, .66), (.2, .8), (0, .86)], "Iron", 14); p.tube([(3.6 + .24 * cos(a), 3.1 + .24 * sin(a), 1.0) for a in (2 * pi * i / 14 for i in range(15))], .022, "Iron", 6); p.beam((3.36, 3.1, 1.0), (3.84, 3.1, 1.0), .03, "Iron"); p.tube([(3.6, 3.1, .8), (3.6, 3.1, 1.0)], .025, "Iron", 6)
        bell(p, -1.75, -1.1)
    @piece
    def Out_Hoist(p):
        """The Gaol's stone hoist: a cage on two ropes in a timber tower 13 m high, and the ropes go on up into the rock. You walk in from -Y. Origin on the ground under the cage."""
        r = p.rnd; T, B, S = 13., 2.05, 1.5; leg = lambda x, y, z: V((x * (B + (S - B) * z / T), y * (B + (S - B) * z / T), z))
        for x in (-1, 1):
            for y in (-1, 1): p.beam(leg(x, y, -.1), leg(x, y, T), .28, "Planks", .28, bev=.02, shade=.65); p.box((x * B, y * B, .12), (.62, .62, .24), "MossStone", bev=.03)
        zs = [0, 3.1, 6.4, 9.7, T]
        for a, b in zip(zs, zs[1:]):
            for side in range(4):
                c = lambda q, z: leg(*((q, -1) if side == 0 else (q, 1) if side == 1 else (-1, q) if side == 2 else (1, q)), z)
                p.beam(c(-1, b), c(1, b), .2, "Planks", .22, bev=.015, shade=.6)
                if side or a: p.beam(c(-1, a + .15), c(1, b - .1), .13, "Planks", .1, bev=.01, shade=.55); (p.beam(c(1, a + .15), c(-1, b - .1), .13, "Planks", .1, bev=.01, shade=.5) if (side + round(a)) % 2 else None)
        wheel = T + .75; p.beam((0, -S - .2, T + .1), (0, S + .2, T + .1), .3, "Planks", .3, bev=.02, shade=.6)
        for y in (-.35, .35):
            c = V((0, y, wheel)); p.tube([c + V((.62 * cos(a), 0, .62 * sin(a))) for a in (2 * pi * i / 24 for i in range(25))], .05, "Iron", 6); [p.beam(c, c + V((.6 * cos(a), 0, .6 * sin(a))), .04, "Iron") for a in (pi * i / 3 for i in range(6))]
            p.tube([(.6, y, 2.7), (.6, y, wheel)], .02, "Canvas", 5, .5); p.tube([(-.62, y, wheel), (-3.3, y, .75)], .02, "Canvas", 5, .5); p.tube([(-.62, y, 2.7), (-.62, y, 29)], .022, "Iron", 5)  # and up through the roof of the cave
        p.tube([(0, -.6, wheel), (0, .6, wheel)], .06, "Iron", 8); [p.beam((q * .3, y, T + .1), (0, y, wheel), .1, "Planks") for q in (-1, 1) for y in (-.6, .6)]
        # the cage
        W, H = .98, 2.45; p.box((0, 0, .07), (2 * W + .06, 2 * W + .06, .1), "Planks", bev=.01, shade=.75); p.box((0, 0, H), (2 * W + .08, 2 * W + .08, .07), "Plate", bev=.01, shade=.7)
        for x in (-W, W):
            for y in (-W, W): p.box((x, y, H / 2), (.08, .08, H), "Iron", bev=.008)
        for i in range(1, 13):
            q = -W + 2 * W * i / 13
            for a in ((q, W), (-W, q), (W, q)): p.tube([(*a, .1), (*a, H)], .016, "Iron", 5)
        for z in (.95, 1.75): [p.box(c, s, "Iron", bev=.006) for c, s in (((0, W, z), (2 * W, .03, .07)), ((-W, 0, z), (.03, 2 * W, .07)), ((W, 0, z), (.03, 2 * W, .07)))]
        for i in range(7): q = -W - .02 - .001 * i; y = -W - .05 - i * .05; p.tube([(q, y, .1), (q, y, H - .3)], .015, "Iron", 5)  # its gate, folded back
        for x in (-.62, .6): p.tube([(x, -.35, H), (x, 0, H + .3), (x, .35, H)], .03, "Iron", 6)
        # the winch, with the rope still on it
        for y in (-.95, .95): p.beam((-3.9, y, 0), (-3.3, y, .85), .16, "Planks"); p.beam((-2.7, y, 0), (-3.3, y, .85), .16, "Planks")
        p.tube([(-3.3, -1.2, .75), (-3.3, 1.3, .75)], .05, "Iron", 8); p.tube([(-3.3, -.8, .75), (-3.3, .8, .75)], .26, "Planks", 14, .7); [p.tube([(-3.3 + .29 * cos(a), y0 + .02 * a / pi, .75 + .29 * sin(a)) for a in (pi * i / 6 for i in range(60))], .02, "Canvas", 4, .5) for y0 in (-.6, .15)]
        c = V((-3.3, 1.3, .75)); p.tube([c + V((.55 * cos(a), 0, .55 * sin(a))) for a in (2 * pi * i / 18 for i in range(19))], .04, "Iron", 6); [p.beam(c, c + V((.72 * cos(a), 0, .72 * sin(a))), .035, "Iron") for a in (2 * pi * i / 6 for i in range(6))]
        bell(p, 1.75, -2.5)
    @piece
    def Out_Trap(p):
        """The star's trap: a platform 2.2 m square standing proud of the stage, on four ropes that go up to the gridiron, with sandbags to outweigh whoever stands on it. Origin on the stage under its middle."""
        r = p.rnd; W, T = 1.1, 13.9; p.box((0, 0, .07), (2 * W, 2 * W, .1), "Planks", bev=.012, shade=.95); [p.beam((q * W, -W, .09), (q * W, W, .09), .07, "OldBrass", .13, bev=.01) for q in (-1, 1)]; [p.beam((-W, q * W, .09), (W, q * W, .09), .07, "OldBrass", .13, bev=.01) for q in (-1, 1)]
        for i in range(5):  # the star
            a, b, c = (V((R * cos(t), R * sin(t), .1235)) for R, t in ((.72, pi / 2 + 2 * pi * i / 5), (.29, pi / 2 + 2 * pi * (i + .5) / 5), (.29, pi / 2 + 2 * pi * (i - .5) / 5))); p.face([V((0, 0, .1235)), c, a, b], "Gilt", .8, out=(0, 0, -9), both=False)
        for x in (-1, 1):
            for y in (-1, 1): p.tube([(x * W, y * W, .1), (x * W, y * W, T)], .02, "Canvas", 6, .6); p.lathe((x * W, y * W, .13), [(.05, 0), (.05, .1), (.02, .14)], "OldBrass", 8)
        p.tube([(-W, W, 1.0), (W, W, 1.0)], .025, "OldBrass", 7); [p.tube([(q * W, -W, 1.0), (q * W, W, 1.0)], .025, "OldBrass", 7) for q in (-1, 1)]
        for i in range(9): x = -.95 + .24 * i; z = 3.0 + r.uniform(-.3, 1.0); y = W + .55 + r.uniform(-.06, .06); p.tube([(x, y, z - .05), (x, y, T)], .013, "Canvas", 5, .5); bag(p, V((x, y, z)), 1.25, r)
        p.beam((-1.5, W + .55, T - .1), (1.5, W + .55, T - .1), .14, "Planks", .2); p.beam((-1.5, -W, T - .1), (1.5, -W, T - .1), .14, "Planks", .2); p.beam((-1.5, W, T - .1), (1.5, W, T - .1), .14, "Planks", .2)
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
