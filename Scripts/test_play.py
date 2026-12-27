"""Plays the real game code against a stand-in for Unreal: the menu, down in the lift, searching, fighting, dying, drowning and getting out.
It can't say how anything looks, only that nothing falls over and that the rules hold together.  python3 Scripts/test_play.py"""
import json, math, os, shutil, sys, tempfile, types
from unittest.mock import MagicMock
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "Content", "Python"))
HOME = tempfile.mkdtemp(); [os.symlink(os.path.join(ROOT, d), os.path.join(HOME, d)) for d in ("Art", "Content")]
n = [0, 0]
def ok(name, good, note=""): n[0] += 1; n[1] += not good; print(("ok    " if good else "FAIL  ") + name, note)
class V:
    def __init__(s, x=0., y=0., z=0.): s.x, s.y, s.z = float(x), float(y), float(z)
    def __add__(s, o): return V(s.x + o.x, s.y + o.y, s.z + o.z)
    def __sub__(s, o): return V(s.x - o.x, s.y - o.y, s.z - o.z)
    def __mul__(s, k): return V(s.x * k, s.y * k, s.z * k)
    def dot(s, o): return s.x * o.x + s.y * o.y + s.z * o.z
    def length(s): return math.sqrt(s.dot(s))
class Rot:
    def __init__(s, roll=0., pitch=0., yaw=0.): s.roll, s.pitch, s.yaw = float(roll), float(pitch), float(yaw)
def axes(r):
    p, y = math.radians(r.pitch), math.radians(r.yaw); f = V(math.cos(p) * math.cos(y), math.cos(p) * math.sin(y), math.sin(p)); s = V(-math.sin(y), math.cos(y)); return f, s, V(-math.sin(p) * math.cos(y), -math.sin(p) * math.sin(y), math.cos(p))
class Comp(MagicMock):
    def _get_child_mock(s, **k): return MagicMock(**k)
class Actor:
    """Only the calls the game may make on an actor: anything misspelt raises."""
    def __init__(s, tags=(), at=None): s.tags, s.at, s.rot, s.hidden, s.scale = list(tags), at or V(), Rot(), True, V(1, 1, 1); s.static_mesh_component, s.skeletal_mesh_component, s.point_light_component = MagicMock(), MagicMock(), MagicMock()
    def get_editor_property(s, k): return {"tags": s.tags}[k]
    def set_actor_hidden_in_game(s, v): assert v in (True, False); s.hidden = bool(v)
    def set_actor_enable_collision(s, v): pass
    def get_actor_scale3d(s): return s.scale
    def set_actor_scale3d(s, v): assert all(math.isfinite(c) for c in (v.x, v.y, v.z)); s.scale = v
    def get_actor_location(s): return V(s.at.x, s.at.y, s.at.z)
    def set_actor_location(s, v, a, b): assert all(math.isfinite(c) for c in (v.x, v.y, v.z)); s.at = V(v.x, v.y, v.z)
    def set_actor_location_and_rotation(s, v, r, a, b): s.set_actor_location(v, a, b); s.rot = r
    def set_actor_rotation(s, r, a): s.rot = r
    def set_actor_relative_location(s, v, a, b): assert math.isfinite(v.x + v.y + v.z)
    def set_actor_relative_rotation(s, r, a, b): pass
    def attach_to_actor(s, *a): pass
    def actor_has_tag(s, t): return t in s.tags
class Character(Actor):
    def __init__(s, at):
        super().__init__(at=at); s.v, s.half, s.want, s.speed, s.props = V(), 88., V(), 340., {"movement_mode": 1}; s.capsule_component = MagicMock(); s.capsule_component.get_scaled_capsule_half_height = lambda: s.half
        m = s.move = MagicMock(); m.is_falling = lambda: False; m.get_editor_property = lambda k: s.props.get(k, MagicMock()); m.set_editor_property = lambda k, v: s.props.__setitem__(k, v)
    def get_editor_property(s, k): return s.move if k == "character_movement" else super().get_editor_property(k)
    def set_editor_property(s, k, v): pass
    def get_velocity(s): return s.v
    def add_movement_input(s, d, k): s.want = s.want + d * k
    def crouch(s): pass
    def un_crouch(s): pass
    def jump(s): pass
    def stop_jumping(s): pass
U = types.ModuleType("unreal"); g = types.SimpleNamespace(level="Surface", keys=set(), pawn=None, look=Rot(), actors=[], opened=None, ground=lambda x, y, z: 0., wall=None, sounds=[], prints=[], commands=[], fade=0., rooms=False)
class Paths:
    project_dir = staticmethod(lambda: HOME); convert_relative_path_to_full = staticmethod(lambda p: p)
class Hit:
    def __init__(s, d, at, face): s.t = (True, False, 0., d, at, at, face, face, None, None, MagicMock(), "None", "None", 0, 0, 0, at, at)
    def to_tuple(s): return s.t
class SystemLibrary:
    @staticmethod
    def line_trace_single(w, a, b, *q):
        assert len(q) == 5; L = (b - a).length(); h = g.ground(a.x / 100., a.y / 100., a.z / 100.)
        if L < 1e-6: return None
        if g.rooms and b.z == a.z and b.x - a.x > 120 and b.y == a.y: x = 100. * (math.floor(a.x / 100.) + 1.9); return Hit(x - a.x, V(x, a.y, a.z), V(-1, 0, 0)) if x < b.x else None   # while things are put about: a wall to the east of everywhere
        if g.rooms and b.z - a.z > 300 and a.x < 0: return Hit(240., V(a.x, a.y, a.z + 240.), V(0, 0, -1))   # and a ceiling over the west half
        if a.z > (h if h is not None else 1e9) * 100. >= b.z: k = (a.z - h * 100.) / (a.z - b.z); return Hit(k * L, a + (b - a) * k, V(0, 0, 1))
        return None
    print_string = staticmethod(lambda w, t, *a: g.prints.append(t)); get_engine_version = staticmethod(lambda: "stand-in"); get_command_line = staticmethod(lambda: ""); quit_game = staticmethod(lambda *a: None); execute_console_command = staticmethod(lambda w, c, pc: g.commands.append(c)); get_console_variable_float_value = staticmethod(lambda n: 0.)
class MathLibrary:
    get_forward_vector = staticmethod(lambda r: axes(r)[0]); get_right_vector = staticmethod(lambda r: axes(r)[1]); get_up_vector = staticmethod(lambda r: axes(r)[2])
    make_rot_from_x = staticmethod(lambda v: Rot(0, math.degrees(math.atan2(v.z, math.hypot(v.x, v.y))), math.degrees(math.atan2(v.y, v.x)))); make_rot_from_xz = staticmethod(lambda x, z: Rot()); make_rot_from_yz = staticmethod(lambda y, z: Rot(0, 90))
class Cam:
    get_camera_rotation = staticmethod(lambda: g.look); get_camera_location = staticmethod(lambda: g.pawn.at + V(0, 0, 74)); set_editor_property = staticmethod(lambda *a: None)
    @staticmethod
    def set_manual_camera_fade(k, c, a): g.fade = k
class PC:
    get_controlled_pawn = staticmethod(lambda: g.pawn); possess = staticmethod(lambda p: setattr(g, "pawn", p)); is_input_key_down = staticmethod(lambda k: k.name in g.keys); get_input_mouse_delta = staticmethod(lambda: (0., 0.)); get_control_rotation = staticmethod(lambda: Rot(0., g.look.pitch, g.look.yaw)); get_viewport_size = staticmethod(lambda: (1600, 900)); set_view_target_with_blend = staticmethod(lambda *a: None)
    @staticmethod
    def set_control_rotation(r): g.look = r
    @staticmethod
    def deproject_screen_position_to_world(x, y): f, _, u = axes(g.look); return V(), f + u * (9 / 16.)
class Playing:
    """A sound that is playing. It dies with its map, as Unreal's do, and touching it after that raises."""
    all = []
    def __init__(s): s.dead = False; Playing.all.append(s)
    def touch(s):
        if s.dead: raise Exception("AudioComponent: Internal Error - ObjectInstance is null!")
    def set_volume_multiplier(s, v): s.touch(); assert math.isfinite(v)
    def fade_out(s, over, to): s.touch()
    @staticmethod
    def end(): [setattr(s, "dead", True) for s in Playing.all]; Playing.all.clear()
class Gameplay:
    get_time_seconds = staticmethod(lambda w: getattr(g, "clock", 0.)); get_player_controller = staticmethod(lambda w, i: PC); get_player_camera_manager = staticmethod(lambda w, i: Cam); get_all_actors_with_tag = staticmethod(lambda w, t: [a for a in g.actors if t in a.tags]); get_all_actors_of_class = staticmethod(lambda w, c: [a for a in g.actors if c.__name__ in a.tags]); get_current_level_name = staticmethod(lambda w, b: g.level)
    spawn_sound2d = staticmethod(lambda *a: Playing()); play_sound2d = staticmethod(lambda w, s, v=1., p=1.: g.sounds.append(s)); play_sound_at_location = staticmethod(lambda w, s, at, r, v, p, t, att: g.sounds.append(s))
    @staticmethod
    def open_level(w, name): g.opened = name.split("/")[-1]
class Key:
    def import_text(s, t): s.name = t
U.Paths, U.SystemLibrary, U.MathLibrary, U.GameplayStatics, U.Key, U.Vector, U.Rotator, U.Character, U.Actor = Paths, SystemLibrary, MathLibrary, Gameplay, Key, V, Rot, Character, Actor
class PointLight(Actor): pass
class StaticMeshActor(Actor): pass
class PostProcessVolume(Actor):
    def __init__(s): super().__init__(["PostProcessVolume"]); s.grade = MagicMock()
    def get_editor_property(s, k): return s.grade if k == "settings" else super().get_editor_property(k)
    def set_editor_property(s, k, v): assert k == "settings"
U.PostProcessVolume = PostProcessVolume
class DefaultPawn(Actor):
    def destroy_actor(s): g.actors.remove(s)
U.DefaultPawn = DefaultPawn
U.PointLight, U.StaticMeshActor, U.LinearColor, U.load_asset, U.is_editor, U.log_error = PointLight, StaticMeshActor, (lambda *a: a), (lambda p: p), (lambda: False), (lambda t: print("      Unreal's log:", t))
for k in ("AttachmentRule", "TraceTypeQuery", "DrawDebugTrace", "MovementMode", "PropertyAccessChangeNotifyMode", "EditorDialog", "AppMsgType", "QuitPreference"): setattr(U, k, MagicMock())
if os.environ.get("DELVERS_BRIDGE"): import bridge_stand_in; g.world = MagicMock(); U = bridge_stand_in.wrap(U, g)   # as it is in the .exe
sys.modules["unreal"] = U
import stairs as ST, guns as G, hud_layout as HL, hollowed as H, loop as LOOP, loot as L, trip as T, init_unreal as I, quests as Q, menu_layout as ML, belt as B, tuning as TU, loose as LO, finds as FI, haul as HA
def level(name):
    """What build_lantern_row.py leaves in a map."""
    Playing.end(); g.level, g.opened, g.sounds, g.fade, g.actors = name, None, [], 0., []; held = list(G.meshes()) + ["Stuck%d" % i for i in range(6)] + ["Hud_" + c[0] for c in HL.CARDS] + ["Flash", "Lamp", "FlashLight"] + ["Haze%d" % i for i in range(6)] + ["Dust%d" % i for i in range(10)] + ["Hole%d" % i for i in range(48)] + ["Shard%d" % i for i in range(42)] + [k % i for i in range(12) for k in ("Spout%d", "Ripple%d")]
    g.actors = [Actor(["KitBuilt", h, "Held"]) for h in held] + [Actor(["KitBuilt", "Card%d" % i if i < ML.CARDS else k, "Menu"]) for i, k in enumerate(["x"] * ML.CARDS + ["CardGlow", "CardPointer", "Camera", "Man0", "Man1", "Man2", "Key0", "Key1", "Key2", "Rim"])]
    g.actors += [Actor(["KitBuilt", n, "Bag"]) for n in ["Hand", "Left", "Knife", "Dynamite", "Sabre", "Sledge", "Axe", "Glare", "Spark", "BlastLight"] + ["Stick%d" % i for i in range(3)] + ["Puff%d" % i for i in range(6)]]
    if name == "LanternRow": g.actors += [Actor(["KitBuilt", "Find_%s_%d" % (k, i), "Find"]) for k, many in FI.MODELS for i in range(many)]
    if name == "LanternRow": g.actors += [Actor(["KitBuilt", "Hollowed%d" % i, "Hollowed", "/a/Idle", "/a/Walk", "/a/Run"]) for i in range(L.BODIES) if i != 6] + [Actor(["KitBuilt", "Quest%d" % i, "Quest"]) for i in range(len(Q.QUESTS))] + [Actor(["KitBuilt", "Clue%d" % i, "Clue"]) for i, x in enumerate(Q.QUESTS) if x.trail] + [Actor(["KitBuilt", "%s_%d" % (n, i), "Loose"]) for n, k in LO.MODELS for i in range(k)]
    if name == "LanternRow": g.actors += [Actor(["KitBuilt", "Hollowed%d" % i, "Hollowed", "/a/Idle", "/a/Walk", "/a/Run", "/a/Strike", "none", "/a/Die", "none", "shape:Boss"] + ["climb:/a/" + n for n in ST.NAMES]) for i in L.BIG]
    else: g.actors += [Actor(["KitBuilt", "Person%d" % i, "People"]) for i in range(len(Q.PEOPLE))] + [Actor(["KitBuilt", "Sign%d" % i, "Signs"]) for i in range(len(Q.PEOPLE))]
    g.actors.append(PostProcessVolume()); g.pawn = Character(V(-300, 40, 90) if name == "LanternRow" else V(-800, -200, 90)); g.look = Rot()
WORLD = U.shaped(U.do("world")) if os.environ.get("DELVERS_BRIDGE") else MagicMock(); W = I.walker
BIG, choose = [LOOP.BO.Boss], LOOP.BO.choose; LOOP.BO.choose = lambda r, able: BIG[0] if BIG[0] else choose(r, able)   # the Verger every time, until the end
def run(seconds, *keys, dt=1 / 30., until=None):
    """Holds these keys down for a while, moving the body as Unreal would."""
    g.keys = set(keys); k = 0; g.clock = getattr(g, "clock", 0.) + seconds
    while k * dt < seconds and not (until and until()):
        k += 1; g.pawn.want = V(); W.tick(WORLD, dt)
        if g.opened: name = g.opened; level(name); return name
        w = g.pawn.want; far = w.length(); s = g.pawn.props.get("max_walk_speed", 340.); g.pawn.v = w * (s / far) if far > .01 else V(); g.pawn.at = g.pawn.at + g.pawn.v * dt
    g.keys = set(); return None
def put(x, y, z, yaw=0.): g.pawn.at = V(x * 100, y * 100, z * 100 + 88); g.look = Rot(0, 0, yaw)
def clear(q): [setattr(h, "at", (0., 0., -50.)) for h in q.hunt.all if not h.boss]   # so that none of the others wanders into what is being tried
def broke(): return W.loop is False or W.held is False or W.river is False
def down():
    os.makedirs(os.path.join(HOME, "Saved"), exist_ok=True); json.dump({"own": "baker", "who": "baker", "taken": [True, True, False, False]}, open(os.path.join(HOME, "Saved", "Menu.json"), "w")); level("LanternRow"); g.rooms = True; run(900, until=lambda: W.loop and W.loop.hunt); g.rooms = False; m = LOOP.SOUND["map"]; g.ground = lambda x, y, z: None if 56.3 < x < 63.7 and z < 5 else (lambda k: m.at[k][2] if k is not None and m.at[k][2] < z else None)(m.nearest((x, y, z), 2.)); return W.loop
def errors(): p = os.path.join(HOME, "Saved", "LanternRow-error.txt"); return open(p).read()[-1500:] if os.path.exists(p) else ""
if __name__ == "__main__":
    level("Surface"); W.asked = True; body = g.pawn; body.tags = ["KitBuilt", "Spare"]; ball = DefaultPawn(["DefaultPawn"], V(-800, -200, 90)); g.actors += [body, ball]; g.pawn = ball
    for _ in range(40): W.tick(WORLD, 1 / 30.)
    ok("if Unreal starts you as its flying camera you become a person, and its grey ball goes", g.pawn is body and ball not in g.actors and W.pawn == body, errors())
    # stopping, and pressing Play again: every sound from before is gone
    on = [WORLD]; U.UnrealEditorSubsystem = None; U.get_editor_subsystem = lambda k: types.SimpleNamespace(get_game_world=lambda: on[0]); I.state["opened"] = True
    def again():
        on[0] = None; Playing.end(); [I.tick(1 / 30.) for _ in range(30)]; on[0] = WORLD; level("Surface"); g.prints.clear(); [I.tick(1 / 30.) for _ in range(30)]
    again(); again(); ok("Play works again after you stop", not I.state["broken"] and not any("broke" in t for t in g.prints) and W.menu, str(g.prints) + errors())
    Playing.end(); W.menu.do("set:volume:-1"); W.menu.do("set:volume:1"); W.menu.close(); W.menu = None; [I.tick(1 / 30.) for _ in range(30)]; ok("and if a sound is lost while you play, you walk on", not I.state["broken"] and not broke() and not any("broke" in t for t in g.prints), str(g.prints) + errors())
    I.state["broken"] = True; again(); ok("and if walking did break, the next Play is a fresh try", not I.state["broken"]); ok("the version is the first thing you see", "version %d" % I.VERSION in g.prints[0], str(g.prints))
    real_, W.tick = W.tick, lambda *a: 1 / 0; again(); ok("even when walking breaks at once", "version %d" % I.VERSION in g.prints[0] and I.state["broken"], str(g.prints)); W.tick = real_; os.remove(os.path.join(HOME, "Saved", "LanternRow-error.txt")); again(); W.menu, W.asked = None, True
    level("Surface"); run(1); ok("the square works", not broke(), errors()); q = W.loop; ok("nothing hunts you up top", q and not q.under and not q.bodies)
    # somebody wants something, the gunsmith sells, the menu lets you choose
    k = W.trip.kept; tell = lambda i: put(Q.PEOPLE[i][1][0] - 1.4, Q.PEOPLE[i][1][1], 0.); tell(0); run(.3); ok("you can talk to Mrs Pell", q.line == "E   Talk to Mrs Pell"); run(.1, "E"); run(.1); ok("she asks", q.page == 0 and q.card("Talk")[0]); run(.1, "E"); run(.1); ok("and you agree", k["quests"][0] == Q.ASKED and q.page is None); run(.1, "E"); put(-8, -2, 0); run(.2); ok("walking off ends it", q.page is None)
    tell(1); run(.1); run(.1, "E"); run(.1); run(.1, "E"); run(.1); ok("two people can both be waiting", k["quests"][1] == Q.ASKED); ok("a mark hangs over whoever has something to say", [q.signs[i].hidden for i in range(5)] == [True, True, False, False, False]); ok("you are told the version and who is there", any("version" in t and "%d people" % len(Q.PEOPLE) in t for t in g.prints))
    g.actors = [a for a in g.actors if "Person2" not in a.tags]; W.loop = None; g.prints.clear(); run(.2); ok("and if somebody is missing", any("1 of the %d people" % len(Q.PEOPLE) in t for t in g.prints)); q = W.loop
    k["money"] = 100; put(3.4, -10.8, .14); run(.2); run(.1, "E"); run(.1); ok("the gunsmith shows you guns", q.page == "gun" and q.card("Ware3")[0] and q.card("Key3")[0]); run(.1, LOOP.NUMBERS[T.SOLD.index("Volley")]); run(.1); ok("but not on tick", "Volley" not in k["guns"] and "afford" in q.line); run(.1, LOOP.NUMBERS[T.SOLD.index("Shotgun")]); run(.1); ok("and sells you one", "Shotgun" in k["guns"] and k["money"] == 10 and W.held.name == "Rifle"); run(.1, "E")
    run(.1, "M"); run(.3); m = W.menu; ok("the menu opens", m and not broke()); m.do("choose"); m.do("go:loadout"); m.dirty = True; run(.2); ok("on your guns", m.screen == "loadout" and {s[0] for s in m.now()["spots"] if s[0][:4] == "gun:"} == {"gun:Rifle", "gun:Revolver", "gun:Shotgun"}); m.do("gun:Turret"); ok("you can't take what you haven't bought", k["kit"] == ["Rifle", "Revolver"]); m.do("gun:Shotgun"); ok("two at most", k["kit"] == ["Revolver", "Shotgun"]); ok("the menu has room for all its pictures", max(len(ML.yours(m.screens, s.split("/")[0], v, G.ORDER, dict(k, money=99999, renown=9999))["cards"]) for s, v in m.screens.items() if s not in ("bits/all", "more/all", "people/all")) <= ML.CARDS); run(.1, "M"); run(.5); ok("and you are holding them", W.menu is None and W.held.order == ["Revolver", "Shotgun"] and W.held.name in W.held.order, f"{W.menu} {W.held.order} {W.held.name} {g.level}" + errors())
    q = down(); ok("what you were asked for is down there", set(q.goods) == {0, 1} and not q.props[0].hidden and q.props[2].hidden and L.place(*q.goods[0]) == L.HOMES and L.place(*q.goods[1]) == L.WORKS, str(q.goods)); at = q.goods[0]
    for h in q.hunt.all[:4]: h.at = (-20. - h.i, 0., 0.); h.mind.think = lambda *a, h=h: H.Intent(h.at)
    put(at[0] - .9, at[1], at[2]); run(.2); ok("you are told what it is", q.line == "E   Take it: brown suitcase", str(q.line)); ok("and the compass marks it", q.card("Mark")[0]); run(.1, "E"); run(.1); ok("you can take it", 0 not in q.goods and Q.FIRST in q.trip.pack.items and q.props[0].hidden)
    ok("the menu won't change your guns down here", not [s for s in (run(.1, "M"), run(.2), W.menu.do("go:loadout"), W.menu.now()["spots"])[-1] if s[0][:4] == "gun:"]); W.menu.do("gun:Rifle"); ok("whatever you press", k["kit"] == ["Revolver", "Shotgun"]); run(.1, "M"); run(.2)
    q.trip.health = 0.; run(6); q = W.loop; run(.5); q = W.loop; ok("dying costs you the bought gun and the suitcase", k["guns"] == ["Rifle", "Revolver"] and k["kit"] == ["Revolver", "Rifle"] and k["last"] == ["Revolver", "Shotgun"] and k["quests"][:2] == [1, 1], str(k)); run(1); run(.1, "E"); run(.1)
    q = down(); ok("so it is down there again", set(q.goods) == {0, 1}); q.trip.pack.items = [Q.FIRST]; w = q.ways[0]; w.call(); w.left = .1; put(*w.at); run(21.); run(1.5); q = W.loop; ok("carry it out", k["quests"][0] == Q.FOUND, str(k)); run(.1, "E"); run(.1); had = k["money"]; tell(0); run(.2); run(.1, "E"); run(.1); ok("she sees you have it", q.plain_card("Foot")[1] == LOOP.LL.row(9, len(LOOP.LL.SUBS))); run(.1, "E"); run(.1); ok("and pays", k["quests"][0] == Q.DONE and k["money"] == had + 60); run(.1, "E"); run(.1); ok("then asks for something else", q.page == 5); run(.1, "E")
    again = T.Trip(W.trip.path); ok("all of it is kept", again.kept == k, str(again.kept)); k["quests"][:] = [0] * len(Q.QUESTS); k["money"], k["renown"], k["bandages"], k["belt"], k["guns"], k["kit"] = 0, 0, 2, list(B.START), list(G.ORDER), list(G.ORDER)   # the rest is played with every gun
    q = down(); ok("the underground is ready", q and q.hunt and len(q.hunt.all) == 7 + 3 * any(L.place(*p) == L.STATION for p in q.hunt.map.at) + 4 * any(L.place(*p) == L.EXCHANGE for p in q.hunt.map.at) + sum(q_[1] for n_, q_ in L.RING.items() if any(L.place(*p) == L.PART[n_] for p in q.hunt.map.at)) and not broke(), str((q and q.hunt and len(q.hunt.all), errors())))
    if broke(): sys.exit(1)
    import cave_life as CL; lamp = types.SimpleNamespace(full=100., now=None); lamp.get_editor_property = lambda k: lamp.full; lamp.set_intensity = lambda v: setattr(lamp, "now", v)
    one = Actor(["KitBuilt", "CaveLight"]); one.point_light_component = lamp; g.actors.append(one); W.lit = None; seen = []
    for _ in range(40): run(.5); seen.append(lamp.now)
    ok("the ichor's light swells and dies", None not in seen and min(seen) < 15 and max(seen) > 90, str(seen[:6])); g.actors.remove(one); W.lit = None
    import districts as D; near, far = Actor(["KitBuilt", "District:OldTown"]), Actor(["KitBuilt", "CaveLight", "District:Lowgate"]); near.hidden = far.hidden = False; g.actors += [near, far]; W.city = None
    ok("where the districts are", (D.of(0, 0, 0), D.of(75, -37, -8), D.of(255, 0, -7), D.of(100, 0, 5)) == ("OldTown", "Line1", "Lowgate", "OldTown"), str((D.of(75, -37, -8), D.of(255, 0, -7))))
    put(0, 0, 0.); run(.3); ok("a district far away isn't drawn", far.hidden and not near.hidden); put(255, 0, -7.); run(.3); ok("it is when you get there, and the one you left isn't", near.hidden and not far.hidden); put(20, 0, 0.); run(.3); ok("and back again", far.hidden and not near.hidden); g.actors.remove(near); g.actors.remove(far); W.city = None
    put(-98, 62.5, -25.); run(.5); p = W.pawn.get_actor_location(); ok("you can walk about at the bottom of the mine", p.z < -2300., str(p.z)); put(*q.start) if hasattr(q, "start") else put(-3, .4, 0.); run(.3)
    for h in q.hunt.all[:4]: h.at = (-20. - h.i, 0., 0.); h.mind.think = lambda *a, h=h: H.Intent(h.at)  # out of the way, and asleep
    s = next(s for s in q.spots if s.inside and max(s.inside) < B.FIRST and s.kind == "crate" and not any(o is not s and math.dist(o.at, s.at) < 3. for o in q.spots) and all(math.dist(o, s.at) > 5. for o in q.goods.values()) and (put(s.at[0] - 1.1, s.at[1], s.at[2]) or q.beside() is s)); clear(q); q.said = 0.; want = len(s.inside); put(s.at[0] - 1.1, s.at[1], s.at[2]); run(.3); ok("you are told what you can search", q.line == "E   Search the crate", str((q.line, q.said, s.at, q.feet(), q.spot and (q.spot.kind, q.spot.at)))); run(s.seconds + .5, "E"); ok("searching shows you what is in it, and takes nothing", q.haul and q.haul.box is s and len(s.inside) == want and not q.trip.pack.items, errors()); ok("with yours beside it", q.card("HaulRowL0")[0] and not q.card("HaulRowR0")[0] and q.card("HaulTool3")[0] and q.card("HaulMany3")[0] and not q.card("Prompt")[0])
    shots, was = W.held.loaded, g.look.yaw; PC.get_input_mouse_delta = staticmethod(lambda: (1., 0.)); run(.3, "RightMouseButton"); ok("the mouse moves the pointer and not your head", g.look.yaw == was and q.haul.x > LOOP.LL.HAUL_X[0] and W.held.aim < .01); PC.get_input_mouse_delta = staticmethod(lambda: (0., 0.))
    q.haul.x, q.haul.y = LOOP.LL.HAUL_X[0], LOOP.LL.haul_y(0); run(.2, "LeftMouseButton"); run(.1); ok("a click takes one thing, and doesn't fire", len(s.inside) == want - 1 and W.held.loaded == shots, str(s.inside)); run(.1, "W"); ok("you can still shuffle about", q.haul); run(.1, "E"); run(.1); ok("E takes the rest and closes it", not q.haul and s.done and len(q.trip.pack.items) + q.trip.bandages - 2 == want, str(q.trip.pack.items))
    q.trip.pack.items = [L.NAMES.index("Sealed strongbox")] * 3; s = next(s for s in q.spots if not s.done and s.kind == "crate" and not any(o is not s and not o.done and math.dist(o.at, s.at) < 3. for o in q.spots)); s.inside = [L.NAMES.index("Sack of flour")]; put(s.at[0] - 1.1, s.at[1], s.at[2]); run(s.seconds + .5, "E"); run(.1); run(.1, "One"); ok("a full pack takes no more", len(s.inside) == 1 and q.haul.says == "Swap" and q.haul.want == s.inside[0]); q.haul.x = LOOP.LL.HAUL_X[1]; run(.1, "LeftMouseButton"); run(.1); ok("until you put something back, and then it comes across", s.inside == [L.NAMES.index("Sealed strongbox")] and L.NAMES.index("Sack of flour") in q.trip.pack.items, str((s.inside, q.trip.pack.items)))
    run(.3, "Tab"); ok("Tab closes it, without opening your pack", not q.haul and not q.open and not s.done); run(.2); ok("what you left is still there", q.line == LOOP.LL.AGAIN); run(.1, "E"); ok("and you needn't search it again", q.haul); run(.2); run(1.2, "S"); ok("walking away closes it", not q.haul); run(.1)
    put(s.at[0] - 1.1, s.at[1], s.at[2]); run(.1); run(.1, "E"); q.trip.health -= 5; run(.1); ok("so does being hit", not q.haul); q.trip.health += 5; q.trip.pack.items = [L.NAMES.index("Sealed strongbox")] * 3; s.inside, s.done = [L.NAMES.index("Sack of flour")], True; run(.1); run(.2, "Tab"); run(.1); ok("Tab opens it, with your guns and tools beside it", q.haul and q.haul.only and q.card("HaulGun0")[0] and q.card("HaulGun1")[0] and q.card("HaulTool0")[0] and not q.card("Prompt")[0], errors()); was = W.held.want; run(.2, "One"); ok("a number leaves something behind, without changing gun", len(q.trip.pack.items) == 2 and W.held.want == was); run(.1)
    LL_ = LOOP.LL; q.haul.x, q.haul.y = LL_.HAUL_X[1], LL_.haul_y(0); shots = W.held.loaded; run(.1, "LeftMouseButton"); q.haul.x, q.haul.y = 0., -.45; run(.1, "LeftMouseButton"); ok("a thing you drag is on the pointer", q.card("HaulDrag")[0]); run(.1); ok("let go off the edge and it is on the ground, and nothing was fired", len(q.trip.pack.items) == 1 and len(q.spots[-1].inside) == 2 and W.held.loaded == shots, str(q.trip.pack.items)); run(1.6, "S"); ok("you can walk with your pack open, and what you dropped stays behind", q.haul and not q.haul.rows[0]); run(.1, "Tab"); run(.1); ok("Tab shuts it", not q.haul); q.spots[-1].inside.pop(); run(.2)
    left = q.spots[-1]; ok("and you can pick it up again", left.kind == L.LEFT and len(left.inside) == 1)
    # a fight
    h = q.hunt.all[0]; put(20, 0, 0, 0.); h.at = (28., 0., 0.); W.held.aim = 1.; g.keys = {"RightMouseButton"}; run(1, "RightMouseButton"); low = -W.held.droop(); g.look = Rot(0., math.degrees(math.atan2(1.1 - 1.62, 8.)) - low, 0.); run(.1, "RightMouseButton"); run(.1, "RightMouseButton", "LeftMouseButton"); run(.5, "RightMouseButton"); ok("the rifle in the body half kills one", 60 < h.health < 70, f"health {h.health:.0f}"); W.held.loaded = 1; W.held.clip = None; h.at = (28., 0., 0.); W.held.kick = W.held.push = W.held.back = 0.; g.look = Rot(0., math.degrees(math.atan2(1.1 - 1.62, 8.)) + W.held.droop(), 0.); run(.1, "RightMouseButton"); run(.1, "RightMouseButton", "LeftMouseButton"); run(.5, "RightMouseButton"); ok("and a second finishes it", not h.alive and W.held.mark_[1], f"health {h.health:.0f}"); run(2); ok("and it stays down", q.doing[0] == "down")
    h = q.hunt.all[1]; h.at = (21.2, 0., 0.); g.look = Rot(); q.hunt.said.append(("strike", h.at, h)); run(.1); ok("a blow hurts", 60 < q.trip.health < 85, f"{q.trip.health:.0f}"); q.trip.bandages = 1; run(.05, "H"); run(3); ok("a bandage helps", q.trip.health == 100. and q.trip.bandages == 0, f"{q.trip.health}"); ok("the display follows", W.held.health == q.trip.health)
    run(12, "W", "LeftShift", until=lambda: q.wind.blown); ok("running wears you out", q.wind.blown); run(.1, "W", "LeftShift"); ok("and then you can't", g.pawn.props["max_walk_speed"] == I.WALK)
    # the volley gun, a barrel at a time
    e = W.held; put(20, 0, 0); run(1.5, "Four"); ok("the volley gun comes out", e.name == "Volley" and e.loaded == 7); g.look = Rot(0., 30., 0.); run(.1, "LeftMouseButton"); ok("it fires all seven", e.loaded == 0 and len(e.air.bullets) == 7); run(1.); run(.1, "R"); run(5.); some = e.loaded; ok("and loads one by one", 1 <= some <= 4, str(some)); run(.1, "LeftMouseButton"); run(2.5); ok("stop early and you keep what is in", e.loaded == some and e.load is None); run(.1, "R"); run(13); ok("carry on where you left off", e.loaded == 7 and e.spare == 77 - 7, f"{e.loaded} {e.spare}")
    for i, k in enumerate(LOOP.NUMBERS): run(1.2, k); run(.1, "LeftMouseButton"); run(1.2); run(.1, "R"); run(1.)
    ok("every gun fires and loads", not broke(), errors()); put(57.5, 0, 0, 0.); g.look = Rot(0., -40., 0.); run(1.2, "Six"); before = e.splash; run(.1, "LeftMouseButton"); run(.4); ok("a bullet splashes in the river", e.splash != before and e.splashes); run(2); ok("and it settles", not e.splashes)
    # a window, with a wooden wall and then one of them behind it
    class Ink:
        def __init__(s, n): s.n, s.holes = n, {}
        def get_name(s): return s.n
        def set_vector_parameter_value(s, k, v): s.holes.update({k: v} if k.startswith("Break") else {})
    class Piece:
        """A window or a wall, as far as a bullet can tell."""
        def __init__(s, x, thick, m): s.x, s.thick, s.inks = x, thick, [Ink(m)]
        def get_editor_property(s, k): return {"visible": True, "static_mesh": None}[k]
        def get_path_name(s): return "piece at %s" % s.x
        def get_world_transform(s): return types.SimpleNamespace(inverse_transform_location=lambda v: v - V(5., 0., 0.), inverse_transform_direction=lambda v: v)
        def get_num_materials(s): return len(s.inks)
        def get_material(s, i): return s.inks[i]
        def get_material_from_collision_face_index(s, i): return s.inks[0], 0
        def create_dynamic_material_instance(s, i, parent, name): assert parent.endswith("_Broken"); s.inks[i] = Ink(name); return s.inks[i]
    class Seen:
        def __init__(s, d, at, x, p): s.t = (True, False, 0., d, at, at, V(x), V(x), None, None, p, "None", "None", 0, 0, 0, at, at)
        def to_tuple(s): return s.t
    bars = []; pane, boards, plain = Piece(2400., 0., "MI_Pane"), Piece(2500., 4., "MI_Planks"), SystemLibrary.line_trace_single
    def trace(w, a, b, *z):
        """Only the side that faces you counts, except glass, which has both."""
        best = plain(w, a, b, *z); L = (b - a).length(); d = b.x - a.x
        if best is None and a.z > 0. >= b.z and 2300. < a.x < 2490.: best = Hit(a.z / (a.z - b.z) * L, a + (b - a) * (a.z / (a.z - b.z)), V(0, 0, 1))   # the pavement under it
        for p in (pane, boards) + ((bar, rail) if bars else ()):
            x = p.x if d > 0 else p.x + p.thick
            if abs(d) > 1e-6 and 0 <= (x - a.x) / d <= 1 and abs(a.y) < 900. and (best is None or (x - a.x) / d * L < best.t[3]): k = (x - a.x) / d; best = Seen(k * L, a + (b - a) * k, -1. if d > 0 else 1., p)
        return best
    e = W.held; run(1.5, "One"); e.order = list(G.ORDER); put(20, 0, 0, 0.); clear(q); h = q.hunt.all[0]; mind = h.mind.think; h.mind.think = lambda *a: H.Intent(h.at); SystemLibrary.line_trace_single = staticmethod(trace)
    def fire():
        """The rifle, down its sights, at the middle of it. Returns what it took off the one behind."""
        h.at, h.health, h.dead = (28., 0., 0.), 1000., 0.; e.guns["Rifle"]["loaded"] = 1; e.clip = None; e.kick = e.push = e.back = 0.; run(1, "RightMouseButton"); g.look = Rot(0., math.degrees(math.atan2(1.1 - 1.62, 8.)) + e.droop(), 0.); run(.1, "RightMouseButton"); h.at = (28., 0., 0.); run(.1, "RightMouseButton", "LeftMouseButton"); run(.4, "RightMouseButton"); return 1000. - h.health
    g.sounds.clear(); loud = []; real = q.hunt.noise; q.hunt.noise = lambda at, carry, by=None: (loud.append((round(at[0], 1), carry)), real(at, carry, by)); both = fire(); q.hunt.noise = real
    ok("a window breaks", list(pane.inks[0].holes) == ["Break0"] and not broke(), str(pane.inks[0].holes) + errors()); ok("with a crash, that carries", any("Hit_Glass" in str(s) for s in g.sounds) and (24., 14.) in loud, str(loud)); sh = [a for a in g.actors if len(a.tags) > 1 and a.tags[1].startswith("Shard")]
    run(2.5); ok("and falls out on the floor", sum(not a.hidden for a in sh) == 14 and all(0. < a.at.z < 3. for a in sh if not a.hidden) and not e.panes.falling, str([round(a.at.z) for a in sh if not a.hidden])); ok("the wood takes some of the harm off it", 0. < both, str(both))
    g.sounds.clear(); again = fire(); ok("the next one goes through the hole", len(pane.inks[0].holes) == 1 and not any("Hit_Glass" in str(s) for s in g.sounds) and abs(again - both) < .02 * both, f"{again:.0f} {both:.0f}")
    # glazing bars, which are part of the same piece of building, and a railing, which isn't
    class Bar(Piece):
        def get_path_name(s): return pane.get_path_name()
        def __eq__(s, o): return o is s or o is pane
        def __hash__(s): return 1
    bar, rail = Bar(2394., 4., "MI_Iron"), Piece(9e5, 3., "MI_Iron"); e.panes.broken.clear(); pane.inks = [Ink("MI_Pane"), Ink("MI_Iron")]; bars.append(1); barred = fire(); ok("a glazing bar doesn't stop it, and goes too", abs(barred - both) < .02 * both and all(len(i.holes) == 1 for i in pane.inks), f"{barred:.0f} {both:.0f} {[i.holes for i in pane.inks]}")
    ok("and it stays gone", abs(fire() - both) < .02 * both and len(pane.inks[0].holes) == 1); bar.x = 2401.; e.panes.broken.clear(); pane.inks = [Ink("MI_Pane"), Ink("MI_Iron")]; ok("nor one behind the glass", abs(fire() - both) < .02 * both); rail.x = 2300.; ok("but a railing does", fire() == 0.); bars.clear()
    mark = next(a for a in g.actors if len(a.tags) > 1 and a.tags[1] == "Hud_Struck"); e.mark_ = [9., False]; run(.1); hid = mark.hidden; e.struck(); run(.05); up = not mark.hidden and e.drawn["Struckcell"][1] == 0.; run(.4); ok("a hit is marked, for a moment", hid and up and mark.hidden)
    e.struck(True); e.struck(); run(.05); ok("a kill has its own, and the rest of the blast doesn't hide it", not mark.hidden and e.drawn["Struckcell"][1] == .5); run(.7); ok("and that goes too", mark.hidden)
    b_ = types.SimpleNamespace(name="Rifle"); h.at, h.health = (28., 0., 0.), 1000.; q.bullet(b_, h, (28., 0., 1.1), 8.); hit = list(e.mark_); h.health = 1.; e.mark_ = [9., False]; q.bullet(b_, h, (28., 0., 1.1), 8.); ok("a shot that tells marks it", hit == [0., False] and e.mark_ == [0., True], str((hit, e.mark_)))
    h.at, h.health, h.dead = (28., 0., 0.), 1000., 0.; e.mark_ = [9., False]; q.bag.bang((27., 0., .2)); ok("so does dynamite", e.mark_[0] == 0., str(e.mark_)); q.trip.health = 100.; q.hurt = 0.; run(1.)
    boards.x = 9e5; bare = fire(); ok("without the wall it does more", .6 * bare < both < .95 * bare, f"{both:.0f} of {bare:.0f}")
    def kicks(steady): e.steady, e.loaded, e.push = steady, 1, 0.; made = []; real, e.air.add = e.air.add, made.append; e.shoot(False); e.air.add = real; return e.push, made
    was = e.steady; (a, _), (b, shots) = kicks(False), kicks(True); e.steady = was; e.bangs = []; ok("steady hands kick less", 0. < b < a and shots, str((a, b)))
    e.panes.broken.clear(); pane.inks = [Ink("MI_Pane")]; e.panes.blast((23., 0., 1.4)); ok("dynamite blows windows out", len(pane.inks[0].holes) >= 1); [e.panes.smash(pane, (24., i * 2., 1.), (-1., 0., 0.), (1., 0., 0.)) for i in range(20)]; ok("only so many holes to a window", len(pane.inks[0].holes) == 8); run(1.); ok("nothing fell over", not broke(), errors())
    SystemLibrary.line_trace_single = staticmethod(plain); h.mind.think, h.health = mind, 0.
    q.dark.put(0, False); q.dark.put(0, True); W.loop.trip.pack.items = [L.NAMES.index("Family photograph"), L.NAMES.index("Relic")]
    # what is on your belt
    run(.3); e.order = ["Rifle", "Revolver"]; b = q.bag; t = q.trip; put(20, 0, 0, 0.); ok("the belt is there", b and t.belt[:3] == [1, 1, 1], str(t.belt)); 
    for o in q.hunt.all[:4]: o.at = (-23., 0., 0.); o.mind.think = lambda *a: H.Intent((-23., 0., 0.))
    clear(q); h = q.hunt.all[2]; h.health = 130.; h.at = (21.2, 0., 0.); h.sees = None; h.mind.think = lambda *a: H.Intent(h.at); q.hunt.look = lambda *a: None; run(.1, "V"); ok("the knife comes out", b.doing == "Knife" and not b.parts["Knife"].hidden); run(1); ok("and kills what hasn't noticed you", not h.alive and b.parts["Hand"].hidden)
    clear(q); h = q.hunt.all[3]; h.health = 130.; h.at = (21.2, 0., 0.); h.mind.think = lambda *a: H.Intent(h.at); q.hunt.look = lambda *a: 1.2; run(.3); run(.1, "V"); run(1); ok("which is marked", e.mark_[0] < 1.2 and not e.mark_[1], str(e.mark_)); ok("but only cuts one that has", h.health == 130. - B.STAB_HARM, str(h.health)); q.hunt.look = lambda *a: None
    h.at = (32., 0., 0.); g.look = Rot(0., 10., 0.); run(.1, "Three"); run(.6); ok("dynamite is thrown", len(b.sticks) == 1 and t.belt[0] == 0); run(2.4); near = b.sticks and b.sticks[0][1].at; ok("lies there fizzing", near and near[2] < .3, str(near)); h.at = (near[0] + 1.5, 0., 0.) if near else h.at; run(.8); ok("and goes off", not b.sticks and not h.alive and b.boom, f"{h.health:.0f}"); ok("without hurting you from there", t.health > 60, f"{t.health:.0f}"); run(3); ok("the smoke clears", not b.boom and b.parts["Puff0"].hidden); run(.1, "Three"); ok("then you have none", "no dynamite" in q.line)
    t.belt[0] = 1; g.look = Rot(0., -85., 0.); run(.1); run(.1, "Three"); t.health = 100.; run(4.5); ok("dropped at your feet it hurts you", t.health < 40, f"{t.health:.0f}"); t.health = max(t.health, 5.); run(.1, "Four"); run(5.7); ok("the medkit makes you good as new", t.health == 100. and t.belt[1] == 0, f"{t.health}"); q.dying = 0.
    g.look = Rot(); q.wind.left = 5.; run(.1, "Five"); ok("a tonic", t.belt[2] == 0 and q.wind.left == 100.); put(-3, 0, 0); run(6, "W", "LeftShift"); ok("keeps you running", q.wind.left == 100.); run(26); ok("for a while", q.wind.fresh <= 0.)
    s = next(s for s in q.spots if s.locked and math.dist(s.at, LO.boss.LAIR) > 30. and not any(o is not s and math.dist(o.at, s.at) < 3. for o in q.spots)); want = [(s.at[0] + 1.1 * math.cos(a), s.at[1] + 1.1 * math.sin(a), s.at[2], math.degrees(a) + 180.) for a in (0, 1.57, 3.14, 4.71)][0]; put(*want); t.belt[3] = 0; t.pack.items = []; q.said = 0.; run(.3); ok("a lock keeps you out", "no key" in q.line, str(q.line)); run(3, "E"); ok("whatever you do", s.locked and s.inside); t.belt[3] = 1; q.said = 0.; run(.2); ok("a key fits", q.line == "E   Unlock the " + s.kind, str(q.line)); run(1.4, "E"); ok("and stays in it", not s.locked and t.belt[3] == 0); run(.1); run(s.seconds + .4, "E"); run(.1); run(.1, "E"); run(.1); ok("good things inside", t.pack.items and t.pack.worth >= 40, str(t.pack.items))
    run(.1, "J"); run(.1); ok("the journal opens", q.page == "journal" and q.card("Note0")[0] and [LOOP.LL.NOTES[i][0] for i in q.notes] == ["A family photograph", "Two flasks of ichor"], str(q.notes)); run(.1, "J"); ok("and shuts", q.page is None); e.order = list(G.ORDER)
    # light and dark, and what walks
    z = q.hunt.all[1]; z.health, z.at = 130., (20.2, 0., 0.); th, z.mind.think = z.mind.think, lambda *a: H.Intent(z.at); put(20., 0., 0.); run(.6); ok("you can't stand inside one of them", math.dist(q.feet()[:2], z.at[:2]) > .5, str(q.feet())); z.mind.think = th
    def hears(work):
        try:
            while True: next(work)
        except StopIteration as e: return e.value
    m = q.hunt.map; hold = [(o, o.at, o.mind.think) for o in q.hunt.all[:4]]; k = next(i for i, (p, w, can) in enumerate(m.lamps) if can and math.dist(p, (52.6, -.3, 2.8)) < .3); at = m.lamps[k][0]; bulb = PointLight(["KitBuilt", "PointLight"]); bulb.at = V(*[c * 100 for c in at]); g.actors.append(bulb); put(at[0] - 1., at[1], 0., 0.); q.said = 0.; run(.3); ok("you can put a lamp out", q.line == "E   Put out the lamp", str(q.line)); bright = m.light(q.feet()); run(.1, "E"); run(.1); ok("and it is darker", not m.lit[k] and m.light(q.feet()) < bright - .1 and bulb.point_light_component.set_visibility.call_args[0] == (False,)); q.said = 0.; run(.2); ok("then light it again", q.line == "E   Light the lamp"); run(.1, "E"); run(.1); ok("as it was", m.lit[k] and bulb.point_light_component.set_visibility.call_args[0] == (True,))
    e.landed((at[0] + .1, at[1], at[2])); q.said = 0.; run(.3); ok("shoot it and it stays out", not m.lit[k] and q.dark.beside() is None); e.lit = False; run(.5); ok("in the dark you are hidden", q.dark.eye == 0 and q.card("Eye")[0], str(q.dark.eye)); e.lit = True; run(.3); ok("with a lantern you are not", q.dark.eye == 2); e.lit = False
    put(6., -8., 4., 0.); mid = m.nearest((6., -8., 0.), main=True); up = m.nearest((6., -8., 4.)); w = hears(m.hear(mid, up, 14.)); g.sounds.clear(); q.dark.heard(w, q.hunt.all[0], m.at[mid]); ok("steps under the floor are dull", w and w.dull and "Thud" in str(g.sounds[-1]), str((w and w.dull, g.sounds))); put(12., 0., 0., 0.); o = q.hunt.all[0]; o.health = 130.; g.sounds.clear(); was = q.stand
    for i in range(40): o.at, o.pace = m.at[m.nearest((16. + i * .1, 0., 0.))], 2.; q.dark.steps(.1); q.hunt.jobs.run(.05)
    ok("and in the open they are not", any("Pad" in str(x) for x in g.sounds), str(len(g.sounds)))
    for o, at, th in hold: o.at, o.mind.think = at, th
    # the big one in the church
    z = q.boss; body = q.bodies[6][0]; ok("something sleeps by the altar", z and not z.awake and math.dist(z.at, (121.5, -5., 5.06)) < 2.8 and not q.card("BossName")[0]); al = next(s for s in q.spots if s.kind == "altar" and s.at[0] > 90.); ok("in front of the best things there are", sum(L.WORTH[i] for i in al.inside) > 200 and not al.locked, str(al.inside))
    for o in q.hunt.all[:-1]: o.health = 0.; o.dead = 9.
    q.hunt.look = lambda h, prey: math.dist(h.at, prey.at) if math.dist(h.at, prey.at) < 30. else None; q.hunt.look, look = (lambda *a: None), q.hunt.look
    clear(q); q.warned = False; put(105, -5, 5.06, 0.); q.said = 0.; run(.3); ok("you are warned", q.line == "Something is asleep in front of the altar", str(q.line)); t.health = 100.; q.bullet(types.SimpleNamespace(name="Rifle"), z, (z.at[0], z.at[1], z.at[2] + 1.2), 15.); q.hunt.look = look; run(.4); ok("a bullet wakes it", z.awake and z.health < z.full and q.line == "The Verger is awake" and z.act == "roar", f"{z.act} {q.line}")
    on, cell, size, shift = q.card("BossBar"); ok("its health shows", on and q.card("BossName")[0] and abs(size[0] - .48 * z.health / z.full) < .001); q.trip.health = 9999.; seen = set()
    for _ in range(260): run(.1); seen.add(z.act); q.trip.health = max(q.trip.health, 900.)
    z.feet.climb, z.feet.phase, act, z.act, z.wind = 5, .25, z.act, None, 0.; q.busy.clear(); q.stand(z); c = q.bodies[6][0].skeletal_mesh_component; ok("on a stair it shows the climbing move, at the moment that belongs to the step", q.doing[6] == 12 and c.play_animation.call_args[0][0] == "/a/Down1" and c.set_position.call_args[0] == (.25, False), str(q.doing[6]))
    z.feet.climb, z.pace = None, 1.5; q.stand(z); ok("and walks on from the same foot", q.doing[6] == 1 and abs(c.set_position.call_args[0][0] - .25 * 1.36) < 1e-6); z.act, z.pace = act, 0.
    ok("it charges", "tell" in seen and seen & {"charge", "dazed"}, str(seen)); ok("and hits hard", q.doing[6] in (0, 1, 2, 3) and q.trip.health < 9999.); z.health = 50.; had = len(q.spots); q.bullet(types.SimpleNamespace(name="Rifle"), z, (z.at[0], z.at[1], z.at[2] + 1.2), 5.); run(.3); ok("it can be killed", not z.alive and q.doing[6] == "dying" and len(q.spots) == had + 1 and "dead" in q.line, str(q.line)); run(2); ok("it falls by its own move, and isn't tipped over as well", q.bodies[6][0].rot.pitch == 0. if isinstance(q.bodies[6], (tuple, list)) else q.bodies[6].rot.pitch == 0.)
    s = q.spots[-1]; put(s.at[0] - 1., s.at[1], s.at[2], 0.); q.trip.pack.items = []; q.said = 0.; run(.3); ok("and searched", q.line == "E   Search the Verger", str(q.line)); run(3.4, "E"); run(.1); run(.1, "E"); run(.1); ok("for what it swallowed", q.trip.pack.worth > 180, str(q.trip.pack.worth)); q.trip.health = 100.; q.hunt.look = lambda *a: None
    t.pack.items = [L.NAMES.index("Family photograph"), L.NAMES.index("Relic")]
    # out by the lift
    w = q.ways[0]; put(*w.at); run(.2); ok("the lift can be called", q.line.startswith("E   Ring")); run(.1, "E"); ok("and is coming", w.state == "coming"); run(26); ok("it comes down and counts", w.state == "open" and q.line in LOOP.LL.GOING, str((w.state, q.line))); run(7); up_ = g.pawn.at[2] / 100. - w.at[2] if hasattr(g.pawn.at, "__getitem__") else g.pawn.at.z / 100. - w.at[2]; ok("and carries you up its shaft", w.riding and 1. < up_ < 40., str((w.state, up_))); name = run(20); ok("it takes you up", name == "Surface"); run(2); r = W.trip.result; ok("and you are paid", W.trip.kept["money"] == 19 and W.trip.kept["stash"].get("Relic") == 1 and r and r["met"] == [0], str(W.trip.kept)); ok("the request is off your list", json.load(open(os.path.join(HOME, "Saved", "Menu.json")))["taken"] == [False, True, False, False]); run(.1, "E"); run(.1); ok("E carries on", W.trip.result is None and not W.loop.open); run(.1); run(.1, "M"); run(.3); m = W.menu; m.do("go:stash"); m.dirty = True; run(.1); ok("your stash shows what you brought up", "lift:Relic" in [s[0] for s in m.now()["spots"]] and not broke(), errors()); m.do("lift:Relic"); ok("and sells it", W.trip.kept["money"] == 179 and "Relic" not in W.trip.kept["stash"]); run(.1); m.do("away:0"); ok("dynamite can be put by", W.trip.kept["stash"].get("Dynamite") == 1 or not any(W.trip.kept["belt"][:1])); W.trip.kept["stash"] = {n: 11 for n in ML.STUFF}; m.dirty = True; run(.1); ok("a full stash fits on the screen", len(m.now()["cards"]) <= ML.CARDS and any(s[0] == "page:1" for s in m.now()["spots"]), str(len(m.now()["cards"]))); m.do("page:1"); run(.1); W.trip.kept["stash"] = {}
    m.do("go:traders"); W.trip.kept["belt"][2] = 0; m.dirty = True; run(.1); have = {s[0] for s in m.now()["spots"]}; ok("the traders sell no guns or dynamite", "buy:tonic" in have and not {"buy:guns", "buy:dynamite"} & have); m.do("buy:tonic"); ok("but do sell a tonic", W.trip.kept["belt"][2] == 1 and W.trip.kept["money"] == 164); W.trip.kept["money"] = 0; ok("not on credit", not [s for s in m.now()["spots"] if s[0][:4] == "buy:"]); W.trip.kept["money"] = 179
    m.do("go:settings"); m.dirty = True; m.do("set:mouse:3"); m.do("set:bright:1"); m.do("set:quality:2"); run(.1); ok("Unreal is told", "sg.ShadowQuality 1" in g.commands and next(a for a in g.actors if isinstance(a, PostProcessVolume)).grade.set_editor_property.call_args[0] == ("auto_exposure_bias", TU.now.exposure), str(g.commands)); m.do("go:graphics"); m.do("set:size:4"); m.do("set:wide:2"); m.dirty = True; run(.1); ok("so is the resolution", any(c.startswith("r.ScreenPercentage") for c in g.commands) and HL.FOV == 100. and 5 < len(m.now()["cards"]) <= ML.CARDS, str(g.commands[-3:])); m.do("set:size:-4"); run(.1); ok("and put back as it was", g.commands[-1] == "r.ScreenPercentage 0" or "OverridePIE" in g.commands[-1], g.commands[-1]); m.do("set:wide:-2"); m.do("go:settings"); m.dirty = True; run(.1); ok("the settings change", TU.now.mouse == 13 and TU.now.bright == 6 and m.now()["cards"]); m.do("bind:J"); run(.2); run(.1, "K"); run(.2); ok("a key can be moved", TU.now.keys["J"] == "K" and m.binding is None and W.menu is m and not broke(), str(TU.now.keys["J"]) + errors()); run(.1, "M"); run(.3); run(.1, "J"); ok("the old one does nothing", W.loop.page is None); run(.1); run(.1, "K"); ok("and the new one works", W.loop.page == "journal"); on, cell, size, shift = W.loop.card("FootKey"); ok("the screen says so", on and cell == LOOP.LL.row(TU.ORDER.index("K"), len(TU.ORDER))); run(.1); run(.1, "K"); TU.now.back(); run(.1)
    put(.4, 15., .14); run(.2); ok("the apothecary offers", "apothecary" in W.loop.line); had, W.trip.kept["belt"][1] = W.trip.kept["bandages"], 0; run(.1, "E"); run(.1); run(.1, "One"); ok("and sells", W.trip.kept["bandages"] == had + 1 and W.trip.kept["money"] == 171); run(.1, "Two"); ok("a medkit too", W.trip.kept["belt"][1] == 1 and W.trip.kept["money"] == 136); W.trip.kept["money"] = 171; run(.1, "E"); put(25, -25, .14); run(.2); run(.1, "E"); run(.1); W.trip.kept["belt"][0] = 0; run(.1, "Two"); ok("the outfitter sells dynamite", W.loop.page == "pack" and W.trip.kept["belt"][0] == 1 and W.trip.kept["money"] == 141); run(.1, "One"); ok("and packs", W.trip.kept["room"] == 16. and W.trip.kept["money"] == 101); W.trip.kept["money"] = 171; W.trip.kept["room"] = 12.; run(.1, "E")
    # dying, drowning, and really being hunted
    # what is somewhere else every time, and what gives you away
    q = down(); m = q.hunt.map; q.hunt.look = lambda *a: None; q.boss.mind.angry = False; e = q.loose; kinds = [s.kind for s in q.spots]; [kinds.remove("body") for s in L.spots(os.path.join(ROOT, "Art", "lantern_row.tsv"), m) if s.kind == "body"]; ok("safes, cabinets, pumps and bodies are put about", [kinds.count(k) for k in ("safe", "medicine cabinet", "body")] == [LO.SEARCHED[k][1] for k in (0, 1, 3)] and kinds.count("steam pump") == 3, str([kinds.count(k) for k in ("safe", "medicine cabinet", "steam pump", "body")])); ok("and so is what gives you away", len(e.glass) == LO.GLASS + LO.SHOPFRONTS * any(L.place(*p) == L.EXCHANGE for p in m.at) and LO.CHAINS - 3 <= len(e.chains) <= LO.CHAINS and len(e.flocks) == LO.FLOCKS and len(e.creaky) > 40, f"{len(e.glass)} {len(e.chains)} {len(e.flocks)} {len(e.creaky)}")
    s = next(s for s in q.spots if s.kind == "safe"); put(s.at[0] - 1., s.at[1], s.at[2]); q.trip.belt[B.KEY] = 1; q.said = 0.; run(.2); ok("a safe wants a key", s.locked and q.line == "E   Unlock the safe", str(q.line)); run(1.5, "E"); run(.1); run(3.6, "E"); run(.1); run(.1, "E"); run(.1); ok("and is worth it", not s.locked and q.trip.pack.worth >= 48, str(q.trip.pack.worth))
    heard = []; real = q.hunt.noise; q.hunt.noise = lambda at, carry, by=None: (heard.append(carry), real(at, carry, by)); at = e.glass[0]; put(*at); run(1.2, "W"); ok("glass is loud underfoot", max(heard) >= 24., str(max(heard))); heard.clear(); put(*at); run(1.2, "W", "LeftControl"); ok("but not if you creep", heard and max(heard) < 10., str(heard)); heard.clear(); c = e.chains[0]; put(c[0][0] - .7, c[0][1], c[0][2]); run(.4, "W"); ok("chains rattle and swing", c[2] > 0. and max(heard) >= 24.); run(3); ok("and hang still again", c[2] == 0.)
    j = next(n for n in e.creaky if all(math.dist(m.at[n], p) > 3. for p in e.glass + [c[0] for c in e.chains])); heard.clear(); e.quiet = 0.; p = types.SimpleNamespace(at=m.at[j], gait=2, moving=True); ok("boards creak", e.step(p, j) and max(heard) == 17.); e.quiet = 0.; p.gait = 1; ok("not under somebody creeping", not e.step(p, j))
    clear(q); f = next(f for f in e.flocks if f[2] is None); heard.clear(); put(f[0][0] - 12., f[0][1], f[0][2]); run(.2); ok("crows sit until you come close", f[2] is None and not e.actors["Crow"][f[1][0][0]].hidden); put(f[0][0] - 3., f[0][1], f[0][2]); run(.3, "W"); ok("then they are off, and heard", f[2] is not None and max(heard) >= 45.); run(6); ok("and gone", e.actors["Crow"][f[1][0][0]].hidden and not broke(), errors()); f = next(f for f in e.flocks if f[2] is None); e.loud(f[0], 95.); ok("a shot sends them up too", f[2] is not None)
    # somebody missing, and ichor
    k = W.trip.kept; ok("the new jobs come first", [Q.next_for(i, [0] * 13) for i in range(5)] == [0, 1, 12, 10, 11] and Q.next_for(3, [0, 0, 0, 1] + [0] * 9) == 3); W.trip.end("dead"); W.trip.result = None; level("Surface"); run(1); k["quests"][:] = [0] * 10 + [1, 0, 1] + [0] * (len(Q.QUESTS) - 13); q = down(); q.hunt.look = lambda *a: None; j = q.jobs; ok("the trail starts at the lodgings", set(q.goods) == {10} and L.place(*q.goods[10]) == L.HOMES and q.props[10].hidden and not j.clues[10].hidden, str(q.goods)); put(*q.goods[10]); q.said = 0.; run(.2); ok("something was left there", q.line == "E   Look at what they left", str(q.line)); run(.1, "E"); ok("it says where next", "The Works" in q.line and L.place(*q.goods[10]) == L.WORKS and k["clues"] == {"10": 1}, str(q.line)); run(.1); run(.1, "J"); run(.1); ok("the journal remembers", ("Bell ringer's key", "He went to The Works to find who rang the bell") in [LOOP.LL.NOTES[i] for i in q.notes], str(q.notes)); run(.1, "J"); run(.1)
    put(*q.goods[10]); run(.2); run(.1, "E"); run(.1); ok("then a body", L.place(*q.goods[10]) == L.TUNNELS and not q.props[10].hidden and j.clues[10].hidden); put(*q.goods[10]); q.said = 0.; run(.2); ok("with a key", q.line == "E   Take it: bell ringer's key", str(q.line)); run(.1, "E"); ok("which you take, and leave the dead", Q.FIRST + 10 in q.trip.pack.items and not q.props[10].hidden and 10 not in q.goods)
    ok("ichor can be drawn in enough places", len(j.left) >= 6, str(len(j.left))); at = j.left[0]; got = []; b = q.hunt.map.at[q.hunt.map.nearest(at, 2.6, main=True)]
    for at in list(j.left)[:3]: b = q.hunt.map.at[q.hunt.map.nearest(at, 2.6, main=True)]; put(b[0], b[1], b[2], math.degrees(math.atan2(at[1] - b[1], at[0] - b[0]))); q.said = 0.; run(.2); got.append(q.line); run(3.9, "E"); run(.1)
    ok("hold on until it stops", got == ["E   Draw off some ichor"] * 3 and q.trip.pack.items.count(Q.FIRST + 12) == 3 and not j.short() and "enough" in q.line and not broke(), f"{got} {q.trip.pack.items} {q.line} {errors()}"); q.trip.pack.items.remove(Q.FIRST + 12); two = list(q.trip.pack.items); q.trip.end("out"); ok("two samples are not three", k["quests"][12] == Q.ASKED and k["quests"][10] == Q.FOUND); k["quests"][:] = [0] * len(Q.QUESTS); k["clues"] = {}; level("Surface"); W.trip.result = None; run(1); W.trip.down = True
    # hiring, and Scrappers
    k = W.trip.kept; run(.2); run(.1, "M"); run(.3); m = W.menu; m.do("go:delvers"); m.do("pick:marine"); k["money"] = 399; acts = lambda: {s[0] for s in m.now()["spots"]}; ok("you can't hire on tick", not {"hire", "send"} & acts() and not W.trip.hire("marine")); k["money"] = 420; m.dirty = True; run(.1); ok("but you can pay", "hire" in acts()); m.do("hire"); m.dirty = True; run(.1); ok("and then they are yours", k["money"] == 20 and "main" in acts() and T.Trip(W.trip.path).kept["delvers"].get("marine") == [0, 0] and not broke(), errors()); m.do("main"); m.dirty = True; run(.1); ok("to make your one main Delver", m.kept["who"] == m.kept["main"] == "marine" and "send" in acts()); m.do("pick:baker"); ok("and the other rests", "main" in acts() and "send" not in acts()); m.do("main"); m.do("pick:marine"); m.do("main")
    k["guns"] = T.ISSUE + ["Volley"]; k["kit"] = ["Volley", "Revolver"]; k["belt"] = [2, 1, 1, 1, 0, 0, 0]; k["bandages"] = 3; k["room"] = 16.; m.do("go:delvers"); m.do("pick:new"); m.dirty = True; run(.1); m.do("recruit"); m.dirty = True; run(.1); m.do("send"); ok("a Scrapper is free", m.kept["who"][:8] == "scrapper" and m.kept["main"] == "marine" and k["scrappers"], str(m.kept)); them = m.kept["who"]; mine = {n: json.dumps(k[n]) for n in ("guns", "kit", "belt", "bandages", "room", "money")}; put_ = json.load(open(os.path.join(HOME, "Saved", "Menu.json"))); level("LanternRow"); g.rooms = True; run(60, until=lambda: W.loop and W.loop.hunt); g.rooms = False; q = W.loop; ok("and brings their own things", W.held.order == ["Rifle"] and W.held.guns["Rifle"]["spare"] == T.SCRAP_ROUNDS and q.trip.belt == [0] * len(B.THINGS) and q.trip.bandages == 1 and q.trip.pack.room == 12., str((W.held.order, q.trip.belt)))
    q.trip.health = 0.; q.trip.spared = True; run(6); ok("a dead Scrapper is gone", not W.trip.person(them)); ok("so nothing of yours is lost", {n: json.dumps(k[n]) for n in mine} == mine, str(k)); W.trip.result = None; run(1); ok("and you have your own guns again up top", W.held.order == ["Volley", "Revolver"]); t = T.Trip(W.trip.path + "2"); t.begin([False] * 4, "scrapper"); t.belt[B.KEY] = 2; t.bandages = 2; t.pack.items = [21]; t.end("out"); ok("what a Scrapper finds is yours", t.kept["stash"] == {"Relic": 1, "Key": 2, "Clean bandage": 1} and t.kept["belt"] == B.START); t.begin([False] * 4, "marine"); t.end("dead"); ok("a Delver's trips are counted", t.kept["delvers"] == {"marine": [1, 0]})
    # the mystic, and what a perk does
    W.menu = None; level("Surface"); run(.5); k["quests"][:] = [0] * len(Q.QUESTS); W.trip.result = None; put(Q.MYSTIC[0] - 1.5, Q.MYSTIC[1], 0.); W.loop.said = 0.; run(.2); ok("you can talk to Zerrin", W.loop.line == LOOP.LL.SEER, str(W.loop.line)); run(.1, "E"); run(.3); m = W.menu; ok("who opens the perks, for your last Delver", m and m.screen == "perks" and m.look == "marine", str(m and (m.screen, m.look))); acts = lambda: {s[0] for s in m.now()["spots"]}
    m.do("perk:hands"); ok("one point isn't enough for most", not W.trip.person("marine")["perks"]); W.trip.person("marine")["xp"] = 9999; k["yours"] = 99999; m.do("perk:notyet"); m.do("perk:hands"); m.do("perk:picks"); m.do("perk:mule"); ok("but fifty go a long way", W.trip.person("marine")["perks"] == ["notyet", "hands", "picks", "mule"] and "perk:hands" in acts() and not broke(), errors()); m.do("perk:hands"); ok("you can change your mind", "hands" not in W.trip.person("marine")["perks"]); m.dirty = True; run(.2); ok("the pointer is never under a picture", len(m.now()["cards"]) <= ML.CARDS); run(.1, "M"); run(.2); ok("and it closes again", W.menu is None)
    json.dump(dict(json.load(open(os.path.join(HOME, "Saved", "Menu.json"))), who="marine"), open(os.path.join(HOME, "Saved", "Menu.json"), "w")); level("LanternRow"); g.rooms = True; run(60, until=lambda: W.loop and W.loop.hunt); g.rooms = False; q = W.loop; clear(q); ok("they work down there", q.trip.pack.room == k["room"] + 4. and q.trip.can("picks"), str((q.trip.pack.room, q.trip.who)))
    s = next(s for s in q.spots if s.locked and not any(o is not s and math.dist(o.at, s.at) < 3. for o in q.spots) and (put(s.at[0] - 1.1, s.at[1], s.at[2]) or q.beside() is s)); q.trip.belt[B.KEY] = 0; q.said = 0.; run(.2); ok("a lock can be picked", q.line == "E   Pick the lock", str(q.line)); run(7.4, "E"); ok("slowly", not s.locked and not broke(), errors())
    q.trip.health = 0.; run(.1); ok("Not Yet", q.trip.health == 25. and not q.dying); q.trip.health = 0.; run(6); ok("but only once", W.trip.result and W.trip.result["how"] == "dead"); ok("and then it is all forgotten, except your own level", W.trip.person("marine") == {"xp": 0, "perks": [], "new": []} and k["yours"] >= 99999); W.trip.result = None; run(.5)
    m = LOOP.sent(); level("Surface"); W.trip = None; W.asked = False; run(1); m = W.menu; ok("when you load in, your last Delver is ready", m.screen == "main" and m.kept["who"] == m.kept["main"] == "marine"); run(.1, "M"); run(.2); k = W.trip.kept; W.trip.taken = [False] * 4
    k["money"], k["guns"], k["kit"], k["room"] = 171, list(T.ISSUE), T.ISSUE[:2], 12.; level("Surface"); run(1); W.trip.down = True
    # the other ways out, once the map has them
    f = os.path.join(HOME, "exits.tsv"); open(f, "w").write("# name x y z near\ntunnel 20 0 0 1.5\ncarriage -20 0 0 2.5  # here\n"); two = T.ways(f)[2:]; ok("the map says where the tunnel and the carriage are", [(w.name, w.at) for w in two] == [("tunnel", (20., 0., 0.)), ("carriage", (-20., 0., 0.))])
    W.trip.end("dead"); W.trip.result = None; level("Surface"); run(1); q = down(); q.hunt.look = lambda *a: None; q.ways = q.ways[:2] + two; m = q.hunt.map; spot_ = m.at[m.nearest((20., 0., 0.), main=True)]; two[0].at = spot_; put(*spot_); q.trip.belt[B.KEY] = 0; q.said = 0.; run(.2); ok("the grate can be forced", q.line.startswith("E   Force"), str(q.line)); run(6., "E"); run(.2); run(8.3, "E"); run(.1); ok("slowly, and it keeps what you have done", two[0].open and q.ways[2] is two[0], f"{two[0].done:.1f}"); q.said = 0.; run(.1); ok("then climbed", q.line == "E   Climb out" and q.card("Exit3")[0] and len(q.ways) > 3 and q.nearest[0] == two[0].at and list(q.held.exit[:2]) == [c * 100. for c in two[0].at[:2]], str(q.line)); q.trip.health = 999.; ok("and you are out", run(5., "E") == "Surface" and W.trip.kept["trips"] and W.trip.result["how"] == "out" and not broke(), errors()); W.trip.result = None; run(1)
    q = down(); q.hunt.look = lambda *a: None; g_ = T.ways(f)[2]; q.ways.append(g_); g_.at = spot_; put(*spot_); q.trip.belt[B.KEY] = 1; run(1.7, "E"); ok("a key is quicker", g_.open and q.trip.belt[B.KEY] == 0); c = two[1]; q.ways[2] = c; c.at = m.at[m.nearest((-20., 0., 0.), main=True)]; put(*c.at); run(.1); q.said = 0.; run(.1); ok("the carriage can be called", q.line == "E   Throw the signal for the carriage", str(q.line)); q.trip.health = 9999.; run(.1, "E"); ok("and takes you home", c.state == "coming" and run(45) == "Surface" and W.trip.result["how"] == "out", c.state); W.trip.result = None; run(1); W.trip.down = True
    q.trip.end("dead"); q.trip.result = None; level("Surface"); run(1); q = down(); q.trip.pack.items = [21]; q.trip.health = 0.; came = run(6); ok("dying brings you back up", came == "Surface" and W.trip.result["how"] == "dead" and W.trip.kept["money"] == 171, str((came, W.trip.result, W.trip.kept))); run(1); q = down(); put(60, 0, -4.0); ok("so does drowning", run(80) == "Surface" and W.trip.result["how"] == "drowned", errors())
    # the train, with a made-up one in place of train.py's
    class Mock:
        def __init__(s, world, u): s.moved, s.front, s.here, s.speed, s.x = (0., 0.), (0., 0., 0.), False, 0., 0.
        def tick(s, way, dt):
            x = {"idle": -400., "coming": -11. * max(0., way.left - .01), "open": 0., "leaving": .8 * (way.LEAVES - way.left) ** 2}[way.state]; s.moved = (x - s.x if way.state == "leaving" else 0., 0.); s.speed = abs(x - s.x) / dt if way.state != "idle" else 0.; s.x = x; s.front = (a_[0] + 5. + x, a_[1], a_[2]); s.here = way.state == "open"
        def hits(s, x, y, z): return abs(x - s.front[0] + 5.) < 5. and abs(y - a_[1]) < 1.3 and not math.dist((x, y), (s.front[0] - 5., a_[1])) < 1.3
    real, sys.modules["train"] = sys.modules.get("train"), types.ModuleType("train"); sys.modules["train"].Train = Mock; plain = T.EXITS; ways_ = T.ways; m = LOOP.SOUND["map"]; a_ = m.at[m.nearest((-20., 0., 0.), main=True)]; s_ = m.at[m.nearest((20., 0., 0.), main=True)]
    f = os.path.join(HOME, "train.tsv"); open(f, "w").write("carriage %f %f %f 1.3\nsignal %f %f %f 1.5\n" % (a_[0], -a_[1], a_[2], s_[0], -s_[1], s_[2])); T.ways = lambda: ways_(f)
    def call(): W.trip.end("dead"); W.trip.result = None; level("Surface"); run(1); q = down(); q.hunt.look = lambda *a: None; put(*s_); near_ = q.hunt.all[0]; near_.at = q.hunt.map.at[q.hunt.map.nearest((a_[0] - 45., a_[1], a_[2]), 40., main=True)]; near_.path = []; q.trip.health = 100.; q.said = 0.; run(.1); line = q.line; run(.1, "E"); return q, line
    q, line = call(); w = q.line_out; ok("the lever calls the train", line == LOOP.LL.TRAIN[0] and w.state == "coming" and q.line == LOOP.LL.TRAIN[1], str((line, w.state, q.line))); q.trip.health = 1e6; g.sounds.clear(); run(6); ok("and calls them to it", any(h.mind.called and math.dist(h.mind.clue, a_) < 9. for h in q.hunt.all)); q.hunt.tick = lambda *a: []; [setattr(h, "at", (0., 0., -50.)) for h in q.hunt.all]; run(35); ok("you hear it come", w.state == "open" and not broke(), errors()); put(*a_); run(1.); ok("you are told to hold on", q.line == LOOP.LL.TRAIN[5] and q.card("Prompt")[0], str(q.line)); run(24.2, until=lambda: w.state == "leaving"); at_ = g.pawn.at.x; run(2., "W"); ok("it takes you with it", w.riding and abs(g.pawn.at.x - at_ - 100 * q.train.x) < 40., f"{g.pawn.at.x - at_:.0f} {q.train.x:.1f}"); ok("and out", run(6) == "Surface" and W.trip.result["how"] == "out" and not broke(), errors()); run(1)
    q, _ = call(); q.trip.health = 1e6; w = q.line_out; put(s_[0], s_[1] + 6., s_[2]); run(66); ok("it goes without you", w.state == "leaving" and not w.riding and q.line == LOOP.LL.TRAIN[3], str((w.state, q.line))); run(13); put(*s_); q.said = 0.; run(.1); ok("and can be called again", w.state == "idle" and q.line == LOOP.LL.TRAIN[0], str(q.line))
    q, _ = call(); q.trip.health = 1e6; h_ = q.hunt.all[0]; h_.at = (a_[0] - 60., a_[1], a_[2]); q.hunt.tick = lambda *a: []; put(a_[0] - 30., a_[1], a_[2]); run(41, until=lambda: q.trip.health <= 0.); ok("standing in front of it is the end of you, and of them", q.trip.health <= 0. and not h_.alive and not broke(), errors()); T.ways = ways_; sys.modules.pop("train")
    if real: sys.modules["train"] = real
    W.trip.end("dead"); W.trip.result = None; level("Surface"); run(1); W.trip.down = True
    q = down(); q.trip.health = 100.; import time; worst, t_ = 0., time.perf_counter()
    for _ in q.read(): worst, t_ = max(worst, time.perf_counter() - t_), time.perf_counter()
    ok("arriving never stops the game for long", worst < .4, f"{worst * 1000:.0f} ms at worst"); W.trip.end("dead"); W.trip.result = None; level("Surface"); run(1); W.trip.down = True
    q = down(); q.hunt.look = lambda *a: None; m = q.hunt.map; real = q.held.meets
    for stuff, foot in (("MI_Planks", "Step_Wood"), ("MI_Iron", "Step_Metal"), ("MI_Growth", "Step_Flesh"), ("MI_Cobble", "Step_")):
        q.held.meets = lambda a, b, bodies=True: (.3, (0., 0., 1.), stuff, None) if a[:2] == b[:2] and a[2] > b[2] else real(a, b, bodies)
        put(12., 0., 0., 0.); q.trip.health = 1e6; g.sounds.clear(); run(2., "W"); heard = [str(x).split("/")[-1] for x in g.sounds if "/Step_" in str(x)]; ok("your feet on " + stuff, heard and all(x[:-1].rstrip("_") == foot.rstrip("_") for x in heard), str(heard))
        o = q.hunt.all[0]; o.health = 130.; me_ = q.feet(); g.sounds.clear()
        for j in range(40): o.at, o.pace = m.at[m.nearest((me_[0] + 4. + j * .1, me_[1], me_[2]))], 2.; q.dark.steps(.1); q.hunt.jobs.run(.05)
        theirs = [str(x).split("/")[-1] for x in g.sounds]; ok("and theirs", any("Pad" in x for x in theirs) and any(foot in x for x in theirs) == (foot != "Step_"), str(theirs))
    q.held.meets = real; W.trip.end("dead"); W.trip.result = None; level("Surface"); run(1); W.trip.down = True
    import arrivals as AR; been, S_ = [], {s[0]: s for s in AR.places()}
    for _ in range(6):   # Deploy, from the menu
        W.trip.result = None; run(.3); run(.1, "M"); run(.2); W.menu.do("choose"); real_, W.menu.tick = W.menu.tick, lambda *a: "deploy"; run(.2); run(.1); p_ = g.pawn.at; been.append((W.begun, math.dist((p_.x / 100, p_.y / 100), S_[W.begun][1][:2]) if W.begun else 99, g.level)); W.trip.end("dead"); W.trip.result = None; level("Surface"); run(1)
    ok("Deploy puts you at one of the places to start, and never the same twice running", all(b[2] == "LanternRow" and b[1] < 1. for b in been) and all(a_[0] != b[0] for a_, b in zip(been, been[1:])), str(been) + errors())
    import words as WO, loop_layout as LL_
    for who_, at_ in ((LOOP.BO.Lighterman, (413.5, 364.5, -8.)), (LOOP.BO.Turnkey, (514., 482., -8.))):   # the other two big ones, in their own homes
        BIG[0] = who_; q = down(); m = q.hunt.map; z = q.boss; z.mind.r.seed(4); w_ = WO.BIG[who_.kind]
        ok("you hear that %s is about" % who_.name, q.line == w_[0] and type(z) is who_ and [h for h in q.hunt.all if h.boss] == [z], str(q.line)); clear(q); q.hunt.jobs.todo.clear()
        q.trip.health = 9999.; q.said = 0.; q.warned = False; put(*m.at[m.nearest(at_, main=True)], 0.); run(.3); ok("and are warned near it", q.line == w_[1], str((q.line, math.dist(z.at, q.feet()))))
        seen, g.sounds = set(), []; q.hunt.look = lambda h, prey: math.dist(h.at, prey.at) if h.boss and math.dist(h.at, prey.at) < 40. else None; z.mind.interest = 9.
        for _ in range(420): run(.1); clear(q); seen.add(z.act); q.trip.health = max(q.trip.health, 5000.); seen.add(q.line)
        ok("it wakes", w_[2] in seen, str(seen)); ok("and fights its own way", ({"rise", "leap", "dive", "under"} if who_ is LOOP.BO.Lighterman else {"tell", "dazed"}) <= seen and q.trip.health < 9999., str(seen)); ok("with its own voice", {str(x).split("/")[-1].split("_")[0] for x in g.sounds} >= {who_.kind} and not broke(), str(set(map(str, g.sounds))) + errors())
        ok("under its own name", q.card("BossName")[1] == LL_.row(LL_.TITLES.index(who_.name), len(LL_.TITLES)))
        z.health = 1.; z.act = None if who_ is not LOOP.BO.Lighterman else "rise"; q.bullet(types.SimpleNamespace(name="Rifle"), z, (z.at[0], z.at[1], z.at[2] + 1.6), 5.); ok("it dies", not z.alive and q.line == w_[3], str((q.line, z.health))); run(2.); s = q.spots[-1]; put(*m.at[m.nearest(s.at, main=True)], 0.); q.trip.pack.items = []; q.said = 0.; q.warned = True; run(.3); ok("and can be searched", q.line == "E   Search the " + who_.kind, str((q.line, s.at)))
        W.trip.end("dead"); W.trip.result = None; level("Surface"); run(1); W.trip.down = True
    # weapons lying about
    BIG[0] = LOOP.BO.Boss; k = W.trip.kept; k["guns"], k["kit"], k["belt"], k["stash"] = list(T.ISSUE), ["Rifle", "Revolver"], list(B.START), {}; q = down(); clear(q); t, e, f_ = W.trip, W.held, q.finds
    for f in list(f_.all): f_.gone(f)
    here = lambda what: f_.lay(what, ((21.2, 0., .0), 30.)); put(20., 0., 0.); g.look = Rot(0., -52., 0.); q.goods, spots_ = {}, q.spots; q.spots = []; q.said = 0.
    f = here("Musket"); run(.2); ok("a musket on the floor in front of you", q.line == "E   Swap what you have for the musket" and not f.actor.hidden, str(q.line) + errors()); g.look = Rot(0., 0., 180.); q.said = 0.; run(.2); ok("only if you look at it", q.said == 0.); g.look = Rot(0., -52., 0.)
    e.guns["Rifle"].update(loaded=0, spare=7); run(.2); run(.1, "E"); run(.7); ok("you take it", e.name == "Musket" and t.carrying == ["Musket", "Revolver"] and e.order == t.carrying and e.loaded == 1 and e.spare == 2 and f.actor.hidden, str((e.name, t.carrying, e.guns["Musket"])) + errors())
    ok("and leave what you had in its place", [(x.what, x.rounds["loaded"], x.rounds["spare"]) for x in f_.all] == [("Rifle", 0, 7)]); g.look = Rot(); run(.1, "LeftMouseButton"); run(1.); run(.1, "R"); run(8.); ok("it takes an age to load", e.loaded == 0 and e.load is not None); run(4.); ok("but it does", e.loaded == 1 and e.spare == 1)
    for x in list(f_.all): f_.gone(x)
    here("Revolver"); g.look = Rot(0., -52., 0.); q.said = 0.; was = e.guns["Revolver"]["spare"] = 10; run(.2); ok("one like yours is only cartridges", q.line == "E   Take the cartridges out of it", str(q.line)); run(.1, "E"); run(.1); ok("and you have them", e.guns["Revolver"]["spare"] > was and not f_.all)
    here("Sledge"); q.said = 0.; run(.2); ok("a sledgehammer", q.line == "E   Take the sledgehammer", str(q.line)); run(.1, "E"); run(.1); ok("hangs on your belt", t.belt[B.SLEDGE] == 1 and not f_.all); here("Sabre"); run(.2); run(.1, "E"); run(.1); ok("one at a time", t.belt[B.SABRE] == 1 and t.belt[B.SLEDGE] == 0 and [x.what for x in f_.all] == ["Sledge"])
    g.look = Rot(); h = next(x for x in q.hunt.all if not x.boss); h.mind.think = lambda *a: H.Intent(h.at); q.hunt.look = lambda x, *a: 1.5 if x is h else None; h.health, h.at, b = 130., (21.8, 0., 0.), q.bag; q.wind.left = 100.; run(.2); run(.1, "V"); ok("V swings it", b.doing == "Sabre" and not b.parts["Sabre"].hidden and b.parts["Knife"].hidden, str(b.doing) + errors()); run(.7); ok("two cuts", h.health == 60.); run(.1, "V"); run(.7); ok("and it is dead", not h.alive)
    h = [x for x in q.hunt.all if x.alive and not x.boss][0]; h.mind.think = lambda *a: H.Intent(h.at); h.at = (21.8, 0., 0.); h.health = 1000.; q.hunt.look = lambda x, *a: 1.5 if x is h else None; t.belt[B.SABRE], t.belt[B.SLEDGE] = 0, 1; q.wind.left = 100.; run(.2); run(.1, "V"); run(.7); ok("the hammer stops them", h.reeling > 0. and h.health == 860. and not b.parts["Left"].hidden, str((h.reeling, h.health))); run(1.); ok("and is put away", b.parts["Left"].hidden and b.parts["Sledge"].hidden)
    t.end("out"); ok("what you bring out is yours", k["guns"] == ["Revolver", "Musket"] or k["guns"] == ["Rifle", "Revolver", "Musket"] and k["kit"] == ["Musket", "Revolver"] and k["belt"][B.SLEDGE] == 1, str((k["guns"], k["kit"], k["belt"]))); W.trip.result = None; level("Surface"); run(1); ok("up top too", W.held.order == ["Musket", "Revolver"] and not broke(), errors())
    k["kit"] = ["Musket", "Revolver"]; q = down(); W.trip.end("dead"); ok("and lost with you", k["guns"] == T.ISSUE and not any(k["belt"]), str(k["guns"])); W.trip.result = None; level("Surface"); run(1); W.trip.down = True
    BIG[0] = None
    q = down(); run(.5); Playing.end(); W.river.heard = W.air.told = None; run(.5); ok("losing the river's sound doesn't stop the river", not broke() and W.river.hum is None and W.air and W.air.hum is None, errors())
    q = down(); run(120, "W", until=lambda: broke() or g.opened); ok("two minutes of being hunted", not broke(), errors()); print(n[0], "checks,", n[1], "failed"); shutil.rmtree(HOME, ignore_errors=True); sys.exit(bool(n[1]))
