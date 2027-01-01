"""Finds where soot, rust and running water belong on the finished map, and writes Art/stains.tsv, which build_lantern_row.py lays pictures by (Content/Python/stains.py says which).
Every one has a cause: soot over a flame, rust under iron that is fixed to a wall, water under pipes, below leaks and down from the tops of walls.
  python3 Art/stains_map.py        run it when walls, lamps or pipes have moved, after damage_kit.py"""
import math, os, random, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + "/../Content/Python"]
UP = np.array([0, 0, 1.])
WALLS = ("Brick", "Ashlar", "Stone", "MossStone", "GreatStone", "Panel", "Planks", "TileWhite", "TileGreen", "Plate", "Corrugated")
STONY = tuple(w for w in WALLS if w not in ("Panel", "Planks", "Plate", "Corrugated"))       # what water leaves salts on
CEILINGS = WALLS + ("Slate", "TileFloor")
RUSTY = ("Bracket", "Pipe_Straight", "Downpipe", "Balcony", "Or_Balcony", "Sign_", "IchorLamp_WallDead", "Tank_", "Boiler", "Ichor_Tank", "Sewer_WallPipe", "Cistern_WallPipe")
MANY = {"soot": 170, "rust": 150, "water": 190, "ring": 110}          # on a whole map, at the most: decals are cheap one by one and dear in piles
ROUND = [np.array([math.cos(i * math.pi / 8), math.sin(i * math.pi / 8), 0]) for i in range(16)]


def places(m):
    import rays
    M = rays.Map(m, ("Fit_Rose",)); r = random.Random(11); got = {k: [] for k in MANY}
    lights = [(q[1], np.array([float(q[2]) / 100, -float(q[3]) / 100, float(q[4]) / 100])) for q in (l.split("\t") for l in open(f"{HERE}/{m}.tsv")) if q[0] == "light"]

    def wall(q, far, height=0.):
        """The nearest upright wall round a place, as (a point on it, which way it looks)."""
        best = None
        for d in ROUND:
            h = M.hit(q + UP * height, d, far)
            if h and h[1] in WALLS and abs(h[2][2]) < .05 and not h[3].name.startswith("Fit_") and (best is None or h[0] < best[0]): best = h[0], q + UP * height + d * h[0], h[2]
        return best and best[1:]
    def lay(kind, look, q, n, up, wide, high, apart=1.2, share=.8, of=WALLS, slack=.03):
        """Puts one down if there is wall all the way behind it, and nothing of the kind near."""
        if len(got[kind]) >= MANY[kind] or any(np.linalg.norm(q - o[1]) < apart for o in got[kind]): return False
        if sum(np.linalg.norm(q - o[1]) < 1.1 for k in got for o in got[k]) >= 2: return False
        up = up - n * np.dot(up, n); up = up / np.linalg.norm(up); right = np.cross(up, n); hits = [M.hit(q + right * a * wide * .3 + up * b * high * .42 + n * .3, -n, .3 + slack) for a in (-1, 0, 1) for b in (-1, 0, 1)]
        if sum(bool(h and h[1] in of and not h[3].name.startswith("Fit_") and abs(h[0] - .3) < slack) for h in hits) < 9 * share: return False
        got[kind].append((look, q, n, up, wide, high)); return True
    def height(q, n, top):
        """How far a wall goes on, up or down, from a place."""
        z = 0.
        while z < 5:
            h = M.hit(q + n * .3 + UP * (z + .25) * top, -n, .36)
            if not h or h[1] not in WALLS or abs(h[0] - .3) > .04: break
            z += .25
        return z

    r.shuffle(lights)
    for kind, q in lights:
        if kind not in ("Lamp", "Fire"): continue
        fire = kind == "Fire"; w = wall(q, 1.5 if fire else 1.3, .5)
        if w:
            high = min(r.uniform(2.2, 3.2) if fire else r.uniform(1.5, 2.5), height(w[0], w[1], 1) + .55); wide = high * r.uniform(.5, .75)
            if high > .7: lay("soot", r.choice(("Soot_A", "Soot_B")), np.array([w[0][0], w[0][1], q[2] + .12 + high / 2]), w[1], UP, wide, high)
        h = M.hit(q + UP * .2, UP, 3.6 if fire else 1.8)
        if h and h[1] in CEILINGS and h[2][2] < -.97: s = r.uniform(1.6, 2.6) if fire else r.uniform(.8, 1.3); lay("soot", "SootRound", q + UP * (.2 + h[0]), -UP, ROUND[r.randrange(16)], s, s, 1., .7, CEILINGS)
    iron = [p for p in M.P if p.name.startswith(RUSTY)]; r.shuffle(iron)
    for p in iron:
        lo, hi = p.out(np.array([p.lo, p.hi])); mid = p.out((p.lo + p.hi) / 2); low = min(lo[2], hi[2]); w = wall(np.array([mid[0], mid[1], low - .06]), 1.1)
        if not w: continue
        q, n = w; along = np.cross(UP, n); half = max(0, abs((hi - lo) @ along) / 2 - .15)
        for _ in range(3):                                   # the ends and the middle of something long each have a chance
            s = q + along * r.uniform(-half, half); high = min(r.uniform(.8, 1.9), height(s, n, -1) + .2)
            if high > .5: lay("rust", r.choice(("Rust_A", "Rust_B")), s - UP * (high / 2 - .06), n, UP, high * r.uniform(.42, .62), high, .9)
            if "Pipe" in p.name and r.random() < .5: lay("rust", "RustRound", s + UP * .3, n, UP, .5, .5, .9)
    T, N, A = M.patches(("Iron",), 0, .004, fittings=True)   # beside and below the pipes that climb the walls indoors: one Fit_ model holds a whole square's
    for _ in range(4000 if len(A) else 0):
        if len(got["rust"]) >= MANY["rust"]: break
        i = int(np.searchsorted(A, r.random() * A[-1])); q = T[i].mean(0)
        if np.ptp(T[i][:, 2]) < .5: continue                 # (a bracket or a plate, or a pipe lying level)
        w = wall(q, .45); f = w and M.floor(w[0] + w[1])
        if not f or not 1.3 < q[2] - f[0] < 4: continue
        high = min(r.uniform(.9, 1.8), height(*w, -1) + .2)
        if high > .6: lay("rust", r.choice(("Rust_A", "Rust_B")), w[0] - UP * (high / 2 - .06), w[1], UP, high * r.uniform(.42, .6), high, 4., .6)
    for p in M.P:                                            # what a pipe has been letting out for years
        if p.name.startswith(("Sewer_WallPipe", "Cistern_WallPipe", "Downpipe_Shoe", "Downpipe_Hopper", "Sewer_Pipe")):
            mid = p.out((p.lo + p.hi) / 2); w = wall(np.array([mid[0], mid[1], p.at[2] + p.lo[2] * p.k - .05]), 1.4)
            if w: high = min(r.uniform(1.4, 2.6), height(*w, -1) + .2); high > .6 and lay("water", r.choice(("Water_A", "Water_B")), w[0] - UP * (high / 2 - .05), w[1], UP, high * r.uniform(.5, .75), high, of=STONY)
    leaks = [np.array([float(q[1]) / 100, -float(q[2]) / 100, float(q[3]) / 100]) for q in (l.split("\t") for l in open(HERE + "/stir.tsv")) if q[0] == "leak"] if m == "lantern_row" else []
    for q in leaks:                                          # over each drip there is
        h = M.hit(q - UP * .3, UP, 1.5)
        if h and h[1] in CEILINGS and h[2][2] < -.97: s = r.uniform(1.3, 2.4); lay("ring", r.choice(("Ring_A", "Ring_B")), q + UP * (h[0] - .3), -UP, ROUND[r.randrange(16)], s, s * r.uniform(.8, 1.1), 2., .7, CEILINGS)
    of = tuple(c for c in CEILINGS if c not in ("Plate", "Corrugated")); T, N, A = M.patches(of, -1, .4, ("Bed_", "House_Band", "Cornice", "Do_Ship"))
    for _ in range(5000):                                    # rooms with a floor over them
        if len(got["ring"]) >= MANY["ring"] * (1 if m == "lantern_row" else .15) or not len(A): break
        a, b, c = T[int(np.searchsorted(A, r.random() * A[-1]))]; u, w = sorted((r.random(), r.random())); q = a * u + b * (w - u) + c * (1 - w); f = M.floor(q)
        if f and 2.1 < q[2] - f[0] < 6: s = r.uniform(.9, 2.2); lay("ring", r.choice(("Ring_A", "Ring_B")), q, -UP, ROUND[r.randrange(16)], s, s * r.uniform(.8, 1.1), 5., .75, CEILINGS)
    T, N, A = M.patches(STONY, 0, .8, ("Rubble", "Roof", "Chimney", "Bed_"))
    for _ in range(9000):                                    # down from the top of a wall
        if len(got["water"]) >= MANY["water"] * (1 if m == "lantern_row" else .2) or not len(A): break
        i = int(np.searchsorted(A, r.random() * A[-1])); (a, b, c), n = T[i], N[i]; u, w = sorted((r.random(), r.random())); q = a * u + b * (w - u) + c * (1 - w); f = M.floor(q + n)
        if not f: continue
        top = q + UP * height(q, n, 1)
        if not 2.2 < top[2] - f[0] < 7: continue
        high = min(r.uniform(1.5, 3.4), top[2] - f[0]); lay("water", r.choice(("Water_A", "Water_B")), top - UP * (high / 2 - .1), n, UP, high * r.uniform(.45, .8), high, 5., of=STONY)
    print(m, {k: len(v) for k, v in got.items()}); cm = lambda v: "\t".join("%.1f" % c for c in (v[0] * 100, -v[1] * 100, v[2] * 100)); way = lambda v: "\t".join("%.4f" % c for c in (v[0], -v[1], v[2]))
    return [f"{m}\t{look}\t{cm(q)}\t{way(n)}\t{way(up)}\t{wide * 100:.0f}\t{high * 100:.0f}\n" for k in got for look, q, n, up, wide, high in got[k]]


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(2) as pool: found = sum(pool.map(places, ("lantern_row", "surface")), [])
    with open(HERE + "/stains.tsv", "w") as f: f.writelines(found)
