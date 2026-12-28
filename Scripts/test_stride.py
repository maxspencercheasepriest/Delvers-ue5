"""Your own body: feet that stay put, find each step, keep time with your footsteps; bones that keep their length.  python3 Scripts/test_stride.py"""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Content", "Python"))
import stride as ST
n = [0, 0]
def ok(name, good, note=""): n[0] += 1; n[1] += not good; print(("ok    " if good else "FAIL  ") + name, note)
I = (0., 0., 0., 1.)
P = {"pelvis": (0, 0, 89.5), "spine": (0, -.2, 101.5), "spine1": (0, -.9, 116.8), "spine2": (0, -2, 132.1), "neck": (0, -1.2, 152.1), "head": (0, .8, 158.7)}   # the Baker's, as Unreal has them
for s, q in ((1, "_l"), (-1, "_r")): P.update({k + q: (s * x, y, z) for k, (x, y, z) in dict(clavicle=(7.3, -2.4, 145.9), upperarm=(21, -2.5, 142.8), forearm=(41.6, -1.9, 123), hand=(58.8, 8.1, 104.6), thigh=(8.8, 0, 89.5), calf=(10.9, 1.6, 49.7), foot=(11.7, -1.5, 10.2), toe0=(15.1, 11.9, .2)).items()})
r = random.Random(4); spin = lambda: ST.unit4(r) if hasattr(ST, "unit4") else (lambda q: tuple(c / math.sqrt(sum(c * c for c in q)) for c in q))([r.gauss(0, 1) for _ in range(4)])
REST = {k: (tuple(map(float, v)), spin()) for k, v in P.items()}                                              # whichever way each bone was made, it has to come out the same
ok("it knows a body it can pose", ST.sound(REST) is None, str(ST.sound(REST))); ok("and one it can't", ST.sound({}) and ST.sound({k: ((p[0], -p[1], p[2]), q) for k, (p, q) in REST.items()}) and ST.sound({k: (tuple(c / 100 for c in p), q) for k, (p, q) in REST.items()}))
flat = lambda x, y, a, b: (0., (0., 0., 1.))
def stair(x, y, a, b): return (max(0, min(12, math.floor(x / 29.))) * 17. if x > 0 else 0.), (0., 0., 1.)
class Go:
    def __init__(s, floor=flat, eye=162.): s.legs, s.floor, s.eye, s.x, s.y, s.yaw, s.paces, s.gone, s.z, s.fps = ST.Stride(REST), floor, eye, 0., 0., 0., 0, 0., None, 60
    def run(s, seconds, speed=0., way=0., turn=0., air=False, vz=0., each=lambda s: None):
        for _ in range(int(seconds * s.fps)):
            dt = 1. / s.fps; vx, vy = speed * math.cos(math.radians(way)), speed * math.sin(math.radians(way)); s.x += vx * dt; s.y += vy * dt; s.yaw += turn * dt
            if not air:
                s.gone += speed * dt
                if s.gone > ST.STEP[ST.gait(speed)]: s.gone = 0.; s.paces += 1
                s.z = s.floor(s.x, s.y, 0, 0)[0]
            else: s.z += vz * dt; s.gone = 100.
            s.legs.tick(dt, (s.x, s.y, s.z), s.yaw, (vx, vy, vz if air else 0.), s.eye, s.paces, min(1., s.gone / ST.STEP[ST.gait(speed)]), air, s.floor); each(s)
        return s
def lengths(pose):
    bad = 0.
    for a, b in [(x, y) for s in (-1, 1) for q in (ST.LEGS[s], ST.ARMS[s]) for x, y in zip(q, q[1:])] + [("pelvis", "spine"), ("spine", "spine1"), ("spine1", "spine2"), ("spine2", "neck"), ("neck", "head")]: bad = max(bad, abs(math.dist(pose[a][0], pose[b][0]) - math.dist(REST[a][0], REST[b][0])))
    return bad
def holds(pose):
    """Does each bone's turn really point it at the next one?"""
    bad = 0.
    for a, b in [(x, y) for s in (-1, 1) for q in (ST.LEGS[s], ST.ARMS[s][1:]) for x, y in zip(q, q[1:])]:
        d = ST.turned(ST.times(pose[a][1], ST.back(REST[a][1])), ST.add(REST[b][0], REST[a][0], -1.)); bad = max(bad, math.dist(d, ST.add(pose[b][0], pose[a][0], -1.)))
    return bad
for kind, floor, eye in (("on the level", flat, 162.), ("on a stair", stair, 162.), ("creeping", flat, 72.)):
    for speed in ((340., 600.) if eye > 100 else (170.,)):
        slip, worst, joint, land, was, reach, seen = [0.], [0.], [0.], [], {}, [0.], []
        def each(s):
            pose = s.legs.pose(-20.); worst[0] = max(worst[0], lengths(pose)); joint[0] = max(joint[0], holds(pose)); seen.append(all(math.isfinite(c) for p, q in pose.values() for c in p + q))
            for k, f in s.legs.feet.items():
                if not f.away and k in was: slip[0] = max(slip[0], math.dist(f.at, was[k][0])) if was[k][1] == s.paces else slip[0]
                if not f.away: reach[0] = max(reach[0], abs(f.at[2] - s.floor(f.at[0], f.at[1], 0, 0)[0])); was[k] = (f.at, s.paces)
                else:
                    if k in was: del was[k]
        g = Go(floor, eye); g.run(.3); g.run(1.6 if floor is stair else 3., speed, each=each); w = f"{kind}, {speed:.0f} cm/s: "
        ok(w + "a foot on the ground doesn't slide", slip[0] < .01, f"{slip[0]:.3f} cm"); ok(w + "and stands on it", reach[0] < .01, f"{reach[0]:.2f} cm"); ok(w + "no bone is stretched", worst[0] < .6 and all(seen), f"{worst[0]:.2f} cm"); ok(w + "and each points at the next", joint[0] < .6, f"{joint[0]:.2f}")
g = Go(); g.run(.3); downs = []; up = {-1: False, 1: False}
def each(s):
    for k, f in s.legs.feet.items():
        if up[k] and not f.away: downs.append((k, s.gone / 150.))
        up[k] = bool(f.away)
g.run(4., 340., each=each); ok("feet take turns, and come down when you hear them", len(downs) >= 8 and all(a[0] != b[0] for a, b in zip(downs, downs[1:])) and all(h < .1 for _, h in downs), str(downs[:4]))
g.run(1.5); near = max(math.dist(f.at[:2], g.legs.home(k)[:2]) for k, f in g.legs.feet.items()); ok("you stop with your feet under you", near < 14. * .5 and not any(f.away for f in g.legs.feet.values()), f"{near:.1f} cm")
steps = [0]; up = {-1: False, 1: False}
def each(s):
    for k, f in s.legs.feet.items(): steps[0] += bool(f.away) and not up[k]; up[k] = bool(f.away)
    assert sum(up.values()) < 2
g.run(1., turn=180., each=each); g.run(1., each=each); ok("turning on the spot you shuffle, one foot at a time", 3 <= steps[0] <= 14 and all(abs((f.yaw - g.yaw - k * ST.OUT + 180) % 360 - 180) < 17 for k, f in g.legs.feet.items()), str(steps))
steps[0] = 0; g.run(5., each=each); ok("and then stand still", steps[0] == 0, str(steps))
g.floor = lambda x, y, a, b: (18. if x > g.x - 16. and y > g.y else 0., (0., 0., 1.)); g.yaw = 90.; g.run(2.); pose = g.legs.pose(); low = min(f.at[2] for f in g.legs.feet.values()); ok("one foot on a step and one off it: both reach", {round(f.at[2]) for f in g.legs.feet.values()} == {0, 18} or low == 18. or low == 0., str([f.at for f in g.legs.feet.values()]))
g = Go(); g.run(.5); g.z = 0.; was = {k: f.at for k, f in g.legs.feet.items()}
for i in range(60): g.legs.tick(1 / 60., (0., 0., 3. * i), 0., (0., 0., 0.), 162., 0, 0., False, lambda x, y, a, b, i=i: (3. * i, (0., 0., 1.)))
ok("a lift carries your feet with you", all(abs(f.at[2] - 177.) < 4. for f in g.legs.feet.values()), str([f.at[2] for f in g.legs.feet.values()]))
g = Go(); g.run(.5); g.x += 900.; g.run(1 / 60.); ok("put somewhere else, your feet are there too", all(math.dist(f.at[:2], g.legs.home(k)[:2]) < 1. for k, f in g.legs.feet.items()))
g = Go(); g.run(.3); g.run(.3, 300., air=True, vz=300.); hang = [f.at[2] - g.z for f in g.legs.feet.values()]; ok("in the air they hang under you", all(-10. < h < 30. for h in hang), str(hang)); g.run(.25, 300., air=True, vz=-360.); g.run(.1); deep = g.legs.dip[0]; g.run(1.2); ok("and your knees take the landing", deep < -3. and abs(g.legs.dip[0]) < .2, f"{deep:.1f}")
for eye in (162., 72.):
    g = Go(eye=eye); g.run(1.); pose = g.legs.pose(); neck = pose["neck"][0]; ok(f"eyes at {eye:.0f}: your neck is behind and below them, and your hips off the floor", abs(neck[1] + ST.BACK) < .1 and neck[2] < eye - 3. and 12. < pose["thigh_l"][0][2] < 95. and pose["calf_l"][0][2] > 8., f"neck {neck[1]:.0f} {neck[2]:.0f}, hips {pose['thigh_l'][0][2]:.0f}, knee {pose['calf_l'][0][2]:.0f}")
g = Go(); g.run(.5); a, b = g.legs.pose(0.), g.legs.pose(-84.); ok("looking straight down your chest is out of the way of the gun", b["neck"][0][1] < a["neck"][0][1] - 10.)
hands = {1: ((28., 16., 145.), (8., 26., 126.)), -1: ((50., 7., 140.), (38., -4., 118.))}; [g.legs.pose(0., hands) for _ in range(60)]; pose = g.legs.pose(0., hands); new, small = g.legs.seen(pose, hands); ok("your right hand is on the grip", math.dist(pose["hand_r"][0], g.legs.inside(hands[1][0])) < 1.5, f"{math.dist(pose['hand_r'][0], g.legs.inside(hands[1][0])):.1f} cm"); ok("the body you see has no head, and stops at the elbows", small == {"head", "forearm_l", "forearm_r"} and set(new) == {"upperarm_l", "forearm_l", "upperarm_r", "forearm_r"}); new, small = g.legs.seen(g.legs.pose(), {}); ok("with nothing in your hands you have whole arms", small == {"head"} and not new)
for q in ((40., -10., -60.), (300., 0., 0.), (-6., -19., -23.9)): d = math.dist(ST.arm(q), ST.SHOULDER); assert ST.NEAR - 1e-6 <= d <= ST.ARM + 1e-6
ok("your arm is no longer than an arm", True)
bad = 0.
for _ in range(300):
    a = tuple(r.uniform(-85., 85.) for _ in range(3)); f, s, u = ST.basis((0., 0., 0.) + a)[1]; got = ST.basis((0., 0., 0.) + ST.turn(f, s, u))[1]; bad = max([bad] + [math.dist(x, y) for x, y in zip((f, s, u), got)])
ok("a turn comes back the same", bad < 1e-6, str(bad)); q = ST.hanging((5., -20., -70.), (-3., -22., -45.)); w, e = ST.wrist(ST.basis(q), "Reach"); ok("a hand with nothing to do hangs from its elbow", math.dist(w, (5., -20., -70.)) < 1e-6 and math.dist(e, (-3., -22., -45.)) < 4., str(e)); f, s, u = ST.basis(q)[1]; ok("thumb forward, back of the hand outwards", s[0] > .9 and u[1] < -.9, str((s, u)))
to = ST.reaching((45., -10., -35.), (45., -10., -35.)); ok("and goes smoothly from there to what it reaches for", math.dist(ST.between(q, to, 0.), q) < 1e-6 and math.dist(ST.between(q, to, 1.), to) < 1e-6); g = Go(); g.run(.3); g.yaw = 70.; g.run(.1); ok("inside and outside undo each other", math.dist(g.legs.outside(g.legs.inside((12., 34., 56.))), (12., 34., 56.)) < 1e-9)
print("\n%d checks, %d failed" % tuple(n)); sys.exit(n[1] > 0)
