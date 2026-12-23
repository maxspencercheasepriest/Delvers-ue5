"""Throws somebody in the river and checks that it carries them, drowns them, and lets them out by the steps.  python3 Scripts/test_water.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Content", "Python"))
import water as W
n = [0, 0]
def ok(name, good, note=""): n[0] += 1; n[1] += not good; print(("ok    " if good else "FAIL  ") + name, note)
BED = -400.
def steps(x, y):
    """The steps by the near quay at y = 900: a tread every 34 cm along -y, down from the street. Bed elsewhere, quay outside."""
    if not 5600 < x < 6400: return 0.
    if 5600 < x < 5730 and 900 - 408 < y < 900: return -18.3 * (int((900 - y) / 34) + 1)
    return BED if -2600 < y < 2600 else 0.
def swim(at, want=(0., 0.), dive=False, dt=1 / 60., most=90., until=()):
    """want: a direction, or a function of (time, place)."""
    s = W.Swimmer("LanternRow"); x, y, z = at; t, log, path = 0., [], []; v = (0., 0., -300.)
    while t < most:
        w = want(t, (x, y, z)) if callable(want) else want; g = steps(x, y); g = g if z + 60 > g > z - 60 else None
        st = steps(x + w[0] * 48, y + w[1] * 48) if w != (0., 0.) else None; st = st if st is not None and z + 70 > st > z - 60 else None
        go, said = s.tick(dt, x, y, z, v, g, st, w, dive); log += [(round(t, 2), q) for q in said]; path.append((t, x, y, z, s.health, s.under))
        if any(q in until for q in said) or (go is None and s.swimming is False and t > .5): break
        v = go or (0., 0., -300.); nx, ny = x + v[0] * dt, y + v[1] * dt
        if steps(nx, y) <= z + 52: x = nx
        if steps(x, ny) <= z + 52: y = ny
        z = max(z + v[2] * dt, steps(x, y)); t += dt
    return s, log, path
s, log, p = swim((6000., 0., -120.), until=("drowned",)); when = dict((b, a) for a, b in log)
ok("falling in makes a splash", log[0][1] == "splash", str(log))
ok("you float with your eyes above the water for a while", all(not q[5] for q in p if 3 < q[0] < 20))
ok("the current carries you along +y", p[60 * 10][2] - p[60 * 5][2] > 450, f"{p[600][2] - p[300][2]:.0f} cm in 5 s")
ok("doing nothing drowns you", 40 < when.get("drowned", 0) < 60, str(when))
t = [q[1] for q in log]; ok("you are warned first", t.index("tiring") < t.index("sinking") < t.index("drowned"))
s, log, p = swim((6000., 0., -120.), until=("back",)); ok("and puts you back whole", log[-1][1] == "back" and s.health == 100 and s.air == W.AIR and not s.swimming)
s, log, p = swim((6000., 0., -120.), dive=True, until=("drowned",)); ok("diving starts the clock at once", log[-1][1] == "drowned" and 20 < log[-1][0] < 26, str(log[-1]))
def home(t, at):
    """Across to the near quay, then along to the steps."""
    dx, dy = 5665 - at[0], 0.
    if abs(dx) < 40: dx, dy = dx / 40 * .3, 1.
    d = max(1., (dx * dx + dy * dy) ** .5); return dx / d, dy / d
s, log, p = swim((6000., 200., -120.), home); ok("you can swim to the steps and walk out", log[-1][1] == "out" and s.health == 100, f"{log[-1]} at {p[-1][1:4]}")
s, log, p = swim((6300., -600., -120.), home); ok("even from the far side", log[-1][1] == "out", f"{log[-1]} at {p[-1][1:4]}")
a = swim((6000., 0., -120.), dt=1 / 30., until=("drowned",))[1][-1][0]; b = swim((6000., 0., -120.), dt=1 / 144., until=("drowned",))[1][-1][0]; ok("the same at 30 and 144 frames a second", abs(a - b) < .6, f"{a} {b}")
s = W.Swimmer("Surface"); ok("no river, no swimming", s.tick(.016, 6000, 0, -300, (0, 0, 0)) == (None, []) and s.loud(0, 0) == 0)
s = W.Swimmer("LanternRow"); ok("walking over the bridge is dry", s.tick(.016, 6000, -500, 10, (0, 0, 0)) == (None, []))
ok("the steps down to knee depth are only wet feet", s.tick(.016, 5660, 700, -200, (0, 0, 0), -200)[0] is None)
ok("a bullet meets the river, not the bed", abs(W.struck("LanternRow", (60., 0., 1.), (60., 0., -4.)) - 2.15) < 1e-6)
ok("but not the quay, the bridge above, or anything on the surface", W.struck("LanternRow", (50., 0., 1.), (50., 0., -4.)) is None and W.struck("LanternRow", (60., 0., 3.), (60., 0., 0.)) is None and W.struck("Surface", (60., 0., 1.), (60., 0., -4.)) is None)
DOCK = W.RIVERS["LanternRow"][1]; c, s_ = (f(W.math.radians(DOCK["turn"])) for f in (W.math.cos, W.math.sin)); dock = lambda u, v: (DOCK["at"][0] + u * c - v * s_, DOCK["at"][1] + u * s_ + v * c)
s = W.Swimmer("LanternRow"); ok("the dock basin is deep water too", s.tick(.016, *dock(2000, 1000), DOCK["top"] - 200., (0, 0, 0))[1] == ["splash"] and s.river is DOCK)
ok("and still: it takes you nowhere", all(abs(q) < 1 for q in [s.tick(.016, *dock(2000, 1000), DOCK["top"] - 147., (0, 0, 0))[0] for _ in range(300)][-1][:2]))
s = W.Swimmer("LanternRow"); ok("its quay is dry, and it is quieter than the river", s.tick(.016, *dock(2000, 1900), DOCK["top"] + 115., (0, 0, 0)) == (None, []) and 0 < s.loud(*dock(0, 1900)) < s.loud(6000, 0))
a, b = dock(0, 500), dock(0, 520); ok("a bullet meets it as well", W.struck("LanternRow", (a[0] / 100, a[1] / 100, -7.), (b[0] / 100, b[1] / 100, -11.)) is not None)
import ballistics as B
def shot(slope):
    b = B.Bullet((58., 0., 0.), (0., 1., slope)); met = []
    while b.alive and b.time < 1: met += b.fly(1 / 60., lambda a, c: (lambda d: d is not None and (d, (0., 0., 1.), "MI_Water", "river") or None)(W.struck("LanternRow", a, c)))
    return [(q[0], q[1]) for q in met]
ok("a steep shot stops in it", shot(-.5) == [("hit", "water")]); ok("a shallow one skips", shot(-.07)[:1] == [("glance", "water")])
print(n[0], "checks,", n[1], "failed"); sys.exit(bool(n[1]))
