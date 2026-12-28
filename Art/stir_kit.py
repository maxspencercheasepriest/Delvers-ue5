"""What moves by itself, and what it comes from: moths, dust, spores, drops, steam, the puddles under a leak and the split pipe. The flying things are only tiny squares with a number
each, in the whole part of their place on the picture: Content/Python/stir.py has the sums that spread them out and move them. The specks numbered -1 say how much room it all takes up."""
import math, os, sys
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Content", "Python"))
import stir


def add(k):
    piece = k.piece
    def specks(p, mat, many, lo, hi):
        for i in range(many): x = (i % 50) * .003; p._add([(x, 0, 0), (x + .002, 0, 0), (x + .002, 0, .002), (x, 0, .002)], mat, 1, False, [(i + .1, .1), (i + .9, .1), (i + .9, .9), (i + .1, .9)])
        for x, y, z in (lo, hi): p._add([(x, y, z), (x + .002, y, z), (x + .002, y, z + .002), (x, y, z + .002)], mat, 1, False, [(-.9, .1), (-.1, .1), (-.1, .9), (-.9, .9)])
    @piece
    def Fx_Moths(p): r = (stir.MOTHS["NEAR"] + stir.MOTHS["WIDE"] + 40) / 100; specks(p, "FxMoth", stir.MOTHS["MANY"] * 2, (-r, -r, -.25), (r, r, .25))
    @piece
    def Fx_Motes(p): specks(p, "FxMote", stir.MOTES["MANY"], (-900, -900, -120), (900, 900, 120))  # it goes wherever you go, so it is as big as the whole map
    @piece
    def Fx_Spores(p): r = (stir.SPORES["AROUND"] + stir.SPORES["SWAY"]) / 100; specks(p, "FxSpore", stir.SPORES["MANY"], (-r, -r, 0), (r, r, (stir.SPORES["RISE"] + 90) / 100))
    @piece
    def Fx_Leak(p): specks(p, "FxLeak", stir.DROPS["BEADS"] + 1, (-.4, -.4, 0), (.4, .4, stir.ROOF / 100))
    @piece
    def Fx_Jet(p): r = (stir.JET["FAR"] + stir.JET["SIZE1"]) / 100; specks(p, "FxJet", stir.JET["MANY"], (-.6, -.9, -.5), (r, .9, 1.3))
    @piece
    def Leak_Puddle(p):
        """The wet under a leak, about a metre across. How deep it is, is in its brightness: nothing at the edge."""
        n, m = 40, 7; wob = [.42 + .10 * math.sin(2 * math.pi * i / n * 2 + 1) + .07 * math.sin(2 * math.pi * i / n * 5 + 2) + .035 * math.sin(2 * math.pi * i / n * 9) for i in range(n)]; at = lambda i, j: (wob[i % n] * math.cos(2 * math.pi * i / n) * j / m, wob[i % n] * math.sin(2 * math.pi * i / n) * j / m, .008); deep = lambda j: (1 - (j / m) ** 2) ** .8
        for i in range(n):
            for j in range(m):
                q, s = [at(i, j), at(i, j + 1), at(i + 1, j + 1), at(i + 1, j)], [deep(j), deep(j + 1), deep(j + 1), deep(j)]
                if j == 0: q, s = q[:3], s[:3]
                p.face(q, "FxPuddle", s, True, uv=[(x, y) for x, y, _ in q], both=False)
    @piece
    def Leak_Pipe(p):
        """A steam pipe up a wall, split at a joint. The wall is at y = 0 and it stands out towards -y."""
        x, y, z = stir.SPLIT[0] / 100, -stir.SPLIT[1] / 100, stir.SPLIT[2] / 100; r = .055
        p.tube([(0, y, 0), (0, y, z - .02)], r, "Iron", 14, .8); p.tube([(0, y, z + .02), (0, y, 2.30), (0, y + .02, 2.38), (0, y + .06, 2.44), (0, .02, 2.45)], r, "Iron", 14, .8)
        for h, lean in ((z - .035, 0), (z + .04, 5)):   # the two halves of the joint, sprung apart on one side
            q = math.radians(lean); c = k.V((0, y, h)); d = k.V((-math.sin(q), 0, math.cos(q))) * .018; p.tube([c - d, c + d], .105, "Iron", 16, .95)
            for i in range(6): a = i * math.pi / 3 + .3; o = k.V((math.cos(a) * .085, math.sin(a) * .085, math.cos(a) * .085 * math.sin(q))); p.tube([c + o - d * 1.9, c + o + d * 1.9], .011, "Iron", 6, .7)
        p.tube([(0, y, 0), (0, y, .05)], .10, "Iron", 16, .8)
        for h in (.55, 2.0): p.box((0, y / 2 + .01, h), (.05, -y - .02, .03), "Iron", bev=.004); p.tube([(0, y, h - .03), (0, y, h + .03)], .068, "Iron", 14, .7); p.box((0, -.008, h), (.16, .016, .10), "Iron", bev=.004)
        w = .92; p.tube([(0, y, w - .07), (0, y, w + .07)], .078, "Brass", 14, .7); p.tube([(0, y, w), (0, y - .15, w)], .016, "Iron", 8); ring = [(.085 * math.cos(a * math.pi / 8), y - .15, w + .085 * math.sin(a * math.pi / 8)) for a in range(17)]; p.tube(ring, .011, "Iron", 7, 1., cap=False); [p.beam((0, y - .15, w), ring[i], .012, "Iron", bev=.002) for i in (0, 5, 11)]
