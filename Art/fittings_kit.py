"""What a joiner, a plasterer and a plumber leave behind: skirting boards, cornices, picture rails, ceiling beams and roses, doorframes with thresholds and hinges, pipes, and on bare walls outdoors
plinths, string courses, piers, bricked-up windows, tie plates and vents.
Nothing is laid by hand. From every place you can stand the nearest walls are felt for on the finished map, as it was last exported (Art/Meshes), and a moulding runs along one for as long as the wall behind it
is flat and nothing is in its way: so it ends at a doorway, a poster or a growth by itself. The map is cut into the litter's squares, one model each: Fit_Docks_12_m13_m1 and so on. You can't bump into any of it.
  Moved a wall, or put something new on one? Export the Fit_ pieces of that district again and they fit themselves to it:  kit.export(only=[...])
  The litter and the traces don't look for these, so make these after them.
  KINDS: which kind of place gets what (the kinds are litter_kit's). Flick's wish (2026-12-28): no large bare surfaces, no bare joints between floor, wall and ceiling, proper doorframes."""
import math, os, random, sys
import numpy as np
from mathutils import Matrix, Vector as V
from traces_kit import BARE
pi, sin, cos = math.pi, math.sin, math.cos
HERE = os.path.dirname(os.path.abspath(__file__)); UP, DOWN = V((0, 0, 1)), V((0, 0, -1))
SKIP = ("Fx_", "Far_", "Break_", "Ooze_", "Litter_", "Fit_", "Papers", "Sky_Dome", "Cobble_Back", "Blackout", "Water", "In_Litter", "Ga_Litter", "Do_Litter", "Go_Litter", "Th_Litter", "St_Litter", "Ex_Litter", "St_Coal", "St_Ballast")
LOOSE = ("Trace_", "Blight_", "Growth", "Cave_", "Heart_", "Lift", "Mine_Cage", "Door_", "In_Body", "Tent", "Statue", "Set_", "Bed", "Bench", "Table", "Chair", "Crate", "Barrel", "Wardrobe", "Shelf", "Rubble", "Planks_Fallen", "Ga_Hedge", "Ga_Tree")   # in the way, but nothing is fixed to them
PAPERED = ("Th_House", "Th_Front")   # where red cloth is wallpaper
#        kind of place: (skirting, cornice, picture rail, a rail where the wall changes, doorframes, beams on a bare ceiling, pipes), each how likely
KINDS = {"house": (1, 1, .7, 1, 1, .75, .30), "ward": (1, 1, 0, 1, 1, .5, .65), "works": (0, 0, 0, .5, .9, 0, .55), "station": (.9, .8, 0, 1, 1, .5, .4), "church": (.9, .7, 0, .5, .8, 0, 0), "glass": (0, 0, 0, 0, .8, 0, .3), "sewer": (0, 0, 0, 0, .5, 0, .35), "street": (0, 0, 0, 0, .8, 0, 0), "square": (0, 0, 0, 0, .8, 0, 0), "park": (0, 0, 0, 0, .8, 0, 0)}
OUTSIDE = ("street", "square", "park", "works", "sewer")                    # kinds where a high bare wall is broken up
STEP, TRUE = .2, .016                                                       # how finely a wall is felt along, and how flat it has to be (m)
NONE = HERE + "/fittings_none.txt"
squares, COUNT = {}, {}                                                     # COUNT: how many of each were made, for whoever runs this

#        mouldings, cut across: (out from the wall, up), from the foot to the top
SKIRT = [(.026, 0), (.026, .135), (.019, .150), (.019, .160), (.008, .178), (0, .180)]
SKIRT_LOW = [(.020, 0), (.020, .090), (.006, .110), (0, .110)]
COVE = [(0, -.20), (.014, -.20), (.014, -.165), (.026, -.155), (.045, -.110), (.085, -.060), (.120, -.040), (.120, -.012), (.135, 0)]
CORNICE = [(0, -.30), (.018, -.30), (.024, -.275), (.018, -.255), (.018, -.185), (.040, -.170), (.050, -.125), (.095, -.075), (.140, -.055), (.140, -.022), (.165, -.012), (.165, 0)]
RAIL = [(0, -.03), (.012, -.03), (.030, -.006), (.030, .010), (.016, .024), (.016, .034), (0, .036)]
PICTURE = [(0, -.028), (.014, -.026), (.022, -.004), (.034, .006), (.034, .016), (.012, .024), (0, .024)]
PLINTH = [(.055, -.02), (.055, .34), (.028, .40), (0, .405)]
STRING = [(0, -.10), (.040, -.09), (.062, -.05), (.062, .05), (.030, .09), (0, .10)]


def add(k):
    """k: the kit module, after litter_kit has been added to it."""
    import litter_kit as LK, districts
    models = {}

    def model(n):
        """A piece as it was last exported, as plain numbers: corners, triangles, and what each is made of (None: nothing is fixed to it)."""
        if n not in models:
            import read_fbx as R
            f = f"{HERE}/Meshes/SM_{n}.fbx"
            if not os.path.exists(f): models[n] = None
            else: g = R.model(n); no = n.startswith(LOOSE); models[n] = np.asarray(g["v"], np.float32), np.asarray(g["t"]), np.array([None if no or q in BARE and not (q == "Cloth" and n.startswith(PAPERED)) else q for q in g["names"]] or [None], object)[g["m"]], float(np.linalg.norm(g["v"], axis=1).max(initial=0.)); R.model.cache_clear()
        return models[n]

    class Room:
        """Feeling about in the map round some spots."""
        def __init__(s, layout, spots, cell, room=13.):
            from mathutils.bvhtree import BVHTree
            lo, hi = [min(q[i] for q in spots) - room for i in range(3)], [max(q[i] for q in spots) + room for i in range(3)]; vs, ts, s.mat, s.own, s.lamps, base = [], [], [], [], [], 0; s.cell = cell; s.done = {}; s.taken = []; s.lined = []
            for n, x, y, z, a, k_ in k.district(layout).P:
                if n.startswith(SKIP) or any(not l - 150 < c < h + 150 for l, c, h in zip(lo, (x, y, z), hi)): continue
                g = model(n)
                if g is None or any(not l - g[3] * k_ < c < h + g[3] * k_ for l, c, h in zip(lo, (x, y, z), hi)): continue
                if n == "Ichor_Ceiling": s.lamps.append(V((x, y, z)))
                M = np.array(Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, "Z") @ Matrix.Scale(k_, 4)); v = g[0] @ M[:3, :3].T + M[:3, 3]; c = v[g[1]]; near = ((c.max(1) > lo) & (c.min(1) < hi)).all(1)
                if near.any(): used, t = np.unique(g[1][near], return_inverse=True); vs.append(v[used]); ts.append(t.reshape(-1, 3) + base); base += len(used); s.mat += list(g[2][near]); s.own += [n] * len(t.reshape(-1, 3))
            s.T = BVHTree.FromPolygons(np.concatenate(vs).tolist(), np.concatenate(ts).tolist(), all_triangles=True) if vs else None
        def ray(s, o, d, far): h, n, f, l = s.T.ray_cast(o, d, far); return None if h is None else (h, n, s.mat[f], l, s.own[f])
        def mine(s, q): return (math.floor(q.x / LK.SIDE), math.floor(q.y / LK.SIDE)) == s.cell[:2] and (s.cell[2] is None or districts.of(q.x, -q.y, s.cell[3]) == s.cell[2])
        def on(s, q, n, tol=TRUE):
            """Is q on bare wall that looks along n, with 28 cm of air in front? Gives what it is made of."""
            h = s.ray(q + n * .28, -n, .28 + tol); return h[2] if h and h[2] and abs(h[3] - .28) <= tol and abs(h[1].dot(n)) > .985 else None
        def under(s, q, far=.6): h = s.ray(q + UP * .3, DOWN, far); return h if h and abs(h[1].z) > .97 else None
        def flat(s, C, t, n, wide, high, foot=False):
            """Is the wall bare for wide by high round C (or up from it)?"""
            a, b = max(2, math.ceil(wide / .3)), max(2, math.ceil(high / .35))
            return all(s.on(C + t * wide * (i / a - .5) + UP * (high * (j / b - (0 if foot else .5)) + (.02 if foot and not j else 0)), n) for i in range(a + 1) for j in range(b + 1))
        def free(s, q, rad):
            if any((q - e).length < rad + w for e, w in s.taken): return False
            s.taken.append((q, rad)); return True
        def run(s, what, q, n, ok, far=11.):
            """How far a line along the wall through q carries on, as (from, to) in metres from q; None if it doesn't, or if that stretch has been done. ok(point) says whether it still can."""
            t = UP.cross(n); key = (what, round(math.atan2(n.y, n.x) * 30), round(q.dot(n) / .05), round(q.z / .08)); at = q.dot(t)
            if any(a - .02 < at < b + .02 for i in (-1, 0, 1) for j in (-1, 0, 1) for l in (-1, 0, 1) for a, b in s.done.get((what, key[1] + l, key[2] + i, key[3] + j), ())): return None
            if not ok(q): return None
            e = []
            for d in (-1, 1):
                u = 0.
                while u < far and ok(q + t * d * (u + STEP)): u += STEP
                a, b = u, u + STEP
                while b - a > .006: m = (a + b) / 2; a, b = (m, b) if ok(q + t * d * m) else (a, m)
                e.append(d * a)
            s.done.setdefault(key, []).append((at + e[0], at + e[1])); return tuple(e)

    # ---------------------------------------------------------------- shapes
    def mould(p, a, b, n, cut, mat, shade, ends=(True, True)):
        """A moulding along the wall from a to b."""
        for (o, u), (o2, u2) in zip(cut, cut[1:]):
            m = (a + b) / 2 + UP * (sum(q[1] for q in cut) / len(cut)) - n * .05; f = [a + n * o + UP * u, b + n * o + UP * u, b + n * o2 + UP * u2, a + n * o2 + UP * u2]; edge = abs(o - o2) < abs(u - u2) * .15
            p.face(f, mat, shade * (1. if edge else 1.12 if o2 < o else .8), both=False, out=m)
        for at, on, other in ((a, ends[0], b), (b, ends[1], a)):
            if on: p.face([at + n * o + UP * u for o, u in cut] + ([at + UP * cut[-1][1]] if cut[-1][0] > .001 else []) + [at + UP * cut[0][1]] * (cut[0][0] > .001), mat, shade * .8, both=False, out=other + UP * cut[0][1])
    def slab(p, c, t, n, wide, deep, high, mat, shade=None, bev=.006, tip=0.): p.box(c, (wide, deep, high), mat, (0, tip, math.degrees(math.atan2(t.y, t.x))), bev, shade)
    def tally(n): COUNT[n] = COUNT.get(n, 0) + 1

    def boards(p, R, r, q, n, e, cut, mat, shade, gone=.05, extend=True):
        """A long moulding in the lengths it was cut to: some have sprung, a few are gone. At an outer corner it goes on to meet the next one."""
        t = UP.cross(n); a, b = e; deep = max(o for o, u in cut); mid = UP * (sum(u for o, u in cut) / len(cut))
        if extend:
            open_ = lambda d, u: R.ray(q + mid + t * u + n * .2 + t * d * .04, -n, .5) is None and R.ray(q + mid + t * u + n * .03, t * d, deep + .05) is None
            a, b = a - deep * open_(-1, a), b + deep * open_(1, b)
        u = a; first = True
        while u < b - .02:
            long = min(b - u, r.uniform(2.2, 3.4)); long = b - u if b - u - long < .5 else long; m = q + t * (u + long / 2); last = u + long > b - .03
            if R.mine(m + n * .2) and r.random() > gone: mould(p, q + t * (u + (0 if first else .0015)), q + t * (u + long - (0 if last else .0015)), n, cut, mat, shade * r.uniform(.88, 1.08), (True, True)); tally("metres"); COUNT["metres"] += long - 1
            u += long; first = False

    def doorway(p, R, r, q, n, e, d, z0, kind):
        """The wall has stopped at e, going d along it. Is it because of a doorway? Then frame it."""
        t = UP.cross(n) * d; at = lambda u, z, o=0.: V((q.x, q.y, z0 + z)) + t * u + n * o; g = abs(e); hole = lambda u, z: (h := R.ray(at(u, z, .28), -n, .42)) is None
        if not hole(g + .12, 1.) or not hole(g + .30, 1.2): return False
        u = g + .5
        while u < g + 2.9 and not R.on(at(u, 1.), n): u += .08
        if u >= g + 2.9 or u < g + .62: return False
        a, b = u - .08, u
        while b - a > .005: m = (a + b) / 2; a, b = (a, m) if R.on(at(m, 1.), n) else (m, b)
        far = b; a, b = g - .05, g + .2
        while b - a > .005: m = (a + b) / 2; a, b = (m, b) if R.on(at(m, 1.), n) else (a, m)
        g = a; wide, c = far - g, (far + g) / 2; top = []
        for f in (.2, .5, .8):
            z = 1.7
            while z < 3.7 and not R.on(at(g + wide * f, z), n): z += .06
            a, b = z - .06, z
            while b - a > .005: m = (a + b) / 2; a, b = (a, m) if R.on(at(g + wide * f, m), n) else (m, b)
            top.append(b)
        if max(top) > 3.6 or max(top) - min(top) > .03 or min(top) < 1.8: return False
        high = min(top); C = at(c, high / 2)
        if not all(hole(g + wide * f, z) for f in (.15, .5, .85) for z in (.4, 1.4, high - .12)): return False
        w = .115 if kind in ("house", "ward", "station") else .15
        if not all(R.on(at(u, z), n) for u in (g - .02, g - w, far + .02, far + w) for z in (.2, high * .5, high)) or not all(R.on(at(u, high + w), n) for u in (g, c, far)): return False
        if not R.mine(C) or not R.free(C + n * .1, .25): return True
        stone = kind in ("street", "square", "sewer", "park", "church"); mat = "Stone" if stone else "Panel"; k_ = r.uniform(.75, 1.05); o = .045 if stone else .026
        for u in (g - w / 2 + .008, far + w / 2 - .008):                    # jambs, each on its block, and a head
            slab(p, at(u, high / 2 + .11, o / 2), t, n, w, o, high - .22, mat, k_); slab(p, at(u, .11, o / 2 + .005), t, n, w + .016, o + .010, .22, mat, k_ * .9)
            if not stone: s_ = 1 if u > c else -1; slab(p, at(u + s_ * (w / 2 - .014), high / 2 + .11, o + .006), t, n, .026, .020, high - .22, mat, k_ * 1.05); slab(p, at(u - s_ * (w / 2 - .020), high / 2 + .11, o + .002), t, n, .012, .008, high - .22, mat, k_)
        slab(p, at(c, high + w / 2 - .008, o / 2 + .003), t, n, wide + 2 * w + .01, o + .006, w, mat, k_ * 1.05)
        if stone: slab(p, at(c, high + w / 2 + .02, o + .012), t, n, .20, .07, w + .10, mat, k_ * 1.1, .015)
        else: slab(p, at(c, high + w + .010, o * .8), t, n, wide + 2 * w + .07, o * 1.6 + .02, .036, mat, k_ * 1.1); slab(p, at(c, high + w - .014, o + .008), t, n, wide + 2 * w + .03, .018, .02, mat, k_)
        tally("doorframes"); thick = 0.                                    # how thick is the wall? Then line it, once, from whichever side comes first
        for i in range(1, 23):
            x = [R.ray(at(c, 1., -i * .05), t * v, wide / 2 + .03) for v in (-1, 1)]
            if any(h is None or abs(h[3] - wide / 2) > .025 for h in x): break
            thick = i * .05
        if thick < .1 or any((x - at(c, 1., -thick / 2)).length < .5 for x in R.lined): return True
        R.lined.append(at(c, 1., -thick / 2)); hung = (R.ray(at(g - .3, 1., .2), -n, .4) or (0,) * 5)[4]
        if not stone:
            for u in (g + .009, far - .009): slab(p, at(u, high / 2, -thick / 2 - .01), t, n, .020, thick + .02, high, mat, k_ * .85, .003); slab(p, at(u + (.014 if u < c else -.014), high / 2, -thick / 2), t, n, .016, .034, high, mat, k_ * .9, .003)
            slab(p, at(c, high - .009, -thick / 2 - .01), t, n, wide, thick + .02, .020, mat, k_ * .8, .003); slab(p, at(c, high - .024, -thick / 2), t, n, wide, .034, .016, mat, k_ * .8, .003)
        fl = [R.under(at(g + wide * f, 0., -thick * h)) for f in (.15, .5, .85) for h in (-.1, .5, 1.1)]
        if all(fl) and max(h[0].z for h in fl) - min(h[0].z for h in fl) < .035:
            z = max(h[0].z for h in fl) - z0; worn = "Stone" if stone or kind != "house" else "Planks"; slab(p, at(c, z + .004, -thick / 2), t, n, wide - .004, thick + .09, .030, worn, r.uniform(.6, .85), .009); tally("thresholds")
            if not stone: slab(p, at(c, z + .021, -thick / 2), t, n, wide - .06, .045, .006, "OldBrass", .7, .002)
        if hung != "Go_Block" and (not stone or r.random() < .6):                                    # the door is long gone: its hinges and the plate its latch went into are still here
            s_ = r.choice((0, 1)); u, v = (g + .02, 1) if s_ else (far - .02, -1); y = -min(thick / 2 - .03, .06); metal = r.choice(("OldBrass", "Iron", "Iron"))
            for z in (.26, high / 2 + .05, high - .28):
                if r.random() < .12: continue
                slab(p, at(u + v * .003, z, y), t, n, .005, .075, .11, metal, .8, .001); a, b = at(u + v * .010, z - .058, y + .042), at(u + v * .010, z + .058, y + .042); p.tube([a, b], .008, metal, 7); swing = r.uniform(.2, 1.3); w_ = (t * v * cos(swing) + n * sin(swing)) * .07; p.face([a, a + w_, b + w_, b], metal, .7, both=True)
                [p.tube([at(u + v * .004, z + f, y - .02), at(u + v * .009, z + f, y - .02)], .006, metal, 6) for f in (-.035, 0, .035)]
            u, v = (far - .02, -1) if s_ else (g + .02, 1); slab(p, at(u + v * .003, 1.02, y), t, n, .005, .045, .17, metal, .9, .001); slab(p, at(u + v * .005, 1.03, y), t, n, .004, .018, .05, "Dark", .2, .001)
        return True

    def pipe(p, R, r, q, n, z0, z1, rad, mat="Iron"):
        """Up a wall, from the floor to the ceiling, held on by brackets."""
        off = rad + .03; t = UP.cross(n)
        if any(not R.on(V((q.x, q.y, z0 + (z1 - z0) * f)) + t * s, n) for f in (.02, .15, .3, .45, .6, .75, .9, .985) for s in (-rad - .02, rad + .02)) or not R.free(V((q.x, q.y, z0 + 1.)), rad + .10): return False
        at = lambda z, o=0.: V((q.x, q.y, z)) + n * (off + o); p.tube([at(z0), at(z1)], rad, mat, 10, r.uniform(.75, 1.)); z = z0 + r.uniform(.3, .7)
        for y in (z0 + .012, z1 - .012): p.lathe(at(y - .012), [(rad * 1.1, 0), (rad * 1.75, .001), (rad * 1.75, .018), (rad * 1.1, .024)], mat, 12, .8)
        while z < z1 - .2:
            p.lathe(at(z), [(rad, 0), (rad * 1.28, .006), (rad * 1.28, .07), (rad, .078)], mat, 10, .85); slab(p, at(z + .15, -off / 2 - .002), t, n, rad * 3.4, off, .028, "Iron", .7, .003); [p.tube([at(z + .15, -off + .002) + t * s * rad * 1.45, at(z + .15, -off + .016) + t * s * rad * 1.45], .008, "Iron", 6) for s in (-1, 1)]; z += r.uniform(1.1, 1.6)
        if r.random() < .35 and z1 - z0 > 2:                                # a stopcock
            z = z0 + r.uniform(.9, 1.4); p.lathe(at(z - .05), [(rad, 0), (rad * 1.5, .02), (rad * 1.5, .08), (rad, .10)], "OldBrass", 10, .8); a = at(z, rad * 1.4); p.tube([at(z, rad), a + n * .05], .009, "OldBrass", 6); g = [a + n * .05 + (t * cos(i * pi / 6) + UP * sin(i * pi / 6)) * .055 for i in range(13)]; p.tube(g, .008, "Iron", 6); [p.tube([g[i], g[i + 6]], .005, "Iron", 5) for i in (0, 3)]
        tally("pipes"); return True

    def along(p, R, r, q, n, e, z, rads, mat="Iron"):
        """Pipes side by side along a wall."""
        t = UP.cross(n); a, b = e; y = z
        for rad in rads:
            off = rad + .035; f = lambda u, o=0.: V((q.x, q.y, y)) + t * u + n * (off + o); p.tube([f(a + .02), f(b - .02)], rad, mat, 9, r.uniform(.75, 1.)); u = a + r.uniform(.3, .8)
            while u < b - .15: g = [f(u) + (n * cos(i * pi / 4) + UP * sin(i * pi / 4)) * (rad + .007) for i in range(9)]; p.tube(g, .009, "Iron", 5); slab(p, f(u, -off / 2), t, n, .024, off, .02, "Iron", .7, .002); u += r.uniform(1.0, 1.5)
            y -= rad * 2 + .06
        tally("pipes")

    # ---------------------------------------------------------------- what goes on to a high bare wall
    def pier(p, C, t, n, high, mat, r):
        w = r.choice((.46, .46, .58)); slab(p, C + UP * high / 2 + n * .045, t, n, w, .09, high, mat, r.uniform(.8, 1.), .012); slab(p, C + UP * .21 + n * .06, t, n, w + .10, .12, .44, "Stone", r.uniform(.7, .95), .02); slab(p, C + UP * (high - .06) + n * .06, t, n, w + .12, .13, .13, "Stone", r.uniform(.8, 1.), .02); slab(p, C + UP * (high - .19) + n * .052, t, n, w + .05, .11, .07, "Stone", .85, .015)
        if high > 3.6: slab(p, C + UP * 2.35 + n * .05, t, n, w + .04, .105, .16, "Stone", .85, .012)
    def blind(p, C, t, n, r):
        """A window somebody bricked up long ago. C: the middle of its sill."""
        w, h = r.choice(((.95, 1.65), (1.05, 1.8), (.85, 1.45))); mat = r.choice(("Brick", "Brick", "Planks")); f = lambda u, z, o: C + t * u + UP * z + n * o
        slab(p, f(0, -.07, .06), t, n, w + .42, .15, .13, "Stone", .9, .02); slab(p, f(0, h + .12, .045), t, n, w + .36, .10, .24, "Stone", .95, .02); slab(p, f(0, h + .14, .065), t, n, .22, .13, .32, "Stone", 1., .02)
        for s in (-1, 1):
            z = 0.
            while z < h - .02: a = min(h - z, r.choice((.22, .30))); g = .20 if round(z * 10) % 2 else .13; slab(p, f(s * (w / 2 + g / 2), z + a / 2, .032), t, n, g, .07, a - .008, "Stone", r.uniform(.8, 1.), .01); z += a
        p.face([f(-w / 2, 0, .004), f(w / 2, 0, .004), f(w / 2, h, .004), f(-w / 2, h, .004)], "Brick", .42, both=False, out=C - n)
        if mat == "Planks":
            z = .12
            while z < h - .1: slab(p, f(r.uniform(-.02, .02), z, .025 + .012 * r.random()), t, n, w + r.uniform(-.02, .16), .026, r.uniform(.15, .20), "Planks", r.uniform(.5, .9), .005, r.uniform(-4, 4)); z += r.uniform(.20, .30)
        else:
            [slab(p, f(r.uniform(-.4, .4) * w, r.uniform(.1, .9) * h, .008), t, n, .216, .03, .064, "Brick", r.uniform(.5, .9), .006, r.uniform(-3, 3)) for _ in range(9)]
        tally("bricked-up windows")
    def tie(p, C, t, n, r):
        """The end of an iron rod that holds the building together: a cross, a ring or an S."""
        f = lambda a, d, o=.03: C + (t * cos(a) + UP * sin(a)) * d + n * o; kind = r.randrange(3)
        if kind == 0: [p.beam(f(a, .34), f(a + pi, .34), .075, "Iron", .035, bev=.008) for a in (pi / 4, -pi / 4)]
        elif kind == 1: p.tube([f(i * pi / 8, .24) for i in range(17)], .026, "Iron", 7); [p.beam(f(a, .25), f(a + pi, .25), .05, "Iron", .03, bev=.006) for a in (0, pi / 2)]
        else: p.tube([C + n * .03 + t * .15 * sin(i / 12 * 2 * pi) * (1 if i < 6 else 1) + UP * (.36 - .06 * i) for i in range(13)], [.02 + .014 * sin(pi * i / 12) for i in range(13)], "Iron", 7)
        q = C + n * .045; slab(p, q, t, n, .12, .03, .12, "Iron", .8, .008, 45); p.tube([q, q + n * .05], .03, "Iron", 6); tally("tie plates")
    def vent(p, C, t, n, r):
        w, h = r.choice(((.46, .24), (.34, .34), (.62, .22))); slab(p, C + n * .012, t, n, w + .08, .024, h + .08, r.choice(("Iron", "Stone")), .8, .008); p.face([C + n * .0255 + t * a * w / 2 + UP * b * h / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "Dark", .15, both=False, out=C - n)
        for i in range(int(w / .055)): u = -w / 2 + (i + .5) * w / int(w / .055); p.beam(C + n * .032 + t * u - UP * h / 2, C + n * .032 + t * u + UP * h / 2, .016, "Iron", .012, bev=.002)
        p.beam(C + n * .034 - t * w / 2, C + n * .034 + t * w / 2, .018, "Iron", .012, bev=.002); tally("vents")

    def panel(p, C, t, n, w, h, mat, shade):
        """A frame of moulding on a wall, w by h."""
        cut = [(0, -.03), (.022, -.026), (.030, -.006), (.018, .006), (.018, .016), (0, .03)]; f = lambda u, z: C + t * u + UP * z
        for z, s_ in ((-h / 2, 1), (h / 2, -1)): mould(p, f(-w / 2 - .03, z), f(w / 2 + .03, z), n, [(o, u * s_) for o, u in cut][::s_], mat, shade)
        for u in (-w / 2, w / 2):
            for (o, a), (o2, a2) in zip(cut, cut[1:]): p.face([f(u + a, -h / 2) + n * o, f(u + a2, -h / 2) + n * o2, f(u + a2, h / 2) + n * o2, f(u + a, h / 2) + n * o], mat, shade * .95, both=False, out=f(u, 0) - n * .05)
        tally("wall panels")
    def bare_wall(p, R, r, q, n, z0, fine=False, upper=False):
        """A stretch of wall outdoors, or in a works or a sewer, that is high and has nothing on it. fine: it is the inside of a hall. upper: it starts in the air, set back over a lower part."""
        t = UP.cross(n); C = V((q.x, q.y, z0 + 1.5)); mat = R.on(C, n)
        if mat not in ("Brick", "Stone", "Ashlar", "MossStone", "BrickFlesh", "TileWhite") + (("Panel", "Cloth") if fine else ()): return
        e = R.run("wall", C, n, lambda w: R.on(w, n) and R.on(w + UP * .8, n))
        if not e or e[1] - e[0] < 1.6: return
        g = R.ray(C + n * .1, UP, 14.); roof_ = g[0].z - .3 if g else 1e9; own = random.Random("%s %.1f %.1f %.1f" % (mat, C.dot(n), C.z, (C + t * e[0]).dot(t))); a, b = e; long = b - a
        foot = V((q.x, q.y, z0)); z = z0 + 2.4
        while z < min(z0 + 14, roof_) and R.on(V((q.x, q.y, z + .3)), n): z += .3
        top = z - z0; stone = "Stone"
        back = None if upper or fine else R.ray(V((q.x, q.y, z + 1.6)) + n * .2, -n, 5.)
        if back and back[2] and back[3] > .3 and back[1].dot(n) ** 2 > .97 and (g := R.ray(back[0] + n * .12, DOWN, 3.)): bare_wall(p, R, r, back[0], n, g[0].z, False, True)
        g = None if upper or fine else R.run("plinth", foot + UP * .2, n, lambda w: R.on(w, n) and R.on(w + UP * .22, n) and (h := R.under(V((w.x, w.y, z0)) + n * .07)) and abs(h[0].z - z0) < .05)
        if g and g[1] - g[0] > 1.2: boards(p, R, own, foot, n, g, PLINTH, stone, .85, 0.)
        for h in ([3.05] if fine else [own.uniform(3.7, 4.1)] if top > 4.8 else []) + ([own.uniform(7.4, 7.8)] if top > 8.6 else []) + ([top - .35] if top > 5.6 else []):
            c = foot + UP * h; g = R.run("string", c, n, lambda w: R.on(w - UP * .11, n) and R.on(w + UP * .11, n))
            if g and g[1] - g[0] > 2: boards(p, R, own, c, n, g, STRING, stone, .95, .02)
        gap = own.uniform(3.4, 5.2); many = max(1, round(long / gap)); gap = long / many; piers = top > 3. and own.random() < .7 and long > 5
        for i in range(many + 1):
            u = a + gap * i
            if piers and 0 < i < many:
                D = foot + t * u; low = 2.92 if fine else 3.45 if top > 4.8 else min(top - .25, 4.4)
                if R.mine(D + n * .2) and R.flat(D, t, n, .7, low, True) and R.free(D + UP, .3):
                    pier(p, D, t, n, low, mat if mat != "TileWhite" else "Brick", own); tally("piers"); at = 4.25   # and on up the wall, a storey at a time
                    while at + 2.9 < top:
                        h = min(2.95, top - .5 - at)
                        if R.flat(D + UP * at, t, n, .7, h, True): pier(p, D + UP * at, t, n, h, mat, own)
                        at += 3.75
            if i == many: break
            u += gap / 2; storeys = [(2.35, .5)] + [(z_, .75) for z_ in (6., 9.7) if top > z_ + 1.4]
            for up, often in storeys:
                D = foot + t * (u + (own.uniform(-.3, .3) if up < 3 else 0)); what = own.random(); tests = [("blind", 1.6, 2.4, up)] * (what < often) + [("tie", .85, .85, up + (.8 if top > 3.6 else .15)), ("vent", .8, .5, own.choice((.75, 2.6)) if up < 3 else up)][:: 1 if what < .85 else -1]
                if fine:                                                # halls: frames of moulding instead
                    w, h, y = gap - own.uniform(.7, .9), 1.35 if up < 3 else 2.2, 2.05 if up < 3 else up - 1.3
                    if w > .7 and R.mine(D + n * .2) and R.flat(D + UP * y, t, n, w + .1, h + .1) and R.free(D + UP * y, min(w, h) * .5): panel(p, D + UP * y, t, n, w, h, "Panel" if mat in ("Brick", "Panel", "Cloth") else "Stone", .9)
                    continue
                for name, w, h, y in tests:
                    q_ = D + UP * y
                    if not R.mine(q_ + n * .2) or not R.flat(q_, t, n, w, h) or not R.free(q_, w * .55): continue
                    if name == "blind": blind(p, q_ - UP * .85, t, n, own)
                    elif name == "tie": tie(p, q_, t, n, own)
                    else: vent(p, q_, t, n, own)
                    break

    # ---------------------------------------------------------------- ceilings
    def beams(p, R, r, q, n, e, c, mat):
        """Beams from this wall straight across to the one opposite, if the ceiling between is bare."""
        t = UP.cross(n); gap = 1.75; first = math.ceil(((q.dot(t) + e[0]) + .35) / gap); high, w = (.15, .13) if mat == "Planks" else (.07, .16)
        for i in range(first, first + 14):
            u = i * gap - q.dot(t)
            if u > e[1] - .35: break
            a = V((q.x, q.y, c - high * .5)) + t * u; h = [R.ray(a + t * s + UP * o + n * .02, n, 9.) for s in (-w / 2 - .02, 0, w / 2 + .02) for o in (-high * .55, high * .3)]
            if any(x is None or x[2] is None or x[1].dot(n) > -.97 and x[1].dot(n) < .97 for x in h) or max(x[3] for x in h) - min(x[3] for x in h) > .03 or h[0][3] < 2.: continue
            long = h[0][3] + .02; roof = [R.ray(a + n * long * f - UP * .1, UP, .5) for f in (.03, .15, .3, .45, .6, .75, .9, .97)]
            if any(x is None or abs(x[0].z - c) > .012 for x in roof): continue
            m = a + n * long / 2
            if not R.mine(m) or not R.free(m, .5): continue
            slab(p, V((m.x, m.y, c - high / 2 + .004)), n, t, long, w, high, mat, r.uniform(.75, .95), .014); tally("beams")
            for s in (.0, 1.): slab(p, V((a.x, a.y, c - high - .05)) + n * (.05 if not s else long - .05), n, t, .10, w * .8, .11, mat, .8, .012)

    def rose(p, R, L):
        """Plaster leaves round the lamp's own plate."""
        h = R.ray(L - UP * .25 + V((.5, 0, 0)), UP, .8)
        if not h or h[2] is None or not R.mine(L): return
        c = h[0].z; hs = [R.ray(V((L.x + cos(a) * .66, L.y + sin(a) * .66, c - .2)), UP, .3) for a in np.arange(8) * pi / 4]
        if any(x is None or abs(x[0].z - c) > .01 for x in hs): return
        def turned(prof): p.lathe((L.x, L.y, c), prof[::-1], "Stone", 36, .95)
        turned([(.62, 0), (.62, -.016), (.585, -.028), (.56, -.018), (.42, -.018), (.40, -.034), (.37, -.036), (.34, -.02), (.34, 0)])
        for i in range(12): a = i * pi / 6; d = V((cos(a), sin(a), 0)); m = V((L.x, L.y, c - .02)) + d * .49; q = V((-d.y, d.x, 0)); p.face([m - d * .065, m + q * .045 - UP * .006, m + d * .06, m - q * .045 - UP * .006][::-1], "Stone", 1.1, both=False, out=m + UP); [p.face([m - d * .065, m + d * .06, m + q * s * .02 - UP * .022], "Stone", 1., both=False, out=m + UP) for s in (-1, 1)]
        tally("ceiling roses")

    # ---------------------------------------------------------------- one square of the map
    def fill(name):
        layout, spots, at0, cell = squares[name]
        def make(p):
            R = Room(layout, spots, cell); O = V(at0)
            for L in R.lamps: rose(p, R, L)
            for s in spots if R.T else ():
                s = V(s); r = random.Random("fit %.2f %.2f %.2f" % tuple(s)); h = R.ray(s + UP * .5, DOWN, 1.6)
                if h is None: continue
                n = h[4]; kind = "works" if n.startswith("Range_") else next((v for a, v in LK.LITTER.items() if n.startswith(a)), "square" if layout == "surface" else "street")
                if kind not in KINDS: continue
                skirt, corn, picture, change, door, beam, plumb = KINDS[kind]; z1 = h[0].z; t0 = 0.
                for i in range(12):
                    a = t0 + i * pi / 6; w = R.ray(V((s.x, s.y, z1 + 1.0)), V((cos(a), sin(a), 0)), 2.6)
                    if not w or w[2] is None or abs(w[1].z) > .06: continue
                    n = V((w[1].x, w[1].y, 0)).normalized(); n = -n if n.x * cos(a) + n.y * sin(a) > 0 else n
                    if -(n.x * cos(a) + n.y * sin(a)) < .5: continue
                    q = w[0]; f = R.under(V((q.x, q.y, z1)) + n * .05)
                    if not f or abs(f[0].z - z1) > .12: continue
                    z0 = f[0].z; q = V((q.x, q.y, z0)); t = UP.cross(n); own = random.Random("%.1f %.1f" % (q.dot(n), z0)); mat = R.on(q + UP * 1.0, n)
                    if not mat: continue
                    roof = R.ray(q + n * .09 + UP * 1.6, UP, 4.6); inside = roof is not None and abs(roof[1].z) > .99 and roof[2] is not None; c = roof[0].z if inside else None; stone = mat in ("Stone", "Ashlar", "MossStone", "GreatStone")
                    wood = "Stone" if stone or kind in ("church", "station") else "Panel"
                    # the foot, and doorways where it stops
                    e = None
                    if mat != "Planks" and "Slate" not in mat:
                        e = R.run("foot", q + UP * .06, n, lambda w: R.on(w, n) and R.on(w + UP * .09, n) and (g := R.under(V((w.x, w.y, z0)) + n * .05)) is not None and abs(g[0].z - z0) < .02)
                        if e:
                            if inside and e[1] - e[0] > .25 and own.random() < skirt: boards(p, R, own, q - UP * .004, n, e, SKIRT_LOW if kind == "ward" else SKIRT, wood, .8, .05 if wood == "Panel" else .01)
                            if own.random() < door: [doorway(p, R, r, q, n, u, d, z0, kind if inside or kind not in ("house", "ward") else "street") for u, d in ((e[0], -1), (e[1], 1))]
                    if inside:
                        w = R.ray(V((s.x, s.y, c - .36)), -n, 3.); w0 = q                       # the wall under the ceiling can stand back behind the panelling
                        if w and w[2] and w[1].dot(n) ** 2 > .97: q = V((w[0].x, w[0].y, z0))
                        high = c - z0; big = high > 3.4 and kind in ("house", "church", "station")
                        if own.random() < corn:
                            cut = CORNICE if big else COVE; low = -cut[0][1]
                            e = R.run("top", V((q.x, q.y, c - .03)), n, lambda w: R.on(w, n) and R.on(w - UP * low, n) and (g := R.ray(w + n * .10 - UP * .15, UP, .3)) is not None and g[2] is not None and abs(g[0].z - c) < .012)
                            if e and e[1] - e[0] > .7:
                                boards(p, R, own, V((q.x, q.y, c)), n, e, cut, "Panel" if mat in ("Planks", "Panel") or roof[2] == "Planks" and not stone else "Stone", .95, .04)
                        if own.random() < beam:
                            e = R.run("beam", V((q.x, q.y, c - .03)), n, lambda w: R.on(w, n) is not None)
                            if e and e[1] - e[0] > 1.5: beams(p, R, own, q, n, e, c, "Planks" if roof[2] in ("Planks", "Panel") else "Stone")
                        if high > 2.9 and own.random() < picture:
                            y = z0 + min(high - .62, 2.55); e = R.run("picture", V((q.x, q.y, y)), n, lambda w: R.on(w - UP * .04, n) and R.on(w + UP * .04, n))
                            if e and e[1] - e[0] > .8: boards(p, R, own, V((q.x, q.y, y)), n, e, PICTURE, "Panel", .85, .05)
                        q = w0
                        if own.random() < change:                           # tiles below, plaster above: a rail to finish them
                            was = None
                            for i_ in range(14):
                                y = .55 + i_ * .1; m = R.on(q + UP * y, n)
                                if was and m and m != was:
                                    a_, b_ = y - .1, y
                                    while b_ - a_ > .004: m_ = (a_ + b_) / 2; a_, b_ = (m_, b_) if R.on(q + UP * m_, n) == was else (a_, m_)
                                    Q = q + UP * b_; e = R.run("rail", Q, n, lambda w: R.on(w - UP * .05, n) == was and R.on(w + UP * .05, n) == m)
                                    if e and e[1] - e[0] > .3: boards(p, R, own, Q, n, e, RAIL, "Panel" if wood == "Panel" else "Stone", .8, .03)
                                    break
                                was = m
                        if r.random() < plumb * .10:                        # a pipe up the wall, in a corner if there is one near
                            side = r.choice((-1, 1)); g = R.ray(q + UP * 1.2 + n * .10, t * side, 2.5); rad = r.choice((.022, .034, .055)); u = g[3] - rad - .07 if g else r.uniform(.1, .5)
                            pipe(p, R, r, q + t * side * u, n, z0, c, rad)
                        if r.random() < plumb * .045 and high > 2.5:
                            y = c - r.uniform(.42, .58); rads = r.choice(((.03,), (.03, .02), (.05, .03, .02), (.05,)))
                            e = R.run("pipes", V((q.x, q.y, y)), n, lambda w: R.on(w, n) and R.on(w - UP * .3, n) and R.on(w + UP * .06, n), 6.)
                            if e and e[1] - e[0] > 1.6 and R.mine(q + t * sum(e) / 2 + n * .2): along(p, R, r, q, n, e, y, rads)
                    if kind in OUTSIDE: bare_wall(p, R, r, q, n, z0)
                    elif inside: pass
                    elif R.ray(q + n * .3 + UP * 1.6, UP, 12.5):                # a hall: skirting, and frames and pilasters up the wall
                        if e and e[1] - e[0] > .25: boards(p, R, own, q - UP * .004, n, e, [(o * 1.4, u * 1.6) for o, u in SKIRT], "Stone" if stone else "Panel", .85, .02)
                        bare_wall(p, R, r, q, n, z0, True)
            p.v = [v - O for v in p.v]
            if not p.v: p.face([(0, 0, -.5), (.01, 0, -.5), (0, .01, -.5)], "Iron")
        make.__doc__ = "Mouldings, doorframes and pipes in one square of the map."
        return make
    def lay(P, layout):
        """Adds the squares to a layout, once everything else is in it. Those where nothing could be fixed are in fittings_none.txt; delete that file to have every one tried again."""
        none = set(open(NONE).read().split()) if os.path.exists(NONE) else ()
        for n, (l, spots, _) in LK.squares.items():
            if l != layout: continue
            q = "Fit" + n[6:]
            if q in none: continue
            at = tuple(round(sum(c) / len(spots), 1) for c in zip(*spots)); x, y, z = spots[0]; squares[q] = (layout, spots, at, (math.floor(x / LK.SIDE), math.floor(y / LK.SIDE), districts.of(x, -y, z) if layout == "lantern_row" else None, z)); k.K[q] = fill(q); P.append((q, *at, 0, 1))
    k.lay_fittings = lay
