"""What a gun weighs: it lags, swings past, and settles, and still points where you aim.  python3 Scripts/test_weight.py"""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Content", "Python"))
import guns as G, hud_layout as HL, weight as W
n = [0, 0]
def ok(name, good, note=""): n[0] += 1; n[1] += not good; print(("ok    " if good else "FAIL  ") + name, note)
class Hold:
    def __init__(s, gun="Rifle", fps=60): s.w, s.gun, s.fps, s.yaw, s.pitch, s.beat, s.paces = W.Weight(), gun, fps, 0., 0., 0., 0
    def go(s, seconds, turn=0., going=(0., 0., 0.), kind="creep", moving=0., run=0., each=lambda s: None):
        for _ in range(round(seconds * s.fps)):
            s.yaw += turn / s.fps; s.beat += moving * 2.2 / s.fps
            if s.beat >= 1.: s.beat -= 1.; s.paces += 1
            s.w.tick(1. / s.fps, s.gun, s.yaw, s.pitch, going, kind, s.beat, s.paces, moving, run); each(s)
        return s
    def at(s, aim):
        g = G.GUNS[s.gun]; q = G.pose(g, {"aim": aim, "run": 0., "wall": 0.}); hip = g["stance"]["hip"]; s.low = HL.droop(HL.zoomed(HL.TALL, q["fov"])); s.pose = q["gun"]; return s.w.held(q["gun"], aim, hip[1] / math.tan(math.radians(-hip[4])), s.low)
def out(at, x, z): f, _, u = G.spun(*at[3:]); return tuple(at[i] + f[i] * x + u[i] * z for i in range(3))
def miss(at, muzzle, low):
    """How far from the dot the line of the barrel passes, degrees, where it was made to cross."""
    a, b = out(at, muzzle[0], muzzle[1]), out(at, muzzle[0] + 238., muzzle[1]); return math.degrees(math.hypot(b[1] / b[0], b[2] / b[0] + math.tan(math.radians(low))))
ok("every gun has a weight", set(W.WEIGHS) == set(G.GUNS), str(set(W.WEIGHS) ^ set(G.GUNS)))
h = Hold().go(.2, 200.); lag = h.w.x[4]; ok("the gun is late when you turn", lag < -2., f"{lag:.1f}"); most = [0.]; h.go(1., each=lambda s: most.__setitem__(0, max(most[0], s.w.x[4]))); ok("swings past when you stop", .05 < most[0] < 3., f"{most[0]:.2f}"); h.go(1.); ok("and comes to rest", max(map(abs, h.w.x)) < .01, str(h.w.x))
def settle(gun):
    h = Hold(gun).go(.3, 200.); t = 0.
    for i in range(180):
        h.go(1 / 60.)
        if max(map(abs, h.w.x)) > .1: t = i / 60.
    return t, 0
a, b = settle("Derringer")[0], settle("Steam")[0]; ok("a heavy one takes longer about it", b > a * 1.3 and b < 1.2, f"{a:.2f} s, {b:.2f} s"); a, b = abs(Hold("Derringer").go(.12, 200.).w.x[4]), abs(Hold("Steam").go(.12, 200.).w.x[4]); ok("and is later", b > a * 1.2, f"{a:.1f}, {b:.1f}")
x = [Hold(fps=f).go(.5, 200.).w.x[4] for f in (30, 60, 144)]; ok("the same at any frame rate", max(x) - min(x) < .8, str([round(v, 2) for v in x]))
h = Hold(); h.go(.1); h.go(1 / 60., going=(3.4, 0., 0.)); ok("setting off leaves it behind", h.w.x[0] < -1.); h = Hold(); h.go(.1, going=(0, 0, -6.)); h.go(.05); ok("landing drops it", h.w.x[2] < -1., f"{h.w.x[2]:.1f}")
h = Hold(); h.go(.5, 2000.); ok("whatever you do it stays in your hands", all(abs(a) <= b + 1e-9 for a, b in zip(h.w.x, W.MOST)))
for gun in G.GUNS:
    g = G.GUNS[gun]; h = Hold(gun); far, base = [0.], None; h.go(.1); still = Hold(gun); still.go(1 / 60.); still.w.bob = (0,) * 4; still.w.breath = 0.; base = miss(still.at(0.), g["muzzle"], still.low); h.go(2.5, going=(3.4, 0, 0), kind="walk", moving=1.)
    h.go(3., going=(3.4, 0, 0), kind="walk", moving=1., each=lambda s: far.__setitem__(0, max(far[0], miss(s.at(0.), g["muzzle"], s.low)))); ok(gun + ": walking, the barrel stays on the dot", far[0] < base + .35, f"{far[0]:.2f} degrees off at most")
    tip, back = g["sight"], [0.]
    def sights(s, back=back):
        at = s.at(1.); low = math.radians(s.low); eye = s.pose                                                     # the front sight, on the line you look along when nothing moves
        for d in (15., 60.):
            f, _, u = G.spun(*eye[3:]); p = (d * math.cos(low) - eye[0], -eye[1], -d * math.sin(low) - eye[2]); x_, z_ = sum(a * b for a, b in zip(p, f)), sum(a * b for a, b in zip(p, u)); q = out(at, x_, z_); back[0] = max(back[0], math.degrees(math.hypot(q[1] / q[0], (q[2] / q[0] + math.tan(low)) * math.cos(low) ** 2)))
    h.go(1., 150., going=(1.8, .5, 0), moving=1., each=sights); h.w.fired(gun, random.Random(1)); h.go(.3, -150., each=sights); ok(gun + ": down the sights nothing takes them off the spot", back[0] < .12, f"{back[0]:.3f} degrees at most")
print("\n%d checks, %d failed" % tuple(n)); sys.exit(n[1] > 0)
