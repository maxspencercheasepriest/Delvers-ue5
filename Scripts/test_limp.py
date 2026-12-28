"""The dead go limp: who throws them, how hard, and what happens when there is no physics to be had. Plays the real game code against the stand-in in test_play.py,
with a body that falls in the simplest way there is. It can't say how a fall looks.  python3 Scripts/test_limp.py"""
import math, types
from unittest.mock import MagicMock
from test_play import *   # noqa
import limp
class Comp:
    """A body with bones. Only the calls the game may make on it: anything misspelt raises."""
    BONES = ("pelvis", "spine_01", "spine_02", "neck", "head", "upperarm_l", "calf_r")
    def __init__(s, a, able=True): s.a, s.able, s.on, s.v, s.off, s.told, s.pushed, s.slept, s.high, s.played, s.bent = a, able, False, [0., 0., 0.], V(), {}, {}, [], 1., [], {}
    def set_editor_property(s, k, v, *q): assert k == "visibility_based_anim_tick_option"; s.told[k] = v
    def set_play_rate(s, r): pass
    def set_position(s, *q): pass
    def set_cast_shadow(s, on): s.told["shadow"] = bool(on)
    def play_animation(s, m, loop): s.played.append(m)
    def set_collision_profile_name(s, n, b): assert n in ("Ragdoll", "NoCollision"); s.told["profile"] = n
    def set_simulate_physics(s, on): s.on = bool(on) and s.able
    def set_angular_limits(s, n, a, b, c): assert n in s.BONES and 0. < a <= 180.; s.bent.setdefault(n, []).append(a)
    def does_socket_exist(s, n): return n in s.BONES
    def add_impulse_to_all_bodies_below(s, v, n, change, me):
        assert n in s.BONES and change and me; s.pushed[n] = tuple(c / 100. for c in (v.x, v.y, v.z)); s.v = [p + q / (1 if n == "pelvis" else 3) for p, q in zip(s.v, s.pushed[n])]
    def put_rigid_body_to_sleep(s, n): assert n in s.BONES; s.slept.append(n)
    def get_socket_location(s, n): return s.a.at + s.off + V(0, 0, {"head": 165., "pelvis": 95.}[n] * s.high)
    def fall(s, dt):
        if s.on: s.high = max(.12, s.high - dt * 1.4); k = max(0., 1. - 3. * dt); s.v = [c * k for c in s.v]; s.off = s.off + V(s.v[0], s.v[1], 0.) * (100. * dt)
def flesh(a, able=True):
    a.skeletal_mesh_component = Comp(a, able)
    if hasattr(a, "mark"): a.parts = None                              # (through the .exe's go-between, which remembers the one from before)
def go(seconds, *keys, each=lambda: None):
    for _ in range(round(seconds * 30)):
        out = run(1 / 30., *keys)
        for a in list(g.actors):
            if isinstance(a.skeletal_mesh_component, Comp): a.skeletal_mesh_component.fall(1 / 30.)
        each()
        if out: return out
gun = lambda n="Rifle", v=(50., 0., 0.): types.SimpleNamespace(name=n, v=v)
size = lambda v: math.sqrt(sum(c * c for c in v))
class Cam_(Actor):
    def __init__(s): super().__init__(["KitBuilt", "Camera", "Menu"]); s.camera_component = MagicMock(); s.camera_component.get_editor_property = lambda k: 51.
def there(able=True):
    """Underground, with bodies that physics can take, or can't."""
    q = down(); q.hunt.look = lambda *a: None; clear(q); [setattr(h.mind, "think", lambda *a, h=h: H.Intent(h.at)) for h in q.hunt.all if not h.boss]
    for a, _ in q.bodies.values(): flesh(a, able)
    g.actors = [a for a in g.actors if a.tags[1:] != ["Camera", "Menu"]] + [Cam_()]
    for a in g.actors:
        if a.tags[1:2] and a.tags[1][:3] == "Man": flesh(a, able)
    put(-3., .4, 0.); go(.1); return q
level("Surface"); W.asked = True; run(1); q = there(); W.trip.kept["guns"] = list(G.ORDER)
one, two, three, four = [h for h in q.hunt.all if not h.boss][:4]; x, y, z = q.feet()
def stand_there(h, away=4., side=0.): h.at = (x + away, y + side, z); go(.1); return q.bodies[h.i][0].skeletal_mesh_component
c = stand_there(one); two_shots = [q.bullet(gun(), one, (one.at[0], one.at[1], one.at[2] + 1.1), 4.) for _ in range(2)]; go(.1)
ok("one that is shot dead goes limp", not one.alive and c.on and q.doing[one.i] == "limp" and c.told["profile"] == "Ragdoll" and not c.played[-1:] == ["/a/Die"], str((c.on, q.doing[one.i])))
ok("thrown the way the bullet was going", c.pushed["spine_02"][0] > 2. and abs(c.pushed["spine_02"][1]) < .01 and "neck" not in c.pushed, str(c.pushed)); go(4.)
at = q.bodies[one.i][0].at; ok("it isn't put back where it stood", q.limp[one.i].rest and c.off.x > 10. and abs(at.z - (z * 100. + 4.)) < .1, str((c.off.x, at.z))); ok("its joints start loose, so that no pose snaps, and stiffen", c.bent["upperarm_l"][0] == 150. and c.bent["upperarm_l"][-1] == limp.BENDS["upperarm"] and len(c.bent["upperarm_l"]) == 5 and len(c.bent["head"]) == 1, str(c.bent)); ok("and once it lies still it costs nothing more", set(c.slept) == set(c.BONES))
c = stand_there(two); q.bullet(gun(), two, (two.at[0], two.at[1], two.at[2] + two.shape[4]), 4.); go(.1); ok("a shot in the head throws the head", not two.alive and c.pushed["neck"][0] > size(c.pushed["spine_02"]) * 2., str(c.pushed))
b = limp.shot((1, 0, 0), G.share(G.GUNS["Shotgun"]), False); ok("one pellet does less than a rifle ball", b[1] < limp.shot((1, 0, 0), G.share(G.GUNS["Rifle"]), False)[1])
ok("nothing is thrown hard enough to go through a wall", size(limp.slower((30., 40., 5.))) <= limp.FASTEST + 1e-9)
c = stand_there(three); three.blow = limp.blow((1., 0., 0.), **limp.BLAST); q.hunt.hurt(three, 9999.); go(.1); ok("dynamite lifts them", c.pushed["pelvis"][2] > 2. and c.pushed["pelvis"][0] > 3., str(c.pushed))
c.off = V(0, 0, -5000.); go(1.); ok("one that goes through the floor is brought back, and falls its own way", three.i not in q.limp and not c.on and q.doing[three.i] in ("dying", "down"), str(q.doing[three.i]))
# the big one, and what it leaves
b_ = q.boss; c = stand_there(b_, 5.); had = len(q.spots); b_.health = 1.; q.bullet(gun(), b_, (b_.at[0], b_.at[1], b_.at[2] + 1.2), 5.); go(5.); s = q.spots[-1]; p = c.get_socket_location("pelvis")
ok("the big one is limp too, and heavier", len(q.spots) == had + 1 and size(c.pushed["spine_02"]) < 2., str(c.pushed)); ok("what it leaves is where its body came to lie", math.dist(s.at[:2], (p.x / 100., p.y / 100.)) < .1 and s.at == b_.at and math.dist(s.at[:2], (x + 5., y)) > .02, str((s.at, p.x, p.y)))
put(s.at[0] - 1., s.at[1], s.at[2]); q.said = 0.; go(.3); ok("so you can still search it", q.line == "E   Search the Verger", str(q.line))
# you
held = W.held; cam = next(a for a in g.actors if a.tags[1:2] == ["Camera"]); man = [next(a for a in g.actors if a.tags[1:2] == ["Man%d" % i]) for i in range(3)]; put(-3., .4, 0.); go(.1)
q.blow = limp.blow((-1., 0., 0.), **limp.HIT); q.trip.health = 0.; q.trip.spared = True; dark = []; went = go(2., each=lambda: dark.append(g.fade)); c = man[0].skeletal_mesh_component
ok("you go limp when you die", q.end and not man[0].hidden and man[1].hidden and c.on and c.pushed["pelvis"][0] < 0. and not broke(), str((q.end, c.pushed)) + errors()); ok("the camera draws back to see it", 1. < math.dist((cam.at.x, cam.at.y), (-300., 40.)) / 100. < 3.2 and cam.at.z > 150. and max(dark) < .1, str((cam.at.x, cam.at.y, cam.at.z, max(dark)))); ok("your gun is out of sight", all(a.hidden for n_, a in held.parts.items() if not n_.startswith(("Hole", "Shard")))); ok("and the menu can't get in the way", (run(.1, "M"), W.menu)[1] is None)
end = went or go(6., each=lambda: dark.append(g.fade)); ok("then it goes dark and you come to in the square", end == "Surface" and max(dark) > .9 and W.trip.result["how"] == "dead", str((end, max(dark))))
# no physics to be had
W.trip.result = None; run(1); q = there(False); h = [h for h in q.hunt.all if not h.boss][0]; x, y, z = q.feet(); c = stand_there(h); h.health = 0.; go(1.5); ok("without joints it falls as it used to", h.i not in q.limp and not c.on and q.doing[h.i] in ("dying", "down") and c.told["profile"] == "NoCollision", str(q.doing[h.i]))
q.trip.health = 0.; q.trip.spared = True; end = go(6.); ok("and you still die, in the dark", end == "Surface" and not broke(), str(end) + errors())
print("\n%d checks, %d failed" % tuple(n)); shutil.rmtree(HOME); sys.exit(n[1] > 0)
