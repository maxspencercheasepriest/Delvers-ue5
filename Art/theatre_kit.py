"""The pieces the Theatre is made of: the Palace of Varieties, a music hall with its lamps still burning.
The ground, the building and the cave share one origin: where the passage from the railway comes out, at the level of the street. X runs along the line and Y away from it.
Everything else stands with its front at -Y and its floor at z = 0. kit.py adds them to its own; theatre.py lays them out."""
import math
from math import sin, cos, pi
from mathutils import Matrix, Vector as V
import lamps

FRONT, HALL, STAGE, BACK, END = 14., 22.2, 44.3, 58.2, 65.8      # along Y: the front, the wall behind the foyer, the proscenium, the back of the stage, the back of the house
W = 12.2                                        # half as wide as the house is (the middle of its side walls)
UP = 4.                                         # the circle's foyer, and the back of the circle
ROWS, STEP, LEDGE = 6, .16, 30.6                # the circle goes down towards the stage, this many rows of this much, and ends here
LOW = UP - ROWS * STEP                          # the front of the circle, and the boxes at the sides
DROP = -1.3                                     # the floor of the stalls, down at the front
PIT, DEEP = (41.4, 44.05, 7.), -2.9             # the band's pit: from, to, half its width; and how deep it is, and the room under the stage
FLY = 6.5                                       # the galleries over the stage the scenery was worked from
STAIRS = (15.4, 20.6)                           # the two stairs in the foyer
DOWN = (5.6, 6.9, 51.6, 57.)                    # the stair from the stage to the room under it
PITSTEP = (7.25, 8.5, 40.2, 44.05)              # and from the stalls to the pit
def rake(y): return max(DROP, min(0., DROP * (y - 24.) / 14.))


def add(k):
    V, piece = k.V, k.piece; N = k.mathutils.noise.noise; wall, flat, window, roof, steps, stack = (k.built[n] for n in ("wall", "flat", "window", "roof", "steps", "stack")); rail = k.built["gaol_rail"]
    B, S, R, D = (("Brick", 99),), (("Ashlar", 99),), (("Panel", 1.3), ("Cloth", 99)), (("Planks", 99),)

    # ---------------------------------------------------------------- the ground and the cave
    @piece
    def Th_Ground(p):
        [flat(p, *sorted((q * 1.3, q * 14)), -4.2, -.2, 0, "Cobble", .55) for q in (-1, 1)]; flat(p, -30, 30, -.2, 4, 0, "Cobble", .55); flat(p, -46, 46, 4, 82, 0, "Cobble", .65, holes=[(-W, W, FRONT + .2, END)])
    @piece
    def Th_Way(p): k.K["Do_Way"](p)
    @piece
    def Th_Cave(p):
        """The living cave over the theatre. Same origin as the ground."""
        n, m, A, C, T = 124, 36, 46., 44., 36.; g = {}; O = 38.5
        for j in range(m + 1):
            for i in range(n):
                a, h = 2 * pi * i / n, (j / m) * pi / 2; q = V((A * cos(a) * cos(h), C * sin(a) * cos(h), -1.5 + T * sin(h) ** .85)); f = k.cave_noise(*(q + V((410, 30, 0))), 24.); s = k.smooth01(1 - abs(N(V((q.x / 5 + 13, q.y / 5, q.z / 40 + 9)))) * 2.6) * (1 - k.smooth01((j / m - .9) / .1)); w = q * (1 - .10 * f - .035 * s); g[i, j] = (V((w.x, w.y + O, w.z)), .15 + .9 * f * (.35 + .65 * s))
        close = k.pierce(p, k.exits_kit.over("Th_Cave"), 2.55, 8.)  # where the lift goes up
        for j in range(m):
            for i in range(n):
                q = [(i, j), ((i + 1) % n, j), ((i + 1) % n, j + 1), (i, j + 1)][:3 if j == m - 1 else 4]; c = sum((g[t][0] for t in q), V((0, 0, 0))) / len(q)
                if abs(c.x) < 2.7 and c.y < 6 and c.z < 5 or k.ways_kit.opened("Th_Cave", c): continue  # the way in from the railway, and the Post Tube
                uv = [((i + a) / n * 32, (j + b) / m * 8) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))][:len(q)]; o = c + (c - V((0, O, 10))) * 2; p.face([g[t][0] for t in q], "CaveFlesh", [g[t][1] for t in q], True, uv, out=o)
        close()
    @piece
    def Fx_TheatreHaze(p): [p._add([(-42, -2, z), (42, -2, z), (42, 80, z), (-42, 80, z)], "FxCeiling", 1, False, [(0, 0), (.5, 0), (.5, .5), (0, .5)]) for z in (22, 28)]

    # ---------------------------------------------------------------- the house
    def bulb(p, x, y, z, r=.045, prof=None): p.lathe((x, y, z - r), prof or [(r * .5, 0), (r, r * .8), (r * .7, r * 1.7), (0, r * 2)], "Bulb", 6, lamps.bulb(x, y, z))   # some steady, some with a loose contact, some failing, some dead
    def broken(p, body, c, size, gone=(14, 15), loose={4: (-9, -.10), 9: (16, -.22), 12: (-6, -.05)}):
        """The name over the door, with letters gone (Trace_Letters is what became of them) and others hanging by one bolt. gone and loose count from 0, without the spaces."""
        n, f = len(p.v), len(p.f); p.text(body, c, size, "Paper"); F = sorted(range(f, len(p.f)), key=lambda i: min(p.v[j].x for j in p.f[i])); runs = []
        for i in F:
            xs = [p.v[j].x for j in p.f[i]]
            if runs and min(xs) < runs[-1][1] + .004: runs[-1][0].append(i); runs[-1][1] = max(runs[-1][1], *xs)
            else: runs.append([[i], max(xs)])
        if len(runs) != len(body.replace(" ", "")): return  # (letters that touch: leave the name whole)
        for g, (a, dz) in loose.items():
            vs = {j for i in runs[g][0] for j in p.f[i]}; x0 = min(p.v[j].x for j in vs); z1 = max(p.v[j].z for j in vs); O = V((x0, c[1], z1)); M = Matrix.Rotation(math.radians(a), 3, "Y")
            for j in vs: p.v[j] = O + M @ (p.v[j] - O) + V((0, -.03, dz))
        for g in gone:
            for j in {j for i in runs[g][0] for j in p.f[i]}: p.v[j] = V((c[0] + 8, c[1] + .4, c[2]))  # folded away to nothing, inside the wall
    @piece
    def Th_Front(p):
        """The front of the house: pillars, a canopy hung with lamps, and the foyers on two floors. Same origin as the ground."""
        T = 11.2; doors = [(x - .9, x + .9, 0, 2.6) for x in (-3.4, 0, 3.4)]; high = [(x - .7, x + .7, UP + .9, UP + 3.4) for x in (-9, -5.4, -1.8, 1.8, 5.4, 9)]; small = [(x - .6, x + .6, 1.2, 2.7) for x in (-9, 9)]
        wall(p, "x", FRONT + .2, -W - .2, W + .2, 0, T, doors + small + high, S, R, .4, 0); [window(p, "x", FRONT + .2, h, "pane", .4, (2, 4)) for h in high + small]
        for q in (-1, 1): wall(p, "y", q * W, FRONT + .4, HALL - .2, 0, T, [], *((B, R) if q < 0 else (R, B)), .4, 0)
        wall(p, "x", HALL, -W - .2, W + .2, 0, T + 2.4, [(q * 5 - .9, q * 5 + .9, 0, 2.5) for q in (-1, 1)] + [(q * 6 - .8, q * 6 + .8, UP, UP + 2.4) for q in (-1, 1)], R, R, .4, 0)
        st = [tuple(sorted((q * 11.95, q * 10.7))) + STAIRS for q in (-1, 1)]; a, b = FRONT + .3, HALL - .1; flat(p, -W, W, FRONT + .05, HALL + .25, .02, "TileFloor", .8); flat(p, -W + .1, W - .1, a, b, UP, "Panel", .6, holes=st); flat(p, -W + .1, W - .1, a, b, UP - .2, "Panel", .5, False, holes=st); flat(p, -W, W, a, b, T - .5, "Panel", .5, False)
        for s in st:
            steps(p, *s, UP, 0, "Stone"); i = s[0] if s[0] > 0 else s[1]; o = s[1] if s[0] > 0 else s[0]; p.box((i, (s[2] + s[3]) / 2, UP - .1), (.08, s[3] - s[2], .22), "Panel", bev=.006); rail(p, [(i, s[2], UP), (i, s[3], UP), (o, s[3], UP)]); rail(p, [(i, s[2] + .6, UP - .4), (i, s[3] - .3, .3)])
        roof(p, -W, W, FRONT, HALL, T, 1.8, 2.)
        for x in (-5.2, -1.7, 1.7, 5.2): p.lathe((x, FRONT - 1.9, 0), [(.42, 0), (.42, .3), (.3, .4), (.26, 3.2), (.36, 3.4), (.4, 3.5)], "Ashlar", 18)
        p.box((0, FRONT - 1.1, 3.66), (12.4, 2.4, .34), "Panel", bev=.03); [bulb(p, -6 + i * .5, FRONT - 2.36, 3.66) for i in range(25)]; [bulb(p, q * 6.26, FRONT - 2.1 + i * .5, 3.66) for q in (-1, 1) for i in range(4)]
        p.box((0, FRONT - .16, 8.6), (17, .3, 1.5), "Panel", bev=.04); broken(p, "PALACE OF VARIETIES", (0, FRONT - .33, 8.6), 1.5); [bulb(p, -8.3 + i * .55, FRONT - .36, z, .05) for i in range(31) for z in (7.9, 9.32)]; [p.box((0, FRONT - .1, z), (2 * W + .6, .4, .3), "Stone", bev=.05) for z in (4.0, 7.6, 11.1)]
        for x in (-10.8, -7.2, -3.6, 0, 3.6, 7.2, 10.8): p.box((x, FRONT - .06, 5.9), (.5, .22, 3.3), "Ashlar", bev=.03)
        n = 12; c = [(5 * cos(pi * i / n), T + .1 + 2.6 * sin(pi * i / n)) for i in range(n + 1)]
        for u, v in zip(c, c[1:]): p.face([(u[0], FRONT, T), (u[0], FRONT, u[1]), (v[0], FRONT, v[1]), (v[0], FRONT, T)], "Ashlar", .7, both=True); p.beam((u[0], FRONT, u[1]), (v[0], FRONT, v[1]), .4, "Stone", .24, bev=.03); bulb(p, u[0] * .93, FRONT - .1, T + .1 + (u[1] - T - .1) * .9, .05)
    @piece
    def Th_House(p):
        """The auditorium: the stalls going down to the band's pit, the circle over them, and the boxes at the sides. Same origin as the ground."""
        a, b = HALL + .2, STAGE - .25; T = 11.6
        for q in (-1, 1): wall(p, "y", q * W, a, b, -1.6, T + 2, [], *((B, R) if q < 0 else (R, B)), .4, DROP)
        ys = [a, 24.] + [24 + 14 * i / 7 for i in range(1, 8)] + [PIT[0], b]; r = p.rnd
        for u, v in zip(ys, ys[1:]):
            xs = [(-W + .1, W - .1)] if v <= PITSTEP[2] - 1 else [(-W + .1, PITSTEP[0]), (PITSTEP[0], PITSTEP[1]), (PITSTEP[1], W - .1)]
            if u >= PIT[0]: xs = [(-W + .1, -PIT[2]), (PITSTEP[1], W - .1)]
            for x0, x1 in xs:
                m = max(1, round((x1 - x0) / 3))
                for i in range(m): c, d = x0 + (x1 - x0) * i / m, x0 + (x1 - x0) * (i + 1) / m; e = PITSTEP[2] if (x0, x1) == PITSTEP[:2] and v > PITSTEP[2] else v; p.face([(c, u, rake(u)), (d, u, rake(u)), (d, e, rake(e)), (c, e, rake(e))], "Cloth" if abs(c + d) < 3 else "Planks", r.uniform(.4, .6), out=(0, u, -40), both=False)
        flat(p, -T, T, a, b, T, "Panel", .55, False); roof(p, -W, W, HALL, STAGE, T + 2, 3., 0.)
        for q in (1, 2.2, 3.4): p.tube([(q * 1.6 * cos(2 * pi * i / 32), 33 + q * 1.6 * sin(2 * pi * i / 32), T - .06) for i in range(33)], .09, "Gilt", 7)
        for i in range(16): t = 2 * pi * i / 16; p.beam((1.6 * cos(t), 33 + 1.6 * sin(t), T - .05), (5.4 * cos(t), 33 + 5.4 * sin(t), T - .05), .1, "Gilt", .06, bev=.01)
        # the circle: a floor for each row, going down towards the stage, and its front
        z = UP; flat(p, -W + .1, W - .1, a - .3, 24, UP, "Cloth", .5); d = (LEDGE - 24) / ROWS
        for i in range(ROWS): z = UP - STEP * (i + 1); y = 24 + d * i; flat(p, -W + .1, W - .1, y, y + d, z, "Cloth", .5); p.face([(-W, y, z), (W, y, z), (W, y, z + STEP), (-W, y, z + STEP)], "Panel", .5, out=(0, y - 1, z), both=False)
        flat(p, -W + .1, W - .1, a, LEDGE, LOW - .3, "Panel", .45, False)
        for i in range(10): y = a + 1.2; p.box((-9.9 + 2.2 * i, LEDGE - .1, LOW + .02), (2.2, .2, .7), "Panel", bev=.02, shade=.7) if abs(-9.9 + 2.2 * i) < 9.7 else None
        n = 12; line = [(-9.6 + 19.2 * i / n, LEDGE + .55 * sin(pi * i / n)) for i in range(n + 1)]; line = [(-9.6, b)] + line + [(9.6, b)]
        for (x0, y0), (x1, y1) in zip(line, line[1:]):
            p.beam((x0, y0, LOW + .28), (x1, y1, LOW + .28), .16, "Panel", 1.16, bev=.02, shade=.75); p.beam((x0, y0, LOW + .9), (x1, y1, LOW + .9), .28, "Cloth", .12, bev=.04, shade=.8); m = V((x0, y0, LOW + .25)).lerp(V((x1, y1, LOW + .25)), .5); s = -1 if x0 < 0 and x1 < 0 and abs(x0 - x1) < .1 else 1
        for i in range(1, n): x, y = line[i + 1]; p.lathe((x, y + .1, LOW + .02), [(0, 0), (.16, .08), (.2, .22), (.12, .4), (0, .44)], "Gilt", 10); bulb(p, x, y + .24, LOW + .74, .05) if i % 2 else None
        flat(p, -9.6, 9.6, LEDGE - .02, LEDGE + .5, LOW, "Cloth", .5)
        for q in (-1, 1):  # the sides, with the boxes
            x0, x1 = sorted((q * 9.6, q * (W - .1))); flat(p, x0, x1, LEDGE, b, LOW, "Cloth", .5); flat(p, x0, x1, LEDGE, b, LOW - .3, "Panel", .45, False)
            for y in (33.4, 36.6, 39.8): p.box((q * 10.15, y, LOW + 1.0), (1.05, .1, 2.0), "Panel", bev=.02, shade=.7); p.lathe((q * 9.62, y, LOW), [(.12, 0), (.09, .1), (.08, 3.0), (.16, 3.2)], "Gilt", 12); p.lathe((q * 9.62, y, DROP), [(.14, 0), (.1, .1), (.08, LOW - DROP - .3)], "Iron", 12)
            for y0, y1 in ((30.8, 33.4), (33.4, 36.6), (36.6, 39.8), (39.8, 43.0)): p.beam((q * 9.62, y0, LOW + 3.2), (q * 9.62, y1, LOW + 3.2), .16, "Gilt", .2, bev=.02); [p.face([(q * 9.62, y0 + (y1 - y0) * f, LOW + 3.15), (q * 9.62, y0 + (y1 - y0) * f, LOW + 1.1 + r.uniform(0, .5)), (q * 9.62, y0 + (y1 - y0) * g, LOW + 1.5 + r.uniform(0, .5)), (q * 9.62, y0 + (y1 - y0) * g, LOW + 3.15)], "Cloth", .7, both=True) for f, g in ((0, .16), (.84, 1))]
        # the pit, and the steps down to it
        y0, y1, w = PIT; flat(p, -w, PITSTEP[1], y0, y1, DEEP, "Planks", .5); wall(p, "x", y0 - .08, -w - .2, w + .2, DEEP, DROP + .95, [], None, D, .16, DEEP); wall(p, "y", -w - .08, y0, y1, DEEP, DROP + .95, [], D, D, .16, DEEP); wall(p, "y", w + .08, y0 - 1.2, y0 + 1.5, DEEP, DROP + .95, [], D, D, .16, DEEP); wall(p, "y", PITSTEP[1] + .06, PITSTEP[2] - .1, y1 + .1, DEEP, DROP + .95, [], D, D, .12, DEEP)
        p.beam((-w, y0 - .08, DROP + 1.0), (w, y0 - .08, DROP + 1.0), .24, "Cloth", .1, bev=.03, shade=.8); steps(p, PITSTEP[0], PITSTEP[1], PITSTEP[2], y1 - 1.1, DROP, DEEP, "Planks"); flat(p, PITSTEP[0] - .3, PITSTEP[1] + .08, y1 - 1.15, y1 + .05, DEEP, "Planks", .5)
        # steps from the stalls up to the pass door
        steps(p, -11.7, -10.1, 41.4, b + .1, DROP, 0, "Planks"); rail(p, [(-10.06, 41.4, DROP), (-10.06, b, 0)])
    @piece
    def Th_Stage(p):
        """Everything behind the arch: the stage, the room under it, the galleries over it, and the dressing rooms. Same origin as the ground."""
        r = p.rnd; T = 14.4; a, b = STAGE + .25, BACK - .2; hole = [DOWN]; P = R
        wall(p, "x", STAGE, -W - .2, W + .2, DEEP, T, [(-7, 7, 0, 8.2), (-11.6, -10.2, 0, 2.3), (-5.6, -4.4, DEEP, DEEP + 2.1)], P, B, .5, DROP)
        for q in (-1, 1): wall(p, "y", q * W, a, END - .2, 0, T if q else T, [], *((B, B)), .4, 0)
        flat(p, -W + .1, W - .1, STAGE - .3, b + .4, 0, "Planks", .7, holes=hole, step=2.); flat(p, -W + .1, W - .1, STAGE + .2, b, -.18, "Planks", .4, False, holes=hole); X, Y = k.exits_kit.over("Th_Cave"); flat(p, -W, W, a, b + .2, T - .2, "Planks", .35, False, holes=[(X - 1.6, X + 1.6, Y - 1.6, Y + 1.6)])
        wall(p, "x", BACK, -W - .2, W + .2, 0, T, [(-10.8, -9.4, 0, 2.4), (7.6, 10.2, 0, 3.4)], B, B, .4, 0); close = k.pierce(p, k.exits_kit.over("Th_Cave"), 1.6, T - 1, True); roof(p, -W, W, STAGE, BACK, T, 2.6, 2.); close()  # with a hatch for the star's trap
        # the arch
        for q in (-1, 1): p.box((q * 7.3, STAGE - .34, 4.1), (.6, .3, 8.2), "Gilt", bev=.06, shade=.7); p.lathe((q * 7.3, STAGE - .5, 0), [(.4, 0), (.4, .4), (.26, .6), (.24, 7.2), (.4, 7.6), (.44, 8.2)], "Gilt", 16, .7)
        p.box((0, STAGE - .34, 8.5), (15.6, .34, .7), "Gilt", bev=.06, shade=.7); p.lathe((0, STAGE - .5, 8.3), [(0, 0), (.7, .1), (.95, .6), (.7, 1.2), (0, 1.4)], "Gilt", 18); [bulb(p, -6.8 + i * .5, STAGE - .3, .16, .06) for i in range(28) if r.random() < .8]; p.box((0, STAGE - .46, .1), (14, .06, .26), "Iron", bev=.01)
        # under the stage
        w = 7.2; [wall(p, "y", q * w, a, b, DEEP, -.1, [(48.25, 49.75, DEEP, DEEP + 2.05)] if q > 0 else [], *((None, B) if q < 0 else (B, None)), .3, DEEP) for q in (-1, 1)]; wall(p, "x", b + .1, -w, w, DEEP, -.1, [], B, None, .3, DEEP); flat(p, -w, w, STAGE - .3, b, DEEP, "Earth", .5)
        [p.beam((x, y, DEEP), (x, y, -.16), .2, "Planks") for x in (-4.2, 0, 4.2) for y in (47.4, 50.6, 54)]; [p.beam((-w, y, -.32), (w if y > 57 or y < 51.4 else DOWN[0] - .1, y, -.32), .16, "Planks", .26) for y in (47.4, 50.6, 54)]
        x0, x1, y0, y1 = DOWN; steps(p, x0, x1, y0, y1, DEEP, 0, "Planks"); rail(p, [(x0, y1, 0), (x0, y0, 0), (x1, y0, 0), (x1, y1, 0)]); p.box((-1.4, 49, DEEP + .5), (1.5, 1.5, 1.0), "Planks", bev=.02, shade=.6); [p.beam((-1.4 + u, 49 + v, DEEP), (-1.4 + u, 49 + v, -.2), .1, "Iron") for u in (-.8, .8) for v in (-.8, .8)]
        # the galleries over it
        n = 32; s0, s1 = 46.6, 55.2; [p.box((11.35, s0 + (s1 - s0) * (i + .5) / n, FLY * (i + 1) / n - .03), (1.2, (s1 - s0) / n + .05, .06), "Planks", bev=.006, shade=.65) for i in range(n)]; [p.beam((x, s0, 0), (x, s1, FLY - .1), .06, "Planks", .24, bev=.004) for x in (10.76, 11.9)]; rail(p, [(10.74, s0, .1), (10.74, s1, FLY)])
        for x0, x1, y0, y1 in ((9.0, 10.72, 45.2, 57.9), (10.72, 11.98, s1, 57.9), (-11.98, -10.3, 45.2, 57.9), (-10.3, 9.0, 56.5, 57.9)): flat(p, x0, x1, y0, y1, FLY, "Planks", .6); flat(p, x0, x1, y0, y1, FLY - .1, "Planks", .4, False)
        rail(p, [(9.0, 45.2, FLY), (9.0, 56.5, FLY), (-10.3, 56.5, FLY), (-10.3, 45.2, FLY), (-11.98, 45.2, FLY)]); rail(p, [(9.0, 45.2, FLY), (10.72, 45.2, FLY), (10.72, s1 - .1, FLY)])
        for y in (45.9, 49.2, 51.2, 53.4, 55.4): p.tube([(-10.2, y, 12.8), (10.2, y, 12.8)], .06, "Planks", 7); [p.tube([(x, y, 12.8), (x, y, 14.2)], .012, "Iron", 5) for x in (-8, 0, 8)]; [p.tube([(-10.36, y + .1 * i, FLY + .9), (-10.2, y + .1 * i, 12.8)], .012, "Cloth", 5) for i in range(3)]
        # the dressing rooms
        c0, c1 = BACK + .2, 60.2; wall(p, "x", c1, -W + .2, W - .2, 0, 3.4, [(x - .55, x + .55, 0, 2.2) for x in (-9, -3.2, 2.8)] + [(7.6, 10.2, 0, 2.6)], W_, W_, .2, 0); [wall(p, "y", x, c1 + .1, END - .4, 0, 3.4, [], W_, W_, .2, 0) for x in (-6, 0, 6)]; wall(p, "x", END - .2, -W - .2, W + .2, 0, 4.2, [(8.2, 9.8, 0, 2.5), (-9.6, -8.4, 1.3, 2.5), (-3.6, -2.4, 1.3, 2.5), (2.4, 3.6, 1.3, 2.5)], W_, B, .4, 0); [window(p, "x", END - .2, (x - .6, x + .6, 1.3, 2.5), "pane" if x < 0 else "boarded", .4, (2, 3)) for x in (-9, -3, 3)]
        flat(p, -W + .1, W - .1, BACK - .2, END - .1, .02, "Planks", .55); flat(p, -W + .1, W - .1, c0, END - .4, 3.4, "Planks", .5, False); roof(p, -W, W, BACK + .4, END, 4.2, 1.6, 1.5)
        p.box((9, END + .1, 2.95), (1.9, .1, .44), "Planks", bev=.02); k.turned(p, lambda: p.text("STAGE DOOR", (0, -.06, 0), .24, "Paper"), 180, (9, END + .1, 2.86))
    W_ = (("TileGreen", 1.2), ("Panel", 99))
    def seat(p, x, y, z, a=0., up=False, sh=.7):
        c, s = cos(a), sin(a); g = lambda u, v, w: (x + u * c - v * s, y + u * s + v * c, z + w); d = math.degrees(a)  # it looks along +Y
        p.box(g(0, -.24, .66), (.48, .09, .62), "Cloth", (8, 0, d), .04, shade=sh); p.box(g(0, -.14 if up else .02, .6 if up else .44), (.46, .09 if up else .44, .4 if up else .09), "Cloth", (0, 0, d), .035, shade=sh); [p.box(g(q * .27, -.02, .36), (.05, .46, .7), "Iron", (0, 0, d), .012, shade=.7) for q in (-1, 1)]
    @piece
    def Th_Stalls(p):
        """The seats of the stalls, bolted down in rows, with some torn out."""
        r = p.rnd
        for j in range(12):
            y = 26.2 + j * 1.0
            for i in range(28):
                x = (i - 13.5) * .57 + (1 if i > 13 else -1) * .85
                if r.random() < .1 or N(V((x * .3, y * .3, 4))) > .42: continue
                seat(p, x, y, rake(y), 0, r.random() < .5, r.uniform(.45, .8))
    @piece
    def Th_Circle(p):
        """The seats of the circle."""
        r = p.rnd; d = (LEDGE - 24) / ROWS
        for j in range(ROWS - 1):
            for i in range(28):
                x = (i - 13.5) * .6 + (1 if i > 13 else -1) * .75
                if r.random() < .09: continue
                seat(p, x, 24 + d * j + .42, UP - STEP * (j + 1), 0, r.random() < .5, r.uniform(.45, .8))
    @piece
    def Th_Chandelier(p):
        """The great chandelier, 3 m across and still burning. Hangs from its origin."""
        p.tube([(0, 0, 0), (0, 0, -2.2)], .035, "Iron", 7); p.lathe((0, 0, -3.6), [(0, 0), (.16, .1), (.3, .4), (.14, .7), (.2, 1.0), (.1, 1.4), (0, 1.5)], "Gilt", 14)
        for rr, z, n in ((1.5, -3.1, 16), (.9, -2.5, 10)):
            p.tube([(rr * cos(2 * pi * i / 28), rr * sin(2 * pi * i / 28), z) for i in range(29)], .035, "Gilt", 7)
            for i in range(n): t = 2 * pi * i / n; p.tube([(.12 * cos(t), .12 * sin(t), z + .3), (rr * .6 * cos(t), rr * .6 * sin(t), z - .16), (rr * cos(t), rr * sin(t), z)], .016, "Gilt", 5); (bulb(p, rr * cos(t), rr * sin(t), z + .12, .06) if p.rnd.random() < .8 else None); [p.lathe((rr * cos(t + .2), rr * sin(t + .2), z - .16 - .11 * j), [(0, 0), (.022, .04), (0, .09)], "Vial" if j == 9 else "Glass", 5) for j in range(3)]
    @piece
    def Th_Curtain(p):
        """The house curtain, stuck half way up and torn. 14 m wide and 8 high, hung in the arch. Origin at the foot of its middle."""
        r = p.rnd; n, m = 64, 8
        def g(i, j): x = -7 + 14 * i / n; low = 1.1 + 3.6 * sin(pi * min(1, max(0, (i / n - .12) / .7))) ** .6 + .5 * N(V((i * .22, 2, 1))); z = low + (8.3 - low) * j / m; return V((x, .16 * sin(i * 1.45) * (1.2 - .5 * j / m), z))
        for i in range(n):
            for j in range(m):
                if j < 4 and N(V((i * .3, j * .45, 7))) > .33: continue
                p.face([g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)], "Cloth", .5 + .35 * (.5 + .5 * sin(i * 1.45)), True, both=True)
        for i in range(n): p.beam(g(i, 0), g(i + 1, 0), .05, "Gilt", .09, bev=.01)
    def flat_(p, w, h, paint):
        p.box((0, 0, h / 2), (w, .03, h), "Canvas", bev=.003, shade=.45); [p.beam((x, .05, 0), (x, .05, h), .07, "Planks", .05) for x in (-w / 2 + .05, w / 2 - .05)]; [p.beam((-w / 2, .05, z), (w / 2, .05, z), .07, "Planks", .05) for z in (.06, h / 2, h - .06)]; p.beam((0, .06, h * .7), (0, 1.3, 0), .06, "Planks"); paint()
    @piece
    def Th_Flat_A(p):
        """Scenery: a street of cheerful houses, painted by somebody who had seen the sun. 3 m by 4."""
        r = p.rnd
        def paint():
            for i in range(4): x = -1.12 + i * .75; h = r.uniform(1.9, 2.9); p.box((x, -.02, h / 2 + .1), (.72, .012, h), ("Brick", "TileGreen", "TileWhite", "Brick")[i], bev=0, shade=.8); p.face([(x - .4, -.03, h + .1), (x + .4, -.03, h + .1), (x, -.03, h + .65)], "Slate", .8, both=True); [p.box((x + u, -.032, z), (.17, .008, .26), "Paper", bev=0, shade=.9) for u in (-.18, .18) for z in (.95, h - .35)]; p.box((x, -.032, .42), (.2, .008, .6), "Panel", bev=0)
            p.lathe((.9, -.03, 3.45), [(.26, 0), (.26, .01), (0, .012)], "Gilt", 18)
        flat_(p, 3, 4, paint)
    @piece
    def Th_Flat_B(p):
        """Scenery: a garden wall and trees."""
        r = p.rnd
        def paint():
            p.box((0, -.02, .7), (2.9, .012, 1.3), "MossStone", bev=0, shade=.8)
            for x in (-.9, .1, 1.0): p.box((x, -.025, 1.7), (.14, .012, 1.3), "Planks", bev=0); [p.box((x + r.gauss(0, .28), -.03 - .002 * i, 2.7 + r.gauss(0, .32)), (.5, .004, .4), "TileGreen", (0, r.uniform(0, 90), 0), 0, shade=r.uniform(.4, .9)) for i in range(9)]
        flat_(p, 3, 4, paint)
    @piece
    def Th_Moon(p):
        """A paper moon, 2 m, with a seat in it, let down from the flies on two ropes. Origin at its foot."""
        n = 20; o = [(cos(-1.9 + 3.8 * i / n) * -1.1, sin(-1.9 + 3.8 * i / n) * 1.1) for i in range(n + 1)]; q = [(cos(-1.55 + 3.1 * i / n) * -.86 + .32, sin(-1.55 + 3.1 * i / n) * .98) for i in range(n + 1)]
        for i in range(n): f = [(o[i][0], 0, 1.1 + o[i][1]), (o[i + 1][0], 0, 1.1 + o[i + 1][1]), (q[i + 1][0], 0, 1.1 + q[i + 1][1]), (q[i][0], 0, 1.1 + q[i][1])]; p.face([(x, -.05, z) for x, _, z in f], "Gilt", .9, both=True); p.face([(x, .05, z) for x, _, z in f], "Paper", .7, both=True); p.beam((o[i][0], 0, 1.1 + o[i][1]), (o[i + 1][0], 0, 1.1 + o[i + 1][1]), .1, "Paper", .03, bev=0)
        p.box((-.25, 0, .42), (.7, .3, .06), "Planks", bev=.01); [p.tube([(x, 0, z), (x * .8, 0, 10.6)], .014, "Cloth", 5) for x, z in ((-.5, 2.1), (.1, 2.15))]
    @piece
    def Th_Basket(p):
        """A wicker costume basket, 1.2 m, its lid up and a sleeve hanging out."""
        r = p.rnd; [p.box((0, y, .32), (1.2, .04, .6), "Planks", bev=.01, shade=.8) for y in (-.33, .33)]; [p.box((x, 0, .32), (.04, .66, .6), "Planks", bev=.01, shade=.8) for x in (-.58, .58)]; p.box((0, 0, .04), (1.2, .66, .05), "Planks", bev=.01); [p.beam((-.6, y * 1.03, .1 + i * .13), (.6, y * 1.03, .1 + i * .13), .03, "Planks", bev=.006) for i in range(5) for y in (-.34, .34)]; p.box((0, .5, .88), (1.2, .05, .66), "Planks", (-22, 0, 0), .012, shade=.8)
        [p.box((r.uniform(-.35, .35), r.uniform(-.15, .15), .55 + .05 * i), (.5, .36, .12), "Cloth", (0, 0, r.uniform(0, 90)), .05, shade=r.uniform(.4, .95)) for i in range(4)]; p.box((.3, -.36, .5), (.16, .06, .5), "Cloth", (6, 0, 4), .03, shade=.9)
    @piece
    def Th_Dresser(p):
        """A dressing table with a ring of lamps round its glass, some still lit. 1.4 m."""
        r = p.rnd; p.box((0, .28, .76), (1.4, .56, .05), "Panel", bev=.012); [p.box((q * .5, .28, .38), (.36, .5, .72), "Panel", bev=.012, shade=.7) for q in (-1, 1)]; [p.box((q * .5, .02, z), (.3, .02, .18), "Walnut", bev=.008) for q in (-1, 1) for z in (.18, .4, .61)]; p.box((0, .52, 1.36), (1.1, .05, 1.1), "Panel", bev=.02); p.face([(-.42, .49, .92), (.42, .49, .92), (.42, .49, 1.8), (-.42, .49, 1.8)], "Glass", .9, both=True)
        for i in range(12): x, z = [(-.49, .9 + .24 * j) for j in range(4)][i] if i < 4 else [(.49, .9 + .24 * j) for j in range(4)][i - 4] if i < 8 else (-.36 + .24 * (i - 8), 1.85); (bulb(p, x, .47, z, 0, [(.025, 0), (.04, .035), (.03, .07), (0, .08)]) if r.random() < .55 else None)
        for _ in range(7): p.lathe((r.uniform(-.6, .6), r.uniform(.12, .4), .785), [(.03, 0), (.035, .05), (.015, .08), (0, .1)], r.choice(("Glass", "OldBrass", "Paper")), 9); 
        p.box((.2, .16, .8), (.3, .2, .02), "Paper", (0, 0, 14), .002)
    @piece
    def Th_Clothes(p):
        """A rail of costumes, 2 m."""
        r = p.rnd; [p.beam((x, 0, 0), (x, 0, 1.8), .05, "Iron") for x in (-1, 1)]; p.beam((-1, 0, 1.8), (1, 0, 1.8), .05, "Iron"); [p.beam((x, -.3, .03), (x, .3, .03), .05, "Iron") for x in (-1, 1)]
        for i in range(9):
            x = -.85 + i * .21 + r.uniform(-.03, .03); h = r.uniform(.8, 1.35); s = r.uniform(.35, 1.); m = r.choice(("Cloth", "Cloth", "Canvas")); p.tube([(x, 0, 1.8), (x, 0, 1.7)], .008, "Iron", 5); f = [(-.07, .2), (-.11, .27), (-.14, .33)]
            for (a, w0), (c, w1), z0, z1 in ((f[0], f[1], 1.68, 1.68 - h * .4), (f[1], f[2], 1.68 - h * .4, 1.68 - h)): [p.face([(x + e * .05, -w0, z0), (x + e * .05, w0, z0), (x + e * .08, w1, z1), (x + e * .08, -w1, z1)], m, s, both=True) for e in (-1, 1)]
    @piece
    def Th_Office(p):
        """The box office: a panelled booth with a brass grille, 2.4 m wide, open at the back."""
        p.box((0, 0, .55), (2.4, .1, 1.1), "Panel", bev=.02); p.box((0, .1, 1.12), (2.5, .5, .06), "Walnut", bev=.02); [p.beam((x, 0, 1.1), (x, 0, 2.5), .1, "Panel") for x in (-1.15, 1.15)]; p.box((0, 0, 2.6), (2.5, .2, .34), "Panel", bev=.03); p.text("PAY HERE", (0, -.11, 2.52), .2); [p.box((q * 1.18, .7, 1.25), (.06, 1.4, 2.5), "Panel", bev=.01, shade=.7) for q in (-1, 1)]; [p.beam((-1.1 + i * .11, 0, 1.4), (-1.1 + i * .11, 0, 2.42), .014, "OldBrass", bev=.001) for i in range(1, 20)]; p.box((0, .5, 1.3), (.5, .4, .32), "OldBrass", bev=.03); p.box((0, .5, 1.5), (.4, .2, .16), "OldBrass", bev=.03)
    @piece
    def Th_Bill(p):
        """A playbill in a frame by the door, 1.1 m by 2. Hangs on a wall at y = 0."""
        p.box((0, -.03, 1.3), (1.1, .06, 2.0), "Panel", bev=.02); p.box((0, -.065, 1.3), (.94, .008, 1.84), "Paper", bev=0, shade=.75); [p.text(t, (0, -.072, z), s, "Dark") for t, z, s in (("PALACE", 2.02, .17), ("TO-NIGHT", 1.84, .1), ("MR. JOLLY TARN", 1.6, .085), ("THE SISTERS VANE", 1.42, .08), ("PROF. OBADIAH", 1.24, .085), ("AND HIS LIVING", 1.12, .07), ("SHADOWS", .98, .12), ("ALL SEATS 6d", .62, .09))]
    @piece
    def Th_Piano(p):
        """An upright piano, 1.5 m, its lid up and some of its keys gone. The player sat at -Y."""
        r = p.rnd; p.box((0, .2, .66), (1.5, .4, 1.3), "Walnut", bev=.02); p.box((0, -.12, .68), (1.42, .3, .1), "Walnut", bev=.015); [p.box((q * .69, -.2, .33), (.09, .12, .66), "Walnut", bev=.015) for q in (-1, 1)]; p.box((0, -.02, .98), (1.3, .03, .4), "Panel", (-8, 0, 0), .01); p.box((0, .2, 1.33), (1.56, .46, .05), "Walnut", bev=.015)
        for i in range(36): (p.box((-.63 + i * .036, -.17, .74), (.033, .19, .02), "Paper", bev=.002, shade=.85) if r.random() < .88 else None); (p.box((-.612 + i * .036, -.13, .756), (.018, .11, .02), "Iron", bev=.002, shade=.4) if i % 7 not in (2, 6) else None)
        p.box((.1, -.1, 1.06), (.42, .01, .3), "Paper", (-12, 0, 0), 0)
    @piece
    def Th_Stand(p): p.tube([(0, 0, .02), (0, 0, 1.05)], .018, "Iron", 7); [p.tube([(0, 0, .22), (.28 * cos(t), .28 * sin(t), .01)], .014, "Iron", 5) for t in (0, 2.1, 4.2)]; p.box((0, 0, 1.16), (.46, .02, .32), "Iron", (-24, 0, 0), .004); p.box((.02, -.02, 1.17), (.4, .006, .27), "Paper", (-24, 0, 2), 0)
    @piece
    def Th_Bass(p):
        """A double bass lying on its side, its strings gone."""
        r = [(0, .0), (.05, .24), (.25, .34), (.45, .3), (.6, .2), (.75, .22), (.95, .26), (1.08, .16), (1.12, 0)]
        for (a, u), (b, v) in zip(r, r[1:]): [p.face([(a, -u, z), (b, -v, z), (b, v, z), (a, u, z)], "Walnut", .9, both=True) for z in (.03, .24)]; [p.face([(a, q * u, .03), (b, q * v, .03), (b, q * v, .24), (a, q * u, .24)], "Walnut", .6, both=True) for q in (-1, 1)]
        p.beam((1.1, 0, .2), (1.95, 0, .2), .06, "Walnut", .05); p.tube([(1.95, 0, .2), (2.03, 0, .24), (2.0, 0, .3)], .035, "Walnut", 7); p.box((.4, 0, .27), (.03, .16, .1), "Planks", bev=.006)
    @piece
    def Th_Lime(p):
        """A limelight on its stand, pointing along -Y and a little down."""
        p.tube([(0, 0, .02), (0, 0, 1.4)], .03, "Iron", 8); [p.tube([(0, 0, .4), (.42 * cos(t), .42 * sin(t), .02)], .02, "Iron", 6) for t in (.5, 2.6, 4.7)]; p.box((0, .05, 1.62), (.34, .46, .38), "Iron", (10, 0, 0), .03); p.tube([(0, -.18, 1.59), (0, -.36, 1.56)], [.14, .17], "OldBrass", 14, cap=False); p.lathe((0, -.2, 1.5), [(.05, 0), (.08, .08), (0, .16)], "Lamp", 8); p.tube([(0, .1, 1.8), (0, .1, 2.0)], .05, "Iron", 8)
    def scraps(p, many):
        r = p.rnd
        for _ in range(many):
            x, y, a, t = r.uniform(-1.6, 1.6), r.uniform(-1.6, 1.6), r.uniform(0, 180), r.random()
            if t < .5: p.box((x, y, .008), (.17, .11, .003) if t < .3 else (.24, .32, .003), "Paper", (0, 0, a), 0, shade=r.uniform(.45, .9))
            elif t < .7: p.box((x, y, .02), (r.uniform(.12, .4), r.uniform(.05, .12), .03), "Cloth", (0, 0, a), .01, shade=r.uniform(.5, .9))
            elif t < .85: p.lathe((x, y, 0), [(.035, 0), (.035, .11), (.013, .16), (.013, .2), (0, .2)], "Glass", 8)
            else: p.box((x, y, .02), (r.uniform(.1, .3), .05, .03), "Planks", (0, 0, a), .004, shade=.7)
    @piece
    def Th_Litter_A(p): scraps(p, 26)
    @piece
    def Th_Litter_B(p): scraps(p, 14)

    # ---------------------------------------------------------------- the last act
    def growth(name, vox=.07, keep=.42):
        def wrap(fn): fn.__name__ = name; piece(fn); k.MELT[name] = (vox, keep); return fn
        return wrap
    @growth("Th_Growth_Stage")
    def star(p):
        """It came up through the star trap and has been on ever since: something like a figure with its arms out, 4 m tall. Origin on the stage under it; it plays to -Y."""
        r = p.rnd; s = [(0, 0, -.4), (.1, .05, .8), (-.08, .1, 1.7), (.06, 0, 2.6), (0, -.12, 3.3), (.03, -.2, 3.8)]; p.tube(s, [.62, .4, .34, .5, .2, .26], "Growth", 12); p.lathe((.03, -.2, 3.6), [(.1, 0), (.3, .2), (.28, .5), (0, .7)], "Growth", 12)
        for i in range(11): a = 2 * pi * i / 11 + r.uniform(-.2, .2); L = r.uniform(1.5, 4.4); p.tube([(cos(a) * L * t, sin(a) * L * t * .7, .5 * (1 - t) ** 2 + .1 * sin(t * 8 + i) * (1 - t) + .02) for t in (j / 8 for j in range(9))], [.24 * (1.12 - t) + .02 for t in (j / 8 for j in range(9))], "Growth", 8)
        for q in (-1, 1):
            for i in range(4): L = r.uniform(1.8, 3.1); u = r.uniform(.2, 1.7); p.tube([(q * (.3 + L * t), -.1 - .5 * t + .15 * sin(t * 5 + i), 2.7 + u * sin(t * 1.7) - .5 * t ** 3 * i) for t in (j / 8 for j in range(9))], [.17 * (1.1 - t) + .015 for t in (j / 8 for j in range(9))], "Growth", 8)
    @growth("Th_Growth_House", .08, .42)
    def crowd(p):
        """And its audience: cords over the seats of the circle and down its front. Same origin as the ground."""
        r = p.rnd
        for i in range(17):
            x = -8.5 + i * 1.06 + r.uniform(-.3, .3); y0 = r.uniform(24.4, 28); n = 12; L = r.uniform(3.2, 5.4); c = []
            for j in range(n + 1): t = j / n; y = y0 + (LEDGE + .75 - y0) * min(1, t * 1.7); z = UP - STEP * max(0, (y - 24) / 1.1) + .95 + .12 * sin(t * 9 + i) - max(0, t - .59) / .41 * L * .62; c.append(V((x + .5 * N(V((i * 1.7, t * 3, 2))), y + (.12 if t > .6 else 0), z)))
            w = r.uniform(.07, .16); p.tube(c, [w * (1.2 - .85 * j / n) for j in range(n + 1)], "Growth", 8)
        for _ in range(7): x, y = r.uniform(-7, 7), r.uniform(25, 29); p.lathe((x, y, UP - STEP * (y - 24) / 1.1 + .5), [(.3, 0), (.38, .25), (.26, .55), (0, .75)], "Growth", 10)
