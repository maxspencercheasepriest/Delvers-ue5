"""What the people of the city left: adverts, theatre bills and handwritten notes on the walls, wires and pipes along them, drains at their feet, bottles, and what stands on the furniture.
Like the litter underfoot (litter_kit.py) nothing of this is laid by hand: each thing is dropped on to the finished map and only stays if the wall or floor behind all of it is flat and
nothing is in the way. The map is cut into the same squares, one model each: Trace_Docks_12_m13_m1 and so on. You can't bump into any of it.
  Moved a wall, or added growth over one? Export the Trace_ pieces of that district again and they fit themselves to it.
  HERE_: which paper a district gets. RATE: how much of everything a kind of place gets (the kinds are litter_kit's).
What each place has of its own (curtains, ropes, cell cards) is in places_kit.py."""
import math, os, random
import numpy as np
from mathutils import Matrix, Vector as V
import notices_art as NA
pi, sin, cos = math.pi, math.sin, math.cos
SKIP = ("Fx_", "Ooze_", "Litter_", "Trace_", "Fit_", "Papers", "Sky_Dome", "Cobble_Back", "Blackout", "Water", "In_Litter", "Ga_Litter", "Do_Litter", "Go_Litter", "Th_Litter", "St_Litter", "Ex_Litter", "St_Coal", "St_Ballast", "Te_Washing", "In_Sacs", "Ga_Sacs", "Ga_Lily")
BARE = ("BlightFlesh", "BlightVein", "Window", "Room", "Glass", "Pane", "Lamp", "Bulb", "Growth", "Flesh", "BrickFlesh", "Posters", "Notices", "Scraps", "Dark", "Cloth", "Canvas", "CaveFlesh", "CaveRock", "CaveBone", "MineRock", "SacSkin", "SacCore", "IchorFluid", "BoneWeb", "Gilt", "Paper", "HeartFlesh", "CaveVein")   # nothing is stuck on these
MOVES = ("Blight_", "Or_", "Cornice_", "Roof_", "Chimney_", "Lift", "Mine_Cage", "St_Engine", "Growth", "Cave_", "In_Body", "Tent", "Ga_Growth", "Ga_Hedge", "Ga_Tree", "Te_Cave", "In_Cave", "Do_Cave", "Go_Cave", "Th_Cave", "Ga_Cave", "Statue")
PAPER = {"street": NA.ADS + NA.BILLS + NA.PRINTED, "square": NA.ADS[:7] + NA.BILLS[:6] + ["auction", "strike", "work", "reward_child", "relief"], "house": NA.NOTES + ["evict", "e_gas"], "ward": NA.ENAMEL[:6] + ["e_matron", "note_thomas", "note_wait", "water", "quarantine"] + [f"chart_{i}" for i in range(8)], "park": ["bill_circus", "bill_lecture", "soap", "corsets", "e_trespass", "reward_child", "curfew"], "glass": ["e_gas", "note_warm", "e_private"],
         "church": ["bill_minster", "bill_lecture", "burials", "note_thomas", "relief", "missing_two"], "works": ["e_cranes", "e_trespass", "e_nosmoke", "work", "strike", "missing_two", "boots", "lamp_oil"], "mine": ["note_count", "note_walls", "e_trespass", "missing_two"], "sewer": ["note_sing", "note_wait", "water", "note_count"], "station": ["cocoa", "tonic", "soap", "e_cocoa", "e_mustard", "emigrate", "note_thomas", "e_spit", "e_trespass"], "line": ["e_trespass", "note_count"]}
HERE_ = {"Theatre": ("street", NA.BILLS * 3 + ["house_full", "corsets"]), "Terraces": ("street", ["evict", "strike", "relief", "work", "note_dog", "note_rent", "auction", "quarantine", "note_door", "tonic", "water"] * 2), "Gaol": ("street", ["reward_child", "work", "curfew", "e_trespass", "e_silence"]), "Infirmary": ("street", ["quarantine", "tonic", "water", "burials", "missing_two", "e_visitors"]), "Docks": ("street", ["emigrate", "work", "lamp_oil", "boots", "e_cranes", "strike"] * 2), "Exchange": ("street", ["corsets", "closed", "auction", "pells", "soap", "bill_lecture"] * 2)}
#        for every metre of floor with a wall beside it: how often there is a patch of paper, a run of wire or pipe, a drain, and a huddle of bottles
RATE = {"street": (0.408, .022, .040, .014), "square": (0.264, .006, .020, .002), "house": (0.216, .020, 0, .040), "ward": (0.264, .030, 0, .070), "park": (0.120, 0, .006, .004), "glass": (0.072, .012, 0, .02), "church": (0.096, .004, 0, .006), "works": (0.300, .040, .014, .010), "mine": (0.060, .015, 0, .010), "sewer": (0.072, .035, 0, .008), "station": (0.240, .025, .006, .012), "line": (0.048, .045, 0, .004)}
TABLES = {"Table": "house", "In_Locker": "ward", "In_Desk": "desk", "Bar": "bar", "Workbench": "bench", "Ga_Bench": "bench", "Counter_Grille": "desk", "Ex_Desk": "desk", "In_Trolley": None}   # furniture with something on it
squares, PUT = {}, {}     # (PUT: how many sheets each district got, for whoever runs this)


def add(k):
    """k: the kit module, after litter_kit has been added to it."""
    import litter_kit as LK, perches
    P_ = k.P

    # ---------------------------------------------------------------- the few shapes all of it is made of
    def swatch(n): x, y, w, h = NA.CELLS[n][:4]; return ((x + w / 2) / NA.S, 1 - (y + h / 2) / NA.S)
    def dye(p, was, colour):
        """Gives everything added since `was` one plain colour off the sheet."""
        c = swatch(colour)
        for i in range(was, len(p.f)):
            if p.m[i] == "Notices": p.uv[i] = [c] * len(p.f[i])
    def tube(p, pts, r, colour, n=6, shade=1.):
        was = len(p.f); p.tube(pts, r, "Notices", n, shade); dye(p, was, colour)
    def box(p, c, d, colour, rot=(0, 0, 0), bev=.004, shade=1.): was = len(p.f); p.box(c, d, "Notices", rot, bev, shade); dye(p, was, colour)
    def lathe(p, M, prof, colour, n=8, shade=1.):
        was, v = len(p.f), len(p.v); p.lathe((0, 0, 0), prof, "Notices", n, shade); dye(p, was, colour); p.v[v:] = [M @ q for q in p.v[v:]]
    def paper(p, C, n, cell, r, scale=1., worn=.5, lean=None, off=.004):
        """A sheet with its middle at C on a wall that looks along n. worn: how likely a corner has come away or been torn off."""
        x, y, w, h, wide, tall = NA.CELLS[cell]; wide *= scale; tall *= scale; right = V((0, 0, 1)).cross(n).normalized(); up = n.cross(right); t = r.gauss(0, .025) if lean is None else lean; right, up = right * cos(t) + up * sin(t), up * cos(t) - right * sin(t)
        stiff = cell.startswith(("e_", "plaque", "card")); a, b = (1, 1) if stiff else (4, 6); torn = not stiff and r.random() < worn * .6; curl = not stiff and r.random() < worn; cu, cv = r.choice((0, 1)), r.choice((0, 0, 1)); far = r.uniform(.25, .6); g = {}
        for i in range(a + 1):
            for j in range(b + 1):
                u, v = i / a, j / b; d = math.hypot((u - cu) * wide, (v - cv) * tall) / wide
                if torn and d < far + .3 and 0 < i < a and 0 < j < b: u += r.uniform(-.09, .09); v += r.uniform(-.06, .06)
                z = off + (0 if stiff else r.uniform(0, .003)); z += max(0, far - d) ** 2 * wide * 1.1 if curl and not torn else 0
                g[i, j] = (C + right * (u - .5) * wide + up * (v - .5) * tall + n * z, ((x + u * w) / NA.S, 1 - (y + (1 - v) * h) / NA.S), d)
        for i in range(a):
            for j in range(b):
                q = [g[i, j], g[i + 1, j], g[i + 1, j + 1], g[i, j + 1]]
                if torn and sum(e[2] for e in q) / 4 < far * .8: continue
                p.face([e[0] for e in q], "Notices", r.uniform(.85, 1.05), False, [e[1] for e in q], both=curl and not torn, out=None)
        if stiff:  # a plate has a thickness, and stands off the wall on its screws
            q = [g[0, 0], g[1, 0], g[1, 1], g[0, 1]]; m = sum((e[0] for e in q), V()) / 4; c = swatch("rust")
            for e, f in zip(q, q[1:] + q[:1]): p.face([e[0], e[0] - n * off, f[0] - n * off, f[0]], "Notices", .6, False, [c] * 4, out=m, both=False)
    def bottle(p, M, r, big=1.):
        """A medicine bottle, standing or lying."""
        c = r.choice(("brown", "brown", "cobalt", "bottle", "clear")); h = r.uniform(.10, .21) * big; w = h * r.uniform(.17, .26); lies = r.random() < .22
        if lies: M = M @ Matrix.Translation((0, 0, w)) @ Matrix.Rotation(pi / 2, 4, "X")
        lathe(p, M, [(w * .9, 0), (w, h * .05), (w, h * .62), (w * .38, h * .76), (w * .36, h * .93), (w * .5, h * .94), (w * .5, h)], c, 8, r.uniform(.8, 1.1))
        if r.random() < .55: lathe(p, M, [(w * .33, h), (w * .36, h * 1.08)], "cork", 6)
        x, y, a, b = NA.CELLS[f"label_{r.randrange(16)}"][:4]; s = .55; e = w * 1.03
        q = [[M @ V((e * sin(t), -e * cos(t), z)) for z in (h * .14, h * .52)] for t in (-s * 1.6, 0, s * 1.6)]
        for i in (0, 1): p.face([q[i][0], q[i + 1][0], q[i + 1][1], q[i][1]], "Notices", 1., True, [((x + a * (i + u) / 2) / NA.S, 1 - (y + b * (1 - v)) / NA.S) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))], both=False)
    def bowl(p, M, r=None, w=.13): lathe(p, M, [(w * .55, 0), (w * .95, .05), (w * 1.06, .062)], "white", 12); lathe(p, M, [(w * 1.05, .062), (w * .9, .05), (w * .5, .012), (0, .010)][::-1], "white", 12, .8)
    def tools(p, M, r, n=5):
        """A surgeon's things on an enamel tray, .34 by .22 m."""
        q = lambda *a: M @ V(a); was, v = len(p.f), len(p.v); p.box((0, 0, .008), (.36, .24, .016), "Notices", bev=.004); [p.box(c, d, "Notices", bev=.002) for c, d in (((0, -.117, .02), (.36, .006, .02)), ((0, .117, .02), (.36, .006, .02)), ((-.177, 0, .02), (.006, .24, .02)), ((.177, 0, .02), (.006, .24, .02)))]; dye(p, was, "white"); p.v[v:] = [M @ a for a in p.v[v:]]
        for i in range(n):
            x = -.13 + .26 * i / max(1, n - 1) + r.uniform(-.01, .01); a = r.gauss(0, .16); e = lambda s, u=0.: q(x + s * sin(a) + u * cos(a), s * cos(a) - u * sin(a), .022); kind = r.randrange(4)
            if kind == 0: tube(p, [e(-.08), e(.02)], .0035, "steel", 5); tube(p, [e(.02), e(.05, .002), e(.08, .006)], [.005, .006, .001], "steel", 4)                                  # a knife
            elif kind == 1: [tube(p, [e(-.07, s * .014), e(-.05, s * .02), e(0, 0), e(.07, -s * .004)], .0028, "steel", 4) for s in (-1, 1)]                                          # forceps
            elif kind == 2: box(p, e(-.06), (.03, .06, .014), "bone", (0, 0, -math.degrees(a)), .003); was = len(p.f); p.face([e(-.03, -.004), e(-.03, .03), e(.10, .024), e(.10, .0)], "Notices", 1., both=True); dye(p, was, "steel")   # a bone saw
            else: tube(p, [e(-.05), e(.03)], .009, "clear", 6); tube(p, [e(-.08), e(-.05)], .003, "brass", 5); tube(p, [e(.03), e(.08)], .0014, "steel", 4)                             # a syringe
        if r.random() < .5: lathe(p, M @ Matrix.Translation((.07, .05, .016)), [(0, 0), (.05, .001), (.056, .002)], "blood", 9)
    def crutch(p, foot, top, side):
        d = side * .10; tube(p, [foot, foot.lerp(top, .55) + d * .7, top + d], .012, "cork", 5); tube(p, [foot, foot.lerp(top, .55) - d * .7, top - d], .012, "cork", 5); tube(p, [top - d * 1.2, top + d * 1.2], .024, "linen", 6); tube(p, [foot.lerp(top, .6) - d * .7, foot.lerp(top, .6) + d * .7], .012, "cork", 5)
    def bag(p, M, r):
        """A doctor's bag, open."""
        was, v = len(p.f), len(p.v); p.box((0, 0, .11), (.42, .20, .22), "Notices", bev=.03, shade=.9); p.box((0, 0, .222), (.36, .13, .01), "Notices", bev=.002, shade=.25); dye(p, was, "tar")
        for s in (-1, 1): tube(p, [(-.18, s * .09, .22), (-.16, s * .15, .31), (.16, s * .15, .31), (.18, s * .09, .22)], .008, "brass", 5); tube(p, [(-.07, s * .15, .31), (-.05, s * .19, .36), (.05, s * .19, .36), (.07, s * .15, .31)], .008, "tar", 5)
        p.v[v:] = [M @ a for a in p.v[v:]]; [bottle(p, M @ Matrix.Translation((r.uniform(-.12, .12), r.uniform(-.04, .04), .16)), r, .8) for _ in range(3)]
    def plates(p, M, r):
        lathe(p, M, [(.05, 0), (.10, .012), (.115, .018)], "white", 12); lathe(p, M, [(0, .012), (.09, .013), (.114, .019)], "white", 12, .7)
        if r.random() < .6: lathe(p, M @ Matrix.Translation((.17, .02, 0)), [(.03, 0), (.036, .08), (.033, .08), (.028, .008), (0, .008)], r.choice(("steel", "white", "clear")), 9)
        tube(p, [M @ V((-.15, -.07, .004)), M @ V((-.15, .08, .004))], .004, "steel", 4)
    def candle(p, M, r): lathe(p, M, [(.05, 0), (.055, .012), (.018, .014), (.016, r.uniform(.04, .16)), (0, .17)][:4] + [(.002, .165)], "linen", 8)
    k.built.update(notice=paper, dye=dye, swatch=swatch, bottle=bottle, bowl=bowl, surgeon=tools, ntube=tube, nbox=box, nlathe=lathe, crutch=crutch, bag=bag); import remains_kit; remains_kit.add(k)   # what they were in the middle of

    # ---------------------------------------------------------------- the map, to feel for walls and floors in
    size = {}
    flat_ = {}
    def flattened(n):
        """A piece as plain numbers: its corners, its triangles, and what each triangle is made of (None: nothing sticks to it)."""
        if n not in flat_:
            me = k.get(n); me.calc_loop_triangles(); v, t, m = np.empty(len(me.vertices) * 3, np.float32), np.empty(len(me.loop_triangles) * 3, np.int32), np.empty(len(me.loop_triangles), np.int32)
            me.vertices.foreach_get("co", v); me.loop_triangles.foreach_get("vertices", t); me.loop_triangles.foreach_get("material_index", m); names = [q.name[2:] for q in me.materials]; no = n.startswith(MOVES)
            flat_[n] = v.reshape(-1, 3), t.reshape(-1, 3), np.array([None if no or q in BARE else q for q in names], object)[m]; size[n] = float(np.linalg.norm(flat_[n][0], axis=1).max(initial=0.))
        return flat_[n]
    def solid(layout, spots, room=14., skip=SKIP + ("Cave_",)):
        """Everything within `room` metres of some spots, and not the whole city: that takes five minutes and all the memory there is."""
        from mathutils.bvhtree import BVHTree
        lo, hi = [min(q[i] for q in spots) - room for i in range(3)], [max(q[i] for q in spots) + room for i in range(3)]; parts = {False: [], True: []}; own, mat, base = [], [], {False: 0, True: 0}
        for n, x, y, z, a, s in k.district(layout).P:
            wet = n.startswith(LK.WET)
            if n not in k.K or n.startswith(skip) and not wet and n != "Cave_Floor": continue
            if n not in size and any(not l - 130 < c < h + 130 for l, c, h in zip(lo, (x, y, z), hi)): continue
            v, t, m = flattened(n)
            if any(not l - size[n] * s < c < h + size[n] * s for l, c, h in zip(lo, (x, y, z), hi)): continue
            M = np.array(Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, "Z") @ Matrix.Scale(s, 4)); v = v @ M[:3, :3].T + M[:3, 3]; c = v[t]; near = ((c.max(1) > lo) & (c.min(1) < hi)).all(1)
            if not near.any(): continue
            used, t = np.unique(t[near], return_inverse=True); parts[wet].append((v[used], t.reshape(-1, 3) + base[wet])); base[wet] += len(used)
            if not wet: own += [n] * len(t.reshape(-1, 3)); mat += list(m[near])
        tree = lambda q: BVHTree.FromPolygons(np.concatenate([e[0] for e in q]).tolist(), np.concatenate([e[1] for e in q]).tolist(), all_triangles=True)
        return tree(parts[False]), own, mat, tree(parts[True]) if parts[True] else None
    DOWN, UP = V((0, 0, -1)), V((0, 0, 1))

    class Room:
        """Feeling about in the map, in its own coordinates."""
        def __init__(s, layout, spots): s.T, s.own, s.mat, s.wet = solid(layout, spots); s.taken = []
        def wall(s, o, d, far):
            h, n, f, l = s.T.ray_cast(o, d, far)
            if h is None or abs(n.z) > .35 or s.mat[f] is None: return None
            n = V((n.x, n.y, 0)).normalized(); n = -n if n.dot(d) > 0 else n; return h, n, f
        def flat(s, C, n, w, h, slack=.022, room=.45):
            """Is there a flat bit of wall w by h round C, with nothing in front of it? Gives back how far its proudest part stands out from C."""
            right = UP.cross(n); a, b = max(2, math.ceil(w / .22)), max(2, math.ceil(h / .22)); out = 0.
            for i in range(a + 1):
                for j in range(b + 1):
                    q = C + right * w * (i / a - .5) + UP * h * (j / b - .5); hit, m, f, l = s.T.ray_cast(q + n * room, -n, room + .1)
                    if hit is None or s.mat[f] is None or abs(l - room) > slack or abs(m.dot(n)) < .985: return None
                    out = max(out, room - l)
            return out
        def free(s, C, rad):
            if any((q - C).length < rad + e for q, e in s.taken): return False
            s.taken.append((C, rad)); return True
        def under(s, q, far=.5): h, n, f, _ = s.T.ray_cast(q + V((0, 0, .3)), DOWN, far); return (h, n if n.z > 0 else -n, f) if h else None
        def dry(s, q): return not (s.wet and s.wet.ray_cast(q + V((0, 0, .02)), UP, 4)[0])

    # ---------------------------------------------------------------- wires and pipes, which go where the wall goes
    def follow(R, C, n, way, off, far, r):
        """Feels its way along a wall from C, round corners too. Gives back the places it passes, each with the way the wall looks there."""
        out, run, step, turns = [(C, n)], 0., .45, 0; t = UP.cross(n) * way
        while run < far:
            q = C + n * off; h, m, f, l = R.T.ray_cast(q, t, step + off)
            if h is not None:  # something in the way: a corner to go round, or the end
                m = V((m.x, m.y, 0)); m = m.normalized() if m.length > .5 else None
                if m is None or R.mat[f] is None or l < off * .5 or turns > 2: break
                m = -m if m.dot(t) > 0 else m
                if m.dot(-t) < .97 or R.wall(h + m * .2 + n * .3, -m, .5) is None: break
                corner = C + t * (l - off + off); out.append((corner, (n + m), 1)); C, n, turns = V((h.x, h.y, C.z)) + n * step * .8, m, turns + 1; w = R.wall(C + m * .3, -m, .5)
                if w is None or (w[0] - C).length > .03: out.pop(); break
                t = UP.cross(m) * way; out.append((C, n)); run += step; continue
            w = R.wall(C + t * step + n * .35, -n, .5)
            if w is None or w[1].dot(n) < .985 or abs((w[0] - C - t * step).dot(n)) > .06: break
            C, n = V((w[0].x, w[0].y, C.z)), w[1]; t = UP.cross(n) * way; out.append((C, n)); run += step
        return out
    def line(path, off, dz=0., dip=0.):
        """The path, held off the wall. dip: how far it sags between one fixing and the next."""
        q = []
        for i, e in enumerate(path): c, n = e[:2]; q.append(c + n * off + V((0, 0, dz - (dip if i % 4 == 2 else dip * .7 if i % 4 else 0))))
        keep = [q[0]]
        for a, b, c in zip(q, q[1:], q[2:]):
            if (b - a).normalized().dot((c - b).normalized()) < .9998: keep.append(b)
        return keep + [q[-1]]
    def frayed(p, q, d, n, r, colour):
        """Where something tore it off the wall."""
        e = q + d * .10 + n * .05 - V((0, 0, .04)); f = e + d * .06 + n * .07 - V((0, 0, .12)); tube(p, [q, e, f], .011, colour, 5); [tube(p, [f, f + V((r.gauss(0, .03), r.gauss(0, .03), -r.uniform(.03, .08)))], .0025, "copper", 4) for _ in range(4)]
    def drop(p, R, C, n, off, r, colour, low):
        """Down the wall to a switch."""
        z = C.z - .3
        while z > low:
            w = R.wall(V((C.x, C.y, z)) + n * .3, -n, .36)
            if w is None or abs((w[0] - C).dot(n)) > .012: return False
            z -= .25
        e = V((C.x, C.y, low)); tube(p, [C + n * off, e + n * off], .009, colour, 5); a = math.degrees(math.atan2(n.y, n.x)) + 90; box(p, e + n * .035, (.13, .07, .18), "black", (0, 0, a), .008); tube(p, [e + n * .07, e + n * .115 + V((0, 0, .03))], .008, "brass", 6); lathe(p, Matrix.Translation(e + n * .115 + V((0, 0, .02))), [(0, 0), (.013, .008), (.013, .02), (0, .028)], "brass", 6); return True
    def wires(p, R, C, n, z0, r, kind):
        """A run of cable or pipe along the wall through C, z0 being the floor."""
        big = kind in ("works", "sewer", "line") and r.random() < .55 or kind in ("ward", "station") and r.random() < .35; rad = r.uniform(.035, .075) if big else .010; far = r.uniform(5, 16) if kind != "line" else r.uniform(10, 26); off = rad + .02
        path = follow(R, C, n, 1, off + .02, far, r)
        if len(path) < 6 or not all(R.free(e[0], .12) for e in path[1::2]): return False
        bad = [i for i, e in enumerate(path) if len(e) > 2]; ends = [(path[0], path[1]), (path[-1], path[-2])]
        if big:
            colour = r.choice(("lead", "paint_green", None, None)); q = line(path, off); mat = "Iron" if colour is None else None; two = r.random() < .4
            for j in range(1 + two):
                s = V((0, 0, -j * (rad * 2 + .05))); (p.tube([a + s for a in q], rad, "Iron", 10, .8) if mat else tube(p, [a + s for a in q], rad, colour, 9))
                for i, e in enumerate(path[2:-2]):
                    if i % 6 == 0 and len(e) == 2:
                        c, m = e; t = UP.cross(m); o = c + m * off + s; p.tube([o - t * .03, o + t * .03], rad * 1.38, "Iron", 10, .7); p.beam(c + s, o, .03, "Iron", .05, shade=.6)
            for (a, b), s in zip(ends, (0, 1)):  # an end goes into the wall, or down to the floor
                c, m = a[0], a[1]; o = c + m * off; down = R.under(V((o.x, o.y, z0)))
                if down and r.random() < .5 and R.T.ray_cast(o + (o - b[0]).normalized() * .001, DOWN, c.z - z0 - .1)[0] is None: tube(p, [o, V((o.x, o.y, down[0].z))], rad, colour, 9) if colour else p.tube([o, V((o.x, o.y, down[0].z))], rad, "Iron", 10, .8)
                else: p.tube([o, c - m * .02], rad, "Iron", 10, .7); p.tube([c + m * .015, c - m * .01], rad * 1.7, "Iron", 10, .7)
            i = r.randrange(2, len(path) - 2)
            if len(path[i]) == 2 and r.random() < .5:  # a wheel to shut it off with
                c, m = path[i]; o = c + m * (off + rad); t = UP.cross(m); p.tube([o, o + m * .10], .012, "Iron", 6); was = len(p.f); p.tube([o + m * .10 + (t * cos(2 * pi * j / 12) + UP * sin(2 * pi * j / 12)) * .085 for j in range(13)], .010, "Notices", 5); dye(p, was, "red"); [p.tube([o + m * .10, o + m * .10 + (t * cos(a) + UP * sin(a)) * .085], .006, "Iron", 4) for a in (0, 2.1, 4.2)]
            return True
        n_ = r.randint(1, 4); dip = r.choice((0, 0, .02, .07)); cols = [r.choice(("wire", "cloth_wire", "lead", "copper")) for _ in range(n_)]
        for j in range(n_): tube(p, line(path, off - .006 * dip, -j * .034, dip * r.uniform(.7, 1.3)), rad * r.uniform(.8, 1.2), cols[j], 5)
        for i, e in enumerate(path):
            if i % 4 == 0 and len(e) == 2: c, m = e; a = math.degrees(math.atan2(m.y, m.x)) + 90; box(p, c + m * .016 - V((0, 0, (n_ - 1) * .017)), (.05, .032, n_ * .034 + .03), "black" if dip == 0 else "bone", (0, 0, a), .003)
        for (a, b), j in zip(ends, range(2)):
            c, m = a[0], a[1].normalized(); d = (c - b[0]).normalized(); o = c + m * off
            if r.random() < .45: frayed(p, o, d, m, r, cols[0])
            else: a = math.degrees(math.atan2(m.y, m.x)) + 90; box(p, c + m * .045 - V((0, 0, (n_ - 1) * .017)), (.20, .09, .20), "soot", (0, 0, a), .01); [box(p, c + m * .092 + UP.cross(m) * u + V((0, 0, w - (n_ - 1) * .017)), (.016, .008, .016), "brass", (0, 0, a), .002) for u in (-.08, .08) for w in (-.08, .08)]
        i = r.randrange(1, len(path) - 1)
        if len(path[i]) == 2 and kind != "line": drop(p, R, *path[i], off, r, cols[0], z0 + 1.25)
        return True
    def basin(p, R, C, n, z0, r):
        """A tap on two lead pipes, and an enamel basin."""
        t = UP.cross(n); f = lambda u, o, z: C + t * u + n * o + V((0, 0, z0 + z - C.z))
        if R.flat(f(0, 0, 1.25), n, .5, 1.7) is None or not R.free(f(0, 0, 1.), .5): return False
        for u in (-.09, .09): tube(p, [f(u, .02, 2.05), f(u, .02, 1.12), f(u, .12, 1.10), f(u, .12, 1.04)], .012, "lead", 6); lathe(p, Matrix.Translation(f(u, .10, 1.11)), [(.018, 0), (.022, .02), (0, .03)], "brass", 6)
        a = math.degrees(math.atan2(n.y, n.x)) + 90; M = Matrix.Translation(f(0, .2, .72)) @ Matrix.Rotation(math.radians(a), 4, "Z") @ Matrix.Diagonal((1.25, .95, 1, 1)); lathe(p, M, [(.08, 0), (.17, .10), (.20, .17), (.205, .18), (.19, .18), (.15, .08), (0, .05)], "white", 16); tube(p, [f(0, .16, .73), f(0, .16, .5), f(0, .08, .42), f(0, .0, .42)], .022, "lead", 7); box(p, f(0, .012, .98), (.5, .02, .3), "white", (0, 0, a)); return True

    # ---------------------------------------------------------------- at the foot of the walls
    def drain(p, R, C, n, z0, r, foul):
        """A channel along the foot of a wall, with a grating in it."""
        t = UP.cross(n) * r.choice((-1, 1)); path = []; s = 0.; z = None; far = r.uniform(3, 9)
        while s < far:
            q = C + t * s; w = R.wall(V((q.x, q.y, z0 + .5)) + n * .5, -n, .7)
            if w is None or abs((w[0] - q).dot(n)) > .03: break
            e = [R.under(V((q.x, q.y, z0)) + n * o) for o in (.06, .2, .36)]
            if any(h is None or h[1].z < .995 or R.mat[h[2]] is None or not R.dry(h[0]) for h in e) or max(h[0].z for h in e) - min(h[0].z for h in e) > .012 or z is not None and abs(e[1][0].z - z) > .02: break
            z = e[1][0].z; path.append(V((q.x, q.y, max(h[0].z for h in e)))); s += .5
        if len(path) < 5 or not all(R.free(q + n * .2, .2) for q in path[::2]): return False
        for a, b in zip(path, path[1:]):
            m = a.lerp(b, .5); d = math.degrees(math.atan2(t.y, t.x)); [p.box(m + n * o + V((0, 0, .006)), ((b - a).length * .985, .07, .05), "Stone", (0, r.uniform(-.4, .4), d + r.uniform(-.7, .7)), .012, shade=r.uniform(.45, .7)) for o in (.06, .35)]
            was = len(p.f); q = [a + n * .09, b + n * .09, b + n * .32, a + n * .32]; p.face([v + V((0, 0, .007)) for v in q], "Notices", .8, both=False, out=m - UP); dye(p, was, "wet")
        e = path[r.randrange(1, len(path) - 1)] + n * .205; [p.beam(e + t * (i * .05 - .2) - n * .13 + V((0, 0, .026)), e + t * (i * .05 - .2) + n * .13 + V((0, 0, .026)), .018, "Iron", .014, bev=.002, shade=.7) for i in range(9)]; [p.beam(e - t * .23 + n * o + V((0, 0, .026)), e + t * .23 + n * o + V((0, 0, .026)), .022, "Iron", .018, bev=.002, shade=.7) for o in (-.13, .13)]
        if foul:  # it has come up through the grating and over the stones
            was = len(p.f); m = e + n * .45; w = [r.uniform(.45, .95) for _ in range(14)]; ring = []
            for i in range(14): a = 2 * pi * i / 14; q = m + t * cos(a) * w[i] * 1.3 + n * sin(a) * w[i] * .8; h = R.under(q); ring.append(h[0] + V((0, 0, .005)) if h and abs(h[0].z - e.z) < .02 and (h[0] - e).dot(n) > -.1 else None)
            [p.face([m + V((0, 0, .005 + max(0, e.z - m.z))), a, b], "Notices", .8, both=False, out=m - UP) for a, b in zip(ring, ring[1:] + ring[:1]) if a and b]; dye(p, was, "wet")
        return True
    def huddle(p, R, at, r, kind):
        """Bottles and suchlike, stood together by somebody."""
        what = r.random(); got = 0; M0 = lambda h: Matrix.Translation(h) @ Matrix.Rotation(r.uniform(0, 2 * pi), 4, "Z")
        def spot(rad, flat=.05):
            q = at + V((r.gauss(0, rad), r.gauss(0, rad), 0)); h = [R.under(q + V((a, b, 0))) for a, b in ((0, 0), (flat, 0), (-flat, 0), (0, flat), (0, -flat))]
            if any(e is None or e[1].z < .99 or R.mat[e[2]] is None for e in h) or max(e[0].z for e in h) - min(e[0].z for e in h) > .006 or not R.dry(h[0][0]): return None
            return h[0][0] if R.free(h[0][0], flat * .8) else None
        if kind in ("ward", "house") and what < (.5 if kind == "ward" else .12):
            h = spot(.05, .24)
            if h: got += 1; [lambda: bag(p, M0(h), r), lambda: tools(p, M0(h), r, 6), lambda: bowl(p, M0(h), r, .17), lambda: lathe(p, M0(h), [(.09, 0), (.11, .12), (.07, .26), (.08, .31), (.07, .31), (.06, .25), (0, .02)], "white", 12)][r.randrange(4)]()
        for _ in range(r.randint(2, 7) if kind in ("ward", "house") else r.randint(1, 3)):
            h = spot(.16, .04)
            if h: bottle(p, M0(h), r); got += 1
        return got

    # ---------------------------------------------------------------- what stands on the furniture
    def top(p, R, n, x, y, z, a, s, r):
        kind = next((v for u, v in TABLES.items() if n.startswith(u)), None)
        if not kind: return
        me = k.get(n); q = [v.co for v in me.vertices]; lo, hi = [min(v[i] for v in q) for i in (0, 1)], [max(v[i] for v in q) for i in (0, 1)]; M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, "Z") @ Matrix.Scale(s, 4); used = []
        for _ in range({"bar": 14, "ward": 5, "desk": 5}.get(kind, 7)):
            u, v = r.uniform(lo[0] + .1, hi[0] - .1), r.uniform(lo[1] + .1, hi[1] - .1); what = r.random(); need = .14 if what < .45 else .05
            if any(math.dist((u, v), e[:2]) < need + e[2] for e in used): continue
            h = [R.T.ray_cast(M @ V((u + e, v + f, 1.75)), DOWN, 1.4) for e, f in ((0, 0), (need, 0), (-need, 0), (0, need), (0, -need))]
            if any(e[0] is None or e[1].z < .99 for e in h) or max(e[0].z for e in h) - min(e[0].z for e in h) > .004 or not .55 < h[0][0].z - z < 1.35: continue
            used.append((u, v, need)); S_ = Matrix.Translation(h[0][0]) @ Matrix.Rotation(r.uniform(0, 2 * pi), 4, "Z")
            if what < .45:
                if kind == "ward": r.choice((lambda: bowl(p, S_, r, .11), lambda: tools(p, S_ @ Matrix.Scale(.8, 4), r, 4)))()
                elif kind in ("house", "bar"): plates(p, S_, r) if r.random() < .7 else candle(p, S_, r)
                else: candle(p, S_, r) if r.random() < .5 else paper_flat(p, S_, r.choice(NA.NOTES), r)
            else: bottle(p, S_, r, 1.25 if kind == "bar" else 1.)
    def paper_flat(p, M, cell, r):
        x, y, w, h, a, b = NA.CELLS[cell]; a, b = a * .8, b * .8; p.face([M @ V((u * a, v * b, .003)) for u, v in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))], "Notices", 1., False, [((x + u * w) / NA.S, 1 - (y + v * h) / NA.S) for u, v in ((0, 1), (1, 1), (1, 0), (0, 0))], both=False, out=M @ V((0, 0, -1)))

    # ---------------------------------------------------------------- one square of the map
    def fill(name):
        layout, spots, at0, things = squares[name]
        def make(p):
            [PUT.pop(q, None) for q in ("scenes", "boards", "hung")]; R = Room(layout, spots); O = V(at0); r = random.Random(name); where = name.split("_")[1]
            for s in spots:
                s = V(s); r = random.Random("%s %.2f %.2f %.2f" % (name, *s)); h = R.under(s + V((0, 0, .2)), 1.2)
                if h is None: continue
                n = R.own[h[2]]; kind = next((v for a, v in LK.LITTER.items() if n.startswith(a)), "square" if layout == "surface" else "street")
                if kind not in RATE: continue
                paper_, wire, gully, glass = RATE[kind]; z0 = h[0].z; t0 = r.uniform(0, pi / 4); w = [R.wall(V((s.x, s.y, z0 + 1.5)), V((cos(t0 + i * pi / 4), sin(t0 + i * pi / 4), 0)), 2.4) for i in range(8)]; w = [e for e in w if e]
                if not w: continue
                C, m, f = r.choice(w); share = 1. if len(w) > 2 else .8
                k.left_(p, R, w, z0, kind, where, random.Random("%s left %.2f %.2f %.2f" % (name, *s)), PUT)  # scenes, hoardings and trade signs, before the paper takes the wall
                if r.random() < paper_ * share:
                    pool = list(PAPER[kind]); extra = HERE_.get(where); pool = pool + extra[1] * 2 if extra and extra[0] == kind else pool; big = kind in ("street", "square", "station") ; row = r.choice((1, 1, 2, 3, 3, 4)) if big else r.choice((1, 1, 2, 3)); t = UP.cross(m); u = 0.; same = r.choice(pool) if r.random() < .3 else None
                    miss = 0
                    for _ in range(row + 4):  # (a wall with something in the way: feel a little farther along it)
                        if row < 1 or miss > 4: break
                        c = same or r.choice(pool); wide, tall = NA.CELLS[c][4:]; sc = r.uniform(.9, 1.12); q = V((C.x, C.y, z0 + r.uniform(1.5, 1.72) + (.35 if c.startswith("e_") else 0))) + t * (u + wide / 2)
                        out = R.flat(q, m, wide * sc, tall * sc)
                        if out is None or not R.free(q, wide * .42):
                            miss += 1; u += .25
                            if row < 4 and miss == 3: C, m, f = r.choice(w); t = UP.cross(m); u = 0.
                            continue
                        row -= 1; PUT[where] = PUT.get(where, 0) + 1
                        paper(p, q, m, c, r, sc, off=out + .004); u += wide * sc + r.uniform(.0, .10)
                        if big and tall < .8 and r.random() < .4:  # and another under or over it
                            c2 = r.choice(NA.PRINTED); q2 = q + V((r.uniform(-.05, .05) * t.x, r.uniform(-.05, .05) * t.y, tall / 2 + NA.CELLS[c2][5] / 2 + .04)); o2 = R.flat(q2, m, NA.CELLS[c2][4], NA.CELLS[c2][5])
                            if o2 is not None and R.free(q2, .15): paper(p, q2, m, c2, r, 1., off=o2 + .004)
                if r.random() < wire:
                    C, m, f = r.choice(w); high = R.T.ray_cast(V((C.x, C.y, z0 + 1.8)) + m * .15, UP, 3.)[0]; z = min(z0 + r.uniform(2.35, 2.9), (high.z - .16) if high else 1e9)
                    if z > z0 + 2.05:
                        e = R.wall(V((C.x, C.y, z)) + m * .35, -m, .8)
                        if e: wires(p, R, V((e[0].x, e[0].y, z)), e[1], z0, r, kind)
                    if kind in ("ward", "house") and r.random() < .4: C, m, f = r.choice(w); basin(p, R, C, m, z0, r)
                if r.random() < gully * (1.8 if where == "Terraces" else 1): C, m, f = r.choice(w); drain(p, R, C, m, z0, r, r.random() < (.6 if where == "Terraces" else .15))
                if r.random() < glass and not (layout == "lantern_row" and perches.on(*s)):
                    C, m, f = r.choice(w); t = UP.cross(m); q = V((C.x, C.y, z0)) + m * .22; huddle(p, R, q, r, kind)
                    if kind == "ward" and r.random() < .3 and R.flat(V((C.x, C.y, z0 + .8)) + t * .5, m, .3, 1.) is not None and (e := R.under(q + t * .5 + m * .1)): crutch(p, e[0], V((C.x, C.y, z0 + 1.22)) + t * .5 + m * .03, t)
            for q in things: top(p, R, *q, random.Random("%s %.2f %.2f" % (q[0], q[1], q[2])))
            p.v = [v - O for v in p.v]
            if not p.v: p.face([(0, 0, -.5), (.01, 0, -.5), (0, .01, -.5)], "Notices", uv=[swatch("soot")] * 3)
        make.__doc__ = "What people left in one square of the map."
        return make
    def lay(P, layout):
        """Adds the squares to a layout, once everything else is in it."""
        for n, (l, spots, _) in LK.squares.items():
            if l != layout: continue
            q = "Trace" + n[6:]; squares[q] = (layout, spots, tuple(round(sum(c) / len(spots), 1) for c in zip(*spots)), [])
        near = {}
        for n, (l, spots, at, _) in squares.items():
            if l == layout: [near.setdefault((round(x / 2), round(y / 2), round(z / 2)), n) for x, y, z in spots]
        for q in P:
            if not q[0].startswith(tuple(TABLES)): continue
            c = [round(v / 2) for v in q[1:4]]; n = next((near[e] for a in (0, 1, -1) for b in (0, 1, -1) for d in (0, 1, -1) if (e := (c[0] + a, c[1] + b, c[2] + d)) in near), None)
            if n: squares[n][3].append(q)
        for n, (l, _, at, _) in squares.items():
            if l == layout: k.K[n] = fill(n); P.append((n, *at, 0, 1))
    k.lay_traces, k.solid_near = lay, solid
