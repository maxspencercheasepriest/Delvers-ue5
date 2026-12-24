"""Fires the rifle at made-up walls and checks the bullet behaves.  python3 Scripts/test_shots.py"""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Content", "Python"))
import ballistics as B
n = [0, 0]
def ok(name, good, note=""): n[0] += 1; n[1] += not good; print(("ok    " if good else "FAIL  ") + name, note)
def slabs(*walls):
    """walls = (front x, back x, material), all facing -x; only front faces count, like Unreal."""
    def trace(a, b):
        best, L = None, B.size(B.add(b, a, -1.)); w = B.unit(B.add(b, a, -1.))
        for x0, x1, m in walls:
            for x, f in ((x0, -1.), (x1, 1.)):
                if w[0] * f < 0:
                    d = (x - a[0]) / w[0]
                    if 0 <= d <= L and (best is None or d < best[0]): best = (d, (f, 0., 0.), m, m)
        return best
    return trace
def fire(trace, way=(1., 0., 0.), dt=1 / 60., spread=0., seed=1):
    b = B.Bullet((0., 0., 1.6), way, spread, rnd=random.Random(seed)); met = []
    while b.alive: met += [(m, b.time, b.drop()) for m in b.fly(dt, trace)]
    return b, met
for d in (10, 25, 50, 75, 100, 150):
    b, m = fire(slabs((d, d + 1, "MI_Stone"))); (what, k, at, f, v, t), time, drop = m[0]; h = (at[2] - 1.6) * 100; print(f"      {d:4d} m: {time:.3f} s, {v:.0f} m/s, {h:+.1f} cm")
    ok(f"stone stops it at {d} m", what == "hit" and len(m) == 1 and abs(at[0] - d) < .01)
    if d == 50: ok("sights are dead on at 50 m", abs(h) < .5, f"{h:.2f} cm")
    ok("arrival time matches the formula", abs(time - B.flight(d)[0]) < .02)
def at100(dt): b, m = fire(slabs((100, 101, "MI_Brick")), dt=dt); return m[0][0][2][2]
ok("same shot at 20, 60 and 144 frames a second", max(abs(at100(1 / f) - at100(1 / 60)) for f in (20, 30, 144)) < .002)
b, m = fire(slabs((20, 20.04, "MI_Planks"), (22, 23, "MI_Stone"))); ok("goes through a 4 cm plank and hits the wall behind", [q[0][0] for q in m] == ["through", "out", "hit"], str([round(q[0][4]) for q in m]))
b, m = fire(slabs((20, 20.30, "MI_Planks"))); ok("a 30 cm beam stops it", [q[0][0] for q in m] == ["hit"])
b, m = fire(slabs((5, 5.03, "MI_Pane"), (6, 6.03, "MI_Pane"), (9, 10, "MI_Iron"))); ok("two panes then iron", [q[0][0] for q in m] == ["through", "out", "through", "out", "hit"])
b, m = fire(slabs(*((6 + i, 6.05 + i, "MI_Planks") for i in range(12)), (30, 31, "MI_Stone"))); ok("enough planks wear it out", m[-1][0][1] == "wood" and m[-1][0][0] == "hit")
def left(gun, *walls): b, m = fire2(gun, slabs(*walls, (30, 31, "MI_Stone"))); return b.power if m[-1][1] == "stone" else 0.
def fire2(gun, trace):
    b = B.Bullet((0., 0., 1.6), (1., 0., 0.), 0., gun=gun); met = []
    while b.alive: met += b.fly(1 / 60., trace)
    return b, met
import guns as G
one = {g: left(G.GUNS[g]["ballistics"], (6, 6.04, "MI_Planks")) for g in G.GUNS}; ok("every bullet gets through a 4 cm board and does less harm after it", all(.3 < p < .95 for g, p in one.items() if g != "Harpoon"), str({g: round(p, 2) for g, p in one.items()}))
R_ = B.RIFLE; ok("more wood takes more", 1. > left(R_, (6, 6.03, "MI_Planks")) > left(R_, (6, 6.10, "MI_Planks")) > left(R_, (6, 6.10, "MI_Planks"), (7, 7.10, "MI_Planks")) > 0.)
ok("a bare sheet of wood counts as a board", left(R_, (6, 6.001, "MI_Panel")) == left(R_, (6, 6.02, "MI_Panel")) < 1. or abs(left(R_, (6, 6.001, "MI_Panel")) - left(R_, (6, 6.025, "MI_Panel"))) < .01)
ok("glass takes nothing off it", left(R_, (6, 6.003, "MI_Pane")) == 1.); ok("panelling on brick doesn't let it through", left(R_, (6, 6.03, "MI_Panel"), (6.03, 6.10, "MI_Brick")) == 0.)
def floor(a, b): return ((a[2]) / ((a[2] - b[2]) / B.size(B.add(b, a, -1.))), (0., 0., 1.), "MI_Cobble", "floor") if a[2] > 0 >= b[2] else None
b, m = fire(floor, (1., 0., -.08)); ok("skips off cobbles at a shallow angle", m[0][0][0] == "glance" and b.at[0] > m[0][0][2][0] + 5)
b, m = fire(floor, (1., 0., -.8)); ok("buries itself at a steep one", m[0][0][0] == "hit")
b, m = fire(lambda a, c: None, (0., 0., 1.)); ok("firing straight up ends", not b.alive)
hits = [fire(slabs((25, 26, "MI_Stone")), spread=1.1, seed=s)[1][0][0][2] for s in range(300)]; r = [math.hypot(q[1], q[2] - 1.6 - .04) for q in hits]; ok("hip fire at 25 m stays in the cone", max(r) < 25 * math.tan(math.radians(1.1)) + .03, f"widest {max(r) * 100:.0f} cm")
ok("every kit material is known or solid", all(B.kind("MI_" + k) in B.STUFF for k in list(B.KIND) + ["Brick", "Whatever", "None"]))
def duel(gap=40., aside=0., late=0., dt=1 / 60., spread=0., seed=1, way=None):
    """Two people facing each other along x. late: how much later the second one fires."""
    air, r, seen, t = B.Air(), random.Random(seed), [], 0.
    one = B.Bullet((0., 0., 1.6), (1., 0., 0.), spread, rnd=r); two = B.Bullet((gap, aside, 1.6), way or (-1., 0., 0.), spread, rnd=r); air.add(one)
    if not late: air.add(two); late = None
    while air.bullets and t < 2:
        seen += air.fly(dt, lambda a, b: None); t += dt
        if late is not None and t >= late - 1e-9: air.add(two); late = None
    return [m for _, m in seen if m[0] == "clash"]
c = duel(); ok("two bullets head on destroy each other", len(c) == 2 and abs(c[0][2][0] - 20) < .5 and B.size(B.add(c[0][2], c[1][2], -1.)) < .012, f"met at {c[0][2][0]:.1f} m" if c else "")
ok("11 mm apart they touch, 13 mm apart they pass", len(duel(aside=.011)) == 2 and not duel(aside=.013))
ok("it doesn't depend on the frame rate", all(len(duel(aside=.009, dt=1 / f)) == 2 for f in (20, 30, 60, 144, 240)))
ok("firing later still counts if they meet in the air", len(duel(late=.05)) == 2)
ok("crossing the same place at different moments doesn't", not duel(gap=20., aside=20., way=(0., -1., 0.), late=.05))
N = 20000; hit = sum(bool(duel(spread=B.SPREAD["aim"], seed=s, dt=1 / 60.)) for s in range(N)); print(f"      two people 40 m apart, both aiming perfectly down each other's barrel and firing at the same instant: {100 * hit / N:.1f}% of the time")

# nine pellets from one cartridge all get away from the muzzle; two people's bullets can still meet
air, cart = B.Air(), object()
for _ in range(9):
    b = B.Bullet((0., 0., 0.), (1., 0., 0.), 2., gun=dict(speed=370., drag=.012, zero=20., keep=70.))
    b.shot = cart
    air.add(b)
air.fly(.03, lambda a, b: None)
assert len(air.bullets) == 9
print(n[0], "checks,", n[1], "failed"); sys.exit(n[1] > 0)
