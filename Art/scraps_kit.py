"""Loose paper on the ground: no two sheets alike. What is printed on it comes off one sheet (scraps_art.py); its shape is made here: flat, torn, folded over, creased, rolled into a ball, or trodden to pulp.
litter_kit.py drops it over the whole map, and the districts' own heaps call k.scrap too.
  LEFT: what kind of paper a place has. k.scrap(p, M, r, place) lays one piece at M; k.scraps(p, M, r, place) a few that belong together."""
import math
from mathutils import Matrix, Vector as V
from mathutils.noise import noise as N
import scraps_art as SA
pi, sin, cos = math.pi, math.sin, math.cos
PLAIN = ["cream", "white", "grey", "brown", "blue", "pink", "tea", "burnt"]                    # what the back of a sheet looks like, too
NEWS, LETTERS, BILLS = ["news_0", "news_1", "news_2", "column"], ["letter_0", "letter_1", "letter_2", "letter_3", "lined"], ["bill_0", "bill_1", "bill_2", "bill_3"]
POST, SEEN, TICKETS = ["envelope_0", "envelope_1", "envelope_2"], ["photo_0", "photo_1", "photo_2"], [f"ticket_{i}" for i in range(8)]
LEFT = {"street": NEWS * 2 + BILLS * 2 + ["wrapping", "wrapping", "receipt", "pulp", "pulp"] + LETTERS[:2] + POST[:1] + TICKETS[:3] + PLAIN, "square": NEWS + BILLS * 2 + ["wrapping", "receipt"] + TICKETS[3:] + PLAIN[:6],
        "house": LETTERS * 2 + POST * 2 + SEEN + ["wallpaper"] * 4 + ["book", "drawing", "sums", "receipt", "card_0", "card_1"] + PLAIN + NEWS[:2], "ward": ["form"] * 6 + LETTERS[1:3] + ["telegram", "lined", "white", "white", "cream", "pink"] + POST[:1],
        "park": BILLS + ["wrapping", "wrapping", "ticket_6", "ticket_6", "programme", "drawing", "pulp"] + NEWS[:2] + PLAIN[:4], "glass": ["lined", "sums", "ticket_6", "pulp", "tea"], "church": ["music"] * 5 + ["book"] * 3 + ["bill_3", "letter_1", "cream", "tea", "burnt"],
        "works": ["ledger"] * 3 + ["sums", "sums", "wrapping", "receipt", "pulp", "brown", "burnt"] + NEWS[:2], "mine": ["sums", "lined", "wrapping", "pulp", "burnt", "letter_0"], "sewer": ["pulp"] * 5 + ["tea", "burnt", "letter_3", "column"],
        "station": TICKETS[:3] * 3 + NEWS * 2 + ["map", "map", "wrapping", "telegram", "receipt"] + POST + PLAIN[:5], "line": ["pulp", "pulp", "column", "ticket_0", "ticket_2", "burnt"], "cave": ["pulp", "burnt", "letter_3"],
        "theatre": ["programme"] * 6 + ["ticket_1"] * 5 + ["ticket_3", "music", "music", "card_0", "card_1", "bill_1", "wrapping"] + PLAIN[:6], "exchange": ["ledger"] * 5 + ["telegram"] * 4 + ["receipt", "sums", "news_1", "column", "letter_2"] + PLAIN[:5], "gaol": ["form"] * 2 + LETTERS + ["card_0", "card_1", "photo_0", "sums", "ledger", "grey", "brown", "pulp"], "docks": ["ledger", "ledger", "receipt", "telegram", "map", "wrapping", "wrapping", "wrapping", "pulp"] + NEWS[:2] + POST[:2] + PLAIN}
SMALL = ("ticket", "card", "photo")                                                             # stiff: they aren't torn or crumpled
KIN = [NEWS, LETTERS + POST, ["music", "book"], ["ledger", "receipt", "sums"], ["form", "white"], ["card_0", "card_1"], ["programme", "ticket_1"]]   # what is dropped together


def add(k):
    """k: the kit module, before litter_kit is added to it."""
    def cut(q, at, turn, r):
        """What is left of a sheet (its outline, each corner 0 to 1 both ways) once it is torn along a line, with a ragged edge."""
        d = V((cos(turn), sin(turn))); side = [(V(e) - at).dot(d) for e in q]; new = []; ends = []
        for (a, s), (b, t) in zip(zip(q, side), zip(q[1:] + q[:1], side[1:] + side[:1])):
            if s <= 0: new.append(a)
            if s * t < 0: e = V(a).lerp(V(b), s / (s - t)); ends.append(len(new)); new.append((e.x, e.y))
        if len(ends) != 2 or len(new) < 4: return q
        i = ends[0] if s_next(ends, len(new)) else ends[1]; a, b = V(new[i]), V(new[(i + 1) % len(new)]); rag = []
        for j in range(1, r.randint(4, 6)): t = j / 6 + r.uniform(-.05, .05); e = a.lerp(b, min(.95, t)) + d * r.uniform(-.055, .03); rag.append((min(1, max(0, e.x)), min(1, max(0, e.y))))
        return new[:i + 1] + rag + new[i + 1:]
    def s_next(ends, n): return ends[1] == ends[0] + 1                                          # the torn edge runs from one cut to the next
    def scrap(p, M, r, place="street", cell=None, shape=None):
        """One piece of paper, lying at M."""
        cell = cell or r.choice(LEFT[place]); x, y, w, h, wide, tall = SA.CELLS[cell]; stiff = cell.startswith(SMALL); uv = lambda a, b: ((x + 2 + a * (w - 4)) / SA.S, 1 - (y + 2 + (1 - b) * (h - 4)) / SA.S)
        shape = shape or ("flat" if stiff else "trodden" if cell == "pulp" else r.choices(("flat", "torn", "bit", "folded", "creased", "ball"), (24, 24, 20, 12, 13, 7))[0]); back = SA.CELLS[cell if cell in PLAIN or cell == "pulp" else r.choice(PLAIN[:3])]
        if cell in PLAIN: s = r.uniform(.55, 1.15); wide, tall = wide * s, tall * s * r.uniform(.6, 1.2)
        s = r.uniform(.62, 1.08) * (.55 if r.random() < .22 else 1)                             # some of it has lain in the wet
        if not stiff and r.random() < .3:                                                       # face down: you see the back of it
            x, y, w, h = back[:4]
        at = lambda a, b, z=0.: M @ V(((a - .5) * wide, (b - .5) * tall, .002 + z))
        put = lambda q, *a: p.face([at(*e) for e in q], "Scraps", s * r.uniform(.94, 1.04), True, [uv(*e[:2]) for e in q], both=False)
        if shape == "ball":
            R = min(.055, math.sqrt(wide * tall) * .17) * r.uniform(.7, 1.1); seed = r.uniform(0, 99); n, m = 7, 4; g = []
            for j in range(m + 1):
                t = pi * j / m; g.append([])
                for i in range(n): a = 2 * pi * (i + .5 * (j % 2)) / n; e = V((sin(t) * cos(a), sin(t) * sin(a), -cos(t))); g[-1].append(M @ (V((0, 0, R * .72)) + e * R * (1 + .75 * N(e * 1.9 + V((seed, 0, 0))))))
            mid = M @ V((0, 0, R * .72))
            for j in range(m):
                for i in range(n):
                    e = (i + 1) % n; o = j % 2; a, b, c, d = g[j][i], g[j][e], g[j + 1][i], g[j + 1][e]; u = r.uniform(0, .7), r.uniform(0, .7)
                    for f in (((a, b, d), (a, d, c)) if o else ((a, b, c), (b, d, c))):
                        if (f[1] - f[0]).cross(f[2] - f[0]).length > 1e-7: p.face(f, "Scraps", s * r.uniform(.75, 1.1), False, [uv(u[0], u[1]), uv(u[0] + .28, u[1]), uv(u[0] + .14, u[1] + .26)], out=mid)
            return
        if shape == "folded":                                                                   # doubled over, the back of it showing, not quite shut
            f = r.uniform(.3, .62); lift, skew = r.uniform(.008, .035), r.uniform(-.08, .08); put([(0, 0), (1, 0), (1, f + skew, .002), (0, f - skew, .002)]); bx, by, bw, bh = back[:4]; far = min(1 - f, f * .96)
            q = [(0, f - skew, .003), (1, f + skew, .003), (1 - skew * .4, f + skew - far, lift), (-skew * .4, f - skew - far, lift * r.uniform(.3, 1))]
            p.face([at(*e) for e in q][::-1], "Scraps", s * r.uniform(.85, 1.), True, [((bx + 2 + min(1, max(0, a)) * (bw - 4)) / SA.S, 1 - (by + 2 + b * (bh - 4)) / SA.S) for a, b in ((0, 0), (1, 0), (1, .9), (0, .9))][::-1], both=True); return
        if shape == "creased":                                                                  # screwed up once and opened out again
            n = 4; high = r.uniform(.012, .03); g = [[(i / n + r.uniform(-.06, .06) * (0 < i < n), j / n + r.uniform(-.06, .06) * (0 < j < n), high * r.random() ** 1.5) for i in range(n + 1)] for j in range(n + 1)]; wide *= .88; tall *= .88
            for j in range(n):
                for i in range(n): a, b, c, d = g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]; [p.face([at(*e) for e in f], "Scraps", s * r.uniform(.84, 1.06), False, [uv(*e[:2]) for e in f], both=False) for f in (((a, b, c), (a, c, d)) if r.random() < .5 else ((a, b, d), (b, c, d)))]
            return
        q = [(0., 0.), (1., 0.), (1., 1.), (0., 1.)]
        for _ in range({"flat": 0, "torn": 1, "bit": 3, "trodden": 2}[shape]): t = r.uniform(0, 2 * pi); off = r.uniform(.02, .3) if shape != "bit" else r.uniform(-.02, .2); q = cut(q, V((.5 + cos(t) * off, .5 + sin(t) * off)), t, r)
        if stiff: put([(a, b, .001) for a, b in q]); return
        ring = []
        for a, b in zip(q, q[1:] + q[:1]):
            ring.append(a)
            if math.dist(a, b) > .5: ring.append(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))
        c = (sum(a for a, _ in ring) / len(ring), sum(b for _, b in ring) / len(ring)); lift = 0 if shape == "trodden" else min(.03, wide * .09); t = r.uniform(0, 2 * pi)
        up = [max(0, ((a - .5) * cos(t) + (b - .5) * sin(t)) * 1.7) ** 2 * lift + r.uniform(0, .003) for a, b in ring]   # one side of it lifts
        for i in range(len(ring)): j = (i + 1) % len(ring); p.face([at(*ring[i], up[i]), at(*ring[j], up[j]), at(*c, .001)], "Scraps", s, True, [uv(*ring[i]), uv(*ring[j]), uv(*c)], both=max(up[i], up[j]) > .012)
    def scraps(p, M, r, place="street", many=None):
        """A few that fell together: the sheets of one newspaper, a bundle of letters, a hand of cards."""
        first = r.choice(LEFT[place]); kin = next((q for q in KIN if first in q), None) if r.random() < .75 else None; q = V((0, 0, 0)); a = r.uniform(0, 2 * pi)
        for i in range(many or r.choice((1, 1, 1, 2, 2, 3, 5))):
            scrap(p, M @ Matrix.Translation(q) @ Matrix.Rotation(a + r.gauss(0, .5), 4, "Z"), r, place, r.choice(kin) if kin and i else first if not i else None); q = V((r.gauss(0, .2), r.gauss(0, .2), .0016 * (i + 1)))
    k.scrap, k.scraps = scrap, scraps
    k.loose = lambda p, x, y, r, place, a=None, z=.004, **q: scrap(p, Matrix.Translation((x, y, z)) @ Matrix.Rotation(r.uniform(0, 2 * pi) if a is None else a, 4, "Z"), r, place, **q)

    # ---------------------------------------------------------------- heaps of it, put down by hand all over the city as "Papers": six of them, and kit.vary picks one for each place
    def heap(place, sheets, wide, kin=None):
        def make(p):
            r = p.rnd
            for i in range(sheets): a, d = r.uniform(0, 2 * pi), abs(r.gauss(0, wide)); k.loose(p, cos(a) * d * 1.3, sin(a) * d * .8, r, place, z=.004 + i * .0009, cell=r.choice(kin) if kin and r.random() < .8 else None)
        return make
    for n, q, doc in (("Papers", ("house", 9, .30, LETTERS + POST), "A bundle of letters somebody dropped."), ("Papers_B", ("street", 6, .42, NEWS), "A newspaper come apart."), ("Papers_C", ("docks", 11, .24, ["ledger", "receipt", "sums"]), "An account book with its back broken."),
                      ("Papers_D", ("street", 13, .5), "What the wind left: bits of everything."), ("Papers_E", ("house", 4, .3), "Hardly anything."), ("Papers_F", ("ward", 7, .36), "Forms nobody filed.")): k.K[n] = heap(*q); k.K[n].__doc__ = doc
