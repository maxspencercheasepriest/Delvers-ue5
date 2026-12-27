"""Runs the real lifts (Content/Python/lifts.py) to their real timetable against a stand-in for Unreal: each comes down gently, counts while you stand in it and not beside it,
carries you up without a jump, and has gone from sight by the time it can be rung for again.  python3 Scripts/test_lifts.py"""
import math, os, sys, types
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "Content", "Python")); sys.modules.setdefault("unreal", types.ModuleType("unreal"))
import districts, lifts, trip
n = [0, 0]
def ok(name, good, note=""): n[0] += 1; n[1] += not good; print(("ok    " if good else "FAIL  ") + name, note)
class Actor:
    def __init__(s): s.hidden, s.solid, s.at, s.yaw = False, True, None, 0.
    def set_actor_hidden_in_game(s, v): s.hidden = v
    def set_actor_enable_collision(s, v): s.solid = v
    def set_actor_location_and_rotation(s, v, r, a, b): s.at, s.yaw = v, r
world = {"Lift_%s_%s" % (k, w): Actor() for k in lifts.CARS for w in ("Car", "Lamp")}
U = types.SimpleNamespace(GameplayStatics=types.SimpleNamespace(get_all_actors_with_tag=lambda w, t: [w[t]] if t in w else []), Vector=lambda x, y, z: (x, y, z), Rotator=lambda roll, pitch, yaw: yaw)
ways = [w for w in trip.ways() if isinstance(w, trip.Lift)]; ok("all four are on the map", {w.name for w in ways} == set(lifts.CARS), [w.name for w in ways])
all_ = lifts.Lifts(world, U, ways); ok("nothing to see or bump into before you ring", all(a.hidden for a in world.values()) and not any(world["Lift_%s_Car" % w.name].solid for w in ways))
meshes = os.path.join(ROOT, "Art", "Meshes"); ok("every cage has its model", all(os.path.isfile(os.path.join(meshes, "SM_%s.fbx" % c[0])) for c in lifts.CARS.values()))
def run(w, where):
    w.state, w.left, w.aboard, w.riding = "idle", 0., 0., False; w.call(); said, seen = [], []; dt = 1 / 60.; t = 0.
    while t < 140:
        t += dt; q = w.tick(dt, where(w)); h = all_.tick(w); seen.append((w.state, h, world["Lift_%s_Car" % w.name].hidden, world["Lift_%s_Car" % w.name].solid)); said += [(q, t)] if q else []
        if q == "out" or w.state == "idle": break
    return said, seen
for w in ways:
    c, s = math.cos(math.radians(w.yaw)), math.sin(math.radians(w.yaw)); spot = lambda u, v: (w.at[0] + u * c - v * s, w.at[1] + u * s + v * c, w.at[2] + .1); half = lifts.CARS[w.name][1]
    said, seen = run(w, lambda w: w.at); ok(w.name + " comes, counts and carries you up", [q for q, _ in said] == ["here", "leaving", "out"] and abs(said[1][1] - said[0][1] - 5.) < .1, [(q, round(t, 1)) for q, t in said])
    down = [x[1] for x in seen if x[0] == "coming" and x[1] is not None]; up = [x[1] for x in seen if x[0] == "leaving"]
    ok(w.name + " comes down out of sight and stops gently", down[0] > 45. and down[-1] < .01 and max(a - b for a, b in zip(down, down[1:])) < .1, f"from {down[0]:.0f} m")
    ok(w.name + " never jumps on the way up", max(b - a for a, b in zip(up, up[1:])) < .1 and min(b - a for a, b in zip(up, up[1:])) >= 0. and up[1] < .01, f"to {up[-1]:.0f} m")
    ok(w.name + " can be seen the whole way, and is only solid when it is down or you are in it", not any(x[2] for x in seen if x[0] == "leaving") and not any(x[3] for x in seen if x[0] == "coming") and all(x[3] for x in seen if x[0] in ("open", "leaving")))
    corner = half - .25; ok(w.name + " counts in the corners, but not outside", all(w.inside(spot(u, v)) for u in (-corner, corner) for v in (-corner, corner)) and not any(w.inside(spot(*q)) for q in ((half + .3, 0), (-half - .3, 0), (0, half + .3), (0, -half - .3))))
    said, seen = run(w, lambda w: spot(0, 9)); ok(w.name + " goes without you, and can be rung for again", [q for q, _ in said] == ["here", "gone"] and w.state == "idle" and world["Lift_%s_Car" % w.name].hidden and w.call(), said)
    here = districts.of(w.at[0], w.at[1], w.at[2] + 1); ok(w.name + "'s shaft is drawn the whole way up", all(districts.of(w.at[0], w.at[1], w.at[2] + h) == here for h in range(1, int(up[-1]) + 3)), here)
    w.state, w.aboard, w.left, w.riding = "open", 0., 9., False; [w.tick(.1, w.at) for _ in range(40)]; a = w.count; w.tick(.1, spot(0, 5)); w.tick(.1, w.at); ok(w.name + " starts the count again if you step out", a == 1 and w.count == 5, (a, w.count))
print(n[0], "checks,", n[1], "failed"); sys.exit(bool(n[1]))
