"""The perches: high places to shoot from in the big open districts. Each is a long walkway with a covered lookout in the middle of it and a stair at both ends, so whoever is up
there can always be come at from two sides. perches.py says where they stand. A perch is one model, in its hall's own axes, from the middle of its first stair's top landing, on the ground."""
import math

LAND, RUN, RISE = .75, 3.9, 3.          # half a landing, how long a flight is, and how far it climbs
WIDE, DECK, NEST = 1.4, .85, (2., 1.5)   # half a stair's width, half the walkway's, and half the lookout's length and width
TURN = ((1, 0), (0, 1), (-1, 0), (0, -1))
#          name          along x or y, how long the walkway is, how many flights, which way each stair runs from its top landing (quarter turns), what it is made of, what is on its roof
SHAPES = {"Pe_Docks": (0, 30., 4, (2, 3), "Iron", "crane"), "Pe_Gardens": (1, 10., 3, (3, 2), "Iron", "tank"), "Pe_Infirmary": (0, 20., 4, (3, 1), "Iron", "tank"),
          "Pe_Gaol": (0, 8., 4, (1, 0), "Iron", "bell"), "Pe_Exchange": (1, 10., 2, (0, 0), "Planks", "canvas")}


def top(n): return SHAPES[n][2] * RISE
def nest(n): a, long = SHAPES[n][:2]; return (long / 2, 0.) if a == 0 else (0., long / 2)
def feet(n):
    """The middle of the ground in front of each stair, and which way you set off up it."""
    a, long, flights, turns, *_ = SHAPES[n]; out = []
    for (x, y), t in zip(((0, 0), (long, 0) if a == 0 else (0, long)), turns):
        d = TURN[t]; far = 0 if flights % 2 == 0 else 2 * LAND + RUN; out.append((x + d[0] * far, y + d[1] * far, d if far == 0 else (-d[0], -d[1])))
    return out


def add(k):
    piece, V = k.piece, k.V
    def make(p, n):
        a, long, flights, turns, stuff, roof = SHAPES[n]; H = top(n); r = p.rnd; wood = stuff == "Planks"; tread, post = ("Planks", "Planks") if wood else ("Plate", "Iron"); w = .16 if wood else .13; floors = []
        ends = ((0., 0.), (long, 0.) if a == 0 else (0., long))
        def rail(q, e, z=0.):
            """A handrail from q to e, both at floor level."""
            q, e = V(q), V(e); n_ = max(1, math.ceil((e - q).length / 1.5)); up = lambda h: V((0, 0, h))
            for h, t in ((1.06, .055), (.55, .035)): p.beam(q + up(h), e + up(h), t, post, bev=.005)
            for i in range(n_ + 1): c = q.lerp(e, i / n_); p.box((c.x, c.y, c.z + .53), (.045, .045, 1.06), post, bev=.005)
        def slab(x0, x1, y0, y1, z, cross):
            """Boards or plates to walk on, with the bearers under them."""
            if wood:
                m = max(1, round((x1 - x0 if cross else y1 - y0) / .24)); s = (x1 - x0 if cross else y1 - y0) / m
                for i in range(m): c = (x0 if cross else y0) + s * (i + .5); p.box((c, (y0 + y1) / 2, z - .025) if cross else ((x0 + x1) / 2, c, z - .025), (s - .008, y1 - y0, .05) if cross else (x1 - x0, s - .008, .05), "Planks", bev=.006)
            else: p.box(((x0 + x1) / 2, (y0 + y1) / 2, z - .03), (x1 - x0, y1 - y0, .06), "Plate", bev=.004, shade=1)
            for q in (y0 + .05, y1 - .05): p.box(((x0 + x1) / 2, q, z - .15), (x1 - x0, .08, .18), post, bev=.008)
            for q in (x0 + .05, x1 - .05): p.box((q, (y0 + y1) / 2, z - .15), (.08, y1 - y0, .18), post, bev=.008)
        # the stairs: two lanes side by side, folding back on themselves
        for (ox, oy), t in zip(ends, turns):
            d = TURN[t]; at = lambda x, y, z, ox=ox, oy=oy, d=d: V((ox + d[0] * x - d[1] * y, oy + d[1] * x + d[0] * y, z)); A, B = LAND, LAND + RUN
            for f in range(flights):
                z0 = f * RISE; there = (flights - f) % 2 == 0; lane = -.7 if there else .7; x0, x1 = (A, B) if there else (B, A); s = (x1 - x0) / 15; turn = 0 if d[1] == 0 else 90
                for i in range(15):
                    c = at(x0 + s * (i + .5), lane, z0 + .2 * (i + 1) - .02); p.box(c, (.30, 1.24, .04), tread, (0, 0, turn), bev=.005)
                for e in (-.65, .65):
                    p.beam(at(x0, lane + e, z0), at(x1, lane + e, z0 + RISE), .06, post, .26); rail(at(x0, lane + e, z0), at(x1, lane + e, z0 + RISE)) if e * lane > 0 or f == flights - 1 else None
                p.beam(at(x0, 0, z0 + 1.06), at(x1, 0, z0 + RISE + 1.06), .05, post, bev=.005)
                if f < flights - 1:  # the landing it comes out on
                    e = 1 if there else -1; c = [at(x1, -WIDE, 0), at(x1 + e * 2 * LAND, WIDE, 0)]; z = z0 + RISE; slab(*sorted((c[0].x, c[1].x)), *sorted((c[0].y, c[1].y)), z, d[1] == 0)
                    X = x1 + e * (2 * LAND - .05); rail(at(X, -WIDE + .05, z), at(X, WIDE - .05, z)); [rail(at(x1, q * (WIDE - .05), z), at(X, q * (WIDE - .05), z)) for q in (-1, 1)]
            c = [at(-LAND, -WIDE, 0), at(LAND, WIDE, 0)]; floors.append((*sorted((c[0].x, c[1].x)), *sorted((c[0].y, c[1].y)), d[1] == 0))
            rail(at(LAND, -.05, H), at(LAND, .05 - WIDE, H))   # over the drop beside where the last flight comes up
            for x in (-LAND + .06, A, B, B + 2 * LAND - .06):   # the frame it hangs in
                for y in (-WIDE, WIDE): c = at(x, y, 0); h = H if x < B + .1 else H - RISE; p.box((c.x, c.y, h / 2 - .2), (w, w, h + .4), post, bev=.012); p.box((c.x, c.y, .03), (.34, .34, .06), post, bev=.01)
            for f in range(flights):  # braced along its long sides
                for y in (-WIDE, WIDE): q = (A, B) if (f + (y > 0)) % 2 else (B, A); p.beam(at(q[0], y * 1.05, f * RISE + .1), at(q[1], y * 1.05, (f + 1) * RISE - .1), .055, post, bev=.005)
        # the walkway, and the lookout in its middle
        nx, ny = nest(n); lie = lambda s, q: (s, q) if a == 0 else (q, s)   # s along the walkway, q across it
        def strip(s0, s1, half): c = [lie(s0, -half), lie(s1, half)]; floors.append((*sorted((c[0][0], c[1][0])), *sorted((c[0][1], c[1][1])), a == 0))
        reach = [LAND if TURN[t][a] else WIDE for t in turns]; m = long / 2; strip(reach[0], m - NEST[0], DECK); strip(m + NEST[0], long - reach[1], DECK); strip(m - NEST[0], m + NEST[0], NEST[1])
        for f in floors: slab(*f[:4], H, f[4])
        on = lambda x, y: any(f[0] - .01 < x < f[1] + .01 and f[2] - .01 < y < f[3] + .01 for f in floors)
        last = floors[-1]; stairs = []
        for (ox, oy), t in zip(ends, turns): d = TURN[t]; stairs.append(lambda x, y, ox=ox, oy=oy, d=d: LAND - .1 < (x - ox) * d[0] + (y - oy) * d[1] < LAND + .3)
        for f in floors[:-1]:  # a rail wherever there is nothing to step on to
            for q, e, o in (((f[0], f[2]), (f[1], f[2]), (0, -1)), ((f[0], f[3]), (f[1], f[3]), (0, 1)), ((f[0], f[2]), (f[0], f[3]), (-1, 0)), ((f[1], f[2]), (f[1], f[3]), (1, 0))):
                L = math.dist(q, e); c = max(2, round(L / .05)); gap = lambda i: (lambda x, y: on(x + o[0] * .15, y + o[1] * .15) or any(s(x + o[0] * .1, y + o[1] * .1) for s in stairs) and f in floors[:2])(q[0] + (e[0] - q[0]) * (i + .5) / c, q[1] + (e[1] - q[1]) * (i + .5) / c); i = 0
                while i < c:
                    if gap(i): i += 1; continue
                    j = i
                    while j < c and not gap(j): j += 1
                    if (j - i) * L / c > .2: rail(*[(q[0] + (e[0] - q[0]) * u / c - o[0] * .05, q[1] + (e[1] - q[1]) * u / c - o[1] * .05, H) for u in (i, j)])
                    i = j
        deep = 1.3 if long > 12 else .8   # a lattice girder under each side carries it, so nothing stands on the ground between the stairs
        s0, s1 = reach[0], long - reach[1]; bays = max(2, round((s1 - s0) / 1.6))
        for q in (-DECK, DECK):
            P_ = lambda s, z: V((*lie(s, q), z)); p.beam(P_(s0 - .1, H - .22), P_(s1 + .1, H - .22), .10, post, .16); p.beam(P_(s0 - .1, H - .1 - deep), P_(s1 + .1, H - .1 - deep), .09, post, .12)
            for i in range(bays): u, v = s0 + (s1 - s0) * i / bays, s0 + (s1 - s0) * (i + 1) / bays; p.beam(P_(u, H - .2 if i % 2 else H - .1 - deep), P_(v, H - .1 - deep if i % 2 else H - .2), .06, post, bev=.005); p.beam(P_(v, H - .2), P_(v, H - .1 - deep), .05, post, bev=.005)
        for i in range(bays + 1): u = s0 + (s1 - s0) * i / bays; p.beam(V((*lie(u, -DECK), H - .1 - deep)), V((*lie(u, DECK), H - .1 - deep)), .05, post, bev=.005)
        S, Q = NEST
        for s in (-S + .5, S - .5): [p.beam(V((*lie(m + s, q * DECK), H - .1 - deep)), V((*lie(m + s, q * Q), H - .2)), .08, post, bev=.006) for q in (-1, 1)]
        def board(s0, s1, q0, q1, z0, z1): c, e = lie((s0 + s1) / 2, (q0 + q1) / 2), lie(s1 - s0, q1 - q0); p.box((*c, H + (z0 + z1) / 2), (abs(e[0]), abs(e[1]), z1 - z0), "Planks", bev=.008, wob=.004)
        for q in (-1, 1):  # boards to the chest with a slit to shoot through when you crouch, which puts your eye at .72 m; the ends are half open, to walk in
            y = q * (Q - .06)
            for z0, z1 in ((.03, .22), (.23, .42), (.72, .90), (.91, 1.10)): board(m - S, m + S, y - .03, y + .03, z0, z1)
            for e in (-1, 1):
                for z0, z1 in ((.03, .36), (.37, .72), (.73, 1.10)): board(m + e * (S - .06) - .03, m + e * (S - .06) + .03, *sorted((q * .74, q * (Q - .09))), z0, z1)
            for s in (-S + .07, S - .07): c = lie(m + s, y); p.box((*c, H + 1.22), (.11, .11, 2.44), "Planks", bev=.01, shade=.7)
        rf = lambda s, q, z: V((*lie(m + s, q), H + z))
        for i in range(12): s = -S - .25 + (2 * S + .5) * (i + .5) / 12; p.beam(rf(s, -Q - .3, 2.36), rf(s, Q + .3, 2.62), .36, "Canvas" if roof == "canvas" else "Planks" if wood or i % 5 == 3 else "Plate", .03, bev=.004)
        for s in (-S + .07, 0, S - .07): p.beam(rf(s, -Q - .2, 2.30), rf(s, Q + .2, 2.56), .08, "Planks", .1)
        if roof == "tank":  # a water tank, riveted
            c = rf(0, 0, 2.75); p.lathe(c, [(1.05, 0), (1.05, .06), (1.0, .08), (1.0, .7), (1.03, .72), (1.03, .78), (1.0, .8), (1.0, 1.4), (1.07, 1.42), (1.07, 1.5), (.2, 1.85), (0, 1.88)], "Iron", 20); [p.beam(rf(x, -.9, 2.70), rf(x, .9, 2.70), .12, "Iron") for x in (-.7, .7)]; q = lie(m - .8, Q + .12); p.tube([rf(-.8, .6, 2.9), rf(-.8, Q + .12, 2.8), V((*q, H - .4)), V((*q, H - 1.6))], .05, "Iron", 8)
        if roof == "crane":  # the jib that took coal off the lighters, and its hook
            p.box(rf(0, 0, 2.9), (.5, .5, .7), "Iron"); p.beam(rf(0, .3, 3.1), rf(0, -5.2, 5.0), .16, "Iron", .22); p.beam(rf(0, .4, 3.2), rf(0, 0, 4.9), .1, "Iron"); p.beam(rf(0, 0, 4.9), rf(0, -5.1, 5.05), .04, "Iron"); p.lathe(rf(0, -5.2, 4.85), [(.2, 0), (.2, .12)], "Iron", 12); p.tube([rf(0, -5.3, 4.9), rf(0, -5.3, -1.6)], .02, "Iron", 6); p.tube([rf(0, -5.3, -1.6), rf(.1, -5.3, -1.85), rf(0, -5.3, -2.05), rf(-.14, -5.3, -1.9)], .035, "Iron", 7)
        if roof == "bell":
            [p.beam(rf(x, 0, 2.5), rf(0, 0, 3.6), .08, "Iron") for x in (-.5, .5)]; p.lathe(rf(0, 0, 2.95), [(.26, 0), (.23, .06), (.16, .28), (.12, .42), (0, .47)], "OldBrass", 16)
    for n in SHAPES:
        def one(p, n=n): make(p, n)
        one.__name__ = n; piece(one)
