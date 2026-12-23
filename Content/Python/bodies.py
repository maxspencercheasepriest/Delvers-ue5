"""Models Flick has bought. They live in Art/MyModels, which never goes to GitHub because they belong to whoever made them; without them the
game uses its own stand-ins. build_lantern_row.py calls this. What the files are called says what they are:
  SK_Boss.fbx         a body with a skeleton                     A_Boss_Walk.fbx     one of its moves
  T_Boss_B/N/R/G.png  its colour, relief, roughness (red) with metal (green), and glow. Any but B can be left out
  SM_Name.fbx         a thing that doesn't move (build_lantern_row.py brings those in with the rest)
A body's moves are Idle, Walk, Run, Strike, Roar, Die and Search, and any can be left out."""
import os
import re

import unreal

EAL, MEL = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
MINE, HOME = os.path.join(ROOT, "Art", "MyModels"), "/Game/Kit/Bought"
MOVES = ("Idle", "Walk", "Run", "Strike", "Roar", "Die", "Search")
LADIES = {"Mrs Pell": "Lady2", "Miss Thorne": "Lady4"}                 # which of the women is which
TALKING = [("Lady0", 100.), ("Lady1", 220.), ("Lady3", 340.)]          # the other three stand and talk: which, and whereabouts in the ring
RING, ACROSS = (-5.6, 4.7, 0.), .72                                    # the middle of it, and how far each stands from there, in metres


def files(end=""):
    return sorted(f for f in os.listdir(MINE) if f.endswith(end)) if os.path.isdir(MINE) else []


def asset(name, home=HOME):
    path = "%s/%s" % (home, name)
    return EAL.load_asset(path) if EAL.does_asset_exist(path) else None


def body(name):
    """(mesh, material, {move: path}) for a bought body, or None if it isn't here. The file has to be there too: take it out and the stand-in comes back."""
    if "SK_%s.fbx" % name not in files():
        return None
    mesh = asset("SK_" + name)
    if not mesh:
        return None
    return mesh, asset("MI_" + name), {m: "%s/A_%s_%s" % (HOME, name, m) for m in MOVES if "A_%s_%s.fbx" % (name, m) in files() and EAL.does_asset_exist("%s/A_%s_%s" % (HOME, name, m))}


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


# ---- bringing them in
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


def bring_in(kit):
    """kit is build_lantern_row itself. Yields what it is doing. Anything that fails is reported and the stand-in is used instead."""
    if not files():
        return
    got = kit.have()
    path = lambda f: os.path.join(MINE, f)
    yield "Your models"
    kit.attempt("The bought models' material", master, kit.new_material)
    parent = EAL.load_asset("/Game/Kit/Materials/M_Bought")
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
        yield "Your pictures: " + f[2:-4]
        if not kit.same(got, path(f), "%s/%s" % (HOME, f[:-4])):
            kit.attempt("The picture " + f, picture, f)
    def material(name):
        full = "%s/MI_%s" % (HOME, name)
        i = EAL.load_asset(full) if EAL.does_asset_exist(full) else kit.tools.create_asset("MI_" + name, HOME, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(i, parent)
        for k in "BNRG":
            if "T_%s_%s.png" % (name, k) in files():
                MEL.set_material_instance_texture_parameter_value(i, k, asset("T_%s_%s" % (name, k)))
        MEL.set_material_instance_scalar_parameter_value(i, "Glow", 5. if "T_%s_G.png" % name in files() else 0.)
        MEL.set_material_instance_scalar_parameter_value(i, "Metal", 1. if "T_%s_R.png" % name in files() else 0.)
        EAL.save_loaded_asset(i)
    for f in files("_B.png"):
        kit.attempt("The material for " + f[2:-6], material, f[2:-6])
    def mesh(f):
        was = asset(f[:-4])
        kit.import_file(path(f), HOME, options(was.get_editor_property("skeleton") if was else None))
        if not asset(f[:-4]):
            raise RuntimeError(f + " did not import")
        kit.done(got, path(f))
    for f in files(".fbx"):
        if f.startswith("SK_"):
            yield "Your bodies: " + f[3:-4]
            if not kit.same(got, path(f), "%s/%s" % (HOME, f[:-4])):
                kit.attempt("The body " + f, mesh, f)
    def move(f, who):
        kit.import_file(path(f), HOME, options(asset("SK_" + who).get_editor_property("skeleton"), True))
        if not isinstance(asset(f[:-4]), unreal.AnimSequence):
            raise RuntimeError(f + " did not come in as an animation")
        kit.done(got, path(f))
    for f in files(".fbx"):
        q = re.match(r"A_(\w+)_[A-Za-z]+\.fbx$", f)
        if q and asset("SK_" + q.group(1)):
            yield "Your moves: " + f[2:-4]
            if not kit.same(got, path(f), "%s/%s" % (HOME, f[:-4])):
                kit.attempt("The move " + f, move, f, q.group(1))
