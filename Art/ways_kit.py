"""Ways round the ring that are not the railway. kit.py adds the pieces to its own; ways.py lays them out.
The Dead Road runs from the Infirmary's mortuary to the yard behind the Docks: burial shelves, a round room walled with skulls, a drain you can wade or keep to the side of.
The Gullet starts in the diggings under the Gaol, where the prisoners broke through into something, and comes up behind the Gardens' glasshouse.
The Mourners' Way is the tiled passage funerals took from the Minster's graveyard down to Lowgate Station. The Robbers' Cut was dug out of the Exchange's
strongroom, and comes through the cave behind the Infirmary. The Cleft is a crack in the rock from the Terraces to the Gardens, with a rope bridge over the deep part.
The Scenery Canal runs from under the Theatre's stage to the Docks: painted flats were floated in along it. The Main is the gallery the great ichor pipe runs in,
from Lowgate's north platform to the first lane of the Terraces.
Three go over the top of the railway, from the core's side of it to the other. The Smoke Gallery let the engines' smoke out, from the Exchange to the Terraces, and has a
grating in its floor over the line. The Navvies' Crossing is what the men who dug the railway left, from the Infirmary to the Gardens: you walk over the back of the tunnel.
The Convicts' Walk took prisoners off the ships at the Docks to the yard of the Gaol, behind its gatehouse, and has a grating too.
Two are long, and miss districts out. The Post Tube blew the brokers' mail from the Exchange to the Theatre in iron cars, until something living burst it. The Dead Line was
to have been a second railway, from the Terraces round the outside of the Gardens to the Gaol.
Each is one line of bends, in the layouts' own metres with heights from the railway's level, cut into lengths so that each is its own model. Under a cave its roof
must stay below -1.5, which is where the caves end."""
import math
import bpy  # (mathutils comes with it)
from math import sin, cos, pi
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.noise import noise as N

#       x, y, floor, half as wide, how high, and what it is like from here to the next
ROAD = [(407.61, -226.26, -3.4, .8, 2.25, "brick"), (404.72, -227.38, -3.4, 1.1, 2.45, "stair"), (400.16, -229.17, -5.8, 1.1, 2.6, "shelves"), (396.3, -237.0, -5.8, 1.3, 2.7, "shelves"), (395.0, -248.0, -5.8, 1.3, 2.7, "shelves"),
        (393.4, -256.0, -5.8, 1.3, 2.7, "skulls"), (392.6, -258.6, -5.8, 3.6, 4.2, "skulls"), (392.0, -261.0, -5.8, 4.3, 4.7, "skulls"), (391.4, -263.4, -5.8, 3.6, 4.2, "skulls"), (390.8, -266.0, -5.8, 1.3, 2.7, "shelves"),
        (390.2, -276.0, -5.8, 1.3, 2.7, "brick"), (391.0, -283.0, -5.8, 1.9, 3.0, "drain"), (396.0, -307.0, -5.8, 1.9, 3.0, "brick"), (399.2, -318.0, -5.8, 1.3, 2.7, "shelves"), (401.0, -330.0, -5.8, 1.3, 2.7, "brick"), (399.56, -342.89, -5.6, 1.1, 2.6, "stair"),
        (398.51, -347.98, -2.85, 1.1, 2.6, "pit"), (397.38, -353.47, 0., 1.1, 2.6, "end")]
GULLET = [(547.0, -490.95, -4.8, 1.25, 2.3, "dug"), (549.6, -485.0, -4.8, 1.2, 2.4, "dug"), (554.5, -475.6, -4.9, 1.25, 2.4, "dug"), (560.0, -463.0, -5.2, 1.3, 2.6, "flesh"), (569.0, -446.0, -5.6, 1.7, 3.0, "flesh"), (580.0, -430.0, -6.0, 1.7, 3.0, "flesh"),
          (586.4, -416.0, -6.2, 2.0, 3.3, "flesh"), (588.4, -409.0, -6.2, 4.4, 5.0, "belly"), (588.6, -402.0, -6.2, 4.6, 5.2, "belly"), (587.4, -395.0, -6.2, 4.3, 4.8, "belly"), (584.6, -388.0, -6.1, 1.9, 3.2, "flesh"), (578.0, -372.0, -5.8, 1.6, 3.0, "flesh"),
          (574.8, -358.0, -5.5, 1.5, 2.8, "dug"), (571.6, -347.0, -5.4, 1.3, 2.6, "dug"), (570.13, -338.88, -5.3, 1.15, 3.1, "stair"), (569.64, -332.1, -1.65, 1.15, 2.6, "pit"), (569.27, -326.91, 1.2, 1.15, 2.6, "end")]

MOURNERS = [(138.62, -14., 13., 1.3, 2.9, "tile"), (147., -14., 13., 1.3, 2.9, "stair"), (157.5, -14., 7., 1.3, 2.9, "tile"), (162.5, -14.2, 7., 1.3, 2.9, "tile"), (166.5, -14.4, 7., 3.0, 4.2, "tile"), (175., -14.8, 7., 3.0, 4.2, "tile"),
            (179., -15., 7., 1.3, 2.9, "tile"), (184., -15.2, 7., 1.3, 2.9, "stair"), (194.5, -15.2, 1., 1.3, 2.9, "tile"), (203., -12., 1., 1.3, 2.9, "tile"), (209.9, -9.05, 1., 1.3, 2.9, "tile"), (214.4, -11.24, 1., 1.3, 2.9, "end")]
CUT = [(326.43, -176.47, 8., .95, 2.55, "dug"), (328.54, -178.07, 8., 1.2, 2.65, "stair"), (334.6, -181.3, 3.9, 1.2, 2.65, "dug"), (342., -185.5, 3.6, 1.25, 2.65, "dug"), (352., -192.5, 2.8, 1.8, 3.0, "dug"), (363., -198., 1.3, 1.25, 2.65, "dug"), (371., -203.6, .2, 1.25, 2.65, "dug"), (377.6, -207.9, 0., 1.25, 2.65, "end")]
CLEFT = [(468.6, -157.9, 3., 1.35, 2.9, "rock"), (475., -166.7, 3., 1.7, 3.6, "rock"), (482., -177.5, 2.6, 4.0, 8., "rock"), (487., -186., -2.5, 5.4, 16., "rock"), (493., -196., -5.5, 6., 19., "rock"), (499., -206., -2.5, 5.4, 16., "rock"),
         (503.5, -214.5, 2.2, 4.0, 8., "rock"), (509., -226., 1.6, 1.8, 3.8, "rock"), (516., -241., .6, 1.6, 3.3, "rock"), (522.57, -254.66, 0., 1.45, 2.9, "end")]

CANAL = [(379.40, -479.99, -2.9, .8, 2.2, "brick"), (380.42, -478.57, -2.9, 1.1, 2.45, "stair"), (383.33, -474.51, -5.6, 1.3, 2.9, "brick"), (387.01, -469.39, -5.6, 1.9, 3.2, "drain"), (396.5, -447.5, -5.6, 1.9, 3.2, "brick"),
         (396.46, -435.58, -5.6, 1.1, 2.6, "stair"), (397.51, -430.49, -2.85, 1.1, 2.6, "pit"), (398.62, -425.10, 0., 1.1, 2.6, "end")]
MAIN = [(293.91, -14.30, 1., 1.3, 2.9, "pipe"), (300., -17.3, 1., 1.7, 3., "pipe"), (320., -22., 1.2, 1.7, 3., "pipe"), (340., -24.5, 1.6, 1.7, 3., "pipe"), (352., -26., 1.8, 3.4, 4.6, "pipe"), (358., -27., 1.8, 3.4, 4.6, "pipe"), (363., -28., 1.8, 1.7, 3., "pipe"),
        (385., -36., 2.2, 1.7, 3., "pipe"), (402., -52., 2.6, 1.7, 3., "pipe"), (414., -75., 3., 1.7, 3., "pipe"), (419.88, -89.76, 3., 1.5, 2.9, "pipe"), (424.07, -95.62, 3., 1.45, 2.9, "end")]

SMOKE = [(354.97, -103.99, 8., 1.0, 2.6, "brick"), (358.6, -106.7, 8., 1.4, 2.9, "brick"), (366., -109.5, 7.9, 1.4, 2.9, "brick"), (376., -109.8, 7.7, 1.4, 2.9, "brick"), (385., -109.3, 7.7, 1.4, 2.9, "brick"), (388.4, -109.2, 7.7, 3.9, 4.5, "brick"), (395.2, -109.2, 7.7, 3.9, 4.5, "brick"), (398.8, -109.7, 7.7, 1.4, 2.9, "brick"), (400.6, -110.1, 7.7, 1.4, 2.9, "stair"),
         (413., -113.3, .04, 1.4, 2.9, "brick"), (418.7, -114.4, .04, 1.4, 2.9, "end")]
NAVVY = [(445.2, -269.5, .04, 1.35, 2.7, "dug"), (448.6, -272.4, .04, 1.3, 2.75, "stair"), (457.5, -281.2, 5.5, 1.3, 2.75, "dug"), (466., -285.5, 5.5, 1.4, 2.8, "dug"), (473.5, -285.9, 5.5, 4.2, 4.2, "dug"), (483., -284.6, 5.5, 4.2, 4.2, "dug"),
         (487.6, -281.5, 5.5, 1.4, 2.8, "dug"), (489., -279.3, 5.5, 1.3, 2.75, "stair"), (495.3, -268.8, .04, 1.3, 2.75, "dug"), (499.2, -263.6, .04, 1.35, 2.7, "dug"), (504., -265., .04, 1.35, 2.7, "end")]
CONVICT = [(444.5, -432., .04, 1.35, 2.9, "cell"), (446.2, -436.2, .04, 1.35, 2.9, "stair"), (455.2, -443.6, 6.4, 1.35, 2.9, "cell"), (456.8, -444.1, 6.4, 1.4, 2.9, "cell"), (460.4, -443.6, 6.4, 3.9, 4.5, "cell"), (467.2, -441.9, 6.4, 3.9, 4.5, "cell"), (470.8, -440.5, 6.4, 1.4, 2.9, "cell"),
           (472.6, -439.4, 6.4, 1.35, 2.9, "stair"), (483.4, -431.4, .04, 1.35, 2.9, "cell"), (492., -425.6, .04, 1.35, 2.9, "cell"), (502., -424.8, .04, 1.35, 2.9, "cell"), (509.3, -427.6, .04, 1.35, 2.9, "cell"), (511.2, -433.3, .04, 1.35, 2.9, "end")]
POST = [(291.28, -164.15, 8., 1.0, 2.6, "post"), (288.6, -167.9, 8., 1.5, 3., "post"), (287.6, -176., 8., 1.5, 3., "post"), (289.5, -186., 8., 1.5, 3., "stair"), (296.5, -198.5, .06, 1.5, 3., "post"), (300.4, -206., .06, 4.2, 4.8, "post"), (304.8, -214.5, .06, 4.2, 4.8, "post"),
        (308., -220.5, .06, 1.6, 3.1, "post"), (316., -238., 0., 1.6, 3.1, "post"), (327., -264., -.2, 1.6, 3.1, "post"), (334., -286., -.4, 1.6, 3.1, "flesh"), (338., -303., -.8, 3.6, 5.5, "belly"), (340.5, -316., -1., 5., 7., "belly"), (342., -329., -.9, 4.6, 6.4, "belly"),
        (344., -342., -.6, 2., 3.3, "flesh"), (346., -350., -.4, 1.6, 3.1, "post"), (352., -378., .06, 1.6, 3.1, "post"), (358.4, -404., .06, 1.6, 3.1, "post"), (361.6, -411.5, .06, 3.9, 4.6, "post"), (365.4, -419.5, .06, 3.9, 4.6, "post"), (369., -426.5, .06, 1.6, 3.1, "post"), (374., -438., .06, 1.5, 3., "post"), (376.2, -449., .06, 1.4, 2.9, "end")]
DEAD = [(505.8, -118.6, 15.06, 1.5, 3., "brick"), (514., -120.4, 15.06, 1.5, 3., "stair"), (526., -125.8, 7.56, 1.5, 3., "brick"), (528.6, -127.6, 7.56, 1.5, 3., "stair"), (539., -136.4, .06, 1.5, 3., "brick"), (541.4, -138.8, .06, 1.5, 3., "brick"), (545.4, -143.4, .06, 3.3, 4.9, "line"), (572., -178., .06, 3.3, 4.9, "line"), (592., -218., .06, 3.3, 4.9, "line"), (603., -254., .06, 3.3, 4.9, "dug"), (609., -284., .06, 5.6, 7., "dug"),
        (611.5, -304., .06, 5.8, 7.2, "dug"), (613., -326., .06, 3.3, 4.9, "line"), (611., -366., .06, 3.3, 4.9, "line"), (602., -406., .06, 3.3, 4.9, "line"), (587., -440., .06, 3.3, 4.9, "line"), (578.6, -451., .06, 3.3, 4.9, "line"), (574., -455.6, .06, 1.5, 3., "brick"), (566., -461., .06, 1.5, 3., "brick"), (551.4, -467.6, .06, 1.5, 3., "end")]
LONG = ("Post", "Dead")
CROSS = ("Smoke", "Navvy", "Convict")
VENTS = {"Smoke": (391.74, -109.15, -45.41, 7.7), "Convict": (463.80, -442.78, -109.91, 6.4)}  # the length of railway tunnel under each grating: where, which way it runs, and the floor above it
VENT = (1.72, 1.4733)                              # half the size of the opening in the tunnel's crown, along the line and across it
MOUTHS = {("Smoke", 1): ("terraces", "Te_Cave"), ("Post", 1): ("theatre", "Th_Cave"), ("Dead", 0): ("terraces", "Te_Cave"), ("Dead", 1): ("gaol", "Go_Cave"), ("Navvy", 0): ("infirmary", "In_Cave"), ("Navvy", 1): ("gardens", "Ga_Cave"), ("Convict", 0): ("docks", "Do_Cave"), ("Convict", 1): ("gaol", "Go_Cave")}


class Line:
    """A way, bend by bend. at(s) is where you are after s metres: x, y, floor, half width, height, and which way is on; kind(s) what it is like there."""
    def __init__(self, bends):
        self.fine, self.kinds, s = [], [], 0.; q = [V(b[:5]) for b in bends]
        for i in range(len(q) - 1):
            a, b = q[i], q[i + 1]; before, after = q[max(0, i - 1)], q[min(len(q) - 1, i + 2)]; hard = bends[i][5] in ("stair", "pit", "drain"); L = math.dist(a[:2], b[:2]); n = max(2, round(L / .25)); self.kinds.append((s, bends[i][5])); last = None
            ta, tb = ((b - before) / 2 if i and bends[i - 1][5] not in ("stair", "pit", "drain") else b - a, (after - a) / 2 if i + 2 < len(q) and bends[i + 1][5] not in ("stair", "pit", "drain") else b - a)
            for d in (ta, tb): m = math.hypot(d[0], d[1]); d[0] *= L / m; d[1] *= L / m
            for j in range(n + (i == len(q) - 2)):
                t = j / n; h = (2 * t ** 3 - 3 * t * t + 1, t ** 3 - 2 * t * t + t, -2 * t ** 3 + 3 * t * t, t ** 3 - t * t); e = t if hard else t * t * (3 - 2 * t)
                x, y = (a[k] + (b[k] - a[k]) * t if hard else h[0] * a[k] + h[1] * ta[k] + h[2] * b[k] + h[3] * tb[k] for k in (0, 1)); c = [a[2] + (b[2] - a[2]) * t] + [a[k] + (b[k] - a[k]) * e for k in (3, 4)]
                if self.fine: s += math.dist((x, y), self.fine[-1][1:3])
                if j == 0: self.kinds[-1] = (s, bends[i][5])
                self.fine.append((s, x, y, *c))
        self.long = s
    def at(self, s):
        f = self.fine; s = min(max(s, 0.), self.long); lo, hi = 0, len(f) - 1
        while hi - lo > 1: m = (lo + hi) // 2; lo, hi = (m, hi) if f[m][0] <= s else (lo, m)
        a, b = f[lo], f[hi]; t = (s - a[0]) / max(1e-6, b[0] - a[0]); c = [u + (v - u) * t for u, v in zip(a, b)]; p, q = f[max(0, lo - 1)], f[min(len(f) - 1, hi + 1)]; d = V((q[1] - p[1], q[2] - p[2], 0)).normalized()
        return V(c[1:4]), c[4], c[5], d
    def kind(self, s): return [k for a, k in self.kinds if a <= s + 1e-4][-1]
    def span(self, kind): return [(a, b) for (a, k), (b, _) in zip(self.kinds, self.kinds[1:] + [(self.long, "")]) if k == kind]
    def heading(self, s): d = self.at(s)[3]; return math.degrees(math.atan2(d.y, d.x))


WAYS = {"Road": Line(ROAD), "Gullet": Line(GULLET), "Mourners": Line(MOURNERS), "Cut": Line(CUT), "Cleft": Line(CLEFT), "Canal": Line(CANAL), "Main": Line(MAIN), "Smoke": Line(SMOKE), "Navvy": Line(NAVVY), "Convict": Line(CONVICT), "Post": Line(POST), "Dead": Line(DEAD)}; CHUNK = 22.
CUTS = {n: [w.long * i / round(w.long / CHUNK) for i in range(round(w.long / CHUNK) + 1)] for n, w in WAYS.items()}
ALIVE = ("flesh", "belly", "dug")  # what gullet() makes; the rest is sleeve()'s
for n in LONG:  # these change from one to the other on the way, and a length is all one or all the other
    w = WAYS[n]; joins = [0.] + [s for (_, a), (s, b) in zip(w.kinds, w.kinds[1:]) if (a in ALIVE) != (b in ALIVE)] + [w.long]; CUTS[n] = [0.] + [a + (b - a) * (i + 1) / m for a, b in zip(joins, joins[1:]) for m in [max(1, round((b - a) / CHUNK))] for i in range(m)]
def start(way, i):
    """How far along it the origin of a length is. (The first of the Smoke Gallery's is a little way in, so that districts.py doesn't take the house fronts round its door for part of it.)"""
    return 5.2 if (way, i) == ("Smoke", 0) else 8.4 if (way, i) == ("Post", 0) else 7. if (way, i) == ("Dead", 0) else CUTS[way][i]
def within(name, q, more=.3, base=-8.):
    """Whether a place, in the map's own metres, is inside one of the ways or that close to it: what crosses it has to be left open there."""
    w = WAYS[name]
    for i in range(int(w.long / .5) + 1):
        c, wide, high, d = w.at(i * .5); e = q[0] - c.x, q[1] - c.y
        if abs(e[0] * d.x + e[1] * d.y) < .6 and abs(e[1] * d.x - e[0] * d.y) < wide + more and -more < q[2] - base - c.z < high + more: return True
    return False
def stands(layout, cave):
    """Where a cave stands in the map."""
    n, x, y, z, a, s = next(q for q in __import__(layout).P if q[0] == cave); return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, "Z") @ Matrix.Scale(s, 4)
OPEN = {}
def opened(cave, c):
    """Whether this bit of a cave's skin is where one of the crossings comes out: c in the cave's own metres."""
    if cave not in OPEN: OPEN[cave] = [stands(m, n).inverted() @ (WAYS[w].at(WAYS[w].long * e)[0] + V((0, 0, -8))) for (w, e), (m, n) in MOUTHS.items() if n == cave]
    return any(math.dist(c[:2], q[:2]) < 2.2 and c[2] < q.z + 3.4 for q in OPEN[cave])
SKEW = (-.2, .55, -.42)                            # how the caves' walls lie across the mouths of the Cut, the Cleft and the Main: metres on for every metre to the left
WATER, BEDDED, SIDE = -.14, -.72, 1.1            # in the drain: how high the water stands, how deep its bed is, and how wide the dry side is, all from the floor



def bridge_ends():
    """Where the rope bridge is tied: on the lip at each side of the Cleft's deep part, in the layouts' metres with heights from the railway's level."""
    w = WAYS["Cleft"]; deep = [q[0] for q in w.fine if q[3] < 1.9]; lo, hi = deep[0], [s for s in deep if w.at(s)[0].z < 1.9 and s < w.long * .62][-1]
    return [w.at(s)[0] + V((0, 0, .12)) for s in (lo - 1.4, hi + 1.4)]


def add(k):
    piece = k.piece; flat, rail = k.built["flat"], k.built["gaol_rail"]
    def skull(p, c, d, s=1., shade=.8):
        """A skull at c looking along d."""
        d = V(d).normalized(); e = V((-d.y, d.x, 0)); u = V((0, 0, 1)); g = []; m = 9
        for h, back, front, side in ((-.062, .045, .052, .046), (-.03, .083, .072, .064), (.012, .098, .076, .070), (.052, .088, .074, .066), (.084, .052, .040, .040)): g.append([c + (d * ((front if cos(t) > 0 else back) * cos(t)) + e * (side * sin(t))) * s + u * (h * s) for t in (2 * pi * i / m for i in range(m))])
        for a, b in zip(g, g[1:]): [p.face([a[i], a[(i + 1) % m], b[(i + 1) % m], b[i]], "CaveBone", shade, True, out=c) for i in range(m)]
        p.face(g[-1], "CaveBone", shade, True, out=c); front = lambda x, y, z: c + (d * x + e * y + u * z) * s
        for z0, z1, w, x, sh in ((-.066, -.050, .032, .064, .75), (-.092, -.069, .029, .060, .6)): p.face([front(x, -w, z0), front(x, w, z0), front(x + .004, w, z1), front(x + .004, -w, z1)], "CaveBone", shade * sh, out=c - d, both=False); [p.face([front(x, q * w, z0), front(x + .004, q * w, z1), front(-.01, q * (w + .012), z1), front(-.01, q * (w + .012), z0)], "CaveBone", shade * sh * .8, out=c, both=False) for q in (-1, 1)]
        for q in (-1, 1): p.face([front(.0785 - .006 * abs(y) / .02, q * .029 + y, z + .002) for y, z in ((-.019, -.012), (.0, -.021), (.019, -.013), (.021, .008), (.0, .017), (-.018, .010))], "Dark", 0, out=c - d, both=False)
        p.face([front(.0745, -.010, -.043), front(.0745, .010, -.043), front(.0775, 0, -.018)], "Dark", 0, out=c - d, both=False)
    def candle(p, c, h):
        p.tube([c, c + V((0, 0, h))], .024, "Paper", 7, .9); p.tube([c + V((0, 0, h)), c + V((0, 0, h + .05))], [.011, .002], "Lamp", 5)
    def shut(p, c, along, out, L, D, r, i):
        """What lies on a burial shelf: c the middle of it, on its floor; along and out which way it runs."""
        what = r.random(); u = V((0, 0, 1))
        if what < .34:  # wrapped
            q = [c + along * (L * (t - .5) * .86) + u * h for t, h in ((0, .10), (.1, .13), (.3, .17), (.5, .15), (.72, .12), (.9, .11), (1, .10))]; p.tube(q, [.06, .11, .19, .16, .12, .09, .05], "Cloth", 9, r.uniform(.5, .8)); [p.tube([c + along * (L * f) + u * .02 + out * .16, c + along * (L * f) + u * .31, c + along * (L * f) + u * .02 - out * .16], .012, "Strap" if "Strap" in k.MATS else "Cloth", 5, .4) for f in (-.22, .0, .2)]
        elif what < .56:  # a coffin, seen from the side
            a = math.degrees(math.atan2(along.y, along.x)); p.box(c + u * .17, (L * .9, D * .72, .32), "Planks", (0, 0, a), .015, shade=r.uniform(.45, .7)); p.box(c + u * .35, (L * .93, D * .78, .04), "Planks", (0, 0, a + (r.uniform(-7, 7) if r.random() < .4 else 0)), .01, shade=.6)
        elif what < .9:  # what was moved to make room
            n = r.randint(5, 9); [skull(p, c + along * (L * (.44 - .88 * (j + .5) / n) + r.uniform(-.03, .03)) - out * r.uniform(.1, .22) + u * .085, -out + along * r.uniform(-.5, .5), r.uniform(.95, 1.1), r.uniform(.35, .6)) for j in range(n)]
            for j in range(14): f = r.uniform(-.42, .42); a = c + along * (L * f) + out * r.uniform(-.05, .2) + u * r.uniform(.03, .16); b = a + along * r.uniform(.25, .4) * r.choice((-1, 1)) + out * r.uniform(-.1, .1) + u * r.uniform(-.02, .05); p.tube([a, a.lerp(b, .12), a.lerp(b, .88), b], [.03, .014, .014, .03], "CaveBone", 5, r.uniform(.4, .7))
    def sleeve(p, w, o, s0, s1, first, last):
        """A length of the Dead Road, from s0 to s1 metres along it. o: the model's own origin."""
        r = p.rnd; S = [s0]; long = False; tiled = w is WAYS["Mourners"]; way = next(n for n in WAYS if WAYS[n] is w); soot = .5 if way == "Smoke" else .8 if way == "Post" else 1.
        while S[-1] < s1 - .05:
            q = w.kind(S[-1]); d = (.5 if long else 2.0) if q == "shelves" else .5 if q in ("stair", "pit") else .8; long = not long if q == "shelves" else True
            stop = min([a for a, _ in w.kinds if a > S[-1] + .05] + [s1]); S.append(min(S[-1] + d, stop) if stop - S[-1] - d > .3 else stop)
        def ring(s): c, wide, high, d = w.at(s); return c - o, wide, high, V((-d.y, d.x, 0)), d
        for a, b in zip(S, S[1:]):
            kind = w.kind((a + b) / 2); A, B = ring(a), ring(b); mid = (A[0] + B[0]) / 2 + V((0, 0, 1.2)); u = V((0, 0, 1)); g = r.uniform(.55, .8) * soot
            tone = lambda q: g * (1 + .5 * N((q + o) * .35)) * (.72 + .28 * min(1, max(0, (q.z - A[0].z) / 1.0)))
            put = lambda q, mat, sh=1.: p.face(q, mat, [tone(v) * sh for v in q], out=sum(q, V((0, 0, 0))) / len(q) * 2 - mid, both=False)
            top = lambda R: max(1.3, R[2] - min(R[1], 1.35) * .85); low = -.75 if kind == "drain" else 0.
            for sd in (-1, 1):
                at = lambda R, z, out=0.: R[0] + R[3] * (sd * (R[1] + out)) + u * z
                if kind == "pit": h = [-R[0].z - o.z + .02 for R in (A, B)]; put([at(A, 0), at(B, 0), at(B, h[1]), at(A, h[0])], "MossStone"); continue
                hole = kind == "shelves" and b - a > 1.2 and not (r.random() < .08); z = low
                if hole:
                    D = .66; H = [(.28, .82), (1.0, 1.52)]
                    for z0, z1 in H:
                        put([at(A, z), at(B, z), at(B, z0), at(A, z0)], "MossStone"); z = z1; put([at(A, z0, D), at(B, z0, D), at(B, z1, D), at(A, z1, D)], "Brick", .45)
                        p.face([at(A, z0), at(B, z0), at(B, z0, D), at(A, z0, D)], "Stone", .5, out=mid - u * 9, both=False); p.face([at(A, z1), at(B, z1), at(B, z1, D), at(A, z1, D)], "Stone", .25, out=mid + u * 9, both=False)
                        for R, S_ in ((A, B), (B, A)): p.face([at(R, z0), at(R, z0, D), at(R, z1, D), at(R, z1)], "Brick", .4, out=R[0] * 2 - S_[0] + R[3] * sd * 2, both=False)
                        c = (at(A, z0, D / 2) + at(B, z0, D / 2)) / 2; e = (B[0] - A[0]).normalized(); shut(p, c, e, A[3] * sd, (B[0] - A[0]).length, D, r, 0); p.box((at(A, z0 - .03, -.02) + at(B, z0 - .03, -.02)) / 2, ((B[0] - A[0]).length + .05, .1, .08), "Stone", (0, 0, math.degrees(math.atan2(e.y, e.x))), .012, shade=.7)
                if tiled:  # green up to the rail, white above it
                    put([at(A, 0), at(B, 0), at(B, 1.1), at(A, 1.1)], "TileGreen"); put([at(A, 1.1), at(B, 1.1), at(B, top(B)), at(A, top(A))], "TileWhite")
                    e = B[0] - A[0]; p.beam(at(A, 1.12, -.02), at(B, 1.12, -.02), .07, "Stone", .09, bev=.01, shade=.35)
                else: put([at(A, z), at(B, z), at(B, top(B)), at(A, top(A))], "Plate" if kind == "post" else "MossStone" if kind not in ("brick", "pipe", "line") else "Brick")
                if kind == "skulls":  # rows of them, with the ends of long bones between
                    n = max(1, round((at(B, 0) - at(A, 0)).length / .19))
                    for row in range(int((top(A) - .25) / .3)):
                        z = .22 + row * .3
                        for i in range(n):
                            f = (i + .5) / n; c = at(A, z).lerp(at(B, z), f); face = (A[0] - at(A, 0)).lerp(B[0] - at(B, 0), f)
                            if r.random() > .05: skull(p, c + face.normalized() * .04 + u * r.uniform(-.012, .012), face + A[4] * r.uniform(-.5, .5), r.uniform(.95, 1.12), r.uniform(.5, .95))
                            for t in (.0, .5): q = at(A, z + .15).lerp(at(B, z + .15), f + (t - .25) / n); d = face.normalized(); e = V((-d.y, d.x, 0)); R_ = r.uniform(.032, .044); p.face([q + d * r.uniform(.03, .05) + (e * cos(j * pi / 3) + u * sin(j * pi / 3)) * R_ for j in range(6)], "CaveBone", r.uniform(.4, .8), out=q - d, both=False)
            if kind != "pit":  # the vault
                n = 10; arc = lambda R: [R[0] + R[3] * (R[1] * cos(pi * j / n)) + u * (top(R) + (R[2] - top(R)) * sin(pi * j / n)) for j in range(n + 1)]; X, Y = arc(A), arc(B)
                for j in range(n): put([X[j], Y[j], Y[j + 1], X[j + 1]], "TileWhite" if tiled else "Plate" if kind == "post" else "Brick" if kind != "shelves" or b - a > 1.2 else "MossStone", .8)
                if kind == "post" and round(a / .8) % 2 == 0: p.tube([X[0] - u * top(A)] + [q.lerp(A[0] + u, .015) for q in X] + [X[-1] - u * top(A)], .07, "Iron", 6, .7)
                if kind == "line" and round(a / .8) % 6 == 0: centring(p, A, top(A))
                if tiled and round(a / .8) % 7 == 0 or kind == "shelves" and b - a < 1.2 or kind == "drain" and round(a / .8) % 4 == 0: p.tube([X[0] - u * (top(A) - low)] + [q.lerp(A[0] + u, .02) for q in X] + [X[-1] - u * (top(A) - low)], .11, "Stone", 6, .6)
            if kind in ("stair", "pit"): continue
            e = lambda R, v, z=0.: R[0] + R[3] * v + u * z
            for R, S_ in ((A, a), (B, b)):  # each end of the water: a wall, and steps up out of it
                if kind == "drain" and any(abs(S_ - q) < .02 for q in w.span("drain")[0]):
                    way_ = R[4] * (1 if R is A else -1); c = 1.9 - SIDE; p.face([e(R, -1.94, BEDDED - .05), e(R, c, BEDDED - .05), e(R, c, .01), e(R, -1.94, .01)], "MossStone", .5, out=R[0] - way_ * 9, both=False)
                    for q, h in ((.2, -.24), (.6, -.48)): v = e(R, -.6) + way_ * q; p.box(V((v.x, v.y, R[0].z + (h + BEDDED) / 2)), (.42, 1.4, h - BEDDED), "Stone", (0, 0, math.degrees(math.atan2(R[4].y, R[4].x))), .012, shade=.6)
            if kind == "drain":  # a dry side to the left of you as you go towards the Docks, and the water
                c = 1.9 - SIDE; p.face([e(A, c), e(B, c), e(B, 1.92), e(A, 1.92)], "Stone", g, out=mid - u * 9, both=False); p.face([e(A, c, BEDDED), e(B, c, BEDDED), e(B, c), e(A, c)], "MossStone", g * .7, out=e(A, 9), both=False); p.face([e(A, -1.92, BEDDED), e(B, -1.92, BEDDED), e(B, c, BEDDED), e(A, c, BEDDED)], "MossStone", .4, out=mid - u * 9, both=False)
                p.box((e(A, c + .1, .0) + e(B, c + .1, .0)) / 2, ((B[0] - A[0]).length + .02, .24, .08), "Stone", (0, 0, math.degrees(math.atan2(A[4].y, A[4].x))), .015, shade=.8)
            elif way in VENTS and max(A[1], B[1]) > 2.2:  # round the grating, in small pieces
                x, y, turn, _ = VENTS[way]; t = math.radians(turn); n = round(2 * max(A[1], B[1]) / .22); m = 4
                for i in range(n):
                    for j in range(m):
                        q = [e(A, -A[1] - .02 + (2 * A[1] + .04) * f).lerp(e(B, -B[1] - .02 + (2 * B[1] + .04) * f), h) for f, h in ((i / n, j / m), (i / n, (j + 1) / m), ((i + 1) / n, (j + 1) / m), ((i + 1) / n, j / m))]; v = (q[0] + q[2]) / 2 + o - V((x, y, 0))
                        if abs(v.x * cos(t) + v.y * sin(t)) > VENT[0] + .12 or abs(v.y * cos(t) - v.x * sin(t)) > VENT[1] + .12: p.face(q, "Stone", g * .9, out=mid - u * 9, both=False)
            else: p.face([e(A, -A[1] - .02), e(B, -B[1] - .02), e(B, B[1] + .02), e(A, A[1] + .02)], "Stone" if kind != "skulls" else "MossStone", [g * .9] * 4, out=mid - u * 9, both=False)
        treads(p, w, o, s0, s1); ends(p, w, o, s0, s1)
        if way in LONG: track(p, way, o, s0, s1); joint(p, w, o, s0, s1, False)
        if w is WAYS["Main"]: plumbing(p, w, o, s0, s1)
        if way == "Convict": manacles(p, w, o, s0, s1)
        for end in (0, 1):
            if (way, end) in MOUTHS and (last if end else first):
                c, wide, high, e, d = ring(s1 if end else s0); u = V((0, 0, 1)); m = 14; t = max(1.3, high - min(wide, 1.35) * .85)
                flange(p, [c + e * (wide * (1 - 2 * j / 6)) for j in range(6, 0, -1)] + [c + e * wide + u * (t * j / 3) for j in range(3)] + [c + e * (wide * cos(pi * j / m)) + u * (t + (high - t) * sin(pi * j / m)) for j in range(m + 1)] + [c - e * wide + u * (t * j / 3) for j in (2, 1)], way, end, o, "CaveRock")
        if last and w is WAYS["Main"]:  # it comes out through the side of the Terraces' cave
            c, wide, high, e, d = ring(s1); u = V((0, 0, 1)); m = 14; t = max(1.3, high - min(wide, 1.35) * .85); q = [c + e * wide - u * .05] + [c + e * (wide * cos(pi * j / m)) + u * (t + (high - t) * sin(pi * j / m)) for j in range(m + 1)] + [c - e * wide - u * .05]; h = c + u * .9
            far = [h + (v - h) * 3. + d * ((v - h).dot(e) * 3. * SKEW[2] - .45) for v in q]
            for j in range(len(q)): i = (j + 1) % len(q); p.face([q[j], q[i], far[i], far[j]], "CaveRock", .4, out=c - d * 9, both=False)
    def manacles(p, w, o, s0, s1):
        """The chain they were led along by, slack between its rings, down the right-hand wall."""
        u = V((0, 0, 1)); a, b = max(s0, 1.), min(s1, w.long - 1.); n = max(1, round((b - a) / 2.2))
        def wall(s, z, out): c, wide, _, d = w.at(s); return c - o - V((-d.y, d.x, 0)) * (wide - out) + u * z
        for i in range(n):
            s, t = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; q = [wall(s + (t - s) * j / 8, 1.12 - .26 * sin(pi * j / 8), .07) for j in range(9)]; p.tube(q, .022, "Iron", 6, .8)
            p.box(wall(s, 1.15, .02), (.16, .16, .2), "Iron", (0, 0, w.heading(s)), .01, shade=.8); c = wall(s, 1.1, .09); d = w.at(s)[3]; p.tube([c + d * (.07 * cos(2 * pi * j / 10)) + u * (.07 * sin(2 * pi * j / 10)) for j in range(11)], .013, "Iron", 5)
    def plumbing(p, w, o, s0, s1):
        """The great pipe along the left of the Main, and the small ones on the right."""
        a, b = max(s0, 5.), min(s1, w.long - 5.); u = V((0, 0, 1)); m = max(2, round((b - a) / .7)); S = [a + (b - a) * i / m for i in range(m + 1)]
        def wallside(sd, s, z, out):  # so far out from the wall on that side, and so high
            c, wide, high, d = w.at(s); return c - o + V((-d.y, d.x, 0)) * sd * (wide - out) + u * z
        side = lambda s, z, out: wallside(1, s, z, out); other = lambda s, z, out: wallside(-1, s, z, out)
        p.tube([side(s, .72, .46) for s in S], .33, "Iron", 16, .75)
        for x, f in ((5., 1), (w.long - 5., -1)):  # where it goes into the floor
            if abs(x - a) < .01 or abs(x - b) < .01: p.tube([side(x + f * .02, .72, .46), side(x - f * .35, .69, .46), side(x - f * .5, .5, .46), side(x - f * .55, -.3, .46)], .33, "Iron", 16, .75)
        for i in range(math.ceil(a / 2.8), math.floor(b / 2.8) + 1):  # its joints, and what it stands on
            s = i * 2.8; q = side(s, .72, .46); d = w.at(s)[3]; e = V((d.y, -d.x, 0)); turn = (0, 0, math.degrees(math.atan2(d.y, d.x))); p.tube([q - d * .07, q + d * .07], .42, "Iron", 18, .6); p.box(side(s + .6, .2, .46), (.24, .62, .5), "Brick", turn, .01, shade=.6)
            if i % 4 == 1:  # a wheel to shut it off by, and a gauge
                g = q + d * .9; p.tube([g + u * .3, g + u * .62], .05, "OldBrass", 8); p.tube([g + u * .62 + (d * cos(t) + e * sin(t)) * .24 for t in (pi * j / 8 for j in range(17))], .022, "Iron", 6, .6, cap=False); [p.beam(g + u * .62 - v * .24, g + u * .62 + v * .24, .02, "Iron") for v in (d, e)]
                h = q - d * .6 + u * .42; p.tube([h - u * .12, h], .025, "OldBrass", 6); p.tube([h + u * .1 - e * .03, h + u * .1 + e * .04], .11, "OldBrass", 14); p.tube([h + u * .1 + e * .035, h + u * .1 + e * .046], .088, "Paper", 14, .9)
        for z, out, size in ((1.62, .10, .055), (1.80, .12, .04), (1.36, .09, .03)): p.tube([other(s, z, out) for s in S], size, "OldBrass" if size < .05 else "Iron", 8, .7)
        for i in range(math.ceil(a / 1.9), math.floor(b / 1.9) + 1): d = w.at(i * 1.9)[3]; p.box(other(i * 1.9, 1.6, .06), (.05, .14, .56), "Iron", (0, 0, math.degrees(math.atan2(d.y, d.x))), .004)
    ROPE = "Strap" if "Strap" in k.MATS else "Cloth"
    def centring(p, R, t):
        """The timber arch bricklayers build a tunnel over. These were never struck."""
        c, wide, high, e, d = R; u = V((0, 0, 1)); Q = [c + e * ((wide - .16) * cos(pi * j / 8)) + u * (t + (high - t - .16) * sin(pi * j / 8)) for j in range(9)]
        for a, b in zip(Q, Q[1:]): p.beam(a, b, .2, "Planks", .16, bev=.012, shade=p.rnd.uniform(.5, .75))
        for sd in (-1, 1): p.beam(c + e * sd * (wide - .16), c + e * sd * (wide - .16) + u * t, .2, "Planks", .2, bev=.012, shade=.6)
        p.beam(Q[1], Q[7], .16, "Planks", .14, bev=.01, shade=.55)
    def track(p, way, o, s0, s1):
        """The rails the mail cars ran on, or the ones that were never finished."""
        w = WAYS[way]; r = p.rnd; g = .42 if way == "Post" else .74; step = .8 if way == "Post" else .85; u = V((0, 0, 1)); stairs = w.span("stair") + ([] if way == "Post" else w.span("brick")); no = lambda s: any(a - .3 < s < b + .3 for a, b in stairs) or s < 2.2 or s > w.long - 4.
        n = max(1, round((s1 - s0) / step)); S = [s0 + (s1 - s0) * i / n for i in range(n + 1)]
        at = lambda s, v, z: (lambda c, d: c - o + V((-d.y, d.x, 0)) * v + u * z)(w.at(s)[0], w.at(s)[3])
        for i, (a, b) in enumerate(zip(S, S[1:])):
            m = (a + b) / 2
            if no(m): continue
            if way == "Post" or r.random() < .88: p.box(at(m, 0, .02), (.2, g * 2 + .5, .07), "Planks", (0, 0, w.heading(m) + r.uniform(-2, 2)), .012, shade=r.uniform(.4, .75))
            if way == "Post" or abs(((m + 11) % 61) - 30) < 24: [p.beam(at(a, q * g, .075), at(b, q * g, .075), .05, "Iron", .06, bev=.006, shade=1.) for q in (-1, 1)]
    def joint(p, w, o, s0, s1, alive, rings=None):
        """Where iron or brick has been broken through: a torn edge, so that there is no seeing out between one and the other."""
        for s in (s0, s1):
            if s < .01 or s > w.long - .01 or (w.kind(s - .05) in ALIVE) == (w.kind(s + .05) in ALIVE): continue
            c, wide, high, d = w.at(s); c = c - o; e = V((-d.y, d.x, 0)); u = V((0, 0, 1)); away = d * (1 if s == s0 else -1)  # into this length
            if alive: q = rings[0 if s == s0 else -1][0]
            else: m = 14; t = max(1.3, high - min(wide, 1.35) * .85); q = [c + e * (wide * (1 - 2 * j / 6)) for j in range(6, 0, -1)] + [c + e * wide + u * (t * j / 3) for j in range(3)] + [c + e * (wide * cos(pi * j / m)) + u * (t + (high - t) * sin(pi * j / m)) for j in range(m + 1)] + [c - e * wide + u * (t * j / 3) for j in (2, 1)]
            h = c + u * high * .4; far = [h + (v - h) * 1.55 + away * .02 for v in q]
            for j in range(len(q)): i = (j + 1) % len(q); p.face([q[j], q[i], far[i], far[j]], "Earth" if alive else "Brick", .35, out=c + away * 9, both=False)
    SKIN = {}
    def flange(p, q, way, end, o, mat):
        """Rock from round a mouth to close behind the skin of the cave it opens in, wherever that is, so that nothing shows past the hole's ragged edge. q: round the mouth."""
        w = WAYS[way]; c, wide, high, d = w.at(w.long * end); d = d if end else -d; layout, cave = MOUTHS[way, end]; m = c + V((0, 0, high * .4))
        if cave not in SKIN: M = stands(layout, cave); g = k.get(cave); SKIN[cave] = BVHTree.FromPolygons([M @ v.co + V((0, 0, 8)) for v in g.vertices], [tuple(f.vertices) for f in g.polygons])
        rings = [[v + o for v in q]]
        for size in (2.6, 3.5, 4.5, 5.6, 6.8):
            row = []
            for v in rings[0]:
                e = v - m; e -= d * e.dot(d); f = m + e.normalized() * max(size, e.length + .3); hit = SKIN[cave].ray_cast(f - d * 9, d, 18.)[0]; row.append((f, hit and (hit - f).dot(d) - .22))
            known = [h for _, h in row if h is not None]; rings.append([f + d * (min(h, 7.) if h is not None else min(known + [-.4])) for f, h in row] if size > 3 or len(known) == len(row) else None)
        rings = [r for r in rings if r]
        if (way, end) == ("Dead", 1): rings = [[V((v.x, v.y, max(v.z, c.z - .5))) for v in r] for r in rings]  # the Gullet runs close underneath
        for A, B in zip(rings, rings[1:]):
            for j in range(len(A)): i = (j + 1) % len(A); p.face([A[j] - o, A[i] - o, B[i] - o, B[j] - o], mat, .4, out=c - o - d * 9, both=False)
    def treads(p, w, o, s0, s1):
        for a, b in w.span("stair") + w.span("pit"):
            if b < s0 or a >= s1: continue
            A, B = w.at(a), w.at(b); n = round(abs(B[0].z - A[0].z) / .18)
            for i in range(n):
                s = a + (b - a) * (i + .5) / n
                if not s0 <= s < s1: continue
                c, wide, _, d = w.at(s); up = B[0].z > A[0].z; z = A[0].z + (B[0].z - A[0].z) * ((i + 1) if up else i) / n; p.box(V((c.x, c.y, z - .15)) - o, ((b - a) / n + .05, 2 * wide + .04, .3), "Planks" if w in (WAYS["Cut"], WAYS["Navvy"]) else "Plate" if w is WAYS["Post"] else "Stone", (0, 0, math.degrees(math.atan2(d.y, d.x))), .012, shade=p.rnd.uniform(.55, .85))
    def ends(p, w, o, s0, s1):
        """Where a way comes up into the open: the wall over the arch, and a kerb and railings round the pit."""
        for a, b in w.span("pit"):
            u = V((0, 0, 1)); q = w.at(b)[0].z
            if s0 <= a + .01 < s1 or s0 < a < s1:
                c, wide, high, d = w.at(a); s = V((-d.y, d.x, 0)); c = c - o; g = q - o.z; m = 10; t = max(1.3, high - min(wide, 1.35) * .85); arc = [c + s * (wide * cos(pi * j / m)) + u * (t + (high - t) * sin(pi * j / m)) for j in range(m + 1)]
                for x, y in zip(arc, arc[1:]): p.face([x, y, V((y.x, y.y, g + .01)), V((x.x, x.y, g + .01))], "MossStone", .6, out=c - d * 9 + u, both=False)
                angle = math.degrees(math.atan2(d.y, d.x)); p.box(V((c.x, c.y, g + .14)) - d * .14, (.3, 2 * wide + .6, .34), "Stone", (0, 0, angle), .03, shade=.8); e = w.at(b)[0] - o
                for sd in (-1, 1): m_ = (c + e) / 2 + s * sd * (wide + .14); p.box(V((m_.x, m_.y, g + .14)), ((b - a) + .1, .28, .34), "Stone", (0, 0, angle), .03, shade=.8); f = lambda v: V((v.x, v.y, g + .3)) + s * sd * (wide + .14); rail(p, [f(c), f(e)], .8)
                rail(p, [V((c.x, c.y, g + .3)) - d * .14 + s * sd * (wide + .14) for sd in (-1, 1)], .8)

    def swallowed(p, w, o, s0, stop, steps, soft):
        """The skin of the Gullet, three times as fine as what stands in it. Somebody built this as a tunnel once: where the flesh is torn or hasn't closed yet, the old
        brick lining is behind it, still a true arch. The flesh is the same shape as gullet() makes, and only draws back from the brick."""
        n, u, T = 90, V((0, 0, 1)), k.MATS["Brick"][0]; more = steps * 3; tints = k.blight_kit; rows = []; sm = lambda t: k.smooth01(max(0., min(1., t)))
        for i in range(more + 1):
            s = s0 + (stop - s0) * i / more; c, wide, high, d = w.at(s); e = V((-d.y, d.x, 0)); f = soft(s); fold = abs(sin(pi * s / 1.35)) ** .6; pinch = f * (1 - k.smooth01(abs((s + 6) % 19 - 9.5) / 1.5)) if wide < 2.4 else 0.; row = []
            for j in range(n):
                t = 2 * pi * j / n; a, b = cos(t), sin(t); m = c + V((a * 2, b * 2, s * .5)); g = 1 + (.10 + .06 * f) * N(V((a * 1.6 + s * .5, b * 1.6, s * .4))) + .13 * f * (fold - .5) + .07 * f * N(m * 1.7) - .12 * pinch; arc = a * wide * 1.3, (b * high * 1.1 if b > 0 else 0)
                q = V((arc[0] + s * .3, arc[1], s)); torn = .8 * N(q * .40 + V((5, 0, 0))) + .22 * N(q * 1.0) + .04 * N(q * 3.); near = sm((torn + .24) / .26); hole = sm((torn - .02) / .16) * sm((b - .05) / .12) * sm((f - .25) / .4) * (1 - pinch); lip = sm((torn + .14) / .16) * (1 - hole) * sm(b * 4) * f
                fine = f * (.020 * N(q * 2.1) + .006 * N(q * 6.)); cord = f * sm(b * 5) * .045 * max(0, 1 - abs(N(q * .8 + V((0, 9, 0)))) / .10) ** 1.2   # veins that stand out of it, on a finer scale than the ropes
                def at(g): return c - o + (e * (a * wide * g) + u * (.25 + (high - .25) * b ** .8 * g) if b >= 0 else e * (a * wide * g * .98) + u * (.25 * (1 + b) ** 1.5 + .03 * N(V((a * 3, s, 1)))))
                if f > .02 and b > 0: z = sm(b * 5) * f; flat = 1.012 - .10 / wide; g = g + (min(g, flat) - g) * z; g += (flat - g) * near * z; g += (.19 * hole - .035 * lip) / wide - (fine + cord) * 1.8 / wide * (1 - hole)
                z = N(q * .23 + V((0, 0, 40))) * .9 + .4 * N(q * .9); dark = sm((z - .04) / .34); hot = sm((N(q * .5 + V((30, 0, 0))) - .12) / .3) * (1 - dark); ill = sm(N(q * .34 + V((0, 60, 0))) * 2.4) * .8
                h = [x + (y - x) * dark for x, y in zip(tints.LIVER, tints.TAR)]; h = [x + (y - x) * hot * .8 for x, y in zip(h, tints.RAW)]; h = [x + (y - x) * ill * (1 - .6 * dark) for x, y in zip(h, tints.BRUISE)]; h = [x + (y - x) * min(1, cord * 9) * .6 for x, y in zip(h, tints.SINEW)]; h = [min(1, x * 2.1 * (1 - .55 * lip) * (.8 if b < 0 else 1)) for x in h]
                row.append((at(g), at(1.012), hole, (*h, sm(b * 3) * (1 - hole) * (1 - lip) * f), t))
            rows.append((row, s, f, c - o + u * high * .45, wide, high))
        for (A, s, f, ca, wide, high), (B, s_, f_, cb, *_) in zip(rows, rows[1:]):
            m = (ca + cb) / 2; r = p.rnd
            for j in range(n):
                h = (j + 1) % n; q = [A[j], A[h], B[h], B[j]]; hole = [v[2] for v in q]; under = j >= n / 2; v = [v[0] for v in q]; c = sum(v, V((0, 0, 0))) / 4; alive = (f + f_) / 2 > .5 + .35 * N(V((j / 3 * .5, s * .6, 7))); g = 2 * pi * (wide + high) / 4
                if alive and min(hole) < .97: p.face(v, "BlightFlesh", [x[3] for x in q], True, [(j_ / n * g / 3.4, t / 3.4) for t, j_ in ((s, j), (s, j + 1), (s_, j + 1), (s_, j))], out=c * 2 - m, both=False)
                elif not alive: L = 3; p.face(v, "Earth" if under or N(V((j * .3, s * 2, 3))) > .35 else "CaveRock", [min(1, max(.15, (.5 + .4 * N((x + o) * .7)) * (.7 if under else 1))) for x in v], True, [(t / L * 1.4, j_ / n * g / L * 1.4) for t, j_ in ((s, j), (s, j + 1), (s_, j + 1), (s_, j))], out=c * 2 - m, both=False)
                if max(hole) > .02: v = [x[1] for x in q]; c = sum(v, V((0, 0, 0))) / 4; p.face(v, "Brick", [max(.2, .95 * x[2] ** .5 * (.8 + .3 * N(x[1] + o))) for x in q], True, [(t / T, j_ / n * g / T) for t, j_ in ((s, j), (s, j + 1), (s_, j + 1), (s_, j))], out=c * 2 - m, both=False)
        lo, hi = w.span("belly")[0][0], w.span("belly")[-1][1]; lo, hi = lo - 1.5, hi + 2.5; S = [s for s in (s0 + i * .74 for i in range(int((stop - s0) / .74) + 1)) if lo < s < hi]   # the line it was laid for: sleepers and rails, half taken in
        def on(s, v, z): c, _, _, d = w.at(s); return c - o + V((-d.y, d.x, 0)) * v + u * z
        for i, s in enumerate(S):
            if p.rnd.random() < .82: p.box(on(s, 1.55, .0 + .025 * N(V((s, 0, 0)))), (.24, 2.3, .13), "Planks", (p.rnd.uniform(-3, 3), p.rnd.uniform(-2, 2), w.heading(s) + p.rnd.uniform(-7, 7)), .012, shade=p.rnd.uniform(.25, .5))
        if len(S) > 3:
            for q in (-.72, .72): p.tube([on(S[0] + (S[-1] - S[0]) * i / 40, 1.55 + q + .10 * N(V((i * .16, q, 5))), .085 + .10 * N(V((i * .13, q * 9, 1)))) for i in range(41)], .042, "Iron", 6, .6)

    def gullet(p, w, o, s0, s1):
        """A length of the Gullet: dug at both ends, and in between not dug at all. Or of the Robbers' Cut, which is all dug, or of the Cleft, which nobody dug."""
        r = p.rnd; u = V((0, 0, 1)); rock = w is WAYS["Cleft"]; n = 48 if rock else 30; spots = [a for a, b in w.span("pit")]; stop = min([s1] + spots); steps = max(2, round((stop - s0) / .45)); rings = []
        def soft(s):  # how much of it is alive here
            if not w.span("flesh"): return 0.
            lo, hi = w.span("flesh")[0][0], w.span("flesh")[-1][1]; return k.smooth01((s - lo + 1.5) / 3.) * k.smooth01((hi - s + 1.5) / 3.)
        for i in range(steps + 1):
            s = s0 + (stop - s0) * i / steps; c, wide, high, d = w.at(s); e = V((-d.y, d.x, 0)); f = soft(s); fold = abs(sin(pi * s / 1.35)) ** .6; pinch = f * (1 - k.smooth01(abs((s + 6) % 19 - 9.5) / 1.5)) if wide < 2.4 else 0.; q = []
            for j in range(n):
                t = 2 * pi * j / n; a, b = cos(t), sin(t); m = c + V((a * 2, b * 2, s * .5)); g = 1 + (.10 + .06 * f) * N(V((a * 1.6 + s * .5, b * 1.6, s * .4))) + .13 * f * (fold - .5) + .07 * f * N(m * 1.7) - .12 * pinch + (.22 * N(V((a * 1.1 + s * .13, b * 1.3, s * .09))) + .05 * N(V((a * 4, b * 4, s * .7))) if rock and wide > 2 else 0.)
                if b >= 0: v = e * (a * wide * g) + u * (.25 + (high - .25) * b ** .8 * g)
                else: v = e * (a * wide * g * .98) + u * (.25 * (1 + b) ** 1.5 + .03 * N(V((a * 3, s, 1))))
                q.append(c - o + v)
            rings.append((q, c - o + u * high * .45, s, f, pinch))
        if w is WAYS["Gullet"]: swallowed(p, w, o, s0, stop, steps, soft)
        else:
            round_ = lambda R: sum((R[j] - R[j - 1]).length for j in range(n)) if rock else 9.
            for (A, ca, s, f, _), (B, cb, s_, f_, _) in zip(rings, rings[1:]):
                ga, gb = round_(A), round_(B)
                for j in range(n):
                    h = (j + 1) % n; q = [A[j], A[h], B[h], B[j]]; m = (ca + cb) / 2; c = sum(q, V((0, 0, 0))) / 4; under = j >= n / 2; mat = "CaveFlesh" if (f + f_) / 2 > .5 + .35 * N(V((j * .5, s * .6, 7))) else ("Earth" if under or r.random() < .1 else "CaveRock")
                    L = 9 if mat == "CaveFlesh" else 3; p.face(q, mat, [min(1, max(.15, (.5 + .4 * N((v + o) * .7)) * (.7 if under else 1))) for v in q], True, [(t / L * 1.4, i / n * g / L * 1.4) for t, i, g in ((s, j, ga), (s, j + 1, ga), (s_, j + 1, gb), (s_, j, gb))], out=c * 2 - m, both=False)
        def vein(path, thick, seed):  # a living cord: it wanders, swells, and thins away at both ends
            line = k.curve(path, .12); m = len(line) - 1
            heart = lambda q: min((c for _, c, *_ in rings), key=lambda c: (c - q).length); deep = lambda i: .22 * max(0, 1 - min(i, m - i) / 7) ** 1.5
            line = [q + (q - heart(q)).normalized() * deep(i) + V([.07 * N(V((i * .13, seed, h))) + .04 * N(V((i * .41, seed, h + 9))) for h in (0, 20, 40)]) for i, q in enumerate(line)]  # its ends go into the wall
            p.tube(line, [thick * (.35 + .65 * min(1, i / 9, (m - i) / 9)) * (1 + .7 * N(V((i * .16, seed, 77)))) for i in range(m + 1)], "CaveVein", 12 if w is WAYS["Gullet"] else 8, .26 if w is WAYS["Gullet"] else .5)
        if stop < s1:  # and where the arch opens into the pit
            q, c, *_ = rings[-1]; d = w.at(stop)[3]; m = c - u * .3; wider = [m + (v - m) * 1.25 - d * .06 for v in q]
            for j in range(n): h = (j + 1) % n; p.face([q[j], q[h], wider[h], wider[j]], "Earth", .4, out=c - d * 9, both=False)
        if w in (WAYS["Post"], WAYS["Dead"]): joint(p, w, o, s0, s1, True, rings); track(p, "Post" if w is WAYS["Post"] else "Dead", o, s0, s1)
        elif w is WAYS["Navvy"]:
            if s0 < .01: flange(p, rings[0][0], "Navvy", 0, o, "CaveRock")
            if s1 > w.long - .01: flange(p, rings[-1][0], "Navvy", 1, o, "CaveRock")
        elif stop > w.long - .01:  # it comes out through the side of a cave, which is not square to it
            q, c, *_ = rings[-1]; d = w.at(stop)[3]; m = c - u * .3; side = V((-d.y, d.x, 0)); far = lambda v: (6.2, .12) if w is WAYS["Cut"] and (v - m).dot(side) > 0 else (3.2, SKEW[w is WAYS["Cleft"]]); wider = [m + (v - m) * far(v)[0] + d * ((v - m).dot(side) * far(v)[0] * far(v)[1] - .45) for v in q]  # (the Infirmary's cave bends away on the left)
            for j in range(n): h = (j + 1) % n; p.face([q[j], q[h], wider[h], wider[j]], "CaveRock", .4, out=c - d * 9, both=False)
        if s0 < .01 and w not in (WAYS["Navvy"], WAYS["Post"], WAYS["Dead"]):  # packed earth round the hole they made, so that nothing shows past its ragged edge
            q, c, *_ = rings[0]; d = w.at(0)[3]; m = c - u * .3; wider = [m + (v - m) * (1.9 if w is WAYS["Gullet"] else 1.35 if w is WAYS["Cut"] else 3.2) + d * .25 for v in q]
            for j in range(n): h = (j + 1) % n; p.face([q[j], q[h], wider[h], wider[j]], "Earth", .4, out=c + d * 9, both=False)
        for i, (q, c, s, f, pinch) in enumerate(rings[:-1]):
            if f > .6 and (i % 6 == 0 or pinch > .9):  # what holds it open: never quite square across it
                if i + 3 < len(rings) and i > 2: cut = r.uniform(.7, 1.); m_ = round(n // 2 * cut); flip = r.random() < .5; vein([rings[min(len(rings) - 1, max(0, i + round(3.4 * N(V((j * .19, s, 3))))))][0][n // 2 - j if flip else j].lerp(c, .008) for j in range(0, m_ + 1, 2)], (.05 + .05 * r.random()) * (1.8 if pinch > .9 else 1), s)
            if f > .6 and w.kind(s) == "belly" and i % 5 == 2: rib = k.curve([v.lerp(c, .035) for v in q[:n // 2 + 1:3]], .3); p.tube(rib, [(.10 + .13 * abs(cos(pi * j / (len(rib) - 1)))) * (1 + .25 * N(V((j * .5, s, 5)))) for j in range(len(rib))], "CaveBone", 10, .9)
            if f < .3 and i % 5 == 2 and w.kind(s) == "dug":  # props and boards the prisoners stole
                a, wide, high, d = w.at(s); e = V((-d.y, d.x, 0)); a = a - o; b = math.degrees(math.atan2(d.y, d.x)); t = high * .93
                for sd in (-1, 1): p.beam(a + e * sd * wide * .93, a + e * sd * wide * .80 + u * t, .13, "Planks", .14, bev=.01, shade=r.uniform(.5, .8))
                p.box(a + u * t, (.16, wide * 1.9, .15), "Planks", (0, 0, b), .012, shade=.6); [p.box(a + u * (t + .1) + d * .9 + e * x, (2.0, .2, .03), "Planks", (0, 0, b + r.uniform(-3, 3)), .004, shade=r.uniform(.4, .7)) for x in (-.55, -.1, .4)]
        on = lambda q, j: q[int(math.floor(j)) % n].lerp(q[(int(math.floor(j)) + 1) % n], j - math.floor(j))
        for z in range(6):  # veins that run along it
            j0 = r.randrange(1, n // 2); path = [on(q, j0 + 2.2 * N(V((s * .13, z * 5, 1))) * 2).lerp(c, .012) for q, c, s, f, _ in rings if f > .5]
            if len(path) > 6: vein(path, r.uniform(.03, .065), z * 9)
        if stop < s1:
            S = [stop + (s1 - stop) * i / 8 for i in range(9)]
            for a, b in zip(S, S[1:]):
                (ca, wa, _, d), (cb, wb, _, _) = w.at(a), w.at(b); e = V((-d.y, d.x, 0)); g = w.at(w.long)[0].z - o.z
                for sd in (-1, 1): A, B = ca - o + e * sd * wa, cb - o + e * sd * wb; p.face([A, B, V((B.x, B.y, g + .02)), V((A.x, A.y, g + .02))], "MossStone", .6, out=(A + e * sd * 9), both=False)
        treads(p, w, o, s0, s1); ends(p, w, o, s0, s1)

    for name, make in (("Road", sleeve), ("Gullet", gullet), ("Mourners", sleeve), ("Cut", gullet), ("Cleft", gullet), ("Canal", sleeve), ("Main", sleeve), ("Smoke", sleeve), ("Navvy", gullet), ("Convict", sleeve), ("Post", None), ("Dead", None)):
        w, cuts = WAYS[name], CUTS[name]
        for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
            def fn(p, w=w, a=a, b=b, make=make or (gullet if w.kind((a + b) / 2) in ALIVE else sleeve), o=w.at(start(name, i))[0].copy(), first=i == 0, last=i == len(cuts) - 2):
                make(p, w, o, a, b, *((first, last) if make is sleeve else ()))
            fn.__name__ = f"Wy_{name}_{i + 1}"; fn.__doc__ = f"The {dict(Road='Dead Road', Mourners='Mourners’ Way', Cut='Robbers’ Cut', Canal='Scenery Canal', Smoke='Smoke Gallery', Navvy='Navvies’ Crossing', Convict='Convicts’ Walk', Post='Post Tube', Dead='Dead Line').get(name, name)}, length {i + 1}."; piece(fn)
    @piece
    def Wy_Pillar(p):
        """Holds up the round room: skulls all the way to the roof, and candles somebody still lights. 4.7 m."""
        p.lathe((0, 0, 0), [(1.1, 0), (1.1, .22), (.78, .3), (.72, 3.9), (1.1, 4.5), (1.3, 4.9)], "Stone", 18, .6)
        for i in range(12):
            z = .42 + i * .29; n = 24
            for j in range(n): a = 2 * pi * (j + .5 * (i % 2)) / n; d = V((cos(a), sin(a), 0)); skull(p, d * .79 + V((0, 0, z)), d + V((-d.y, d.x, 0)) * p.rnd.uniform(-.4, .4), p.rnd.uniform(.98, 1.12), p.rnd.uniform(.55, .95))
        for j in range(17): a = p.rnd.uniform(0, 2 * pi); candle(p, V((.98 * cos(a), .98 * sin(a), .22)), p.rnd.uniform(.05, .24))
    @piece
    def Wy_Water(p):
        """8 m of the drain's water, along X. Nothing to bump into."""
        p.face([(-4.01, -1.37, 0), (4.01, -1.37, 0), (4.01, 1.37, 0), (-4.01, 1.37, 0)], "SewerWater", 1, both=False)
    @piece
    def Wy_Frame(p):
        """Timbers round the hole they broke in the bone. 2.4 m wide, 2.3 high; you go through along Y."""
        for q in (-1, 1): p.beam((q * 1.2, 0, 0), (q * 1.12, 0, 2.3), .2, "Planks", .22, bev=.02); p.beam((q * 1.35, .1, 0), (q * 1.5, .1, 1.2), .12, "Planks", .1, bev=.01)
        p.box((0, 0, 2.38), (2.9, .24, .22), "Planks", (0, 2, 0), .02, shade=.7)
    @piece
    def Wy_GateWall(p):
        """8 m of the graveyard's outer wall, with the way funerals went out by. As Works_Wall, but blind, with a door in black stone."""
        p.wall(8, 12, (0, 2.2, 0, 2.4, False), depth=.6, reveal="Stone"); p.box((0, -.06, 4.2), (6.7, .24, .22), "Stone", bev=.03); p.box((0, -.12, 11.75), (8, .7, .5), "Stone", bev=.05); [p.box((-3.75 + i * .5, -.2, 11.4), (.24, .3, .24), "Brick") for i in range(16)]
        for q in (-1, 1):
            p.box((q * 3.68, -.12, 6), (.64, .5, 12), "Brick", bev=.01, shade=.95); p.box((q * 3.68, -.14, .4), (.76, .66, .8), "Stone", bev=.04)
            p.box((q * 1.42, -.16, 1.35), (.5, .4, 2.7), "Stone", bev=.04, shade=.45); p.box((q * 1.42, -.2, .2), (.64, .54, .4), "Stone", bev=.04, shade=.45); p.lathe((q * 2.35, -.62, 0), [(.3, 0), (.3, .5), (.16, .6), (.12, .75), (.3, 1.05), (.34, 1.3), (.2, 1.42), (.06, 1.6), (0, 1.62)], "Stone", 16, .5)
        p.box((0, -.18, 2.86), (3.7, .5, .34), "Stone", bev=.05, shade=.45); p.face([(-1.9, -.3, 3.03), (1.9, -.3, 3.03), (0, -.3, 3.9)], "Stone", .5, out=(0, 9, 3), both=False); [p.beam((q * 1.95, -.2, 3.05), (0, -.2, 3.98), .16, "Stone", .4, bev=.02, shade=.4) for q in (-1, 1)]
        skull(p, V((0, -.36, 3.36)), V((0, -1, 0)), 2.4, .8)
        for i in range(8): x = 1.12; y = -.42 - i * .13; p.tube([(x, y, .1), (x, y, 2.15), (x, y, 2.28)], [.013, .013, .001], "Iron", 5)  # one leaf of the gate, folded back
        for z in (.25, 1.2, 2.05): p.beam((1.12, -.38, z), (1.12, -1.38, z), .03, "Iron", .04)
    @piece
    def Wy_PostDoor(p):
        """4 m of the trading floor's wall, as Hall_Wall, with the door to the Post Tube in it. Front at y = 0."""
        p.wall(4, 9, (0, 1.7, 0, 2.45, False), "Stone", .4)
        for q in (-1, 1): p.box((q * 1.42, -.03, 1.2), (.78, .08, 2.4), "Panel", bev=.01); p.box((q * .95, -.07, 1.25), (.18, .2, 2.5), "Planks", bev=.02); p.box((q * 1.42, -.05, .15), (.8, .14, .3), "Planks", bev=.02)
        p.box((0, -.08, 2.6), (2.3, .24, .2), "Planks", bev=.03); p.box((2, -.14, 4.4), (.5, .5, 8.8), "Stone", bev=.03); p.box((2, -.16, .4), (.66, .66, .8), "Stone", bev=.04); p.box((2, -.16, 7.6), (.66, .66, .3), "Stone", bev=.04); p.box((0, -.12, 8.5), (4, .5, .4), "Stone", bev=.05)
        for q in (-1, 1): p.tube([(q * 1.3, -.1, 2.7), (q * 1.3, -.1, 3.1), (q * 1.1, -.1, 3.3), (0, -.1, 3.3)], .06, "OldBrass", 8)  # little tubes, for what couldn't wait for a car
    def sack(p, c, s, turn, shade):
        d = V((cos(turn), sin(turn), 0)); p.tube([c - d * .34 * s + V((0, 0, .12 * s)), c - d * .22 * s + V((0, 0, .15 * s)), c + V((0, 0, .17 * s)), c + d * .2 * s + V((0, 0, .14 * s)), c + d * .3 * s + V((0, 0, .12 * s)), c + d * .4 * s + V((0, 0, .13 * s))], [.1 * s, .17 * s, .19 * s, .15 * s, .05 * s, .09 * s], "Cloth", 9, shade)
    @piece
    def Wy_PostCar(p):
        """An iron car of the Post Tube, lid up, with the mail still in it. 2.6 m along X, 1.2 wide. Origin on the floor between the rails."""
        r = p.rnd; n = 12; R_ = .56; ring = lambda x, f=1.: [V((x, R_ * f * cos(pi + pi * j / n), .82 + R_ * f * sin(pi + pi * j / n))) for j in range(n + 1)]
        for a, b in ((-1.15, 1.15),):
            A, B = ring(a), ring(b); I, J = ring(a, .92), ring(b, .92)
            for j in range(n): p.face([A[j], B[j], B[j + 1], A[j + 1]], "Plate", .7, out=(0, 0, .82), both=False); p.face([I[j], J[j], J[j + 1], I[j + 1]], "Plate", .35, out=(0, 0, -9), both=False)
            for x in (a, b): [p.face([V((x, 0, .82)), *ring(x)[j:j + 2]], "Plate", .6, both=True) for j in range(n)]
        for x in (-1.15, 1.15): p.tube(ring(x), .035, "Iron", 6); p.tube([(x - .09, 0, .74), (x + .09, 0, .74)], .3, "Strap" if "Strap" in k.MATS else "Cloth", 12, .3)  # the leather that sealed it
        for q in (-1, 1): p.beam((-1.15, q * R_, .83), (1.15, q * R_, .83), .05, "Iron", .04, bev=.006); [p.tube([(x, q * .37, .2), (x, q * .46, .2)], .14, "Iron", 12) for x in (-.7, .7)]
        for x in (-.7, .7): p.tube([(x, -.42, .2), (x, .42, .2)], .025, "Iron", 6)
        for j in range(5): a, b = [V((x, .56 + .5 * sin(t) * .55, .86 + .62 * (1 - cos(t)) * .9)) for x, t in ((-1.1, .3 * j), (-1.1, .3 * (j + 1)))]; p.face([a, V((1.1, a.y, a.z)), V((1.1, b.y, b.z)), b], "Plate", .6, both=True)
        for i in range(6): sack(p, V((-.85 + i * .33, r.uniform(-.15, .15), .55 + r.uniform(0, .16))), r.uniform(.9, 1.15), r.uniform(0, 6), r.uniform(.5, .85))
    @piece
    def Wy_Sacks(p):
        """Mail sacks thrown down in a heap, and letters round them. 1.8 m across."""
        r = p.rnd
        for i in range(11): a, d = r.uniform(0, 6.3), r.uniform(0, .7); sack(p, V((d * cos(a), d * sin(a), max(0, .34 - d * .5))), r.uniform(1., 1.3), r.uniform(0, 6), r.uniform(.45, .85))
        for i in range(50): a, d = r.uniform(0, 6.3), r.uniform(.4, 1.5); x, y, t = d * cos(a), d * sin(a), r.uniform(0, 3.1); e, f = V((cos(t), sin(t), 0)) * .055, V((-sin(t), cos(t), 0)) * .035; c = V((x, y, .012 + i * .0004)); p.face([c - e - f, c + e - f, c + e + f, c - e + f], "Paper", r.uniform(.5, .9), out=(x, y, -9), both=False)
    @piece
    def Wy_Pigeonholes(p):
        """Where the mail was sorted: 3 m of pigeonholes, 2.3 high, with a sloping shelf. Back at y = 0, front to -Y."""
        r = p.rnd; p.box((0, -.02, 1.15), (3., .04, 2.3), "Planks", shade=.4); [p.box((-1.5 + i * .25, -.2, 1.6), (.02, .36, 1.4), "Planks", bev=.003, shade=.7) for i in range(13)]; [p.box((0, -.2, .9 + j * .233), (3., .36, .02), "Planks", bev=.003, shade=.7) for j in range(7)]
        p.box((0, -.42, .84), (3.06, .84, .05), "Planks", (6, 0, 0), .01, shade=.8); [p.box((x, -.4, .4), (.08, .7, .8), "Planks", bev=.01, shade=.55) for x in (-1.46, 0, 1.46)]
        for i in range(12):
            for j in range(6):
                if r.random() < .55: h = r.uniform(.04, .17); p.box((-1.375 + i * .25 + r.uniform(-.03, .03), -.2, .915 + j * .233 + h / 2), (r.uniform(.1, .2), .24, h), "Paper", (0, 0, r.uniform(-8, 8)), .004, shade=r.uniform(.45, .85))
    @piece
    def Wy_Fan(p):
        """The great fan that blew the cars along, stopped. 3.6 m across, in an iron ring on a brick footing, facing -Y."""
        c = V((0, 0, 2.05)); R_ = 1.75; p.box((0, .25, .2), (3.2, 1.1, .4), "Brick", bev=.02, shade=.7)
        for y in (-.2, .7): p.tube([c + V((R_ * cos(t), y, R_ * sin(t))) for t in (2 * pi * j / 32 for j in range(33))], .09, "Iron", 8)
        for j in range(32): a, b = 2 * pi * j / 32, 2 * pi * (j + 1) / 32; p.face([c + V((R_ * cos(a), -.2, R_ * sin(a))), c + V((R_ * cos(b), -.2, R_ * sin(b))), c + V((R_ * cos(b), .7, R_ * sin(b))), c + V((R_ * cos(a), .7, R_ * sin(a)))], "Plate", .5, both=True)
        p.tube([c + V((0, -.45, 0)), c + V((0, .8, 0))], .22, "Iron", 14); p.face([c + V((1.72 * cos(2 * pi * j / 24), .69, 1.72 * sin(2 * pi * j / 24))) for j in range(24)], "Dark", 0, out=c + V((0, 9, 0)), both=False)
        for i in range(7):
            t = 2 * pi * i / 7 + .2; d, e = V((cos(t), 0, sin(t))), V((-sin(t), 0, cos(t))); q = [c + d * .2 - e * .12 + V((0, .1, 0)), c + d * 1.62 - e * .42 + V((0, .2, 0)), c + d * 1.62 + e * .30 + V((0, -.12, 0)), c + d * .2 + e * .12 + V((0, -.05, 0))]; p.face(q, "Plate", .8, both=True); p.beam(q[0], q[1], .04, "Iron")
        for t in (.5, 1.57, 2.64, 3.67, 5.75): p.beam(c + V((0, -.34, 0)), c + V((R_ * cos(t), -.3, R_ * sin(t))), .07, "Iron", .05)
    @piece
    def Wy_SmokeDoor(p):
        """The ground floor of a house front on the Exchange's square, bricked up but for an iron-framed way into the Smoke Gallery. 4 m by 4."""
        p.wall(4, 4, (0, 1.7, 0, 2.45, False), "Brick", .5, reveal="Brick"); p.box((0, -.05, 3.78), (4, .3, .3), "Stone", bev=.03)
        for q in (-1, 1): p.box((q * .93, -.06, 1.24), (.16, .2, 2.48), "Iron", bev=.012); p.box((q * 1.42, -.05, .16), (.82, .16, .32), "Stone", bev=.02, shade=.6); p.box((q * 1.86, -.06, 1.95), (.26, .22, 3.6), "Brick", bev=.02, shade=.8)
        p.box((0, -.06, 2.56), (2.02, .22, .18), "Iron", bev=.012)
        for i in range(9): x = -.72 + i * .18; p.box((x, -.05, 3.05), (.035, .06, .74), "Iron", bev=.004)  # louvres over it, black from what came out
        p.box((0, .0, 3.05), (1.62, .04, .74), "Dark"); [p.box((0, -.07, z), (1.8, .08, .07), "Iron", bev=.006) for z in (2.7, 3.42)]
    @piece
    def Wy_StationWall(p):
        """St_End with a door in it at the platform's height, where the coffins came in."""
        p.wall(8, 10, (0, 2.2, 1., 3.4, False), "Brick", .5); p.box((0, -.05, 7.0), (8, .3, .3), "Stone", bev=.04); p.box((0, -.04, 9.82), (8, .5, .36), "Stone", bev=.05); [p.box((q * 3.8, -.08, 5), (.4, .4, 10), "Brick", bev=.02) for q in (-1, 1)]
        [p.box((q * 1.28, -.1, 2.25), (.3, .3, 2.5), "Stone", bev=.03, shade=.5) for q in (-1, 1)]; p.box((0, -.12, 3.62), (3.1, .36, .36), "Stone", bev=.04, shade=.5); skull(p, V((0, -.33, 3.6)), V((0, -1, 0)), 1.4, .8)
    @piece
    def Wy_Bier(p):
        """A coffin on the trolley that ran it down to the train, under a black cloth that has slipped. 2.2 m along X, .7 wide, 1.2 high."""
        r = p.rnd
        for x in (-.8, .8):
            for y in (-.34, .34): p.tube([(x, y - .025, .2), (x, y + .025, .2)], .2, "Iron", 14)
            p.tube([(x, -.36, .2), (x, .36, .2)], .025, "Iron", 6); [p.beam((x, y, .2), (x, y, .62), .05, "Iron") for y in (-.27, .27)]
        p.box((0, 0, .66), (2.2, .68, .08), "Planks", bev=.01, shade=.5); w = lambda x: .20 if x < -.95 else .30 if x < -.3 else .20
        Q = [(-1., .19), (-.42, .31), (1., .18)]; ring = [(x, -y) for x, y in Q] + [(x, y) for x, y in Q[::-1]]
        for a, b in zip(ring, ring[1:] + ring[:1]): p.face([(*a, .7), (*b, .7), (*b, 1.08), (*a, 1.08)], "Planks", .7, out=(0, 0, .9), both=False)
        p.face([(x, y, 1.08) for x, y in ring], "Planks", .8, out=(0, 0, 0), both=False); [p.tube([(x, q * .33, .9), (x + .2, q * .35, .86), (x + .4, q * .33, .9)], .012, "OldBrass", 6) for x in (-.6, .2) for q in (-1, 1)]
        g = [[V((.1 + .95 * i / 6, (j / 8 - .5) * 1.1, 0)) for j in range(9)] for i in range(7)]
        for i, row in enumerate(g):
            for j, v in enumerate(row): over = max(0, abs(v.y) - .3); v.z = 1.095 - over * 1.9 + .02 * N(V((i * .8, j * .9, 1))); v.y = v.y if not over else math.copysign(.32 + over * .25 + .03 * sin(i * 2.2), v.y)
        for a, b in zip(g, g[1:]): [p.face([a[j], b[j], b[j + 1], a[j + 1]], "Cloth", .16, True) for j in range(8)]
    def grate(p, way):
        """The shaft from the crown of the railway tunnel up to a grating in the floor. Origin in the floor over the middle of it; the line runs along X."""
        a, b = VENT; floor = VENTS[way][3]; crown = lambda y: 1.4 + math.sqrt(3.85 ** 2 - y * y) - floor; Y = [3.85 * cos(pi * i / 24) for i in range(9, 16)]; r = p.rnd
        for q in (-1, 1):
            p.face([(-a, q * b, crown(b)), (a, q * b, crown(b)), (a, q * b, 0), (-a, q * b, 0)], "Brick", .3, out=(0, q * 9, -1), both=False)
            for y0, y1 in zip(Y, Y[1:]): p.face([(q * a, y0, crown(y0)), (q * a, y1, crown(y1)), (q * a, y1, 0), (q * a, y0, 0)], "Brick", .3, out=(q * 9, 0, -1), both=False)
            p.box((0, q * (b + .16), .02), (2 * a + .72, .4, .16), "Stone", bev=.025, shade=.6); p.box((q * (a + .16), 0, .02), (.4, 2 * b, .16), "Stone", bev=.025, shade=.6)
        n = 26
        for i in range(n): x = -a + (i + .5) * 2 * a / n; p.box((x, 0, .03), (.045, 2 * b, .1), "Iron", (0, 0, 0), .006, shade=r.uniform(.7, 1.1))
        for y in (-b * .5, 0, b * .5): p.box((0, y, -.03), (2 * a, .07, .06), "Iron")
    @piece
    def Wy_Grate_Smoke(p): grate(p, "Smoke")
    @piece
    def Wy_Grate_Convict(p): grate(p, "Convict")
    @piece
    def Wy_Hump(p):
        """The back of the railway tunnel, where the navvies uncovered it: 11 m along X. Origin on the level of the rails, in the middle of the line."""
        R_, n, m = 4.36, 14, 14; at = lambda i, j: V((-5.5 + 11 * j / m, R_ * cos(pi * (.5 + (i / n - .5) * .46)), 1.4 + R_ * sin(pi * (.5 + (i / n - .5) * .46)) + .025 * N(V((i * .9, j * 1.3, 2)))))
        for i in range(n):
            for j in range(m): p.face([at(i, j), at(i, j + 1), at(i + 1, j + 1), at(i + 1, j)], "Brick", p.rnd.uniform(.5, .75), True, [(v.x / 2, v.y / 2) for v in (at(i, j), at(i, j + 1), at(i + 1, j + 1), at(i + 1, j))], out=(0, 0, -9), both=False)
    BRIDGE = bridge_ends()
    @piece
    def Wy_Bridge(p):
        """The rope bridge over the deep part of the Cleft. Origin at its Terraces end, on the rock; it runs along X. A few boards have gone, none that would let you through."""
        r = p.rnd; (a, b) = BRIDGE; L = math.dist(a[:2], b[:2]); rise = b.z - a.z; sag = lambda x: rise * x / L - 1.5 * 4 * (x / L) * (1 - x / L); m = round(L / .27)
        for i in range(m + 1):
            x = L * i / m
            if 6 < i < m - 6 and r.random() < .05: continue
            slope = math.degrees(math.atan2(sag(x + .1) - sag(x - .1), .2)); p.box((x, r.uniform(-.03, .03), sag(x) + .03), (.23, 1.3 + r.uniform(-.08, .1), .05), "Planks", (r.uniform(-1.5, 1.5), -slope, r.uniform(-2, 2)), .006, shade=r.uniform(.45, .9))
        X = [L * i / 60 for i in range(61)]
        for q in (-1, 1):
            p.tube([(x, q * .56, sag(x)) for x in X], .028, ROPE, 6, .5); hand = lambda x: sag(x) + 1.02 + .5 * (2 * x / L - 1) ** 8; p.tube([(x, q * (.68 + .04 * sin(x)), hand(x)) for x in X], .022, ROPE, 6, .5)
            for x in X[1:-1:2]: p.tube([(x, q * .58, sag(x) + .02), (x + r.uniform(-.1, .1), q * (.68 + .04 * sin(x)), hand(x))], .011, ROPE, 5, .5)
            for x, z, lean in ((0, 0, -.12), (L, rise, .12)): p.beam((x, q * .74, z - .7), (x + lean, q * .72, z + 1.75), .17, "Planks", .17, bev=.02, shade=.6); p.tube([(x + lean * .8, q * .72, z + 1.5), (x + math.copysign(1.9, lean), q * .9, z - .3)], .02, ROPE, 5, .5)
        for x, z, lean in ((0, 0, -.12), (L, rise, .12)): p.box((x + lean * .6, 0, z - .08), (.5, 1.6, .16), "Planks", bev=.02, shade=.55)
    @piece
    def Wy_MainWall(p):
        """St_End with an iron door frame in it at the platform's height, and the door standing open."""
        p.wall(8, 10, (0, 2.2, 1., 3.4, False), "Brick", .5); p.box((0, -.05, 7.0), (8, .3, .3), "Stone", bev=.04); p.box((0, -.04, 9.82), (8, .5, .36), "Stone", bev=.05); [p.box((q * 3.8, -.08, 5), (.4, .4, 10), "Brick", bev=.02) for q in (-1, 1)]
        for q in (-1, 1): p.box((q * 1.17, -.06, 2.2), (.18, .2, 2.4), "Iron", bev=.01)
        p.box((0, -.06, 3.49), (2.52, .2, .18), "Iron", bev=.01); p.tube([(-2.2, -.12, 1.), (-2.2, -.12, 4.2), (-2.0, -.12, 4.5), (3.4, -.12, 4.5)], .07, "Iron", 8)
        p.box((2.24, -.2, 2.2), (2.1, .06, 2.36), "Plate", bev=.006, shade=.8); [p.box((2.24, -.25, z), (2.06, .03, .12), "Iron") for z in (1.2, 2.2, 3.2)]
    @piece
    def Wy_Punt(p):
        """A flat-bottomed barge for scenery, with two painted flats still on it. 5.4 m along X, 1.5 wide. Origin on the water."""
        L, W_ = 2.7, .75; rim = [(-L, -.45), (-L + .5, -W_), (L - .5, -W_), (L, -.45), (L, .45), (L - .5, W_), (-L + .5, W_), (-L, .45)]
        for a, b in zip(rim, rim[1:] + rim[:1]): p.face([(a[0] * .93, a[1] * .9, -.2), (b[0] * .93, b[1] * .9, -.2), (*b, .3), (*a, .3)], "Planks", .5, out=(0, 0, 0), both=False); p.face([(a[0] * .93, a[1] * .9, .02), (b[0] * .93, b[1] * .9, .02), (b[0] * .97, b[1] * .95, .3), (a[0] * .97, a[1] * .95, .3)], "Planks", .4, out=(a[0] * 9, a[1] * 9, .1), both=False); p.beam((*a, .31), (*b, .31), .09, "Planks", .05, shade=.6)
        p.face([(x * .93, y * .9, .03) for x, y in rim], "Planks", .5, out=(0, 0, -9), both=False)
        for y, lean, sh in ((-.2, .1, .8), (.05, .16, .6)):
            p.face([(-2.0, y, .08), (1.7, y, .08), (1.7, y + lean * 3, 1.5), (-2.0, y + lean * 3, 1.5)], "Canvas", sh); [p.beam((x, y + .03, .06), (x, y + lean * 3 + .03, 1.52), .05, "Planks") for x in (-1.95, -.1, 1.65)]
        p.tube([(-2.5, .3, .34), (2.2, .62, .4)], .028, "Planks", 6)
