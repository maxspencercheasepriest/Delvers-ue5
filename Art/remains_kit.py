"""What people were in the middle of. Small things dropped by somebody (a cap, a cup, a toy), whole scenes left half done against a wall (tea on a crate, a hand of cards, the washing), adverts
the size of a door on wooden hoardings, and trade signs hanging over the street. All of it is part of the Trace_ and Litter_ squares, so none of it is an object of its own, and you can't trip on it.
  SMALL: what litter_kit.py may drop, and how many colours of it. SCENES: which scenes a kind of place gets. HOARD: whose adverts go on a hoarding. TRADES: the signs.
Every scene is lower than your knee and stands within .5 m of its middle: anything bigger has to be solid (places_kit.py)."""
import math
from mathutils import Matrix, Vector as V
import notices_art as NA
pi, sin, cos = math.pi, math.sin, math.cos
SMALL = ("cap", "shoe", "crock", "toy", "stub", "spoon", "pipe", "beads")                      # litter: needs litter_kit.SIZE and MIX too
SCENES = {"street": ("lunch", "shine", "chalk", "flowers", "marbles", "spill", "cards"), "square": ("shine", "flowers", "spill"), "house": ("tea", "wash", "knit", "case", "toys", "cards", "mend"), "ward": ("case", "knit", "toys", "vigil"), "park": ("picnic", "flowers", "marbles"),
          "glass": ("potting",), "church": ("vigil", "vigil", "flowers"), "works": ("lunch", "cards", "mend"), "mine": ("lunch", "vigil"), "sewer": ("bed",), "station": ("case", "case", "lunch", "shine", "tea")}
OFTEN = {"street": .020, "square": .004, "house": .080, "ward": .045, "park": .008, "glass": .02, "church": .012, "works": .016, "mine": .016, "sewer": .010, "station": .016}   # for every metre of floor by a wall
OWN = {"Docks": ("lunch", "cards", "bed", "spill"), "Gaol": ("cards", "bed", "vigil", "mend"), "Theatre": ("shine", "flowers", "case", "knit", "mend", "cards", "tea"), "Exchange": ("shine", "flowers", "spill", "lunch"), "Terraces": ("wash", "chalk", "marbles", "tea", "toys", "bed", "spill")}   # instead of what the street has
APART = 7.                                                                                     # metres from one scene to the next
HOARD = {"street": .060, "square": .03, "station": .06}
TRADES = ("boot", "key", "pot", "specs", "balls", "scissors", "fish", "mortar"); HANG = {"street": .055, "square": .030}


def add(k):
    """k: the kit module, once traces_kit has been added to it."""
    B = k.built; tube, box, lathe, bottle, swatch, dye = (B[q] for q in ("ntube", "nbox", "nlathe", "bottle", "swatch", "dye")); T_, R_ = Matrix.Translation, Matrix.Rotation
    def made(p, M, f):
        """Builds something about the origin and stands it at M."""
        v = len(p.v); f(); p.v[v:] = [M @ q for q in p.v[v:]]
    def cloth(p, M, w, d, colour, r, high=.03, n=4):
        """A crumpled piece of cloth, lying."""
        was = len(p.f); g = [[M @ V(((i / n - .5) * w * r.uniform(.9, 1.08), (j / n - .5) * d * r.uniform(.9, 1.08), .004 + high * r.random() ** 1.5 * (0 < i < n and 0 < j < n))) for i in range(n + 1)] for j in range(n + 1)]
        [p.face([g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]], "Notices", r.uniform(.8, 1.), True, both=False, out=M @ V((0, 0, -1))) for i in range(n) for j in range(n)]; dye(p, was, colour)
    def disc(p, M, rad, colour, high=.004, n=10): lathe(p, M, [(rad, 0), (rad, high), (0, high)], colour, n)
    def cup(p, M, r, colour="white"): lathe(p, M, [(.022, 0), (.038, .03), (.04, .062), (.036, .062), (.03, .02), (0, .012)], colour, 9)
    def saucer(p, M, colour="white"): lathe(p, M, [(.03, 0), (.07, .012), (.066, .013), (.03, .005), (0, .005)], colour, 11)
    def rolling(M, z, a=0.): return M @ T_((0, 0, z)) @ R_(a, 4, "Z") @ R_(pi / 2, 4, "X")

    # ---------------------------------------------------------------- one thing somebody dropped. Drawn a little way into the floor: litter_kit.bed settles it
    def small(p, n, M, r):
        if n == "cap":
            c = r.choice(("tar", "blanket", "soot", "rust")); lathe(p, M @ Matrix.Diagonal((1.12, .95, 1, 1)), [(.115, -.004), (.128, .022), (.095, .045), (0, .052)], c, 11); was = len(p.f); q = [M @ V((cos(a) * w * 1.12, sin(a) * w * .95 - o, z)) for w, o, z in ((.112, 0, .012), (.118, .055, .004)) for a in (-2.5, -1.95, -1.2, -.65)]
            [p.face([q[i], q[i + 1], q[i + 5], q[i + 4]], "Notices", .8, True, both=False, out=M @ V((0, 0, -1))) for i in range(3)]; dye(p, was, c)
        elif n == "shoe":
            c = r.choice(("tar", "tar", "brown", "soot")); s = r.choice((1., 1., .62)); at = lambda x, y, z: M @ V((x * s, y * s, z * s)); tip = r.random() < .3
            f = (lambda x, y, z: at(x, z - .04, y + .045)) if tip else at
            tube(p, [f(-.12, 0, .035), f(-.05, 0, .034), f(.05, .006, .032), f(.125, .008, .026), f(.15, .008, .02)], [.034, .036, .042, .036, .014], c, 7); tube(p, [f(-.095, 0, .045), f(-.10, 0, .10), f(-.105, 0, .118 * r.uniform(.8, 1.1))], [.040, .046, .054], c, 7); tube(p, [f(-.14, 0, .004), f(.14, .008, .004)], .012, "black", 4)
        elif n == "crock":
            c = r.choice(("white", "white", "blue_edge", "terracotta", "paint_cream"))
            if r.random() < .35: cup(p, M, r, c) if r.random() < .6 else saucer(p, M, c)
            else:
                for _ in range(r.randint(3, 7)):  # a plate that came off a shelf
                    a = r.uniform(0, 2 * pi); d = abs(r.gauss(0, .10)); w = r.uniform(.02, .06); q = [M @ V((cos(a) * d + cos(b) * w * u, sin(a) * d + sin(b) * w * u, .003 + z)) for b, u, z in ((0, 1, .006), (1.9, r.uniform(.5, 1), 0), (3.5, .8, .002), (5., r.uniform(.4, .9), .008))]; was = len(p.f); p.face(q, "Notices", r.uniform(.8, 1.05), False, both=False, out=M @ V((0, 0, -1))); dye(p, was, c)
        elif n == "toy":
            t = r.randrange(4)
            if t == 0:  # a rag doll, face up
                e = lambda x, y, z=.03: M @ V((x, y, z)); c = r.choice(("red", "cobalt", "paint_green")); tube(p, [e(0, -.07), e(0, .05)], [.05, .032], c, 7); tube(p, [e(0, .07), e(0, .10), e(0, .125)], [.026, .036, .02], "linen", 7); [tube(p, [e(q * .03, .04), e(q * r.uniform(.07, .11), r.uniform(-.03, .09), .012)], .012, "linen", 5) for q in (-1, 1)]; [tube(p, [e(q * .02, -.07), e(q * r.uniform(.02, .06), -.16, .013)], .014, "linen", 5) for q in (-1, 1)]; box(p, e(0, .125, .035), (.06, .03, .05), "straw", (0, 0, 0), .01)
            elif t == 1: made(p, M, lambda: (box(p, (0, 0, .034), (.16, .05, .03), r.choice(("red", "paint_green")), bev=.006), box(p, (-.045, 0, .065), (.05, .048, .035), "black", bev=.004), tube(p, [(.05, 0, .045), (.05, 0, .085)], .010, "black", 6), [tube(p, [(x, -.03, .016), (x, .03, .016)], .016, "brass", 8) for x in (-.05, .0, .05)]))   # an engine
            elif t == 2: lathe(p, rolling(M, .035, r.uniform(0, 6)), [(0, -.045), (.012, -.03), (.035, 0), (.030, .018), (.008, .022), (.007, .045), (0, .046)], r.choice(("red", "paint_cream", "cobalt")), 9)   # a top
            else: lathe(p, M, [(.012, 0), (.036, .012), (.042, .036), (.036, .062), (.012, .076), (0, .077)], r.choice(("red", "terracotta", "blue_edge")), 10)   # a ball
        elif n == "stub": lathe(p, M, [(.034, 0), (.026, .005), (.013, .009), (.012, r.uniform(.02, .06)), (0, .03)], r.choice(("linen", "bone")), 7)
        elif n == "spoon":
            c = r.choice(("steel", "lead", "brass")); tube(p, [M @ V((-.09, 0, .006)), M @ V((.05, .002, .006))], .0038, c, 4); (lathe(p, M @ T_((.072, .002, .002)) @ Matrix.Diagonal((1.5, 1, 1, 1)), [(.012, 0), (.017, .007), (0, .003)], c, 8) if r.random() < .5 else [tube(p, [M @ V((.05, y * .6, .006)), M @ V((.09, y, .006))], .0022, c, 4) for y in (-.009, -.003, .003, .009)])
        elif n == "pipe": tube(p, [M @ V((-.10, 0, .008)), M @ V((-.02, .004, .009)), M @ V((.03, 0, .012))], .0042, "bone", 5); lathe(p, M @ T_((.034, 0, .006)) @ R_(.6, 4, "Y"), [(.008, 0), (.013, .012), (.012, .034), (.009, .034), (0, .02)], "bone", 7)
        elif n == "beads":
            a = 0.; q = V((0, 0, 0)); c = r.choice(("red", "bone", "cobalt", "brass"))
            for i in range(9): a += r.uniform(-.7, .9); q = q + V((cos(a), sin(a), 0)) * .02; box(p, M @ (q + V((0, 0, .005))), (.011, .011, .011), c, (0, 0, math.degrees(a)), .003)

    # ---------------------------------------------------------------- scenes. M: on the floor, with -Y towards the wall behind. All within half a metre
    def crate(p, M, h=.34, w=.5, d=.36, r=None):
        v = len(p.v); [p.box((0, 0, h - .012), (w, d, .024), "Planks", bev=.004, shade=.8)]; [p.box((0, y, z), (w, .018, h * .28), "Planks", bev=.004, shade=.65) for y in (-d / 2 + .01, d / 2 - .01) for z in (h * .16, h * .50, h * .82)]; [p.box((x, 0, h / 2), (.018, d, h * .96), "Planks", bev=.004, shade=.6) for x in (-w / 2 + .01, w / 2 - .01)]; p.v[v:] = [M @ q for q in p.v[v:]]
    def stool(p, M, h=.40): v = len(p.v); p.lathe((0, 0, h - .03), [(.15, 0), (.16, .015), (.15, .03), (0, .03)], "Planks", 14, .8); [p.tube([(cos(a) * .09, sin(a) * .09, h - .02), (cos(a) * .15, sin(a) * .15, 0)], .013, "Planks", 6, .7) for a in (.5, 2.6, 4.7)]; p.v[v:] = [M @ q for q in p.v[v:]]
    def at(M, x, y, z=0., a=0.): return M @ T_((x, y, z)) @ R_(a, 4, "Z")
    def note(p, M, cell, r, **q): k.scrap(p, M, r, cell=cell, shape=q.get("shape", "flat"))
    def wicker(p, M, w=.17, h=.15, rows=6, n=18):
        """An open basket, standing on M: willow going over and under, so the weave shows as light and dark and catches the light."""
        was = len(p.f); q = lambda i, j: M @ V((cos(2 * pi * i / n) * (w * (.76 + .24 * j / rows) + (.0035 if (i + j) % 2 else -.0035)), sin(2 * pi * i / n) * (w * (.76 + .24 * j / rows) + (.0035 if (i + j) % 2 else -.0035)), h * j / rows))
        for i in range(n):
            for j in range(rows): p.face([q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)], "Notices", (1.1 if (i + j) % 2 else .62) * (.8 + .2 * j / rows), both=True)
        dye(p, was, "straw"); disc(p, M @ T_((0, 0, .004)), w * .76, "straw", .008, 14); tube(p, [M @ V((cos(2 * pi * i / n) * w, sin(2 * pi * i / n) * w, h)) for i in range(n + 1)], .009, "straw", 6, .8)
    def basket(p, M, r, w=.17, h=.15): wicker(p, M, w, h); tube(p, [M @ V((cos(a) * w, 0, h + sin(a) * w * 1.1)) for a in (pi * i / 8 for i in range(9))], .008, "straw", 5)
    def lamp(p, M): lathe(p, M, [(.055, 0), (.055, .03), (.03, .04), (.034, .05), (.04, .10), (.03, .15), (.02, .16), (.026, .175), (0, .19)], "brass", 9)
    def tea(p, M, r):
        crate(p, M, .36, .52, .40); cloth(p, at(M, 0, 0, .361), .50, .36, "linen", r, .004); z = .368; lathe(p, at(M, -.12, -.05, z), [(.045, 0), (.07, .04), (.066, .08), (.03, .105), (.012, .11), (.014, .125), (0, .128)], "blue_edge", 11); tube(p, [M @ V((-.06, -.05, z + .04)), M @ V((-.02, -.05, z + .06)), M @ V((.0, -.05, z + .10))], [.014, .010, .007], "blue_edge", 6)
        for x, y in ((.10, .08), (.14, -.09), (-.10, .12)): saucer(p, at(M, x, y, z)); cup(p, at(M, x, y, z + .006) if r.random() < .8 else at(M, x, y, z + .04) @ R_(pi / 2, 4, "X"), r)
        lathe(p, at(M, .0, .04, z), [(.05, 0), (.052, .03), (.03, .045), (0, .05)], "straw", 9); stool(p, at(M, -.42, .22), .33)
    def cards(p, M, r):
        crate(p, M, .34, .48, .40)
        for q in range(3):
            for i in range(r.randint(2, 5)): a = q * 2.1 + .4; note(p, at(M, cos(a) * .13 + i * .022, sin(a) * .11 + i * .008, .341 + i * .0012, a + i * .16), "card_0" if q == 0 else "card_1", r)
        [disc(p, at(M, r.gauss(0, .03), r.gauss(0, .03), .341 + .003 * i), .012, r.choice(("brass", "copper", "steel")), .003, 8) for i in range(6)]; bottle(p, at(M, .18, -.13, .34), r, 1.3); [cup(p, at(M, x, y, .34), r, "lead") for x, y in ((-.19, -.12), (.19, .13))]; stool(p, at(M, .40, .24), .36)
    def wash(p, M, r):
        v = len(p.v); p.lathe((0, 0, 0), [(.25, 0), (.31, .26), (.32, .28), (.295, .28), (.24, .17), (0, .17)], "Plate", 18, .8); p.v[v:] = [M @ q for q in p.v[v:]]; was = len(p.f); p.face([M @ V((cos(2 * pi * i / 14) * .265, sin(2 * pi * i / 14) * .265, .22)) for i in range(14)], "Notices", .8, both=False, out=M @ V((0, 0, 0))); dye(p, was, "wet")
        cloth(p, at(M, .04, .02, .215), .30, .24, "linen", r, .07); made(p, M, lambda: ([box(p, (x, -.16, .30), (.03, .03, .42), "rust", bev=.004) for x in (-.13, .13)], [box(p, (0, -.16, z), (.24, .024, w), c, bev=.003) for z, w, c in ((.48, .05, "rust"), (.29, .30, "lead"))], [box(p, (0, -.143, .17 + .032 * i), (.23, .012, .014), "lead", bev=.003, shade=.7) for i in range(9)])); cloth(p, at(M, .36, .24, 0, .5), .34, .26, r.choice(("linen", "blanket")), r, .08); box(p, M @ V((-.36, .2, .014)), (.08, .05, .028), "bone", (0, 0, 30), .008)
    def knit(p, M, r):
        stool(p, M, .38); lathe(p, at(M, .02, 0, .38), [(.02, 0), (.05, .02), (.055, .05), (.04, .085), (0, .095)], "red", 9); cloth(p, at(M, -.07, .02, .384), .16, .20, "red", r, .015); [tube(p, [M @ V((-.14, .02 + i * .02, .40)), M @ V((.08, .10 - i * .10, .43))], .0032, "steel", 4) for i in (0, 1)]
        q = [M @ V((.05, .02, .40)), M @ V((.17, .05, .30)), M @ V((.18, .10, .03)), M @ V((.24, .20, .005)), M @ V((.12, .30, .005)), M @ V((.28, .38, .005))]; tube(p, q, .0035, "red", 4); lathe(p, at(M, .30, .40), [(.015, 0), (.034, .016), (.036, .034), (.018, .06), (0, .064)], "red", 8)
    def case(p, M, r):
        c = r.choice(("rust", "tar", "brown")); made(p, M, lambda: (box(p, (0, 0, .09), (.62, .40, .16), c, bev=.012), box(p, (0, 0, .168), (.57, .35, .012), "linen", bev=.002), box(p, (0, -.235, .325), (.62, .06, .36), c, (12, 0, 0), .012), [box(p, (x, .203, .10), (.03, .008, .05), "brass", bev=.002) for x in (-.2, .2)]))
        cloth(p, at(M, -.12, .02, .175), .26, .28, r.choice(("linen", "blanket", "cobalt")), r, .06); cloth(p, at(M, .17, -.02, .175, .3), .20, .24, r.choice(("red", "linen")), r, .04); note(p, at(M, .06, .08, .24, .3), "photo_%d" % r.randrange(3), r); small(p, "shoe", at(M, .44, .20, 0, 1.2), r); cloth(p, at(M, .10, .36, 0, .8), .26, .2, "linen", r, .04); note(p, at(M, -.30, .34, 0, .4), r.choice(("letter_0", "letter_2", "ticket_0")), r)
    def toys(p, M, r):
        [box(p, M @ V((-.22 + .075 * (i % 3) + r.uniform(-.008, .008), -.05 + r.uniform(-.01, .01), .034 + .066 * (i // 3))), (.064, .064, .064), ("red", "paint_cream", "cobalt", "paint_green", "straw")[i % 5], (0, 0, r.uniform(-9, 9)), .004) for i in range(5)]; [small(p, "toy", at(M, x, y, 0, r.uniform(0, 6)), r) for x, y in ((.10, .02), (.26, .22), (-.10, .28))]; note(p, at(M, .22, -.06, 0, .2), "drawing", r); [box(p, M @ V((.12 + .05 * i, .36 + .02 * i, .034)), (.06, .06, .06), "paint_cream", (0, 0, 30 * i), .004) for i in range(2)]
    def mend(p, M, r):
        stool(p, M, .30); small(p, "shoe", at(M, 0, 0, .30, .4), r); small(p, "shoe", at(M, .28, .18, 0, 2.), r); tube(p, [M @ V((-.26, .16, .012)), M @ V((-.06, .22, .012))], .011, "cork", 6); box(p, M @ V((-.05, .222, .02)), (.035, .09, .032), "steel", (0, 0, 16), .004); lathe(p, at(M, -.24, .02), [(.05, 0), (.055, .05), (.05, .05), (.045, .01), (0, .01)], "lead", 9); [tube(p, [M @ V((-.24 + r.gauss(0, .02), .02 + r.gauss(0, .02), .012)), M @ V((-.24 + r.gauss(0, .02), .02 + r.gauss(0, .02), .03))], .002, "steel", 3) for _ in range(6)]; cloth(p, at(M, .2, .36), .3, .2, "tar", r, .02)
    def lunch(p, M, r):
        cloth(p, at(M, 0, .05), .42, .34, r.choice(("red", "linen", "blue_edge")), r, .010); lathe(p, at(M, -.07, .06, .008), [(.06, 0), (.07, .03), (.05, .06), (0, .07)], "straw", 9); box(p, M @ V((.09, .02, .028)), (.08, .06, .035), "paint_cream", (0, 0, 20), .006); tube(p, [M @ V((.02, .16, .014)), M @ V((.18, .14, .014))], [.008, .010], "cork", 5); tube(p, [M @ V((.18, .14, .014)), M @ V((.27, .13, .014))], [.009, .002], "steel", 4)
        lathe(p, at(M, -.27, .02), [(.055, 0), (.06, .01), (.06, .14), (.035, .17), (.035, .19), (0, .195)], "steel", 11); cup(p, at(M, -.18, .24), r, "lead"); small(p, "cap", at(M, .33, .20, .002, 2.), r); note(p, at(M, .22, -.10, 0, .5), "news_%d" % r.randrange(3), r, shape="folded")
    def shine(p, M, r):
        made(p, M, lambda: (box(p, (0, 0, .13), (.34, .22, .24), "brown", bev=.008), box(p, (0, 0, .30), (.10, .24, .03), "brown", bev=.006), box(p, (0, 0, .27), (.05, .05, .06), "brown", bev=.004))); [disc(p, at(M, x, y), .038, c, .024) for x, y, c in ((.28, .06, "black"), (.30, .17, "rust"))]; box(p, M @ V((-.27, .14, .022)), (.16, .055, .035), "cork", (0, 0, 25), .008); cloth(p, at(M, -.05, .28), .28, .12, "blanket", r, .02); small(p, "shoe", at(M, .12, .32, 0, 1.4), r); stool(p, at(M, -.40, -.08), .34)
    def chalk(p, M, r):  # hopscotch
        was = len(p.f)
        def bar(a, b): a, b = V((*a, 0)), V((*b, 0)); d = (b - a).normalized(); s = V((-d.y, d.x, 0)) * .007; p.face([M @ (q + V((0, 0, .003))) for q in (a - s, b - s, b + s, a + s)], "Notices", r.uniform(.6, .9), both=False, out=M @ V((0, 0, -1)))
        for i, x in enumerate((-.48, -.20, .08, .36)):
            for y in ((-.13,) if i % 2 == 0 else (-.27, .01)):
                q = [(x, y), (x + .27, y), (x + .27, y + .27), (x, y + .27)]; [bar(a, b) for a, b in zip(q, q[1:] + q[:1]) if r.random() < .93]; [bar((x + .10, y + .07), (x + .10 + .06 * (j % 2), y + .19 - .05 * j)) for j in range(1 + i % 3)]
        dye(p, was, "white"); lathe(p, at(M, .22, .12), [(.024, 0), (.026, .01), (0, .014)], "lead", 7); box(p, M @ V((-.40, .32, .01)), (.05, .016, .016), "white", (0, 0, 40), .003)
    def marbles(p, M, r):
        was = len(p.f); q = [M @ V((cos(2 * pi * i / 20) * .25, sin(2 * pi * i / 20) * .25 + .05, .003)) for i in range(20)]; [p.face([a, b, b.lerp(M @ V((0, .05, .003)), .05), a.lerp(M @ V((0, .05, .003)), .05)], "Notices", .8, both=False, out=M @ V((0, 0, -1))) for a, b in zip(q, q[1:] + q[:1]) if r.random() < .9]; dye(p, was, "white")
        for _ in range(11): x, y = r.gauss(0, .13), .05 + r.gauss(0, .13); s = r.uniform(.008, .013); lathe(p, at(M, x, y), [(.3 * s, 0), (s, .7 * s), (s, 1.3 * s), (0, 2 * s)], r.choice(("cobalt", "bottle", "red", "clear", "brown")), 7)
        small(p, "cap", at(M, .36, .16, .002, 1.), r)
    def spill(p, M, r):  # the shopping, dropped
        wicker(p, at(M, 0, 0, .178) @ R_(r.uniform(-.4, .4), 4, "Z") @ R_(-1.45, 4, "X") @ T_((0, 0, -.12)), .168, .17, 7, 20); [lathe(p, at(M, r.gauss(0, .17), .27 + r.gauss(0, .10), -.004), [(.012, 0), (.030, .014), (.034, .034), (.022, .056), (0, .054)], r.choice(("red", "red", "terracotta", "paint_green")), 8) for _ in range(7)]
        lathe(p, rolling(at(M, .28, .10), .035, .6), [(.034, -.08), (.036, .06), (.014, .085), (.012, .12), (0, .12)], "white", 9); cloth(p, at(M, -.24, .28), .22, .20, "linen", r, .05); note(p, at(M, -.30, .06, 0, 1.), "lined", r)
    def flowers(p, M, r):  # for somebody, or for sale
        crate(p, M, .24, .46, .30)
        for i in range(9):
            x, y = r.uniform(-.17, .17), r.uniform(-.09, .09); h = r.uniform(.14, .24); a = M @ V((x, y, .22)); b = M @ V((x * 1.3 + r.gauss(0, .03), y * 1.4 + r.gauss(0, .03), .24 + h)); c = b + V((r.gauss(0, .05), r.gauss(0, .05), -r.uniform(.02, .10))); tube(p, [a, b, c], .0035, "leaf_grey", 4); lathe(p, T_(c - V((0, 0, .02))), [(.004, 0), (.022, .012), (.026, .03), (0, .034)], r.choice(("leaf_dead", "blood", "rust", "bone")), 7)
        [tube(p, [M @ V((.10 + .03 * i, .22, .008)), M @ V((.06 + .05 * i, .42, .010))], .005, "leaf_dead", 4) for i in range(4)]; note(p, at(M, -.12, .28, 0, .2), "receipt", r)
    def vigil(p, M, r):  # candles for somebody
        note(p, at(M, 0, -.16, .002), "photo_%d" % r.randrange(3), r); [small(p, "stub", at(M, x + r.gauss(0, .02), y + r.gauss(0, .02)), r) for x, y in ((-.26, -.08), (-.18, .04), (-.06, .06), (.07, .05), (.18, .03), (.27, -.06), (-.12, -.04), (.14, -.10))]; lathe(p, at(M, .30, .12), [(.03, 0), (.04, .06), (.03, .10), (.034, .11), (0, .09)], "clear", 9); [tube(p, [M @ V((.30, .12, .04)), M @ V((.30 + .05 * (i - 1), .12 + .03 * i, .24))], .003, "leaf_dead", 4) for i in range(3)]; small(p, "toy" if r.random() < .5 else "beads", at(M, .02, .20, 0, .6), r); note(p, at(M, -.27, .22, 0, .5), r.choice(("letter_1", "letter_3")), r, shape="folded")
    def picnic(p, M, r):
        cloth(p, at(M, 0, .1), .80, .62, "red", r, .008, 5); basket(p, at(M, -.24, .02, .006), r); [saucer(p, at(M, x, y, .010)) for x, y in ((.05, .10), (.26, .02), (.18, .28))]; bottle(p, at(M, .02, .30, .008) @ T_((0, 0, .03)) @ R_(pi / 2, 4, "X"), r, 1.4); cup(p, at(M, .06, .11, .016), r); small(p, "beads", at(M, -.1, .32, .01), r)
    def potting(p, M, r): [lathe(p, at(M, x, y) if up else rolling(at(M, x, y), .055, .7), [(.045, 0), (.062, .10), (.07, .10), (.07, .125), (.058, .125), (.05, .06), (0, .06)], "terracotta", 11) for x, y, up in ((-.24, 0, 1), (-.08, -.04, 1), (.10, .02, 1), (.24, .20, 0))]; tube(p, [M @ V((-.10, .26, .012)), M @ V((.02, .28, .013))], .012, "cork", 6); box(p, M @ V((.09, .29, .012)), (.13, .06, .006), "rust", (0, 0, 10), .002); note(p, at(M, -.26, .24, 0, .3), "lined", r); lathe(p, at(M, .36, -.02), [(.08, 0), (.09, .16), (.04, .19), (.045, .20), (0, .2)], "paint_green", 12)
    def bed(p, M, r):  # where somebody has been sleeping
        cloth(p, at(M, 0, .06), .95, .52, "blanket", r, .05, 6); cloth(p, at(M, -.30, .04, .04), .30, .32, "straw", r, .08); small(p, "stub", at(M, -.42, .36), r); bottle(p, at(M, .34, .38), r, 1.3); cup(p, at(M, -.26, .40), r, "lead"); note(p, at(M, .06, .40, 0, .4), r.choice(("letter_0", "photo_1", "news_1")), r)
    MAKE = dict(tea=tea, cards=cards, wash=wash, knit=knit, case=case, toys=toys, mend=mend, lunch=lunch, shine=shine, chalk=chalk, marbles=marbles, spill=spill, flowers=flowers, vigil=vigil, picnic=picnic, potting=potting, bed=bed)

    # ---------------------------------------------------------------- on the walls
    def hoarding(p, C, n, cells, r, tall=2.0):
        """Adverts the size of a door on a boarded frame. C: on the wall, at the middle of it."""
        a = math.degrees(math.atan2(n.y, n.x)) + 90; M = T_(C) @ R_(math.radians(a), 4, "Z"); wide = sum(NA.CELLS[c][4] / NA.CELLS[c][5] * tall for c in cells) + .06 * (len(cells) + 1); v = len(p.v)
        z = -tall / 2 - .06
        while z < tall / 2 + .06: h = r.uniform(.15, .21); h = min(h, tall / 2 + .06 - z + .01); p.box((0, -.03, z + h / 2), (wide, .035, h - .008), "Planks", (0, r.uniform(-.15, .15), 0), .004, shade=r.uniform(.45, .75)); z += h
        for q in (-1, 1): p.box((q * (wide / 2 + .02), -.045, 0), (.08, .09, tall + .26), "Planks", bev=.008, shade=.6); p.box((0, -.05, q * (tall / 2 + .09)), (wide + .12, .10, .08), "Planks", bev=.008, shade=.6)
        p.v[v:] = [M @ q for q in p.v[v:]]; x = -wide / 2 + .06
        for c in cells: s = tall / NA.CELLS[c][5]; w = NA.CELLS[c][4] * s; B["notice"](p, M @ V((x + w / 2, -.052, 0)), n, c, r, s, worn=.75, lean=0.); x += w + .06
        return wide
    def trade(p, C, n, what, r):
        """A sign in the shape of what is sold, hung on an iron arm. C: on the wall, where the arm starts."""
        a = math.atan2(n.y, n.x); M = T_(C) @ R_(a, 4, "Z"); q = lambda x, z, y=0.: M @ V((x, y, z)); iron = lambda pts, w: p.tube(pts, w, "Iron", 6, .7)
        p.box(tuple(q(.01, -.12)), (.02, .09, .42), "Iron", (0, 0, math.degrees(a)), .004); iron([q(0, 0), q(.86, 0), q(.90, .03)], .014); iron([q(.01, -.30)] + [q(.02 + .5 * sin(t), -.30 + .29 * (1 - cos(t))) for t in (.4, .8, 1.2, pi / 2)], .010); c = .56; [iron([q(c + u, 0), q(c + u, -.13)], .005) for u in (-.10, .10)]; z = -.13
        def slab(pts, colour, thick=.045):  # flat shape cut out of board, painted both sides
            was = len(p.f); f, b = ([q(c + x, z + y, s * thick / 2) for x, y in pts] for s in (-1, 1)); m = sum(f + b, V()) / (2 * len(pts)); [p.face(e, "Notices", 1., both=False, out=m) for e in (f, b)]; [p.face([f[i], f[j], b[j], b[i]], "Notices", .6, both=False, out=m) for i in range(len(pts)) for j in [(i + 1) % len(pts)]]; dye(p, was, colour)
        ringed = lambda x, y, w, h=None, m=14: [(x + cos(2 * pi * i / m) * w, y + sin(2 * pi * i / m) * (h or w)) for i in range(m)]
        if what == "boot": slab([(-.12, 0), (.06, 0), (.05, -.28), (-.13, -.28)], "tar"); slab([(-.13, -.27), (.05, -.27), (.17, -.33), (.21, -.40), (.20, -.44), (-.13, -.44)], "tar"); slab([(-.14, -.435), (-.04, -.435), (-.05, -.49), (-.14, -.49)], "rust", .055)
        elif what == "key": [tube(p, [q(c + cos(t) * .10, z - .10 + sin(t) * .10) for t in (2 * pi * i / 12 for i in range(13))], .020, "brass", 6)]; tube(p, [q(c, z - .19), q(c, z - .52)], .020, "brass", 7); slab([(0, -.40), (.12, -.40), (.12, -.45), (0, -.45)], "brass", .03); slab([(0, -.47), (.10, -.47), (.10, -.52), (0, -.52)], "brass", .03)
        elif what == "pot": lathe(p, T_(q(c, z - .34)), [(.09, 0), (.17, .08), (.18, .16), (.12, .25), (.05, .28), (.03, .30), (.035, .33), (0, .34)], "copper", 14); tube(p, [q(c + .15, z - .24), q(c + .24, z - .17), q(c + .27, z - .08)], [.035, .025, .018], "copper", 7); tube(p, [q(c - .16, z - .13), q(c - .27, z - .14), q(c - .26, z - .26), q(c - .16, z - .27)], .014, "copper", 6)
        elif what == "specs": [tube(p, [q(c + s * .13 + cos(t) * .10, z - .14 + sin(t) * .10) for t in (2 * pi * i / 14 for i in range(15))], .014, "brass", 6) for s in (-1, 1)]; [slab(ringed(s * .13, -.14, .092), "cobalt", .01) for s in (-1, 1)]; tube(p, [q(c - .04, z - .12), q(c, z - .09), q(c + .04, z - .12)], .012, "brass", 6)
        elif what == "balls": [(iron([q(c + x, z + .0), q(c + x, z + y + .09)], .006), lathe(p, T_(q(c + x, z + y - .085)), [(.02, 0), (.07, .03), (.09, .085), (.07, .14), (.02, .17), (0, .172)], "brass", 12)) for x, y in ((-.13, -.14), (.13, -.14), (0, -.34))]
        elif what == "scissors": [slab([(s * .02, -.02), (s * .045, -.22), (-s * .03, -.52), (-s * .045, -.50), (-s * .01, -.22)], "steel", .02) for s in (-1, 1)]; [tube(p, [q(c + s * .06 + cos(t) * .055, z - .03 + sin(t) * .06 - .02) for t in (2 * pi * i / 10 for i in range(11))], .011, "steel", 5) for s in (-1, 1)]
        elif what == "fish": slab([(-.26, -.16), (-.14, -.07), (.04, -.05), (.17, -.13), (.17, -.19), (.04, -.27), (-.14, -.25)], "verdigris"); slab([(.15, -.16), (.29, -.05), (.25, -.16), (.29, -.27)], "verdigris", .03); lathe(p, T_(q(c - .18, z - .15, -.03)) @ R_(pi / 2, 4, "X"), [(.014, -.06), (.014, .012), (0, .013)], "bone", 7)
        else: lathe(p, T_(q(c, z - .34)), [(.10, 0), (.07, .04), (.09, .07), (.16, .22), (.17, .25), (.14, .25), (0, .16)], "brass", 14); tube(p, [q(c, z - .16), q(c + .13, z + .02)], [.028, .016], "brass", 7)
        return True

    # ---------------------------------------------------------------- finding room for them: traces_kit calls this once for every metre of floor with a wall beside it
    def left(p, R, w, z0, kind, where, r, got):
        mine = lambda q, far: all(far < q[i] - math.floor(s_[i] / 32.) * 32. < 32. - far for i in (0, 1)); s_ = w[0][0] + w[0][1] * .3   # all of it over this square, so that it can't run into what the next square puts up
        UP = V((0, 0, 1))
        if r.random() < OFTEN.get(kind, 0) and kind in SCENES and not any((V((w[0][0].x, w[0][0].y, z0)) - b).length < APART for _, b in got.get("scenes", [])):
            C, n, f = r.choice(w); t = UP.cross(n); m = V((C.x, C.y, z0)) + n * .56; h = [R.under(m + t * a + n * b) for a in (-.45, 0, .45) for b in (-.36, 0, .40)]
            if mine(m, .6) and all(e and e[1].z > .995 and R.mat[e[2]] is not None and R.dry(e[0]) for e in h) and max(e[0].z for e in h) - min(e[0].z for e in h) < .02 and all(R.T.ray_cast(m + V((0, 0, .25)), d, .52)[0] is None for d in (t, -t, n)) and R.free(m, .62):
                pool = OWN.get(where, SCENES[kind]) if kind == "street" or where == "Theatre" else SCENES[kind]; at_ = got.setdefault("scenes", []); far = [q for q in pool if not any(q == a and (m - b).length < 24 for a, b in at_)] or pool; q = r.choice(far); at_.append((q, m)); z = max(e[0].z for e in h) - .002; MAKE[q](p, T_((m.x, m.y, z)) @ R_(math.atan2(n.y, n.x) - pi / 2, 4, "Z"), r); got[q] = got.get(q, 0) + 1
        if r.random() < HOARD.get(kind, 0):
            pool = NA.BILLS if where == "Theatre" else NA.ADS; done = False
            for _ in range(5):  # a bare stretch of wall that wide isn't easy to find: try a little to each side, and smaller
                C, n, f = r.choice(w); many = r.choice((1, 2, 2, 3)); side = UP.cross(n) * r.uniform(-1., 1.)
                for many in range(many, 0, -1):
                    tall = r.uniform(1.6, 2.1); wide = many * (tall * .667 + .06) + .22; q = V((C.x, C.y, z0 + tall / 2 + r.uniform(.6, .95))) + side; out = R.flat(q, n, wide, tall + .28, .045, .9)
                    if out is not None and mine(q, wide * .5) and R.free(q, wide * .5): hoarding(p, q + n * out, n, r.sample(pool, many), r, tall); got["hoardings"] = got.get("hoardings", 0) + 1; got.setdefault("boards", []).append((n, q)); done = True; break
                if done: break
        if r.random() < HANG.get(kind, 0) and where not in ("Gaol", "Infirmary", "Gardens"):
            C, n, f = r.choice(w); q = V((C.x, C.y, z0 + r.uniform(3.1, 3.7))); e = R.wall(q + n * .5, -n, .9)
            if e and mine(q, .5) and R.flat(e[0], n, .12, .4, .05) is not None and all(R.T.ray_cast(e[0] + V((0, 0, z)) + n * .06, n, 1.4)[0] is None for z in (.05, -.3, -.65)) and not any((q - b).length < 11 for a, b in got.setdefault("hung", [])): got["hung"].append((n, q)); trade(p, e[0], n, r.choice(TRADES), r); got["signs"] = got.get("signs", 0) + 1
    k.small, k.left_, k.scenes, k.hoarding, k.trade = small, left, MAKE, hoarding, trade
