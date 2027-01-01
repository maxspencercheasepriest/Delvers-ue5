"""The pieces the Terraces are made of: slum houses that stand on each other's shoulders up the wall of a cave. kit.py adds them to its own; terraces.py lays them out.
Everything stands with its front at y = 0, looking towards -Y, and its floor at z = 0. A storey is 3 m, and so is the step from one lane up to the next."""
import math
from math import sin, cos, pi
import random
from mathutils import Matrix

W, D, H = 5.0, 6.4, 3.0        # a house: its front, how deep it is, one storey
GUT = 4.0                      # half the width of the gut, the open drain that runs down the middle of the whole hill
FRONTS = [22 + 10.4 * k for k in range(5)]              # how far up the hill (metres from the railway) each row of houses begins; each is a storey above the last
EDGES = [f + D for f in FRONTS]                         # and where the lane behind and above it begins
def gut(a):
    """The height of the bottom of the gut."""
    q = ((32.4, 0.), (52.4, 6.1), (63., 9.), (74., 15.))        # low enough where the bridges cross it (30.4, 51.2 and 61.6) to walk and jump under them
    return 0. if a < q[0][0] else 15. if a >= q[-1][0] else next(z + (a - x) * (w - z) / (y - x) for (x, z), (y, w) in zip(q, q[1:]) if a < y)


#        houses built where the hill runs out, on decks up the walls of the cave, which nobody can get to: up the hill, across it, how high, which way the back is, which house
HUNG = [(a, q * (35.0 - .10 * max(0, z - 12) ** 1.3 - .012 * (a - 48) ** 2), z, 90 * q, n) for a, q, z, n in ((25, 1, 10, "ShutB"), (24, -1, 11.5, "TallLit"), (33, 1, 16, "Lit"), (35, -1, 14.5, "Shut"), (43, 1, 14.5, "TallLit"), (45, -1, 19, "Lit"), (53, 1, 21, "Shut"), (55, -1, 18.5, "TallLit"), (64, 1, 23, "Lit"), (66, -1, 24, "Shut"), (39, 1, 25, "Lit"), (30, -1, 21, "Lit"))]
HUNG += [(EDGES[4] + 9 + (30 - z) * .6, b, z, 0, n) for b, z, n in ((-15, 27, "Lit"), (-6, 31, "TallLit"), (4, 27.5, "Shut"), (13, 30, "Lit"))]
STILTS = [q[:4] for q in HUNG]


def add(k):
    V, piece = k.V, k.piece; N = k.mathutils.noise.noise

    # ---------------------------------------------------------------- walls
    def boards(p, x0, x1, z0, z1, y, mat, t=.05):
        """Upright boards, no two quite alike."""
        r = p.rnd; n = max(1, round((x1 - x0) / .24)); s = (x1 - x0) / n
        for i in range(n):
            if z1 - z0 > .05: p.box((x0 + (i + .5) * s, y + r.uniform(-.012, .012), (z0 + z1) / 2), (s - .006, t, z1 - z0), mat, (0, 0, 0), .006, shade=r.uniform(.45, 1.))
    def wall(p, x0, x1, z0, z1, holes=(), mat="Brick", y=0., t=.2, shade=.8):
        """A wall along X with its outer face at y and holes (x0, x1, z0, z1) left in it."""
        xs = sorted({x0, x1, *(c for h in holes for c in h[:2])})
        for a, b in zip(xs, xs[1:]):
            m, z = (a + b) / 2, z0
            for h in sorted((h for h in holes if h[0] < m < h[1]), key=lambda h: h[2]) + [(0, 0, z1, z1)]:
                if h[2] - z > .02:
                    if mat == "Planks": boards(p, a, b, z, h[2], y + t / 2, mat, t * .4)
                    else: p.box((m, y + t / 2, (z + h[2]) / 2), (b - a, t, h[2] - z), mat, bev=.001, shade=shade)
                z = h[3]
    def window(p, h, kind, y=0., t=.2):
        """What is in a window hole: pane, dark, lit, boarded or open. None of them sits quite straight."""
        before = len(p.v); r = p.rnd; a, b, c, d = h; m, w, q = (a + b) / 2, b - a, (c + d) / 2
        p.box((m, y - .03, c - .04), (w + .2, .2, .08), "Planks", bev=.01, shade=.6); p.box((m, y - .02, d + .06), (w + .24, .12, .12), "Planks", bev=.01, shade=.6)
        for x in (a + .03, b - .03): p.box((x, y + .08, q), (.06, .1, d - c), "Planks", bev=.005, shade=.7)
        if kind in ("pane", "dark", "lit"):
            p.box((m, y + .09, q), (.035, .05, d - c), "Planks", bev=.004, shade=.7); p.box((m, y + .09, q), (w, .05, .035), "Planks", bev=.004, shade=.7)
            for x0, x1 in ((a, m), (m, b)):
                for z0, z1 in ((c, q), (q, d)):
                    if kind == "pane" and r.random() < .3: continue
                    e = [(x0, y + .1, z0), (x1, y + .1, z0), (x1, y + .1, z1), (x0, y + .1, z1)]
                    if kind == "lit": p.pane(e, h, behind=False)
                    else: p.face(e, {"pane": "Pane", "dark": "Glass"}[kind], .6, both=kind == "pane")
        if kind == "boarded":
            p.face([(a, y + .16, c), (b, y + .16, c), (b, y + .16, d), (a, y + .16, d)], "Dark", .1, both=False)
            for i in range(4): p.box((m, y - .01 - .012 * (i % 2), c + (i + .5) * (d - c) / 4), (w + .3, .03, .2), "Planks", (0, r.uniform(-7, 7), 0), .006, shade=r.uniform(.5, .9))
        if kind != "boarded" and r.random() < .5: p.box((a - .22, y - .03, q), (.4, .04, d - c + .1), "Planks", (0, r.uniform(-4, 4), 0), .008, shade=.5)
        R = Matrix.Rotation(math.radians(random.Random(f"{p.name} {h}").choice((-1, 1)) * random.Random(f"{h} {p.name}").uniform(1.2, 4.2)), 3, "Y"); O = V((m, y, q)); p.v[before:] = [O + R @ (v - O) for v in p.v[before:]]
        if kind in ("dark", "lit") : p.face([(a, y + .18, c), (b, y + .18, c), (b, y + .18, d), (a, y + .18, d)], "Dark", .1, both=False)
    def door(p, a, b, z, d, kind, y=0., t=.2):
        m, w = (a + b) / 2, b - a
        for x in (a + .04, b - .04): p.box((x, y + .06, z + (d - z) / 2), (.1, .2, d - z), "Planks", bev=.008, shade=.6)
        p.box((m, y + .04, d + .05), (w + .16, .22, .12), "Planks", bev=.01, shade=.6)
        if kind == "open": k.turned(p, lambda: (boards(p, 0, w - .1, .04, d - z - .03, 0, "Planks"), [p.box(((w - .1) / 2, .04, h), (w - .16, .03, .12), "Planks", bev=.005, shade=.6) for h in (.4, 1.6)]), 97, (b - .06, y + t + .02, z))
        if kind == "shut":
            boards(p, a + .06, b - .06, z + .02, d, y + .12, "Planks"); p.tube([(b - .2, y + .03, z + 1.0), (b - .2, y + .03, z + 1.12)], .018, "Iron", 7)
        if kind in ("shut", "barred"):                                      # two long T hinges, a thumb latch and a worn board to step over
            for h in (.35, d - z - .38): p.beam((a + .07, y + .098, z + h), (a + .07 + w * .58, y + .098, z + h), .05, "Iron", .012, bev=.003, shade=.75); p.box((a + .055, y + .092, z + h), (.05, .02, .20), "Iron", bev=.003, shade=.75); p.tube([(a + .082, y + .088, z + h - .055), (a + .082, y + .088, z + h + .055)], .010, "Iron", 7); [p.tube([(a + .13 + i * w * .16, y + .096, z + h), (a + .13 + i * w * .16, y + .086, z + h)], .009, "Iron", 6) for i in range(4)]
            p.box((b - .2, y + .095, z + 1.06), (.05, .012, .26), "Iron", bev=.003, shade=.75); p.box((b - .2, y + .06, z + 1.18), (.035, .06, .010), "Iron", bev=.002); p.beam((b - .25, y + .092, z + 1.18), (b - .07, y + .092, z + 1.18), .022, "Iron", .010, bev=.002)
        if kind != "none": p.box((m, y + .07, z + .012), (w + .02, .24, .035), "Planks", bev=.010, shade=.55)
        if kind == "barred":
            boards(p, a + .06, b - .06, z + .02, d, y + .12, "Planks"); [p.box((m, y - .03, z + h), (w + .5, .04, .2), "Planks", (0, q, 0), .008, shade=.8) for h, q in ((.7, 9), (1.45, -12))]
    def roof(p, z, w, d, rise, over=.38, holes=0, y0=0.):
        """Slates over a frame, ridge along X, sagging in the middle. holes: how many patches have gone."""
        r = p.rnd; n, m = 7, 5; mid, sag = d / 2 + y0, r.uniform(.05, .16); gone = {(r.randrange(2), r.randrange(1, n - 1), r.randrange(m)) for _ in range(holes)}
        def at(q, i, j):
            u, v = i / n - .5, j / m; y = mid + q * (d / 2 + over) * (1 - v); return V((u * (w + .3), y, z + rise * v - (over / (d / 2)) * rise * (1 - v) * .8 - sag * (1 - (2 * u) ** 2) * (.4 + .6 * v) + .03 * N(V((u * 9, y, 1)))))
        for q in (-1, 1):
            for i in range(n):
                for j in range(m):
                    c = [at(q, i, j), at(q, i + 1, j), at(q, i + 1, j + 1), at(q, i, j + 1)]; uv = [(a * w / n / 2, b * .4) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
                    if (q, i, j) in {((g[0] * 2 - 1), g[1], g[2]) for g in gone}: [p.beam(c[s] + V((0, 0, -.03)), c[t] + V((0, 0, -.03)), .05, "Planks") for s, t in ((0, 3), (1, 2))]; continue
                    p.face(c, "Slate", r.uniform(.5, .85), uv=uv); p.face([v - V((0, 0, .07)) for v in c], "Planks", .5)
        [p.beam(at(-1, i, m) + V((0, 0, .04)), at(-1, i + 1, m) + V((0, 0, .04)), .16, "Slate", .1) for i in range(n)]
        dice = p.rnd.getstate(); o = random.Random(f"{p.name} roof")  # its own dice, so that nothing else on the house moves
        for e in range(3 + (w > 4)):  # patches: whatever there was, laid over the slates and weighted down
            q, i, j = o.choice((-1, 1)), o.randrange(n), o.randrange(m - 1); mat = o.choice(("Plate", "Planks", "Canvas", "Plate")); a, b = o.uniform(.9, 1.5), o.uniform(.8, 1.4); c = [at(q, i, j), at(q, i + 1, j), at(q, i + 1, j + 1), at(q, i, j + 1)]; O = sum(c, V((0, 0, 0))) / 4; u, v = (c[1] - c[0]).normalized(), (c[3] - c[0]).normalized(); N_ = u.cross(v); N_ = N_ if N_.z > 0 else -N_; t = o.uniform(-.16, .16); u, v = u * cos(t) + v * sin(t), v * cos(t) - u * sin(t); L = o.uniform(.55, .9)
            g = [O + u * x * a / 2 + v * y_ * b / 2 + N_ * z_ for x, y_, z_ in ((-1, -1, .07), (1, -1, .10), (1, 1, .07), (-1, 1, .09))]; p.face(g, mat, L, out=O - N_); p.face([s - N_ * .03 for s in g], mat, L * .6, out=O + N_ * 9); [p.box(O + u * x * a * .4 + v * y_ * b * .3 + N_ * .14, (.2, .11, .09), "Brick", (0, 0, o.uniform(0, 90)), .01, shade=.7) for x, y_ in ((-1, 1), (1, -1), (.2, .1))[:o.randint(1, 3)]]
        for q in (-1, 1):  # gutters: out of line, a length of one missing, and an end let go
            lost, down = o.randrange(1, n - 1), o.choice((0, n)); G = [at(q, i, 0) + V((0, q * .06, -.10 - (.34 if i == down else .05 if abs(i - down) == 1 else 0) - o.uniform(0, .03))) for i in range(n + 1)]
            for i in range(n):
                if i == lost: continue
                R_ = [[g + V((0, cos(t) * .065, -sin(t) * .065)) for t in (pi * i / 8 for i in range(9))] for g in (G[i], G[i + 1])]; [p.face([R_[0][s], R_[1][s], R_[1][s + 1], R_[0][s + 1]], "Iron", .75, both=True) for s in range(8)]; p.beam(G[i] + V((0, 0, .02)), at(q, i, 0) + V((0, -q * .14, -.05)), .025, "Iron")
        p.rnd.setstate(dice)
    def gable(p, z, w, d, rise, mat):
        for x in (-w / 2 + .1, w / 2 - .1):
            for q in (-.1, .1): p.face([(x + q, 0, z), (x + q, d, z), (x + q, d / 2, z + rise - .12)], mat, .7, out=(x - q, d / 2, z + .3), both=False)
    def stack(p, x, y, z, h):
        p.box((x, y, z + h / 2), (.62, .5, h), "Brick", (0, p.rnd.uniform(-2, 2), 0), .015, shade=.7); p.box((x, y, z + h + .05), (.74, .62, .12), "Brick", bev=.02, shade=.6); [p.lathe((x + q * .15, y, z + h + .1), [(.10, 0), (.085, .34), (.11, .36), (.08, .37)], "Brick", 10) for q in (-1, 1)]
    def floor(p, z, holes=()):
        """Boards, with a hole for the stair."""
        if not holes: p.box((0, D / 2, z - .07), (W - .3, D - .3, .12), "Planks", bev=.004, shade=.7); return
        a, b, c, d = holes; x0, x1, y0, y1 = -W / 2 + .15, W / 2 - .15, .15, D - .15
        for l, r_, u, v in ((x0, x1, y0, c), (x0, x1, d, y1), (x0, a, c, d), (b, x1, c, d)):
            if r_ - l > .03 and v - u > .03: p.box(((l + r_) / 2, (u + v) / 2, z - .07), (r_ - l, v - u, .12), "Planks", bev=.004, shade=.7)
    X0, X1, Y0, RUN = -W / 2 + .2, -W / 2 + 1.44, 1.25, 3.6      # the indoor stair, against the left wall
    def indoor(p, z=0.):
        n = 15; m = (X0 + X1) / 2
        for i in range(n): p.box((m, Y0 + RUN * (i + .5) / n, z + H * (i + 1) / n - .03), (X1 - X0, RUN / n + .03, .05), "Planks", bev=.006, shade=.8); p.box((m, Y0 + RUN * i / n + .01, z + H * (i + .5) / n), (X1 - X0 - .02, .02, H / n), "Planks", shade=.5)
        p.beam((X1, Y0, z + .0), (X1, Y0 + RUN, z + H - .05), .05, "Planks", .22); p.beam((X1, Y0 + .7, z + 1.5), (X1, Y0 + RUN * .66, z + 2.85), .05, "Planks"); p.box((X1, Y0 + .7, z + 1.0), (.07, .07, 1.1), "Planks")
        for y in (1.33, 2.2, 3.1, 4.0): p.box((X1 + .04, y, z + H + .45), (.05, .05, .9), "Planks")
        p.box((X1 + .04, 2.67, z + H + .9), (.07, 2.76, .06), "Planks"); p.box(((X0 + X1) / 2, 1.3, z + H + .9), (1.24, .06, .06), "Planks")
    HOLE = (X0 - .1, X1 + .03, Y0 + .1, Y0 + RUN)     # open over the whole flight, or the floor catches your head on the way down
    def bits(p, top):
        """What has been nailed on to it over the years."""
        r = p.rnd; x = r.choice((-1, 1)) * (W / 2 - .14); p.tube([(x, -.09, top - .1), (x, -.09, .3), (x, -.22, .12)], .05, "Iron", 8); [p.box((x, -.05, z), (.18, .08, .05), "Iron") for z in (.9, 2.6, top - .6)]
        for _ in range(r.randint(1, 3)): p.box((r.uniform(-1.8, 1.8), -.03, r.uniform(.3, top - .5)), (r.uniform(.5, 1.1), .03, r.uniform(.3, .7)), r.choice(("Planks", "Plate")), (0, r.uniform(-8, 8), 0), .006, shade=.7)
        p.box((0, -.07, H + .02), (W, .16, .14), "Planks", (0, r.uniform(-.5, .5), 0), .01, shade=.55)
    def house(p, up="Planks", front="open", back=None, inside=True, wins=("pane", "pane", "pane"), holes=2, rise=1.7, jetty=0., third=False, turnabout=False):
        """A house of two storeys (or three). front, back: the street door and the door upstairs on to the lane behind. wins: downstairs, and the two upstairs."""
        r = p.rnd; top = H * (3 if third else 2); dr = (.35, 1.65); lo = [(*dr, 0, 2.15), (-1.7, -.6, .95, 2.15)]; hi = [(-1.75, -.85, H + .85, H + 2.1), (.7, 1.6, H + .85, H + 2.1)]; bk = [(-.6, .7, H, H + 2.1)] if back else [(-.45, .45, H + .95, H + 2.0)] if inside else []
        wall(p, -W / 2, W / 2, 0, H, lo, "Brick"); wall(p, -W / 2, W / 2, H, 2 * H, hi, up, 0 - jetty); door(p, *dr, 0, 2.15, front); window(p, lo[1], wins[0]); [window(p, h, q, -jetty) for h, q in zip(hi, wins[1:])]
        k.turned(p, lambda: wall(p, -W / 2, W / 2, 0, 2 * H, [(-h[1], -h[0], *h[2:]) for h in bk], "Brick"), 180, (0, D, 0))
        if back: k.turned(p, lambda: door(p, -.7, .6, H, H + 2.1, back), 180, (0, D, 0))
        for x in (-W / 2 + .1, W / 2 - .1):
            p.box((x, D / 2, H / 2), (.2, D - .02, H), "Brick", bev=.001, shade=.7)
            if up == "Planks": k.turned(p, lambda: boards(p, -D / 2 - jetty / 2, D / 2 + jetty / 2, H, 2 * H, 0, "Planks", .1), 90, (x, D / 2 - jetty / 2, 0))
            else: p.box((x, D / 2, H * 1.5), (.2, D - .02, H), up, bev=.001, shade=.7)
        if jetty: p.box((0, -jetty / 2, H - .07), (W, jetty + .1, .14), "Planks", bev=.01, shade=.6); [p.beam((x, .05, H - .8), (x, -jetty + .1, H - .12), .09, "Planks") for x in (-2.2, .2, 2.2)]
        if inside:
            floor(p, .07); floor(p, H, HOLE); indoor(p)
            p.box((W / 2 - .42, 4.2, .75), (.5, 1.3, 1.5), "Brick", bev=.01, shade=.6); p.box((W / 2 - .68, 4.2, .5), (.06, .8, .7), "Dark", shade=.2); p.box((W / 2 - .45, 4.2, 1.54), (.62, 1.5, .08), "Planks", bev=.01); p.box((W / 2 - .35, 4.2, 3.7), (.36, .7, 4.4), "Brick", bev=.01, shade=.6)
            for y in (1.4, 3.2, 5.0): p.box((.5, y, H - .2), (W - 1.7, .12, .14), "Planks", shade=.5)
        else: p.box((0, D / 2, 2 * H - .1), (W - .3, D - .3, .1), "Planks", shade=.3)
        if third:
            j = jetty + .5; h3 = [(-1.5, -.6, 2 * H + .8, 2 * H + 1.95), (.3, 1.2, 2 * H + .8, 2 * H + 1.95)]; wall(p, -W / 2 - .1, W / 2 + .1, 2 * H, 3 * H, h3, "Planks", -j); [window(p, h, q, -j) for h, q in zip(h3, ("boarded", wins[1]))]
            p.box((0, -j / 2, 2 * H - .07), (W + .2, j + .1, .14), "Planks", bev=.01, shade=.6); [p.beam((x, -jetty + .05, 2 * H - .8), (x, -j + .1, 2 * H - .12), .09, "Planks") for x in (-2.2, .2, 2.2)]
            for x in (-W / 2 - .05, W / 2 + .05): k.turned(p, lambda: boards(p, -D / 2 - j / 2, D / 2 + j / 2, 2 * H, 3 * H, 0, "Planks", .1), 90, (x, D / 2 - j / 2, 0))
            k.turned(p, lambda: wall(p, -W / 2, W / 2, 2 * H, 3 * H, [], "Planks"), 180, (0, D, 0))
        gable(p, top, W, D, rise, "Planks" if third or up == "Planks" else "Brick"); roof(p, top, W + (.2 if third else 0), D, rise, .38 + jetty, holes); stack(p, W / 2 - .45, 4.2, top, rise + .5); bits(p, H * 2)
    @piece
    def Te_House_Through(p):
        """You go in from one lane, up its stair, and out of the back upstairs on to the next."""
        house(p, back="open", wins=("pane", "pane", "pane"))
    @piece
    def Te_House_ThroughB(p): house(p, up="Brick", back="open", wins=("boarded", "pane", "pane"), holes=3, jetty=0.)
    @piece
    def Te_House_Open(p): house(p, wins=("pane", "pane", "boarded"), jetty=.55)
    @piece
    def Te_House_OpenB(p): house(p, up="Brick", wins=("pane", "boarded", "pane"), holes=4)
    @piece
    def Te_House_Shut(p): house(p, front="barred", inside=False, wins=("boarded", "dark", "boarded"), jetty=.5)
    @piece
    def Te_House_ShutB(p): house(p, up="Brick", front="shut", inside=False, wins=("dark", "dark", "dark"), holes=1)
    @piece
    def Te_House_Lit(p):
        """Somebody has left a light on."""
        house(p, front="shut", inside=False, wins=("boarded", "lit", "dark"), jetty=.5)
    @piece
    def Te_House_Tall(p): house(p, front="barred", inside=False, wins=("boarded", "dark", "boarded"), jetty=.45, third=True, holes=1)
    @piece
    def Te_House_TallLit(p): house(p, up="Brick", front="shut", inside=False, wins=("dark", "lit", "dark"), third=True, holes=1)
    @piece
    def Te_Shack(p):
        """One room of boards and old iron, with a flat roof that is part of the lane above."""
        r = p.rnd; h = [(.35, 1.65, 0, 2.05), (-1.5, -.5, 1.0, 1.9)]; wall(p, -W / 2, W / 2, 0, H - .16, h, "Planks"); door(p, .35, 1.65, 0, 2.05, "open"); window(p, h[1], "pane")
        for x in (-W / 2 + .1, W / 2 - .1): k.turned(p, lambda: boards(p, -D / 2, D / 2, 0, H - .16, 0, "Planks", .1), 90, (x, D / 2, 0))
        [p.box((-W / 2 + .3 + i * .9, -.05, r.uniform(1.8, 2.5)), (.88, .03, r.uniform(.5, .9)), "Plate", (0, r.uniform(-4, 4), 0), .004) for i in (0, 4)]
        floor(p, .07); p.box((0, D / 2 - .1, H - .08), (W, D + .5, .16), "Planks", bev=.01, shade=.75); [p.box((0, y, H - .24), (W - .3, .14, .16), "Planks", shade=.5) for y in (.5, 2.3, 4.1, 5.9)]
        for x in (-W / 2 + .06, -.8, .8, W / 2 - .06): p.box((x, -.24, H + .5), (.07, .07, 1.0), "Planks", (0, r.uniform(-3, 3), 0), .008)
        [p.box((0, -.24, H + z), (W, .04, .1), "Planks", (0, r.uniform(-1, 1), 0), .008) for z in (.5, .96)]
    @piece
    def Te_Ruin(p):
        """A house that burned, or was eaten: what stands of its walls, half its floor, and growth in the corner."""
        r = p.rnd
        def ragged(n, hi, mat="Brick"):
            for i in range(n): x0 = -W / 2 + i * W / n; h = hi * (.45 + .9 * abs(N(V((i * .19, hi, 3)))) + r.uniform(-.03, .04)); (p.box((x0 + W / n / 2, .1, h / 2), (W / n, .2, h), mat, bev=.004, shade=r.uniform(.35, .7)) if not (.4 < x0 + .1 < 1.6 and hi < 4) else None)
        ragged(18, 3.4); k.turned(p, lambda: ragged(18, 5.2), 180, (0, D, 0))
        for x in (-W / 2 + .1, W / 2 - .1):
            for i in range(20): y = (i + .5) * D / 20; h = 1.0 + 3.0 * (y / D) + 1.1 * abs(N(V((i * .21, x, 9)))); p.box((x, y, h / 2), (.2, D / 20, h), "Brick", bev=.004, shade=r.uniform(.35, .7))
        for i in range(9): p.beam((r.uniform(-2, 2), r.uniform(1, 5.6), .1), (r.uniform(-2.2, 2.2), r.uniform(3, 6), r.uniform(.4, 2.8)), r.uniform(.08, .15), "Planks", .14)
        for i in range(5): k.strand(p, (r.uniform(-2.2, -1), r.uniform(4.6, 6), 0), (r.uniform(-2.2, 1), 6.1, r.uniform(2, 5)), r.uniform(.1, .26), .04, r.uniform(.1, .5), r, .4, .7, 2)
        for i in range(60): w = r.uniform(.05, .22); p.box((r.gauss(0, 1.1), 3 + r.gauss(0, 1.2), w * .3), (w * 1.6, w, w * .7), "Brick", (r.uniform(-25, 25), r.uniform(-25, 25), r.uniform(0, 180)), .008, shade=r.uniform(.4, .9))
    @piece
    def Te_Doss(p):
        """The Ark, a common lodging house: 15 m by 8 m, one long room with a sleeping loft over half of it, two doors in the front."""
        L, B, h = 15., 8., 3.4; r = p.rnd; drs = [(-5.6, -4.4, 0, 2.3), (4.4, 5.6, 0, 2.3)]; ws = [(x - .55, x + .55, 1.1, 2.6) for x in (-2.8, 0, 2.8)]; up = [(x - .5, x + .5, h + .7, h + 1.9) for x in (-5.6, -2.8, 0, 2.8, 5.6)]
        wall(p, -L / 2, L / 2, 0, h, drs + ws, "Brick", 0, .3); wall(p, -L / 2, L / 2, h, 2 * h - .4, up, "Brick", 0, .3); door(p, -5.6, -4.4, 0, 2.3, "open", 0, .3); door(p, 4.4, 5.6, 0, 2.3, "none", 0, .3); [window(p, w, q) for w, q in zip(ws + up, ("pane", "boarded", "pane", "pane", "boarded", "pane", "pane", "boarded"))]
        k.turned(p, lambda: wall(p, -L / 2, L / 2, 0, 2 * h - .4, [], "Brick", 0, .3), 180, (0, B, 0)); [p.box((x, B / 2, h - .2), (.3, B - .02, 2 * h - .4), "Brick", bev=.001, shade=.7) for x in (-L / 2 + .15, L / 2 - .15)]
        p.box((0, B / 2, .0), (L - .5, B - .5, .12), "Planks", bev=.004, shade=.7); T = 2 * h - .4
        # the loft, at 3.4 m, over the back half, with a stair up to it from the right-hand door
        p.box((0, 6.0, h - .07), (L - .6, 3.4, .14), "Planks", bev=.004, shade=.7); [p.box((x, 4.4, h / 2), (.16, .16, h), "Planks", bev=.01) for x in (-6, -3, 0, 3, 6)]; [p.box((x, 4.35, h + .5), (.06, .06, 1.0), "Planks") for x in range(-7, 6)]; p.box((-.9, 4.35, h + .98), (12.6, .08, .07), "Planks"); p.box((-.9, 4.35, h + .5), (12.6, .04, .07), "Planks")
        for i in range(17): p.box((6.45, .9 + 3.5 * (i + .5) / 17, h * (i + 1) / 17 - .03), (1.5, 3.5 / 17 + .03, .05), "Planks", bev=.006, shade=.8)
        for x in (5.68, 7.17): p.beam((x, .9, 0), (x, 4.4, h - .05), .05, "Planks", .22)
        p.beam((5.68, 1.6, 1.6), (5.68, 4.2, h + .95), .06, "Planks")
        roof(p, T, L, B, 2.6, .5, 5); gable(p, T, L, B, 2.6, "Brick"); [p.beam((x, .2, T), (x, B - .2, T), .18, "Planks", .2) for x in (-5, -2.5, 0, 2.5, 5)]; stack(p, -6.8, 5, T, 3.2); stack(p, 6.8, 5, T, 3.2)
        k.turned(p, lambda: k.board(p, 5.2, (("THE ARK", .52), ("BEDS FOURPENCE  -  A ROPE TO LEAN ON, TWO", .17)), "Slate"), 0, (0, -.12, 3.25))
        # the rope they leaned on to sleep, and boxes of straw like coffins
        p.tube([(-7.2, 3.4, 1.15)] + [(-7.2 + 12.4 * i / 12, 3.4, 1.15 - .22 * sin(pi * i / 12)) for i in range(1, 12)] + [(5.2, 3.4, 1.15)], .022, "Canvas", 7)
        for i in range(7):
            if i != 3: x = -6.3 + i * 1.75; [p.box((x + e * .38, 6.6, .22), (.04, 1.95, .34), "Planks", bev=.006, shade=.7) for e in (-1, 1)]; [p.box((x, 6.6 + e * .97, .22), (.8, .04, .34), "Planks", bev=.006, shade=.7) for e in (-1, 1)]; p.box((x, 6.6, .17), (.72, 1.88, .16), "Canvas", bev=.04, shade=r.uniform(.4, .7))
    @piece
    def Te_Stilts(p):
        """The deck a house stands on when there is no more hill: 6 m square, at z = 0, and reaches from y = -1 back into the cave wall. Te_Props holds it up."""
        r = p.rnd; p.box((0, 2.9, -.12), (5.6, 7.8, .24), "Planks", bev=.01, shade=.6); [p.box((x, 2.9, -.33), (.18, 7.7, .2), "Planks", bev=.01, shade=.55) for x in (-2.4, 0, 2.4)]; [p.box((0, y, -.5), (5.7, .2, .2), "Planks", bev=.01, shade=.5) for y in (-.7, 2.4)]
        [p.box((x, -.95, .5), (.07, .07, 1.0), "Planks", bev=.008) for x in (-2.7, -1.3, 0, 1.3, 2.7)]; p.box((0, -.95, .98), (5.5, .05, .1), "Planks", bev=.008); p.box((0, -.95, .5), (5.5, .04, .1), "Planks", bev=.008)
    @piece
    def Te_Props(p):
        """What holds those decks up: timbers that rake back from under each into the living wall, found by looking for it, with growth closed round their feet. Origin as for Te_Cave."""
        from mathutils.bvhtree import BVHTree
        r = p.rnd; me = k.get("Te_Cave"); T = BVHTree.FromPolygons([v.co[:] for v in me.vertices], [tuple(f.vertices) for f in me.polygons])
        for a, b, z, yaw in STILTS:
            t = math.radians(yaw); X, Y = V((cos(t), sin(t), 0)), V((-sin(t), cos(t), 0)); at = V((-b, a - 10., z)); feet = {}
            for y in (-.7, 2.4):
                for x in (-2.4, 0, 2.4):
                    top = at + X * x + Y * y + V((0, 0, -.55)); best = None
                    for deg in range(20, 78, 3):  # as steep as it can be and still find the wall soon
                        d = Y * cos(math.radians(deg)) - V((0, 0, sin(math.radians(deg)))); h = T.ray_cast(top, d, 17)
                        if h[0] is not None and (h[3] < 9.5 or best is None): best = h[0], d, h[3]
                    if best is None: continue
                    foot, d, L = best; feet[x, y] = top, foot; p.beam(top - d * .1, foot + d * .7, .2, "Planks", .22, bev=.012)
                    if L > .8: q = foot - d * .1; p.lathe((q.x, q.y, q.z - .3), [(.12, 0), (.34, .12), (.4, .3), (.26, .55), (0, .66)], "CaveFlesh", 9, .6)
            for y in (-.7, 2.4):  # and planks across from one to the next
                for e, x0, x1 in ((.35, -2.4, 0), (.35, 0, 2.4), (.7, -2.4, 0), (.7, 0, 2.4)):
                    if (x0, y) in feet and (x1, y) in feet: u, v = (feet[x, y][0].lerp(feet[x, y][1], e) for x in (x0, x1)); p.beam(u, v, .08, "Planks", .17, bev=.006)
                if all((x, y) in feet for x in (-2.4, 2.4)): u, v = feet[-2.4, y][0].lerp(feet[-2.4, y][1], .1), feet[2.4, y][0].lerp(feet[2.4, y][1], .66); p.beam(u, v, .06, "Planks", .16, bev=.006)
    # ---------------------------------------------------------------- the hill
    @piece
    def Te_Steps(p):
        """Worn stone steps up an alley: 3 m up and 5.2 m along +Y, 2.2 m wide."""
        r = p.rnd; n = 15
        for i in range(n): z = H * (i + 1) / n; p.box((0, 5.2 * (i + .5) / n + .1, z / 2), (2.2, 5.2 / n + .04, z), "MossStone", (0, 0, 0), .02, shade=r.uniform(.55, .85))
        p.tube([(-1.0, .3, 1.0), (-1.0, 5.2, 3.95)], .022, "Iron", 7); [p.tube([(-1.0, y, H * y / 5.2 - .2), (-1.0, y, .82 + H * y / 5.2)], .02, "Iron", 6) for y in (.3, 1.9, 3.6, 5.1)]
    @piece
    def Te_Bridge(p):
        """A rope bridge over the gut: 8.4 m along X, planks on rope, sagging a little. Its ends are at z = 0."""
        r = p.rnd; L = 4.25; SAG = .2; z = lambda x: -SAG * (1 - (x / L) ** 2) + .02; n = 40
        for i in range(n):
            x = -L + (i + .5) * 2 * L / n; s = math.degrees(math.atan(2 * SAG * x / L / L)); p.box((x, r.uniform(-.03, .03), z(x) - .02), (2 * L / n - .012, r.uniform(1.25, 1.4), .045), "Planks", (0, -s, r.uniform(-1.5, 1.5)), .008, shade=r.uniform(.45, 1))
        for y in (-.62, .62):
            p.tube([(-L + i * L / 8, y, z(-L + i * L / 8) - .06) for i in range(17)], .028, "Canvas", 7); p.tube([(-L + i * L / 8, y * 1.12, z(-L + i * L / 8) * .8 + 1.02) for i in range(17)], .024, "Canvas", 7)
            for i in range(1, 16): x = -L + i * L / 8; p.tube([(x, y, z(x) - .05), (x, y * 1.12, z(x) * .8 + 1.02)], .010, "Canvas", 5)
            for x in (-L, L): p.box((x, y * 1.15, .5), (.16, .16, 1.5), "Planks", (0, 4 if x > 0 else -4, 0), .02)
    def washing(p, L, n):
        r = p.rnd; z = lambda x: -.34 * (1 - (2 * x / L) ** 2); p.tube([(-L / 2 + L * i / 14, 0, z(-L / 2 + L * i / 14)) for i in range(15)], .009, "Canvas", 5); x = -L / 2 + .5
        while x < L / 2 - .9:
            w, h = r.uniform(.4, 1.1), r.uniform(.5, 1.25); a, b, ph = max(2, int(w / .16)), max(3, int(h / .16)), r.uniform(0, 9); mat = r.choice(("Canvas", "Canvas", "Cloth")); sh = r.uniform(.4, .95); torn = r.random() < .4
            g = {(i, j): V((x + w * i / a, .10 * (j / b) * sin(i * 1.9 + ph) + .05 * sin(j * 1.3 + ph), z(x + w * i / a) - h * j / b * (1 - (.22 * abs(N(V((i * .9, ph, 0)))) if torn else 0)))) for i in range(a + 1) for j in range(b + 1)}
            [p.face([g[i, j], g[i, j + 1], g[i + 1, j + 1], g[i + 1, j]], mat, sh, True) for i in range(a) for j in range(b) if not (torn and j == b - 1 and r.random() < .5)]; x += w + r.uniform(.1, .7)
    @piece
    def Te_Washing_A(p):
        """Washing nobody took in: 6 m of line along X. The ends of the line are at z = 0."""
        washing(p, 6., 6)
    @piece
    def Te_Washing_B(p): washing(p, 9., 9)
    @piece
    def Te_Pump(p):
        """The one tap for four hundred people: a pump on a stone trough."""
        p.box((0, 0, .1), (2.4, 1.6, .2), "Stone", bev=.04); p.box((-.05, 0, 1.0), (.36, .36, 1.7), "Iron", bev=.04); p.box((-.05, 0, 1.9), (.46, .46, .12), "Iron", bev=.03); p.lathe((-.05, 0, 1.95), [(.14, 0), (.16, .1), (.05, .28), (.03, .42), (0, .44)], "Iron", 14)
        p.tube([(.1, 0, 1.25), (.42, 0, 1.27), (.5, 0, 1.12)], .05, "Iron", 9); p.beam((-.2, 0, 1.6), (-.85, 0, 1.15), .05, "Iron", .07)
        for x, y, a, b in ((.7, .32, .9, .1), (.7, -.32, .9, .1), (.27, 0, .1, .74), (1.13, 0, .1, .74)): p.box((x, y, .42), (a, b, .46), "Stone", bev=.02)
        p.lathe((-.9, .5, .2), [(.12, 0), (.16, .3), (.17, .31), (.155, .3), (.11, .02), (0, .02)], "Plate", 14)
    @piece
    def Te_Shaft(p):
        """An air shaft: a brick chimney 3.6 m square that goes up through the roof of the cave, with a hole knocked in its foot and an iron ladder inside. 26 m tall."""
        r = p.rnd; T = 26.; hole = [(-.75, .75, 0, 2.3)]; wall(p, -1.8, 1.8, 0, T, hole, "Brick", 0, .4); wall(p, -1.8, 1.8, 0, T, [], "Brick", 3.2, .4); [p.box((x, 1.8, T / 2), (.4, 2.82, T), "Brick", bev=.001, shade=.7) for x in (-1.6, 1.6)]
        for z in (4.6, 9.4, 14.2, 19): [p.box(c, s, "Stone", bev=.03) for c, s in (((0, -.06, z), (3.9, .3, .3)), ((0, 3.66, z), (3.9, .3, .3)), ((-1.86, 1.8, z), (.3, 3.6, .3)), ((1.86, 1.8, z), (.3, 3.6, .3)))]
        for x in (-.28, .28): p.tube([(x, 3.0, 0), (x, 3.0, T - .2)], .028, "Iron", 7)
        for i in range(int(T / .3) - 1): p.tube([(-.28, 3.0, .3 + i * .3), (.28, 3.0, .3 + i * .3)], .016, "Iron", 6)
        for _ in range(16): w = r.uniform(.1, .24); p.box((r.gauss(0, .9), -.5 + r.gauss(0, .3), w * .3), (w * 1.6, w, w * .7), "Brick", (r.uniform(-25, 25), r.uniform(-25, 25), r.uniform(0, 180)), .008, shade=.7)
        p.beam((-.95, -.04, 2.38), (.95, -.04, 2.38), .1, "Planks", .2); k.turned(p, lambda: k.board(p, 2.6, (("AIR SHAFT No. 4", .24), ("TO THE SURFACE", .20)), "Slate"), 0, (0, -.08, 3.2)); p.face([(-1.4, .4, .015), (1.4, .4, .015), (1.4, 3.2, .015), (-1.4, 3.2, .015)], "Plate", .5, both=False)
    @piece
    def Te_Way(p):
        """The passage from the railway into the hill: 5.6 m along +Y, 2.6 m wide, a brick arch. Floor at z = 0, front at y = 0."""
        n = 10; w, s = 1.3, 1.7; arc = [(-w, 0)] + [(-cos(pi * i / n) * w, s + sin(pi * i / n) * .95) for i in range(n + 1)] + [(w, 0)]
        for y0 in (0, 1.4, 2.8, 4.2):
            for a, b in zip(arc, arc[1:]): p.face([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y0 + 1.4, b[1]), (a[0], y0 + 1.4, a[1])], "Brick", .7)
        p.face([(-w, -.3, 0), (w, -.3, 0), (w, 5.9, 0), (-w, 5.9, 0)], "Cobble", .7, both=False)
        def face(y, q):  # the wall it comes out of
            o = [(-4.2, -1), (-4.2, 6.4), (4.2, 6.4), (4.2, -1)]
            for a, b in ((-4.2, -w), (w, 4.2)): p.box(((a + b) / 2, y, 2.4), (b - a, .4, 7), "MossStone", bev=.004, shade=.8)
            for a, b in zip(arc[1:-1], arc[2:-1]): p.box(((a[0] + b[0]) / 2, y, (min(a[1], b[1]) + 5.9) / 2), (abs(b[0] - a[0]) + .002, .4, 5.9 - min(a[1], b[1])), "MossStone", bev=.001, shade=.8)
            for q in (-1, 1): p.box((q * 4.0, 2.425, 2.7), (.4, 6.35, 7.4), "MossStone", bev=.004, shade=.8)  # and the block it stands in, back into the wall of the cave
        p.box((0, 2.425, 6.2), (8.4, 6.35, .4), "MossStone", bev=.01, shade=.6)
        face(5.7, 1); k.turned(p, lambda: k.board(p, 2.6, (("THE TERRACES", .26),), "Slate"), 180, (0, 5.98, 3.3))
    @piece
    def Te_Ground(p):
        """The hill itself: five lanes one above another, the yard at the bottom, the green at the top, and the gut that runs down the middle. X runs along the lanes and Y uphill, as for everything that stands on it. Origin where the passage from the railway comes out, 10 m from the line, on the yard's level."""
        r = p.rnd; O = 10.; B = 46.; top = 100.; where = k.ways_kit.stands("terraces", "Te_Ground")
        def sheet(x0, x1, y0, y1, z, mat, sh, step=2.):
            nx, ny = max(1, round((x1 - x0) / step)), max(1, round((y1 - y0) / step))
            for i in range(nx):
                for j in range(ny):
                    a, b, c, d = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, y0 + (y1 - y0) * j / ny, y0 + (y1 - y0) * (j + 1) / ny; w = where @ V(((a + b) / 2, (c + d) / 2 - O, z))
                    if k.blood_kit.washed(w.x, w.y): continue  # the Bloodmere, outside the cave
                    if z > 14 and w.x > 511 and k.ways_kit.within("Dead", w, 1.3): continue  # the Dead Line's stair goes down through it, outside the cave
                    s = sh * (.75 + .5 * abs(N(V((a / 5, c / 5, z))))); p.face([(a, c - O, z), (b, c - O, z), (b, d - O, z), (a, d - O, z)], mat, s, both=False)
        def upright(a, b, z0a, z0b, z1, sh=.8):
            """A retaining wall from a to b."""
            a, b = V((a[0], a[1] - O, 0)), V((b[0], b[1] - O, 0)); m = max(1, round((b - a).length / 3))
            for i in range(m):
                u, v = a.lerp(b, i / m), a.lerp(b, (i + 1) / m); lo, hi = z0a + (z0b - z0a) * i / m, z0a + (z0b - z0a) * (i + 1) / m
                if z1 - min(lo, hi) > .05: p.face([(u.x, u.y, lo - .1), (v.x, v.y, hi - .1), (v.x, v.y, z1), (u.x, u.y, z1)], "MossStone", sh * r.uniform(.7, 1.), both=False)
        sheet(-B, -1.3, 5.3, O, 0, "Earth", .5); sheet(1.3, B, 5.3, O, 0, "Earth", .5); sheet(-B, B, O, FRONTS[0], 0, "Cobble", .75)
        for q in (-1, 1):
            f = lambda a, b: (a, b) if q > 0 else (-b, -a)
            sheet(*f(GUT, B), FRONTS[0], EDGES[0], 0, "Earth", .5)
            for i, e in enumerate(EDGES):
                z = H * (i + 1); far = FRONTS[i + 1] if i < 4 else top; sheet(*f(GUT, B), e, far if i < 4 else e + 8, z, "Cobble", .7); sheet(*f(GUT, B), far if i < 4 else e + 8, EDGES[i + 1] if i < 4 else top, z, "Earth", .5)
                a, b = f(GUT, B); upright((a, e), (b, e), z - H, z - H, z)
                y1 = EDGES[i + 1] if i < 4 else 74.
                y = e
                while y < y1 - .01:
                    w = min(y + 1.3, y1); s = ((q * GUT, w), (q * GUT, y)) if q > 0 else ((q * GUT, y), (q * GUT, w)); upright(*s, gut(s[0][1]), gut(s[1][1]), z)
                    if max(gut(y), gut(w)) > z + .01: p.face([(q * GUT, y - O, z - .1), (q * GUT, w - O, z - .1), (q * GUT, w - O, max(z, gut(w)) + .01), (q * GUT, y - O, max(z, gut(y)) + .01)], "MossStone", .6, out=(0, y - O, z), both=False)  # up here the gut stands higher than the lane
                    y = w
        n = 0; y = FRONTS[0]
        while y < 74.:  # the bottom of the gut, worn into a channel
            w = y + 1.3
            for i in range(8): x0, x1 = -GUT + i, -GUT + i + 1; dip = lambda x, t: gut(t) - .16 * max(0, 1 - abs(x + .8 * sin(t * .3)) / 1.6) * min(1, max(0, (74 - t) / 4), max(0, (t - FRONTS[0]) / 3)); p.face([(x0, y - O, dip(x0, y)), (x1, y - O, dip(x1, y)), (x1, w - O, dip(x1, w)), (x0, w - O, dip(x0, w))], "MossStone" if 2 <= i <= 5 else "Earth", r.uniform(.35, .7), True, both=False)
            y = w
        sheet(-GUT, GUT, y, y + 4, 15, "Cobble", .7); sheet(-GUT, GUT, y + 4, top, 15, "Earth", .5)
    @piece
    def Te_Cave(p):
        """The living cave over the hill. Origin as for Te_Ground."""
        n, m, A, B, T = 140, 40, 47., 46., 52.; g = {}; O = 41.
        for j in range(m + 1):
            for i in range(n):
                a, h = 2 * pi * i / n, (j / m) * pi / 2; q = V((A * cos(a) * cos(h), B * sin(a) * cos(h), -1.5 + T * sin(h) ** .85)); f = k.cave_noise(*q, 27.); s = k.smooth01(1 - abs(N(V((q.x / 5, q.y / 5, q.z / 40 + 4)))) * 2.6) * (1 - k.smooth01((j / m - .9) / .1)); w = q * (1 - .10 * f - .035 * s); g[i, j] = (V((-w.y, w.x + O, w.z)), .15 + .9 * f * (.35 + .65 * s))
        for j in range(m):
            for i in range(n):
                q = [(i, j), ((i + 1) % n, j), ((i + 1) % n, j + 1), (i, j + 1)][:3 if j == m - 1 else 4]; c = sum((g[t][0] for t in q), V((0, 0, 0))) / len(q)
                if abs(c.x) < 2.7 and c.y < 3 and c.z < 5 or min(math.dist((c.x, c.y), q) for q in ((36.6, 20.4), (-40., 20.4))) < 2.1 and c.z < 6 or k.ways_kit.opened("Te_Cave", c) or k.far_kit.opened("Te_Cave", c): continue  # the way in from the railway, the Cleft and the Main
                uv = [((i + a) / n * 36, (j + b) / m * 8) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))][:len(q)]; o = c + (c - V((0, O, 10))) * 2; p.face([g[t][0] for t in q], "CaveFlesh", [g[t][1] for t in q], True, uv, out=o)
    @piece
    def Fx_TerraceHaze(p):
        """Smoke that has never found a way out. Same origin as Te_Cave."""
        [p._add([(-44, -2, z), (44, -2, z), (44, 86, z), (-44, 86, z)], "FxCeiling", 1, False, [(0, 0), (.5, 0), (.5, .5), (0, .5)]) for z in (31, 38)]
