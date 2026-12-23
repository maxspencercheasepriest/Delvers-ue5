"""Checks that every gun points where its bullets go, on any shape of screen: from the hip the line of the barrel runs through the dot,
down the sights the front sight stands on the line of the lower third.  python3 Scripts/test_aim.py"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Content", "Python"))
import guns as G, hud_layout as HL
n = [0, 0]
def ok(name, good, note=""): n[0] += 1; n[1] += not good; print("FAIL  " + name, note) if not good else None
def out(at, x, z):
    """A point of the gun, x forward and z up from its grip, as (forward, right, up) from your eye."""
    f, s, u = G.spun(*at[3:]); return tuple(at[i] + f[i] * x + u[i] * z for i in range(3))
def screen(p, tall): return p[1] / p[0] / tall / 2, p[2] / p[0] / tall / 2  # in screen heights from the middle
for tall in (9 / 16., .72, .625, 9 / 21., .8):
    for name, g in G.GUNS.items():
        q = G.pose(g, {"aim": 0., "run": 0., "wall": 0.}, tall=tall); x, z = g["muzzle"]
        a, b = screen(out(q["gun"], x, z), tall), screen(out(q["gun"], x + 1e6, z), tall); t = a[0] / (a[0] - b[0]); y = a[1] + (b[1] - a[1]) * t
        ok(f"{name} hip, screen {tall:.2f}", abs(y + HL.DROP) < .004 and 0 < t < 1, f"line of the barrel is at {y:+.3f}, dot at {-HL.DROP:+.3f}")
        q = G.pose(g, {"aim": 1., "run": 0., "wall": 0.}, tall=tall); wide = HL.zoomed(tall, q["fov"]); low = math.radians(HL.droop(wide))
        s = g["sight"]; f = G.spun(*s[3:])[0]
        for d in (30., 60.):  # a point d ahead on the line of sight stays on the lower-third line
            p = (d * math.cos(low), 0., -d * math.sin(low)); y = screen(p, wide)[1]; ok(f"{name} sights, screen {tall:.2f}", abs(y + HL.DROP) < 1e-6, f"{y}")
        back = HL.lowered(*s, by=math.degrees(low)); ok(f"{name} is lowered with the view", max(abs(a - b) for a, b in zip(back, q["gun"])) < 1e-6)
        h = out(s, g["muzzle"][0], 0.); ok(f"{name} lies along the middle", abs(h[1]) < 1e-6)
print(n[0], "checks,", n[1], "failed"); sys.exit(bool(n[1]))
