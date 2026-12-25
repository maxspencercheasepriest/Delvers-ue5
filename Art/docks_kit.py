"""The pieces the Docks are made of: a flooded basin under the city, a steamer that never sailed, a ship on the slip that was never finished, and the sheds round them.
The ground, the water, the steamer and the cave share one origin: where the passage from the railway comes out, at the level of the quay. X runs along the line and Y away from it.
Everything else stands with its front at -Y and its floor at z = 0. kit.py adds them to its own; docks.py lays them out."""
import math
from math import sin, cos, pi

BASIN = (-32., 32., 20., 56.)                   # x0, x1, y0, y1
WATER, BED = -1.15, -4.3                        # how high the water stands, and the bottom
SHIP = (0., 26.2)                               # the middle of the steamer
LONG, BEAM = 23., 4.3                           # half as long as she is, and half as wide
DECK, HOLD, BRIDGE = 2.2, -1.0, 4.9             # her deck, the floor of her hold, and the deck she is steered from
ROOM = (-15., -4., 3.05)                        # the hold: from, to, and half its width
HATCH, DOWN = (-14.2, -10.6, -2.0, 2.0), (-8.6, -4.6, 1.75, 2.95)      # the hole the cargo went through, and the one with the stair
HOUSE = (-1., 7., 2.7)                          # the deckhouse: from, to, and half its width
GANG = (-2.6, 9.0)                              # where you come aboard from the quay, and where you go down on the other side
SLIP = (-42., 28., 54.)                         # the unfinished ship: her middle line, and from and to
TALL = 9.                                       # how high the lookout of the harbour light is


def half(x, grow=1.):
    """Half the steamer's width at her deck, x metres from her middle (the bow is at -X)."""
    t = max(0., -x - 10.) / 13. if x < 0 else max(0., x - 13.) / 10.
    return max(.06, BEAM * grow * (1 - t ** (2.2 if x < 0 else 3.4)))


def add(k):
    V, piece = k.V, k.piece; N = k.mathutils.noise.noise; wall, flat, window, roof, steps, stack = (k.built[n] for n in ("wall", "flat", "window", "roof", "steps", "stack"))
    B = (("Brick", 99),); W = (("Panel", 1.1), ("Brick", 99)); D = (("Planks", 99),)

    # ---------------------------------------------------------------- the ground, the water and the cave
    @piece
    def Do_Ground(p):
        """The quays and the floor of the basin."""
        x0, x1, y0, y1 = BASIN; o = .5; hole = (x0 - o, x1 + o, y0 - o, y1 + o)
        [flat(p, *sorted((q * 1.3, q * 30)), -4.7, -.2, 0, "Cobble", .55) for q in (-1, 1)]; flat(p, -30, 30, -.2, 3, 0, "Cobble", .7); flat(p, -46, 46, 3, 14, 0, "Cobble", .7); flat(p, -56, 56, 14, 62, 0, "Cobble", .7, holes=[hole, (-49.2, -43.7, 59.7, 61.9)]); flat(p, -56, 56, 62, 98, 0, "Earth", .55, holes=[(26.2, 31.8, 75.4, 77.6)])  # (where the Dead Road comes up, and the last hole before it is the Scenery Canal's: ways_kit.py)
        flat(p, x0 - .6, x1 + .6, y0 - .6, y1 + .6, BED, "Earth", .4)
        r = p.rnd
        for _ in range(60): p.box((r.uniform(x0 + 1, x1 - 1), r.uniform(y0 + 1, y1 - 1), BED + .05), [r.uniform(.2, .7) for _ in range(3)], "Stone", [r.uniform(0, 90) for _ in range(3)], .03, shade=.5)
    @piece
    def Do_Water(p):
        """The basin's water. Nothing to bump into. She floats in it, so it stops at her side."""
        x0, x1, y0, y1 = BASIN; sx, sy = SHIP; xs = [x0] + [sx - LONG + 2 * LONG * i / 24 for i in range(25)] + [x1]
        for a, b in zip(xs, xs[1:]):
            if a < sx - LONG - .01 or b > sx + LONG + .01: p.face([(a, y0, WATER), (b, y0, WATER), (b, y1, WATER), (a, y1, WATER)], "DeepWater", 1, both=False); continue
            u, v = half(a - sx, .9), half(b - sx, .9)
            p.face([(a, y0, WATER), (b, y0, WATER), (b, sy - v, WATER), (a, sy - u, WATER)], "DeepWater", 1, both=False); p.face([(a, sy + u, WATER), (b, sy + v, WATER), (b, y1, WATER), (a, y1, WATER)], "DeepWater", 1, both=False)
    @piece
    def Do_Way(p):
        """The passage from the railway: 5.6 m along +Y, 2.6 m wide, a brick arch with the damp in it. Floor at z = 0, front at y = 0."""
        n = 10; w, s = 1.3, 1.7; line = [(-w, 0)] + [(-cos(pi * i / n) * w, s + sin(pi * i / n) * .95) for i in range(n + 1)] + [(w, 0)]
        for y0 in (0, 1.4, 2.8, 4.2):
            for a, b in zip(line, line[1:]): p.face([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y0 + 1.4, b[1]), (a[0], y0 + 1.4, a[1])], "Brick", .6)
        p.face([(-w, -.3, 0), (w, -.3, 0), (w, 5.9, 0), (-w, 5.9, 0)], "Cobble", .7, both=False)
        for a, b in ((-4.2, -w), (w, 4.2)): p.box(((a + b) / 2, 5.7, 2.4), (b - a, .4, 7), "MossStone", bev=.004, shade=.8)
        for a, b in zip(line[1:-1], line[2:-1]): p.box(((a[0] + b[0]) / 2, 5.7, (min(a[1], b[1]) + 5.9) / 2), (abs(b[0] - a[0]) + .002, .4, 5.9 - min(a[1], b[1])), "MossStone", bev=.001, shade=.8)
        for q in (-1, 1): p.box((q * 4.0, 2.425, 2.7), (.4, 6.35, 7.4), "MossStone", bev=.004, shade=.8)
        p.box((0, 2.425, 6.2), (8.4, 6.35, .4), "MossStone", bev=.01, shade=.6)
    @piece
    def Do_Cave(p):
        """The living cave over the basin. Same origin as the ground."""
        n, m, A, C, T = 140, 38, 57., 50., 42.; g = {}; O = 45.
        for j in range(m + 1):
            for i in range(n):
                a, h = 2 * pi * i / n, (j / m) * pi / 2; q = V((A * cos(a) * cos(h), C * sin(a) * cos(h), -1.5 + T * sin(h) ** .85)); f = k.cave_noise(*(q + V((210, 90, 0))), 26.); s = k.smooth01(1 - abs(N(V((q.x / 5 + 53, q.y / 5, q.z / 40 + 5)))) * 2.6) * (1 - k.smooth01((j / m - .9) / .1)); w = q * (1 - .10 * f - .035 * s); g[i, j] = (V((w.x, w.y + O, w.z)), .15 + .9 * f * (.35 + .65 * s))
        for j in range(m):
            for i in range(n):
                q = [(i, j), ((i + 1) % n, j), ((i + 1) % n, j + 1), (i, j + 1)][:3 if j == m - 1 else 4]; c = sum((g[t][0] for t in q), V((0, 0, 0))) / len(q)
                if abs(c.x) < 2.7 and c.y < 6 and c.z < 5 or k.ways_kit.opened("Do_Cave", c): continue  # the way in from the railway
                uv = [((i + a) / n * 36, (j + b) / m * 8) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))][:len(q)]; o = c + (c - V((0, O, 10))) * 2; p.face([g[t][0] for t in q], "CaveFlesh", [g[t][1] for t in q], True, uv, out=o)
    @piece
    def Fx_DocksHaze(p):
        """Smoke under the roof of the cave, and fog lying on the water. Same origin as the ground."""
        [p._add([(-52, -2, z), (52, -2, z), (52, 92, z), (-52, 92, z)], "FxCeiling", 1, False, [(0, 0), (.5, 0), (.5, .5), (0, .5)]) for z in (21, 29)]

    # ---------------------------------------------------------------- the steamer
    LEVELS = [(DECK + 1.05, 1.03), (DECK, 1.), (.4, .96), (WATER, .9), (-2.6, .78), (-3.7, .42), (-4.1, .04)]
    def rail(p, pts, h=1.0):
        for a, b in zip(pts, pts[1:]):
            a, b = V(a), V(b); n = max(1, round((b - a).length / 1.6)); [p.tube([a.lerp(b, i / n), a.lerp(b, i / n) + V((0, 0, h))], .022, "Iron", 6) for i in range(n + 1)]; [p.tube([a + V((0, 0, z)), b + V((0, 0, z))], .018, "Iron", 6) for z in (h * .5, h)]
    def tread(p, x0, x1, y0, y1, z0, z1, mat="Planks", side=True):
        """An open ship's stair along X, from z0 at x0 to z1 at x1."""
        n = max(1, round(abs(z1 - z0) / .2))
        for i in range(n): a = x0 + (x1 - x0) * (i + .5) / n; p.box((a, (y0 + y1) / 2, z0 + (z1 - z0) * (i + 1) / n - .03), (abs(x1 - x0) / n + .05, y1 - y0, .06), mat, bev=.006, shade=.75)
        for y in (y0 + .03, y1 - .03) if side else (): p.beam((x0, y, z0 - .05), (x1, y, z1 - .12), .06, "Iron", .2, bev=.004)
    @piece
    def Do_Ship(p):
        """The Perseverance, 46 m: her hull and deck, the hold forward, and the gaps in her side where the gangways come. Same origin as the ground."""
        r = p.rnd; sx, sy = SHIP; n = 40; X = [-LONG + 2 * LONG * i / n for i in range(n + 1)]
        def at(i, q, j): z, w = LEVELS[j]; rake = 1.0 * (z - WATER) / 4 * (-1 if X[i] < 0 else .5) * max(0, abs(X[i]) / LONG - .8) * 5; return V((sx + X[i] + rake, sy + q * half(X[i], w), z))
        for i in range(n):
            m = (X[i] + X[i + 1]) / 2
            for q in (-1, 1):
                for j in range(len(LEVELS) - 1):
                    if j == 0 and abs(m - (GANG[0] if q < 0 else GANG[1])) < 1.2: continue
                    f = [at(i, q, j), at(i + 1, q, j), at(i + 1, q, j + 1), at(i, q, j + 1)]; c = sum(f, V((0, 0, 0))) / 4
                    p.face(f, "Plate" if j < 3 else "Iron", r.uniform(.45, .7) * (.8 if j > 1 else 1), out=(c.x, sy, c.z) if j else None, both=j == 0)
                if not abs(m - (GANG[0] if q < 0 else GANG[1])) < 1.2: p.beam(at(i, q, 0), at(i + 1, q, 0), .14, "Planks", .07, bev=.01, shade=.7)
                p.beam(at(i, q, 1) + V((0, q * .03, -.1)), at(i + 1, q, 1) + V((0, q * .03, -.1)), .08, "Iron", .16, bev=.004)
        for i in (0, n): p.face([at(i, -1, 0), at(i, 1, 0), at(i, 1, 1), at(i, -1, 1)], "Plate", .5, both=True)
        holes = [HATCH, DOWN]; cuts = sorted({*X, *(c for h in holes for c in h[:2])})
        for a, b in zip(cuts, cuts[1:]):  # the deck
            m = (a + b) / 2; mine = sorted((h[2:] for h in holes if h[0] < m < h[1])); u, v = half(a), half(b); lo = [(-u, -v)]; spans = []
            for c, d in mine: spans.append((lo[0], (c, c))); lo = [(d, d)]
            spans.append((lo[0], (u, v)))
            for (c0, c1), (d0, d1) in spans:
                s = r.uniform(.5, .72); p.face([(sx + a, sy + c0, DECK), (sx + b, sy + c1, DECK), (sx + b, sy + d1, DECK), (sx + a, sy + d0, DECK)], "Planks", s, out=(sx + m, sy, 0), both=False); p.face([(sx + a, sy + c0, DECK - .12), (sx + b, sy + c1, DECK - .12), (sx + b, sy + d1, DECK - .12), (sx + a, sy + d0, DECK - .12)], "Planks", .35, out=(sx + m, sy, 9), both=False)
        for (a, b, c, d), h in zip(holes, (.75, .12)):  # coamings
            [p.box((sx + (a + b) / 2, sy + y, DECK + h / 2 - .08), (b - a + .1, .08, h + .16), "Iron", bev=.01) for y in (c, d)]; [p.box((sx + x, sy + (c + d) / 2, DECK + h / 2 - .08), (.08, d - c, h + .16), "Iron", bev=.01) for x in ((a, b) if h > .5 else (a,))]
        a, b, w = ROOM; flat(p, sx + a, sx + b, sy - w, sy + w, HOLD, "Planks", .5)
        for q in (-1, 1): p.face([(sx + a, sy + q * w, HOLD), (sx + b, sy + q * w, HOLD), (sx + b, sy + q * w, DECK - .1), (sx + a, sy + q * w, DECK - .1)], "Plate", .4, out=(sx, sy + q * 9, 0), both=False); [p.beam((sx + a + i * 1.1, sy + q * (w - .06), HOLD), (sx + a + i * 1.1, sy + q * (w - .06), DECK - .1), .08, "Iron", .12, bev=.004) for i in range(11)]
        for x in (a, b): p.face([(sx + x, sy - w, HOLD), (sx + x, sy + w, HOLD), (sx + x, sy + w, DECK - .1), (sx + x, sy - w, DECK - .1)], "Plate", .4, out=(sx + x * 3, sy, 0), both=False)
        tread(p, sx + DOWN[0], sx + DOWN[1] + 0, sy + DOWN[2] + .1, sy + DOWN[3] - .1, HOLD, DECK)
        x0, x1, y0, y1 = (*(sx + c for c in DOWN[:2]), *(sy + c for c in DOWN[2:])); rail(p, [(x1, y0, DECK), (x0, y0, DECK), (x0, y1, DECK), (x1, y1, DECK)])
        # forward: the mast, the windlass and her anchor
        z = DECK; p.tube([(sx - 16.6, sy, z), (sx - 16.6, sy, z + 13)], [.2, .1], "Planks", 12, .7); p.beam((sx - 16.4, sy, z + 1.6), (sx - 9.6, sy - .6, z + 6.6), .16, "Planks", bev=.03); p.tube([(sx - 9.6, sy - .6, z + 6.6), (sx - 16.6, sy, z + 11.6)], .015, "Iron", 5); p.tube([(sx - 9.7, sy - .6, z + 6.5), (sx - 9.7, sy - .6, z + 2.9)], .02, "Iron", 5)
        for q in (-1, 1): p.tube([(sx - 16.6, sy, z + 12), (sx - 14.4, sy + q * 3.6, z + 1)], .015, "Iron", 5); p.tube([(sx - 16.6, sy, z + 12), (sx - 12.6, sy + q * 3.9, z + 1)], .015, "Iron", 5); p.tube([(sx - 19.4, sy + q * .9, z + .5), (sx - 19.4, sy + q * .2, z + .5)], [.34, .26], "Iron", 14)
        p.tube([(sx - 16.6, sy, z + 12.6), (sx - 22.6, sy, z + 1.1)], .015, "Iron", 5); p.box((sx - 19.4, sy, z + .3), (.6, .5, .6), "Iron", bev=.04); p.tube([(sx + 16.4, sy, z), (sx + 16.4, sy, z + 10)], [.16, .08], "Planks", 12, .7); p.tube([(sx + 16.4, sy, z + 9.4), (sx + 6.6, sy, z + 6.4)], .015, "Iron", 5)
        for i in range(24): a = z + .3 - i * .22; p.tube([(sx - 21.7 - .02 * i, sy - 1.0, a), (sx - 21.7 - .02 * i, sy - 1.0, a - .15)], .045 if i % 2 else .07, "Iron", 6)
        for q in (-1, 1): k.turned(p, lambda: p.text("PERSEVERANCE", (0, 0, 0), .42, "Paper"), 180 if q > 0 else 0, (sx - 14.0, sy + q * (half(-14) + .08), DECK - .75))
        for x in (-21, -7, 12.4, 20): [p.box((sx + x, sy + q * (half(x) - .45), z + .14), (.7, .24, .28), "Iron", bev=.04) for q in (-1, 1)]
    @piece
    def Do_House(p):
        """The steamer's deckhouse: the saloon, the stair up behind it, and the wheelhouse on top. Same origin as the ground."""
        r = p.rnd; sx, sy = SHIP; a, b, w = HOUSE; z = DECK; H = BRIDGE - DECK; X = lambda x: sx + x; ports = [(X(x) - .3, X(x) + .3, z + 1.1, z + 1.8) for x in (.4, 4.6, 6.0)]
        for q in (-1, 1):
            h = [(X(1.7), X(2.7), z, z + 2.1)] + ports; wall(p, "x", sy + q * w, X(a), X(b), z, z + H, h, D, D, .14, z); [window(p, "x", sy + q * w, g, "pane", .14, (1, 2)) for g in ports]
        for x in (a, b): wall(p, "y", X(x), sy - w, sy + w, z, z + H, [], D, D, .14, z)
        flat(p, X(a) - .5, X(b) + .1, sy - w - .8, sy + w + .8, BRIDGE, "Planks", .62); flat(p, X(a) - .5, X(b) + .1, sy - w - .8, sy + w + .8, BRIDGE - .12, "Planks", .4, False)
        # the saloon, still laid for dinner
        p.box((X(5.2), sy, z + .74), (2.6, 1.0, .06), "Panel", bev=.01); [p.box((X(5.2) + i, sy, z + .36), (.12, .5, .72), "Panel", bev=.01) for i in (-.9, .9)]; [p.lathe((X(4.3 + i * .6), sy + q * .3, z + .775), [(.11, 0), (.13, .02), (0, .01)], "Paper", 12) for i in range(4) for q in (-1, 1)]; [p.box((X(5.0), sy + q * 2.3, z + .24), (3.4, .55, .48), "Cloth", bev=.05) for q in (-1, 1)]
        # the stair to the bridge deck, up her port side abaft the house
        tread(p, X(b) + 3.6, X(b) + .1, sy - 1.9, sy - .8, z, BRIDGE); rail(p, [(X(b), sy - .8, BRIDGE), (X(b), sy + w + .7, BRIDGE), (X(a) - .45, sy + w + .7, BRIDGE), (X(a) - .45, sy - w - .7, BRIDGE), (X(b), sy - w - .7, BRIDGE), (X(b), sy - 1.95, BRIDGE)])
        # the wheelhouse
        c, d, e, h = X(.2), X(3.4), 1.6, 2.3; f = [(sy - 1.4, sy - .1, BRIDGE + 1., BRIDGE + 1.9), (sy + .1, sy + 1.4, BRIDGE + 1., BRIDGE + 1.9)]; wall(p, "y", c, sy - e, sy + e, BRIDGE, BRIDGE + h, f, D, D, .1, BRIDGE); [window(p, "y", c, g, "pane", .1, (2, 1)) for g in f]
        for q in (-1, 1): g = [(X(1.9), X(2.8), BRIDGE, BRIDGE + 2.05), (X(.5), X(1.5), BRIDGE + 1., BRIDGE + 1.9)]; wall(p, "x", sy + q * e, c, d, BRIDGE, BRIDGE + h, g, D, D, .1, BRIDGE); window(p, "x", sy + q * e, g[1], "pane", .1, (2, 1))
        wall(p, "y", d, sy - e, sy + e, BRIDGE, BRIDGE + h, [], D, D, .1, BRIDGE); p.box(((c + d) / 2, sy, BRIDGE + h + .05), (d - c + .5, 2 * e + .5, .1), "Planks", bev=.02, shade=.6)
        m = V((c + .75, sy, BRIDGE + 1.0)); p.tube([m + V((0, .5 * cos(2 * pi * i / 18), .5 * sin(2 * pi * i / 18))) for i in range(19)], .035, "Walnut", 7); [p.tube([m + V((0, .1 * cos(t), .1 * sin(t))), m + V((0, .64 * cos(t), .64 * sin(t)))], .018, "Walnut", 6) for t in (2 * pi * i / 8 for i in range(8))]; p.beam((m.x + .12, sy, BRIDGE), (m.x + .12, sy, BRIDGE + 1.15), .16, "Panel"); p.lathe((c + .8, sy + 1.05, BRIDGE), [(.14, 0), (.1, .1), (.09, .9), (.2, 1.0), (.2, 1.2), (0, 1.24)], "OldBrass", 14)
        # the funnel and the ventilators
        p.lathe((X(9.0) + 2.6, sy + .6, z), [(1.0, 0), (.95, .3), (.95, 7.2), (1.02, 7.3), (1.02, 7.5), (.9, 7.5), (.85, 5)], "Plate", 24, .6); p.lathe((X(9.0) + 2.6, sy + .6, z + 5.4), [(.965, 0), (.965, .9)], "Gilt", 24, .5)
        for x, y in ((14.2, -1.6), (14.2, 1.6), (-2.2, 2.0)): p.tube([(X(x), sy + y, z), (X(x), sy + y, z + 1.5), (X(x) - .12, sy + y, z + 1.8), (X(x) - .5, sy + y, z + 1.95)], [.18, .18, .24, .36], "Plate", 14, .7, cap=False)
    @piece
    def Do_Gangway(p):
        """A gangway, 3.6 m along +Y: from the quay at z = 0 up to the steamer's deck."""
        L, h, n = 3.5, DECK, 11
        for x in (-.62, .62): p.beam((x, -1.6, -.08), (x, L - 1.2, h - .06), .08, "Planks", .2); p.beam((x, -1.6, .95), (x, L - 1.2, h + .95), .05, "Iron"); [p.tube([(x, y, (y + 1.6) / (L + .4) * h), (x, y, (y + 1.6) / (L + .4) * h + 1.0)], .02, "Iron", 6) for y in (-1.5, -.2, 1.0, 2.2)]
        for i in range(n): y = -1.6 + (L + .4) * (i + .5) / n; p.box((0, y, h * (i + 1) / n - .03), (1.24, (L + .4) / n + .04, .06), "Planks", bev=.006, shade=p.rnd.uniform(.6, .85))
    @piece
    def Do_Ladder(p):
        """The stair down a ship's side to the water: from the deck at y = 0 out to a landing, and down along +X to the lighters."""
        p.box((0, .55, DECK - .05), (1.6, 1.1, .1), "Planks", bev=.01, shade=.7); n = round((DECK + .85) / .2); L = 3.6
        for i in range(n): p.box((.8 + L * (i + .5) / n, .6, DECK - (DECK + .85) * (i + 1) / n - .03), (L / n + .05, .9, .06), "Planks", bev=.006, shade=.7)
        for y in (.14, 1.06): p.beam((.8, y, DECK - .05), (.8 + L, y, -.9), .06, "Iron", .2, bev=.004)
        rail(p, [(-.8, 0, DECK), (-.8, 1.08, DECK), (.8, 1.08, DECK), (.8 + L, 1.08, -.85)])
    @piece
    def Do_Lighter(p):
        """A flat barge for bringing cargo ashore, 8.6 m along Y and 3.2 m wide, decked over. z = 0 is the water; her deck is at .3."""
        r = p.rnd; w, h = 1.6, 4.3; line = [(-w, -h + .7), (-w + .5, -h), (w - .5, -h), (w, -h + .7), (w, h - .7), (w - .5, h), (-w + .5, h), (-w, h - .7)]
        for a, b in zip(line, line[1:] + line[:1]): p.face([(*a, .34), (*b, .34), (b[0] * .92, b[1] * .96, -.9), (a[0] * .92, a[1] * .96, -.9)], "Planks", .4, out=(0, 0, 0), both=False); p.beam((*a, .3), (*b, .3), .12, "Iron", .1, bev=.01)
        p.face([(*a, .26) for a in line], "Planks", .3, out=(0, 0, -9), both=False)
        for i in range(17): y = -h + .3 + i * .5; p.box((0, y, .27), (2 * (w if abs(y) < h - .7 else w - .35), .47, .06), "Planks", (r.uniform(-.6, .6), 0, 0), .008, shade=r.uniform(.5, .8))
        for q in (-1, 1): p.box((q * 1.2, q * 3.4, .42), (.16, .4, .24), "Iron", bev=.03)
    @piece
    def Do_Smack(p):
        """A fishing smack with her mast still up, 11 m along X. z = 0 is the water."""
        n = 18; w = lambda t: 1.7 * (1 - abs(t) ** (2.4 if t < 0 else 4)) + .05; X = [-1 + 2 * i / n for i in range(n + 1)]; lv = [(1.15, 1.), (.5, 1.), (-.2, .9), (-.9, .5), (-1.2, .05)]
        at = lambda i, q, j: V((X[i] * 5.5, q * w(X[i]) * lv[j][1], lv[j][0] + (.5 * X[i] ** 2 if j < 2 else 0)))
        for i in range(n):
            for q in (-1, 1):
                for j in range(4): f = [at(i, q, j), at(i + 1, q, j), at(i + 1, q, j + 1), at(i, q, j + 1)]; c = sum(f, V((0, 0, 0))) / 4; p.face(f, "Planks", p.rnd.uniform(.35, .6), out=(c.x, 0, c.z) if j else None, both=j == 0)
                p.beam(at(i, q, 0), at(i + 1, q, 0), .1, "Planks", .08)
            p.face([at(i, -1, 1), at(i + 1, -1, 1), at(i + 1, 1, 1), at(i, 1, 1)], "Planks", .6, out=(0, 0, -9), both=False)
        p.tube([(-1, 0, .5), (-1.1, 0, 10.4)], [.14, .07], "Planks", 10, .7); p.beam((-.9, 0, 2.0), (4.6, .7, 2.3), .12, "Planks", bev=.02); p.beam((-.95, 0, 7.4), (2.6, .5, 9.6), .1, "Planks", bev=.02); p.box((2.6, 0, 1.0), (1.8, 1.5, .8), "Panel", bev=.03)
        c = [V((-.9, .02, 2.2)), V((4.4, .68, 2.5)), V((2.5, .48, 9.4)), V((-.95, .02, 7.3))]; g = lambda u, v: c[0].lerp(c[1], u).lerp(c[3].lerp(c[2], u), v) + V((0, .5 * sin(pi * u) * sin(pi * v), 0))
        n = 22; torn = lambda i, j: V((.35 * N(V((i * .9, j * .9, 1))), 0, .35 * N(V((i * .9, j * .9, 8)))))
        for i in range(n):
            for j in range(n):  # a rag of a sail
                u, v = (i + .5) / n, (j + .5) / n
                if .5 * N(V((u * 3.2, v * 2.2, 3))) + .3 * N(V((u * 14, v * 4, 9))) < -.13 + .55 * max(0, u - .55) * (1 - v): continue
                p.face([g(a / n, b / n) + torn(a, b) * min(1, a) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))], "Cloth", .34 + .2 * N(V((i * .5, j * .2, 2))), True, both=True)
        for q in (-1, 1): p.tube([(-1.05, 0, 9.8), (-.6, q * 1.68, 1.15)], .012, "Iron", 5)
        p.tube([(-1.05, 0, 9.8), (-5.4, 0, 1.6)], .012, "Iron", 5)

    # ---------------------------------------------------------------- the ship on the slip
    @piece
    def Do_Ribs(p):
        """A ship nobody finished: her keel and her iron ribs, 26 m along Y, standing on blocks. You walk in between them. Origin at the foot of her bow end."""
        r = p.rnd; L = SLIP[2] - SLIP[1]; n = 15
        for i in range(n):
            t = i / (n - 1); w = 4.6 * (1 - abs(2 * t - 1) ** 3 * .75); h = 7.2 + 1.4 * (2 * t - 1) ** 2; y = L * t
            for q in (-1, 1):
                if (i, q) in ((4, 1), (10, -1)): h2 = .45
                else: h2 = 1.
                c = [V((q * w * sin(a * pi / 2) ** .8, y, .75 + h * (1 - cos(a * pi / 2)) ** 1.15)) for a in (j / 9 for j in range(int(9 * h2) + 1))]
                [p.beam(a, b, .11, "Iron", .24, bev=.006, shade=.75) for a, b in zip(c, c[1:])]
            p.box((0, y, .3), (1.5, .5, .6), "Planks", bev=.03, shade=.6); p.beam((-w * .42, y, 1.05), (w * .42, y, 1.05), .1, "Iron", .3, bev=.006) if i % 7 else None
        p.beam((0, -.6, .72), (0, L + .6, .72), .36, "Iron", .3, bev=.02)
        for j in range(26): p.box((r.uniform(-.03, .03), .5 + j, 1.24), (1.9 - .5 * abs(j / 12.5 - 1) ** 3, .96, .06), "Planks", (0, 0, r.uniform(-.7, .7)), .008, shade=r.uniform(.5, .75))  # boards to walk on
        for q, y in ((-1, 0), (1, L)): p.beam((0, y + q * 3.4, -.02), (0, y - q * .05, 1.24), 1.1, "Planks", .06, shade=.6)
        for q in (-1, 1):  # stringers, plating begun, and the staging
            for h, f in ((3.6, .985), (6.2, 1.0)):
                c = [V((q * 4.6 * (1 - abs(2 * t - 1) ** 3 * .75) * f, L * t, h + .8 * (2 * t - 1) ** 2)) for t in (i / 14 for i in range(15))]; [p.beam(a, b, .08, "Iron", .18, bev=.004, shade=.7) for a, b in zip(c, c[1:])]
            for i in range(3, 10):
                if r.random() < .55: t = i / 14; x = q * 4.6 * (1 - abs(2 * t - 1) ** 3 * .75); p.box((x * 1.012, L * (t + .5 / 14), 4.7), (.04, L / 14, 1.9), "Plate", (0, 0, 0), .004, shade=r.uniform(.45, .7))
            for y in (3, 8.2, 13, 18, 23): p.beam((q * 6.1, y, 0), (q * 6.1, y, 7.4), .14, "Planks"); p.beam((q * 4.8, y, 5.0), (q * 6.2, y, 5.0), .1, "Planks")
            p.beam((q * 5.6, 2, 5.12), (q * 5.6, 24, 5.12), .5, "Planks", .06, shade=.6)
    @piece
    def Do_Blocks(p):
        """Baulks and wedges stacked by the slip. 2.6 m."""
        r = p.rnd; [p.box((r.uniform(-.1, .1), -.5 + .42 * i, .17 + .34 * j), (2.6 - .3 * j, .36, .32), "Planks", (0, 0, r.uniform(-3, 3)), .02, shade=r.uniform(.5, .8)) for j in range(3) for i in range(3 - (j == 2))]

    # ---------------------------------------------------------------- the buildings
    @piece
    def Do_Customs(p):
        """The Custom House, 13 m by 8: the long room where duty was paid, a stair, and the searchers' office over it with windows on the basin. Its front is at y = 0 and looks along -Y."""
        r = p.rnd; W2, Dp, H, F = 6.5, 8., 3.8, .12; T = 7.6; s = lambda x, z0, z1, w=1.2: (x - w / 2, x + w / 2, z0, z1)
        front = [s(0, F, 2.6, 1.6)] + [s(x, 1.1, 2.9) for x in (-4.6, -2.6, 2.6, 4.6)] + [s(x, H + 1., H + 2.8) for x in (-4.6, -2.3, 0, 2.3, 4.6)]; back = [s(4.9, F, 2.4, 1.2), s(-3, 1.2, 2.8), s(-3, H + 1.1, H + 2.6), s(1, H + 1.1, H + 2.6)]
        wall(p, "x", .2, -W2, W2, 0, T, front, B, W, .4, F); wall(p, "x", Dp - .2, -W2, W2, 0, T, back, W, B, .4, F)
        for i, h in enumerate(front[1:]): window(p, "x", .2, h, "boarded" if i == 1 else "pane", .4, (2, 3)); a, b, lo, hi = h; m = (a + b) / 2; p.box((m, -.06, lo - .08), (b - a + .4, .24, .16), "Stone", bev=.02); p.box((m, -.04, hi + .16), (b - a + .5, .16, .32), "Stone", bev=.02)
        [window(p, "x", Dp - .2, h, "dark" if i else "pane", .4, (2, 3)) for i, h in enumerate(back[1:])]
        for x in (-W2 + .2, W2 - .2): wall(p, "y", x, .4, Dp - .4, 0, T, [], B, B, .4, F)
        flat(p, -W2 + .4, W2 - .4, .4, Dp - .4, F, "Planks", .65); [p.box((x, y, F - .06), (1.6, .5, .12), "Stone", bev=.02) for x, y in ((0, .2), (4.9, Dp - .2))]
        st = (-6.1, -5.0, 1.4, 6.6); flat(p, -W2 + .4, W2 - .4, .4, Dp - .4, H, "Planks", .6, holes=[st]); flat(p, -W2 + .4, W2 - .4, .4, Dp - .4, H - .22, "Planks", .4, False, holes=[st]); steps(p, st[0], st[1], st[2], st[3], H, F, "Planks")
        p.box((st[1] + .04, (st[2] + st[3]) / 2, H - .11), (.08, st[3] - st[2], .24), "Planks", bev=.006); rail(p, [(st[1] + .06, st[2] + .1, H), (st[1] + .06, st[3], H), (st[0], st[3], H)])
        flat(p, -W2 + .4, W2 - .4, .4, Dp - .4, T - .1, "Planks", .35, False); roof(p, -W2, W2, 0, Dp, T, 2.2, 2.4); stack(p, 3.6, Dp / 2, T + .8, 2.6)
        p.box((0, -.08, 3.24), (4.4, .1, .5), "Stone", bev=.02); p.text("CUSTOM HOUSE", (0, -.14, 3.12), .3); p.box((0, -.1, H + .1), (2 * W2 + .3, .3, .2), "Stone", bev=.03); p.box((0, -.12, T - .1), (2 * W2 + .5, .5, .3), "Stone", bev=.04)
        p.box((1.4, 4.4, F + .55), (6.2, .7, 1.1), "Panel", bev=.02, shade=.7); p.box((1.4, 4.4, F + 1.13), (6.5, .9, .07), "Walnut", bev=.02); [p.box((x, 4.15, F + 1.5), (.04, .04, .7), "OldBrass", bev=.004) for x in (-1.2, .1, 1.4, 2.7, 4.0)]; p.box((1.4, 4.15, F + 1.85), (5.3, .05, .05), "OldBrass", bev=.004)
    @piece
    def Do_Store(p):
        """A shut warehouse, with sides and a back to it, since you can walk all round. 8 m wide, its front at y = 0."""
        k.K["Warehouse_Shut"](p); [wall(p, "y", x, .6, 6, 0, 12.6, [], B, B, .2, 0) for x in (-3.9, 3.9)]; wall(p, "x", 5.9, -4, 4, 0, 12.9, [], B, B, .2, 0); p.box((0, 6.02, 4.4), (8.1, .14, .3), "Stone", bev=.03)
    @piece
    def Do_Shed(p):
        """The transit shed, 36 m by 14: iron columns, a roof of rusted sheets with holes in it, open all along the front. Its front is at y = 0."""
        r = p.rnd; W2, Dp, H = 18., 14., 5.2; wall(p, "x", Dp - .2, -W2, W2, 0, H, [(-13, -10.4, 0, 3.4), (9.4, 12, 0, 3.4)], B, B, .4, 0)
        for x in (-W2 + .2, W2 - .2): wall(p, "y", x, 5., Dp - .4, 0, H, [], B, B, .4, 0)
        flat(p, -W2, W2, 0, Dp, .05, "Stone", .6); p.box((0, 0, .0), (2 * W2, .3, .12), "Stone", bev=.02)
        for i in range(7):
            x = -W2 + .3 + i * (2 * W2 - .6) / 6
            for y in (.3, 6.6): p.lathe((x, y, 0), [(.24, 0), (.24, .2), (.13, .35), (.11, H - .5), (.2, H - .3), (.24, H)], "Iron", 14)
            top = lambda y: H + 3. * (1 - abs(y - Dp / 2) / (Dp / 2)); p.beam((x, 0, H), (x, Dp, H), .1, "Iron", .2); [p.beam((x, a, top(a)), (x, b, top(b)), .1, "Iron", .18) for a, b in ((0, Dp / 2), (Dp / 2, Dp))]; [p.beam((x, y, H), (x, y2, top(y2)), .06, "Iron") for y, y2 in ((3.5, 3.5), (3.5, 7), (7, 7), (10.5, 7), (10.5, 10.5))]
        for y in (.3, 6.6): p.beam((-W2, y, H - .1), (W2, y, H - .1), .14, "Iron", .3)
        for q in (0, 1):
            for i in range(18):
                for j in range(3):
                    if r.random() < .13: continue
                    f = lambda t: (Dp / 2 + (1 if q else -1) * (Dp / 2 + .5) * (1 - t), H + .1 + 3.1 * t - .15); a, b = f(j / 3), f((j + 1) / 3 + .02); x = -W2 + 2 * i; p.face([(x, *a), (x + 2.02, *a), (x + 2.02, *b), (x, *b)], "Corrugated", r.uniform(.4, .7), both=True)
        k.turned(p, lambda: p.text("No. 3 SHED", (0, 0, 0), .6, "Paper"), 0, (0, -.06, H - .36)); p.box((0, .08, H - .16), (7, .12, .9), "Planks", bev=.01, shade=.4)
    @piece
    def Do_Light(p):
        """The harbour light: a brick tower 5 m square with a stair up inside it, and a lookout under the lamp at 9 m. The door is in the front, at y = 0."""
        r = p.rnd; o, i = 2.6, 2.2; c = 2.6; Z = TALL; n = 6; rise = Z / n; R = 1.05
        door = [(-.55 - 1.0, .55 - 1.0, 0, 2.3), (.2, .9, 5.2, 6.5)]; back = [(-.4, .4, 3.6, 4.9)]; M = 5.0; OUT_, IN_ = (("GreatStone", 1.3), ("Brick", 99)), (("TileGreen", 1.2), ("Brick", 99))
        wall(p, "x", .2, -o, o, 0, Z - .1, door, OUT_, IN_, .4, 0); wall(p, "x", 2 * c - .2, -o, o, 0, Z - .1, back, IN_, OUT_, .4, 0); window(p, "x", .2, door[1], "pane", .4, (2, 2)); window(p, "x", 2 * c - .2, back[0], "dark", .4, (2, 2))
        for x in (-o + .2, o - .2): wall(p, "y", x, .4, 2 * c - .4, 0, Z - .1, [], *((OUT_, IN_) if x < 0 else (IN_, OUT_)), .4, 0)
        # outside, side by side: the front, the right, the back and the left, each as if it were the front
        def side(n):
            holes = [door, [], [(-b, -a, lo, hi) for a, b, lo, hi in back], []][n]; free = lambda a, b, lo, hi: not any(a < h[1] + .1 and b > h[0] - .1 and lo < h[3] + .12 and hi > h[2] - .12 for h in holes)
            z = 0.  # corner stones, long and short
            while z < M - .3: h = .42 if z > 1.2 else .32; w = .62 if round(z / .4) % 2 else .4; [p.box((q * (o - w / 2 + .03), -.02, z + h / 2), (w, .12, h - .025), "MossStone", bev=.02, wob=.006, shade=r.uniform(.6, 1.1)) for q in (-1, 1)]; z += h
            for a, b in ([(-o - .08, -1.83), (-.17, o + .08)] if n == 0 else [(-o - .08, o + .08)]): p.box(((a + b) / 2, -.05, 1.33), (b - a, .2, .14), "Stone", bev=.03, shade=.9)  # stops either side of the door
            p.box((0, -.05, M), (2 * o + .2, .26, .2), "Stone", bev=.03, shade=.9); p.box((0, -.03, M - .2), (2 * o + .1, .18, .12), "Brick", bev=.01, shade=.6)
            z = M + .1  # above, painted boards, the paint coming off them, some gone
            while z < Z - .3:
                x = -o - .02
                while x < o - .05:
                    L = min(r.uniform(.9, 2.3), o + .02 - x); hit = [h for h in holes if x < h[1] + .1 and x + L > h[0] - .1 and z < h[3] + .1 and z + .2 > h[2] - .1]
                    if hit and x >= hit[0][0] - .12: x = hit[0][1] + .1; continue
                    if hit: L = hit[0][0] - .1 - x
                    worn = N(V((x * .5 + n * 7, z * .55, 2))); m = "Enamel" if worn < .12 else "Planks"
                    if r.random() > (.03 if worn < .3 else .3) and L > .08: p.box((x + L / 2, -.035, z + .1), (L - .008, .035, .215), m, (-6, r.uniform(-.4, .4) if r.random() < .85 else r.uniform(-4, 4), 0), .004, shade=r.uniform(.42, .85) if m == "Enamel" else r.uniform(.5, .9))
                    x += L
                z += .2
            for h in holes:
                m, w = (h[0] + h[1]) / 2, h[1] - h[0]
                if h[2] < .1:  # the doorway: jambs, a lintel and a step
                    [p.box((m + q * (w / 2 + .14), -.05, 1.15), (.28, .22, 2.3), "Stone", bev=.03, shade=1.) for q in (-1, 1)]; p.box((m, -.07, 2.48), (w + .8, .28, .34), "Stone", bev=.04, shade=1.); p.box((m, -.28, .06), (w + .5, .5, .12), "Stone", bev=.03); p.box((m, -.24, 2.75), (w + 1.0, .56, .06), "Plate", (14, 0, 0), .006, shade=.9)
                else: [p.box((m + q * (w / 2 + .06), -.05, (h[2] + h[3]) / 2), (.12, .12, h[3] - h[2] + .1), "Planks", bev=.008, shade=.6) for q in (-1, 1)]; p.box((m, -.08, h[2] - .08), (w + .4, .26, .1), "Stone", bev=.02); p.box((m, -.06, h[3] + .1), (w + .36, .16, .16), "Planks", bev=.01, shade=.6)
            for x, z0, z1 in [((-1.9, 2.0, 1.7, -.7)[n], .3, Z - .2)]: p.tube([(x, -.17, z1), (x, -.17, z0), (x, -.36, z0 - .16)], .05, "Iron", 9); [p.box((x, -.12, zz), (.2, .14, .06), "Iron", bev=.01) for zz in (1.6, 3.6, 5.3, 7.4)]
            for _ in range(2):  # iron plates that tie the walls together, and one patch
                x, z = r.uniform(-1.4, 1.6), r.uniform(2.9, 4.4)
                if free(x - .3, x + .3, z - .3, z + .3): p.beam((x - .24, -.05, z - .24), (x + .24, -.05, z + .24), .09, "Iron", .04); p.beam((x - .24, -.05, z + .24), (x + .24, -.05, z - .24), .09, "Iron", .04)
            x, z = r.uniform(-1.2, 1.2), r.uniform(6.2, 7.8)
            if free(x - .6, x + .6, z - .5, z + .5): p.box((x, -.075, z), (1.0, .02, .8), "Corrugated", (0, r.uniform(-5, 5), 0), .003, shade=.8)
        for way, at in enumerate(((0, 0, 0), (o, c, 0), (0, 2 * c, 0), (-o, c, 0))): k.turned(p, lambda: side(way), 90 * way, at)
        flat(p, -i, i, .4, 2 * c - .4, .04, "Stone", .6); p.box((-1, .19, .01), (1.1, .46, .08), "Stone", bev=.01, shade=.7); g = i - R
        # six short flights round the walls, a corner landing between each: starts at the front right corner and goes back
        corner = [(g, g), (-g, g), (-g, -g), (g, -g)]; place = [(i - R / 2, i - R / 2), (-i + R / 2, i - R / 2), (-i + R / 2, -i + R / 2), (i - R / 2, -i + R / 2)]
        for f in range(n):
            z = f * rise; way = f % 4; m = 7
            for s in range(m):
                t = -g + 2 * g * (s + .5) / m; h = z + rise * (s + 1) / (m + 1) - .03; (x, y, w, d) = [(i - R / 2, t, R, 2 * g / m + .04), (-t, i - R / 2, 2 * g / m + .04, R), (-i + R / 2, -t, R, 2 * g / m + .04), (t, -i + R / 2, 2 * g / m + .04, R)][way]
                p.box((x, c + y, h), (w, d, .08), "Planks", bev=.006, shade=r.uniform(.6, .8))
            if f < n - 1: x, y = place[way]; p.box((x, c + y, z + rise - .04), (R, R, .08), "Planks", bev=.006, shade=.7)
            a, b = [((g, -g), (g, g)), ((g, g), (-g, g)), ((-g, g), (-g, -g)), ((-g, -g), (g, -g))][way]; p.tube([(a[0], c + a[1], z + .95), (b[0], c + b[1], z + rise + .95)], .03, "Iron", 7); [p.tube([(q[0], c + q[1], z + (rise if e else 0)), (q[0], c + q[1], z + (rise if e else 0) + .95)], .025, "Iron", 6) for e, q in ((0, a), (1, b))]
        # the lookout: the last flight (along the back) comes up through its floor
        hole = [(-g, i, c + i - R, c + i), (g, i, c - .8, c + i)]; flat(p, -o - .7, o + .7, -.7, 2 * c + .7, Z, "Planks", .65, holes=hole); flat(p, -o - .7, o + .7, -.7, 2 * c + .7, Z - .14, "Planks", .4, False, holes=hole)
        e = o + .62; q = [(-e, c - e, Z), (e, c - e, Z), (e, c + e, Z), (-e, c + e, Z), (-e, c - e, Z)]; rail(p, q, 1.05); rail(p, [(-g + .1, c + g, Z), (g, c + g, Z), (g, c - .8, Z), (i, c - .8, Z), (i, c + i, Z), (-g, c + i, Z)])
        [p.beam((x, y, Z), (x, y, Z + 2.9), .16, "Iron") for x in (-o, o) for y in (0, 2 * c)]; p.box((0, c, Z + 2.95), (2 * o + .8, 2 * o + .8, .14), "Planks", bev=.02, shade=.5); p.lathe((0, c, Z + 3.0), [(1.3, 0), (1.3, .2), (1.1, .25)], "Iron", 16); p.lathe((0, c, Z + 4.7), [(1.4, 0), (.7, .7), (.12, 1.1), (.08, 1.8), (0, 1.82)], "Plate", 16, .6)
        for a in range(8): t = 2 * pi * a / 8; p.tube([(1.12 * cos(t), c + 1.12 * sin(t), Z + 3.2), (1.12 * cos(t), c + 1.12 * sin(t), Z + 4.72)], .035, "Iron", 6); u = 2 * pi * (a + 1) / 8; p.face([(1.1 * cos(t), c + 1.1 * sin(t), Z + 3.25), (1.1 * cos(u), c + 1.1 * sin(u), Z + 3.25), (1.1 * cos(u), c + 1.1 * sin(u), Z + 4.7), (1.1 * cos(t), c + 1.1 * sin(t), Z + 4.7)], "Pane", .7, both=True) if a not in (2, 5) else None
        p.lathe((0, c, Z + 3.2), [(.3, 0), (.24, .3), (.34, .5), (.4, .85), (.3, 1.15), (0, 1.2)], "Lamp", 14)
    @piece
    def Do_Crane(p):
        """A steam crane on legs, straddling the quay's edge, its jib out over the water along -Y. 13 m high, and you walk underneath."""
        for x in (-2.1, 2.1):
            for y in (-1.7, 1.7): p.beam((x, y, 0), (x * .7, y * .7, 4.6), .26, "Iron", .3, bev=.02); p.box((x, y, .16), (.6, .8, .32), "Iron", bev=.04)
            p.beam((x, -1.7, .8), (x * .72, 1.24, 4.4), .1, "Iron"); p.beam((x, 1.7, .8), (x * .72, -1.24, 4.4), .1, "Iron")
        p.box((0, 0, 4.7), (3.6, 3.2, .24), "Iron", bev=.03); p.lathe((0, 0, 4.8), [(1.3, 0), (1.3, .3), (1.1, .35)], "Iron", 20); p.box((0, .9, 5.9), (2.2, 2.6, 1.6), "Corrugated", bev=.02, shade=.6); p.lathe((0, 1.7, 6.6), [(.45, 0), (.45, 1.1), (.18, 1.4), (.16, 2.6), (.2, 2.65), (0, 2.65)], "Plate", 14, .5)
        a, b = V((0, -.6, 5.3)), V((0, -9.6, 12.6))
        for q in (-1, 1): p.beam(a + V((q * .6, 0, 0)), b + V((q * .12, 0, 0)), .16, "Iron", .24, bev=.01); p.beam((q * .5, 1.4, 6.8), b, .05, "Iron")
        for i in range(1, 12): m, n = a.lerp(b, i / 12), a.lerp(b, (i + 1) / 12 if i < 11 else 1); w, w2 = .6 - .48 * i / 12, .6 - .48 * (i + 1) / 12; p.beam(m - V((w, 0, 0)), m + V((w, 0, 0)), .06, "Iron"); p.beam(m - V((w, 0, 0)), n + V((w2, 0, 0)), .05, "Iron")
        p.tube([b, (0, b.y - .1, 5.6)], .025, "Iron", 6); p.box((0, b.y - .1, 5.4), (.3, .22, .5), "Iron", bev=.05); p.tube([(0, b.y - .1, 5.2), (0, b.y - .1, 4.95), (0, b.y + .12, 4.8), (0, b.y + .02, 4.62), (0, b.y - .2, 4.7)], [.04, .06, .07, .06, .02], "Iron", 8)

    # ---------------------------------------------------------------- what is lying about
    @piece
    def Do_Lamp(p):
        """A ship's lamp, hung on a mast. Origin at its flame."""
        p.lathe((0, 0, -.16), [(.13, 0), (.14, .05), (.1, .07)], "OldBrass", 12); p.lathe((0, 0, -.09), [(.06, 0), (.09, .1), (.05, .2), (0, .22)], "Lamp", 10); p.lathe((0, 0, .16), [(.15, 0), (.11, .08), (.04, .14), (.03, .2), (0, .2)], "OldBrass", 12); [p.tube([(.11 * cos(t), .11 * sin(t), -.1), (.11 * cos(t), .11 * sin(t), .17)], .008, "OldBrass", 5) for t in (0, pi / 2, pi, 3 * pi / 2)]; p.tube([(0, 0, .34), (.2, 0, .4)], .015, "Iron", 5)
    @piece
    def Do_Bollard(p): p.lathe((0, 0, 0), [(.3, 0), (.3, .06), (.17, .12), (.16, .55), (.28, .66), (.28, .76), (.14, .84), (0, .85)], "Iron", 16); [p.tube([(.21 * cos(a * pi / 6), .21 * sin(a * pi / 6), .22 + z + .004 * a) for a in range(13)], .03, "Cloth", 7) for z in (0, .06, .12)]
    @piece
    def Do_Rope(p):
        """A coil of rope."""
        for j in range(5): w = .46 - .012 * j; p.tube([(w * cos(a * pi / 9), w * sin(a * pi / 9), .045 + .075 * j + .004 * a) for a in range(19)], .042, "Cloth", 7, p.rnd.uniform(.6, .9))
        p.tube([(.46, 0, .04), (.8, .2, .04), (1.0, .7, .04), (.7, 1.1, .04)], .042, "Cloth", 7, .7)
    @piece
    def Do_Anchor(p):
        """An anchor as tall as you are, leaning on nothing."""
        p.tube([(0, 0, .25), (0, 1.9, .55)], [.11, .08], "Iron", 10); p.tube([(1.1 * sin(a), .25 - .5 * cos(a) + .5 * abs(sin(a)), .25) for a in (i * .25 - 1.25 for i in range(11))], [.03 + .08 * sin(pi * i / 10) for i in range(11)], "Iron", 9); [p.box((q * 1.06, .5, .25), (.3, .4, .06), "Iron", (0, 20 * q, q * 25), .02) for q in (-1, 1)]; p.tube([(-.9, 1.7, .08), (.9, 1.7, .95)], .06, "Planks", 9); p.tube([(.13 * cos(a * pi / 6), 2.02 + .13 * sin(a * pi / 6), .56) for a in range(13)], .025, "Iron", 7)
    @piece
    def Do_Sacks(p):
        """Sacks of something, stacked, one burst."""
        r = p.rnd
        for x, y, z in [(i * .72 - .9, j * .5, .16) for i in range(3) for j in range(2)] + [(i * .72 - .55, .25, .44) for i in range(2)] + [(1.2, -.35, .13)]: p.box((x + r.uniform(-.05, .05), y, z), (.74, .46, .3), "Cloth", (r.uniform(-4, 4), r.uniform(-4, 4), r.uniform(-14, 14)), .13, shade=r.uniform(.5, .85))
    @piece
    def Do_Pots(p):
        """Lobster pots, with net over them."""
        r = p.rnd
        for x, y, z, a in ((-.5, 0, 0, 5), (.45, .1, 0, -14), (0, .05, .5, 20)):
            c, s = cos(math.radians(a)), sin(math.radians(a)); g = lambda u, v, h: (x + u * c - v * s, y + u * s + v * c, z + h)
            for u in (-.36, 0, .36): p.tube([g(u, .26 * cos(t), .06 + .4 * sin(t)) for t in (pi * i / 8 for i in range(9))], .014, "Planks", 6); p.tube([g(u, -.26, .05), g(u, .26, .05)], .016, "Planks", 6)
            for t in (pi * i / 6 for i in range(7)): p.tube([g(-.38, .265 * cos(t), .06 + .405 * sin(t)), g(.38, .265 * cos(t), .06 + .405 * sin(t))], .009, "Planks", 5)
    @piece
    def Do_Net(p):
        """Nets hung up to dry between two posts, 4 m."""
        [p.beam((x, 0, 0), (x, 0, 2.5), .12, "Planks") for x in (-2, 2)]; p.beam((-2.2, 0, 2.42), (2.2, 0, 2.42), .09, "Planks"); g = lambda i, j: (-1.9 + i * .19, .16 * sin(i * .8) * (j / 11), 2.38 - j * .19 - .12 * sin(i * .5) ** 2 * j / 4)
        for i in range(21): p.tube([g(i, j) for j in range(12) if not (6 < i < 10 and j > 7)], .006, "Cloth", 4, .7)
        for j in range(0, 12): [p.tube([g(i, j) for i in span], .006, "Cloth", 4, .7) for span in ((range(21),) if j < 8 else (range(7), range(10, 21)))]
    @piece
    def Do_Chest(p):
        """A seaman's chest, corded and never called for."""
        p.box((0, 0, .26), (1.0, .52, .48), "Planks", bev=.02, shade=.65); p.box((0, 0, .56), (1.04, .56, .14), "Planks", bev=.05, shade=.6); [p.box((x, 0, .32), (.06, .57, .62), "Iron", bev=.008) for x in (-.36, .36)]; p.box((0, -.28, .46), (.13, .04, .17), "OldBrass", bev=.01); [p.tube([(q * .53, -.1, .36), (q * .6, 0, .28), (q * .53, .1, .36)], .018, "Cloth", 7) for q in (-1, 1)]
    @piece
    def Do_Locker(p):
        """The Customs' locker, where they kept what they took. 1.6 m wide."""
        p.box((0, .3, 1.0), (1.6, .6, 1.96), "Panel", bev=.02, shade=.6); [p.box((q * .39, -.01, 1.0), (.74, .04, 1.8), "Panel", bev=.012, shade=.75) for q in (-1, 1)]; [p.box((q * .39, -.03, z), (.76, .03, .08), "Iron", bev=.006) for q in (-1, 1) for z in (.35, 1.65)]; p.box((0, -.05, 1.0), (.2, .06, .26), "Iron", bev=.02); p.box((0, .3, 2.0), (1.7, .68, .08), "Panel", bev=.02); p.text("SEIZED", (0, -.045, 1.38), .13, "Paper")
    @piece
    def Do_Bales(p):
        """Bales of cloth, corded, two high."""
        r = p.rnd
        for x, y, z in ((-.62, 0, .4), (.62, .05, .4), (.05, 0, 1.18)): p.box((x, y, z), (1.18, .9, .78), "Cloth", (0, 0, r.uniform(-5, 5)), .09, shade=r.uniform(.45, .7)); [p.box((x + u, y, z), (.05, .93, .8), "Iron", bev=.01) for u in (-.3, .3)]
    def scraps(p, w, d, many):
        r = p.rnd
        for _ in range(many):
            x, y, a, t = r.uniform(-w, w), r.uniform(-d, d), r.uniform(0, 180), r.random()
            if t < .3: q = [V((x, y, .012))]; [q.append(q[-1] + V((r.uniform(-.25, .25), r.uniform(-.25, .25), 0))) for _ in range(4)]; p.tube(q, .012, "Cloth", 5, .7)
            elif t < .55: p.box((x, y, .02), (r.uniform(.2, .8), .09, .025), "Planks", (0, r.uniform(-2, 2), a), .004, shade=r.uniform(.5, .8))
            elif t < .75: p.box((x, y, .008), (.22, .15, .003), "Paper", (0, 0, a), 0, shade=r.uniform(.5, .9))
            elif t < .9: p.tube([(x + .07 * cos(i * pi / 5), y + .07 * sin(i * pi / 5), .015) for i in range(8)], .011, "Iron", 5)
            else: p.lathe((x, y, 0), [(.04, 0), (.04, .12), (.015, .17), (.015, .22), (0, .22)], "Glass", 8)
    @piece
    def Do_Litter_A(p): scraps(p, 1.7, 1.7, 26)
    @piece
    def Do_Litter_B(p): scraps(p, 1.7, 1.7, 15)

    # ---------------------------------------------------------------- what has come up through her
    def growth(name, vox=.06, keep=.45):
        def wrap(fn): fn.__name__ = name; piece(fn); k.MELT[name] = (vox, keep); return fn
        return wrap
    @growth("Do_Growth_Stern", .08, .4)
    def stern(p):
        """It has burst out through the steamer's quarter and gone down into the water after itself. Origin at the ship's middle, on the quay's level."""
        r = p.rnd; o = V((17.5, 0, DECK))
        for i in range(13):
            a = r.uniform(-.7, 1.9) if i < 9 else r.uniform(2, 4.5); L = r.uniform(4, 8.5); c, s = cos(a), sin(a); top = r.uniform(.8, 3.4)
            q = [o + V((r.uniform(-1, 1), r.uniform(-.8, .8), -.6))]
            for j in range(1, 9): t = j / 8; q.append(o + V((c * L * t + r.uniform(-.3, .3), s * L * t * .9 + r.uniform(-.3, .3), top * sin(pi * min(1, t * 1.3)) - (DECK + 2.6) * max(0, t - .45) * 1.8)))
            w = r.uniform(.22, .42); p.tube(q, [w * (1.15 - .75 * j / 8) for j in range(9)], "Growth", 9)
        for _ in range(9): p.lathe(o + V((r.gauss(0, 1.1), r.gauss(0, .8), -.5)), [(.7, 0), (.85, .35), (.6, .8), (.2, 1.05), (0, 1.1)], "Growth", 10)
    @growth("Do_Growth_Ribs")
    def ribs(p):
        """Webs of it between the iron ribs, as if it meant to finish her. Origin as Do_Ribs."""
        r = p.rnd; L = SLIP[2] - SLIP[1]
        def on(t, q, a): w = 4.6 * (1 - abs(2 * t - 1) ** 3 * .75); h = 7.2 + 1.4 * (2 * t - 1) ** 2; return V((q * w * sin(a * pi / 2) ** .8, L * t, .75 + h * (1 - cos(a * pi / 2)) ** 1.15))
        for _ in range(30):
            q = r.choice((-1, 1)); t, a = r.uniform(.25, .9), r.uniform(.4, 1.); c = [on(t, q, a)]
            for _ in range(6): t = min(.98, max(.05, t + r.uniform(-.06, .06))); a = min(1., max(.25, a + r.uniform(-.14, .14))); c.append(on(t, q, a))
            w = r.uniform(.05, .13); p.tube(c, [w * (.5 + .7 * sin(pi * i / 6)) for i in range(7)], "Growth", 7)
        for _ in range(7): t = r.uniform(.3, .85); a, b = on(t, -1, r.uniform(.8, 1)), on(min(.95, t + r.uniform(-.1, .1)), 1, r.uniform(.8, 1)); p.tube([a.lerp(b, i / 8) - V((0, 0, 1.6 * sin(pi * i / 8))) for i in range(9)], [.12, .1, .08, .06, .055, .06, .08, .1, .12], "Growth", 7)
