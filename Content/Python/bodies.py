"""Models Flick has found or bought, made ready for the game, in Art/Models. If one is missing the game uses its own stand-in.
build_lantern_row.py calls this. What the files are called says what they are:
  SK_Boss.fbx         a body with a skeleton                     A_Boss_Walk.fbx     one of its moves
  T_Boss_B/N/R/G.png  its colour, relief, roughness (red) with metal (green), and glow. Any but B can be left out
  T_WretchFlayed_B    the same body in other colours: LOOKS says whose, and what it lacks it borrows
  SM_Show_Coat.fbx    a thing that doesn't move (SM_Bones_: the dead Delvers loose.py puts about, made by Art/bones.py)
A body's moves are Idle, Walk, Run, Strike, Roar, Die and Search, and any can be left out. OWN are extra ones that only one body has. Up0 to DownFast2 are for stairs (stairs.py): all twelve or none.
The Delvers, the men in the square and the mystic are Microsoft Rocketbox people (MIT, see ROCKETBOX-LICENSE.md there) dressed for the part."""
import os
import re

import unreal

import stairs
import unchanged

EAL, MEL = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
MINE, HOME = os.path.join(ROOT, "Art", "Models"), "/Game/Kit/Bought"
BONES = "1"                                                            # change this to have every body's skeleton looked at again the next time the project is opened
MOVES = ("Idle", "Walk", "Run", "Strike", "Roar", "Die", "Search")
CLIMB = tuple(stairs.NAMES)                                            # A_*_Up0.fbx and so on: up and down stairs, slow and fast, for three depths of step
OWN = ("Reap",)                                                         # a move only one of them has: the Surgeon's cut
LOOKS = {"WretchFlayed": "Wretch", "WretchBloody": "Wretch", "HuskFlayed": "Husk", "HuskBloody": "Husk", "Lady0b": "Lady0", "Lady1b": "Lady1", "Lady3b": "Lady3", "Lighterman": "Hollowed", "Turnkey": "Boss"}   # (the last two have bodies of their own as well, and only borrow the moves: SK_Hollowed and A_Hollowed_* are here for the Lighterman now)
FOLK = {"Mrs Pell": "Lady2", "Miss Thorne": "Lady4", "Corrigan": "Corrigan", "Father Abel": "Abel", "Sergeant Voss": "Voss"}   # who in the square has which body
DELVERS = ("Baker", "Marine", "Explorer")                              # the menu's three, in the order of menu_layout.WHO
#          who, where (metres), which way she faces
KEEPERS = [("the gunsmith", "Lady1", (3.45, -13.2, .14), 0.), ("the apothecary", "Lady0", (.55, 17.25, .14), 180.), ("the outfitter", "Lady3", (24.9, -27.35, .14), 0.)]
TALKING = [("Lady0b", 100.), ("Lady1b", 220.), ("Lady3b", 340.)]       # the ones who stand and talk in the square: which, and whereabouts in the ring
RING, ACROSS = (-5.6, 4.7, 0.), .72                                    # the middle of it, and how far each stands from there, in metres
# the ordinary ones, out of Flick's Zombie pack: the Wretch is thin and quick with its hands out, the Husk has its belly open and drags a leg. No two of the six alike: skin and size
HOLLOWED = [("Wretch", 1.02), ("HuskBloody", 1.05), ("WretchFlayed", 1.06), ("Husk", 1.), ("WretchBloody", .99), ("HuskFlayed", 1.03)]
STANDS = "Stooped"                                                     # which of hollowed.py's SHAPES they are
#          the big ones, in the order of loot.BIG: skin, size and which of hollowed.py's SHAPES it is
BIG = [("Boss", 1., "Hunched"), ("Lighterman", 1.36, "Drowned"), ("Turnkey", 1.14, "Keeper"), ("Surgeon", 1., "Swollen")]
#          in the outfitter's windows: what, and where (metres)
SHOWN = [("Show_Outfit", (17.2, -22.72, .14)), ("Show_Coat", (18.85, -22.72, .14)), ("Show_Pack", (25., -22.86, .14)), ("Show_Mask", (26.9, -22.72, .14))]
LAMPS = [(17.95, -22.42, 2.72), (25.9, -22.42, 2.72)]


def files(end=""):
    return sorted(f for f in os.listdir(MINE) if f.endswith(end)) if os.path.isdir(MINE) else []


def asset(name, home=HOME):
    path = "%s/%s" % (home, name)
    return EAL.load_asset(path) if EAL.does_asset_exist(path) else None


def body(look):
    """(mesh, material, {move: path}) for a bought body, or None if it isn't here. The file has to be there too: take it out and the stand-in comes back."""
    name = LOOKS.get(look, look)
    if "SK_%s.fbx" % name not in files():
        return None
    mesh = asset("SK_" + look) if "SK_%s.fbx" % look in files() else None
    mesh = mesh or asset("SK_" + name)
    if not mesh:
        return None
    return mesh, asset("MI_" + look) or asset("MI_" + name), {m: "%s/A_%s_%s" % (HOME, name, m) for m in MOVES + CLIMB + OWN if "A_%s_%s.fbx" % (name, m) in files() and EAL.does_asset_exist("%s/A_%s_%s" % (HOME, name, m))}


def dress(c, who, start=0., rate=1.):
    """Puts a bought body on a skeletal mesh component and starts it standing."""
    mesh, material, moves = who
    c.set_skinned_asset_and_update(mesh)
    if material:
        for k in range(c.get_num_materials()):
            c.set_material(k, material)
    if "Idle" in moves:
        c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        c.override_animation_data(EAL.load_asset(moves["Idle"]), True, True, start, rate)


def tags(who):
    """What loop.py wants to know about a body, in its order."""
    return [who[2].get(m, "none") for m in MOVES]


def climbs(who):
    """The same for stairs: all of them, or nothing."""
    return ["climb:" + who[2][m] for m in CLIMB] if all(m in who[2] for m in CLIMB) else []


def own(who):
    """Moves nobody else has."""
    return ["own:%s=%s" % (m, who[2][m]) for m in OWN if m in who[2]]


# ---- bringing them in
def bones(name):
    """The skeleton of a body or of a move, or None if it has lost it."""
    a = asset(name)
    return a.get_editor_property("skeleton") if a else None


def keep_bones(name):
    """Bringing in a body saves the body but not the skeleton made for it. Not saved, it is gone the next time Unreal is opened: nobody moves, and no .exe can be made."""
    s = bones(name)
    if not s:
        raise RuntimeError(name + " came in without a skeleton")
    if not EAL.save_loaded_asset(s, False):
        raise RuntimeError("The skeleton of %s could not be saved" % name)


def boneless():
    """Bodies and moves that are here but have lost their skeletons."""
    return [f[:-4] for f in files(".fbx") if f.startswith(("SK_", "A_")) and asset(f[:-4]) and not bones(f[:-4])]


def clear_out(lost, got, kit):
    """Takes these away, so that they come in as if for the first time. No map may be open: it would forget who was standing where."""
    unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
    for name in lost:
        got.pop(kit.label(os.path.join(MINE, name + ".fbx")), None)        # even if it can't be taken away it is brought in again, over the top
        here = "%s/%s" % (HOME, name)
        for path in (here, here + "_Skeleton", here + "_PhysicsAsset"):
            if EAL.does_asset_exist(path) and not EAL.delete_asset(path):
                unreal.log_warning("Kit: %s could not be taken away" % path)
        kit.NEW.add(name)


def can_die():
    """The bodies that may have to go limp (limp.py): what hunts you, and the Delvers."""
    looks = [q[0] for q in HOLLOWED + BIG] + list(DELVERS)
    return sorted({n for q in looks for n in (q, LOOKS.get(q)) if n and "SK_%s.fbx" % n in files()})


def joints(kit):
    """Gives those bodies something for physics to take hold of, as Unreal would for a body brought in by hand. One that has it is left alone, so you can change its joints yourself."""
    failed = []
    for name in can_die():
        mesh = asset("SK_" + name)
        if not mesh:
            continue
        q = mesh.get_editor_property("physics_asset") or unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem).create_physics_asset(mesh, True, 0)
        if not q:
            failed.append(name)
            continue
        if not EAL.save_loaded_asset(q, False) or not EAL.save_loaded_asset(mesh, False):   # (neither is saved by being made)
            failed.append(name)
            continue
        kit.MADE.append(q.get_path_name().split(".")[0])              # (so that if one is deleted it is made again)
    if failed:
        raise RuntimeError("These have no joints, so they fall stiffly: " + ", ".join(failed))


def limp_key(mark):
    """Changes when they need looking at again. mark(path): what is in a file."""
    return unchanged.key([joints], and_=[(n, mark(os.path.join(MINE, "SK_%s.fbx" % n))) for n in can_die()])


def options(skeleton=None, moves=False):
    o = unreal.FbxImportUI()
    kind = unreal.FBXImportType.FBXIT_ANIMATION if moves else unreal.FBXImportType.FBXIT_SKELETAL_MESH
    for k, v in dict(automated_import_should_detect_type=False, original_import_type=kind, mesh_type_to_import=kind, import_mesh=not moves, import_as_skeletal=True, import_animations=moves,
                     import_materials=False, import_textures=False, create_physics_asset=False).items():
        o.set_editor_property(k, v)
    if skeleton:
        o.set_editor_property("skeleton", skeleton)
    if moves:
        d = o.get_editor_property("anim_sequence_import_data")
        d.set_editor_property("animation_length", unreal.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME)
        d.set_editor_property("import_bone_tracks", True)
    else:
        d = o.get_editor_property("skeletal_mesh_import_data")
        d.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
        d.set_editor_property("update_skeleton_reference_pose", True)
    return o


def master(new_material):
    """One material for everything bought."""
    P, E, S = unreal.MaterialProperty, unreal, unreal.MaterialSamplerType
    m = new_material("M_Bought")
    m.set_editor_property("used_with_skeletal_mesh", True)
    def add(cls, x, y, **props):
        e = MEL.create_material_expression(m, cls, x, y)
        for k, v in props.items():
            e.set_editor_property(k, v)
        return e
    def picture(name, y, default, kind):
        return add(E.MaterialExpressionTextureSampleParameter2D, -900, y, parameter_name=name, texture=EAL.load_asset("/Game/Kit/Textures/" + default), sampler_type=kind)
    def times(a, out, name, value, y):
        e = add(E.MaterialExpressionMultiply, -300, y)
        MEL.connect_material_expressions(a, out, e, "A")
        MEL.connect_material_expressions(add(E.MaterialExpressionScalarParameter, -600, y + 120, parameter_name=name, default_value=value), "", e, "B")
        return e
    b, n, r, g = picture("B", 0, "T_Brick_B", S.SAMPLERTYPE_COLOR), picture("N", 300, "T_Flat_N", S.SAMPLERTYPE_NORMAL), picture("R", 600, "T_Flat_R", S.SAMPLERTYPE_MASKS), picture("G", 900, "T_Brick_B", S.SAMPLERTYPE_COLOR)
    MEL.connect_material_property(b, "RGB", P.MP_BASE_COLOR)
    MEL.connect_material_property(n, "RGB", P.MP_NORMAL)
    MEL.connect_material_property(times(r, "R", "Rough", 1., 600), "", P.MP_ROUGHNESS)
    MEL.connect_material_property(times(r, "G", "Metal", 0., 800), "", P.MP_METALLIC)
    MEL.connect_material_property(times(g, "RGB", "Glow", 0., 1000), "", P.MP_EMISSIVE_COLOR)
    MEL.recompile_material(m)
    EAL.save_loaded_asset(m)
    return m


def key():
    """Changes when the bought things' materials would come out differently."""
    return unchanged.key([master, material], and_=files(".png"))


def material(name, parent, kit):
    full = "%s/MI_%s" % (HOME, name)
    kit.MADE.append(full)
    i = EAL.load_asset(full) if EAL.does_asset_exist(full) else kit.tools.create_asset("MI_" + name, HOME, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(i, parent)
    has = {k: next((n for n in (name, LOOKS.get(name)) if n and "T_%s_%s.png" % (n, k) in files()), None) for k in "BNRG"}
    for k, n in has.items():
        if n:
            MEL.set_material_instance_texture_parameter_value(i, k, asset("T_%s_%s" % (n, k)))
    MEL.set_material_instance_scalar_parameter_value(i, "Glow", 5. if has["G"] else 0.)
    MEL.set_material_instance_scalar_parameter_value(i, "Metal", 1. if has["R"] else 0.)
    EAL.save_loaded_asset(i)


def bring_in(kit):
    """kit is build_lantern_row itself. Yields what it is doing. Anything that fails is reported and the stand-in is used instead."""
    if not files():
        return
    got = kit.have()
    path = lambda f: os.path.join(MINE, f)
    yield "Your models"
    def picture(f):
        kit.import_file(path(f), HOME)
        tex = asset(f[:-4])
        kind = {"N": unreal.TextureCompressionSettings.TC_NORMALMAP, "R": unreal.TextureCompressionSettings.TC_MASKS}.get(f[-5])
        if kind:
            tex.set_editor_property("compression_settings", kind)
            tex.set_editor_property("srgb", False)
        EAL.save_loaded_asset(tex)
        kit.done(got, path(f))
    for f in files(".png"):
        if not kit.same(got, path(f), "%s/%s" % (HOME, f[:-4])):
            yield "Your pictures: " + f[2:-4]
            kit.first("%s/%s" % (HOME, f[:-4]))
            kit.attempt("The picture " + f, picture, f)
    def materials():
        master(kit.new_material)
        parent = EAL.load_asset("/Game/Kit/Materials/M_Bought")
        for f in files("_B.png"):
            kit.attempt("The material for " + f[2:-6], material, f[2:-6], parent, kit)
    kit.part("bought", ("The bought models' materials", materials), key=key())
    lost = boneless()
    if lost:
        yield "Your bodies: %d have lost their skeletons" % len(lost)
        kit.attempt("Clearing out bodies without skeletons", clear_out, lost, got, kit)
    def mesh(f):
        was = asset(f[:-4]) or asset("SK_" + LOOKS.get(f[3:-4], ""))         # one that borrows its moves has to have the same skeleton
        kit.import_file(path(f), HOME, options(was.get_editor_property("skeleton") if was else None))
        if not asset(f[:-4]):
            raise RuntimeError(f + " did not import")
        keep_bones(f[:-4])
        kit.done(got, path(f))
    for f in files(".fbx"):
        if f.startswith("SK_"):
            if not kit.same(got, path(f), "%s/%s" % (HOME, f[:-4])):
                yield "Your bodies: " + f[3:-4]
                kit.first("%s/%s" % (HOME, f[:-4]))
                kit.attempt("The body " + f, mesh, f)
    def move(f, who):
        kit.import_file(path(f), HOME, options(asset("SK_" + who).get_editor_property("skeleton"), True))
        if not isinstance(asset(f[:-4]), unreal.AnimSequence):
            raise RuntimeError(f + " did not come in as an animation")
        keep_bones(f[:-4])
        kit.done(got, path(f))
    for f in files(".fbx"):
        q = re.match(r"A_(\w+)_[A-Za-z0-9]+\.fbx$", f)
        if q and asset("SK_" + q.group(1)):
            if not kit.same(got, path(f), "%s/%s" % (HOME, f[:-4])):
                yield "Your moves: " + f[2:-4]
                kit.first("%s/%s" % (HOME, f[:-4]))
                kit.attempt("The move " + f, move, f, q.group(1))
    yield "Your bodies: their joints"
    kit.part("joints", ("The joints that let the dead go limp", lambda: joints(kit)), key=limp_key(kit.FILES.mark))
    o = unreal.FbxImportUI()
    for k, v in dict(automated_import_should_detect_type=False, import_mesh=True, import_as_skeletal=False, import_materials=False, import_textures=False, import_animations=False, mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH).items():
        o.set_editor_property(k, v)
    for k, v in dict(combine_meshes=True, build_nanite=True, auto_generate_collision=False, vertex_color_import_option=unreal.VertexColorImportOption.REPLACE).items():
        o.get_editor_property("static_mesh_import_data").set_editor_property(k, v)
    def thing(f):
        kit.import_file(path(f), HOME, o)
        mesh = asset(f[:-4])
        for k, s in enumerate(mesh.get_editor_property("static_materials")):
            slot = str(s.get_editor_property("material_slot_name")).split(".")[0][2:]
            m = asset("MI_" + slot) or asset("MI_" + slot, kit.KIT + "/Materials")
            if m:
                mesh.set_material(k, m)
        mesh.get_editor_property("body_setup").set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        EAL.save_loaded_asset(mesh)
        kit.done(got, path(f))
    for f in files(".fbx"):
        if f.startswith("SM_"):
            if not kit.same(got, path(f), "%s/%s" % (HOME, f[:-4])):
                yield "Your things: " + f[3:-4]
                kit.first("%s/%s" % (HOME, f[:-4]))
                kit.attempt("The model " + f, thing, f)
