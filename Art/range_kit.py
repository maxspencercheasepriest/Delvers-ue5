"""The shooting gallery behind the gunsmith in Company Square. The room is one piece: its origin is the middle of the doorway, at the gunsmith's back wall,
with the room running away along +Y and down the range along -X. Where the targets stand is in Content/Python/gallery.py, which works them. kit.py adds these to its own."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/../Content/Python")
AT = (-2., 14.5, .14)                                  # where the origin is in the square
X0, X1, Y0, Y1, TOP = -35.0, 2.75, .36, 8.1, 3.58      # the inside of the room
LINE, GAP = -2.5, 1.75                                 # the counter, and the way past it to the targets
HALF, HIGH = .62, 2.2                                  # the doorway

def add(k):
    piece, V = k.piece, k.V; N = k.mathutils.noise.noise; cos, sin, pi = math.cos, math.sin, math.pi

    def layout():
        import gallery as G  # Unreal's directions: y is the other way round
        return [(G.LINE - f, -y, r) for f, y, r in G.FIGURES], [(G.LINE - f, -y) for f, y in G.BOARDS]

    @piece
    def Range_Hall(p):
        mid = V(((X0 + X1) / 2, (Y0 + Y1) / 2, 1.8)); cut = lambda a, b, n: [a + (b - a) * i / n for i in range(n + 1)]
        def sheet(q, mat, shade):
            """A piece of the inside, and a plain back to it, so that no light from outside comes through."""
            a, b, d = V(q[0]), V(q[1]), V(q[3]); n = (b - a).cross(d - a).normalized(); n = n if n.dot(a - mid) > 0 else -n  # n points out of the room
            p.face(q, mat, shade, out=a + n); p.face([V(c) + n * .07 for c in q], mat, .4, out=a - n)
        for a, b in zip(cut(X0, X1, 10), cut(X0, X1, 10)[1:]):  # brick to the roof, whitewashed boards to the waist
            sheet([(a, Y1, 0), (b, Y1, 0), (b, Y1, TOP), (a, Y1, TOP)], "Brick", .95)
            for c, d in ([(a, b)] if b < -HALF or a > HALF else [(a, -HALF), (HALF, b)]):
                if d - c > .01: sheet([(c, Y0, 0), (d, Y0, 0), (d, Y0, TOP), (c, Y0, TOP)], "Brick", .95)
            if a < HALF and b > -HALF: sheet([(-HALF, Y0, HIGH), (HALF, Y0, HIGH), (HALF, Y0, TOP), (-HALF, Y0, TOP)], "Brick", .95)
            sheet([(a, Y0, TOP), (b, Y0, TOP), (b, Y1, TOP), (a, Y1, TOP)], "Planks", .6)
        sheet([(X1, Y0, 0), (X1, Y1, 0), (X1, Y1, TOP), (X1, Y0, TOP)], "Brick", .95); sheet([(X0, Y0, 0), (X0, Y1, 0), (X0, Y1, TOP), (X0, Y0, TOP)], "Brick", .7)
        # floor: boards where you stand, trodden earth down the range
        n = round((X1 - LINE + .3) / .35)
        for i in range(n): w = (X1 - LINE + .3) / n; p.box((LINE - .3 + w * (i + .5), (Y0 + Y1) / 2, -.03), (w - .006, Y1 - Y0, .06), "Planks", bev=.004)
        xs, ys = cut(X0, LINE - .3, 34), cut(Y0, Y1, 8); h = lambda x, y: 0. if x in (xs[0], xs[-1]) or y in (ys[0], ys[-1]) else .02 * N(V((x * .7, y * .7, 3)))
        for a, b in zip(xs, xs[1:]):
            for c, d in zip(ys, ys[1:]): p.face([(a, c, h(a, c)), (b, c, h(b, c)), (b, d, h(b, d)), (a, d, h(a, d))], "Earth", .8, True, out=((a + b) / 2, (c + d) / 2, -5))
        # the bank of earth that stops the bullets, held up by sleepers
        toe, foot, top = -32.9, -32.9 - 1.75, 2.5
        def bank(i, j): t = i / 7; x = toe + (foot - toe) * t; y = Y0 + (Y1 - Y0) * j / 12; return (x + .16 * N(V((t * 3, y * .9, 8))) * (0 < i < 7), y, top * t ** .85 + (.14 * N(V((t * 4, y * 1.1, 1))) if 0 < i else 0))
        for i in range(7):
            for j in range(12): p.face([bank(i, j), bank(i + 1, j), bank(i + 1, j + 1), bank(i, j + 1)], "Earth", .75, True, out=(-34, (Y0 + Y1) / 2, -6))
        for i in range(12): p.box((X0 + .12, (Y0 + Y1) / 2, .15 + i * .29), (.2, Y1 - Y0, .27), "Planks", bev=.02, wob=.008)
        # posts and beams
        for i in range(9):
            x = X1 - .2 - i * 4.25
            for y, s in ((Y0, 1), (Y1, -1)):
                if abs(x) < HALF + .3 and s > 0: continue
                p.box((x, y + s * .09, TOP / 2), (.2, .18, TOP), "Planks", bev=.02); p.beam((x, y + s * .15, TOP - .75), (x, y + s * .75, TOP - .2), .12, "Planks")
            p.box((x, (Y0 + Y1) / 2, TOP - .13), (.22, Y1 - Y0, .26), "Planks", bev=.02)
        # the counter you shoot over
        a, b = Y0 + GAP, Y1; p.box((LINE, (a + b) / 2, .47), (.42, b - a - .1, .9), "Panel", bev=.02); p.box((LINE, (a + b) / 2, .96), (.6, b - a, .07), "Planks", bev=.02)
        for i in range(5): p.box((LINE + .24, a + .55 + i * 1.23, .5), (.05, 1.0, .66), "Planks", bev=.02)
        # what the figure in the middle runs on
        O = V(AT)
        for x, y, r in layout()[0]:
            x, y = x - O.x, y - O.y
            if r: [p.box((x + e, y, .03), (.045, 2 * r + .7, .05), "Iron", bev=.008) for e in (-.16, .16)]; [p.box((x, y - r - .3 + i * (2 * r + .6) / 6, .012), (.6, .14, .03), "Planks", bev=.006) for i in range(7)]
            else: p.box((x, y, .02), (.5, .62, .05), "Iron", bev=.01)
        # inside the doorway
        for s in (-1, 1): p.box((s * (HALF + .04), .2, HIGH / 2), (.08, .46, HIGH), "Planks", bev=.01); p.box((s * (HALF + .08), Y0 + .02, HIGH / 2), (.18, .06, HIGH), "Planks", bev=.01)
        p.box((0, .2, HIGH + .04), (2 * HALF + .16, .46, .08), "Planks", bev=.01); p.box((0, Y0 + .02, HIGH + .09), (2 * HALF + .34, .06, .18), "Planks", bev=.01); p.box((0, .15, -.03), (2 * HALF, .6, .06), "Planks", bev=.004)

    @piece
    def Range_Door(p):
        """The back of a shop (Int_Back) with a doorway in it, and the name over it."""
        def slab(a, b, z0, z1):
            p.box(((a + b) / 2, 6.5, (z0 + z1) / 2), (b - a, .16, z1 - z0), "Brick", bev=.001, shade=.8)
            if z0 < 1: p.box(((a + b) / 2, 6.39, .55), (b - a, .05, 1.1), "Panel", shade=.9); p.box(((a + b) / 2, 6.36, 1.13), (b - a, .09, .07), "Planks"); p.box(((a + b) / 2, 6.37, .09), (b - a, .07, .18), "Planks")
        w = HALF + .08; t = AT[2] + HIGH + .08; slab(-2, -w, 0, 3.96); slab(w, 2, 0, 3.96); slab(-w, w, t, 3.96)
        for s in (-1, 1): p.box((s * (w + .02), 6.37, t / 2), (.16, .12, t), "Planks", bev=.015)
        p.box((0, 6.37, t + .07), (2 * w + .36, .14, .18), "Planks", bev=.02)
        p.box((0, 6.36, 2.98), (2.7, .07, .5), "Planks", bev=.02, shade=.8); p.text("SHOOTING GALLERY", (0, 6.31, 2.98), .27)

    @piece
    def Range_Figure(p):
        """An iron plate cut to the size of one of the Hollowed, on the hinge it goes over on. Faces -Y."""
        import gallery as G
        def plate(q, mat, y0=-.012, y1=.012, shade=1.):
            c = V((sum(a for a, _ in q) / len(q), (y0 + y1) / 2, sum(b for _, b in q) / len(q)))
            p.face([(a, y0, b) for a, b in q], mat, shade, out=c); p.face([(a, y1, b) for a, b in q], mat, shade * .7, out=c)
            for (a, b), (d, e) in zip(q, q[1:] + q[:1]): p.face([(a, y0, b), (d, y0, e), (d, y1, e), (a, y1, b)], mat, shade * .8, out=c)
        S = G.SHOULDER; plate([(-G.WAIST, G.LOW), (G.WAIST, G.LOW), (G.CHEST - .012, S - .1), (G.CHEST - .07, S), (-G.CHEST + .07, S), (-G.CHEST + .012, S - .1)], "Enamel", shade=1.2)
        plate([(G.SKULL * cos(2 * pi * i / 18), G.EYES + G.SKULL * sin(2 * pi * i / 18)) for i in range(18)], "Enamel", shade=1.2)
        plate([(-.05, S - .02), (.05, S - .02), (.05, G.EYES - G.SKULL + .02), (-.05, G.EYES - G.SKULL + .02)], "Enamel", shade=1.2)
        ring = lambda x, z, r: plate([(x + r * cos(2 * pi * i / 14), z + r * sin(2 * pi * i / 14)) for i in range(14)], "Dark", -.016, -.013)
        ring(0, 1.12, .075); ring(-.05, G.EYES + .02, .022); ring(.05, G.EYES + .02, .022)
        p.box((0, .035, .72), (.07, .045, 1.3), "Iron", bev=.008); p.box((0, .0, .06), (.42, .07, .07), "Iron", bev=.012)

    @piece
    def Range_Board(p):
        """A round target: painted canvas over a boss of boards, on a trestle. Faces -Y."""
        c = V((0, 0, 1.35)); at = lambda r, i, y: (r * cos(2 * pi * i / 28), y, 1.35 + r * sin(2 * pi * i / 28)); R = (.50, .40, .30, .20, .10, 0)
        for j in range(5):
            m, s = ("Canvas", 1.25) if j % 2 == 0 else ("Canvas", .16)
            if j == 4: m, s = "Gilt", 1.
            for i in range(28):
                q = [at(R[j], i, -.07), at(R[j], i + 1, -.07)] + ([at(R[j + 1], i + 1, -.07), at(R[j + 1], i, -.07)] if R[j + 1] else [at(0, 0, -.07)]); p.face(q, m, s, out=(0, 1, 1.35))
        for i in range(28): p.face([at(.5, i, -.07), at(.5, i + 1, -.07), at(.5, i + 1, .07), at(.5, i, .07)], "Planks", .7, out=c)
        p.face([at(.5, i, .07) for i in range(28)], "Planks", .6, out=c)
        for s in (-1, 1): p.beam((s * .16, .1, 1.8), (s * .5, .16, 0), .07, "Planks"); p.beam((s * .1, .1, 1.7), (s * .3, .8, 0), .06, "Planks")
        p.box((0, .13, .62), (.8, .05, .09), "Planks", bev=.01)

    def mark(n):
        def make(p): p.box((0, 0, 0), (.80, .05, .56), "Enamel", bev=.015, shade=1.2); p.text(str(n), (0, -.032, 0), .56, "Dark"); [p.box((x, .0, .66), (.02, .02, .9), "Iron", bev=.003) for x in (-.24, .24)]
        make.__name__ = "Range_%d" % n; make.__doc__ = "How far off this is, in metres."; piece(make)
    [mark(n) for n in (10, 20, 30)]

def lay(P, light, warm):
    """Puts it behind the gunsmith."""
    import gallery as G
    for i, q in enumerate(P):
        if q[0] == "Int_Back" and q[1:4] == (-2, 8, 0): P[i] = ("Range_Door", *q[1:])
    x, y, z = AT; put = lambda n, X, Y, Z=z, a=0, s=1: P.append((n, X, Y, Z, a, s)); put("Range_Hall", x, y)
    for (f, v) in G.BOARDS: put("Range_Board", G.LINE - f, -v, z, 90)
    for f, v in G.BOARDS: put("Range_%d" % f, G.LINE - f, -v, 2.62, 90)
    # the rack that hung where the door is now
    X = x + X1 - .02; put("Gun_Wall", X, 18.9, z, -90)
    for i in range(8): n = "Gun_Volley" if i % 3 == 0 else "Gun_Rifle"; put(n, X - .18, 18.9 - (-1.42 if i % 2 else 1.08), z + (.95, 1.45, 1.95, 2.35)[i // 2] + (.035 if "Rifle" in n else .06), -90)
    put("Bench", -.9, 22.2); put("Crate", -2.75, 22.0, z, 6, .9); put("Crate", -2.75, 22.0, z + .9, 40, .55); put("Barrel", .2, 15.4)
    for X in (-1.9, -11.6, -21.4, -31.2): put("Ichor_Ceiling", X, 18.8, z + TOP); light(X, 18.8, z + TOP - .92, warm, 150 if X > -5 else 230, .08, "Range")
