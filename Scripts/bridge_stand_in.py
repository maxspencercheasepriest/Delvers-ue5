"""Puts Content/Game/unreal.py (what the game talks to when there is no editor) between the game and the stand-in Unreal in test_play.py.
Set DELVERS_BRIDGE=1 and run any test built on test_play.py. Only plain values may cross, just as in the real thing."""
import importlib.util, os, re, sys, types
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def plain(v):
    """What DelversBridge.cpp can take: nothing else gets across."""
    return v is None or type(v) in (bool, int, float, str) or type(v) is tuple and all(map(plain, v))


class Asset:
    """A sound, picture or material: the stand-in only has their names."""
    def __init__(s, path): s.path = path


def wrap(U, g):
    marks, things = {}, []
    def give(v):
        if v is None or type(v) in (bool, int, float): return v
        if type(v).__name__ in ("V", "Vector"): return (v.x, v.y, v.z)
        if type(v).__name__ in ("Rot", "Rotator"): return (v.pitch, v.yaw, v.roll)
        if type(v).__name__ == "Transform": t, r, k = v.translation, v.rotation, v.scale3d; return (r.x, r.y, r.z, r.w), (t.x, t.y, t.z), (k.x, k.y, k.z)
        if isinstance(v, (list, tuple)): return tuple(give(q) for q in v)
        if isinstance(v, str): return v
        if id(v) not in marks: marks[id(v)] = "\1%d" % len(things); things.append(v)
        return marks[id(v)]
    def take(m): return things[int(m[1:])] if type(m) is str and m[:1] == "\1" else m
    assets, classes = {}, {}
    def asset(v): return v.path if isinstance(v, Asset) else v
    snake = {}
    def fit(name, q):
        """Back into what the stand-in's own functions expect."""
        q = [asset(take(v)) for v in q]
        for i, v in enumerate(q):
            if type(v) is tuple and len(v) == 3 and type(v[0]) is tuple: t = q[i] = U.Transform(); t.rotation, t.translation, t.scale3d = U.Quat(*v[0]), U.Vector(*v[1]), U.Vector(*v[2])
            elif type(v) is tuple and len(v) == 3: q[i] = U.Rotator(v[2], v[0], v[1]) if "rotation" in name and (i or "location" not in name) or name == "play_sound_at_location" and i == 3 else U.Vector(*v)
            elif type(v) is tuple and len(v) == 1: k = U.Key(); k.import_text(v[0]); q[i] = k
        return q
    def do(what, *q):
        assert what and all(map(plain, q)), (what, q)
        if what == "world": return give(g.world)
        if what == "root": return U.Paths.project_dir()
        if what == "log": U.log_error(q[0]); return None
        if what == "find":
            p = q[0]
            if p.startswith("/Script/Engine.Default__"): return give({"GameplayStatics": U.GameplayStatics, "KismetSystemLibrary": U.SystemLibrary}[p.split("__")[1]])
            if p.startswith("/Script/Engine."): return give(getattr(U, p.split(".")[1]))
            assert p.rsplit("/", 1)[1].split(".")[0] == p.rsplit(".", 1)[1], p
            return give(assets.setdefault(p, Asset(p.rsplit(".", 1)[0])))
        o = take(q[0])
        if what == "valid": return True
        if what == "trace":
            h = U.SystemLibrary.line_trace_single(o, U.Vector(*q[1:4]), U.Vector(*q[4:7]), None, True, [take(m) for m in q[7:]], None, True)
            if not h: return None
            t = h.to_tuple()
            return (float(t[3]), t[5].x, t[5].y, t[5].z, t[7].x, t[7].y, t[7].z, give(t[9]), give(t[10]), int(t[15]), False)
        if what == "call":
            name = snake[o is U.GameplayStatics or o is U.SystemLibrary, q[1]]
            sent, f = list(q[2:]), getattr(o, name)
            shelf = o is U.GameplayStatics or o is U.SystemLibrary
            if shelf and name in ("play_sound2d", "spawn_sound2d"): sent = sent[:4]
            if name == "play_sound_at_location": sent = sent[:8]
            if name == "open_level": sent = sent[:2]
            if name in ("quit_game",): sent = sent[:4]
            if name in ("crouch", "un_crouch"): sent = []
            if name == "add_movement_input": sent = sent[:2]
            if name == "set_visibility": sent = sent[:1]
            r = f(*fit(name, sent))
            if name == "deproject_screen_position_to_world": return (r is not None,) + tuple(give(v) for v in r or ())
            if name in ("get_input_mouse_delta", "get_viewport_size"): return tuple(give(v) for v in r)
            if name == "get_material_from_collision_face_index": return tuple(give(v) for v in r) if isinstance(r, tuple) else (give(r), 0)
            if name == "get_world_transform": return (((0., 0., 0., 1.), (0., 0., 0.), (1., 1., 1.)),)
            return (give(r),)
        if what in ("get", "set"):
            path = q[1].split(".")
            for p in path[:-1]: o = o.get_editor_property(p)
            if what == "get" and path[-1] == "intensity" and callable(o.get_editor_property("intensity")): return 1.   # (a lamp nobody gave a brightness)
            if what == "get": return give(getattr(o, path[-1]) if path[-1].endswith("_component") or path[-1] == "decal" else o.get_editor_property(path[-1]))
            v = take(q[2]); o.set_editor_property(path[-1], U.Vector(*v) if type(v) is tuple else v); return None
        if what == "name": return str(o.path.rsplit("/", 1)[-1] if isinstance(o, Asset) else o.get_name() if hasattr(o, "get_name") else type(o).__name__)
        if what == "path": return str(o.path if isinstance(o, Asset) else o.get_path_name() if hasattr(o, "get_path_name") else id(o))
        if what == "class": return give(type(o))
        if what == "isa": return isinstance(o, take(q[1]))
        raise RuntimeError("nobody here knows how: " + what)
    wrap.below = U; low = types.ModuleType("_delvers"); low.do = do; sys.modules["_delvers"] = low
    spec = importlib.util.spec_from_file_location("unreal", os.path.join(ROOT, "Content", "Game", "unreal.py")); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    # the tests may look straight at the stand-in's own things and change them; the game may not
    ours = m.Thing.__getattr__
    def testing(): return os.path.dirname(os.path.abspath(sys._getframe(2).f_code.co_filename)) == os.path.join(ROOT, "Scripts")
    def look(t, name):
        o = take(t.mark)
        return getattr(o, name) if testing() and hasattr(o, name) else ours(t, name)
    slots = m.Thing.__setattr__
    def put(t, name, v): slots(t, name, v) if name in ("mark", "parts") else setattr(take(t.mark), name, v)
    m.Thing.__getattr__, m.Thing.__setattr__ = look, put
    m.Thing.__eq__ = lambda t, o: t.mark == o.mark or take(t.mark) == take(o.mark) if isinstance(o, m.Thing) else testing() and take(t.mark) is o
    snake.update({(False, v[0]): k for k, v in m.METHODS.items()}); snake.update({(True, v[0]): k for s in (m.GameplayStatics, m.SystemLibrary) for k, v in s.HAS.items()})
    return m
