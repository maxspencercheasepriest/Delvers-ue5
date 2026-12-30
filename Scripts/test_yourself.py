"""Your own body in the real game code, against the stand-in in test_play.py with bones that can be posed: when it is there, whose it is, its shadow, the hand that reaches out,
and that you still have hands if any of it fails. It can't say how it looks (Art/body_preview.py does).  python3 Scripts/test_yourself.py"""
from test_play import *   # noqa
import stride as SD
import stride_bones as TB
class Quat:
    def __init__(s, x=0., y=0., z=0., w=1.): s.x, s.y, s.z, s.w = map(float, (x, y, z, w))
class Transform:
    def __init__(s): s.translation, s.rotation, s.scale3d = V(), Quat(), V(1, 1, 1)
class BoneSpaces: WORLD_SPACE, COMPONENT_SPACE = 0, 1
class PoseableMeshComponent:
    """Only the calls the game may make on it: anything misspelt raises."""
    def __init__(s): s.bones, s.shadow, s.fail = {k: (p, q, 1.) for k, (p, q) in TB.REST.items()}, None, False
    def does_socket_exist(s, n): return n in s.bones
    def set_cast_shadow(s, on): s.shadow = bool(on)
    def get_bone_transform_by_name(s, n, space):
        assert space == 1; t = Transform(); (x, y, z), q, k = s.bones[n]; t.translation, t.rotation, t.scale3d = V(x, y, z), Quat(*q), V(k, k, k); return t
    def set_bone_transform_by_name(s, n, t, space):
        if s.fail: raise RuntimeError("no such luck")
        assert space == 1 and n in s.bones; p, q, k = t.translation, t.rotation, t.scale3d; q = q.x, q.y, q.z, q.w; assert all(map(math.isfinite, (p.x, p.y, p.z, k.x) + q)) and abs(sum(c * c for c in q) - 1.) < 1e-3, (n, q); s.bones[n] = (p.x, p.y, p.z), q, k.x
class Self(StaticMeshActor):
    def __init__(s, name): super().__init__(["KitBuilt", name, "Self"]); s.bones = None if name == "Reach" else PoseableMeshComponent(); s.put = None
    def get_component_by_class(s, c): return s.bones
    def set_actor_relative_location(s, v, a, b): super().set_actor_relative_location(v, a, b); s.put = v
for k, v in dict(Quat=Quat, Transform=Transform, BoneSpaces=BoneSpaces, PoseableMeshComponent=PoseableMeshComponent).items():
    setattr(sys.modules["bridge_stand_in"].wrap.below if "bridge_stand_in" in sys.modules else U, k, v)   # (or what is under the .exe's go-between)
was = level
def level(name):
    was(name); g.actors += [Self(n) for n in ["Reach"] + [k + str(i) for i in range(3) for k in ("Body", "Shade")]]
sys.modules["test_play"].level = level
part = lambda n: next(a for a in g.actors if n in a.tags and "Self" in a.tags)
gun = lambda n: next(a for a in g.actors if n in a.tags and "Held" in a.tags)
if __name__ == "__main__":
    q = down(); e = W.held; ok("you have a body", e.you and e.you.legs and not broke(), errors()); run(.5)
    if not (e.you and e.you.legs): sys.exit(1)
    who = e.who; b = part("Body%d" % who); ok("it is there, and only yours", not b.hidden and all(part("Body%d" % i).hidden for i in range(3) if i != who)); ok("the head is never seen, but is in your shadow", part("Shade%d" % who).hidden and part("Shade%d" % who).bones.shadow and b.bones.shadow and b.bones.bones["head"][2] < .01 and part("Shade%d" % who).bones.bones["head"][2] == 1.)
    ok("it stands where you do, facing the way you look", math.hypot(b.at.x - g.pawn.at.x, b.at.y - g.pawn.at.y) < 1. and abs(b.at.z - g.pawn.at.z + g.pawn.half) < 6. and abs((b.rot.yaw - g.look.yaw + 90. + 180.) % 360. - 180.) < .01, str((vars(b.at), vars(g.pawn.at))))
    put(20, 0, 0); clear(q); run(.3); feet = set(); [(run(1 / 30., "W"), feet.add(round(b.bones.bones["foot_l"][0][1]))) for _ in range(40)]; ok("its feet walk", max(feet) - min(feet) > 40 and not broke() and e.you, str(sorted(feet))); run(.5)
    W.menu.do if W.menu else None; run(.1, "M"); run(.3); ok("it isn't in the menu", W.menu and b.hidden and not b.bones.shadow); run(.1, "M"); run(.5); ok("and is back after", not W.menu and not b.hidden and b.bones.shadow)
    TU.now.picks["Shadow"], old = 1, TU.now.picks["Shadow"]; run(.1); ok("no shadow from it with Shadows on Low", not b.bones.shadow and not part("Shade%d" % who).bones.shadow); TU.now.picks["Shadow"] = old; run(.1); ok("and one again when they aren't", b.bones.shadow == ((old or TU.now.picks["quality"]) != 1))
    e.who = (who + 1) % 3; e.you.tick(.03); ok("another Delver has another body", e.you.who == e.who and not part("Body%d" % e.who).hidden and b.hidden); W.loop.gear(); run(.1); ok("and back", e.you.who == who and not b.hidden)
    ok("nothing is written down while all of it is drawn", "hasn't drawn" not in errors()); gun("Hand_R").unseen = True; run(3.); ok("nor when a hand is only slow to come", "hasn't drawn" not in errors()); run(8.); ok("a hand that never comes is, and that the gun does", errors().count("Hand_R has been in front of you") == 1 and "Body) is drawn" in errors(), errors()); run(12.); ok("once", errors().count("Hand_R has been") == 1); gun("Hand_R").unseen = False
    b.unseen = True; g.look = Rot(0., -80., 0.); run(10.); ok("and so is a body, when you look down", errors().count("Body%d has been" % who) == 1, errors()); b.unseen = False; g.look = Rot()
    # your left hand
    r = part("Reach"); s = next(s for s in q.spots if not s.done and s.kind == "crate" and not any(o is not s and math.dist(o.at, s.at) < 3. for o in q.spots) and all(math.dist(o, s.at) > 5. for o in q.goods.values())); clear(q); e.want = e.name = "Rifle"; e.loaded = e.gun["holds"] if "holds" in e.gun else e.loaded; put(s.at[0] - 1.1, s.at[1], s.at[2]); run(1.); ok("with the rifle both hands are on it", r.hidden and not gun("Hand_L").hidden and e.name == "Rifle", e.name)
    off = []; run(s.seconds * .8, "E", until=lambda: off.append((r.hidden, gun("Hand_L").hidden, r.put and (r.put.x, r.put.y, r.put.z))) and False); ok("searching, the left one goes to the crate", off[-1][0] is False and off[-1][1] is True and off[-1][2][0] > 30., str(off[-1])); run(.8); ok("let go and it is back on the gun", r.hidden and not gun("Hand_L").hidden and not broke() and e.you)
    run(.8, "Two"); one = e.name; run(.5); ok("with a revolver the left one hangs at your side", one != "Rifle" and (r.hidden is False) == (e.at is not None and "Hand_L" not in [n for n in e.guns_parts() if e.shown.get(n)]) , one)
    if not r.hidden: ok("low down, from your eye", r.put.z < -50. or g.look.pitch < -30., str(vars(r.put)))
    run(.1, "V"); run(.1); ok("a blade off your belt has your right hand on it", "Hand_Pistol" in e.tool and b.bones.bones["forearm_r"][2] < .01 and e.you, str(e.tool)); run(3.); ok("and then none", not e.tool and not broke())
    run(.8, "One"); e.wet = True; e.you.tick(.03); ok("in the river it is out of the way", b.hidden and r.hidden); e.wet = False; run(.2); ok("and back on the bank", not b.hidden)
    b.bones.fail = True; run(.3); ok("if it can't be posed you still have your hands", e.you is None and b.hidden and not gun("Rifle_Body").hidden and not broke() and "you only have hands" in errors(), errors()); run(1., "W"); ok("and you play on", not broke())
    b.bones.fail = False; W.held = W.loop = None; q = down(); run(.3); ok("next time down it is tried again", W.held.you and W.held.you.legs); who = W.held.who; LOOP.Fallen = lambda *a: types.SimpleNamespace(ok=True, tick=lambda *q: 0., close=lambda: None); W.loop.trip.health = 0.; run(.5); ok("dead, it is put away: there is one that falls for that", part("Body%d" % who).hidden and part("Reach").hidden and W.loop.end, errors()[-300:])
    was("LanternRow"); g.rooms = True; W.held = None; W.loop = None; run(2.); g.rooms = False; ok("in a level built before there were bodies, all is as it was", not broke() and W.held and W.held.you is not None and not W.held.you.legs and "it isn't in the map" in errors(), errors())
    print("\n%d checks, %d failed" % tuple(n)); shutil.rmtree(HOME); sys.exit(n[1] > 0)
