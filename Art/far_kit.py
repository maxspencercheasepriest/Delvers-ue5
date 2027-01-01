"""The far city: what you see past the edge of the map. High up in the living walls of six districts the flesh has torn open, and through each tear there is more city, which nobody can get to.
On the core's side of the ring the streets climb towards the beast itself, glowing at the end of every view, so the same thing is seen from the Docks, the Infirmary, the Theatre and the Terraces.
On the outer side, from the Gardens and the Gaol, it is what was built and given up first: gasholders, mills and a viaduct going off into the smoke. The Old Town's cave is big enough to have its own:
drowned streets out past the houses, in the dark under the ribs.
Each view is one model, Far_..., with its district's cave's origin, no collision and no shadow. All but the torn edge is one material, Far, which no lamp lights: the colours painted here are what you
see, haze and all, and a colour's alpha is how much it swells with the beast's heart. So a view costs a few thousand triangles and one thing to draw.
The caves leave a hole wherever opened() says so. After moving one: export the cave and its view (kit.export([...])), then kit.layout and Art/weather_map.py, and run Scripts/test_far.py."""
import math, random
import bpy  # (mathutils comes with it)
from math import sin, cos, pi
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.noise import noise as N
from ways_kit import stands
import sys
sys.path.append(__file__.rsplit("/", 1)[0] + "/../Content/Python")
from cave_life import FAR
from districts import CORE

#        view: its district's layout, the cave, which way from the cave's middle (degrees), how high its middle is, half as wide, half as high, how far it goes back, how much it widens on the way (metres to a metre), what it shows
VIEWS = {"Far_Docks": ("docks", "Do_Cave", 121., 15.5, 17., 7.2, 150., .42, "core"),
         "Far_Infirmary": ("infirmary", "In_Cave", 72., 15.5, 13., 6.6, 130., .36, "core"),
         "Far_Theatre": ("theatre", "Th_Cave", 112., 15.0, 13., 6.2, 130., .42, "core"),
         "Far_Terraces": ("terraces", "Te_Cave", 262., 22.5, 12., 6.4, 50., .24, "core"),
         "Far_Gardens": ("gardens", "Ga_Cave", 108., 15.5, 17., 7.0, 140., .42, "outer"),
         "Far_Gaol": ("gaol", "Go_Cave", 66., 15.0, 15., 6.8, 150., .42, "outer")}
MIDDLE = {"Do_Cave": (57., 50., 45.), "In_Cave": (53., 42., 25.), "Th_Cave": (46., 44., 38.5), "Te_Cave": (46., 47., 41.), "Ga_Cave": (55., 49., 44.), "Go_Cave": (49., 50., 45.)}   # half as long, half as wide, and how far in the middle is
#        what the air glows with a long way off (before the haze), and how dark the nearest roofs are
GLOW = {"core": ((.33, .070, .021), (.018, .0055, .0042)), "outer": ((.27, .096, .040), (.024, .0130, .0115)), "drowned": ((.075, .022, .013), (.010, .0045, .004))}
NIGHT, LIT, EMBER = (.0016, .0012, .0012), (.30, .115, .030), (.26, .050, .010)
BACK = 38.                                         # how far from the hole somebody on the ground usually is when they look: the far roofs are fitted to that, m
WHOLE = [False]                                    # true while a cave is made without its holes, to find its skin


def paint(c, beat=0.):
    """A colour as the material wants it: brightest is FAR["bright"], and square-rooted so that the darkest ones still have steps between them."""
    return (*[min(1., max(0., v / FAR["bright"])) ** (1 / FAR["curve"]) for v in c], beat)
def mix(a, b, t): return tuple(u + (v - u) * t for u, v in zip(a, b))


class View:
    """The place of one view, in its cave's own metres: t to the right as you look out, d out past the wall, z up."""
    def __init__(s, name):
        s.name = name; s.layout, s.cave, a, s.mid, s.wide, s.high, s.deep, s.flare, s.kind = VIEWS[name]; A, B, O = MIDDLE[s.cave]; a = math.radians(a); r = random.Random(name); s.ph = r.uniform(0, 6), r.uniform(0, 6)
        w = V((A * cos(a) * .95, B * sin(a) * .95 + O, s.mid)); n = V((B * cos(a), A * sin(a), 0)).normalized()
        if s.kind == "core": c = stands(s.layout, s.cave).inverted() @ V((CORE[0], -CORE[1], 0)) - w; n = (n * .45 + V((c.x, c.y, 0)).normalized()).normalized()  # look at it, or nearly
        s.at, s.out, s.side = w, n, V((n.y, -n.x, 0))
    def w(s, t, d, z): return V((s.at.x + s.side.x * t + s.out.x * d, s.at.y + s.side.y * t + s.out.y * d, z))
    def into(s, q): e = V(q) - s.at; return e.dot(s.side), e.dot(s.out), q[2]
    def edge(s, a): return 1 + .13 * sin(3 * a + s.ph[0]) + .08 * sin(5 * a + s.ph[1]) + .06 * sin(11 * a + 2 * s.ph[0]) + .04 * sin(17 * a + s.ph[1])
    def holds(s, q, more=0.):
        """Whether a bit of the cave's skin is in the hole."""
        t, d, z = s.into(q); h = z - s.mid; return d > -14 and math.hypot(t / (s.wide + more), h / (s.high + more)) < s.edge(math.atan2(h / s.high, t / s.wide))
    def base(s, d): return s.mid - s.high - 2.4 + .12 * d                       # the hill the far streets stand on
    def half(s, d): return s.wide + 1.5 + s.flare * d                           # how far to each side there is anything
    def top(s, d): return s.mid + s.high + 2 + .50 * d
    def sees(s, h, d): return 1.7 + (h - 1.7) * (BACK + d) / BACK                   # what somebody down on the ground, well back, sees at the height h of the hole, d further on


BY_CAVE = {v[1]: n for n, v in VIEWS.items()}; _views = {}
def view(n):
    if n not in _views: _views[n] = View(n)
    return _views[n]
def opened(cave, c):
    """Whether this bit of a cave's skin is where it has torn open: c in the cave's own metres."""
    return not WHOLE[0] and cave in BY_CAVE and view(BY_CAVE[cave]).holds(c)


class Town:
    """Puts up plain buildings that are only ever seen from one side, coloured by how far off they are."""
    def __init__(s, p, at, glow, sun, deep, r): s.p, s.at, s.sun, s.deep, s.r = p, at, sun, deep, r; s.hot, s.dim = GLOW[glow]; s.small = 1.
    def air(s, t, d, z):
        """What the air is lit with there: brightest round the core, or low down along the horizon."""
        a, h, wide, tall = s.sun; k = math.exp(-((t / max(d + BACK, 1) - a) / wide) ** 2 - (((z - 1.7) / max(d + BACK, 1) - h) / tall) ** 2); return mix(s.dim, s.hot, k)
    def tone(s, t, d, z, foot, edge=0.):
        far = min(1., max(0., d / s.deep)); f = .01 + .56 * far ** 1.7 + (.22 * far + .01) * math.exp(-max(0, z - foot) / (4 + 10 * far)); return mix(NIGHT, s.air(t, d, z), min(.92, f + edge * (.10 + .25 * far)))
    def face(s, q, foot, edge=0., colour=None, beat=0., out=None):
        s.p.face([s.at(*v) for v in q], "Far", [paint(colour or s.tone(*v, foot, edge), beat) for v in q], both=False, out=s.at(*out) if out else s.at(q[0][0], 9999, q[0][2]))
    def sunny(s, t, d): return 1 if s.sun[0] * (d + BACK) > t else -1             # which side of it the light is on
    def block(s, t, d, z0, w, h, deep, foot=None):
        """A box: its front, both sides and its top."""
        a, b, e, z1 = t - w / 2, t + w / 2, d + deep, z0 + h; foot = z0 if foot is None else foot; mid = (t, d + deep / 2, z0 + h / 2); n = max(1, round(h / 9))
        for i in range(n):
            u, v = z0 + h * i / n, z0 + h * (i + 1) / n; s.face([(a, d, u), (b, d, u), (b, d, v), (a, d, v)], foot, 0., out=mid)
            for x, k in ((a, -1), (b, 1)): s.face([(x, d, u), (x, e, u), (x, e, v), (x, d, v)], foot, 1. if k == s.sunny(t, d) else 0., out=mid)
        s.face([(a, d, z1), (b, d, z1), (b, e, z1), (a, e, z1)], foot, .35, out=mid)
    def windows(s, t, d, z0, w, h, share, colour=LIT):
        g = s.small * min(1., .62 + .38 * d / 60); size = .9 * g, 1.6 * g; across, up = 2.6 * g, 3.6 * g; m, n = int((w - 1.2 * g) / across), int((h - 2 * g) / up)
        for i in range(m):
            for j in range(n):
                if s.r.random() < share: x, z = t + (i - (m - 1) / 2) * across, z0 + 1.6 * g + j * up; k = s.r.uniform(.25, 1.) * (1 - .35 * min(1, d / s.deep)); a, b = size[0] / 2, size[1]; s.face([(x - a, d - .12, z), (x + a, d - .12, z), (x + a, d - .12, z + b), (x - a, d - .12, z + b)], 0, colour=tuple(v * k for v in colour))
    def pitched(s, t, d, z, w, h, deep, foot, along=True):
        """A roof with its ridge across the view, or towards you."""
        a, b, e = t - w / 2 - .3, t + w / 2 + .3, d + deep; m = (t, d + deep / 2, z)
        if along: s.face([(a, d - .3, z), (b, d - .3, z), (b, d + deep / 2, z + h), (a, d + deep / 2, z + h)], foot, .22, out=m); [s.face([(x, d, z), (x, e, z), (x, d + deep / 2, z + h)], foot, 1. if k == s.sunny(t, d) else 0., out=m) for x, k in ((a, -1), (b, 1))]
        else: s.face([(a, d, z), (b, d, z), (t, d, z + h)], foot, 0., out=m); [s.face([(x, d, z), (x, e, z), (t, e, z + h), (t, d, z + h)], foot, .9 if k == s.sunny(t, d) else .1, out=m) for x, k in ((a, -1), (b, 1))]
    def turned(s, t, d, prof, foot, n=10, edge=1.):
        """Something round: [(radius, height)] from the bottom."""
        for (r0, a), (r1, b) in zip(prof, prof[1:]):
            for i in range(n):
                g, k = pi * i / n, pi * (i + 1) / n; q = [(t - cos(g) * r0, d - sin(g) * r0, a), (t - cos(k) * r0, d - sin(k) * r0, a), (t - cos(k) * r1, d - sin(k) * r1, b), (t - cos(g) * r1, d - sin(g) * r1, b)]
                if r1 < .02: q = q[:3]
                if r0 < .02: q = [q[0], q[2], q[3]]
                lit = -cos((g + k) / 2) * s.sunny(t, d); s.face(q, foot, edge * max(0., lit) ** 1.5, out=(t, d, (a + b) / 2 - (r0 - r1) * .2))
    def bar(s, a, b, w, foot):
        """A beam, flat towards you."""
        x, z = b[0] - a[0], b[2] - a[2]; L = math.hypot(x, z) or 1; i, j = -z / L * w / 2, x / L * w / 2; s.face([(a[0] - i, a[1], a[2] - j), (b[0] - i, b[1], b[2] - j), (b[0] + i, b[1], b[2] + j), (a[0] + i, a[1], a[2] + j)], foot, .12)
    # ---------------------------------------------------------------- what stands there
    def house(s, t, d, z, w, h, deep=9.):
        r = s.r; s.block(t, d, z - 6, w, h + 6, deep, z); s.windows(t, d, z, w, h, .15); along = r.random() < .6; tall = w * .28 if not along else r.uniform(2.4, 4.4) * s.small; s.pitched(t, d, z + h, w, tall, deep, z, along)
        for q in (-1, 1):
            if r.random() < .75: c, g = t + q * w * r.uniform(.3, .44), s.small; H = r.uniform(3, 5.6) * g; s.block(c, d + deep * .3, z + h - .4, 1.3 * g, H, 1.6, z); s.block(c - .28 * g, d + deep * .3 + .5, z + h - .6 + H, .4 * g, 1.2 * g, .5, z)
    def tower(s, t, d, z, w, h, spire, clock=False):
        s.block(t, d, z - 6, w, h + 6, w, z); s.block(t, d - .5, z + h, w + 1.2, 1.0, w + 1, z)
        for q in (-1, 1): s.turned(t + q * w * .5, d, [(.55, z + h + 1), (.55, z + h + 2.6), (0, z + h + 5.8)], z, 5)
        c = d + w / 2; k = [(w * .47, z + h + 1), (w * .40, z + h + 1 + spire * .12), (w * .17, z + h + 1 + spire * .62), (0, z + h + 1 + spire)]; s.turned(t, c, k, z, 6); s.bar((t, c, z + h + spire), (t, c, z + h + spire + 3.2), .35, z); s.bar((t - .9, c, z + h + spire + 2.2), (t + .9, c, z + h + spire + 2.2), .3, z)
        if clock: s.p.face([s.at(t + cos(i * pi / 8) * w * .30, d - .3, z + h - w * .5 + sin(i * pi / 8) * w * .30) for i in range(16)], "Far", paint(tuple(v * .55 for v in LIT)), out=s.at(t, d + 9, z + h - w * .5))
        else: [s.face([(t + q * w * .2 - .5, d - .15, z + h - 6), (t + q * w * .2 + .5, d - .15, z + h - 6), (t + q * w * .2 + .5, d - .15, z + h - 2), (t + q * w * .2 - .5, d - .15, z + h - 2)], z, colour=NIGHT) for q in (-1, 1)]
    def dome(s, t, d, z, R, h): s.block(t, d, z - 6, R * 2.6, h + 6, R * 2, z); s.windows(t, d, z, R * 2.6, h, .12); c = d + R; s.turned(t, c, [(R, z + h), (R, z + h + R * .5)] + [(R * 1.04 * cos(i * pi / 14), z + h + R * .5 + R * 1.25 * sin(i * pi / 14)) for i in range(7)] + [(R * .16, z + h + R * 1.72), (R * .16, z + h + R * 2.1), (0, z + h + R * 2.6)], z, 14)
    def stack(s, t, d, z, r, h): s.turned(t, d, [(r * 1.25, z - 6), (r * 1.2, z + 3), (r * .8, z + h - 2.6), (r * 1.08, z + h - 2), (r * 1.08, z + h - .6), (r * .86, z + h)], z, 8)
    def mill(s, t, d, z, w, h):
        s.block(t, d, z - 6, w, h + 6, 12, z); s.windows(t, d, z, w, h, .07, EMBER); n = max(2, round(w / 6))
        for i in range(n): c = t + (i - (n - 1) / 2) * w / n; s.face([(c - w / n / 2, d, z + h), (c + w / n / 2, d, z + h), (c + w / n / 2, d, z + h + 3.4)], z); s.face([(c + w / n / 2, d, z + h), (c + w / n / 2, d + 12, z + h), (c + w / n / 2, d + 12, z + h + 3.4), (c + w / n / 2, d, z + h + 3.4)], z, .6, out=(c, d + 6, z + h))
    def gasholder(s, t, d, z, R, h, full):
        s.turned(t, d + R, [(R * .95, z - 6), (R * .95, z + h * full), (R * .5, z + h * full + R * .12), (0, z + h * full + R * .16)], z, 14); n = 9; q = [(t - cos(pi * i / (n - 1)) * R, d + R - sin(pi * i / (n - 1)) * R) for i in range(n)]
        for x, y in q: s.bar((x, y, z - 4), (x, y, z + h), .55, z)
        for (a, b), (c, e) in zip(q, q[1:]):
            for k in (1., .66, .33): s.bar((a, b, z + h * k), (c, e, z + h * k), .45, z)
            s.bar((a, b, z + h * .66), (c, e, z + h), .22, z); s.bar((a, b, z + h), (c, e, z + h * .66), .22, z)
    def viaduct(s, a, b, z, h, step=11.):
        """Arches from (t, d) to (t, d)."""
        L = math.dist(a, b); n = max(1, round(L / step)); at = lambda k: (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k); W = .5 * .72 / n
        for i in range(n):
            m = (i + .5) / n; arch = [(m - W * cos(pi * j / 8), z + h - 5.4 + 3.9 * sin(pi * j / 8)) for j in range(9)]; line = [(i / n, z - 9)] + [(i / n, z + h)]
            for (u, g), (v, k) in zip(arch, arch[1:]): s.face([(*at(u), g), (*at(v), k), (*at(v), z + h), (*at(u), z + h)], z)
            for u, v in ((i / n, m - W), (m + W, (i + 1) / n)): s.face([(*at(u), z - 9), (*at(v), z - 9), (*at(v), z + h), (*at(u), z + h)], z)
        s.bar((*at(0), z + h + .5), (*at(1), z + h + .5), 1.1, z)
    def crane(s, t, d, z, h, way): s.bar((t - 1.6, d, z - 5), (t - .5, d, z + h), .5, z); s.bar((t + 1.6, d, z - 5), (t + .5, d, z + h), .5, z); [s.bar((t - 1.6 + 1.1 * i / 5, d, z + h * i / 5), (t + 1.6 - 1.1 * (i + 1) / 5, d, z + h * (i + 1) / 5), .25, z) for i in range(5)]; s.bar((t - way * h * .25, d, z + h), (t + way * h * .75, d, z + h * 1.22), .6, z); s.bar((t, d, z + h * 1.3), (t + way * h * .75, d, z + h * 1.22), .2, z); s.bar((t + way * h * .72, d, z + h * 1.2), (t + way * h * .72, d, z + h * .7), .16, z)


def tear(k, p, v):
    """The torn edge: a thick lip of flesh that rolls out over the wall and back through the hole, with cords stretched across the corners. Returns its last ring, out behind the wall."""
    WHOLE[0] = True; q = type(p)(v.cave); k.K[v.cave](q); WHOLE[0] = False; T = BVHTree.FromPolygons([w[:] for w in q.v], [f for f in q.f]); r = random.Random(v.name + "edge")
    def skin(t, z):
        h = T.ray_cast(v.w(t, -26, z), v.out, 60)[0]; return v.into(h)[1] if h else 0.
    n = 96; rings = []
    for grow, out, lump in ((4.6, .45, 0), (2.0, -.30, .4), (.3, -.55, .8), (-.35, .15, .8), (-.7, 1.6, .5), (-.4, 4.5, .3)):
        ring = []
        for i in range(n):
            a = 2 * pi * i / n; e = v.edge(a); c, s_ = cos(a), sin(a); g = grow + lump * (N(V((c * 3.1, s_ * 3.1, 7. + grow * .3))) * 1.5 + 1.1 * N(V((c * 9, s_ * 9, grow)))); t, z = (v.wide * e + g) * c, v.mid + (v.high * e + g) * s_; ring.append(v.w(t, skin(t, z) + out - lump * 1.1 * N(V((c * 6, s_ * 6, 3.))), z))
        rings.append(ring)
    for i, (A, B) in enumerate(zip(rings, rings[1:])):
        for j in range(n):
            m = (j + 1) % n; q = [A[j], A[m], B[m], B[j]]; c = sum(q, V((0, 0, 0))) / 4; t, d, z = v.into(c); h = v.w(t * .4, d - 6, v.mid + (z - v.mid) * .4); sh = [.8, .7, .6, .36, .16, .05]
            p.face(q, "CaveFlesh", [sh[i], sh[i], sh[i + 1], sh[i + 1]], True, [(j / 5, i * .35), ((j + 1) / 5, i * .35), ((j + 1) / 5, i * .35 + .35), (j / 5, i * .35 + .35)], out=c * 2 - h, both=False)
    def on(a, more=-.4, d=.2): e = v.edge(a); t, z = (v.wide * e + more) * cos(a), v.mid + (v.high * e + more) * sin(a); return v.w(t, skin(t, z) + d, z)
    for i in range(26):                                                              # rags of it, still hanging on
        a = 2 * pi * (i + r.uniform(-.35, .35)) / 26; w, L = r.uniform(.03, .075), r.uniform(1.0, 3.6) * (.55 + .45 * abs(sin(a))); f, g = on(a - w, .5), on(a + w, .5); m = (f + g) / 2; way = (v.w(0, 0, v.mid) - m); way.z += -3 if sin(a) > 0 else -1; way.normalize(); u = m + way * L * .55 + v.out * r.uniform(-.7, .5); k0, k1 = u + (f - m) * .5, u + (g - m) * .5; e = m + way * L + v.out * r.uniform(-.6, .9) - V((0, 0, .25 * L))
        p.face([f, g, k1, k0], "CaveFlesh", [.6, .6, .4, .4], True, [(0, 0), (.3, 0), (.25, .3), (.05, .3)]); p.face([k0, k1, e], "CaveFlesh", [.4, .4, .25], True, [(.05, .3), (.25, .3), (.15, .5)], both=True)
    for i, x in enumerate((-.66, -.24, .20, .62)):                                    # the beast's ribs, laid bare: the city is on the other side of them
        x += r.uniform(-.05, .05); y = math.sqrt(1 - x * x); f, g = (on(math.atan2(e * y, x), 1.2, .9) for e in (-1, 1)); lean = v.side * r.uniform(-1.6, 1.6); q = [f.lerp(g, t) + v.out * (3.0 * sin(pi * t)) + lean * sin(pi * t) for t in (j / 14 for j in range(15))]; w = r.uniform(.42, .62)
        fat = [w * (1.25 - .45 * sin(pi * j / 14) + .10 * N(V((j * .7, i * 9., 1.)))) for j in range(15)]
        if i == r.randrange(4) or i == 1: q, fat = q[6:], [*fat[6:]]; fat[0] *= .25; fat[1] *= .8    # one is snapped off short
        p.tube(q, fat, "CaveBone", 10, .55)
    for a, b, w in ((.35, 1.0, .20), (2.0, 2.8, .24), (3.6, 4.2, .15), (5.5, 6.1, .20)):   # cords across the corners
        a += r.uniform(-.12, .12); b += r.uniform(-.12, .12); f, g = on(a), on(b); m = (f + g) / 2 + (v.w(0, 1.5, v.mid) - (f + g) / 2) * r.uniform(.06, .16); p.tube([f * (1 - t) ** 2 + m * 2 * t * (1 - t) + g * t * t for t in (i / 12 for i in range(13))], [w * (1.9 - 1.25 * sin(pi * i / 12) ** .6) for i in range(13)], "CaveVein", 8, .5)
    for _ in range(12):                                                              # and threads from the top of it
        a = r.uniform(.5, pi - .5); f = on(a, -.4, .4); L = r.uniform(1.2, 4.2); p.tube([f + V((0, 0, .6)), f - V((0, 0, L * .4)), f - V((r.uniform(-.2, .2), r.uniform(-.2, .2), L))], [.14, .08, .03], "CaveVein", 6, .5)
    return rings[-1]


def bowl(p, v, town, rim):
    """What closes the view off on every side, so that no line through the hole ever leaves it: the air itself, lit from far away."""
    n, rings = len(rim), [rim]; ds = [9, 18, 30, 46, 64, 84, 106, 128, 150]; ds = [d * v.deep / 150 for d in ds]
    for d in ds:
        ring, w, lo, hi = [], v.half(d), v.base(d) - .6, v.top(d); m, h = (lo + hi) / 2, (hi - lo) / 2
        for i in range(n): a = 2 * pi * i / n; c, s_ = cos(a), sin(a); f = lambda x: math.copysign(abs(x) ** .72, x); ring.append(v.w(f(c) * w, d, m + f(s_) * h))
        rings.append(ring)
    for f in (.72, .46, .22): c = v.w(0, v.deep * (1 + .16 * (1 - f)), (v.base(v.deep) + v.top(v.deep)) / 2); rings.append([c + (q - v.w(0, v.deep, c.z)) * f for q in rings[len(ds)]])
    def tone(q):
        t, d, z = v.into(q); far = min(1., max(0., d / v.deep)); s_ = .5 + .5 * N(q / 17) + .25 * N(q / 6); return paint(mix(NIGHT, town.air(t, d, z), min(1., (.05 + .95 * far ** 1.1) * (.72 + .5 * s_))), .8 * far)
    c = v.w(0, v.deep * 1.16, v.into(sum(rings[-1], V((0, 0, 0))) / n)[2])
    for A, B in zip(rings, rings[1:]):                                               # (close behind the lip it can lie in folds, so there it is seen from both sides)
        for i in range(n):
            j = (i + 1) % n; q = [A[i], A[j], B[j], B[i]]; m = sum(q, V((0, 0, 0))) / 4; t, d, z = v.into(m); h = v.w(0, min(d - 2, v.deep * .7), (v.base(d) + v.top(d)) / 2); [p.face(o, "Far", [tone(e) for e in o], both=A is rim, out=m * 2 - h) for o in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))]
    for i in range(n): q = [rings[-1][i], rings[-1][(i + 1) % n], c]; p.face(q, "Far", [tone(e) for e in q], both=False, out=c + v.out * 50)


def beast(town, v, d, R):
    """The core: a swollen side of something, as big as a hill, ribbed, with light in its veins."""
    p, r = town.p, town.r; c = v.sees(v.mid + v.high * .92, d) - R; n, m = 40, 16; g = {}
    def on(a, h, more=0.): f = 1 + .05 * sin(a * 9 + 2 * sin(h * 3)) + .07 * N(V((cos(a) * 2, sin(a) * 2, h * 2 + 5))) + more; return -cos(a) * R * 1.25 * cos(h) * f, d + R * .45 - sin(a) * R * .45 * cos(h) * f, c + R * sin(h) * f
    def tone(a, h): lum = .30 + .70 * abs(cos(a)) ** 3 + .35 * h; f = .5 + .5 * sin(a * 9 + 2 * sin(h * 3)); return mix((.012, .0030, .0018), town.hot, min(1., .10 + .34 * lum * (.45 + .55 * f)))
    for j in range(m):
        for i in range(n):
            k = [(pi * (i + x) / n, pi / 2 * (j + y) / m - .25 * (1 - (j + y) / m)) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))]
            for o in ((0, 1, 2), (0, 2, 3)):
                q = [on(*k[e]) for e in o]
                if math.dist(q[1], q[2]) < .05: continue
                p.face([town.at(*e) for e in q], "Far", [paint(tone(*k[e]), 1.) for e in o], both=False, out=town.at(0, d + R * .5, c))
    for i in range(17):   # veins, thick where they come up out of the streets
        a, q = pi * (.06 + .88 * i / 16) + r.uniform(-.05, .05), []; lean = 0.
        for j in range(24): q.append(on(a, pi / 2 * (.02 + .86 * j / 23), .02)); lean = lean * .7 + r.uniform(-.022, .022); a += lean
        w = R * r.uniform(.006, .016)
        for j, (e, f) in enumerate(zip(q, q[1:])): x, z = f[0] - e[0], f[2] - e[2]; L = math.hypot(x, z) or 1; s0, s1 = (w * (1.1 - .95 * (j + b) / 23) for b in (0, 1)); town.face([(e[0] - z / L * s0, e[1] - .4, e[2] + x / L * s0), (e[0] + z / L * s0, e[1] - .4, e[2] - x / L * s0), (f[0] + z / L * s1, f[1] - .4, f[2] - x / L * s1), (f[0] - z / L * s1, f[1] - .4, f[2] + x / L * s1)], 0, colour=tuple(u * (1.5 - .035 * j) for u in town.hot), beat=1.)


def rows(town, v, layers, k):
    """Street behind street, each higher than the last. layers: how far off, how high its roofs reach in the hole (0 at its foot, 1 at its top), how uneven."""
    r = town.r; small = town.small = min(1., .25 + .75 * k)                            # a view that hasn't much room is built smaller, so that it looks as far off as the rest
    for d, reach, rough in layers:
        d *= k; W = v.half(d) - 4; t, z = -W, v.base(d); full = v.sees(v.mid - v.high + 2 * v.high * reach, d) - z; ph = r.uniform(0, 99)
        while t < W:
            w = r.uniform(6.5, 13) * small; h = max(5. * small, full * (1 + rough * 1.6 * N(V((t / 19, ph, 0)))) - 3.5)
            if t + w > W: break
            town.house(t + w / 2, d + r.uniform(-1.5, 1.5), z, w, h); t += w + (r.uniform(1.5, 5) if r.random() < .22 else 0)
    for q in (-1, 1):                                                                # and up both sides, for whoever looks in at a slant
        d = 40 * k
        while d < v.deep * .82: w = r.uniform(6, 10) * small; z = v.base(d); h = max(5. * small, (v.sees(v.mid - v.high + 2 * v.high * r.uniform(.05, .42), d) - z) * .9); town.house(q * (v.half(d) - 3.5 - w / 2), d, z, w, h, r.uniform(6, 9)); d += r.uniform(9, 15)


def scene(k, p, name):
    v = view(name); town = Town(p, v.w, v.kind, None, v.deep, random.Random(name)); s = v.deep / 150; r = town.r; h = lambda reach, d: v.sees(v.mid - v.high + 2 * v.high * reach, d) - v.base(d)
    mid = (v.mid - 1.7) / BACK; town.sun = (0., mid * 1.05, .36, .24) if v.kind == "core" else (.16, mid * .80, .70, .22); rim = tear(k, p, v); bowl(p, v, town, rim); put = lambda f, t, d, *a: f(t, d * s, v.base(d * s), *a)
    if v.kind == "core":
        beast(town, v, 132 * s, 58 * s ** .9); rows(town, v, ((20, .00, .22), (38, .10, .28), (60, .20, .34), (84, .29, .32), (106, .36, .28)), s); q = {"Far_Docks": 1, "Far_Infirmary": -1, "Far_Theatre": 1, "Far_Terraces": -1}[name]
        for t, d, w, reach, spire in ((-15 * q, 46, 6.5, .44, 15), (24 * q, 70, 7.5, .52, 22), (-36 * q, 92, 8, .54, 26), (9 * q, 98, 5.5, .50, 17)):
            if abs(t * s) < v.half(d * s) - 6: town.tower(t * s, d * s, v.base(d * s), w * (.5 + .5 * s), max(6, h(reach, d * s)), spire * (.4 + .6 * s), clock=w == 7.5)
        put(town.dome, -20 * q * s, 78, 9 * (.4 + .6 * s), max(5, h(.38, 78 * s))); [put(town.stack, t * q * s, d, (.7 + d / 130) * (.4 + .6 * s), h(e, d * s)) for t, d, e in ((13, 44, .66), (33, 66, .74), (37, 67, .66), (-47, 100, .76))]
        z = v.base(52 * s) + h(.20, 52 * s) - 12; town.viaduct((-v.half(52 * s) + 5, 52 * s), (v.half(52 * s) * .1 * q, 56 * s), z, 12.)
    else:
        rows(town, v, ((20, .00, .20), (40, .10, .26), (66, .19, .32), (96, .27, .32), (124, .33, .27)), s); q = 1 if name == "Far_Gardens" else -1
        put(town.gasholder, -17 * q, 48, 12, h(.54, 48), .55); put(town.gasholder, 34 * q, 88, 15, h(.60, 88), .8); put(town.gasholder, 2 * q, 100, 14, h(.56, 100), .3); put(town.mill, 15 * q, 52, 30, h(.32, 52)); put(town.mill, -34 * q, 94, 40, h(.42, 94))
        for t, d, e in ((8, 58, .74), (22, 60, .86), (26, 60, .80), (-30, 100, .78), (-38, 102, .88), (-46, 104, .74), (50, 118, .74), (17, 122, .76)): put(town.stack, t * q, d, .9 + d / 110, h(e, d))
        put(town.tower, -4 * q, 76, 7, h(.48, 76), 20, False); put(town.crane, 6 * q, 36, h(.52, 36), q); d = 70; town.viaduct((-v.half(d) + 4, d), (v.half(d + 14) - 4, d + 14), v.base(d) + h(.24, d) - 15, 15., 12.)
        if name == "Far_Gardens": p.v[:] = [V((q[0], q[1], max(q[2], 8.))) if v.into(q)[1] > 12 else q for q in p.v]   # the Dead Line runs underneath, and its feet must not stand in it


# ---------------------------------------------------------------- the Old Town's drowned streets
#        where, which way it looks (degrees, 0 is south), how long, how high, and what: out on the cave's own floor, where nobody can walk
DROWNED = [(-88, -62, 20, 30, 15, "row"), (-40, -66, 8, 26, 17, "row"), (-14, -70, 0, 7, 27, "tower"), (14, -66, 0, 34, 14, "row"), (52, -68, -6, 26, 18, "row"), (84, -70, 0, 8, 31, "tower"), (108, -64, -12, 30, 15, "row"), (-66, -72, 10, 2, 34, "stack"), (30, -74, 0, 2, 36, "stack"), (35, -74, 0, 2, 31, "stack"),
           (-74, 62, 170, 28, 16, "row"), (-22, 64, 180, 32, 15, "row"), (12, 70, 180, 7, 28, "tower"), (40, 68, 180, 24, 18, "row"), (84, 70, 185, 28, 16, "row"), (-48, 72, 178, 2, 35, "stack"), (62, 74, 180, 2, 33, "stack"), (112, 68, 195, 8, 26, "tower"),
           (-108, 28, 100, 22, 14, "row"), (-110, -28, 80, 22, 15, "row"), (158, -22, -80, 22, 17, "row"), (160, 34, -100, 20, 15, "row")]
def drowned(k, p):
    r = random.Random("drowned"); floor = k.P("Cave_Floor"); k.K["Cave_Floor"](floor); T = BVHTree.FromPolygons([q[:] for q in floor.v], floor.f)
    for x, y, turn, long, high, what in DROWNED:
        a = math.radians(turn); side, back = V((-cos(a), -sin(a), 0)), V((sin(a), -cos(a), 0)); at = lambda t, d, z: V((x, y, z)) + side * t + back * d; h = [T.ray_cast(at(t, 0, 40), V((0, 0, -1)), 80)[0] for t in (-long / 2, 0, long / 2)]; z = min([q.z for q in h if q] or [-4.]) - 1.2
        town = Town(p, at, "drowned", (.0, .3, 3., 3.), 40, r); foot = z
        if what == "tower": town.tower(0, 0, z, long, high, 13)
        elif what == "stack": town.stack(0, 0, z, 1.7, high)
        else:
            t = -long / 2
            while t < long / 2 - 5: w = r.uniform(6, 10); town.house(t + w / 2, r.uniform(-1, 1), z - r.uniform(0, 2.4), w, high * r.uniform(.6, 1.) - 3, 8.); t += w


P_, L_, CAMS = [], [], {}
def lay(P):
    """Puts every view where its cave is."""
    for n, v in VIEWS.items(): q = next(e for e in P if e[0] == v[1]); P.append((n, *q[1:]))
    P.append(("Far_OldTown", 0, 0, 0, 0, 1))
def add(k):
    def make(n):
        def fn(p): scene(k, p, n)
        fn.__name__ = n; k.piece(fn)
    for n in VIEWS: make(n)
    def Far_OldTown(p): drowned(k, p)
    k.piece(Far_OldTown)
