"""Runs the real train (Content/Python/train.py) to its real timetable, along the real track, against a stand-in for Unreal: it comes in smoothly, stands where the
map says you board it, spares whoever is on the platform or in a carriage, and is out of sight in time.  python3 Scripts/test_train.py"""
import math, os, sys, types
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "Content", "Python")); sys.modules.setdefault("unreal", types.ModuleType("unreal"))
import sound_map, train, trip
n = [0, 0]
def ok(name, good, note=""): n[0] += 1; n[1] += not good; print(("ok    " if good else "FAIL  ") + name, note)
class Actor:
    def __init__(s): s.hidden, s.solid, s.at, s.yaw = True, True, None, 0.
    def set_actor_hidden_in_game(s, v): s.hidden = v
    def set_actor_enable_collision(s, v): s.solid = v
    def set_actor_location_and_rotation(s, v, r, a, b): s.at, s.yaw = v, r
world = {"Train_" + k: Actor() for k in ["Car%d" % i for i in range(3)] + [q[0] for q in train.LAMPS] + ["Smoke%d" % i for i in range(len(train.SMOKE))]}
U = types.SimpleNamespace(GameplayStatics=types.SimpleNamespace(get_all_actors_with_tag=lambda w, t: [w[t]] if t in w else []), Vector=lambda x, y, z: (x, y, z), Rotator=lambda roll, pitch, yaw: yaw)
way = next(w for w in trip.ways() if w.name == "carriage"); ok("the map has a lever to call it", isinstance(way, trip.Train))
t = train.Train(world, U); way.inside = t.inside; cars = [world["Train_Car%d" % i] for i in range(3)]
ok("nothing to see or bump into before it is called", all(a.hidden for a in world.values()) and not any(a.solid for a in cars) and not t.hits(*way.at) and not t.inside(way.at))
m = sound_map.SoundMap(); list(m.load(os.path.join(ROOT, "Content", "Data", "underground_sound.tsv")))
floor = [p for p in (m.at.values() if isinstance(m.at, dict) else m.at) if math.dist(p[:2], way.at[:2]) < 70 and abs(p[2] + 7.) < .15]
ok("there are places on the platforms to check", len(floor) > 200, len(floor))
line = [t.line.place(s)[0] for s in range(0, int(t.line.at[-1]))]; edge = [p for p in floor if min(math.dist(p[:2], q[:2]) for q in line) < 3.2]
def ride(rider):
    """One call. rider(way) says where they stand; returns the frames and what was said."""
    way.state, way.left = "idle", 0.; way.call(); frames, said = [], []; dt = 1 / 60.
    for _ in range(int(80 / dt)):
        t.tick(way, dt); frames.append((way.state, way.left, t.speed, t.moved, [tuple(q[0]) for q in t.where], t.shown, t.front)); s, _ = way.tick(dt, rider(way)); said += [s] if s else []
        for p in edge: bad.update([p] if t.speed > .8 and t.hits(*p) else [])
        if s == "out" or way.state == "idle": break
    return frames, said
bad = set(); frames, said = ride(lambda w: way.at)
ok("it comes, you get in, and it takes you out", said == ["here", "leaving", "out"], said)
ok("nobody on the platform is hit", edge and not bad, f"{len(edge)} places along the edge, {len(bad)} hit")
coming = [f for f in frames if f[0] == "coming"]; seen = [f for f in coming if f[5]]
ok("it appears with time to see it come in", 10 < seen[0][1] < 25, f"{seen[0][1]:.0f} s before it stops")
step = max(math.dist(a[4][i], b[4][i]) for a, b in zip(seen, seen[1:]) for i in range(3)); ok("it never jumps", step < .3, f"{step:.2f} m in a frame at most")
ok("it stops gently", all(b[2] <= a[2] + 1e-6 for a, b in zip(coming, coming[1:])) and coming[-1][2] < .1)
stood = next(f for f in frames if f[0] == "open"); ok("it stands level with the platform, engine first", math.dist(stood[4][2][:2], way.at[:2]) < .5 and math.dist(stood[4][0], t.line.place(t.line.stop)[0]) < .01, str(stood[4][2]))
gap = [math.dist(f[4][i], f[4][i + 1]) for f in seen for i in (0, 1)]; ok("it holds together in the bends", max(gap) - min(gap[1::2]) < .2 and min(gap[0::2]) > 10.4, f"{min(gap):.2f} to {max(gap):.2f}")
bad = set(); frames, said = ride(lambda w: (0., 0., 0.)); ok("it leaves without you", said == ["here", "leaving"], said)
last = frames[-1][4][2]; ok("and has gone into the far tunnel", math.dist(last, t.line.rail[-1]) < 12 or t.along - t.line.cars[-1][1] > t.line.at[-1], str(last))
way.state, way.left = "coming", 9.; t.tick(way, .02); f = t.front; ok("whoever stands on the line is hit, and whoever is in the carriage isn't", t.hits(f[0], f[1], f[2]) and not t.hits(t.where[2][0][0], t.where[2][0][1], -6.95) and t.hits(t.where[2][0][0], t.where[2][0][1], -7.9))
print(n[0], "checks,", n[1], "failed"); sys.exit(bool(n[1]))
