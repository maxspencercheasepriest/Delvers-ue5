"""What each district has of its own that says who lived there: ropes at the Docks, cards on the cell doors, curtains round the beds, name plates in the Gardens, signal gear on the line.
Pieces named Trace_ can be walked through. Pieces named Set_ are solid: they stand in the open floors, to walk round, look past and hide behind. places.py puts all of them down.
Trace_Chain_, Trace_Cable_ and Trace_Curtain_ hang from their origin and sway in the game, so they have a row of corners every 20 cm or less."""
import math, random
from mathutils import Matrix, Vector as V
from math import sin, cos, pi
import notices_art as NA


def add(k):
    """k: the kit module, after traces_kit has been added to it."""
    piece = k.piece; paper, tube, box, lathe, bottle, bowl, tools, dye, crutch, bag = (k.built[n] for n in ("notice", "ntube", "nbox", "nlathe", "bottle", "bowl", "surgeon", "dye", "crutch", "bag"))
    at = lambda x, y, z, a=0.: Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, "Z")
    def moved(p, M, fn):
        """Whatever fn adds, moved by M."""
        n, f = len(p.v), len(p.f); fn(); p.v[n:] = [M @ v for v in p.v[n:]]; R = M.to_3x3().normalized()
        for i in range(f, len(p.f)):
            if i in p.lean: p.lean[i] = [R @ q if q else q for q in p.lean[i]]
    def sag(a, b, drop, n=10): a, b = V(a), V(b); return [a.lerp(b, i / n) - V((0, 0, drop * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
    def chain(p, pts, w=.045, mat="Iron", every=None):
        """Links along a line, each a quarter turn round from the last."""
        pts = [V(q) for q in pts]; L = [0.]
        for a, b in zip(pts, pts[1:]): L.append(L[-1] + (b - a).length)
        s = every or w * 2.3; n = max(1, int(L[-1] / s)); j = 0
        for i in range(n):
            d = (i + .5) * s
            while j < len(pts) - 2 and L[j + 1] < d: j += 1
            t = (pts[j + 1] - pts[j]).normalized(); c = pts[j] + t * (d - L[j]); u = t.cross(V((0, 0, 1)) if abs(t.z) < .9 else V((1, 0, 0))).normalized(); u = u if i % 2 else t.cross(u)
            p.tube([c + t * cos(q) * w * 1.45 + u * sin(q) * w * .62 for q in (a_ * pi / 3 for a_ in range(7))], w * .2, mat, 4, .8, cap=False)
    def wheel(p, x, y, r, n=10):
        """A cart wheel, its axle along Y: an iron tyre on a wooden rim, and spokes."""
        ring = lambda q, w, m, l: p.tube([(x + cos(i * pi / 10) * q, y, r + sin(i * pi / 10) * q) for i in range(21)], w, m, 6, l, cap=False)
        ring(r - .015, .02, "Iron", .7); ring(r - .05, .032, "Planks", .7); p.tube([(x, y - .07, r), (x, y + .07, r)], .055, "Planks", 9, .6); [p.beam((x, y, r), (x + cos(i * 2 * pi / n) * (r - .05), y, r + sin(i * 2 * pi / n) * (r - .05)), .032, "Planks", shade=.7) for i in range(n)]
    # ---------------------------------------------------------------- what hangs and sways
    def hanging(n, L, w, hook, seed):
        def one(p):
            r = random.Random(seed); chain(p, [(0, 0, 0), (0, 0, -L)], w)
            if hook: p.tube([(0, 0, -L), (0, 0, -L - .12), (.07, 0, -L - .2), (.08, 0, -L - .3), (0, 0, -L - .37), (-.08, 0, -L - .3), (-.07, 0, -L - .24)], [.02, .022, .024, .024, .022, .016, .006], "Iron", 7)
        one.__name__ = "Trace_Chain_" + n; one.__doc__ = f"{L} m of chain, hanging from its origin."; piece(one)
    hanging("A", 1.5, .05, False, 1); hanging("B", 2.4, .04, True, 2); hanging("C", 3.4, .055, False, 3)
    def cable(n, seed, lens):
        def one(p):
            r = random.Random(seed)
            for L in lens:
                a = r.uniform(0, 6.3); m = max(4, round(L / .18)); tube(p, [(cos(a) * (.04 + .16 * (i / m) ** 2), sin(a) * (.04 + .16 * (i / m) ** 2), -L * i / m) for i in range(m + 1)], r.uniform(.008, .014), r.choice(("wire", "cloth_wire", "rubber")), 5)
                e = V((cos(a) * .2, sin(a) * .2, -L)); [tube(p, [e, e + V((r.gauss(0, .025), r.gauss(0, .025), -r.uniform(.03, .08)))], .002, "copper", 4) for _ in range(4)]
        one.__name__ = "Trace_Cable_" + n; one.__doc__ = "Cut cables hanging from their origin."; piece(one)
    cable("A", 4, (1.1, .7, 1.5)); cable("B", 5, (2.1, 1.3, .8, 1.7))
    def curtain(n, seed, runs):
        """A rail round a bed, 2.2 m along Y and 1.5 across, on rods from the ceiling 2.4 m up; and what is left of its curtains. Origin on the rail, over the middle of the bed."""
        def one(p):
            r = random.Random(seed); rail = [(-.75, 1.1, 0), (-.75, -.95, 0), (-.6, -1.1, 0), (.6, -1.1, 0), (.75, -.95, 0), (.75, 1.1, 0)]; p.tube(rail, .014, "Iron", 7); [p.tube([(x, y, 0), (x, y, 2.4)], .009, "Iron", 5) for x in (-.75, .75) for y in (-.95, 1.05)]
            for a, b, z in runs:
                a, b = V(a), V(b); L = (b - a).length; m = max(4, round(L * 16)); t = (b - a).normalized(); o = V((-t.y, t.x, 0)); g = []; ph = r.uniform(0, 6)
                for i in range(m + 1):
                    s = i / m; e = .035 * sin(i * 1.75 + ph) + .015 * sin(i * .7); low = z + (.10 * sin(s * 5 + ph)); g.append([a + t * L * s + o * e * (.55 + .6 * j / 10) + V((0, 0, -.03 - (low - .03) * j / 10)) for j in range(11)])
                    if i % 2 == 0: p.tube([a + t * L * s + V((0, 0, .012)), a + t * L * s - V((0, 0, .035))], .006, "Iron", 4)
                for c, d in zip(g, g[1:]):
                    for j in range(10): p.face([c[j + 1], d[j + 1], d[j], c[j]], "Canvas", r.uniform(1.0, 1.25) * (1 if j < 8 else .75), True, both=True)
        one.__name__ = "Trace_Curtain_" + n; one.__doc__ = curtain.__doc__; piece(one)
    curtain("A", 6, (((-.75, 1.05, 0), (-.75, -.3, 0), 1.7), ((.35, -1.1, 0), (.62, -1.1, 0), 1.72))); curtain("B", 7, (((.75, 1.05, 0), (.75, .55, 0), 1.7), ((-.6, -1.1, 0), (.3, -1.1, 0), 1.35), ((-.75, -.2, 0), (-.75, -.9, 0), 1.68)))

    # ---------------------------------------------------------------- the railway
    @piece
    def Trace_Points(p):
        """8 m of what works the signals, beside the track: wires on their little posts and a rod on rollers. Runs along X, on the ballast."""
        for x in range(-4, 4, 2): p.box((x + .5, 0, .16), (.05, .05, .4), "Iron", bev=.004); p.box((x + .5, 0, .36), (.04, .22, .06), "Iron", bev=.004); [lathe(p, Matrix.Translation((x + .5, y, .39)) @ Matrix.Rotation(pi / 2, 4, "Y"), [(.028, -.012), (.02, 0), (.028, .012)], "steel", 8) for y in (-.08, .08)]; p.box((x + 1.5, .3, .05), (.18, .2, .1), "Iron", bev=.01)
        for y in (-.08, .08): tube(p, [q for x in range(-4, 4, 2) for q in sag((max(-4, x - 1.5), y, .42), (x + .5, y, .42), .025, 3)[(x > -4):]] + [(4, y, .41)], .005, "steel", 4)
        p.box((0, .3, .13), (8, .035, .035), "Iron", bev=.004); [p.box((x, .3, .13), (.14, .06, .06), "Iron", bev=.006) for x in (-2.6, 2.4)]
    @piece
    def Trace_Dummy(p):
        """A shunting signal: a disc on a short post, its lamp out."""
        p.tube([(0, 0, 0), (0, 0, .62)], .04, "Iron", 8); p.box((0, .02, .74), (.2, .2, .26), "Iron", bev=.02); lathe(p, Matrix.Translation((0, -.1, .78)) @ Matrix.Rotation(pi / 2, 4, "X"), [(.2, 0), (.2, .012), (0, .013)], "white", 18); box(p, (0, -.118, .78), (.38, .006, .07), "red", (0, 20, 0), .001); lathe(p, Matrix.Translation((0, -.06, .9)), [(.05, 0), (.05, .08), (.02, .12)], "black", 8)
    @piece
    def Trace_LineHut(p):
        """What platelayers leave by a track: two shovels, a long-handled hammer, a lamp and a tea can."""
        r = p.rnd
        for x, a in ((-.3, 14), (0, -8)): e = V((x + sin(math.radians(a)) * 1.2, .34, .05)); tube(p, [(x, 0, .03), (x + .2 * sin(math.radians(a)), .06, .2), e + V((0, 0, .02))], .016, "cork", 6); p.box((x, -.14, .02), (.24, .32, .012), "Iron", (3, 0, 0), .003)
        tube(p, [(.5, -.4, .03), (.62, .6, .03)], .017, "cork", 6); p.box((.5, -.42, .05), (.26, .08, .08), "Iron", (0, 0, -7), .01); p.box((-.75, .05, .13), (.15, .15, .2), "Iron", bev=.02); lathe(p, Matrix.Translation((-.75, .05, .23)), [(.07, 0), (.04, .06), (.02, .08)], "black", 8); lathe(p, Matrix.Translation((-1.02, .2, 0)), [(.07, 0), (.075, .14), (.05, .16), (.05, .18)], "steel", 10)
    @piece
    def Set_Relay(p):
        """An iron cupboard full of signal relays, its door hanging open. 1.1 m wide, 1.5 high."""
        p.box((0, .04, .06), (1.2, .56, .12), "Stone", bev=.02); p.box((0, .24, .8), (1.1, .06, 1.4), "Iron", bev=.01); [p.box((x, .03, .8), (.05, .46, 1.4), "Iron", bev=.008) for x in (-.525, .525)]; p.box((0, .02, 1.53), (1.22, .6, .07), "Iron", bev=.02); p.box((-.85, -.36, .8), (.05, .56, 1.36), "Iron", (0, 0, 58), .01, shade=.8); r = p.rnd
        for z in (.35, .75, 1.15):
            p.box((0, .06, z - .1), (1.0, .34, .025), "Planks", bev=.003); [(box(p, (-.4 + i * .16, .08, z), (.11, .16, .16), r.choice(("black", "soot", "brass")), bev=.01), lathe(p, Matrix.Translation((-.4 + i * .16, .02, z + .08)), [(.022, 0), (.022, .03), (0, .035)], "copper", 6)) for i in range(6) if r.random() < .85]
        for i in range(9): x = r.uniform(-.45, .45); tube(p, [(x, .0, r.choice((.45, .85, 1.25))), (x + r.uniform(-.1, .1), -.12, .5), (x + r.uniform(-.3, .3), -.34, .16 if i % 3 else .02)], .006, r.choice(("cloth_wire", "red", "wire")), 4)
    @piece
    def Set_Sleepers(p):
        """A stack of new sleepers and four spare rails that were never laid. 2.6 m by 1.5, .95 high."""
        r = p.rnd
        for j in range(5):
            for i in range(4 - j // 2): (p.box((r.uniform(-.04, .04), (i - 1.5 + j // 2 * .5) * .34, .09 + j * .17), (2.6, .26, .16), "Planks", (0, 0, r.uniform(-1.5, 1.5)), .015, shade=r.uniform(.4, .6)))
        for i in range(3): y = .98 + i * .16; p.box((.2, y, .06), (3.4, .13, .02), "Iron", (0, 0, i * .8), .003); p.box((.2, y, .11), (3.4, .03, .1), "Iron", (0, 0, i * .8), .003); p.box((.2, y, .17), (3.4, .07, .04), "Iron", (0, 0, i * .8), .008, shade=1.1)

    # ---------------------------------------------------------------- the Theatre
    @piece
    def Set_PayBox(p):
        """A ticket booth, 1.7 m square and 2.7 high, with a little lead roof. Its glass is broken and the float is all over the shelf."""
        r = p.rnd; W = .82
        for x in (-W, W):
            for y in (-W, W): p.box((x, y, 1.25), (.12, .12, 2.5), "CarriageWood", bev=.015)
        for a in range(4):
            def side(a=a):
                if a == 2: p.box((0, -W, 1.0), (1.54, .05, 2.0), "CarriageWood", bev=.012, shade=.8); p.tube([(.6, -W - .03, 1.0), (.6, -W - .07, 1.0)], .03, "OldBrass", 8); return
                p.box((0, -W, .5), (1.54, .06, 1.0), "CarriageWood", bev=.012); [p.box((x, -W - .035, .5), (.6, .02, .7), "Panel", bev=.012) for x in (-.38, .38)]; p.box((0, -W, 2.24), (1.54, .08, .5), "CarriageWood", bev=.012); p.box((0, -W - .02, 1.02), (1.7, .22, .05), "Walnut", bev=.012)
                [p.tube([(-.7 + i * .2, -W, 1.05), (-.7 + i * .2, -W, 2.0)], .010, "OldBrass", 6) for i in range(8) if a or i not in (3, 4)]
                paper(p, V((0, -W - .045, 2.24)), V((0, -1, 0)), "seats" if a == 0 else "ticket_board", r, .92 if a else .9, 0, 0)
            moved(p, at(0, 0, 0, a * 90), side)
        p.box((0, 0, 2.53), (2.0, 2.0, .08), "CarriageWood", bev=.02); q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        prof = [(.98, 2.57), (.8, 2.74), (.5, 2.92), (.2, 3.0), (.06, 3.2)]
        for (a, z), (b, w) in zip(prof, prof[1:]):
            for (x, y), (u, v) in zip(q, q[1:] + q[:1]): p.face([(x * a, y * a, z), (u * a, v * a, z), (u * b, v * b, w), (x * b, y * b, w)], "Plate", .7, out=(0, 0, 1))
        p.lathe((0, 0, 3.18), [(.03, 0), (.09, .07), (.05, .15), (.01, .24)], "OldBrass", 10); p.box((0, .1, .95), (1.4, 1.0, .05), "Planks", bev=.006, shade=.6); [lathe(p, at(r.uniform(-.5, .5), -W + r.uniform(-.06, .06), 1.045), [(.014, 0), (.014, .003), (0, .0032)], r.choice(("copper", "brass", "steel")), 7) for _ in range(16)]
    @piece
    def Trace_Letters(p):
        """What has come off the front of the Palace of Varieties: two of its letters, a metre high, and the bulbs that went round them."""
        r = p.rnd; moved(p, at(0, 0, .02, 24) @ Matrix.Rotation(-pi / 2 + .02, 4, "X"), lambda: p.text("I", (0, 0, .5), 1.5, "Paper")); moved(p, at(1.4, .3, .5, -30) @ Matrix.Rotation(-.35, 4, "X") @ Matrix.Rotation(.3, 4, "Y"), lambda: p.text("E", (0, 0, 0), 1.5, "Paper"))
        for _ in range(14): lathe(p, at(r.uniform(-1, 2.2), r.uniform(-.7, .7), .005), [(.004, 0), (.03, .015), (.035, .04), (.015, .06)], "clear", 6)
    @piece
    def Set_PropCart(p):
        """A flat cart of scenery and props that never reached the stage door: 2.6 m by 1.3, 1.6 high."""
        r = p.rnd; p.box((0, 0, .5), (2.6, 1.2, .08), "Planks", bev=.012, shade=.7); [wheel(p, x, y, .34) for x in (-.8, .8) for y in (-.66, .66)]; [p.box((x, 0, .4), (.1, 1.2, .1), "Planks", bev=.01) for x in (-.8, .8)]; p.beam((1.3, 0, .46), (2.2, .1, .06), .07, "Planks")
        p.box((-.5, .1, .82), (.9, .7, .56), "Planks", (0, 0, 8), .02, shade=.8); p.box((.5, -.1, .74), (.7, .6, .4), "CarriageWood", (0, 0, -12), .02); p.box((-.45, .1, 1.13), (.8, .5, .07), "Cloth", (3, 4, 15), .03, wob=.02)
        lathe(p, at(.55, -.1, .94), [(.10, 0), (.05, .06), (.05, .2), (.13, .3), (.17, .42), (.12, .54), (0, .58)], "bone", 14); p.box((.9, .3, .86), (.06, .8, .7), "Planks", (0, 14, 0), .01); p.tube([V((-.1, -.45, .95)) + V((cos(a * pi / 8) * .28, sin(a * pi / 8) * .05, sin(a * pi / 8) * .28)) for a in range(17)], .03, "Gilt", 6)

    # ---------------------------------------------------------------- the Gaol
    @piece
    def Trace_Cells(p):
        """On the cells of the block, all of them: who is in it and what for, its number, its bolts and padlock, a folded blanket and straw, and the pipes that kept it from freezing. Same origin as the block."""
        import gaol_kit as GK
        r = p.rnd; F = GK.FRONT - .15; Y0, Y1, T = GK.Y0, GK.Y1, GK.TIER; j = 0
        for t in range(3):
            for q in (-1, 1):
                n = V((-q, 0, 0)); z = t * T
                for i in range(GK.CELLS):
                    x, y = GK.cell(q, i); u = V((0, 0, 1)).cross(n); j += 1; C = V((q * F, y, z)); shut = (q, t, i) in GK.SHUT   # u: to the right as you face it
                    c = C + u * .78 + V((0, 0, 1.42)); box(p, c + n * .012, (.024, .20, .25), "rust", bev=.004); paper(p, c + n * .024, n, f"card_{(j * 7) % 16}", r, 1., 0, r.gauss(0, .05), .003) if r.random() < .85 else None
                    for s, ch in enumerate("BA"[q < 0] + f"{t + 1}" + f"{i + 1:02d}"): paper(p, C + u * (.62 + s * .105) + V((0, 0, 1.78)), n, ch, r, .68, 0, 0, .003)
                    d = C - u * .72
                    for h in (.55, 1.25): p.box(d + n * .02 + V((0, 0, h)), (.03, .34, .07), "Iron", bev=.005); p.tube([d + n * .05 - u * .12 + V((0, 0, h)), d + n * .05 + u * (.30 if shut else .02) + V((0, 0, h))], .016, "Iron", 7, 1.2)
                    if shut: c = d + n * .07 + u * .1 + V((0, 0, .5)); p.box(c - V((0, 0, .1)), (.035, .09, .1), "Iron", bev=.012, shade=1.2); p.tube([c + u * (cos(a * pi / 6) * .03) + V((0, 0, sin(a * pi / 6) * .045 - .05)) for a in range(7)], .008, "Iron", 5); continue
                    b = V((x + q * 1.08, y + .33, z + .02)); m = j % 3   # the bunk; its long side runs along Y
                    if m == 0:  # made up, as the rules say
                        [box(p, b + V((q * .28, -.62, .63 + h * .05)), (.40, .30, .045), ("blanket", "linen", "blanket")[h], (0, 0, r.uniform(-4, 4)), .015) for h in range(3)]; lathe(p, at(b.x + q * .3, b.y - .32, b.z + .6), [(.05, 0), (.055, .09), (.05, .09), (.04, .01)], "steel", 9)
                    elif m == 1:  # and not
                        g = [[b + V((q * (-.12 + .22 * a + .03 * sin(c * 2.1)), -.5 + .27 * c + .05 * sin(a), (.62 + .035 * sin(a * 2 + c * 1.7)) if a > 0 else .28 + .05 * sin(c * 1.4))) for c in range(6)] for a in range(4)]; w = len(p.f)
                        for a_, b_ in zip(g, g[1:]): [p.face([a_[e], a_[e + 1], b_[e + 1], b_[e]], "Notices", .9, True, both=True) for e in range(5)]
                        dye(p, w, "blanket")
                    for _ in range(9 if m else 4): s = b + V((-q * r.uniform(.2, 1.0), r.uniform(-.9, .7), .006)); a = r.uniform(0, pi); e = V((cos(a), sin(a), 0)) * r.uniform(.06, .16); tube(p, [s, s + e], .004, "straw", 3)
                for o, h in ((.10, 2.62), (.10, 2.74)):  # the heating pipes, over the doors
                    a, b = V((q * (F - o), Y0 + .7, z + h)), V((q * (F - o), Y1 - .7, z + h)); p.tube([a, b], .035, "Iron", 8, .8); [p.tube([a.lerp(b, (i + .5) / 9) - V((0, .03, 0)), a.lerp(b, (i + .5) / 9) + V((0, .03, 0))], .05, "Iron", 8, .7) for i in range(9)]
                for y in (Y0 + .72, Y1 - .72): p.tube([(q * (F - .1), y, z + .02), (q * (F - .1), y, z + T - .15)], .05, "Iron", 9, .75); p.tube([(q * (F - .1), y, z + 1.3), (q * (F - .1), y, z + 1.36)], .07, "Iron", 9, .7)
    @piece
    def Set_Stones(p):
        """What hard labour made: a heap of broken stone, a barrow tipped against it and a pair of long hammers. 2.4 m across, 1 m high."""
        r = p.rnd
        for i in range(70): a = r.uniform(0, 6.3); d = 1.15 * r.random() ** .6; s = r.uniform(.16, .36); h = max(.05, .72 * (1 - (d / 1.2) ** 1.4)); p.box((cos(a) * d, sin(a) * d, h * r.uniform(.6, 1)), (s, s * .8, s * .7), "Stone", [r.uniform(0, 90) for _ in range(3)], .02, shade=r.uniform(.45, .8))
        moved(p, at(-1.15, -.5, .5, 30) @ Matrix.Rotation(-.9, 4, "X"), lambda: k.K["Ga_Barrow"](p)); [tube(p, [(.5 + i * .3, -1.2, .06), (.3 + i * .3, -.2, .86 - i * .1)], .018, "cork", 6) for i in range(2)]; [p.box((.5 + i * .3, -1.22, .06), (.2, .09, .09), "Iron", bev=.012) for i in range(2)]
    @piece
    def Set_Bunks(p):
        """Iron bunks thrown out of the block and stacked: 2 m by 1.4, 1.5 high."""
        for i, (z, a, t) in enumerate(((0, 3, 0), (.62, -9, 3))): moved(p, at(.05 * i, 0, z, a) @ Matrix.Rotation(math.radians(t), 4, "Y"), lambda: k.K["Bed_Iron"](p))
        box(p, (.75, .1, .5), (.12, 1.7, .8), "blanket", (0, 24, 6), .05)

    # ---------------------------------------------------------------- the Docks
    @piece
    def Trace_Moorings(p):
        """What holds the steamer to a quay she was never meant to leave, and what else hangs into the basin: ropes, chains, ladders and tarred fenders. Same origin as the ground."""
        import docks_kit as DK
        r = p.rnd; x0, x1, y0, y1 = DK.BASIN; sx, sy = DK.SHIP
        def rope(a, b, drop, w=.045): p.tube(sag(a, b, drop, 14), w, "Notices", 7, .6); dye(p, len(p.f) - 14 * 7 - 2, "rope")
        for bx, dx in ((-27, -20), (-14, -17.5), (5.6, 12), (17, 14.5), (26, 21)): b = V((bx, y0 - 1.0, .62)); e = V((sx + dx, sy - DK.half(dx) * .97, DK.DECK + .25)); rope(b, e, .55); rope(b + V((.05, 0, -.06)), e + V((.4, 0, 0)), .75, .04); p.tube([b + V((cos(a) * .24, sin(a) * .24, .02 * a - .1)) for a in [i * .7 for i in range(28)]], .035, "Notices", 6, .6); dye(p, len(p.f) - 27 * 6 - 2, "rope")
        for i in range(7): x = sx - 15 + i * 5; e = V((x, sy - DK.half(x - sx) - .16, .7)); lathe(p, Matrix.Translation(e - V((0, 0, .45))), [(.05, 0), (.17, .12), (.19, .4), (.17, .7), (.05, .85)], "tar", 10); tube(p, [e + V((0, 0, .4)), e + V((0, .1, 1.5))], .018, "rope", 5)
        def ladder(x, y, n):
            n = V(n); u = V((n.y, -n.x, 0)); c = V((x, y, 0)) + n * .13; [p.box(c + u * s * .22 + V((0, 0, -1.4)), (.05, .05, 3.2), "Iron", bev=.006, shade=.7) for s in (-1, 1)]; [p.tube([c + u * .22 + V((0, 0, .05 - i * .3)), c - u * .22 + V((0, 0, .05 - i * .3))], .014, "Iron", 6) for i in range(10)]; [p.tube([c + u * s * .22 + V((0, 0, .2)), c + u * s * .22 - n * .25 + V((0, 0, .3)), c + u * s * .22 - n * .55 + V((0, 0, .16))], .018, "Iron", 6) for s in (-1, 1)]
        for x in (-22, 0, 22): ladder(x, y1, (0, -1, 0))
        for y in (30, 44): ladder(x0, y, (1, 0, 0)); ladder(x1, y, (-1, 0, 0))
        for i in range(8):  # chain slung along the far wall for a man in the water to catch hold of
            a, b = V((x0 + 1.5 + i * 7.6, y1 - .08, -.35)), V((x0 + 1.5 + (i + 1) * 7.6 - .3, y1 - .08, -.35)); chain(p, sag(a, b, .45, 12), .05, every=.16)
        for y, x, n in ((34, x0 + .08, 1), (47, x0 + .08, 1), (26, x1 - .08, -1), (40, x1 - .08, -1)): chain(p, sag((x, y - 2.6, -.4), (x, y + 2.6, -.4), .5, 10), .05, every=.16)
    @piece
    def Set_Cargo(p):
        """A net of crates that was being swung ashore, set down in a hurry: 2 m across, 1.5 high."""
        r = p.rnd; [p.box(c, d, "Planks", (0, 0, a), .02, shade=r.uniform(.6, .9)) for c, d, a in (((-.42, -.3, .4), (.85, .8, .8), 6), ((.46, -.2, .35), (.8, .9, .7), -8), ((0, .55, .32), (1.1, .7, .64), 3), ((-.1, 0, 1.08), (.9, .8, .6), 14))]
        for i in range(12):
            a = 2 * pi * i / 12; q = [(0, 0, 1.75)] + [(cos(a) * d, sin(a) * d, z) for d, z in ((.42, 1.46), (.72, .95), (.98, .5), (1.1, .06), (1.32 + .1 * sin(i * 2), .02))]; tube(p, q, .014, "rope", 5)
        for d, z in ((.45, 1.42), (.72, .97), (.96, .52), (1.14, .05)): tube(p, [(cos(2 * pi * i / 24) * d, sin(2 * pi * i / 24) * d, z + .02 * sin(i * 2)) for i in range(25)], .012, "rope", 4)
        p.tube([(0, 0, 1.72), (.02, 0, 1.9), (.1, 0, 1.96), (.13, 0, 1.86)], .03, "Iron", 7)
    @piece
    def Set_Drum(p):
        """A drum of ship's cable on its side, 1.5 m high, a turn of it come loose."""
        for y in (-.5, .5): p.tube([(0, y - .035, .75), (0, y + .035, .75)], .75, "Planks", 24, .7); p.tube([(0, y * 1.09 - .01, .75), (0, y * 1.09 + .01, .75)], .16, "Iron", 12)
        p.tube([(0, -.46, .75), (0, .46, .75)], .5, "Notices", 20); dye(p, len(p.f) - 22 * 2, "tar"); [tube(p, [(cos(a * pi / 9) * .53, -.42 + i * .12 + a * .0066, .75 + sin(a * pi / 9) * .53) for a in range(19)], .055, "tar", 6) for i in range(8)]
        tube(p, [(.5, .1, .5), (.8, .15, .12), (1.2, .3, .05), (1.6, .0, .05), (1.3, -.5, .05), (.9, -.7, .05)], .05, "tar", 7); [p.box((s * .55, 0, .07), (.2, 1.0, .14), "Planks", (0, -s * 18, 0), .01) for s in (-1, 1)]

    # ---------------------------------------------------------------- the Gardens
    for i in range(16):
        def one(p, i=i): lathe(p, Matrix(), [(.008, -.05), (.008, .34)], "rust", 6); moved(p, Matrix.Translation((0, 0, .38)) @ Matrix.Rotation(-.5, 4, "X"), lambda: (box(p, (0, .008, 0), (.31, .012, .20), "rust", bev=.003), paper(p, V((0, 0, 0)), V((0, -1, 0)), f"plaque_{i}", p.rnd, 1.5, 0, 0, .003)))
        one.__name__ = f"Trace_Plaque_{i}"; one.__doc__ = "A name plate on a stake, facing -Y: " + ", ".join(NA.PLAQUES[i]); piece(one)
    def dead(p, x, y, z, h, r, n=7):
        """A plant that nobody watered: stalks fallen outwards, with rags of leaf on them."""
        for _ in range(n):
            a = r.uniform(0, 2 * pi); L = h * r.uniform(.6, 1.2); f = r.uniform(.3, 1.1); q = [V((x, y, z)) + V((cos(a) * L * f * s ** 1.5 * .7, sin(a) * L * f * s ** 1.5 * .7, L * (s - .62 * f * s * s))) for s in (0, .3, .55, .8, 1)]; q = [V((e.x, e.y, max(e.z, z - (z - .02) * min(1, (e - V((x, y, z))).length * 1.6)))) for e in q]; tube(p, q, [.012 * h + .003, .009 * h + .002, .006, .004, .002], r.choice(("leaf_dead", "soot", "leaf_grey")), 5)
            for e, g in zip(q[1:], q[2:]):
                for _ in range(2):
                    b = r.uniform(0, 6.3); d = V((cos(b), sin(b), -r.uniform(.3, 1.1))) * r.uniform(.09, .2) * (.6 + h * .5); s = V((-sin(b), cos(b), 0)) * .035 * (.6 + h); c = e.lerp(g, r.random()); w = len(p.f); p.face([c, c + d * .5 + s, c + d, c + d * .5 - s], "Notices", r.uniform(.7, 1.1), True, both=True); dye(p, w, r.choice(("leaf_dead", "leaf_dead", "leaf_grey", "straw")))
    def pot(p, x, y, r, s=1., over=False):
        M = at(x, y, 0) if not over else at(x, y, .16 * s, r.uniform(0, 360)) @ Matrix.Rotation(1.45, 4, "X"); lathe(p, M, [(.12 * s, 0), (.17 * s, .26 * s), (.195 * s, .26 * s), (.195 * s, .33 * s), (.17 * s, .33 * s), (.155 * s, .27 * s), (0, .27 * s)], "terracotta", 12, r.uniform(.6, 1.))
        moved(p, M, lambda: dead(p, 0, 0, .27 * s, .6 * s, r, 5))
    @piece
    def Trace_DeadPots_A(p): r = p.rnd; [pot(p, x, y, r, s, o) for x, y, s, o in ((0, 0, 1.3, 0), (.42, .1, .9, 0), (-.4, -.05, .8, 1), (.1, -.42, .7, 0))]
    @piece
    def Trace_DeadPots_B(p): r = p.rnd; [pot(p, x, y, r, s, o) for x, y, s, o in ((0, 0, 1.0, 1), (.5, .1, 1.2, 0))]
    @piece
    def Trace_DeadBed(p):
        """A patch of whatever it was, dead where it grew. 1.8 m across."""
        r = p.rnd; [dead(p, r.gauss(0, .5), r.gauss(0, .5), 0, r.uniform(.3, .9), r, 5) for _ in range(9)]
    @piece
    def Trace_Shards(p):
        """Panes that came down from the roof, some of them standing where they stuck. 1.6 m across."""
        r = p.rnd
        for i in range(26):
            c = V((r.gauss(0, .4), r.gauss(0, .4), .006)); s = r.uniform(.05, .24); a = r.uniform(0, 6.3); up = i < 9; q = [c + V((cos(a + t) * s * r.uniform(.5, 1.1), sin(a + t) * s * r.uniform(.5, 1.1), 0)) for t in (0, 2.1, 4.0)]
            if up: b = r.uniform(0, 6.3); u = V((cos(b), sin(b), 0)); q = [c - u * s * .5 - V((0, 0, .02)), c + u * s * .5 - V((0, 0, .02)), c + u * r.uniform(-.3, .3) * s + V((-sin(b) * .05, cos(b) * .05, s * r.uniform(1., 2.)))]
            p.face(q, "Pane", r.uniform(.7, 1.1), both=True)
        [p.box((r.gauss(0, .4), r.gauss(0, .4), .015), (r.uniform(.3, .9), .03, .03), "Iron", (0, 0, r.uniform(0, 180)), .003) for _ in range(3)]
    @piece
    def Set_Planter(p):
        """A great stone trough of dead ferns, 2.2 m by 1, .8 high, one end cracked away."""
        r = p.rnd; p.box((0, 0, .1), (2.3, 1.1, .2), "Stone", bev=.03, shade=.6); [p.box((0, y, .45), (2.2, .14, .6), "Stone", bev=.02, shade=.7) for y in (-.45, .45)]; p.box((-1.03, 0, .45), (.14, .8, .6), "Stone", bev=.02, shade=.7); p.box((1.03, .2, .38), (.14, .4, .45), "Stone", (0, 6, 4), .03, shade=.7); p.box((1.4, -.3, .1), (.3, .4, .2), "Stone", (10, 20, 40), .03, shade=.7)
        p.box((-.05, 0, .42), (1.95, .8, .5), "Earth", bev=.04, shade=.5); [dead(p, r.uniform(-.85, .85), r.uniform(-.25, .25), .66, r.uniform(.5, 1.0), r, 6) for _ in range(7)]; [p.box((x, -.53, .45), (.5, .03, .3), "Stone", bev=.02, shade=.8) for x in (-.6, .1)]

    # ---------------------------------------------------------------- the Infirmary
    @piece
    def Trace_Tray(p): tools(p, at(0, 0, 0), p.rnd, 7); bowl(p, at(.32, .04, 0), p.rnd, .1)
    @piece
    def Set_Beds(p):
        """Ward beds pushed together out here to stop something, or somebody: 2.6 m by 2, 1.2 high."""
        moved(p, at(-.6, 0, 0, 4), lambda: k.K["Bed_Iron"](p)); moved(p, at(.95, .1, .47, -8) @ Matrix.Rotation(-1.3, 4, "Y"), lambda: k.K["Bed_Iron"](p)); box(p, (-.1, -.7, .62), (1.3, .6, .12), "linen", (4, 10, 20), .05); r = p.rnd; [bottle(p, at(r.uniform(-1.2, -.8), r.uniform(-1.3, -1.1), .0), r) for _ in range(5)]
    @piece
    def Set_Linen(p):
        """A laundry hamper as big as a bath, and what it held. 1.6 m by .9, 1 m high."""
        r = p.rnd; p.box((0, 0, .42), (1.5, .8, .6), "Planks", bev=.02, shade=.75); [k.wheel(p, x, y, .1, 5) for x in (-.6, .6) for y in (-.38, .38)]; [box(p, (r.uniform(-.5, .5), r.uniform(-.2, .2), .76 + i * .05), (r.uniform(.5, .9), r.uniform(.4, .6), .10), r.choice(("linen", "linen", "white", "blood")), (r.uniform(-9, 9), r.uniform(-9, 9), r.uniform(0, 180)), .04) for i in range(6)]; box(p, (.95, -.3, .1), (.6, .5, .2), "linen", (5, 8, 30), .07)

    # ---------------------------------------------------------------- the Terraces, and streets anywhere
    @piece
    def Set_Handcart(p):
        """A family's cart, over on its side with all they had tied to it: 2.4 m by 1.6, 1.3 high."""
        def cart(): p.box((0, 0, .62), (2.0, 1.1, .06), "Planks", bev=.012, shade=.7); [p.box((0, y, .78), (2.0, .05, .3), "Planks", bev=.01, shade=.65) for y in (-.55, .55)]; [wheel(p, 0, y, .5, 12) for y in (-.66, .66)]; [p.beam((1.0, y, .62), (2.0, y, .55), .06, "Planks") for y in (-.4, .4)]; p.box((-.3, 0, .9), (.9, .7, .5), "Planks", (0, 0, 7), .02, shade=.9); box(p, (.5, 0, .86), (.7, .8, .4), "blanket", (0, 0, -10), .09)
        moved(p, at(0, .75, .88, 8) @ Matrix.Rotation(1.15, 4, "X") @ Matrix.Translation((0, 0, -.62)), cart); r = p.rnd
        moved(p, at(-.6, -.9, 0, 30), lambda: k.K["Chair_Fallen"](p)); lathe(p, at(.5, -.8, .12) @ Matrix.Rotation(1.4, 4, "Y"), [(.10, 0), (.14, .1), (.14, .2), (.12, .22)], "steel", 12); box(p, (.9, -.6, .1), (.5, .4, .2), "linen", (0, 8, 20), .07)
    @piece
    def Set_Barricade(p):
        """What a street put across itself in one night: a table on its side, a door, planks, a mattress. 2.8 m by 1.2, 1.3 high. You go round the end."""
        r = p.rnd; p.box((-.6, 0, .5), (1.6, .06, 1.0), "Planks", (-8, 0, 3), .015, shade=.8); [p.beam((x, .05, z), (x, .7, z + .1), .07, "Planks") for x in (-1.3, .1) for z in (.12, .85)]; p.box((.75, .1, .62), (.85, .05, 1.9), "CarriageWood", (0, 72, 4), .012); box(p, (.5, .42, .45), (1.7, .22, .85), "linen", (14, 0, -5), .08); [p.beam((r.uniform(-1.4, -.6), -.3, .05), (r.uniform(.4, 1.4), .3, r.uniform(.7, 1.3)), .18, "Planks", .03) for _ in range(4)]; p.box((1.1, .3, .25), (.5, .5, .5), "Planks", (0, 0, 20), .02); moved(p, at(-1.0, .8, .0, 200), lambda: k.K["Chair_Fallen"](p))
        paper(p, V((-.75, -.045, .52)), V((0, -1, 0)), "note_door", r, 1.3, .4, .06, .02)
    @piece
    def Set_Shoring(p):
        """A doorway with no house left round it: two brick jambs, a lintel and the timbers that shored it. 2 m wide between the jambs, 2.5 m clear: you walk through it."""
        r = p.rnd
        for x, h in ((-1.28, 3.4), (1.28, 2.7)):
            for i in range(int(h / .3)): p.box((x + r.uniform(-.015, .015), 0, .15 + i * .3), (.56 - .02 * (i % 3), .44, .3), "Brick", (0, 0, r.uniform(-1, 1)), .012, shade=r.uniform(.6, .85))
        p.box((0, 0, 2.62), (3.1, .4, .24), "Planks", (0, .8, 0), .02, shade=.6); [p.box((s * .95, -.02, 1.25), (.09, .3, 2.5), "Planks", bev=.01, shade=.7) for s in (-1, 1)]; [p.box((-.9 + i * .3, r.uniform(-.05, .05), 2.86), (.26, .4, .26), "Brick", (0, r.uniform(-4, 4), 0), .012, shade=.7) for i in range(5) if i != 3]
        for s in (-1, 1): p.beam((s * 1.45, .25, 2.4), (s * 1.6, 1.5, .05), .13, "Planks", .13, shade=.6)
        paper(p, V((-1.28, -.235, 1.6)), V((0, -1, 0)), "note_wait", r, 1., .5, .05, .012); paper(p, V((1.28, -.235, 1.55)), V((0, -1, 0)), "reward_child", r, 1., .5, -.03, .012)
    @piece
    def Set_PipeFrame(p):
        """An iron frame that carries pipes across a yard: 4.4 m wide, 3 m clear underneath, with chains hanging at its sides. You walk through it."""
        for x in (-2.2, 2.2): p.box((x, 0, 1.75), (.2, .2, 3.5), "Iron", bev=.015); p.box((x, 0, .06), (.5, .5, .12), "Stone", bev=.02); p.beam((x, 0, 2.5), (x * .7, 0, 3.4), .09, "Iron")
        p.box((0, 0, 3.45), (5.2, .22, .16), "Iron", bev=.012)
        for y, z, w, m in ((-.05, 3.7, .17, "Iron"), (.0, 3.28, .06, "Iron")): p.tube([(-2.9, y, z), (2.9, y, z)], w, m, 14, .8, cap=True); [p.tube([(x - .04, y, z), (x + .04, y, z)], w * 1.3, m, 14, .7) for x in (-1.6, .3, 2.0)]
        p.tube([(2.45, 0, 3.7), (2.45, 0, .05)], .09, "Iron", 10, .75); p.tube([(2.45, -.1, 1.2), (2.45, -.24, 1.2)], .02, "Iron", 6); tube(p, [(2.45 + cos(i * pi / 6) * .15, -.24, 1.2 + sin(i * pi / 6) * .15) for i in range(13)], .014, "red", 6); [tube(p, sag((-2.2, y, 3.36), (2.2, y, 3.36), .12 + y, 12), .012, "wire", 5) for y in (.1, .13)]
    for n in [q for q in k.K if q.startswith("Set_")]: k.K[n].solid = True
