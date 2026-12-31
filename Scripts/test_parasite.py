"""Does the parasite walk on floors, walls and ceilings, round corners inside and out, and stop where it should? A few boxes to climb, no Unreal.
  python3 Scripts/test_parasite.py        with --map it also climbs about the real streets for a minute (needs bpy)"""
import math, os, random, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(ROOT, "Content", "Python"), os.path.join(ROOT, "Art")]
import parasite as P
n = [0, 0]
def ok(name, good, note=""): n[0] += 1; n[1] += not good; print(("ok    " if good else "FAIL  ") + name, note)
def box(lo, hi, holds=True, inside=False):
    """A solid block, or with inside a room seen from within."""
    def hit(a, b):
        t0, t1, face, out = 0., 1., None, None
        for k in range(3):
            d = b[k] - a[k]
            if abs(d) < 1e-12:
                if not lo[k] < a[k] < hi[k]: return None
                continue
            u, v = (lo[k] - a[k]) / d, (hi[k] - a[k]) / d; s = -1. if d > 0 else 1.; u, v = min(u, v), max(u, v)
            if u > t0: t0, face = u, tuple(s if j == k else 0. for j in range(3))
            if v < t1: t1, out = v, tuple(s if j == k else 0. for j in range(3))
        if t0 > t1: return None
        t, f = (t1, out) if inside else (t0, face)
        return None if f is None else (t, tuple(p + (q - p) * t for p, q in zip(a, b)), f, holds)
    return hit
def world(*things):
    def hit(a, b): got = [h for h in (t(a, b) for t in things) if h]; return min(got)[1:] if got else None
    return hit
def go(c, hit, seconds, dt=1 / 60., **k):
    said = []
    for _ in range(round(seconds / dt)):
        s = c.tick(dt, hit, **k)
        if s: said.append(s)
        k["leap"] = False
        assert abs(P.dot(c.f, c.n)) < 1e-6 and abs(P.dot(c.up, c.on)) < 1e-6 and all(math.isfinite(q) for q in c.at + c.up + c.on)
    return said
near = lambda a, b, r=.02: math.dist(a, b) < r
ROOM = box((-4., -4., 0.), (4., 4., 3.), inside=True)
if __name__ == "__main__":
    c = P.Crawler((0., 0., 1.4), (1., 0., -.2), (3., 0., 0.)); said = go(c, world(ROOM), 1.5)
    ok("it lands on the floor", c.v is None and near(c.n, (0, 0, 1)) and abs(c.at[2]) < .001 and "land" in said, c.at)
    x = c.at[0]; go(c, world(ROOM), (4. - x) / P.WALK + .5, ahead=1.); ok("it goes up a wall it walks into", near(c.n, (-1, 0, 0)) and near(c.f, (0, 0, 1)) and c.at[2] > .5, (c.at, c.f))
    go(c, world(ROOM), 3. / P.WALK, ahead=1.); ok("and on to the ceiling, upside down", near(c.n, (0, 0, -1)) and near(c.f, (-1, 0, 0)) and abs(c.at[2] - 3.) < .001, (c.at, c.f))
    go(c, world(ROOM), 1.); ok("where it can stay", c.v is None and near(c.up, (0, 0, -1), .05)); ok("its right is still on its right", near(c.right, P.cross(c.n, c.f)))
    said = go(c, world(ROOM), 1.5, leap=True); ok("a leap from there drops it to the floor", near(c.n, (0, 0, 1)) and "land" in said, c.at)
    # round the outside of a block
    FLOOR, BLOCK = box((-50., -50., -1.), (50., 50., 0.)), box((2., -2., 0.), (4., 2., 1.5)); W = world(FLOOR, BLOCK)
    c = P.Crawler((0., 0., .2), (1., 0., 0.)); go(c, W, .5); seen = []
    for _ in range(300):
        go(c, W, 1 / 30., ahead=1.)
        if not seen or not near(seen[-1], c.n): seen.append(c.n)
    ok("up a block, over the top, down the far side and off along the floor", [tuple(round(q) for q in s) for s in seen] == [(0, 0, 1), (-1, 0, 0), (0, 0, 1), (1, 0, 0), (0, 0, 1)] and near(c.f, (1, 0, 0)), seen)
    c = P.Crawler((3., 0., 1.6), (0., 1., 0.)); go(c, W, .5); c.look(37., 0.); go(c, W, 6., ahead=1., side=.5); ok("the same across a corner of it", c.v is None and c.at[2] < .01, (c.at, c.n))
    # what it can't hold
    c = P.Crawler((0., 0., .2), (1., 0., 0.)); go(c, world(FLOOR, box((2., -2., 0.), (4., 2., 3.), False)), 3., ahead=1.); ok("it won't climb what it can't hold", c.stuck and near(c.n, (0, 0, 1)) and c.at[0] < 2.)
    SHELF = box((-1., -1., 1.), (1., 1., 1.004)); c = P.Crawler((0., 0., 1.2), (1., 0., 0.)); go(c, world(FLOOR, SHELF), .4); go(c, world(FLOOR, SHELF), 2., ahead=1.); ok("on something thin it stops at the edge, or gets round it", c.alive and all(math.isfinite(q) for q in c.at), (c.at, c.n))
    gone = [FLOOR, BLOCK]; H = lambda a, b: world(*gone)(a, b); c = P.Crawler((3., 0., 1.6), (1., 0., 0.)); go(c, H, .5); gone.pop(); go(c, H, 1.); ok("when what it stands on goes, it falls", c.v is None and abs(c.at[2]) < .01, c.at)
    # its limits
    c = P.Crawler((0., 0., .1), (1., 0., 0.)); go(c, world(FLOOR), .3); said = go(c, world(box((-500., -5., -1.), (500., 5., 0.))), 25., ahead=1., fast=True, home=(0., 0., 0.)); ok("it stops at the end of its tether", "far" in said and P.TETHER - .2 < c.at[0] <= P.TETHER + .01, c.at[0])
    LONG = world(box((-500., -5., -1.), (500., 5., 0.))); go(c, LONG, 1., ahead=-1., home=(0., 0., 0.)); ok("and can turn back", c.at[0] < P.TETHER - 1.)
    said = go(c, LONG, P.LIFE); ok("it dies in the end", not c.alive and said == ["dead"]); c = P.Crawler((0., 0., 5.), (1., 0., 0.)); ok("falling for ever, it is lost", go(c, lambda a, b: None, 7.) == ["lost"])
    # what you see
    for seed in range(20):
        r = random.Random(seed); c = P.Crawler((0., 0., 1.), (r.uniform(-1, 1), r.uniform(-1, 1), 0.)); W = world(ROOM, box((1., 1., 0.), (2., 2., 1.)), box((-3., -2., 1.), (-2., 0., 3.))); worst, bad = 0., 0
        for k in range(900):
            if k % 30 == 0: a, s, q = r.choice((1., 1., 1., 0., -1.)), r.choice((-1., 0., 0., 1.)), r.uniform(-3, 3)
            up = c.up; c.look(q, r.uniform(-1, 1)); c.tick(1 / 30., W, a, s, r.random() < .5, r.random() < .02); e, way, _ = c.eye(W); worst = max(worst, math.degrees(math.acos(max(-1., min(1., P.dot(up, c.up)))))); bad += not all(l - .01 < v < h + .01 for v, l, h in zip(e, (-4., -4., 0.), (4., 4., 3.)))
            bad += not all(l - .02 < v < h + .02 for v, l, h in zip(c.at, (-4., -4., 0.), (4., 4., 3.)))
        if bad or worst > 60.: break
    ok("wandering a room for ten minutes it never leaves it, nor does your view, and nothing jumps", not bad and worst <= 60., (seed, bad, round(worst)))
    ok("its feet keep up with it", P.move(0., False)[0] == "Idle" and P.move(P.WALK, False)[0] == "Walk" and P.move(P.RUN, False)[0] == "Run")
    if "--map" in sys.argv:
        import time, rays, numpy as np
        M = rays.Map("lantern_row"); cost = [0]
        def real(a, b):
            cost[0] += 1; o, d = np.array((a[0], -a[1], a[2])), np.array((b[0] - a[0], a[1] - b[1], b[2] - a[2])); L = np.linalg.norm(d)
            if L < 1e-9: return None
            h = M.hit(o, d / L, L)
            return h and (tuple(p + (q - p) * h[0] / L for p, q in zip(a, b)), (h[2][0], -h[2][1], h[2][2]), True)
        r = random.Random(5); spots = [s for s in M.stand if -20 < s[0] < 60 and abs(s[1]) < 30]; t0, runs, lost, stuck, frames, high, walls, roofs, all_ = time.time(), 0, 0, 0, 0, 0., 0, 0, 0.
        while time.time() - t0 < 45.:
            x, y, z = r.choice(spots); c = P.Crawler((x, -y, z + .4), (r.uniform(-1, 1), r.uniform(-1, 1), 0.)); runs += 1
            for k in range(300):
                if k % 40 == 39: c.look(r.uniform(-60, 60), 0.)
                was = c.at; c.tick(1 / 30., real, 1., 0., k % 80 > 40); frames += 1; stuck += c.stuck; walls += abs(c.n[2]) < .5; roofs += c.n[2] < -.5; high = max(high, c.at[2] - z); all_ += math.dist(was, c.at)
                if not c.alive or c.at[2] < z - 15.: lost += 1; break
                if time.time() - t0 > 50.: break
        print("real streets: %d runs, %d frames, %.0f m walked, %.0f%% on walls, %.0f%% on ceilings, highest %.1f m up, stopped %.1f%% of the time, fell out of the world %d times, %.1f feels a frame" % (runs, frames, all_, 100. * walls / frames, 100. * roofs / frames, high, 100. * stuck / frames, lost, cost[0] / frames))
        ok("on the real streets it climbs, seldom sticks and never falls out", walls and lost == 0 and stuck / frames < .15)
    print("%d of %d checks passed" % (n[0] - n[1], n[0])); sys.exit(bool(n[1]))
