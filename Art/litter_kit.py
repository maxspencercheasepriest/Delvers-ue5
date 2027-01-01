"""What lies about underfoot: bricks, slates, splinters, papers, tins, rags, dirt, coal, stones and bits of growth, over the whole map.
Nothing is laid by hand. Every place you can stand is known (Content/Data/underground_sound.tsv, and Art/surface_floor.tsv for the square), and
each thing is dropped from there on to the real floor and fitted to it corner by corner: thin things follow it, solid ones are bedded a
little way in. If any corner has no floor under it, it isn't put down: so nothing hangs over an edge. Art/check_litter.py looks. It can't be walked into or trip anyone. Tall things keep to the foot of a wall; the middle of a way gets only flat ones.
The floor is cut into squares, one model each, so that a new district gets its own the next time kit.py exports: nothing to add there.
  kit.LITTER maps the start of a floor piece's name to what lies on it: a district adds its own with kit.LITTER["Ab_Floor"] = "house"."""
import math, os, random, sys
from mathutils import Matrix, Vector as V
from mathutils.noise import noise as N
import remains_kit
pi, sin, cos = math.pi, math.sin, math.cos
HERE = os.path.dirname(os.path.abspath(__file__))
SIDE = 32.                                                                  # metres across one square
FLOORS = {"lantern_row": HERE + "/../Content/Data/underground_sound.tsv", "surface": HERE + "/surface_floor.tsv"}
WET = ("Water", "Canal_Ichor", "Sewer_Water", "Sewer_Pool", "Works_Water", "Do_Water", "Wy_Water", *(f"Bl_Blood_{i}" for i in range(1, 15)))
AIR = ("Fit_", "Bl_Scum", "Bl_Veins", "Te_Washing", "In_Litter", "In_Growth", "In_Sacs", "Ga_Litter", "Do_Litter", "Do_Growth", "Go_Litter", "Go_Growth", "Th_Litter", "Th_Growth", "Ga_Sacs", "Ga_Pond", "Ga_Lily", "Ga_Growth", "St_Litter", "Ex_Litter", "St_Coal", "St_Ballast", "Fx_", "Ooze_", "Litter_", "Trace_", "Blight_", "Papers", "Cobble_Back", "Sky_Dome", "Cave_Veins", "Cave_Sacs", "Cave_Webs", "Cave_Ribs", "Blackout", "Or_", "Cornice_", "Roof_Parapet", "Roof_Gable", "Roof_Crest", "Roof_Finial", "Chimney_")  # (the last few are ornament_kit.py's: high up, or too shallow for anything to lie on)
#        what the floor is made of says where you are; the first that fits
LITTER = {"Int_": "house", "Minster_": "church", "Works_": "works", "Hall_": "house", "Depot": "works", "Bridge": "bare", "Gantry": "bare", "Stair": "bare", "Lift": "bare", "Railing": "bare", "Catwalk": "bare",
          "Mine_": "mine", "Heart": "mine", "Sewer_": "sewer", "Wy_Road": "sewer", "Wy_Gullet": "cave", "Wy_Mourners": "station", "Wy_Cut": "mine", "Wy_Cleft": "cave", "Wy_Canal": "sewer", "Wy_Smoke": "works", "Wy_Navvy": "mine", "Wy_Convict": "sewer", "Wy_PostDoor": "bare", "Wy_PostCar": "bare", "Out_": "bare", "Wy_Post": "station", "Wy_Dead": "mine", "Wy_MainWall": "bare", "Wy_Main": "works", "Wy_": "bare", "Bl_Bed": "cave", "Bl_": "bare", "Cave_": "cave", "Ex_Cave": "cave", "St_Cave": "cave", "St_Tunnel": "line", "St_": "station", "Ex_": "street",
          "Te_House": "house", "Te_Shack": "house", "Te_Doss": "house", "Te_Bridge": "bare", "Te_Steps": "bare", "Te_Shaft": "bare", "Te_Cave": "cave", "Te_": "street", "In_Cave": "cave", "In_Ground": "street", "In_Way": "station", "In_": "ward", "Ga_Cave": "cave", "Ga_House": "glass", "Ga_Boilers": "works", "Ga_": "park", "Do_Cave": "cave", "Do_Customs": "house", "Do_Shed": "works", "Do_Light": "bare", "Do_Ship": "bare", "Do_House": "house", "Do_Lighter": "bare", "Do_Gangway": "bare", "Do_Ladder": "bare", "Do_Smack": "bare", "Do_Ribs": "bare", "Do_Way": "station", "Do_": "works", "Th_Cave": "cave", "Th_Ground": "street", "Th_Way": "station", "Th_": "house", "Go_Cave": "cave", "Go_Gate": "bare", "Go_Diggings": "mine", "Go_Way": "station", "Go_Block": "house", "Go_Governor": "house", "Go_": "street"}
#        how much, and of what: (thing, how often)
MIX = {"street": (2.3, dict(brick=8, slate=6, stone=5, splinter=5, paper=11, tin=2, bottle=3, rag=2, dirt=9, straw=5, growth=2, coal=3)),
       "square": (.8, dict(paper=9, straw=9, dirt=8, stone=5, splinter=3, tin=2, bottle=3, rag=1, coal=2, brick=1)),
       "house": (.9, dict(paper=9, plaster=9, splinter=6, bottle=3, tin=2, rag=3, dirt=6, brick=1, growth=1)),
       "ward": (.6, dict(paper=10, plaster=9, bottle=5, rag=5, dirt=7, tin=1, growth=2, splinter=2)),
       "park": (.8, dict(dirt=9, straw=8, paper=6, splinter=5, growth=5, stone=3, bottle=2, rag=1)),
       "glass": (.7, dict(dirt=9, growth=8, straw=5, bottle=3, brick=2, paper=2)),
       "church": (1.1, dict(plaster=9, stone=8, slate=4, paper=5, splinter=6, dirt=7, rag=2, growth=3)),
       "works": (1.2, dict(coal=9, scrap=8, dirt=8, splinter=4, rag=3, tin=3, paper=3, brick=4, bottle=1)),
       "mine": (1.3, dict(rock=14, dirt=8, splinter=5, coal=5, tin=2, rag=1, growth=4, bottle=1)),
       "sewer": (1.2, dict(brick=7, dirt=10, rag=5, bottle=4, tin=3, splinter=4, growth=5, paper=2, stone=4)),
       "cave": (1.0, dict(rock=10, dirt=8, bone=5, growth=9, stone=4)),
       "line": (.8, dict(stone=8, coal=7, dirt=6, scrap=4, brick=3, paper=2, rag=1, tin=1)),
       "station": (.7, dict(paper=11, plaster=4, coal=5, splinter=4, dirt=7, slate=3, straw=3, tin=2, bottle=3, rag=2, stone=3))}
#        thing: how far from its middle the floor must be flat, how tall it stands, how many lie together
SIZE = {"brick": (.13, .074, 5), "slate": (.16, .04, 4), "stone": (.07, .074, 7), "splinter": (.36, .05, 3), "paper": (.15, .02, 4), "tin": (.06, .09, 1), "bottle": (.12, .08, 2), "rag": (.26, .08, 1), "dirt": (.42, .06, 1), "straw": (.17, .02, 9),
        "growth": (.5, .10, 1), "coal": (.06, .07, 8), "plaster": (.12, .04, 7), "scrap": (.16, .05, 4), "rock": (.12, .16, 6), "bone": (.28, .07, 2),
        "cap": (.13, .05, 1), "shoe": (.12, .12, 2), "crock": (.10, .05, 1), "toy": (.10, .06, 1), "stub": (.03, .05, 2), "spoon": (.08, .01, 2), "pipe": (.08, .03, 1), "beads": (.06, .01, 1)}   # these are made in remains_kit.py
DROPPED = {"street": dict(cap=1.2, shoe=1.2, crock=1, pipe=1, toy=.4, beads=.3), "square": dict(cap=.8, pipe=.8, shoe=.4), "house": dict(crock=3, spoon=2, toy=1.4, shoe=1.4, stub=1.5, beads=.5), "ward": dict(spoon=1.4, stub=1, shoe=1, crock=1.2, beads=.4), "park": dict(toy=.8, cap=.8, pipe=.5), "church": dict(stub=4, beads=1.2, shoe=.4), "works": dict(cap=1.6, pipe=1.4, spoon=.6), "mine": dict(stub=2, pipe=1, cap=.7), "sewer": dict(crock=1.5, shoe=1, spoon=1), "station": dict(cap=1.2, shoe=.7, pipe=1, toy=.6, stub=.5), "glass": dict(crock=1.5, pipe=.5)}   # what people let fall in each kind of place

OWN = {"Theatre": "theatre", "Exchange": "exchange", "Gaol": "gaol", "Docks": "docks"}   # districts with paper of their own (scraps_kit.LEFT)
squares = {}                                                                # name: (layout, places to stand)


def add(k):
    """k: the kit module."""
    sys.path.insert(0, HERE + "/../Content/Python"); import districts, perches
    k.LITTER = LITTER

    def lump(p, M, a, b, c, mat, r, shade, cut=.25):
        """A six-sided chunk with its corners knocked about. No underside: you never see it."""
        q = [M @ V((x * a / 2 * (1 - r.uniform(0, cut)), y * b / 2 * (1 - r.uniform(0, cut)), c * (0 if not z else 1 - r.uniform(0, cut)) - .006)) for z in (0, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for f in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): p.face([q[i] for i in f], mat, shade * r.uniform(.85, 1.1), both=False)

    def rod(p, M, L, w, mat, shade, sides=6, lie=0.):
        """Something round lying on its side: tins, bottles, bones. w: half widths along it."""
        m = len(w) - 1; top = max(w); g = [[M @ V((-L / 2 + L * i / m, cos(2 * pi * j / sides + .3) * h, top + sin(2 * pi * j / sides + .3) * h - .006 + lie * i / m)) for j in range(sides)] for i, h in enumerate(w)]
        for a, b in zip(g, g[1:]):
            for j in range(sides): e = (j + 1) % sides; p.face([a[j], b[j], b[e], a[e]], mat, shade, True, out=sum(a + b, V()) / (2 * sides))
        for a, o in ((g[0], g[1]), (g[-1], g[-2])): p.face(a, mat, shade * .7, out=sum(o, V()) / sides)

    def heap(p, M, R, h, mat, r, shade, n=9):
        """A low drift that runs out to nothing at its edge."""
        ph = r.uniform(0, 99); w = [R * (.7 + .5 * N(V((cos(i * 2 * pi / n), sin(i * 2 * pi / n), ph)))) for i in range(n)]; ring = lambda f, z: [M @ V((cos(i * 2 * pi / n) * w[i] * f, sin(i * 2 * pi / n) * w[i] * f, z * (1 if f > .9 else r.uniform(.6, 1.2)))) for i in range(n)]
        a, b, top = ring(1, -.008), ring(.55, h * .7), M @ V((0, 0, h))
        for i in range(n): j = (i + 1) % n; p.face([a[i], a[j], b[j], b[i]], mat, shade, True, both=False); p.face([b[i], b[j], top], mat, shade, True)

    def sheet(p, M, a, b, mat, r, shade, curl, n=2, uv=None):
        """Something thin that has lifted at the corners."""
        z = [[max(.002, curl * r.uniform(-1.2, 1)) if (i in (0, n) or j in (0, n)) else .002 + curl * .2 * r.random() for i in range(n + 1)] for j in range(n + 1)]; q = lambda i, j: M @ V((a * (i / n - .5), b * (j / n - .5), z[j][i])); t = lambda i, j: (i / n * (uv or (1, 1))[0], j / n * (uv or (1, 1))[1])
        for i in range(n):
            for j in range(n): c = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)); [p.face([q(*c[e]) for e in f], mat, shade, True, [t(*c[e]) for e in f]) for f in ((0, 1, 2), (0, 2, 3))]

    def thing(p, n, M, r, place="street"):
        s = r.uniform(.55, .95)
        if n == "brick": h = r.choice((1, 1, .55, .4)); lump(p, M, .22 * h, .105, .07, "Brick", r, s, .12)
        elif n == "slate": lump(p, M @ Matrix.Rotation(r.uniform(-.06, .06), 4, "X"), r.uniform(.12, .3), r.uniform(.1, .2), .014, "Slate", r, s + .2, .4)
        elif n in ("stone", "rock"): a = r.uniform(.035, .11) if n == "stone" else .06 * math.exp(abs(r.gauss(0, .7))); a = min(a, .24); lump(p, M, a, a * r.uniform(.6, 1), a * r.uniform(.45, .75), "Stone" if n == "stone" else "CaveRock", r, s, .45)
        elif n == "coal": a = r.uniform(.025, .085); lump(p, M, a, a * .8, a * .7, "IchorRock", r, .4, .4)
        elif n == "plaster": a = r.uniform(.04, .2); lump(p, M, a, a * r.uniform(.5, .9), .018, "Stone", r, 1.25, .5)
        elif n == "splinter": lump(p, M, r.uniform(.2, .7), r.uniform(.02, .11), r.uniform(.012, .03), "Planks", r, s, .3)
        elif n == "paper": k.scraps(p, M, r, place, 1)
        elif n in remains_kit.SMALL: k.small(p, n, M, r)
        elif n == "tin": h = r.uniform(.028, .042); rod(p, M, h * r.uniform(1.6, 2.8), [h, h * r.uniform(.75, 1), h], "Plate", s, 7)
        elif n == "bottle": rod(p, M, .23, [.030, .036, .036, .036, .030, .014, .012, .016], "Stone", r.uniform(1.0, 1.5), 7)
        elif n == "rag": sheet(p, M, r.uniform(.25, .5), r.uniform(.2, .38), r.choice(("Cloth", "Canvas")), r, s * .8, .035, 3, (.25, .2))
        elif n == "dirt": heap(p, M, r.uniform(.22, .5), r.uniform(.015, .05), "Earth", r, r.uniform(.45, .8))
        elif n == "straw": lump(p, M, r.uniform(.14, .32), .007, .006, "Canvas", r, 1.1, 0)
        elif n == "scrap": (lump(p, M, r.uniform(.08, .3), r.uniform(.02, .12), r.uniform(.006, .03), r.choice(("Iron", "Plate")), r, s, .2) if r.random() < .75 else rod(p, M, r.uniform(.1, .3), [.012, .012], "Iron", s, 5))
        elif n == "bone": L = r.uniform(.14, .5); w = L * .06; rod(p, M, L, [w * 1.5, w * 1.7, w * .9, w * .75, w * .85, w * 1.6, w * 1.3], "CaveBone", .9, 6)
        elif n == "growth":
            for _ in range(r.randint(2, 5)):  # wires of it feeling their way over the ground
                a, q, w, L = r.uniform(0, 2 * pi), V((r.uniform(-.1, .1), r.uniform(-.1, .1), 0)), r.uniform(.008, .034), r.uniform(.15, .45); pts, rad = [], []
                for i in range(7): pts.append(M @ (q + V((0, 0, w * .3)))); rad.append(max(.003, w * (1 - i / 7) * r.uniform(.7, 1.5))); a += r.uniform(-.55, .55); q = q + V((cos(a), sin(a), 0)) * L / 6
                [p.face(f, "Growth", .8, True, out=o) for f, o in ridge(pts, rad)]

    def ridge(pts, rad, n=5):
        g = []
        for i, (q, w) in enumerate(zip(pts, rad)):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(0, i - 1)]).normalized(); u = t.cross(V((0, 0, 1))).normalized(); g.append([q + u * cos(pi * j / n) * w * 1.3 + V((0, 0, sin(pi * j / n) * w * 1.1 - .006)) for j in range(n + 1)])
        return [([a[j], b[j], b[j + 1], a[j + 1]], (x + y) / 2 - V((0, 0, .02))) for (a, b), (x, y) in zip(zip(g, g[1:]), zip(pts, pts[1:])) for j in range(n)]

    SOFT = ("paper", "rag", "dirt", "growth", "straw")
    def bed(p, was, T, at0, foot, up, t, r):
        """Fits a thing to the floor under every one of its corners. False if it can't lie there."""
        w = [v + at0 for v in p.v[was[0]:]]; high = [(v - foot).dot(up) for v in w]; gap = []
        for v in w:
            h = T.ray_cast(v + V((0, 0, .25)), V((0, 0, -1)), 1.)[0]
            if h is None or abs(foot.z + (v - foot).z - h.z) > (.10 if t in SOFT else .07) + max(0, (v - foot).dot(up)): return False
            gap.append(v.z - h.z)
        if t in SOFT:
            for i, (h, g) in enumerate(zip(high, gap)): p.v[was[0] + i].z += h - g
            return True
        under = [g for h, g in zip(high, gap) if h < .013] or gap
        if max(under) - min(under) > .035: return False
        down = max(under) + (.002 if t in remains_kit.SMALL else max(high) * r.uniform(.12, .45))  # none of its underside is in the air, and it is trodden in a little
        for i in range(was[0], len(p.v)): p.v[i].z -= down
        return True

    def fill(name):
        layout, spots, (cx, cy, cz) = squares[name]; DOWN, UP = V((0, 0, -1)), V((0, 0, 1))
        def make(p):
            T, own, _, wet = k.solid_near(layout, spots, 5., AIR); r = random.Random(name); at0 = V((cx, cy, cz))
            for s in spots:
                s = V(s); r = random.Random("%s %.2f %.2f %.2f" % (name, *s)); hit, nm, f, _ = T.ray_cast(s + V((0, 0, .5)), DOWN, 1.2)
                if hit is None: continue
                n = own[f]; kind = next((v for a, v in LITTER.items() if n.startswith(a)), "square" if layout == "surface" else "street")
                if kind == "bare": continue
                much, mix = MIX[kind]; drift = max(.12, .8 + 1.7 * N(V((s.x / 5.5, s.y / 5.5, s.z / 3 + 7))))  # it gathers in some places and leaves others clean
                blown = N(V((s.x / 8.5 + 31, s.y / 8.5, s.z / 3))); mix = dict(mix, **DROPPED.get(kind, {}), paper=mix.get("paper", 0) * (0 if blown < .02 else min(2.4, blown * 6)))  # paper blows into drifts, with clean floor between them
                walls = [(h[0], h[1]) for h in (T.ray_cast(s + V((0, 0, .35)), V((cos(a), sin(a), 0)), 1.9) for a in (i * pi / 4 for i in range(8))) if h[0]]
                want = much * drift * (2.1 if walls else 1.1); want = int(want) + (r.random() < want % 1)
                for _ in range(want):
                    t = r.choices(list(mix), list(mix.values()))[0]; flat, tall, many = SIZE[t]
                    if walls and r.random() < .8: h, hn = r.choice(walls); c = h + (s - h) * min(.7, abs(r.gauss(.12, .2)) + .06); c = V((c.x + r.uniform(-.3, .3), c.y + r.uniform(-.3, .3), s.z))
                    elif tall > .075 or t == "paper" and r.random() < .55: continue
                    else: c = s + V((r.uniform(-.6, .6), r.uniform(-.6, .6), 0))
                    for _ in range(r.randint(1, many) if t != "paper" else r.choice((1, 1, 2, 2, 3, 6)) if walls else 1):
                        a = r.uniform(0, 2 * pi); d = abs(r.gauss(0, .28)) if many > 1 else 0; q = c + V((cos(a) * d, sin(a) * d, .45)); hits = [T.ray_cast(q + V((x * flat, y * flat, 0)), DOWN, .9) for x, y in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]
                        if any(h[0] is None for h in hits): continue
                        z = [h[0].z for h in hits]; up = hits[0][1] if hits[0][1].z > 0 else -hits[0][1]
                        if up.z < .9: continue
                        tilt = up.to_track_quat("Z", "Y").to_matrix(); off = max(abs((h[0] - hits[0][0]).dot(up)) for h in hits)
                        if off > (.03 if t in ("dirt", "growth", "rag") else .018): continue  # a step, an edge or a kerb
                        if wet and wet.ray_cast(hits[0][0] + V((0, 0, .02)), UP, 4)[0]: continue  # under water
                        if own[hits[0][2]].startswith(("Growth", "Rubble", "Crate", "Barrel", "Table", "Counter", "Bed", "Bench", "Pew", "Chair", "Tomb", "Shelf", "Altar")): continue
                        was = len(p.v), len(p.f); thing(p, t, Matrix.Translation(hits[0][0] - at0) @ tilt.to_4x4() @ Matrix.Rotation(r.uniform(0, 2 * pi), 4, "Z"), r, OWN.get(name.split("_")[1], kind) if kind in ("street", "house", "station") else kind)
                        if not bed(p, was, T, at0, hits[0][0], up, t, r):
                            for q_, k_ in ((p.v, 0), (p.f, 1), (p.m, 1), (p.c, 1), (p.sm, 1), (p.uv, 1)): del q_[was[k_]:]
                            for q_ in (p.held, p.lean): [q_.pop(i) for i in [i for i in q_ if i >= was[1]]]
            if not p.v: p.face([(0, 0, -.5), (.01, 0, -.5), (0, .01, -.5)], "Earth")
        make.__doc__ = "What lies about in one square of the map."
        return make

    for layout, path in FLOORS.items():
        if not os.path.exists(path): continue
        for l in open(path):
            q = l.split("\t")
            if q[0] != "n": continue
            x, y, z = (float(c) for c in q[1:4])
            if layout == "lantern_row" and perches.on(x, y, z): continue  # nothing lies about on the iron stairs and lookouts
            d = districts.of(x, -y, z) if layout == "lantern_row" else "Square"; key = (d, math.floor(x / SIDE), math.floor(y / SIDE), round(z / 6))
            squares.setdefault("Litter_%s_%d_%d_%d" % (d, key[1], key[2], key[3]), (layout, [], None))[1].append((x, y, z))
    for n, (layout, spots, _) in list(squares.items()):
        n2 = n.replace("-", "m").replace(" ", ""); del squares[n]; squares[n2] = (layout, spots, tuple(round(sum(c) / len(spots), 1) for c in zip(*spots))); k.K[n2] = fill(n2)


def lay(P, layout):
    """Adds the squares to a layout."""
    P += [(n, *at, 0, 1) for n, (l, _, at) in squares.items() if l == layout]
