"""What Victorian builders could not leave off: hoods and pediments over windows, consoles, friezes, parapets, iron cresting, chimney stacks, bay windows, balconies, fire escapes, doorcases, grilles.
Each is a model of its own that is fixed on to a plain front from kit.py, with the same origin as the piece it goes on: bottom centre of a 4 m bay, facing -Y. ornaments.py says what goes where.
Names of the parts on a roof begin with Roof_, Cornice_ or Chimney_, so that they sink with the roof they stand on."""
import math
from math import sin, cos, pi



def add(k):
    piece, V = k.piece, k.V

    # ---------------------------------------------------------------- shapes
    def cut(p, pts, y0, y1, mat="Stone", shade=1., back=False):
        """A flat shape of (x, z) points, counted round either way, given thickness from y0 (its front) to y1."""
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])); pts = pts if area > 0 else pts[::-1]; pts = [q for i, q in enumerate(pts) if math.dist(q, pts[i - 1]) > 1e-6]; m = (sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts))
        way = [(lambda L: ((d - b) / L, (a - c) / L))(math.hypot(c - a, d - b)) for (a, b), (c, d) in zip(pts, pts[1:] + pts[:1])]; e = min(.012, abs(y1 - y0) * .3, min(math.dist(a, b) for a, b in zip(pts, pts[1:] + pts[:1])) * .3); e = e if e > .002 else 0.; s = 1 if y1 > y0 else -1
        def inner(i): u, v = way[i - 1], way[i]; t = e / max(.5, 1 + u[0] * v[0] + u[1] * v[1]); return (pts[i][0] - (u[0] + v[0]) * t, pts[i][1] - (u[1] + v[1]) * t)
        rim = [inner(i) for i in range(len(pts))]     # its front edge is cut back
        p.face([(x, y0, z) for x, z in rim], mat, shade, out=(m[0], y1 + 9 * s, m[1]), both=False)
        if back: p.face([(x, y1, z) for x, z in pts], mat, shade * .8, out=(m[0], y0 - 9 * s, m[1]), both=False)
        for i, (nx, nz) in enumerate(way):
            j = (i + 1) % len(pts); (a, b), (c, d) = pts[i], pts[j]; y = y0 + e * s; p.face([(a, y, b), (c, y, d), (c, y1, d), (a, y1, b)], mat, shade * .92, out=((a + c) / 2 - nx, (y0 + y1) / 2, (b + d) / 2 - nz), both=False)
            if e: n0 = len(p.f); p.face([(rim[i][0], y0, rim[i][1]), (rim[j][0], y0, rim[j][1]), (c, y, d), (a, y, b)], mat, shade, out=((a + c) / 2 - nx, y0 + s, (b + d) / 2 - nz), both=False); p.light(n0, [V((0, -s, 0)) if abs(p.v[k].y - y0) < 1e-6 else V((nx, 0, nz)) for k in p.f[n0]])
    def worn(prof, most=.012):
        """A moulding's profile with its sharp outside corners cut back, and which way each stretch is lit at its two ends: its curves are lit as curves, its edges as edges."""
        prof = [q for i, q in enumerate(prof) if not i or math.dist(q, prof[i - 1]) > 1e-6]; way = lambda a, b: (lambda L: (-(b[1] - a[1]) / L, (b[0] - a[0]) / L))(math.dist(a, b)); out, cuts = [prof[0]], set()
        for a, b, c in zip(prof, prof[1:], prof[2:]):
            m, n = way(a, b), way(b, c); k = min(most, math.dist(a, b) * .3, math.dist(b, c) * .3)
            if m[0] * n[1] - m[1] * n[0] < 0 and m[0] * n[0] + m[1] * n[1] < .77 and k > .002:
                t = [(q[0] - b[0], q[1] - b[1]) for q in (a, c)]; cuts.add(len(out)); out += [(b[0] + x / math.hypot(x, y) * k, b[1] + y / math.hypot(x, y) * k) for x, y in t]
            else: out.append(b)
        out.append(prof[-1]); ways = [way(a, b) for a, b in zip(out, out[1:])]; lit = []
        for i, w in enumerate(ways):
            e = []
            for j in (i - 1, i + 1):
                o = ways[j] if 0 <= j < len(ways) else w
                if i in cuts: e.append(o)
                elif j in cuts or o[0] * w[0] + o[1] * w[1] < .77: e.append(w)
                else: h = math.hypot(o[0] + w[0], o[1] + w[1]); e.append(((o[0] + w[0]) / h, (o[1] + w[1]) / h))
            lit.append(e)
        return out, lit
    def dressed(p, line, z, high, joint=.007, shade=None, mat="Stone"):
        """One stone of a course, seen from above as a line of (x, y) points from wall to wall, left to right as you face it. Its long edges are eased by 7 mm and a fine joint is left round it."""
        e, r = .007, p.rnd.uniform(.82, 1.12) if shade is None else shade; n = len(line); m = V((sum(q[0] for q in line) / n, .3, 0)); lo, hi = z + joint / 2, z + high - joint / 2
        def way(a, b): d = math.dist(a, b); return ((b[1] - a[1]) / d, -(b[0] - a[0]) / d)
        ways = [way(a, b) for a, b in zip(line, line[1:])]; k = -1 if ways[len(ways) // 2][1] > 0 else 1; ways = [(k * a, k * b) for a, b in ways]
        def back(i): us = ways[max(0, i - 1):i + 1]; u = (sum(a for a, _ in us), sum(b for _, b in us)); l = max(.5, math.hypot(*u) ** 2 / len(us)) ; return line[i] if i in (0, n - 1) else (line[i][0] - u[0] * e / l, line[i][1] - u[1] * e / l)
        inn = [back(i) for i in range(n)]
        for i, (u, v) in enumerate(ways):
            a, b, c, d = line[i], line[i + 1], inn[i], inn[i + 1]; o = V(((a[0] + b[0]) / 2 - u * 9, (a[1] + b[1]) / 2 - v * 9, (lo + hi) / 2)); put = lambda f, o=o: p.face(f, mat, r, out=o, both=False)
            put([(*a, lo + e), (*b, lo + e), (*b, hi - e), (*a, hi - e)])
            if high < 3: put([(*a, hi - e), (*b, hi - e), (*d, hi), (*c, hi)], o + V((0, 0, -9))); put([(*c, lo), (*d, lo), (*b, lo + e), (*a, lo + e)], o + V((0, 0, 9)))
        if high < 3:
            for h, w in ((hi, -9), (lo, 9)): p.face([(*q, h) for q in inn], mat, r * .8, out=V((m.x, m.y, h + w)), both=False) if n == 4 else [p.face([(*inn[i], h), (*inn[i + 1], h), (*inn[j], h)], mat, r * .8, out=V((inn[i][0], inn[i][1], h + w)), both=False) for i, j in ((0, 5), (1, 5), (2, 5), (3, 5))]
    def run(p, x0, x1, prof, mat="Stone", shade=1.):
        """A moulding along X. prof: (y, z) from its foot at the wall, out and up, back to the wall."""
        prof, lit = worn(prof)
        for (a, b), ways in zip(zip(prof, prof[1:]), lit):
            if math.dist(a, b) < 1e-6: continue
            n0 = len(p.f); o = V((0, ways[0][0] + ways[1][0], ways[0][1] + ways[1][1])); p.face([(x0, *a), (x1, *a), (x1, *b), (x0, *b)], mat, shade, out=V(((x0 + x1) / 2, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) - o, both=False)
            p.light(n0, [V((0, *min(((a, ways[0]), (b, ways[1])), key=lambda e: math.dist(e[0], (p.v[i].y, p.v[i].z)))[1])) for i in p.f[n0]])
        for x, o in ((x0, x1 + 9), (x1, x0 - 9)): p.face([(x, *q) for q in prof], mat, shade * .9, out=(o, prof[0][0], prof[0][1]), both=False)
    def ogee(y, z, out, up):
        """The profile every moulding here is made of: a fillet, a cyma and another fillet, `out` deep and `up` high, against a wall at y."""
        w = [(0, 0), (.14, 0), (.14, .16), (.24, .22), (.44, .30), (.62, .46), (.74, .66), (.90, .74), (.90, .80), (1, .80), (1, 1), (0, 1)]; return [(y - a * out, z + b * up) for a, b in w]
    def console(p, x, y, z, w, out, up, mat="Stone"):
        """A scrolled bracket, its top at z, against a wall at y."""
        n = 9; line = []
        for i in range(n + 1): t = i / n; line.append((y - out * (1 - t) ** .75 * (1 - .10 * sin(t * pi * 2)) - .02, z - up * t))
        side = [(y + .02, z)] + line + [(y + .02, z - up)]
        for q in (-1, 1): X = x + q * w / 2; p.face([(X, *a) for a in side], mat, .9, out=(x - q * 9, y, z), both=False)
        for a, b in zip(line, line[1:]): p.face([(x - w / 2, *a), (x + w / 2, *a), (x + w / 2, *b), (x - w / 2, *b)], mat, 1.05, True, out=(x, y + .4, (a[1] + b[1]) / 2 + .1), both=False)
        for t, r in ((.13, .30), (.90, .20)): c = (y - out * (1 - t) ** .75 + r * up * .32, z - up * t); p.tube([(x - w / 2 - .015, c[0], c[1]), (x + w / 2 + .015, c[0], c[1])], r * up * .42, mat, 7)
        p.box((x, y - out * .5, z + .02), (w + .05, out + .05, .04), mat, bev=.008)
    def rosette(p, x, y, z, r, mat="Stone"):
        p.tube([(x, y + .01, z), (x, y - .03, z)], r, mat, 14); p.tube([(x, y - .03, z), (x, y - .055, z), (x, y - .07, z)], [r * .34, r * .30, .004], mat, 7)
        for i in range(8): a = i * pi / 4; p.box((x + cos(a) * r * .60, y - .035, z + sin(a) * r * .60), (r * .46, .035, r * .26), mat, (0, -math.degrees(a), 0), .006)
    def swag(p, x, y, z, w, d, mat="Stone"):
        """A garland hung between two knots."""
        pts = [(x - w / 2 + w * i / 10, y - .03, z - d * sin(pi * i / 10)) for i in range(11)]; p.tube(pts, [.018 + .030 * sin(pi * i / 10) for i in range(11)], mat, 7)
        for q in (-1, 1): p.tube([(x + q * w / 2, y - .03, z + .03), (x + q * w / 2, y - .03, z - d * .9)], [.034, .012], mat, 7); p.lathe((x + q * w / 2, y - .03, z), [(.0, -.02), (.045, .02), (0, .06)], mat, 7)
    def mask(p, x, y, z, s, mat="Stone"):
        """A carved face, as on a keystone."""
        cut(p, [(x - .10 * s, z + .20 * s), (x + .10 * s, z + .20 * s), (x + .12 * s, z), (x + .07 * s, z - .16 * s), (x, z - .21 * s), (x - .07 * s, z - .16 * s), (x - .12 * s, z)], y - .06 * s, y, mat); p.box((x, y - .075 * s, z - .01 * s), (.035 * s, .06 * s, .12 * s), mat, (-14, 0, 0), .008)
        p.box((x, y - .07 * s, z + .075 * s), (.19 * s, .05 * s, .035 * s), mat, bev=.01); [p.lathe((x + q * .048 * s, y - .062 * s, z + .015 * s), [(0, 0), (.02 * s, .015 * s), (0, .03 * s)], mat, 7) for q in (-1, 1)]; p.box((x, y - .066 * s, z - .10 * s), (.09 * s, .03 * s, .02 * s), "Dark", bev=.004)
        for i in range(7): a = pi * (.08 + .84 * i / 6); p.tube([(x + cos(a) * .11 * s, y - .03 * s, z + .06 * s + sin(a) * .13 * s), (x + cos(a) * .20 * s, y - .05 * s, z + .05 * s + sin(a) * .22 * s)], [.032 * s, .012 * s], mat, 6)
    def baluster(p, x, y, z, h, mat="Stone", r=.075): p.lathe((x, y, z), [(r, 0), (r, h * .08), (r * .55, h * .12), (r * .62, h * .18), (r * 1.02, h * .34), (r * .85, h * .48), (r * .45, h * .70), (r * .42, h * .80), (r * .8, h * .85), (r * .5, h * .88), (r, h * .93), (r, h)], mat, 7)
    def urn(p, x, y, z, s=1., mat="Stone"): p.lathe((x, y, z), [(.15 * s, 0), (.15 * s, .05 * s), (.06 * s, .09 * s), (.05 * s, .16 * s), (.12 * s, .22 * s), (.21 * s, .36 * s), (.22 * s, .46 * s), (.13 * s, .54 * s), (.12 * s, .60 * s), (.20 * s, .64 * s), (.20 * s, .68 * s), (.10 * s, .76 * s), (.05 * s, .84 * s), (.06 * s, .90 * s), (0, .98 * s)], mat, 12)
    def scroll(p, x, y, z, r, s=1, mat="Iron", t=.013, turns=1.35, flip=1):
        """A curl of flat iron in the X-Z plane, starting at its outside."""
        n = 13; p.tube([(x + s * r * (1 - i / n * .82) * cos(i / n * turns * 2 * pi), y, z + flip * r * (1 - i / n * .82) * sin(i / n * turns * 2 * pi)) for i in range(n + 1)], t, mat, 5)
    def ironwork(p, x0, x1, y, z0, z1, n, mat="Iron", yaw=False):
        """A cast panel: bars, scrolls between them and a row of rings under the rail. yaw: it runs along Y at x = y instead."""
        first = len(p.v); w = (x1 - x0) / n
        for z, r in ((z0, .02), (z1, .028), (z1 - .16, .012)): p.tube([(x0, 0, z), (x1, 0, z)], r, mat, 6)
        for i in range(n + 1): p.tube([(x0 + i * w, 0, z0), (x0 + i * w, 0, z1)], .013, mat, 5)
        for i in range(n):
            c = x0 + (i + .5) * w; h = z1 - .16 - z0; r = min(w * .23, h * .2); p.tube([(c + .062 * cos(a * pi / 4), 0, z1 - .08 + .062 * sin(a * pi / 4)) for a in range(9)], .009, mat, 5)
            for q in (-1, 1): scroll(p, c + q * (r + .006), 0, z0 + h * .5 + r * 1.1, r, -q, mat, .011); scroll(p, c + q * (r + .006), 0, z0 + h * .5 - r * 1.1, r, -q, mat, .011, flip=-1)
            p.tube([(c, 0, z0), (c, 0, z0 + h)], .008, mat, 5); p.lathe((c, 0, z0 + h * .5 - .035), [(0, 0), (.032, .035), (0, .07)], mat, 7)
        p.v[first:] = [V((y, q.x, q.z)) if yaw else V((q.x, q.y + y, q.z)) for q in p.v[first:]]
        if yaw: p.f[:] = [f if f[0] < first else f[::-1] for f in p.f]; [(p.uv.__setitem__(i, p.uv[i][::-1]) if p.uv[i] else None) for i, f in enumerate(p.f) if f[0] >= first]
    def grate(p, x, y, z, w, h, mat="Iron"):
        """A cast ventilation grille in its frame, with the dark behind it."""
        p.box((x, y - .004, z), (w - .04, .02, h - .04), "Dark", bev=.001)
        for q in (-1, 1): p.box((x + q * (w / 2 - .02), y - .02, z), (.045, .05, h), mat, bev=.008); p.box((x, y - .02, z + q * (h / 2 - .02)), (w, .05, .045), mat, bev=.008)
        n = max(3, round(w / .085)); [p.box((x - w / 2 + w * i / n, y - .018, z), (.018, .02, h - .05), mat, bev=.004) for i in range(1, n)]; m = max(1, round(h / .16)); [p.box((x, y - .022, z - h / 2 + h * i / m), (w - .05, .02, .018), mat, bev=.004) for i in range(1, m)]

    # ---------------------------------------------------------------- windows: a pair of sashes at x = -1 and 1, .95 wide, sill at .9, head at 2.8, plain lintel up to 3.16
    def sill(p, x, w, z, deep=.30):
        run(p, x - w / 2, x + w / 2, ogee(.02, z - .15, deep, .15)); [console(p, x + q * (w / 2 - .16), .02, z - .16, .13, deep * .72, .26) for q in (-1, 1)]
    def surround(p, x, half, z0, z1, wide=.17): [p.box((x + q * (half + wide / 2), -.035, (z0 + z1) / 2), (wide, .13, z1 - z0), "Stone", bev=.018, shade=1) for q in (-1, 1)]; [p.box((x + q * (half + .02), -.075, (z0 + z1) / 2), (.045, .10, z1 - z0), "Stone", bev=.014, shade=1.08) for q in (-1, 1)]
    @piece
    def Or_Sash_Pediment(p):
        """Pediments on consoles."""
        for x in (-1, 1):
            surround(p, x, .475, .92, 2.8); sill(p, x, 1.44, .90); [console(p, x + q * .66, 0, 3.16, .15, .28, .46) for q in (-1, 1)]; run(p, x - .80, x + .80, ogee(.02, 3.16, .36, .13))
            cut(p, [(x - .74, 3.29), (x + .74, 3.29), (x, 3.62)], -.14, .02, shade=.85)
            for q in (-1, 1): p.beam((x + q * .84, -.16, 3.305), (x - q * .02, -.16, 3.70), .42, "Stone", .10, bev=.02, shade=1.05)
            rosette(p, x, -.14, 3.41, .085)
    @piece
    def Or_Sash_Segment(p):
        """Curved hoods with a face on the keystone, and a garland under each sill."""
        for x in (-1, 1):
            surround(p, x, .475, .92, 2.8); sill(p, x, 1.44, .90); [console(p, x + q * .66, 0, 3.12, .15, .28, .40) for q in (-1, 1)]; run(p, x - .80, x + .80, ogee(.02, 3.12, .34, .10)); n = 9; R, up = 1.12, .36; A = math.asin(.80 / R); c = 3.22 + up - R; arc = [(x + R * sin(-A + 2 * A * i / n), c + R * cos(-A + 2 * A * i / n)) for i in range(n + 1)]
            cut(p, [(x - .74, 3.22)] + [(a, z - .04) for a, z in arc] + [(x + .74, 3.22)], -.12, .02, shade=.85)
            for u, v in zip(arc, arc[1:]): p.beam((u[0], -.15, u[1]), (v[0], -.15, v[1]), .40, "Stone", .10, bev=.018, shade=1.05)
            mask(p, x, -.13, 3.37, .62); p.box((x, -.01, .42), (1.02, .06, .46), "Stone", bev=.018, shade=.9); swag(p, x, -.04, .55, .74, .20)
    @piece
    def Or_Sash_Banded(p):
        """Two colours of stone and brick fanned over each window: the cheaper street's idea of Venice."""
        for x in (-1, 1):
            sill(p, x, 1.36, .90, .24); n = 9
            for i in range(n):
                t = (i - (n - 1) / 2) / ((n - 1) / 2); a = t * 26; key = i == n // 2; h = .52 if key else .40; w = .15; p.box((x + t * .66, -.0 - .02 * key, 3.02 + .03 * key), (w, .10 + .06 * key, h), "Stone" if i % 2 == 0 else "Brick", (0, a, 0), .008, shade=1.1 if i % 2 == 0 else .62)
            run(p, x - .90, x + .90, ogee(.02, 3.30, .20, .10)); [console(p, x + q * .82, 0, 3.30, .12, .12, .24) for q in (-1, 1)]
            for i in range(10):                                         # stones of two lengths, one on another, let into the brick beside the window
                for q in (-1, 1): w = .27 if i % 2 else .17; dressed(p, [(x + q * .475, .02), (x + q * .475, -.028), (x + q * (.475 + w), -.028), (x + q * (.475 + w), .02)][::q], .94 + i * .186, .186)
        for i in range(9): p.box((-1.78 + i * .4444, .0, .30), (.22, .06, .22), "Brick", (0, 45, 0), .01, shade=.6 if i % 2 else 1.1)
    @piece
    def Or_Sash_Balconette(p):
        """A shallow iron guard outside each window, for flower pots nobody waters."""
        Or_Sash_Pediment(p)
        for x in (-1, 1):
            p.box((x, -.24, .86), (1.62, .46, .06), "Iron", bev=.012); [console(p, x + q * .6, 0, .83, .07, .40, .34, "Iron") for q in (-1, 1)]; ironwork(p, x - .79, x + .79, -.44, .91, 1.52, 4)
            for q in (-1, 1): ironwork(p, -.44, .0, x + q * .79, .91, 1.52, 1, yaw=True); p.lathe((x + q * .79, -.44, 1.52), [(.03, 0), (.045, .03), (.02, .06), (.035, .10), (0, .16)], "Iron", 7)
    @piece
    def Or_Sash_Plain(p):
        """For the top floor, where the frieze comes down to the lintels: moulded frames, deep sills and a panel under each."""
        for x in (-1, 1): surround(p, x, .475, .92, 2.8); sill(p, x, 1.44, .90); p.box((x, -.01, .42), (1.02, .06, .46), "Stone", bev=.018, shade=.9); p.box((x, -.03, .42), (.84, .06, .30), "Stone", bev=.014, shade=.72); rosette(p, x, -.05, .42, .11); p.box((x, -.11, 2.95), (.20, .10, .34), "Stone", bev=.03)
    # one arched window: 1.5 wide, sill at .8, springing at 2.45, its plain arch out to 1.01 from the middle of the springing
    @piece
    def Or_Arch_Hood(p):
        """A hood mould on two carved stops, a face on the keystone, colonnettes, and a panel under the sill."""
        n = 18
        for i in range(n): a = pi * (i + .5) / n; p.box((cos(a) * 1.10, -.10, 2.45 + sin(a) * 1.10), (pi * 1.12 / n + .012, .26, .11), "Stone", (0, 90 - math.degrees(a), 0), .02, shade=1.05)
        for q in (-1, 1):
            console(p, q * 1.10, .0, 2.47, .17, .24, .34); p.lathe((q * .98, -.13, .86), [(.095, 0), (.095, .06), (.07, .10), (.055, .13), (.05, 1.28), (.07, 1.32), (.055, 1.35), (.10, 1.48), (.10, 1.53)], "Stone", 10); run(p, *sorted((q * 1.22, q * 2.0)), ogee(.02, 2.36, .13, .15)); rosette(p, q * 1.55, .0, 3.42, .17)
        p.box((0, -.10, 3.42), (.26, .26, .50), "Stone", bev=.04); mask(p, 0, -.23, 3.44, .9); sill(p, 0, 2.3, .80, .34); p.box((0, -.0, .33), (1.7, .07, .44), "Stone", bev=.02, shade=.9); swag(p, -.40, -.035, .46, .70, .2); swag(p, .40, -.035, .46, .70, .2)
    @piece
    def Or_Arch_Banded(p):
        """The arch in two colours, and bands of the same running on across the wall."""
        n = 17
        for i in range(n): a = pi * (i + .5) / n; p.box((cos(a) * 1.18, -.03, 2.45 + sin(a) * 1.18), (pi * 1.2 / n - .008, .13, .32), "Stone" if i % 2 == 0 else "Brick", (0, 90 - math.degrees(a), 0), .016, shade=1.1 if i % 2 == 0 else .6)
        for i in range(n): a = pi * (i + .5) / n; p.box((cos(a) * 1.38, -.06, 2.45 + sin(a) * 1.38), (pi * 1.4 / n + .01, .18, .08), "Stone", (0, 90 - math.degrees(a), 0), .014, shade=1.05)
        for q in (-1, 1):
            [p.box((q * 1.52, -.0, z), (.96, .05, .13), "Stone", bev=.012, shade=1) for z in (1.0, 1.55, 2.10)]; p.box((q * 1.36, -.08, 2.40), (.36, .22, .16), "Stone", bev=.03)
        p.box((0, -.10, 3.66), (.26, .24, .46), "Stone", bev=.04); sill(p, 0, 2.2, .80, .28)

    # ---------------------------------------------------------------- bay windows, for floors with no room behind them
    def oriel(p, lit):
        """A bay window of three sides, hung on the wall from corbels: 2.7 m wide, .85 m out."""
        A, B, D = 1.42, .82, -.86; ring = lambda e: [(-A - e, .02), (-B - e * .6, D - e), (B + e * .6, D - e), (A + e, .02)]
        def tier(z0, z1, e0, e1, mat, shade=1.):
            a, b = ring(e0), ring(e1)
            for i in range(3): p.face([(*a[i], z0), (*a[i + 1], z0), (*b[i + 1], z1), (*b[i], z1)], mat, shade, out=(0, 1, (z0 + z1) / 2), both=False)
        def lid(z, e, up, mat="Stone"): q = ring(e); p.face([(*c, z) for c in q], mat, .9, out=(0, -.3, z - up), both=False)
        def band(z0, z1, e0, e1, mat="Stone", shade=1., c=.014):
            """A tier with a lid above and below, its edges cut back."""
            lid(z0, e0 - c, -1, mat); lid(z1, e1 - c, 1, mat); tier(z0 + c, z1 - c, e0, e1, mat, shade)
            for za, zb, ea, eb, up in ((z0, z0 + c, e0 - c, e0, -1), (z1 - c, z1, e1, e1 - c, 1)):
                n0 = len(p.f); tier(za, zb, ea, eb, mat, shade)
                for i, f in enumerate(range(n0, len(p.f))): q = ring(0); n = V((q[i + 1][1] - q[i][1], q[i][0] - q[i + 1][0], 0)).normalized(); p.light(f, [V((0, 0, up)) if abs(p.v[k].z - (z0 if up < 0 else z1)) < 1e-6 else n for k in p.f[f]])
        for z0, z1, e0, e1 in ((-.62, -.42, -.78, -.52), (-.42, -.22, -.44, -.28), (-.22, -.02, -.22, -.08), (-.02, .16, .05, .05)): band(z0, z1, e0, e1, "Stone", .95)
        p.lathe((0, -.10, -1.0), [(0, 0), (.09, .08), (.06, .16), (.15, .30), (.17, .40)], "Stone", 12); tier(.16, .92, -.03, -.03, "Panel", .9); band(.92, 1.02, .06, .06)
        q = ring(-.10); g = p.rnd.uniform(.5, .9)
        for i in range(3):
            e = [(*q[i], 1.02), (*q[i + 1], 1.02), (*q[i + 1], 3.02), (*q[i], 3.02)]
            if lit: u = (V(e[1]) - V(e[0])).normalized(); L = (V(e[1]) - V(e[0])).length; p.pane(e, (-L / 2, L / 2, 1.02, 3.02), lambda k: ((V(k) - (V(e[0]) + V(e[1])) / 2).dot(u), k[2]), False)
            else: p.face(e, "Glass", .9, out=(0, 1, 2), both=False)
        f = ring(-.045)
        for i in range(3):
            a, b = V((*f[i], 0)), V((*f[i + 1], 0)); n = 4 if i == 1 else 2; at = lambda t, z: a.lerp(b, t) + V((0, 0, z))
            for j in range(n + 1): w = .13 if j in (0, n) else .075 if j == n / 2 else .04; p.beam(at(j / n, 1.02), at(j / n, 3.04), w, "Panel" if w > .1 else "Planks", w, bev=.01, shade=.8)
            for z, w in ((1.06, .09), (2.02, .06), (2.52, .035), (3.0, .09)): p.beam(at(0, z), at(1, z), w, "Planks", w, bev=.008, shade=.8)
        for c in f[1:3]: p.lathe((c[0], c[1] - .03, .18), [(.09, 0), (.09, .08), (.05, .14), (.05, 2.62), (.07, 2.68), (.11, 2.82), (.11, 2.86)], "Planks", 9, .8)
        for z0, z1, e0, e1 in ((3.04, 3.24, -.02, -.02), (3.24, 3.34, .05, .10), (3.34, 3.44, .16, .16)): band(z0, z1, e0, e1, "Panel" if z0 < 3.1 else "Stone")
        for i in range(11): p.box((-.75 + i * .15, D - .07, 3.29), (.07, .08, .07), "Stone", bev=.01)
    @piece
    def Or_Oriel(p): oriel(p, False)
    @piece
    def Or_OrielLit(p): oriel(p, True)
    @piece
    def Or_OrielRoof(p):
        """The lead cap over the topmost bay window; z = 0 is the floor above it."""
        A, B, D = 1.42, .82, -.86; ring = lambda e, h: [(-(A + .16) * e, .02, h), (-(B + .10) * e, (D - .16) * e, h), ((B + .10) * e, (D - .16) * e, h), ((A + .16) * e, .02, h)]; n = 6; T = [ring(cos(i / n * pi / 2) ** .8 * .98 + .02, -.56 + .62 * sin(i / n * pi / 2)) for i in range(n + 1)]
        for a, b in zip(T, T[1:]): [p.face([a[i], a[i + 1], b[i + 1], b[i]], "Iron", .7, out=(0, .6, -1), both=False) for i in range(3)]
        [p.lathe((x, y, -.56), [(.05, 0), (.03, .05), (.06, .13), (0, .24)], "Iron", 8) for x, y in ((-.88, -.96), (.88, -.96))]; p.lathe((0, -.10, .02), [(.07, 0), (.03, .06), (.05, .14), (.015, .22), (0, .46)], "Iron", 8)

    # ---------------------------------------------------------------- iron
    @piece
    def Or_Balcony(p):
        """A cast-iron balcony the width of the bay. z = 0 is the floor it belongs to."""
        p.box((0, -.55, .02), (3.72, 1.10, .07), "Plate", bev=.006, shade=1); run(p, -1.88, 1.88, [(-1.06, -.12), (-1.13, -.12), (-1.13, -.06), (-1.17, -.02), (-1.17, .06), (-1.06, .06)], "Iron"); ironwork(p, -1.84, 1.84, -1.10, .10, 1.04, 7)
        for q in (-1, 1): ironwork(p, -1.10, .0, q * 1.84, .10, 1.04, 2, yaw=True); p.lathe((q * 1.84, -1.10, .05), [(.045, 0), (.045, .9), (.06, 1.0), (.03, 1.04), (.06, 1.10), (.05, 1.16), (0, 1.24)], "Iron", 9)
        for x in (-1.5, -.5, .5, 1.5):
            console(p, x, .0, -.02, .08, .98, .72, "Iron")
        for i in range(24): x = -1.78 + i * 3.56 / 23; p.lathe((x, -1.13, -.24), [(0, 0), (.028, .04), (.012, .09), (.03, .12)], "Iron", 5)
    def landing(p, open_=None):
        """One landing of a fire escape, floor at z = 0: slats to stand on, a rail round it, brackets under. The way up goes through a gap in the middle of nothing: it leaves along the front."""
        for i in range(9): p.box((0, -.10 - i * .12, .0), (3.7, .085, .03), "Iron", bev=.004)
        for x in (-1.82, 0, 1.82): p.box((x, -.58, -.05), (.06, 1.12, .08), "Iron", bev=.006); p.beam((x, -1.08, -.08), (x, .02, -.92), .05, "Iron", bev=.005); p.box((x, -.01, -.50), (.12, .05, .96), "Iron", bev=.006)
        for q in (-1, 1): [p.beam((q * 1.82, .0, z), (q * 1.82, -1.12, z), .035, "Iron", bev=.004) for z in (.55, 1.02)]; p.box((q * 1.82, -1.12, .5), (.05, .05, 1.08), "Iron", bev=.005); p.box((q * 1.82, -.56, .5), (.03, .03, 1.04), "Iron", bev=.004)
        [p.beam((-1.82, -1.12, z), (1.82, -1.12, z), .035, "Iron", bev=.004) for z in (.55, 1.02)]; [p.box((-1.82 + i * .455, -1.12, .5), (.022, .022, 1.04), "Iron", bev=.003) for i in range(1, 8)]
    @piece
    def Or_Escape(p):
        """A storey of fire escape: a landing, and a steep iron stair up to the next one, 4 m higher."""
        landing(p); a, b = -1.35, 1.05
        for y in (-.86, -.36): p.beam((a, y, .02), (b, y, 4.0), .035, "Iron", .15, bev=.004); p.beam((a - .05, y, .95), (b - .05, y, 4.93), .03, "Iron", bev=.004); [p.beam((a + (b - a) * t, y, 4 * t), (a + (b - a) * t - .05, y, 4 * t + .93), .022, "Iron", bev=.003) for t in (.02, .25, .5, .75, .98)]
        for i in range(1, 15): t = i / 15; p.box((a + (b - a) * t, -.61, 4 * t), (.17, .50, .025), "Iron", bev=.003)
    @piece
    def Or_EscapeFoot(p):
        """The bottom of a fire escape: the ladder is hauled up, out of anybody's reach."""
        for x in (.95, 1.33): p.box((x, -1.19, .55), (.045, .03, 3.1), "Iron", bev=.004)
        for i in range(10): p.tube([(.95, -1.19, -.9 + i * .32), (1.33, -1.19, -.9 + i * .32)], .013, "Iron", 6)
        for z in (.1, 1.0): p.box((1.14, -1.17, z), (.56, .05, .06), "Iron", bev=.006)
        p.lathe((1.62, -1.17, .86), [(.12, 0), (.12, .32), (.04, .36), (.02, .5)], "Iron", 10); p.tube([(1.62, -1.17, 1.3), (1.62, -1.17, 1.72), (1.14, -1.17, 1.76)], .010, "Iron", 5)
    @piece
    def Or_EscapeTop(p):
        """The last landing, and a ladder bent over the edge of the roof."""
        landing(p)
        for x in (-1.0, -.6): p.tube([(x, -.72, .0), (x, -.72, 5.3), (x, -.64, 5.5), (x, -.48, 5.6), (x, -.10, 5.55), (x, .0, 5.4), (x, .0, 5.0)], .022, "Iron", 7)
        [p.tube([(-1.0, -.72, .3 * i), (-.6, -.72, .3 * i)], .013, "Iron", 6) for i in range(1, 18)]; [p.beam((x, .0, z), (x, -.72, z), .03, "Iron", bev=.004) for x in (-1.0, -.6) for z in (1.6, 3.2)]

    # ---------------------------------------------------------------- the top of the wall; z = 0 is where kit.py's Cornice begins
    @piece
    def Cornice_Frieze(p):
        """What goes under the cornice: paired consoles, panels with rosettes, dentils, and an architrave."""
        run(p, -2, 2, ogee(.02, -.80, .14, .13)); p.box((0, .0, -.38), (4, .06, .62), "Stone", bev=.004, shade=.88)
        for x in (-1.84, -1.60, -.12, .12, 1.60, 1.84): console(p, x, -.03, .0, .15, .42, .58)
        for q in (-1, 1): p.box((q * .86, -.045, -.36), (1.06, .05, .40), "Stone", bev=.018, shade=1); p.box((q * .86, -.055, -.36), (.92, .05, .27), "Stone", bev=.012, shade=.75); rosette(p, q * .86, -.08, -.36, .115); [rosette(p, q * .86 + e * .31, -.08, -.36, .06) for e in (-1, 1)]
        for i in range(26): p.box((-1.92 + i * .1536, -.09, -.045), (.085, .12, .09), "Stone", bev=.010) if not any(abs(-1.92 + i * .1536 - x) < .13 for x in (-1.84, -1.60, -.12, .12, 1.60, 1.84)) else None
    @piece
    def Cornice_Corbels(p):
        """The brick version: a table of little arches on corbels, and a course of bricks set cornerwise."""
        n = 8; w = 4 / n
        for i in range(n):
            x = -2 + w * (i + .5); arch = [(x + .17 * cos(pi * j / 8), -.44 + .17 * sin(pi * j / 8)) for j in range(9)]
            for (a, b), (c, d) in zip(arch, arch[1:]): p.face([(a, -.13, b), (a, -.13, -.18), (c, -.13, -.18), (c, -.13, d)], "Brick", .95, out=(x, 5, -.3), both=False); p.face([(a, -.13, b), (c, -.13, d), (c, .02, d), (a, .02, b)], "Brick", .6, out=((a + c) / 2 + (a - x) * 3, -.05, (b + d) / 2 + .5), both=False)
            for q in (-1, 1): X = x + q * w / 2; c = x + q * .17; p.face([(c, -.13, -.44), (X, -.13, -.44), (X, -.13, -.18), (c, -.13, -.18)], "Brick", .95, out=(x, 5, -.3), both=False)
            for h, y, z in ((.16, .13, -.52), (.13, .10, -.64), (.09, .07, -.74)): p.box((x - w / 2, -y / 2 + .01, z), (h, y + .02, .12), "Stone" if h > .15 else "Brick", bev=.012, shade=1)
        p.box((2 - .035, -.065, -.52), (.07, .15, .12), "Stone", bev=.012); p.face([(-2, -.13, -.18), (2, -.13, -.18), (2, .02, -.18), (-2, .02, -.18)], "Brick", .9, out=(0, 0, -5), both=False)
        for i in range(20): p.box((-1.9 + i * .2, -.10, -.09), (.145, .145, .10), "Brick", (0, 0, 45), .006, shade=.9 if i % 2 else 1.1)
    @piece
    def Cornice_Dentils(p):
        """The shallow one, that clears the head of an arched window."""
        run(p, -2, 2, ogee(.02, -.40, .12, .11)); p.box((0, .0, -.15), (4, .06, .30), "Stone", bev=.004, shade=.88); [p.box((-1.92 + i * .1536, -.09, -.05), (.085, .14, .10), "Stone", bev=.010) for i in range(26)]; [rosette(p, -1.5 + i, -.03, -.19, .07) for i in range(4)]
    # parapets stand on the cornice, in front of the roof. z = 0 is where the roof begins
    @piece
    def Roof_Parapet_Balusters(p):
        run(p, -2, 2, [(-.06, 0), (-.40, 0), (-.40, .10), (-.36, .13), (-.06, .13)]); run(p, -2, 2, [(-.10, .70), (-.38, .70), (-.42, .74), (-.42, .80), (-.36, .85), (-.10, .85)])
        for x in (-1.86, 1.86): p.box((x, -.23, .43), (.28, .34, .86), "Stone", bev=.02, shade=1); p.box((x, -.23, .88), (.36, .42, .09), "Stone", bev=.025, shade=1.05)
        for i in range(10): baluster(p, -1.53 + i * .34, -.23, .13, .57)
        urn(p, -1.86, -.23, .92, .85)
    @piece
    def Roof_Parapet_Pierced(p):
        """Stone pierced with rings, and a pinnacle at each end."""
        run(p, -2, 2, [(-.08, 0), (-.40, 0), (-.40, .10), (-.34, .14), (-.08, .14)]); run(p, -2, 2, [(-.10, .72), (-.36, .72), (-.41, .76), (-.41, .81), (-.24, .90), (-.10, .84)]); n = 6; w = 3.6 / n
        for i in range(n):
            x = -1.8 + w * (i + .5); c = .43
            for j in range(12): a = 2 * pi * (j + .5) / 12; p.box((x + .225 * cos(a), -.23, c + .225 * sin(a)), (.125, .16, .065), "Stone", (0, 90 - math.degrees(a), 0), .012, shade=1)
            for j in range(4): a = pi / 4 + j * pi / 2; p.beam((x + .20 * cos(a), -.23, c + .20 * sin(a)), (x + .075 * cos(a), -.23, c + .075 * sin(a)), .07, "Stone", .05, bev=.01)
            p.box((x + w / 2, -.23, c), (.10, .20, .60), "Stone", bev=.015, shade=1) if i < n - 1 else None
        for x in (-1.88, 1.88): p.box((x, -.23, .46), (.24, .34, .92), "Stone", bev=.02, shade=1); p.box((x, -.23, .95), (.32, .42, .08), "Stone", bev=.02)
        for x in (-1.88,): [p.face([(x + a * .12, -.23 + b * .12, .99), (x + c * .12, -.23 + d * .12, .99), (x, -.23, 1.62)], "Stone", 1, out=(x, -.23, 1.0), both=False) for a, b, c, d in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1))]; p.lathe((x, -.23, 1.54), [(0, 0), (.06, .05), (.03, .09), (.05, .13), (0, .19)], "Stone", 8)
    def shaped(p, line, y0=-.36, y1=-.08):
        """A gable cut to a line, with a coping laid along it."""
        cut(p, line, y0, y1, "Brick", 1., True)
        for a, b in zip(line, line[1:]): p.beam((a[0], (y0 + y1) / 2, a[1]), (b[0], (y0 + y1) / 2, b[1]), y1 - y0 + .16, "Stone", .10, bev=.02, shade=1.05) if math.dist(a, b) > .02 else None
    @piece
    def Roof_Gable_Flemish(p):
        """A curly gable the width of the bay, 3 m high, with the date it was built and a round window. It hides the roof behind it."""
        half = [(1.92, 0), (1.92, .62), (1.62, .62)] + [(1.62 - .46 * sin(t * pi / 12), .62 + .62 * (1 - cos(t * pi / 12))) for t in range(1, 7)] + [(1.16, 1.42), (.98, 1.42)] + [(.98 - .30 * sin(t * pi / 10), 1.42 + .46 * (1 - cos(t * pi / 10))) for t in range(1, 6)] + [(.68, 2.02), (.58, 2.02)] + [(.58 * cos(t * pi / 12), 2.02 + .58 * sin(t * pi / 12)) for t in range(1, 6)]
        line = half + [(0, 2.60)] + [(-x, z) for x, z in half[::-1]]; shaped(p, line)
        for i in range(16): a = 2 * pi * i / 16; p.box((.40 * cos(a), -.38, 1.42 + .40 * sin(a)), (.165, .14, .12), "Stone", (0, 90 - math.degrees(a), 0), .015, shade=1.05)
        p.tube([(0, -.355, 1.42), (0, -.372, 1.42)], .36, "Glass", 20); [p.beam((.35 * cos(a), -.385, 1.42 + .35 * sin(a)), (-.35 * cos(a), -.385, 1.42 - .35 * sin(a)), .03, "Iron", bev=.003) for a in (0, pi / 4, pi / 2, pi * .75)]
        p.box((0, -.385, .62), (1.5, .08, .52), "Stone", bev=.03, shade=1); p.text("1861", (0, -.43, .62), .36, "Dark"); [console(p, q * 1.0, -.36, .90, .16, .14, .56) for q in (-1, 1)]; run(p, -1.95, 1.95, ogee(-.34, -.0, .14, .14)); rosette(p, 0, -.36, 2.22, .15); urn(p, 0, -.22, 2.64, .8); [urn(p, q * 1.78, -.22, .66, .8) for q in (-1, 1)]
    @piece
    def Roof_Gable_Pediment(p):
        """A broken pediment with an oculus, on two short pilasters."""
        cut(p, [(-1.5, 0), (1.5, 0), (1.5, 1.42), (-1.5, 1.42)], -.34, -.08, "Brick", 1., True); run(p, -1.72, 1.72, ogee(-.12, 1.42, .44, .20)); p.box((0, -.10, 1.52), (3.3, .10, .20), "Stone", bev=.02); cut(p, [(-1.5, 1.62), (1.5, 1.62), (0, 2.42)], -.30, -.08, "Stone", .85, True)
        for q in (-1, 1):
            p.beam((q * 1.80, -.28, 1.66), (q * .36, -.28, 2.42), .52, "Stone", .14, bev=.025, shade=1.05); p.box((q * 1.28, -.37, .72), (.34, .12, 1.36), "Stone", bev=.02, shade=1); p.box((q * 1.28, -.38, .09), (.44, .18, .18), "Stone", bev=.02); p.box((q * 1.28, -.38, 1.32), (.44, .18, .16), "Stone", bev=.025); [p.box((q * 1.28 + e, -.435, .74), (.035, .03, 1.0), "Stone", bev=.01, shade=.7) for e in (-.09, 0, .09)]
            n = 7; cut(p, [(q * 1.5, 0), (q * 1.96, 0), (q * 1.96, .22)] + [(q * (1.96 - .44 * sin(t * pi / 2 / n)), .22 + .86 * (1 - cos(t * pi / 2 / n))) for t in range(1, n + 1)], -.30, -.10, "Stone", 1., True); p.tube([(q * 1.78, -.33, .22), (q * 1.78, -.07, .22)], .16, "Stone", 14)
        for i in range(16): a = 2 * pi * i / 16; p.box((.44 * cos(a), -.36, .72 + .44 * sin(a)), (.18, .14, .13), "Stone", (0, 90 - math.degrees(a), 0), .015, shade=1.05)
        p.tube([(0, -.335, .72), (0, -.352, .72)], .39, "Glass", 20); [p.beam((.38 * cos(a), -.365, .72 + .38 * sin(a)), (-.38 * cos(a), -.365, .72 - .38 * sin(a)), .03, "Iron", bev=.003) for a in (0, pi / 2)]; swag(p, 0, -.32, 1.98, 1.1, .20); urn(p, 0, -.24, 2.30, 1.05)
    @piece
    def Roof_Crest(p):
        """Cast-iron cresting along the ridge of a mansard: kit.py puts the ridge at y 1.28, z 2.62."""
        y, z = 1.28, 2.68; [p.tube([(-2, y, z + h), (2, y, z + h)], r, "Iron", 6) for h, r in ((.04, .02), (.24, .012))]; n = 10
        for i in range(n):
            x = -2 + .4 * (i + .5); p.tube([(x, y, z), (x, y, z + .46)], .013, "Iron", 5); p.lathe((x, y, z + .42), [(0, 0), (.045, .05), (.012, .11), (0, .22)], "Iron", 6); [scroll(p, x + q * .088, y, z + .35, .075, -q, t=.010) for q in (-1, 1)]; p.tube([(x + .2, y, z), (x + .2, y, z + .30)], .010, "Iron", 5); p.lathe((x + .2, y, z + .28), [(0, 0), (.025, .03), (0, .08)], "Iron", 6)
            p.tube([(x + .2 + .075 * cos(a * pi / 4), y, z + .14 + .075 * sin(a * pi / 4)) for a in range(9)], .009, "Iron", 5)
    @piece
    def Roof_Finial(p): p.lathe((0, 1.28, 2.62), [(.11, 0), (.11, .10), (.05, .16), (.04, .34), (.12, .46), (.05, .58), (.03, .72), (.06, .80), (.015, .92), (.012, 1.42), (0, 1.5)], "Iron", 10); [p.tube([(0, 1.28, 3.72), (q * .20, 1.28, 3.80)], .012, "Iron", 5) for q in (-1, 1)]; [scroll(p, q * .20, 1.28, 3.86, .06, q, t=.010) for q in (-1, 1)]
    def pots(p, xs, y, z):
        r = p.rnd
        for x in xs:
            h = r.uniform(.55, 1.05); w = r.uniform(.105, .13); kind = r.random()
            if r.random() < .12: p.lathe((x, y, z), [(w * 1.2, 0), (w, .05), (w * .95, .22), (w * .7, .20), (w * .7, .02)], "Brick", 9, .8); continue   # broken off short
            p.lathe((x, y, z), [(w * 1.25, 0), (w * 1.25, .06), (w, .10), (w * .88, h * .82), (w * 1.18, h * .86), (w * 1.18, h * .95), (w * .9, h), (w * .72, h), (w * .72, h - .25)], "Brick", 10, .95)
            if kind < .3: [p.beam((x + w * cos(a), y + w * sin(a), z + h - .03), (x + w * cos(a), y + w * sin(a), z + h + .16), .025, "Iron") for a in (.5, 2.6, 4.7)]; p.lathe((x, y, z + h + .15), [(w * 1.7, 0), (0, .16)], "Iron", 9)
    @piece
    def Chimney_Stack(p):
        """A great stack for a party wall: panelled brick, oversailing courses and six pots. 4 m high; the bottom metre goes into the roof."""
        p.box((0, 0, 1.5), (.78, 1.9, 3.0), "Brick", bev=.012, shade=1); [p.box((0, 0, z), (.78 + w, 1.9 + w, h), m, bev=.02, shade=1) for z, w, h, m in ((1.36, .16, .16, "Stone"), (2.66, .10, .08, "Brick"), (2.74, .20, .08, "Brick"), (2.84, .30, .12, "Stone"), (2.96, .18, .12, "Brick"))]
        for q in (-1, 1): [p.box((q * .40, y, 2.02), (.06, .13, 1.12), "Brick", bev=.01, shade=.85) for y in (-.88, -.30, .30, .88)]; [p.box((x, q * .96, 2.02), (.13, .06, 1.12), "Brick", bev=.01, shade=.85) for x in (-.32, .32)]
        [pots(p, (-.19, .19), y, 3.02) for y in (-.64, 0, .64)]
    @piece
    def Chimney_Tall(p):
        """Three tall flues side by side, each set cornerwise, under one cap."""
        p.box((0, 0, .75), (.86, 1.7, 1.5), "Brick", bev=.012, shade=1); p.box((0, 0, 1.52), (1.0, 1.84, .14), "Stone", bev=.03)
        for y in (-.56, 0, .56): p.box((0, y, 2.55), (.40, .40, 2.0), "Brick", (0, 0, 45), .01, shade=1); p.box((0, y, 1.68), (.50, .50, .16), "Brick", (0, 0, 45), .02)
        [p.box((0, 0, z), (.62 + w, 1.74 + w, h), m, bev=.02, shade=1) for z, w, h, m in ((3.52, 0, .10, "Brick"), (3.62, .12, .10, "Brick"), (3.74, .24, .12, "Stone"))]; [pots(p, (0,), y, 3.80) for y in (-.56, 0, .56)]
    @piece
    def Chimney_Small(p):
        """For a thin house: a stack one flue deep that stands on the ridge."""
        p.box((0, 0, 1.4), (1.5, .52, 2.8), "Brick", bev=.012, shade=1); [p.box((0, 0, z), (1.5 + w, .52 + w, h), m, bev=.02, shade=1) for z, w, h, m in ((2.46, .10, .08, "Brick"), (2.54, .18, .08, "Brick"), (2.64, .28, .12, "Stone"), (2.75, .14, .10, "Brick"))]; pots(p, (-.52, -.17, .17, .52), 0, 2.80)

    # ---------------------------------------------------------------- the ends of a house, and its party walls: x = 0 is the line between two bays
    @piece
    def Or_Quoins(p):
        """Dressed stones let into the brick along the line between two houses, long and short by turns. They stand hardly prouder than the wall: anything more and they look stuck on."""
        for i, z in enumerate((-1, *range(10))): w = p.rnd.uniform(.40, .44) if i % 2 else p.rnd.uniform(.25, .28); dressed(p, [(-w, .02), (-w, -.03), (w, -.03), (w, .02)], z * .4, .4) if z >= 0 else dressed(p, [(-.25, .02), (-.25, -.014), (.25, -.014), (.25, .02)], 0, 4., 0., .45)
    def corner(p, q):
        """The same where a house ends (q: 1 on the right, -1 on the left): every stone goes round the corner, long on one face and short on the other. The side wall stands .15 past the line."""
        f, y = .15, .03
        def out(a, b, d): c = .012; o = [(-a, .02), (-a, -d), (f + d - c, -d), (f + d, -d + c), (f + d, b), (f - .02, b)]; return [(q * u, v) for u, v in o][::q]
        dressed(p, out(.25, .27, .014), 0, 4., 0., .45)
        for i in range(10): a, b = (p.rnd.uniform(.44, .50), p.rnd.uniform(.28, .32)) if i % 2 else (p.rnd.uniform(.26, .30), p.rnd.uniform(.52, .60)); dressed(p, out(a, b, y), i * .4, .4)
    @piece
    def Or_QuoinsL(p): corner(p, -1)
    @piece
    def Or_QuoinsR(p): corner(p, 1)
    def capital(p, x, y, z, w):
        """Leaves, scrolls and an abacus, on a flat pilaster w wide; .5 high."""
        p.box((x, y, z + .22), (w, .16, .44), "Stone", bev=.02, shade=.9); p.box((x, y - .03, z + .47), (w + .22, .30, .07), "Stone", bev=.015, shade=1.05); p.box((x, y - .02, z + .02), (w + .07, .22, .05), "Stone", bev=.02)
        for row, (n, h, o) in enumerate(((5, .20, .07), (4, .34, .10))):
            for i in range(n): X = x - w / 2 + w * (i + .5) / n; p.tube([(X, y - .07, z + .03 + row * .06), (X, y - .10, z + h * .7), (X, y - .10 - o, z + h), (X, y - .11 - o, z + h - .05)], [w / n * .42, w / n * .46, w / n * .30, .012], "Stone", 7)
        for q in (-1, 1): scroll(p, x + q * (w / 2 + .01), y - .14, z + .37, .075, -q, "Stone", .024)
        rosette(p, x, y - .14, z + .47, .05)
    @piece
    def Or_Pilaster(p):
        """A storey of fluted pilaster, so that they can be stacked."""
        p.box((0, -.02, 2.0), (.52, .14, 4.0), "Stone", bev=.01, shade=1); [p.box((x, -.09, 2.0), (.045, .045, 3.98), "Stone", bev=.014, shade=1.06) for x in (-.225, -.112, 0, .112, .225)]
    @piece
    def Or_PilasterFoot(p): p.box((0, -.06, .30), (.76, .28, .60), "Stone", bev=.02, shade=1); p.box((0, -.07, .64), (.82, .32, .09), "Stone", bev=.025); p.box((0, -.06, .74), (.68, .27, .10), "Stone", bev=.04); p.box((0, -.05, .84), (.60, .24, .08), "Stone", bev=.035); p.box((0, -.21, .30), (.50, .04, .36), "Stone", bev=.015, shade=.8)
    @piece
    def Or_PilasterHead(p): capital(p, 0, -.02, 2.62, .52); rosette(p, 0, -.05, 3.36, .16)   # its top meets the frieze under the cornice

    # ---------------------------------------------------------------- doors, shops, and plain walls
    @piece
    def Or_Doorcase(p):
        """Two columns and a pediment round a recessed door."""
        for q in (-1, 1):
            x = q * 1.46; y = -.21; p.box((x, y + .02, .22), (.44, .42, .44), "Stone", bev=.025, shade=1); p.lathe((x, y, .44), [(.20, 0), (.20, .05), (.17, .07), (.185, .11), (.15, .15), (.145, .9), (.125, 2.16), (.15, 2.18), (.13, 2.21), (.13, 2.26), (.16, 2.32)], "Stone", 16); p.box((x, y, 2.80), (.40, .40, .09), "Stone", bev=.02); p.box((x, .02, 1.5), (.36, .10, 2.7), "Stone", bev=.02, shade=.9)
            for e in (-1, 1): p.tube([(x + e * .15, y - .19, 2.70), (x + e * .15, y + .19, 2.70)], .075, "Stone", 12)
            p.box((x, y + .02, 2.98), (.42, .42, .28), "Stone", bev=.015, shade=.95); p.beam((q * 1.84, -.24, 3.29), (q * .92, -.24, 3.84), .56, "Stone", .13, bev=.025, shade=1.05); run(p, *sorted((q * 1.20, q * 1.86)), ogee(.02, 3.10, .52, .14))
        [p.tube([(q * .92, -.46, 3.80), (q * .92, .0, 3.80)], .13, "Stone", 12) for q in (-1, 1)]; urn(p, 0, -.13, 3.42, .52); p.box((0, -.12, 3.40), (.44, .26, .10), "Stone", bev=.02)
    @piece
    def Or_DoorHood(p):
        """A hood on two big consoles, for a lane with no room for columns."""
        for q in (-1, 1): console(p, q * 1.34, .0, 3.56, .24, .60, .95); p.box((q * 1.34, .0, 1.35), (.26, .09, 2.5), "Stone", bev=.02, shade=.95); p.box((q * 1.34, -.02, .16), (.34, .14, .32), "Stone", bev=.02)
        run(p, -1.66, 1.66, ogee(.02, 3.58, .74, .16)); p.face([(-1.6, -.70, 3.74), (1.6, -.70, 3.74), (1.6, .02, 3.86), (-1.6, .02, 3.86)], "Iron", .7, out=(0, 0, 0), both=False); [p.lathe((x, -.66, 3.74), [(.03, 0), (.05, .04), (0, .15)], "Iron", 7) for x in (-1.55, 0, 1.55)]
    @piece
    def Or_ShopCrest(p):
        """Iron cresting over a shop's fascia, scrolled brackets at its ends, and gratings that let air into the cellar."""
        y = -.27; p.tube([(-1.98, y, 3.62), (1.98, y, 3.62)], .016, "Iron", 6)
        for i in range(12): x = -1.815 + i * .33; p.tube([(x, y, 3.60), (x, y, 3.78)], .010, "Iron", 5); p.lathe((x, y, 3.75), [(0, 0), (.028, .035), (0, .11)], "Iron", 6); [scroll(p, x + q * .072, y, 3.69, .060, -q, t=.008) for q in (-1, 1)]
        for q in (-1, 1): console(p, q * 1.85, -.25, 3.47, .26, .17, .60, "Planks")
        grate(p, -.95, .19, .42, .80, .34); grate(p, .95, .19, .42, .80, .34)
    @piece
    def Or_ShopDoorCrest(p):
        y = -.27; p.tube([(-1.98, y, 3.62), (1.98, y, 3.62)], .016, "Iron", 6)
        for i in range(12): x = -1.815 + i * .33; p.tube([(x, y, 3.60), (x, y, 3.78)], .010, "Iron", 5); p.lathe((x, y, 3.75), [(0, 0), (.028, .035), (0, .11)], "Iron", 6); [scroll(p, x + q * .072, y, 3.69, .060, -q, t=.008) for q in (-1, 1)]
        for q in (-1, 1): console(p, q * 1.85, -.25, 3.47, .26, .17, .60, "Planks")
    @piece
    def Or_Plinth(p):
        """The foot of a brick wall: a stone plinth, cellar grilles in it, and an air brick higher up."""
        p.box((0, -.03, .28), (4, .12, .56), "Stone", bev=.01, shade=.8); run(p, -2, 2, [(.02, .56), (-.09, .56), (-.09, .60), (-.03, .68), (.02, .68)]); [grate(p, x, -.09, .30, .62, .28) for x in (-1, 1)]
        for x in (-1.82, 1.82): grate(p, x, .0, 3.62, .24, .16)
    @piece
    def Or_Blind(p):
        """A window that never was: bricked up inside its frame, to dodge the tax. For plain walls, with a big louvred vent over it."""
        surround(p, 0, .70, .92, 2.6, .20); sill(p, 0, 1.96, .90); p.box((0, .01, 1.76), (1.38, .03, 1.68), "Brick", bev=.002, shade=.55); run(p, -1.02, 1.02, ogee(.02, 2.60, .30, .16)); [console(p, q * .82, .0, 2.60, .15, .22, .36) for q in (-1, 1)]
        n = 13; [p.box((.40 * cos(pi * (i + .5) / n), -.05, 3.02 + .40 * sin(pi * (i + .5) / n)), (.10, .16, .12), "Stone", (0, 90 - 180 * (i + .5) / n, 0), .014, shade=1.05) for i in range(n)]; cut(p, [(-.34, 3.02), (.34, 3.02)] + [(.34 * cos(pi * i / 8), 3.02 + .34 * sin(pi * i / 8)) for i in range(1, 8)], -.004, .0, "Dark"); p.box((0, -.05, 2.98), (.96, .18, .08), "Stone", bev=.02)
        for i in range(5): z = 3.06 + i * .065; w = 2 * math.sqrt(max(.01, .33 ** 2 - (z - 3.02) ** 2)); p.box((0, -.03, z), (w, .07, .012), "Iron", (35, 0, 0), .002)
    # side walls: x runs along the depth of the house, 6.8 m, or 1.4 m in the thin ones; the wall's face is y = 0
    @piece
    def Or_Flank(p):
        """A storey of bare side wall: a chimney breast, iron ties, a band and air bricks."""
        p.box((.2, -.10, 2.0), (1.9, .24, 4.0), "Brick", bev=.012, shade=.85); run(p, -3.3, 3.3, ogee(.02, 3.84, .12, .16))
        for x in (-2.3, 2.4):
            p.beam((x - .26, -.03, 2.96), (x + .26, -.03, 3.48), .07, "Iron", .035, bev=.006); p.beam((x + .26, -.03, 2.96), (x - .26, -.03, 3.48), .07, "Iron", .035, bev=.006); p.tube([(x, .0, 3.22), (x, -.09, 3.22)], .055, "Iron", 8)
        grate(p, -1.6, .0, .42, .34, .22); grate(p, 1.9, .0, .42, .34, .22)
    @piece
    def Or_FlankWindow(p):
        """And one with a bricked-up window and a soil pipe with its branches."""
        run(p, -3.3, 3.3, ogee(.02, 3.84, .12, .16)); surround(p, -1.3, .45, 1.0, 2.6); sill(p, -1.3, 1.3, 1.0, .24); p.box((-1.3, -.08, 2.76), (1.3, .22, .30), "Stone", bev=.03, shade=1); p.box((-1.3, .01, 1.8), (.92, .03, 1.6), "Brick", bev=.002, shade=.55)
        p.tube([(1.5, -.12, 0), (1.5, -.12, 4)], .075, "Iron", 10, cap=False); [p.tube([(1.5, -.12, z), (1.5, -.12, z + .13)], .10, "Iron", 10) for z in (.4, 2.2, 3.5)]; p.tube([(2.6, .0, 2.0), (2.6, -.12, 2.0), (2.5, -.12, 1.9), (1.62, -.12, 1.36), (1.5, -.12, 1.2)], .05, "Iron", 8); grate(p, 2.6, .0, 2.5, .34, .22)

    k.built.update(or_cut=cut, or_run=run, or_ogee=ogee, or_console=console, or_rosette=rosette, or_swag=swag, or_mask=mask, or_urn=urn, or_baluster=baluster, or_ironwork=ironwork, or_grate=grate, or_capital=capital, or_sill=sill, or_surround=surround, or_pots=pots, or_scroll=scroll)
    import ornament_halls; ornament_halls.add(k)   # and the ones made for one building only
