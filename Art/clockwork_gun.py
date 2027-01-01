"""The clockwork shotgun: a gun made to fit a sheet of pictures Flick sent without its model (engraved steel, an inlaid stock, gold scrolls, brass gears).
Every surface is laid on the part of that sheet that suits it. Places are cm from the grip, as in Content/Python/guns.py: +X to the muzzle, +Y to your left, +Z up. Places on the sheet are sixteenths of it, from its top left.
  python3 Art/clockwork_gun.py export DIR     writes Art/Weapons/SM_Clockwork_*.fbx and Art/Textures/T_Clockwork_*. DIR holds BaseColor.png, Normal.png and OcclusionRoughnessMetallic.png, which aren't in the project.
Art/steam_rifle.py load(n) gives the previews the finished parts back."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "Content", "Python"))
import kit, bpy, bmesh, cv2, numpy as np
import guns as GU
from flick_guns import save
pi, cos, sin = math.pi, math.cos, math.sin
#        where things are: the barrel's line, the line of the tube the shells lie in, and the three gears (forward, up, size, teeth) from guns.py
BORE, TUBE, STROKE = GU.CLOCK["bore"], GU.CLOCK["tube"], GU.CLOCK["stroke"]
GEARS = GU.CLOCK["gears"]
#        the parts of the sheet used: (left, top, right, bottom)
ACTION, PLAIN, SIDE, RIB, GATE = (.15, 5.98, 6.35, 9.5), (9.05, 4.75, 11.4, 6.25), (7.98, 3.85, 8.85, 6.6), (12.68, 10.36, 13.42, 14.15), (11.65, 10.5, 12.55, 13.1)
SCROLL, FLAT, BLUE, LONG, BRASS = (14.12, 8.95, 14.40, 14.72), (13.52, 10.6, 14.02, 14.5), (12.9, 3.0, 13.6, 6.6), (14.75, 9.6, 15.0, 14.6), (13.84, 7.5, 13.98, 8.2)
WOOD, GRAIN, BUTT, DISC, DARK = (1.15, 10.28, 8.95, 15.35), (1.0, 10.5, 4.6, 12.3), (5.25, 2.95, 6.25, 5.35), (12.08, 3.55, .62), (11.95, 4.9, 12.15, 5.6)
GEAR = (14.36, 7.85, .60)                                                # half a gear: its middle and how big

def at(r, s, t): return r[0] + (r[2] - r[0]) * s, r[1] + (r[3] - r[1]) * t
def turned(r, s, t): return at(r, t, s)                                  # for the parts that stand on end on the sheet: s runs down it
def fold(s): s %= 2; return 2 - s if s > 1 else s                         # there and back again, so nothing starts over at a seam

class Shape:
    def __init__(self): self.v, self.f, self.uv, self.metal = [], [], [], []
    def face(self, pts, uv, metal=True):
        k = len(self.v); self.v += [tuple(p) for p in pts]; self.f.append(tuple(range(k, k + len(pts)))); self.uv.append([(u / 16, 1 - v / 16) for u, v in uv]); self.metal.append(metal)
    def grid(self, rows, lay, metal=lambda s, t: True, flip=False, skip=lambda i, j: False):
        """rows of points, all as long. lay(i, j) -> a place on the sheet."""
        for i in range(len(rows) - 1):
            for j in range(len(rows[0]) - 1):
                if skip(i, j): continue
                c = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; c = c[::-1] if flip else c
                self.face([rows[a][b] for a, b in c], [lay(a, b) for a, b in c], metal(i, j) if callable(metal) else metal)
    def turn(self, prof, z, lay, n=40, y=0., metal=True, start=0., flip=False, skip=lambda i, j: False, flatten=None):
        """Turned on a lathe along the gun. prof: (forward, how thick). lay(s, t): s along it, t round it from straight down, by your left."""
        L = [0.]; [L.append(L[-1] + math.dist(a, b)) for a, b in zip(prof, prof[1:])]
        ang = [start + 2 * pi * j / n for j in range(n + 1)]
        def p(x, r, a):
            q = (x, y + r * sin(a), z - r * cos(a)); return q if flatten is None else (q[0], q[1], min(q[2], flatten))
        self.grid([[p(x, r, a) for a in ang] for x, r in prof], lambda i, j: lay(L[i] / L[-1], j / n), metal, flip, skip)
    def disc(self, x, y, z, r, axis="x", way=1, n=24, where=DISC, metal=True):
        """A flat round end, facing along axis."""
        for j in range(n):
            a, b = (2 * pi * (j + q) / n for q in (0, 1)); P = lambda q, k=1.: (x, y + k * r * sin(q), z - k * r * cos(q)) if axis == "x" else (x + k * r * cos(q), y, z + k * r * sin(q))
            U = lambda q, k=1.: (where[0] + k * where[2] * cos(q), where[1] + k * where[2] * sin(q)); c = [(P(0, 0), U(0, 0)), (P(a), U(a)), (P(b), U(b))]
            s = -1 if axis == "x" else 1; c = c[::-1] if way * s > 0 else c; self.face([q[0] for q in c], [q[1] for q in c], metal)
    def block(self, lo, hi, lays, metal=True, skip=()):
        """lays: which part of the sheet for sides, top, bottom and ends, each with how it is turned."""
        x0, y0, z0 = lo; x1, y1, z1 = hi; X = lambda p: (p[0] - x0) / (x1 - x0); Y = lambda p: (p[1] - y0) / (y1 - y0); Z = lambda p: (p[2] - z0) / (z1 - z0)
        for n, c, st in (("left", [(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)], lambda p: (X(p), 1 - Z(p))), ("right", [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], lambda p: (X(p), 1 - Z(p))),
                         ("top", [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], lambda p: (X(p), Y(p))), ("bottom", [(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)], lambda p: (X(p), Y(p))),
                         ("back", [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], lambda p: (Z(p), Y(p))), ("front", [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], lambda p: (Z(p), Y(p)))):
            if n in skip: continue
            k = n if n in lays else "ends" if n in ("back", "front") and "ends" in lays else "sides"; lay = lays[k]; self.face(c, [lay(*st(p)) for p in c], metal)
    def strip(self, line, wide, thick, lay, metal=True, y=0.):
        """A flat strap bent along a line of (forward, up). thick may be one number for each place."""
        th = thick if isinstance(thick, (list, tuple)) else [thick] * len(line); L = [0.]; [L.append(L[-1] + math.dist(a, b)) for a, b in zip(line, line[1:])]; rows = []
        for i, (x, z) in enumerate(line):
            a, b = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]; l = math.dist(a, b); nx, nz = -(b[1] - a[1]) / l * th[i] / 2, (b[0] - a[0]) / l * th[i] / 2; w = wide / 2
            rows.append([(x + nx, y - w, z + nz), (x + nx, y + w, z + nz), (x - nx, y + w, z - nz), (x - nx, y - w, z - nz), (x + nx, y - w, z + nz)])
        self.grid(rows, lambda i, j: lay(L[i] / L[-1], fold(j / 2)), metal, True)
        for r, w in ((rows[0], False), (rows[-1], True)): c = r[:4]; u = [lay(.02, .1), lay(.02, .9), lay(.05, .9), lay(.05, .1)]; self.face(c[::-1] if w else c, u[::-1] if w else u, metal)
    def add(self, q): k = len(self.v); self.v += q.v; self.f += [tuple(i + k for i in f) for f in q.f]; self.uv += q.uv; self.metal += q.metal; return self
    def made(self, n, bevel=0., sharp=35., out=True):
        me = bpy.data.meshes.new(n); me.from_pydata([[c / 100 for c in p] for p in self.v], [], self.f); u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", [c for f in self.uv for q in f for c in q])
        names = (["ClockworkSteel"] if any(self.metal) else []) + (["Clockwork"] if not all(self.metal) else []); [me.materials.append(kit.material(m)) for m in names]; me.polygons.foreach_set("material_index", [names.index("ClockworkSteel" if m else "Clockwork") for m in self.metal])
        b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=2e-5); bmesh.ops.dissolve_degenerate(b, dist=1e-6, edges=b.edges)
        if out: bmesh.ops.recalc_face_normals(b, faces=b.faces)          # everything faces outwards, except what you look into
        if bevel: e = [q for q in b.edges if len(q.link_faces) == 2 and q.calc_face_angle(0) > math.radians(40) and q.is_convex]; bmesh.ops.bevel(b, geom=e, offset=bevel / 100, offset_type="OFFSET", segments=2, profile=.5, affect="EDGES", clamp_overlap=True, loop_slide=True)
        b.to_mesh(me); b.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(sharp)); c = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER"); c.data.foreach_set("color", [1.] * 4 * len(me.loops))
        o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o); return o

def smooth(keys, x):
    """A flowing line through (x, value...) points."""
    i = max(0, min(len(keys) - 2, sum(k[0] <= x for k in keys) - 1)); a, b = keys[i], keys[i + 1]; p, q = keys[max(0, i - 1)], keys[min(len(keys) - 1, i + 2)]; h = b[0] - a[0]; t = (x - a[0]) / h; out = []
    for k in range(1, len(a)):
        m0, m1 = (b[k] - p[k]) / (b[0] - p[0]) * h, (q[k] - a[k]) / (q[0] - a[0]) * h; out.append((2 * t ** 3 - 3 * t * t + 1) * a[k] + (t ** 3 - 2 * t * t + t) * m0 + (3 * t * t - 2 * t ** 3) * b[k] + (t ** 3 - t * t) * m1)
    return out

def stock():
    """Walnut, with the sheet's steel inlay and its three lilies running along the top, and a worn brass plate on the end."""
    s = Shape(); keys = [(-33., 3.9, -8.3, 2.2), (-28., 4.1, -7.4, 2.25), (-20., 4.3, -4.7, 2.15), (-12., 4.35, -2.0, 1.95), (-6., 4.25, -.7, 1.75), (-1., 4.5, -.1, 1.7), (3.2, 5.0, .5, 1.72)]
    #      across the sheet: closer together at the edges of the inlay, so that steel is steel and wood is wood
    xs = sorted(set([-33 + 36.2 * i / 38 for i in range(39)])); n = 48
    W = [WOOD[1] + (WOOD[3] - WOOD[1]) * j / n for j in range(n + 1)]
    for v in (12.53, 13.12): j = min(range(n + 1), key=lambda j: abs(W[j] - v)); W[j] = v
    def ring(x):
        top, low, w = smooth(keys, x); m, h = (top + low) / 2, (top - low) / 2; out = []
        for v in W:
            a = 2 * pi * (v - WOOD[1]) / (WOOD[3] - WOOD[1]); c, d = sin(a), -cos(a); e = .86; out.append((x, w * math.copysign(abs(c) ** e, c), m + h * math.copysign(abs(d) ** e, d)))
        return out
    U = [WOOD[0] + (WOOD[2] - WOOD[0]) * (x + 33) / 36.2 for x in xs]
    s.grid([ring(x) for x in xs], lambda i, j: (U[i], W[j]), lambda i, j: 12.5 < W[j] < 13.1 and .62 < (U[i] + U[i + 1]) / 2 < 5.25, True)
    r = ring(-33.); m = (0, (3.9 - 8.3) / 2); B = Shape(); big = [(-33.02, p[1] * 1.03, m[1] + (p[2] - m[1]) * 1.015) for p in r]; end = [(-33.75, *p[1:]) for p in big]; lay = lambda p: (5.75 + p[1] / 2.35 * .44, 4.15 - (p[2] - m[1]) / 6.2 * 1.1)
    B.grid([big, end], lambda i, j: (BRASS[0] + .1 * i, BRASS[1] + .7 * fold(j / 12))); mid = (-34.1, 0., m[1])
    for k0, k1 in ((1., .6), (.6, .0)):
        row = [[(mid[0] + (p[0] - mid[0]) * k ** 2, p[1] * k, m[1] + (p[2] - m[1]) * k) for p in end] for k in (k0, k1)]
        B.grid(row, lambda i, j: lay(row[i][j]))
    return s.add(B)

PORT = (11.6, 18.4, 200, 262)                                           # the opening the shells fly out of: from, to, and how far round from straight down (by your left)
def body():
    s = stock(); n = 72; ring = [-360 * j / n for j in range(n + 1)]
    #      the round action. The sheet's middle line goes on top, under the rib; its two rows of engraving down the sides
    xs = [1.2, 3.5, 6., 8.8, PORT[0], 13.3, 15., 16.7, PORT[1], 20.5, 22.5, 24.6]; hole = lambda i, j: PORT[0] - .1 < xs[i] < PORT[1] - .1 and PORT[2] - .1 < 360 * j / n < PORT[3] - 2
    s.turn([(x, 2.2) for x in xs], BORE, lambda a, t: at(ACTION, a, t), n, flip=True, skip=hole)
    dark = Shape(); dark.turn([(PORT[0] - .6, 2.02), (PORT[1] + .6, 2.02)], BORE, lambda a, t: at(DARK, a, fold(8 * t)), n, flip=True, skip=lambda i, j: PORT[2] - 1 < 360 * j / n < PORT[3] + 1)  # seen through the opening
    for x in (PORT[0], PORT[1]):                                         # and the thickness of its edge
        a = [math.radians(360 * j / n) for j in range(round(PORT[2] * n / 360), round(PORT[3] * n / 360) + 1)]; s.grid([[(x, r * sin(q), BORE - r * cos(q)) for q in a] for r in (2.2, 2.0)], lambda i, j: at(BLUE, .1 * i, j / 14), True, x == PORT[1])
    for d in (round(PORT[2] * n / 360), round(PORT[3] * n / 360)): q = 2 * pi * d / n; s.grid([[(x, r * sin(q), BORE - r * cos(q)) for x in (PORT[0], PORT[1])] for r in (2.2, 2.0)], lambda i, j: at(BLUE, .1 * i, j), True, d < 50)
    s.turn([(.45, 1.75), (.5, 1.92), (.68, 2.08), (1.2, 2.2)], BORE, lambda a, t: at(PLAIN, .1 + .2 * a, fold(2 * t)), 72, flip=True); s.disc(.45, 0., BORE, 1.75, "x", -1, 72); s.turn([(.1, .0), (.1, .42), (.2, .5), (.45, .5)], BORE, lambda a, t: at(BRASS, .5, fold(4 * t)), 20, flip=True)
    #      collar where the barrel screws in
    s.turn([(24.4, 2.2), (24.4, 2.42), (24.7, 2.5), (25.7, 2.5), (26., 2.42), (26., 1.5)], BORE, lambda a, t: at(BRASS, .5 + .3 * a, fold(6 * t)), 40, flip=True)
    #      barrel: eight flats, every other one with the gold scrolls; then round to the muzzle
    k = 1.55 / cos(pi / 8)
    for j in range(8):
        a, b = (2 * pi * (j + q) / 8 + pi / 8 for q in (0, 1)); r = SCROLL if j % 2 == 1 else FLAT; q = [(26., a), (26., b), (49., b), (49., a)]
        s.face([(x, k * sin(c), BORE - k * cos(c)) for x, c in q][::-1], [turned(r, (x - 26) / 23, 0 if c == a else 1) for x, c in q][::-1])
    s.turn([(48.9, 1.0), (49., 1.72), (49.4, 1.8), (50.2, 1.8), (50.6, 1.62), (50.9, 1.45)], BORE, lambda a, t: at(BRASS, .5 + .3 * a, fold(6 * t)), 40, flip=True)
    s.turn([(50.7, 1.45), (62., 1.38), (76.5, 1.3)], BORE, lambda a, t: at(PLAIN, fold(2 * a), fold(2 * t)), 40, flip=True)
    s.turn([(76.5, 1.3), (76.6, 1.5), (77., 1.56), (79.4, 1.56), (79.8, 1.5), (80., 1.35), (80., .93)], BORE, lambda a, t: turned(SCROLL, .05 + .4 * fold(2 * t), a), 40, flip=True); dark.turn([(70., .93), (80., .93)], BORE, lambda a, t: at(DARK, a, fold(4 * t)), 28, flip=True); dark.disc(70.1, 0., BORE, .93, "x", 1, where=(12.05, 5.2, .05))
    #      the tube the shells lie in, its cap, and the strap that ties it to the barrel
    s.turn([(18.5, 1.2), (40., 1.2), (61.5, 1.2)], TUBE, lambda a, t: at(PLAIN, fold(3 * a), fold(2 * t)), 32, flip=True); s.turn([(61.3, 1.2), (61.4, 1.42), (61.8, 1.48), (62.9, 1.48), (63.5, 1.3), (63.9, .85), (64., .0)], TUBE, lambda a, t: at(BRASS, .4 + .5 * a, fold(6 * t)), 32, flip=True)
    for z, r in ((BORE, 1.56), (TUBE, 1.38)): s.turn([(57.4, r - .2), (57.4, r), (57.6, r + .06), (59.0, r + .06), (59.2, r), (59.2, r - .2)], z, lambda a, t: at(FLAT, fold(2 * t), .2 + .6 * a), 36, flip=True)
    b = Shape(); b.block((57.5, -.55, TUBE + 1.1), (59.1, .55, BORE - 1.2), {"sides": lambda a, t: at(FLAT, a, .5 + .2 * t)})
    #      the box under it, with the trigger and the gears; open underneath, where the shells go in
    side = lambda a, t: (SIDE[2] - (SIDE[2] - SIDE[0]) * t, SIDE[3] - (SIDE[3] - SIDE[1]) * a); flat = lambda a, t: turned(GATE, a, t)
    b.block((1.4, -1.72, .55), (20., 1.72, 4.9), {"sides": side, "bottom": flat, "ends": lambda a, t: at(BLUE, t, .2 + .2 * a)})
    b.block((19.8, -1.55, .95), (22.2, 1.55, 4.4), {"sides": lambda a, t: at(BLUE, a, .3 + .3 * t)})
    b.block((9.8, -.95, .50), (16.8, .95, .56), {"sides": lambda a, t: (11.98 + .1 * a, 5.0 + .4 * t)})                                       # the way in, dark
    for y in (-1., 1.): b.block((9.5, y - .14, .28), (17.1, y + .14, .6), {"sides": lambda a, t: turned(FLAT, a, t)})
    #      rib with the lilies, the notch on it, and the bead at the muzzle
    t = BORE + 2.2; b.block((1.6, -.92, t - .35), (11., .92, t + .22), {"sides": lambda a, t: turned(FLAT, a, .1 + .2 * t), "top": lambda a, t: turned(RIB, a, t)})
    for y in (-.5, .5): b.block((2.0, y - .24, t + .15), (2.6, y + .24, GU.CLOCK["notch"]), {"sides": lambda a, t: at(BLUE, a, .1 * t)})
    b.block((77.7, -.14, BORE + 1.45), (79.0, .14, GU.CLOCK["bead"] - .1), {"sides": lambda a, t: at(BLUE, a, .1 * t)})
    b = b.made("boxes", .07); s2 = Shape(); s2.turn([(77.75, 0.), (77.8, .13), (78., .2), (78.3, .22), (78.6, .2), (78.8, .13), (78.85, 0.)], GU.CLOCK["bead"], lambda a, t: at(BRASS, .5, t), 14, flip=True); s.add(s2)
    #      trigger guard, and the pins through the box
    s.strip([(1.9, .7), (1.7, -.2), (2.0, -1.2), (2.7, -2.0), (3.8, -2.45), (5.2, -2.6), (6.6, -2.45), (7.7, -2.0), (8.5, -1.2), (8.9, -.2), (9.1, .7)], 1.05, .26, lambda a, t: (11.62 + .18 * t, 4.9 + 1.2 * a))
    for w in (-1, 1):
        for x, z, r in ((3.0, 3.0, .36), (6.6, 3.5, .36), (18.9, 1.5, .34)):
            s.disc(x, w * 1.86, z, r, "y", w, 18, (12.05, 2.48, .3)); q = Shape(); m = 18; s.grid([[(x + r * cos(2 * pi * j / m), w * y, z + r * sin(2 * pi * j / m)) for j in range(m + 1)] for y in (1.7, 1.86)], lambda i, j: at(BLUE, .1 * i, j / m), True, w < 0)
    return s.made("Body"), b, dark.made("inside", out=False)

def gear(k):
    """One on each side of the gun, on one pin. Teeth are cut so that each meshes with the next."""
    x, z, r, T = GEARS[k]; s = Shape(); ph = PHASE[k]; a_, d_ = .18, .22; p = 2 * pi / T; y0, y1 = 1.86, 2.30; hub = .36 * r
    prof = []                                                            # round the edge: (angle, how far out)
    for i in range(T): c = ph + p * i; prof += [(c - .30 * p, r - d_), (c - .25 * p, r - .05), (c - .12 * p, r + a_), (c + .12 * p, r + a_), (c + .25 * p, r - .05), (c + .30 * p, r - d_)]
    prof.append((prof[0][0] + 2 * pi, prof[0][1]))
    P = lambda a, q, y: (x + q * cos(a), y, z + q * sin(a)); rim = r - d_ - .28
    def U(a, q): b = (a - ph) % (2 * pi); b = b if b <= pi else 2 * pi - b; m = .18 + .74 * q / (r + a_); return GEAR[0] - GEAR[2] * m * sin(b), GEAR[1] - GEAR[2] * m * 1.02 * cos(b)
    for w in (1, -1):
        o, i_ = w * y1, w * y0; f = w < 0
        def band(q0, ya, q1, yb, lay=None): s.grid([[P(a, q0(e), ya) for a, e in prof], [P(a, q1(e), yb) for a, e in prof]], lay or (lambda i, j: U(prof[j][0], (q0, q1)[i](prof[j][1]))), True, f)
        edge = lambda e: e; R = lambda v: (lambda e: v)
        band(edge, o, R(rim), o); band(R(rim), o, R(rim - .08), o - w * .14); band(R(rim - .08), o - w * .14, R(hub + .06), o - w * .14); band(R(hub + .06), o - w * .14, R(hub), o + w * .05); band(R(hub), o + w * .05, R(.17), o + w * .05); band(edge, i_, R(.17), i_)
        s.grid([[P(a, e, y) for a, e in prof] for y in (i_, o)], lambda i, j: at(BRASS, .3 * i, fold(j / 20)), True, f); s.disc(x, o + w * .16, z, .17, "y", w, 14, (12.05, 2.48, .3)); s.grid([[P(2 * pi * j / 14, .17, y) for j in range(15)] for y in (o, o + w * .16)], lambda i, j: at(BLUE, .1 * i, j / 14), True, f)
    return s.made("Gear" + "ABC"[k], 0., 28.)
def phases():
    """Where each gear's first tooth stands, as an angle, and how far along the rack its first gap is."""
    A, B, C = GEARS; out = [0.]
    for p, q in ((A, B), (B, C)):
        way = math.atan2(q[1] - p[1], q[0] - p[0]); pitch = 2 * pi / p[3]; off = (out[-1] - way) % pitch; out.append(way + pi - off * p[2] / q[2] + pi / q[3])
    return out, A[0] - ((out[0] - pi / 2) % (2 * pi / A[3])) * A[2]
PHASE, GAP = phases()

def pump():
    """The wooden slide, cut with rings, and on each side a bar with teeth that runs back to the first gear."""
    s = Shape(); x0, x1 = GU.CLOCK["pump"]; prof = [(x0, 1.25), (x0, 1.75), (x0 + .25, 1.95)]; x = x0 + 1.3
    while x < x1 - 1.9: prof += [(x, 2.05), (x + .18, 1.86), (x + .42, 1.86), (x + .6, 2.05)]; x += 1.25
    prof += [(x1 - 1., 2.0), (x1 - .25, 1.9), (x1, 1.7), (x1, 1.25)]
    s.turn(prof, TUBE, lambda a, t: at(GRAIN, a, fold(2 * t)), 44, metal=False, flip=True, flatten=BORE - 1.72)
    for x in (x0 - .35, x1 - .1): s.turn([(x, 1.25), (x, 1.82), (x + .1, 1.9), (x + .35, 1.9), (x + .45, 1.82), (x + .45, 1.25)], TUBE, lambda a, t: at(BRASS, .5 + .3 * a, fold(6 * t)), 40, flip=True, flatten=BORE - 1.74)
    a = s.made("slide"); b = Shape(); z = GEARS[0][1] + GEARS[0][2]; back, p = 13.2, 2 * pi * GEARS[0][2] / GEARS[0][3]
    for w in (-1, 1):
        lo, hi = sorted((w * 1.92, w * 2.24)); b.block((back, lo, z + .2), (x0 + .2, hi, z + .62), {"sides": lambda a, t: turned(LONG, a, t)}); lo2, hi2 = sorted((w * 1.2, w * 2.2)); b.block((x0 - .5, lo2, z - .5), (x0 + .15, hi2, z + .6), {"sides": lambda a, t: at(BLUE, a, .2 * t)})
    b = b.made("bars", .05); t = Shape(); i = math.ceil((back + .3 - GAP) / p - .5)
    while GAP + (i + .5) * p < 19.6 + STROKE:
        c = GAP + (i + .5) * p; i += 1
        for w in (-1, 1):
            q = [(c - .30 * p, z + .22), (c - .12 * p, z - .17), (c + .12 * p, z - .17), (c + .30 * p, z + .22)]; rows = [[(u, w * y, v) for u, v in q] for y in (1.92, 2.24)]; t.grid(rows, lambda i, j: turned(FLAT, .3 + .05 * j, .2 * i), True, w < 0); e = [rows[1][k] for k in range(4)]; t.face(e if w < 0 else e[::-1], [turned(FLAT, .3, .1)] * 4)
    return a, b, t.made("teeth")
def bolt():
    s = Shape(); s.turn([(10.8, .0), (10.8, 1.75), (11., 1.85), (18.9, 1.85), (19.1, 1.75), (19.1, .0)], BORE, lambda a, t: at(BLUE, fold(2 * t), a), 36, flip=True); return s.made("Bolt")
def trigger():
    s = Shape(); s.strip([(5.3, 1.0), (5.25, .2), (5.0, -.5), (4.95, -1.1), (5.15, -1.6), (5.55, -1.95)], .62, [.9, .75, .55, .42, .34, .22], lambda a, t: at(BLUE, t, .2 + .3 * a)); return s.made("Trigger", .05)
def joined(n, obs):
    obs = [o for o in obs if o]; bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1: bpy.ops.object.join()
    return obs[0]
def pictures(src):
    get = lambda f: cv2.imread(f"{src}/{f}.png").astype(np.float32) / 255
    put = lambda k, i, size: cv2.imwrite(f"{HERE}/Textures/T_Clockwork_{k}.jpg", (np.clip(cv2.resize(i, (size, size), interpolation=cv2.INTER_AREA), 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93 if k != "N" else 95])
    orm, base = get("OcclusionRoughnessMetallic"), get("BaseColor"); ao, rough, metal = orm[..., 2], orm[..., 1].copy(), orm[..., 0]; px = base.shape[0] / 16; blur = lambda i, k: cv2.GaussianBlur(i, (0, 0), k)
    box = lambda *q: np.s_[int(q[1] * px):int(q[3] * px), int(q[0] * px):int(q[2] * px)]
    #      its bumps were made for the model it came from, and lean whole surfaces over on any other. Keep only the scratches, the grain and the scrolls
    n = get("Normal"); m = cv2.medianBlur(cv2.resize((n * 255 + .5).astype(np.uint8), (2048, 2048), interpolation=cv2.INTER_AREA), 31); d = (n - cv2.resize(m, n.shape[:2]).astype(np.float32) / 255)[..., 1:] * 2
    #      the engraving: stepped edges on the sheet, so its lines are drawn again, smooth and cut in, on steel without the shadows of the parts that used to sit there
    b = box(0, 5.9, 6.5, 9.7); dark = (ao[b] < .5).astype(np.uint8); _, of, st, _ = cv2.connectedComponentsWithStats(dark); h, w = dark.shape; keep = [k for k in range(1, len(st)) if st[k][0] > 3 and st[k][1] > 3 and st[k][1] + st[k][3] < h - 3 and st[k][4] > 400]
    line = np.clip((blur(np.isin(of, keep).astype(np.float32), 14) - .5) * 5 + .5, 0, 1); dull = blur(cv2.dilate(dark, np.ones((9, 9))).astype(np.float32), 2)[..., None]
    steel = base[b] / np.maximum(blur(base[b], 14), .05); rough[b] = .36 + .24 * line + (orm[..., 1][b] - blur(orm[..., 1][b], 14)); base[b] = np.clip(.52 * (1 + (steel - 1) * 1.5), .3, .8) * (1 - .64 * line[..., None])
    deep = blur(line, 3); d[b] = d[b] * (1 - dull) + np.dstack([-cv2.Sobel(deep, cv2.CV_32F, 0, 1), cv2.Sobel(deep, cv2.CV_32F, 1, 0)]) * np.array([1.4, -1.4], np.float32)
    #      the wood: no shadows either, and the grey film round the lilies goes back to walnut
    b = box(*WOOD); c = base[b]; lit = c.mean(2, keepdims=True); tone = np.median(c[:int(1.2 * px), int(2 * px):int(6 * px)].reshape(-1, 3), 0); tone = tone / tone.mean(); grey = np.clip(1.25 - (c[..., 2:] - c[..., :1]) / np.maximum(lit, .05) * 1.1, 0, 1); grey = blur(grey, 6)[..., None]; iron = blur((metal[b] > .3).astype(np.float32), 1.5)[..., None]
    base[b] = (c * (1 - grey) + lit * tone * grey * .62) * (1 - iron) + np.minimum(c * 1.35, .75) * iron
    shade = np.ones_like(ao); b = box(*SCROLL); shade[b] = ao[b]
    put("B", base * (.55 + .45 * shade[..., None]), 2048); put("R", rough, 1024); d = np.clip(d, -.6, .6); put("N", np.dstack([np.sqrt(1 - np.minimum((d ** 2).sum(2), .8)), d]) / 2 + .5, 2048)
def parts():
    return {"Body": joined("Body", body()), "Pump": joined("Pump", pump()), "Bolt": bolt(), "Trigger": trigger(), **{"Gear" + "ABC"[k]: gear(k) for k in range(3)}}
def export(src):
    pictures(src); kit.scene()
    for n, o in parts().items(): save(o, "Clockwork_" + n)
if __name__ == "__main__" and sys.argv[1] == "export": export(sys.argv[2])
