"""Imports the kit and assembles Lantern Row in /Game/Maps/LanternRow. Safe to run again: it only replaces actors
tagged KitBuilt, and after an update only those that are different (unchanged.py works out which). Runs by itself the first time the project opens (see init_unreal.py). No C++ or Visual Studio needed.
To run it by hand: Tools > Execute Python Script, and pick this file."""
import hashlib
import json
import math
import os
import shutil
import sys
import time
import traceback
import unreal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import belt
import bodies
import crowd
import breath as BR
import cave_life as CL
import wading as WD
import districts
import factions
import finds
import kitbag
import gallery
import guns
import impacts
import hud_layout as HL
import lifts
import loose
import loot
import mates
import menu_layout as ML
import panes
import quests
import lamps
import relief
import rooms
import sheen
import stains
import stir
import train
import unchanged
import weather
import yourself

ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
ART, KIT = os.path.join(ROOT, "Art"), "/Game/Kit"
#        layout file, map, start (cm), which way you face, daylight
MAPS = [("lantern_row", "/Game/Maps/LanternRow", (-300, 40, 110), 0, False), ("surface", "/Game/Maps/Surface", (-800, -200, 110), 0, True)]
EAL, MEL = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
#            metallic, glow
TEXTURED = {"Brick": (0, 0), "Stone": (0, 0), "Ashlar": (0, 0), "MossStone": (0, 0), "GreatStone": (0, 0), "Slate": (0, 0), "Planks": (0, 0), "Panel": (0, 0), "TileWhite": (0, 0), "TileGreen": (0, 0), "TileFloor": (0, 0), "Enamel": (0, 0), "CarriageWood": (0, 0), "Posters": (0, 0), "Notices": (0, 0), "Scraps": (0, 0), "Plate": (.6, 0), "Corrugated": (.6, 0), "Cobble": (0, 0), "Flesh": (0, 0), "Growth": (0, 0), "Earth": (0, 0),
            "BoneWeb": (0, 0), "BrickFlesh": (0, 0), "IchorRock": (0, 0), "IchorFluid": (0, 0), "Iron": (.35, 0), "Cloth": (0, 0), "Window": (0, 4), "Glass": (0, 0),
            "Canvas": (0, 0), "Sky": (0, .3), "Blued": (.9, 0), "Bright": (.95, 0), "OldBrass": (.9, 0), "GunWood": (0, 0), "RifleArt": (.35, 0), "Vial": (0, 1.5), "Walnut": (0, 0), "Gunmetal": (.85, 0), "Brass": (.85, 0), "Leather": (0, 0), "Wool": (0, 0), "Skin": (0, 0), "TurretArt": (.35, 0), "HarmonicaArt": (.35, 0), "Flintlock": (0, 0), "FlintlockB": (0, 0), "FlintlockC": (0, 0), "FlintlockD": (0, 0), "FlintlockSteel": (.9, 0), "Krag": (0, 0), "KragSteel": (.85, 0), "TripleGrip": (.30, 0), "TripleGold": (.85, 0), "TripleBarrel": (.35, 0), "TripleLock": (.45, 0), "Clockwork": (0, 0), "ClockworkSteel": (.9, 0), "Strap": (.15, 0), "MacheteSteel": (.85, 0), "MacheteGrip": (0, 0), "KatanaSteel": (.85, 0), "KatanaGrip": (0, 0), "KatanaBone": (0, 0), "CaveFlesh": (0, .12), "CaveBone": (0, .10), "CaveRock": (0, 0), "CaveVein": (0, .5), "CaveSac": (0, 1.6), "HeartFlesh": (0, .04), "Gut": (0, 0)}
BORROWS = {"CaveVein": "Growth", "HeartFlesh": "Growth", "Gut": "CaveFlesh", "FlintlockSteel": "Flintlock", "KragSteel": "Krag", "TripleGold": "TripleGrip", "ClockworkSteel": "Clockwork"}  # uses pictures something else already has
ACROSS = {"GreatStone": 1 / 1200., "Ashlar": 1 / 800., "MossStone": 1 / 800.}  # one over how wide each big wall picture is, in cm
FLAT = {"Lamp": ((1, .36, .085), .5, 0, 6), "Gilt": ((.50, .33, .12), .38, 1, 0), "Water": ((.006, .007, .007), .035, 0, 0), "Paper": ((.20, .165, .11), .85, 0, 0), "Dark": ((.004, .004, .005), .9, 0, 0),
        "BadVein": ((.105, .030, .098), .15, 0, 0), "HeartVein": ((.105, .030, .098), .15, 0, 0), "Pus": ((.42, .32, .11), .16, 0, 0), "Slime": ((.17, .15, .045), .05, 0, 0)}

FLAT["Lamp"] = (FLAT["Lamp"][0], .5, 0, lamps.GLOW if lamps.ON else 6)
for _n, _c in lamps.LOOKS.items():                                     # the glass of every colour of lamp
    if _n != "Amber":
        FLAT["Lamp_" + _n] = (tuple(v ** 1.25 for v in _c), .5, 0, lamps.glows(_n))
OLD_GLOW = {"MI_Lamp": 22, "MI_Window": 10.8}

WRONG = []  # what failed while building, in words, with where it happened
HAVE = os.path.join(ROOT, "Saved", "Imported.json")  # what each file in Art looked like when it was last brought in, so a rebuild only touches what changed
IMPORTS = "1"  # change this if the way files are brought in changes
PLACES = "1"  # change this if level() starts putting things down differently, to have both maps put down again
BUILT = os.path.join(ROOT, "Saved", "Built.json")  # what the materials and each part of the maps were made from last time, so that only what is different is made again
FILES = unchanged.Files(os.path.join(ROOT, "Saved", "Files.json"))
MADE = []  # every material as it is drawn, so that one you have deleted is noticed
LEAVE, ATLEAST = 8., 20                                                # GB of memory that must be left to bring in another file, and how many come in between two starts whatever happens
DIARY, FRESH = os.path.join(ROOT, "Saved", "Import.txt"), os.path.join(ROOT, "Saved", "New.json")   # what it was bringing in, and NEW, for the next start if this one doesn't get to the end
START = []                                                             # how much memory there was each time it looked
NEW = set()  # models and pictures (T_) that weren't here at all before this build: whatever uses them has to be made again
LOOSE = ("WRONG", "MADE", "NEW", "SCALE", "FILES", "SECTIONS", "START")  # these change while it works, so they say nothing about whether a part is different


def attempt(what, do, *a):
    """Runs one part of the build. If it fails the rest carries on, and you are told what is missing."""
    try:
        return do(*a)
    except Exception:
        WRONG.append(what + "\n" + traceback.format_exc())
        unreal.log_error("Kit: " + WRONG[-1])


def have():
    try:
        with open(HAVE) as f:
            return json.load(f)
    except Exception:
        return {}


def mark(path):
    return IMPORTS + FILES.mark(path)


def label(path):
    return os.path.relpath(path, ART).replace("\\", "/")


def keep(where, what):
    os.makedirs(os.path.dirname(where), exist_ok=True)
    with open(where, "w") as f:
        json.dump(what, f)


def done(got, path):
    got[label(path)] = mark(path)
    keep(HAVE, got)


def same(got, path, asset):
    return got.get(label(path)) == mark(path) and EAL.does_asset_exist(asset)


def first(asset):
    """Notes that something is about to come in that isn't here yet."""
    if not EAL.does_asset_exist(asset):
        NEW.add(asset.split("/")[-1])


class Pause(Exception):
    """There is hardly any memory left. What has come in is safe, and the next start goes on from there."""


def memory_left():
    """How many GB Windows can still give out, the page file included, or None if it won't say."""
    try:
        import ctypes
        class Status(ctypes.Structure):
            _fields_ = [("size", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in ("ram", "ram_free", "all", "free", "own", "own_free", "more")]
        q = Status(size=ctypes.sizeof(Status))
        return min(q.free, q.own_free) / 2. ** 30 if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(q)) else None
    except Exception:
        return None


def before_file(step, n, world):
    """Before each file is brought in. n: how many have come in since Unreal was started. Unreal keeps every one of them in memory until it is closed, and crashes when there is none left."""
    free = memory_left()
    with open(DIARY, "a", encoding="utf-8") as f:                      # if it crashes all the same, the last line says where
        f.write("%s  %s  %s\n" % (time.strftime("%H:%M:%S"), "memory left ?" if free is None else "%.1f GB left" % free, step))
    keep(FRESH, sorted(NEW))
    if free is not None:
        START.append(free)
        leave = min(LEAVE, START[0] * .35)                             # a small PC starts with little more than that
    if n and n % 25 == 0 or free is not None and free < leave:         # let it catch up with what it is still working on in the background
        for what in ("Texture", "StaticMesh"):
            unreal.SystemLibrary.execute_console_command(world, "Editor.Async%sCompilationFinishAll" % what)
    if n < ATLEAST or free is None:
        return
    for _ in range(20):                                                # (some of it is only borrowed)
        if memory_left() >= leave:
            return
        time.sleep(1.)
    raise Pause()


def carry_over():
    """Models used to be compared letter by letter. Those that are the same as when they came in are written down again by what is in them, so they needn't come in again."""
    got, some = have(), False
    for f in art():
        was = got.get(label(f))
        if was and was != mark(f) and was == IMPORTS + unchanged.raw(f):
            got[label(f)], some = mark(f), True
    if some:
        keep(HAVE, got)


def built():
    try:
        with open(BUILT) as f:
            return json.load(f)
    except Exception:
        return {}


def part(name, *work, key=None):
    """Makes some of the materials, unless they would come out just as they are. work: what makes them, each (what to call it if it fails, function)."""
    now, was = key or part_key(*work), built().get("part:" + name)
    if was and was["key"] == now and not any(n.startswith("T_") for n in NEW) and all(EAL.does_asset_exist(a) for a in was["made"]):
        return
    failed, start = len(WRONG), len(MADE)
    for what, do in work:
        attempt(what, do)
    if len(WRONG) == failed:                                           # otherwise it is tried again next time
        keep(BUILT, dict(built(), **{"part:" + name: {"key": now, "made": sorted(set(MADE[start:]))}}))


def part_key(*work):
    return unchanged.key([do for _, do in work], LOOSE)


SCALE = 1.  # corrected in meshes() if the FBX import came in at the wrong size


def import_file(path, folder, options=None):
    t = unreal.AssetImportTask()
    for k, v in dict(filename=path, destination_path=folder, automated=True, replace_existing=True, save=True).items():
        t.set_editor_property(k, v)
    if options:
        t.set_editor_property("options", options)
    tools.import_asset_tasks([t])


def textures():
    got = have()
    for f in sorted(os.listdir(os.path.join(ART, "Textures"))):
        if not f.endswith((".png", ".jpg")):
            continue
        if same(got, os.path.join(ART, "Textures", f), f"{KIT}/Textures/{f[:-4]}"):
            continue
        yield "Textures: " + f
        first(f"{KIT}/Textures/{f[:-4]}")
        import_file(os.path.join(ART, "Textures", f), KIT + "/Textures")
        tex = EAL.load_asset(f"{KIT}/Textures/{f[:-4]}")
        if f[:-4].endswith("_N"):
            tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
            tex.set_editor_property("srgb", False)
        elif f == "T_Weather_R.png":                                   # its four pictures have nothing to do with each other, which the older way of squeezing them would spoil
            tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_BC7)
            tex.set_editor_property("srgb", False)
        elif f[:-4].endswith(("_R", "_H")):
            tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
            tex.set_editor_property("srgb", False)
        EAL.save_loaded_asset(tex)
        done(got, os.path.join(ART, "Textures", f))


def small_things():
    """The screen display's pictures, and the sounds."""
    got = have()
    for f in sorted(os.listdir(os.path.join(ART, "Hud"))):
        if f.endswith(".png"):
            if same(got, os.path.join(ART, "Hud", f), f"{KIT}/Hud/{f[:-4]}"):
                continue
            yield "Display: " + f
            first(f"{KIT}/Hud/{f[:-4]}")
            import_file(os.path.join(ART, "Hud", f), KIT + "/Hud")
            tex = EAL.load_asset(f"{KIT}/Hud/{f[:-4]}")
            tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
            tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
            tex.set_editor_property("srgb", True)
            EAL.save_loaded_asset(tex)
            done(got, os.path.join(ART, "Hud", f))
    for f in sorted(os.listdir(os.path.join(ART, "Menu"))):
        if f.endswith(".png"):
            if same(got, os.path.join(ART, "Menu", f), f"{KIT}/Menu/{f[:-4]}"):
                continue
            yield "Menu: " + f[7:13]
            first(f"{KIT}/Menu/{f[:-4]}")
            import_file(os.path.join(ART, "Menu", f), KIT + "/Menu")
            tex = EAL.load_asset(f"{KIT}/Menu/{f[:-4]}")
            for k, v in dict(compression_settings=unreal.TextureCompressionSettings.TC_EDITOR_ICON, mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS, srgb=True).items():
                tex.set_editor_property(k, v)
            EAL.save_loaded_asset(tex)
            done(got, os.path.join(ART, "Menu", f))
    where = {f: d for d in ("Sounds", "MySounds") for f in (os.listdir(os.path.join(ART, d)) if os.path.isdir(os.path.join(ART, d)) else ()) if f.endswith(".wav")}
    for f, d in sorted(where.items()):  # your own recordings, in Art/MySounds, win over the stand-ins of the same name
        if True:
            if same(got, os.path.join(ART, d, f), f"{KIT}/Sounds/{f[:-4]}"):
                continue
            yield "Sounds: " + f
            import_file(os.path.join(ART, d, f), KIT + "/Sounds")
            got.pop(("MySounds/" if d == "Sounds" else "Sounds/") + f, None)
            if f in ("Menu_Music.wav", "River.wav", "Cave_Air.wav", "Square_Air.wav", "Pipe_Hiss.wav"):
                tune = EAL.load_asset(f"{KIT}/Sounds/{f[:-4]}")
                tune.set_editor_property("looping", True)
                EAL.save_loaded_asset(tune)
            done(got, os.path.join(ART, d, f))


def empty(m):
    """Takes everything out of a material. Unreal 5.8 only takes away every other box each time it is asked, and water with an old way out left in it as well as its new one won't compile: it is drawn as grey squares."""
    left = MEL.get_num_material_expressions(m)
    while left:
        MEL.delete_all_material_expressions(m)
        before, left = left, MEL.get_num_material_expressions(m)
        if left >= before:
            raise RuntimeError(f"{m.get_name()} could not be emptied: {left} boxes are still in it")


def new_material(name):
    path = f"{KIT}/Materials/{name}"
    m = EAL.load_asset(path) if EAL.does_asset_exist(path) else None
    if m:  # wiped and drawn again, not deleted: everything already placed is using it
        empty(m)
    else:
        m = tools.create_asset(name, KIT + "/Materials", unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("used_with_nanite", True)
    MADE.append(path)
    return m


def sound(m):
    """Stops here if the graphics card's side of a material doesn't compile, so that a plainer one can be used."""
    wrong = MEL.recompile_material(m)
    if wrong:
        raise RuntimeError(f"{m.get_name()} did not compile: " + "; ".join(str(w) for w in list(wrong)[:4]))


def steady(m, moves=False, glints=False):
    """Keeps the picture still while you move. Unreal draws each picture partly from the last ones. moves: tells it that the picture on this slides by itself, or it smears.
    glints: small sharp bends in something shiny shine less when far off, or they sparkle as you walk. Without either it only looks as it used to."""
    for k, on in (("has_pixel_animation", moves), ("normal_curvature_to_roughness", glints)):
        try:
            m.set_editor_property(k, on)
        except Exception as e:
            unreal.log_warning(f"Kit: {k} could not be set: {e}")


def own_code(m, code, kind, into, x=-1700, y=1400):
    """A few lines of the graphics card's own language. into: what goes in, by name."""
    names = []
    for n in into:
        q = unreal.CustomInput()
        q.set_editor_property("input_name", n)
        names.append(q)
    e = MEL.create_material_expression(m, unreal.MaterialExpressionCustom, x, y)
    for k, v in dict(inputs=names, output_type=getattr(unreal.CustomMaterialOutputType, "CMOT_FLOAT%d" % kind), code=code).items():
        e.set_editor_property(k, v)
    for n, q in into.items():
        if not MEL.connect_material_expressions(q, "", e, n):
            raise RuntimeError("could not join " + n)
    return e


def whole_mips(m, pictures, still):
    """Tells pictures that are read from a moved place how sharp to be from the place before it moved (still). Otherwise a line of wrong dots runs along every edge."""
    ways = []
    for cls in (unreal.MaterialExpressionDDX, unreal.MaterialExpressionDDY):
        e = MEL.create_material_expression(m, cls, -1300, -300)
        if not MEL.connect_material_expressions(still, "", e, ""):
            raise RuntimeError("could not join the slope of the picture")
        ways.append(e)
    for t in pictures:
        t.set_editor_property("mip_value_mode", unreal.TextureMipValueMode.TMVM_DERIVATIVE)
        pins = [str(q) for q in MEL.get_material_expression_input_names(t)]
        for e, k in zip(ways, ("DDX", "DDY")):
            pin = [q for q in pins if k in q.upper()]
            if not pin or not MEL.connect_material_expressions(e, "", t, pin[0]):
                raise RuntimeError(f"no {k} pin among {pins}")


def spared(m, full, out, plain, plain_out, at):
    """One thing at most settings, and a plainer one at Low, where the first then costs nothing. (Unreal goes by r.MaterialQualityLevel, which the effects setting moves.)"""
    e = MEL.create_material_expression(m, unreal.MaterialExpressionQualitySwitch, -450, at)
    if not MEL.connect_material_expressions(full, out, e, "Default") or not MEL.connect_material_expressions(plain, plain_out, e, "Low"):
        raise RuntimeError("could not join the plainer look for Low")
    return e


def aged(m, rough, param):
    """What the years have done to each dot (weather.py): the boxes its colour, bumps and roughness are then worked out from, by the names they go by there."""
    E = unreal
    def box(cls, at, **what):
        e = MEL.create_material_expression(m, cls, -3400, at)
        for k, v in what.items():
            e.set_editor_property(k, v)
        return e
    def join(a, out, b, into):
        if not MEL.connect_material_expressions(a, out, b, into):
            raise RuntimeError("could not join " + into)
        return b
    def told(name, at):                                                # four of the piece's own numbers
        e = box(E.MaterialExpressionVectorParameter, at, parameter_name=name, default_value=unreal.LinearColor(0, 0, 0, 0), use_custom_primitive_data=True, primitive_data_index=weather.AT[name])
        return join(e, "A", join(e, "", box(E.MaterialExpressionAppendVector, at), "A"), "B")
    def colour(name, at):
        return param(m, E.MaterialExpressionVectorParameter, name, unreal.LinearColor(0, 0, 0, 0), at)
    def picture(name, kind, at):
        return box(E.MaterialExpressionTextureObject, at, texture=EAL.load_asset(f"{KIT}/Textures/{name}"), sampler_type=getattr(E.MaterialSamplerType, "SAMPLERTYPE_" + kind))
    world = box(E.MaterialExpressionWorldPosition, 3000)
    def over(size, at):                                                # only what is left over past whole pictures, as own_code can't take a place on the map
        return join(join(world, "", box(E.MaterialExpressionMultiply, at, const_b=1. / size), "A"), "", box(E.MaterialExpressionFrac, at), "")
    place = join(world, "", box(E.MaterialExpressionTransformPosition, 3100, transform_source_type=E.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD, transform_type=E.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL), "")
    normal, far, noise, near = box(E.MaterialExpressionVertexNormalWS, 3200), box(E.MaterialExpressionPixelDepth, 3300), picture("T_Weather_R", "LINEAR_COLOR", 3400), picture("T_Ground_R", "MASKS", 3500)
    q = {name: told(name, 3600 + i * 100) for i, name in enumerate(weather.AT)}
    A, w, own = q["Stands"], over(weather.WIDE, 4500), lambda code, kind, at, **into: own_code(m, weather.code(code), kind, into, -2900, at)
    L, M = [own(weather.LOOK, 4, 3000 + i * 100, T=noise, W=w, N=normal, Far=far, K=box(E.MaterialExpressionConstant, 4600 + i * 100, r=k)) for i, k in enumerate((1., 4.))]
    G = own(weather.MEETS, 1, 3200, T=near, W=over(weather.GROUND["size"][0], 4800), A=A, Q=q["More"], P=place, Far=far)
    takes = colour("Takes", 4900)
    takes = join(takes, "A", join(takes, "", box(E.MaterialExpressionAppendVector, 4900), "A"), "B")
    grown = own(weather.AGED, 4, 3300, A=A, D1=q["Drip1"], D2=q["Drip2"], S1=q["Sick1"], S2=q["Sick2"], S3=q["Sick3"], S4=q["Sick4"], P=place, N=normal, L=L, M=M, G=G, Takes=takes)
    number = lambda name, at: param(m, E.MaterialExpressionScalarParameter, name, 0., at)
    broken = own(weather.BROKEN, 2, 3400, A=A, Q=q["More"], P=place, N=normal, L=L, M=M, E=grown, Chips=number("Chips", 5000), Lime=number("Lime", 5100))
    hollow = join(number("Hollow", 5200), "", join(rough, "G", box(E.MaterialExpressionMultiply, 5200), "A"), "B")
    up = own("return saturate(N.z);", 1, 3500, N=normal)
    wears = own(weather.WEARS, 4, 3600, A=A, P=place, N=normal, L=L, M=M, J=hollow, E=grown, Kind=number("Kind", 5500), Much=number("Much", 5600))
    return dict(A=A, L=L, M=M, E=grown, C=broken, J=hollow, U=up, Takes=takes, Raw=colour("Raw", 5300), Bleed=colour("Bleed", 5400), X=wears, Settled=colour("Settled", 5700), Under=colour("Under", 5800))


def sunk(m, where, param, age=None):
    """Where on the picture you really see, once the joints are sunk in: see relief.py."""
    E = unreal
    see = MEL.create_material_expression(m, E.MaterialExpressionTransform, -2000, 1400)
    see.set_editor_property("transform_source_type", E.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD)
    see.set_editor_property("transform_type", E.MaterialVectorCoordTransform.TRANSFORM_TANGENT)
    MEL.connect_material_expressions(MEL.create_material_expression(m, E.MaterialExpressionCameraVectorWS, -2200, 1400), "", see, "")
    deep = param(m, E.MaterialExpressionScalarParameter, "Deep", 0., 1800)
    if age:                                                            # plaster fills the joints, and broken bricks go in deeper
        deep = spared(m, own_code(m, "return Deep * (1. - C.y) * (1. + 1.1 * C.x);", 1, dict(Deep=deep, C=age["C"]), -1900, 1800), "", deep, "", 1850)
    return own_code(m, relief.code(relief.MARCH), 2, dict(U=where, V=see, H=heights(m, "Brick"), Far=MEL.create_material_expression(m, E.MaterialExpressionPixelDepth, -2000, 1550),
                                                          Wide=param(m, E.MaterialExpressionScalarParameter, "Wide", 200., 1700), Deep=deep))


def heights(m, name):
    """A surface's height picture, for own_code to look things up in."""
    e = MEL.create_material_expression(m, unreal.MaterialExpressionTextureObjectParameter, -2000, 1900)
    for k, v in dict(parameter_name="H", texture=EAL.load_asset(f"{KIT}/Textures/{relief.picture(name, 'H')}"), sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS).items():
        e.set_editor_property(k, v)
    return e


# how far along its picture each piece starts. A: 1 is a face along the piece's length (or one with its own idea of where the picture goes), a half a face across it, 0 a floor
WHICH = "return A > .75 ? float2(X, Z) : A > .25 ? float2(Y, Z) : float2(P, Q);"


def masters():
    """One material for everything textured (texture x vertex colour), one for the flat colours."""
    P, E = unreal.MaterialProperty, unreal
    def param(m, cls, name, value, y):
        e = MEL.create_material_expression(m, cls, -900, y)
        e.set_editor_property("parameter_name", name)
        e.set_editor_property("default_value", value)
        return e
    def mul(m, a, b, y):
        e = MEL.create_material_expression(m, E.MaterialExpressionMultiply, -300, y)
        MEL.connect_material_expressions(a, "", e, "A")
        MEL.connect_material_expressions(b, "", e, "B")
        return e
    def textured(name, deep=False, worn=False, metal=False, sway=False):
        m = new_material(name)
        steady(m, glints=True)                                         # (every edge is rounded, and from far off that is a bright line thinner than a dot)
        S = unreal.MaterialSamplerType
        tex = {}
        for i, (k, samp) in enumerate((("B", S.SAMPLERTYPE_COLOR), ("N", S.SAMPLERTYPE_NORMAL), ("R", S.SAMPLERTYPE_MASKS))):
            e = MEL.create_material_expression(m, E.MaterialExpressionTextureSampleParameter2D, -900, i * 260)
            e.set_editor_property("parameter_name", k)
            e.set_editor_property("texture", EAL.load_asset(f"{KIT}/Textures/T_Brick_{k}"))
            e.set_editor_property("sampler_type", samp)
            tex[k] = e
        # Big stone runs on from one piece to the next: the picture is shifted by where each piece stands, along its own length. Across = 1 / tile size, 0 = off.
        def two(cls, a, b, y, x=-1500):
            e = MEL.create_material_expression(m, cls, x, y)
            for q, n in ((a, "A"), (b, "B")):
                MEL.connect_material_expressions(q, "", e, n)
            return e
        def vector(x, y, z, at):
            e = MEL.create_material_expression(m, E.MaterialExpressionConstant3Vector, -2300, at)
            e.set_editor_property("constant", unreal.LinearColor(x, y, z, 0))
            return e
        def along(x, y, z, at):
            e = MEL.create_material_expression(m, E.MaterialExpressionTransform, -2100, at)
            e.set_editor_property("transform_source_type", unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL)
            e.set_editor_property("transform_type", unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD)
            MEL.connect_material_expressions(vector(x, y, z, at), "", e, "")
            return e
        stands = MEL.create_material_expression(m, E.MaterialExpressionTransformPosition, -2100, 600)
        stands.set_editor_property("transform_source_type", unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL)
        stands.set_editor_property("transform_type", unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD)
        MEL.connect_material_expressions(vector(0, 0, 0, 600), "", stands, "")
        D, M = E.MaterialExpressionDotProduct, E.MaterialExpressionMultiply
        run = param(m, E.MaterialExpressionScalarParameter, "Across", 0., 1100)
        def slid(way, at):                                             # only what is left over past whole pictures: plain small numbers, which is all own_code can take
            left = MEL.create_material_expression(m, E.MaterialExpressionFrac, -1400, at)
            MEL.connect_material_expressions(two(M, two(D, stands, way, at, -1800), run, at, -1600), "", left, "")
            return left
        paint = MEL.create_material_expression(m, E.MaterialExpressionVertexColor, -600, -150)
        kind = MEL.create_material_expression(m, E.MaterialExpressionMultiply, -1500, 700)      # which way a face looks: kit.py's mesh() writes it where see-throughness would go
        kind.set_editor_property("const_b", 1.)
        if not MEL.connect_material_expressions(paint, "A", kind, "A"):
            raise RuntimeError("the models' colours have no A")
        shift = own_code(m, WHICH, 2, dict(A=kind, X=slid(along(1, -.37, 0, 200), 200), Y=slid(along(-.37, -1, 0, 300), 300), Z=slid(vector(0, 0, -1, 400), 400), P=slid(along(1, 0, 0, 500), 500), Q=slid(along(0, 1, 0, 600), 600)), -1200, 400)
        face = two(M, MEL.create_material_expression(m, E.MaterialExpressionTextureCoordinate, -1700, 0), param(m, E.MaterialExpressionScalarParameter, "Zoom", 1., 1000), 0, -1500)
        where = two(E.MaterialExpressionAdd, face, shift, 100, -1150)
        age = aged(m, tex["R"], param) if worn else None               # how dirty, damp and broken each dot is: see weather.py
        if deep:
            where = sunk(m, where, param, age)
        for e in tex.values():
            MEL.connect_material_expressions(where, "", e, "")
        try:
            whole_mips(m, tex.values(), face)
        except Exception:
            if deep:
                raise
            for e in tex.values():                                     # a little less sharp here and there, but still a picture
                e.set_editor_property("mip_value_mode", unreal.TextureMipValueMode.TMVM_NONE)
        # slow stains over whole streets, wherever the wall or the floor stands, so that no two stretches match
        spot = MEL.create_material_expression(m, E.MaterialExpressionWorldPosition, -2300, 2200)
        slant = two(E.MaterialExpressionAppendVector, two(D, spot, vector(.00043, 0, .00026, 2300), 2300, -2100), two(D, spot, vector(0, .00043, -.00026, 2400), 2400, -2100), 2300, -1900)
        grime = MEL.create_material_expression(m, E.MaterialExpressionTextureSample, -1700, 2300)
        for k, v in dict(texture=EAL.load_asset(f"{KIT}/Textures/T_Grime_R"), sampler_type=S.SAMPLERTYPE_MASKS).items():
            grime.set_editor_property(k, v)
        MEL.connect_material_expressions(slant, "", grime, "")
        stain = MEL.create_material_expression(m, E.MaterialExpressionLinearInterpolate, -1300, 2300)
        stain.set_editor_property("const_a", 1.)
        def shade(lo, hi, at):
            e = MEL.create_material_expression(m, E.MaterialExpressionLinearInterpolate, -1500, at)
            e.set_editor_property("const_a", lo)
            e.set_editor_property("const_b", hi)
            MEL.connect_material_expressions(grime, "R", e, "Alpha")
            return e
        MEL.connect_material_expressions(shade(*relief.STAIN, 2300), "", stain, "B")
        MEL.connect_material_expressions(param(m, E.MaterialExpressionScalarParameter, "Grime", 0., 2500), "", stain, "Alpha")
        # how it answers light: sheen.py has a line for each surface
        told = {k: param(m, E.MaterialExpressionScalarParameter, k, v, 3300 + i * 100) for i, (k, v) in enumerate(dict(DullBy=1., DullTo=0., Glint=.5, Bumps=1., Film=.6, Rusts=0., Bare=1.).items())}
        only = MEL.create_material_expression(m, E.MaterialExpressionComponentMask, -800, 2700)
        for k in "rgba":
            only.set_editor_property(k, k == "r")
        MEL.connect_material_expressions(tex["R"], "", only, "")
        dull = own_code(m, sheen.DULL, 1, dict(R=only, DullBy=told["DullBy"], DullTo=told["DullTo"]), -650, 2700)
        lean = own_code(m, sheen.LEAN, 3, dict(N=tex["N"], Bumps=told["Bumps"]), -650, 2600)
        base, bumps, rough = mul(m, tex["B"], stain, 100), (lean, ""), (dull, "")
        glint, metals = (told["Glint"], ""), param(m, E.MaterialExpressionScalarParameter, "Metallic", 0., 800)
        none = MEL.create_material_expression(m, E.MaterialExpressionConstant, -800, 4100)
        gone = none
        if worn:
            def years(code, kind, at, names, **into):
                return own_code(m, weather.code(code), kind, dict({k: age[k] for k in names}, **into), -700, at)
            clean = (base, ""), bumps, rough
            base, bumps, rough = (years(weather.COLOUR, 3, 2800, ("Takes", "A", "J", "E", "C", "L", "M", "Raw", "Bleed", "U", "X", "Settled", "Under"), B=base),
                                  (years(weather.BUMPS, 3, 2900, "AJECLU", B=lean), ""), (years(weather.ROUGH, 1, 3000, "AJECUXM", R=dull, Film=told["Film"]), ""))
            base, bumps, rough = spared(m, base, "", *clean[0], 2800), (spared(m, *bumps, *clean[1], 2900), ""), (spared(m, *rough, *clean[2], 3000), "")
            gone = spared(m, own_code(m, "return max(E.z, X.z);", 1, dict(E=age["E"], X=age["X"]), -700, 3100), "", none, "", 3100)
            wet = own_code(m, sheen.GLINT, 1, dict(Glint=told["Glint"], J=age["J"], W=own_code(m, "return E.y;", 1, dict(E=age["E"]), -850, 3200), Film=told["Film"]), -700, 3200)
            glint = spared(m, wet, "", *glint, 3200), ""
        bare = own_code(m, sheen.BARE, 1, dict(Metallic=metals, Rusts=told["Rusts"], Bare=told["Bare"], R=dull, Rust=gone), -550, 3150)
        base = mul(m, mul(m, base, paint, 0), param(m, E.MaterialExpressionVectorParameter, "Tint", unreal.LinearColor(1, 1, 1, 1), -350), -100)
        MEL.connect_material_property(base, "", P.MP_BASE_COLOR)
        bumps = grained(m, bumps, where, face)
        MEL.connect_material_property(*bumps, P.MP_NORMAL)
        if metal:                                                      # streaked highlights: see BRUSHED in relief.py
            MEL.connect_material_property(param(m, E.MaterialExpressionScalarParameter, "Brushed", 0., 1300), "", P.MP_ANISOTROPY)
        MEL.connect_material_property(*rough, P.MP_ROUGHNESS)
        MEL.connect_material_property(*glint, P.MP_SPECULAR)
        MEL.connect_material_property(bare, "", P.MP_METALLIC)
        MEL.connect_material_property(mul(m, base, param(m, E.MaterialExpressionScalarParameter, "Glow", 0., 900), 900), "", P.MP_EMISSIVE_COLOR)
        if sway:
            swinging(m)
        if deep or worn or metal or sway:
            sound(m)
        MEL.recompile_material(m)
        return m
    def grained(m, bumps, where, face):
        """The grain you see close up, on top of a surface's own bumps: see MICRO in relief.py."""
        def pair(cls, a, b, y):
            e = MEL.create_material_expression(m, cls, -500, y)
            for q, n in ((a, "A"), (b, "B")):
                MEL.connect_material_expressions(q, "", e, n)
            return e
        times, zoom = E.MaterialExpressionMultiply, param(m, E.MaterialExpressionScalarParameter, "MicroZoom", 1., 2700)
        e = MEL.create_material_expression(m, E.MaterialExpressionTextureSampleParameter2D, -900, 2800)
        for k, v in dict(parameter_name="Micro", texture=EAL.load_asset(f"{KIT}/Textures/T_MicroGrit_N"), sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL).items():
            e.set_editor_property(k, v)
        MEL.connect_material_expressions(pair(times, where, zoom, 2700), "", e, "")
        try:
            whole_mips(m, [e], pair(times, face, zoom, 2900))
        except Exception:
            e.set_editor_property("mip_value_mode", unreal.TextureMipValueMode.TMVM_NONE)
        lean = MEL.create_material_expression(m, E.MaterialExpressionConstant3Vector, -900, 3000)      # only which way it leans, or the bumps under it would go flat
        lean.set_editor_property("constant", unreal.LinearColor(1, 1, 0, 0))
        much = pair(times, lean, param(m, E.MaterialExpressionScalarParameter, "MicroMuch", 0., 3100), 3000)
        add = MEL.create_material_expression(m, E.MaterialExpressionAdd, -300, 2800)
        MEL.connect_material_expressions(*bumps, add, "A")
        MEL.connect_material_expressions(pair(times, e, much, 2800), "", add, "B")
        return spared(m, add, "", *bumps, 3200), ""
    old = "The city's dirt, damp and wear"                             # without it everything is as clean as it used to be
    m = attempt(old, textured, "M_Kit", False, True) or textured("M_Kit")
    metal = attempt("The streaks on brushed metal", textured, "M_KitMetal", False, True, True)         # without it metal shines as it used to
    d = attempt(old + ", on brick and stone", textured, "M_KitDeep", True, True) or attempt("The depth in brick and stone", textured, "M_KitDeep", True)  # without it they are flat, as they used to be
    w = attempt("What sways in the wind", textured, "M_KitSway", False, False, False, True)  # without it washing and chains hang still
    f = new_material("M_KitFlat")
    c = param(f, E.MaterialExpressionVectorParameter, "Tint", unreal.LinearColor(1, 1, 1, 1), 0)
    MEL.connect_material_property(c, "", P.MP_BASE_COLOR)
    MEL.connect_material_property(param(f, E.MaterialExpressionScalarParameter, "Roughness", .5, 200), "", P.MP_ROUGHNESS)
    MEL.connect_material_property(param(f, E.MaterialExpressionScalarParameter, "Metallic", 0., 300), "", P.MP_METALLIC)
    MEL.connect_material_property(mul(f, c, param(f, E.MaterialExpressionScalarParameter, "Glow", 0., 400), 400), "", P.MP_EMISSIVE_COLOR)
    MEL.recompile_material(f)
    g = new_material("M_KitGlass")  # see-through panes, dirtier where the grime texture is lighter
    g.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    g.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    g.set_editor_property("two_sided", True)
    t = MEL.create_material_expression(g, E.MaterialExpressionTextureSample, -900, 0)
    t.set_editor_property("texture", EAL.load_asset(f"{KIT}/Textures/T_Glass_B"))
    MEL.connect_material_property(t, "RGB", P.MP_BASE_COLOR)
    MEL.connect_material_property(param(g, E.MaterialExpressionScalarParameter, "Roughness", .15, 300), "", P.MP_ROUGHNESS)
    dirt = MEL.create_material_expression(g, E.MaterialExpressionMultiply, -500, 450)
    MEL.connect_material_expressions(t, "G", dirt, "A")
    MEL.connect_material_expressions(param(g, E.MaterialExpressionScalarParameter, "Dirt", 6., 500), "", dirt, "B")
    op = MEL.create_material_expression(g, E.MaterialExpressionClamp, -300, 450)
    op.set_editor_property("min_default", .1)
    op.set_editor_property("max_default", .65)
    MEL.connect_material_expressions(dirt, "", op, "")
    MEL.connect_material_property(op, "", P.MP_OPACITY)
    MEL.recompile_material(g)
    EAL.save_loaded_asset(g)
    EAL.save_loaded_asset(m)
    EAL.save_loaded_asset(f)
    for q in (d, w, metal):
        if q:
            EAL.save_loaded_asset(q)
    return m, f, g, d, w, metal


def swinging(m):
    """Joins the sums in stir.SWAY_MOVE to a material. How each thing hangs is told to it where it is put down: sways() below."""
    E = unreal
    def add(cls, x, y, **props):
        e = MEL.create_material_expression(m, cls, x, y)
        for k, v in props.items():
            e.set_editor_property(k, v)
        return e
    own = add(E.MaterialExpressionTransformPosition, -2100, 2900, transform_source_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD, transform_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL)
    MEL.connect_material_expressions(add(E.MaterialExpressionWorldPosition, -2300, 2900), "", own, "")
    into = {n: add(E.MaterialExpressionScalarParameter, -2100, 3000 + 80 * i, parameter_name="Sway" + n, default_value=0., use_custom_primitive_data=True, primitive_data_index=stir.SWAY_AT + i) for i, n in enumerate(("HOW", "TOP", "LONG", "FAR"))}
    move = own_code(m, stir.sums("SWAY_MOVE"), 3, dict(L=own, T=add(E.MaterialExpressionTime, -2100, 3500), **into), -1700, 2900)
    out = add(E.MaterialExpressionTransform, -1400, 2900, transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL, transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD)
    MEL.connect_material_expressions(move, "", out, "")
    if not MEL.connect_material_property(out, "", unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET):
        raise RuntimeError("the sway could not be joined on")


def wears(c, name, other):
    """Gives one placed model other materials than its mesh has. other: {what the slot is called: the material}. One that couldn't be made is left out."""
    for i, s in enumerate(EAL.load_asset(f"{KIT}/Meshes/SM_{name}").get_editor_property("static_materials")):
        to = other.get(str(s.get_editor_property("material_slot_name")).split(".")[0][2:])
        if to and EAL.does_asset_exist(f"{KIT}/Materials/{to}"):
            c.set_material(i, EAL.load_asset(f"{KIT}/Materials/{to}"))


def sways(c, name, at, yaw):
    """Lets a model that hangs move: its cloth or its chain gets the swaying copy of its material, and is told how it hangs."""
    long = 2. * EAL.load_asset(f"{KIT}/Meshes/SM_{name}").get_bounds().box_extent.z
    wears(c, name, {s: "MI_Sway" + s for s in stir.swayed(name)[0]})
    for i, v in enumerate(stir.hangs(name, at.x, at.y, at.z, yaw, long)):
        c.set_default_custom_primitive_data_float(stir.SWAY_AT + i, v)
    still(c, stir.SWAY_FAR)


def still(c, far):
    """Past this it stops moving, and its shadow isn't drawn again every frame because it does."""
    for k, v in (("world_position_offset_disable_distance", int(far)), ("shadow_cache_invalidation_behavior", getattr(getattr(unreal, "ShadowCacheInvalidationBehavior", None), "STATIC", None))):
        try:
            c.set_editor_property(k, v)
        except Exception as e:
            unreal.log_warning(f"Kit: {k} could not be set: {e}")


def join(a, out, b, into):
    if not MEL.connect_material_expressions(a, out, b, into):
        unreal.log_warning(f"Kit: could not join {out or 'output'} to {into or 'input'} on {b.get_class().get_name()}")


#        water          the big waves: how wide (cm) and which way they go (cm a second); the small ones; how steep; what each cm swallows, and throws back; its colour if it can't be clear
WATERS = {"SewerWater": ((210., 4., 2.), (95., -2., 3.), .13, (.0100, .0135, .0230), (.0085, .0070, .0036), (.016, .013, .007)),   # brown, gone by knee depth
          "DeepWater": ((870., 16., 9.), (263., -9., 13.), .24, (.0085, .0062, .0066), (.0010, .0017, .0016), (.007, .011, .011)),  # the Docks and the pond: dark and slow
          "RiverWater": ((610., 5., 110.), (223., -8., 150.), .30, (.0075, .0072, .0095), (.0022, .0021, .0014), (.012, .011, .008)),  # runs with the current in water.py
          "BloodWater": ((740., 7., 46.), (241., -7., 62.), .22, (.0210, .0900, .1050), (.0110, .0004, .0003), (.060, .0036, .0028))}  # the Bloodmere: thick, red at the edges and nearly black where it is deep
# the graphics card's side of all the moving water: small waves, a ring from every footfall, and the churn round your legs. Gives back which way the surface leans, and how much froth
WATER = """float2 lean = (A.xy + B.xy) * LEAN; float froth = 0.;
float4 all[RINGS] = { ALL };
for (int i = 0; i < RINGS; i++) {
    float age = T - all[i].z; float2 d = P - all[i].xy; float far = length(d) + .5;
    if (age > 0. && age < LIFE && far < 330.) {
        float past = far - RUN * age, wide = 9. + 20. * age;
        float tall = exp(-past * past / (wide * wide)) * exp(-1.3 * age) * (1. - age / LIFE) * all[i].w;
        lean += d / far * cos(past * 6.2831853 / WAVE) * tall * 1.05;
        froth += tall * saturate(1. - age * 2.6) * .55;
    }
}
float2 d = P - L.xy; float near = dot(d, d);
lean += float2(sin(P.x * .31 + P.y * .17 + T * 9.), cos(P.y * .35 - P.x * .13 - T * 8.)) * exp(-near / 1500.) * L.z * .30;
froth += exp(-near / 520.) * L.z * (.45 + .35 * sin(P.x * .7 + T * 6.) * cos(P.y * .6 - T * 7.));
return float4(normalize(float3(lean, 1.)), saturate(froth) * .7);"""
# puffs of smoke: where each corner goes, and how thick it is. The same sums as cave_life.puff
PUFF_MOVE = """float i = floor(U.x); if (i < 0.) return float3(0., 0., 0.);
float2 c = (frac(U) - .5) / .8;
float3 h = frac(i * float3(.6180, .7549, .5698) + F * float3(1., 1.7, 2.3));
float t = frac(T / LIFE + i / MANY + F);
float s = lerp(SIZE0, SIZE1, pow(t, .7)) * (.75 + .5 * h.y), a = 6.2832 * h.z + (h.x - .5) * TURN * t;
float2 q = float2(c.x * cos(a) - c.y * sin(a), (c.x * sin(a) + c.y * cos(a)) * FLAT) * s;
float3 at = float3((h.x - .5) * WIDE + sin(t * 5. + h.y * 6.3) * SWAY * t, (h.z - .5) * WIDE + cos(t * 4. + h.z * 6.3) * SWAY * t, LOW + RISE * pow(t, .85));
return (at + ResolvedView.ViewRight * q.x + ResolvedView.ViewUp * q.y) * (1. + G);"""
PUFF_THICK = """float i = floor(U.x); if (i < 0.) return 0.;
float t = frac(T / LIFE + i / MANY + F), w = fmod(i, 3.), m = w < .5 ? K.r : w < 1.5 ? K.g : K.b;
return saturate(m - .35 * t) * 1.5 * STRONG * smoothstep(0., .18, t) * pow(1. - t, 1.3);"""
ROCK_COLOUR = """float3 w = pow(abs(N), 4.); w /= dot(w, 1.);
float3 r = Rx * w.x + Ry * w.y + Rz * w.z, f = Fx * w.x + Fy * w.y + Fz * w.z;
float a = smoothstep(.30, .70, G + (.08 - r.r) * 2.);
return float4(lerp(r, f, a) * S, a);"""
ROCK_NORMAL = """float3 w = pow(abs(N), 4.); w /= dot(w, 1.);
float2 x = lerp(Rx.xy, Fx.xy, H), y = lerp(Ry.xy, Fy.xy, H), z = lerp(Rz.xy, Fz.xy, H);
return normalize(N + (float3(0., x) * w.x + float3(y.x, 0., y.y) * w.y + float3(z, 0.) * w.z) * lerp(%r, %r, H));""" % sheen.MINE[1:]


def cave_materials():
    """Smoke, falling ash and drips, oozing ichor and the glow that swells and dies. Nothing here needs a particle system: the pictures slide and the
    specks move themselves, so it costs next to nothing. The numbers are in cave_life.py."""
    P, E, S, B, T = unreal.MaterialProperty, unreal, unreal.MaterialSamplerType, unreal.BlendMode, unreal.LinearColor
    MUL, ADD, SUB, JOIN, FLOOR, FRAC = E.MaterialExpressionMultiply, E.MaterialExpressionAdd, E.MaterialExpressionSubtract, E.MaterialExpressionAppendVector, E.MaterialExpressionFloor, E.MaterialExpressionFrac
    at = [0]
    def add(m, cls, **props):
        at[0] += 1
        e = MEL.create_material_expression(m, cls, -2600 + 220 * (at[0] % 11), 160 * (at[0] // 11))
        for k, v in props.items():
            e.set_editor_property(k, v)
        return e
    def num(m, v):
        return add(m, E.MaterialExpressionConstant, r=float(v)) if isinstance(v, (int, float)) else v
    def two(m, cls, a, b):
        e = add(m, cls)
        join(num(m, a), "", e, "A")
        join(num(m, b), "", e, "B")
        return e
    def one(m, cls, source, **props):
        e = add(m, cls, **props)
        join(source, "", e, "")
        return e
    part = lambda m, a, k: one(m, E.MaterialExpressionComponentMask, a, r=k == "r", g=k == "g", b=k == "b", a=False)
    wave = lambda m, a: one(m, E.MaterialExpressionSine, a, period=1.)       # a whole wave for every 1
    clock = lambda m: add(m, E.MaterialExpressionTime)
    uv = lambda m: add(m, E.MaterialExpressionTextureCoordinate)
    def power(m, a, n):
        e = add(m, E.MaterialExpressionPower, const_exponent=float(n))
        join(a, "", e, "")
        return e
    def picture(m, name, kind, where):
        e = add(m, E.MaterialExpressionTextureSample, texture=EAL.load_asset(f"{KIT}/Textures/{name}"), sampler_type=kind)
        join(where, "", e, "")
        return e
    def finish(m):
        MEL.recompile_material(m)
        EAL.save_loaded_asset(m)

    def swelling(m):
        """How bright the ichor is here and now: cave_life.swell."""
        x = part(m, add(m, E.MaterialExpressionWorldPosition), "r")
        s = two(m, ADD, two(m, MUL, wave(m, two(m, SUB, two(m, MUL, clock(m), 1. / CL.BEAT), two(m, MUL, x, 1. / CL.WAVE))), .5), .5)
        return two(m, ADD, two(m, MUL, power(m, s, CL.SHARP), 1. - CL.REST), CL.REST)
    def facing(m, n):
        """1 where a surface looks straight at you, 0 at its edge."""
        e = add(m, E.MaterialExpressionFresnel, exponent=float(n), base_reflect_fraction=0.)
        return one(m, E.MaterialExpressionOneMinus, e)

    def yolk():
        """What glows inside a sac: thick, cloudy, brightest in the middle and gone by its edge, so you never see where it stops."""
        m = new_material("MI_SacCore")
        steady(m, moves=True)
        b = two(m, MUL, picture(m, "T_CaveSac_B", S.SAMPLERTYPE_COLOR, uv(m)), add(m, E.MaterialExpressionVertexColor))
        glow = two(m, MUL, add(m, E.MaterialExpressionConstant3Vector, constant=T(*CL.AMBER, 1)), part(m, add(m, E.MaterialExpressionVertexColor), "r"))
        soft = two(m, ADD, two(m, MUL, b, .25), two(m, MUL, glow, .75))
        MEL.connect_material_property(two(m, MUL, b, .3), "", P.MP_BASE_COLOR)
        MEL.connect_material_property(num(m, .6), "", P.MP_ROUGHNESS)
        MEL.connect_material_property(two(m, MUL, soft, two(m, MUL, two(m, MUL, two(m, ADD, two(m, MUL, swelling(m), .65), .35), power(m, facing(m, 1.), 2.4)), CL.YOLK)), "", P.MP_EMISSIVE_COLOR)
        finish(m)

    def skin():
        """The skin of a sac: wet, thin enough to see into where it faces you, milky towards its edge, and dark along its veins."""
        m = new_material("MI_SacSkin")
        for k, v in dict(used_with_nanite=False, blend_mode=B.BLEND_TRANSLUCENT, translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING).items():
            m.set_editor_property(k, v)
        b, n, r = (picture(m, "T_SacSkin_" + k, s, uv(m)) for k, s in (("B", S.SAMPLERTYPE_COLOR), ("N", S.SAMPLERTYPE_NORMAL), ("R", S.SAMPLERTYPE_MASKS)))
        base, thin = two(m, MUL, b, add(m, E.MaterialExpressionVertexColor)), facing(m, 1.6)
        MEL.connect_material_property(base, "", P.MP_BASE_COLOR)
        MEL.connect_material_property(n, "RGB", P.MP_NORMAL)
        MEL.connect_material_property(num(m, .16), "", P.MP_ROUGHNESS)
        MEL.connect_material_property(two(m, MUL, two(m, MUL, base, power(m, facing(m, 1.), 1.5)), two(m, MUL, swelling(m), CL.SKIN)), "", P.MP_EMISSIVE_COLOR)
        MEL.connect_material_property(one(m, E.MaterialExpressionSaturate, two(m, SUB, two(m, ADD, part(m, r, "r"), CL.MILK), two(m, MUL, thin, CL.MILK))), "", P.MP_OPACITY)
        finish(m)

    def ooze(name, tint, light, speed):
        """Thick ichor creeping along whatever it is on. The pictures run the length of each trickle."""
        m = new_material("MI_" + name)
        steady(m, moves=True, glints=True)
        def slide(size, k):
            return two(m, ADD, two(m, MUL, uv(m), size), two(m, JOIN, two(m, MUL, clock(m), -speed * k), 0.))
        a, b = picture(m, "T_IchorFluid_B", S.SAMPLERTYPE_COLOR, slide(1., 1.)), picture(m, "T_IchorFluid_N", S.SAMPLERTYPE_NORMAL, slide(1.7, 1.6))
        base = two(m, MUL, a, add(m, E.MaterialExpressionConstant3Vector, constant=T(*tint, 1)))
        MEL.connect_material_property(base, "", P.MP_BASE_COLOR)
        MEL.connect_material_property(b, "RGB", P.MP_NORMAL)
        MEL.connect_material_property(num(m, .08), "", P.MP_ROUGHNESS)
        MEL.connect_material_property(two(m, MUL, base, light), "", P.MP_EMISSIVE_COLOR)
        finish(m)

    def smoke(name, strong, rise, tint, own, size, soft):
        """Two copies of a cloud picture sliding past each other, thin at the edges, thin where it meets a wall and thin up close."""
        m = new_material("MI_" + name)
        for k, v in dict(blend_mode=B.BLEND_TRANSLUCENT, two_sided=True, translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_VOLUMETRIC_NON_DIRECTIONAL).items():
            m.set_editor_property(k, v)
        across, up = part(m, uv(m), "r"), part(m, uv(m), "g")
        def cloud(k, drift):
            where = two(m, JOIN, two(m, ADD, two(m, MUL, across, size[0] * k), two(m, MUL, clock(m), drift)), two(m, ADD, two(m, MUL, up, size[1] * k), two(m, MUL, clock(m), rise * k)))
            return part(m, picture(m, "T_FxCloud_R", S.SAMPLERTYPE_MASKS, where), "r")
        a = one(m, E.MaterialExpressionSaturate, two(m, SUB, two(m, MUL, two(m, MUL, cloud(1., rise * .15), cloud(2.3, -rise * .22)), 2.7), .16))
        edge = lambda q: one(m, E.MaterialExpressionSaturate, two(m, MUL, two(m, MUL, q, one(m, E.MaterialExpressionOneMinus, q)), 4.))
        a = two(m, MUL, two(m, MUL, a, power(m, edge(across), 1.4)), two(m, MUL, power(m, edge(up), 1.1), strong))
        near = one(m, E.MaterialExpressionSaturate, two(m, MUL, two(m, SUB, add(m, E.MaterialExpressionPixelDepth), 60.), 1. / 320.))
        fade = add(m, E.MaterialExpressionDepthFade, fade_distance_default=soft)
        join(two(m, MUL, a, near), "", fade, "")
        colour = add(m, E.MaterialExpressionConstant3Vector, constant=T(*tint, 1))
        MEL.connect_material_property(colour, "", P.MP_BASE_COLOR)
        MEL.connect_material_property(two(m, MUL, colour, own), "", P.MP_EMISSIVE_COLOR)
        MEL.connect_material_property(fade, "", P.MP_OPACITY)
        finish(m)

    def thin(m, a, soft, close, far):
        """Thins out where it meets something, and right in front of your eyes."""
        near = one(m, E.MaterialExpressionSaturate, two(m, MUL, two(m, SUB, add(m, E.MaterialExpressionPixelDepth), close), 1. / (far - close)))
        fade = add(m, E.MaterialExpressionDepthFade, fade_distance_default=float(soft))
        join(two(m, MUL, a, near), "", fade, "")
        return fade
    def misty(name, colour, own, **more):
        m = new_material("MI_" + name)
        for k, v in dict(used_with_nanite=False, blend_mode=B.BLEND_TRANSLUCENT, two_sided=True, translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_VOLUMETRIC_NON_DIRECTIONAL, **more).items():
            m.set_editor_property(k, v)
        c = add(m, E.MaterialExpressionVectorParameter, parameter_name="Colour", default_value=T(*colour, 1)) if name == "Puff" else add(m, E.MaterialExpressionConstant3Vector, constant=T(*colour, 1))
        MEL.connect_material_property(c, "", P.MP_BASE_COLOR)
        MEL.connect_material_property(two(m, MUL, c, own), "", P.MP_EMISSIVE_COLOR)
        return m
    def puffs(name, colour, own, soft, **k):
        """Soft puffs that face you, rise, grow, thin out and start again. The model is a handful of specks; this spreads and moves them. cave_life.puff is the same sums."""
        m = misty(name, colour, own)
        def sums(code):
            for a, v in k.items():
                code = code.replace(a, str(float(v)))
            return code
        def told(i, name):                                             # set for each one where it is placed, so that no two move together
            return add(m, E.MaterialExpressionScalarParameter, parameter_name=name, default_value=0., use_custom_primitive_data=True, primitive_data_index=i)
        MEL.connect_material_property(custom(m, sums(PUFF_MOVE), 3, U=uv(m), T=clock(m), F=told(0, "Phase"), G=told(1, "Bigger")), "", P.MP_WORLD_POSITION_OFFSET)
        place = custom(m, "return saturate((frac(U) - .1) / .8);", 2, U=uv(m))
        a = custom(m, sums(PUFF_THICK), 1, U=uv(m), T=clock(m), F=told(0, "Phase"), K=picture(m, "T_FxPuff_R", S.SAMPLERTYPE_MASKS, place))
        MEL.connect_material_property(thin(m, a, soft, 40., 90. if name == "FxSteam" else 420.), "", P.MP_OPACITY)
        finish(m)
    def one_puff():
        """A single puff on a card: gunsmoke, dust and what dynamite leaves. held.py and kitbag.py move it. Turn: how far round it is; which of the three pictures goes with that."""
        m = misty("Puff", (.46, .43, .39), .09)
        number = lambda name, v: add(m, E.MaterialExpressionScalarParameter, parameter_name=name, default_value=v)
        turn = number("Turn", 0.)
        place = custom(m, "float2 c = U - .5; float s = sin(W), k = cos(W); return saturate(float2(c.x * k - c.y * s, c.x * s + c.y * k) + .5);", 2, U=uv(m), W=turn)
        a = custom(m, "float w = fmod(floor(abs(W) * 3.7), 3.); return saturate((w < .5 ? K.r : w < 1.5 ? K.g : K.b) * 1.3) * A;", 1, K=picture(m, "T_FxPuff_R", S.SAMPLERTYPE_MASKS, place), W=turn, A=number("Strength", 1.))
        MEL.connect_material_property(thin(m, a, 12., 4., 25.), "", P.MP_OPACITY)
        finish(m)

    def falling(name, high, every, part_of, sway, drop):
        """Specks that move themselves. Which speck it is, is in the whole part of where it is on the picture."""
        m = new_material("MI_" + name)
        m.set_editor_property("two_sided", True)
        which = one(m, FLOOR, part(m, uv(m), "r"))
        own = one(m, FRAC, two(m, MUL, which, .6180339))
        t = one(m, FRAC, two(m, ADD, two(m, MUL, clock(m), 1. / every), own))
        s = one(m, E.MaterialExpressionSaturate, two(m, MUL, t, 1. / part_of))
        down = two(m, MUL, power(m, s, 2.) if drop else s, -high)
        if sway:
            side = lambda k, o: two(m, MUL, wave(m, two(m, ADD, two(m, MUL, t, k), two(m, MUL, own, o))), sway)
            move = two(m, JOIN, two(m, JOIN, side(2., 3.), side(3., 7.)), down)
        else:
            move = two(m, JOIN, two(m, JOIN, 0., 0.), down)
        MEL.connect_material_property(move, "", P.MP_WORLD_POSITION_OFFSET)
        colour, light, rough = {"FxAsh": ((.30, .28, .27), .02, .9), "FxEmber": ((1., .25, .05), 5., .8)}.get(name, ((.32, .055, .010), .35, .08))
        c = add(m, E.MaterialExpressionConstant3Vector, constant=T(*colour, 1))
        MEL.connect_material_property(c, "", P.MP_BASE_COLOR)
        MEL.connect_material_property(num(m, rough), "", P.MP_ROUGHNESS)
        MEL.connect_material_property(two(m, MUL, c, light), "", P.MP_EMISSIVE_COLOR)
        finish(m)
    def throb(name, look, far, heart, light, whole=True):
        """The heart swells with each beat. Everything else stands a little full and tightens just after, later the farther off it is. cave_life.thump is the curve.
        whole: False for one that neither breathes nor lets light in, if Unreal won't have that."""
        m = new_material("MI_Live" + name)
        m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
        if isinstance(look, str):
            b, n, r = (picture(m, f"T_{look}_{k}", s, uv(m)) for k, s in (("B", S.SAMPLERTYPE_COLOR), ("N", S.SAMPLERTYPE_NORMAL), ("R", S.SAMPLERTYPE_MASKS)))
            base = two(m, MUL, b, add(m, E.MaterialExpressionVertexColor))
            MEL.connect_material_property(custom(m, BR.DENT, 3, N=n), "", P.MP_NORMAL)
            MEL.connect_material_property(custom(m, BR.DULL % BR.WET[name], 1, K=r), "", P.MP_ROUGHNESS)
            MEL.connect_material_property(num(m, BR.GLINT), "", P.MP_SPECULAR)
        else:
            base = add(m, E.MaterialExpressionConstant3Vector, constant=T(*look, 1))
            MEL.connect_material_property(num(m, .15), "", P.MP_ROUGHNESS)
        if name == "Growth":                                           # patches of it have gone nearly black
            old = custom(m, GONE_DARK, 1, P=add(m, E.MaterialExpressionWorldPosition))
            base = custom(m, "return C * lerp(float3(1., 1., 1.), float3(%s, %s, %s), D);" % CL.GONE, 3, C=base, D=old)
        if name == "Growth" and whole:
            base = custom(m, BR.FLUSHED, 3, C=base, F=custom(m, BR.sums("FILLED"), 1, P=add(m, E.MaterialExpressionWorldPosition), T=clock(m)))
        if whole and name in ("Growth", "HeartFlesh"):                 # light sinks into it
            if not fleshy(m):
                MEL.connect_material_property(two(m, MUL, base, add(m, E.MaterialExpressionConstant3Vector, constant=T(1.6, .55, .40, 1))), "", P.MP_SUBSURFACE_COLOR)
            MEL.connect_material_property(custom(m, BR.SHOWS, 1, D=old if name == "Growth" else 0.), "", P.MP_OPACITY)
        MEL.connect_material_property(base, "", P.MP_BASE_COLOR)
        if light:
            MEL.connect_material_property(two(m, MUL, base, light), "", P.MP_EMISSIVE_COLOR)
        t = two(m, ADD, two(m, MUL, clock(m), 1. / CL.PULSE), .25)     # (a sine is fullest a quarter of the way round)
        if not heart:
            d = two(m, E.MaterialExpressionDistance, add(m, E.MaterialExpressionWorldPosition), add(m, E.MaterialExpressionConstant3Vector, constant=T(*CL.HEART, 1)))
            t = two(m, SUB, t, two(m, ADD, two(m, MUL, d, 1. / (CL.SPEED * CL.PULSE)), CL.LATE / CL.PULSE))
        one_ = lambda q: power(m, two(m, ADD, two(m, MUL, wave(m, q), .5), .5), 8.)
        s = one(m, E.MaterialExpressionSaturate, two(m, ADD, one_(t), two(m, MUL, one_(two(m, SUB, t, CL.SECOND / CL.PULSE)), .55)))
        if not heart:                                                  # near the heart they answer three times as hard
            close = one(m, E.MaterialExpressionSaturate, two(m, SUB, 1., two(m, MUL, d, 1. / CL.NEAR)))
            s = two(m, MUL, one(m, E.MaterialExpressionOneMinus, s), two(m, ADD, two(m, MUL, close, 2.), 1.))
        move = two(m, MUL, add(m, E.MaterialExpressionVertexNormalWS), two(m, MUL, s, far))
        if whole and not heart:                                        # and the growths breathe, each in its own time. Only the ones put_down says are alive
            alive = add(m, E.MaterialExpressionScalarParameter, parameter_name="Alive", default_value=0., use_custom_primitive_data=True, primitive_data_index=BR.ALIVE_AT)
            move = two(m, ADD, move, custom(m, BR.sums("GROWTH_MOVE"), 3, P=add(m, E.MaterialExpressionWorldPosition), N=add(m, E.MaterialExpressionVertexNormalWS), T=clock(m), MORE=1. if name == "Growth" else BR.VEIN, ALIVE=alive))
        MEL.connect_material_property(move, "", P.MP_WORLD_POSITION_OFFSET)
        sound(m)
        EAL.save_loaded_asset(m)
    def throb_or_plain(*q):
        try:
            throb(*q)
        except Exception:
            unreal.log_warning("Kit: this growth doesn't breathe: " + traceback.format_exc())
            throb(*q, whole=False)
    def custom(m, code, kind, **into):
        """A few lines of the graphics card's own language, for sums that would take a hundred boxes."""
        names = []
        for n in into:
            q = unreal.CustomInput()
            q.set_editor_property("input_name", n)
            names.append(q)
        e = add(m, E.MaterialExpressionCustom, inputs=names, output_type=getattr(unreal.CustomMaterialOutputType, "CMOT_FLOAT%d" % kind), code=code)
        for n, q in into.items():
            must(num(m, q), "", e, n)
        return e
    def must(a, out, b, into):
        if not MEL.connect_material_expressions(a, out, b, into):
            raise RuntimeError(f"could not join {out or 'output'} to {into or 'input'} on {b.get_class().get_name()}")

    def moving_water(name, clear, big, small, lean, lost, thrown, flat_colour):
        """Water with waves on it, that you can see a little way into, with rings running out from whoever is in it. wading.py says where. big, small: how wide each set of
        waves is (cm) and which way it drifts (cm a second). clear: False for a plain one, if Unreal's own water can't be used."""
        m = new_material("MI_" + name)
        for k, v in dict(used_with_nanite=False, two_sided=False, tangent_space_normal=False, shading_model=unreal.MaterialShadingModel.MSM_SINGLE_LAYER_WATER if clear else unreal.MaterialShadingModel.MSM_DEFAULT_LIT).items():
            m.set_editor_property(k, v)
        steady(m, moves=True)
        flat, t = one(m, E.MaterialExpressionComponentMask, add(m, E.MaterialExpressionWorldPosition), r=True, g=True, b=False, a=False), clock(m)
        def waves(size, dx, dy):
            return picture(m, "T_Ripple_N", S.SAMPLERTYPE_NORMAL, two(m, SUB, two(m, MUL, flat, 1. / size), two(m, JOIN, two(m, MUL, t, dx / size), two(m, MUL, t, dy / size))))
        into = dict(P=flat, T=t, A=waves(*big), B=waves(*small))
        def four(name):
            q = add(m, E.MaterialExpressionVectorParameter, parameter_name=name, default_value=T(0., 0., -1000., 0.))
            j = add(m, JOIN)
            must(q, "", j, "A")
            must(q, "A", j, "B")
            return j
        into.update({"R%d" % i: four("Ring%d" % i) for i in range(WD.RINGS)}, L=four("Legs"))
        code = WATER
        for k, v in dict(RINGS=WD.RINGS, ALL=", ".join("R%d" % i for i in range(WD.RINGS)), RUN=WD.RUN, WAVE=WD.WAVE, LIFE=WD.LIFE, LEAN=lean).items():
            code = code.replace(k, str(v))
        q = custom(m, code, 4, **into)
        foam = one(m, E.MaterialExpressionComponentMask, q, r=False, g=False, b=False, a=True)
        MEL.connect_material_property(one(m, E.MaterialExpressionComponentMask, q, r=True, g=True, b=True, a=False), "", P.MP_NORMAL)
        MEL.connect_material_property(two(m, ADD, two(m, MUL, foam, .45), .06), "", P.MP_ROUGHNESS)
        froth = add(m, E.MaterialExpressionConstant3Vector, constant=T(.30, .28, .23, 1))
        if clear:
            MEL.connect_material_property(froth, "", P.MP_BASE_COLOR)
            MEL.connect_material_property(foam, "", P.MP_OPACITY)
            w = add(m, E.MaterialExpressionSingleLayerWaterMaterialOutput)
            for n, v in (("Scattering Coefficients", thrown), ("Absorption Coefficients", lost)):  # how much light each cm throws back, and how much it swallows
                must(add(m, E.MaterialExpressionConstant3Vector, constant=T(*v, 1)), "", w, n)
        else:
            MEL.connect_material_property(two(m, ADD, two(m, MUL, froth, foam), add(m, E.MaterialExpressionConstant3Vector, constant=T(*flat_colour, 1))), "", P.MP_BASE_COLOR)
        sound(m)
        EAL.save_loaded_asset(m)
    def water_or_plain(name, *q):
        try:
            moving_water(name, True, *q)
        except Exception:
            unreal.log_warning("Kit: no clear water: " + traceback.format_exc())
            moving_water(name, False, *q)

    def mine_rock(deep=True):
        """The mine's rock, laid on by where it is, so there are no joins. It turns to flesh where the model says so, first in the hollows."""
        m = new_material("MI_MineRock")
        m.set_editor_property("tangent_space_normal", False)
        at, n = add(m, E.MaterialExpressionWorldPosition), add(m, E.MaterialExpressionVertexNormalWS)
        v, still = add(m, E.MaterialExpressionVertexColor), at
        if deep:                                                       # its hollows are sunk in: see relief.py
            wide, far_in, _ = relief.DEEP["CaveRock"]
            near = two(m, MUL, one(m, FRAC, two(m, MUL, at, .01 / wide)), wide * 100.)   # small numbers, or the graphics card loses count far from the middle of the map
            at = two(m, ADD, at, own_code(m, relief.code(relief.MARCH_ROCK), 3, dict(P=near, V=add(m, E.MaterialExpressionCameraVectorWS), N=n, G=part(m, v, "g"), H=heights(m, "CaveRock"),
                                                                                     Far=add(m, E.MaterialExpressionPixelDepth), Wide=num(m, wide * 100.), Deep=num(m, far_in))))
        def three(name, k, kind, size):
            """The same picture from the three sides."""
            got = []
            for a, b in ("gb", "rb", "rg"):
                on = lambda p: two(m, MUL, two(m, JOIN, part(m, p, a), part(m, p, b)), 1. / size)
                e = picture(m, f"T_{name}_{k}", kind, on(at))
                if deep:
                    whole_mips(m, [e], on(still))
                e.set_editor_property("sampler_source", unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
                got.append(e)
            return got
        rock, flesh = three("CaveRock", "B", S.SAMPLERTYPE_COLOR, 350.), three("CaveFlesh", "B", S.SAMPLERTYPE_COLOR, 400.)
        rn, fn, rough = three("CaveRock", "N", S.SAMPLERTYPE_NORMAL, 350.), three("CaveFlesh", "N", S.SAMPLERTYPE_NORMAL, 400.), three("CaveRock", "R", S.SAMPLERTYPE_MASKS, 350.)
        name = lambda k, q: dict(zip((k + "x", k + "y", k + "z"), q))
        c = custom(m, ROCK_COLOUR, 4, N=n, S=part(m, v, "r"), G=part(m, v, "g"), **name("R", rock), **name("F", flesh))
        some = one(m, E.MaterialExpressionComponentMask, c, r=False, g=False, b=False, a=True)
        MEL.connect_material_property(one(m, E.MaterialExpressionComponentMask, c, r=True, g=True, b=True, a=False), "", P.MP_BASE_COLOR)
        MEL.connect_material_property(custom(m, ROCK_NORMAL, 3, N=n, H=some, **name("R", rn), **name("F", fn)), "", P.MP_NORMAL)
        MEL.connect_material_property(custom(m, "float3 w = pow(abs(N), 4.); w /= dot(w, 1.); return lerp(saturate(dot(w, float3(Rx.r, Ry.r, Rz.r)) + %r), .22 + .30 * Rx.r, H);" % sheen.MINE[0], 1, N=n, H=some, **name("R", rough)), "", P.MP_ROUGHNESS)
        if deep:
            sound(m)
        finish(m)
    def rock_or_plain():
        try:
            mine_rock()
        except Exception:
            unreal.log_warning("Kit: no depth in the mine's rock: " + traceback.format_exc())
            mine_rock(False)
    for n, q in WATERS.items():
        attempt("Water: " + n, water_or_plain, n, *q)
    attempt("The mine's rock", rock_or_plain)
    attempt("The glow inside the sacs", yolk)
    attempt("The skin of the sacs", skin)
    for n, q in CL.THROB.items():
        attempt("Throbbing: " + n, throb_or_plain, n, *q)
    attempt("Oozing ichor", ooze, "OozeDark", (.30, .34, .55), .0, .035)
    attempt("Pouring blood", ooze, "OozeBlood", (1.1, .10, .07), .0, .16)
    attempt("Glowing ooze", ooze, "OozeHot", (1.6, .42, .10), .35, .05)
    for n, q in CL.SMOKE.items():
        attempt("Smoke: " + n, smoke, n, *q)
    for n, q in CL.PUFFS.items():
        attempt("Smoke: " + n, lambda: puffs(n, **q))
    attempt("Gunsmoke", one_puff)
    for n, q in CL.FALLS.items():
        attempt("Falling: " + n, falling, n, *q)

    def told(m, i, name):
        """A number each thing is told where it is put down, so that no two move together."""
        return add(m, E.MaterialExpressionScalarParameter, parameter_name=name, default_value=0., use_custom_primitive_data=True, primitive_data_index=i)
    def speck(name, colour, light, rough, move, through=.6):
        """Small things that fly, lit from whichever side the lamp is."""
        m = new_material("MI_" + name)
        for k, v in dict(used_with_nanite=False, two_sided=True, shading_model=unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE).items():
            m.set_editor_property(k, v)
        c = add(m, E.MaterialExpressionConstant3Vector, constant=T(*colour, 1))
        MEL.connect_material_property(c, "", P.MP_BASE_COLOR)
        MEL.connect_material_property(two(m, MUL, c, through), "", P.MP_SUBSURFACE_COLOR)
        MEL.connect_material_property(num(m, rough), "", P.MP_ROUGHNESS)
        if light:
            MEL.connect_material_property(two(m, MUL, c, light), "", P.MP_EMISSIVE_COLOR)
        MEL.connect_material_property(move(m), "", P.MP_WORLD_POSITION_OFFSET)
        return m
    def done(m):
        sound(m)
        EAL.save_loaded_asset(m)
    def motes():
        def move(m):
            eye, box = add(m, E.MaterialExpressionCameraPositionWS), stir.MOTES["BOX"]
            near = custom(m, stir.sums("MOTE_MOVE"), 3, U=uv(m), T=clock(m), C=one(m, FRAC, two(m, MUL, eye, 1. / box)))   # (only what is left past whole boxes: small numbers)
            return two(m, ADD, two(m, SUB, eye, add(m, E.MaterialExpressionWorldPosition)), near)
        done(speck("FxMote", (.42, .38, .32), 0., .9, move))
    def spores():
        done(speck("FxSpore", (1., .42, .10), stir.SPORES["GLOW"], .8, lambda m: custom(m, stir.sums("SPORE_MOVE"), 3, U=uv(m), T=clock(m), F=told(m, 0, "Phase"))))
    def moths():
        m = speck("FxMoth", (.36, .29, .20), 0., .85, lambda m: custom(m, stir.sums("MOTH_MOVE"), 3, U=uv(m), T=clock(m), F=told(m, 0, "Phase")))
        m.set_editor_property("blend_mode", B.BLEND_MASKED)
        MEL.connect_material_property(custom(m, stir.sums("MOTH_SHAPE"), 1, U=uv(m)), "", P.MP_OPACITY_MASK)
        done(m)
    def drops():
        done(speck("FxFall", (.42, .46, .46), .03, .05, lambda m: custom(m, stir.sums("FALL_MOVE"), 3, U=uv(m), T=clock(m), F=told(m, 0, "Phase"), HIGH=told(m, 1, "High")), 1.))
        done(speck("FxLeak", (.30, .33, .33), .012, .05, lambda m: custom(m, stir.sums("DROP_MOVE"), 3, U=uv(m), T=clock(m), F=told(m, 0, "Phase"), HIGH=told(m, 1, "High")), 1.))
    def leaning(m, code, where, **more):
        m.set_editor_property("tangent_space_normal", False)
        MEL.connect_material_property(custom(m, stir.sums(code), 3, P=where, T=clock(m), **more), "", P.MP_NORMAL)
    def puddle(name="FxPuddle", code="RING_LEAN"):
        """A film of water under a leak, with a ring running out from every drop. Its edge is soft: the model's colour says how deep it is."""
        m = new_material("MI_" + name)
        for k, v in dict(used_with_nanite=False, blend_mode=B.BLEND_TRANSLUCENT, translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING).items():
            m.set_editor_property(k, v)
        here = one(m, E.MaterialExpressionTransformPosition, add(m, E.MaterialExpressionWorldPosition), transform_source_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD, transform_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL)
        leaning(m, code, one(m, E.MaterialExpressionComponentMask, here, r=True, g=True, b=False, a=False), F=told(m, 0, "Phase"))   # (it is always laid down unturned, so its own directions are the world's)
        MEL.connect_material_property(add(m, E.MaterialExpressionConstant3Vector, constant=T(.007, .008, .008, 1)), "", P.MP_BASE_COLOR)
        MEL.connect_material_property(num(m, .04), "", P.MP_ROUGHNESS)
        MEL.connect_material_property(custom(m, "return smoothstep(.02, .30, V) * .74;", 1, V=part(m, add(m, E.MaterialExpressionVertexColor), "r")), "", P.MP_OPACITY)
        done(m)
    def rain():
        """The water standing in the streets, with a drop landing in it here and there."""
        m = new_material("MI_RainWater")
        steady(m, moves=True)
        flat = one(m, E.MaterialExpressionComponentMask, add(m, E.MaterialExpressionWorldPosition), r=True, g=True, b=False, a=False)
        leaning(m, "RAIN_LEAN", two(m, MUL, one(m, FRAC, two(m, MUL, flat, 1. / 1120.)), 16.))   # sixteen squares, over and over: small numbers
        tint, rough, _, _ = FLAT["Water"]
        MEL.connect_material_property(add(m, E.MaterialExpressionConstant3Vector, constant=T(*tint, 1)), "", P.MP_BASE_COLOR)
        MEL.connect_material_property(num(m, rough), "", P.MP_ROUGHNESS)
        done(m)
    def vent():
        """Steam rising out of a grate in the street."""
        m = misty("FxVent", (.62, .60, .57), .012)
        MEL.connect_material_property(custom(m, stir.sums("VENT_MOVE"), 3, U=uv(m), T=clock(m), F=told(m, 0, "Phase")), "", P.MP_WORLD_POSITION_OFFSET)
        a = custom(m, stir.sums("VENT_THICK"), 1, U=uv(m), T=clock(m), F=told(m, 0, "Phase"), K=picture(m, "T_FxPuff_R", S.SAMPLERTYPE_MASKS, custom(m, "return saturate((frac(U) - .1) / .8);", 2, U=uv(m))))
        MEL.connect_material_property(thin(m, a, 30., 40., 160.), "", P.MP_OPACITY)
        done(m)
    def jet():
        """Steam out of a split pipe, blown along the model's own length."""
        m = misty("FxJet", (.62, .60, .57), .012)
        way = one(m, E.MaterialExpressionTransform, add(m, E.MaterialExpressionConstant3Vector, constant=T(1, 0, 0, 0)), transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL, transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD)
        MEL.connect_material_property(custom(m, stir.sums("JET_MOVE"), 3, U=uv(m), T=clock(m), F=told(m, 0, "Phase"), D=way), "", P.MP_WORLD_POSITION_OFFSET)
        place = custom(m, "return saturate((frac(U) - .1) / .8);", 2, U=uv(m))
        a = custom(m, stir.sums("JET_THICK"), 1, U=uv(m), T=clock(m), F=told(m, 0, "Phase"), K=picture(m, "T_FxPuff_R", S.SAMPLERTYPE_MASKS, place))
        MEL.connect_material_property(thin(m, a, 14., 25., 90.), "", P.MP_OPACITY)
        done(m)
    for n, f in (("Dust in the air", motes), ("Spores", spores), ("Moths", moths), ("Drops", drops), ("Puddles under a leak", puddle), ("Pools under the cavern's drips", lambda: puddle("FxPool", "POOL_LEAN")), ("Rings in the puddles", rain), ("Steam from split pipes", jet), ("Steam from the street grates", vent)):
        attempt("Stirring: " + n, f)


# the corruption's own movement and light, for the graphics card: the same sums as clenched, running, gone_dark and through in cave_life.py, which Scripts/test_blight.py holds them to
CLENCHED = """float q = (P.x + .6 * P.y + 1.3 * P.z) / APART;
return pow(.5 + .5 * sin(6.2831853 * (T / EVERY - q) + 1.7 * sin(q * 1.9 + T * .13)), SHARP);"""
RUNNING = "return REST + (1. - REST) * pow(frac((1. - U.y) / APART - T * SPEED / APART), SHARP);"
GONE_DARK = """float3 p = P * .01;
return smoothstep(.35, .65, .5 + .25 * (sin(p.x * .9 + 1.7 * sin(p.y * .55)) + sin(p.y * .8 + p.z * 1.1 + 1.3 * sin(p.x * .6))));"""
THROUGH = """float3 d = normalize(D);
float n = (sin(5. * d.x + 2. * d.y + 3. * d.z + .22 * T) + sin(-3. * d.x + 5.5 * d.y + 2. * d.z - .17 * T) + sin(2. * d.x - 4. * d.y + 6. * d.z + .13 * T)) / 3.;
float v = abs(sin(9. * d.x + 3. * sin(4. * d.y + .11 * T) + 7. * d.z));
return (.10 + .90 * smoothstep(-.42, .20, n)) * (.55 + .45 * smoothstep(0., .22, v));"""


def filled(code, **numbers):
    """Puts the numbers from cave_life.py into a few lines for the graphics card."""
    for k, v in numbers.items():
        code = code.replace(k, str(float(v)))
    return code


def flesh_profile():
    """How light spreads about inside flesh before it comes out again: red a couple of centimetres, green and blue hardly at all. One for everything fleshy."""
    path = f"{KIT}/Materials/SP_Flesh"
    p = EAL.load_asset(path) if EAL.does_asset_exist(path) else tools.create_asset("SP_Flesh", KIT + "/Materials", unreal.SubsurfaceProfile, unreal.SubsurfaceProfileFactory())
    if not p:
        raise RuntimeError("the flesh's subsurface profile could not be made")
    s, F = p.get_editor_property("settings"), BR.FLESH
    for k, v in dict(enable_burley=True, enable_mean_free_path=True, surface_albedo=unreal.LinearColor(*F["LOOKS"], 1.), mean_free_path_color=unreal.LinearColor(*F["REACH"], 1.), mean_free_path_distance=F["FAR"],
                     world_unit_scale=1., transmission_tint_color=unreal.LinearColor(1., .30, .16, 1.)).items():
        try:
            s.set_editor_property(k, v)
        except Exception as wrong:                                     # its own idea of that one will do
            unreal.log_warning(f"Kit: the flesh's {k} is Unreal's own: {wrong}")
    p.set_editor_property("settings", s)
    EAL.save_loaded_asset(p)
    MADE.append(path)
    return p


def fleshy(m):
    """Makes a material let light sink in. True if it could be given the good way; otherwise it has Unreal's simpler one, which wants a colour of its own."""
    try:
        p = flesh_profile()
        m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_SUBSURFACE_PROFILE)
        m.set_editor_property("subsurface_profile", p)
        return True
    except Exception:
        unreal.log_warning("Kit: light sinks into the flesh the simple way: " + traceback.format_exc())
        m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_SUBSURFACE)
        return False


def blight_materials():
    """The corruption that Art/blight_kit.py grows over the city. The colour of each corner is its tint; its alpha is how far it moves, how far it hangs, or how brightly it is lit."""
    P, E, S, T = unreal.MaterialProperty, unreal, unreal.MaterialSamplerType, unreal.LinearColor
    MUL, ADD, SUB = E.MaterialExpressionMultiply, E.MaterialExpressionAdd, E.MaterialExpressionSubtract
    at = [0]
    def add(m, cls, **props):
        at[0] += 1
        e = MEL.create_material_expression(m, cls, -2600 + 220 * (at[0] % 11), 160 * (at[0] // 11))
        for k, v in props.items():
            e.set_editor_property(k, v)
        return e
    def two(m, cls, a, b, oa="", ob=""):
        e = add(m, cls)
        for q, out, into in ((a, oa, "A"), (b, ob, "B")):
            join(add(m, E.MaterialExpressionConstant, r=float(q)) if isinstance(q, (int, float)) else q, out, e, into)
        return e
    gather = [None]                                                    # the box that takes everything the flesh is made of, because Python has no name of its own for the height
    NAMES = {P.MP_BASE_COLOR: "BaseColor", P.MP_NORMAL: "Normal", P.MP_ROUGHNESS: "Roughness", P.MP_SPECULAR: "Specular", P.MP_SUBSURFACE_COLOR: "SubsurfaceColor", P.MP_OPACITY: "Opacity", P.MP_WORLD_POSITION_OFFSET: "WorldPositionOffset"}
    def give(e, out, into):
        if gather[0]:
            if not MEL.connect_material_expressions(e, out, gather[0], NAMES.get(into, into)):
                raise RuntimeError(f"could not join {e.get_class().get_name()} to {into}")
            return
        if not MEL.connect_material_property(e, out, into):
            raise RuntimeError(f"could not join {e.get_class().get_name()} to {into}")
    number = lambda m, v: add(m, E.MaterialExpressionConstant, r=float(v))
    colour = lambda m, v: add(m, E.MaterialExpressionConstant3Vector, constant=T(*v, 1.))
    tint = lambda m: add(m, E.MaterialExpressionVertexColor)
    clock = lambda m: add(m, E.MaterialExpressionTime)
    uv = lambda m: add(m, E.MaterialExpressionTextureCoordinate)
    here = lambda m: add(m, E.MaterialExpressionWorldPosition)
    code = lambda m, text, kind, **into: own_code(m, text, kind, into)
    picture = lambda m, name, k: add(m, E.MaterialExpressionTextureSample, texture=EAL.load_asset(f"{KIT}/Textures/T_{name}_{k}"), sampler_type=dict(B=S.SAMPLERTYPE_COLOR, N=S.SAMPLERTYPE_NORMAL).get(k, S.SAMPLERTYPE_MASKS))
    def begin(name, model, **props):
        m = new_material("MI_" + name)
        for k, v in dict(shading_model=getattr(unreal.MaterialShadingModel, model), **props).items():
            m.set_editor_property(k, v)
        return m
    def end(m):
        sound(m)
        EAL.save_loaded_asset(m)
    alive = lambda m: add(m, E.MaterialExpressionScalarParameter, parameter_name="Alive", default_value=0., use_custom_primitive_data=True, primitive_data_index=BR.ALIVE_AT)
    def beating(m, move=None):
        """Lets what hangs in an organ beat with it. move: how it moves besides. put_down says which pieces are organs."""
        beat = code(m, BR.sums("ORGAN_MOVE"), 3, P=here(m), A=add(m, E.MaterialExpressionActorPositionWS), T=clock(m), ALIVE=alive(m))
        give(two(m, ADD, beat, move) if move else beat, "", P.MP_WORLD_POSITION_OFFSET)
    def tighten(m):
        """Fills out with each breath, and draws in, in slow waves. How far is in the alpha."""
        wave = code(m, filled(CLENCHED, APART=CL.CLENCH[2], EVERY=CL.CLENCH[1], SHARP=CL.CLENCH[3]), 1, P=here(m), T=clock(m))
        breath = code(m, BR.sums("FILLED"), 1, P=here(m), T=clock(m))
        by = two(m, MUL, two(m, ADD, two(m, MUL, two(m, SUB, CL.REST_AT, wave), CL.CLENCH[0]), two(m, MUL, breath, BR.WALL)), tint(m), ob="A")
        beating(m, two(m, MUL, add(m, E.MaterialExpressionVertexNormalWS), by))

    def flesh(folds):
        """Wet and opaque, with light getting a little way into it. folds: whether its cords and hollows are really there, or only drawn on."""
        m = begin("BlightFlesh", "MSM_SUBSURFACE", enable_tessellation=folds, use_material_attributes=folds)
        good = fleshy(m)
        gather[0] = add(m, E.MaterialExpressionMakeMaterialAttributes) if folds else None
        base = code(m, BR.FLUSHED, 3, C=two(m, MUL, picture(m, "Growth", "B"), tint(m), "RGB"), F=code(m, BR.sums("FILLED"), 1, P=here(m), T=clock(m)))
        give(base, "", P.MP_BASE_COLOR)
        give(code(m, BR.DENT, 3, N=picture(m, "Growth", "N")), "", P.MP_NORMAL)
        give(code(m, BR.DULL % BR.WET["Growth"], 1, K=picture(m, "Growth", "R")), "", P.MP_ROUGHNESS)
        give(number(m, BR.GLINT), "", P.MP_SPECULAR)
        if not good:
            give(two(m, MUL, base, colour(m, (1.6, .55, .40))), "", P.MP_SUBSURFACE_COLOR)
        give(code(m, BR.SHOWS, 1, D=code(m, "return 1. - smoothstep(.05, .20, C.r);", 1, C=tint(m))), "", P.MP_OPACITY)   # (what is tinted nearly black)
        tighten(m)
        if folds:
            s = unreal.DisplacementScaling()
            s.set_editor_property("magnitude", CL.FOLD)
            s.set_editor_property("center", .5)
            m.set_editor_property("displacement_scaling", s)
            give(code(m, "return lerp(.5, H, saturate(A * 1.5));", 1, H=code(m, "return K.r;", 1, K=picture(m, "Growth", "H")), A=code(m, "return C.a;", 1, C=whole(m))), "", "Displacement")
            box, gather[0] = gather[0], None
            give(box, "", P.MP_MATERIAL_ATTRIBUTES)
        end(m)
    def whole(m):
        """All four parts of a corner's colour. The box's first way out leaves the alpha behind."""
        v, e = tint(m), add(m, E.MaterialExpressionAppendVector)
        join(v, "", e, "A")
        join(v, "A", e, "B")
        return e
    def flesh_or_flat():
        try:
            flesh(True)
        except Exception:                                              # an Unreal, or a graphics card, that can't
            unreal.log_warning("Kit: the corruption's folds are drawn on, not real: " + traceback.format_exc())
            gather[0] = None
            flesh(False)

    def skin():
        """Thin skin across hollows and windows. Light behind it comes through. The see-through part is done with fine grain rather than real glass, which Nanite can't draw and which costs far more."""
        m = begin("BlightSkin", "MSM_TWO_SIDED_FOLIAGE", two_sided=True, blend_mode=unreal.BlendMode.BLEND_MASKED, opacity_mask_clip_value=.5)
        base = two(m, MUL, picture(m, "Growth", "B"), tint(m), "RGB")
        give(base, "", P.MP_BASE_COLOR)
        give(picture(m, "SacSkin", "N"), "RGB", P.MP_NORMAL)
        give(code(m, BR.DULL % BR.WET["SacSkin"], 1, K=picture(m, "SacSkin", "R")), "", P.MP_ROUGHNESS)
        give(code(m, BR.THROUGH_SKIN, 3, K=picture(m, "SacSkin", "R"), C=base), "", P.MP_SUBSURFACE_COLOR)
        thick = two(m, ADD, picture(m, "SacSkin", "R"), .58, "R")
        grain = code(m, "return saturate(.5 + A - frac(52.9829189 * frac(dot(Parameters.SvPosition.xy + 5.588238 * View.StateFrameIndexMod8, float2(.06711056, .00583715)))));", 1, A=thick)
        give(grain, "", P.MP_OPACITY_MASK)
        tighten(m)
        end(m)

    def vein():
        """Light running along inside a vein. How brightly it is lit is in the alpha; most have none."""
        m = begin("BlightVein", "MSM_DEFAULT_LIT")
        steady(m, moves=True, glints=True)
        run = code(m, filled(RUNNING, APART=CL.RUN[0], SPEED=CL.RUN[1], SHARP=CL.RUN[2], REST=CL.RUN[3]), 1, U=uv(m), T=clock(m))
        give(two(m, MUL, tint(m), .22), "", P.MP_BASE_COLOR)
        give(number(m, .18), "", P.MP_ROUGHNESS)
        give(two(m, MUL, tint(m), two(m, MUL, two(m, MUL, run, tint(m), ob="A"), CL.RUN[4])), "", P.MP_EMISSIVE_COLOR)
        beating(m, two(m, MUL, add(m, E.MaterialExpressionVertexNormalWS), two(m, MUL, two(m, MUL, run, tint(m), ob="A"), BR.SWELL)))   # it swells as the light goes by
        end(m)

    def mucus():
        """Slime: wet, cloudy, and stretching slowly under its own weight before it draws back."""
        m = begin("BlightMucus", "MSM_SUBSURFACE")
        steady(m, glints=True)
        give(two(m, MUL, tint(m), .55), "", P.MP_BASE_COLOR)
        give(two(m, MUL, tint(m), .8), "", P.MP_SUBSURFACE_COLOR)
        give(number(m, .25), "", P.MP_OPACITY)
        give(number(m, .05), "", P.MP_ROUGHNESS)
        beating(m, code(m, "return float3(0., 0., -LONG * A * (.5 + .5 * sin(6.2831853 * T / EVERY + P.x * .031 + P.y * .023)));".replace("LONG", str(CL.HANG[0])).replace("EVERY", str(CL.HANG[1])), 3, A=code(m, "return C.a;", 1, C=whole(m)), T=clock(m), P=here(m)))
        end(m)

    def organ():
        """What an organ lets through of the light inside it. put_down gives it to the "Organ" lamps, and it falls on everything round them as slow moving shadows. It needs no shadow map."""
        m = new_material("MI_OrganLight")
        m.set_editor_property("used_with_nanite", False)
        m.set_editor_property("material_domain", unreal.MaterialDomain.MD_LIGHT_FUNCTION)
        m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
        give(code(m, THROUGH, 1, D=add(m, E.MaterialExpressionLightVector), T=clock(m)), "", P.MP_EMISSIVE_COLOR)
        end(m)
    attempt("The corruption's flesh", flesh_or_flat)
    attempt("The corruption's skin", skin)
    attempt("The light in the corruption", vein)
    attempt("The corruption's slime", mucus)
    attempt("The organs' shadows", organ)


def broken_materials():
    """Glass with holes in it, for windows that have been shot (panes.py). Break0 and so on say where each hole is, as the piece itself measures it,
    and how far it reaches. T_Shard_R: how far each splinter stops short of that in red, and the cracks between them in green."""
    P, E, S = unreal.MaterialProperty, unreal, unreal.MaterialSamplerType
    def broken(name, clear, deep=True):
        m, at = new_material("MI_%s_Broken" % name), [0]
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT if clear else unreal.BlendMode.BLEND_MASKED)
        if clear:
            m.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
            m.set_editor_property("two_sided", True)
        def add(cls, **props):
            at[0] += 1
            e = MEL.create_material_expression(m, cls, -2600 + 220 * (at[0] % 11), 160 * (at[0] // 11))
            for k, v in props.items():
                e.set_editor_property(k, v)
            return e
        def two(cls, a, b, oa="", ob=""):
            e = add(cls)
            for q, out, into in ((a, oa, "A"), (b, ob, "B")):
                join(add(E.MaterialExpressionConstant, r=float(q)) if isinstance(q, (int, float)) else q, out, e, into)
            return e
        def one(cls, a, **props):
            e = add(cls, **props)
            join(a, "", e, "")
            return e
        MUL, ADD, SUB, LOW, SAT = E.MaterialExpressionMultiply, E.MaterialExpressionAdd, E.MaterialExpressionSubtract, E.MaterialExpressionMin, E.MaterialExpressionSaturate
        picture = lambda n, s: add(E.MaterialExpressionTextureSample, texture=EAL.load_asset(f"{KIT}/Textures/{n}"), sampler_type=s)
        space = unreal.MaterialPositionTransformSource
        here = one(E.MaterialExpressionTransformPosition, add(E.MaterialExpressionWorldPosition), transform_source_type=space.TRANSFORMPOSSOURCE_WORLD, transform_type=space.TRANSFORMPOSSOURCE_LOCAL)
        left = None                                                    # how far it is to the nearest hole, cm; less than nothing is in it
        for i in range(panes.HOLES):
            hole = add(E.MaterialExpressionVectorParameter, parameter_name="Break%d" % i, default_value=unreal.LinearColor(0, 0, 0, -100000.))
            d = two(SUB, two(E.MaterialExpressionDistance, here, hole), hole, ob="A")
            if name == panes.BARS:                                     # only what is right up against the glass
                off = two(E.MaterialExpressionDotProduct, two(SUB, here, hole), add(E.MaterialExpressionVectorParameter, parameter_name="Face%d" % i, default_value=unreal.LinearColor(1, 0, 0, 0)))
                d = two(E.MaterialExpressionMax, d, two(MUL, two(SUB, one(E.MaterialExpressionAbs, off), panes.NEAR), 100.))
            left = d if left is None else two(LOW, left, d)
        shard = picture("T_Shard_R", S.SAMPLERTYPE_MASKS)
        join(add(E.MaterialExpressionTextureCoordinate, u_tiling=2., v_tiling=2.), "", shard, "")
        left = two(ADD, left, two(MUL, shard, panes.RAGGED, "R"))
        there = one(SAT, left)
        cracks = two(MUL, shard, one(SAT, two(SUB, 1., two(MUL, left, 1. / panes.CRACKS))), "G")
        line = one(SAT, two(ADD, cracks, one(SAT, two(SUB, 1., two(MUL, left, 1. / 1.4)))))
        if name == "Room":                                             # nothing is cut away: what you see through the hole is the room, without the glass that shone in front of it
            m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_OPAQUE)
            MEL.connect_material_property(add(E.MaterialExpressionConstant, r=.02), "", P.MP_BASE_COLOR)
            MEL.connect_material_property(two(SUB, 1., two(MUL, there, .88)), "", P.MP_ROUGHNESS)
            MEL.connect_material_property(two(ADD, room_light(m, deep), two(MUL, line, .25)), "", P.MP_EMISSIVE_COLOR)
            sound(m)
            EAL.save_loaded_asset(m)
            return
        look = picture("T_%s_B" % ("Glass" if clear else name), S.SAMPLERTYPE_COLOR)
        if clear:
            MEL.connect_material_property(two(ADD, look, two(MUL, line, .30)), "", P.MP_BASE_COLOR)
            MEL.connect_material_property(add(E.MaterialExpressionConstant, r=.15), "", P.MP_ROUGHNESS)
            dirt = add(E.MaterialExpressionClamp, min_default=.1, max_default=.65)
            join(two(MUL, look, 6., "G"), "", dirt, "")
            MEL.connect_material_property(two(MUL, one(SAT, two(ADD, dirt, two(MUL, line, .5))), there), "", P.MP_OPACITY)
        else:
            base = two(MUL, look, add(E.MaterialExpressionVertexColor))
            MEL.connect_material_property(two(ADD, base, two(MUL, line, 0. if name == panes.BARS else .12)), "", P.MP_BASE_COLOR)
            MEL.connect_material_property(picture("T_%s_N" % name, S.SAMPLERTYPE_NORMAL), "RGB", P.MP_NORMAL)
            MEL.connect_material_property(picture("T_%s_R" % name, S.SAMPLERTYPE_MASKS), "R", P.MP_ROUGHNESS)
            if TEXTURED[name][0]:
                MEL.connect_material_property(add(E.MaterialExpressionConstant, r=TEXTURED[name][0]), "", P.MP_METALLIC)
            if TEXTURED[name][1]:
                MEL.connect_material_property(two(MUL, base, TEXTURED[name][1]), "", P.MP_EMISSIVE_COLOR)
            MEL.connect_material_property(there, "", P.MP_OPACITY_MASK)
        MEL.recompile_material(m)
        EAL.save_loaded_asset(m)
    for n in panes.GLASS + (panes.BARS,):
        wrong = len(WRONG)
        attempt("Broken glass: " + n, broken, n, n == "Pane")
        if n == "Room" and len(WRONG) > wrong:                         # as flat as the whole ones are then
            attempt("Broken glass, plain: " + n, broken, n, False, False)


def impact_materials():
    """What bullets do to things (impacts.py). MI_FxBurst: a handful of specks that throw themselves out of a surface. MI_Mark_Stone_0 and so on: the marks, each a piece of one of two pictures."""
    P, E, S, T = unreal.MaterialProperty, unreal, unreal.MaterialSamplerType, unreal.LinearColor
    def add(m, cls, x, y, **props):
        e = MEL.create_material_expression(m, cls, x, y)
        for k, v in props.items():
            e.set_editor_property(k, v)
        return e
    def number(m, name, value, y):
        return add(m, E.MaterialExpressionScalarParameter, -1300, y, parameter_name=name, default_value=float(value))
    def burst():
        m = new_material("MI_FxBurst")
        for k, v in dict(used_with_nanite=False, two_sided=True, tangent_space_normal=False).items():
            m.set_editor_property(k, v)
        start = impacts.told("Stone", 0.)
        into = {n: number(m, n, start[n], 90 * i) for i, n in enumerate(impacts.TOLD) if n != "Glow"}
        uv = add(m, E.MaterialExpressionTextureCoordinate, -1300, -200)
        colour = lambda n, v, y: add(m, E.MaterialExpressionVectorParameter, -900, y, parameter_name=n, default_value=T(*v, 1.))
        move = own_code(m, impacts.MOVE, 3, dict(into, U=uv, Face=colour("Face", (0., 0., 1.), 900)), -500, 600)
        shade = own_code(m, "return lerp(A, B, frac((floor(U.x) + 1.) * .4142));", 3, dict(U=uv, A=colour("Light", (.17, .155, .13), 0), B=colour("Dark", (.07, .062, .052), 200)), -500, 0)
        turned = own_code(m, "float3 h = frac((floor(U.x) + 1.) * float3(.6180, .7549, .5698)) - .5; return normalize(h * 1.4 - ResolvedView.ViewForward);", 3, dict(U=uv), -500, 300)
        shine = add(m, E.MaterialExpressionMultiply, -200, 100)
        join(shade, "", shine, "A")
        join(number(m, "Glow", start["Glow"], -400), "", shine, "B")
        for e, into_ in ((shade, P.MP_BASE_COLOR), (turned, P.MP_NORMAL), (shine, P.MP_EMISSIVE_COLOR), (add(m, E.MaterialExpressionConstant, -200, 300, r=.7), P.MP_ROUGHNESS), (move, P.MP_WORLD_POSITION_OFFSET)):
            MEL.connect_material_property(e, "", into_)
        sound(m)
        EAL.save_loaded_asset(m)
    def mark():
        m = new_material("M_Impact")
        for k, v in dict(used_with_nanite=False, material_domain=unreal.MaterialDomain.MD_DEFERRED_DECAL, blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT).items():
            m.set_editor_property(k, v)
        cell = add(m, E.MaterialExpressionVectorParameter, -1300, 0, parameter_name="Cell", default_value=T(0., 0., .25, .125))
        size = add(m, E.MaterialExpressionAppendVector, -1100, 100)
        join(cell, "B", size, "A")
        join(cell, "A", size, "B")
        where = own_code(m, "return Corner.xy + saturate(U) * Size;", 2, dict(U=add(m, E.MaterialExpressionTextureCoordinate, -1300, -200), Corner=cell, Size=size), -900, 0)
        for k, kind, out, into in (("B", S.SAMPLERTYPE_COLOR, "RGB", P.MP_BASE_COLOR), ("N", S.SAMPLERTYPE_NORMAL, "RGB", P.MP_NORMAL)):
            pic = add(m, E.MaterialExpressionTextureSampleParameter2D, -600, 0 if k == "B" else 300, parameter_name="Picture" + k, texture=EAL.load_asset(f"{KIT}/Textures/T_FxMarks_{k}"), sampler_type=kind)
            join(where, "", pic, "")
            MEL.connect_material_property(pic, out, into)
            if k == "B":
                MEL.connect_material_property(pic, "A", P.MP_OPACITY)
        MEL.connect_material_property(number(m, "Rough", .9, 500), "", P.MP_ROUGHNESS)
        MEL.connect_material_property(number(m, "Metal", 0., 600), "", P.MP_METALLIC)
        sound(m)
        EAL.save_loaded_asset(m)
        for n, k in impacts.NAMES:
            sheet, *at = impacts.CELLS[n][k]
            name = "MI_Mark_%s_%d" % (n, k)
            path = f"{KIT}/Materials/{name}"
            MADE.append(path)
            i = EAL.load_asset(path) if EAL.does_asset_exist(path) else tools.create_asset(name, KIT + "/Materials", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
            MEL.set_material_instance_parent(i, m)
            for q in "BN":
                MEL.set_material_instance_texture_parameter_value(i, "Picture" + q, EAL.load_asset(f"{KIT}/Textures/T_Fx{sheet}_{q}"))
            MEL.set_material_instance_vector_parameter_value(i, "Cell", T(*at))
            MEL.set_material_instance_scalar_parameter_value(i, "Rough", impacts.MARK[n][1])
            MEL.set_material_instance_scalar_parameter_value(i, "Metal", impacts.MARK[n][2])
            EAL.save_loaded_asset(i)
    attempt("What bullets knock out of things", burst)
    attempt("The marks bullets leave", mark)


def stain_materials():
    """Soot, rust and the marks of water (stains.py): M_Stain, and an MI_Stain_ for each piece of its picture."""
    E, P = unreal, unreal.MaterialProperty
    def add(m, cls, x, y, **props):
        e = MEL.create_material_expression(m, cls, x, y)
        for k, v in props.items():
            e.set_editor_property(k, v)
        return e
    def join(a, out, b, into):
        if not MEL.connect_material_expressions(a, out, b, into):
            raise RuntimeError("couldn't join %s to %s" % (a.get_name(), into))
    m = new_material("M_Stain")
    for k, v in dict(used_with_nanite=False, material_domain=unreal.MaterialDomain.MD_DEFERRED_DECAL, blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT).items():
        m.set_editor_property(k, v)
    cell = add(m, E.MaterialExpressionVectorParameter, -1300, 0, parameter_name="Cell", default_value=unreal.LinearColor(0., 0., .25, .5))
    size = add(m, E.MaterialExpressionAppendVector, -1100, 100)
    join(cell, "B", size, "A")
    join(cell, "A", size, "B")
    part = add(m, E.MaterialExpressionMultiply, -900, -100)
    join(add(m, E.MaterialExpressionTextureCoordinate, -1300, -200), "", part, "A")
    join(size, "", part, "B")
    corner = add(m, E.MaterialExpressionComponentMask, -1100, 0, r=True, g=True, b=False, a=False)
    join(cell, "", corner, "")
    where = add(m, E.MaterialExpressionAdd, -750, 0)
    join(part, "", where, "A")
    join(corner, "", where, "B")
    pic = add(m, E.MaterialExpressionTextureSampleParameter2D, -600, 0, parameter_name="Picture", texture=EAL.load_asset(f"{KIT}/Textures/T_Stains_B"), sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
    join(where, "", pic, "")
    rough = add(m, E.MaterialExpressionScalarParameter, -600, 400, parameter_name="Rough", default_value=.9)
    glints = add(m, E.MaterialExpressionScalarParameter, -600, 450, parameter_name="Glint", default_value=.3)   # soot that shone would look grey, not black
    for e, out, into in ((pic, "RGB", P.MP_BASE_COLOR), (pic, "A", P.MP_OPACITY), (glints, "", P.MP_SPECULAR), (rough, "", P.MP_ROUGHNESS), (add(m, E.MaterialExpressionConstant, -600, 500, r=0.), "", P.MP_METALLIC)):
        MEL.connect_material_property(e, out, into)
    sound(m)
    EAL.save_loaded_asset(m)
    for n, (at, dull, _, glint) in stains.LOOKS.items():
        name = "MI_Stain_" + n
        path = f"{KIT}/Materials/{name}"
        MADE.append(path)
        i = EAL.load_asset(path) if EAL.does_asset_exist(path) else tools.create_asset(name, KIT + "/Materials", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(i, m)
        MEL.set_material_instance_vector_parameter_value(i, "Cell", unreal.LinearColor(*at))
        MEL.set_material_instance_scalar_parameter_value(i, "Rough", dull)
        MEL.set_material_instance_scalar_parameter_value(i, "Glint", glint)
        EAL.save_loaded_asset(i)


def screen_materials():
    """M_Hud: a picture drawn flat on the screen, over everything. M_Fx: smoke and flash."""
    P, E = unreal.MaterialProperty, unreal
    def add(m, cls, x, y, **props):
        e = MEL.create_material_expression(m, cls, x, y)
        for k, v in props.items():
            e.set_editor_property(k, v)
        return e
    number = lambda m, name, value, y: add(m, E.MaterialExpressionScalarParameter, -1300, y, parameter_name=name, default_value=value)
    picture = lambda m, name, asset, y: add(m, E.MaterialExpressionTextureSampleParameter2D, -600, y, parameter_name=name, texture=EAL.load_asset(f"{KIT}/Hud/{asset}"), sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
    def pair(m, cls, a, oa, b, ob, x, y):
        e = add(m, cls, x, y)
        join(a, oa, e, "A")
        join(b, ob, e, "B")
        return e
    MUL = E.MaterialExpressionMultiply

    h = new_material("M_Hud")
    for k, v in dict(blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, two_sided=True, disable_depth_test=True, use_translucency_vertex_fog=False,
                     translucency_pass=unreal.MaterialTranslucencyPass.MTP_AFTER_MOTION_BLUR).items():
        h.set_editor_property(k, v)
    corner = pair(h, E.MaterialExpressionAppendVector, number(h, "Left", 0., 0), "", number(h, "Top", 0., 100), "", -1100, 50)
    size = pair(h, E.MaterialExpressionAppendVector, number(h, "Wide", 1., 200), "", number(h, "High", 1., 300), "", -1100, 250)
    uv = add(h, E.MaterialExpressionTextureCoordinate, -1300, -120)
    slice_ = pair(h, E.MaterialExpressionAdd, pair(h, MUL, uv, "", size, "", -950, 100), "", corner, "", -800, 50)
    pic, mask = picture(h, "Picture", "T_Hud_Dot", 0), picture(h, "Mask", "T_Hud_White", 300)
    join(slice_, "", pic, "")
    # Divided by the exposure, so the display is equally bright in the dark and in daylight.
    MEL.connect_material_property(pair(h, E.MaterialExpressionDivide, pic, "RGB", add(h, E.MaterialExpressionEyeAdaptation, -600, 600), "", -250, 0), "", P.MP_EMISSIVE_COLOR)
    MEL.connect_material_property(pair(h, MUL, pair(h, MUL, pic, "A", mask, "R", -400, 250), "", number(h, "Faint", 1., 450), "", -250, 250), "", P.MP_OPACITY)
    MEL.recompile_material(h)

    x = new_material("M_Fx")
    for k, v in dict(blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, two_sided=True).items():
        x.set_editor_property(k, v)
    pic = picture(x, "Picture", "T_Fx_Smoke", 0)
    MEL.connect_material_property(pair(x, MUL, pic, "RGB", number(x, "Glow", .04, 300), "", -250, 0), "", P.MP_EMISSIVE_COLOR)
    MEL.connect_material_property(pair(x, MUL, pic, "A", number(x, "Strength", 1., 400), "", -250, 250), "", P.MP_OPACITY)
    MEL.recompile_material(x)

    for q in (h, x):
        EAL.save_loaded_asset(q)

    def make(name, parent, pictures, scalars=(), menu={}):
        path = f"{KIT}/Hud/{name}"
        MADE.append(path)
        i = EAL.load_asset(path) if EAL.does_asset_exist(path) else tools.create_asset(name, KIT + "/Hud", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(i, parent)
        for k, t in pictures.items():
            MEL.set_material_instance_texture_parameter_value(i, k, EAL.load_asset(f"{KIT}/Hud/{t}"))
        for k, t in menu.items():
            MEL.set_material_instance_texture_parameter_value(i, k, EAL.load_asset(f"{KIT}/Menu/{t}"))
        for k, v in dict(scalars).items():
            MEL.set_material_instance_scalar_parameter_value(i, k, v)
        EAL.save_loaded_asset(i)
    for n in sorted({c[1] for c in HL.CARDS}):
        make("MI_Hud_" + n, h, {"Picture": "T_Hud_" + n, "Mask": "T_Hud_Fade" if n == "Compass" else "T_Hud_White"})
    for n, t in (("MI_Panel", "T_Menu_Glow"), ("MI_Pointer", "T_Menu_Cursor"), ("MI_Glow", "T_Menu_Glow")):
        make(n, h, {"Mask": "T_Hud_White"}, {"Faint": .10 if n == "MI_Glow" else 1.}, menu={"Picture": t})
    make("MI_Spout", x, {"Picture": "T_Fx_Spout"}, {"Glow": .10})
    make("MI_Ripple", x, {"Picture": "T_Fx_Ripple"}, {"Glow": .07})
    make("MI_Sign", x, {"Picture": "T_Hud_Mark"}, {"Glow": 1.5})
    make("MI_Flash", x, {"Picture": "T_Fx_Flash"}, {"Glow": 40.})


def mannequins():
    """Unreal's own people. If the project hasn't got them, they are copied from the Third Person template that comes with Unreal.
    They belong to Epic, so they stay out of Git. Returns (man, woman, standing still), any of which can be None."""
    home = "/Game/Characters/Mannequins"
    names = lambda where: {a.split(".")[-1]: a for a in EAL.list_assets(where, True, False)} if EAL.does_directory_exist(where) else {}
    have = names(home)
    if not any(n.startswith("SKM_Manny") for n in have):
        templates = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.engine_dir()), "..", "Templates", "TemplateResources")
        for at, _, files in os.walk(templates):
            if any(f.startswith("SKM_Manny") and f.endswith(".uasset") for f in files) and "Mannequins" in at.replace("\\", "/").split("/"):
                root = at.replace("\\", "/").rsplit("/Mannequins", 1)[0] + "/Mannequins"
                shutil.copytree(root, os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir()), "Characters", "Mannequins"), dirs_exist_ok=True)
                unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous([home], True)
                have = names(home)
                break
    pick = lambda *wanted: next((EAL.load_asset(have[w]) for w in wanted if w in have), None)
    man, woman = pick("SKM_Manny", "SKM_Manny_Simple"), pick("SKM_Quinn", "SKM_Quinn_Simple")
    still = pick("MM_Idle", "MF_Idle", "MM_Unarmed_Idle_Ready", "MF_Unarmed_Idle_Ready", "Idle")
    if not man:  # the older grey one that is always inside the engine
        old = "/Engine/Tutorial/SubEditors/TutorialAssets/Character/"
        man, still = [EAL.load_asset(old + n) if EAL.does_asset_exist(old + n) else None for n in ("TutorialTPP", "Tutorial_Idle")]
    if not man:
        unreal.log_warning("Kit: no Unreal mannequin found, so the menu will be empty of people. Add the Third Person content pack and rebuild.")
    return man, woman or man, still


def menu(spawn, name):
    """The menu's camera, people, lights and cards, hidden until menu.py wants them."""
    at, (pitch, yaw) = ML.VIEW[name]
    def tag(a, n):
        a.set_editor_property("tags", ["KitBuilt", n, "Menu"])
        a.set_editor_property("hidden", True)
        return a
    cam = tag(spawn(unreal.CameraActor, unreal.Vector(*at), unreal.Rotator(roll=0, pitch=pitch, yaw=yaw), "Menu_Camera", "Menu"), "Camera").camera_component
    cam.set_editor_property("field_of_view", ML.SEE)
    cam.set_editor_property("constrain_aspect_ratio", False)
    man, woman, still = mannequins()
    for i, body in enumerate((man, man, woman)):
        a = tag(spawn(unreal.SkeletalMeshActor, unreal.Vector(0, 0, -3000), None, "Menu_Man%d" % i, "Menu"), "Man%d" % i)
        c = a.skeletal_mesh_component
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        ghost(c)
        who = attempt("A bought body", bodies.body, bodies.DELVERS[i])
        if who:
            bodies.dress(c, who, 1.7 * i)
            continue
        if body:
            c.set_skinned_asset_and_update(body)
        if body and still:
            c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
            c.override_animation_data(still, True, True, .9 * i, 1. - .07 * i)  # out of step with each other
    for n, candela, colour in (("Key0", ML.KEY, (255, 190, 130)), ("Key1", ML.KEY, (255, 190, 130)), ("Key2", ML.KEY, (255, 190, 130)), ("Rim", ML.RIM, (150, 185, 225))):
        c = tag(spawn(unreal.PointLight, unreal.Vector(0, 0, -3000), None, "Menu_" + n, "Menu"), n).point_light_component
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=candela, light_color=unreal.Color(r=colour[0], g=colour[1], b=colour[2], a=255), attenuation_radius=420., source_radius=18., cast_shadows=True).items():
            c.set_editor_property(k, v)
    for n, order in [("Card%d" % i, 200 + i) for i in range(ML.CARDS)] + [("CardGlow", 200 + ML.CARDS), ("CardPointer", 210 + ML.CARDS)]:
        a = tag(spawn(unreal.StaticMeshActor, unreal.Vector(0, 0, -3000), None, "Menu_" + n, "Menu"), n)
        c = a.static_mesh_component
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        c.set_static_mesh(EAL.load_asset(f"{KIT}/Meshes/SM_Hud_Card"))
        ghost(c)
        c.set_editor_property("cast_shadow", False)
        c.set_material(0, EAL.load_asset(f"{KIT}/Hud/MI_{'Glow' if n == 'CardGlow' else 'Pointer' if n == 'CardPointer' else 'Panel'}"))
        c.set_editor_property("translucency_sort_priority", order)
        a.set_actor_scale3d(unreal.Vector(SCALE, SCALE, SCALE))


def moves():
    """What Unreal's people do when they stand, walk and run: the three animations' names, or "" for any there isn't."""
    for home in ("/Game/Characters/Mannequins", "/Engine/Tutorial/SubEditors/TutorialAssets/Character"):
        have = {a.split(".")[-1]: a for a in EAL.list_assets(home, True, False)} if EAL.does_directory_exist(home) else {}
        if home.startswith("/Game") and not any(n.startswith("SKM_Manny") for n in have):
            continue
        def pick(exact, *words):
            able = sorted((n for n in have if any(w in n for w in words) and n.startswith(("MM_", "MF_", "Tutorial_")) and not any(w in n for w in ("Aim", "Pistol", "Rifle", "Jump", "Start", "Stop", "Montage", "Pose", "BS_", "Bwd", "Left", "Right"))), key=lambda n: ("Fwd" not in n, not n.startswith("MM_"), len(n)))
            for n in [n for n in exact if n in have] + able:
                a = EAL.load_asset(have[n])
                if isinstance(a, unreal.AnimSequence):
                    return have[n]
            return ""
        return pick(("MM_Idle", "MF_Idle", "MM_Unarmed_Idle_Ready", "Tutorial_Idle"), "Idle"), pick(("MM_Walk_Fwd", "MF_Unarmed_Walk_Fwd", "MM_Unarmed_Walk_Fwd", "MF_Walk_Fwd", "Tutorial_Walk_Fwd"), "Walk"), pick(("MM_Run_Fwd", "MF_Unarmed_Jog_Fwd", "MM_Unarmed_Jog_Fwd", "MF_Run_Fwd", "Tutorial_Run_Fwd"), "Jog", "Run")
    return "", "", ""


def hollowed(spawn):
    """What hunts you, parked out of sight until loop.py wants it. Unreal's own mannequin, thin, tall and wet black, until there is a proper model."""
    P, E = unreal.MaterialProperty, unreal
    m = new_material("M_Hollowed")
    m.set_editor_property("used_with_skeletal_mesh", True)
    skin = MEL.create_material_expression(m, E.MaterialExpressionConstant3Vector, -400, 0)
    skin.set_editor_property("constant", unreal.LinearColor(.045, .034, .032, 1))
    MEL.connect_material_property(skin, "", P.MP_BASE_COLOR)
    wet = MEL.create_material_expression(m, E.MaterialExpressionConstant, -400, 200)
    wet.set_editor_property("r", .3)
    MEL.connect_material_property(wet, "", P.MP_ROUGHNESS)
    def edges():                                                       # a dull red round the outline, or something this dark can't be seen at all down there
        rim = MEL.create_material_expression(m, E.MaterialExpressionFresnel, -700, 400)
        rim.set_editor_property("exponent", 3.)
        red = MEL.create_material_expression(m, E.MaterialExpressionConstant3Vector, -700, 550)
        red.set_editor_property("constant", unreal.LinearColor(.55, .05, .03, 1))
        both = MEL.create_material_expression(m, E.MaterialExpressionMultiply, -400, 450)
        MEL.connect_material_expressions(rim, "", both, "A")
        MEL.connect_material_expressions(red, "", both, "B")
        MEL.connect_material_property(both, "", P.MP_EMISSIVE_COLOR)
    attempt("The outline of what hunts you", edges)
    MEL.recompile_material(m)
    EAL.save_loaded_asset(m)
    man, _, still = mannequins()
    does = moves() if man else ("", "", "")
    for i in range(loot.BODIES + len(loot.BIG) - 1):                            # the last three and number 6 are the big ones (boss.py)
        big = 1.42 if i in loot.BIG else 1.
        look, size, form = bodies.BIG[loot.BIG.index(i)] if i in loot.BIG else (*bodies.HOLLOWED[i % len(bodies.HOLLOWED)], bodies.STANDS)
        who = attempt("A bought body", bodies.body, look)
        a = spawn(unreal.SkeletalMeshActor if who or man else unreal.StaticMeshActor, unreal.Vector(0, 0, -3000), None, "Hollowed_%d" % i, "Hollowed")
        shape = [] if not who else ["shape:" + form]   # the real ones stoop, so their heads aren't where the stand-in's is
        a.set_editor_property("tags", ["KitBuilt", "Hollowed%d" % i, "Hollowed"] + (bodies.tags(who) if who else [d or "none" for d in does] + ["none"] * 4) + shape + (bodies.climbs(who) + bodies.own(who) if who else []))   # idle, walk, run, strike, roar, die, search: loop.py reads the names of the animations from here
        a.set_editor_property("hidden", True)
        c = a.skeletal_mesh_component if who or man else a.static_mesh_component
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        ghost(c)
        if who:
            bodies.dress(c, who, .55 * i)
            a.set_actor_scale3d(unreal.Vector(size, size, size))
        elif man:
            c.set_skinned_asset_and_update(man)
            c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
            if still:
                c.override_animation_data(still, True, True, .7 * i, 1.)
            for k in range(c.get_num_materials()):
                c.set_material(k, m)
            a.set_actor_scale3d(unreal.Vector(.88 * big, .88 * big, 1.07 * big))
        else:
            c.set_static_mesh(EAL.load_asset("/Engine/BasicShapes/Cylinder"))
            c.set_material(0, m)
            a.set_actor_scale3d(unreal.Vector(.42 * big, .42 * big, 1.8 * big))


def colours(spawn, side, at):
    """A lamp in a faction's colour over whoever speaks for them, and the cloth they wear, which is returned."""
    linear = [(v / 255.) ** 2.2 for v in side.colour]
    m = new_material("M_" + side.name.split()[-1])
    m.set_editor_property("used_with_skeletal_mesh", True)
    dye = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    dye.set_editor_property("constant", unreal.LinearColor(*[.03 + .20 * v for v in linear], 1))   # worn, not new
    MEL.connect_material_property(dye, "", unreal.MaterialProperty.MP_BASE_COLOR)
    rough = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200)
    rough.set_editor_property("r", .85)
    MEL.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.recompile_material(m)
    EAL.save_loaded_asset(m)
    c = spawn(unreal.PointLight, at + unreal.Vector(0, 0, 290), None, side.name + "'s lamp", "People").point_light_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    r, g, b = side.colour
    for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=7., light_color=unreal.Color(r=r, g=g, b=b, a=255), attenuation_radius=520., source_radius=8., cast_shadows=False).items():
        c.set_editor_property(k, v)
    return m


def people(spawn):
    """The ones in the square who want things fetched. Unreal's mannequins if their own bodies are missing."""
    man, woman, still = mannequins()
    for i, (name, (x, y, z), body) in enumerate(quests.PEOPLE):
        at = unreal.Vector(x * 100, y * 100, z * 100)
        side = factions.ALL[factions.IDS[i - quests.FACTIONS]] if i >= quests.FACTIONS else None
        cloth = side and attempt("The colours of " + side.name, colours, spawn, side, at)
        s = spawn(unreal.StaticMeshActor, at + unreal.Vector(0, 0, 225), None, name + "'s mark", "People")   # red, over their head while they have something to say
        s.set_editor_property("tags", ["KitBuilt", "Sign%d" % i, "Signs"])
        c = s.static_mesh_component
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        c.set_static_mesh(EAL.load_asset(f"{KIT}/Meshes/SM_Hud_Card"))
        ghost(c)
        c.set_editor_property("cast_shadow", False)
        c.set_material(0, EAL.load_asset(f"{KIT}/Hud/MI_Sign"))
        s.set_actor_scale3d(unreal.Vector(SCALE, .34 * SCALE, .34 * SCALE))
        who = attempt("A bought body", bodies.body, bodies.FOLK.get(name, ""))
        solid(spawn, at, name)
        if not man and not who:                                        # no mannequins in this copy of Unreal: a post is better than nobody
            a = spawn(unreal.StaticMeshActor, at + unreal.Vector(0, 0, 88), None, name, "People")
            a.set_editor_property("tags", ["KitBuilt", "Person%d" % i, "People", "Post"])
            c = a.static_mesh_component
            c.set_mobility(unreal.ComponentMobility.MOVABLE)
            c.set_static_mesh(EAL.load_asset("/Engine/BasicShapes/Cylinder"))
            ghost(c)
            a.set_actor_scale3d(unreal.Vector(.45, .45, 1.75))
            continue
        a = spawn(unreal.SkeletalMeshActor, at, unreal.Rotator(roll=0, pitch=0, yaw=(50 * i) % 360), name, "People")
        a.set_editor_property("tags", ["KitBuilt", "Person%d" % i, "People"])
        c = a.skeletal_mesh_component
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        ghost(c)
        attempt("Standing still out of sight", crowd.thrifty, c, unreal)
        if who:
            bodies.dress(c, who, 1.3 * i)
            continue
        c.set_skinned_asset_and_update(woman if body else man)
        for k in range(c.get_num_materials()) if cloth else ():
            c.set_material(k, cloth)
        if still:
            c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
            c.override_animation_data(still, True, True, .8 * i, .92 + .04 * i)


def mystic(spawn):
    """Zerrin, who teaches perks (perks.py), under a violet lamp of their own. A stand-in until there is an SK_Mystic in Art/Models."""
    man, woman, still = mannequins()
    at = unreal.Vector(*(q * 100 for q in quests.MYSTIC))
    s = spawn(unreal.StaticMeshActor, at + unreal.Vector(0, 0, 225), None, "Zerrin's mark", "People")   # red, over their head while somebody has points to spend
    s.set_editor_property("tags", ["KitBuilt", "MysticSign", "Mystic"])
    c = s.static_mesh_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_static_mesh(EAL.load_asset(f"{KIT}/Meshes/SM_Hud_Card"))
    ghost(c)
    c.set_editor_property("cast_shadow", False)
    c.set_material(0, EAL.load_asset(f"{KIT}/Hud/MI_Sign"))
    s.set_actor_scale3d(unreal.Vector(SCALE, .34 * SCALE, .34 * SCALE))
    solid(spawn, at, "Zerrin")
    c = spawn(unreal.PointLight, at + unreal.Vector(-70, -60, 230), None, "Zerrin's lamp", "People").point_light_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=9., light_color=unreal.Color(r=120, g=110, b=255, a=255), attenuation_radius=460., source_radius=12., cast_shadows=False).items():
        c.set_editor_property(k, v)
    who = attempt("A bought body", bodies.body, "Mystic") or attempt("A bought body", bodies.body, "Lady0b")
    if not who and not woman:
        return
    a = spawn(unreal.SkeletalMeshActor, at, unreal.Rotator(roll=0, pitch=0, yaw=90.), "Zerrin", "People")   # facing the middle of the square
    a.set_editor_property("tags", ["KitBuilt", "Zerrin", "Mystic", "Keepers"])
    c = a.skeletal_mesh_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    ghost(c)
    attempt("Standing still out of sight", crowd.thrifty, c, unreal)
    if who:
        bodies.dress(c, who, 4.1)
        return
    c.set_skinned_asset_and_update(woman)
    if still:
        c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        c.override_animation_data(still, True, True, 2.3, .85)


def solid(spawn, at, name):
    """Something to bump into where somebody stands: a body with a skeleton has nothing solid of its own. Never drawn. Shots fly on, as they do past everyone up here."""
    a = spawn(unreal.StaticMeshActor, at + unreal.Vector(0, 0, 90), None, name + ", solid", "People")
    c = a.static_mesh_component
    c.set_static_mesh(EAL.load_asset("/Engine/BasicShapes/Cylinder"))
    c.set_editor_property("visible", False)
    c.set_editor_property("cast_shadow", False)
    own_collision(c)
    c.set_collision_response_to_channel(unreal.CollisionChannel.ECC_VISIBILITY, unreal.CollisionResponseType.ECR_IGNORE)
    a.set_actor_scale3d(unreal.Vector(.46, .46, 1.8))


def women(spawn):
    """One behind each shop's counter, and three who stand talking in the square with their heads turned to each other."""
    x, y, z = bodies.RING
    ring = [(look, (x + bodies.ACROSS * math.cos(math.radians(way)), y + bodies.ACROSS * math.sin(math.radians(way)), z), way + 90.) for look, way in bodies.TALKING]   # each faces the middle: a body's front is its own +Y
    for i, (name, look, at, yaw, kind, all_) in enumerate([(n, q, at, yaw, "Keeper", "Keepers") for n, q, at, yaw in bodies.KEEPERS] + [("Talking " + q, q, at, yaw, "Chat", "Chatters") for q, at, yaw in ring]):
        who = attempt("A bought body", bodies.body, look)
        if not who:
            continue
        at = unreal.Vector(*(q * 100 for q in at))
        a = spawn(unreal.SkeletalMeshActor, at, unreal.Rotator(roll=0, pitch=0, yaw=yaw), name, "People")
        a.set_editor_property("tags", ["KitBuilt", "%s%d" % (kind, i % 3), all_])
        c = a.skeletal_mesh_component
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        ghost(c)
        bodies.dress(c, who, 1.7 * i)
        attempt("Standing still out of sight", crowd.thrifty, c, unreal)
        solid(spawn, at, name)


def targets(spawn):
    """The figures in the shooting gallery. gallery.py knocks them down and stands them up."""
    for i, (far, y, _) in enumerate(gallery.FIGURES):
        a = spawn(unreal.StaticMeshActor, unreal.Vector((gallery.LINE - far) * 100, y * 100, gallery.FLOOR * 100), unreal.Rotator(roll=0., pitch=0., yaw=-90.), "Target %d m" % far, "Gallery")
        a.set_editor_property("tags", ["KitBuilt", "Target%d" % i, "Targets"])
        c = a.static_mesh_component
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        c.set_static_mesh(EAL.load_asset(f"{KIT}/Meshes/SM_Range_Figure"))
        ghost(c)
        a.set_actor_scale3d(unreal.Vector(SCALE, SCALE, SCALE))


def rifled():
    """How Unreal's people run with a rifle up: ({left, right, fwd, die: path}, whether those hold a gun). Epic has renamed these between versions, so they are looked for by the words in them."""
    home = "/Game/Characters/Mannequins"
    have = {a.split(".")[-1]: a for a in EAL.list_assets(home, True, False)} if EAL.does_directory_exist(home) else {}
    def pick(*words, no=()):
        able = [n for n in have if all(any(w in n for w in q.split("|")) for q in words) and not any(w in n for w in ("Start", "Stop", "Pivot", "Montage", "BS_", "AO_", "ABP_", "Additive", "Crouch", "Pistol") + no)]
        return next((have[n] for n in sorted(able, key=lambda n: ("Jog" not in n, not n.startswith("MF_"), len(n), n)) if isinstance(EAL.load_asset(have[n]), unreal.AnimSequence)), None)
    got = {"left": pick("Rifle", "Jog|Run|Walk", "Left", no=("Fwd", "Bwd", "Right")), "right": pick("Rifle", "Jog|Run|Walk", "Right", no=("Fwd", "Bwd", "Left")), "fwd": pick("Rifle", "Jog|Run|Walk", "Fwd", no=("Left", "Right")), "die": pick("Death", "Back|Front") or pick("Death")}
    armed = bool(got["left"] and got["right"] or got["fwd"])
    if not armed:
        got["fwd"] = moves()[2] or None
    return {k: v for k, v in got.items() if v}, armed


def runner(spawn):
    """The Delver at the back of the shooting gallery, gun up. gallery.py runs him from side to side."""
    man, _, _ = mannequins()
    if not man:
        raise RuntimeError("There is no Unreal mannequin for him.")
    does, armed = rifled()
    at = unreal.Vector((gallery.LINE - gallery.BACK) * 100, gallery.MIDDLE * 100, gallery.FLOOR * 100)
    a = spawn(unreal.SkeletalMeshActor, at, unreal.Rotator(roll=0., pitch=0., yaw=-90.), "Delver target", "Gallery")
    a.set_editor_property("tags", ["KitBuilt", "Delver", "RangeDelver"] + ["%s=%s" % q for q in does.items()] + (["armed"] if armed else []))
    c = a.skeletal_mesh_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    ghost(c)
    crowd.thrifty(c, unreal)
    c.set_skinned_asset_and_update(man)
    first = does.get("left") or does.get("fwd")
    if first:
        c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        c.override_animation_data(EAL.load_asset(first), True, True, 0., 1.)
    unreal.log("Kit: the Delver in the gallery moves by " + (", ".join(does.values()) or "nothing"))
    a = spawn(unreal.StaticMeshActor, at, None, "Delver target's rifle", "Gallery")
    a.set_editor_property("tags", ["KitBuilt", "DelverGun", "RangeDelverGun"])
    c = a.static_mesh_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_static_mesh(EAL.load_asset(f"{KIT}/Meshes/SM_Gun_Rifle"))
    ghost(c)
    a.set_actor_scale3d(unreal.Vector(SCALE, SCALE, SCALE))


def shown(spawn):
    """The outfitter's windows, each with a small lamp over it."""
    some = False
    for name, at in bodies.SHOWN:
        mesh = bodies.asset("SM_" + name) if "SM_%s.fbx" % name in bodies.files() else None
        if mesh:
            some = True
            a = spawn(unreal.StaticMeshActor, unreal.Vector(*(q * 100 for q in at)), None, name, "Outfitter")
            a.static_mesh_component.set_static_mesh(mesh)
    for at in bodies.LAMPS if some else ():
        a = spawn(unreal.PointLight, unreal.Vector(*(q * 100 for q in at)), None, "Window lamp", "Outfitter")
        c = a.point_light_component
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=9., light_color=unreal.Color(r=255, g=186, b=110, a=255), attenuation_radius=420., source_radius=5., cast_shadows=False).items():
            c.set_editor_property(k, v)


def asked(spawn):
    """The things they want, parked out of sight until loop.py puts them somewhere."""
    for i, q in enumerate(quests.QUESTS):
        a = spawn(unreal.StaticMeshActor, unreal.Vector(0, 0, -3000), None, "Quest_" + q.thing, "Quests")
        a.set_editor_property("tags", ["KitBuilt", "Quest%d" % i, "Quest"])
        a.set_editor_property("hidden", True)
        c = a.static_mesh_component
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        c.set_static_mesh(EAL.load_asset(f"{KIT}/Meshes/SM_{q.model}"))
        ghost(c)
        a.set_actor_scale3d(unreal.Vector(*[q.size * SCALE] * 3))
        if q.trail:                                                    # pages somebody missing left behind them
            b = spawn(unreal.StaticMeshActor, unreal.Vector(0, 0, -3000), None, "Clue_" + q.thing, "Quests")
            b.set_editor_property("tags", ["KitBuilt", "Clue%d" % i, "Clue"])
            b.set_editor_property("hidden", True)
            b.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)
            b.static_mesh_component.set_static_mesh(EAL.load_asset(f"{KIT}/Meshes/SM_Papers"))
            ghost(b.static_mesh_component)
            b.set_actor_scale3d(unreal.Vector(*[.3 * SCALE] * 3))


def about(spawn):
    """The things that are somewhere else every trip, parked out of sight until loose.py puts them about."""
    for name, many in loose.MODELS:
        mesh = (bodies.asset("SM_" + name) if "SM_%s.fbx" % name in bodies.files() else None) or EAL.load_asset(f"{KIT}/Meshes/SM_{'Corpse' if name.startswith('Bones_') else name}")   # (the old corpse stands in for the skeletons)
        for i in range(many):
            a = spawn(unreal.StaticMeshActor, unreal.Vector(0, 0, -3000), None, "Loose_%s_%d" % (name, i), "Loose")
            a.set_editor_property("tags", ["KitBuilt", "%s_%d" % (name, i), "Loose"])
            a.set_editor_property("hidden", True)
            c = a.static_mesh_component
            c.set_mobility(unreal.ComponentMobility.MOVABLE)
            c.set_static_mesh(mesh)
            if name not in loose.SOLID:
                ghost(c)
            a.set_actor_scale3d(unreal.Vector(SCALE, SCALE, SCALE))


def railway(spawn):
    """The train out, parked out of sight until somebody calls it. train.py moves it."""
    def part(cls, name, label):
        a = spawn(cls, unreal.Vector(0, 0, -3000), None, label, "Train")
        a.set_editor_property("tags", ["KitBuilt", "Train_" + name, "Train"])
        a.set_editor_property("hidden", True)
        return a
    def model(name, mesh, size=1.):
        a = part(unreal.StaticMeshActor, name, mesh)
        c = a.static_mesh_component
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        c.set_static_mesh(EAL.load_asset(f"{KIT}/Meshes/SM_{mesh}"))
        a.set_actor_scale3d(unreal.Vector(*[size * SCALE] * 3))
        return c
    for i, (mesh, _) in enumerate(train.Line().cars):
        model("Car%d" % i, mesh)
    for i, (mesh, _, _, size) in enumerate(train.SMOKE):
        if not any(w.startswith("Smoke: ") for w in WRONG):
            c = model("Smoke%d" % i, mesh, size)
            attempt("The train's steam", own_puffs, c, i * .37, size)
            ghost(c)
            c.set_editor_property("cast_shadow", False)
    for name, _, _, candela, (r, g, b), reach, shadows in train.LAMPS:
        c = part(unreal.PointLight, name, "Train " + name).point_light_component
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=candela, light_color=unreal.Color(r=r, g=g, b=b, a=255), attenuation_radius=reach, source_radius=6., cast_shadows=shadows).items():
            c.set_editor_property(k, v)


def cages(spawn):
    """The lifts' cages, put away out of sight until somebody rings. lifts.py moves them."""
    for name, (mesh, _, _, _, candela, (r, g, b)) in lifts.CARS.items():
        for cls, what in ((unreal.StaticMeshActor, "Car"), (unreal.PointLight, "Lamp")):
            a = spawn(cls, unreal.Vector(0, 0, -3000), None, "Lift %s %s" % (name, what.lower()), "Lifts")
            a.set_editor_property("tags", ["KitBuilt", "Lift_%s_%s" % (name, what), "Lift"])
            a.set_editor_property("hidden", True)
            c = a.static_mesh_component if what == "Car" else a.point_light_component
            c.set_mobility(unreal.ComponentMobility.MOVABLE)
            if what == "Car":
                c.set_static_mesh(EAL.load_asset(f"{KIT}/Meshes/SM_{mesh}"))
                a.set_actor_scale3d(unreal.Vector(SCALE, SCALE, SCALE))
                continue
            for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=candela, light_color=unreal.Color(r=r, g=g, b=b, a=255), attenuation_radius=1400., source_radius=5., cast_shadows=True).items():
                c.set_editor_property(k, v)


def hearing():
    """How a sound out in the world fades with distance and comes from the right side."""
    path = f"{KIT}/Sounds/ATT_Near"
    MADE.append(path)
    a = EAL.load_asset(path) if EAL.does_asset_exist(path) else tools.create_asset("ATT_Near", KIT + "/Sounds", unreal.SoundAttenuation, unreal.SoundAttenuationFactory())
    s = a.get_editor_property("attenuation")
    s.set_editor_property("falloff_distance", 3200.)
    s.set_editor_property("attenuation_shape_extents", unreal.Vector(250., 0., 0.))
    a.set_editor_property("attenuation", s)
    EAL.save_loaded_asset(a)


def held(spawn):
    """Everything you hold or see on the screen, parked out of sight under the map until you press Play (see held.py)."""
    def tag(a, name):
        a.set_editor_property("tags", ["KitBuilt", name, "Held"])  # held.py reads the name from the middle one
        a.set_editor_property("hidden", True)
        return a
    away = unreal.Vector(0, 0, -3000)
    def model(name, mesh, material=None, order=0, shadow=True):
        a = tag(spawn(unreal.StaticMeshActor, away, None, "Held_" + name, "Held"), name)
        c = a.static_mesh_component
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        c.set_static_mesh(EAL.load_asset(f"{KIT}/Meshes/SM_{mesh}"))
        ghost(c)
        c.set_editor_property("cast_shadow", shadow)
        a.set_actor_scale3d(unreal.Vector(SCALE, SCALE, SCALE))
        if material:
            c.set_material(0, EAL.load_asset(f"{KIT}/{'Materials' if material == 'MI_Puff' else 'Hud'}/{material}"))
            c.set_editor_property("translucency_sort_priority", order)
        return a
    for n, mesh in guns.meshes().items():
        attempt("The gun part " + n, model, n, mesh)
    for i in range(6):
        attempt("A spear", model, "Stuck%d" % i, "Harpoon_Spear")
    for c in HL.CARDS:
        attempt("The display's " + c[0], model, "Hud_" + c[0], "Hud_Card", "MI_Hud_" + c[1], 100 + c[5], False)
    puff = lambda n: model(n, "Hud_Card", "MI_Puff", 1, False)
    for i in range(6):
        attempt("Gunsmoke", puff, "Haze%d" % i)
    model("Flash", "Hud_Card", "MI_Flash", 2, False).set_actor_scale3d(unreal.Vector(SCALE, .42 * SCALE, .42 * SCALE))
    def crisp():
        """The lantern is so near your hands that the small shadows, fingers on the gun and the sights on the barrel, are lost. These are found on the screen instead."""
        c = lights["Lamp"]
        c.set_editor_property("contact_shadow_length", 9.)
        c.set_editor_property("contact_shadow_length_in_ws", True)     # cm
    lights = {}
    def lamp(name, candela, colour, reach, shadows):
        c = lights[name] = tag(spawn(unreal.PointLight, away, None, "Held_" + name, "Held"), name).point_light_component
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=candela, light_color=unreal.Color(r=colour[0], g=colour[1], b=colour[2], a=255), attenuation_radius=reach, source_radius=5., cast_shadows=shadows).items():
            c.set_editor_property(k, v)
    for q in (("Lamp", 7., (255, 168, 92), 1700., True), ("FlashLight", 220., (255, 176, 104), 2600., False)):
        attempt("The light " + q[0], lamp, *q)
    attempt("Fine shadows on the gun", crisp)
    for i in range(10):
        puff("Dust%d" % i)
    for i in range(12):
        attempt("A splash", model, "Spout%d" % i, "Hud_Card", "MI_Spout", 2, False)
        attempt("A ripple", model, "Ripple%d" % i, "Hud_Card", "MI_Ripple", 1, False)
    def shard(i):
        model("Shard%d" % i, "Shard_" + "ABC"[i % 3], None, 0, False).static_mesh_component.set_material(0, EAL.load_asset(f"{KIT}/Materials/MI_Shard"))
    for i in range(panes.SHARDS):
        attempt("A piece of glass", shard, i)


def yours(spawn):
    """Your own body, for when you look down, and its shadow (see yourself.py)."""
    yourself.put_down(spawn, bodies, sys.modules[__name__])


def others(spawn):
    """The bodies, guns and lights of whoever you play with (see mates.py)."""
    mates.put_down(spawn, bodies, sys.modules[__name__], crowd)


def lying(spawn):
    """The weapons you can come across, parked out of sight until finds.py puts one or two of them somewhere."""
    for name, many in finds.MODELS:
        for i in range(many):
            a = spawn(unreal.StaticMeshActor, unreal.Vector(0, 0, -3000), None, "Find_%s_%d" % (name, i), "Finds")
            a.set_editor_property("tags", ["KitBuilt", "Find_%s_%d" % (name, i), "Find"])
            a.set_editor_property("hidden", True)
            c = a.static_mesh_component
            c.set_mobility(unreal.ComponentMobility.MOVABLE)
            c.set_static_mesh(EAL.load_asset(f"{KIT}/Meshes/SM_Find_{name}"))
            ghost(c)
            a.set_actor_scale3d(unreal.Vector(SCALE, SCALE, SCALE))


def impact_things(spawn):
    """The marks and bursts that impacts.py uses, out of sight under the map until something is shot."""
    away = unreal.Vector(0, 0, -3000)
    def tag(a, name):
        a.set_editor_property("tags", ["KitBuilt", name, "Held"])
        a.set_editor_property("hidden", True)
        return a
    def mark(i):
        d = tag(spawn(unreal.DecalActor, away, None, "Held_Hole%d" % i, "Held"), "Hole%d" % i).decal
        d.set_editor_property("decal_size", unreal.Vector(10, 10, 10))
        d.set_editor_property("fade_screen_size", .003)                # (as it comes, a bullet hole is gone from a few metres off)
        d.set_decal_material(EAL.load_asset(f"{KIT}/Materials/MI_Mark_Stone_0"))
        d.set_mobility(unreal.ComponentMobility.MOVABLE)
    def burst(i):
        c = tag(spawn(unreal.StaticMeshActor, away, None, "Held_Chips%d" % i, "Held"), "Chips%d" % i).static_mesh_component
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        c.set_static_mesh(EAL.load_asset(f"{KIT}/Meshes/SM_Fx_Burst"))
        ghost(c)
        c.set_editor_property("cast_shadow", False)
    for i in range(impacts.MARKS):
        attempt("A mark", mark, i)
    for i in range(impacts.BURSTS):
        attempt("A burst of chips", burst, i)


def bag(spawn):
    """The knife, the dynamite and what it does, parked out of sight (see kitbag.py)."""
    def tag(a, name):
        a.set_editor_property("tags", ["KitBuilt", name, "Bag"])
        a.set_editor_property("hidden", True)
        return a
    away = unreal.Vector(0, 0, -3000)
    def model(name, mesh, material=None, order=0):
        a = tag(spawn(unreal.StaticMeshActor, away, None, "Bag_" + name, "Bag"), name)
        c = a.static_mesh_component
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        c.set_static_mesh(EAL.load_asset(f"{KIT}/Meshes/SM_{mesh}"))
        ghost(c)
        a.set_actor_scale3d(unreal.Vector(SCALE, SCALE, SCALE))
        if material:
            c.set_editor_property("cast_shadow", False)
            c.set_material(0, EAL.load_asset(f"{KIT}/{'Materials' if material == 'MI_Puff' else 'Hud'}/{material}"))
            c.set_editor_property("translucency_sort_priority", order)
    for q in [("Hand", "Hand_Pistol"), ("Knife", "Knife"), ("Dynamite", "Dynamite"), ("Left", "Hand_L"), ("Sabre", "Sabre"), ("Sledge", "Sledge"), ("Axe", "Axe"), ("Spear", "Spear"), ("Cane", "Cane"), ("Rapier", "Rapier"), ("Machete", "Machete"), ("Katana", "Katana"), ("Sheath", "Cane_Sheath"), ("Trap", "Trap_Shut"), ("Glare", "Hud_Card", "MI_Flash", 3)] + [("Thrown%d" % i, "Spear") for i in range(kitbag.SPEARS + kitbag.GHOSTS)] + [(n + str(i), "Trap_" + n) for n in ("Open", "Shut") for i in range(belt.LAID)] + [("Stick%d" % i, "Dynamite") for i in range(kitbag.THROWN + kitbag.GHOSTS)] + [("Puff%d" % i, "Hud_Card", "MI_Puff", 1) for i in range(6)]:
        attempt("The " + q[0].lower(), model, *q)
    for name, candela, reach, shadows in (("Spark", 3., 500., False), ("BlastLight", 9000., 4500., True)):
        c = tag(spawn(unreal.PointLight, away, None, "Bag_" + name, "Bag"), name).point_light_component
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=candela, light_color=unreal.Color(r=255, g=168, b=88, a=255), attenuation_radius=reach, source_radius=5., cast_shadows=shadows).items():
            c.set_editor_property(k, v)


def parasite(spawn):
    """The one off your belt that you steer (parasite_play.py), parked out of sight: its body, a faint light it sees by, and the one in your hand."""
    away = unreal.Vector(0, 0, -3000)
    def park(a, *tags):
        a.set_editor_property("tags", ["KitBuilt"] + list(tags))
        a.set_editor_property("hidden", True)
        return a
    who = bodies.body("Parasite")
    if not who:
        raise RuntimeError("The parasite's body isn't here")
    a = park(spawn(unreal.SkeletalMeshActor, away, None, "Parasite", "Bag"), "Body", "Bug", *["%s=%s" % (n, at) for n, at in who[2].items()])
    c = a.skeletal_mesh_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    ghost(c)
    bodies.dress(c, who)
    a = park(spawn(unreal.StaticMeshActor, away, None, "Parasite in hand", "Bag"), "Parasite", "Bag")
    c = a.static_mesh_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_static_mesh(bodies.asset("SM_Parasite"))
    ghost(c)
    a.set_actor_scale3d(unreal.Vector(SCALE, SCALE, SCALE))
    c = park(spawn(unreal.PointLight, away, None, "Parasite's light", "Bag"), "Light", "Bug").point_light_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=1.6, light_color=unreal.Color(r=255, g=150, b=110, a=255), attenuation_radius=700., source_radius=8., cast_shadows=False).items():
        c.set_editor_property(k, v)


def instances(m, f, g, d=None, w=None, streaked=None):
    def make(name, parent, scalars, tint=None):
        path = f"{KIT}/Materials/{name}"
        MADE.append(path)
        if EAL.does_asset_exist(path):
            i = EAL.load_asset(path)  # yours to tweak: never overwritten, unless it still has a brightness we shipped and have since corrected
            old = OLD_GLOW.get(name)
            if old and abs(MEL.get_material_instance_scalar_parameter_value(i, "Glow") - old) < .01:
                MEL.set_material_instance_scalar_parameter_value(i, "Glow", scalars["Glow"])
            return i
        i = tools.create_asset(name, KIT + "/Materials", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(i, parent)
        for k, v in scalars.items():
            MEL.set_material_instance_scalar_parameter_value(i, k, v)
        if tint:
            MEL.set_material_instance_vector_parameter_value(i, "Tint", unreal.LinearColor(*tint, 1))
        return i
    for n, (metal, glow) in TEXTURED.items():
        i = make("MI_" + n, m, {"Metallic": metal, "Glow": glow, "Across": ACROSS.get(n, 0.)})
        for k in "BNR":
            MEL.set_material_instance_texture_parameter_value(i, k, EAL.load_asset(f"{KIT}/Textures/{relief.picture(BORROWS.get(n, n), k)}"))
        numbers, small = relief.fine(n)
        numbers.update(sheen.looks(n, BORROWS.get(n)))
        if n in sheen.RUSTS:
            metal = sheen.RUSTS[n][0]
            numbers["Metallic"] = metal
        for k, v in {**relief.laid(n, ACROSS.get(n, 0.)), **numbers}.items():      # these always come from relief.py and sheen.py
            MEL.set_material_instance_scalar_parameter_value(i, k, v)
        MEL.set_material_instance_texture_parameter_value(i, "Micro", EAL.load_asset(f"{KIT}/Textures/{small}"))
        for k, v in weather.looks(n).items():                          # and these from weather.py
            if isinstance(v, tuple):
                MEL.set_material_instance_vector_parameter_value(i, k, unreal.LinearColor(*v))
            else:
                MEL.set_material_instance_scalar_parameter_value(i, k, v)
        if n in relief.BRUSHED and i.get_editor_property("parent") != (streaked or m):
            MEL.set_material_instance_parent(i, streaked or m)
        if n in relief.DEEP:
            wide, deep, _ = relief.DEEP[n]
            if i.get_editor_property("parent") != (d or m):
                MEL.set_material_instance_parent(i, d or m)
            if d:  # these two always come from relief.py
                MEL.set_material_instance_texture_parameter_value(i, "H", EAL.load_asset(f"{KIT}/Textures/{relief.picture(n, 'H')}"))
                MEL.set_material_instance_scalar_parameter_value(i, "Wide", wide * 100.)
                MEL.set_material_instance_scalar_parameter_value(i, "Deep", deep)
            MEL.update_material_instance(i)
        EAL.save_loaded_asset(i)
        if w and n in stir.SWAYING:                                    # a copy of it that can move
            j = make("MI_Sway" + n, w, {"Metallic": metal, "Glow": glow, "Across": 0.})
            for k in "BNR":
                MEL.set_material_instance_texture_parameter_value(j, k, EAL.load_asset(f"{KIT}/Textures/{relief.picture(n, k)}"))
            for k, v in {**relief.laid(n, 0.), **numbers}.items():
                MEL.set_material_instance_scalar_parameter_value(j, k, v)
            MEL.set_material_instance_texture_parameter_value(j, "Micro", EAL.load_asset(f"{KIT}/Textures/{small}"))
            EAL.save_loaded_asset(j)
    for n, (tint, rough, metal, glow) in FLAT.items():
        EAL.save_loaded_asset(make("MI_" + n, f, {"Roughness": rough, "Metallic": metal, "Glow": glow}, tint))

    EAL.save_loaded_asset(make("MI_Pane", g, {}))
    EAL.save_loaded_asset(make("MI_Shard", g, {"Dirt": 14., "Roughness": .08}))  # pieces on the floor: thicker, or you would never see them


def swaying_gilt():
    """The gilt sewn on a banner, which has to move with it."""
    m = new_material("MI_SwayGilt")
    (tint, rough, metal, _), P = FLAT["Gilt"], unreal.MaterialProperty
    c = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -600, 0)
    c.set_editor_property("constant", unreal.LinearColor(*tint, 1))
    MEL.connect_material_property(c, "", P.MP_BASE_COLOR)
    for i, (v, to) in enumerate(((rough, P.MP_ROUGHNESS), (metal, P.MP_METALLIC))):
        e = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -600, 200 + 100 * i)
        e.set_editor_property("r", float(v))
        MEL.connect_material_property(e, "", to)
    swinging(m)
    sound(m)
    EAL.save_loaded_asset(m)


def room_light(m, deep=True):
    """The light that comes out of a lit window, with a room behind it (rooms.py). At Low, or without deep, it is the flat glow it used to be. Gives back what to join to the glow."""
    E = unreal
    def add(cls, x, y, **props):
        e = MEL.create_material_expression(m, cls, x, y)
        for k, v in props.items():
            e.set_editor_property(k, v)
        return e
    def times(a, b, x, y, out=""):
        e = add(E.MaterialExpressionMultiply, x, y)
        MEL.connect_material_expressions(a, out, e, "A")
        MEL.connect_material_expressions(add(E.MaterialExpressionConstant, x - 200, y + 100, r=b), "", e, "B")
        return e
    uv = add(E.MaterialExpressionTextureCoordinate, -2200, 2000)
    glass = add(E.MaterialExpressionTextureSample, -1600, 2000, texture=EAL.load_asset(f"{KIT}/Textures/T_Window_B"))
    MEL.connect_material_expressions(times(uv, 1 / rooms.GLASS, -1900, 2000), "", glass, "")
    flat = times(glass, 2.6, -1200, 2100, "RGB")
    if not deep:
        return flat
    see = add(E.MaterialExpressionTransform, -2000, 2500, transform_source_type=E.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD, transform_type=E.MaterialVectorCoordTransform.TRANSFORM_TANGENT)
    MEL.connect_material_expressions(add(E.MaterialExpressionCameraVectorWS, -2200, 2500), "", see, "")
    stands = add(E.MaterialExpressionTransformPosition, -2000, 2700, transform_source_type=E.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL, transform_type=E.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD)
    MEL.connect_material_expressions(add(E.MaterialExpressionConstant3Vector, -2200, 2700, constant=unreal.LinearColor(0, 0, 0, 0)), "", stands, "")
    where = add(E.MaterialExpressionFrac, -1600, 2700)                 # only what is left over past whole lengths: plain small numbers, which is all own_code can take
    MEL.connect_material_expressions(times(stands, 1 / 3730., -1800, 2700), "", where, "")
    inside = own_code(m, "U.y = 1. - U.y;" + rooms.code(), 3, dict(U=uv, V=see, S=add(E.MaterialExpressionVertexColor, -2000, 2950), O=where, Far=add(E.MaterialExpressionPixelDepth, -2000, 3150), Dirt=glass), -1200, 2600)
    return spared(m, inside, "", flat, "", 2400)


def room_material():
    """Lit windows. If the sums are refused they glow as they used to, and the build says so."""
    P = unreal.MaterialProperty
    def draw(deep):
        m = new_material("MI_Room")
        for v, y, to in ((.02, 0, P.MP_BASE_COLOR), (.12, 200, P.MP_ROUGHNESS)):
            e = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -300, y)
            e.set_editor_property("r", v)
            MEL.connect_material_property(e, "", to)
        if not MEL.connect_material_property(room_light(m, deep), "", P.MP_EMISSIVE_COLOR):
            raise RuntimeError("the rooms could not be joined on")
        sound(m)
        EAL.save_loaded_asset(m)
    try:
        draw(True)
    except Exception:
        draw(False)
        raise


def bulbs():
    """The bare bulbs of the Theatre. What is painted on each one says how it burns: see bulb() in lamps.py."""
    E, P = unreal, unreal.MaterialProperty
    look = "Lamp_Gold" if lamps.ON else "Lamp"
    def lit(flickers):
        m = new_material("MI_Bulb")
        def add(cls, x, y, **props):
            e = MEL.create_material_expression(m, cls, x, y)
            for k, v in props.items():
                e.set_editor_property(k, v)
            return e
        def give(e, to):
            if not MEL.connect_material_property(e, "", to):
                raise RuntimeError("could not join the bulbs' " + str(to))
        tint, _, _, glow = FLAT[look]
        shine = add(E.MaterialExpressionConstant3Vector, -900, 0, constant=unreal.LinearColor(*(v * glow for v in tint), 1))
        if flickers:
            paint = add(E.MaterialExpressionVertexColor, -900, 200)
            burn = own_code(m, lamps.BULB_BURN, 3, dict(S=paint, T=add(E.MaterialExpressionTime, -900, 400)), -600, 200)
            both = add(E.MaterialExpressionMultiply, -300, 100)
            for e, into in ((shine, "A"), (burn, "B")):
                if not MEL.connect_material_expressions(e, "", both, into):
                    raise RuntimeError("could not join how the bulbs burn")
            shine = both
        give(shine, P.MP_EMISSIVE_COLOR)
        give(add(E.MaterialExpressionConstant3Vector, -600, -200, constant=unreal.LinearColor(.05, .04, .03, 1)), P.MP_BASE_COLOR)   # smoked glass, which is all you see of a dead one
        give(add(E.MaterialExpressionConstant, -600, 500, r=.15), P.MP_ROUGHNESS)
        sound(m)
        EAL.save_loaded_asset(m)
        return m
    attempt("Bulbs that flicker", lit, True) or lit(False)             # without it they all burn


THUMP = "float q = T / PULSE, a = .5 + .5 * cos(6.2831853 * q), b = .5 + .5 * cos(6.2831853 * (q - SECOND / PULSE)); return min(1., pow(a, 8.) + .55 * pow(b, 8.));"   # cave_life.thump


def far_material():
    """The city past the edge of the map. No lamp lights it: the colours it was painted in are what you see, and their alpha is how much they swell with the heart. The numbers are FAR in cave_life.py."""
    E, F = unreal, CL.FAR
    m = new_material("MI_Far")
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    paint, clock = (MEL.create_material_expression(m, c, -2200, y) for c, y in ((E.MaterialExpressionVertexColor, 0), (E.MaterialExpressionTime, 300)))
    beat = own_code(m, THUMP.replace("PULSE", str(CL.PULSE)).replace("SECOND", str(CL.SECOND)), 1, dict(T=clock), -1700, 300)
    whole = MEL.create_material_expression(m, E.MaterialExpressionAppendVector, -1700, 0)
    join(paint, "", whole, "A")
    join(paint, "A", whole, "B")
    seen = own_code(m, "return pow(max(C.rgb, 0.), %s) * %s * (1. + %s * C.a * (B - .5));" % (F["curve"], F["bright"] * F["all"], F["beat"]), 3, dict(C=whole, B=beat), -1200, 100)
    MEL.connect_material_property(seen, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    sound(m)
    EAL.save_loaded_asset(m)


def kit_materials():
    instances(*masters())
    attempt("The rooms behind the lit windows", room_material)


#        everything drawn before the models come in: (which lot, (what to call it if it fails, what makes it))
MATERIALS = [("kit", ("The kit's materials", kit_materials), ("Gilt that sways", swaying_gilt)), ("bulbs", ("The Theatre's bulbs", bulbs)), ("cave", ("The cave's materials", cave_materials)), ("blight", ("The corruption's materials", blight_materials)), ("far", ("The far city", far_material)), ("glass", ("Broken glass", broken_materials)), ("impacts", ("What bullets do to things", impact_materials)), ("stains", ("Stains: soot, rust and water", stain_materials)), ("screen", ("The display's materials", screen_materials))]


def models():
    """The kit, every gun's parts, and your hands."""
    return [(d, f) for d in ("Meshes", "Weapons", "Held") for f in sorted(os.listdir(os.path.join(ART, d))) if f.endswith(".fbx")]


def meshes():
    global SCALE
    failed, got = [], have()
    o = unreal.FbxImportUI()
    for k, v in dict(import_mesh=True, import_as_skeletal=False, import_materials=False, import_textures=False, import_animations=False, mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH).items():
        o.set_editor_property(k, v)
    d = o.get_editor_property("static_mesh_import_data")
    for k, v in dict(combine_meshes=True, build_nanite=True, auto_generate_collision=False, vertex_color_import_option=unreal.VertexColorImportOption.REPLACE,
                     normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items():   # (as the model has them: kit.py lights its edges as if they were round)
        d.set_editor_property(k, v)
    for folder, f in models():
        if same(got, os.path.join(ART, folder, f), f"{KIT}/Meshes/{f[:-4]}"):
            continue
        yield "Models: " + f[3:-4]
        first(f"{KIT}/Meshes/{f[:-4]}")
        import_file(os.path.join(ART, folder, f), KIT + "/Meshes", o)
        mesh = EAL.load_asset(f"{KIT}/Meshes/{f[:-4]}")
        if not mesh:
            failed.append(f)
            continue
        see_through = False
        for i, s in enumerate(mesh.get_editor_property("static_materials")):
            slot = str(s.get_editor_property("material_slot_name")).split(".")[0]
            mi = EAL.load_asset(f"{KIT}/Materials/MI_{slot[2:]}") if slot.startswith("M_") else None
            if slot[2:] in CL.THROB and not f.startswith("SM_Litter_") and EAL.does_asset_exist(f"{KIT}/Materials/MI_Live{slot[2:]}"):
                mi = EAL.load_asset(f"{KIT}/Materials/MI_Live{slot[2:]}")  # it throbs. The plain one stands in if that couldn't be made
            see_through |= slot in ("M_Pane", "M_Hud", "M_SacSkin", "M_SewerWater", "M_DeepWater", "M_RiverWater", "M_BloodWater") or slot.startswith("M_Fx")
            if slot == "M_Hud":  # each card gets its own picture when it is placed
                mesh.set_material(i, EAL.load_asset(f"{KIT}/Materials/M_Hud"))
            elif mi:
                mesh.set_material(i, mi)
            else:
                unreal.log_warning(f"Kit: no material for slot {slot} on {f}")
        if see_through:  # Nanite can't draw glass
            n = mesh.get_editor_property("nanite_settings")
            n.set_editor_property("enabled", False)
            mesh.set_editor_property("nanite_settings", n)
        # Collide with the real shape, so you can walk through arches and shoot through railings.
        mesh.get_editor_property("body_setup").set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        EAL.save_loaded_asset(mesh)
        done(got, os.path.join(ART, folder, f))
    part("guns", ("The guns' metal", plain_guns), key=unchanged.key([plain_guns], and_=[mark(os.path.join(ART, d, f)) for d, f in models() if d in ("Weapons", "Held")]))
    part("rooms", ("What bounced light knows of the great buildings", well_covered), key=unchanged.key([well_covered], and_=[lamps.ONE_PIECE] + [mark(os.path.join(ART, "Meshes", f"SM_{n}.fbx")) for n in lamps.ONE_PIECE]))
    if failed:
        raise RuntimeError(f"{len(failed)} models did not import: " + ", ".join(failed[:8]))
    b = EAL.load_asset(f"{KIT}/Meshes/SM_Balcony").get_bounds()  # 3.9 m wide, and sticks out to +Y
    SCALE = 195. / max(b.box_extent.x, .01)
    if .95 < SCALE < 1.05:
        SCALE = 1.
    if b.origin.y < 0:
        raise RuntimeError(f"The models came in facing the wrong way (balcony centre {b.origin}, half size {b.box_extent}).")


def plain_guns():
    """Takes the guns out of Nanite, which can't draw the streaks on brushed metal. They are small and there are never many. Your hands go the same way, so that whatever draws one draws the other."""
    for d, f in models():
        mesh = EAL.load_asset(f"{KIT}/Meshes/{f[:-4]}") if d in ("Weapons", "Held") else None
        if mesh:
            n = mesh.get_editor_property("nanite_settings")
            if n.get_editor_property("enabled"):
                n.set_editor_property("enabled", False)
                mesh.set_editor_property("nanite_settings", n)
                EAL.save_loaded_asset(mesh)


def well_covered():
    """Lumen keeps a rough picture of every model, taken from a dozen sides, to bounce light off and to see in puddles. That is too few for a building that is all one model: what is missed gives no light back and is black in a reflection."""
    tool = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for n in lamps.ONE_PIECE:
        mesh = EAL.load_asset(f"{KIT}/Meshes/SM_{n}")
        if mesh:
            b = tool.get_lod_build_settings(mesh, 0)
            if b.get_editor_property("max_lumen_mesh_cards") != lamps.SIDES:
                b.set_editor_property("max_lumen_mesh_cards", lamps.SIDES)
                tool.set_lod_build_settings(mesh, 0, b)
                EAL.save_loaded_asset(mesh)


def srgb(v):
    return int(255 * float(v) ** (1 / 2.2))


def walk_mode():
    """A game mode whose player is Unreal's plain walking Character. init_unreal.py feeds it the keyboard and mouse."""
    path = "/Game/Walk/BP_WalkMode"
    if not EAL.does_asset_exist(path):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", unreal.GameModeBase)
        bp = tools.create_asset("BP_WalkMode", "/Game/Walk", unreal.Blueprint, f)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        unreal.get_default_object(EAL.load_blueprint_class(path)).set_editor_property("default_pawn_class", unreal.Character)
        EAL.save_loaded_asset(bp)
    return EAL.load_blueprint_class(path)


def own_collision(c):
    """A placed model goes back to its mesh's own collision when you press Play, whatever it was told, unless this is off."""
    if isinstance(c, unreal.StaticMeshComponent):
        c.set_editor_property("use_default_collision", False)


def organ_light(c):
    """Lets the organ round a lamp show on the walls. Close to, only: farther off it is an even glow."""
    what = f"{KIT}/Materials/MI_OrganLight"
    if any(w.startswith("The organs' shadows") for w in WRONG) or not EAL.does_asset_exist(what):
        return
    for k, v in dict(light_function_material=EAL.load_asset(what), light_function_fade_distance=5000., disabled_brightness=.55).items():
        c.set_editor_property(k, v)


def own_puffs(c, phase, size):
    """Tells one lot of smoke where in its round it starts, and how much bigger than usual it is."""
    c.set_default_custom_primitive_data_float(0, phase)
    c.set_default_custom_primitive_data_float(1, size - 1.)


def ghost(c):
    """Nothing bumps into it."""
    c.set_collision_profile_name("NoCollision")
    own_collision(c)
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)


# small things underfoot: bullets still hit them, but you walk through them instead of catching your feet
UNDERFOOT = ("Rubble", "Planks_Fallen", "Papers", "Tools_Dropped", "Suitcase_Open", "Chair_Fallen", "Ichor_Portable", "Rail_Track", "Rail_Wide", "Gun_", "St_Litter", "Ex_Litter", "St_Coal", "St_Ballast", "Break_", "Fit_")


# The square is wide open, so its lamps overlap: at a reach of 6, 20 with shadows lit an average spot and 35 the worst, and Unreal is set up for 32. With SQUARE it is about 10 and 19.
# They stop where you can hardly see them any more, and the unshadowed light makes up for part of it. The sun is too faint for its shadow to show, and that shadow is as big as the map.
REACH, FILL, SQUARE = 6., 1.6, {"Lamp": 3., "Inside": 2.}
# Underground a dozen halls full of lamps meet the same way: at a reach of 12, 23 lamps with shadows lit an average spot and up to 50 the worst, and every one of them is worked out for
# every dot on the screen. At 4 it is about 10, and you can't see where one stops. Two halls have so many that theirs reach a little less. Scripts/test_lamps.py counts them.
BELOW, CROWDED, FILL_BELOW = 4., {"Infirmary": 3., "Theatre": 3.}, 1.25
# Lamps without shadows shine through walls. The soft light that stands in for all that bounces about used to reach 90 m, and a third of the light in an ordinary room was its, come in through
# solid brick. It stops where it is faint, and never goes further than SOFT_FAR, m. A little lamp in a little room keeps to the room, or nearly.
SOFT_REACH, SOFT_FAR, SMALL = 1., 40., 1.5


def lamp_reach(what, w, at, below):
    """How far a lamp lights, cm. what: its kind. w: how strong. at: where it is, m. below: in the Delve and not on the surface."""
    k = SQUARE.get(what, REACH)
    if below and what in ("Ambient", "Cave"):
        return 100. * max(6., min(SOFT_FAR, (w * SOFT_REACH) ** .5))
    if what in ("Ambient", "Moon"):                                    # on the surface there are hardly any walls for it to come through
        k = 12.
    elif below:
        k = SMALL if w < 60 else CROWDED.get(districts.of(*at), BELOW)
    return 950. if what == "Range" else 100. * max(6., min(90., (w * k) ** .5))   # the shooting gallery's lamps stay inside its walls


def spare(spawn):
    """A second body, out of sight. If Unreal starts you off as its flying camera instead of a person, init_unreal.py puts you in this one."""
    a = spawn(unreal.Character, unreal.Vector(0, 0, -5600), None, "Spare player", "Gameplay")
    a.set_editor_property("tags", ["KitBuilt", "Spare"])


INDOORS = ("Ichor_Ceiling", "Ichor_Sconce", "Ichor_Portable", "Ichor_Stand", "Ichor_Tank", "Ichor_Case", "Chandelier", "Th_Chandelier", "In_Lamp")   # lamps whose light is an "Inside" one


def reglaze(c, pale):
    """Gives a model's lamp glass the colour of its light."""
    for i in range(c.get_num_materials()):
        m = c.get_material(i)
        if m and str(m.get_name()) == "MI_Lamp":
            c.set_material(i, EAL.load_asset(f"{KIT}/Materials/MI_Lamp_{pale}"))


def put_down(spawn, layout, line):
    """One line of a map: a model, a lamp or an edge."""
    plane = EAL.load_asset("/Engine/BasicShapes/Plane")
    q = line.rstrip("\n").split("\t")
    at = unreal.Vector(float(q[2]), float(q[3]), float(q[4]))
    if q[0] == "block":  # solid but never drawn: keeps you inside the map
        a = spawn(unreal.StaticMeshActor, at, None, "Edge", "Edges")
        c = a.static_mesh_component
        c.set_static_mesh(EAL.load_asset("/Engine/BasicShapes/Cube"))
        c.set_editor_property("visible", False)
        c.set_editor_property("cast_shadow", False)
        own_collision(c)  # it stops you, but shots fly on to whatever you can see behind it
        c.set_collision_response_to_channel(unreal.CollisionChannel.ECC_VISIBILITY, unreal.CollisionResponseType.ECR_IGNORE)
        a.set_actor_scale3d(unreal.Vector(float(q[5]), float(q[6]), float(q[7])))
    elif q[0] == "mesh":
        a = spawn(unreal.StaticMeshActor, at, unreal.Rotator(yaw=float(q[5])), q[1], "Kit/" + q[1].split("_")[0])
        c = a.static_mesh_component
        if q[1] == "Water":
            c.set_static_mesh(plane)
            c.set_material(0, EAL.load_asset(f"{KIT}/Materials/MI_Water"))
            ghost(c)
            a.set_actor_scale3d(unreal.Vector(80, 18, 1))
        elif q[1] == "Cobble_Back":
            c.set_static_mesh(plane)
            c.set_material(0, EAL.load_asset(f"{KIT}/Materials/MI_Cobble"))
            a.set_actor_scale3d(unreal.Vector(8, 5, 1))
        else:
            c.set_static_mesh(EAL.load_asset(f"{KIT}/Meshes/SM_{q[1]}"))
            if q[1] == "Canal_Ichor":  # water.py decides what happens in it
                ghost(c)
            if q[1] == "Sky_Dome":
                ghost(c)
                c.set_editor_property("cast_shadow", False)
            if q[1].startswith("Fx_"):  # smoke, ash and drips
                if any(w.startswith(("Smoke: ", "Falling: ")) for w in WRONG):  # plain grey sheets would be worse than none
                    unreal.get_editor_subsystem(unreal.EditorActorSubsystem).destroy_actor(a)
                    return None
                if q[1] in ("Fx_Plume", "Fx_Steam", "Fx_Mist"):
                    attempt("Smoke that doesn't all move together", own_puffs, c, (at.x * .00137 + at.y * .00171) % 1., float(q[6]))
                ghost(c)
                c.set_editor_property("cast_shadow", False)
            if q[1].startswith("Litter_"):  # small things underfoot: nothing to trip on, and not worth drawing from far off
                ghost(c)
                c.set_editor_property("cast_shadow", False)
                attempt("How far off litter is drawn", c.set_cull_distance, 6500.)
            if q[1] in ("Roof_Crest", "Roof_Finial"):  # thin iron high up, whose shadow nobody would miss
                c.set_editor_property("cast_shadow", False)
            if q[1].startswith("Fit_"):        # skirtings, cornices, doorframes and pipes: shadows of things that thin aren't worth their price
                c.set_editor_property("cast_shadow", False)
                attempt("How far off mouldings and pipes are drawn", c.set_cull_distance, 10000.)
            if q[1].startswith("Break_"):      # it hardly stands out from its wall
                c.set_editor_property("cast_shadow", False)
                attempt("How far off broken brick is drawn", c.set_cull_distance, 6500.)
            if q[1].startswith("Trace_"):      # paper, wires, bottles, ropes: what people left. Set_ pieces are the solid ones
                ghost(c)
                c.set_editor_property("cast_shadow", False)
                attempt("How far off what people left is drawn", c.set_cull_distance, 12000. if q[1] in ("Trace_Moorings", "Trace_Cells") else 6500.)  # (those two are as big as the place they are in)
            if q[1] in ("Sewer_Water", "Sewer_Pool", "Canal_Ichor", "Do_Water", "Ga_Pond", "Wy_Water") or q[1].startswith("Bl_Blood"):  # wading.py moves it
                a.set_editor_property("tags", ["KitBuilt", "MovingWater"])
            if q[1].startswith(("Ooze_", "Te_Washing", "Ga_Pond", "Ga_Lily", "Do_Water", "Sewer_Water", "Sewer_Pool", "Wy_Water", "Bl_Blood", "Bl_Scum", "Bl_Veins")):
                ghost(c)
                c.set_editor_property("cast_shadow", False)
            if q[1].startswith(("Growth_", "St_Growth", "Te_Growth", "In_Growth", "Ga_Growth", "Do_Growth", "Go_Growth", "Th_Growth", "Heart_", "Cave_Trunks")):  # these throb: only up close, and without their shadows being drawn again every frame
                still(c, CL.THROB_FAR)
                if not q[1].startswith(("Heart_", "Cave_")):           # the great heart has a beat of its own, and the trunks hold the cave up
                    c.set_default_custom_primitive_data_float(BR.ALIVE_AT, 1.)
            if q[1].startswith("Blight_Organ"):
                c.set_default_custom_primitive_data_float(BR.ALIVE_AT, 1.)
            if stir.swayed(q[1]):
                attempt("What sways in the wind", sways, c, q[1], at, float(q[5]))
            if q[1] == "Ground_Puddle":  # rings where drops land
                wears(c, q[1], {"Water": "MI_RainWater"})
            if q[1].startswith("Blight_"):  # the corruption on the walls: nothing to bump into, no shadow, and it only moves near you
                ghost(c)
                c.set_editor_property("cast_shadow", False)
                attempt("How far off the corruption is drawn", c.set_cull_distance, 9000.)
            if q[1].startswith(("Blight_", "Wy_Gullet")):
                still(c, CL.THROB_FAR)
            if q[1].startswith(("Cave_", "St_Cave", "Ex_Cave", "Te_Cave", "In_Cave", "Ga_Cave", "Do_Cave", "Go_Cave", "Th_Cave")):  # far too big to be worth a shadow; bullets still hit it
                c.set_editor_property("cast_shadow", False)
            if q[1].startswith("Far_"):                                # the city past the edge of the map: painted, so it needs no shadow and lights nothing
                ghost(c)
                for k in ("cast_shadow", "affect_dynamic_indirect_lighting", "affect_distance_field_lighting", "visible_in_ray_tracing"):
                    attempt("What the far city leaves out", c.set_editor_property, k, False)
            if q[1].startswith(UNDERFOOT):
                own_collision(c)
                c.set_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN, unreal.CollisionResponseType.ECR_IGNORE)
            a.set_actor_scale3d(unreal.Vector(*[float(q[6]) * SCALE] * 3))
            pale = lamps.glass(at.x / 100., at.y / 100., at.z / 100., q[1] in INDOORS) if layout == "lantern_row" else None
            if pale:
                attempt("The colour of the lamps' glass", reglaze, c, pale)
    else:
        a = spawn(unreal.PointLight, at, None, "Light_" + q[1], "Lighting")
        c, w, tags = a.point_light_component, float(q[8]), ["KitBuilt"]
        colour, bright = tuple(float(v) for v in q[5:8]), w            # w, its strength in the layout, still settles its shadows and reach
        here = (at.x / 100., at.y / 100., at.z / 100.)
        if layout == "lantern_row":
            colour, bright = lamps.look(q[1], *here, colour, w)
        mood = lamps.mood(q[1], *here)
        if mood:                                                       # lamps.Living makes these waver
            a.set_editor_property("tags", tags + ["Flicker", mood])
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        c.set_editor_property("intensity", bright * .29)
        c.set_editor_property("light_color", unreal.Color(r=srgb(colour[0]), g=srgb(colour[1]), b=srgb(colour[2]), a=255))
        c.set_editor_property("source_radius", float(q[9]))
        c.set_editor_property("attenuation_radius", lamp_reach(q[1], w, here, layout == "lantern_row"))
        c.set_editor_property("cast_shadows", q[1] not in ("Ambient", "Cave") and w >= 60)
        c.set_editor_property("use_inverse_squared_falloff", True)     # twice as far, a quarter as bright, as light really is: candles and candelas agree
        if q[1] in ("Lamp", "Inside", "Fire") and w >= 60:             # the dark line under whatever stands on the floor, even what is too small to have a shadow of its own
            for k, v in lamps.CONTACT.items():
                c.set_editor_property(k, v)
        if q[1] not in ("Ambient", "Cave") and w < 1000:  # far-off lamps fade out, to keep the frame rate up
            c.set_editor_property("max_draw_distance", 7000. if w >= 60 else 4000.)
            c.set_editor_property("max_distance_fade_range", 1200.)
        if lamps.ON and q[1] in ("Lamp", "Inside"):                    # less of a ball of glowing air round each one
            c.set_editor_property("volumetric_scattering_intensity", .8 if q[1] == "Lamp" else .55)
        if q[1] == "Range":  # gallery.py puts them out while nobody is near
            a.set_editor_property("tags", ["KitBuilt", "RangeLamp", "Lamps"])
        if q[1] == "Cave":  # cave_life.py makes these swell and die with the sacs beside them
            a.set_editor_property("tags", ["KitBuilt", "CaveLight"])
        if q[1] in ("Growth", "Organ", "Ambient", "Cave"):  # a glow with no lamp to be seen: without this, water and wet stone show it as a pale disc
            c.set_editor_property("specular_scale", .10 if q[1] in ("Growth", "Organ") else 0.)
        if q[1] == "Organ":                                            # cave_life.py makes these beat
            a.set_editor_property("tags", ["KitBuilt", "OrganLight"])
            attempt("The organs' shadows on the walls", organ_light, c)
        if q[1] in ("Ambient", "Cave"):  # stands in for bounced light, so it must not light the fog or leave highlights
            c.set_editor_property("intensity", bright * .29 * .45 * (FILL_BELOW if layout == "lantern_row" else FILL))
            c.set_editor_property("volumetric_scattering_intensity", 0.)
            c.set_editor_property("source_radius", 600.)
            if w < 100:                                                # the faint ones Art/tunnel_glow.py puts in the tunnels: too weak to miss from far off
                c.set_editor_property("max_draw_distance", 7000.)
                c.set_editor_property("max_distance_fade_range", 1200.)
    if layout == "lantern_row" and q[0] in ("mesh", "light") and q[1] not in ("Ooze_City", "Fx_Drips"):  # districts.py draws only the parts of the city you are near (those two are spread over all of it)
        a.set_editor_property("tags", [str(t) for t in a.get_editor_property("tags")] + ["District:" + districts.of(at.x / 100., at.y / 100., at.z / 100.)])
    return a


def air(spawn, daylight):
    """The fog, the daylight and the picture's grade."""
    fog = spawn(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0), None, "Fog", "Lighting").component
    # Unreal's fog glows pale blue by default. Ours has no light of its own: it only shows where a lamp catches it.
    for k, v in dict(fog_density=.02 if daylight else lamps.HAZE if lamps.ON else .032, fog_height_falloff=.12, fog_inscattering_luminance=unreal.LinearColor(.0012, .0015, .0022, 1), directional_inscattering_luminance=unreal.LinearColor(0, 0, 0, 1),
                     sky_atmosphere_ambient_contribution_color_scale=unreal.LinearColor(0, 0, 0, 1), enable_volumetric_fog=True, volumetric_fog_extinction_scale=.6, volumetric_fog_scattering_distribution=.35).items():
        fog.set_editor_property(k, v)
    if not daylight:  # the cave's air is thick and faintly red, so the far walls sink into it
        fog.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(*((.0036, .0024, .0023) if lamps.ON else (.0045, .0022, .0018)), 1))
    def dusk():  # overcast dusk: grey haze, soft light from the painted sky, a weak low sun behind the cloud
        fog.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(.030, .034, .040, 1))
        fog.set_editor_property("fog_max_opacity", .75)
        sky = spawn(unreal.SkyLight, unreal.Vector(0, 0, 3000), None, "Sky light", "Lighting").light_component
        sky.set_mobility(unreal.ComponentMobility.MOVABLE)
        sky.set_editor_property("sky_distance_threshold", 9000.)
        sky.set_editor_property("intensity", 1.)
        d = spawn(unreal.DirectionalLight, unreal.Vector(0, 0, 3000), unreal.Rotator(roll=0., pitch=-50., yaw=35.), "Sun behind cloud", "Lighting")
        sun = d.get_editor_property("directional_light_component") or d.light_component
        sun.set_mobility(unreal.ComponentMobility.MOVABLE)
        for k, v in dict(cast_shadows=False, intensity=.12, light_color=unreal.Color(r=190, g=210, b=235, a=255), light_source_angle=25.).items():
            sun.set_editor_property(k, v)
    if daylight:
        attempt("The daylight", dusk)
    pp = spawn(unreal.PostProcessVolume, unreal.Vector(0, 0, 0), None, "Grade", "Lighting")
    pp.set_editor_property("unbound", True)
    s = pp.get_editor_property("settings")
    look = dict(auto_exposure_min_brightness=0., auto_exposure_max_brightness=0., bloom_intensity=.35, vignette_intensity=.5, film_grain_intensity=.15)
    if lamps.ON:
        look = {**lamps.LENS, **{k: unreal.Vector4(*v) for k, v in lamps.grade(None).items()}}
    for k, v in dict(look, auto_exposure_bias=-1.).items():
        s.set_editor_property("override_" + k, True)
        s.set_editor_property(k, v)
    pp.set_editor_property("settings", s)


def graded(spawn):
    """One picture for each district, all of them turned down to nothing. lamps.Living turns up the one you are in."""
    for n in lamps.GRADES if lamps.ON else ():
        pp = spawn(unreal.PostProcessVolume, unreal.Vector(0, 0, 0), None, "Grade " + n, "Lighting")
        pp.set_editor_property("tags", ["KitBuilt", "Grade:" + n])
        for k, v in dict(unbound=True, priority=1., blend_weight=0.).items():
            pp.set_editor_property(k, v)
        s = pp.get_editor_property("settings")
        for k, v in lamps.grade(n).items():
            s.set_editor_property("override_" + k, True)
            s.set_editor_property(k, unreal.Vector4(*v))
        pp.set_editor_property("settings", s)


def misty_places(spawn):
    """Mist that lies in the low and wet places. Unreal's own fog balls are 5 m from middle to edge."""
    for x, y, z, wide, thick in lamps.MIST if lamps.ON else ():
        a = spawn(unreal.LocalFogVolume, unreal.Vector(x * 100., y * 100., z * 100.), None, "Mist", "Lighting")
        a.set_actor_scale3d(unreal.Vector(*[wide / 5.] * 3))
        a.set_editor_property("tags", ["KitBuilt", "District:" + districts.of(x, y, z)])
        c = a.get_editor_property("local_fog_volume_volume")
        for k, v in dict(radial_fog_extinction=thick * 2., height_fog_extinction=thick * 2., fog_phase_g=.3, fog_albedo=unreal.LinearColor(.80, .90, .95, 1), fog_emissive=unreal.LinearColor(0, 0, 0, 1)).items():
            c.set_editor_property(k, v)


def shimmer(spawn):
    """Cool light off the water."""
    for x, y, z in lamps.SHIMMER if lamps.ON else ():
        a = spawn(unreal.PointLight, unreal.Vector(x * 100., y * 100., z * 100.), None, "Light off the water", "Lighting")
        a.set_editor_property("tags", ["KitBuilt", "Flicker", "Ripple", "District:" + districts.of(x, y, z)])
        c = a.point_light_component
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=lamps.WATER_CD, light_color=unreal.Color(*[srgb(v) for v in lamps.WATERY], a=255), attenuation_radius=lamps.WATER_FAR * 100., source_radius=150.,
                         cast_shadows=False, specular_scale=0., volumetric_scattering_intensity=.3, max_draw_distance=4500., max_distance_fade_range=1000.).items():
            c.set_editor_property(k, v)


def you(spawn, start, facing):
    """You first. Whatever goes wrong further down, there is still somebody to walk about as."""
    spawn(unreal.PlayerStart, unreal.Vector(*start), unreal.Rotator(roll=0., pitch=0., yaw=float(facing)), "Start", "Gameplay")
    spare(spawn)


#        what is in both maps, and in each, besides what its .tsv lays down: (what to call it if it fails, what puts it there)
SECTIONS = {"both": [("The guns and display", held), ("What is on your belt", bag), ("The parasite", parasite), ("What bullets do to things", impact_things), ("Your own body", yours), ("The other players", others)],
            "lantern_row": [("What hunts you", hollowed), ("The things people want", asked), ("The things that move about", about), ("The weapons lying about", lying), ("The train", railway), ("The lifts", cages), ("The pictures of the districts", graded), ("The mist", misty_places), ("The light off the water", shimmer)],
            "surface": [("The people in the square", people), ("The women in the shops and the square", women), ("The mystic", mystic), ("The outfitter's windows", shown), ("The targets in the gallery", targets), ("The Delver in the gallery", runner)]}


def stained(spawn, laid):
    """Soot over flames, rust under iron, and where water has run: stains.read() says which, where and how big."""
    if any(w.startswith("Stains: ") for w in WRONG):                   # grey squares would be worse than none
        return
    for look, (x, y, z), face, up, wide, high in laid:
        side = (face[1] * up[2] - face[2] * up[1], face[2] * up[0] - face[0] * up[2], face[0] * up[1] - face[1] * up[0])    # (a decal's own +Z runs across its picture and its +Y down it)
        a = spawn(unreal.DecalActor, unreal.Vector(x, y, z), unreal.MathLibrary.make_rot_from_xz(unreal.Vector(*[-c for c in face]), unreal.Vector(*side)), "Stain_" + look, "Stains")
        d = a.decal
        d.set_editor_property("decal_size", unreal.Vector(stains.DEEP, high / 2., wide / 2.))
        d.set_editor_property("fade_screen_size", stains.FADE)
        d.set_decal_material(EAL.load_asset(f"{KIT}/Materials/MI_Stain_{look}"))
        a.set_editor_property("tags", ["KitBuilt", "Stain", "District:" + districts.of(x / 100., y / 100., z / 100.)])


def stirring(spawn, spots):
    """What moves by itself: moths, spores, leaks and their puddles, split pipes and the dust in the air. stir.py says where, and does the sums."""
    if any(w.startswith("Stirring: ") for w in WRONG):                 # plain grey specks would be worse than none
        return
    for name, x, y, z, yaw, (phase, more) in spots:
        at = unreal.Vector(x, y, z)
        a = spawn(unreal.StaticMeshActor, at, unreal.Rotator(roll=0., pitch=0., yaw=yaw), name, "Stirring")
        c = a.static_mesh_component
        c.set_static_mesh(EAL.load_asset(f"{KIT}/Meshes/SM_{name}"))
        a.set_actor_scale3d(unreal.Vector(SCALE, SCALE, SCALE))
        ghost(c)
        c.set_editor_property("cast_shadow", False)
        if stir.swayed(name):                                          # a washing line from wall to wall
            a.set_actor_scale3d(unreal.Vector(SCALE * more, SCALE * more, SCALE * more))
            attempt("What sways in the wind", sways, c, name, at, yaw)
        else:
            for i, v in enumerate((phase, more)):
                c.set_default_custom_primitive_data_float(i, v)
        tags = ["KitBuilt", "Stir"]
        if name in stir.FAR:
            c.set_cull_distance(stir.FAR[name])
            tags.append("District:" + districts.of(x / 100., y / 100., z / 100.))
        a.set_editor_property("tags", tags)
        if name in ("Fx_Jet", "Fx_Vent"):
            attempt("The hiss of the steam", hissing, spawn, at, phase, name == "Fx_Vent")


def hissing(spawn, at, phase, low=False):
    """Steam, heard from where it comes out. ambience.py keeps it at the volume you chose."""
    a = spawn(unreal.AmbientSound, at, None, "Hiss", "Stirring")
    a.set_editor_property("tags", ["KitBuilt", "Hiss"])
    c = a.get_editor_property("audio_component")
    loud, far = stir.HISS
    far *= .6 if low else 1.                                           # a grate breathes rather than hisses
    near = c.get_editor_property("attenuation_overrides")
    near.set_editor_property("attenuation_shape_extents", unreal.Vector(60., 0., 0.))
    near.set_editor_property("falloff_distance", far)
    for k, v in dict(sound=EAL.load_asset(f"{KIT}/Sounds/Pipe_Hiss"), override_attenuation=True, attenuation_overrides=near, volume_multiplier=loud, pitch_multiplier=(.88 + .24 * phase) * (.62 if low else 1.)).items():
        c.set_editor_property(k, v)


def stirred(layout):
    """What stirring() is given for a map."""
    got = stir.spots(lines(layout), stir.read(os.path.join(ART, "stir.tsv")) if layout == "lantern_row" else ())
    return got + ([("Fx_Motes", 0., 0., 0., 0., (0., 0.))] if layout == "lantern_row" else [])


def sections(layout, MAP, start, facing, daylight):
    """[(name, what puts it there, what else it is given, its key)] for everything in a map that isn't a line of its .tsv."""
    q = [("The player", you, (start, facing)), ("The air", air, (daylight,))] + [(n, f, ()) for n, f in SECTIONS["both"] + SECTIONS[layout]] + [("What stirs", stirring, (stirred(layout),)), ("The stains", stained, (stains.read(os.path.join(ART, "stains.tsv"), layout),)), ("The menu", menu, (MAP.split("/")[-1],))]
    around = (sorted(bodies.files()), FILES.mark(os.path.join(ROOT, "Content", "Data", "train.tsv")))   # which bodies there are; where the train runs
    return [(n, f, more, unchanged.key([f], LOOSE, (PLACES, more, around))) for n, f, more in q]


def lines(layout):
    with open(os.path.join(ART, layout + ".tsv")) as f:
        return [l.rstrip("\n") for l in f if l.strip()]


def ages(layout):
    """(the list of what Art/weather_map.py found out about every piece, a mark that changes when it or what is done with it does)"""
    path = os.path.join(ART, f"weather_{layout}.tsv")
    return path, unchanged.key([weather.tell], LOOSE, FILES.mark(path))


def level(layout, MAP, start, facing, daylight, afresh=True):
    """Puts a map together. Unless it is wanted afresh, whatever would come out as it already is, is left standing. Built.json has the names of the actors each part put down."""
    les, actors = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem), unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    there = EAL.does_asset_exist(MAP)
    was = built().get("map:" + layout) if there and not afresh else None
    if was and was["size"] != SCALE:
        was = None
    was = was or {"lines": [], "laid": "", "parts": {}, "size": SCALE}
    want, laid, rows, new = sections(layout, MAP, start, facing, daylight), unchanged.key([put_down], LOOSE, PLACES), lines(layout), any(not n.startswith("T_") for n in NEW)
    able = {}                                                          # what is standing already, by the line that put it there
    if was["laid"] == laid:
        for row, name in was["lines"]:
            q = row.split("\t")
            if name and not (q[0] == "mesh" and "SM_" + q[1] in NEW):
                able.setdefault(row, []).append(name)
    parts = {n: was["parts"][n] for n, _, _, k in want if not new and n in was["parts"] and was["parts"][n]["key"] == k}
    if len(parts) == len(want) == len(was["parts"]) and [r for r, name in was["lines"] if name] == rows == [r for r in rows if r in able] and was.get("aged") == ages(layout)[1]:
        return False                                                   # nothing in this map is different, so it isn't even opened
    if there:
        if not les.load_level(MAP):
            raise RuntimeError("The map could not be opened.")
    else:
        les.new_level(MAP)
    here = {str(a.get_name()): a for a in actors.get_all_level_actors() if a.actor_has_tag("KitBuilt")}
    parts = {n: p for n, p in parts.items() if all(a in here for a in p["actors"])}   # unless you have taken some of it away
    kept = []
    for row in rows:
        name = able[row].pop() if able.get(row) else None
        kept.append((row, name if name in here else None))
    stay = {name for _, name in kept if name} | {a for p in parts.values() for a in p["actors"]}
    for name, a in here.items():
        if name not in stay:
            actors.destroy_actor(a)
    def settle():
        world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        world.get_world_settings().set_editor_property("default_game_mode", walk_mode())
    attempt("The player in " + layout, settle)
    fresh = []
    def spawn(cls, at, rot=None, label="", folder="Kit"):
        a = actors.spawn_actor_from_class(cls, at, rot or unreal.Rotator())
        a.set_editor_property("tags", ["KitBuilt"])
        a.set_actor_label(label)
        a.set_folder_path(folder)
        fresh.append(a)
        return a
    def add(n, f, more, k):
        del fresh[:]
        failed = len(WRONG)
        attempt(n + " in " + layout, f, spawn, *more)
        if len(WRONG) == failed and not any(w.startswith(("Smoke: ", "Stirring: ", "Stains: ")) for w in WRONG):   # otherwise it is tried again next time
            parts[n] = {"key": k, "actors": list(fresh)}
    for q in want[:1]:
        if q[0] not in parts:
            add(*q)
    down = [(row, name or put_down(spawn, layout, row)) for row, name in kept]
    for q in want[1:]:
        if q[0] not in parts:
            add(*q)
    path, aged_as = ages(layout)
    failed = len(WRONG)
    attempt("The city's age in " + layout, weather.tell, rows, [here[a] if isinstance(a, str) else a for _, a in down], layout, path, unreal)
    called = lambda a: a if a is None or isinstance(a, str) else str(a.get_name())
    now = {"laid": laid, "aged": aged_as if len(WRONG) == failed else "", "size": SCALE, "lines": [(row, called(a)) for row, a in down], "parts": {n: {"key": p["key"], "actors": [called(a) for a in p["actors"]]} for n, p in parts.items()}}
    keep(BUILT, {k: v for k, v in built().items() if k != "map:" + layout})   # if it can't be saved, it is put together afresh next time
    if not les.save_current_level():
        raise RuntimeError("The level could not be saved.")
    keep(BUILT, dict(built(), **{"map:" + layout: now}))
    unreal.log("Kit: %s: %d things stayed as they were, %d were put down" % (layout, len(stay), sum(name is None for _, name in kept) + sum(len(p["actors"]) for n, p in parts.items() if p["actors"] and not isinstance(p["actors"][0], str))))
    return True


def art():
    """Every file that is brought in."""
    for d, ends in (("Textures", (".png", ".jpg")), ("Hud", ".png"), ("Menu", ".png"), ("Sounds", ".wav"), ("MySounds", ".wav"), ("Meshes", ".fbx"), ("Weapons", ".fbx"), ("Held", ".fbx"), ("Models", (".png", ".fbx"))):
        if os.path.isdir(os.path.join(ART, d)):
            for f in sorted(os.listdir(os.path.join(ART, d))):
                if f.endswith(ends):
                    yield os.path.join(ART, d, f)


def fingerprint():
    """Changes when anything would come out differently: init_unreal.py builds only then."""
    q = [(label(f), mark(f)) for f in art()] + [(m[0], sorted(lines(m[0])), [(n, k) for n, _, _, k in sections(*m)], ages(m[0])[1]) for m in MAPS]
    q += [part_key(*work) for _, *work in MATERIALS] + [part_key(("", hearing)), bodies.key(), bodies.BONES, bodies.limp_key(FILES.mark), unchanged.key([put_down], LOOSE, PLACES)]
    FILES.save()
    return hashlib.md5(repr(q).encode()).hexdigest()


def build(afresh=True):
    """afresh: draws every material and puts down both maps again, whether or not they are different. Files that haven't changed are never brought in twice."""
    del WRONG[:], MADE[:]
    NEW.clear()
    try:
        with open(FRESH) as f:
            NEW.update(json.load(f))
    except (OSError, ValueError):
        pass
    if afresh and os.path.exists(BUILT):
        os.remove(BUILT)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    unreal.SystemLibrary.execute_console_command(world, "Interchange.FeatureFlags.Import.FBX 0")
    carry_over()
    got = have()
    total = sum(got.get(label(f)) != mark(f) for f in art()) + len(MATERIALS) + 2 + len(MAPS)
    with unreal.ScopedSlowTask(total, "Building Delvers. Only what has changed is brought in.") as task:
        task.make_dialog(False)
        if total > 200:
            unreal.EditorLoadingAndSavingUtils.new_blank_map(False)    # no need to keep a whole city up to date with every model that comes in. level() opens the maps itself
            world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        n = 0
        for some in (textures, small_things):
            for step in some():
                before_file(step, n, world)
                n += 1
                task.enter_progress_frame(1, step)
        part("hearing", ("How far sounds carry", hearing))
        for name, *work in MATERIALS:
            task.enter_progress_frame(1, "Materials: " + name)
            part(name, *work)
        for step in meshes():
            before_file(step, n, world)
            n += 1
            task.enter_progress_frame(1, step)
        for step in bodies.bring_in(sys.modules[__name__]):
            task.enter_progress_frame(1, step)
        for m in MAPS:
            task.enter_progress_frame(1, "Placing " + m[0].replace("_", " "))
            level(*m, afresh)
    for f in (FRESH, DIARY):
        if os.path.exists(f):
            os.remove(f)
    FILES.save()
    unreal.log("Kit: built " + ", ".join(m[1] for m in MAPS))


if __name__ == "__main__":
    build()
