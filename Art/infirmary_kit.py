"""The pieces the Infirmary is made of. kit.py adds them to its own; infirmary.py lays them out.
The building's own pieces (In_Hall, In_Ward_L and so on) all share one origin: the middle of the front of the building, at ground level. X runs along the front, Y goes in through the front door.
Everything else stands with its front at -Y and its floor at z = 0."""
import math
from math import sin, cos, pi

F, HI, TOP, DEEP = .16, 4.6, 9.8, -3.4          # the floor, how high a room is, the top of the outer walls, the mortuary's floor
HALL, WING, C0, C1 = 6., 31., 10., 13.6         # half the hall, half the building, and the corridor that runs through all of it from end to end
STAIR, AREA = (18.2, 19.8, 15.4, 22.), (12.2, 14.2, 31.8, 38.4)     # the two ways down to the mortuary: x0, x1, y0, y1
EYE = 18.9                                      # the middle of the operating theatre
FRONT = [8.4 + 4.0 * i for i in range(6)]       # the ward windows, out from the middle
OUT, IN = (("Brick", 99),), (("TileGreen", 1.45), ("TileWhite", 99))        # what a wall is faced with, from the floor up
BROWN = (("TileGreen", 2.1), ("Brick", 99))


def add(k):
    V, piece = k.V, k.piece; N = k.mathutils.noise.noise

    # ---------------------------------------------------------------- walls and floors
    def cut(u0, u1, z0, z1, holes):
        us = sorted({u0, u1, *(c for h in holes for c in h[:2] if u0 < c < u1)}); more = []
        for a, b in zip(us, us[1:]): n = max(1, round((b - a) / 3)); more += [(a + (b - a) * i / n, a + (b - a) * (i + 1) / n) for i in range(n)]
        for a, b in more:
            m, z = (a + b) / 2, z0
            for h in sorted((h for h in holes if h[0] < m < h[1]), key=lambda h: h[2]) + [(0, 0, z1, z1)]:
                if h[2] - z > .02: yield a, b, z, h[2]
                z = h[3]
    def wall(p, way, c, u0, u1, z0, z1, holes=(), near=OUT, far=IN, t=.4, base=F, sh=.85):
        """A wall along X (way "x", at y = c) or along Y (way "y", at x = c), c being the middle of it. near faces -Y or -X. holes are (u0, u1, z0, z1)."""
        at = (lambda u, v, z: V((u, c + v, z))) if way == "x" else (lambda u, v, z: V((c + v, u, z)))
        for v, skin in ((-t / 2, near), (t / 2, far)):
            for a, b, lo, hi in cut(u0, u1, z0, z1, holes) if skin else ():
                z = lo; s = sh * p.rnd.uniform(.88, 1.06)
                for mat, up in skin:
                    e = min(hi, base + up)
                    if e - z > .01:
                        g = lambda h: s * (.68 + .32 * k.smooth01((h - base) / .7)) * (1 - .25 * k.smooth01((h - base - 3.) / 1.8))
                        def w(u, h): m = at(u, v, h); return g(h) * (1.02 + .34 * N(V((m.x * .21, m.y * .21, m.z * .27 + 3))) - .42 * max(0, N(V((m.x * .9, m.y * .9, m.z * .10 + 7))) - .08) - .16 * max(0, N(V((m.x * .7, m.y * .7, m.z * .7)))))  # damp and soot in broad patches and long streaks, so that you don't see the pattern repeat
                        nu, nz = max(1, math.ceil((b - a) / 1.1)), max(1, math.ceil((e - z) / 1.1)); U, Z = [a + (b - a) * i / nu for i in range(nu + 1)], [z + (e - z) * i / nz for i in range(nz + 1)]; mid = at((a + b) / 2, 0, (z + e) / 2)
                        for u0_, u1_ in zip(U, U[1:]):
                            for h0, h1 in zip(Z, Z[1:]): p.face([at(u0_, v, h0), at(u1_, v, h0), at(u1_, v, h1), at(u0_, v, h1)], mat, [w(u0_, h0), w(u1_, h0), w(u1_, h1), w(u0_, h1)], out=mid, both=False)
                        z = e
        for a, b, lo, hi in holes:  # the sides of the holes
            m = at((a + b) / 2, 0, (lo + hi) / 2); q = [(a, lo, a, hi), (b, lo, b, hi), (a, hi, b, hi)] + ([(a, lo, b, lo)] if lo > base + .05 else [])
            for x, y, w, h in q: f = [at(x, -t / 2, y), at(w, -t / 2, h), at(w, t / 2, h), at(x, t / 2, y)]; mid = sum(f, V((0, 0, 0))) / 4; p.face(f, "Stone", .7, out=mid + (mid - m), both=False)
        for u in (u0, u1): p.face([at(u, -t / 2, z0), at(u, t / 2, z0), at(u, t / 2, z1), at(u, -t / 2, z1)], (near or far)[-1][0], .6, out=at((u0 + u1) / 2, 0, (z0 + z1) / 2), both=False)
        p.face([at(u0, -t / 2, z1), at(u1, -t / 2, z1), at(u1, t / 2, z1), at(u0, t / 2, z1)], "Stone", .5, out=at((u0 + u1) / 2, 0, z0), both=False)
    def flat(p, x0, x1, y0, y1, z, mat, sh=.8, up=True, holes=(), step=3.):
        """A floor (up) or a ceiling, with rectangles (x0, x1, y0, y1) left out of it."""
        def lines(a, b, i):
            q = sorted({a, b, *(c for h in holes for c in h[i:i + 2] if a < c < b)}); r = []
            for u, v in zip(q, q[1:]): n = max(1, round((v - u) / step)); r += [u + (v - u) * j / n for j in range(n)]
            return r + [b]
        X, Y = lines(x0, x1, 0), lines(y0, y1, 2)
        for a, b in zip(X, X[1:]):
            for c, d in zip(Y, Y[1:]):
                if any(h[0] < (a + b) / 2 < h[1] and h[2] < (c + d) / 2 < h[3] for h in holes): continue
                p.face([(a, c, z), (b, c, z), (b, d, z), (a, d, z)], mat, [sh * (.72 + .5 * abs(N(V((x / 4, y / 4, z + 7))))) for x, y in ((a, c), (b, c), (b, d), (a, d))], out=((a + b) / 2, (c + d) / 2, z - (1 if up else -1)), both=False)
    def ceiling(p, x0, x1, y0, y1, z=HI, joists=True):
        flat(p, x0, x1, y0, y1, z, "Brick", .55, False)
        if joists: n = max(1, round((x1 - x0) / 2)); [p.box((x0 + (x1 - x0) * i / n, (y0 + y1) / 2, z - .08), (.12, y1 - y0, .16), "Iron", bev=.004, shade=.7) for i in range(1, n)]
    def window(p, way, c, h, kind="pane", t=.4, bars=(3, 5)):
        """Glazing in a wall hole: pane (you can see through it, some are broken), dark, lit or boarded."""
        r = p.rnd; a, b, lo, hi = h; at = (lambda u, v, z: V((u, c + v, z))) if way == "x" else (lambda u, v, z: V((c + v, u, z))); w = lambda u0, z0, u1, z1, s: p.beam(at(u0, 0, z0), at(u1, 0, z1), s, "Planks", bev=.004, shade=.75)
        for u in (a + .04, b - .04): w(u, lo, u, hi, .08)
        for z in (lo + .04, hi - .04): w(a, z, b, z, .08)
        if kind == "boarded": [w(a - .05, lo + (i + .5) * (hi - lo) / 7, b + .05, lo + (i + .5) * (hi - lo) / 7 + r.uniform(-.06, .06), .22) for i in range(7)]; return
        nx, nz = bars
        for i in range(1, nx): u = a + (b - a) * i / nx; w(u, lo, u, hi, .035)
        for i in range(1, nz): z = lo + (hi - lo) * i / nz; w(a, z, b, z, .06 if i == nz // 2 else .035)
        for i in range(nx):
            for j in range(nz):
                if kind == "pane" and r.random() < .22: continue
                x0, x1, z0, z1 = a + (b - a) * i / nx, a + (b - a) * (i + 1) / nx, lo + (hi - lo) * j / nz, lo + (hi - lo) * (j + 1) / nz; q = [at(x0, 0, z0), at(x1, 0, z0), at(x1, 0, z1), at(x0, 0, z1)]
                if kind == "lit": p.pane(q, h, lambda e: (e[way != "x"], e[2]))
                else: p.face(q, {"pane": "Pane", "dark": "Glass"}[kind], .7, both=True)
        if kind != "pane": p.face([at(a, .12, lo), at(b, .12, lo), at(b, .12, hi), at(a, .12, hi)], "Dark", .1, both=True)
    def dressing(p, y, h):
        """A stone sill and head to a window in the front."""
        a, b, lo, hi = h; m = (a + b) / 2; p.box((m, y - .24, lo - .08), (b - a + .4, .24, .16), "Stone", bev=.02); p.box((m, y - .22, hi + .16), (b - a + .5, .16, .32), "Stone", bev=.02); p.box((m, y - .26, hi + .18), (.26, .2, .4), "Stone", bev=.02)
    def leaves(p, way, c, a, b, hi, swing=(80, 74), z=F):
        """A pair of ward doors standing open, with a round window in each."""
        w = (b - a) / 2 - .05
        def leaf(q):
            p.box((q * w / 2, 0, (hi - .06) / 2 + .03), (w, .05, hi - .09), "Panel", bev=.008, shade=.75); p.box((q * w / 2, 0, .22), (w - .06, .064, .34), "OldBrass", bev=.004, shade=.8)
            for e in (-1, 1): p.tube([(q * w / 2 + .19 * cos(2 * pi * i / 14), e * .034, 1.6 + .19 * sin(2 * pi * i / 14)) for i in range(15)], .02, "Iron", 6)
            for e in (-1, 1): p.face([(q * w / 2 + .18 * cos(2 * pi * i / 14), e * .030, 1.6 + .18 * sin(2 * pi * i / 14)) for i in range(14)], "Glass", .8, out=(q * w / 2, 0, 1.6), both=False)
            for z in (.24, 1.05, hi - .32): p.tube([(0, .030, z - .06), (0, .030, z + .06)], .013, "OldBrass", 8); p.box((q * .035, .026, z), (.05, .006, .10), "OldBrass", bev=.002, shade=.8)     # hinges, a plate to push and a bar to pull
            x = q * (w - .10); p.box((x, -.027, 1.12), (.09, .006, .32), "OldBrass", bev=.002, shade=.9); p.tube([(x, .024, .98), (x, .070, 1.0), (x, .070, 1.24), (x, .024, 1.26)], .010, "OldBrass", 8); p.box((x, .027, 1.12), (.05, .006, .36), "OldBrass", bev=.002, shade=.8)
        for q, u, s in ((1, a + .03, swing[0]), (-1, b - .03, swing[1])):
            e = q * s; k.turned(p, lambda: leaf(q), e if way == "x" else e + 90, (u, c + .24, z) if way == "x" else (c - .24, u, z))
    def roof(p, x0, x1, y0, y1, z, rise, hip=0.):
        """Slates, ridge along the longer way, hipped by so many metres at the ends."""
        r = p.rnd; long = x1 - x0 > y1 - y0; o = .45; at = (lambda u, v, z: V((u, v, z))) if long else (lambda u, v, z: V((v, u, z))); (u0, u1, v0, v1) = (x0, x1, y0, y1) if long else (y0, y1, x0, x1); m = (v0 + v1) / 2; n = max(2, round((u1 - u0) / 3)); J = 4
        for v in (v0 - o, v1 + o):
            for i in range(n):
                for j in range(J):
                    e = lambda i, j: (lambda f: at((u0 - o) * (1 - i / n) + (u1 + o) * i / n + hip * f * (1 - 2 * i / n), v + (m - v) * f, z + rise * f + .05 * N(V((i * .9, j, v)))))(j / J)
                    q = [e(i, j), e(i + 1, j), e(i + 1, j + 1), e(i, j + 1)]; c = sum(q, V((0, 0, 0))) / 4; p.face(q, "Slate", r.uniform(.45, .75), out=(c.x, c.y, z - 9), both=False); p.face([w - V((0, 0, .1)) for w in q], "Planks", .3, out=(c.x, c.y, z + 40), both=False)
        for i in (0, 1):
            u = u1 + o if i else u0 - o; tip = (u1 - hip if i else u0 + hip) if hip else u; f = [at(u, v0 - o, z), at(u, v1 + o, z), at(tip, m, z + rise)]; p.face(f, "Slate" if hip else "Brick", .6, out=at((u0 + u1) / 2, m, z - (9 if hip else 0)), both=False)
        p.beam(at(u0 - o + hip, m, z + rise + .03), at(u1 + o - hip, m, z + rise + .03), .2, "Stone", .16)
    def vent(p, x, y, z): p.box((x, y, z + .6), (.9, .9, 1.4), "Plate", bev=.02, shade=.6); [p.box((x, y, z + .3 + i * .25), (1.0, 1.0, .05), "Iron", (0, 0, 0), .005) for i in range(4)]; p.lathe((x, y, z + 1.3), [(.75, 0), (.5, .25), (.2, .6), (.05, 1.1), (0, 1.12)], "Plate", 12, .6)
    def stack(p, x, y, z, h): p.box((x, y, z + h / 2), (1.5, .7, h), "Brick", bev=.015, shade=.7); p.box((x, y, z + h), (1.7, .9, .2), "Stone", bev=.02, shade=.6); [p.lathe((x + q * .45, y, z + h + .1), [(.14, 0), (.11, .5), (.15, .53), (.11, .54)], "Brick", 10, .8) for q in (-1, 0, 1)]
    def steps(p, x0, x1, y0, y1, z0, z1, mat="Stone"):
        n = max(1, round(abs(z1 - z0) / .178))
        for i in range(n):
            z = z0 + (z1 - z0) * (i + 1) / n; a, b = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n; p.box(((x0 + x1) / 2, (a + b) / 2, z - .14), (x1 - x0, b - a + .03, .28), mat, bev=.012, shade=p.rnd.uniform(.6, .9))
    def pipe(p, *pts): p.tube(list(pts), .045, "Iron", 8, .8)
    k.built = dict(wall=wall, flat=flat, window=window, roof=roof, steps=steps, stack=stack, pipe=pipe)  # for the districts after this one

    # ---------------------------------------------------------------- the front, and what is upstairs (nobody can get up there)
    WIN = lambda x: (x - .65, x + .65, 1.3, 4.1)
    UPW = lambda x: (x - .6, x + .6, 6.0, 8.6)
    @piece
    def In_Upper(p):
        """The storey over the wards and the corridor: walls, windows, cornice, roofs and the clock tower."""
        r = p.rnd
        for q in (-1, 1):
            xs = [q * x for x in FRONT]; ws = [UPW(x) for x in xs]; a, b = sorted((q * HALL, q * WING)); wall(p, "x", 0, a, b, HI + .1, TOP, ws, OUT, (("Dark", 99),))
            for i, h in enumerate(ws): window(p, "x", 0, h, "lit" if (i * 5 + q) % 7 in (1, 3) else "boarded" if i % 5 == 2 else "dark"); dressing(p, 0, h)
            wall(p, "x", C1, a, b, HI + .1, TOP, [], (("Dark", 99),), OUT); hs = [(y - .6, y + .6, 6.0, 8.6) for y in (3, 6.8, 10.6)]; sides = [(("Dark", 99),), OUT][::q]
            wall(p, "y", q * WING, 0, C1, HI + .1, TOP, hs, *sides); [window(p, "y", q * WING, h, "dark") for h in hs]
            p.box((q * (HALL + WING) / 2, -.28, TOP - .1), (WING - HALL + .4, .5, .4), "Stone", bev=.04); p.box((q * (HALL + WING) / 2, -.24, HI + .4), (WING - HALL, .2, .34), "Stone", bev=.03); p.box((q * (HALL + WING) / 2, -.24, .5), (WING - HALL, .16, 1.0), "MossStone", bev=.02, shade=.7)
            p.box((q * WING + q * .28, C1 / 2, TOP - .1), (.5, C1 + .6, .4), "Stone", bev=.04); roof(p, a, b, 0, C1, TOP + .05, 3.4, 0); [vent(p, q * x, C1 / 2, TOP + 3.3) for x in (13, 24)]; stack(p, q * 18.5, 9.6, TOP + 1.2, 3.4)
            for x in (6.4, 14.4, 22.4, 30.6): pipe(p, (q * x, -.3, TOP - .3), (q * x, -.3, .1))
        # the middle stands forward a little and goes up another storey, to a clock that stopped
        T = 14.6; hs = [(x - .7, x + .7, 6.4, 8.9) for x in (-3.6, 0, 3.6)]; us = [(x - .5, x + .5, 11., 12.6) for x in (-3.8, 3.8)]
        wall(p, "x", -.6, -HALL, HALL, HI + .1, T, hs + us, OUT, (("TileWhite", 4.6), ("Brick", 99)), sh=.9); [window(p, "x", -.6, h, "pane") for h in hs]; [window(p, "x", -.6, h, "dark") for h in us]; [dressing(p, -.6, h) for h in hs + us]
        wall(p, "x", C1, -HALL, HALL, TOP, T, [], (("Dark", 99),), OUT)
        for q in (-1, 1): wall(p, "y", q * HALL, -.8, C1, TOP, T, [], (OUT if q < 0 else (("Dark", 99),)), ((("Dark", 99),) if q < 0 else OUT)); wall(p, "y", q * HALL, -.8, 0, 0, TOP, [], OUT if q < 0 else BROWN, BROWN if q < 0 else OUT); [p.box((q * (HALL - .02), -.72, .5 + 1.1 * i), (.7 if i % 2 else .5, .3, .52), "Stone", bev=.03) for i in range(13)]
        p.box((0, -.86, T), (12.8, .7, .5), "Stone", bev=.05); p.face([(-6.4, -.9, T + .2), (6.4, -.9, T + .2), (0, -.9, T + 3.4)], "Brick", .8, out=(0, 5, T), both=False); [p.beam((q * 6.7, -1.0, T + .25), (0, -1.0, T + 3.6), .5, "Stone", .34) for q in (-1, 1)]; roof(p, -HALL, HALL, -.8, C1, T + .2, 3.2)
        p.tube([(1.05 * cos(2 * pi * i / 32), -1.0, T + 1.35 + 1.05 * sin(2 * pi * i / 32)) for i in range(33)], .09, "Stone", 8); p.face([(cos(2 * pi * i / 32), -.96, T + 1.35 + sin(2 * pi * i / 32)) for i in range(32)], "Paper", 1.6, out=(0, 3, T + 1.35), both=False)
        [p.beam((.74 * sin(pi * i / 6), -1.0, T + 1.35 + .74 * cos(pi * i / 6)), (.9 * sin(pi * i / 6), -1.0, T + 1.35 + .9 * cos(pi * i / 6)), .05, "Iron") for i in range(12)]; p.beam((0, -1.03, T + 1.35), (.45, -1.03, T + 1.7), .07, "Iron"); p.beam((0, -1.04, T + 1.35), (-.2, -1.04, T + 2.15), .045, "Iron")
        k.turned(p, lambda: k.board(p, 10.6, (("LOWER DELVE INFIRMARY", .58), ("SUPPORTED BY VOLUNTARY CONTRIBUTIONS", .2)), "Slate"), 0, (0, -.9, 9.75))
    @piece
    def In_Hall(p):
        """The entrance hall, 12 m by 10 and two storeys high, and the porch."""
        r = p.rnd; dr = [(-1.4, 1.4, F, 3.3)]; ws = [(q * 3.8 - .6, q * 3.8 + .6, 1.3, 3.6) for q in (-1, 1)]; wall(p, "x", -.6, -HALL, HALL, 0, HI + .1, dr + ws, OUT, IN); [window(p, "x", -.6, h) for h in ws]; [dressing(p, -.6, h) for h in ws]; leaves(p, "x", -.6, -1.4, 1.4, 3.1, (84, 60))
        side = [(4.0, 6.0, F, 3.0)]
        for q in (-1, 1): wall(p, "y", q * HALL, 0, C0, 0, TOP + .1, side, IN[:1] + (("TileWhite", 5), ("Brick", 99)), IN[:1] + (("TileWhite", 5), ("Brick", 99)))
        wall(p, "x", C0, -HALL, HALL, 0, TOP + .1, [(-2.2, 2.2, F, 3.6)], IN[:1] + (("TileWhite", 5), ("Brick", 99)), IN); flat(p, -HALL, HALL, -.8, C0, F, "TileFloor", .9); ceiling(p, -HALL, HALL, -.6, C0, TOP)
        for q in (-1, 1): p.box((q * HALL - q * .25, 5, 5.25), (.1, 10, .14), "TileGreen", bev=.02); leaves(p, "y", q * HALL, 4.0, 6.0, 2.8) if q > 0 else None
        p.box((0, C0 - .24, 3.8), (4.9, .16, .4), "Stone", bev=.03)
        for q in (-1, 1): p.box((q * 2.38, C0 - .24, 1.9), (.36, .18, 3.5), "Stone", bev=.02)
        for q, s in ((-1, "MEN"), (1, "WOMEN")): k.turned(p, lambda: k.board(p, 1.5, ((s, .2),), "Walnut"), -90 * q, (q * (HALL - .28), 5, 3.4))
        for x in (-2.6, 2.6): p.lathe((x, -2.6, .16), [(.34, 0), (.34, .3), (.24, .4), (.22, 3.1), (.32, 3.25), (.36, 3.4)], "Stone", 18)
        p.box((0, -1.8, .08), (7, 2.2, .16), "Stone", bev=.03); p.box((0, -3.05, .0), (7.4, .5, .16), "Stone", bev=.03); p.box((0, -1.75, 3.72), (6.6, 2.3, .4), "Stone", bev=.05); p.box((0, -1.75, 3.98), (6.2, 2.0, .14), "Plate", bev=.02, shade=.6)
    def ward(p, q):
        """One long ward, 25 m by 10, windows down one side."""
        r = p.rnd; a, b = sorted((q * HALL, q * WING)); xs = [q * x for x in FRONT]; ws = [WIN(x) for x in xs]; wall(p, "x", 0, a, b, 0, HI + .1, ws); [window(p, "x", 0, h, "boarded" if (i + q) % 5 == 3 else "pane") for i, h in enumerate(ws)]; [dressing(p, 0, h) for h in ws]
        d = q * 26.; wall(p, "x", C0, a, b, 0, HI + .1, [(d - 1, d + 1, F, 3.0)], IN, IN); leaves(p, "x", C0, d - 1, d + 1, 2.8, (72, 86)); hs = [(y - .6, y + .6, 1.3, 4.1) for y in (2.6, 7.2)]; wall(p, "y", q * WING, 0, C0, 0, HI + .1, hs, *((IN, OUT) if q > 0 else (OUT, IN))); [window(p, "y", q * WING, h) for h in hs]
        flat(p, a, b, 0, C0, F, "Planks", .75); ceiling(p, a, b, 0, C0)
        for x in (12, 18.5, 25): p.lathe((q * x, 5, F), [(.16, 0), (.16, .2), (.09, .26), (.08, 4.0), (.2, 4.35), (.2, 4.44)], "Iron", 12)
        x = q * 15.2; p.box((x, 5, F + .8), (1.5, .9, 1.6), "TileGreen", bev=.02); p.box((x, 5, F + 1.65), (1.7, 1.1, .1), "Stone", bev=.02); [p.box((x, 5 + e * .46, F + .5), (.8, .06, .7), "Dark", shade=.2) for e in (-1, 1)]; p.box((x, 5, F + 3.0), (.8, .6, 2.8), "TileGreen", bev=.02, shade=.8)     # the stove, in the middle, as they had it
        pipe(p, (a + .2, C0 - .3, 3.9), (b - .2, C0 - .3, 3.9))
    @piece
    def In_Ward_L(p): ward(p, -1)
    @piece
    def In_Ward_R(p): ward(p, 1)
    @piece
    def In_Corridor(p):
        """62 m from end to end, green and white, with a door to the yard at each end."""
        doors = [(-26.8, -24.8, F, 3.0), (-15, -13, F, 3.0), (-1.6, 1.6, F, 3.3), (13, 15, F, 3.0), (24.8, 26.8, F, 3.0)]; wall(p, "x", C1, -WING, WING, 0, HI + .1, doors, IN, IN)
        for q in (-1, 1): h = [(C0 + .9, C1 - .9, F, 2.9)]; wall(p, "y", q * WING, C0, C1, 0, HI + .1, h, *((IN, OUT) if q > 0 else (OUT, IN))); p.box((q * (WING + .8), (C0 + C1) / 2, .02), (1.2, 2.4, .2), "Stone", bev=.03)
        flat(p, -WING, WING, C0, C1, F, "TileFloor", .85); ceiling(p, -WING, WING, C0, C1); [pipe(p, (-30.6, C1 - .3, z), (30.6, C1 - .3, z)) for z in (3.75, 3.95)]
        for x, s in ((-25.8, "BATHS"), (-14, "DISPENSARY"), (0, "THEATRE  -  SILENCE"), (14, "SURGEONS"), (25.8, "ISOLATION")): k.turned(p, lambda: k.board(p, 2.2, ((s, .17),), "Walnut"), 0, (x, C1 - .27, 3.5))
        leaves(p, "x", C1, -1.6, 1.6, 3.1, (66, 84)); leaves(p, "x", C1, -15, -13, 2.8, (88, 40))
    @piece
    def In_Theatre(p):
        """The operating theatre. Students stood on five steps in a horseshoe, behind rails, and looked down. The light came through the roof, and so has something else."""
        r = p.rnd; a, y1, T = 8., 27.8, 8.8; tall = (("TileGreen", 1.45), ("TileWhite", 5.2), ("Brick", 99)); wall(p, "y", -a, C1, y1, 0, T, [], OUT, tall); wall(p, "y", a, C1, y1, 0, T, [], tall, OUT); wall(p, "x", y1, -a, a, 0, T, [], tall, OUT); wall(p, "x", C1 + .02, -a, a, HI, T, [], None, tall)
        flat(p, -a, a, C1, y1, F, "TileFloor", 1.0); n, st, rise, R0 = 40, 5, .34, 3.6
        ang = lambda i: -pi * .10 + pi * 1.20 * i / n
        gap = lambda i: i in (4, 5, 19, 20, 34, 35)     # the three ways up between them
        def rim(R, i):  # out to the walls on the last step
            t = ang(i); x, y = cos(t), sin(t)
            if R > 90: R = min((a - .2) / max(abs(x), 1e-6), (y1 - .2 - EYE) / y if y > 1e-6 else 99, (EYE - C1 - .2) / -y if y < -1e-6 else 99)
            return V((R * x, EYE + R * y, 0))
        for s in range(st):
            z = F + rise * (s + 1); r0, r1 = R0 + .82 * s, R0 + .82 * (s + 1) if s < st - 1 else 99.
            for i in range(n):
                A, B, C, D = rim(r0, i), rim(r0, i + 1), rim(r1, i + 1), rim(r1, i); up = lambda q, h: V((q.x, q.y, h)); m = (A + B) / 2; sh = r.uniform(.6, .85)
                p.face([up(A, z), up(B, z), up(C, z), up(D, z)], "Planks", sh, out=(m.x, m.y, z - 5), both=False); p.face([up(A, z - rise), up(B, z - rise), up(B, z), up(A, z)], "Panel", sh * .7, out=up((C + D) / 2, z - rise / 2), both=False)
                if gap(i): c = (A + B) / 2; d = (c - V((0, EYE, 0))).normalized(); p.box(up(c - d * .16, z - rise * .75), (.32, (A - B).length, rise * .5), "Planks", (0, 0, math.degrees(math.atan2(d.y, d.x))), .008, shade=.8)
                else:
                    p.tube([up(A, z + .92), up(B, z + .92)], .035, "Panel", 8, .9, cap=False)
                    if i % 2 == 0: p.tube([up(A, z), up(A, z + .92)], .022, "Iron", 6)
            for i in (0, n): A, D = rim(r0, i), rim(r1, i); m = rim(r0, 1 if i == 0 else n - 1); p.face([(A.x, A.y, F), (D.x, D.y, F), (D.x, D.y, z), (A.x, A.y, z)], "Panel", .5, out=(m.x, m.y, z), both=False)
        # the roof, and the lantern in it
        w = 3.; flat(p, -a, a, C1, y1, T, "Brick", .55, False, [(-w, w, EYE - w, EYE + w)]); flat(p, -a - .5, a + .5, C1, y1 + .5, T + .3, "Plate", .5, True, [(-w, w, EYE - w, EYE + w)])
        for q in (-1, 1): p.box((q * (w + .1), EYE, T + .35), (.2, 2 * w + .4, .9), "Planks", bev=.02, shade=.6); p.box((0, EYE + q * (w + .1), T + .35), (2 * w + .4, .2, .9), "Planks", bev=.02, shade=.6); p.box((q * (a + .3), (C1 + y1) / 2, T + .1), (.5, y1 - C1, .5), "Stone", bev=.04)
        p.box((0, y1 + .3, T + .1), (2 * a + 1, .5, .5), "Stone", bev=.04); tip = V((0, EYE, T + 3.6)); C = [V((x * w, EYE + y * w, T + .8)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4):
            A, B = C[i], C[(i + 1) % 4]; p.beam(A, tip, .1, "Iron"); p.beam(A, B, .1, "Iron")
            for j in range(4):
                g = lambda u, v: A.lerp(B, u).lerp(tip, v) if v < 1 else tip; u0, u1 = j / 4, (j + 1) / 4; p.beam(g(u0, 0), g(u0, .98), .05, "Iron")
                for v in range(3):
                    v0, v1 = v / 3, (v + 1) / 3
                    if r.random() < .45: continue
                    p.face([g(u0, v0), g(u1, v0), g(u1, v1), g(u0, v1)][:4 if v1 < 1 else 3], "Pane", .7, both=True)
        k.turned(p, lambda: k.board(p, 5.4, (("MISERATIONE  NON  MERCEDE", .24),), "Walnut"), 0, (0, y1 - .3, 4.6))
    def side(p, x0, x1, y1, back, windows, floor="TileFloor", stair=None, skin=IN, h=HI):
        """A room behind the corridor. Its front wall is the corridor's. back: door in the far wall."""
        L = x0 < 0; ws = [(x - .65, x + .65, 1.3, 3.6) for x in windows]; wall(p, "x", y1, x0, x1, 0, h + .1, back + ws, skin, OUT); [window(p, "x", y1, w) for w in ws]; flat(p, x0, x1, C1, y1, F, floor, .85, holes=[stair] if stair else ()); ceiling(p, x0, x1, C1, y1, h)
    @piece
    def In_Dispensary(p):
        side(p, -20, -8, 22, [(-10.6, -9.0, F, 2.7)], (-17.5, -14.2)); r = p.rnd; flat(p, -20.2, -7.8, C1, 22.4, HI + .3, "Plate", .5); p.box((-14, 22.3, HI + .1), (12.4, .5, .5), "Stone", bev=.04); wall(p, "y", -8.1, C1, 22, 0, HI, [], IN, None, .1); wall(p, "y", -20, C1, 22, 0, HI + .1, [], IN, IN)
        # the counter, with a hatch at one end, and a wall of drawers and bottles behind it
        p.box((-15.2, 17.4, F + .52), (7.2, .6, 1.04), "Walnut", bev=.01); p.box((-15.2, 17.4, F + 1.07), (7.4, .74, .06), "Stone", bev=.015); [p.box((x, 17.08, F + .52), (1.5, .03, .8), "Panel", bev=.02) for x in (-17.8, -16.1, -14.4, -12.7)]
    @piece
    def In_Surgery(p):
        """Where the surgeons washed and dressed, and the stair down to the mortuary."""
        x0, x1, y0, y1 = STAIR; side(p, 8, 20, 22, [(9.0, 10.6, F, 2.7)], (13.6, 16.2), stair=STAIR); flat(p, 7.8, 20.2, C1, 22.4, HI + .3, "Plate", .5); p.box((14, 22.3, HI + .1), (12.4, .5, .5), "Stone", bev=.04); wall(p, "y", 8.1, C1, 22, 0, HI, [], None, IN, .1); wall(p, "y", 20, C1, 22, 0, HI + .1, [], IN, IN)
        steps(p, x0, x1, y0, y1, F, DEEP); wall(p, "y", x0 - .06, y0, y1, DEEP - .4, F - .01, [], None, BROWN, .12, DEEP); wall(p, "y", x1 + .06, y0, y1, DEEP - .4, F - .01, [], BROWN, None, .12, DEEP); wall(p, "x", y0 - .06, x0, x1, DEEP - .4, F - .01, [], None, BROWN, .12, DEEP); p.box((19.9, 18.7, F - .02), (.2, 6.8, .06), "Stone", bev=.005)
        [p.tube([(x0 - .1, y, F), (x0 - .1, y, F + .98)], .02, "Iron", 7) for y in (15.5, 17, 18.5, 20, 21.6)]; [p.tube([(x0 - .1, 15.5, F + z), (x0 - .1, 21.7, F + z)], .024, "Iron", 7) for z in (.5, .98)]; k.turned(p, lambda: k.board(p, 1.5, (("MORTUARY", .17),), "Walnut"), 0, (19, 21.74, 2.5))
        for x in (9.6, 11.2, 12.8): p.box((x + 2.2, 21.4, F + .86), (.8, .6, .22), "Enamel", bev=.05); p.box((x + 2.2, 21.4, F + .97), (.6, .4, .02), "Dark", shade=.4); p.tube([(x + 2.2, 21.7, F + 1.1), (x + 2.2, 21.5, F + 1.2), (x + 2.2, 21.4, F + 1.12)], .02, "OldBrass", 7); p.tube([(x + 2.2, 21.5, F), (x + 2.2, 21.5, F + .8)], .05, "Iron", 8)
    @piece
    def In_Baths(p):
        """The bath house, all of it green."""
        g = (("TileGreen", 3.), ("TileWhite", 99)); x0, x1, y1 = -WING, -20., 31.6; side(p, x0, x1, y1, [(-26.6, -25, F, 2.7)], (-29, -22.6), skin=g); hs = [(y - .65, y + .65, 1.3, 3.6) for y in (17, 21.4, 25.8, 29.6)]; wall(p, "y", x0, C1, y1, 0, HI + .1, hs, OUT, g); [window(p, "y", x0, h, q) for h, q in zip(hs, ("pane", "boarded", "pane", "pane"))]
        h2 = [(y - .65, y + .65, 1.3, 3.6) for y in (24.4, 28.8)]; wall(p, "y", x1, 22, y1, 0, HI + .1, h2, g, OUT); [window(p, "y", x1, h) for h in h2]; roof(p, x0, x1, C1 + .5, y1, HI + .1, 3.); [pipe(p, (x, C1 + .4, 3.9), (x, y1 - .4, 3.9)) for x in (x0 + .4, x1 - .4)]; vent(p, -25.5, 23, HI + 2.9)
        p.box((-25.5, 21.5, F + .5), (.16, 11, 1.0), "TileWhite", bev=.02)
    @piece
    def In_Isolation(p):
        """The ward they shut. The glass partitions went up in a hurry."""
        x0, x1, y1 = 20., WING, 31.6; side(p, x0, x1, y1, [(25, 26.6, F, 2.7)], (22.4, 29), floor="Planks"); hs = [(y - .65, y + .65, 1.3, 3.6) for y in (17, 21.4, 25.8, 29.6)]; wall(p, "y", x1, C1, y1, 0, HI + .1, hs, IN, OUT); [window(p, "y", x1, h, "boarded") for h in hs]
        h2 = [(y - .65, y + .65, 1.3, 3.6) for y in (24.4, 28.8)]; wall(p, "y", x0, 22, y1, 0, HI + .1, h2, OUT, IN); [window(p, "y", x0, h, q) for h, q in zip(h2, ("pane", "boarded"))]; roof(p, x0, x1, C1 + .5, y1, HI + .1, 3.); vent(p, 25.5, 23, HI + 2.9)
        for y in (18.4, 22.8, 27.2):
            for a, b in ((x0 + .2, 23.9), (27.1, x1 - .2)):
                p.box(((a + b) / 2, y, F + .45), (b - a, .07, .9), "Planks", bev=.006, shade=.7); [p.box((a + (b - a) * i / 4, y, F + 1.4), (.06, .06, 2.8), "Planks", bev=.006, shade=.7) for i in range(5)]; p.box(((a + b) / 2, y, F + 2.8), (b - a, .07, .08), "Planks", bev=.006, shade=.7)
                for i in range(4):
                    if p.rnd.random() < .7: u, v = a + (b - a) * i / 4, a + (b - a) * (i + 1) / 4; p.face([(u, y, F + .9), (v, y, F + .9), (v, y, F + 2.8), (u, y, F + 2.8)], "Pane", .7, both=True)
    @piece
    def In_Mortuary(p):
        """Under the yard: 12 m by 9.6, cold, with a stair down from the surgeons' room and another up to where the hearse waited."""
        x0, x1, y0, y1 = 8., 20., 22., 31.6; B, C = DEEP, -.3; s, e = STAIR, AREA; wall(p, "x", y0, x0, x1, B - .1, C, [(s[0], s[1], B, C - .1)], None, IN, .4, B); wall(p, "x", y1, x0, x1, B - .1, C, [(e[0], e[1], B, B + 2.4), (9.0, 10.4, B, B + 2.2)], IN, BROWN, .4, B); wall(p, "y", x0, y0, y1, B - .1, C, [], None, IN, .4, B); wall(p, "y", x1, y0, y1, B - .1, C, [], IN, None, .4, B)
        flat(p, x0, x1, y0 - .3, y1 + .3, B, "TileFloor", .8); ceiling(p, x0, x1, y0, y1, C, False); [p.box((x, 26.8, C - .1), (.2, 9.6, .22), "Iron", bev=.006, shade=.7) for x in (11, 14, 17)]; [p.lathe((x, 26.8, B), [(.2, 0), (.2, .15), (.12, .2), (.11, 2.6), (.24, 2.95)], "Iron", 12) for x in (11, 17)]
        p.box((14, 26.8, B + .004), (.3, 7, .01), "Iron", bev=.001)
        steps(p, e[0], e[1], e[2], e[3], B, 0.); [wall(p, "y", x, e[2], e[3], B - .4, .02, [], *q, .12, B) for x, q in ((e[0] - .06, (None, BROWN)), (e[1] + .06, (BROWN, None)))]
        for x in (e[0] - .15, e[1] + .15): [p.tube([(x, y, 0), (x, y, 1.0)], .022, "Iron", 7) for y in (31.8, 33.4, 35, 36.6, 38.2)]; [p.tube([(x, 31.8, z), (x, 38.2, z)], .024, "Iron", 7) for z in (.5, 1.0)]
        [p.tube([(e[0] - .15, 31.75, z), (e[1] + .15, 31.75, z)], .024, "Iron", 7) for z in (.5, 1.0)]

    # ---------------------------------------------------------------- growth
    def grown(name, ropes, vox=.06, blobs=(), guts=()):
        def make(p):
            r = p.rnd
            for a, b, r0, r1, sag in ropes(r): k.strand(p, a, b, r0, r1, sag, r, .5, .4, 3)
            for c, q in blobs: k.blob(p, c, q)
            for i, g in enumerate(guts): k.guts(p, *g[:4], k.random.Random(i + 40), *g[4:])
        make.__name__ = name; piece(make); k.MELT[name] = (vox, .45)
    def theatre(r):
        out = []
        for i in range(6): a = 2 * pi * i / 6 + r.uniform(-.2, .2); out.append(((r.uniform(-1, 1), EYE + r.uniform(-1, 1), 10.8), (.42 * cos(a), EYE + 1.0 * sin(a), F + .82 + r.uniform(-.1, .2)), r.uniform(.14, .34), r.uniform(.03, .07), r.uniform(.2, .9)))
        for i in range(8): a = r.uniform(0, 2 * pi); out.append(((r.uniform(-2, 2), EYE + r.uniform(-2, 2), 9.4), (7.7 * cos(a), min(27.4, max(14.1, EYE + 9 * sin(a))), r.uniform(4, 7.5)), r.uniform(.08, .2), .03, r.uniform(.1, .7)))
        for i in range(7): a = r.uniform(0, 2 * pi); out.append(((.5 * cos(a), EYE + .8 * sin(a), F + .85), (3.0 * cos(a), EYE + 3.0 * sin(a), F + .03), .09, .03, .5))
        return out
    grown("In_Growth_Theatre", theatre, blobs=[((.2, EYE, 5.6), .7), ((-.4, EYE + .3, 7.4), .9), ((.5, EYE - .4, 4.0), .45), ((0, EYE, 1.35), .5)], guts=[((.05, EYE - .1, F + .98), .42, .055, 5), ((.1, EYE - .2, 6.2), .8, .08, 4, 1.5), ((-.5, EYE - .3, 2.7), .45, .05, 3, .8), ((.75, EYE - .5, F + .04), .5, .06, 3)])
    def isolation(r):
        out = []
        for i in range(12): x, y = r.uniform(26.5, 30.5), r.uniform(20, 31); out.append(((x, y, F), (r.uniform(24, 30.7), min(31.3, y + r.uniform(-2, 3)), r.uniform(2.4, 4.5)), r.uniform(.08, .26), .05, r.uniform(.1, .5)))
        for i in range(6): y = r.uniform(23, 31); out.append(((30.6, y, r.uniform(1, 3)), (r.uniform(20.4, 24), y + r.uniform(-2, .3), 4.45), .14, .04, .5))
        return out
    grown("In_Growth_Isolation", isolation, blobs=[((29.8, 30.4, .6), 1.0), ((30.2, 26, 1.6), .6), ((28.6, 30.9, 2.4), .7)], guts=[((28.4, 29.2, F + .04), .8, .08, 5), ((27.2, 28.8, 4.3), 1.0, .07, 4, 1.2), ((29.6, 25.0, 4.3), .7, .06, 3, 1.0)])
    @piece
    def In_Sacs(p):
        """Ichor sacs over the operating table and in the corner of the shut ward. Same origin as the building."""
        r = p.rnd
        for c, n, s, q in (((0, EYE, 6.6), 7, .9, .34), ((-.3, EYE + .2, 4.4), 5, .7, .24), ((29.4, 30.2, 2.4), 8, 1.0, .32), ((30.2, 25.6, 3.0), 4, .6, .22)):
            for _ in range(n): k.sac(p, (c[0] + r.uniform(-s, s), min(31.1, c[1] + r.uniform(-s, s)), c[2] + r.uniform(-s, s)), q * r.uniform(.4, 1.1))

    # ---------------------------------------------------------------- what stands in it
    def wheel(p, at, R, way="x", w=.05):
        x, y, z = at; f = (lambda a, R: (x, y + R * cos(a), z + R * sin(a))) if way == "x" else (lambda a, R: (x + R * cos(a), y, z + R * sin(a))); n = 20 if R > .2 else 10; p.tube([f(2 * pi * i / n, R) for i in range(n + 1)], w / 2, "Iron", 7, cap=False)
        if R > .2: [p.tube([(x, y, z), f(2 * pi * i / 10, R)], .012 if R < .5 else .025, "Iron" if R < .5 else "Planks", 5) for i in range(10)]
        p.tube([(x - .05, y, z), (x + .05, y, z)] if way == "x" else [(x, y - .05, z), (x, y + .05, z)], .04, "Iron", 8)
    def sheet(p, x0, x1, y0, y1, z, drop, mat="Canvas", bump=None):
        """A cloth over something, hanging at its sides."""
        r = p.rnd; ph = r.uniform(0, 50); nx, ny = 12, 22; g = {}
        for i in range(nx + 1):
            for j in range(ny + 1):
                u, v = i / nx * 2 - 1, j / ny * 2 - 1; over = max(0, abs(u) - .7) / .3; x = (x0 + x1) / 2 + (x1 - x0) / 2 * (min(abs(u), .7) / .7) * (1 if u > 0 else -1) + (1 if u > 0 else -1) * .05 * over * (1 + sin(j * 1.7 + ph)); y = (y0 + y1) / 2 + (y1 - y0) / 2 * v
                g[i, j] = V((x, y, z + ((bump(u / .7, v) if abs(u) < .7 else 0) if bump else 0) + .015 * N(V((i * .6, j * .6, ph))) - drop * over * (.8 + .25 * N(V((j * .5, ph, 0)))))) 
        for i in range(nx):
            for j in range(ny): p.face([g[i, j], g[i + 1, j], g[i + 1, j + 1], g[i, j + 1]], mat, .85, True)
    BODY = lambda u, v: max(0, 1 - u * u) ** .5 * (.09 + .13 * math.exp(-((v + .80) / .12) ** 2) + .12 * math.exp(-((v + .36) / .26) ** 2) + .06 * math.exp(-((v - .25) / .4) ** 2) + .11 * math.exp(-((v - .88) / .07) ** 2))
    @piece
    def In_Table(p):
        """The operating table: scrubbed wood with gutters, straps, and a box of sawdust under it."""
        for x in (-.32, .32): [p.box((x, y, .42), (.09, .09, .84), "Planks", bev=.01, shade=.7) for y in (-.8, .8)]
        p.box((0, 0, .86), (.8, 2.1, .08), "Planks", bev=.015, shade=.55); [p.box((x, 0, .92), (.05, 2.1, .06), "Planks", bev=.01, shade=.5) for x in (-.38, .38)]; p.box((0, -.9, .96), (.5, .26, .12), "Planks", (12, 0, 0), .02, shade=.6)
        [p.box((0, y, .93), (.84, .09, .03), "GunWood", (0, 0, a), .006, shade=.5) for y, a in ((-.35, 4), (.45, -6))]; p.box((.1, .1, .14), (.6, .8, .24), "Planks", bev=.01, shade=.6); p.box((.1, .1, .25), (.54, .74, .03), "Earth", bev=.01)
    @piece
    def In_Lamp(p):
        """A ring of gas jets on a long pipe, over the table. Hangs from z = 0; the ring is 4 m down."""
        p.tube([(0, 0, 0), (0, 0, -3.7)], .03, "OldBrass", 9); p.tube([(.62 * cos(2 * pi * i / 28), .62 * sin(2 * pi * i / 28), -4) for i in range(29)], .028, "OldBrass", 8, cap=False)
        for i in range(8): a = pi * i / 4; c, s = cos(a), sin(a); p.tube([(0, 0, -3.65), (.62 * c, .62 * s, -4)], .014, "OldBrass", 6) if i % 2 == 0 else None; p.lathe((.62 * c, .62 * s, -4.2), [(.02, 0), (.055, .05), (.05, .14), (.02, .18)], "Lamp" if i in (0, 1, 3, 6) else "Glass", 9)
        p.lathe((0, 0, -3.82), [(.75, 0), (.4, .12), (.06, .2), (.03, .2)], "Plate", 24, .8)
    @piece
    def In_Trolley(p):
        """A surgeon's instruments, laid out in order."""
        for x in (-.4, .4): [(p.tube([(x, y, .08), (x, y, .95)], .015, "Bright", 7), wheel(p, (x, y, .05), .045, w=.03)) for y in (-.24, .24)]
        [p.box((0, 0, z), (.86, .54, .02), "Bright", bev=.004) for z in (.35, .86)]; r = p.rnd
        for i in range(9): x = -.34 + i * .085; L = r.uniform(.12, .24); p.beam((x, -L / 2, .882), (x + r.uniform(-.01, .01), L / 2, .882), .012, "Bright"); p.beam((x, L / 2 - .07, .884), (x, L / 2 + .02, .884), .02, "Walnut")
        p.beam((-.36, .19, .89), (.05, .2, .89), .012, "Bright", .06); p.box((.12, .2, .9), (.12, .05, .07), "Walnut", bev=.015); p.lathe((.28, -.02, .36), [(.13, 0), (.17, .1), (.18, .1), (.16, .02), (0, .02)], "Bright", 16); p.lathe((-.2, 0, .36), [(.05, 0), (.05, .14), (.02, .18), (.02, .21)], "Vial", 10)
    @piece
    def In_Cabinet(p):
        """A glazed medicine cabinet, 1.2 m wide."""
        r = p.rnd; p.box((0, .28, .4), (1.2, .5, .8), "Walnut", bev=.012); [p.box((x, .02, .42), (.52, .03, .62), "Panel", bev=.01) for x in (-.28, .28)]; [p.lathe((x, 0, .45), [(.02, -.02), (.02, .02)], "OldBrass", 8) for x in (-.06, .06)]
        p.box((0, .5, 1.45), (1.2, .04, 1.3), "Walnut", bev=.004, shade=.5); [p.box((x, .3, 1.45), (.05, .42, 1.3), "Walnut", bev=.005) for x in (-.575, 0, .575)]; p.box((0, .28, 2.13), (1.3, .54, .1), "Walnut", bev=.02)
        for z in (.82, 1.2, 1.58):
            p.box((0, .3, z), (1.14, .4, .025), "Walnut", bev=.003)
            for i in range(11):
                if r.random() < .8: h, w = r.uniform(.1, .24), r.uniform(.028, .045); p.lathe((-.51 + i * .102, .3 + r.uniform(-.08, .1), z + .014), [(w, 0), (w, h * .7), (.014, h * .85), (.016, h)], r.choice(("Glass", "Glass", "Vial", "TileGreen", "TileWhite")), 9)
        [p.face([(a, .09, .84), (b, .09, .84), (b, .09, 2.06), (a, .09, 2.06)], "Pane", .7, both=True) for a, b in ((-.55, -.03),)]
    @piece
    def In_Specimens(p):
        """What the surgeons kept: jars, each with something in it, and the ichor in some still bright. 2.2 m of shelves."""
        r = p.rnd; [p.box((x, .22, 1.1), (.05, .42, 2.2), "Walnut", bev=.006) for x in (-1.08, 0, 1.08)]; p.box((0, .42, 1.1), (2.2, .03, 2.2), "Walnut", bev=.004, shade=.5); p.box((0, .22, 2.22), (2.3, .5, .08), "Walnut", bev=.02)
        for z in (.12, .62, 1.12, 1.66):
            p.box((0, .22, z), (2.16, .4, .03), "Walnut", bev=.004); x = -.96
            while x < 1.0:
                w = r.uniform(.055, .12); h = w * r.uniform(2.2, 3.4)
                if abs(x) > w + .03 and r.random() < .85: q = r.random(); p.lathe((x, .2, z + .016), [(w, 0), (w, h), (w * .8, h * 1.05)], "Vial" if q < .3 else "Pane", 14); p.lathe((x, .2, z + .016 + h * 1.05), [(w * .9, 0), (w * .9, .02), (0, .025)], "Dark", 12); (k.blob(p, (x, .2, z + h * .5), w * .8) if q > .45 else None)
                x += w * 2 + .05
    @piece
    def In_Locker(p):
        """What stood by each bed, and everything they came in with."""
        p.box((0, 0, .38), (.42, .4, .72), "Planks", bev=.01, shade=.7); p.box((0, -.21, .3), (.34, .02, .44), "Panel", bev=.008); p.box((0, -.21, .62), (.34, .02, .12), "Panel", bev=.008); p.box((0, 0, .76), (.48, .46, .04), "Planks", bev=.01); p.lathe((-.1, .05, .78), [(.035, 0), (.04, .11), (.035, .11), (.03, .01)], "Plate", 10); p.box((.1, 0, .80), (.12, .17, .03), "GunWood", (0, 0, 18), .004)
    @piece
    def In_Screen(p):
        """A folding screen, three leaves of cloth."""
        r = p.rnd; q = [(-.95, .12), (-.32, -.12), (.32, .14), (.95, -.1)]
        for x, y in q: p.box((x, y, .9), (.035, .035, 1.8), "Planks", bev=.005)
        for (a, b), (c, d) in zip(q, q[1:]): [p.beam((a, b, z), (c, d, z), .03, "Planks") for z in (.2, 1.76)]; g = [[V((a + (c - a) * i / 6, b + (d - b) * i / 6 + .02 * sin(i * 2.1 + a), .22 + 1.52 * j / 4)) for j in range(5)] for i in range(7)]; [p.face([g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]], "Canvas", r.uniform(.75, .95), True) for i in range(6) for j in range(4)]
    @piece
    def In_Bath(p):
        """An iron bath with a board lid, and a hole in the lid for the head."""
        n, m = 26, 7; ring = lambda s, z, o=0.: [V((.36 * s * cos(2 * pi * i / n), .84 * s * sin(2 * pi * i / n) + o, z)) for i in range(n)]
        prof = [(.62, .16), (.85, .24), (.97, .42), (1.0, .60), (1.09, .62), (1.09, .64), (.95, .62), (.90, .42), (.72, .26), (.3, .22)]; R = [ring(s, z) for s, z in prof]
        for a, b in zip(R, R[1:]): [p.face([a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]], "Enamel" if a is not R[0] else "Plate", .9, True, both=True) for i in range(n)]
        p.face(R[-1], "Dark", .4, out=(0, 0, 0), both=False); [p.box((x, y, .1), (.07, .07, .2), "Iron", bev=.01) for x in (-.2, .2) for y in (-.5, .5)]; p.tube([(0, .98, 0), (0, .98, .95), (0, .8, .95), (0, .78, .86)], .02, "OldBrass", 8); [p.box((0, -.1 + i * .22, .665), (.8, .2, .03), "Planks", (0, p.rnd.uniform(-1, 1), 0), .005, shade=.7) for i in range(4)]
    @piece
    def In_Drawers(p):
        """Nine long drawers. One is out."""
        w, h = .86, .74; p.box((0, 1.15, 1.18), (2.8, 2.1, 2.36), "Plate", bev=.02, shade=.55)
        for i in range(3):
            for j in range(3):
                x, z = (i - 1) * .9, .42 + j * .77; o = .0 if (i, j) != (1, 1) else 1
                if o: p.box((x, .09, z), (w - .04, .03, h - .06), "Dark", shade=.2); p.box((x, -.72, z - .24), (w - .12, 1.6, .05), "Plate", bev=.01); p.box((x, -1.54, z), (w, .06, h - .04), "Plate", bev=.015, shade=.8); sheet(p, x - .27, x + .27, -1.45, .02, z - .15, .06, bump=BODY)
                else: p.box((x, .07, z), (w, .08, h - .04), "Plate", bev=.015, shade=p.rnd.uniform(.6, .95))
                y = -1.58 if o else .02; p.tube([(x - .14, y, z), (x - .14, y - .06, z), (x + .14, y - .06, z), (x + .14, y, z)], .014, "Iron", 7); p.box((x, y - .005, z + .2), (.2, .015, .1), "Paper", bev=.002)
    @piece
    def In_Slab(p):
        """A porcelain slab on a pedestal, with a drain."""
        p.box((0, 0, .4), (.4, .7, .8), "Enamel", bev=.04, shade=.8); p.box((0, 0, .84), (.86, 2.1, .1), "Enamel", bev=.04, shade=.95); [p.box((x, 0, .91), (.05, 2.1, .05), "Enamel", bev=.015) for x in (-.4, .4)]; [p.box((0, y, .91), (.8, .05, .05), "Enamel", bev=.015) for y in (-1.02, 1.02)]; p.box((0, 0, 1.0), (.03, .03, .01), "Iron", bev=.001)
    @piece
    def In_Body(p):
        """Somebody, under a sheet. Lies on z = 0."""
        sheet(p, -.32, .32, -.95, .95, .03, .16, bump=BODY)
    @piece
    def In_Stretcher(p):
        """A stretcher on wheels, left where it stopped."""
        for x in (-.3, .3): p.tube([(x, -1.15, .82), (x, 1.15, .82)], .02, "Iron", 8); [p.tube([(x, y, .2), (x, y, .82)], .016, "Iron", 7) for y in (-.7, .7)]; [wheel(p, (x, y, .14), .13, w=.03) for y in (-.7, .7)]
        [p.tube([(-.3, y, z), (.3, y, z)], .014, "Iron", 7) for y in (-.7, .7) for z in (.3, .82)]; sheet(p, -.3, .3, -.95, .95, .86, .22)
    @piece
    def In_Wheelchair(p):
        for x in (-.32, .32): wheel(p, (x, .1, .34), .33); wheel(p, (x * .8, -.5, .1), .1, w=.03); p.box((x, -.05, .74), (.05, .5, .04), "Walnut", bev=.01)
        p.box((0, 0, .48), (.54, .5, .04), "Walnut", bev=.01); p.box((0, .28, .84), (.54, .03, .72), "Canvas", (-12, 0, 0), .01, shade=.6); [p.box((x, .28, .82), (.04, .05, .84), "Walnut", (-12, 0, 0), .01) for x in (-.27, .27)]; p.box((0, -.46, .16), (.46, .22, .03), "Planks", (18, 0, 0), .006); p.beam((-.3, .1, .34), (.3, .1, .34), .03, "Iron")
    @piece
    def In_Desk(p):
        """The porter's desk in the hall, with a bell, a book and a rack of keys."""
        p.box((0, 0, .55), (3.4, .7, 1.1), "Walnut", bev=.015); p.box((0, 0, 1.13), (3.6, .86, .06), "Walnut", bev=.02); [p.box((x, -.36, .55), (.9, .03, .8), "Panel", bev=.02) for x in (-1.1, 0, 1.1)]; p.box((-.5, 0, 1.18), (.7, .46, .05), "Paper", (0, 0, 6), .01, shade=1.3); p.lathe((.6, -.1, 1.16), [(.07, 0), (.075, .02), (.06, .05), (.02, .075), (.012, .1)], "OldBrass", 14)
        k.turned(p, lambda: k.board(p, 1.6, (("ALL ACCIDENTS TO WAIT", .1),), "Slate"), 0, (0, -.40, .86)); p.lathe((1.35, .05, 1.16), [(.09, 0), (.02, .04), (.02, .3), (.05, .33)], "OldBrass", 12); p.lathe((1.35, .05, 1.48), [(.05, 0), (.08, .06), (.07, .16), (.03, .22)], "Lamp", 12)
    @piece
    def In_Ambulance(p):
        """A horse ambulance, its shafts on the ground: a black box on four wheels, open at the back (+Y)."""
        [wheel(p, (x, y, R), R, w=.08) for x in (-.82, .82) for y, R in ((-1.0, .45), (1.0, .56))]; [p.beam((-.82, y, z), (.82, y, z), .08, "Iron") for y, z in ((-1.0, .45), (1.0, .56))]; p.box((0, .1, .84), (1.5, 2.9, .1), "Planks", bev=.01, shade=.6)
        for q in (-1, 1): p.box((q * .73, .3, 1.6), (.05, 2.5, 1.45), "Walnut", bev=.01, shade=.35); p.box((q * .765, .3, 1.75), (.012, .62, .16), "Paper", bev=.002, shade=1.8); p.box((q * .765, .3, 1.75), (.013, .16, .62), "Paper", bev=.002, shade=1.8); k.turned(p, lambda: p.box((q * .34, 0, 1.6), (.68, .04, 1.4), "Walnut", bev=.01, shade=.4), q * -112, (q * .74, 1.56, 0))
        p.box((0, -.94, 1.6), (1.5, .05, 1.45), "Walnut", bev=.01, shade=.35); p.box((0, .2, 2.36), (1.7, 3.0, .08), "Walnut", bev=.03, shade=.4); p.box((0, -1.35, 1.2), (1.3, .5, .1), "GunWood", bev=.03); p.box((0, -1.6, .85), (1.4, .6, .05), "Planks", (-14, 0, 0), .01)
        [p.beam((q * .5, -1.5, .7), (q * .42, -4.2, .08), .07, "Planks") for q in (-1, 1)]; [p.lathe((q * .82, -1.0, 1.7), [(.05, 0), (.09, .05), (.09, .24), (.04, .32)], "OldBrass", 10) for q in (-1, 1)]; sheet(p, -.28, .28, -.7, 1.2, .98, .06)
    @piece
    def In_Gate(p):
        """The railings and gates across the forecourt: 24 m along X, a 4 m way through the middle."""
        for q in (-1, 1):
            p.box((q * 7, 0, .25), (9.6, .4, .5), "Stone", bev=.03); [p.tube([(q * (2.4 + i * .19), 0, .5), (q * (2.4 + i * .19), 0, 2.2)], .013, "Iron", 5) for i in range(1, 48)]; [p.beam((q * 2.2, 0, z), (q * 11.8, 0, z), .04, "Iron") for z in (.7, 2.0)]
            for x in (2.15, 11.9): p.box((q * x, 0, 1.4), (.62, .62, 2.8), "Brick", bev=.02); p.box((q * x, 0, 2.9), (.8, .8, .2), "Stone", bev=.04); p.lathe((q * x, 0, 3.0), [(.1, 0), (.26, .2), (.26, .32), (.1, .5), (0, .54)], "Stone", 14)
            k.turned(p, lambda: ([p.tube([(-q * (.1 + i * .17), 0, .15), (-q * (.1 + i * .17), 0, 2.1)], .013, "Iron", 5) for i in range(11)], [p.beam((-q * .05, 0, z), (-q * 1.8, 0, z), .045, "Iron") for z in (.2, 1.1, 1.95)]), -q * 98, (q * 1.8, .1, 0))
    def litter(p, n, kinds):
        r = p.rnd
        for _ in range(n):
            x, y, a = r.gauss(0, .75), r.gauss(0, .75), r.uniform(0, 360); q = r.choice(kinds); z = r.uniform(.004, .014)
            if q == "chart": k.loose(p, x, y, r, "ward", z=z * .5)
            if q == "bandage": pts = [(x, y, .01)]; [pts.append((pts[-1][0] + .09 * cos(a + i * .5 * sin(a)), pts[-1][1] + .09 * sin(a + i * .5 * sin(a)), .01)) for i in range(r.randint(4, 9))]; [p.beam(u, v, .05, "Canvas", .006, shade=.9) for u, v in zip(pts, pts[1:])]
            if q == "bottle": w = r.uniform(.025, .04); p.tube([(x, y, w), (x + .14 * cos(a), y + .14 * sin(a), w), (x + .19 * cos(a), y + .19 * sin(a), w)], [w, w, .012], r.choice(("Glass", "TileGreen", "Vial")), 9)
            if q == "tile": w = r.uniform(.04, .12); p.box((x, y, .012), (w, w * .6, .014), "TileWhite", (r.uniform(-8, 8), r.uniform(-8, 8), a), .002)
            if q == "tool": p.beam((x, y, .012), (x + .17 * cos(a), y + .17 * sin(a), .012), .014, "Bright")
    @piece
    def In_Litter_A(p): litter(p, 16, ("chart", "chart", "bandage", "bottle"))
    @piece
    def In_Litter_B(p): litter(p, 24, ("tile", "tile", "tile", "bottle", "chart"))
    @piece
    def In_Litter_C(p): litter(p, 14, ("bandage", "bandage", "tool", "tile", "bottle"))

    # ---------------------------------------------------------------- the ground, the cave and the way in
    @piece
    def In_Way(p):
        """The passage from the railway, wide enough for a stretcher and two men: 5.6 m along +Y, tiled. Floor at z = 0, front at y = 0."""
        n = 10; w, s = 1.3, 1.7; arc = [(-w, 0), (-w, 1.2)] + [(-cos(pi * i / n) * w, s + sin(pi * i / n) * .95) for i in range(n + 1)] + [(w, 1.2), (w, 0)]
        for y0 in (0, 1.4, 2.8, 4.2):
            for a, b in zip(arc, arc[1:]): p.face([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y0 + 1.4, b[1]), (a[0], y0 + 1.4, a[1])], "TileGreen" if max(a[1], b[1]) < 1.3 else "TileWhite", .8, out=((a[0] + b[0]) * 2, y0 + .7, 1.3 + ((a[1] + b[1]) / 2 - 1.3) * 4), both=True)
        p.face([(-w, -.3, 0), (w, -.3, 0), (w, 5.9, 0), (-w, 5.9, 0)], "TileFloor", .7, both=False)
        for a, b in ((-4.2, -w), (w, 4.2)): p.box(((a + b) / 2, 5.7, 2.4), (b - a, .4, 7), "MossStone", bev=.004, shade=.8)
        for a, b in zip(arc[2:-2], arc[3:-2]): p.box(((a[0] + b[0]) / 2, 5.7, (min(a[1], b[1]) + 5.9) / 2), (abs(b[0] - a[0]) + .002, .4, 5.9 - min(a[1], b[1])), "MossStone", bev=.001, shade=.8)
        for q in (-1, 1): p.box((q * 4.0, 2.425, 2.7), (.4, 6.35, 7.4), "MossStone", bev=.004, shade=.8)
        p.box((0, 2.425, 6.2), (8.4, 6.35, .4), "MossStone", bev=.01, shade=.6)
    @piece
    def In_Ground(p):
        """The forecourt and the yards. Same origin as the building."""
        face, where = p.face, k.ways_kit.stands("infirmary", "In_Ground"); p.face = lambda q, *a, **o: None if (lambda c: k.blood_kit.washed(c.x, c.y))(where @ (sum(map(V, q), V((0, 0, 0))) / len(q))) else face(q, *a, **o)  # it stops short of the Bloodmere
        holes = [(-1.3, 1.3, -20, -16.3), STAIR, AREA]; flat(p, -34, 34, -16.7, -8, 0, "Cobble", .75, holes=holes[:1]); flat(p, -44, 44, -8, 0, 0, "Cobble", .75); flat(p, -54, 54, 0, 32.4, 0, "Cobble", .6, holes=holes[1:]); flat(p, -54, 54, 32.4, 72, 0, "Earth", .55, holes=holes[2:]); p.face = face
    @piece
    def In_Cave(p):
        """The living cave round it all. Same origin as the building."""
        n, m, A, B, T = 140, 36, 53., 42., 40.; g = {}; O = 25.
        for j in range(m + 1):
            for i in range(n):
                a, h = 2 * pi * i / n, (j / m) * pi / 2; q = V((A * cos(a) * cos(h), B * sin(a) * cos(h), -1.5 + T * sin(h) ** .85)); f = k.cave_noise(*(q + V((90, 40, 0))), 25.); s = k.smooth01(1 - abs(N(V((q.x / 5 + 9, q.y / 5, q.z / 40 + 7)))) * 2.6) * (1 - k.smooth01((j / m - .9) / .1)); w = q * (1 - .10 * f - .035 * s); g[i, j] = (V((w.x, w.y + O, w.z)), .15 + .9 * f * (.35 + .65 * s))
        for j in range(m):
            for i in range(n):
                q = [(i, j), ((i + 1) % n, j), ((i + 1) % n, j + 1), (i, j + 1)][:3 if j == m - 1 else 4]; c = sum((g[t][0] for t in q), V((0, 0, 0))) / len(q)
                if abs(c.x) < 2.7 and c.y < -9 and c.z < 5 or math.dist((c.x, c.y), (38.2, 53.)) < 1.9 and c.z < 2.4 or k.ways_kit.opened("In_Cave", c) or k.far_kit.opened("In_Cave", c): continue  # the way in from the railway, and the Robbers' Cut
                uv = [((i + a) / n * 36, (j + b) / m * 8) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))][:len(q)]; o = c + (c - V((0, O, 10))) * 2; p.face([g[t][0] for t in q], "CaveFlesh", [g[t][1] for t in q], True, uv, out=o)
    @piece
    def Fx_InfirmaryHaze(p):
        """Smoke under the roof of the cave. Same origin as the building."""
        [p._add([(-50, -18, z), (50, -18, z), (50, 68, z), (-50, 68, z)], "FxCeiling", 1, False, [(0, 0), (.5, 0), (.5, .5), (0, .5)]) for z in (24, 31)]
