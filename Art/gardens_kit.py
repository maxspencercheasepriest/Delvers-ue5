"""The pieces the Gardens are made of: a great glasshouse on a terrace, a park with a pond, and what grows there now. kit.py adds them to its own; gardens.py lays them out.
The ground, the glasshouse, the boiler room and the cave share one origin: where the passage from the railway comes out, at the park's level. X runs along the line and Y away from it.
Everything else stands with its front at -Y and its floor at z = 0."""
import math
from math import sin, cos, pi

UP = 1.2                                        # the terrace is this much higher than the park
EDGE = 46.                                      # and begins here
STEPS = [(-5., 5.), (-33., -30.), (30., 33.)]   # the flights up to it: x from and to
MID, HALF, WING, SPAN = 61., 10., 27., 7.       # the glasshouse: its middle line, half its square centre, how far the wings go, and half how wide they are
GALLERY = 5.2                                   # the iron walk round the centre, above the glasshouse floor
DOWN = UP - 3.7                                 # the floor of the boiler room under the left wing
HOLE, AREA = (-24.6, -23.0, 56.2, 62.6), (-19.2, -17.2, 70.8, 77.4)    # its stair up into the glasshouse, and the one out to the yard behind: x0, x1, y0, y1
ROOM = (-25., -12., 56., 70.6)
POND = (0., 26., 6.4)
BEDS = [(q * (13.4 + 4.9 * i), y) for q in (-1, 1) for i in range(3) for y in (MID - 3.9, MID + 3.9) if not (q < 0 and i == 2 and y < MID)]


def add(k):
    V, piece = k.V, k.piece; N = k.mathutils.noise.noise; wall, flat, window, roof, steps, stack = (k.built[n] for n in ("wall", "flat", "window", "roof", "steps", "stack"))

    # ---------------------------------------------------------------- the glasshouse
    def pane(p, q, gone=.3, bars=True):
        """One cell of the glazing, with its bars. Some of the glass has gone."""
        r = p.rnd
        if bars: p.beam(q[0], q[1], .045, "Iron", bev=.004, shade=.8); p.beam(q[1], q[2], .045, "Iron", bev=.004, shade=.8); m, n = (V(q[0]) + V(q[1])) / 2, (V(q[2]) + V(q[3])) / 2; p.beam(m, n, .025, "Iron", bev=.002, shade=.8) if (m - n).length > .2 else None
        if r.random() > gone: p.face(q, "Pane", r.uniform(.5, .85), both=True)
    arc = lambda half, up, rise, n: [(half, .9), (half, up)] + [(half * cos(pi / 2 * i / n), up + rise * sin(pi / 2 * i / n)) for i in range(1, n + 1)]     # half as wide as it is there, and how high
    @piece
    def Ga_House(p):
        """The great glasshouse: a square centre under a dome of glass 17 m high, and a wing on each side."""
        r = p.rnd; z = UP; prof = arc(SPAN, 3.2, 5.2, 6)
        for q in (-1, 1):  # the wings
            xs = [q * (HALF - 1.2 + (WING - HALF + 1.2) * i / 9) for i in range(10)]
            for s in (-1, 1):
                for (a, h), (b, g) in zip(prof, prof[1:]):
                    for x0, x1 in zip(xs, xs[1:]):
                        if abs(x0) < HALF - .1 and g < 6: continue
                        pane(p, [(x0, MID + s * a, z + h), (x1, MID + s * a, z + h), (x1, MID + s * b, z + g), (x0, MID + s * b, z + g)])
                for x in xs[1::2]: [p.beam((x, MID + s * a, z + h), (x, MID + s * b, z + g), .11, "Iron", .16, bev=.01) for (a, h), (b, g) in zip([(SPAN, 0)] + prof[1:], prof[1:])]
                p.box((q * (HALF + WING) / 2, MID + s * SPAN, z + .45), (WING - HALF, .36, .9), "Brick", bev=.01, shade=.8); p.box((q * (HALF + WING) / 2, MID + s * SPAN, z + .92), (WING - HALF, .46, .08), "Stone", bev=.02)
            p.beam((xs[0], MID, z + 8.4), (xs[-1], MID, z + 8.4), .18, "Iron", .3)
            high = lambda y: 3.2 + 5.2 * max(0, 1 - ((y - MID) / SPAN) ** 2) ** .5; e = q * WING; ys = [MID - SPAN, MID - 4.6, MID - 2.8, MID - 1., MID + 1., MID + 2.8, MID + 4.6, MID + SPAN]
            for a, b in zip(ys, ys[1:]):  # the end of the wing, with a door in it
                door = abs((a + b) / 2 - MID) < .1; lo = 2.7 if door else .9
                if not door: p.box((e, (a + b) / 2, z + .45), (.36, b - a, .9), "Brick", bev=.01, shade=.8); pane(p, [(e, a, z + lo), (e, b, z + lo), (e, b, z + 2.7), (e, a, z + 2.7)])
                pane(p, [(e, a, z + 2.7), (e, b, z + 2.7), (e, b, z + high(b)), (e, a, z + high(a))])
            [p.box((e, MID + s * 1.06, z + 1.4), (.14, .14, 2.8), "Iron", bev=.01) for s in (-1, 1)]; p.box((e, MID, z + 2.76), (.14, 2.2, .14), "Iron", bev=.01)
        # the centre: every side curves in to a lantern at the top
        prof = arc(HALF, 6., 8., 7); prof = [(max(a, 2.4), h) for a, h in prof]; n = 10
        for s in range(4):
            c, d = (1, 0, -1, 0)[s], (0, 1, 0, -1)[s]; at = lambda u, a, h: V((c * a - d * u * a, MID + d * a + c * u * a, z + h))
            way = s in (0, 2); front = s == 3
            for (a, h), (b, g) in zip(prof, prof[1:]):
                cuts = [(.9, 3.4), (3.4, 6.)] if h == .9 else [(h, g)]
                for lo, hi in cuts:
                    for i in range(n):
                        u, v = -1 + 2 * i / n, -1 + 2 * (i + 1) / n
                        if h == .9 and (way and 2 <= i <= 7 or front and i in (4, 5) and lo < 1): continue
                        pane(p, [at(u, a, lo), at(v, a, lo), at(v, b, hi), at(u, b, hi)], .3 if h < 10 else .6)
            for i in range(0, n + 1, 2):
                u = -1 + 2 * i / n
                for (a, h), (b, g) in zip([(HALF, 0)] + prof[1:], prof[1:]):
                    if h == 0 and (way and 2 < i < 8): continue
                    if h == 0 and front and 3 < i < 7: continue
                    p.beam(at(u, a, h), at(u, b, g), .15, "Iron", .2, bev=.01)
            for i in range(n):
                if way and 2 <= i <= 7 or front and i in (4, 5): continue
                u = -1 + 2 * (i + .5) / n; o = at(u, HALF, .45); p.box(o, (.4, 2., .9) if c else (2., .4, .9), "Brick", bev=.01, shade=.8); p.box(at(u, HALF, .92), (.5, 2., .08) if c else (2., .5, .08), "Stone", bev=.02)
            p.beam(at(-1, HALF, 6), at(1, HALF, 6), .22, "Iron", .3)
            for i in range(4): u, v = -1 + i / 2, -1 + (i + 1) / 2; pane(p, [at(u, 2.4, 14), at(v, 2.4, 14), at(v, 2.4, 16), at(u, 2.4, 16)], .5); pane(p, [at(u, 2.4, 16), at(v, 2.4, 16), at(v * .2, .5, 17.4), at(u * .2, .5, 17.4)], .6)
            if front: [p.box((x, MID - HALF, z + 1.75), (.2, .3, 3.5), "Iron", bev=.02) for x in (-2, 2)]; p.box((0, MID - HALF, z + 3.5), (4.3, .3, .24), "Iron", bev=.02); [p.lathe((x, MID - HALF - .5, z), [(.3, 0), (.3, .25), (.2, .35), (.18, 3.2), (.3, 3.5)], "Stone", 16) for x in (-2.7, 2.7)]; p.box((0, MID - HALF - .45, z + 3.68), (6.4, 1.1, .3), "Stone", bev=.04); k.turned(p, lambda: k.board(p, 4.6, (("THE WINTER GARDEN", .3),), "Slate"), 0, (0, MID - HALF - 1.0, z + 4.15))
        # floors, beds and the iron walk
        flat(p, -WING, WING, MID - SPAN, MID + SPAN, z + .04, "TileFloor", .8, holes=[HOLE, (-HALF, HALF, 0, 99)]); flat(p, -HALF, HALF, MID - HALF, MID + HALF, z + .04, "TileFloor", .8)
        for x, y in BEDS: bed(p, x, y, 3.8, 3.2, z)
        m = 18; ring = [(cos(2 * pi * i / m), sin(2 * pi * i / m)) for i in range(m)]
        for (a, b), (c, d) in zip(ring, ring[1:] + ring[:1]): p.beam((a * 3.4, MID + b * 3.4, z + .32), (c * 3.4, MID + d * 3.4, z + .32), .3, "Stone", .64, bev=.02, shade=.8); p.face([(0, MID, z + .62), (a * 3.4, MID + b * 3.4, z + .5), (c * 3.4, MID + d * 3.4, z + .5)], "Earth", .6, out=(0, MID, -9), both=False)
        g, o, w = z + GALLERY, HALF - .5, HALF - 2.; top = 1.6
        for x0, x1, y0, y1 in ((-o, o, -o, -w), (-o, -w, -w, o), (w, o, -w, o), (top, w, w, o)): p.box(((x0 + x1) / 2, MID + (y0 + y1) / 2, g - .04), (x1 - x0, y1 - y0, .08), "Plate", bev=.004, shade=.7); [p.beam((x, MID + y0, g - .16), (x, MID + y1, g - .16), .08, "Iron", .16) for x in (x0 + .1, x1 - .1)]
        def rail(a, b):
            a, b = V(a), V(b); m = max(1, round((b - a).length / 1.3)); [p.beam(a.lerp(b, i / m), a.lerp(b, i / m) + V((0, 0, 1.0)), .04, "Iron") for i in range(m + 1)]; [p.beam(a + V((0, 0, h)), b + V((0, 0, h)), .045, "Iron") for h in (.5, 1.0)]
        for a, b in (((-w, -w), (w, -w)), ((-w, -w), (-w, o)), ((w, -w), (w, w)), ((w, w), (top, w)), ((-w, o), (-o, o))): rail((a[0], MID + a[1], g), (b[0], MID + b[1], g))
        n = 29; run = 8.6
        for i in range(n): p.box((top - run + run * (i + .5) / n, MID + (w + o) / 2, z + GALLERY * (i + 1) / n - .03), (run / n + .05, o - w - .1, .05), "Plate", bev=.004, shade=.7)
        for y in (w + .03, o - .03): p.beam((top - run, MID + y, z + .02), (top, MID + y, g - .06), .06, "Iron", .22)
        rail((top - run + .2, MID + w, z + .12), (top, MID + w, g))
    def bed(p, x, y, a, b, z):
        for q in (-1, 1): p.box((x + q * (a / 2 - .12), y, z + .28), (.24, b, .56), "Brick", bev=.015, shade=.7); p.box((x, y + q * (b / 2 - .12), z + .28), (a - .48, .24, .56), "Brick", bev=.015, shade=.7)
        flat(p, x - a / 2 + .2, x + a / 2 - .2, y - b / 2 + .2, y + b / 2 - .2, z + .48, "Earth", .6, step=1.)
    @piece
    def Ga_Boilers(p):
        """The boiler room under the left wing, that kept all this warm. One stair goes up into the glasshouse, another out to the yard."""
        x0, x1, y0, y1 = ROOM; B, C = DOWN, UP - .5; s, e = HOLE, AREA; brown = (("Brick", 99),)
        wall(p, "y", x0, y0, y1, B - .1, C, [], None, brown, .4, B, .6); wall(p, "y", x1, y0, y1, B - .1, C, [], brown, None, .4, B, .6); wall(p, "x", y0, x0, x1, B - .1, C, [], None, brown, .4, B, .6); wall(p, "x", y1, x0, x1, B - .1, C, [(e[0], e[1], B, B + 2.5)], brown, brown, .4, B, .6)
        flat(p, x0, x1, y0 - .2, y1 + .4, B, "Stone", .6); flat(p, x0, x1, y0, y1, C, "Brick", .45, False, [HOLE]); [p.box((x, (y0 + y1) / 2, C - .1), (.18, y1 - y0, .2), "Iron", bev=.006, shade=.7) for x in (-21.6, -18.4, -15.2)]
        for a, b, c, d in ((s[0], s[0], s[2], s[3]), (s[1], s[1], s[2], s[3]), (s[0], s[1], s[2], s[2]), (s[0], s[1], s[3], s[3])): f = [(a, c, C - .02), (b, d, C - .02), (b, d, UP + .04), (a, c, UP + .04)]; p.face(f, "Stone", .5, both=True)
        steps(p, s[0], s[1], s[3], s[2], B, UP + .04, "Planks"); steps(p, e[0], e[1], e[2], e[3], B, UP); [wall(p, "y", x, e[2], e[3], B - .4, UP + .02, [], *q, .12, B) for x, q in ((e[0] - .06, (None, brown)), (e[1] + .06, (brown, None)))]
        def rail(a, b, z): a, b = V((*a, z)), V((*b, z)); m = max(1, round((b - a).length / 1.4)); [p.beam(a.lerp(b, i / m), a.lerp(b, i / m) + V((0, 0, 1.)), .04, "Iron") for i in range(m + 1)]; [p.beam(a + V((0, 0, h)), b + V((0, 0, h)), .045, "Iron") for h in (.5, 1.)]
        g = .1; rail((s[1] + g, s[2]), (s[1] + g, s[3] + g), UP + .04); rail((s[0], s[3] + g), (s[1] + g, s[3] + g), UP + .04)
        [rail((x, e[2]), (x, e[3]), UP) for x in (e[0] - .16, e[1] + .16)]; rail((e[0] - .16, e[2] - .05), (e[1] + .16, e[2] - .05), UP)
        for x in (-20.4, -16.0):  # the two boilers, bricked in, one with its door hanging open
            p.box((x, 57.6, B + .7), (3.2, 2.8, 1.4), "Brick", bev=.02, shade=.6); p.tube([(x, 56.4, B + 1.6), (x, 59.2, B + 1.6)], 1.15, "Plate", 22, .6); p.tube([(x, 59.2, B + 1.6), (x, 59.3, B + 1.6)], [1.2, 1.1], "Iron", 22, .7); p.box((x, 59.05, B + .7), (.8, .12, .7), "Iron", bev=.02); p.box((x, 59.12, B + .7), (.6, .03, .5), "Lamp" if x < -18 else "Dark", shade=.5)
            p.lathe((x, 59.36, B + 2.1), [(.12, -.12), (.13, .12)], "OldBrass", 12); p.tube([(x, 57.4, B + 2.6), (x, 57.4, C)], .16, "Iron", 12)
        for i in range(4): y = 60.6 + i * .28; p.tube([(x0 + .3 if i % 2 else -21.4, y0 + .3, C - .35 - .1 * i), (x1 - .3, y0 + .3, C - .35 - .1 * i), (x1 - .3, y1 - .4, C - .35 - .1 * i)], .06, "Iron", 9, .8)
        r = p.rnd
        for _ in range(110): a, w = r.uniform(0, 2 * pi), r.uniform(.08, .3); d = 1.5 * r.random() ** .6; p.box((-13.8 + d * cos(a) * .8, 65.4 + d * sin(a) * 1.4, B + max(.05, .85 * (1 - d / 1.5)) * r.uniform(.6, 1)), (w, w, w * .8), "Iron", (r.uniform(0, 90), r.uniform(0, 90), 0), .02, shade=.18)
    # ---------------------------------------------------------------- the ground, the cave, the way in
    @piece
    def Ga_Ground(p):
        """The park, the pond's basin and the terrace."""
        [flat(p, *sorted((q * 1.3, q * 56)), -4.7, -.2, 0, "Earth", .55) for q in (-1, 1)]; x, y, R = POND; n = 32; sq = (x - 8, x + 8, y - 8, y + 8); flat(p, -56, 56, -.2, EDGE, 0, "Earth", .6, holes=[sq, (-2., 2., -9, 99), (-34, 34, 40.5, 44.0)]); flat(p, -2, 2, -.2, y - 8, 0, "Cobble", .8); flat(p, -2, 2, y + 8, EDGE, 0, "Cobble", .8); [flat(p, *sorted((q * 2, q * 34)), 40.5, 44.0, 0, "Cobble", .8) for q in (-1, 1)]
        def edge(t):  # out to the square round the pond
            c, s = cos(t), sin(t); m = 8 / max(abs(c), abs(s)); return x + c * m, y + s * m
        for i in range(n):
            a, b = 2 * pi * i / n + pi / 4, 2 * pi * (i + 1) / n + pi / 4; c = [(x + R * cos(t), y + R * sin(t)) for t in (a, b)]; e = [edge(t) for t in (a, b)]
            p.face([(*c[0], 0), (*e[0], 0), (*e[1], 0), (*c[1], 0)], "Cobble", .75, out=(*c[0], -9), both=False); i0 = [(x + (R - .4) * cos(t), y + (R - .4) * sin(t)) for t in (a, b)]
            p.beam((*[(u + v) / 2 for u, v in zip(c[0], i0[0])], .2), (*[(u + v) / 2 for u, v in zip(c[1], i0[1])], .2), .5, "Stone", .5, bev=.03, shade=.8); p.face([(*i0[0], .3), (*i0[1], .3), (*i0[1], -.5), (*i0[0], -.5)], "Stone", .4, both=True); p.face([(x, y, -.45), (*i0[0], -.45), (*i0[1], -.45)], "Stone", .3, out=(x, y, -9), both=False)
        h = [HOLE, AREA, (24., 29.2, 74.35, 76.65)]; flat(p, -56, 56, EDGE, 52, UP, "Cobble", .7); flat(p, -56, 56, 52, 98, UP, "Earth", .55, holes=h)
        cuts = sorted(STEPS); u = -56
        for a, b in cuts + [(56, 56)]:
            m = max(1, round((a - u) / 4))
            for i in range(m): c, d = u + (a - u) * i / m, u + (a - u) * (i + 1) / m; p.box(((c + d) / 2, EDGE - .1, UP / 2 - .1), (d - c, .4, UP + .2), "MossStone", bev=.004, shade=p.rnd.uniform(.6, .85)); p.box(((c + d) / 2, EDGE - .1, UP + .02), (d - c, .6, .12), "Stone", bev=.03, shade=.8)
            u = b
            if a < 56: steps(p, a, b, EDGE - 2.3, EDGE + .1, 0, UP); [p.box((t, EDGE - 1.2, .45), (.4, 2.6, 1.3), "Stone", bev=.03, shade=.75) for t in (a - .2, b + .2)]
    @piece
    def Ga_Way(p):
        """The passage from the railway: 5.6 m along +Y, 2.6 m wide, a brick arch that the roots have got into. Floor at z = 0, front at y = 0."""
        n = 10; w, s = 1.3, 1.7; line = [(-w, 0)] + [(-cos(pi * i / n) * w, s + sin(pi * i / n) * .95) for i in range(n + 1)] + [(w, 0)]
        for y0 in (0, 1.4, 2.8, 4.2):
            for a, b in zip(line, line[1:]): p.face([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y0 + 1.4, b[1]), (a[0], y0 + 1.4, a[1])], "Brick", .7)
        p.face([(-w, -.3, 0), (w, -.3, 0), (w, 5.9, 0), (-w, 5.9, 0)], "Cobble", .7, both=False)
        for a, b in ((-4.2, -w), (w, 4.2)): p.box(((a + b) / 2, 5.7, 2.4), (b - a, .4, 7), "MossStone", bev=.004, shade=.8)
        for a, b in zip(line[1:-1], line[2:-1]): p.box(((a[0] + b[0]) / 2, 5.7, (min(a[1], b[1]) + 5.9) / 2), (abs(b[0] - a[0]) + .002, .4, 5.9 - min(a[1], b[1])), "MossStone", bev=.001, shade=.8)
        for q in (-1, 1): p.box((q * 4.0, 2.425, 2.7), (.4, 6.35, 7.4), "MossStone", bev=.004, shade=.8)
        p.box((0, 2.425, 6.2), (8.4, 6.35, .4), "MossStone", bev=.01, shade=.6)
    @piece
    def Ga_Cave(p):
        """The living cave over the park. Same origin as the ground."""
        n, m, A, B, T = 140, 38, 55., 49., 44.; g = {}; O = 44.
        for j in range(m + 1):
            for i in range(n):
                a, h = 2 * pi * i / n, (j / m) * pi / 2; q = V((A * cos(a) * cos(h), B * sin(a) * cos(h), -1.5 + T * sin(h) ** .85)); f = k.cave_noise(*(q + V((30, 170, 0))), 26.); s = k.smooth01(1 - abs(N(V((q.x / 5 + 31, q.y / 5, q.z / 40 + 2)))) * 2.6) * (1 - k.smooth01((j / m - .9) / .1)); w = q * (1 - .10 * f - .035 * s); g[i, j] = (V((w.x, w.y + O, w.z)), .15 + .9 * f * (.35 + .65 * s))
        close = k.pierce(p, k.exits_kit.over("Ga_Cave"), 2.75, 8.)  # where the lift goes up
        for j in range(m):
            for i in range(n):
                q = [(i, j), ((i + 1) % n, j), ((i + 1) % n, j + 1), (i, j + 1)][:3 if j == m - 1 else 4]; c = sum((g[t][0] for t in q), V((0, 0, 0))) / len(q)
                if abs(c.x) < 2.7 and c.y < 6 and c.z < 5 or math.dist((c.x, c.y), (-51.8, 33.9)) < 2.1 and c.z < 2.9 or k.ways_kit.opened("Ga_Cave", c) or k.far_kit.opened("Ga_Cave", c): continue  # the way in from the railway, and the Cleft
                uv = [((i + a) / n * 36, (j + b) / m * 8) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))][:len(q)]; o = c + (c - V((0, O, 10))) * 2; p.face([g[t][0] for t in q], "CaveFlesh", [g[t][1] for t in q], True, uv, out=o)
        close()
    @piece
    def Fx_GardenHaze(p):
        """Smoke under the roof of the cave. Same origin as the ground."""
        [p._add([(-52, -2, z), (52, -2, z), (52, 90, z), (-52, 90, z)], "FxCeiling", 1, False, [(0, 0), (.5, 0), (.5, .5), (0, .5)]) for z in (26, 33)]

    # ---------------------------------------------------------------- what grows here now
    def growth(name, vox=.05, keep=.45):
        def wrap(fn): fn.__name__ = name; piece(fn); k.MELT[name] = (vox, keep); return fn
        return wrap
    def frond(p, at, a, long, up, w, r, leaves=9):
        """A frond: a rib that arches over, and tendrils in two rows along it."""
        c, s = cos(a), sin(a); q = [V((at[0] + c * long * t, at[1] + s * long * t, at[2] + up * sin(pi * min(1, t * 1.02) * .78) * (1.2 - .2 * t) - .25 * long * t ** 3)) for t in (i / 10 for i in range(11))]
        p.tube(q, [w * (1.05 - .85 * i / 10) for i in range(11)], "Growth", 7)
        for i in range(leaves):
            t = .22 + .76 * i / leaves; b = q[int(t * 10)].lerp(q[min(10, int(t * 10) + 1)], t * 10 % 1); L = long * .34 * sin(pi * (t * .8 + .15))
            for e in (-1, 1): d = V((c * .45 - e * s, s * .45 + e * c, -.35 + r.uniform(-.2, .1))); p.tube([b, b + d * L * .55 + V((0, 0, .05)), b + d * L + V((0, 0, -.22 * L))], [w * .5, w * .42, w * .12], "Growth", 5)
    @growth("Ga_Growth_Palm", .055, .5)
    def palm(p):
        """What has come up in the middle of the glasshouse, 14 m of it, and out through the lantern at the top. Origin at the foot."""
        r = p.rnd; lean = lambda z: V((.7 * sin(z * .22), .5 * sin(z * .3 + 1) - .4, z))
        for i in range(6): a = i * pi / 3; q = [lean(z) + V(((.55 - .025 * z) * cos(a + z * .35), (.55 - .025 * z) * sin(a + z * .35), 0)) for z in (0, 2, 4, 6, 8, 10, 12, 14)]; p.tube(k.curve(q, .5), .36, "Growth", 9)
        for i in range(9): a = 2 * pi * i / 9 + r.uniform(-.2, .2); k.strand(p, lean(1.2) + V((.4 * cos(a), .4 * sin(a), r.uniform(-.4, .8))), (3.0 * cos(a), 3.0 * sin(a), .0), .24, .07, .1, r, .5, .3, 2)
        for i in range(13): frond(p, lean(r.uniform(9.2, 11.5)), 2 * pi * i / 13 + r.uniform(-.15, .15), r.uniform(4.2, 6.2), r.uniform(1., 2.4), .13, r, 11)
        for i in range(6): a = r.uniform(0, 2 * pi); k.strand(p, lean(11 + r.uniform(0, 2)), (8.6 * cos(a), 8.6 * sin(a), r.uniform(5.5, 9.5)), .14, .05, .7, r, .4, .3, 2)
        for z in (2.2, 5.4, 8.1): k.blob(p, lean(z) + V((.4, -.3, 0)), .7)
        k.guts(p, (.3, -1.5, .12), .7, .08, 5, k.random.Random(3)); k.guts(p, lean(9.4), .9, .08, 5, k.random.Random(5), 1.6)
    @growth("Ga_Growth_Fern", .04, .5)
    def fern(p):
        r = p.rnd; [frond(p, (0, 0, .1), 2 * pi * i / 9 + r.uniform(-.2, .2), r.uniform(1.1, 1.7), r.uniform(.7, 1.3), .07, r, 7) for i in range(9)]; k.blob(p, (0, 0, .12), .45)
    @growth("Ga_Growth_Fern_B", .04, .5)
    def fern_b(p):
        r = p.rnd; [frond(p, (r.uniform(-.2, .2), 0, .1), 2 * pi * i / 6 + r.uniform(-.3, .3), r.uniform(.8, 1.3), r.uniform(1.3, 2.1), .075, r, 8) for i in range(6)]; k.guts(p, (.2, -.3, .05), .35, .05, 3, k.random.Random(8))
    @growth("Ga_Growth_Stalk", .045, .5)
    def stalk(p):
        """Three stalks as tall as two men, each with a swollen head that hangs."""
        r = p.rnd
        for i in range(3): a = 2.1 * i + .4; h = r.uniform(2.6, 3.9); c, s = cos(a), sin(a); q = [(.2 * c, .2 * s, 0), (.3 * c, .3 * s, h * .5), (.5 * c, .5 * s, h * .9), (1.0 * c, 1.0 * s, h), (1.25 * c, 1.25 * s, h - .45)]; p.tube(k.curve(q, .25), .09, "Growth", 8); k.blob(p, (1.27 * c, 1.27 * s, h - .75), .5); [k.strand(p, (.2 * c, .2 * s, .5), (1.1 * cos(a + e), 1.1 * sin(a + e), 0), .08, .03, .05, r, .4, .2, 1) for e in (-.6, .5)]
    @growth("Ga_Growth_Vine", .05, .5)
    def vine(p):
        """Climbs 7 m up something flat and spreads along it. Origin at the foot; it stands in front of -Y."""
        r = p.rnd
        for i in range(8): x = r.uniform(-1, 1); k.strand(p, (x, -.05, 0), (x + r.uniform(-2.2, 2.2), -.05, r.uniform(3, 7)), r.uniform(.07, .16), .03, .06, r, .6, .3, 4)
    def bloom(p, c, R, r, lean=0.):
        """A flower of meat, with the light in the middle of it."""
        c = V(c); n = 9
        for ring, (m, o, h) in enumerate(((n, 1., .55), (6, .66, 1.05))):
            for i in range(m):
                a = 2 * pi * (i + ring * .5) / m + r.uniform(-.12, .12); u = V((cos(a), sin(a), 0)); v = V((-sin(a), cos(a), 0)); L = R * o * r.uniform(.85, 1.15); g = [[c + V((lean * f * L, 0, 0)) + u * L * f + v * L * .36 * w * sin(pi * min(1, f * .86 + .12)) + V((0, 0, L * (h * 2 * f * (1 - .62 * f) + .12 * w * w + .05 * sin(f * 9 + i)))) for w in (-1, -.5, 0, .5, 1)] for f in (0, .2, .4, .6, .8, 1.)]
                [p.face([g[a_][b_], g[a_ + 1][b_], g[a_ + 1][b_ + 1], g[a_][b_ + 1]], "HeartFlesh", .55 + .5 * a_ / 5, True, both=True) for a_ in range(5) for b_ in range(4)]
        p.lathe(c + V((0, 0, .02)), [(R * .26, 0), (R * .38, R * .16), (R * .33, R * .42), (R * .14, R * .62), (0, R * .66)], "SacCore", 14, .9); [p.tube([c + V((.3 * R * cos(t), .3 * R * sin(t), R * .3)), c + V((.5 * R * cos(t), .5 * R * sin(t), R * .95))], [R * .02, R * .035], "BadVein", 6) for t in (2 * pi * i / 7 for i in range(7))]
    @piece
    def Ga_Bloom(p): bloom(p, (0, 0, .05), .75, p.rnd)
    @piece
    def Ga_Blooms(p):
        """A clump of them, all sizes."""
        r = p.rnd; [bloom(p, (x, y, z), R, r) for x, y, z, R in ((0, 0, .1, .62), (.95, .3, .04, .4), (-.7, .6, .05, .46), (.3, -.85, .03, .34), (-.75, -.55, .04, .26))]
    @piece
    def Ga_Lily(p):
        """A pad of skin on the pond, with a flower on it. Floats at z = 0."""
        n = 22; r = p.rnd; q = [V(((1 + .04 * sin(i * 3)) * cos(2 * pi * i / n), (1 + .04 * sin(i * 3)) * sin(2 * pi * i / n), .03)) for i in range(1, n)]; [p.face([(0, 0, .02), a, b], "HeartFlesh", .6, True, both=True) for a, b in zip(q, q[1:])]; [p.face([a, b, b * 1.05 + V((0, 0, .12)), a * 1.05 + V((0, 0, .12))], "HeartFlesh", .9, True, both=True) for a, b in zip(q, q[1:])]; bloom(p, (.1, 0, .05), .42, r)
    def twigs(p, box, n, L, mat="Planks"):
        r = p.rnd
        for _ in range(n): c = V([r.uniform(-a, a) for a in box[:2]] + [r.uniform(.05, box[2])]); d = V((r.gauss(0, .6), r.gauss(0, 1), r.gauss(.4, .6))).normalized() * r.uniform(.4, 1) * L; p.beam(c, c + d, r.uniform(.008, .022), mat, bev=.001, shade=r.uniform(.12, .4))
    @piece
    def Ga_Hedge(p):
        """4 m of hedge along X, long dead and never clipped. 2.3 m high, and too thick to see through."""
        r = p.rnd; g = {}
        for q in (-1, 1):
            for i in range(17):
                for j in range(9): x, z = -2 + i * .25, j * .28; g[i, j] = V((x, q * (.34 + .10 * N(V((x * 1.7, z * 1.7, q * 5))) - (.12 if j == 8 else 0)), z + (.07 * N(V((x * 3, q, 9))) if j == 8 else 0)))
            [p.face([g[i, j], g[i + 1, j], g[i + 1, j + 1], g[i, j + 1]], "Earth", r.uniform(.2, .45), out=(g[i, j].x, 0, g[i, j].z), both=False) for i in range(16) for j in range(8)]
        p.box((0, 0, 1.1), (3.96, .5, 2.2), "Earth", bev=.05, shade=.25); twigs(p, (2., .36, 2.25), 330, .34)
    @piece
    def Ga_Hedge_End(p): p.box((0, 0, 1.1), (.75, .75, 2.2), "Earth", bev=.15, shade=.25); twigs(p, (.4, .4, 2.35), 110, .34)
    def tree(p, fruit):
        r = p.rnd
        def limb(a, d, L, w, left):
            q = [a]; 
            for i in range(4): d = (d + V((r.gauss(0, .22), r.gauss(0, .22), r.gauss(.03, .12)))).normalized(); q.append(q[-1] + d * L / 4)
            p.tube(k.curve(q, .3), [w * (1 - .45 * i / (len(k.curve(q, .3)) - 1)) for i in range(len(k.curve(q, .3)))], "Planks", 9 if w > .1 else 5, .3)
            if left == 0: ends.append(q[-1]); return
            for _ in range(3 if left > 1 else 2): e = (d + V((r.gauss(0, .75), r.gauss(0, .75), r.gauss(.05, .3)))).normalized(); limb(q[-1], e, L * r.uniform(.6, .8), w * .52, left - 1)
        ends = []; limb(V((0, 0, -.1)), V((r.uniform(-.15, .15), 0, 1)), 2.6, .26, 3)
        for i in range(6): a = i * 1.05; p.tube([(.12 * cos(a), .12 * sin(a), .5), (.4 * cos(a), .4 * sin(a), .1), (.9 * cos(a), .9 * sin(a), -.05)], [.14, .11, .04], "Planks", 7, .3)
        for e in (r.sample(ends, min(fruit, len(ends)))): h = r.uniform(.15, .5); R = r.uniform(.07, .15); p.tube([e, e - V((0, 0, h))], .012, "BadVein", 5); p.lathe(e - V((0, 0, h + R * 2.4)), [(0, 0), (R * .7, R * .3), (R, R), (R * .6, R * 1.9), (R * .12, R * 2.5)], "SacCore", 11, .8)
    @piece
    def Ga_Tree(p):
        """A dead tree that has come into fruit."""
        tree(p, 9)
    @piece
    def Ga_Tree_B(p): tree(p, 5)

    # ---------------------------------------------------------------- what the gardeners left
    @piece
    def Ga_Bandstand(p):
        """Eight iron columns and a roof like a hat, on a platform a metre high, 7 m across. Two steps' worth of stair at the front."""
        n = 8; R = 3.5; at = lambda i, R, z: V((R * cos(2 * pi * (i + .5) / n), R * sin(2 * pi * (i + .5) / n), z)); r = p.rnd
        for i in range(n):
            a, b = at(i, R, 0), at(i + 1, R, 0); u = V((0, 0, .9)); p.face([a, b, b + u, a + u], "Brick", .7, out=(0, 0, .4), both=False); p.face([(0, 0, .9), a + u, b + u], "Planks", .7, out=(0, 0, -9), both=False); p.beam(a + u, b + u, .24, "Stone", .14, bev=.02); c = at(i, R - .25, .9); p.lathe(c, [(.12, 0), (.12, .15), (.06, .22), (.055, 2.7), (.13, 2.95)], "Iron", 12)
            p.beam(at(i, R - .25, 3.9), at(i + 1, R - .25, 3.9), .1, "Iron", .22)
            if i != 5: [p.beam(at(i, R - .25, z), at(i + 1, R - .25, z), .045, "Iron") for z in (1.4, 1.85)]; [p.beam(at(i, R - .25, 1.0).lerp(at(i + 1, R - .25, 1.0), t / 6), at(i, R - .25, 1.85).lerp(at(i + 1, R - .25, 1.85), t / 6), .02, "Iron") for t in range(1, 6)]
            prof = [(R + .5, 3.85), (R * .8, 4.35), (R * .45, 4.8), (R * .2, 5.6), (.02, 6.3)]
            for (x, z), (y, w) in zip(prof, prof[1:]):
                if (i, z) in ((2, 4.35), (3, 3.85)): continue
                f = [at(i, x, z), at(i + 1, x, z), at(i + 1, y, w), at(i, y, w)]; p.face(f, "Plate", r.uniform(.4, .7), both=True)
        steps(p, -1.1, 1.1, -R - 1.1, -R + .3, 0, .9)
    @piece
    def Ga_Fountain(p):
        """Three stone bowls, one above another, in the middle of the pond. It runs with something, still."""
        p.lathe((0, 0, -.5), [(1.0, 0), (1.0, .5), (.5, .7), (.35, 1.3), (.45, 1.5), (1.7, 1.9), (1.8, 2.05), (1.65, 2.05), (.3, 1.75), (.28, 2.6), (.36, 2.7), (1.05, 3.0), (1.1, 3.1), (.98, 3.1), (.2, 2.9), (.18, 3.6), (.5, 3.8), (.52, 3.88), (.4, 3.86), (0, 3.75)], "Stone", 26, .75)
        [p.lathe((0, 0, z), [(R, 0), (0, .01)], "IchorFluid", 24) for z, R in ((1.47, 1.55), (2.53, .92), (3.33, .42))]; r = p.rnd
        for z, R, low, n in ((1.5, 1.74, .02, 9), (2.56, 1.06, 1.5, 6), (3.36, .5, 2.56, 4)): [(lambda a, w: p.tube([(R * cos(a), R * sin(a), z), ((R + .10) * cos(a), (R + .10) * sin(a), z - .15), ((R + .12) * cos(a), (R + .12) * sin(a), low)], [w, w * .8, w * 1.3], "IchorFluid", 7))(r.uniform(0, 2 * pi), r.uniform(.02, .06)) for _ in range(n)]
    @piece
    def Ga_Pond(p):
        """What fills it. Lies at z = 0."""
        n = 40; R = POND[2] - .35; [p.face([(0, 0, 0), (R * cos(2 * pi * i / n), R * sin(2 * pi * i / n), 0), (R * cos(2 * pi * (i + 1) / n), R * sin(2 * pi * (i + 1) / n), 0)], "DeepWater", .9, out=(0, 0, -9), both=False) for i in range(n)]
    @piece
    def Ga_Balustrade(p):
        """4 m along X of stone balusters, a metre high."""
        p.box((0, 0, .08), (4, .4, .16), "Stone", bev=.02); p.box((0, 0, .95), (4, .42, .16), "Stone", bev=.03); p.box((-1.86, 0, .5), (.3, .36, .8), "Stone", bev=.02); [p.lathe((-1.45 + i * .3, 0, .16), [(.07, 0), (.05, .06), (.1, .25), (.05, .5), (.07, .71)], "Stone", 9, .85) for i in range(11) if p.rnd.random() > .08]
    @piece
    def Ga_Urn(p):
        """A stone urn, and what is in it."""
        p.box((0, 0, .3), (.6, .6, .6), "Stone", bev=.03); p.lathe((0, 0, .6), [(.22, 0), (.1, .12), (.12, .2), (.36, .5), (.44, .75), (.36, .74), (.0, .66)], "Stone", 18, .85); bloom(p, (0, 0, 1.26), .42, p.rnd)
    @piece
    def Ga_Shed(p):
        """The potting shed, 6 m by 4, lit through its roof."""
        r = p.rnd; W, D, H = 6., 4., 2.5; b = (("Brick", 99),); wall(p, "x", 0, -W / 2, W / 2, 0, H, [(-.7, .7, 0, 2.2), (1.3, 2.5, 1., 2.)], b, b, .24, 0); window(p, "x", 0, (1.3, 2.5, 1., 2.), "pane", .24, (3, 2)); wall(p, "x", D, -W / 2, W / 2, 0, H + 1.3, [], b, b, .24, 0)
        for x in (-W / 2, W / 2): wall(p, "y", x, 0, D, 0, H, [], b, b, .24, 0); p.face([(x, 0, H), (x, D, H), (x, D, H + 1.3)], "Brick", .7, both=True)
        flat(p, -W / 2, W / 2, 0, D, .03, "Stone", .6)
        for i in range(6): a, c = -W / 2 - .1 + i * 1.034, -W / 2 - .1 + (i + 1) * 1.034; pane(p, [(a, -.2, H + .0), (c, -.2, H + .0), (c, D + .1, H + 1.34), (a, D + .1, H + 1.34)], .35)
    @piece
    def Ga_Bench(p):
        """A potting bench with pots, twine and a trowel left in the soil. 2.4 m."""
        r = p.rnd; p.box((0, 0, .84), (2.4, .8, .07), "Planks", bev=.01, shade=.7); [p.box((x, y, .42), (.09, .09, .84), "Planks", bev=.008) for x in (-1.1, 1.1) for y in (-.32, .32)]; p.box((0, 0, .3), (2.2, .7, .05), "Planks", bev=.008, shade=.6); p.box((0, .38, 1.02), (2.4, .04, .3), "Planks", bev=.008)
        for i in range(9): x = -1.0 + i * .2; w = r.uniform(.05, .09); z = .875 if i % 3 else .325; p.lathe((x, r.uniform(-.1, .25), z), [(w * .7, 0), (w, w * 1.7), (w * 1.12, w * 1.7), (w * 1.12, w * 2.1), (w * .9, w * 2.1), (0, w * 1.6)], "Brick", 11, r.uniform(.8, 1.1))
        p.box((.6, -.2, .92), (.5, .3, .08), "Earth", (0, 0, 8), .03); p.beam((.5, -.2, 1.0), (.75, -.25, .98), .03, "Walnut")
    @piece
    def Ga_Case(p):
        """A glass case for carrying living things across the sea, with something still living in it."""
        p.box((0, 0, .18), (1.1, .6, .36), "Walnut", bev=.015); [p.box((x, y, .66), (.04, .04, .6), "Walnut", bev=.004) for x in (-.52, .52) for y in (-.27, .27)]; tip = .2
        for q in (-1, 1): p.face([(-.52, q * .27, .36), (.52, q * .27, .36), (.52, q * .27, .96), (-.52, q * .27, .96)], "Pane", .7, both=True); p.face([(-.54, q * .29, .96), (.54, q * .29, .96), (.54, 0, .96 + tip), (-.54, 0, .96 + tip)], "Pane", .7, both=True); p.beam((-.54, q * .29, .96), (.54, q * .29, .96), .04, "Walnut"); p.face([(q * .52, -.27, .36), (q * .52, .27, .36), (q * .52, .27, .96), (q * .52, 0, .96 + tip), (q * .52, -.27, .96)], "Pane", .7, both=True)
        p.beam((-.55, 0, .97 + tip), (.55, 0, .97 + tip), .05, "Walnut"); p.box((0, 0, .37), (1.0, .5, .05), "Earth", bev=.01); [bloom(p, (x, y, .4), R, p.rnd) for x, y, R in ((-.22, 0, .2), (.22, .05, .16))]
    @piece
    def Ga_Cupboard(p):
        """The gardeners' tool cupboard, with tools against it."""
        p.box((0, .3, 1.0), (1.3, .5, 2.0), "Planks", bev=.012, shade=.6); [p.box((x, .03, 1.02), (.6, .04, 1.8), "Planks", bev=.01, shade=.85) for x in (-.32, .32)]; p.lathe((.06, 0, 1.0), [(.03, -.03), (.03, .03)], "Iron", 8)
        for x, a, kind in ((.82, 5, 0), (.98, 8, 1), (-.86, -6, 1)): t = math.radians(a); d = V((sin(t), .12, cos(t))); b = V((x, .05, .02)); p.tube([b + d * .3, b + d * 1.5], .016, "Planks", 7); (p.box(b + d * .16, (.18, .03, .3), "Iron", (0, a, 0), .008) if kind else [p.beam(b + V((o, 0, 0)), b + d * .34 + V((o, 0, 0)), .014, "Iron") for o in (-.09, -.03, .03, .09)])
    @piece
    def Ga_Barrow(p):
        k.turned(p, lambda: p.tube([(0, .28 * cos(2 * pi * i / 16), .28 * sin(2 * pi * i / 16)) for i in range(17)], .025, "Iron", 7, cap=False), 0, (0, -.75, .28)); p.box((0, .1, .5), (.62, .95, .05), "Planks", bev=.01, shade=.7); [p.beam((q * .24, -.75, .28), (q * .33, 1.15, .62), .05, "Planks") for q in (-1, 1)]; [p.box((q * .33, .1, .66), (.04, .95, .3), "Planks", (0, q * 12, 0), .008, shade=.7) for q in (-1, 1)]; p.box((0, -.4, .66), (.66, .04, .3), "Planks", (14, 0, 0), .008); [p.beam((q * .27, .5, .5), (q * .27, .55, .0), .05, "Planks") for q in (-1, 1)]; p.box((0, .1, .62), (.55, .8, .2), "Earth", bev=.08, shade=.6)
    @piece
    def Ga_Frame(p):
        """A cold frame: 3 m of low brick box under glass, and what has pushed the glass up."""
        [p.box((x, 0, .25), (.16, 1.4, .5), "Brick", bev=.01, shade=.7) for x in (-1.42, 1.42)]; p.box((0, -.62, .2), (2.7, .16, .4), "Brick", bev=.01, shade=.7); p.box((0, .62, .32), (2.7, .16, .64), "Brick", bev=.01, shade=.7); p.box((0, 0, .1), (2.7, 1.1, .2), "Earth", bev=.02)
        for i in range(3): a = -1.45 + i * .97; up = .35 if i == 1 else 0; pane(p, [(a, -.75, .43 + up), (a + .94, -.75, .43 + up), (a + .94, .72, .67), (a, .72, .67)], .2)
        bloom(p, (0, -.2, .2), .5, p.rnd)
    @piece
    def Ga_Turnstile(p):
        """Admission one penny."""
        [p.box((x, 0, .55), (.3, .9, 1.1), "Iron", bev=.03) for x in (-.75, .75)]; p.lathe((-.35, 0, 0), [(.05, 0), (.05, 1.0), (.09, 1.05), (0, 1.1)], "Iron", 10); [p.beam((-.35, 0, .85), (-.35 + .5 * cos(a), .5 * sin(a), .85), .04, "Iron") for a in (.5, 2.6, 4.7)]; k.turned(p, lambda: k.board(p, .9, (("ONE PENNY", .13),), "Slate"), 0, (.75, -.48, 1.32))
    def litter(p, n, kinds):
        r = p.rnd
        for _ in range(n):
            x, y, a = r.gauss(0, .8), r.gauss(0, .8), r.uniform(0, 2 * pi); q = r.choice(kinds); c, s = cos(a), sin(a); w = r.uniform(.05, .11)
            if q == "leaf": p.face([(x - c * w, y - s * w, .008), (x + s * w * .45, y - c * w * .45, .02), (x + c * w, y + s * w, .012), (x - s * w * .45, y + c * w * .45, .024)], r.choice(("Earth", "Canvas", "HeartFlesh")), r.uniform(.3, .8), both=True)
            if q == "shard": p.box((x, y, .015), (w, w * .7, .012), "Brick", (r.uniform(-15, 15), r.uniform(-15, 15), a * 57), .002, shade=1.)
            if q == "glass": p.face([(x, y, .008), (x + c * w * 1.6, y + s * w * 1.6, .01), (x - s * w, y + c * w, .02)], "Pane", .8, both=True)
            if q == "twig": p.beam((x, y, .015), (x + c * w * 4, y + s * w * 4, .02), .014, "Planks", bev=.001, shade=.3)
    @piece
    def Ga_Litter_A(p): litter(p, 42, ("leaf", "leaf", "leaf", "twig"))
    @piece
    def Ga_Litter_B(p): litter(p, 34, ("glass", "glass", "shard", "leaf"))
    @piece
    def Ga_Sacs(p):
        """The brightest ichor in the city, under the dome. Same origin as the palm it hangs from."""
        r = p.rnd
        for c, n, s, q in (((.5, 0, 10.6), 9, 1.1, .42), ((-.5, .3, 7.6), 6, .7, .30), ((.6, -.5, 4.2), 4, .5, .22), ((0, 0, 12.6), 5, .9, .36)):
            for _ in range(n): k.sac(p, (c[0] + r.uniform(-s, s), c[1] + r.uniform(-s, s), c[2] + r.uniform(-s, s)), q * r.uniform(.45, 1.15))
    k.SACS += ("Ga_Sacs",)
