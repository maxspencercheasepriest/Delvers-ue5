"""Stands in for the editor's own `unreal` when the game runs without the editor. It has what the game's code uses and no more, by the same names,
so that code is the same in both. Everything goes through one function, _delvers.do, to Source/Delvers/DelversBridge.cpp.
A function used by the game but missing here says so by name the first time it is called. check() finds the ones that Unreal itself hasn't got."""
import math

import _delvers

do = _delvers.do


# ---- plain values
class Vector:
    __slots__ = ("x", "y", "z")
    def __init__(self, x=0., y=0., z=0.): self.x, self.y, self.z = float(x), float(y), float(z)
    def __add__(self, o): return Vector(self.x + o.x, self.y + o.y, self.z + o.z)
    def __sub__(self, o): return Vector(self.x - o.x, self.y - o.y, self.z - o.z)
    def __neg__(self): return Vector(-self.x, -self.y, -self.z)
    def __mul__(self, k): return Vector(self.x * k.x, self.y * k.y, self.z * k.z) if isinstance(k, Vector) else Vector(self.x * k, self.y * k, self.z * k)
    __rmul__ = __mul__
    def __truediv__(self, k): return self * (1. / k)
    def __eq__(self, o): return isinstance(o, Vector) and (self.x, self.y, self.z) == (o.x, o.y, o.z)
    def __hash__(self): return hash((self.x, self.y, self.z))
    def __repr__(self): return "Vector(%g, %g, %g)" % (self.x, self.y, self.z)
    def dot(self, o): return self.x * o.x + self.y * o.y + self.z * o.z
    def cross(self, o): return Vector(self.y * o.z - self.z * o.y, self.z * o.x - self.x * o.z, self.x * o.y - self.y * o.x)
    def length(self): return math.sqrt(self.dot(self))
    def plain(self): return (self.x, self.y, self.z)


class Rotator:
    __slots__ = ("roll", "pitch", "yaw")
    def __init__(self, roll=0., pitch=0., yaw=0.): self.roll, self.pitch, self.yaw = float(roll), float(pitch), float(yaw)
    def __repr__(self): return "Rotator(roll=%g, pitch=%g, yaw=%g)" % (self.roll, self.pitch, self.yaw)
    def plain(self): return (self.pitch, self.yaw, self.roll)              # the order Unreal keeps them in


class LinearColor:
    __slots__ = ("r", "g", "b", "a")
    def __init__(self, r=0., g=0., b=0., a=0.): self.r, self.g, self.b, self.a = float(r), float(g), float(b), float(a)
    def plain(self): return (self.r, self.g, self.b, self.a)


class Key:
    __slots__ = ("name",)
    def __init__(self): self.name = "None"
    def import_text(self, name): self.name = str(name)
    def plain(self): return (self.name,)


class Quat:
    __slots__ = ("x", "y", "z", "w")
    def __init__(self, x=0., y=0., z=0., w=1.): self.x, self.y, self.z, self.w = float(x), float(y), float(z), float(w)
    def plain(self): return (self.x, self.y, self.z, self.w)


class Transform:
    """Where a thing is, which way it is turned and how big."""
    def __init__(self, turn=(0., 0., 0., 1.), at=(0., 0., 0.), size=(1., 1., 1.)): self.turn, self.at, self.size = turn, Vector(*at), size
    def plain(self): return (tuple(self.turn), self.at.plain(), tuple(self.size))

    rotation = property(lambda self: Quat(*self.turn), lambda self, q: setattr(self, "turn", q.plain()))
    translation = property(lambda self: self.at, lambda self, v: setattr(self, "at", v))
    scale3d = property(lambda self: Vector(*self.size), lambda self, v: setattr(self, "size", v.plain()))

    def unturned(self, v):
        x, y, z, w = self.turn
        q = Vector(-x, -y, -z)
        t = q.cross(v) * 2.
        return v + t * w + q.cross(t)

    def inverse_transform_location(self, p):
        v = self.unturned(p - self.at)
        return Vector(*(c / s if abs(s) > 1e-8 else 0. for c, s in zip(v.plain(), self.size)))

    def inverse_transform_direction(self, d): return self.unturned(d)


class Within:
    """A bundle of settings inside a thing. Changing one changes it there and then, so putting the bundle back does nothing more."""
    def __init__(self, thing, path): self.__dict__.update(thing=thing, path=path)
    def get_editor_property(self, name): return self.thing.get_editor_property(self.path + "." + name)
    def set_editor_property(self, name, to): self.thing.set_editor_property(self.path + "." + name, to)


# ---- how to turn what comes back into what the game expects
def one(q): return shaped(q[0]) if q else None
def nothing(q): return None
def vector(q): return Vector(*q[0])
def rotator(q): p, y, r = q[0]; return Rotator(r, p, y)
def transform(q): return Transform(*q[0])
def every(q): return [shaped(v) for v in q[-1]]                            # a list it filled in
def pair(q): return tuple(shaped(v) for v in q)
def rest(q): return tuple(shaped(v) for v in q[1:]) if q[0] else None      # yes or no, and then what it found
def ray(q): return (Vector(*q[1]), Vector(*q[2])) if q[0] else None


def shaped(v):
    return thing(v) if type(v) is str and v[:1] == "\1" else v


def bare(v):
    """Something of ours as something that can be handed over."""
    if v is None or type(v) in (int, float, bool, str):
        return v
    if hasattr(v, "plain"):
        return v.plain()
    if isinstance(v, (list, tuple)):
        return tuple(bare(q) for q in v)
    if isinstance(v, float):
        return float(v)
    if isinstance(v, int):
        return int(v)
    raise TypeError("%r can't be handed to Unreal" % (v,))


#   what the game calls it       what Unreal calls it, which kind of thing has it, how to read the answer, and what goes last if the game leaves it out
METHODS = {
    "get_actor_location": ("K2_GetActorLocation", "Actor", vector), "get_velocity": ("GetVelocity", "Actor", vector), "get_actor_scale3d": ("GetActorScale3D", "Actor", vector),
    "set_actor_location": ("K2_SetActorLocation", "Actor", one), "set_actor_rotation": ("K2_SetActorRotation", "Actor", one), "set_actor_location_and_rotation": ("K2_SetActorLocationAndRotation", "Actor", one),
    "set_actor_relative_location": ("K2_SetActorRelativeLocation", "Actor", nothing), "set_actor_relative_rotation": ("K2_SetActorRelativeRotation", "Actor", nothing),
    "set_actor_scale3d": ("SetActorScale3D", "Actor", nothing), "set_actor_hidden_in_game": ("SetActorHiddenInGame", "Actor", nothing), "set_actor_enable_collision": ("SetActorEnableCollision", "Actor", nothing),
    "actor_has_tag": ("ActorHasTag", "Actor", one), "attach_to_actor": ("K2_AttachToActor", "Actor", one), "attach_to_component": ("K2_AttachToComponent", "Actor", one), "detach_from_actor": ("K2_DetachFromActor", "Actor", nothing), "set_decal_material": ("SetDecalMaterial", "DecalComponent", nothing), "destroy_actor": ("K2_DestroyActor", "Actor", nothing),
    "add_movement_input": ("AddMovementInput", "Pawn", nothing, 1., False), "crouch": ("Crouch", "Character", nothing, False), "un_crouch": ("UnCrouch", "Character", nothing, False), "jump": ("Jump", "Character", nothing), "stop_jumping": ("StopJumping", "Character", nothing),
    "get_controlled_pawn": ("K2_GetPawn", "Controller", one), "get_control_rotation": ("GetControlRotation", "Controller", rotator), "set_control_rotation": ("SetControlRotation", "Controller", nothing), "possess": ("Possess", "Controller", nothing),
    "is_input_key_down": ("IsInputKeyDown", "PlayerController", one), "get_input_mouse_delta": ("GetInputMouseDelta", "PlayerController", pair), "get_viewport_size": ("GetViewportSize", "PlayerController", pair),
    "deproject_screen_position_to_world": ("DeprojectScreenPositionToWorld", "PlayerController", ray), "set_view_target_with_blend": ("SetViewTargetWithBlend", "PlayerController", nothing, 0., 0, 0., False),
    "get_camera_location": ("GetCameraLocation", "PlayerCameraManager", vector), "get_camera_rotation": ("GetCameraRotation", "PlayerCameraManager", rotator), "set_manual_camera_fade": ("SetManualCameraFade", "PlayerCameraManager", nothing),
    "is_falling": ("IsFalling", "CharacterMovementComponent", one), "set_movement_mode": ("SetMovementMode", "CharacterMovementComponent", nothing, 0), "set_walkable_floor_angle": ("SetWalkableFloorAngle", "CharacterMovementComponent", nothing), "disable_movement": ("DisableMovement", "CharacterMovementComponent", nothing),
    "set_capsule_size": ("SetCapsuleSize", "CapsuleComponent", nothing, True), "get_scaled_capsule_half_height": ("GetScaledCapsuleHalfHeight", "CapsuleComponent", one),
    "get_world_transform": ("K2_GetComponentToWorld", "SceneComponent", transform), "set_visibility": ("SetVisibility", "SceneComponent", nothing, False), "does_socket_exist": ("DoesSocketExist", "SceneComponent", one), "get_socket_location": ("GetSocketLocation", "SceneComponent", vector),
    "get_material": ("GetMaterial", "PrimitiveComponent", one), "set_material": ("SetMaterial", "PrimitiveComponent", nothing), "get_num_materials": ("GetNumMaterials", "PrimitiveComponent", one), "get_material_from_collision_face_index": ("GetMaterialFromCollisionFaceIndex", "PrimitiveComponent", pair),
    "create_dynamic_material_instance": ("CreateDynamicMaterialInstance", "PrimitiveComponent", one, "None"), "set_cast_shadow": ("SetCastShadow", "PrimitiveComponent", nothing), "set_static_mesh": ("SetStaticMesh", "StaticMeshComponent", one),
    "play_animation": ("PlayAnimation", "SkeletalMeshComponent", nothing), "set_play_rate": ("SetPlayRate", "SkeletalMeshComponent", nothing), "set_position": ("SetPosition", "SkeletalMeshComponent", nothing, True),
    "set_simulate_physics": ("SetSimulatePhysics", "PrimitiveComponent", nothing), "set_collision_profile_name": ("SetCollisionProfileName", "PrimitiveComponent", nothing, True), "put_rigid_body_to_sleep": ("PutRigidBodyToSleep", "PrimitiveComponent", nothing),
    "add_impulse_to_all_bodies_below": ("AddImpulseToAllBodiesBelow", "SkeletalMeshComponent", nothing, False, True), "set_angular_limits": ("SetAngularLimits", "SkeletalMeshComponent", nothing),
    "get_component_by_class": ("GetComponentByClass", "Actor", one), "was_recently_rendered": ("WasRecentlyRendered", "Actor", one, .2), "get_bone_transform_by_name": ("GetBoneTransformByName", "PoseableMeshComponent", transform), "set_bone_transform_by_name": ("SetBoneTransformByName", "PoseableMeshComponent", nothing),
    "set_scalar_parameter_value": ("SetScalarParameterValue", "MaterialInstanceDynamic", nothing), "set_vector_parameter_value": ("SetVectorParameterValue", "MaterialInstanceDynamic", nothing), "set_texture_parameter_value": ("SetTextureParameterValue", "MaterialInstanceDynamic", nothing),
    "set_intensity": ("SetIntensity", "LightComponent", nothing), "set_volume_multiplier": ("SetVolumeMultiplier", "AudioComponent", nothing), "fade_out": ("FadeOut", "AudioComponent", nothing, 0), "stop": ("Stop", "AudioComponent", nothing), "play": ("Play", "AudioComponent", nothing, 0.),
}
#   how many values each of these is given altogether, where some come from the end of its line above. check() compares them with Unreal
GIVEN = {
    "set_actor_location": 3, "set_actor_rotation": 2, "set_actor_location_and_rotation": 4, "set_actor_relative_location": 3, "set_actor_relative_rotation": 3, "set_actor_scale3d": 1, "set_actor_hidden_in_game": 1, "set_actor_enable_collision": 1,
    "actor_has_tag": 1, "attach_to_actor": 6, "attach_to_component": 6, "detach_from_actor": 3, "set_decal_material": 1, "add_movement_input": 3, "crouch": 1, "un_crouch": 1, "set_control_rotation": 1, "possess": 1, "is_input_key_down": 1, "deproject_screen_position_to_world": 2, "set_view_target_with_blend": 5,
    "set_manual_camera_fade": 3, "set_movement_mode": 2, "set_walkable_floor_angle": 1, "set_capsule_size": 3, "set_visibility": 2, "does_socket_exist": 1, "get_socket_location": 1, "get_material": 1, "set_material": 2,
    "get_material_from_collision_face_index": 1, "create_dynamic_material_instance": 3, "set_cast_shadow": 1, "set_static_mesh": 1, "play_animation": 2, "set_play_rate": 1, "set_position": 2, "set_scalar_parameter_value": 2,
    "set_vector_parameter_value": 2, "set_texture_parameter_value": 2, "set_intensity": 1, "set_volume_multiplier": 1, "fade_out": 3, "play": 1,
    "set_simulate_physics": 1, "set_collision_profile_name": 2, "put_rigid_body_to_sleep": 1, "add_impulse_to_all_bodies_below": 4, "set_angular_limits": 4,
    "get_component_by_class": 1, "was_recently_rendered": 1, "get_bone_transform_by_name": 2, "set_bone_transform_by_name": 3,
}
VECTORS = ("velocity",)
BUNDLES = ("settings", "nav_agent_props")


class Thing:
    """Anything that lives in Unreal: a body, a lamp, a sound, a material."""
    __slots__ = ("mark", "parts")
    def __init__(self, mark): self.mark, self.parts = mark, None
    def plain(self): return self.mark
    def __eq__(self, o): return isinstance(o, Thing) and self.mark == o.mark
    def __ne__(self, o): return not self == o
    def __hash__(self): return hash(self.mark)
    def __repr__(self): return "<%s>" % (do("path", self.mark) if do("valid", self.mark) else "something that is gone")

    def __getattr__(self, name):
        m = METHODS.get(name)
        if m is None:
            if name.startswith("_") or not name.endswith(("_component", "decal")):
                raise AttributeError("The game used %s, which Content/Game/unreal.py doesn't have" % name)
            if self.parts is None:
                self.parts = {}
            if name not in self.parts:                                     # a lamp keeps the same light for good
                try:
                    self.parts[name] = shaped(do("get", self.mark, name))
                except RuntimeError as e:
                    raise AttributeError(str(e))
            return self.parts[name]
        call, _, shape, *last = m
        mark, many = self.mark, GIVEN.get(name, 0)
        def run(*q):
            q = [bare(v) for v in q]
            q += last[len(last) - (many - len(q)):] if len(q) < many else []
            return shape(do("call", mark, call, *q))
        return run

    def get_name(self): return do("name", self.mark)
    def get_path_name(self): return do("path", self.mark)
    def get_class(self): return thing(do("class", self.mark))

    def get_editor_property(self, name):
        if name in BUNDLES:
            return Within(self, name)
        v = do("get", self.mark, name)
        return Vector(*v) if name in VECTORS else [shaped(q) for q in v] if type(v) is tuple else shaped(v)

    def set_editor_property(self, name, to, *how):
        if not isinstance(to, Within):
            do("set", self.mark, name, bare(to))


THINGS = {}


def thing(mark):
    t = THINGS.get(mark)
    if t is None:
        t = THINGS[mark] = Thing(mark)
    return t


# ---- the kinds of thing the game asks for by name
class Kind(type):
    def __instancecheck__(cls, v):
        if not isinstance(v, Thing):
            return False
        key = (v.mark, cls.__name__)
        if key not in KINDS:
            KINDS[key] = do("isa", v.mark, cls.plain())
        return KINDS[key]

    def plain(cls):
        if cls.__name__ not in CLASSES:
            CLASSES[cls.__name__] = do("find", "/Script/Engine." + cls.__name__)
        return CLASSES[cls.__name__]


KINDS, CLASSES = {}, {}
Character, DefaultPawn, PointLight, StaticMeshActor, PostProcessVolume, PoseableMeshComponent = (Kind(n, (), {}) for n in ("Character", "DefaultPawn", "PointLight", "StaticMeshActor", "PostProcessVolume", "PoseableMeshComponent"))


# ---- lists of choices, as the numbers Unreal has for them
class AttachmentRule: KEEP_RELATIVE, KEEP_WORLD, SNAP_TO_TARGET = 0, 1, 2
class DetachmentRule: KEEP_RELATIVE, KEEP_WORLD = 0, 1
class ComponentMobility: STATIC, STATIONARY, MOVABLE = 0, 1, 2
class BoneSpaces: WORLD_SPACE, COMPONENT_SPACE = 0, 1
class MovementMode: MOVE_NONE, MOVE_WALKING, MOVE_NAV_WALKING, MOVE_FALLING, MOVE_SWIMMING, MOVE_FLYING = range(6)
class QuitPreference: QUIT, BACKGROUND = 0, 1
class TraceTypeQuery: TRACE_TYPE_QUERY1 = 0
class DrawDebugTrace: NONE = 0
class PropertyAccessChangeNotifyMode: NEVER = 1
class VisibilityBasedAnimTickOption: ALWAYS_TICK_POSE_AND_REFRESH_BONES, ALWAYS_TICK_POSE, ONLY_TICK_MONTAGES_WHEN_NOT_RENDERED, ONLY_TICK_POSE_WHEN_RENDERED = range(4)
class AppMsgType: OK = 0


# ---- Unreal's shelves of functions
class Shelf(type):
    def __getattr__(cls, name):
        f = cls.HAS.get(name)
        if f is None:
            raise AttributeError("The game used %s.%s, which Content/Game/unreal.py doesn't have" % (cls.__name__, name))
        call, shape, *last = f
        def run(*q):
            home = SHELVES.get(cls.HOME)
            if home is None:
                home = SHELVES[cls.HOME] = do("find", "/Script/Engine.Default__" + cls.HOME)
            q = [bare(v) for v in q]
            return shape(do("call", home, call, *(q + list(last[len(q):]))))
        setattr(cls, name, staticmethod(run))
        return run


SHELVES = {}
N = None


class GameplayStatics(metaclass=Shelf):
    HOME = "GameplayStatics"
    #      each one's last part is what Unreal takes to be meant if you leave it out, for every value from the first (N: nothing, but always given)
    HAS = {
        "get_all_actors_with_tag": ("GetAllActorsWithTag", every, N, N), "get_all_actors_of_class": ("GetAllActorsOfClass", every, N, N), "get_player_controller": ("GetPlayerController", one, N, 0),
        "get_player_camera_manager": ("GetPlayerCameraManager", one, N, 0), "get_time_seconds": ("GetTimeSeconds", one, N), "get_current_level_name": ("GetCurrentLevelName", one, N, True), "open_level": ("OpenLevel", nothing, N, N, True, ""),
        "play_sound2d": ("PlaySound2D", nothing, N, N, 1., 1., 0., N, N, True), "spawn_sound2d": ("SpawnSound2D", one, N, N, 1., 1., 0., N, False, True),
        "play_sound_at_location": ("PlaySoundAtLocation", nothing, N, N, N, (0., 0., 0.), 1., 1., 0., N, N, N, N),
    }


class SystemLibrary(metaclass=Shelf):
    HOME = "KismetSystemLibrary"
    HAS = {
        "print_string": ("PrintString", nothing, N, "", True, True, (0., .66, 1., 1.), 2., "None"), "quit_game": ("QuitGame", nothing, N, N, 0, False),
        "execute_console_command": ("ExecuteConsoleCommand", nothing, N, N, N), "get_console_variable_float_value": ("GetConsoleVariableFloatValue", one, N), "get_engine_version": ("GetEngineVersion", one),
    }

    @staticmethod
    def get_command_line(): return ""

    @staticmethod
    def line_trace_single(world, a, b, channel, exact, ignore, draw, ignore_self, *colours):
        h = do("trace", world.mark, a.x, a.y, a.z, b.x, b.y, b.z, *(q.mark for q in ignore if q))
        return Hit(h, a, b) if h else None


class Hit:
    """What a line met, in the order the editor's version gives it."""
    __slots__ = ("h", "a", "b")
    def __init__(self, h, a, b): self.h, self.a, self.b = h, a, b

    def to_tuple(self):
        far, x, y, z, fx, fy, fz, actor, part, face, inside = self.h
        at, way = Vector(x, y, z), Vector(fx, fy, fz)
        return (True, inside, 0., far, at, at, way, way, None, shaped(actor), shaped(part), "None", "None", 0, 0, face, self.a, self.b)


class MathLibrary:
    """Worked out here: quicker than asking."""
    @staticmethod
    def axes(r):
        p, y, r = math.radians(r.pitch), math.radians(r.yaw), math.radians(r.roll)
        cp, sp, cy, sy, cr, sr = math.cos(p), math.sin(p), math.cos(y), math.sin(y), math.cos(r), math.sin(r)
        return Vector(cp * cy, cp * sy, sp), Vector(sr * sp * cy - cr * sy, sr * sp * sy + cr * cy, -sr * cp), Vector(-(cr * sp * cy + sr * sy), cy * sr - cr * sp * sy, cr * cp)

    get_forward_vector = staticmethod(lambda r: MathLibrary.axes(r)[0])
    get_right_vector = staticmethod(lambda r: MathLibrary.axes(r)[1])
    get_up_vector = staticmethod(lambda r: MathLibrary.axes(r)[2])

    @staticmethod
    def make_rot_from_x(x):
        return Rotator(0., math.degrees(math.atan2(x.z, math.hypot(x.x, x.y))), math.degrees(math.atan2(x.y, x.x)))

    @staticmethod
    def squared(x, y, z):
        """The turn whose forward, right and up are these."""
        r = MathLibrary.make_rot_from_x(x)
        side = MathLibrary.axes(r)[1]
        r.roll = math.degrees(math.atan2(z.dot(side), y.dot(side)))
        return r

    @staticmethod
    def unit(v):
        far = v.length()
        return v / far if far > 1e-8 else Vector(1., 0., 0.)

    @staticmethod
    def make_rot_from_xz(x, z):
        x, z = MathLibrary.unit(x), MathLibrary.unit(z)
        if abs(x.dot(z)) > .9999:
            z = Vector(0., 0., 1.) if abs(x.z) < .9999 else Vector(1., 0., 0.)
        y = MathLibrary.unit(z.cross(x))
        return MathLibrary.squared(x, y, x.cross(y))

    @staticmethod
    def make_rot_from_yz(y, z):
        y, z = MathLibrary.unit(y), MathLibrary.unit(z)
        if abs(y.dot(z)) > .9999:
            z = Vector(0., 0., 1.) if abs(y.z) < .9999 else Vector(1., 0., 0.)
        x = MathLibrary.unit(y.cross(z))
        return MathLibrary.squared(x, y, x.cross(y))


class Paths:
    project_dir = staticmethod(lambda: do("root"))
    convert_relative_path_to_full = staticmethod(lambda p: p)


# ---- the rest
def load_asset(path):
    return shaped(do("find", path if "." in path.rsplit("/", 1)[-1] else path + "." + path.rsplit("/", 1)[-1]))


def is_editor(): return False
def log(text): do("log", str(text))
log_warning = log_error = log


class UnrealEditorSubsystem:
    @staticmethod
    def get_game_world(): return shaped(do("world"))


class LevelEditorSubsystem: pass
def get_editor_subsystem(kind): return kind


class EditorDialog:
    @staticmethod
    def show_message(title, text, kind): log(text)


def check():
    """Everything above that this Unreal hasn't got, or that takes a different number of values: a list of words, empty if all is well."""
    wrong = []
    for name, (call, kind, *_) in METHODS.items():
        home = do("find", "/Script/Engine." + kind)
        takes = do("takes", home, call) if home else -1
        if takes != GIVEN.get(name, 0):
            wrong.append("%s.%s: %s" % (kind, call, "missing" if takes < 0 else "takes %d, not %d" % (takes, GIVEN.get(name, 0))))
    for shelf in (GameplayStatics, SystemLibrary):
        home = do("find", "/Script/Engine." + shelf.HOME)
        for call, shape, *last in shelf.HAS.values():
            takes = do("takes", home, call) if home else -1
            if takes != len(last):
                wrong.append("%s.%s: %s" % (shelf.HOME, call, "missing" if takes < 0 else "takes %d, not %d" % (takes, len(last))))
    maths = do("find", "/Script/Engine.Default__KismetMathLibrary")          # and whether bundles of numbers come in the order we think
    for call, q, good in (("MakeVector", (1., 2., 3.), (1., 2., 3.)), ("MakeRotator", (1., 2., 3.), (2., 3., 1.)), ("MakeColor", (.1, .2, .3, .4), (.1, .2, .3, .4))):
        try:
            got = do("call", maths, call, *q)[0]
        except RuntimeError as e:
            got = (str(e),)
        if len(got) != len(good) or any(type(a) is str or abs(a - b) > 1e-5 for a, b in zip(got, good)):
            wrong.append("%s gives %r" % (call, got))
    return wrong
