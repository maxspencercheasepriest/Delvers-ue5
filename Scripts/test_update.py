"""Opens one version after another against a stand-in for Unreal: only what is different may be made again, and what you end up with has to be the same as if it had all been made afresh.
It can't say how long Unreal takes.  python3 Scripts/test_update.py"""
import json, os, shutil, subprocess, sys, tempfile, types
from unittest.mock import MagicMock
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + "/Content/Python"); ONLY = "print" in sys.argv
HOME = sys.argv[2] if ONLY else tempfile.mkdtemp(); bad = [0]
def ok(name, good, note=""): bad[0] += not good; print(("ok    " if good else "FAIL  ") + name, "" if good else note)
for d in () if ONLY else ("Meshes", "Textures", "Weapons", "Held", "Hud", "Sounds", "Menu", "MySounds", "Models"):   # your copy: the real files, by links, so that one can be swapped
    os.makedirs(f"{HOME}/Art/{d}"); [os.symlink(f"{ROOT}/Art/{d}/{f}", f"{HOME}/Art/{d}/{f}") for f in os.listdir(f"{ROOT}/Art/{d}") if os.path.isfile(f"{ROOT}/Art/{d}/{f}")]
for f in () if ONLY else ("lantern_row.tsv", "surface.tsv", "weather_lantern_row.tsv", "weather_surface.tsv", "stains.tsv"): shutil.copy(f"{ROOT}/Art/{f}", f"{HOME}/Art/{f}")
if not ONLY: os.symlink(ROOT + "/Content", HOME + "/Content")
g = types.SimpleNamespace(assets={}, maps={}, open=None, brought=[], drawn=[], opened=[], unsaved=set(), gone=[], put=0, count=0, jointed=[], refuse=None)
class Names(type):
    def __getattr__(s, k):
        if k.startswith("__"): raise AttributeError(k)
        return k
class Bag:
    """Anything with a name in Unreal: remembers what it was told."""
    def __init__(s, name="", **k): s.name, s.p, s.did = name, dict(k), []
    def get_name(s): return s.name
    def set_editor_property(s, k, v): s.p[k] = v
    def get_editor_property(s, k):
        if k in ("static_materials",): return []
        if k in ("parent", "physics_asset"): return s.p.get(k)
        return s.p.setdefault(k, Bag(k))
    def __getattr__(s, k):
        if k.startswith("__") or k in ("p", "did", "name"): raise AttributeError(k)
        if k.endswith("component") or k in ("decal", "component"): return s.p.setdefault(k, Bag(k))
        if k == "get_bounds": return lambda: types.SimpleNamespace(box_extent=V(195., 0, 0), origin=V(0, 1., 0))
        if k == "get_num_materials": return lambda: 1
        if k == "get_material": return lambda i: Bag("MI_Lamp")
        if k == "set_default_custom_primitive_data_vector4": return lambda i, v: s.p.__setitem__("own %d" % i, repr(v))   # told again, it only knows the last
        return lambda *a, **q: s.did.append((k, a, q)) or s.name
class V:
    def __init__(s, x=0., y=0., z=0., *q, **k): s.x, s.y, s.z, s.k = float(x), float(y), float(z), (q, sorted(k.items()))
    def __add__(s, o): return V(s.x + o.x, s.y + o.y, s.z + o.z)
    def __repr__(s): return f"V{s.x, s.y, s.z, s.k}"
class Actor(Bag):
    def __init__(s, cls, at, rot): g.count += 1; super().__init__("%s_%d" % (cls, g.count)); s.cls, s.at, s.rot = cls, at, rot
    def actor_has_tag(s, t): return t in s.p.get("tags", [])
    def get_component_by_class(s, c): assert c.__name__ == "PoseableMeshComponent"; return s.p.get("posed")
    def set_actor_location_and_rotation(s, at, rot, *q): s.p["leans"] = (repr(at), said(rot))
    def get_actor_rotation(s): return types.SimpleNamespace(pitch=0., roll=0.)
class Subobjects:
    def k2_gather_subobject_data_for_instance(s, a): return [a]
    def add_new_subobject(s, q): q["parent_handle"].p["posed"] = Bag(q["new_class"].__name__); return q["parent_handle"], ""
def said(v, deep=0):
    """An actor in words, without its number: how two maps are compared."""
    if isinstance(v, Actor): return (v.cls, repr(v.at), said(v.rot), said(v.p), said(v.did))
    if isinstance(v, Bag): return (v.name, said(v.p), said(v.did))
    if isinstance(v, dict): return tuple(sorted((str(k), said(q)) for k, q in v.items()))
    if isinstance(v, (list, tuple)): return tuple(said(q) for q in v)
    return repr(v) if isinstance(v, (V, int, float, str, bool, type(None))) else type(v).__name__
class Eal:
    does_asset_exist = staticmethod(lambda p: p in g.assets or p in g.maps or p.startswith("/Engine/")); load_asset = staticmethod(lambda p: g.assets.get(p) or (Bag(p) if p.startswith("/Engine/") else None)); save_loaded_asset = staticmethod(lambda a, *q: g.unsaved.discard(a) or True); delete_asset = staticmethod(lambda p: g.gone.append(p.split("/")[-1]) or bool(g.assets.pop(p)))
    does_directory_exist = staticmethod(lambda p: False); load_blueprint_class = staticmethod(lambda p: "walk"); list_assets = staticmethod(lambda *a: [])
class Mel:
    def __getattr__(s, k):
        if k == "recompile_material": return lambda m: g.drawn.append(m.name) or (["no"] if g.refuse == m.name else [])
        if k == "create_material_expression": return lambda m, *a: Bag("box")
        if k == "get_num_material_expressions": return lambda m: 0
        if k == "get_material_expression_input_names": return lambda e: ["DDX", "DDY"]
        if k == "get_material_instance_scalar_parameter_value": return lambda *a: 0.
        return lambda *a, **q: True
class AnimSequence(Bag): pass
class Tools:
    def import_asset_tasks(s, q):
        for t in q:
            f = os.path.basename(t.p["filename"]); g.brought.append(f); name = f[:-4]; path = t.p["destination_path"] + "/" + name
            g.assets[path] = g.assets.get(path) or (AnimSequence if f.startswith("A_") else Bag)(name)
            if f.startswith(("SK_", "A_")):                                # a skeleton made for a body isn't saved with it
                s_ = t.p["options"].p.get("skeleton") or g.assets[path].p.get("skeleton") or Bag(name + "_Skeleton"); g.assets[path].p["skeleton"] = s_
                if s_.name == name + "_Skeleton": g.unsaved.add(s_)
    def create_asset(s, name, folder, *q): a = g.assets[folder + "/" + name] = Bag(name); return a
class Levels:
    def load_level(s, m): g.opened.append(m); g.open, g.now = m, list(g.maps[m]); return True
    def new_level(s, m): g.opened.append(m); g.open, g.now = m, []; return True
    def save_current_level(s): g.maps[g.open] = g.now; return True
class Cards:  # how a model is built
    def get_lod_build_settings(s, m, lod): return Bag("how") if "cards" not in m.p else m.p["cards"]
    def set_lod_build_settings(s, m, lod, how): m.p["cards"] = how
class Actors:
    def get_all_level_actors(s): return list(g.now)
    def destroy_actor(s, a): g.now.remove(a)
    def spawn_actor_from_class(s, cls, at, rot): a = Actor(cls if isinstance(cls, str) else cls.__name__, at, said(rot)); g.now.append(a); g.put += 1; return a
class U(types.ModuleType):
    def __getattr__(s, k):
        if k.startswith("__"): raise AttributeError(k)
        if k in ("Vector", "Rotator", "LinearColor", "Color", "Vector4"): return V
        if k.endswith(("Actor", "Volume", "Light", "Fog", "Start")) or k.startswith("MaterialExpression") or k == "Character": return k
        if k in ("CustomInput", "AssetImportTask", "FbxImportUI", "Material", "SoundAttenuation", "Key"): return lambda: Bag(k)
        if k.endswith("Factory") or k.endswith("FactoryNew"): return lambda: Bag(k)
        return Names(k, (), {})
u = U("unreal"); mel = Mel(); u.EditorAssetLibrary, u.MaterialEditingLibrary, u.AnimSequence, u.StaticMeshComponent = Eal, mel, AnimSequence, Bag
u.Paths = types.SimpleNamespace(project_dir=lambda: HOME, convert_relative_path_to_full=lambda p: p, engine_dir=lambda: HOME + "/nowhere/Engine", project_content_dir=lambda: HOME)
u.AssetToolsHelpers = types.SimpleNamespace(get_asset_tools=lambda t=Tools(): t); u.LevelEditorSubsystem, u.EditorActorSubsystem, u.UnrealEditorSubsystem, u.SkeletalMeshEditorSubsystem, u.StaticMeshEditorSubsystem = "les", "actors", "editor", "joints", "cards"
u.get_editor_subsystem = lambda k, q={"les": Levels(), "actors": Actors(), "editor": MagicMock(), "cards": Cards(), "joints": types.SimpleNamespace(create_physics_asset=lambda m, on, lod: made(m))}: q[k]
def made(m): p = "/Game/Kit/Bought/" + m.name + "_PhysicsAsset"; a = g.assets[p] = Bag(m.name + "_PhysicsAsset"); a.get_path_name = lambda: p + "." + a.name; m.p["physics_asset"] = a; g.jointed.append(m.name); return a
u.SystemLibrary = MagicMock(get_engine_version=lambda: "stand-in"); u.ScopedSlowTask = MagicMock(); u.BlueprintEditorLibrary = MagicMock(); u.get_default_object = lambda c: Bag("walk"); u.log = u.log_warning = u.log_error = lambda t: None
u.EditorDialog = types.SimpleNamespace(show_message=lambda *a: told.append(a[1])); told = []
u.EditorLoadingAndSavingUtils = types.SimpleNamespace(new_blank_map=lambda keep: g.gone.append("blank"))
u.is_editor = lambda: False
u.MathLibrary = types.SimpleNamespace(make_rot_from_xz=lambda x, z: V(x.x, x.y, x.z, z.x, z.y, z.z))
u.AddNewSubobjectParams, u.SubobjectDataSubsystem, u.get_engine_subsystem = (lambda **q: q), Subobjects(), lambda k: k
sys.modules["unreal"] = u
import build_lantern_row as B, bodies, cave_life as CL, init_unreal as I, lifts, unchanged as X
I.MADE = HOME + "/Saved/made.txt"
if ONLY: print(B.fingerprint()); sys.exit()
def tsv(name, change): f = f"{HOME}/Art/{name}.tsv"; q = open(f).read().split("\n"); change(q); open(f, "w").write("\n".join(q))
def opens():
    """Opens the project, as Unreal does: what was brought in, drawn, opened and put down."""
    B.FILES = X.Files(HOME + "/Saved/Files.json"); g.brought, g.drawn, g.opened, g.put, g.gone = [], [], [], 0, []; [a.p.update(skeleton=None) for a in g.assets.values() if a.p.get("skeleton") in g.unsaved and a.p.get("skeleton")]; g.unsaved.clear(); told.clear(); I.first_open(); g.opened = [m.split("/")[-1] for m in g.opened]; return g
def look(): return {m: sorted(map(repr, map(said, q))) for m, q in g.maps.items()}
def afresh():
    """Everything put down again from nothing, to compare with. Leaves things as it found them."""
    q = (g.assets, g.maps); shutil.copytree(HOME + "/Saved", HOME + "/Kept"); g.assets, g.maps = dict(g.assets), {}; os.remove(HOME + "/Saved/Built.json"); os.remove(HOME + "/Saved/LanternRow.built"); opens(); got = look(); g.assets, g.maps = q; shutil.rmtree(HOME + "/Saved"); os.rename(HOME + "/Kept", HOME + "/Saved"); return got
q = opens(); every, all_drawn = q.put, len(q.drawn); ok("the first time everything is made", sum("posed" in a.p for a in g.maps["/Game/Maps/LanternRow"]) == 6 + B.mates.LOOKS * B.mates.EACH and every > 11000 and len(q.brought) > 2000 and all_drawn > 30 and not B.WRONG and "ready" in told[-1], str((every, len(q.brought), all_drawn, B.WRONG[:2], told)))
q = opens(); ok("opened again, nothing is", (q.brought, q.drawn, q.put, q.opened, told) == ([], [], 0, ["Surface"], []), str((q.brought[:3], q.drawn[:3], q.put, q.opened)))
one, two = (subprocess.run([sys.executable, __file__, "print", HOME], capture_output=True, text=True, env=dict(os.environ, PYTHONHASHSEED=str(i))).stdout for i in (1, 2)); ok("it is reckoned the same whenever Unreal is started", one == two == open(HOME + "/Saved/LanternRow.built").read() + "\n", one + two)
# what lets the dead go limp
able = ["SK_" + q for q in bodies.can_die()]; ok("whatever can die has joints, and nobody else", {"SK_Wretch", "SK_Husk", "SK_Hollowed", "SK_Boss", "SK_Lighterman", "SK_Turnkey", "SK_Surgeon", "SK_Baker", "SK_Marine", "SK_Explorer"} == set(able) == set(g.jointed) and all(g.assets["/Game/Kit/Bought/" + q].p.get("physics_asset") for q in able), str((able, g.jointed)))
g.jointed.clear(); q = opens(); ok("they are made once", not g.jointed and not q.put)
del g.assets["/Game/Kit/Bought/SK_Boss_PhysicsAsset"]; g.assets["/Game/Kit/Bought/SK_Boss"].p["physics_asset"] = None; bodies.RING = (bodies.RING[0] + .5, *bodies.RING[1:]); q = opens(); ok("one that is deleted is made again, and only that", g.jointed == ["SK_Boss"] and not q.brought, str(g.jointed)); bodies.RING = (bodies.RING[0] - .5, *bodies.RING[1:]); opens()
# bodies and moves that lost their skeletons, as every one did before version 74
people = sorted(f for f in os.listdir(ROOT + "/Art/Models") if f.startswith(("SK_", "A_")) and f.endswith(".fbx")); held = lambda: all(g.assets["/Game/Kit/Bought/" + f[:-4]].p.get("skeleton") for f in people)
ok("every body and move still has its skeleton the next time", len(people) > 60 and held()); before = look()
for f in people: g.assets["/Game/Kit/Bought/" + f[:-4]].p["skeleton"] = None
bodies.BONES = "0"; q = opens(); ok("those that lost it come in again, and no other model", sorted(q.brought) == people and q.gone[0] == "blank" and len(q.gone) == len(people) + 1 + len(able) and "M_Kit" not in q.drawn and not B.WRONG and "ready" in told[-1], str((len(q.brought), q.gone[:3], q.drawn[:3], B.WRONG[:1]))); ok("whoever uses them is put down again as they were", look() == before)
q = opens(); ok("and then they keep it", held() and not q.brought and not q.put)
# a model that was only exported again, and one that is different
def swap(name, d): p = f"{HOME}/Art/Meshes/{name}"; os.remove(p); open(p, "wb").write(d)
f = "SM_Lift_Rails.fbx"; d = open(f"{ROOT}/Art/Meshes/{f}", "rb").read(); at = d.index(b"Millisecond") + 12; at2 = d.index(b"GeometryL") + 9; number = d[at2:at2 + 8]
again = d[:at] + b"\x01\x02" + d[at + 2:]; again = again.replace(number, b"\x11\x22\x33\x44\0\0\0\0"); ok("(the two exports do differ)", again != d and again.count(b"\x11\x22\x33\x44") >= 2)
swap(f, again); q = opens(); ok("a model that was only exported again isn't brought in", not q.brought and not q.put, str(q.brought))
i = d.index(b"Vertices") + 200; swap(f, d[:i] + bytes([d[i] ^ 1]) + d[i + 1:]); q = opens(); ok("one that is different is, and nothing else", q.brought == [f] and not q.drawn and not q.put, str((q.brought, q.drawn[:3], q.put)))
# a copy from before this: marks letter by letter, no list of what is standing
p = HOME + "/Saved/Imported.json"; h = json.load(open(p)); h = {k: B.IMPORTS + X.raw(f"{HOME}/Art/{k}") for k in h}; json.dump(h, open(p, "w")); os.remove(HOME + "/Saved/Built.json"); os.remove(HOME + "/Saved/Files.json"); open(HOME + "/Saved/LanternRow.built", "w").write("old")
q = opens(); ok("coming from an older version, no file is brought in twice", not q.brought and q.put == every, str((len(q.brought), q.put)))
# the map
def change(q): del q[100]; q[200] = q[200].replace("\t", "\t", 1); w = next(i for i, l in enumerate(q) if l.startswith("mesh\tBarrel") or i > 300 and l.startswith("mesh")); c = q[w].split("\t"); c[2] = str(float(c[2]) + 50.); q[w] = "\t".join(c); q.append(q[w]) if q[-1] else q.insert(-1, q[w])
tsv("lantern_row", change); q = opens(); ok("three changes to the map put down two things, and leave the square alone", q.put == 2 and q.opened == ["LanternRow", "Surface"] and not set(q.drawn) & {"M_Kit", "MI_MineRock"}, str((q.put, q.opened))); ok("and it is just as it would have been", look() == afresh())
was = dict(lifts.CARS); k = next(iter(was)); c = list(was[k]); c[4] = c[4] + 1.; lifts.CARS[k] = tuple(c); q = opens(); ok("a lift's lamp puts down only the lifts", q.put == 2 * len(was) and q.opened == ["LanternRow", "Surface"], str((q.put, q.opened))); ok("and it is just as it would have been", look() == afresh())
keep = bodies.RING; bodies.RING = (keep[0] + 1., *keep[1:]); q = opens(); ok("moving the women in the square leaves the underground alone", 0 < q.put < 60 and q.opened[0] == "Surface" and "LanternRow" not in q.opened, str((q.put, q.opened))); ok("and it is just as it would have been", look() == afresh())
def older(q): c = q[50].split("\t"); c[1] = "0:1 1:77 2:-100000"; q[50] = "\t".join(c)
tsv("weather_surface", older); q = opens(); ok("a wall that has aged differently puts nothing down again, and leaves the underground alone", q.put == 0 and q.opened[0] == "Surface" and "LanternRow" not in q.opened and "V(1.0, 77.0" in repr(look()), str((q.put, q.opened))); ok("and it is just as it would have been", look() == afresh())
# materials
n = next(iter(CL.SMOKE)); s = CL.SMOKE[n]; CL.SMOKE[n] = (s[0] * 1.1, *s[1:]); q = opens(); ok("thicker smoke draws only the cave's materials", 0 < len(q.drawn) < all_drawn and "M_Kit" not in q.drawn and "MI_" + n in q.drawn and not q.put, str((q.drawn, q.put)))
B.TEXTURED["Brick"] = (.1, 0); q = opens(); ok("and a change to brick only the kit's", "M_Kit" in q.drawn and "MI_" + n not in q.drawn, str(q.drawn))
del g.assets["/Game/Kit/Materials/M_KitGlass"]; B.TEXTURED["Brick"] = (.2, 0); q = opens(); ok("a material you deleted comes back", "/Game/Kit/Materials/M_KitGlass" in g.assets)
g.refuse = "M_KitDeep"; B.TEXTURED["Brick"] = (.3, 0); q = opens(); ok("if one can't be made you are told, and the rest is left alone", "part of the game is missing" in told[0] and not q.put, str(told)); ok("what is written down says it isn't whole", I.made() == (I.VERSION, False)); g.refuse = None; q = opens(); ok("and it is tried again next time", "M_KitDeep" in q.drawn and not q.put and "ready" in told[0], str((q.drawn, told)))
# something you did yourself
mine = Actor("StaticMeshActor", V(), None); g.maps["/Game/Maps/LanternRow"].append(mine); gone = next(a for a in g.maps["/Game/Maps/LanternRow"] if a.cls == "PointLight"); g.maps["/Game/Maps/LanternRow"].remove(gone)
lifts.CARS[k] = was[k]; q = opens(); ok("what you added stays, and what you took away comes back", mine in g.maps["/Game/Maps/LanternRow"] and q.put == 2 * len(was) + 1, str(q.put)); g.maps["/Game/Maps/LanternRow"].remove(mine); ok("and it is just as it would have been", look() == afresh())
ok("the .bat files can see that it is this version's", open(I.MADE).read() == "%d\n" % I.VERSION); q = opens(); ok("opening it again says nothing", not told, str(told)); I.VERSION += 1; q = opens(); ok("a version with nothing new to make says it is ready, and is written down", "ready" in told[0] and not q.put and I.made() == (I.VERSION, True), str(told))
real, B.build = B.build, lambda **q: 1 / 0; os.remove(I.STAMP); opens(); ok("a build that stops leaves nothing that says it is done", I.made() == (0, False) and "NOT FINISHED" in told[0], str(told)); B.build = real; open(I.STAMP, "w").write("unfinished"); opens()
# little memory left: it stops in good time, and the next start goes on
def few():
    h = json.load(open(HOME + "/Saved/Imported.json")); [h.pop(x) for x in [x for x in sorted(h) if x.startswith("Meshes/")][:60]]; json.dump(h, open(HOME + "/Saved/Imported.json", "w")); open(I.STAMP, "w").write("unfinished")
few(); free = [40.]; B.memory_left = lambda: free[0]; B.time = types.SimpleNamespace(strftime=lambda f: "12:00:00", sleep=lambda s: None); import_ = B.import_file; quit_ = []; u.SystemLibrary.quit_editor = lambda: quit_.append(1)
def eats(*a): free[0] -= 1.; import_(*a)
B.import_file = eats; q = opens(); ok("it stops before memory runs out", 30 <= len(q.brought) <= 34 and "start it afresh" in told[0] and os.path.exists(I.MORE) and I.made() == (0, False), str((len(q.brought), told)))
ok("and has written down where it was", len(open(B.DIARY).read().split("\n")) == len(q.brought) + 2 and "GB left  Models: " in open(B.DIARY).read(), open(B.DIARY).read()[-200:]); had = len(q.brought)
B.START.clear(); free[0] = 40.; os.environ["DELVERS_BAT"] = "1"; json.dump(["SM_Balcony"], open(B.FRESH, "w")); q = opens(); ok("the next start brings in only the rest, and finishes", len(q.brought) == 60 - had and "ready" in told[0] and not os.path.exists(I.MORE) and not os.path.exists(B.DIARY) and not os.path.exists(B.FRESH) and I.made() == (I.VERSION, True), str((len(q.brought), told)))
ok("it remembers what was new before it stopped", q.put > 0, str(q.put)); B.START.clear(); few(); free[0] = 5.; q = opens(); ok("a small PC still gets on, and from the .bat Unreal closes by itself", len(q.brought) >= 20 and quit_ == [1] and not told, str((len(q.brought), quit_, told)))
del os.environ["DELVERS_BAT"]; B.START.clear(); B.memory_left = lambda: None; B.import_file = import_; q = opens(); ok("and it is all there in the end", "ready" in told[0] and look() == afresh(), str(told))
os.remove(HOME + "/Saved/LanternRow.built"); q = opens(); ok("without Saved/LanternRow.built it is all put down again", abs(q.put - every) < 5 and len(q.drawn) >= all_drawn and not q.brought, str((q.put, every)))
reads = {n for m in B.MAPS for n, f, *_ in B.sections(*m) if "open(" in "\n".join(X.parts([f], B.LOOSE))}; ok("no part of a map reads a file that isn't reckoned with", reads <= {"The train"}, str(reads))   # (train.tsv is in sections())
shutil.rmtree(HOME); sys.exit(bad[0] > 0)
