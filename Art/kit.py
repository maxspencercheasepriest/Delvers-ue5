"""The Delvers architectural kit. Every piece sits on a 4 m grid, 4 m storeys, origin at the bottom centre of its
front face, facing -Y in Blender. Shading is textures times vertex colour only, so it carries over to Unreal.
  python3 Art/kit.py export            write Art/Meshes/SM_*.fbx and placements for Unreal
  python3 Art/kit.py render out.png    render Lantern Row      (options: --cam NAME --w 1280 --spp 48 --near 90 --old)
  python3 Art/kit.py sheet out.png     render every piece on one sheet"""
import bpy, bmesh, json, math, mathutils.noise, os, random, sys
from mathutils import Vector as V, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); TEX = HERE + "/Textures/"; sys.path.append(HERE + "/../Content/Python")
import relief as RL, sheen as SH
pi, sin, cos = math.pi, math.sin, math.cos
#        metres per tile, metal, glow, tint
MATS = {"Brick": (4 / 3, 0, 0), "Stone": (2, 0, 0), "Ashlar": (8, 0, 0), "MossStone": (8, 0, 0), "GreatStone": (12, 0, 0), "Slate": (2, 0, 0), "Planks": (2, 0, 0), "Panel": (2, 0, 0), "TileWhite": (2, 0, 0), "TileGreen": (2, 0, 0), "TileFloor": (2, 0, 0), "Enamel": (2, 0, 0), "CarriageWood": (2, 0, 0), "Notices": (1, 0, 0), "Scraps": (1, 0, 0), "Posters": (1, 0, 0), "Plate": (2, .6, 0), "Corrugated": (2, .6, 0),
        "Cobble": (2, 0, 0), "Flesh": (2, 0, 0), "Growth": (2, 0, 0), "Earth": (2, 0, 0), "BoneWeb": (2, 0, 0), "BrickFlesh": (2, 0, 0), "IchorRock": (2, 0, 0), "Iron": (1, .35, 0), "Cloth": (2, 0, 0),
        "Window": (2, 0, 4.5), "Room": (1, 0, 3), "Lamp": (0, 0, 9), "Bulb": (0, 0, 9), "Gilt": (0, 1, 0), "Water": (0, 0, 0), "Paper": (0, 0, 0), "Dark": (0, 0, 0), "Glass": (2, 0, 0), "Pane": (2, 0, 0), "Canvas": (2, 0, 0), "Sky": (1, 0, .30), "IchorFluid": (4, 0, 0), "SewerWater": (4, 0, 0), "DeepWater": (4, 0, 0), "RiverWater": (4, 0, 0), "BloodWater": (4, 0, 0), "MineRock": (3.5, 0, 0), "CaveFlesh": (9, 0, .12), "CaveBone": (5, 0, .10), "CaveRock": (3.5, 0, 0), "SacCore": (3, 0, 1.5), "SacSkin": (3, 0, .1), "HeartFlesh": (2.4, 0, .04), "BadVein": (0, 0, 0), "HeartVein": (0, 0, 0), "Gut": (1.6, 0, 0), "Pus": (0, 0, 0), "Slime": (0, 0, 0), "OozeDark": (1.2, 0, 0), "OozeBlood": (1.2, 0, 0), "OozeHot": (1.2, 0, 1.), "FxPlume": (0, 0, 0), "FxSteam": (0, 0, 0), "FxMist": (0, 0, 0), "FxCeiling": (0, 0, 0), "FxAsh": (0, 0, 0), "FxEmber": (0, 0, 0), "FxDrip4": (0, 0, 0), "FxDrip40": (0, 0, 0), "FxMoth": (0, 0, 0), "FxMote": (0, 0, 0), "FxSpore": (0, 0, 0), "FxLeak": (0, 0, 0), "FxJet": (0, 0, 0), "FxPuddle": (0, 0, 0), "FxPool": (0, 0, 0), "FxVent": (0, 0, 0), "FxFall": (0, 0, 0), "CaveVein": (3, 0, .5), "CaveSac": (3, 0, 1.6), "FxBurst": (0, 0, 0),
        "Far": (0, 0, 1), "BlightFlesh": (1.7, 0, 0), "BlightSkin": (1.9, 0, 0), "BlightVein": (0, 0, 0), "BlightMucus": (0, 0, 0),
        "Blued": (.25, .9, 0), "Bright": (.25, .95, 0), "OldBrass": (.25, .9, 0), "GunWood": (.35, 0, 0), "RifleArt": (1, .35, 0), "Vial": (1, 0, 1.1), "Walnut": (.35, 0, 0), "Gunmetal": (.3, .85, 0), "Brass": (.3, .85, 0),
        "Flintlock": (1, 0, 0), "FlintlockB": (1, 0, 0), "FlintlockC": (1, 0, 0), "FlintlockD": (1, 0, 0), "FlintlockSteel": (1, .9, 0), "Krag": (1, 0, 0), "KragSteel": (1, .85, 0), "TripleGrip": (1, .30, 0), "TripleGold": (1, .85, 0), "TripleBarrel": (1, .35, 0), "TripleLock": (1, .45, 0), "Clockwork": (1, 0, 0), "ClockworkSteel": (1, .9, 0)}

def cull(m):
    t = m.node_tree; o = next(x for x in t.nodes if x.type == "OUTPUT_MATERIAL"); l = o.inputs["Surface"].links
    if not l: return m
    src = l[0].from_socket; g, tr, mx = t.nodes.new("ShaderNodeNewGeometry"), t.nodes.new("ShaderNodeBsdfTransparent"), t.nodes.new("ShaderNodeMixShader"); t.links.new(g.outputs["Backfacing"], mx.inputs[0]); t.links.new(src, mx.inputs[1]); t.links.new(tr.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o.inputs["Surface"]); return m
BORROWS = {"CaveVein": "Growth", "HeartFlesh": "Growth", "Gut": "CaveFlesh", "SacCore": "CaveSac", "FlintlockSteel": "Flintlock", "KragSteel": "Krag", "TripleGold": "TripleGrip", "ClockworkSteel": "Clockwork"}  # uses pictures something else already has, with its own size and glow
def material(n):
    m = bpy.data.materials.get("M_" + n)
    return m or (_material(n) if n in ("Pane", "Water", "SewerWater", "DeepWater", "RiverWater", "BloodWater") or n.startswith("Fx") else cull(_material(n)))
def fx_material(n):
    """What the moving materials look like, stopped."""
    m = bpy.data.materials.new("M_" + n); m.use_nodes = True; t = m.node_tree; b = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED"); L = t.links.new; N = lambda k: t.nodes.new("ShaderNode" + k)
    import sys as _s; _s.path.insert(0, HERE + "/../Content/Python"); import cave_life as CL
    if n in CL.PUFFS:
        k = CL.PUFFS[n]; i = N("TexImage"); i.image = bpy.data.images.load(TEX + "T_FxPuff_R.png", check_existing=True); i.image.colorspace_settings.name = "Non-Color"; v, w, dot, sp = N("VertexColor"), N("VertexColor"), N("VectorMath"), N("SeparateColor"); v.layer_name, w.layer_name, dot.operation = "Col", "Pick", "DOT_PRODUCT"; L(i.outputs[0], dot.inputs[0]); L(w.outputs[0], dot.inputs[1]); L(v.outputs[0], sp.inputs[0])
        a, c = N("Math"), N("Math"); a.operation, c.operation = "SUBTRACT", "MULTIPLY"; a.use_clamp = True; L(dot.outputs["Value"], a.inputs[0]); L(sp.outputs[1], a.inputs[1]); L(a.outputs[0], c.inputs[0]); e2 = N("Math"); e2.operation = "MULTIPLY"; e2.inputs[1].default_value = 1.5; L(sp.outputs[0], e2.inputs[0]); L(e2.outputs[0], c.inputs[1])
        d, d2, mx0, e, s, tr, mx = (N(q) for q in ("BsdfTranslucent", "BsdfDiffuse", "MixShader", "Emission", "AddShader", "BsdfTransparent", "MixShader")); [setattr(q.inputs["Color"], "default_value", (*k["colour"], 1)) for q in (d, d2)]; e.inputs[0].default_value = (*k["colour"], 1); e.inputs[1].default_value = k["own"]
        L(d.outputs[0], mx0.inputs[1]); L(d2.outputs[0], mx0.inputs[2]); L(mx0.outputs[0], s.inputs[0]); L(e.outputs[0], s.inputs[1]); L(c.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(s.outputs[0], mx.inputs[2]); L(mx.outputs[0], next(x for x in t.nodes if x.type == "OUTPUT_MATERIAL").inputs["Surface"]); return m
    if n in CL.SMOKE:
        strong, _, tint, own, size, _ = CL.SMOKE[n]
        def math_(op, a, c=None, clamp=False):
            q = N("Math"); q.operation = op; q.use_clamp = clamp
            for i, v in enumerate((a, c)):
                if v is not None: setattr(q.inputs[i], "default_value", v) if isinstance(v, (int, float)) else L(v, q.inputs[i])
            return q.outputs[0]
        uv = N("UVMap"); xyz = N("SeparateXYZ"); L(uv.outputs[0], xyz.inputs[0]); inf = N("ObjectInfo")
        def cloud(k, o):
            c = N("CombineXYZ"); L(math_("ADD", math_("MULTIPLY", xyz.outputs[0], size[0] * k), math_("MULTIPLY", inf.outputs["Random"], o)), c.inputs[0]); L(math_("ADD", math_("MULTIPLY", xyz.outputs[1], size[1] * k), o), c.inputs[1]); i = N("TexImage"); i.image = bpy.data.images.load(TEX + "T_FxCloud_R.png", check_existing=True); i.image.colorspace_settings.name = "Non-Color"; L(c.outputs[0], i.inputs[0]); return i.outputs[0]
        edge = lambda q: math_("MULTIPLY", math_("MULTIPLY", q, math_("SUBTRACT", 1., q)), 4., True); a = math_("SUBTRACT", math_("MULTIPLY", math_("MULTIPLY", cloud(1, 7.3), cloud(2.3, 3.1)), 2.7), .16, True); a = math_("MULTIPLY", math_("MULTIPLY", a, math_("POWER", edge(xyz.outputs[0]), 1.4)), math_("MULTIPLY", math_("POWER", edge(xyz.outputs[1]), 1.1), strong)); d = N("BsdfTranslucent"); d2 = N("BsdfDiffuse"); mx0 = N("MixShader"); [setattr(q.inputs["Color"], "default_value", (*tint, 1)) for q in (d, d2)]; L(d.outputs[0], mx0.inputs[1]); L(d2.outputs[0], mx0.inputs[2]); e = N("Emission"); e.inputs[0].default_value = (*tint, 1); e.inputs[1].default_value = own; s = N("AddShader"); L(mx0.outputs[0], s.inputs[0]); L(e.outputs[0], s.inputs[1]); tr = N("BsdfTransparent"); mx = N("MixShader"); L(a, mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(s.outputs[0], mx.inputs[2]); L(mx.outputs[0], next(x for x in t.nodes if x.type == "OUTPUT_MATERIAL").inputs["Surface"]); return m
    c, e, r = {"FxAsh": ((.30, .28, .27), .02, .9), "FxEmber": ((1, .25, .05), 5, .8)}.get(n, ((.32, .055, .010), .35, .08)); b.inputs["Base Color"].default_value = b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = e; b.inputs["Roughness"].default_value = r; return m
def soak(b, much):
    """Lets light into a material as far as breath.py says it gets into flesh."""
    import breath as BR
    b.inputs["Subsurface Weight"].default_value = much; b.inputs["Subsurface Radius"].default_value = BR.FLESH["REACH"]; b.inputs["Subsurface Scale"].default_value = BR.FLESH["FAR"] / 100
def blight_material(n):
    """The corruption's four materials, stopped at one moment. In Unreal: blight_materials() in build_lantern_row.py, with the numbers in cave_life.py and breath.py."""
    import breath as BR, cave_life as CL
    m = bpy.data.materials.new("M_" + n); m.use_nodes = True; t = m.node_tree; b = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED"); L = t.links.new; N = lambda k, **v: (lambda x: [setattr(x, a, w) for a, w in v.items()] and x or x)(t.nodes.new("ShaderNode" + k)); vc = N("VertexColor", layer_name="Col")
    def img(q, cs): i = N("TexImage"); i.image = bpy.data.images.load(TEX + q, check_existing=True); i.image.colorspace_settings.name = cs; return i.outputs[0]
    def sum_(op, a, c=0.):
        x = N("Math", operation=op); [L(q, x.inputs[i]) if hasattr(q, "node") else setattr(x.inputs[i], "default_value", q) for i, q in enumerate((a, c))]; return x.outputs[0]
    if n == "BlightVein":  # light running along it: cave_life.running
        uv, xyz = N("UVMap"), N("SeparateXYZ"); L(uv.outputs[0], xyz.inputs[0]); q = sum_("FRACT", sum_("ADD", sum_("DIVIDE", xyz.outputs[1], CL.RUN[0]), .35)); glow = sum_("ADD", sum_("MULTIPLY", sum_("POWER", q, CL.RUN[2]), 1 - CL.RUN[3]), CL.RUN[3]); dim = N("VectorMath", operation="SCALE"); dim.inputs["Scale"].default_value = .22
        L(vc.outputs[0], dim.inputs[0]); L(dim.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .18; L(vc.outputs[0], b.inputs["Emission Color"]); L(sum_("MULTIPLY", sum_("MULTIPLY", glow, vc.outputs["Alpha"]), CL.RUN[4]), b.inputs["Emission Strength"]); return m
    if n == "BlightMucus": L(vc.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .06; b.inputs["Transmission Weight"].default_value = .75; b.inputs["IOR"].default_value = 1.36; return m
    pic = "T_Growth_" if n == "BlightFlesh" else "T_SacSkin_"; mx = N("VectorMath", operation="MULTIPLY"); L(img("T_Growth_B.png", "sRGB"), mx.inputs[0]); L(vc.outputs[0], mx.inputs[1]); L(mx.outputs[0], b.inputs["Base Color"]); R = img(pic + "R.png", "Non-Color"); wet = BR.WET[pic[2:-1]]; L(sum_("ADD", sum_("MULTIPLY", R, wet[0]), wet[1]), b.inputs["Roughness"]); nm = N("NormalMap"); L(img(pic + "N.png", "Non-Color"), nm.inputs["Color"]); nm.inputs["Strength"].default_value = BR.BUMPS; L(nm.outputs[0], b.inputs["Normal"])
    soak(b, BR.FLESH["SHOWS"] if n == "BlightFlesh" else 0.); b.inputs["Coat Weight"].default_value = .35; b.inputs["Coat Roughness"].default_value = .12
    if n == "BlightSkin":  # what comes through it from behind: THROUGH_SKIN
        c = N("CombineColor"); [L(sum_("MULTIPLY", sum_("EXPONENT", sum_("MULTIPLY", sum_("ADD", sum_("MULTIPLY", R, BR.SKIN["VEINS"]), BR.SKIN["THIN"]), -k)), BR.SKIN["LIGHT"]), c.inputs[i]) for i, k in enumerate(BR.SKIN["TAKES"])]
        tr, both, out = N("BsdfTranslucent"), N("AddShader"), next(x for x in t.nodes if x.type == "OUTPUT_MATERIAL"); see, mix = N("BsdfTransparent"), N("MixShader"); L(c.outputs[0], tr.inputs[0]); L(b.outputs[0], both.inputs[0]); L(tr.outputs[0], both.inputs[1])
        L(sum_("MINIMUM", sum_("ADD", R, .58), .97), mix.inputs[0]); L(see.outputs[0], mix.inputs[1]); L(both.outputs[0], mix.inputs[2]); L(mix.outputs[0], out.inputs[0])
    return m
def _material(n):
    m = bpy.data.materials.get("M_" + n)
    if m: return m
    if n.startswith("Fx"): return fx_material(n)
    if n.startswith("Blight"): return blight_material(n)
    if n == "Far":  # nothing lights it: the colours are what you see
        import cave_life as CL; m = bpy.data.materials.new("M_Far"); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); vc, g, e, o = (t.nodes.new("ShaderNode" + k) for k in ("VertexColor", "Gamma", "Emission", "OutputMaterial")); vc.layer_name = "Col"; g.inputs[1].default_value = CL.FAR["curve"]; e.inputs[1].default_value = CL.FAR["bright"] * CL.FAR["all"]
        t.links.new(vc.outputs[0], g.inputs[0]); t.links.new(g.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], o.inputs[0]); return m
    if n in ("SewerWater", "DeepWater", "RiverWater", "BloodWater"):  # murky, but you can see the step under it
        m = bpy.data.materials.new("M_" + n); m.use_nodes = True; t = m.node_tree; b = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (.075, .0035, .0030, 1) if n == "BloodWater" else (.010, .015, .015, 1) if n == "DeepWater" else (.020, .016, .009, 1); b.inputs["Roughness"].default_value = .05; b.inputs["IOR"].default_value = 1.33; b.inputs["Alpha"].default_value = .72 if n == "SewerWater" else .97 if n == "BloodWater" else .9
        g, i, q, nm = (t.nodes.new("ShaderNode" + x) for x in ("NewGeometry", "TexImage", "VectorMath", "NormalMap")); i.image = bpy.data.images.load(TEX + "T_Ripple_N.png", check_existing=True); i.image.colorspace_settings.name = "Non-Color"; q.operation = "SCALE"; q.inputs["Scale"].default_value = 1 / (1.7 if n == "SewerWater" else 6.); t.links.new(g.outputs["Position"], q.inputs[0]); t.links.new(q.outputs[0], i.inputs[0]); t.links.new(i.outputs[0], nm.inputs["Color"]); nm.inputs["Strength"].default_value = .35; t.links.new(nm.outputs[0], b.inputs["Normal"]); return m
    if n == "MineRock":  # the rock runs straight through, and turns to flesh where the second colour says so
        m = bpy.data.materials.new("M_" + n); m.use_nodes = True; t = m.node_tree; b = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED"); L = t.links.new; N = lambda k, **v: (lambda x: [setattr(x, a, w) for a, w in v.items()] and x or x)(t.nodes.new("ShaderNode" + k)); g, vc, sp = N("NewGeometry"), N("VertexColor", layer_name="Col"), N("SeparateColor"); L(vc.outputs[0], sp.inputs[0]); got = {}
        for w, size in (("CaveRock", 3.5), ("CaveFlesh", 4.)):
            q = N("VectorMath", operation="SCALE"); q.inputs["Scale"].default_value = 1 / size; L(g.outputs["Position"], q.inputs[0])
            for c in "BR": i = N("TexImage", projection="BOX", projection_blend=.4); i.image = bpy.data.images.load(f"{TEX}T_{w}_{c}.png", check_existing=True); i.image.colorspace_settings.name = "sRGB" if c == "B" else "Non-Color"; L(q.outputs[0], i.inputs[0]); got[w, c] = i.outputs[0]
        r = N("MapRange", interpolation_type="SMOOTHSTEP"); r.inputs[1].default_value = .30; r.inputs[2].default_value = .70; L(sp.outputs[1], r.inputs[0])
        for c, to in (("B", "Base Color"), ("R", "Roughness")): x = N("Mix", data_type="RGBA"); L(r.outputs[0], x.inputs[0]); L(got["CaveRock", c], x.inputs[6]); L(got["CaveFlesh", c], x.inputs[7]); y = N("VectorMath", operation="SCALE"); L(x.outputs[2], y.inputs[0]); L(sp.outputs[0], y.inputs["Scale"]) if c == "B" else None; y.inputs["Scale"].default_value = 1; L(y.outputs[0], b.inputs[to])
        bw = N("RGBToBW"); L(b.inputs["Base Color"].links[0].from_socket, bw.inputs[0]); u = N("Bump"); u.inputs["Strength"].default_value = .6; u.inputs["Distance"].default_value = .15; L(bw.outputs[0], u.inputs["Height"]); L(u.outputs[0], b.inputs["Normal"]); return m
    if n.startswith("Ooze"): m = bpy.data.materials.new("M_" + n); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); c = (.012, .008, .010) if n == "OozeDark" else (.11, .004, .003) if n == "OozeBlood" else (.55, .07, .008); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = .08; b.inputs["Emission Color"].default_value = (1, .17, .02, 1); b.inputs["Emission Strength"].default_value = 0 if n != "OozeHot" else .16; return m
    m = bpy.data.materials.new("M_" + n); m.use_nodes = True; t = m.node_tree; b = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED"); L = t.links.new
    _, metal, glow = MATS[n]; b.inputs["Metallic"].default_value = metal
    flat = {"Lamp": ((1, .36, .085), .5), "Room": ((.34, .16, .055), .2), "Gilt": ((.50, .33, .12), .38), "Water": ((.006, .007, .007), .035), "Paper": ((.20, .165, .11), .85), "Dark": ((.004, .004, .005), .9), "BadVein": ((.105, .030, .098), .15), "HeartVein": ((.105, .030, .098), .15), "Pus": ((.42, .32, .11), .16), "Slime": ((.17, .15, .045), .05)}
    if n == "Bulb":  # how brightly each burns is worked out in mesh(), --t seconds in
        import lamps as LA; c = [v ** 1.25 for v in LA.LOOKS["Gold"]]; b.inputs["Base Color"].default_value = (.05, .04, .03, 1); b.inputs["Roughness"].default_value = .15; b.inputs["Emission Strength"].default_value = 1.5 * LA.glows("Gold")
        a, q = t.nodes.new("ShaderNodeAttribute"), t.nodes.new("ShaderNodeVectorMath"); a.attribute_name = "Burn"; q.operation = "MULTIPLY"; q.inputs[1].default_value = c; L(a.outputs["Vector"], q.inputs[0]); L(q.outputs[0], b.inputs["Emission Color"]); return m
    if n in flat:
        c, r = flat[n]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r
        if glow: b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = glow
        return m
    def img(k, cs):
        i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(f"{TEX}T_{n}Wide_{k}.jpg" if n in RL.WIDE or n in RL.BIG else f"{TEX}T_{n}_{k}.jpg" if n in ("Notices", "Scraps") else TEX + next(q for q in (f"T_{BORROWS.get(n, n)}_{k}{e}" for e in (".png", ".jpg")) if os.path.exists(TEX + q)), check_existing=True); i.image.colorspace_settings.name = cs; return i
    if n in ("SacCore", "SacSkin"):  # a see-through skin round a soft glow that is gone by its edge: the same sums as build_lantern_row.yolk and skin
        import importlib.util; q = importlib.util.spec_from_file_location("cave_life", HERE + "/../Content/Python/cave_life.py"); CL = importlib.util.module_from_spec(q); q.loader.exec_module(CL)
        node = lambda k, **v: (lambda x: [setattr(x, a, w) for a, w in v.items()] and x or x)(t.nodes.new("ShaderNode" + k))
        def sum_(op, a, c):
            x = node("Math", operation=op); [L(q, x.inputs[i]) if hasattr(q, "node") else setattr(x.inputs[i], "default_value", q) for i, q in enumerate((a, c))]; return x.outputs[0]
        face = lambda e: sum_("SUBTRACT", 1., sum_("POWER", node("LayerWeight").outputs["Facing"], e)); vc = node("VertexColor", layer_name="Col"); mx = node("VectorMath", operation="MULTIPLY"); L(img("B", "sRGB").outputs[0], mx.inputs[0]); L(vc.outputs[0], mx.inputs[1])
        L(mx.outputs[0], b.inputs["Base Color"]); L(mx.outputs[0], b.inputs["Emission Color"])
        if n == "SacCore":
            b.inputs["Roughness"].default_value = .6
            c = node("Mix", data_type="RGBA"); am = node("VectorMath", operation="SCALE"); am.inputs[0].default_value = CL.AMBER; sp = node("SeparateColor"); L(vc.outputs[0], sp.inputs[0]); L(sp.outputs[0], am.inputs["Scale"]); c.inputs[0].default_value = .75; L(mx.outputs[0], c.inputs[6]); L(am.outputs[0], c.inputs[7]); L(c.outputs[2], b.inputs["Emission Color"])
            L(sum_("MULTIPLY", sum_("POWER", face(1.), 2.4), CL.YOLK), b.inputs["Emission Strength"]); return m
        b.inputs["Roughness"].default_value = .16; L(sum_("MULTIPLY", sum_("POWER", face(1.), 1.5), CL.SKIN), b.inputs["Emission Strength"]); nm = node("NormalMap"); L(img("N", "Non-Color").outputs[0], nm.inputs["Color"]); L(nm.outputs[0], b.inputs["Normal"])
        a = sum_("SUBTRACT", sum_("ADD", img("R", "Non-Color").outputs[0], CL.MILK), sum_("MULTIPLY", face(1.6), CL.MILK)); L(sum_("MINIMUM", sum_("MAXIMUM", a, 0.), 1.), b.inputs["Alpha"]); return m
    src = n; n = "Glass" if n == "Pane" else n
    run = None
    if n in ("Ashlar", "MossStone", "GreatStone"):  # the pattern runs on from one piece to the next: each is shifted by where it stands (place() works that out)
        uvn, at, sc_, ad = t.nodes.new("ShaderNodeUVMap"), t.nodes.new("ShaderNodeAttribute"), t.nodes.new("ShaderNodeVectorMath"), t.nodes.new("ShaderNodeVectorMath"); at.attribute_type = "OBJECT"; at.attribute_name = "shift"; sc_.operation = "SCALE"; sc_.inputs["Scale"].default_value = 1 / MATS[n][0]; L(at.outputs["Vector"], sc_.inputs[0]); L(uvn.outputs[0], ad.inputs[0]); L(sc_.outputs[0], ad.inputs[1]); run = ad.outputs[0]
    elif n in RL.WIDE:  # the same, but which way it runs on depends on which way the face looks: WHICH in build_lantern_row.py
        def op(k, a, c, f=None):
            q = t.nodes.new("ShaderNodeVectorMath"); q.operation = k; L(a, q.inputs[0])
            if isinstance(c, float): q.inputs["Scale"].default_value = c
            else: L(c, q.inputs[1])
            return q.outputs[0]
        def at(k): q = t.nodes.new("ShaderNodeAttribute"); q.attribute_type = "OBJECT"; q.attribute_name = k; return q.outputs["Vector"]
        def pick(a, c, over):
            g, x = t.nodes.new("ShaderNodeMath"), t.nodes.new("ShaderNodeMix"); g.operation = "GREATER_THAN"; g.inputs[1].default_value = over; L(way.outputs["Alpha"], g.inputs[0]); x.data_type = "VECTOR"; L(g.outputs[0], x.inputs[0]); L(a, x.inputs[4]); L(c, x.inputs[5]); return x.outputs[1]
        way = t.nodes.new("ShaderNodeVertexColor"); way.layer_name = "Col"; small, wide = RL.WIDE[n]
        run = op("ADD", op("SCALE", t.nodes.new("ShaderNodeUVMap").outputs[0], small / wide), op("SCALE", pick(pick(at("shift_f"), at("shift_y"), .25), at("shift"), .75), 1 / wide))
    B, N, R = img("B", "sRGB"), img("N", "Non-Color"), img("R", "Non-Color")
    if run: [L(run, q.inputs[0]) for q in (B, N, R)]
    vc = t.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"; mx = t.nodes.new("ShaderNodeVectorMath"); mx.operation = "MULTIPLY"
    L(B.outputs[0], mx.inputs[0]); L(vc.outputs[0], mx.inputs[1]); L(mx.outputs[0], b.inputs["Base Color"]); look = SH.looks(n, BORROWS.get(n)); dl = t.nodes.new("ShaderNodeMath"); dl.operation = "MULTIPLY_ADD"; dl.use_clamp = True; L(R.outputs[0], dl.inputs[0]); dl.inputs[1].default_value, dl.inputs[2].default_value = look["DullBy"], look["DullTo"]; L(dl.outputs[0], b.inputs["Roughness"]); b.inputs["Specular IOR Level"].default_value = look["Glint"]
    if n in SH.RUSTS: me = t.nodes.new("ShaderNodeMapRange"); me.interpolation_type = "SMOOTHSTEP"; me.inputs[1].default_value, me.inputs[2].default_value, me.inputs[3].default_value, me.inputs[4].default_value = look["Bare"] - .07, look["Bare"] + .07, SH.RUSTS[n][0], 0.; L(dl.outputs[0], me.inputs[0]); L(me.outputs[0], b.inputs["Metallic"])
    s = t.nodes.new("ShaderNodeSeparateColor"); inv = t.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1; c = t.nodes.new("ShaderNodeCombineColor"); nm = t.nodes.new("ShaderNodeNormalMap")
    L(N.outputs[0], s.inputs[0]); L(s.outputs[0], c.inputs[0]); L(s.outputs[1], inv.inputs[1]); L(inv.outputs[0], c.inputs[1]); L(s.outputs[2], c.inputs[2]); fl = t.nodes.new("ShaderNodeMix"); fl.data_type = "VECTOR"; fl.clamp_factor = True; fl.inputs[0].default_value = look["Bumps"]; fl.inputs[4].default_value = (.5, .5, 1.); L(c.outputs[0], fl.inputs[5]); out = fl.outputs[1]
    if n in RL.MICRO:  # the grain you see close up
        num, pic = RL.fine(n); uv = t.nodes.new("ShaderNodeVectorMath"); uv.operation = "SCALE"; uv.inputs["Scale"].default_value = num["MicroZoom"]; L(run if run else t.nodes.new("ShaderNodeUVMap").outputs[0], uv.inputs[0]); g = t.nodes.new("ShaderNodeTexImage"); g.image = bpy.data.images.load(TEX + pic + ".png", check_existing=True); g.image.colorspace_settings.name = "Non-Color"; L(uv.outputs[0], g.inputs[0]); q = num["MicroMuch"]; ma = t.nodes.new("ShaderNodeVectorMath"); ma.operation = "MULTIPLY_ADD"; L(g.outputs[0], ma.inputs[0]); ma.inputs[1].default_value = (q, -q, 0); L(out, ma.inputs[2]); ad = t.nodes.new("ShaderNodeVectorMath"); L(ma.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = (-q / 2, q / 2, 0); out = ad.outputs[0]
    L(out, nm.inputs["Color"]); L(nm.outputs[0], b.inputs["Normal"])
    if src == "Pane":  # dirty glass you can see through: thicker grime where the texture is lighter
        bw = t.nodes.new("ShaderNodeRGBToBW"); mr = t.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = .008; mr.inputs[2].default_value = .09; mr.inputs[3].default_value = .10; mr.inputs[4].default_value = .62; L(B.outputs[0], bw.inputs[0]); L(bw.outputs[0], mr.inputs[0]); L(mr.outputs[0], b.inputs["Alpha"])
    if n == "Growth":  # patches of it have gone nearly black: cave_life.gone_dark
        import cave_life as CL
        def m_(o, *a): x = t.nodes.new("ShaderNodeMath"); x.operation = o; [L(q, x.inputs[i]) if hasattr(q, "node") else setattr(x.inputs[i], "default_value", q) for i, q in enumerate(a)]; return x.outputs[0]
        x = t.nodes.new("ShaderNodeSeparateXYZ"); L(t.nodes.new("ShaderNodeNewGeometry").outputs["Position"], x.inputs[0]); x, y, z = x.outputs[0], m_("MULTIPLY", x.outputs[1], -1.), x.outputs[2]; S_ = lambda *a: m_("SINE", m_("ADD", *a)); M_ = lambda a, c: m_("MULTIPLY", a, c)
        q = m_("ADD", M_(m_("ADD", S_(M_(x, .9), M_(m_("SINE", M_(y, .55)), 1.7)), S_(m_("ADD", M_(y, .8), M_(z, 1.1)), M_(m_("SINE", M_(x, .6)), 1.3))), .25), .5); e = t.nodes.new("ShaderNodeMapRange"); e.interpolation_type = "SMOOTHSTEP"; e.inputs[1].default_value = .35; e.inputs[2].default_value = .65; L(q, e.inputs[0])
        g = t.nodes.new("ShaderNodeMix"); g.data_type = "VECTOR"; g.inputs[4].default_value = (1, 1, 1); g.inputs[5].default_value = CL.GONE; L(e.outputs[0], g.inputs[0]); j = t.nodes.new("ShaderNodeVectorMath"); j.operation = "MULTIPLY"; L(mx.outputs[0], j.inputs[0]); L(g.outputs[1], j.inputs[1]); L(j.outputs[0], b.inputs["Base Color"])
        import breath as BR  # light sinks into it, but hardly into the black patches
        soak(b, BR.FLESH["SHOWS"]); L(m_("MULTIPLY", m_("SUBTRACT", 1., M_(e.outputs[0], 1. - BR.FLESH["BLACK"])), BR.FLESH["SHOWS"]), b.inputs["Subsurface Weight"])
    if n in ("Growth", "CaveVein", "HeartFlesh", "Gut"): b.inputs["Coat Weight"].default_value = .3; b.inputs["Coat Roughness"].default_value = .2
    if glow: L(mx.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = glow
    return m

FINE = {"Blued", "Bright", "OldBrass", "GunWood", "Walnut", "Gunmetal", "Brass"}          # what guns and other things held up to your eyes are made of
FLESHY = {"Growth", "CaveVein", "HeartFlesh", "Gut", "CaveFlesh", "BadVein", "HeartVein", "Slime", "Pus", "IchorFluid", "CaveBone", "CaveSac", "SacCore", "SacSkin", "BoneWeb", "MineRock"}   # has shapes of its own
def sides(r, off, most):
    """How many sides a circle needs for its flats to be no further than this off the true round."""
    return min(most, math.ceil(pi / math.acos(max(-1., 1 - off / r)))) if r > off else 3
def rounder(n, r, mat):
    """How many sides something round gets: enough that you don't see corners on it. Square things, and six-sided ones as thick as your arm, stay as they are."""
    if n < 5 or n < 7 and r > .06 or mat in FLESHY or mat.startswith(("Blight", "Fx", "Ooze")) or r < .004: return n
    return max(n, sides(r, max(.00015, r * .004), 40) if mat in FINE else max(12 if n >= 8 and r > .02 else 0, sides(r, .002, 40)))
def around(r, n):
    """The same for half a circle, as over a doorway: an even number, so that there is a top."""
    return max(n, 2 * math.ceil(sides(r, .002, 80) / 4))
def eased(pts, sharp=72., off=.0012, thick=None):
    """Takes the corners out of a bent line, [vectors], and says for each new point how far along the old line it is. A corner sharper than `sharp` degrees was meant, and stays.
    It never goes outside the old line, so nothing comes to stand out further than it did. off: how far the short straight bits may be from the curve. thick: a pipe's radius, which says how tightly it bends."""
    n = len(pts); ring = n > 4 and (pts[0] - pts[-1]).length < 1e-6; out = []; was = list(range(n))
    if ring: m = (pts[0] + pts[1]) / 2; pts = [m] + list(pts[1:-1]) + [pts[0], m]; was = [.5] + list(range(1, n - 1)) + [n - 1, n - .5]
    for i, q in enumerate(pts):
        if i in (0, len(pts) - 1): out.append((q, was[i])); continue
        a, b = pts[i - 1] - q, pts[i + 1] - q; la, lb = a.length, b.length
        turn = 180 - math.degrees(a.angle(b)) if la > 1e-6 and lb > 1e-6 else 0
        if not 8 < turn < sharp: out.append((q, was[i])); continue
        d = min(la * .5, lb * .5, thick * (12 if turn < 60 else 3.5) if thick else 9.); A, B = q + a * (d / la), q + b * (d / lb); wa, wb = was[i] + (was[i - 1] - was[i]) * d / la, was[i] + (was[i + 1] - was[i]) * d / lb; R = d / math.tan(math.radians(turn / 2)); k = min(12, math.ceil(math.radians(turn) / (2 * math.acos(max(.7, 1 - off / R)))))
        for j in range(k + 1):
            t = j / k; p = A * (1 - t) ** 2 + q * (2 * t * (1 - t)) + B * t * t
            if not out or (p - out[-1][0]).length > 1e-6: out.append((p, wa * (1 - t) ** 2 + was[i] * 2 * t * (1 - t) + wb * t * t))
    return [p for p, _ in out], [w for _, w in out]
def facing(ax, own, mat):
    """Which way a face looks, for the material to know how to run its picture on from piece to piece: see WHICH in build_lantern_row.py."""
    return 1. if own or mat not in RUNS_ON else (.5, 1., 0.)[ax]
try: SEAMS = {n: [tuple(q) for q in v] for n, v in json.load(open(HERE + "/seams.json")).items()}   # where pieces meet flush: see seams.py
except FileNotFoundError: SEAMS = {}
HARD = {"Brick", "Stone", "Ashlar", "MossStone", "GreatStone", "Slate", "Planks", "Panel", "Iron", "Plate", "Gilt", "OldBrass", "Gunmetal", "Enamel", "CarriageWood", "Corrugated", "TileWhite", "TileGreen", "TileFloor", "Paper"}
SOFT = {"Growth", "CaveVein", "HeartFlesh", "Gut", "CaveFlesh"}
def bevel(least): """How far the edges of something this thick are cut back, m."""; return min(.055, least * .17)
def outline(prof, flat_start=True, flat_end=True, least=.04):
    """A turned shape's outline, [(radius, height)], with its sharp outside corners cut off, and which way each stretch is lit at its two ends."""
    d = lambda a, b: (lambda x, y: (x / (math.hypot(x, y) or 1), y / (math.hypot(x, y) or 1), math.hypot(x, y)))(b[0] - a[0], b[1] - a[1]); n = len(prof); out, cut = [], set()
    for i, q in enumerate(prof):
        a = d(prof[i - 1], q) if i else (1, 0, 1) if flat_start else None; b = d(q, prof[i + 1]) if i < n - 1 else (-1, 0, 1) if flat_end else None
        c = min(.02, q[0] * .2, *(k[2] * .3 for k in (a, b) if k)) if a and b else 0
        if c >= .004 and q[0] > least and a[0] * b[1] - a[1] * b[0] > .7: out.append((q[0] - a[0] * c, q[1] - a[1] * c)); cut.add(len(out) - 1); out.append((q[0] + b[0] * c, q[1] + b[1] * c))
        else: out.append(q)
    way = [(lambda k: (k[1], -k[0]))(d(a, b)) for a, b in zip(out, out[1:])]; lit = []
    for i, w in enumerate(way):
        e = []
        for j, end in ((i - 1, 0), (i + 1, 1)):
            o = way[j] if 0 <= j < len(way) else None
            if i in cut: e.append(o or ((0, 1) if end else (0, -1)))
            elif o is None or j in cut or o[0] * w[0] + o[1] * w[1] < .79: e.append(w)
            else: k = (o[0] + w[0], o[1] + w[1]); h = math.hypot(*k); e.append((k[0] / h, k[1] / h))
        lit.append(e)
    return out, lit
RUNS_ON = {"Brick", "Cobble", "Stone", "Slate", "Planks", "Earth", "IchorRock", "BrickFlesh", "BoneWeb", "Corrugated", "Iron", "Plate", "Ashlar", "MossStone", "GreatStone", "TileWhite", "TileGreen", "TileFloor"}
class P:
    """Collects faces for one piece."""
    sheet = .001
    def __init__(s, name): s.clear = name.endswith("_Clear"); s.name, s.v, s.f, s.m, s.c, s.sm, s.uv, s.rnd = name, [], [], [], [], [], [], random.Random(name); s.lean = {}; s.held = {}; s.letters = set(); s.seams = SEAMS.get(name, ()); s.soft = name in MELT; s.ropes, s.fine = [], []
    def big(s):
        """The stone for large plain surfaces: great blocks for the cathedral, mossy below ground and by the water, pale everywhere else."""
        n = s.name; return "GreatStone" if n.startswith(("Minster", "Cathedral")) else "MossStone" if n.startswith(("Canal", "Tunnel", "Delve", "Shaft", "Cut_", "Pend", "Viaduct", "Arch_")) else "Ashlar"
    def face(s, pts, mat, shade=1., smooth=False, uv=None, out=None, both=None):
        """Unreal only draws the front of a face. Solid shapes pass `out`, a point the face must look away from. Anything
        else is a thin sheet and gets a second face on its back, a millimetre behind."""
        pts = [V(q) for q in pts]
        if mat == "Stone" and sorted(max(q[k] for q in pts) - min(q[k] for q in pts) for k in range(3))[1] > 1.5: mat = s.big()
        n = V((0, 0, 0)); c = sum(pts, V((0, 0, 0))) / len(pts)
        for a, b in zip(pts, pts[1:] + pts[:1]): n += (a - c).cross(b - c)
        if out is not None and n.dot(c - V(out)) < 0: s._add(pts[::-1], mat, shade[::-1] if isinstance(shade, list) else shade, smooth, uv[::-1] if uv else uv)
        elif not (len(pts) == 4 and both is not False and out is None): s._add(pts, mat, shade, smooth, uv)
        if len(pts) == 4 and both is not False and out is None and n.length > 1e-12 and abs((pts[3] - pts[0]).dot(n.normalized()) - (pts[1] - pts[0]).dot(n.normalized()) - (pts[2] - pts[1]).dot(n.normalized()) + 0) > 1e-5:  # bent sheet: same crease front and back
            for t in ((0, 1, 2), (0, 2, 3)): s._sheet([pts[i] for i in t], mat, shade, smooth, [uv[i] for i in t] if uv else None)
            return
        if len(pts) == 4 and both is not False and out is None: s._add(pts, mat, shade, smooth, uv)
        if (both is None and out is None and mat != "Pane") or both:
            d = n.normalized() * -s.sheet if n.length > 1e-12 else V((0, 0, 0)); s._add([q + d for q in pts][::-1], mat, shade[::-1] if isinstance(shade, list) else shade, smooth, uv[::-1] if uv else uv)
    def pane(s, pts, size, at=None, behind=True):
        """Lit glass with a room behind it: see Content/Python/rooms.py. size: the whole window's left, right, foot and top (m), also if this is only one of its panes. at: turns a corner into (along, up),
        if the window doesn't lie along x. It is told how big it is by its colour, so nothing may tint it. behind: its back glows as it always did."""
        a, b, lo, hi = size; at = at or (lambda q: (q[0], q[2])); n = s.rooms = getattr(s, "rooms", -1) + (size != getattr(s, "roomed", None)); s.roomed = size; uv = [((u - (a + b) / 2), w - lo) for u, w in map(at, pts)]
        s.face(pts, "Room", [(min(1, (hi - lo) / 8), min(1, (b - a) / 8), (n * 7 % 16) / 15, 1)] * len(pts), uv=uv, both=False)
        if behind: q = [V(p) for p in pts]; d = (q[1] - q[0]).cross(q[2] - q[1]).normalized() * -s.sheet; s.face([p + d for p in q][::-1], "Window", .7, both=False)
    def light(s, i, ns):
        """The way each corner of face i is lit. Kept with how the face lay at the time, so that it follows if the piece is turned afterwards."""
        if s.soft: return
        s.held[i] = f = s.lie(i)
        if f is not None: n = f.col[2]; s.lean[i] = [q if q is not None and q.dot(n) > .2 else n for q in ns]     # (one that would look away from its own face is lit flat)
    def lie(s, i):
        q = [s.v[k] for k in s.f[i]]; x = max((b - a for a, b in zip(q, q[1:] + q[:1])), key=lambda d: d.length); n = V((0, 0, 0)); c = sum(q, V((0, 0, 0))) / len(q)
        for a, b in zip(q, q[1:] + q[:1]): n += (a - c).cross(b - c)
        if n.length < 1e-14 or x.length < 1e-9: return None
        n.normalize(); x = (x - n * x.dot(n)).normalized(); return Matrix((x, n.cross(x), n)).transposed()
    def lit(s, i):
        a, b = s.held.get(i), s.lie(i)
        if a is None or b is None: return s.lean[i]
        M = b @ a.transposed(); return [M @ V(q) if q else None for q in s.lean[i]]
    def _sheet(s, pts, mat, shade, smooth, uv):
        d = (pts[1] - pts[0]).cross(pts[2] - pts[0]); d = d.normalized() * -s.sheet if d.length > 1e-12 else d; s._add(pts, mat, shade, smooth, uv); s._add([q + d for q in pts][::-1], mat, shade, smooth, uv[::-1] if uv else uv)
    def _add(s, pts, mat, shade, smooth, uv):
        i = len(s.v); s.v += [V(p) for p in pts]; s.f.append(tuple(range(i, i + len(pts)))); s.m.append(mat); s.c.append(shade); s.sm.append(smooth); s.uv.append(uv)
    def box(s, c, d, mat, rot=(0, 0, 0), bev=.012, shade=None, wob=0.):
        """Bevelled box. c centre, d full size, rot degrees. Its edges are lit as if they were round: see round_off()."""
        shade = shade if shade is not None else s.rnd.uniform(.8, 1.15); R = Euler([math.radians(a) for a in rot]).to_matrix(); c = V(c); h = [max(x / 2, .001) for x in d]; b = min(max(bev, bevel(min(d))), min(h) * .45)
        J = {k: V([s.rnd.uniform(-wob, wob) for _ in range(3)]) for k in range(8)}; S = (-1, 1)
        cut = {(a, g): 0. if not any(rot) and any(a == q[0] and g == q[1] and abs(c[a] + g * h[a] - q[2]) < .03 for q in s.seams) else b for a in range(3) for g in S}   # square where the next piece carries on
        def p(k, a):  # corner sign and which axis is at full extent
            q = [k[i] * (h[i] - (0 if a == i else cut[i, k[i]])) for i in range(3)]; return c + R @ (V(q) + J[(k[0] > 0) + 2 * (k[1] > 0) + 4 * (k[2] > 0)])
        flat = {(a, g): R @ V([float(g) * (i == a) for i in range(3)]) for a in range(3) for g in S}   # every corner is lit like the big face it touches, so light rolls over the edge instead of breaking on it
        def put(q, own, k):
            if (q[1] - q[0]).cross(q[2] - q[0]).length + (q[2] - q[0]).cross(q[-1] - q[0]).length < 1e-10: return
            s.face(q, mat, k, out=c); i = len(s.f) - 1; s.light(i, [own[min(range(len(q)), key=lambda j: (q[j] - s.v[v]).length)] for v in s.f[i]])
        for a in range(3):
            u, w = (a + 1) % 3, (a + 2) % 3
            for sg in S:
                q = []
                for su, sw in ((-1, -1), (1, -1), (1, 1), (-1, 1)): k = [0, 0, 0]; k[a] = sg; k[u] = su; k[w] = sw; q.append(p(k, a))
                nf = (q[1] - q[0]).cross(q[3] - q[0]) if wob else V((0, 0, 0))
                if nf.length > 1e-12: nf = nf.normalized(); flat[a, sg] = nf if nf.dot(flat[a, sg]) > 0 else -nf
                put(q, [flat[a, sg]] * 4, shade)
        for a in range(3):
            u, w = (a + 1) % 3, (a + 2) % 3
            for su in S:
                for sw in S:
                    A, B = [0, 0, 0], [0, 0, 0]; A[a] = -1; B[a] = 1; A[u] = B[u] = su; A[w] = B[w] = sw; put([p(A, u), p(B, u), p(B, w), p(A, w)], [flat[u, su]] * 2 + [flat[w, sw]] * 2, shade * 1.25)
        for x in S:
            for y in S:
                for z in S: put([p((x, y, z), i) for i in range(3)], [flat[0, x], flat[1, y], flat[2, z]], shade * 1.25)
    def beam(s, a, b, w, mat, h=None, **k):
        a, b = V(a), V(b); d = b - a; L = d.length; e = d.to_track_quat("X", "Z").to_euler(); s.box((a + b) / 2, (L, w, h or w), mat, [math.degrees(x) for x in e], **k)
    def tube(s, pts, rad, mat, n=12, shade=1., cap=True, smooth=True):
        pts = [V(p) for p in pts]; rad = list(rad) if isinstance(rad, (list, tuple)) else [rad] * len(pts); turned = smooth and n > 4 and not s.soft and mat not in SOFT
        if turned and len(pts) > 2 and max(rad) > .008 and mat not in FLESHY:   # a bent pipe or rail bends, instead of being folded
            m = len(rad) - 1; ring = m > 3 and (pts[0] - pts[-1]).length < 1e-6; pts, w = eased(pts, 100., thick=max(rad), off=.0002 if mat in FINE and max(rad) < .05 else .0012); full = rad + rad[1:2] if ring else rad; rad = [full[int(x)] + (full[min(int(x) + 1, len(full) - 1)] - full[int(x)]) * (x - int(x)) for x in w]
        if turned and cap and len(pts) > 1 and (pts[0] - pts[-1]).length > 1e-6:   # its ends are rounded off too
            for e, k in ((0, 1), (-1, -2)):
                d = pts[k] - pts[e]; b = min(.02, rad[e] * .2, d.length * .3)
                if rad[e] > .04 and b >= .004 and abs(rad[k] - rad[e]) < d.length * .5: q = pts[e] + d.normalized() * b; pts.insert(1 if e == 0 else len(pts) - 1, q); rad.insert(1 if e == 0 else len(rad) - 1, rad[e]); rad[e] -= b
        rings = []; ref = None; run = 0.; n = rounder(n, max(rad), mat) if smooth else n
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            if ref is None: ref = V((0, 0, 1)) if abs(t.z) < .9 else V((1, 0, 0))
            u = t.cross(ref).normalized(); w = u.cross(t).normalized(); ref = w; run += (p - pts[i - 1]).length if i else 0
            rings.append(([p + (u * cos(2 * pi * k / n) + w * sin(2 * pi * k / n)) * rad[i] for k in range(n)], run))
        T = MATS[mat][0] or 1; around = max(1, round(2 * pi * max(rad) / T * 2)) / 2
        first = len(s.f)
        if mat in ("Growth", "CaveVein", "HeartFlesh"): s.ropes.append(([sum(ring, V()) / n for ring, _ in rings], [(ring[0] - pts[i]).normalized() if rad[i] > 1e-6 else V((1, 0, 0)) for i, (ring, _) in enumerate(rings)], [r_ for _, r_ in rings], sorted(rad)[len(rad) // 2], list(rad)))
        for i, ((A, ra), (B, rb)) in enumerate(zip(rings, rings[1:])):
            for k in range(n): j = (k + 1) % n; s.face([A[k], B[k], B[j], A[j]], mat, shade, smooth, [q[::-1] if mat in ("Growth", "CaveVein", "HeartFlesh") else q for q in ((ra / T, k / n * around), (rb / T, k / n * around), (rb / T, (k + 1) / n * around), (ra / T, (k + 1) / n * around))], out=(pts[i] + pts[i + 1]) / 2)
        if turned:
            L = [0.]
            for a, b in zip(pts, pts[1:]): L.append(L[-1] + (b - a).length)
            _, way = outline(list(zip(rad, L)), False, False, 9.); near = {}
            if cap and len(pts) > 3 and rad[0] < rad[1] and L[1] < .021 and rad[1] > .04: way[0] = [(0, -1), (1, 0)]; way[1][0] = (1, 0)
            if cap and len(pts) > 3 and rad[-1] < rad[-2] and L[-1] - L[-2] < .021 and rad[-2] > .04: way[-1] = [(1, 0), (0, 1)]; way[-2][1] = (1, 0)
            for i in range(len(rings) - 1):
                T_ = (pts[i + 1] - pts[i]).normalized()
                for k in range(n):
                    f = first + i * n + k; ns = []
                    for v in s.f[f]:
                        w = s.v[v]; e = min((0, 1), key=lambda e: min((w - x).length_squared for x in (rings[i + e][0][k], rings[i + e][0][(k + 1) % n]))); o = w - pts[i + e]; o = o - T_ * o.dot(T_); y = way[i][e]; ns.append((o.normalized() * y[0] + T_ * y[1]).normalized() if o.length > 1e-7 else None)
                    s.light(f, ns)
        if cap and (pts[0] - pts[-1]).length > 1e-6: s.face(rings[0][0], mat, shade, out=pts[1]); s.face(rings[-1][0], mat, shade, out=pts[-2])
        elif not cap:
            for i, ((A, ra), (B, rb)) in enumerate(zip(rings, rings[1:])):  # open-ended pipe: you can see inside
                for k in range(n): j = (k + 1) % n; m = (pts[i] + pts[i + 1]) / 2; q = [m + (x - m) * .97 for x in (A[k], B[k], B[j], A[j])]; s.face(q, mat, shade * .5, smooth, both=False, out=m + (sum(q, V((0, 0, 0))) / 4 - m) * 3)
    def lathe(s, at, prof, mat, n=12, shade=1.):
        """Turned shape. prof = [(radius, height)] starting at the bottom and running up the outside; it may fold inwards at the top."""
        at = V(at); n = rounder(n, max(r for r, z in prof), mat); turned = n > 4 and not s.soft and mat not in SOFT; way = None
        if turned and mat not in FLESHY and len(prof) > 2: prof = [(q.x, q.z) for q in eased([V((r, 0, z)) for r, z in prof], 56., .0002 if mat in FINE and max(r for r, z in prof) < .05 else .0012)[0]]   # swelling shapes swell, and mouldings keep their edges
        if turned: prof, way = outline(prof, False, prof[-1][0] > .002)
        T = MATS[mat][0] or 1; around = max(1, round(2 * pi * max(r for r, z in prof) / T * 2)) / 2; run = 0.; R = [[at + V((max(r, .0005) * cos(2 * pi * k / n), max(r, .0005) * sin(2 * pi * k / n), z)) for k in range(n)] for r, z in prof]
        for i in range(len(prof) - 1):
            nx = run + math.hypot(prof[i + 1][0] - prof[i][0], prof[i + 1][1] - prof[i][1])
            for k in range(n): j = (k + 1) % n; s.face([R[i][k], R[i][j], R[i + 1][j], R[i + 1][k]], mat, shade, True, [(run / T, k / n * around), (run / T, (k + 1) / n * around), (nx / T, (k + 1) / n * around), (nx / T, k / n * around)], both=False); way and s.light(len(s.f) - 1, [V((cos(2 * pi * g / n) * way[i][e][0], sin(2 * pi * g / n) * way[i][e][0], way[i][e][1])) for g, e in ((k, 0), (j, 0), (j, 1), (k, 1))])
            run = nx
        if prof[0][0] > .002: s.face(R[0][::-1], mat, shade, both=False)
        if prof[-1][0] > .002: s.face(R[-1], mat, shade, both=False)
    def wall(s, w, h, hole=None, mat="Brick", depth=.42, z=0., reveal=None, x=0.):
        """Flat wall with one opening: hole = (centre, width, sill, springing, arched)."""
        mat = s.big() if mat == "Stone" else mat
        L, R = x - w / 2, x + w / 2
        def q(x0, x1, a0, a1, b0, b1):
            if max(a1 - a0, b1 - b0) < 1e-4: return
            s.face([(x0, depth, z + a0), (x0, depth, z + a1), (x1, depth, z + b1), (x1, depth, z + b0)], mat, .8, both=False)
            g = lambda zz: .62 + .38 * min(1, (zz) / 1.1) if z == 0 else 1.
            n = max(1, int((b1 - b0) / 1.0))
            for i in range(n): u0, u1 = i / n, (i + 1) / n; s.face([(x0, 0, z + a0 + (a1 - a0) * u0), (x1, 0, z + b0 + (b1 - b0) * u0), (x1, 0, z + b0 + (b1 - b0) * u1), (x0, 0, z + a0 + (a1 - a0) * u1)], mat, g(a0 + (a1 - a0) * (u0 + u1) / 2), both=False)
        for X in (L, R): s.face([(X, 0, z), (X, depth, z), (X, depth, z + h), (X, 0, z + h)], mat, .7, both=False, out=(x, depth / 2, z + h / 2))
        s.face([(L, 0, z + h), (R, 0, z + h), (R, depth, z + h), (L, depth, z + h)], mat, .7, both=False, out=(x, depth / 2, z)); s.face([(L, 0, z), (R, 0, z), (R, depth, z), (L, depth, z)], mat, .5, both=False, out=(x, depth / 2, z + h)) if not hole or hole[2] > 0 else None
        if not hole: q(L, R, 0, h, 0, h); return
        c, ow, z0, zs, arch = hole; c += x; r = ow / 2; N = around(r, 14); pts = [(c - r * cos(pi * i / N), zs + (r * sin(pi * i / N) if arch else 0)) for i in range(N + 1)]
        b = min(.03, depth * .2, c - r - L, R - c - r, h - zs - (r if arch else 0), z0 if z0 > 0 else 1); b = b if b > .004 else 0.; low = z0 - b if z0 > 0 else z0   # the opening's edges are cut back this far, front and back
        wide = [(c + (x - c) * (r + b) / r, zs + ((y - zs) * (r + b) / r if arch else b)) for x, y in pts]
        q(L, c - r - b, 0, h, 0, h); q(c + r + b, R, 0, h, 0, h)
        if z0 > 0: q(c - r - b, c + r + b, 0, low, 0, low)
        for (xa, za), (xb, zb) in zip(wide, wide[1:]): q(xa, xb, za, h, zb, h)
        loop = [(c - r, z0)] + pts + [(c + r, z0)]; rm = reveal or mat; mid = z + (z0 + zs) / 2
        for (xa, za), (xb, zb) in zip(loop, loop[1:]): s.face([(xa, b, z + za), (xb, b, z + zb), (xb, depth - b, z + zb), (xa, depth - b, z + za)], rm, .7, both=False, out=V((2 * xa - c + 2 * xb - c, 0, 2 * z + 2 * za - mid + 2 * zb - mid)) / 2 + V((0, depth / 2, 0)))
        if z0 > 0: s.face([(c - r, b, z + z0), (c - r, depth - b, z + z0), (c + r, depth - b, z + z0), (c + r, b, z + z0)], rm, .8, both=False, out=(c, depth / 2, z + z0 - 1))
        if not b: return
        ring, rim = loop + ([loop[0]] if z0 > 0 else []), [(c - r - b, low)] + wide + [(c + r + b, low)]; rim += [rim[0]] if z0 > 0 else []
        for (A, B), (C, D) in zip(zip(ring, ring[1:]), zip(rim, rim[1:])):
            if math.dist(A, B) + math.dist(C, D) < 1e-6: continue
            o = V((D[1] - C[1], 0, C[0] - D[0])).normalized(); o = -o if math.dist(C, D) < 1e-6 else o       # looks into the opening
            if o.dot(V((c - (C[0] + D[0]) / 2, 0, (z0 + zs) / 2 - (C[1] + D[1]) / 2))) < 0: o = -o
            for y0, y1, f in ((0., b, V((0, -1, 0))), (depth, depth - b, V((0, 1, 0)))):
                q4 = [V((C[0], y0, z + C[1])), V((D[0], y0, z + D[1])), V((B[0], y1, z + B[1])), V((A[0], y1, z + A[1]))]; m = sum(q4, V((0, 0, 0))) / 4; n0 = len(s.f)
                s.face(q4, rm, .78, both=False, out=m - (f + o)); s.light(n0, [f if abs(s.v[k].y - y0) < 1e-6 else o for k in s.f[n0]])
    def arch(s, c, r, zs, wide=.26, out=.07, deep=.3, n=13, mat="Stone", z=0.):
        """Wedges cut to the curve and laid one against the next with a fine joint: square blocks set round it leave gaps, and look stuck on. The keystone is a little bigger."""
        for i in range(n):
            k = i == n // 2; r0, r1 = r - (.01 if k else 0), r + wide + (.11 if k else 0); y0, y1 = -out - (.04 if k else 0), deep - out; e = min(.010, wide * .06); m = max(1, round(pi / n * r1 / .11)); tone = s.rnd.uniform(.82, 1.12); mid = pi * (i + .5) / n
            def at(R, t, y, ease=0.): R += ease if R == r0 else -ease; w = pi / n / 2 - (.004 + ease) / R; a = mid + (2 * t - 1) * w; return V((c + cos(a) * R, y, z + zs + sin(a) * R))
            heart = at((r0 + r1) / 2, .5, (y0 + y1) / 2); T = [q / m for q in range(m + 1)]; yf = y0 + e
            def put(f, look): s.face(f, mat, tone, out=sum(f, V((0, 0, 0))) / len(f) - look, both=False)
            for t, u in zip(T, T[1:]):
                x = at(1., (t + u) / 2, 0) - V((c, 0, z + zs)); x.y = 0; x.normalize(); front = V((0, -1, 0))
                put([at(r0, t, y0, e), at(r0, u, y0, e), at(r1, u, y0, e), at(r1, t, y0, e)], front); put([at(r0, t, y1), at(r0, u, y1), at(r1, u, y1), at(r1, t, y1)], -front)
                for R, d in ((r0, -x), (r1, x)): put([at(R, t, yf), at(R, u, yf), at(R, u, y1), at(R, t, y1)], d); put([at(R, t, y0, e), at(R, u, y0, e), at(R, u, yf), at(R, t, yf)], d + front)
            for t, d in ((0., V((sin(mid), 0, -cos(mid)))), (1., V((-sin(mid), 0, cos(mid))))): put([at(r0, t, yf), at(r1, t, yf), at(r1, t, y1), at(r0, t, y1)], d); put([at(r0, t, y0, e), at(r1, t, y0, e), at(r1, t, yf), at(r0, t, yf)], d + V((0, -1, 0)))
    def window(s, c, w, z0, zs, arch, z=0., back=.3, cols=3, lit=True, sill=True):
        """lit: True, False (dark glass), "smashed" or "boarded"."""
        r = w / 2; N = around(r, 12); R = s.rnd; pts = [(c - r, z0)] + ([(c - r * cos(pi * i / N), zs + r * sin(pi * i / N)) for i in range(N + 1)] if arch else [(c - r, zs), (c + r, zs)]) + [(c + r, z0)]
        g = R.uniform(.45, 1.0); poly = [(x, back, z + y) for x, y in pts][::-1]; f = back - .03; H = zs - z0 + arch * r; top = lambda x: zs + (math.sqrt(max(0, r * r - (x - c) ** 2)) if arch else 0)
        if lit == "smashed":
            for (xa, za), (xb, zb) in zip(pts, pts[1:] + pts[:1]):  # shards still held in the frame
                n = max(1, round(math.hypot(xb - xa, zb - za) / .22)); m = (c, z0 + H * .5)
                for i in range(n):
                    if R.random() < .42: continue
                    A = (xa + (xb - xa) * i / n, za + (zb - za) * i / n); B = (xa + (xb - xa) * (i + 1) / n, za + (zb - za) * (i + 1) / n); k = R.uniform(.08, .5); q = (A[0] + (m[0] - A[0]) * k + R.uniform(-.14, .14), A[1] + (m[1] - A[1]) * k + R.uniform(-.08, .08)); s.face([(A[0], back, z + A[1]), (B[0], back, z + B[1]), (q[0], back + R.uniform(-.03, .03), z + q[1])], "Pane")
        elif lit is True and not s.clear: s.pane(poly, (c - r, c + r, z + z0, z + z0 + H))
        else: s.face(poly, "Pane" if s.clear else "Glass", [g * (1.15 - .85 * (q[2] - z - z0) / H) for q in poly])
        gone = lambda: lit == "smashed" and R.random() < .45
        for (xa, za), (xb, zb) in zip(pts, pts[1:] + pts[:1]): s.beam((xa, f, z + za), (xb, f, z + zb), .07, "Iron", .06, bev=.005)
        for i in range(1, cols):
            x = c - r + w * i / cols; t = top(x)
            if gone(): t = z0 + (t - z0) * R.uniform(.15, .6)
            s.box((x, f, z + (z0 + t) / 2), (.035, .05, t - z0), "Iron", bev=.004)
        k = max(2, round((zs - z0) / .42))
        for i in range(1, k + arch):
            if gone(): continue
            y = z0 + (zs - z0) * i / k; s.box((c, f, z + y), (w, .05, .055 if i == k // 2 else .03), "Iron", bev=.004)
        if arch:
            for a in (45, 90, 135):
                if not gone(): s.beam((c, f, z + zs), (c + cos(math.radians(a)) * r, f, z + zs + sin(math.radians(a)) * r), .03, "Iron", bev=.004)
        if lit == "boarded":
            y = z0 + .14
            while y < z0 + H - .1:
                L = min(w, 2 * abs(top(c) and (math.sqrt(max(.04, r * r - max(0, y - zs) ** 2)) if arch else r))) + R.uniform(.05, .3)
                if R.random() < .88: s.box((c + R.uniform(-.05, .05), .03 - R.uniform(0, .03), z + y), (L, .035, R.uniform(.17, .23)), "Planks", (0, R.uniform(-7, 7), 0), .008)
                y += R.uniform(.24, .32)
        if sill: s.box((c, -.02, z + z0 - .07), (w + .36, .34, .14), "Stone", bev=.02); [s.box((c + q * (r + .02), .0, z + z0 - .2), (.12, .2, .14), "Stone") for q in (-1, 1)]
    def text(s, body, c, size, mat="Gilt", font="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", squash=.82):
        cu = bpy.data.curves.new("t", "FONT"); cu.body = body; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = .012; cu.space_character = 1.08; cu.font = bpy.data.fonts.load(font, check_existing=True); cu.resolution_u = 3
        o = bpy.data.objects.new("t", cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        for f in me.polygons: s.face([(c[0] + me.vertices[i].co.x * squash, c[1] - me.vertices[i].co.z, c[2] + me.vertices[i].co.y) for i in f.vertices], mat, both=False); s.letters.add(len(s.f) - 1)
        bpy.data.objects.remove(o); bpy.data.curves.remove(cu)
    def solids(s):
        """Groups of faces that close up into something solid but were put together by hand, so that box, tube and the rest have not rounded them: gables, spires, wedges."""
        if s.soft: return []
        key = lambda v: (round(v.x * 2000), round(v.y * 2000), round(v.z * 2000)); own = [i for i in range(len(s.f)) if i not in s.lean and i not in s.letters and s.m[i] in HARD and not s.sm[i]]; edge, up = {}, {}
        def top(k):
            while up[k] != k: up[k] = up[up[k]]; k = up[k]
            return k
        for i in own:
            k = [key(s.v[j]) for j in s.f[i]]
            for a, b in zip(k, k[1:] + k[:1]):
                up.setdefault(a, a); up.setdefault(b, b); up[top(a)] = top(b)
                if a != b: edge.setdefault(frozenset((a, b)), []).append((a, b))
        bad = {top(q[0][0]) for q in edge.values() if len(q) != 2 or q[0] == q[1]}; group = {}
        for i in own: group.setdefault(top(key(s.v[s.f[i][0]])), []).append(i)
        return [q for k, q in group.items() if k not in bad and 4 <= len(q) <= 400]
    def trim(s, me):
        """Cuts the sharp outside edges off those, and lights the cuts as if they were round."""
        todo = s.solids()
        if not todo or len(me.polygons) != len(s.f) or s.name.startswith("Trace_"): return  # (wires, bottles and paper: too small to see it on, and there are thousands)
        if not me.attributes.get("lean"): me.attributes.new("lean", "FLOAT_VECTOR", "CORNER")
        b = bmesh.new(); b.from_mesh(me); b.faces.ensure_lookup_table(); L = b.loops.layers.float_vector["lean"]; todo = [[b.faces[i] for i in q] for q in todo]
        for q in todo:
            vs = {v for f in q for v in f.verts}; m = {}; bmesh.ops.remove_doubles(b, verts=list(vs), dist=5e-4); q = [f for f in q if f.is_valid]; vs = [v for v in {v for f in q for v in f.verts}]
            if not vs: continue
            size = min(max(v.co[i] for v in vs) - min(v.co[i] for v in vs) for i in range(3)); cut = bevel(size); on = lambda e: any(all(abs(v.co[a] - at) < .03 for v in e.verts) for a, _, at in s.seams)
            edges = [e for e in {e for f in q for e in f.edges} if len(e.link_faces) == 2 and e.is_convex and e.calc_face_angle(0.) > .66 and e.calc_length() > cut * 2 and not on(e)]
            if cut < .003 or not edges: continue
            old = {f: f.normal.copy() for f in q}; new = set(bmesh.ops.bevel(b, geom=edges, offset=cut, offset_type="OFFSET", segments=1, profile=.5, affect="EDGES", clamp_overlap=True, material=-1)["faces"])
            for f in new:
                f.normal_update()
                for l in f.loops:
                    near = [g.normal for g in l.vert.link_faces if g not in new and g.normal.dot(f.normal) > .2]
                    if near: l[L] = max(near, key=lambda n: n.dot(f.normal))
        b.to_mesh(me); b.free(); me.update()
    def mesh(s):
        me = bpy.data.meshes.new("SM_" + s.name); me.from_pydata(s.v, [], s.f); names = list(dict.fromkeys(s.m)); [me.materials.append(material(n)) for n in names]; ix = {n: i for i, n in enumerate(names)}
        uv = me.uv_layers.new(name="UVMap").data; col = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER").data; lean = me.attributes.new("lean", "FLOAT_VECTOR", "CORNER").data if s.lean else None
        for i in s.lean:
            ns = s.lit(i)
            for li, q in zip(me.polygons[i].loop_indices, ns): lean[li].vector = q if q else (0, 0, 0)
        for p, n, sh, sm, u in zip(me.polygons, s.m, s.c, s.sm, s.uv):
            p.material_index = ix[n]; p.use_smooth = sm; T = MATS[n][0] or 1; a = p.normal; ax = max(range(3), key=lambda i: abs(a[i])); ex = [max(c) - min(c) for c in zip(*(me.vertices[i].co for i in p.vertices))]
            turned = n in ("Planks", "Iron") and (ex[2] if ax < 2 else ex[1]) > (ex[1] if ax == 0 else ex[0]) * 1.5; way = facing(ax, bool(u) or turned, n)
            for k, li in enumerate(p.loop_indices):
                w = me.vertices[me.loops[li].vertex_index].co
                if u: q = u[k]
                else:
                    q = (w.y, w.z) if ax == 0 else (w.x, w.z) if ax == 1 else (w.x, w.y)
                    if turned: q = q[::-1]  # grain runs along the length
                    q = (q[0] / T, q[1] / T)
                uv[li].uv = q; v = sh[k] if isinstance(sh, list) else sh
                if isinstance(v, tuple) and len(v) == 3: col[li].color = (*v, way); continue  # (how a bulb burns: lamps.py)
                if isinstance(v, tuple) and len(v) == 4: col[li].color = v; continue  # (the corruption's own tint, and how far it moves)
                g = v[1] if isinstance(v, tuple) else None; v = min(1, (v if g is None else v[0]) * .8); col[li].color = (v, v if g is None else g, v, way)  # (a pair is brightness, and how much flesh there is in the rock)
        me.validate(); me.update()
        if any(s.sm):  # join the faces up so curves shade smoothly, but keep real corners crisp
            b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=min(2e-4, s.sheet * .2)); b.to_mesh(me); b.free(); me.set_sharp_from_angle(angle=math.radians(38)); me.update()
        s.trim(me); round_off(me); burning(me) if _preview and "Bulb" in names else None; return me

def burning(me):
    """How each bulb burns at one moment (--t), for pictures."""
    import numpy as np; sys.path.append(HERE + "/../Scripts"); import stir_sums
    n = len(me.loops); c = np.zeros(n * 4, np.float32); me.color_attributes["Col"].data.foreach_get("color", c); me.attributes.new("Burn", "FLOAT_VECTOR", "CORNER").data.foreach_set("vector", stir_sums.Sums()("BULB_BURN", S=c.reshape(-1, 4)[:, :3], T=opt("--t", .3)).ravel())

def round_off(me):
    """Lights the edges of boxes as if they were round."""
    a = me.attributes.get("lean")
    if not a: return
    import numpy as np
    n = len(me.loops); own, now = np.zeros(n * 3, np.float32), np.zeros(n * 3, np.float32); a.data.foreach_get("vector", own); me.corner_normals.foreach_get("vector", now); own, now = own.reshape(-1, 3), now.reshape(-1, 3)
    own = np.where((np.abs(own).sum(1) > .1)[:, None], own, now); me.attributes.remove(a); me.attributes.new("custom_normal", "FLOAT_VECTOR", "CORNER").data.foreach_set("vector", own.ravel()); me.update()

# ---------------------------------------------------------------- pieces
K = {}
def piece(f): K[f.__name__] = f; return f
def coping(p, y=0): pass
@piece
def Wall_Plain(p): p.wall(4, 4)
@piece
def Wall_Stone(p): p.wall(4, 4, mat="Stone")
@piece
def Wall_Overgrown(p): p.wall(4, 4, mat="BrickFlesh")
def archwin(p, lit):
    p.wall(4, 4, (0, 1.5, .8, 2.45, True), reveal="Stone", depth=.7); p.arch(0, .75, 2.45); p.window(0, 1.5, .8, 2.45, True, lit=lit)
    for q in (-1, 1): p.box((q * .88, .08, 1.62), (.2, .3, 1.62), "Stone", bev=.02); p.box((q * .88, .05, 2.42), (.3, .34, .13), "Stone", bev=.02)
@piece
def Wall_ArchWindow(p): archwin(p, True)
@piece
def Wall_ArchDark(p): archwin(p, False)
@piece
def Wall_ArchSmashed(p): archwin(p, "smashed")
@piece
def Wall_ArchBoarded(p): archwin(p, "boarded")

def sash(p, *lit):
    for x, l in zip((-1, 1), lit): p.wall(2, 4, (0, .95, .9, 2.8, False), x=x, reveal="Stone", depth=.7); p.window(x, .95, .9, 2.8, False, cols=2, lit=l); p.box((x, .06, 2.94), (1.35, .3, .28), "Stone", bev=.03); p.box((x, .02, 3.12), (1.5, .36, .08), "Stone")
@piece
def Wall_SashLit(p): sash(p, True, False)
@piece
def Wall_SashDark(p): sash(p, False, False)
@piece
def Wall_SashSmashed(p): sash(p, "smashed", False)
@piece
def Wall_SashBoarded(p): sash(p, "boarded", "smashed")
@piece
def Shopdoor(p): shopdoor(p, "closed")
@piece
def Shopdoor_Open(p): shopdoor(p, "open")
@piece
def Shopdoor_Boarded(p): shopdoor(p, "boarded")
def planks(p, w, z0, z1, y):
    z = z0
    while z < z1: p.box((p.rnd.uniform(-.08, .08), y - p.rnd.uniform(0, .04), z), (w + p.rnd.uniform(0, .35), .04, p.rnd.uniform(.18, .24)), "Planks", (0, p.rnd.uniform(-13, 13), 0), .008); z += p.rnd.uniform(.3, .5)
@piece
def Door_Recessed(p): door(p, "closed")
@piece
def Door_Boarded(p): door(p, "boarded")
@piece
def Door_Open(p): door(p, "open")
def door(p, state):
    """Doorway set 1.1 m back into the wall, two worn steps up."""
    p.wall(4, 4, (0, 1.5, 0, 2.5, True), reveal="Stone", depth=1.15); p.arch(0, .75, 2.5, .3, .08, .4, 13)
    for i, (d, z) in enumerate(((1.1, .09), (.8, .27))): p.box((0, .6 + i * .18, z), (1.5, d, .18), "Stone", bev=.03, wob=.01)
    leaf(p, (-.735, 1.1, .365), 1.47, 2.075, 82 if state == "open" else 0)
    [p.box((x, 1.155, 1.42), (.075, .055, 2.12), "Panel", bev=.006, shade=.8) for x in (-.715, .715)]; p.box((0, 1.155, 2.455), (1.5, .055, .075), "Panel", bev=.006, shade=.8); p.box((0, 1.10, .366), (1.49, .19, .035), "Stone", bev=.012, shade=.8); p.box((0, 1.10, .387), (1.42, .05, .010), "OldBrass", bev=.003, shade=.7)   # the frame it shuts against, and a threshold
    if state == "boarded": planks(p, 1.75, .55, 2.6, -.02)
    p.box((0, 1.06, 2.5), (1.5, .14, .1), "Planks"); p.window(0, 1.44, 2.55, 2.56, True, back=1.12, cols=2, lit=False, sill=False); 
    p.box((-1.15, -.03, 1.9), (.34, .05, .24), "Gilt", bev=.01); [p.box((q * 1.02, .07, 1.30), (.3, .28, 1.96), "Stone", bev=.012, shade=.95) for q in (-1, 1)]
    for z, h, w in ((.10, .20, .10), (.26, .12, .06), (2.31, .06, .04), (2.38, .08, .08), (2.45, .06, .13)): [p.box((q * 1.02, .07 - w / 4, z), (.3 + w, .28 + w / 2, h), "Stone", bev=.012, shade=1) for q in (-1, 1)]   # a foot and a moulded head in steps, not one block on another
@piece
def Ground_Arch(p):
    p.face([(-1.6, -.1, .01), (1.6, -.1, .01), (1.6, 3.4, .01), (-1.6, 3.4, .01)], "Stone", .5)
    for a in ([(-1.6, 1.2, 0), (-1.6, 3.4, 0), (-1.6, 3.4, 4), (-1.6, 1.2, 4)], [(1.6, 3.4, 0), (1.6, 1.2, 0), (1.6, 1.2, 4), (1.6, 3.4, 4)], [(-1.6, 3.4, 0), (1.6, 3.4, 0), (1.6, 3.4, 4), (-1.6, 3.4, 4)]): p.face(a, "Brick", .8)
    p.face([(-1.6, 1.2, 3.7), (-1.6, 3.4, 3.7), (1.6, 3.4, 3.7), (1.6, 1.2, 3.7)], "Planks", .6); p.box((.2, 3.32, 1.1), (1.3, .1, 2.2), "Panel"); p.box((.2, 3.3, 2.3), (1.6, .2, .2), "Stone")
    p.wall(4, 4, (0, 2.5, 0, 2.2, True), mat="Stone", depth=1.2); p.arch(0, 1.25, 2.2, .38, .1, .5, 15);
    for q in (-1, 1): p.box((q * 1.52, .05, 1.0), (.5, .36, 2.0), "Stone", bev=.03); p.box((q * 1.52, .02, 2.12), (.62, .46, .2), "Stone", bev=.03); p.box((q * 1.52, .02, .16), (.62, .46, .32), "Stone", bev=.03)
def shop(p, lit):
    p.wall(4, .55, z=3.45); p.box((0, .28, .4), (3.4, .16, .8), "Panel"); p.box((0, .16, .06), (4, .5, .12), "Stone"); p.box((0, .15, .83), (3.4, .3, .08), "Planks")
    for i in range(3): p.window(-1.13 + i * 1.13, 1.06, .9, 2.55, True, back=.34, cols=3, sill=False, lit=lit[i])
    for i in range(4): x = -1.69 + i * 1.13; p.tube([(x, .24, .85), (x, .24, 2.62)], .045, "Iron", 8); p.box((x, .24, 2.62), (.13, .13, .1), "Gilt")
    for q in (-1, 1): p.box((q * 1.85, .1, 1.45), (.3, .34, 2.9), "Panel", bev=.02); p.box((q * 1.85, .02, .2), (.38, .5, .4), "Stone", bev=.02); p.box((q * 1.85, .0, 3.12), (.34, .52, .75), "Panel", bev=.03); p.box((q * 1.85, -.2, 3.02), (.2, .2, .45), "Planks", (18, 0, 0), .04)
    wall = lining(p); [wall(-1.13 + i * 1.13, 1.13, (0, 1.06, .85, 2.55, True)) for i in range(3)]; [wall(q * 1.8475, .305) for q in (-1, 1)]; p.box((0, .06, 3.12), (3.4, .2, .62), "Panel", (-6, 0, 0)); p.box((0, -.02, 3.53), (4.1, .62, .12), "Planks", bev=.03); p.box((0, .04, 3.43), (4.0, .4, .1), "Planks", bev=.03); p.box((0, .02, 2.78), (3.5, .26, .07), "Planks")
@piece
def Shopfront(p): shop(p, (True, True, False))
@piece
def Shopfront_Dark(p): shop(p, (False, "smashed", False))
@piece
def Shopfront_Boarded(p): shop(p, ("boarded", "boarded", "smashed"))
# where the plain parts are in the panelling picture: u0, v0, u1, v1
UPRIGHT, RAIL, BOARDS, FOOT = (.176, .30, .266, .86), (.31, .885, .71, .915), (.362, .385, .640, .765), (.31, .02, .69, .19)
def slab(p, M, x, z, y, cut, shade=1., mat="Panel"):
    """A box in a door's own space (x along it, z up, y through it), each face showing one plain part of the panelling."""
    (x0, x1), (z0, z1), (y0, y1) = x, z, y; b = min(.008, (x1 - x0) * .3, (z1 - z0) * .3, (y1 - y0) * .3); mid = M @ V(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); u0, v0, u1, v1 = cut; turn = (x1 - x0 > z1 - z0) != (cut in (RAIL, FOOT)) and cut != BOARDS
    def f(q, uv, k): p.face([M @ V(a) for a in q], mat, shade * k, uv=uv, out=mid)
    U = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]; U = U[1:] + U[:1] if turn else U
    for yy, yb in ((y0, y0 + b), (y1, y1 - b)):
        a, c = [(x0 + b, yy, z0 + b), (x1 - b, yy, z0 + b), (x1 - b, yy, z1 - b), (x0 + b, yy, z1 - b)], [(x0, yb, z0), (x1, yb, z0), (x1, yb, z1), (x0, yb, z1)]; f(a, U, 1.)
        for i in range(4): j = (i + 1) % 4; f([c[i], c[j], a[j], a[i]], [U[i], U[j], U[j], U[i]], 1.5); face_ = (M.to_3x3() @ V((0, yy - yb, 0))).normalized(); edge = (M.to_3x3() @ V(((0, 0, -1), (1, 0, 0), (0, 0, 1), (-1, 0, 0))[i])).normalized(); front = [M @ V(v) for v in a]; p.light(len(p.f) - 1, [face_ if min((p.v[k] - v).length for v in front) < 1e-6 else edge for k in p.f[-1]])
    for q in ([(x0, y0 + b, z0), (x0, y1 - b, z0), (x0, y1 - b, z1), (x0, y0 + b, z1)], [(x1, y0 + b, z0), (x1, y1 - b, z0), (x1, y1 - b, z1), (x1, y0 + b, z1)]): f(q, [(u0, v0), (u0 + .03, v0), (u0 + .03, v1), (u0, v1)], .7)
    for q in ([(x0, y0 + b, z0), (x1, y0 + b, z0), (x1, y1 - b, z0), (x0, y1 - b, z0)], [(x0, y0 + b, z1), (x1, y0 + b, z1), (x1, y1 - b, z1), (x0, y1 - b, z1)]): f(q, [(u0, v0), (u1, v0), (u1, v0 + .03), (u0, v0 + .03)], .7)
def leaf(p, at, w, h, turn=0., side=1, glazed=False):
    """A joined door: posts, rails, sunk panels, hinges and a handle on both faces. Hinged at `at` (bottom corner); closed it runs along X towards `side`, `turn` degrees swings it inwards."""
    M = Matrix.Translation(at) @ Matrix.Rotation(math.radians(turn * side), 4, "Z") @ Matrix.Scale(side, 4, (1, 0, 0)); t = .027; e = min(.115, w * .15); m = w / 2; rows = (.0, .22, .92, 1.08, h - .12, h) if not glazed else (.0, .22, .86, 1.02, h - .13, h); r = p.rnd
    for x in ((0, e), (w - e, w)): slab(p, M, x, (0, h), (-t, t), UPRIGHT, r.uniform(.9, 1.1))
    for a, c in ((0, .22), rows[2:4], rows[4:6]): slab(p, M, (e, w - e), (a, c), (-t + .001, t - .001), FOOT if c - a > .2 else RAIL, r.uniform(.9, 1.1))
    for i, (a, c) in enumerate(((.22, rows[2]), (rows[3], rows[4]))):
        if i and glazed:
            for yy in (-.004, .004): p.face([M @ V(q) for q in ((e, yy, a), (w - e, yy, a), (w - e, yy, c), (e, yy, c))], "Pane" if p.clear else "Glass", 1., both=False, out=M @ V((m, 0, (a + c) / 2)))
            for x in ((m - .012, m + .012),): slab(p, M, x, (a, c), (-.018, .018), UPRIGHT)
            for k in (1, 2): z = a + (c - a) * k / 3; slab(p, M, (e, w - e), (z - .012, z + .012), (-.017, .017), RAIL)
            continue
        cols = ((e, m - e * .4), (m + e * .4, w - e)) if w > .95 else ((e, w - e),)
        if len(cols) == 2: slab(p, M, (m - e * .4, m + e * .4), (a, c), (-t + .002, t - .002), UPRIGHT)
        for x0, x1 in cols:
            slab(p, M, (x0, x1), (a, c), (-.009, .009), BOARDS, .9)
            for q in ((x0, x0 + .022, a, c), (x1 - .022, x1, a, c), (x0, x1, a, a + .022), (x0, x1, c - .022, c)): slab(p, M, q[:2], q[2:], (-.019, .019), UPRIGHT if q[3] - q[2] > .1 else RAIL, 1.15)
    for z in (.2, h * .5, h - .25):                                         # butt hinges: a knuckle with a pin through it, and a plate let into the post
        p.tube([M @ V((.004, t + .004, z - .05)), M @ V((.004, t + .004, z + .05))], .011, "Iron", 8); slab(p, M, (.012, .058), (z - .05, z + .05), (t - .002, t + .004), RAIL, .8, "Iron"); [p.tube([M @ V((x, t + .003, z + u)), M @ V((x, t + .007, z + u))], .006, "Iron", 6) for x in (.026, .046) for u in (-.032, .032)]
        [p.tube([M @ V((.004, t + .004, z + u)), M @ V((.004, t + .004, z + u * 1.24))], [.013, .005], "OldBrass", 8) for u in (-.05, .05)]
    for q in (-1, 1):                                                       # a lock plate behind each knob, worn plates where hands and boots go, and on a front door a knocker and a slot for letters
        f = lambda x0, x1, z0, z1, d=.003, m_="OldBrass", s_=.9: slab(p, M, (x0, x1), (z0, z1), sorted((q * (t - .001), q * (t + d))), RAIL, s_, m_)
        f(w - e * .5 - .026, w - e * .5 + .026, .86, 1.09); f(e * .5, w - e * .5, .03, .19, .0025, s_=.7)
        if w > .95 and q < 0:
            f(m - .13, m + .13, 1.0 - .035, 1.0 + .035, .008); f(m - .095, m + .095, 1.0 - .014, 1.0 + .014, .010, "Dark", .2); f(m - .035, m + .035, 1.50, 1.60, .012); g = [M @ V((m + .052 * sin(a * pi / 7), -t - .026, 1.52 - .055 * (1 - cos(a * pi / 7)) + .02)) for a in range(-7, 8)]; p.tube(g, .010, "OldBrass", 7)
    for q in (-1, 1):
        c = lambda y, z=0.: M @ V((w - e * .5, q * y, 1.0 + z)); p.tube([c(t - .001), c(t + .006)], .030, "OldBrass", 14); p.tube([c(t), c(t + .045)], .009, "OldBrass", 8); p.tube([c(t + .040), c(t + .052), c(t + .068), c(t + .076)], [.012, .026, .026, .010], "OldBrass", 14)
        p.tube([c(t - .001, -.10), c(t + .003, -.10)], .011, "Iron", 8)
def lining(p, y=.36):
    """The inside of a shopfront: painted boards round each opening, from floor to ceiling, so it is a wall from in here too."""
    return lambda x, w, hole=None, z=0., h=3.72: (lambda k: (p.wall(w, h, hole, "Planks", .06, z, None, x), p.v.__setitem__(slice(k, None), [q + V((0, y, 0)) for q in p.v[k:]])))(len(p.v))
def shopdoor(p, state):
    p.wall(4, .55, z=3.45)
    for q in (-1, 1): p.box((q * 1.85, .1, 1.45), (.3, .34, 2.9), "Panel", bev=.02); p.box((q * 1.85, .02, .2), (.38, .5, .4), "Stone", bev=.02); p.box((q * 1.35, .3, .4), (.7, .14, .8), "Panel"); p.window(q * 1.35, .66, .85, 2.75, False, back=.34, cols=2, sill=False, lit=q > 0); p.box((q * .93, .22, 1.4), (.14, .3, 2.8), "Planks", bev=.02)
    turn = {"open": (98, 84), "boarded": (0, 4)}.get(state, (0, 0)); [leaf(p, (-q * .855, .46, .165), .850, 2.085, turn[q > 0], q, True) for q in (-1, 1)]  # a pair, half glazed
    wall = lining(p); [wall(q * 1.43, 1.14, (-q * .08, .66, .85, 2.75, False)) for q in (-1, 1)]; wall(0, 1.72, z=2.82, h=.90)
    if state == "boarded": planks(p, 1.9, .5, 2.2, .3)
    p.window(0, 1.72, 2.3, 2.8, False, back=.45, cols=4, sill=False, lit=False); p.box((0, .02, .08), (1.9, .7, .16), "Stone", bev=.03); 
    p.box((0, .06, 3.12), (3.4, .2, .62), "Panel", (-6, 0, 0)); p.box((0, -.02, 3.53), (4.1, .62, .12), "Planks", bev=.03); p.box((0, .04, 3.43), (4.0, .4, .1), "Planks", bev=.03)
@piece
def Cornice(p):
    p.box((0, .12, .12), (4, .5, .24), "Stone", bev=.03, shade=1); p.box((0, .02, .36), (4, .72, .2), "Stone", bev=.05, shade=1.05); p.box((0, -.08, .53), (4, .94, .14), "Stone", bev=.04, shade=1.1)
    for i in range(10): p.box((-1.8 + i * .4, -.17, .2), (.18, .24, .2), "Stone", bev=.02)
@piece
def StringCourse(p): p.box((0, .06, .08), (4, .36, .16), "Stone", bev=.04, shade=1); p.box((0, .1, -.04), (4, .3, .1), "Stone", bev=.02, shade=.85)
@piece
def Pilaster(p):
    p.box((0, .08, 2), (.5, .4, 4), "Stone", bev=.03, shade=1); p.box((0, .06, .2), (.66, .52, .4), "Stone", bev=.04); p.box((0, .06, 3.86), (.66, .52, .2), "Stone", bev=.04); p.box((0, .06, 3.66), (.58, .46, .1), "Stone", bev=.03)
@piece
def Roof_Mansard(p):
    a = V((0, .15, 0)); T = 2.6
    p.face([(-2, .1, 0), (2, .1, 0), (2, 1.3, 2.6), (-2, 1.3, 2.6)], "Slate", 1, uv=[(-1, 0), (1, 0), (1, 1.43), (-1, 1.43)]); p.face([(-2, 1.3, 2.6), (2, 1.3, 2.6), (2, 5, 3.2), (-2, 5, 3.2)], "Slate", .8)
    p.tube([(-2, 1.28, 2.62), (2, 1.28, 2.62)], .08, "Iron", 8); p.tube([(-2, -.05, .06), (2, -.05, .06)], .09, "Iron", 8)
@piece
def Roof_Dormer(p):
    Roof_Mansard(p); p.box((0, .9, 1.05), (1.35, 1.3, 1.7), "Slate"); p.box((0, .22, 1.05), (1.2, .12, 1.7), "Planks", bev=.02)
    p.face([(-.4, .15, .5), (.4, .15, .5), (.4, .15, 1.65), (-.4, .15, 1.65)], "Glass", .9)
    for x in (-.4, 0, .4): p.box((x, .13, 1.07), (.05, .06, 1.2), "Planks")
    for z in (.5, 1.07, 1.65): p.box((0, .13, z), (.85, .06, .05), "Planks")
    for q in (-1, 1): p.box((q * .42, .85, 2.13), (1.02, 1.5, .08), "Slate", (0, q * 32, 0))
@piece
def Chimney(p):
    p.box((0, 0, 1.3), (1.3, .7, 2.6), "Brick", shade=1); p.box((0, 0, 2.55), (1.5, .9, .16), "Stone", bev=.03); p.box((0, 0, 2.7), (1.4, .8, .12), "Brick")
    for x in (-.42, 0, .42): p.lathe((x, 0, 2.74), [(.15, 0), (.12, .1), (.11, .5), (.15, .56), (.12, .6)], "Brick", 10)
@piece
def Railing(p):
    """2 m of iron rail; starts at x=-1."""
    for x in (-1, 0): p.lathe((x, 0, 0), [(.075, 0), (.075, .1), (.04, .14), (.035, .5), (.06, .54), (.035, .58), (.035, .95), (.065, 1.0), (.065, 1.1)] if x else [(.02, 0), (.02, 1)], "Iron", 10)
    for z, r in ((1.04, .035), (.55, .022), (.14, .022)): p.tube([(-1, 0, z), (1, 0, z)], r, "Iron", 8)
    for i in range(1, 12): p.tube([(-1 + i / 6, 0, .14), (-1 + i / 6, 0, 1.02)], .011, "Iron", 5) if i != 6 else None
@piece
def Balcony(p):
    p.box((0, -.6, .04), (3.8, 1.2, .08), "Plate"); [p.box((0, -.6 + q * .58, 0), (3.9, .07, .16), "Iron") for q in (-1, 1)]
    for x in (-1.6, 0, 1.6): p.tube([(x, 0, -.95)] + [(x, -1.1 * sin(a * pi / 16), -.95 + .92 * (1 - cos(a * pi / 16))) for a in range(1, 9)], .035, "Iron", 6); p.box((x, -.02, -.5), (.09, .06, 1.1), "Iron")
    for i in range(24): x = -1.85 + i * 3.7 / 23; p.tube([(x, -1.15, .08), (x, -1.15, 1.02)], .012, "Iron", 5)
    for q in (-1, 1): [p.tube([(q * 1.87, -.1 - i * .15, .08), (q * 1.87, -.1 - i * .15, 1.02)], .012, "Iron", 5) for i in range(7)]; p.lathe((q * 1.87, -1.15, .05), [(.05, 0), (.03, .1), (.03, .9), (.06, 1), (.05, 1.08), (.01, 1.15)], "Iron", 8)
    p.tube([(-1.87, 0, 1.03), (-1.87, -1.15, 1.03), (1.87, -1.15, 1.03), (1.87, 0, 1.03)], .03, "Iron", 6)
def vessel(p, c, r, h, lit=True):
    """Glass bulb of ichor in a brass collar. Everything that gives light in the city is one of these."""
    p.lathe(c, [(r * .75, 0), (r * 1.15, .015), (r * 1.15, .035), (r * .8, .05)], "Gilt", 10); p.lathe((c[0], c[1], c[2] + .045), [(r * .5, 0), (r, h * .22), (r * 1.05, h * .5), (r * .7, h * .85), (r * .25, h)], "Lamp" if lit else "Glass", 12); p.lathe((c[0], c[1], c[2] + .04 + h), [(r * .4, 0), (r * .4, .03), (r * .1, .05)], "Gilt", 8)
def lantern(p, c, lit=True):
    x, y, z = c  # z is the bottom of the glass
    for i in range(6):
        a, b = i * pi / 3, (i + 1) * pi / 3; q = lambda t, r, h: (x + cos(t) * r, y + sin(t) * r, z + h)
        p.face([q(a, .10, 0), q(b, .10, 0), q(b, .17, .36), q(a, .17, .36)], "Pane") if lit or i % 3 else None; p.beam(q(a, .102, 0), q(a, .175, .36), .018, "Iron", bev=.003); p.face([q(a, .22, .36), q(b, .22, .36), q(b, .07, .52), q(a, .07, .52)], "Iron"); p.beam(q(a, .2, .36), q(b, .2, .36), .03, "Iron", bev=.004)
    vessel(p, (x, y, z + .02), .055, .27, lit); p.lathe((x, y, z - .1), [(.01, 0), (.05, .05), (.11, .08), (.11, .11)], "Iron", 8); p.lathe((x, y, z + .5), [(.08, 0), (.08, .06), (.04, .08), (.05, .13), (.01, .2)], "Iron", 8)
def post(p, lit):
    p.lathe((0, 0, 0), [(.2, 0), (.2, .12), (.15, .16), (.15, .5), (.18, .54), (.10, .62), (.075, .8), (.06, 2.2), (.09, 2.24), (.055, 2.3), (.045, 3.35), (.08, 3.4), (.03, 3.5), (.01, 3.62)], "Iron", 12)
    p.tube([(.1, 0, .02), (.1, 0, 2.9), (.05, -.12, 3.2)], .017, "Gilt", 7); p.lathe((.1, 0, .95), [(.02, 0), (.055, .03), (.055, .2), (.02, .23)], "Lamp" if lit else "Glass", 10); [p.box((.07, 0, zz), (.12, .05, .03), "Iron") for zz in (.7, 1.6, 2.4)]
    p.tube([(0, 0, 3.25), (0, -.2, 3.52), (0, -.5, 3.66), (0, -.8, 3.58), (0, -.92, 3.36), (0, -.92, 3.2)], .026, "Iron", 8); p.tube([(0, 0, 2.95), (0, -.25, 3.12), (0, -.45, 3.4), (0, -.4, 3.6)], .016, "Iron", 6); lantern(p, (0, -.92, 2.62), lit)
@piece
def IchorLamp_Post(p): post(p, True)
@piece
def IchorLamp_PostDead(p): post(p, False)
def wall_lamp(p, lit): p.box((0, -.02, .5), (.16, .06, .7), "Iron"); p.tube([(0, 0, .35), (0, -.35, .55), (0, -.7, .72), (0, -.78, .62), (0, -.78, .5)], .026, "Iron", 8); p.tube([(0, 0, .75), (0, -.3, .68), (0, -.6, .7)], .016, "Iron", 6); lantern(p, (0, -.78, -.12), lit)
@piece
def IchorLamp_Wall(p): wall_lamp(p, True)
@piece
def IchorLamp_WallDead(p): wall_lamp(p, False)
@piece
def Pipe_Straight(p):
    """4 m of 0.6 m main."""
    p.tube([(-2, 0, 0), (2, 0, 0)], .3, "Plate", 20, cap=False)
    for x in (-1.93, 0): p.tube([(x - .06, 0, 0), (x + .06, 0, 0)], .39, "Iron", 20); [p.box((x, cos(a * pi / 5) * .345, sin(a * pi / 5) * .345), (.2, .045, .045), "Iron", (a * 36, 0, 0)) for a in range(10)]
@piece
def Pipe_Elbow(p):
    p.tube([(0, 0, 1.2 - 1.2)] + [(1.0 * sin(a * pi / 16), 0, 1.0 * (1 - cos(a * pi / 16))) for a in range(1, 9)], .3, "Plate", 20, cap=False); p.tube([(-.05, 0, 0), (.06, 0, 0)], .39, "Iron", 20); p.tube([(1, 0, .94), (1, 0, 1.06)], .39, "Iron", 20)
@piece
def Downpipe(p):
    p.tube([(0, -.09, 0), (0, -.09, 4)], .06, "Iron", 10, cap=False); [p.tube([(0, -.09, z), (0, -.09, z + .12)], .085, "Iron", 10) for z in (.2, 2.0, 3.6)]
@piece
def Downpipe_Hopper(p): p.lathe((0, -.14, 3.5), [(.06, 0), (.08, .1), (.17, .26), (.17, .42), (.19, .44), (.19, .5)], "Iron", 4); p.tube([(0, -.09, 0), (0, -.09, 3.55)], .06, "Iron", 10, cap=False); [p.tube([(0, -.09, z), (0, -.09, z + .12)], .085, "Iron", 10) for z in (.3, 2.1)]
@piece
def Downpipe_Shoe(p): p.tube([(0, -.09, 4), (0, -.09, .5), (0, -.14, .32), (0, -.32, .22)], .06, "Iron", 10, cap=False); [p.tube([(0, -.09, z), (0, -.09, z + .12)], .085, "Iron", 10) for z in (.7, 2.2, 3.6)]; p.box((0, -.55, .0), (.6, .45, .05), "Iron"); [p.box((-.22 + i * .11, -.55, .035), (.05, .4, .03), "Dark") for i in range(5)]
@piece
def Gantry_Leg(p):
    for q in (-1, 1): p.beam((0, q * 1.0, 0), (0, q * .45, 2.7), .16, "Iron"); p.box((0, q * 1.0, .04), (.5, .4, .08), "Iron")
    p.beam((0, -.9, .5), (0, .55, 2.2), .08, "Iron"); p.beam((0, .9, .5), (0, -.55, 2.2), .08, "Iron"); p.beam((0, -.9, .5), (0, .9, .5), .09, "Iron")
@piece
def Ground_Cobble(p): ground(p, 0)
@piece
def Ground_Puddle(p): ground(p, 1)
@piece
def Ground_Damaged(p): ground(p, 2)
def ground(p, kind):
    """4 m of paving. Every edge is at the same height, so tiles mix and rotate freely. Water sits 1.2 cm down."""
    n = 32; r = p.rnd; B = [(r.uniform(-1.0, 1.0), r.uniform(-1.0, 1.0), r.uniform(.25, .75), r.uniform(.4, 1)) for _ in range(9)]; edge = lambda x, y: min(1, (2 - max(abs(x), abs(y))) / .55)
    def dip(x, y): return max(0, min(1, sum(w * math.exp(-(((x - a) / R) ** 2 + ((y - b) / (R * 1.5)) ** 2) * 1.6) for a, b, R, w in B) - .55)) * edge(x, y)
    bump = lambda x, y: (.012 * sin(x * 2.3 + 1) * sin(y * 1.9) + .008 * sin(x * 5 + y * 3)) * edge(x, y)
    h = lambda x, y: .006 + (abs(bump(x, y)) if kind != 1 else bump(x, y) * .5) - (0, .05, .13)[kind] * dip(x, y)
    for i in range(n):
        for j in range(n):
            x, y, d = -2 + i * 4 / n, -2 + j * 4 / n, 4 / n; m = dip(x + d / 2, y + d / 2)
            p.face([(x, y, h(x, y)), (x + d, y, h(x + d, y)), (x + d, y + d, h(x + d, y + d)), (x, y + d, h(x, y + d))], "Earth" if kind == 2 and m > .16 else "Cobble", 1 - .35 * m, True, out=(x, y, -9))
    if kind == 2:
        for _ in range(46):
            x, y = r.uniform(-1.8, 1.8), r.uniform(-1.8, 1.8); m = dip(x, y)
            if m > .05 or r.random() < .16: p.box((x, y, h(x, y) + .035), (r.uniform(.16, .3), r.uniform(.13, .2), .11), "Cobble", (r.uniform(-28, 28), r.uniform(-28, 28), r.uniform(0, 180)), .025, wob=.012)
@piece
def Kerb(p): [p.box((-1.5 + i, .15, .02), (.985, .3, .26), "Stone", bev=.03, wob=.008) for i in range(4)]; p.box((0, .95, .03), (4, 1.3, .2), "Stone", bev=.01, shade=.8)
@piece
def Kerb_Broken(p):
    r = p.rnd
    for i in range(4): p.box((-1.5 + i, .15 - (.12 if i == 2 else 0), .02 - (.05 if i == 2 else 0)), (.985 if i != 1 else .55, .3, .26), "Stone", (r.uniform(-3, 3), (0, 0, 7, 0)[i], (0, 0, 9, 0)[i]), .04, wob=.02)
    p.box((0, 1.0, -.02), (4, 1.2, .1), "Earth"); x = -2
    while x < 1.9: w = r.uniform(.5, .9); [p.box((min(1.7, x + w / 2), .65 + j * .62, .04 + r.uniform(-.02, .03)), (w - .03, .6, .16), "Stone", (r.uniform(-5, 5), r.uniform(-5, 5), r.uniform(-3, 3)), .02, wob=.03) for j in range(2) if r.random() < .78]; x += w
    for _ in range(9): p.box((r.uniform(-1.8, 1.8), r.uniform(-.5, 1.4), .06), [r.uniform(.08, .26) for _ in range(3)], "Stone", [r.uniform(0, 90) for _ in range(3)], .02, wob=.02)
@piece
def Tools_Dropped(p):
    """Pick, shovel, bucket and a coil of rope, left where they fell."""
    p.tube([(-.7, 0, .05), (.35, .25, .06)], .02, "Planks", 7); p.tube([(.20, .72, .03), (.30, .48, .09), (.36, .25, .10), (.40, .02, .09), (.40, -.22, .03)], [.008, .026, .034, .026, .008], "Iron", 6)
    p.tube([(-.5, -.75, .06), (.55, -.55, .05)], .019, "Planks", 7); p.box((.72, -.52, .045), (.36, .26, .02), "Iron", (4, -5, 11), .01); p.tube([(-.52, -.85, .06), (-.6, -.77, .06), (-.55, -.66, .06)], .016, "Planks", 6)
    p.tube([(-.95, .55, .16), (-.62, .75, .17)], [.12, .165], "Iron", 14, cap=False); p.tube([(-.95, .55, .16), (-.94, .556, .16)], .12, "Iron", 14)
    p.tube([(-.15 + cos(a * .5) * (.21 + .02 * sin(a)), -.25 + sin(a * .5) * .21, .02 + a * .0016) for a in range(58)], .016, "Cloth", 6)
@piece
def Planks_Fallen(p): [p.box((p.rnd.uniform(-.4, .4), p.rnd.uniform(-.5, .5), .03 + i * .035), (p.rnd.uniform(1.1, 2.3), .2, .035), "Planks", (p.rnd.uniform(-3, 3), p.rnd.uniform(-5, 5), p.rnd.uniform(-40, 40)), .008) for i in range(9)]
@piece
def Rail_Track(p):
    for i in range(6): p.box((-1.67 + i * .667, 0, .02), (.24, 1.75, .14), "Planks", (0, 0, p.rnd.uniform(-3, 3)), .02, wob=.01)
    for q in (-1, 1): p.box((0, q * .5, .17), (4, .07, .05), "Iron", bev=.012); p.box((0, q * .5, .12), (4, .025, .1), "Iron"); p.box((0, q * .5, .09), (4, .13, .02), "Iron")
@piece
def Awning(p):
    for i in range(8):
        x = -1.95 + i * .4875; w = .49; sag = lambda t: .10 * sin(t * pi); pr = [(-.05 - 1.45 * t, -.75 * t - sag(t)) for t in (0, .33, .66, 1)]
        for (ya, za), (yb, zb) in zip(pr, pr[1:]): p.face([(x, yb, zb), (x + w, yb, zb), (x + w, ya, za), (x, ya, za)], "Cloth", 1 if i % 2 else .55, True)
        y, z = pr[-1]; m = p.rnd.randint(3, 5); 
        for k in range(m): L = p.rnd.uniform(.08, .5); p.face([(x + w * k / m, y, z), (x + w * (k + .55) / m, y - .02, z - L), (x + w * (k + 1) / m, y, z)], "Cloth", 1 if i % 2 else .55)
    p.tube([(-1.95, -1.5, -.76), (1.95, -1.5, -.76)], .025, "Iron", 6); [p.tube([(q, -1.5, -.76), (q, 0, -.95)], .02, "Iron", 6) for q in (-1.9, 1.9)]
@piece
def Banner(p):
    n = 9; H = 3.2; W = 1.1; tail = [H * (1 - .28 * abs(i - n / 2) / n * p.rnd.uniform(.4, 1.6)) for i in range(n + 1)]; wv = lambda i, t: -.07 - .05 * sin(i * 1.4) * t
    for i in range(n):
        for k in range(6): a, b = k / 6, (k + 1) / 6; q = lambda j, t: (-W / 2 + W * j / n, wv(j, t), -tail[j] * t); p.face([q(i, b), q(i + 1, b), q(i + 1, a), q(i, a)], "Cloth", 1, True)
    p.tube([(-.72, -.07, .03), (.72, -.07, .03)], .025, "Iron", 8); c = (0, -.15, -1.25); g = lambda a, b, t=.028: p.beam((c[0] + a[0], c[1], c[2] + a[1]), (c[0] + b[0], c[1], c[2] + b[1]), t, "Gilt", .008, bev=.002)
    g((0, .62), (0, -.95)); g((-.3, .12), (.3, .12)); [g((cos(i * pi / 10) * .26, .12 + sin(i * pi / 10) * .26), (cos((i + 1) * pi / 10) * .26, .12 + sin((i + 1) * pi / 10) * .26)) for i in range(20)]
    for q in (-1, 1): g((0, -.2), (q * .22, -.38)); g((q * .22, -.38), (q * .2, -.6)); g((0, .62), (q * .1, .48)); g((q * .3, .12), (q * .3, .3))
@piece
def Crate(p):
    p.box((0, 0, .5), (.94, .94, .94), "Planks", bev=.01, shade=.8)
    for z in (.06, .94): [p.box((0, q * .47, z), (1, .07, .12), "Planks", bev=.01) for q in (-1, 1)]; [p.box((q * .47, 0, z), (.07, .88, .12), "Planks", bev=.01) for q in (-1, 1)]
    for a in (-1, 1):
        for b in (-1, 1): p.box((a * .47, b * .47, .5), (.1, .1, 1), "Planks", bev=.01); p.box((a * .48, b * .48, .5), (.03, .03, .98), "Iron")
    [p.beam((-.42, q * .49, .14), (.42, q * .49, .86), .1, "Planks", .03) for q in (-1, 1)]
@piece
def Barrel(p):
    p.lathe((0, 0, 0), [(.29, 0), (.36, .22), (.38, .47), (.36, .72), (.29, .94), (.27, .94), (.26, .9), (.01, .9)], "Planks", 18); [p.lathe((0, 0, z), [(r, 0), (r + .004, .06)], "Iron", 18) for z, r in ((.03, .31), (.24, .371), (.64, .374), (.85, .322))]
@piece
def Minecart(p):
    B, T = [(-.75, -.45, .5), (.75, -.45, .5), (.75, .45, .5), (-.75, .45, .5)], [(-1.05, -.62, 1.3), (1.05, -.62, 1.3), (1.05, .62, 1.3), (-1.05, .62, 1.3)]
    for i in range(4): j = (i + 1) % 4; p.face([B[i], B[j], T[j], T[i]], "Plate", 1); p.beam(T[i], T[j], .08, "Iron", bev=.015); p.beam(B[i], T[i], .07, "Iron", bev=.015); p.face([T[i], T[j], (T[j][0] * .9, T[j][1] * .85, 1.2), (T[i][0] * .9, T[i][1] * .85, 1.2)][::-1], "Iron", .5)
    p.box((0, 0, .42), (1.7, .5, .16), "Iron"); p.box((0, 0, 1.16), (1.9, 1.05, .06), "Dark")
    for i in range(46): p.box((p.rnd.uniform(-.85, .85), p.rnd.uniform(-.45, .45), 1.2 + p.rnd.uniform(0, .14)), [p.rnd.uniform(.12, .3) for _ in range(3)], "IchorRock", [p.rnd.uniform(0, 180) for _ in range(3)], .03, wob=.02)
    for a in (-.5, .5): p.tube([(a, -.6, .3), (a, .6, .3)], .03, "Iron", 8); [p.tube([(a, q * .5 - .04, .3), (a, q * .5 + .04, .3)], .22, "Iron", 18) for q in (-1, 1)]
@piece
def Gantry(p):
    """12 m lattice girder across the street, centred."""
    for y in (-.62, .62):
        for z in (0, 1.05): p.box((0, y, z), (12, .12, .12), "Iron", bev=.01, shade=1)
        for i in range(12): x = -6 + i; p.beam((x, y, 0 if i % 2 else 1.05), (x + 1, y, 1.05 if i % 2 else 0), .06, "Iron", .03); p.box((x, y, .55), (.07, .05, 1.1), "Iron"); p.box((x + .5, y, 1.65), (.04, .04, 1.1), "Iron")
        for z in (1.65, 2.2): p.tube([(-6, y, z), (6, y, z)], .022, "Iron", 6)
    [p.box((-6 + i * .5, 0, 1.12), (.44, 1.24, .05), "Planks", wob=.008) for i in range(25)]; [p.box((-6 + i, 0, 0), (.06, 1.2, .06), "Iron") for i in range(13)]
    for x, L in ((-1.8, 2.2), (2.4, 3.1)):
        for k in range(int(L / .13)): p.box((x, 0, -.1 - k * .13), (.07 if k % 2 else .02, .02 if k % 2 else .07, .16), "Iron", bev=.008)
        p.tube([(x + .16 * sin(a), 0, -L - .25 + .16 * cos(a)) for a in [i * pi / 8 for i in range(-1, 12)]], .03, "Iron", 7)
@piece
def Viaduct(p):
    """8 m bay, 8 m to the deck, open through the arch."""
    p.wall(8, 8, (0, 5.4, 0, 3.6, True), mat="Stone", depth=3); p.arch(0, 2.7, 3.6, .55, .14, .6, 21)
    for q in (-1, 1): p.box((q * 3.35, -.02, 1.75), (1.0, .5, 3.5), "Stone", bev=.04, shade=1); p.box((q * 3.35, -.05, 3.55), (1.2, .7, .26), "Stone", bev=.05); p.box((q * 3.35, -.05, .3), (1.2, .7, .6), "Stone", bev=.05); p.box((q * 3.6, .0, 5.8), (.5, .34, 4.2), "Stone", bev=.04, shade=1)
    p.box((0, -.05, 7.85), (8, .7, .3), "Stone", bev=.06, shade=1); p.face([(-4, 0, 8), (4, 0, 8), (4, 3, 8), (-4, 3, 8)], "Cobble"); [p.box((-3.75 + i * .5, -.22, 7.6), (.24, .3, .24), "Stone", bev=.03) for i in range(16)]
@piece
def Arch_Bricked(p):
    """Fills one viaduct arch: bricked up in a hurry, with a small door nailed shut."""
    p.box((0, 1.05, 3.2), (5.6, .4, 6.4), "Brick", bev=.004, shade=.8); p.box((.7, .84, 1.1), (1.1, .1, 2.2), "Panel"); p.box((.7, .8, 2.3), (1.5, .2, .24), "Stone", bev=.02)
    for z, a in ((.7, 6), (1.25, -5), (1.8, 9)): p.box((.7, .76, z), (1.7, .04, .2), "Planks", (0, a, 0), .01)
    for i in range(22): r = p.rnd; p.box((r.uniform(-2.5, -.2), r.uniform(.3, .75), r.uniform(.04, .3)), (.22, .11, .075), "Brick", [r.uniform(-30, 30), r.uniform(-30, 30), r.uniform(0, 180)], .008)
@piece
def Arch_Gate(p):
    """Fills one viaduct arch: a chained iron gate with the tunnel running on into the dark behind it."""
    top = lambda x: 3.6 + math.sqrt(max(0, 2.68 ** 2 - x * x))
    for i in range(27): x = -2.6 + i * .2; p.tube([(x, .8, .06), (x, .8, top(x))], .03 if i % 13 else .06, "Iron", 6)
    for z in (.25, 1.5, 2.9, 4.3): w = 2.68 if z < 3.6 else math.sqrt(2.68 ** 2 - (z - 3.6) ** 2); p.box((0, .8, z), (2 * w, .07, .1), "Iron", bev=.01)
    for q in (-.18, .18): p.box((q, .74, 1.72), (.1, .06, 3.3), "Iron", bev=.01)
    p.tube([(-.3, .72, 1.75), (-.1, .66, 1.55), (.1, .66, 1.6), (.3, .72, 1.8)], .035, "Iron", 7); p.box((0, .64, 1.45), (.2, .09, .26), "Plate", bev=.02)
    p.box((0, 2.85, 3.2), (5.6, .1, 6.4), "Dark")
@piece
def Rubble(p):
    for i in range(70):
        r = p.rnd.random() ** .6 * 1.2; a = p.rnd.uniform(0, 2 * pi); s = p.rnd.uniform(.5, 1.3); p.box((cos(a) * r, sin(a) * r * .7, max(.03, .5 * (1 - r / 1.2) + p.rnd.uniform(-.1, .06))), (.22 * s, .11 * s, .075 * s), "Brick" if i % 4 else "Stone", [p.rnd.uniform(-40, 40), p.rnd.uniform(-40, 40), p.rnd.uniform(0, 180)], .008, wob=.01)
@piece
def Wall_Broken(p):
    """Waist-high cover, 3 m."""
    for r in range(17):
        edge = 1.5 - max(0, r - 7) * p.rnd.uniform(.06, .12); x = -edge + (.11 if r % 2 else 0) - p.rnd.uniform(0, .1)
        while x < edge * .8 + p.rnd.uniform(-.1, .1): p.box((x, p.rnd.uniform(-.01, .01), .04 + r * .078), (.215, .3, .068), "Brick", (0, p.rnd.uniform(-.6, .6), p.rnd.uniform(-1.5, 1.5)), .008, wob=.004); x += .226
@piece
def Sign_CrowLantern(p): p.text("CROW & LANTERN", (0, 0, 0), .52)
@piece
def Sign_Merrick(p): p.box((0, 0, 0), (3.5, .1, 1.5), "Slate", bev=.03, shade=.7); [p.box(c, d, "Planks", bev=.03) for c, d in (((0, -.04, .76), (3.7, .16, .1)), ((0, -.04, -.76), (3.7, .16, .1)), ((-1.8, -.04, 0), (.1, .16, 1.6)), ((1.8, -.04, 0), (.1, .16, 1.6)))]; p.text("MERRICK & HOLLOWAY", (0, -.06, .3), .29); p.text("ICHOR REFINERS", (0, -.06, -.2), .36)
def board(p, w, rows, mat="Planks"):
    h = .2 + sum(z * 1.35 for _, z in rows); p.box((0, 0, 0), (w, .07, h), mat, bev=.02, shade=.8); [p.box((0, -.03, q * h / 2), (w + .12, .12, .07), "Planks", bev=.02) for q in (-1, 1)]; y = h / 2 - .1
    for t, z in rows: p.text(t, (0, -.05, y - z * .68), z); y -= z * 1.35
@piece
def Sign_Blackwell(p): board(p, 3.4, (("BLACKWELL EXCHANGE", .3), ("ICHOR BOUGHT & SOLD", .24)))
@piece
def Sign_Lodgings(p): board(p, 1.9, (("LODGINGS", .3), ("NO DELVERS", .17)))
@piece
def Sign_Lift(p): board(p, 1.7, (("TO THE LIFT", .22),), "Plate")
@piece
def Sign_Hanging(p):
    p.tube([(0, 0, 0), (0, -1.1, 0)], .025, "Iron", 8); p.tube([(0, 0, -.5), (0, -.4, -.35), (0, -.75, -.02)], .018, "Iron", 6); p.box((0, -.72, -.62), (.06, .75, .95), "Panel", bev=.02); [p.tube([(0, y, 0), (0, y, -.16)], .012, "Iron", 5) for y in (-.45, -1.0)]
    for q in (-1, 1): lz = -.62; p.lathe((q * .04, -.72, lz - .18), [(.1, 0), (.15, .28), (.05, .36)], "Gilt", 6)
@piece
def Wall_Doorway(p):
    """Upper-floor way out: frame split, door gone."""
    p.wall(4, 4, (0, 1.5, 0, 2.45, False), reveal="Stone", depth=.5); p.box((0, .25, -.03), (1.5, .5, .06), "Stone"); p.box((0, .06, 2.62), (1.95, .3, .3), "Stone", bev=.03)
    for q in (-1, 1): p.box((q * .72, .25, 1.22), (.1, .16, 2.44), "Planks", (0, q * 1.5, 0), .015)
    p.box((.2, .22, 2.3), (1.5, .04, .2), "Planks", (0, 16, 0)); p.box((-.62, .3, 1.5), (.3, .05, .2), "Planks", (0, 25, 0))
@piece
def Blackout_Flat(p): p.face([(-2, .36, 0), (2, .36, 0), (2, .36, 4), (-2, .36, 4)], "Dark")  # for a window with somebody's room close behind it
@piece
def Blackout(p): p.face([(-2, 1.22, 0), (2, 1.22, 0), (2, 1.22, 4), (-2, 1.22, 4)], "Dark")  # behind the deepest door
# --- interiors: 4 m bays, 6 m deep, behind any wall piece. Floor top is at the origin's height.
def floor(p, hole=None, ragged=0.):
    """hole = (x0, x1, y0, y1)"""
    def segs(y):
        if not hole or not hole[2] < y < hole[3]: return [(-2, 2)]
        r = lambda: p.rnd.uniform(-ragged, ragged * .4); return [(a, b) for a, b in ((-2, hole[0] - r()), (hole[1] + r(), 2)) if b - a > .05]
    for i in range(24):
        y = .545 + i * .25
        for a, b in segs(y): p.box(((a + b) / 2, y, -.03), (b - a, .243, .06), "Planks", (p.rnd.uniform(-.6, .6), 0, 0), .006); p.box(((a + b) / 2, y, -.26), (b - a, .25, .03), "Planks", bev=.004, shade=.55)
        if i % 3 == 1: [p.box(((a + b) / 2, y, -.15), (b - a, .07, .19), "Planks", bev=.008, shade=.6) for a, b in segs(y)]
@piece
def Int_Floor(p): floor(p)
@piece
def Int_FloorBroken(p):
    floor(p, (-.7, 1.3, 1.7, 4.3), .45); [p.box((p.rnd.uniform(-.5, 1), p.rnd.uniform(2, 4), -p.rnd.uniform(.3, .7)), (p.rnd.uniform(.5, 1.1), .2, .04), "Planks", (p.rnd.uniform(-30, 30), p.rnd.uniform(35, 75), p.rnd.uniform(0, 90))) for _ in range(5)]
def stairhole(p, q):
    floor(p, (-2, -.8, 2.2, 5.4) if q < 0 else (.8, 2, 2.2, 5.4)); x = q * .74
    for y in (2.2, 3.2, 4.2, 5.2): p.lathe((x, y, 0), [(.04, 0), (.03, .5), (.045, .55), (.03, .6), (.05, 1.02)], "Planks", 8)
    p.box((x, 3.7, 1.0), (.07, 3.1, .06), "Planks"); p.box((q * 1.4, 2.16, 1.0), (1.3, .07, .06), "Planks"); [p.box((x, 2.4 + i * .2, .5), (.025, .025, 1), "Planks") for i in range(15) if p.rnd.random() < .8]
@piece
def Int_FloorStairL(p): stairhole(p, -1)
@piece
def Int_FloorStairR(p): stairhole(p, 1)
STAIR_FOOT = 1.54  # where an indoor stair starts: 90 cm in from the front wall, so there is room to get on to it
def stair(p, q):
    x = q * 1.37; n = 20; y0 = STAIR_FOOT; t = (5.4 - y0) / n
    for i in range(n): p.box((x, y0 + t * (i + .5), .2 * (i + 1) - .025), (1.08, t + .03, .05), "Planks", (0, p.rnd.uniform(-1, 1), 0), .01); p.box((x, y0 + t * i + .01, .2 * i + .1), (1.06, .02, .2), "Planks", shade=.6)
    for e in (-1, 1): p.beam((x + e * .55, y0, .02), (x + e * .55, 5.4, 3.95), .05, "Planks", .26)
    e = -q; p.beam((x + e * .55, y0 + t * 3, 1.62), (x + e * .55, y0 + t * 11, 3.22), .06, "Planks"); [p.box((x + e * .55, y0 + t * i, .2 * i + .55), (.03, .03, 1), "Planks") for i in range(4, 11) if i % 5]; p.box((x + e * .55, y0 + t * 3, 1.08), (.1, .1, 1.24), "Planks")  # the rail starts three steps up, so you can turn on to the stair
@piece
def Int_StairL(p): stair(p, -1)
@piece
def Int_StairR(p): stair(p, 1)
@piece
def Int_Back(p):
    p.box((0, 6.5, 1.98), (4, .16, 3.96), "Brick", bev=0.001, shade=.8); p.box((0, 6.39, .55), (4, .05, 1.1), "Panel", shade=.9); p.box((0, 6.36, 1.13), (4, .09, .07), "Planks"); p.box((0, 6.37, .09), (4, .07, .18), "Planks")
def side(p, gap):
    h = .264
    for r in range(15):
        z = r * h; cut = None
        if gap == "door" and z < 2.2: cut = (3.3, 4.5)
        if gap == "hole" and z < 2.6: m = 3.4 + p.rnd.uniform(-.1, .1); w = 1.15 - .28 * max(0, z - 1.2) + p.rnd.uniform(-.1, .18); cut = (m - w, m + w)
        for a, b in ([(.5, cut[0]), (cut[1], 6.42)] if cut else [(.5, 6.42)]): p.box((-2, (a + b) / 2, z + h / 2), (.24, b - a, h), "Brick", bev=.012 if cut and gap == "hole" else .001, shade=.85)
    if gap == "door": [p.box((-2, y, 1.12), (.3, .1, 2.24), "Planks") for y in (3.3, 4.5)]; p.box((-2, 3.9, 2.28), (.3, 1.4, .12), "Planks")
    if gap == "hole": [p.box((-2 + p.rnd.uniform(-1, 1), 3.4 + p.rnd.uniform(-1.1, 1.1), .05), (.22, .11, .075), "Brick", [p.rnd.uniform(0, 90) for _ in range(3)]) for _ in range(34)]
@piece
def Int_Side(p): side(p, None)
@piece
def Int_SideDoor(p): side(p, "door")
@piece
def Int_SideHole(p): side(p, "hole")
@piece
def End_Pier(p):
    """Stone-quoined pier that closes the open end of a terrace, between the front wall and the side wall. Origin on the bay line."""
    p.box((-.17, .42, 2), (.36, 1.0, 4), "Brick", bev=.004)
    for i in range(10): d = 1.03 if i % 2 else .62; p.box((-.17, -.10 + d / 2, .2 + i * .4), (.40, d, .394), "Stone", bev=.006, shade=p.rnd.uniform(.82, 1.1))   # one on another, long and short by turns
@piece
def Int_Beam(p): p.box((2, 3.4, 3.6), (.22, 6, .26), "Planks", bev=.02); p.box((2, 3.6, 1.75), (.2, .2, 3.5), "Planks", bev=.02)
@piece
def Stair_Iron(p):
    """8 m of outside stair in two flights, folding back on itself. Starts at the origin going +X, ends over the wall at y=-2.9."""
    def flight(x0, x1, y, z):
        d = (x1 - x0) / 20
        for i in range(20): p.box((x0 + d * (i + .5), y, z + .2 * (i + 1) - .02), (abs(d) + .02, 1.1, .04), "Plate")
        for e in (-.57, .57):
            p.beam((x0, y + e, z), (x1, y + e, z + 4), .05, "Iron", .22); p.beam((x0, y + e, z + 1.1), (x1, y + e, z + 5.1), .04, "Iron"); [p.box((x0 + d * i, y + e, z + .2 * i + .55), (.03, .03, 1.1), "Iron") for i in range(0, 21, 4)]
    flight(0, 5.2, 0, 0); flight(5.2, 0, -1.3, 4); p.box((5.85, -.65, 3.97), (1.3, 2.4, .06), "Plate"); p.box((-.65, -1.95, 7.97), (1.3, 2.3, .06), "Plate")
    for a, b in (((6.5, .55, 5.05), (6.5, -1.85, 5.05)), ((-1.3, -.75, 9.05), (-1.3, -2.8, 9.05)), ((-1.3, -.75, 9.05), (0, -.75, 9.05)), ((5.2, .57, 5.05), (6.5, .57, 5.05)), ((5.2, -1.87, 5.05), (6.5, -1.87, 5.05))): p.beam(a, b, .04, "Iron"); [p.box((*q[:2], q[2] - .53), (.04, .04, 1.06), "Iron") for q in (a, b)]
    for x, y, z in ((6.45, .5, 3.95), (6.45, -1.8, 3.95), (5.25, .5, 3.95), (-1.25, -.8, 7.95)): p.box((x, y, z / 2), (.12, .12, z), "Iron")
# --- the parts of a house you see from behind, beside and above. closed.py puts them on; origin as for a wall piece, 4 m a storey
DEEP, THIN = 6.86, 1.46
def house_back(p, d): p.box((0, d - .11, 2), (4, .22, 4), "Brick", bev=.001, shade=.72)
def house_side(p, d): p.box((0, (.03 + d) / 2, 2), (.3, d - .03, 4), "Brick", bev=.004, shade=.78)
def gable(p, poly):
    for x in (-.14, .14): p.face([(x, y, z) for y, z in poly], "Brick", .72, out=(-x * 9, 1, 1), both=False)
    for (a, b), (c, d) in zip(poly, poly[1:] + poly[:1]): p.face([(-.14, a, b), (.14, a, b), (.14, c, d), (-.14, c, d)], "Stone", .8, out=(0, sum(q[0] for q in poly) / len(poly), sum(q[1] for q in poly) / len(poly)), both=False)
@piece
def House_Back(p): house_back(p, DEEP)
@piece
def House_BackThin(p): house_back(p, THIN)
@piece
def House_Side(p): house_side(p, DEEP)
@piece
def House_SideThin(p): house_side(p, THIN)
@piece
def House_RoofBack(p):
    """Rear slope that closes a mansard, and the ceiling under it."""
    p.face([(-2, 5, 3.2), (2, 5, 3.2), (2, DEEP + .1, -.02), (-2, DEEP + .1, -.02)], "Slate", .8); p.face([(-2, .1, -.01), (2, .1, -.01), (2, DEEP, -.01), (-2, DEEP, -.01)], "Slate", .5)
@piece
def House_Gable(p): gable(p, [(.12, -.05), (1.32, 2.62), (5, 3.24), (DEEP + .08, -.05)])
@piece
def Roof_Lean(p):
    """A roof for a house with no room behind its front: up the front as a mansard, straight down the back."""
    p.face([(-2, .1, 0), (2, .1, 0), (2, 1.3, 2.6), (-2, 1.3, 2.6)], "Slate", 1, uv=[(-1, 0), (1, 0), (1, 1.43), (-1, 1.43)]); p.face([(-2, 1.3, 2.6), (2, 1.3, 2.6), (2, THIN + .04, -.02), (-2, THIN + .04, -.02)], "Slate", .75); p.tube([(-2, 1.28, 2.62), (2, 1.28, 2.62)], .08, "Iron", 8); p.tube([(-2, -.05, .06), (2, -.05, .06)], .09, "Iron", 8)
@piece
def House_GableThin(p): gable(p, [(.12, -.05), (1.32, 2.62), (THIN + .02, -.05)])
@piece
def House_Band(p): p.box((0, .3 + (DEEP - .3) / 2, .29), (4.02, DEEP - .3, .64), "Brick", bev=.002, shade=.75)  # behind the cornice, between the top storey and the roof
@piece
def House_BandThin(p): p.box((0, .3 + (THIN - .3) / 2, .29), (4.02, THIN - .3, .64), "Brick", bev=.002, shade=.75)
# --- what people left behind
def chair(p, M):
    """Seat, two short front legs, two long back legs with three slats between them. M places the finished chair."""
    k = len(p.v)
    for x in (-.19, .19): p.box((x, -.18, .215), (.045, .045, .43), "Planks"); p.beam((x, .18, 0), (x, .26, .92), .045, "Planks"); p.box((x, 0, .18), (.025, .34, .03), "Planks")
    p.box((0, -.01, .45), (.45, .44, .04), "Planks"); p.box((0, -.18, .22), (.36, .025, .03), "Planks")
    for z in (.60, .73, .86): p.box((0, .18 + .08 * z / .92, z), (.35, .022, .075), "Planks", (5, 0, 0))
    for i in range(k, len(p.v)): p.v[i] = M @ p.v[i]
@piece
def Chair(p): chair(p, Matrix.Identity(4))
@piece
def Chair_Fallen(p): chair(p, Matrix.Translation((0, -.45, .203)) @ Matrix.Rotation(math.radians(-85), 4, "X"))
@piece
def Table(p): p.box((0, 0, .74), (1.3, .8, .05), "Planks"); [p.box((x, y, .36), (.08, .08, .72), "Planks") for x in (-.55, .55) for y in (-.32, .32)]; [p.lathe((p.rnd.uniform(-.5, .5), p.rnd.uniform(-.3, .3), .765), [(.04, 0), (.04, .16), (.015, .21), (.015, .28)], "Glass", 8) for _ in range(3)]; p.box((.1, .05, .775), (.3, .21, .01), "Paper", (0, 0, 20))
@piece
def Bed_Iron(p):
    for y, h in ((-.98, .8), (.98, 1.15)): [p.tube([(x, y, 0), (x, y, h)], .02, "Iron", 7) for x in (-.45, -.22, 0, .22, .45)]; p.tube([(-.45, y, h), (.45, y, h)], .022, "Iron", 7)
    p.box((0, 0, .32), (.92, 1.95, .04), "Iron"); p.box((.04, .05, .43), (.88, 1.8, .16), "Paper", (0, 2, 3), .05, wob=.03); p.box((-.15, -.3, .53), (.75, .95, .07), "Cloth", (3, 6, 14), .03, wob=.05)
@piece
def Suitcase_Open(p):
    p.box((0, 0, .08), (.7, .45, .15), "Planks", bev=.03); p.box((0, .0, .16), (.62, .38, .02), "Cloth"); p.box((0, .33, .24), (.7, .06, .45), "Planks", (-24, 0, 0), .025); p.box((.3, -.5, .03), (.42, .3, .05), "Cloth", (0, 4, 35), .02, wob=.012); p.box((-.4, -.45, .03), (.35, .22, .05), "Paper", (3, 0, -20), .02, wob=.012)
@piece
def Wardrobe(p): p.box((0, 0, 1), (1.2, .55, 2), "Panel", bev=.02); p.box((0, 0, 2.04), (1.32, .64, .1), "Planks", bev=.03); p.box((0, 0, .06), (1.28, .6, .14), "Planks", bev=.02)
@piece
def Pram(p):
    p.tube([(x, 0, .62 - .28 * math.sqrt(max(0, 1 - (x / .5) ** 2))) for x in [-.5 + i / 8 for i in range(9)]], [.02 + .24 * math.sqrt(max(0, 1 - (x / .52) ** 2)) for x in [-.5 + i / 8 for i in range(9)]], "Cloth", 12)
    for a in range(5): t = a * pi / 8; p.tube([(.12 + .42 * cos(t), .27 * cos(k * pi / 8), .62 + .42 * sin(t) * sin(k * pi / 8)) for k in range(9)], .012, "Iron", 5)
    for x in (-.32, .32): [p.tube([(x + r * cos(k * pi / 10), y, .2 + r * sin(k * pi / 10)) for k in range(21)], .012, "Iron", 5) for y in (-.27, .27) for r in (.19,)]; p.beam((x, 0, .2), (-x * .4, 0, .5), .025, "Iron"); p.tube([(x, -.27, .2), (x, .27, .2)], .01, "Iron", 5)
    p.tube([(-.45, -.2, .7), (-.85, -.2, .95), (-.85, .2, .95), (-.45, .2, .7)], .014, "Iron", 6)
@piece
def Ichor_Portable(p): p.lathe((0, 0, 0), [(.09, 0), (.1, .03), (.1, .1), (.06, .13)], "Iron", 12); vessel(p, (0, 0, .12), .055, .17); [p.tube([(.085 * cos(a), .085 * sin(a), .1), (.095 * cos(a), .095 * sin(a), .24), (.02 * cos(a), .02 * sin(a), .40)], .006, "Iron", 5) for a in (0, pi / 2, pi, 3 * pi / 2)]; p.tube([(-.05, 0, .40), (-.03, 0, .47), (.03, 0, .47), (.05, 0, .40)], .006, "Iron", 5)
def ceiling(p, lit):
    """Hangs from the origin. The feed pipe runs 4 m along X at the ceiling."""
    p.tube([(-2, 0, -.05), (2, 0, -.05)], .022, "Gilt", 7); [p.box((x, 0, -.03), (.03, .07, .07), "Iron") for x in (-1.5, -.5, .5, 1.5)]; p.tube([(0, 0, -.05), (0, 0, -.42)], .014, "Gilt", 7); p.tube([(-.06, 0, -.2), (.06, 0, -.2)], .02, "Iron", 8)
    p.lathe((0, 0, -.62), [(.30, 0), (.29, .03), (.10, .16), (.03, .22)], "Iron", 18); p.lathe((0, 0, -.8), [(.02, 0), (.085, .06), (.10, .13), (.07, .22), (.05, .25)], "Lamp" if lit else "Glass", 14); [p.tube([(.09 * cos(a), .09 * sin(a), -.58), (.115 * cos(a), .115 * sin(a), -.7), (.02 * cos(a), .02 * sin(a), -.83)], .005, "Iron", 5) for a in [i * pi / 3 for i in range(6)]]
@piece
def Ichor_Ceiling(p): ceiling(p, True)
@piece
def Ichor_CeilingDead(p): ceiling(p, False)
@piece
def Mine_Lamp(p):
    """A lamp hung by its chain from a nail in the beam: no gas pipes down here. Origin at the nail."""
    p.tube([(0, 0, .05), (0, -.03, 0), (0, 0, -.03)], .008, "Iron", 6)
    for i in range(8): z = -.045 - i * .042; p.tube([V((cos(t) * .010 * (i % 2), cos(t) * .010 * (1 - i % 2), z + sin(t) * .024)) for t in (k * pi / 4 for k in range(9))], .0035, "Iron", 4, cap=False)
    p.tube([(-.06, 0, -.47), (-.045, 0, -.40), (0, 0, -.37), (.045, 0, -.40), (.06, 0, -.47)], .006, "Iron", 5); p.lathe((0, 0, -.56), [(.115, 0), (.11, .02), (.06, .08), (.03, .10)], "Iron", 14)
    p.lathe((0, 0, -.74), [(.05, 0), (.062, .05), (.06, .12), (.045, .18)], "Lamp", 12); p.lathe((0, 0, -.86), [(.02, 0), (.085, .01), (.085, .09), (.055, .12)], "Iron", 14); [p.tube([(.085 * cos(a), .085 * sin(a), -.77), (.10 * cos(a), .10 * sin(a), -.65), (.09 * cos(a), .09 * sin(a), -.55)], .005, "Iron", 5) for a in (k * pi / 2 + .4 for k in range(4))]
def sconce(p, lit): p.tube([(0, -.04, -1.6), (0, -.04, 0)], .018, "Gilt", 7); p.tube([(0, -.04, -.75), (0, -.12, -.75)], .012, "Iron", 6); p.tube([(-.05, -.12, -.75), (.05, -.12, -.75)], .012, "Iron", 6); p.box((0, -.03, 0), (.14, .05, .26), "Iron", bev=.015); p.tube([(0, -.04, 0), (0, -.17, -.02), (0, -.17, .05)], .015, "Gilt", 7); vessel(p, (0, -.17, .05), .06, .24, lit); p.lathe((0, -.17, .4), [(.12, 0), (.03, .07)], "Iron", 12)
@piece
def Ichor_Sconce(p): sconce(p, True)
@piece
def Ichor_SconceDead(p): sconce(p, False)
@piece
def Ichor_Tank(p):
    """Supply tank with a sight glass and gauge; one per building."""
    p.tube([(0, 0, .25), (0, 0, 1.75)], .38, "Plate", 20); p.lathe((0, 0, 1.75), [(.38, 0), (.33, .13), (.18, .21), (.05, .24)], "Iron", 20); [p.tube([(0, 0, z), (0, 0, z + .06)], .40, "Iron", 20) for z in (.3, 1.0, 1.65)]; [p.box((.27 * cos(a), .27 * sin(a), .13), (.07, .07, .28), "Iron") for a in (.8, 2.4, 3.9, 5.5)]
    p.box((0, -.40, 1.0), (.14, .05, 1.0), "Gilt", bev=.01); p.tube([(0, -.43, .58), (0, -.43, 1.42)], .035, "Lamp", 10); p.tube([(.2, -.35, 1.5), (.2, -.42, 1.5)], .09, "Gilt", 14); p.tube([(0, 0, 1.95), (0, 0, 2.6), (0, .2, 2.8)], .03, "Gilt", 8); p.tube([(-.3, -.32, .5), (-.3, -.5, .5)], .02, "Iron", 7); p.tube([(-.3 + .09 * cos(a * pi / 6), -.5, .5 + .09 * sin(a * pi / 6)) for a in range(13)], .012, "Iron", 6)
@piece
def Bar(p):
    """3.4 m counter with a bottle shelf 1.4 m behind it."""
    p.box((0, 0, .5), (3.4, .5, 1.0), "Panel"); p.box((0, -.03, 1.05), (3.6, .68, .08), "Planks", bev=.02); p.tube([(-1.7, -.36, .18), (1.7, -.36, .18)], .025, "Gilt", 8)
    for z in (.9, 1.35, 1.8): p.box((0, 1.5, z), (3.4, .24, .04), "Planks"); [p.lathe((-1.6 + i * .16, 1.5, z + .02), [(.04, 0), (.04, .17), (.014, .23), (.014, .3)], "Glass", 7) for i in range(21) if p.rnd.random() < .62]
    [p.box((x, 1.52, 1.1), (.06, .28, 2.2), "Planks") for x in (-1.7, 0, 1.7)]; [p.lathe((p.rnd.uniform(-1.5, 1.5), p.rnd.uniform(-.2, .2), 1.09), [(.035, 0), (.04, .1)], "Glass", 8) for _ in range(6)]
def strand(p, a, b, r0, r1, sag, rnd, twist=.5, rad=.3, kids=3):
    """One rope of growth from a to b. It wanders, thins to a wire and swells into knots at no even beat. Some of what branches off it hangs torn."""
    a, b = V(a), V(b); L = (b - a).length; n = max(8, int(L / .22)); d = (b - a).normalized(); u = d.cross(V((0, 0, 1)) if abs(d.z) < .9 else V((1, 0, 0))).normalized(); w = d.cross(u); ph = rnd.uniform(0, 6)
    own = random.Random(repr((round(ph, 6), n))); N = mathutils.noise.noise; k = lambda f, o: N(V((i_ * .22 * f + ph * 7, o, ph)))  # own: so the pieces' own dice fall as they did
    pts, rr, fat = [], [], own.choice((.45, .6, .8, .95, 1.1, 1.45)); knots = [(own.uniform(.08, .92) * n, own.uniform(1.5, 3.2), own.uniform(.25, .95)) for _ in range(own.choice((0, 0, 1, 1, 2)))]
    for i_ in range(n + 1):
        t = i_ / n; e = sin(pi * t); pts.append(a + (b - a) * t + (u * (cos(ph + i_ * twist * .5) * .5 + 1.5 * k(.55, 3)) + w * (sin(ph + i_ * twist * .37) * .5 + 1.5 * k(.55, 40))) * rad * e * 1.25 - V((0, 0, sag * e)))
        rr.append((r0 + (r1 - r0) * t) * (fat + (1 - fat) * (1 - e) ** 3) * min(2., max(.35, 1 + .9 * k(.8, 9) + .35 * k(2.6, 17) + sum(s * math.exp(-((i_ - c) / wd) ** 2) for c, s, wd in knots))))
    twine(p, pts, rr, own, ph)
    for _ in range(kids): i, j = sorted(rnd.sample(range(n + 1), 2)); q = V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * r0 * 3; m = (pts[i] + pts[j]) / 2 + q; p.tube([pts[i], (pts[i] + m) / 2 + q * .3, m, (pts[j] + m) / 2 + q * .3, pts[j]], [r0 * .3, r0 * .2, r0 * .16, r0 * .2, r0 * .3], "Growth", 7)
    if kids and own.random() < .45:  # a torn end, hanging free
        i = own.randint(2, n - 2); L_ = own.uniform(.25, 1.1); q = V((own.uniform(-.3, .3), own.uniform(-.25, .05), -1)); x = max(.035, r0 * .32); p.tube([pts[i] + q * L_ * s + V((.05 * N(V((s * 5, ph, 0))), 0, 0)) for s in (0, .25, .5, .75, .92, 1)], [x * 1.4, x, x * .7, x * .6, x * 1.2, x * .3], "Growth", 7)
    return pts
def twine(p, pts, rr, own, ph):
    """A rope made of sinews: a few that wind round each other, sit proud and part here and there, with loose fibres along it."""
    N = mathutils.noise.noise; n = len(pts) - 1; big = sorted(rr)[len(rr) // 2]; many = 1 if big < .07 else own.choice((3, 4, 4, 5)); side = []
    for i in range(n + 1): t = (pts[min(i + 1, n)] - pts[max(i - 1, 0)]).normalized(); u = t.cross(side[-1][1] if side else (V((0, 0, 1)) if abs(t.z) < .9 else V((1, 0, 0)))).normalized(); side.append((u, u.cross(t).normalized()))
    turn = own.uniform(.10, .24) * own.choice((-1, 1)); out = lambda i, a: side[i][0] * cos(a) + side[i][1] * sin(a)
    p.tube(pts, [r * (.62 if many > 1 else 1) for r in rr], "Growth", 9)
    if many > 1:
        for k in range(many):
            a0 = ph + 2 * pi * k / many + own.uniform(-.4, .4); w = own.uniform(.30, .52); q = [pts[i] + out(i, a0 + i * turn + .9 * N(V((i * .25, k, ph)))) * rr[i] * (.68 + .5 * max(0, N(V((i * .3, k + 20, ph))) )) for i in range(n + 1)]
            p.tube(q, [r * w * (1 + .7 * N(V((i * .4, k + 40, ph)))) for i, r in enumerate(rr)], "Growth", 7)
    L = sum((b - a).length for a, b in zip(pts, pts[1:]))
    for k in range(max(1, int(L * (1.1 if big > .07 else .5)))):  # too fine to melt into the rest: laid over it afterwards
        i = own.randint(0, max(0, n - 4)); m = own.randint(3, min(12, n - i)) if n - i >= 3 else 0
        if not m: continue
        a, lift, torn = own.uniform(0, 2 * pi), own.uniform(.05, .55) ** 1.5 + .02, own.random() < .35; q = []
        for e in range(m + 1): t = e / m; h = lift * (t if torn else sin(pi * t)); q.append(pts[i + e] + out(i + e, a + (i + e) * turn + .5 * N(V((e * .4, k, ph)))) * (rr[i + e] * .98 + h * min(.5, rr[i + e] * 2 + .06)) - V((0, 0, h * .35 if torn else 0)))
        r = own.uniform(.005, .016); p.fine.append(("lie", None, q, [r * (1.5 if e in (0, m) and not torn else 1 - .75 * e / m if torn else 1) for e in range(m + 1)]))
    sicken(p, pts, rr, out, own, L)
def sicken(p, pts, rr, out, own, L):
    """Swollen veins that crawl over a rope, boils in clutches, and slime hanging off it. Laid on once the flesh is melted together."""
    N = mathutils.noise.noise; n = len(pts) - 1; big = sorted(rr)[len(rr) // 2]; ph = own.uniform(0, 90)
    def vein(f, a, w, m, way, deep):
        """One vein from f along the rope at angle a, giving off smaller ones as it goes."""
        q, wide, k = [], [], own.uniform(0, 90)
        for e in range(m + 1):
            if not 0 <= f <= n: break
            j = min(int(f), n - 1); q.append(pts[j].lerp(pts[j + 1], f - j) + out(j, a) * rr[j] * 1.02); wide.append(w * (1 - .6 * e / m) * (1 + .7 * N(V((e * .5, ph, k)))))
            if deep and 1 < e < m - 2 and own.random() < .46: vein(f, a, w * own.uniform(.5, .75), max(4, int((m - e) * own.uniform(.5, .9))), way * own.choice((1, 1, -1)) * own.uniform(.5, 1.), deep - 1) if own.random() < .5 else side_shoot(f, a, w * own.uniform(.5, .8), deep - 1)
            f += way * .5; a += .55 * N(V((e * .28, k, ph))) + .05
        if len(q) > 3: p.fine.append(("stick", "BadVein", q, wide))
    def side_shoot(f, a, w, deep):
        """One that leaves across the rope and round it."""
        q, wide, s, k = [], [], own.choice((-1, 1)), own.uniform(0, 90); m = own.randint(7, 13)
        for e in range(m + 1):
            if not 0 <= f <= n: break
            j = min(int(f), n - 1); q.append(pts[j].lerp(pts[j + 1], f - j) + out(j, a) * rr[j] * 1.02); wide.append(w * (1 - .75 * e / m)); a += s * .26 * (1 + N(V((e * .5, k, 0)))); f += .22 * s * (1 + 2 * N(V((e * .4, k, 7))))
            if deep and e == m // 2: side_shoot(f, a, w * .55, deep - 1)
        if len(q) > 3: p.fine.append(("stick", "BadVein", q, wide))
    if big > .085:
        for k in range(max(1, round(L * min(.75, .21 / big ** .5)))): vein(own.uniform(0, n * .7), own.uniform(0, 2 * pi), big * own.uniform(.13, .25), own.randint(12, 34), 1, 2)
    if big > .07:
        for _ in range(own.random() < L * .03): i = own.randint(0, n); boils(p, pts[i] + out(i, own.uniform(0, 2 * pi)) * rr[i], min(big, 1.2), own)
    for _ in range(int(L * .35 + own.random())):
        i = own.randint(0, n); r = own.uniform(.003, .010) * (1 + min(big, 1.5)); at = pts[i] - V((0, 0, rr[i] * .9)); down = own.uniform(.12, .8) * (1 + min(big, 1.5)); p.fine.append(("lie", "Slime", [at + V((.02 * N(V((x, ph, 0))), 0, -down * t)) for x, t in enumerate((0, .1, .4, .8, .93, 1))], [r * 3, r, r * .6, r * .7, r * 2.4, r * .5]))
        if n > 8 and own.random() < .6: j = max(0, min(n, i + own.choice((-1, 1)) * own.randint(3, 8))); a, b = at, pts[j] - V((0, 0, rr[j] * .9)); sag = (b - a).length * own.uniform(.12, .5); p.fine.append(("lie", "Slime", [a.lerp(b, t / 8) - V((0, 0, sag * sin(pi * t / 8))) for t in range(9)], [r * (2.6 if t in (0, 8) else .6 + .5 * abs(t - 4) / 4) for t in range(9)]))
def guts(p, at, size, w, turns, own, drop=0.):
    """Loops of gut, slack and wet, piled at a place or (drop) hanging from it."""
    N = mathutils.noise.noise; k = own.uniform(0, 90); at = V(at); q = []; m = turns * 7
    for e in range(m + 1):
        t = e / m; a = e * 2 * pi / 7 + 1.4 * N(V((e * .3, k, 0))); d = size * (.55 + .8 * N(V((e * .21, k, 5)))); bob = abs(sin(e * pi / 7 + k))
        q.append(at + (V((cos(a) * d, sin(a) * d * .55 - .05, w * (1 + 2.1 * t * turns * .5) + size * .3 * N(V((e * .4, k, 9))))) if not drop else V(((t - .5) * size * 2.2 + .12 * N(V((e * .3, k, 3))), -.12 - .1 * abs(N(V((e * .4, k, 4)))), -drop * bob * (.5 + .9 * abs(N(V((e // 7 * 1.7, k, 6)))))))))
    c = curve(q, w * .8); p.fine.append(("lie", "Gut", c, [w * (1 + .16 * sin(e * 1.5) + .5 * N(V((e * .13, k, 1)))) * (1 if 1 < e < len(c) - 2 else .5) for e in range(len(c))]))
def boils(p, at, big, own):
    """There are none any more: close to, they looked like amber buttons. The dice are still thrown, so everything after them falls as it did."""
    for _ in range(own.choice((2, 4, 7, 11))): own.gauss(-.2, .5); [own.gauss(0, .38) for _ in range(3)]
def dress(me, fine, mat):
    """Puts the fine things on to flesh that has been melted together: "stick" follows its skin, "lie" stays where it is, a "boil" sits on it."""
    import bmesh; from mathutils.bvhtree import BVHTree
    b = bmesh.new(); b.from_mesh(me); T = BVHTree.FromBMesh(b); q = P("fine")
    for kind, m, a, r in fine:
        m = "HeartVein" if m == "BadVein" and mat == "HeartFlesh" else m or mat
        if kind == "boil":
            at, nm, _, far = T.find_nearest(a)
            if at is None or far > r * 6 + .15: continue
            u = nm.orthogonal().normalized(); w = nm.cross(u); rings = [[at + (u * cos(k * pi / 4) + w * sin(k * pi / 4)) * r * f + nm * r * z for k in range(8)] for f, z in ((1.5, -.12), (.98, .30), (.62, .72))]; tip = at + nm * r * .92
            for (x, y), mm in zip(zip(rings, rings[1:]), (mat, m)): [q.face([x[k], x[(k + 1) % 8], y[(k + 1) % 8], y[k]], mm, .9, True, out=at - nm * r) for k in range(8)]
            [q.face([rings[2][k], rings[2][(k + 1) % 8], tip], m, 1, True, out=at - nm * r) for k in range(8)]; continue
        if kind in ("stick", "reach"):
            on, most = [], 1.6 if kind == "reach" else .5
            for v, x in zip(a, r):
                at, nm, _, far = T.find_nearest(v)
                if at is None or far > (1.6 if kind == "reach" else x * 3 + .25) or on and (at - on[-1][0]).length > most: break
                on.append((at, x))
            if len(on) < 4: continue
            q0 = [v for v, _ in on]; q0 = [q0[0]] + [(x + y * 2 + z) / 4 for x, y, z in zip(q0, q0[1:], q0[2:])] + [q0[-1]]; a, r = [], []
            for i in range(len(q0) - 1):  # close steps, each put back on the skin: a vein is half sunk in it all the way and never spans a hollow
                n = max(1, math.ceil((q0[i + 1] - q0[i]).length / max(.05, on[i][1] * 1.2)))
                for e in range(n): t = e / n; at, nm, _, _ = T.find_nearest(q0[i].lerp(q0[i + 1], t)); x = on[i][1] * (1 - t) + on[i + 1][1] * t; a.append(at + nm * x * .30); r.append(x)
            for _ in range(2): a = [a[0]] + [(x + y * 2 + z) / 4 for x, y, z in zip(a, a[1:], a[2:])] + [a[-1]]
            r[0] *= .3; r[-1] *= .3
        q.tube(a, r, m, 10 if m == "Gut" else 4 if kind == "lie" else 6, .9)
    q = q.mesh(); names = [x.name for x in q.materials]; k0 = len(b.faces); b.from_mesh(q); b.faces.ensure_lookup_table(); slot = [x.name for x in me.materials]
    for x in names:
        if x not in slot: me.materials.append(bpy.data.materials[x]); slot.append(x)
    for f in b.faces[k0:]: f.material_index = slot.index(names[f.material_index])
    b.to_mesh(me); b.free(); bpy.data.meshes.remove(q)
def blob(p, c, r, sq=1.):
    """A swelling: lopsided, sagging, and never the size you asked for. Some have burst and fallen in."""
    c = V(c); own = random.Random(repr([round(v, 5) for v in (*c, r)])); r *= own.choice((.35, .45, .6, .7, .85, 1.05)); n = 11; m = 14; N = mathutils.noise.noise; o = V((own.uniform(0, 90), 0, 0)); sx, sy, lean = own.uniform(.75, 1.3), own.uniform(.8, 1.15), V((own.uniform(-.4, .4), own.uniform(-.2, .1), 0)); burst = own.random() < .25; tear = V((own.uniform(-1, 1), -1, own.uniform(-.8, .5))).normalized(); g = []
    for j in range(n + 1):
        b = pi * j / n
        for i in range(m): a = 2 * pi * i / m; d = V((cos(a) * sin(b), sin(a) * sin(b), -cos(b))); w = r * (1 + .75 * N(d * 1.3 + o) + .38 * N(d * 2.8 + o)); w *= 1 - (.62 * smooth01((d.dot(tear) - .55) / .3) if burst else 0); g.append(c + V((d.x * w * sx, d.y * w * sy, d.z * w * sq * (1.25 if d.z < 0 else .9))) + lean * r * (1 - d.z) * .5)
    for _ in range(own.random() < .08): boils(p, c + V((own.uniform(-1, 1), -own.uniform(.3, 1), own.uniform(-.8, .8))).normalized() * r, min(.5, r * .7), own)
    [p.face([g[j * m + i], g[j * m + (i + 1) % m], g[(j + 1) * m + (i + 1) % m], g[(j + 1) * m + i]] if 0 < j < n - 1 else [g[j * m + i], g[j * m + (i + 1) % m], g[(j + 1) * m + i]] if j else [g[i], g[m + (i + 1) % m], g[m + i]], "Growth", 1, True, both=False, out=c) for j in range(n) for i in range(m)]
def melt(me, vox=.075, keep=.45, wide=1.6, mat="Growth", ropes=(), fine=(), smooth=7):
    """Fuse overlapping tubes into one wet mass, then lay fresh UVs and mottled shading on it."""
    o = bpy.data.objects.new("x", me); bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = vox; s = o.modifiers.new("s", "SMOOTH"); s.factor = .5; s.iterations = smooth; d = o.modifiers.new("d", "DECIMATE"); d.ratio = keep
    bpy.context.view_layer.update(); new = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); new.name = me.name; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    new.materials.clear(); new.materials.append(material(mat)); uv = (new.uv_layers.active or new.uv_layers.new(name="UVMap")).data; 
    while new.color_attributes: new.color_attributes.remove(new.color_attributes[0])
    col = new.color_attributes.new("Col", "BYTE_COLOR", "CORNER").data
    for f in new.polygons:
        f.use_smooth = True; f.material_index = 0; ax = max(range(3), key=lambda i: abs(f.normal[i]))
        for li in f.loop_indices: w = new.vertices[new.loops[li].vertex_index].co; uv[li].uv = ((w.y, w.z) if ax == 0 else (w.x, w.z) if ax == 1 else (w.x, w.y))[0] / wide, ((w.z if ax < 2 else w.y)) / wide; col[li].color = (1, 1, 1, 1); v = .55 + .45 * sin(w.x * 2.1 + sin(w.z * 1.7) * 2) * sin(w.y * 1.9 + w.z * .8); col[li].color = (v, v, v, 1)
    if ropes: along(new, uv, ropes, wide)
    if fine:
        dress(new, fine, mat)
    return new
def along(me, uv, ropes, wide):
    """Turns the picture on every face so that its fibres run the way the nearest rope does. Up the picture is along the rope."""
    from mathutils.kdtree import KDTree
    ropes = [q for q in ropes if len(q[0]) > 2]; T = KDTree(sum(len(q[0]) for q in ropes)); own = []
    for k, q in enumerate(ropes):
        for i, c in enumerate(q[0]): T.insert(c, len(own)); own.append((k, i))
    T.balance(); great = [k for k, q in enumerate(ropes) if q[3] > 1.1] if len(ropes) < 60 else []; body = max(range(len(ropes)), key=lambda k: ropes[k][3]); turns = [max(1, round(2 * pi * q[3] / wide * 1.6)) for q in ropes]
    for f in me.polygons:
        c = f.center; k, i = min([(d - ropes[own[i][0]][4][own[i][1]], *own[i]) for _, i, d in T.find_n(c, 16)] + [((c - ropes[k][0][i]).length - ropes[k][4][i], k, i) for k in great for i in range(len(ropes[k][0]))])[1:]
        if k in great: k = body; i = min(range(1, len(ropes[k][0]) - 1), key=lambda e: abs(ropes[k][0][e].z - c.z))  # one great body: its fibres all run the same way
        q, us, run = ropes[k][:3]; t = (q[min(i + 1, len(q) - 1)] - q[max(i - 1, 0)]).normalized(); u = (us[i] - t * us[i].dot(t)).normalized(); w = t.cross(u); a0 = math.atan2((c - q[i]).dot(w), (c - q[i]).dot(u))
        for li in f.loop_indices: v = me.vertices[me.loops[li].vertex_index].co - q[i]; a = math.atan2(v.dot(w), v.dot(u)); a += 2 * pi * round((a0 - a) / (2 * pi)); uv[li].uv = (a / (2 * pi) * turns[k] + k * .37, (run[i] + v.dot(t)) / wide)
@piece
def Growth_Facade(p):
    """Pours over a parapet and down two storeys. Origin at the parapet."""
    r = p.rnd
    for x in (-1.6, -.5, .7, 1.7): t = strand(p, (x + r.uniform(-.3, .3), 1.2, 1.4), (x * .8, -.25, -.2), .34, .3, 0, r, .5, .15, 2); strand(p, (x * .8, -.25, -.2), (x * 1.5 + r.uniform(-.5, .5), -.28, -4.5 - r.uniform(0, 3)), .30, .09, 0, r, .45, .35, 5)
    for i in range(15): strand(p, (r.uniform(-2, 2), -.2, r.uniform(-2, 0)), (r.uniform(-2.6, 2.6), -.22, r.uniform(-6.5, -3)), .10, .05, 0, r, .6, .3, 2)
    for i in range(15): blob(p, (r.uniform(-1.8, 1.8), -.15, r.uniform(-4.4, .4)), r.uniform(.25, .7), 1.2)
    own = random.Random(4); guts(p, (.2, -.3, -1.3), .9, .085, 4, own, 1.3)
@piece
def Growth_Root(p):
    """Climbs a wall from the street. Origin at the foot."""
    r = p.rnd
    for i in range(7): a = r.uniform(-1, 1); strand(p, (a * .5, .42, 5.5 + r.uniform(-1.5, 2)), (a * 1.2, -.5, .5), .05, .26, 0, r, .5, .3, 3); strand(p, (a * 1.2, -.5, .5), (a * 2.8 + r.uniform(-.4, .4), -1.2 - r.uniform(0, 1.6), .02), .26, .07, -.1, r, .5, .15, 2)
    for i in range(8): blob(p, (r.uniform(-1.1, 1.1), -.45, r.uniform(.1, 1.6)), r.uniform(.25, .6))
    own = random.Random(1); guts(p, (.35, -.75, .02), .42, .075, 4, own)
@piece
def Growth_Root_B(p):
    """One great stem that leans as it climbs, forking late, with a skirt of thin roots to one side. Origin at the foot."""
    r = p.rnd; a = strand(p, (-1.3, -.35, .1), (.5, -.05, 4.6), .46, .26, 0, r, .3, .4, 3)
    strand(p, (-1.0, -.3, .1), (.3, .40, 5.4), .3, .05, 0, r, .5, .55, 4); strand(p, (-1.7, -.3, .1), (.1, .35, 3.4), .2, .04, 0, r, .5, .4, 3)
    for x, z in ((-.9, 7.6), (.4, 8.2), (1.5, 6.4), (2.3, 5.1), (-1.6, 5.6)): strand(p, a[-2], (x, .45, z + r.uniform(-.5, .5)), .24, .03, 0, r, .4, .3, 2)
    for i in range(11): t = r.uniform(.0, .8); q = a[int(t * (len(a) - 1))]; strand(p, q, (q.x + r.uniform(.6, 2.6), -.15 - r.uniform(0, .5), r.uniform(.02, .5)), .15, .04, -.1, r, .5, .25, 2)
    for i in range(3): strand(p, (-1.3, -.4, .2), (-1.3 + r.uniform(-1.5, .6), -1.0 - r.uniform(0, 1.3), .02), .28, .06, -.1, r, .5, .15, 1)
    blob(p, (-1.2, -.4, .5), .62); blob(p, (-.5, -.35, 1.9), .4, 1.3); blob(p, (.1, -.2, 3.1), .5, 1.2); blob(p, (-1.7, -.6, .2), .35)
    own = random.Random(2); guts(p, (-1.0, -.8, .02), .34, .06, 3, own)
@piece
def Growth_Root_C(p):
    """A low heap that has only started to climb: swellings at the bottom, wires above. Origin at the foot."""
    r = p.rnd
    for i in range(11): x = r.gauss(.4, .8); blob(p, (x, -.35 - r.uniform(0, .35), r.uniform(.05, 1.5) * max(.2, 1 - abs(x - .4) * .5)), r.uniform(.3, .75), r.uniform(.7, 1.3))
    for i in range(11): x = r.uniform(-.8, 1.5); strand(p, (x, -.4, .8), (x + r.uniform(-1.4, .9), .40, r.uniform(2.2, 4.4)), .16, .03, 0, r, .5, .3, 2)
    for i in range(8): b = r.uniform(-2.9, 2.6); strand(p, (r.uniform(-.2, 1), -.5, .4), (b, -.3 - r.uniform(0, 1.7), .02), r.uniform(.12, .3), .05, -.1, r, .5, .2, 2)
    own = random.Random(3); guts(p, (.5, -.8, .1), .6, .10, 5, own); guts(p, (.1, -.45, 1.5), .5, .07, 3, own, .8)
@piece
def Growth_Root_D(p):
    """Thin and tall: a spray of wires up the wall with a single fat rope among them. Origin at the foot."""
    r = p.rnd
    for i in range(15): x = r.gauss(0, .5); strand(p, (x, -.3, r.uniform(0, .5)), (x * r.uniform(.5, 3) - .5, .40, r.uniform(2.6, 8.4)), .10, .03, 0, r, .5, .35, 2)
    strand(p, (.7, -.45, .02), (-.3, .45, 6.8), .34, .05, 0, r, .3, .5, 4); blob(p, (.45, -.3, 1.2), .5, 1.5); blob(p, (.0, -.2, 4.1), .55, 1.4)
    for i in range(4): strand(p, (r.uniform(-.3, .7), -.4, .3), (r.uniform(-1.8, 2.4), -.5 - r.uniform(0, 1.6), .02), .18, .05, -.1, r, .5, .15, 1)
    own = random.Random(8); guts(p, (.3, -.3, 3.4), .3, .055, 3, own, .7)
GROWTHS = {"Growth_Root": ("", "_B", "_C", "_D"), "Growth_Facade": ("", "_B", "_C"), "Ooze_Pool": ("", "_B", "_C"), "Papers": ("", "_B", "_C", "_D", "_E", "_F")}
def vary(P):
    """No two neighbours alike: gives every growth and puddle in a layout one of its shapes, and a size of its own. Where it stands decides, so it stays put."""
    last = {}
    for i, q in enumerate(P):
        n = q[0]
        if n not in GROWTHS: continue
        r = random.Random(repr((n, round(q[1], 1), round(q[2], 1), round(q[3], 1)))); near = [m for m, x, y in last.get(n, []) if math.hypot(x - q[1], y - q[2]) < 30]; pick = [n + e for e in GROWTHS[n]]; few = min(near.count(m) for m in pick); m = r.choice([m for m in pick if near.count(m) == few])
        last.setdefault(n, []).append((m, q[1], q[2])); P[i] = (m, *q[1:5], q[5] * (r.uniform(.82, 1.12) if n != "Ooze_Pool" else r.uniform(.6, 1.35)))
@piece
def Growth_Facade_B(p):
    """All of it over one end of the parapet: a heavy tongue, and a few wires that got away. Origin at the parapet."""
    r = p.rnd
    for i in range(5): x = -1.1 + r.gauss(0, .6); strand(p, (x, 1.1, 1.3), (x - .1, -.25, -.1), .27, .25, 0, r, .4, .15, 1); strand(p, (x - .1, -.25, -.1), (x + r.uniform(-.5, 1.1), -.28, -2.4 - r.uniform(0, 5.6)), .25, .05, 0, r, .4, .45, 4)
    for i in range(4): x = r.uniform(.2, 2.6); strand(p, (-.7, -.2, r.uniform(-.7, .1)), (x, -.2, r.uniform(-4.6, -.8)), .12, .03, .5, r, .5, .3, 1)
    for i in range(8): blob(p, (-1.2 + r.gauss(0, .45), -.2, r.uniform(-3.6, .3)), r.uniform(.3, .75), 1.3)
    own = random.Random(6); guts(p, (-.9, -.35, -1.6), .6, .10, 4, own, 1.6)
@piece
def Growth_Facade_C(p):
    """Torn: long bare drips of different lengths from a ragged lip. Origin at the parapet."""
    r = p.rnd; strand(p, (-2.4, -.15, .1), (2.1, -.2, -.35), .3, .16, .4, r, .4, .2, 3)
    for i in range(3): x = r.uniform(-2, 1.6); strand(p, (x, 1.2, 1.3), (x, -.2, -.1), .3, .24, 0, r, .5, .1, 1)
    for i in range(24): x = r.uniform(-2.3, 2.1); strand(p, (x, -.22, -.2), (x + r.uniform(-.4, .4), -.2, -.8 - 6.8 * r.random() ** 2.2), r.uniform(.08, .26), .03, 0, r, .5, .2, r.choice((0, 0, 1, 2)))
    for i in range(5): blob(p, (r.uniform(-2, 1.8), -.2, r.uniform(-1.4, .2)), r.uniform(.25, .6), 1.4)
    own = random.Random(7); guts(p, (-.6, -.3, -.3), 1.0, .06, 5, own, 1.0)
@piece
def Growth_Span(p):
    """Growth strung across a 12 m street, along X, with roots that bury into the walls at each end."""
    r = p.rnd
    for i in range(7): strand(p, (-6.3, r.uniform(-1.5, 1.5), r.uniform(-1.6, 1.8)), (6.3, r.uniform(-1.5, 1.5), r.uniform(-1.6, 1.8)), .2, .2, 1.7, r, .4, .35, 6)
    for i in range(9): blob(p, (r.uniform(-4, 4), r.uniform(-.2, .2), r.uniform(-1.7, -1.1)), r.uniform(.25, .5), .8)
    for q in (-1, 1): [strand(p, (q * 6.3, r.uniform(-2, 2), r.uniform(-2.6, 2.4)), (q * r.uniform(2.6, 4), 0, -.9), .26, .10, 0, r, .5, .2, 2) for i in range(8)]
    for i in range(6): x = p.rnd.uniform(-3, 3); strand(p, (x, 0, -1.3), (x + p.rnd.uniform(-.3, .3), 0, -2.8 - p.rnd.random() * 1.6), .1, .02, 0, p.rnd, .4, .1, 0)
    own = random.Random(9); guts(p, (.6, 0, -1.5), 1.1, .085, 4, own, 1.2); guts(p, (-2.4, .1, -1.2), .7, .06, 3, own, .8)
@piece
def Cathedral_Front(p):
    """Skyline piece, 26 m wide and 40 m tall, for the end of a view."""
    p.wall(12, 22, (0, 7, 11.0, 14.6, True), mat="Stone", depth=.8); p.arch(0, 3.5, 14.6, .5, .2, .8, 23); r = 3.4; c = (0, 15.0)
    p.face([(cos(a * pi / 18) * r, .7, c[1] + sin(a * pi / 18) * r) for a in range(36)], "Window", 1.1)
    for i in range(12):
        a = i * pi / 6; p.beam((cos(a) * .8, .6, c[1] + sin(a) * .8), (cos(a) * r, .6, c[1] + sin(a) * r), .13, "Stone"); g = a + pi / 12
        for k in range(8): t, u = g + (k - 4) * .06, k * pi / 4; m = (cos(g) * r * .8, c[1] + sin(g) * r * .8); p.beam((m[0] + cos(u) * .5, .6, m[1] + sin(u) * .5), (m[0] + cos(u + pi / 4) * .5, .6, m[1] + sin(u + pi / 4) * .5), .1, "Stone")
    for R in (.8, 2.0, r): [p.beam((cos(k * pi / 16) * R, .58, c[1] + sin(k * pi / 16) * R), (cos((k + 1) * pi / 16) * R, .58, c[1] + sin((k + 1) * pi / 16) * R), .14 if R < 3 else .3, "Stone") for k in range(32)]
    p.wall(5, 7, (0, 3.2, 0, 3.6, True), mat="Stone", depth=2, x=0); p.arch(0, 1.6, 3.6, .5, .3, .8, 15)
    for i in range(5): x = -4 + i * 2; p.window(x, 1.1, 7.6, 9.4, True, back=-.05, sill=False); p.arch(x, .55, 9.4, .18, .15, .3, 9)
    p.face([(-6, 0, 22), (6, 0, 22), (0, 0, 29)], "Stone"); [p.beam((q * 6.2, -.1, 21.8), (0, -.1, 29.2), .5, "Stone") for q in (-1, 1)]
    for q in (-1, 1):
        X = q * 8.6
        for z, w in ((0, 5), (10, 4.6), (19, 4.2)):
            H = 10 if z < 19 else 7; p.box((X, 1.5, z + H / 2), (w, w, H), "Stone", bev=.1, shade=.95); p.box((X, 1.5, z + H), (w + .5, w + .5, .4), "Stone", bev=.1); [p.box((X + a * w / 2, 1.5 - w / 2, z + H / 2), (.6, .6, H), "Stone", bev=.08) for a in (-1, 1)]
            for a in (-.8, .8): p.window(X + a, 1.0, z + 3, z + 6 if z < 19 else z + 5, True, back=1.5 - w / 2 - .06, sill=False)
        p.tube([(X, 1.5, 26.2), (X, 1.5, 40)], [2.3, .05], "Slate", 8, smooth=False)
        for a in (-1, 1):
            for b in (-1, 1): p.tube([(X + a * 2, 1.5 + b * 2, 26), (X + a * 2, 1.5 + b * 2, 28), (X + a * 2, 1.5 + b * 2, 31.5)], [.38, .38, .03], "Stone", 6, smooth=False)
        for i in range(3): x = q * (2 + i * 2); p.tube([(x, 0, 24.2 - i * 2.1), (x, 0, 26 - i * 2.1), (x, 0, 28.4 - i * 2.1)], [.3, .3, .02], "Stone", 6, smooth=False)
@piece
def Headframe(p):
    """Pit winding tower for the skyline, 24 m."""
    q = lambda t, a, b: V((a * (3.2 - 2 * t), b * (3.2 - 2 * t), 24 * t)); C = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for i in range(4):
        a, b = C[i], C[(i + 1) % 4]; p.beam(q(0, *a), q(1, *a), .4, "Iron", bev=.02)
        for k in range(6): t, u = k / 6, (k + 1) / 6; p.beam(q(t, *a), q(u, *b), .16, "Iron"); p.beam(q(t, *b), q(u, *a), .16, "Iron"); p.beam(q(u, *a), q(u, *b), .22, "Iron")
    for z in (12, 24): p.box((0, 0, z), (5.4, 5.4, .2), "Iron"); [p.box((x * 2.6, -2.6, z + .8), (.14, .14, .24), "Lamp") for x in (-1, 0, 1)]
    for s in (-1, 1): [p.beam((s * .5, cos(k * pi / 14) * 2.3, 26.6 + sin(k * pi / 14) * 2.3), (s * .5, cos((k + 1) * pi / 14) * 2.3, 26.6 + sin((k + 1) * pi / 14) * 2.3), .22, "Iron") for k in range(28)]; [p.beam((s * .5, 0, 26.6), (s * .5, cos(k * pi / 4) * 2.3, 26.6 + sin(k * pi / 4) * 2.3), .1, "Iron") for k in range(8)]
# ---------------------------------------------------------------- The Works: 8 m bays, 12 m tall
@piece
def Works_Wall(p): workswall(p, False)
@piece
def Works_WallLit(p): workswall(p, True)
@piece
def Works_WallSmashed(p): workswall(p, "smashed")
def workswall(p, lit):
    """Outer wall of the big halls: one tall arched window between brick piers."""
    p.wall(8, 12, (0, 3.2, 5, 8.6, True), depth=.6, reveal="Stone"); p.arch(0, 1.6, 8.6, .36, .1, .4, 15); p.window(0, 3.2, 5, 8.6, True, back=.42, cols=5, lit=lit); p.box((0, .8, 7.6), (4.4, .06, 6), "Dark"); p.box((0, -.2, -.02), (8, .9, .12), "Stone", bev=.02)
    for q in (-1, 1): p.box((q * 3.68, -.12, 6), (.64, .5, 12), "Brick", bev=.01, shade=.95); p.box((q * 3.68, -.14, .4), (.76, .66, .8), "Stone", bev=.04); p.box((q * 3.68, -.14, 9.4), (.76, .66, .3), "Stone", bev=.04)
    p.box((0, -.06, 4.2), (6.7, .24, .22), "Stone", bev=.03); p.box((0, -.12, 11.75), (8, .7, .5), "Stone", bev=.05); [p.box((-3.75 + i * .5, -.2, 11.4), (.24, .3, .24), "Brick") for i in range(16)]
def pier(p, zs, d):
    for q in (-1, 1): p.box((q * 3.6, d / 2, .35), (.88, d + .24, .7), "Stone", bev=.05); p.box((q * 3.6, d / 2, zs), (.92, d + .24, .28), "Stone", bev=.05)
    for y in (-.1, d + .1): p.box((0, y, 9.7), (8, .2, .24), "Stone", bev=.03); p.box((0, y, 11.8), (8, .3, .4), "Stone", bev=.04)
@piece
def Works_Arcade(p): p.wall(8, 12, (0, 6.4, 0, 4.6, True), depth=.8); p.arch(0, 3.2, 4.6, .5, .1, 1.0, 21, mat="Brick"); pier(p, 4.6, .8)
@piece
def Works_SignBay(p):
    """The first bay: a low workshop arch with the company's board above it."""
    p.wall(8, 12, (0, 5, 0, 1.4, True), depth=.8); p.arch(0, 2.5, 1.4, .44, .1, 1.0, 17, mat="Brick"); pier(p, 9.7, .8)
    p.box((0, -.1, 7.1), (3.7, .1, 4.9), "Planks", bev=.02, shade=.5); p.box((0, -.17, 7.1), (3.4, .05, 4.6), "Slate", bev=.01, shade=.35)
    for i in range(20): a, b = i * pi / 10, (i + 1) * pi / 10; p.beam((cos(a) * .36, -.21, 8.75 + sin(a) * .36), (cos(b) * .36, -.21, 8.75 + sin(b) * .36), .05, "Gilt", bev=.004); (p.box((cos(a) * .47, -.21, 8.75 + sin(a) * .47), (.12, .04, .1), "Gilt", (0, -math.degrees(a), 0), .004) if i % 2 else p.beam((0, -.21, 8.75), (cos(a) * .36, -.21, 8.75 + sin(a) * .36), .03, "Gilt", bev=.004) if i % 4 == 0 else None)
    p.text("THE", (0, -.2, 7.95), .42); p.text("WORKS", (0, -.2, 7.35), .86); p.text("MERRICK", (0, -.2, 6.35), .34); p.text("INDUSTRIAL", (0, -.2, 5.95), .34); p.text("CONCERN", (0, -.2, 5.55), .34); p.box((0, -.2, 6.75), (2.2, .02, .04), "Gilt")
@piece
def Tunnel(p):
    """3.5 m of brick tunnel along X, 5.4 m wide, with a stone rib. Only the inside is drawn."""
    n = 16; A = [(-2.7, 0), (-2.7, 1.8)] + [(-2.7 * cos(pi * i / n), 3.6 + 2.7 * sin(pi * i / n)) for i in range(n + 1)] + [(2.7, 1.8), (2.7, 0)]; L = 0
    for (a, b), (c, d) in zip(A, A[1:]):
        w = math.hypot(c - a, d - b); m = V((0, (a + c) / 2, (b + d) / 2)); o = V((0, m.y * 9, 1.5 + (m.z - 1.5) * 9)); p.face([(-1.75, a, b), (1.75, a, b), (1.75, c, d), (-1.75, c, d)], "Brick", .75, False, [(-1.75 * .75, L * .75), (1.75 * .75, L * .75), (1.75 * .75, (L + w) * .75), (-1.75 * .75, (L + w) * .75)], out=o); L += w
    for i in range(n): a = pi * (i + .5) / n; p.box((-1.5, cos(a) * 2.62, 3.6 + sin(a) * 2.62), (.4, .52, .3), "Stone", (90 - math.degrees(a) if 0 else math.degrees(a) - 90, 0, 0), .02)
    for q in (-1, 1): [p.box((-1.5, q * 2.6, .45 + i * .9), (.4, .3, .88), "Stone", bev=.02) for i in range(4)]; p.box((0, q * 2.35, .06), (3.5, .7, .2), "Stone", bev=.03)
    for y, z, r in ((-2.36, 3.3, .13), (-2.4, 2.95, .07)): p.tube([(-1.75, y, z), (1.75, y, z)], r, "Plate", 10); p.box((.4, y, z), (.1, r * 2.6, r * 2.6), "Iron")
@piece
def Arch_GateOpen(p):
    """The chained gate with one leaf dragged open."""
    top = lambda x: 3.6 + math.sqrt(max(0, 2.68 ** 2 - x * x))
    for i in range(14): x = i * .2 + .02; p.tube([(x, .8, .06), (x, .8, top(x))], .03 if i % 13 else .06, "Iron", 6)
    for z in (.25, 1.5, 2.9, 4.3): w = 2.68 if z < 3.6 else math.sqrt(2.68 ** 2 - (z - 3.6) ** 2); p.box((w / 2, .8, z), (w, .07, .1), "Iron", bev=.01)
    d = V((-.18, .98, 0)).normalized()
    for i in range(12): r = i * .2; c = V((-2.45, .85, 0)) + d * r; p.tube([c + V((0, 0, .06)), c + V((0, 0, 3.7))], .03 if i % 11 else .05, "Iron", 6)
    for z in (.25, 1.5, 2.9, 3.6): p.beam(V((-2.45, .85, z)), V((-2.45, .85, z)) + d * 2.2, .07, "Iron", .1)
    p.tube([(-.05, .74, 1.8), (.05, .7, 1.2), (-.02, .7, .7)], .035, "Iron", 7)
@piece
def Arch_Alcove(p):
    """Closes the back of an arch but leaves it deep enough to hide in."""
    p.box((0, 2.85, 3.2), (5.6, .24, 6.4), "Brick", bev=.004, shade=.6)
    for z in (.9, 1.7): p.box((-1.2, 2.5, z), (2.2, .45, .05), "Planks"); [p.box((-1.2 + q * 1.05, 2.5, z / 2 + .1), (.07, .4, z), "Planks") for q in (-1, 1)]
    for i in range(9): r = p.rnd; p.box((-2.1 + i * .22, 2.5, (.93, 1.73)[i % 2] + .1), (r.uniform(.1, .2), r.uniform(.1, .25), .2), ("Iron", "Plate", "Planks")[i % 3])
@piece
def Works_Truss(p):
    """24 m roof truss along X."""
    for y in (-.12, .12):
        p.box((0, y, .1), (24, .08, .2), "Iron", bev=.01, shade=1)
        for q in (-1, 1): p.beam((q * 12, y, .2), (0, y, 3.4), .09, "Iron", .2)
    for i in range(1, 6):
        for q in (-1, 1): x = q * i * 2; h = .2 + 3.2 * (1 - i / 6); p.box((x, 0, h / 2), (.12, .14, h), "Iron", bev=.01); p.beam((x, 0, h), (q * (i - 1) * 2 or 0, 0, .15), .1, "Iron")
    p.box((0, 0, 1.7), (.14, .16, 3.4), "Iron", bev=.01)
@piece
def Works_Roof(p):
    """8 x 24 m of iron roof along Y. Origin at the middle, wall-top height."""
    for q in (-1, 1): p.face([(-4, 0, 3.55), (4, 0, 3.55), (4, q * 12.4, .25), (-4, q * 12.4, .25)], "Corrugated", .7); [p.beam((-4, q * y, 3.4 - y * .266), (4, q * y, 3.4 - y * .266), .12, "Iron") for y in (3, 6, 9)]
@piece
def Pit_Roof(p):
    """Iron roof over the whole pit hall, 34 m square, with a square hole where the lift's shaft comes down through it.
    Origin over the middle of the pit at the wall tops. The lift is at (LIFT_AT) from there."""
    R, H = 17.0, 5.0; LX, LY = 7.0, 6.0; h = 1.85; z = lambda y: .12 + H * (1 - abs(y) / R)
    def sheet(x0, x1, y0, y1): p.face([(x0, y0, z(y0)), (x1, y0, z(y0)), (x1, y1, z(y1)), (x0, y1, z(y1))], "Corrugated", .62)
    n = 8
    for i in range(n):
        a, b = -R + 2 * R * i / n, -R + 2 * R * (i + 1) / n; sheet(a, b, -R, -R / 2); sheet(a, b, -R / 2, 0)
    for a, b, c, d in ((-R, LX - h, 0, R / 2), (-R, LX - h, R / 2, R), (LX + h, R, 0, R / 2), (LX + h, R, R / 2, R), (LX - h, LX + h, 0, LY - h), (LX - h, LX + h, LY + h, R)):
        m = max(1, round((b - a) / 4.25)); [sheet(a + (b - a) * i / m, a + (b - a) * (i + 1) / m, c, d) for i in range(m)]
    for q in (-1, 1): p.face([(q * 15.2, -R, -.1), (q * 15.2, R, -.1), (q * 15.2, R, z(R)), (q * 15.2, 0, z(0)), (q * 15.2, -R, z(R))], "Brick", .75, out=(q * 99, 0, 2)); p.face([(q * 15.5, -R, -.1), (q * 15.5, R, -.1), (q * 15.5, R, z(R)), (q * 15.5, 0, z(0)), (q * 15.5, -R, z(R))], "Brick", .75, out=(0, 0, 2))
    for x in (-12, -7, -2, 3.2, 10.6):  # trusses, clear of the lift
        p.box((x, 0, .2), (.16, 30.6, .3), "Iron", bev=.01)
        for q in (-1, 1):
            p.beam((x, q * 15.3, z(15.3) - .16), (x, 0, z(0) - .16), .16, "Iron", .26)
            for k in range(1, 6): y = q * k * 2.55; p.box((x, y, (z(y) + .1) / 2), (.1, .12, z(y) - .4), "Iron", bev=.01); p.beam((x, y, z(y) - .3), (x, y - q * 2.55, .3), .08, "Iron")
        p.box((x, 0, H / 2), (.12, .14, H - .2), "Iron", bev=.01)
    for y in (-12.5, -9, -5.5, -2, 2, 12.5): p.box((0, y, z(y) - .08), (30.4, .12, .14), "Iron", bev=.01)
    for i in range(4):  # the shaft going on up to the surface: brick, an iron ring where it meets the roof, and dark at the top
        M = Matrix.Rotation(i * pi / 2, 3, "Z"); c = V((LX, LY, 0)); g = lambda x, y, zz: c + M @ V((x, y, 0)) + V((0, 0, zz)); a, b = g(-h, -h, 0), g(h, -h, 0)
        p.face([a + V((0, 0, .1)), b + V((0, 0, .1)), b + V((0, 0, 10)), a + V((0, 0, 10))], "Brick", .62); [p.beam(a + V((0, 0, k)), b + V((0, 0, k)), .22 if k > .3 else .4, "Iron", .3) for k in (.25, 4.2, 7)]
@piece
def Chain_Long(p):
    """11 m of heavy chain, hanging down from the origin."""
    for x in (-.14, .14): [p.box((x, 0, -.11 - i * .224), (.05 if i % 2 else .14, .14 if i % 2 else .05, .26), "Iron", bev=.01) for i in range(49)]
    p.box((0, 0, .1), (.7, .5, .3), "Iron", bev=.03)
@piece
def Works_Gable(p): p.face([(-12.4, 0, 0), (12.4, 0, 0), (0, 0, 3.6)], "Brick", .8, uv=[(-9.3, 0), (9.3, 0), (0, 2.7)])
@piece
def Works_Water(p): p.face([(-16, -12, 0), (16, -12, 0), (16, 12, 0), (-16, 12, 0)], "Water", 1, both=False)
@piece
def Sill(p): p.box((0, .4, -.03), (4, .9, .1), "Stone", bev=.005, shade=.7)
@piece
def Water_Tile(p): p.face([(-2, -2, 0), (2, -2, 0), (2, 2, 0), (-2, 2, 0)], "Water", 1, both=False)
@piece
def Works_Corner(p):
    """3 m brick tower that closes a corner of the pit hall, 12 m."""
    p.box((0, 0, 6), (3.2, 3.2, 12), "Brick", bev=.02, shade=.85)
    for z, h in ((.4, .8), (4.2, .24), (9.7, .28), (11.75, .5)): p.box((0, 0, z), (3.5, 3.5, h), "Stone", bev=.05)
@piece
def Works_Deck3(p): p.box((0, 0, -.15), (3, 3, .3), "Stone", bev=.01, shade=.9)
@piece
def Works_Fill(p): p.box((0, -.2, -.02), (3.0, .9, .12), "Stone", bev=.02); p.box((0, .3, 6), (3.0, .6, 12), "Brick", bev=.005, shade=.85); p.box((0, .2, 11.75), (3.0, .7, .5), "Stone", bev=.05); p.box((0, .2, .4), (3.0, .6, .8), "Stone", bev=.04)
@piece
def Platform(p):
    """2 x 2 m of iron walkway. Walk on z = 0."""
    p.box((0, 0, -.03), (2, 2, .06), "Plate", bev=.004, shade=1); [p.box((0, y, -.14), (2, .08, .18), "Iron", bev=.01) for y in (-.95, .95)]; [p.box((x, 0, -.12), (.07, 1.9, .12), "Iron") for x in (-.6, .6)]
@piece
def Bracket(p):
    """Holds a walkway off the wall behind it. Wall at y = 0."""
    p.box((0, -.95, -.27), (.12, 1.9, .1), "Iron", bev=.01); p.beam((0, -1.75, -.3), (0, -.02, -1.7), .1, "Iron"); p.box((0, -.04, -1), (.22, .08, 1.7), "Iron", bev=.01)
@piece
def Column_Iron(p): p.lathe((0, 0, 0), [(.3, 0), (.3, .12), (.18, .22), (.14, .5), (.13, 3.3), (.2, 3.5), (.28, 3.6), (.28, 3.7)], "Iron", 14); [p.beam((q * .1, 0, 3.0), (q * .8, 0, 3.68), .08, "Iron") for q in (-1, 1)]
@piece
def Works_Stair(p):
    """Rises 4 m along +X over 5.2 m. Origin at the foot, 1.3 m wide."""
    for i in range(20): p.box((.26 * (i + .5), 0, .2 * (i + 1) - .02), (.3, 1.2, .04), "Plate"); p.box((.26 * i + .02, 0, .2 * i + .09), (.02, 1.2, .18), "Iron")
    for e in (-.63, .63): p.beam((0, e, 0), (5.2, e, 4), .05, "Iron", .26); p.beam((0, e, 1.1), (5.2, e, 5.1), .045, "Iron"); p.beam((0, e, .6), (5.2, e, 4.6), .025, "Iron"); [p.box((.26 * i, e, .2 * i + .55), (.035, .035, 1.1), "Iron") for i in range(0, 21, 4)]
@piece
def Bridge(p):
    """8.6 m of lattice footbridge along X, 1.8 m wide. Walk on z = 0."""
    p.box((0, 0, -.03), (8.6, 1.7, .06), "Plate", bev=.004, shade=1)
    for y in (-.88, .88):
        for z in (-.8, .02, 1.1): p.box((0, y, z), (8.6, .09, .1), "Iron", bev=.01)
        for i in range(8): x = -4.3 + i * 1.075; a, b = (-.8, 0) if i % 2 else (0, -.8); p.beam((x, y, a), (x + 1.075, y, b), .06, "Iron", .03); p.box((x + .03, y, .15), (.06, .06, 1.9), "Iron"); p.beam((x, y, .1), (x + 1.075, y, 1.05), .03, "Iron")
    [p.box((-4.2 + i * 1.2, 0, -.75), (.08, 1.7, .1), "Iron") for i in range(8)]
def gauge(p, x, y, z, r=.16): p.tube([(x, y, z), (x, y - .08, z)], r, "Gilt", 16); p.tube([(x, y - .07, z), (x, y - .085, z)], r * .85, "Paper", 16); p.beam((x, y - .09, z), (x + r * .5, y - .09, z + r * .45), .02, "Dark", .01)
def valve(p, c, r, face="y"):
    c = V(c); q = lambda a: c + (V((cos(a), 0, sin(a))) if face == "y" else V((0, cos(a), sin(a)))) * r
    p.tube([q(i * pi / 12) for i in range(25)], .035, "Iron", 8, cap=False); [p.beam(c, q(i * pi / 3), .035, "Iron") for i in range(6)]; d = V((0, .3, 0)) if face == "y" else V((-.3, 0, 0)); p.tube([c - d * .2, c + d], .05, "Iron", 8)
@piece
def Boiler(p):
    """Lancashire boiler, 5 m deep, furnace door to the front. Riveted plate on a brick setting."""
    c, R = 2.75, 1.75; p.box((0, 2.6, .55), (4.2, 5.2, 1.1), "Brick", bev=.03); p.box((0, 2.6, 1.12), (4.3, 5.3, .14), "Stone", bev=.03)
    p.tube([(0, .1, c), (0, 5.1, c)], R, "Plate", 32, cap=False); p.tube([(0, .16, c), (0, .3, c)], R - .02, "Plate", 32); p.tube([(0, 5.0, c), (0, 5.08, c)], R - .02, "Plate", 32)
    for y in (.1, 1.4, 2.7, 4.0, 5.0): p.tube([(0, y - .07, c), (0, y + .07, c)], R + .045, "Iron", 32, cap=False); [p.box((cos(a * pi / 14) * (R + .05), y, c + sin(a * pi / 14) * (R + .05)), (.06, .06, .06), "Iron", (0, -a * 180 / 14, 0), .015) for a in range(28)]
    for i in range(20): a = i * pi / 10; p.box((cos(a) * 1.55, .13, c + sin(a) * 1.55), (.07, .07, .07), "Iron", (0, -math.degrees(a), 0), .015)
    pts = [(-.55, 1.75), (-.55, 2.45)] + [(-.55 * cos(pi * i / 10), 2.45 + .55 * sin(pi * i / 10)) for i in range(11)] + [(.55, 2.45), (.55, 1.75)]  # the fire
    p.face([(x, .12, z) for x, z in pts][::-1], "Window", 1.2, out=(0, 1, 2.3)); [p.beam((*a[:1], .05, a[1]), (*b[:1], .05, b[1]), .16, "Iron", .16) for a, b in zip(pts, pts[1:] + pts[:1])]
    for i in range(-3, 4): p.box((i * .14, .06, 2.33), (.035, .04, 1.2 - abs(i) * .05), "Iron", bev=.004)
    for z in (2.0, 2.4): p.box((0, .05, z), (1.1, .04, .04), "Iron")
    p.box((0, -.2, 1.55), (1.5, .6, .08), "Plate", bev=.01); gauge(p, -.62, .08, 3.75, .2); gauge(p, .0, .08, 3.95, .15); p.box((.7, .1, 3.7), (.6, .06, .5), "Iron", bev=.02); p.text("No.2", (.7, .05, 3.7), .2)
    p.lathe((0, 2.2, c + R - .1), [(.5, 0), (.5, .7), (.56, .7), (.56, .8), (.4, .95), (.0, 1.0)], "Plate", 18); p.tube([(0, 2.2, 5.2), (0, 2.2, 6.3), (0, 2.5, 6.9), (0, 3.2, 7.2), (0, 5.6, 7.2)], .24, "Plate", 14)
    for q in (-1, 1): p.tube([(q * 1.5, .45, 1.2), (q * 1.98, .45, 1.6), (q * 2.02, .45, 3.6), (q * 1.8, .7, 4.6), (q * 1.2, 1.4, 5.0), (q * .4, 2.1, 5.1)], .15, "Plate", 12); [p.tube([(q * 2.02, .45, z - .06), (q * 2.02, .45, z + .06)], .21, "Iron", 12) for z in (1.8, 2.7, 3.5)]
    valve(p, (1.98, .1, 2.3), .33)
@piece
def Coal_Bin(p):
    for q in (-1, 1): [p.box((0, q * .7, .2 + i * .27), (2.2, .06, .25), "Planks") for i in range(4)]; [p.box((q * 1.1, 0, .2 + i * .27), (.06, 1.4, .25), "Planks") for i in range(4)]; [p.box((q * 1.08, y * .7, .58), (.12, .12, 1.16), "Planks") for y in (-1, 1)]
    p.box((0, 0, .5), (2.1, 1.3, .9), "Dark")
    for i in range(90): x, y = p.rnd.uniform(-.95, .95), p.rnd.uniform(-.58, .58); p.box((x, y, .95 + .35 * max(0, 1 - abs(x)) * p.rnd.uniform(.6, 1)), [p.rnd.uniform(.1, .26) for _ in range(3)], "IchorRock", [p.rnd.uniform(0, 180) for _ in range(3)], .02, shade=.45, wob=.02)
@piece
def Flywheel(p):
    """Beam engine: 6.4 m flywheel facing the front, engine behind it."""
    h, R = 3.5, 3.15; q = lambda a, r, y=0: V((cos(a) * r, y, h + sin(a) * r)); n = 40
    for i in range(n): a, b = i * 2 * pi / n, (i + 1) * 2 * pi / n; p.beam(q(a, R), q(b, R), .5, "Iron", .34, bev=.02, shade=.95); p.beam(q(a, R - .24, -.2), q(b, R - .24, -.2), .06, "Gilt" if 0 else "Plate", .1)
    for i in range(8): a = i * pi / 4 + .2; p.beam(q(a, .3), q(a, R - .1), .2, "Iron", .26, bev=.03)
    p.tube([(0, -.5, h), (0, 3.6, h)], .2, "Iron", 16); p.tube([(0, -.32, h), (0, .32, h)], .5, "Iron", 20)
    for y in (-.8, 1.0, 3.4): [p.beam((s * 1.3, y, 0), (s * .2, y, h - .2), .22, "Iron") for s in (-1, 1)]; p.box((0, y, h - .05), (.8, .3, .6), "Iron", bev=.05); p.box((0, y, .12), (3.2, .5, .24), "Stone", bev=.03)
    p.box((0, 2.2, 1.0), (2.6, 1.8, 2.0), "Plate", bev=.06); p.lathe((0, 2.2, 2), [(.75, 0), (.75, .1), (.62, .14), (.62, 1.0), (.0, 1.0)], "Plate", 20); p.tube([(-1.5, 2.2, 1.2), (-2.4, 2.2, 1.2), (-2.6, 2.2, 1.5), (-2.6, 2.2, 5.2)], .2, "Plate", 12); gauge(p, .7, 1.28, 1.5); gauge(p, .2, 1.28, 1.5)
@piece
def Workbench(p):
    p.box((0, 0, .9), (2.4, .85, .1), "Planks", bev=.01); [p.box((x, y, .43), (.12, .12, .86), "Planks") for x in (-1.1, 1.1) for y in (-.34, .34)]; p.box((0, 0, .3), (2.2, .7, .05), "Planks"); p.box((0, .4, 1.4), (2.4, .05, .9), "Planks", shade=.7)
    p.box((.8, -.3, 1.05), (.2, .3, .2), "Iron", bev=.03); p.tube([(.8, -.42, 1.05), (.8, -.7, 1.05)], .03, "Iron", 8); p.beam((.68, -.68, 1.05), (.92, -.68, 1.05), .025, "Iron")
    for i in range(7): x = -1 + i * .3; r = p.rnd; p.box((x, .36, 1.45 + r.uniform(-.05, .1)), (.05, .03, r.uniform(.25, .45)), "Iron", (0, r.uniform(-9, 9), 0)); p.box((r.uniform(-1, .5), r.uniform(-.25, .2), .99), (r.uniform(.1, .3), .06, .06), ("Iron", "Plate")[i % 2], (0, 0, r.uniform(0, 180)))
    for x in (-.7, 0): p.box((x, 0, .45), (.5, .4, .26), "Planks", bev=.01)
@piece
def Machine_Lathe(p):
    """Belt-driven lathe, 2.6 m."""
    p.box((0, 0, .8), (2.6, .5, .22), "Iron", bev=.03); [p.box((x, 0, .35), (.4, .6, .7), "Iron", bev=.05) for x in (-1, .95)]; p.box((-.95, 0, 1.15), (.6, .5, .55), "Plate", bev=.05); p.box((1.0, 0, 1.08), (.35, .34, .4), "Iron", bev=.04)
    p.tube([(-.65, 0, 1.15), (.82, 0, 1.15)], .07, "Gilt", 12); p.tube([(-.62, 0, 1.15), (-.5, 0, 1.15)], .2, "Iron", 16); p.box((.1, -.05, 1.0), (.4, .6, .16), "Iron", bev=.02); valve(p, (.1, -.45, .95), .14)
    for i, r in enumerate((.3, .24, .18)): p.tube([(-1.27 - i * .1, 0, 1.15), (-1.36 - i * .1, 0, 1.15)], r, "Iron", 18)
    for y in (-.22, .22): p.beam((-1.32, y, 1.3), (-1.32, y * .8, 3.6), .08, "Cloth", .015)
@piece
def Crane_Hook(p): hook(p, False)
@piece
def Crane_Bucket(p): hook(p, True)
def hook(p, bucket):
    """Hangs 6 m down from the origin."""
    for x in (-.1, .1): [p.box((x, 0, -.09 - i * .16), (.035 if i % 2 else .1, .1 if i % 2 else .035, .19), "Iron", bev=.008) for i in range(32)]
    p.box((0, 0, -5.3), (.42, .26, .5), "Iron", bev=.05); p.tube([(0, 0, -5.5), (0, 0, -5.75), (.2, 0, -5.95), (.16, 0, -6.2), (-.06, 0, -6.28), (-.22, 0, -6.12), (-.2, 0, -6.0)], [.05, .06, .07, .075, .065, .05, .02], "Iron", 10)
    if bucket: p.lathe((0, 0, -8.1), [(.5, 0), (.72, 1.2), (.78, 1.2), (.78, 1.3), (.66, 1.3), (.62, 1.0), (0, 1.0)], "Plate", 20); [p.beam((s * .7, 0, -6.85), (0, 0, -6.2), .05, "Iron") for s in (-1, 1)]
@piece
def Shaft(p):
    """The old pit shaft: 8 m stone collar round a 5 m square hole, 11 m of lining."""
    for i in range(4):
        R = Matrix.Rotation(i * pi / 2, 3, "Z")
        for k in range(8): c = R @ V((-3.5 + k, -3.25 if 0 < k < 7 else -3.25, 0)); (p.box((c.x, c.y, -.04), (.98, 1.48, .24) if i % 2 == 0 else (1.48, .98, .24), "Stone", bev=.03, wob=.01) if (k < 7) else None)
        a, b = R @ V((-2.5, -2.5, 0)), R @ V((2.5, -2.5, 0)); p.face([a + V((0, 0, .06)), b + V((0, 0, .06)), b + V((0, 0, -11)), a + V((0, 0, -11))], "Brick", [.7, .7, .1, .1], out=(a + b) * 3)
        for z in (-1.5, -4, -6.5): p.box(R @ V((0, -2.4, z)), (5, .24, .24) if i % 2 == 0 else (.24, 5, .24), "Planks", bev=.02)
    p.face([(-2.5, -2.5, -11), (2.5, -2.5, -11), (2.5, 2.5, -11), (-2.5, 2.5, -11)], "Dark", 1, both=False)
@piece
def Growth_Shaft(p):
    """What came up the shaft."""
    r = p.rnd
    for i in range(16): a = i * pi / 8 + r.uniform(-.2, .2); e = V((cos(a), sin(a), 0)); strand(p, e * 1.2 + V((0, 0, -4)), e * 2.5 + V((0, 0, .15)), .3, .26, -.2, r, .5, .3, 2); strand(p, e * 2.5 + V((0, 0, .15)), e * r.uniform(4.2, 6.5) + V((0, 0, .03)), .24, .05, -.15, r, .7, .1, 3)
    for i in range(22): a, d = r.uniform(0, 2 * pi), r.uniform(0, 2.2); blob(p, (cos(a) * d, sin(a) * d, -2.6 + r.uniform(-.6, .9)), r.uniform(.4, .8))
    for q in ((3, 3), (-3, 3), (3, -3)): strand(p, (*q, .1), (q[0] * .62, q[1] * .62, r.uniform(9, 14)), .26, .07, 0, r, .6, .35, 5)
@piece
def Lift_Cage_Low(p):
    """The surface's lift. The pit's is Lift_Car and Lift_Rails in exits_kit.py."""
    lift_cage(p, 4.6)
def lift_cage(p, tall, rails=True):
    """A 3 m winding cage, open at the front, and its ropes; with the guide rails it runs on, or without."""
    p.box((0, 0, .08), (3, 3, .16), "Plate", bev=.02); p.box((0, 0, 3.1), (3.1, 3.1, .14), "Iron", bev=.03) if rails else [p.box(c, s, "Iron", bev=.02) for c, s in [((0, y, 3.1), (3.1, .16, .14)) for y in (-1.47, 0, 1.47)] + [((x, 0, 3.1), (.16, 3.1, .14)) for x in (-1.47, 1.47)] + [((x, 0, 3.1), (.03, 3.0, .03)) for x in (-1.2, -.95, -.7, -.45, -.2, .2, .45, .7, .95, 1.2)]]
    for x in (-1.45, 1.45):
        for y in (-1.45, 1.45): p.box((x, y, 1.6), (.12, .12, 3), "Iron", bev=.01)
        if rails: p.box((x * 1.12, 0, tall / 2), (.16, .2, tall), "Iron", bev=.01); [p.beam((x * 1.12, 0, k * 3), (x * 1.12, 0, k * 3 + .1), .3, "Plate") for k in range(1, int(tall // 3) + 1) if k * 3 < tall]
    def lattice(a, b):
        a, b = V(a), V(b)
        for i in range(8):
            for s in (0, 1): t, u = i / 8, (i + 1) / 8; z = (.2, 3.0) if s else (3.0, .2); p.beam(a.lerp(b, t) + V((0, 0, z[0])), a.lerp(b, min(1, u + .22)) + V((0, 0, z[1])), .025, "Iron")
        for z in (.3, 1.1, 2.9): p.beam(a + V((0, 0, z)), b + V((0, 0, z)), .05, "Iron")
    lattice((-1.45, 1.45, 0), (1.45, 1.45, 0)); lattice((-1.45, -1.45, 0), (-1.45, 1.45, 0)); lattice((1.45, -1.45, 0), (1.45, 1.45, 0)); lattice((1.05, -1.45, 0), (1.45, -1.45, 0)); lattice((-1.45, -1.45, 0), (-1.05, -1.45, 0))
    p.box((0, -1.5, 2.75), (2.0, .08, .5), "Slate", shade=.35, bev=.01); p.text("LIFT", (0, -1.56, 2.75), .4); p.box((0, 0, 2.95), (.3, .3, .16), "Lamp", bev=.03); [p.tube([(x, 0, 3.1), (x * .3, 0, tall)], .03, "Iron", 6) for x in (-.5, .5)]
    p.box((1.2, 1.2, .8), (.3, .3, 1.3), "Iron", bev=.03); p.beam((1.2, 1.05, 1.4), (1.0, .8, 1.8), .05, "Gilt")
@piece
def Tank_Large(p):
    """Riveted vessel, 7 m."""
    p.lathe((0, 0, 0), [(1.5, 0), (1.5, .3), (1.35, .35), (1.35, 5.4), (1.2, 5.9), (.7, 6.3), (.3, 6.4), (.3, 7.0), (.0, 7.0)], "Plate", 28)
    for z in (.4, 1.8, 3.2, 4.6, 5.4): p.tube([(0, 0, z - .06), (0, 0, z + .06)], 1.4, "Iron", 28); [p.box((cos(a * pi / 12) * 1.41, sin(a * pi / 12) * 1.41, z), (.06, .06, .06), "Iron", (0, 0, a * 15), .015) for a in range(24)]
    p.tube([(0, 0, 6.9), (0, 0, 7.6), (.4, 0, 8.1), (1.2, 0, 8.2), (4, 0, 8.2)], .22, "Plate", 12); gauge(p, 0, -1.4, 1.5, .2); valve(p, (.6, -1.55, 1.1), .3)
# ---------------------------------------------------------------- The surface: Company Square
def crest(p, c, r, mat="Gilt", t=.045, s=-1):
    """The Company's mark: a rifle stood through a ring."""
    g = lambda a, b, w=t: p.beam((c[0] + a[0] * r, c[1], c[2] + a[1] * r), (c[0] + b[0] * r, c[1], c[2] + b[1] * r), w, mat, .01, bev=.002)
    [g((cos(i * pi / 12), sin(i * pi / 12)), (cos((i + 1) * pi / 12), sin((i + 1) * pi / 12))) for i in range(24)]; g((0, 1.5), (0, -1.5)); g((-1.15, 0), (1.15, 0)); g((0, -.7), (.16, -1.05), t * 1.4); g((0, .5), (0, -.45), t * 1.9)
@piece
def Depot_Bay(p):
    """4 m of the Company Depot's wings, 11 m to the cornice."""
    p.wall(4, 5.5, (0, 1.35, 1.5, 4.2, False), "Stone", .7); p.wall(4, 5.5, (0, 1.35, 1.1, 3.4, True), "Stone", .7, z=5.5); lit = p.rnd
    p.window(0, 1.35, 1.5, 4.2, False, back=.4, cols=3); p.window(0, 1.35, 1.1, 3.4, True, z=5.5, back=.4, cols=3); p.arch(0, .675, 3.4, .26, .1, .3, 11, z=5.5); p.box((0, -.08, 4.42), (1.9, .34, .24), "Stone", bev=.03); p.box((0, -.1, 4.62), (2.1, .42, .1), "Stone", bev=.03)
    p.box((2, -.1, 5.5), (.55, .5, 11), "Stone", bev=.03); p.box((2, -.12, .5), (.72, .7, 1), "Stone", bev=.04); p.box((2, -.12, 10.6), (.72, .66, .4), "Stone", bev=.04); p.box((0, -.06, .5), (4, .3, 1), "Stone", bev=.03); p.box((0, -.08, 5.4), (4, .4, .26), "Stone", bev=.04)
    p.box((0, -.18, 11.1), (4, .95, .26), "Stone", bev=.05); p.box((0, -.05, 10.86), (4, .6, .22), "Stone", bev=.04); [p.box((-1.75 + i * .5, -.3, 10.88), (.2, .5, .2), "Stone", bev=.02) for i in range(8)]
    p.box((0, .1, 12.2), (4, .36, .16), "Stone", bev=.03); p.box((0, .1, 11.3), (4, .36, .14), "Stone", bev=.02); p.box((2, .1, 11.8), (.5, .46, 1.1), "Stone", bev=.03); [p.lathe((-1.5 + i * .375, .1, 11.36), [(.08, 0), (.06, .1), (.11, .3), (.05, .6), (.08, .78)], "Stone", 8) for i in range(9)]
@piece
def Depot_Centre(p):
    """The Depot's entrance block: 12 m wide, 16 m to the point of the pediment."""
    p.wall(12, 6, (0, 3.2, 0, 3.0, True), "Stone", 1.0); p.wall(12, 8, (0, 3.0, 1.0, 4.4, True), "Stone", 1.0, z=6); p.window(0, 3.0, 1.0, 4.4, True, z=6, back=.5, cols=6); p.arch(0, 1.6, 3.0, .5, .14, .5, 17); p.arch(0, 1.5, 4.4, .44, .14, .5, 15, z=6)
    [(leaf(p, (q * 1.47, 1.10, .455), 1.46, 2.80, 88, -q), p.box((q * 1.58, 1.06, 1.86), (.20, .30, 2.84), "Planks", bev=.015)) for q in (-1, 1)]; p.box((0, .6, 3.4), (3.2, .16, .16), "Planks", bev=.02); p.box((0, .3, .22), (5.0, 1.5, .46), "Stone", bev=.01);  # doors stand open
    [p.box((q * 5.75, 1.6, 7), (.5, 2.6, 14), "Stone", bev=.03) for q in (-1, 1)]
    for x in (-5.3, -2.7, 2.7, 5.3): p.lathe((x, -.45, 0), [(.62, 0), (.62, .9), (.5, .95), (.44, 1.1), (.40, 6), (.36, 12.2), (.5, 12.4), (.56, 12.8), (.56, 13.0)], "Stone", 18)
    for z, h, d in ((6, .3, .5), (13.1, .5, 1.5), (13.6, .3, 1.9)): p.box((0, 1 - d + .1, z), (12.4, d * 1.4, h), "Stone", bev=.05)
    p.face([(-6.2, -.5, 13.7), (6.2, -.5, 13.7), (0, -.5, 16)], "Stone", .85); [p.beam((q * 6.4, -.6, 13.75), (0, -.6, 16.15), .6, "Stone", .34) for q in (-1, 1)]; crest(p, (0, -.56, 14.65), .5)
    for i in range(3): p.box((0, -1.6 - i * .36 + .4, .45 - i * .15 - .08), (5.2 + i * .8, 1.6, .16), "Stone", bev=.03)
    for q in (-1, 1): p.box((q * 6.05, .6, 14.6), (.9, .9, 1.6), "Stone", bev=.04); p.tube([(q * 6.05, .6, 15.4), (q * 6.05, .6, 18)], [.45, .04], "Stone", 8, smooth=False)
@piece
def Clock_Tower(p):
    """Sits on the entrance block. Origin at its foot, 21 m to the tip."""
    p.box((0, 0, 4.2), (5.4, 5.4, 8.4), "Stone", bev=.05); [p.box((a * 2.7, b * 2.7, 4.2), (.9, .9, 8.6), "Stone", bev=.05) for a in (-1, 1) for b in (-1, 1)]
    for z, w, h in ((.4, 6.4, .5), (3.2, 6.0, .3), (8.4, 6.6, .5)): p.box((0, 0, z), (w, w, h), "Stone", bev=.06)
    p.window(-1.0, .9, .9, 2.4, True, back=-2.76, sill=False); p.window(1.0, .9, .9, 2.4, True, back=-2.76, sill=False); c = 5.8
    p.face([(cos(a * pi / 20) * 1.55, -2.80, c + sin(a * pi / 20) * 1.55) for a in range(40)], "Window", 1.25, out=(0, 0, c))
    for r, w in ((1.62, .2), (1.2, .03)): [p.beam((cos(a * pi / 20) * r, -2.84, c + sin(a * pi / 20) * r), (cos((a + 1) * pi / 20) * r, -2.84, c + sin((a + 1) * pi / 20) * r), w, "Stone" if w > .1 else "Iron", .14 if w > .1 else .02) for a in range(40)]
    for i in range(12): a = i * pi / 6; p.beam((cos(a) * 1.24, -2.84, c + sin(a) * 1.24), (cos(a) * 1.48, -2.84, c + sin(a) * 1.48), .09 if i % 3 == 0 else .05, "Iron", .02)
    for L, w, a in ((.85, .1, 150), (1.3, .06, 90)): p.beam((0, -2.88, c), (cos(math.radians(a)) * L, -2.88, c + sin(math.radians(a)) * L), w, "Iron", .02)
    p.box((0, 0, 10.2), (3.9, 3.9, 3.4), "Stone", bev=.05); p.box((0, 0, 11.9), (4.6, 4.6, .4), "Stone", bev=.05)
    for x in (-1, 1): p.window(x * .85, .9, 9.0, 10.6, True, back=-2.0, lit=False, sill=False)
    p.tube([(0, 0, 12), (0, 0, 13.2), (0, 0, 21)], [2.6, 1.9, .04], "Slate", 8, smooth=False); [p.tube([(a * 2.7, b * 2.7, 8.6), (a * 2.7, b * 2.7, 9.6), (a * 2.7, b * 2.7, 12)], [.42, .42, .03], "Stone", 8, smooth=False) for a in (-1, 1) for b in (-1, 1)]
def hanging(p, W, H, art, words=()):
    n = 10; tail = [H * (1 - .16 * p.rnd.random() * (1.6 if i % 2 else .3)) for i in range(n + 1)]; wv = lambda i, t: -.09 - .06 * sin(i * 1.3) * t
    for i in range(n):
        for k in range(6): a, b = k / 6, (k + 1) / 6; q = lambda j, t: (-W / 2 + W * j / n, wv(j, t), -tail[j] * t); p.face([q(i, b), q(i + 1, b), q(i + 1, a), q(i, a)], "Cloth", .8, True)
    p.tube([(-W / 2 - .15, -.09, .03), (W / 2 + .15, -.09, .03)], .035, "Iron", 8)
    if art == "crest": crest(p, (0, -.19, -H * .34), W * .26); crest(p, (0, .0, -H * .34), W * .26)
    else:
        for y in (-.19, 0):
            for s in (-1, 1): p.beam((s * W * .26, y, -H * .2), (-s * W * .26, y, -H * .5), .05, "Gilt", .01, bev=.002); p.beam((-s * W * .14, y, -H * .43), (-s * W * .27, y, -H * .505), .11, "Gilt", .01, bev=.002)
    for i, t in enumerate(words): p.text(t, (0, -.19, -H * .62 - i * .4), .3)
@piece
def Banner_Depot(p): hanging(p, 2.1, 5.2, "crest", ("COMPANY", "DEPOT"))
@piece
def Banner_Supply(p): hanging(p, 2.1, 5.2, "crest", ("COMPANY", "SUPPLY"))
def mast(p, art):
    p.lathe((0, 0, 0), [(.24, 0), (.24, .5), (.14, .7), (.1, 1), (.085, 7.2), (.13, 7.3), (.02, 7.7)], "Iron", 12); p.tube([(0, 0, 6.9), (2.0, 0, 6.9)], .05, "Iron", 8); p.beam((0, 0, 6.0), (1.1, 0, 6.85), .05, "Iron"); k = len(p.v); hanging(p, 1.5, 3.5, art); p.v[k:] = [q + V((1.15, .09, 6.75)) for q in p.v[k:]]
@piece
def Mast_Crest(p): mast(p, "crest")
@piece
def Mast_Rifles(p): mast(p, "rifles")
@piece
def Statue_Plinth(p):
    for w, z, h in ((5.0, .12, .3), (4.0, .4, .3), (2.6, .75, .5), (2.1, 2.1, 2.4), (2.6, 3.4, .3), (2.2, 3.65, .3)): p.box((0, 0, z), (w, w, h), "Stone", bev=.05, wob=.006)
    p.box((0, -1.07, 2.2), (1.4, .06, 1.2), "Plate", bev=.01); p.text("THE FIRST DELVER", (0, -1.12, 2.5), .13); p.text("WENT DOWN", (0, -1.12, 2.2), .13); p.text("1831", (0, -1.12, 1.95), .16)
@piece
def Statue_Delver(p):
    """Twice life-size bronze: a delver in a long coat pointing out over the square."""
    b = lambda pts, r: p.tube(pts, r, "Iron", 12); H = lambda x, y, z, r: p.lathe((x, y, z - r), [(r * sin(i * pi / 8), r - r * cos(i * pi / 8)) for i in range(9)], "Iron", 12)
    b([(0, .02, .34), (0, .02, .7), (0, .01, 1.3), (0, 0, 1.85), (0, 0, 2.45), (0, 0, 2.75)], [.60, .56, .47, .39, .50, .28]); b([(0, 0, 1.76), (0, 0, 1.88)], .44); [b([(q * .1, -.36, 2.7), (q * .22, -.5, 2.45), (q * .12, -.48, 2.0)], [.05, .09, .04]) for q in (-1, 1)]; b([(-.25, -.1, 0), (-.24, -.05, .9), (-.18, 0, 1.6)], [.17, .19, .25]); b([(.3, .18, 0), (.27, .1, .9), (.18, 0, 1.6)], [.17, .19, .25]); [b([(x, y + .1, .08), (x, y - .4, .08)], .13) for x, y in ((-.25, -.1), (.3, .18))]
    H(0, -.04, 3.05, .24); b([(0, -.02, 3.12), (0, -.02, 3.32)], [.29, .22]); b([(0, -.02, 3.1), (0, -.03, 3.13)], .36)                                   # head and cap
    b([(.45, 0, 2.6), (.85, -.35, 2.5), (1.35, -.7, 2.62), (1.5, -.8, 2.64)], [.2, .17, .12, .09]); b([(1.5, -.8, 2.64), (1.68, -.92, 2.66)], .035); b([(-.45, 0, 2.6), (-.68, .05, 2.1), (-.62, -.1, 1.6)], [.2, .17, .12]); H(-.62, -.12, 1.5, .11)
    b([(.1, .4, 1.9), (.1, .42, 2.6)], .28); [b([(cos(a) * .40, sin(a) * .40, 1.5), (cos(a) * .53, sin(a) * .53, .9), (cos(a) * .60, sin(a) * .60, .28 + .06 * sin(a * 5))], [.05, .08, .06]) for a in [i * pi / 6 + .2 for i in range(12)]]; b([(-.4, -.38, 2.5), (.35, -.42, 1.75)], .06)
@piece
def Delve_Stair(p):
    """Stone stair, 6 m wide, going 5.6 m down along +X over 12 m. Origin at street level, middle of the top step."""
    p.box((-.1, 0, -.29), (.36, 7.9, .62), "Stone", bev=.02, shade=.95)  # the edge of the street: without it you can see under the paving
    for i in range(28): p.box((.18 + i * .36, 0, -.2 * (i + 1) - .1), (.40, 6.1, .24), "Stone", bev=.02, shade=p.rnd.uniform(.75, 1.05), wob=.004)
    p.box((11.05, 0, -5.72), (2.0, 6.1, .24), "Stone", bev=.02)
    for q in (-1, 1):
        for i in range(6): p.box((1 + i * 2, q * 3.5, -2.9), (1.99, 1.0, 5.8), "Stone", bev=.02, shade=.8)
        for i in range(8): p.box((.75 + i * 1.5, q * 3.5, .12), (1.49, 1.14, .24), "Stone", bev=.03, wob=.005)
        p.tube([(0, q * 2.86, .95), (10.1, q * 2.86, -4.65), (11.6, q * 2.86, -4.65)], .04, "Iron", 10); [p.beam((.9 + i * 2.2, q * 3.0, .45 - i * 1.22), (.9 + i * 2.2, q * 2.86, .45 - i * 1.22), .04, "Iron") for i in range(5)]
@piece
def Delve_Pier(p): p.box((0, 0, .65), (.95, .95, 1.3), "Iron", bev=.03); p.box((0, 0, .1), (1.12, 1.12, .24), "Iron", bev=.03); p.box((0, 0, 1.36), (1.16, 1.16, .16), "Iron", bev=.04); p.box((0, 0, 1.5), (.7, .7, .16), "Iron", bev=.05); [p.box((q * .485, 0, .68), (.03, .6, .8), "Plate", bev=.01) for q in (-1, 1)]; [p.box((0, q * .485, .68), (.6, .03, .8), "Plate", bev=.01) for q in (-1, 1)]
@piece
def Delve_Portal(p):
    """The mouth of The Delve. Origin at the foot of the stair, 5.6 m under the street."""
    p.wall(8, 6.7, (0, 5.2, 0, 2.6, True), "Stone", .9); p.arch(0, 2.6, 2.6, .5, .12, .6, 19)
    for y, R in ((-.45, 3.2), (-.25, 2.75)):
        q = lambda a, r: (cos(a) * r, y, 2.6 + sin(a) * r)
        for i in range(24): p.beam(q(i * pi / 24, R), q((i + 1) * pi / 24, R), .3, "Iron", .16)
        for i in range(25): a = i * pi / 24; p.box(q(a, R), (.08, .36, .08), "Iron", (0, -math.degrees(a), 0), .015)
        for s in (-1, 1): p.box((s * R, y, 1.3), (.22, .32, 2.6), "Iron", bev=.02)
    for i in range(12): a, b = i * pi / 12, (i + 1) * pi / 12; p.beam((cos(a) * 2.8, -.36, 2.6 + sin(a) * 2.8), (cos(b) * 3.15, -.36, 2.6 + sin(b) * 3.15), .05, "Iron")
    p.box((0, -.62, 6.25), (3.3, .14, .95), "Iron", bev=.03); p.box((0, -.7, 6.25), (3.05, .05, .72), "Slate", shade=.4, bev=.01); p.text("THE DELVE", (0, -.74, 6.25), .52)
@piece
def Delve_Collar(p): p.wall(8, 6.4, (0, 4.5, 0, 3.0, True), "Brick", .5); p.arch(0, 2.25, 3.0, .3, .06, .3, 17)
@piece
def Delve_Plinth(p):
    """Deck over the tunnel mouth that carries the winch. 6 x 8 m, 1.1 m high."""
    p.box((3, 0, .5), (6, 8, 1.2), "Stone", bev=.04); p.box((3, 0, 1.12), (6.2, 8.2, .16), "Stone", bev=.04)
    for i in range(3): p.box((6.3 + i * .36, 0, .74 - i * .28), (.42, 2.4, .56), "Stone", bev=.02)
@piece
def Winch(p):
    """The great winch: cast frame, toothed wheel, drum and chain. Faces -Y, 3.6 m tall."""
    for y in (-.6, .6):
        p.beam((-1.0, y, 0), (-.35, y, 2.0), .34, "Iron", .3, bev=.03); p.beam((1.0, y, 0), (.35, y, 2.0), .34, "Iron", .3, bev=.03); p.box((0, y, .12), (2.8, .5, .24), "Iron", bev=.03); p.box((0, y, 2.15), (1.1, .4, .8), "Iron", bev=.08)
    h = 2.3; p.tube([(-2.9, 0, h), (1.7, 0, h)], .11, "Iron", 14); p.tube([(-.55, 0, h), (.55, 0, h)], .62, "Iron", 24); [p.tube([(x - .06, 0, h), (x + .06, 0, h)], .82, "Iron", 28) for x in (-.6, .6)]
    for i in range(28): a = i * pi / 14; p.beam((1.35, cos(a) * 1.12, h + sin(a) * 1.12), (1.35, cos(a + pi / 14) * 1.12, h + sin(a + pi / 14) * 1.12), .22, "Iron", .16); p.box((1.35, cos(a) * 1.28, h + sin(a) * 1.28), (.2, .1, .1), "Iron", (math.degrees(a), 0, 0), .01)
    for i in range(6): a = i * pi / 3; p.beam((1.35, 0, h), (1.35, cos(a) * 1.1, h + sin(a) * 1.1), .12, "Iron")
    for i in range(20): a = i * pi / 10; p.beam((-2.7, cos(a) * .5, h + sin(a) * .5), (-2.7, cos(a + pi / 10) * .5, h + sin(a + pi / 10) * .5), .16, "Iron", .22)
    [p.box((-2.7, -.52, h - .1 - i * .17), (.05 if i % 2 else .13, .13 if i % 2 else .05, .2), "Iron", bev=.01) for i in range(12)]; p.box((-2.2, 0, 1.1), (.24, .5, 2.2), "Iron", bev=.03)
    p.tube([(0, 0, h + .6), (0, 0, h + 1.0)], [.5, .3], "Iron", 18)
@piece
def Tent(p): tent(p, True)
@piece
def Tent_Plain(p): tent(p, False)
def tent(p, striped):
    """3.6 m market tent with a counter. Opens to the front."""
    W = 1.8; E = [(-W, -W), (W, -W), (W, W), (-W, W)]
    for x, y in E: p.tube([(x, y, 0), (x, y, 2.4)], .04, "Planks", 8)
    for i in range(4):
        a, b = V((*E[i], 2.35)), V((*E[(i + 1) % 4], 2.35)); top = V((0, 0, 3.5))
        for k in range(6):
            u, v = a.lerp(b, k / 6) * 1, a.lerp(b, (k + 1) / 6) * 1; m1, m2 = u.lerp(top, .5) - V((0, 0, .12)), v.lerp(top, .5) - V((0, 0, .12)); mat = "Cloth" if striped and k % 2 == 0 else "Canvas"; p.face([u, v, m2, m1], mat, .9, True); p.face([m1, m2, top], mat, .9, True)
            L = p.rnd.uniform(.2, .38); p.face([u, u - V((0, 0, L)), v - V((0, 0, L * p.rnd.uniform(.7, 1.1))), v], mat, .8)
    p.box((0, -1.35, .85), (3.2, .8, .08), "Planks", bev=.01); p.face([(-1.6, -1.77, .88), (1.6, -1.77, .88), (1.6, -1.8, .1), (-1.6, -1.8, .1)], "Cloth" if striped else "Canvas", .7); [p.box((x, -1.35, .42), (.08, .7, .84), "Planks") for x in (-1.5, 1.5)]
    wares(p, 1.45, -1.35, .89)
def wares(p, w, y, z):
    r = p.rnd
    for i in range(16):
        x = -w + 2 * w * i / 15 + r.uniform(-.05, .05); q = y + r.uniform(-.25, .25); k = r.random()
        if k < .45: h = r.uniform(.12, .26); a = r.uniform(.045, .085); p.lathe((x, q, z), [(a, 0), (a, h), (a * .7, h * 1.15), (a * .75, h * 1.2), (a * .75, h * 1.32)], "Glass", 12); p.tube([(x, q, z + h * 1.32), (x, q, z + h * 1.42)], a * .8, "Planks", 10)
        elif k < .7: p.box((x, q, z + .07), (r.uniform(.12, .24), r.uniform(.1, .2), .14), ("Planks", "Panel", "Plate")[r.randint(0, 2)], (0, 0, r.uniform(-20, 20)))
        else: p.lathe((x, q, z), [(.09, 0), (.12, .06), (.11, .14), (.03, .2), (.04, .24)], "Canvas", 10)
@piece
def Stall_Provisions(p):
    """The provisions stall on the corner: striped awning, signboard and a counter of jars. 4 m wide, open at the front."""
    for x in (-1.9, 1.9): p.box((x, -.1, 1.6), (.16, .16, 3.2), "Planks", bev=.02); p.box((x, 1.9, 1.7), (.16, .16, 3.4), "Planks", bev=.02)
    for i in range(8): x = -2.1 + i * .525; pr = [(2.0 - 3.3 * t, 3.7 - 1.0 * t - .1 * sin(t * pi)) for t in (0, .33, .66, 1)]; mat = "Cloth" if i % 2 else "Canvas"; [p.face([(x, yb, zb), (x + .525, yb, zb), (x + .525, ya, za), (x, ya, za)], mat, .9, True) for (ya, za), (yb, zb) in zip(pr, pr[1:])]; p.face([(x, -1.3, 2.7), (x, -1.32, 2.4), (x + .26, -1.32, 2.3), (x + .525, -1.32, 2.4), (x + .525, -1.3, 2.7)], mat, .8)
    p.box((0, 1.95, 1.4), (3.9, .06, 2.8), "Planks", shade=.6); [p.box((0, 1.75, z), (3.6, .34, .05), "Planks") for z in (1.1, 1.6, 2.1)]; k = len(p.v)
    for z in (1.13, 1.63, 2.13): wares(p, 1.6, 1.74, z); p.v[k:] = [V((q[0], max(1.6, min(1.88, q[1])) if 0 else q[1], q[2])) for q in p.v[k:]]
    p.box((0, -.3, .95), (3.7, .9, .08), "Planks", bev=.01); p.box((0, .05, .46), (3.6, .1, .92), "Planks"); p.face([(-1.9, -.77, 1.0), (1.9, -.77, 1.0), (1.9, -.82, .25), (-1.9, -.82, .25)], "Cloth", .7); p.face([(-1.9, -.77, 1.0), (-1.9, -.2, 1.0), (1.9, -.2, 1.0), (1.9, -.77, 1.0)][::-1], "Cloth", .7); wares(p, 1.7, -.32, 1.0)
    k = len(p.v); board(p, 2.3, (("PROVISIONS", .27), ("RATIONS", .27), ("MEDICINALS", .27))); p.v[k:] = [q + V((0, -1.36, 3.2)) for q in p.v[k:]]
@piece
def Sign_Crowther(p):
    """Fascia board for the gunsmith, 11.6 m."""
    p.box((0, 0, 0), (11.7, .12, 1.15), "Slate", bev=.02, shade=.35); [p.box((0, -.05, q * .6), (11.9, .22, .1), "Planks", bev=.03) for q in (-1, 1)]; [p.box((q * 5.9, -.03, 0), (.14, .2, 1.3), "Planks", bev=.03) for q in (-1, 1)]
    p.text("CROWTHER & VALE", (0, -.08, .16), .72); p.text("ARMS  \u00b7  AMMUNITION  \u00b7  EQUIPMENT", (0, -.08, -.36), .27)
@piece
def Sign_Apothecary(p): board(p, 3.4, (("APOTHECARY", .4), ("TONICS \u00b7 ICHOR SALVES", .19)))
@piece
def Sign_Outfitter(p): board(p, 3.4, (("ROPE & LANTERN", .36), ("DELVERS OUTFITTED", .2)))
@piece
def Sign_Assay(p): board(p, 3.4, (("ASSAY OFFICE", .4), ("ICHOR WEIGHED & PAID", .19)))
@piece
def Counter(p): p.box((0, 0, .48), (4.4, .6, .96), "Panel", bev=.02); p.box((0, -.02, 1.0), (4.6, .78, .08), "Planks", bev=.02); [p.box((-1.65 + i * 1.1, -.32, .5), (.95, .05, .7), "Planks", bev=.02) for i in range(4)]
@piece
def Gun_Wall(p):
    """5 m of panelled rack for long guns. Wall at y = 0."""
    p.box((0, -.03, 1.55), (5, .06, 2.1), "Planks", shade=.55); [p.box((0, -.07, z), (5, .06, .08), "Planks") for z in (.5, 2.62)]
    for z in (.95, 1.45, 1.95, 2.35): [p.beam((x, -.05, z), (x, -.2, z + .03), .035, "Gilt") for x in (-1.5, -.95, 1.0, 1.55)]
@piece
def Gun_Stand(p): p.box((0, 0, .02), (.3, .16, .04), "Panel", bev=.008); [p.box((x, 0, .12), (.02, .06, .2), "Gilt", bev=.004) for x in (-.05, .1)]
def gun(p, parts, more=True):
    """A finished weapon as one display model."""
    import weapons as A, weapons_more as B
    p.sheet = .0001
    for n in parts:
        for d in (B.COPIES[n][1] if n in B.COPIES else (0,)):
            q = P(n); q.sheet = .0001
            if more: g = next(g for g in B.GUNS.values() if n in g[1]); k, w = A.K, A.W; g[0](); g[1][n](q); M = B.move(None, ("spin", B.COPIES[n][0]), d) if d else Matrix.Identity(4); A.K, A.W = k, w
            else: A.PARTS[n](q); M = Matrix.Identity(4)
            i = len(p.v); p.v += [M @ v for v in q.v]; p.f += [tuple(i + j for j in f) for f in q.f]; p.m += q.m; p.c += q.c; p.sm += q.sm; p.uv += q.uv
@piece
def Gun_Rifle(p): gun(p, ("Rifle_Body", "Rifle_Vial", "Rifle_Cloth", "Rifle_Lever", "Rifle_Block", "Rifle_Trigger"), False)
@piece
def Gun_Broomhandle(p): gun(p, ("Broomhandle_Body", "Broomhandle_Upper", "Broomhandle_Bolt", "Broomhandle_Hammer", "Broomhandle_Trigger", "Broomhandle_Magazine"))
@piece
def Gun_Crank(p): gun(p, ("Crank_Body", "Crank_Wheel", "Crank_Cylinder", "Crank_Arm", "Crank_Hammer", "Crank_Trigger"))
@piece
def Gun_Volley(p): gun(p, ("Volley_Body", "Volley_Cock", "Volley_Frizzen", "Volley_Trigger", "Volley_Ramrod"))
@piece
def Sky_Dome(p):
    """Overcast, 150 m out. Glows on its own; lit from nowhere."""
    n, m, R = 48, 12, 150; q = lambda i, j: V((cos(2 * pi * i / n) * cos(e(j)), sin(2 * pi * i / n) * cos(e(j)), sin(e(j)))) * R; e = lambda j: -.1 + (pi / 2 + .1) * j / m
    for i in range(n):
        for j in range(m): a = [q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)]; a = a[:3] if j == m - 1 else a; uvs = [(k[0] / 170 + .5, k[1] / 170 + .5) if 0 else ((i + u) / 12, ((j + v) / m) ** .8 * 1.6) for k, (u, v) in zip(a, ((0, 0), (1, 0), (1, 1), (0, 1)))]; sh = lambda j: 1.25 - .55 * (j / m) ** .6; p._add(a[::-1], "Sky", [sh(j), sh(j), sh(j + 1), sh(j + 1)][:len(a)][::-1], True, uvs[::-1])
# ---------------------------------------------------------------- The surface: goods yard, back lane, shops and the Depot hall
@piece
def Rail_Wide(p):
    """4 m of standard-gauge line set in the ground."""
    for i in range(5): p.box((-1.6 + i * .8, 0, .02), (.26, 2.5, .14), "Planks", (0, 0, p.rnd.uniform(-2, 2)), .02, wob=.01)
    for q in (-1, 1): p.box((0, q * .74, .2), (4, .08, .06), "Iron", bev=.012); p.box((0, q * .74, .14), (4, .03, .12), "Iron"); p.box((0, q * .74, .1), (4, .15, .02), "Iron")
def wheel(p, x, y, r, spokes=10):
    s = -1 if y < 0 else 1; q = lambda a, k, e=0: V((x + cos(a) * k, y + e, r + sin(a) * k)); n = 28
    for i in range(n): p.beam(q(i * 2 * pi / n, r - .05), q((i + 1) * 2 * pi / n, r - .05), .10, "Iron", .13)
    for i in range(spokes): p.beam(q(i * 2 * pi / spokes, .1), q(i * 2 * pi / spokes, r - .06), .05, "Iron", .07)
    p.tube([(x, y - .1, r), (x, y + .12 * s, r)] if s > 0 else [(x, y + .1, r), (x, y - .12, r)], .12, "Iron", 14)
@piece
def Locomotive(p):
    """Company goods engine, 8.4 m over the buffers, facing +X. Stands on its rails: origin on the rail head."""
    p.box((0, 0, 1.12), (7.4, 1.9, .26), "Iron", bev=.03); p.tube([(-1.2, 0, 2.1), (3.1, 0, 2.1)], .78, "Gunmetal", 32); p.tube([(3.1, 0, 2.1), (3.5, 0, 2.1), (3.56, 0, 2.1)], [.84, .84, .78], "Iron", 32); p.tube([(3.56, 0, 2.1), (3.62, 0, 2.1)], .60, "Gunmetal", 28)
    for x in (-1.1, .3, 1.7, 3.0): p.tube([(x - .05, 0, 2.1), (x + .05, 0, 2.1)], .81, "Iron", 32)
    p.lathe((3.0, 0, 2.8), [(.34, 0), (.24, .12), (.21, .3), (.23, 1.0), (.32, 1.06), (.33, 1.16), (.24, 1.2), (.2, 1.0), (.0, .9)], "Iron", 24); p.lathe((1.2, 0, 2.8), [(.38, 0), (.32, .14), (.32, .4), (.24, .58), (.0, .66)], "OldBrass", 24); p.lathe((-.3, 0, 2.82), [(.18, 0), (.14, .1), (.14, .3), (.2, .34), (.06, .46), (0, .46)], "OldBrass", 16)
    for q in (-1, 1):  # side tanks, cab sides, wheels and motion
        p.box((.55, q * .98, 1.85), (2.9, .34, 1.15), "Gunmetal", bev=.03); p.box((-2.35, q * 1.12, 1.75), (2.2, .06, 1.1), "Gunmetal", bev=.01); [p.box((x, q * 1.12, 2.75), (.12, .06, 1.0), "Gunmetal") for x in (-3.4, -1.3)]
        for x, r in ((-2.4, .62), (-.6, .62), (1.2, .62)): wheel(p, x, q * .76, r)
        p.beam((-2.4, q * .98, .42), (1.2, q * .98, .42), .09, "Bright", .12); p.beam((1.2, q * 1.02, .42), (2.9, q * 1.02, .82), .07, "Bright", .09); p.tube([(2.5, q * .98, .84), (3.5, q * .98, .84)], .24, "Iron", 18)
        p.tube([(3.68, q * .7, 1.1), (3.95, q * .7, 1.1), (4.0, q * .7, 1.1)], [.07, .07, .2], "Iron", 14); p.tube([(-3.68, q * .7, 1.1), (-3.95, q * .7, 1.1), (-4.0, q * .7, 1.1)], [.07, .07, .2], "Iron", 14)
        p.tube([(-1.2, q * .86, 2.72), (3.3, q * .82, 2.72)], .022, "OldBrass", 8)
        for r, t in ((.16, "Iron"),): p.box((3.74, q * .62, 2.95), (.16, .22, .3), t, bev=.02)
    p.box((3.72, 0, 1.12), (.12, 2.1, .4), "Cloth", bev=.02); p.box((-3.72, 0, 1.12), (.12, 2.1, .4), "Cloth", bev=.02); p.box((3.83, 0, 2.95), (.02, .14, .18), "Lamp", bev=.004)
    p.box((-1.28, 0, 2.7), (.08, 2.3, 1.3), "Gunmetal", bev=.01); [p.tube([(-1.22, q * .72, 2.9), (-1.2, q * .72, 2.9)], .2, "Pane", 18) for q in (-1, 1)]; p.box((-3.5, 0, 1.9), (.5, 2.2, 1.5), "Gunmetal", bev=.02)
    for i in range(8): a, b = -1.25 + i * .3125, -1.25 + (i + 1) * .3125; z = lambda y: 3.42 - .16 * (y / 1.25) ** 2; p.box((-2.4, (a + b) / 2, z((a + b) / 2)), (2.6, .33, .05), "Gunmetal", (-math.degrees(math.atan(.256 * (a + b) / 2)), 0, 0), .008)
    p.box((-2.3, 0, 1.3), (2.3, 2.1, .08), "Planks"); p.face([(-1.35, -.3, 1.7), (-1.35, .3, 1.7), (-1.35, .3, 2.05), (-1.35, -.3, 2.05)], "Window", 1.2); p.text("C.S.C.", (.55, -1.17, 1.95), .5); p.text("No. 7", (.55, -1.17, 1.5), .28)
def wagon(p, load):
    p.box((0, 0, 1.0), (5.0, 2.1, .2), "Planks", bev=.02); [p.box((0, q * .8, .86), (5.2, .14, .26), "Iron") for q in (-1, 1)]
    for x in (-1.5, 1.5): [wheel(p, x, q * .76, .45, 8) for q in (-1, 1)]; [p.box((x, q * .92, .5), (.5, .16, .34), "Iron", bev=.03) for q in (-1, 1)]
    for q in (-1, 1): [p.box((0, q * 1.06, 1.22 + i * .24), (5.0, .07, .225), "Planks") for i in range(4)]; [p.box((x, q * 1.12, 1.55), (.1, .05, 1.1), "Iron") for x in (-2.4, -.8, .8, 2.4)]; [p.box((q * 2.48, 0, 1.22 + i * .24), (.07, 2.1, .225), "Planks") for i in range(4)]; [p.tube([(q * 2.6, y, 1.0), (q * 2.85, y, 1.0), (q * 2.9, y, 1.0)], [.06, .06, .18], "Iron", 12) for y in (-.7, .7)]
    if load == "ichor":
        for x in (-1.6, 0, 1.6): p.lathe((x, 0, 1.1), [(.7, 0), (.7, 1.5), (.55, 1.75), (.2, 1.85), (.2, 2.0), (0, 2.0)], "Plate", 24); [p.tube([(x, 0, 1.1 + z - .04), (x, 0, 1.1 + z + .04)], .73, "Iron", 24) for z in (.2, .85, 1.4)]; p.box((x, -.71, 1.95), (.12, .06, .5), "Lamp", bev=.01)
    else:
        for i in range(34): p.box((p.rnd.uniform(-2.1, 2.1), p.rnd.uniform(-.7, .7), 1.5 + p.rnd.uniform(0, .55)), [p.rnd.uniform(.35, .7) for _ in range(3)], "Planks", (p.rnd.uniform(-8, 8), p.rnd.uniform(-8, 8), p.rnd.uniform(0, 90)), .015)
        p.box((0, 0, 1.25), (4.8, 1.9, .3), "Dark")
@piece
def Wagon_Crates(p): wagon(p, "crates")
@piece
def Wagon_Ichor(p): wagon(p, "ichor")
@piece
def Yard_Crane(p):
    """Hand crane, 7 m jib. Turns on its base. Jib points along +X."""
    p.lathe((0, 0, 0), [(1.1, 0), (1.1, .3), (.9, .36), (.9, .6), (.5, .7), (.34, 1.0), (.3, 3.4), (.36, 3.6), (0, 3.7)], "Iron", 24); a, b = V((.3, 0, 1.2)), V((5.2, 0, 6.4))
    for q in (-.22, .22): p.beam(a + V((0, q, 0)), b + V((0, q * .4, 0)), .14, "Iron", .2, bev=.02); p.beam((-.1, q, 3.5), b + V((0, q * .4, 0)), .06, "Iron"); p.beam((-.1, q, 3.5), (-1.5, q, 1.1), .06, "Iron")
    for i in range(1, 9): m = a.lerp(b, i / 9); w = .22 * (1 - .6 * i / 9); p.beam(m + V((0, -w, 0)), m + V((0, w, 0)), .06, "Iron")
    p.box((-1.5, 0, 1.0), (1.2, 1.1, 1.0), "Iron", bev=.06); p.tube([(0, -.6, 1.9), (0, .6, 1.9)], .24, "Iron", 18); [p.tube([(0, q * .62, 1.9), (0, q * .7, 1.9)], .5, "Iron", 24) for q in (-1, 1)]; p.beam((0, -.78, 1.9), (.45, -.78, 1.9), .05, "Iron"); p.tube([(.45, -.78, 1.9), (.45, -1.1, 1.9)], .03, "Planks", 8)
    p.tube([(5.2, -.16, 6.4), (5.2, .16, 6.4)], .26, "Iron", 18); p.tube([(0, 0, 2.15), (5.1, 0, 6.68)], .018, "Iron", 6); p.tube([(5.45, 0, 6.4), (5.45, 0, 2.9)], .02, "Iron", 6); p.box((5.45, 0, 2.75), (.24, .18, .36), "Iron", bev=.04); p.tube([(5.45, 0, 2.6), (5.45, 0, 2.4), (5.6, 0, 2.28), (5.5, 0, 2.14), (5.34, 0, 2.2)], [.04, .05, .055, .05, .02], "Iron", 8)
@piece
def Dock(p):
    """Loading platform, 4 x 4 m, 1 m high. Front edge at y = 0."""
    p.box((0, 2, .42), (4, 3.98, .9), "Brick", bev=.005, shade=.8); [p.box((-1.5 + i, .3, .93), (.985, .62, .16), "Stone", bev=.03, wob=.005) for i in range(4)]; [p.box((-1 + i * 2, 1.45 + j * 1.14, .92), (1.98, 1.13, .16), "Stone", bev=.015, wob=.004) for i in range(2) for j in range(3)]
@piece
def Dock_Steps(p): [p.box((0, .15 + i * .3, .1 + i * .2), (1.6, .32, .2 + i * .0), "Stone", bev=.02) for i in range(5)]; [p.box((q * .95, .75, .5), (.3, 1.5, 1.0), "Brick", bev=.01) for q in (-1, 1)]
@piece
def Canopy(p):
    """8 m of platform roof, 7 m deep, on iron columns. Origin at platform level, front edge."""
    for x in (-3.9, 0): [p.lathe((x, y, 0), [(.2, 0), (.2, .14), (.11, .24), (.09, 3.4), (.17, 3.6), (.2, 3.7)], "Iron", 12) for y in (1.2, 5.8)]; p.beam((x, -.3, 3.76), (x, 7.2, 3.76), .12, "Iron", .22); [p.beam((x, y, 2.9), (x, y + s * .9, 3.7), .06, "Iron") for y in (1.2, 5.8) for s in (-1, 1)]; p.box((x, 3.5, 4.3), (.1, .1, 1.0), "Iron"); [p.beam((x, 3.5, 4.85), (x, y, 3.85), .09, "Iron") for y in (-.3, 7.3)]
    p.face([(-4, -.5, 3.9), (4, -.5, 3.9), (4, 3.5, 4.95), (-4, 3.5, 4.95)], "Corrugated", .8); p.face([(-4, 7.5, 3.9), (-4, 3.5, 4.95), (4, 3.5, 4.95), (4, 7.5, 3.9)], "Corrugated", .8)
    for i in range(20): p.box((-3.8 + i * .4, -.5, 3.7), (.36, .04, .42 if i % 2 else .52), "Planks")
@piece
def Canopy_Island(p):
    """8 m of roof for the island platform, 4.6 m deep. Origin at platform level, front edge."""
    for x in (-3.9, 0):
        [p.lathe((x, y, 0), [(.2, 0), (.2, .14), (.11, .24), (.09, 3.0), (.17, 3.2), (.2, 3.3)], "Iron", 12) for y in (1.3, 3.3)]; p.beam((x, -.9, 3.36), (x, 5.5, 3.36), .12, "Iron", .22); [p.beam((x, y, 2.5), (x, y + q * .8, 3.3), .06, "Iron") for y, q in ((1.3, -1), (3.3, 1))]; [p.beam((x, 2.3, 4.2), (x, y, 3.45), .09, "Iron") for y in (-.9, 5.5)]
    p.face([(-4, -1, 3.5), (4, -1, 3.5), (4, 2.3, 4.3), (-4, 2.3, 4.3)], "Corrugated", .8); p.face([(-4, 5.6, 3.5), (-4, 2.3, 4.3), (4, 2.3, 4.3), (4, 5.6, 3.5)], "Corrugated", .8)
    for y in (-1, 5.6): [p.box((-3.8 + i * .4, y, 3.3), (.36, .04, .42 if i % 2 else .52), "Planks") for i in range(20)]
@piece
def Buffer_Stop(p): [p.beam((q * .74, 0, 0), (q * .74, 0, 1.2), .2, "Planks") for q in (-1, 1)]; [p.beam((q * .74, 1.4, .1), (q * .74, .1, 1.1), .18, "Planks") for q in (-1, 1)]; p.box((0, -.08, 1.12), (2.4, .24, .34), "Cloth", bev=.03); p.box((0, .5, .3), (2.2, .5, .6), "Earth", bev=.1, wob=.05)
@piece
def Warehouse(p): warehouse(p, True)
@piece
def Warehouse_Shut(p): warehouse(p, False)
def warehouse(p, lit):
    """8 m warehouse bay, 12 m tall: cart doors below, a hoist and loading doors above."""
    p.wall(8, 4.2, (0, 3.2, 0, 2.9, False), depth=.6); p.wall(8, 3.9, (0, 1.6, .1, 2.5, False), depth=.6, z=4.2); p.wall(8, 3.9, (0, 1.6, .1, 2.5, False), depth=.6, z=8.1)
    p.box((0, .58, 6), (7.6, .06, 12), "Dark"); p.box((0, .3, -.02), (3.6, .8, .1), "Stone", bev=.01); p.box((0, -.04, 3.05), (3.9, .3, .34), "Stone", bev=.03); [p.box((q * .8, .3, 1.45), (1.58, .1, 2.9), "Planks", bev=.015, shade=.8) for q in (-1, 1)]; [p.beam((q * .12, .22, .3), (q * 1.45, .22, 2.6), .14, "Planks", .05) for q in (-1, 1)]; [p.box((q * .8, .23, z), (1.5, .05, .1), "Iron") for q in (-1, 1) for z in (.5, 2.4)]
    for z in (4.2, 8.1):
        p.box((0, .3, z + 1.3), (1.58, .08, 2.4), "Panel"); p.box((0, -.05, z + .02), (2.0, .5, .16), "Stone", bev=.03); p.box((0, -.04, z + 2.62), (2.1, .26, .26), "Stone", bev=.03)
        for q in (-1, 1): p.box((q * 2.7, .02, z + .72), (1.4, .2, .12), "Stone", bev=.02); k = len(p.v); p.window(q * 2.7, 1.1, .8, 2.2, False, z=z, back=-.03, cols=3, sill=False, lit=lit and p.rnd.random() < .5); p.box((q * 2.7, -.05, z + 2.32), (1.4, .2, .2), "Stone", bev=.02)
    p.box((0, -.9, 11.6), (.22, 2.4, .28), "Iron", bev=.02); p.beam((0, -.1, 10.9), (0, -1.6, 11.5), .1, "Iron"); p.tube([(0, -1.75, 11.45), (0, -1.75, 7.6)], .02, "Iron", 6); p.box((0, -1.75, 7.5), (.18, .16, .3), "Iron", bev=.04)
    for q in (-1, 1): p.box((q * 3.85, -.05, 6), (.3, .34, 12), "Brick", bev=.01)
    p.box((0, -.08, 11.85), (8, .5, .34), "Stone", bev=.04); p.box((0, 3, 12.4), (8, 6.2, .3), "Slate", (9, 0, 0), .02)
# the Depot hall
@piece
def Hall_Floor(p): [p.box((-1.5 + i, .5 + j, -.05), (.99, .99, .1), "Stone" if (i + j) % 2 else "Slate", bev=.008, shade=.9 if (i + j) % 2 else .7) for i in range(4) for j in range(4)]
@piece
def Hall_Wall(p): hallwall(p, None)
@piece
def Hall_WallWindow(p): hallwall(p, True)
def hallwall(p, win):
    """4 m of the Depot's great hall, 9 m tall, front facing the room."""
    p.wall(4, 9, (0, 1.9, 4.0, 6.6, True) if win else None, "Stone", .4); p.box((0, -.03, 1.2), (3.6, .08, 2.4), "Panel", bev=.01); p.box((0, -.06, 2.46), (3.6, .18, .14), "Planks", bev=.03); p.box((0, -.05, .15), (3.6, .14, .3), "Planks", bev=.02)
    p.box((2, -.14, 4.4), (.5, .5, 8.8), "Stone", bev=.03); p.box((2, -.16, .4), (.66, .66, .8), "Stone", bev=.04); p.box((2, -.16, 7.6), (.66, .66, .3), "Stone", bev=.04); p.box((0, -.12, 8.5), (4, .5, .4), "Stone", bev=.05)
    if win: p.window(0, 1.9, 4.0, 6.6, True, back=.25, cols=4); p.arch(0, .95, 6.6, .26, .08, .3, 13)
    else:  # the same window, but blind: an arch, piers and a sill round a recess that was never meant to have glass
        p.arch(0, .95, 6.6, .26, .08, .3, 13); p.box((0, -.09, 3.92), (2.5, .22, .16), "Stone", bev=.03); [p.box((q * 1.08, -.045, 5.27), (.24, .11, 2.6), "Stone", bev=.02) for q in (-1, 1)]; [p.box((q * 1.08, -.06, 6.56), (.32, .16, .12), "Stone", bev=.02) for q in (-1, 1)]
        N = 12; pts = [(-.95, 4.0), (.95, 4.0)] + [(cos(pi * i / N) * .95, 6.6 + sin(pi * i / N) * .95) for i in range(N + 1)]; p.face([(x, -.006, z) for x, z in pts], "Brick", .5, out=(0, 1, 5.5), both=False)
@piece
def Hall_Ceiling(p): p.box((0, 2, .06), (4, 4, .1), "Planks", shade=.6); p.box((-1.9, 2, -.2), (.34, 4, .5), "Planks", bev=.03); [p.box((0, y, -.1), (4, .16, .24), "Planks", bev=.02) for y in (.7, 2, 3.3)]
@piece
def Hall_Truss(p):
    """Hammer-beam frame across the 16 m hall, along X. Origin at the wall head."""
    p.box((0, 0, -.25), (16, .3, .42), "Planks", bev=.03); [p.beam((q * 7.9, 0, -2.6), (q * 5.2, 0, -.3), .26, "Planks", .3, bev=.03) for q in (-1, 1)]; [p.box((q * 7.85, 0, -1.6), (.3, .34, 2.6), "Planks", bev=.03) for q in (-1, 1)]; [p.box((q * 5.2, 0, -.75), (.34, .34, .6), "Planks", bev=.05) for q in (-1, 1)]
@piece
def Chandelier(p):
    """Iron ring of six ichor lamps on a 3 m chain. Origin at the ceiling."""
    [p.box((0, 0, -.08 - i * .16), (.03 if i % 2 else .09, .09 if i % 2 else .03, .18), "Iron", bev=.006) for i in range(18)]; n = 30; q = lambda a, r, z: V((cos(a) * r, sin(a) * r, z))
    for i in range(n): p.beam(q(i * 2 * pi / n, 1.0, -3.6), q((i + 1) * 2 * pi / n, 1.0, -3.6), .07, "Iron", .1)
    for i in range(6): a = i * pi / 3; p.beam(q(a, .04, -2.9), q(a, 1.0, -3.55), .035, "Iron"); c = q(a, 1.0, -3.55); p.lathe(c, [(.09, 0), (.09, .05), (.0, .05)], "OldBrass", 12); p.lathe(c + V((0, 0, .05)), [(.055, 0), (.075, .1), (.06, .22), (.0, .26)], "Lamp", 12)
@piece
def Contract_Board(p):
    """5 m notice board thick with pinned contracts. Wall at y = 0."""
    p.box((0, -.05, 1.75), (5, .08, 2.3), "Planks", shade=.55); [p.box((0, -.08, z), (5.2, .14, .14), "Planks", bev=.03) for z in (.58, 2.92)]; [p.box((q * 2.55, -.08, 1.75), (.14, .14, 2.4), "Planks", bev=.03) for q in (-1, 1)]; p.box((0, -.1, 3.3), (3.2, .08, .56), "Slate", shade=.35); p.text("CONTRACTS", (0, -.15, 3.3), .44)
    for i in range(70): r = p.rnd; x, z = r.uniform(-2.3, 2.3), r.uniform(.85, 2.65); w, h = r.uniform(.16, .3), r.uniform(.2, .38); p.box((x, -.097 - i * .0006, z), (w, .002, h), "Paper", (0, r.uniform(-9, 9), 0), .0005, shade=r.uniform(.6, 1.1)); p.box((x, -.12 - i * .0006, z + h * .42), (.02, .02, .02), "Cloth", bev=.004)
@piece
def Counter_Grille(p):
    """4 m paying-out counter with a barred window along the top."""
    p.box((0, 0, .52), (4, .6, 1.04), "Panel", bev=.02); p.box((0, -.02, 1.08), (4.1, .8, .08), "Planks", bev=.02); p.box((0, .1, 2.5), (4.1, .16, .16), "Planks", bev=.02); [p.box((x, .1, 1.8), (.12, .14, 1.4), "Planks", bev=.02) for x in (-1.98, -.66, .66, 1.98)]
    for i in range(33): x = -1.92 + i * .12; (p.tube([(x, .1, 1.12 if abs(abs(x) - 1.32) > .28 else 1.45), (x, .1, 2.45)], .009, "OldBrass", 6)) if abs(x) > .2 or 1 else None
    [p.box((x, .1, 1.45), (.62, .03, .03), "OldBrass", bev=.005) for x in (-1.32, 1.32)]
@piece
def Map_Table(p):
    """The survey table: a plan of the city below, pinned and marked."""
    p.box((0, 0, .86), (3.6, 1.9, .1), "Planks", bev=.02); [p.box((x, y, .42), (.16, .16, .84), "Planks", bev=.02) for x in (-1.6, 1.6) for y in (-.8, .8)]; p.box((0, 0, .3), (3.2, .1, .14), "Planks"); p.box((0, 0, .915), (3.1, 1.5, .004), "Paper", bev=.001); r = p.rnd
    for i in range(46): x, y = r.uniform(-1.3, 1.1), r.uniform(-.6, .6); p.box((x, y, .919), (r.uniform(.1, .5), .008, .002) if i % 2 else (.008, r.uniform(.1, .4), .002), "Panel", bev=.0004)
    for i in range(16): p.box((r.uniform(-1.3, 1.3), r.uniform(-.6, .6), .94), (.02, .02, .05), "Cloth" if i % 3 else "OldBrass", bev=.004)
    for x in (-1.45, 1.45): p.lathe((x, .55, .91), [(.05, 0), (.05, .04), (.02, .07), (.0, .1)], "OldBrass", 12)
    p.tube([(-1.2, -.82, .95), (.2, -.8, .95)], .04, "Paper", 10); p.beam((.6, -.7, .925), (1.2, -.45, .925), .03, "OldBrass", .008)
@piece
def Bench(p):
    """A slatted bench on two iron frames, 2.2 m. You sit looking along -Y."""
    for y in (-.15, -.01, .13): p.box((0, y, .46), (2.2, .125, .045), "Planks", bev=.012)
    for z, y in ((.68, .2), (.85, .225)): p.box((0, y, z), (2.2, .035, .13), "Planks", (-8, 0, 0), .012)
    for x in (-.9, 0, .9):
        p.beam((x, -.17, .43), (x, -.21, 0), .045, "Iron", .05); p.beam((x, .14, .43), (x, .24, 0), .045, "Iron", .05); p.beam((x, -.2, .425), (x, .18, .425), .04, "Iron", .04); p.beam((x, .17, .42), (x, .255, .93), .04, "Iron", .04); p.beam((x, -.19, .16), (x, .2, .16), .025, "Iron", .025)
# shop fittings
@piece
def Shelf_Goods(p):
    """2.4 m of stocked shelving, 2.3 m tall. Wall at y = 0."""
    p.box((0, -.02, 1.15), (2.4, .04, 2.3), "Planks", shade=.55); [p.box((x, -.2, 1.15), (.06, .4, 2.3), "Planks") for x in (-1.17, 0, 1.17)]
    for z in (.1, .6, 1.05, 1.5, 1.95): p.box((0, -.2, z), (2.4, .4, .04), "Planks"); jars(p, z + .02)
def jars(p, z):
    r = p.rnd; x = -1.08
    while x < 1.08:
        w = r.uniform(.05, .1); h = r.uniform(.14, .32)
        if abs(x) > .06:
            if r.random() < .7: p.lathe((x, -.2 + r.uniform(-.08, .06), z), [(w, 0), (w, h * .8), (w * .6, h * .9), (w * .65, h), (0, h)], ("Glass", "Glass", "OldBrass", "Canvas")[r.randint(0, 3)], 12)
            else: p.box((x, -.2, z + h * .4), (w * 1.8, .22, h * .8), ("Planks", "Panel", "Plate")[r.randint(0, 2)], bev=.008)
        x += w * 2 + r.uniform(.02, .07)
@piece
def Shelf_Rope(p):
    """Rope, lanterns and tackle on hooks, 3 m. Wall at y = 0."""
    p.box((0, -.03, 1.7), (3, .06, 1.9), "Planks", shade=.6); r = p.rnd
    for i in range(6):
        x = -1.25 + i * .5; p.beam((x, -.05, 2.4), (x, -.24, 2.44), .035, "Iron")
        if i % 3 != 2: [p.tube([(x + cos(a * pi / 12) * (.17 + k * .012), -.13 - k * .035, 2.08 + sin(a * pi / 12) * (.33 + k * .014)) for a in range(25)], .016, "Canvas", 6, cap=False) for k in range(4)]
        else: p.lathe((x, -.2, 1.86), [(.1, 0), (.11, .06), (.08, .08), (.08, .3), (.1, .32), (.04, .42), (0, .44)], "OldBrass", 14); p.tube([(x + cos(a * pi / 8) * .09, -.2, 2.3 + sin(a * pi / 8) * .13) for a in range(9)], .008, "Iron", 6)
    for i in range(5): x = -1.2 + i * .6; p.beam((x, -.1, .98), (x + .1, -.12, 1.62), .035, "Planks"); p.beam((x - .16, -.13, 1.6), (x + .3, -.13, 1.66), .05, "Bright", .03)
@piece
def Scales(p):
    """Assayer's beam scales, 1.1 m tall, for the counter."""
    p.box((0, 0, .04), (.6, .3, .08), "Panel", bev=.015); p.lathe((0, 0, .08), [(.05, 0), (.025, .05), (.02, .8), (.04, .84), (.0, .92)], "OldBrass", 14); p.beam((-.42, 0, .86), (.42, 0, .80), .025, "OldBrass")
    for q, z in ((-1, .86), (1, .80)): [p.beam((q * .42, 0, z), (q * .42 + cos(a) * .14, sin(a) * .14, z - .45), .005, "OldBrass", bev=.001) for a in (.3, 2.4, 4.5)]; p.lathe((q * .42, 0, z - .5), [(.03, 0), (.12, .02), (.16, .06), (.15, .06), (.0, .03)], "OldBrass", 18)
    p.box((-.42, 0, .42), (.12, .1, .08), "IchorRock", (0, 0, 20), .02, wob=.02); [p.lathe((.42 + (i - 1) * .06, 0, .36), [(.022, 0), (.022, .05), (.01, .07), (0, .07)], "OldBrass", 10) for i in range(3)]
@piece
def Ichor_Case(p):
    """Glass-fronted case of raw ichor samples, 2 m."""
    p.box((0, 0, .45), (2, .6, .9), "Panel", bev=.02); p.box((0, 0, 1.72), (2, .6, .06), "Planks", bev=.02); [p.box((x, y, 1.3), (.05, .05, .82), "OldBrass", bev=.01) for x in (-.96, .96) for y in (-.27, .27)]; p.face([(-.95, -.28, .9), (.95, -.28, .9), (.95, -.28, 1.7), (-.95, -.28, 1.7)], "Pane", 1); p.box((0, .28, 1.3), (1.95, .03, .8), "Panel")
    for z in (.92, 1.3): p.box((0, 0, z), (1.9, .5, .03), "Planks"); [p.box((-.75 + i * .3, p.rnd.uniform(-.1, .1), z + .1), [p.rnd.uniform(.1, .2) for _ in range(3)], "IchorRock", [p.rnd.uniform(0, 90) for _ in range(3)], .03, wob=.03) for i in range(6)]
@piece
def Sign_LastLight(p): board(p, 3.6, (("THE LAST LIGHT", .4), ("ALES \u00b7 BEDS \u00b7 NO CREDIT", .2)))
@piece
def Sign_Stores(p): board(p, 6.0, (("COMPANY STORES", .66),), "Slate")
@piece
def Sign_Yard(p): board(p, 3.0, (("GOODS YARD", .4), ("KEEP CLEAR OF THE LINE", .19)))
@piece
def Sign_Quartermaster(p): board(p, 3.6, (("QUARTERMASTER", .4),), "Panel")
# ---------------------------------------------------------------- The Minster and its close
def shifted(p, fn, dx=0, dy=0, dz=0):
    k = len(p.v); fn(); p.v[k:] = [q + V((dx, dy, dz)) for q in p.v[k:]]
def rose(p, c, R, y):
    """Clear glass in a round window, in a stone surround filling the arch it sits in."""
    n = 36; at = lambda k, q: (c[0] + cos(k * 2 * pi / n) * q, y, c[1] + sin(k * 2 * pi / n) * q); p.face([at(k, R) for k in range(n)], "Pane", 1., both=False, out=(c[0], y + 1, c[1]))
    def edge(k):
        """Out from the middle to the sides of the opening: 7 m wide, floor at 11, round-topped from 14.6."""
        a = k * 2 * pi / n; u, v = cos(a), sin(a); t = min([3.6 / abs(u)] if abs(u) > 1e-6 else [99], default=99); t = min(t, 4.05 / -v) if v < -1e-6 else t
        if v > 0: b = v * .4; t = min(t, -b + math.sqrt(b * b + 3.6 ** 2 - .16))
        return c[0] + u * t, c[1] + v * t
    for k in range(n):
        (xa, za), (xb, zb) = edge(k), edge(k + 1); a, b = at(k, R), at(k + 1, R)
        for q in (-.06, .06): p.face([(a[0], y + q, a[2]), (b[0], y + q, b[2]), (xb, y + q, zb), (xa, y + q, za)], "Stone", .6, both=False, out=((a[0] + xa) / 2, y - q * 9, (a[2] + za) / 2))
def loft(p):
    """The organ loft across the inside of the front, 12 m up, from one tower to the other."""
    p.box((0, 2.12, 11.88), (13.5, 2.7, .24), "Planks", bev=.01); p.box((0, 3.4, 11.72), (12.4, .3, .5), "Stone", bev=.03)
    for x in (-5, -2.5, 0, 2.5, 5): p.beam((x, .8, 10.4), (x, 3.3, 11.6), .2, "Planks", .22)
    [p.beam((-6.2, 3.42, 12 + h), (6.2, 3.42, 12 + h), .06, "Iron") for h in (.55, 1.0)]; [p.box((-6.1 + i * 12.2 / 30, 3.42, 12.5), (.035, .035, 1.0), "Iron", bev=.004) for i in range(31)]
    for q in (-1, 1): p.box((q * 6.2, .4, 16), (.6, .8, 12), "Stone", bev=.01)  # stops the slit between the front and the tower
def disc(p, c, R, y, front): p.face([(c[0] + cos(a * pi / 18) * R, y, c[1] + sin(a * pi / 18) * R) for a in range(36)], "Window", 1.1, out=(c[0], y + (1 if front else -1), c[1]))
@piece
def Minster_Front(p):
    """West front between the towers: great door below, rose window above. Same outline as Cathedral_Front, but real."""
    c, r = (0, 15.0), 3.4; was = p.clear; p.clear = True; p.wall(12, 7, (0, 3.2, 0, 3.6, True), "Stone", .8); p.wall(2, 4, None, "Stone", .8, z=7); [p.wall(1, 4, None, "Stone", .8, z=7, x=q * 5.5) for q in (-1, 1)]; [p.wall(2, 4, (0, 1.1, .6, 2.4, True), "Stone", .8, z=7, x=x) for x in (-4, -2, 2, 4)]; p.wall(12, 11, (0, 7, 0, 3.6, True), "Stone", .8, z=11); p.arch(0, 3.5, 14.6, .5, .2, 1.2, 23); p.arch(0, 1.6, 3.6, .5, .2, 1.2, 15)
    rose(p, c, r, .75); loft(p)
    for y in (.60, .90):
        for i in range(12):
            a = i * pi / 6; p.beam((cos(a) * .8, y, c[1] + sin(a) * .8), (cos(a) * r, y, c[1] + sin(a) * r), .13, "Stone"); g = a + pi / 12; m = (cos(g) * r * .8, c[1] + sin(g) * r * .8)
            for k in range(8): u = k * pi / 4; p.beam((m[0] + cos(u) * .5, y, m[1] + sin(u) * .5), (m[0] + cos(u + pi / 4) * .5, y, m[1] + sin(u + pi / 4) * .5), .1, "Stone")
        for R in (.8, 2.0, r): [p.beam((cos(k * pi / 16) * R, y, c[1] + sin(k * pi / 16) * R), (cos((k + 1) * pi / 16) * R, y, c[1] + sin((k + 1) * pi / 16) * R), .14 if R < 3 else .3, "Stone") for k in range(32)]
    shifted(p, lambda: (p.wall(5, 7, (0, 3.2, 0, 3.6, True), "Stone", 1.6), p.arch(0, 1.6, 3.6, .5, .3, .8, 15), p.face([(-2.7, -.05, 7), (2.7, -.05, 7), (0, -.05, 9.4)], "Stone", .9), [p.beam((q * 2.9, .4, 6.9), (0, .4, 9.5), .34, "Stone", 1.6) for q in (-1, 1)]), dy=-1.6)
    p.box((-1.45, 1.55, 2.0), (.12, 1.55, 3.9), "Planks", (0, 0, 6), .02); p.box((1.2, 1.9, .12), (1.5, 3.6, .12), "Planks", (4, 0, 14), .02); [p.box((-1.37, 1.55, z), (.03, 1.3, .12), "Iron") for z in (.8, 2.0, 3.2)]
    for i in range(5): x = -4 + i * 2; p.window(x, 1.1, 7.6, 9.4, True, back=.35, sill=False, lit=False) if x else None; p.arch(x, .55, 9.4, .18, .15, .3, 9) if x else None
    p.face([(-6, 0, 22), (6, 0, 22), (0, 0, 29)], "Stone"); p.face([(-6, .8, 22), (6, .8, 22), (0, .8, 29)], "Stone", .7); [p.beam((q * 6.2, .3, 21.8), (0, .3, 29.2), .5, "Stone", .9) for q in (-1, 1)]
    for q in (-1, 1):
        for i in range(3): x = q * (2 + i * 2); p.tube([(x, 0, 24.2 - i * 2.1), (x, 0, 26 - i * 2.1), (x, 0, 28.4 - i * 2.1)], [.3, .3, .02], "Stone", 6, smooth=False)
def tower_top(p, z0):
    X = 0
    for z, w, H in ((z0, 5 if z0 < 10 else 4.6, 19 - z0), (19, 4.2, 7)):
        p.box((X, 1.5, z + H / 2), (w, w, H), "Stone", bev=.1, shade=.95)
    for z, w, H in ((0, 5, 10), (10, 4.6, 9), (19, 4.2, 7)):
        (p.box((X, 1.5, z + H), (w + .5, w + .5, .4), "Stone", bev=.1) if z else None); [p.box((X + a * w / 2, 1.5 + b * w / 2, z + H / 2), (.7, .7, H), "Stone", bev=.08) for a in (-1, 1) for b in (-1, 1)]
        for a in (-.8, .8): (p.window(X + a, 1.0, z + 3, z + 6 if z < 19 else z + 5, True, back=1.5 - w / 2 - .06, sill=False, lit=z == 19)) if z else None
    p.tube([(X, 1.5, 26.2), (X, 1.5, 40)], [2.3, .05], "Slate", 8, smooth=False)
    for a in (-1, 1):
        for b in (-1, 1): p.tube([(X + a * 2, 1.5 + b * 2, 26), (X + a * 2, 1.5 + b * 2, 28), (X + a * 2, 1.5 + b * 2, 31.5)], [.38, .38, .03], "Stone", 6, smooth=False)
@piece
def Minster_TowerShut(p): p.box((0, 1.5, 5), (5, 5, 10), "Stone", bev=.1, shade=.95); p.box((0, 1.5, 10), (5.5, 5.5, .4), "Stone", bev=.1); tower_top(p, 10); [p.window(a, 1.0, 3, 6, True, back=-1.06, sill=False, lit=False) for a in (-.8, .8)]
@piece
def Minster_Tower(p): minster_tower(p, 1)
@piece
def Minster_TowerB(p): minster_tower(p, -1)  # the other hand, so both open on to the loft
def turned(p, fn, a, at=(0, 1.5, 0)):
    """What fn adds, turned a degrees about a point."""
    k = len(p.v); fn(); M = Matrix.Translation(at) @ Matrix.Rotation(math.radians(a), 4, "Z"); p.v[k:] = [M @ q for q in p.v[k:]]
def minster_tower(p, s):
    """Tower with a stair all the way up inside: the aisle floor, the gallery at 6 m, the loft behind the rose window at 12, and the belfry at 18,
    where you can shoot out on all four sides. Doors at the back; the loft is on the +X side (s = 1) or the -X side (s = -1)."""
    F, was = 18, p.clear; p.clear = True  # you can see in and out of everything here
    for z, h in ((0, 6), (6, 4)): shifted(p, lambda: p.wall(5, h, (1.3 * s, 1.3, 0, 1.7, True), "Stone", .5, z=z), dy=3.5)
    [p.box((q * 2.25, 1.25, 5), (.5, 4.5, 10), "Stone", bev=.005) for q in (-1, 1)]
    def pair(w, h, z, sill, top, d, ow=1.0):
        """A wall with two tall windows, its outside facing -Y."""
        for q in (-1, 1): p.wall(w / 2, h, (0, ow, sill, top, True), "Stone", d, z=z, x=q * w / 4)
    shifted(p, lambda: (pair(5, 10, 0, 3, 6, .5), [p.window(q * 1.25, 1.0, 3, 6, True, back=.3, sill=False, lit=False) for q in (-1, 1)]), dy=-1)
    # the middle stage: windows at the front, plain sides, a door to the loft on one side
    y0, w = -.8, 4.6; shifted(p, lambda: (pair(w, 8, 10, 3, 5.6, .3), [p.window(q * w / 4, 1.0, 3, 5.6, True, z=10, back=.2, sill=False, lit=False) for q in (-1, 1)]), dy=y0)
    turned(p, lambda: p.wall(w, 8, None, "Stone", .3, z=10), 180, (0, 3.8, 0))
    for q in (-1, 1):
        if q != s: p.box((q * 2.15, 1.5, 14), (.3, 4.0, 8), "Stone", bev=.005); continue
        for a, b, c, d in ((-.5, 2.5, 10, 18), (3.42, 3.5, 10, 18), (2.5, 3.42, 10, 12), (2.5, 3.42, 14.05, 18)): p.box((q * 2.15, (a + b) / 2, (c + d) / 2), (.3, b - a, d - c), "Stone", bev=.005)
    # the belfry: two openings a side, with one iron bar in each so that you can lean out and shoot but not fall out
    for a in range(4):
        def side():
            pair(4.6, 8, F, .85, 3.4, .3, 1.0)
            for q in (-1, 1): p.box((q * 1.15, .15, F + 2.35), (.05, .05, 3.05), "Iron", bev=.005); p.box((q * 1.15, -.02, F + .8), (1.2, .5, .12), "Stone", bev=.02); p.arch(q * 1.15, .5, F + 3.4, .18, .1, .2, 9)
        turned(p, lambda: shifted(p, side, dy=-2.3), a * 90)
    for z, w in ((10, 5), (F, 4.6), (26, 4.6)):  # string courses, open in the middle for the stair
        for q in (-1, 1): p.box((q * (w / 2 + .03), 1.5, z - .1), (.46, w + .5, .4), "Stone", bev=.08); p.box((0, 1.5 + q * (w / 2 + .03), z - .1), (w + .5, .46, .4), "Stone", bev=.08)
    p.box((0, 1.5, 26), (4.4, 4.4, .3), "Stone", bev=.01)
    for z, w, H in ((0, 5, 10), (10, 4.6, 8), (F, 4.6, 8)): [p.box((a * (w / 2 + .13), 1.5 + b * (w / 2 + .13), z + H / 2), (.6, .6, H), "Stone", bev=.08) for a in (-1, 1) for b in (-1, 1)]
    p.tube([(0, 1.5, 26.2), (0, 1.5, 40)], [2.4, .05], "Slate", 8, smooth=False)
    for a in (-1, 1):
        for b in (-1, 1): p.tube([(a * 2.2, 1.5 + b * 2.2, 26), (a * 2.2, 1.5 + b * 2.2, 28), (a * 2.2, 1.5 + b * 2.2, 31.5)], [.38, .38, .03], "Stone", 6, smooth=False)
    C = [(1.5 * s, 3.0), (1.5 * s, 0), (-1.5 * s, 0), (-1.5 * s, 3.0)]
    for f in range(F * 2 // 3):
        a, b = C[f % 4], C[(f + 1) % 4]; z = f * 1.5; d = ((b[0] - a[0]) / 3, (b[1] - a[1]) / 3)
        for i in range(8): t = .5 + (i + .5) * .25; p.box((a[0] + d[0] * t, a[1] + d[1] * t, z + (i + 1) * .1875 - .11), (.28 if d[0] else 1.0, .28 if d[1] else 1.0, .22), "Stone", bev=.015, shade=p.rnd.uniform(.8, 1))
        p.box((b[0], b[1], z + 1.39), (1.02, 1.02, .22), "Stone", bev=.015)
    p.box((0, 1.5, F / 2 - .1), (2.04, 2.04, F - .2), "Stone", bev=.03, shade=.8)  # the pillar the stair winds round: out to the steps, up to the belfry
    # belfry floor, with the well the stair comes up through along the back and round the corner
    X0, X1, Y0, Y1 = -2.0 * s, .98 * s, 1.0, 2.48; slab = lambda xa, xb, ya, yb: p.box(((xa + xb) / 2, (ya + yb) / 2, F - .1), (abs(xb - xa), yb - ya, .2), "Planks", bev=.005)
    slab(-2.0, 2.0, -.5, Y0); slab(-.98 * s, 2.0 * s, Y0, Y1)
    for (xa, ya), (xb, yb) in (((X0, Y0), (-.98 * s, Y0)), ((-.98 * s, Y0), (-.98 * s, Y1)), ((-.98 * s, Y1), (X1, Y1))):
        n = max(1, round(math.hypot(xb - xa, yb - ya) / .5)); [p.beam((xa, ya, F + h), (xb, yb, F + h), .05, "Iron") for h in (.55, 1.0)]; [p.box((xa + (xb - xa) * i / n, ya + (yb - ya) * i / n, F + .5), (.035, .035, 1.0), "Iron", bev=.004) for i in range(n + 1)]
    p.clear = was
def clustered(p, x, y, top):
    p.lathe((x, y, 0), [(.62, 0), (.62, .35), (.5, .5), (.42, .62), (.42, top - .7), (.5, top - .5), (.66, top - .2), (.66, top)], "Stone", 16)
@piece
def Minster_Bay(p): bay(p, False)
@piece
def Minster_BayBroken(p): bay(p, True)
def bay(p, broken):
    """8 m of nave wall with the aisle and gallery behind it. Front faces the nave; 22 m to the wall head."""
    p.clear = True
    p.wall(8, 6, (0, 5.2, 0, 2.6, True), "Stone", .8); p.arch(0, 2.6, 2.6, .42, .1, 1.0, 19); p.wall(8, 6, (0, 5.2, .95, 3.0, True), "Stone", .8, z=6); p.arch(0, 2.6, 3.0, .36, .1, 1.0, 19, z=6); p.wall(8, 10, (0, 2.6, 2.0, 6.0, True), "Stone", .8, z=12); p.window(0, 2.6, 2.0, 6.0, True, z=12, back=.5, cols=4, lit="smashed" if broken else False); p.arch(0, 1.3, 6.0, .3, .1, .4, 13, z=12)
    clustered(p, 4, -.05, 12.0); p.tube([(4, -.1, 12), (4, -.1, 20.5)], .26, "Stone", 12); p.lathe((4, -.1, 20.4), [(.26, 0), (.5, .5), (.55, .7), (.0, .7)], "Stone", 12)
    for x in (-.9, .9): p.tube([(x, .4, 6.95), (x, .4, 9.2)], .12, "Stone", 12); p.box((x, .4, 9.3), (.42, .5, .2), "Stone", bev=.03)
    for a, b in ((-2.6, -.9), (-.9, .9), (.9, 2.6)): m = (a + b) / 2; h = abs(b - a) / 2; [p.beam((m - h * cos(t * pi / 6), .4, 9.4 + h * sin(t * pi / 6)), (m - h * cos((t + 1) * pi / 6), .4, 9.4 + h * sin((t + 1) * pi / 6)), .16, "Stone", .3) for t in range(6)]
    p.box((0, -.05, 6.95), (8, 1.0, .16), "Stone", bev=.03) if not broken else [p.box((q * 3.0, -.05, 6.95), (2.0, 1.0, .16), "Stone", bev=.03) for q in (-1, 1)]; p.box((0, -.08, 11.85), (8, .3, .3), "Stone", bev=.04); p.box((0, -.08, 21.8), (8, .4, .4), "Stone", bev=.04)
    if broken:  # part of the gallery floor has gone; there is still a way past along the outer wall
        p.box((0, 4.15, 5.86), (8, 1.9, .28), "Stone", bev=.02); [p.box((q * 2.95, 2.0, 5.86), (2.1, 2.45, .28), "Stone", bev=.03, wob=.03) for q in (-1, 1)]
        for i in range(26): r = p.rnd; p.box((r.uniform(-1.9, 1.9), r.uniform(1.1, 3.4), r.uniform(.05, .35)), [r.uniform(.2, .7) for _ in range(3)], "Stone", [r.uniform(0, 90) for _ in range(3)], .03, wob=.03)
    else: p.box((0, 2.95, 5.86), (8, 4.35, .28), "Stone", bev=.02)
    for x in (4,):  # rib across the aisle
        for i in range(10): a, b = i * pi / 10, (i + 1) * pi / 10; p.beam((x, 2.9 - cos(a) * 2.1, 3.4 + sin(a) * 2.2), (x, 2.9 - cos(b) * 2.1, 3.4 + sin(b) * 2.2), .3, "Stone", .24)
    def outer():
        p.wall(8, 6, (0, 1.7, 1.5, 3.7, True), "Stone", .7); p.wall(8, 6.2, (0, 1.7, 1.3, 3.5, True), "Stone", .7, z=6)
        for z, a, b in ((0, 1.5, 3.7), (6, 1.3, 3.5)): p.window(0, 1.7, a, b, True, z=z, back=.35, cols=3, sill=False, lit=False if not broken else "smashed"); shifted(p, lambda: p.arch(0, .85, b, .26, .1, .3, 11, z=z), dy=0)
        p.box((4, 1.3, 5.4), (1.0, 1.7, 10.8), "Stone", bev=.04); p.box((4, 1.2, 11.2), (.8, 1.2, 1.4), "Stone", bev=.06); p.box((4, -.12, 3), (.4, .3, 6), "Stone", bev=.02); p.box((0, .8, .5), (8, .5, 1.0), "Stone", bev=.04)
    shifted(p, outer, dy=5.05); p.face([(-4, .6, 13.7), (4, .6, 13.7), (4, 6.1, 12.1), (-4, 6.1, 12.1)], "Slate", .8)
    for q in (-3, -1, 1, 3): p.beam((q, .8, 13.5), (q, 5.7, 12.1), .14, "Planks", .2)
@piece
def Minster_East(p):
    """The great east window. Front faces the nave."""
    p.clear = True
    p.wall(12, 22, (0, 7, 5.5, 14.5, True), "Stone", .8); p.window(0, 7, 5.5, 14.5, True, back=.4, cols=8); p.arch(0, 3.5, 14.5, .5, .15, .6, 23)
    for x in (-1.75, 0, 1.75): p.box((x, .3, 10.4), (.24, .34, 9.8), "Stone", bev=.04)
    for cx, cz, R in ((0, 15.6, 1.35), (-1.75, 13.6, .85), (1.75, 13.6, .85)): [p.beam((cx + cos(k * pi / 10) * R, .3, cz + sin(k * pi / 10) * R), (cx + cos((k + 1) * pi / 10) * R, .3, cz + sin((k + 1) * pi / 10) * R), .18, "Stone", .3) for k in range(20)]
    [p.box((q * 8.6, .4, 6.8), (5.4, .8, 13.6), "Stone", bev=.02, shade=.85) for q in (-1, 1)]; p.face([(-6, 0, 22), (6, 0, 22), (0, 0, 29)], "Stone"); p.box((0, -.1, 5.2), (12, .4, .3), "Stone", bev=.04)
@piece
def Minster_Floor(p):
    r = p.rnd
    for i in range(3):
        for j in range(4): p.box((-1.333 + i * 1.333, -1.5 + j + (0), -.06 + r.uniform(-.008, .008)), (1.32, .985, .16), "Stone", (r.uniform(-.5, .5), r.uniform(-.5, .5), 0), .012, shade=r.uniform(.6, .95))
@piece
def Minster_Truss(p):
    """Arched timber frame over the 12 m nave, along X. Origin at the wall head."""
    p.box((0, 0, 2.6), (7.6, .3, .36), "Planks", bev=.03); [p.beam((q * 6.1, 0, .1), (0, 0, 6.7), .34, "Planks", .4, bev=.03) for q in (-1, 1)]; p.box((0, 0, 4.6), (.3, .3, 4), "Planks", bev=.03)
    for q in (-1, 1): [p.beam((q * 5.9 * cos(i * pi / 16), 0, -2.2 + 4.7 * sin(i * pi / 16)), (q * 5.9 * cos((i + 1) * pi / 16), 0, -2.2 + 4.7 * sin((i + 1) * pi / 16)), .3, "Planks", .3, bev=.03) for i in range(8)]
@piece
def Minster_Roof(p):
    """8 m of nave roof along Y."""
    for q in (-1, 1): p.face([(q * 6.6, -4, -.3), (q * 6.6, 4, -.3), (0, 4, 7.0), (0, -4, 7.0)], "Slate", .8); [p.beam((q * (6.2 - t * 6.2), -4, .1 + t * 6.7), (q * (6.2 - t * 6.2), 4, .1 + t * 6.7), .16, "Planks") for t in (.2, .45, .7)]
@piece
def Minster_RoofBroken(p):
    """The bay that came down: ragged edges and bare rafters."""
    r = p.rnd
    for q in (-1, 1):
        for i in range(12):
            y = -4 + i * 8 / 12; t = r.uniform(.12, .55) if 1 < i < 10 else r.uniform(.6, .95); f = lambda t: (q * 6.6 * (1 - t), -.3 + 7.3 * t); a, b = f(0), f(t); p.face([(a[0], y, a[1]), (a[0], y + 8 / 12, a[1]), (b[0], y + 8 / 12, b[1] + r.uniform(-.2, .2)), (b[0], y, b[1])], "Slate", .8)
            if i % 2 == 0: c = f(min(1, t + r.uniform(.1, .5))); p.beam((a[0], y, a[1]), (c[0], y, c[1]), .14, "Planks")
@piece
def Minster_Steps(p):
    """12 m wide, climbs 5 m along +X over 10 m, with cheek walls."""
    for i in range(28): p.box((.18 + i * .3571, 0, 5 * (i + 1) / 28 - .3), (.42, 11.0, .6), "Stone", bev=.025, shade=p.rnd.uniform(.75, 1), wob=.006)
    for q in (-1, 1): [p.box((1 + i * 2, q * 6.0, (i + 1) * .5), (2.0, 1.1, (i + 1) * 1.0 + .3), "Stone", bev=.04) for i in range(5)]; [p.box((1 + i * 2, q * 6.0, (i + 1) * 1.0 + .22), (2.04, 1.3, .18), "Stone", bev=.04) for i in range(5)]
@piece
def Podium_Wall(p):
    """4 m of retaining wall, 5 m high, with a balustrade."""
    p.box((0, .4, 2.5), (4, .8, 5), "Stone", bev=.01, shade=.85); p.box((0, .3, 5.0), (4, 1.0, .2), "Stone", bev=.04); p.box((0, .3, .4), (4, 1.0, .8), "Stone", bev=.04); p.box((0, .4, 6.0), (4, .4, .16), "Stone", bev=.03); p.box((1.9, .4, 5.55), (.4, .46, 1.0), "Stone", bev=.03); [p.lathe((-1.7 + i * .42, .4, 5.1), [(.1, 0), (.07, .1), (.13, .35), (.06, .65), (.1, .84)], "Stone", 8) for i in range(9)]
@piece
def Quay_Wall(p): p.box((0, .5, -2.15), (4, 1.0, 4.3), "Stone", bev=.01, shade=.7); [p.box((-1.5 + i, .42, .04), (.985, 1.0, .2), "Stone", bev=.03, wob=.006) for i in range(4)]; p.tube([(1.2 + cos(a * pi / 8) * .16, -.05, -.6 + sin(a * pi / 8) * .16) for a in range(17)], .02, "Iron", 8, cap=False)
@piece
def Quay_Steps(p):
    """Way out of the canal: steps along the wall, 2.2 m down. Top at x = 0, going down along +X."""
    for i in range(12): p.box((.2 + i * .34, -.65, -.183 * (i + 1) - .5), (.36, 1.3, 1.0), "Stone", bev=.02, shade=.8, wob=.005)
@piece
def Canal_Bed(p): p.box((0, 0, -.1), (8.4, 4, .2), "Earth", bev=.01); [p.box((p.rnd.uniform(-3.5, 3.5), p.rnd.uniform(-1.7, 1.7), .04), [p.rnd.uniform(.15, .5) for _ in range(3)], "Stone", [p.rnd.uniform(0, 90) for _ in range(3)], .03) for _ in range(9)]
@piece
def Canal_Sill(p): p.box((0, .3, -.95), (8.4, .7, 1.96), "Stone", bev=.02, shade=.6)  # under the arch the river leaves by
@piece
def Canal_Ichor(p):
    """8 x 4 m of the black stuff. No collision in Unreal: you wade."""
    n = 8; h = lambda i, j: .05 * sin(i * 2 * pi / n) * cos(j * 2 * pi / 4)
    for i in range(n):
        for j in range(4): p.face([(-4 + i, -2 + j, h(i, j)), (-3 + i, -2 + j, h(i + 1, j)), (-3 + i, -1 + j, h(i + 1, j + 1)), (-4 + i, -1 + j, h(i, j + 1))], "RiverWater", .8, True, both=False)
@piece
def Cut_Bridge(p):
    """Stone bridge over the 8 m cut, along X, 6 m wide."""
    for q in (-1, 1):
        shifted(p, lambda: (p.wall(8, 2.5, (0, 6.4, 0, .1, False), "Stone", .4)), dy=q * 2.8 - .2, dz=-2.5) if 0 else None
        for i in range(13): a = pi * (i + .5) / 13; p.box((cos(a) * 3.9, q * 2.9, -2.3 + sin(a) * 1.75), (.92, .5, .5), "Stone", (0, 90 - math.degrees(a) if 0 else -math.degrees(math.atan2(1.75 * cos(a), -3.9 * sin(a))) + 180, 0), .03)
        p.box((0, q * 2.9, .5), (8.6, .4, 1.0), "Stone", bev=.03); p.box((0, q * 2.9, 1.06), (8.8, .56, .16), "Stone", bev=.04); [p.box((x, q * 2.9, .7), (.7, .7, 1.5), "Stone", bev=.05) for x in (-4.3, 4.3)]
    p.box((0, 0, -.16), (8.2, 5.9, .4), "Stone", bev=.01); [p.box((-3.6 + i * .8, -2.2 + j * .88, .05), (.78, .86, .06), "Cobble" if 0 else "Stone", bev=.02, shade=p.rnd.uniform(.7, 1), wob=.006) for i in range(10) for j in range(6)]
@piece
def Pend(p):
    """Arched way through a building: 4 m wide, 4 m tall, 3.4 m deep."""
    p.wall(4, 4, (0, 2.6, 0, 1.9, True), "Brick", 3.4); p.arch(0, 1.3, 1.9, .3, .06, .3, 13); shifted(p, lambda: p.arch(0, 1.3, 1.9, .3, .06, .3, 13), dy=3.2); p.box((0, 1.7, -.02), (2.8, 3.8, .1), "Stone", bev=.01)
@piece
def Barge(p):
    """Sunk ichor barge, 9 m, deck awash. Good for crossing."""
    S = [(-4.5, .5), (-3.6, 1.15), (3.4, 1.15), (4.5, .35)]
    for (a, u), (b, v) in zip(S, S[1:]):
        for q in (-1, 1): p.beam((a, q * u, -.3), (b, q * v, -.3), .1, "Planks", 1.0); p.beam((a, q * u, .24), (b, q * v, .24), .2, "Iron", .08)
    for i in range(15): x = -4.1 + i * .58; w = 1.05 if -3.6 < x < 3.4 else .6; (p.box((x, 0, .1), (.54, 2 * w, .06), "Planks", (p.rnd.uniform(-1, 1), p.rnd.uniform(-1, 1), 0), .01) if i not in (9,) else None)
    p.box((-2.8, 0, .9), (1.8, 1.5, 1.6), "Panel", bev=.02); p.box((-2.8, 0, 1.75), (2.0, 1.7, .1), "Planks", bev=.03); p.tube([(-2.8, .4, 1.8), (-2.8, .4, 2.5)], .09, "Iron", 10); [p.lathe((x, 0, .13), [(.42, 0), (.42, .8), (.3, 1.0), (0, 1.0)], "Plate", 18) for x in (2.2,)]
@piece
def Pew(p): p.box((0, 0, .46), (3.6, .42, .06), "Planks", bev=.015); p.box((0, .22, .72), (3.6, .06, .56), "Planks", (6, 0, 0), .012); [(p.box((x, .02, .5), (.08, .56, 1.0), "Panel", bev=.02), p.lathe((x, .02, 1.0), [(.06, 0), (.08, .06), (.05, .14), (0, .16)], "Planks", 8)) for x in (-1.8, 1.8)]
@piece
def Altar(p):
    """Three steps, the altar and its rail."""
    for i in range(3): p.box((0, i * .45, .09 + i * .18), (9.6 - i * .9, 6.4 - i * .9, .18), "Stone", bev=.02)
    p.box((0, 1.2, 1.05), (3.2, 1.1, 1.0), "Stone", bev=.03); p.box((0, 1.2, 1.6), (3.5, 1.3, .14), "Stone", bev=.03); p.face([(-1.76, .52, 1.68), (1.76, .52, 1.68), (1.76, .5, .9), (-1.76, .5, .75)], "Cloth", .7)
    for q in (-1, 1): p.lathe((q * 1.3, 1.2, 1.67), [(.12, 0), (.05, .08), (.03, .5), (.09, .55), (.09, .6), (0, .6)], "OldBrass", 12); p.lathe((q * 1.3, 1.2, 2.27), [(.05, 0), (.07, .1), (.05, .2), (0, .24)], "Lamp", 10)
@piece
def Bell_Fallen(p):
    """The great bell, on its side and cracked."""
    k = len(p.v); p.lathe((0, 0, 0), [(1.0, 0), (.95, .12), (.78, .5), (.62, 1.1), (.55, 1.45), (.4, 1.62), (0, 1.68)], "OldBrass", 32); p.lathe((0, 0, .02), [(.0, 1.3), (.3, 1.3), (.45, 1.05), (.6, .5), (.9, 0)][::-1], "OldBrass", 32, .5); [p.tube([(cos(a) * r, sin(a) * r, z) for a in [i * pi / 16 for i in range(33)]], .03, "OldBrass", 6, cap=False) for r, z in ((.86, .32), (.6, 1.25))]; p.box((0, 0, 1.8), (.5, .2, .4), "Iron", bev=.05)
    M = Matrix.Translation((0, 0, .82)) @ Matrix.Rotation(math.radians(78), 4, "X") @ Matrix.Rotation(.4, 4, "Z"); p.v[k:] = [M @ q for q in p.v[k:]]
    for i in range(16): p.box((p.rnd.uniform(-1.6, 1.6), p.rnd.uniform(-2.2, 1), .06), [p.rnd.uniform(.1, .5) for _ in range(3)], "Stone", [p.rnd.uniform(0, 90) for _ in range(3)], .02, wob=.02)
@piece
def Tomb(p): p.box((0, 0, .12), (1.3, 2.7, .24), "Stone", bev=.03); p.box((0, 0, .6), (1.0, 2.4, .8), "Stone", bev=.02, shade=.85); p.box((0, 0, 1.05), (1.2, 2.6, .14), "Stone", bev=.04); p.tube([(0, -1.0, 1.2), (0, -.4, 1.24), (0, .5, 1.26), (0, .75, 1.22)], [.16, .22, .26, .14], "Stone", 12); p.lathe((0, .92, 1.12), [(.14, 0), (.16, .12), (.08, .26), (0, .28)], "Stone", 12); [p.beam((q * .2, .5, 1.36), (0, .15, 1.5), .1, "Stone") for q in (-1, 1)]
@piece
def Gravestone_A(p): p.box((0, 0, .5), (.7, .14, 1.0), "Stone", (4, 0, 0), .03); p.tube([(0, -.04, 1.0), (0, .1, 1.0)], .35, "Stone", 18); p.box((0, .3, .02), (.9, 1.9, .1), "Earth", bev=.03)
@piece
def Gravestone_B(p): p.box((0, 0, .12), (.8, .5, .24), "Stone", bev=.04); p.box((0, 0, .8), (.2, .16, 1.3), "Stone", (0, 5, 0), .03); p.box((0, 0, 1.05), (.8, .16, .2), "Stone", (0, 5, 0), .03); p.box((0, .9, .02), (.9, 1.9, .1), "Earth", bev=.03)
@piece
def Gravestone_C(p): p.box((0, 0, .35), (.6, .16, .7), "Stone", (-14, 5, 0), .04, wob=.03); p.box((.3, -.5, .06), (.5, .4, .14), "Stone", (6, 0, 30), .04, wob=.03)
@piece
def Ichor_Stand(p):
    """Tall iron stand with three ichor lamps, 1.9 m."""
    [p.tube([(0, 0, .3), (cos(a) * .35, sin(a) * .35, 0)], .022, "Iron", 6) for a in (.3, 2.4, 4.5)]; p.tube([(0, 0, .25), (0, 0, 1.5)], .025, "Iron", 8); [p.tube([(0, 0, 1.35), (cos(a) * .24, sin(a) * .24, 1.5), (cos(a) * .26, sin(a) * .26, 1.62)], .014, "Iron", 6) for a in (0, 2.1, 4.2)]; [p.lathe((cos(a) * .26, sin(a) * .26, 1.6), [(.05, 0), (.065, .08), (.05, .2), (0, .24)], "Lamp", 10) for a in (0, 2.1, 4.2)]
@piece
def Growth_Minster(p):
    """What has the altar now: a trunk of it from the dais to the broken roof, reaching for every pier."""
    r = p.rnd
    for i in range(12): a = i * pi / 6; strand(p, (cos(a) * 2.6, sin(a) * 1.9, .1), (cos(a + 1.2) * .7, sin(a + 1.2) * .7, 7), .34, .3, 0, r, .5, .35, 3); strand(p, (cos(a + 1.2) * .7, sin(a + 1.2) * .7, 7), (cos(a + 2) * r.uniform(1, 3.2), sin(a + 2) * r.uniform(1, 3) - 3, r.uniform(17, 24)), .3, .1, 0, r, .5, .4, 5)
    for q in (-1, 1):
        for i in range(4): strand(p, (q * .5, -.3, 6 + i * 1.5), (q * 5.9, -4 - i * 3.4, 8 + i * 1.8), .24, .12, 1.1, r, .5, .3, 6)
        for i in range(3): strand(p, (q * 1.8, -1.2, .2), (q * r.uniform(3, 5.4), -5 - i * 2.4, .04), .26, .06, -.1, r, .6, .2, 3)
    for i in range(30): a, z = r.uniform(0, 2 * pi), r.uniform(.4, 7.5); d = 1.7 - z * .13; blob(p, (cos(a) * d, sin(a) * d * .8, z), r.uniform(.3, .7))
# ---------------------------------------------------------------- the cave: everything underground stands inside something alive
CAVE = dict(at=(26, 2), long=150., wide=86., tall=80., foot=-6.)
def cave_noise(x, y, z, size):
    """0 in the folds, up to about 1 on the swellings."""
    d = mathutils.noise.voronoi(V((x, y, z)) / size)[0]; return max(0., min(1., (d[1] - d[0]) * 1.5))
def cave_at(u, h, sink=0.):
    """A place on the cave's skin. u: round it, 0 to 1. h: 0 at the foot, 1 at the crown. sink: metres in towards the middle."""
    a, b = u * 2 * pi, h * pi / 2; e = lambda v, k: math.copysign(abs(v) ** k, v); c = e(cos(b), .62); (cx, cy) = CAVE["at"]
    q = V((cx + CAVE["long"] * c * e(cos(a), .8), cy + CAVE["wide"] * c * e(sin(a), .8), CAVE["foot"] + CAVE["tall"] * e(sin(b), .85))); m = (V((cx, cy, 22)) - q).normalized()
    return q + m * sink
def cave_skin(u, h):
    q = cave_at(u, h); big, small = cave_noise(*q, 30.), cave_noise(*q, 10.); f = mathutils.noise.fractal(q / 24, 1., 2., 3); return cave_at(u, h, 1.5 + 7.5 * smooth01(big) + 1.8 * smooth01(small) + 1.6 * f), big, small
def cave_sinew(q):
    """Long muscles that run up the walls and over the roof, and the finer folds between them. About 0 to 1 each."""
    N = mathutils.noise.noise; w = V((N(q / 19), N(q / 19 + V((9, 3, 5))), 0)) * 5; a = 1 - abs(N(V(((q.x + w.x) / 7.5, (q.y + w.y) / 7.5, q.z / 60)))) * 2.6; b = 1 - abs(N(V(((q.x + w.x) / 2.7, (q.y + w.y) / 2.7, q.z / 13)))) * 2.4; c = 1 - abs(N(q / 1.9 + w * .1)) * 2.2; return smooth01(a), smooth01(b), smooth01(c)
_ribcage = []
def cave_wall(at, way):
    """Where a line from inside the cave meets its skin."""
    if not _ribcage:
        from mathutils.bvhtree import BVHTree
        n, m = 200, 50; _ribcage.append(BVHTree.FromPolygons([cave_skin(i / n, j / m)[0] for j in range(m + 1) for i in range(n)], [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]))
    return _ribcage[0].ray_cast(V(at), V(way).normalized())[0]
def smooth01(t): t = max(0., min(1., t)); return t * t * (3 - 2 * t)
@piece
def Cave_Shell(p):
    """Walls and roof of the cave: one skin of swollen flesh, 300 m long, seen from inside."""
    n, m, W, H = 760, 190, 52, 10; g = {}
    for j in range(m + 1):
        for i in range(n):
            u, h = i / n, (j / m) ** .92; q, big, small = cave_skin(u, h); a, b, c = cave_sinew(q); k = 1 - smooth01((h - .93) / .07); a, b, c = a * k, b * k, c * k
            g[i, j] = q + (V((CAVE["at"][0], CAVE["at"][1], 22)) - q).normalized() * (3.2 * a + 1.1 * b * (.4 + .6 * a) + .3 * c), .10 + 1.15 * smooth01(big * 1.5) * (.40 + .60 * smooth01(small * 1.7)) * (.16 + .84 * a) * (.45 + .55 * b) * (1 - .86 * smooth01((q.z - 30) / 30))
    top = sum((g[i, m][0] for i in range(n)), V()) / n
    for j in range(m):
        for i in range(n):
            k = [(i, j), ((i + 1) % n, j), ((i + 1) % n, j + 1), (i, j + 1)]; uv = [((i + a) / n * W, (j + b) / m * H) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]; pts = [g[q][0] if q[1] < m else top for q in k]; sh = [g[q][1] for q in k]
            if j == m - 1: pts, uv, sh = pts[:3], uv[:3], sh[:3]
            t = (pts[1] - pts[0]).cross(pts[2] - pts[0]); c = sum(pts, V()) / len(pts)
            if t.dot(V((CAVE["at"][0], CAVE["at"][1], 22)) - c) < 0: pts, uv, sh = pts[::-1], uv[::-1], sh[::-1]
            if c.z > 30 and (max(abs(c.x + 82), abs(c.y + 8)) < 2.15 or any(max(abs(q.x + 82), abs(q.y + 8)) < 1.95 for q in pts)): continue  # inside the pit lift's shaft
            if c.x > 60 and c.z < -1.2 and abs(math.hypot(c.x - 26, c.y + 400) - 440) < 4.8 or 160 < c.x < 185 and -24 < c.y < -6 and c.z < 5 and ways_kit.within("Mourners", c): continue  # the railway tunnel (lowgate.py) and the Mourners' Way (ways.py) go through here
            p._add(pts, "CaveFlesh", sh, True, uv)
@piece
def Cave_Floor(p):
    """The ground outside the streets, running up into the walls. Left open where the pit and the river go down."""
    s = 3.; (cx, cy) = CAVE["at"]; rects = ((-91, -9, -18, 14), (-9, 46, -20, 20), (46, 141, -29, 38)); holes = ((-92, -58, -19, 15), (55, 65, -30, 34), (49.4, 52.6, 9.5, 18.6)); g = {}
    for i in range(-56, 57):
        for j in range(-34, 35):
            x, y = cx + i * s, cy + j * s; far = min(math.hypot(max(a - x, 0, x - b), max(c - y, 0, y - d)) for a, b, c, d in rects); k = smooth01(far / 26); big, small = cave_noise(x, y, 0, 17.), cave_noise(x, y, 5, 6.)
            g[i, j] = V((x, y, -.45 + k * (4.5 * smooth01(big) + 1.4 * smooth01(small)) + 5 * smooth01(far / 60))), .2 + .42 * smooth01(big * 1.6) * (.5 + .5 * smooth01(small * 1.7))
    for i in range(-56, 56):
        for j in range(-34, 34):
            x, y = cx + i * s, cy + j * s
            if any(x < b and x + s > a and y < d and y + s > c for a, b, c, d in holes) or abs(x + s / 2 - cx) > 152 or ((x - cx) / 158) ** 4 + ((y - cy) / 94) ** 4 > 1: continue
            k = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if 141 < x + s and x < 170 and y < -11 and y + s > -17:  # the Mourners' Way goes down through these: cut small, and left open inside it
                at = lambda a, b, o: (g[k[0]][o] * (1 - a) + g[k[1]][o] * a) * (1 - b) + (g[k[3]][o] * (1 - a) + g[k[2]][o] * a) * b
                for a in range(12):
                    for b in range(12):
                        c = [((a + e) / 12, (b + h) / 12) for e, h in ((0, 0), (1, 0), (1, 1), (0, 1))]; v = [at(*q, 0) for q in c]
                        if not ways_kit.within("Mourners", (v[0] + v[2]) / 2, .1): p._add(v, "CaveFlesh", [at(*q, 1) for q in c], True, [(q.x / 9, q.y / 9) for q in v])
                continue
            p._add([g[q][0] for q in k], "CaveFlesh", [g[q][1] for q in k], True, [(g[q][0].x / 9, g[q][0].y / 9) for q in k])
def curve(pts, step):
    """A smooth line through these points."""
    pts = [V(q) for q in pts]; e = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]; out = []
    for a, b, c, d in zip(e, e[1:], e[2:], e[3:]):
        k = max(1, int((c - b).length / step)); out += [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in (i / k for i in range(k))]
    return out + [pts[-1]]
def cord(p, pts, r, mat="CaveVein", n=14, lump=.25, step=.8):
    """A thick living rope through these points, swollen here and there."""
    out = curve(pts, step); ph = p.rnd.uniform(0, 90); r = r if isinstance(r, (list, tuple)) else [r] * len(pts); m = len(out) - 1
    def wide(t): t *= len(r) - 1; i = min(int(t), len(r) - 2); return r[i] + (r[i + 1] - r[i]) * smooth01(t - i)
    thick = [max(.03, wide(i / m) * (1 + lump * 2 * mathutils.noise.noise(V((i * step / 2.6, ph, 0))))) for i in range(m + 1)]; p.tube(out, thick, mat, n)
    if mat in ("CaveVein", "HeartFlesh") and max(thick) > .3 and len(out) > 6 and p.name in ("Cave_Trunks", "Heart_Great"):
        own = random.Random(repr(round(ph, 6))); side = []
        for i in range(len(out)): t = (out[min(i + 1, len(out) - 1)] - out[max(i - 1, 0)]).normalized(); u = t.cross(side[-1][1] if side else (V((0, 0, 1)) if abs(t.z) < .9 else V((1, 0, 0)))).normalized(); side.append((u, u.cross(t).normalized()))
        sicken(p, out, thick, lambda i, a: side[i][0] * cos(a) + side[i][1] * sin(a), own, (sum((b - a).length for a, b in zip(out, out[1:])) / max(1., max(thick) * 2)))
@piece
def Cave_Ribs(p):
    """Old ribs, sunk to different depths in the flesh. No two match, and none reaches all the way over."""
    N, r = mathutils.noise.noise, p.rnd; mid = V((CAVE["at"][0], CAVE["at"][1], 14))
    for k, x in enumerate((-101, -77, -58, -30, -9, 21, 44, 73, 92, 121, 143)):
        lean = r.uniform(-.16, .16)
        for side in (-1, 1):
            end = r.uniform(.50, .93) * pi / 2; line = []; ph = r.uniform(0, 90); big = r.uniform(.75, 1.25)
            for i in range(61):
                a = -.12 + (end + .12) * i / 60; o = V((x + (mid.x - x) * .10, mid.y, mid.z)); way = V((lean * a * side + .10 * N(V((a * 1.6, ph, 1))), side * cos(a), sin(a))); q = cave_wall(o, way)
                if q: line.append((q, -way.normalized()))
            if len(line) < 20: continue
            P_ = [q for q, _ in line]
            for _ in range(5): P_ = [P_[0]] + [(a + b * 2 + c) / 4 for a, b, c in zip(P_, P_[1:], P_[2:])] + [P_[-1]]
            pts, rad = [], []; m = len(P_) - 1
            for i, q in enumerate(P_):
                t = i / m; w = big * (2.2 * (1 - t) ** .7 + .35) * (1 + .22 * N(V((t * 7, ph, 5)))); pts.append(q + line[i][1] * w * (.55 + 1.5 * N(V((t * 3.4, ph, 9))) - .9 * t ** 4)); rad.append(w)
            fine = curve(pts, .8); mm = len(fine) - 1; ring = []; n = 22; run = 0
            for i, q in enumerate(fine):
                f = i / mm * m; j = min(int(f), m - 1); w = rad[j] + (rad[j + 1] - rad[j]) * (f - j); t = (fine[min(i + 1, mm)] - fine[max(i - 1, 0)]).normalized(); inn = line[j][1]; inn = (inn - t * inn.dot(t)).normalized(); u = t.cross(inn); run += (q - fine[i - 1]).length if i else 0
                if i == mm: w *= .15
                ring.append(([q + (u * cos(2 * pi * c / n) * 1.25 + inn * sin(2 * pi * c / n) * .8) * w * (1 + .16 * N(V((run / 2.2, c / n * 4 if c < n / 2 else (n - c) / n * 4, ph))) - .22 * max(0, sin(2 * pi * c / n)) ** 14) for c in range(n)], run))
            for i, ((A, ra), (B, rb)) in enumerate(zip(ring, ring[1:])):
                for c in range(n): d = (c + 1) % n; p.face([A[c], B[c], B[d], A[d]], "CaveBone", .8 + .2 * N(V((ra / 5, ph, 2))), True, [(c / n * 2, ra / 5), (c / n * 2, rb / 5), ((c + 1) / n * 2, rb / 5), ((c + 1) / n * 2, ra / 5)], out=(fine[i] + fine[i + 1]) / 2)
def tendrils(p, count, low, high, longest):
    r = p.rnd
    for i in range(count):
        a = cave_skin(r.random(), r.uniform(low, high))[0]; floor = 58 if 74 < a.x < 146 and abs(a.y - 5) < 30 else 38; L = min(r.uniform(5, longest), a.z - floor)
        if L < 3: continue
        for k in range(r.choice((1, 1, 2, 3))):
            o = V((r.uniform(-1.6, 1.6), r.uniform(-1.6, 1.6), 0)); w = r.uniform(.5, 1.5); l = L * r.uniform(.5, 1); cord(p, [a + V((0, 0, 3)) + o] + [a + o * (1 + j * .2) + V((r.uniform(-.7, .7), r.uniform(-.7, .7), -l * j / 5)) for j in range(1, 6)], [w * 2.2, w * .7, w * .35, w * .22, w * .4, .05], n=10)
@piece
def Cave_Veins(p):
    """Ropes of growth over the walls, and tendrils hanging from the roof. Fused into one mass."""
    r = p.rnd
    for i in range(44):
        u, h, q, d, w = r.random(), r.uniform(0, .08), [], r.uniform(-.007, .007), r.uniform(.9, 2.1)
        for k in range(r.randint(9, 17)): q.append(cave_skin(u, min(.97, h))[0]); u += d + r.uniform(-.006, .006); h += r.uniform(.03, .07)
        cord(p, q, [w, w * .7, w * .5, .2], n=12, lump=.35)
        for k in range(3): j = r.randrange(1, len(q) - 4); uu = r.uniform(-9, 9); cord(p, [q[j], q[j].lerp(q[j + 2], .5) + V((uu * .5, uu * .4, 0)), q[j + 2] + V((uu, uu * .7, 1)), q[j + 3] + V((uu * 1.4, uu, 2))], [w * .5, w * .32, .1], n=10)
    tendrils(p, 90, .42, .97, 24)
@piece
def Cave_Trunks(p):
    """Great fused columns from the floor to the roof, out behind the houses."""
    r = p.rnd
    for x, y in ((-6, 36), (22, 44), (40, -38), (6, -47), (-36, 40), (-54, -46), (-108, -10), (-22, -33), (60, 60), (101, 59), (70, -50), (113, -49), (160, 14), (131, 55), (-86, 42), (-88, -44)):
        lean = V((r.uniform(-9, 9), r.uniform(-6, 6), 0)); at = V((x, y, 0)); top = (cave_wall(at + lean + V((0, 0, 20)), (0, 0, 1)) or V((0, 0, 66))).z + 1; fat = r.uniform(.75, 1.25); ph = r.uniform(0, 6)
        for k in range(6):
            q, w = [], []
            for i in range(9): t = i / 8; a = ph + k * pi / 3 + t * 2.6; out = (3.6 * (1 - t) ** 3 + 1.0 + 5.5 * max(0, t - .55) ** 1.6 * 3) * fat * r.uniform(.8, 1.2); q.append(at + lean * smooth01(t) + V((cos(a) * out, sin(a) * out, -2 + (top + 2) * t))); w.append(fat * (1.5 * (1 - t) ** 2 + .62 + 1.7 * max(0, t - .5) ** 2 * 4) * r.uniform(.8, 1.2))
            cord(p, q, w, n=12)
            if k % 2: a = ph + k; cord(p, [q[1], at + V((cos(a) * 7, sin(a) * 7, 2.2)) * fat, at + V((cos(a) * 12, sin(a) * 12, -1.5)) * fat], [fat, .6, .3], n=10)
SACS = ("Cave_Sacs", "Heart_Sacs", "St_Sacs", "In_Sacs")  # their skins are models of their own, _Skins: Unreal draws what you can see through a slower way, so only the skins go that way
def sac(p, c, r, long=1.35):
    """One veined sac: a skin you can see into, and something soft and glowing inside it, dark where it grows out of the wall. No two hang alike: some are drawn out, some pinched in two, some have burst and gone dark."""
    N = mathutils.noise.noise; n, m = 28, 22; ph = p.rnd.uniform(0, 90); own = random.Random(repr(round(ph, 6))); g = {}; c = V(c); o = V((ph, 0, 0))
    kind = own.choices(("full", "long", "waist", "burst", "dry"), (5, 3, 2, 2, 2))[0]; turn = own.uniform(0, 2 * pi); flat = own.uniform(.68, 1.); tear = V((cos(turn * 3), sin(turn * 3), own.uniform(-.5, .2))).normalized()
    long *= {"full": own.uniform(.7, 1.05), "long": own.uniform(1.2, 1.6), "waist": own.uniform(1.15, 1.5), "burst": own.uniform(.7, 1.1), "dry": own.uniform(.8, 1.4)}[kind]; lean = V((cos(turn), sin(turn), 0)) * r * own.uniform(.05, .5); lit = {"burst": .30, "dry": .22}.get(kind, own.uniform(.55, 1.1)); wide = {"long": .72, "dry": .62}.get(kind, 1.)
    for j in range(m + 1):
        b = pi * j / m; z = cos(b)
        for i in range(n + 1):
            a = 2 * pi * (i % n) / n; d = V((cos(a) * sin(b), sin(a) * sin(b), z)); f = (1 + .5 * N(d * .9 + o) + .09 * N(d * 2.4 + o) + .02 * N(d * 6 + o)) * (1 - .20 * z); crease = max(0., 1 - abs(N(d * 1.1 + V((0, ph, 3)))) * 6)
            f *= (1 - .34 * smooth01(z)) * (1 - (.24 if kind == "dry" else .06) * crease); hole = smooth01((d.dot(tear) - .52 + .22 * N(d * 5 + o)) / .16) if kind == "burst" else 0.
            if kind == "waist": f *= 1 - .45 * math.exp(-((z - .15) / .2) ** 2)
            w = r * wide * f * (1 - .68 * hole); x, y = d.x * w, d.y * w * flat; q = c + V((x * cos(turn) - y * sin(turn), x * sin(turn) + y * cos(turn), d.z * w * long * (1.05 if z < 0 else .9) / wide)) + lean * ((1 - z) / 2) ** 2
            g[i, j] = q, max(.05, (.12 + .88 * smooth01(.62 - z * .62) * (.7 + .8 * N(d * 2 + V((0, 0, ph))))) * lit * (1 - .55 * crease) * (1 - .7 * hole)), (i / n * 2, j / m)
    for j in range(m if p.name not in SACS else 0):
        for i in range(n): k = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; k = k[:3] if j == 0 else k; k = [k[0], k[1], k[3]] if j == m - 1 else k; p.face([g[q][0] for q in k], "SacSkin", [.45 + .5 * min(1., g[q][1]) for q in k], True, [g[q][2] for q in k], out=c + lean * .25)
    if p.name.endswith("_Skins"): return
    if kind != "burst":  # what is inside: smaller, lumpier, sunk towards the bottom
        mid = c + lean * .25; size = {"dry": .42, "waist": .66}.get(kind, own.uniform(.62, .74)); I, J = list(range(n)), list(range(m + 1)); y = {}
        for j in J:
            for i in I + [n]: q, sh, uv = g[i, j]; d = (q - mid).normalized(); y[i, j] = mid + (q - mid) * size * (1 + .22 * N(d * 1.3 + o)) + V((0, 0, -.07 * r)), sh, uv
        for j, j2 in zip(J, J[1:]):
            for i, i2 in zip(I, I[1:] + [n]): k = [(i, j), (i, j2), (i2, j2), (i2, j)]; k = k[:3] if j == 0 else k; k = [k[0], k[1], k[3]] if j2 == m else k; p.face([y[q][0] for q in k], "SacCore", [y[q][1] for q in k], True, [y[q][2] for q in k], out=mid + V((0, 0, -.07 * r)))
    for k in range(own.randint(6, 11)):  # sinews over the top of it, letting go lower down
        i = own.uniform(0, n); a = own.uniform(-.35, .35); e = int(m * own.uniform(.35, .85)); q = []
        for j in range(1, e): x = i + a * j + 1.6 * N(V((j * .3, k, ph))); f = int(x) % n; at = g[f, j][0].lerp(g[f + 1, j][0], x - int(x)) if x > 0 else g[f, j][0]; q.append(c + lean * .25 + (at - c - lean * .25) * 1.015)
        w = r * own.uniform(.012, .034); p.tube([q[0] + V((0, 0, r * .25))] + q, [w * 1.8] + [w * (1.5 - 1.2 * j / len(q)) for j in range(len(q))], "Growth", 5)
    if own.random() < .5: q = g[own.randrange(n), m - 1][0]; w = r * own.uniform(.010, .022); l = r * own.uniform(.5, 2.2); p.tube([q + V((0, 0, w * 3)), q - V((0, 0, l * .15)), q - V((0, 0, l * .8)), q - V((0, 0, l * .93)), q - V((0, 0, l))], [w * 3, w, w * .6, w * 2.2, w * .4], "Slime", 5)
def sac_places():
    """Clutches of every size: one or two alone, great heaps, and trails that straggle off down the wall."""
    r = random.Random(77)
    for u, h in CAVE_SACS:
        many = r.choice((2, 3, 5, 8, 13, 21)); du, dh, big = r.uniform(.003, .012), r.uniform(.012, .05), r.uniform(.6, 1.25)
        for k in range(many + 2):
            away = k >= many; a = u + (r.gauss(0, du) if not away else r.choice((-1, 1)) * r.uniform(.012, .03)); b = h + (r.gauss(0, dh) if not away else r.uniform(-.09, .05)); s = max(.28, min(3.4, big * math.exp(r.gauss(-.15, .62)))) * (.6 if away else 1); q = cave_skin(a, max(.03, b))[0]; yield q + (V((*CAVE["at"], 22)) - q).normalized() * (1.6 + s * .35), s
@piece
def Cave_Sacs(p):
    """Clutches of glowing sacs in the folds of the walls."""
    for q, s in sac_places(): sac(p, q, s)
@piece
def Cave_Webs(p):
    """What holds the sacs: roots spread over the wall round each one, gripping its top."""
    r = p.rnd
    for q, s in sac_places():
        for k in range(4 if s > .8 else 2): a = r.uniform(0, 2 * pi); m = (V((*CAVE["at"], 22)) - q).normalized(); u = m.cross(V((0, 0, 1))).normalized(); w = m.cross(u); d = u * cos(a) + w * sin(a); cord(p, [q + m * s * .5 + d * s * .55 + V((0, 0, s * .9)), q + d * s * 1.15 + V((0, 0, s * .5)), q + d * s * 2.2 - m * 1.2, q + d * s * 3.4 - m * 2.6], [s * .12, s * .2, s * .3, s * .2], n=8, step=.4)
CAVE_SACS = [(.02, .13), (.055, .39), (.16, .17), (.19, .47), (.30, .28), (.335, .12), (.44, .35), (.475, .15), (.585, .24), (.60, .44), (.72, .16), (.80, .40), (.865, .21), (.97, .31)]
def pierce(p, at, r, low, square=False, fine=.22):
    """From here until the function it returns is called, faces near the upright line through `at` are cut small, and whatever lies within r of it above `low` is left out."""
    face = p.face; X, Y = at; size = (lambda x, y: max(abs(x - X), abs(y - Y))) if square else (lambda x, y: math.hypot(x - X, y - Y))
    def cut(pts, mat, shade=1., smooth=False, uv=None, out=None, both=None):
        q = [V(v) for v in pts]; x0, x1, y0, y1 = min(v.x for v in q), max(v.x for v in q), min(v.y for v in q), max(v.y for v in q)
        if len(q) > 4 or max(v.z for v in q) < low or x0 > X + r or x1 < X - r or y0 > Y + r or y1 < Y - r: return face(pts, mat, shade, smooth, uv, out=out, both=both)
        q = q if len(q) == 4 else [*q, q[2]]; sh = list(shade) if isinstance(shade, (list, tuple)) else [shade] * 4; sh = (sh + sh[-1:])[:4]; t = [V((*w, 0)) for w in uv] if uv else None; t = (t + t[-1:])[:4] if t else None
        n, m = (max(1, math.ceil(max((q[a] - q[b]).length, (q[c] - q[d]).length) / fine)) for a, b, c, d in ((0, 1, 3, 2), (0, 3, 1, 2))); mix = lambda w, a, b: (w[0] * (1 - a) + w[1] * a) * (1 - b) + (w[3] * (1 - a) + w[2] * a) * b
        for i in range(n):
            for j in range(m):
                c = [((i + u) / n, (j + v) / m) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]; g = [mix(q, *e) for e in c]; mid = sum(g, V()) / 4
                if size(mid.x, mid.y) < r and mid.z > low: continue
                face(g, mat, [mix(sh, *e) for e in c], smooth, [tuple(mix(t, *e))[:2] for e in c] if t else None, out=out, both=both)
    p.face = cut
    def done(): p.face = face
    return done
@piece
def Cave_Shaft(p):
    """The lift's brick shaft, from the roof of the pit hall up to the top of the cave, with growth climbing it. Origin on the lift's line at z = 0."""
    for i in range(4): M = Matrix.Rotation(i * pi / 2, 3, "Z"); p.face([M @ V(q) for q in ((-2.2, -2.2, 28), (2.2, -2.2, 28), (2.2, -2.2, 78), (-2.2, -2.2, 78))], "Brick", .7, out=(0, 0, 50), both=False); [p.box(M @ V((0, -2.2, z)), (4.9, .4, .5) if i % 2 == 0 else (.4, 4.9, .5), "Iron", bev=.03) for z in range(33, 74, 8)]
    for i in range(7): a = i * .9; cord(p, [(cos(a + k * .55) * (3.5 + (k > 6) * (k - 6) * 1.6), sin(a + k * .55) * (3.5 + (k > 6) * (k - 6) * 1.6), 76 - (9 - k) * r_) for k in range(10) for r_ in (4.6 + (i % 3) * .3,)][::-1], [.95, .25], n=8)
# ---------------------------------------------------------------- smoke, drips and ooze. Content/Python/cave_life.py has the numbers that move them
def life():
    sys.path.insert(0, HERE + "/../Content/Python"); import cave_life; return cave_life
def puffs(p, mat):
    """A handful of tiny squares. The material spreads each into a puff that faces you and moves it (cave_life.puff); which is which is in the whole part of its place on
    the picture. The two specks numbered -1 only say how much room it all takes up."""
    k = life().PUFFS[mat]; w = (k["WIDE"] / 2 + k["SIZE1"] * .65 + k["SWAY"]) / 100
    for i in range(k["MANY"]): x = i * .03; p._add([(x, 0, .3), (x + .02, 0, .3), (x + .02, 0, .32), (x, 0, .32)], mat, 1, False, [(i + .1, .1), (i + .9, .1), (i + .9, .9), (i + .1, .9)])
    for x, y, z in ((-w, -w, (k["LOW"] - k["SIZE1"] * .3) / 100), (w, w, (k["LOW"] + k["RISE"] + k["SIZE1"] * .6) / 100)): p._add([(x, y, z), (x + .01, y, z), (x + .01, y, z + .01), (x, y, z + .01)], mat, 1, False, [(-.9, .1), (-.1, .1), (-.1, .9), (-.9, .9)])
def puffed(n, at, size):
    """For previews: the same puffs where they would be at one moment, facing the camera."""
    CL = life(); mat = n.replace("_", ""); k = CL.PUFFS[mat]; ph = (at.x * .137 + at.y * .171) % 1; look = (V(_eye[1]) - V(_eye[0])).normalized(); u = look.cross(V((0, 0, 1))).normalized(); w = u.cross(look); vs, uv, col, pick = [], [], [], []
    for i in range(k["MANY"]):
        q, s, turn, t, a = CL.puff(mat, i, 40., ph); q = V(q)
        for x, y in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)): vs.append((q + u * ((x * cos(turn) - y * sin(turn)) * s) + w * ((x * sin(turn) + y * cos(turn)) * s * k["FLAT"])) / 100 * size); uv.append((x + .5, y + .5)); col.append((a, .35 * t, 0, 1)); pick.append((i % 3 == 0, i % 3 == 1, i % 3 == 2, 1))
    me = bpy.data.meshes.new(n); me.from_pydata(vs, [], [tuple(range(j, j + 4)) for j in range(0, len(vs), 4)]); me.materials.append(material(mat)); q = me.uv_layers.new(name="UVMap").data; c, d = (me.color_attributes.new(x, "FLOAT_COLOR", "CORNER").data for x in ("Col", "Pick"))
    for l in me.loops: i = l.vertex_index; q[l.index].uv = uv[i]; c[l.index].color = col[i]; d[l.index].color = pick[i]
    return me
@piece
def Fx_Plume(p): puffs(p, "FxPlume")
@piece
def Fx_Steam(p): puffs(p, "FxSteam")
@piece
def Fx_Mist(p): puffs(p, "FxMist")
@piece
def Fx_Ceiling(p):
    """Smoke and dark hanging under the roof of the cave, so you never see all of it."""
    (cx, cy) = CAVE["at"]; [p._add([(cx - 165, cy - 100, z), (cx + 165, cy - 100, z), (cx + 165, cy + 100, z), (cx - 165, cy + 100, z)], "FxCeiling", 1, False, [(0, 0), (1, 0), (1, 1), (0, 1)]) for z in (43, 51, 60)]
def speck(p, mat, at, w, h, i, yaw):
    """One speck. Its number is in the whole part of its place on the picture, which is how the material tells them apart."""
    c, s = cos(yaw) * w / 2, sin(yaw) * w / 2; x, y, z = at; p._add([(x - c, y - s, z - h / 2), (x + c, y + s, z - h / 2), (x + c, y + s, z + h / 2), (x - c, y - s, z + h / 2)], mat, 1, False, [(i + .3, .3), (i + .7, .3), (i + .7, .7), (i + .3, .7)])
@piece
def Fx_Ash(p):
    r = p.rnd
    for i in range(420): s = r.uniform(.010, .026); speck(p, "FxAsh", (r.uniform(-15, 15), r.uniform(-15, 15), 9), s, s * r.uniform(.6, 1.2), i, r.uniform(0, pi))
    speck(p, "FxAsh", (0, 0, -1), .001, .001, 0, 0)
@piece
def Fx_Ember(p):
    r = p.rnd
    for i in range(46): s = r.uniform(.008, .018); speck(p, "FxEmber", (r.gauss(0, 1.1), r.gauss(0, 1.1), .1), s, s, i, r.uniform(0, pi))
    speck(p, "FxEmber", (0, 0, 8), .001, .001, 0, 0)
@piece
def Fx_Burst(p):
    """What a bullet knocks out of a surface: specks that all start in one place. Content/Python/impacts.py throws them. The two at the end only say how much room it all takes up."""
    for i in range(40): speck(p, "FxBurst", (0, 0, 0), .004, .004, i, i * pi / 40)
    for s in (-1, 1): speck(p, "FxBurst", (2.2 * s, 2.2 * s, 2.5 * s), .004, .004, -1, 0)
@piece
def Fx_Drip40(p):
    """Heavy drops from the roof of the cave."""
    r = p.rnd
    for i in range(26): at = (r.uniform(-22, 22), r.uniform(-22, 22), 43); [speck(p, "FxDrip40", at, .07, .34, i, a) for a in (0, pi / 2)]
    speck(p, "FxDrip40", (0, 0, -1), .001, .001, 0, 0)
def standing():
    """Places to stand, from the sound map."""
    return [V(tuple(float(c) for c in q[1:4])) for q in (l.split("\t") for l in open(HERE + "/../Content/Data/underground_sound.tsv")) if q[0] == "n"]
_city = []
def city():
    """Everything solid underground, to pour things over."""
    if not _city:
        from mathutils.bvhtree import BVHTree
        import lantern_row as LR; vs, fs = [], []
        for n, x, y, z, a, s in LR.P:
            if n.startswith(("Fx_", "Ooze_", "Litter_", "Trace_", "Water", "Canal_Ichor", "Sewer_Water", "Sewer_Pool", "Works_Water", "Papers", "Cave_Shell", "Cave_Ribs", "Cave_Veins", "Cave_Sacs", "Cave_Webs", "Cobble_Back")): continue
            me = get(n); M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, "Z") @ Matrix.Scale(s, 4); b = len(vs); vs += [M @ v.co for v in me.vertices]; fs += [tuple(b + i for i in f.vertices) for f in me.polygons]
        _city.append(BVHTree.FromPolygons(vs, fs))
    return _city[0]
@piece
def Ooze_City(p):
    """Ichor creeping down the walls wherever people can go: each trickle is run down the real wall until it meets the ground or an edge."""
    r, T, spots = p.rnd, city(), standing(); made = 0; N = mathutils.noise.noise
    for _ in range(17000):
        if made >= 950: break
        s = r.choice(spots); a = r.uniform(0, 2 * pi); d = V((cos(a), sin(a), r.uniform(.05, 1.1))).normalized(); hit, nm, _, far = T.ray_cast(s + V((0, 0, 1.6)), d, 14)
        if hit is None or far < .8 or abs(nm.z) > .45: continue
        if nm.dot(d) > 0: nm = -nm
        out = V((nm.x, nm.y, 0)).normalized(); side = out.cross(V((0, 0, 1))); q, line, ph, end = hit, [hit], r.uniform(0, 99), r.uniform(1.0, 6.5)
        for i in range(int(end / .14)):
            w = q + out * .3 + side * .055 * N(V((i * .22, ph, 0))) - V((0, 0, .14)); h, hn, _, _ = T.ray_cast(w, -out, .62)
            if h is None or T.ray_cast(q + out * .3, V((0, 0, -1)), .16)[0]: break
            line.append(h); q = h
        if len(line) < 7: continue
        made += 1; m = len(line) - 1; hot = r.random() < .10; w = r.uniform(.012, .042) * (.6 if hot else 1); rad = [max(.004, w * (.35 + .65 * smooth01(i / 3)) * (1 + .45 * N(V((i * .5, ph, 3)))) * (1.7 if i == m - 1 else 1.0 if i < m else .3)) for i in range(m + 1)]
        p.tube(line, rad, "OozeHot" if hot else "OozeDark", 7, cap=False)
        for k in range(r.randint(0, 2)): j = r.randrange(0, max(1, m // 2)); o = side * r.choice((-1, 1)) * r.uniform(.06, .2); e = r.randrange(j + 3, m + 1) if j + 3 <= m else m; b = [v + o * smooth01((i + 1) / 4) for i, v in enumerate(line[j:e + 1])]; (p.tube(b, [max(.004, w * .5 * (1.6 if i == len(b) - 2 else 1)) for i in range(len(b))], "OozeHot" if hot else "OozeDark", 6, cap=False) if len(b) > 3 else None)
@piece
def Fx_Drips(p):
    """Drops from every kind of low roof: tunnels, arches, vaults."""
    r, T, spots = p.rnd, city(), standing(); made = 0
    for _ in range(37000):
        if made >= 350: break
        s = r.choice(spots) + V((r.uniform(-.6, .6), r.uniform(-.6, .6), 1.5)); hit = T.ray_cast(s, V((0, 0, 1)), 3.4)[0]
        if hit is None or hit.z - s.z < .7 or (s.z > -2 and r.random() < .75): continue
        made += 1; [speck(p, "FxDrip4", hit - V((0, 0, .03)), .018, .075, made, a) for a in (0, pi / 2)]
def pool(p, long=1., torn=.5):
    """A sticky puddle, 1.6 m or so across."""
    ph = p.rnd.uniform(0, 9); q = [V((cos(a) * w * long, sin(a) * w * .8, .012)) for a, w in ((i * pi / 14, .62 + torn * mathutils.noise.noise(V((cos(i * pi / 14) * 1.3, sin(i * pi / 14) * 1.3, ph)))) for i in range(28))]
    for a, b in zip(q, q[1:] + q[:1]): p._add([V((0, 0, .03)), a, b], "OozeDark", 1, True, [(c.x / 3, c.y / 3) for c in (V((0, 0, 0)), a, b)]); p._add([a, V((a.x * 1.05, a.y * 1.05, -.01)), V((b.x * 1.05, b.y * 1.05, -.01)), b], "OozeDark", .9, True, [(c.x / 3, c.y / 3) for c in (a, a, b, b)])
@piece
def Ooze_Pool(p): pool(p)
@piece
def Ooze_Pool_B(p): pool(p, 1.7, .75)
@piece
def Ooze_Pool_C(p): pool(p, .75, .9)
@piece
def Cave_Ooze(p):
    """Rivers of it running down the cave from the sacs, some still glowing."""
    r = p.rnd; starts = [(u + r.gauss(0, .008), h) for u, h in CAVE_SACS for _ in range(3)] + [(r.random(), r.uniform(.25, .75)) for _ in range(34)]
    for k, (u, h) in enumerate(starts):
        q = []; w = r.uniform(.22, .6)
        while h > .015 and len(q) < 60: a, *_x = cave_skin(u, h); s = cave_sinew(a); q.append(a + (V((*CAVE["at"], 22)) - a).normalized() * (3.2 * s[0] + 1.1 * s[1] * (.4 + .6 * s[0]) + .12)); h -= .011; u += .0016 * mathutils.noise.noise(V((h * 40, k, 0)))
        if len(q) > 5: cord(p, q, [w * .6, w, w, w * .7], "OozeHot" if k < len(CAVE_SACS) * 3 and k % 3 else "OozeDark", 10, .5, 1.2)
# ---------------------------------------------------------------- below: the sewer and the mine (undercity.py lays them out)
def vault_ring(r, spring, n=18): return [(-r, 0), (-r, spring)] + [(-r * cos(pi * i / n), spring + r * sin(pi * i / n)) for i in range(1, n)] + [(r, spring), (r, 0)]
def bore(p, A, half, low, high, split, shade=.8):
    """The inside of a length of tunnel along X. low and high: what it is lined with below and above the height split."""
    run = 0
    for (a, b), (c, d) in zip(A, A[1:]):
        w = math.hypot(c - a, d - b); m = low if max(b, d) <= split + .01 else high; T = MATS[m][0]; o = V((0, (a + c) * 5, 1.5 + ((b + d) / 2 - 1.5) * 9)); g = lambda z: shade * (.55 + .45 * smooth01(z / 1.6))
        for k in range(2): x0, x1 = -half + k * half, k * half; p.face([(x0, a, b), (x1, a, b), (x1, c, d), (x0, c, d)], m, [g(b), g(b), g(d), g(d)], True, [(x0 / T, run / T), (x1 / T, run / T), (x1 / T, (run + w) / T), (x0 / T, (run + w) / T)], out=o)
        run += w
@piece
def Sewer_Main(p):
    """4 m of the great sewer along X: 5.4 m wide, a ledge each side and a channel down the middle. Origin at the ledges."""
    bore(p, vault_ring(2.7, 1.3), 2, "MossStone", "Brick", 1.3)
    for q in (-1, 1):
        p.box((0, q * 1.8, -.3), (4, 1.8, .6), "MossStone", bev=.03, shade=.75); [p.box((-1.5 + i, q * .98, -.03), (.98, .24, .14), "Stone", bev=.03, wob=.008) for i in range(4)]
    p.box((0, 0, -.6), (4, 2.0, .2), "MossStone", bev=.01, shade=.35); [p.box((0, q * .8, -.44), (4, .36, .4), "MossStone", bev=.03, shade=.5) for q in (-1, 1)]  # and a step under the water, to get out by
    for i in range(15): a = pi * (i + .5) / 15; p.box((-1.75, cos(a) * 2.64, 1.3 + sin(a) * 2.64), (.42, .56, .22), "Stone", (math.degrees(a) - 90, 0, 0), .02, wob=.006)
    for q in (-1, 1): [p.box((-1.75, q * 2.64, .22 + i * .44), (.42, .22, .43), "Stone", bev=.02, wob=.006) for i in range(3)]
    p.tube([(-2, 2.42, 2.35), (2, 2.42, 2.35)], .10, "Plate", 12, cap=False); p.box((.6, 2.45, 2.35), (.1, .28, .28), "Iron"); p.tube([(.9, -2.72, 1.0), (.9, -2.5, 1.0)], .2, "Iron", 16); p.tube([(.9, -2.52, .96), (.92, -2.44, .7), (.95, -2.42, .02)], [.10, .07, .16], "Growth", 9)
@piece
def Sewer_Water(p): p.face([(-2, -.92, 0), (2, -.92, 0), (2, .92, 0), (-2, .92, 0)], "SewerWater", 1, False, [(-.5, 0), (.5, 0), (.5, .46), (-.5, .46)], both=False)
@piece
def Sewer_Pool(p): p.face([(-2.4, -2.4, 0), (2.4, -2.4, 0), (2.4, 2.4, 0), (-2.4, 2.4, 0)], "SewerWater", 1, False, [(0, 0), (1.2, 0), (1.2, 1.2), (0, 1.2)], both=False)
@piece
def Sewer_Pipe(p):
    """4 m of side tunnel along X, 2.6 m wide and as high."""
    bore(p, vault_ring(1.3, 1.3, 14), 2, "Brick", "Brick", 0, .7); p.box((0, 0, -.1), (4, 2.7, .2), "MossStone", bev=.01, shade=.55)
    for i in range(11): a = pi * (i + .5) / 11; p.box((-1.8, cos(a) * 1.3, 1.3 + sin(a) * 1.3), (.3, .36, .16), "Stone", (math.degrees(a) - 90, 0, 0), .015)
def vault(p, spring, top, wet):
    """One 6 m bay: floor, four quarter piers and a groined roof."""
    a, n = 3., 12; f = lambda t: math.sqrt(max(0., 1 - (t / a) ** 2)); h = lambda x, y: spring + (top - spring) * max(f(x), f(y)); g = [-a * cos(pi * i / n) for i in range(n + 1)]; T = MATS["Brick"][0]
    for i in range(n):
        for j in range(n):
            x0, x1, y0, y1 = g[i], g[i + 1], g[j], g[j + 1]; q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; along = abs((x0 + x1) / 2) < abs((y0 + y1) / 2)
            for t in ((0, 1, 2), (0, 2, 3)) if (i < n / 2) == (j < n / 2) else ((0, 1, 3), (1, 2, 3)):
                pts = [(*q[k], h(*q[k])) for k in t]; p.face(pts, "Brick", [.42 + .4 * (1 - (c[2] - spring) / (top - spring)) for c in pts], True, [((c[1], c[0] * 1.3) if along else (c[0], c[1] * 1.3)) and ((c[1] if along else c[0]) / T, (c[0] if along else c[1]) * 1.3 / T) for c in pts], out=(sum(c[0] for c in pts) / 3, sum(c[1] for c in pts) / 3, 99))
    for x in (-1, 1):
        for y in (-1, 1):
            c = lambda w: (x * (a - w / 2), y * (a - w / 2)); p.box((*c(.46), spring / 2), (.46, .46, spring), "MossStone", bev=.02, shade=.8); p.box((*c(.58), .2), (.58, .58, .4), "Stone", bev=.03); p.box((*c(.58), spring - .1), (.58, .58, .22), "Stone", bev=.03)
    for s in (-1, 1):
        for i in range(17):
            t = pi * (i + .5) / 17; u, z = cos(t) * a, spring + sin(t) * (top - spring); L = pi * a / 17 * 1.02; r = math.degrees(math.atan2((top - spring) * cos(t), a * sin(t))); p.box((u, s * (a - .14), z - .09), (L, .28, .24), "Stone", (0, r, 0), .02); p.box((s * (a - .14), u, z - .09), (.28, L, .24), "Stone", (-r, 0, 0), .02)
    if wet:
        for x, y, w, d in ((0, -2.7, 6, .6), (0, 2.7, 6, .6), (-2.7, 0, .6, 4.8), (2.7, 0, .6, 4.8)): p.box((x, y, -.3), (w, d, .6), "MossStone", bev=.03, shade=.75)
        p.box((0, 0, -.6), (4.9, 4.9, .2), "MossStone", bev=.01, shade=.35); [p.box(q, d, "MossStone", bev=.03, shade=.5) for s in (-1, 1) for q, d in (((0, s * 2.25, -.44), (4.86, .36, .4)), ((s * 2.25, 0, -.44), (.36, 4.14, .4)))]
    else: p.face([(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], "MossStone", .7, both=False); [p.box((p.rnd.uniform(-2.2, 2.2), p.rnd.uniform(-2.2, 2.2), .01), (p.rnd.uniform(.1, .25), .1, .06), "Brick", (0, 0, p.rnd.uniform(0, 180)), .008) for _ in range(6)]
def sewer_wall(p, h, hole):
    p.wall(6, h, hole, "Brick" if h < 6 else "MossStone", .6)
    if hole: p.arch(0, hole[1] / 2, hole[3], .4, .08, .45, 17 if hole[1] > 4 else 11); p.box((0, .3, -.3), (hole[1] + .1, .62, .6), "MossStone", bev=.01, shade=.7)
    if hole and hole[1] > 4: [p.box((q * 1.8, .2, .05), (.5, .3, .1), "Iron", bev=.02) for q in (-1, 1)]
MAIN_HOLE, PIPE_HOLE = (0, 5.3, 0, 1.3, True), (0, 2.54, 0, 1.3, True)
@piece
def Sewer_Vault(p): vault(p, 2.5, 4.7, False)
@piece
def Sewer_VaultWet(p): vault(p, 2.5, 4.7, True)
@piece
def Cistern_Vault(p): vault(p, 3.9, 6.4, False)
@piece
def Cistern_VaultWet(p): vault(p, 3.9, 6.4, True)
@piece
def Sewer_WallBlind(p): sewer_wall(p, 4.9, None)
@piece
def Sewer_WallMain(p): sewer_wall(p, 4.9, MAIN_HOLE)
@piece
def Sewer_WallPipe(p): sewer_wall(p, 4.9, PIPE_HOLE)
@piece
def Cistern_WallBlind(p): sewer_wall(p, 6.6, None)
@piece
def Cistern_WallMain(p): sewer_wall(p, 6.6, MAIN_HOLE)
@piece
def Cistern_WallPipe(p): sewer_wall(p, 6.6, PIPE_HOLE)
@piece
def Sewer_Stair(p):
    """Stone stair up from the sewer to the street: 8 m up over 12.8 m along +X, 2.6 m wide, roofed until it nears the top."""
    n, run, w = 40, .32, 1.3; [p.box(((i + .5) * run, 0, (i + 1) * .2 - .13), (run + .04, 2 * w, .26), "Stone", bev=.02, shade=p.rnd.uniform(.75, 1), wob=.004) for i in range(n)]
    end = 8.0; spring = lambda x: 2.5 + max(0, x - .6) * .625 + .22 * min(1, x / 1.6); T = MATS["Brick"][0]; m = 12; ring = [(-w * cos(pi * k / m), .45 * sin(pi * k / m)) for k in range(m + 1)]  # a low vault, then open to the sky between stone walls
    for i in range(16):
        x0, x1 = i * .8, (i + 1) * .8; z0, z1 = x0 * .625 - .3, x1 * .625 - .3; t0, t1 = (spring(x0), spring(x1)) if x1 <= end + .01 else (7.06, 7.06)
        for q in (-1, 1): p.face([(x0, q * w, z0), (x1, q * w, z1), (x1, q * w, t1), (x0, q * w, t0)], "Brick", .72, False, [(x0 / T, z0 / T), (x1 / T, z1 / T), (x1 / T, t1 / T), (x0 / T, t0 / T)], out=(x0, q * 99, 0))
        if x1 <= end + .01:
            for (a, h), (b, g) in zip(ring, ring[1:]): u, v = math.atan2(h * 2.9, -a) * w, math.atan2(g * 2.9, -b) * w; p.face([(x0, a, t0 + h), (x1, a, t1 + h), (x1, b, t1 + g), (x0, b, t0 + g)], "Brick", .6, True, [(x0 * 1.18 / T, u / T), (x1 * 1.18 / T, u / T), (x1 * 1.18 / T, v / T), (x0 * 1.18 / T, v / T)], out=(x0, 0, 99))
    s = spring(end)
    for (a, h), (b, g) in zip(ring, ring[1:]): p.face([(end + .01, a, s + h), (end + .01, b, s + g), (end + .01, b, 7.96), (end + .01, a, 7.96)], "Stone", .8, out=(-99, 0, s))
    for k in range(9): t = pi * (k + .5) / 9; p.box((end - .02, -cos(t) * (w + .02), s + sin(t) * .47), (.24, .44, .2), "Stone", (math.degrees(math.atan2(.45 * cos(t), w * sin(t))), 0, 0), .02, wob=.004)
    for q in (-1, 1): [p.box((end + .4 + i * .8, q * 1.29, 7.05), (.79, .14, .16), "Stone", bev=.02, wob=.003) for i in range(6)]; p.box((end - .02, q * 1.27, s - .16), (.3, .2, .3), "Stone", bev=.03)
    p.face([(12.8, -w, 7.4), (12.8, w, 7.4), (12.8, w, 7.98), (12.8, -w, 7.98)], "Stone", .8, out=(99, 0, 7.6))
    for q in (-1, 1): p.tube([(.9, q * 1.22, 1.5), (12.4, q * 1.22, 8.7)], .035, "Iron", 9); [p.beam((x, q * 1.3, x * .625 + .92), (x, q * 1.22, x * .625 + .95), .04, "Iron") for x in (1, 4, 7)]
@piece
def Sewer_Exit(p):
    """8 m square of paving with the sewer stair coming up through it, walled on three sides. The stair climbs towards +Y. Origin in the middle, at street level."""
    x0, x1, y0, y1 = -2.3, .3, -2.4, 2.4
    for a, b, c, d in ((-4, x0, -4, 4), (x1, 4, -4, 4), (x0, x1, -4, y0), (x0, x1, y1, 4)): p.face([(a, c, 0), (b, c, 0), (b, d, 0), (a, d, 0)], "Cobble", .85, both=False)
    for x in (x0 - .16, x1 + .16): p.box((x, 0, -.04), (.32, 5.1, 1.92), "Stone", bev=.03); p.box((x, 0, .98), (.44, 5.2, .14), "Stone", bev=.03); [p.box((x, y, .6), (.46, .46, 1.36), "Stone", bev=.04) for y in (-2.45, 2.45)]
    p.box((-1, y0 - .16, .28), (2.9, .32, 1.28), "Stone", bev=.03); p.box((-1, y0 - .16, .98), (3.0, .44, .14), "Stone", bev=.03); p.box((-1, y1 + .14, -.05), (2.6, .34, .16), "Stone", bev=.03)
    p.text("SEWERS", (-1, y0 - .36, .5), .34)
@piece
def Sewer_Pump(p):
    """A steam pump that has not run for years. 1.6 m wide, back to the wall."""
    p.box((0, 0, .15), (1.6, 1.4, .3), "Stone", bev=.03); p.lathe((0, .1, .3), [(.5, 0), (.5, .1), (.38, .14), (.38, 1.3), (.46, 1.34), (.46, 1.44), (.2, 1.6), (.12, 1.9), (.12, 2.3)], "Plate", 26); [p.box((cos(a) * .44, .1 + sin(a) * .44, .43), (.06, .06, .08), "Iron", bev=.01) for a in (i * pi / 5 for i in range(10))]
    p.tube([(-.36, .1, .8), (-.95, .1, .8), (-.95, .1, 2.6), (-.95, 1.2, 2.6)], .14, "Plate", 14); p.tube([(-.95, .1, 1.5), (-.95, .1, 1.62)], .21, "Iron", 16); p.tube([(-.95, -.12, 1.56), (-.95, -.3, 1.56)], .03, "Iron", 8); p.tube([(-.95 + cos(a) * .2, -.3, 1.56 + sin(a) * .2) for a in (i * pi / 8 for i in range(17))], .022, "Iron", 7)
    p.beam((0, .1, 2.3), (.62, -.1, 2.5), .1, "Iron", .14); p.beam((.62, -.1, 2.5), (.62, -.1, .3), .06, "Iron"); p.tube([(.1, -.36, 1.1), (.1, -.42, 1.1)], .12, "Gilt", 18)
@piece
def Sewer_Ladder(p):
    """An iron ladder up a shaft to a hatch: the way out by the service tunnel. Back to the wall, facing -Y."""
    for q in (-1, 1): p.box((q * .27, -.22, 2.3), (.07, .05, 4.6), "Iron", bev=.01); [p.box((q * .27, -.1, z), (.05, .24, .05), "Iron", bev=.005) for z in (.5, 1.7, 2.9, 4.1)]
    for i in range(15): p.tube([(-.27, -.22, .28 + i * .29), (.27, -.22, .28 + i * .29)], .018, "Iron", 8)
    p.box((0, -.62, 4.42), (1.3, 1.24, .16), "Stone", bev=.03); p.box((0, -.6, 4.32), (.96, .96, .08), "Plate", bev=.02); p.tube([(cos(a) * .2, -.6 + sin(a) * .2, 4.2) for a in (i * pi / 8 for i in range(17))], .025, "Iron", 7)
    p.box((.95, -.06, 1.75), (.62, .05, .42), "Iron", bev=.01); p.text("SERVICE", (.95, -.1, 1.84), .13); p.text("WAY OUT", (.95, -.1, 1.66), .13)
def mine_prop(p, broken):
    r = p.rnd
    for q in (-1, 1): p.beam((q * 1.38, 0, -.15), (q * 1.22, 0, 2.62), .24, "Planks", .24, bev=.03)
    if broken: p.beam((-1.5, 0, 2.74), (.35, .06, 2.6), .24, "Planks", .26, bev=.03); p.beam((1.5, 0, 2.74), (.7, -.1, 2.24), .24, "Planks", .26, bev=.03)
    else: p.beam((-1.62, 0, 2.74), (1.62, 0, 2.74), .26, "Planks", .28, bev=.03)
    for q in (-1, 1): p.beam((q * 1.24, 0, 2.05), (q * .72, 0, 2.62), .13, "Planks", .14, bev=.02); p.box((q * 1.24, -.14, 2.5), (.18, .02, .3), "Iron", bev=.005)
    for i in range(3 if broken else 5): x = -1.1 + i * .55 + r.uniform(-.08, .08); p.box((x, r.uniform(-.3, .3), 2.91), (.24, r.uniform(1.5, 2.3), .05), "Planks", (r.uniform(-2, 2), 0, r.uniform(-4, 4)), .01)
@piece
def Mine_Prop(p): mine_prop(p, False)
@piece
def Mine_PropBroken(p): mine_prop(p, True)
@piece
def Heart_Sacs(p):
    """Glowing sacs on the walls and floor round the great heart, and in its roots."""
    from mathutils.bvhtree import BVHTree
    r = p.rnd; rock = get("Mine_Rock"); rock = BVHTree.FromPolygons([v.co for v in rock.vertices], [tuple(f.vertices) for f in rock.polygons]); mid = V((-98, -50, -25))  # where undercity.py puts it
    for k in range(9):
        a = k * 2 * pi / 9 + r.uniform(-.55, .55); d = V((cos(a), sin(a), 0)); up = k % 3 != 0; at = d * (r.uniform(12.6, 13.6) if up else r.uniform(4.2, 5.4)) + V((0, 0, r.uniform(2.6, 5.5) if up else .4))
        if up: hit = rock.ray_cast(mid + V((0, 0, at.z)) + d * 6, d)[0]; at = hit - mid - d * .2 if hit else at
        for _ in range(r.choice((1, 2, 4, 6, 9))): s = min(1.25, .5 * math.exp(r.gauss(0, .55))); o = V((r.uniform(-1.2, 1.2), r.uniform(-1.2, 1.2), r.uniform(-.2, 1.1) if up else s * .3 - .3)); b = at + o; far = V((b.x, b.y, 0)).normalized(); hit = rock.ray_cast(mid + V((0, 0, b.z)) + far * 6, far)[0] if up else None; sac(p, hit - mid - far * s * .45 if hit else b, s)  # each one against the rock, wherever the rock is
@piece
def Heart_Great(p):
    """What the mine was following. 6 m across, hung between floor and roof on its own veins."""
    r = p.rnd; N = mathutils.noise.noise
    for x, y, z, w, l in ((0, 0, 7.0, 2.9, 1.15), (1.5, .5, 8.2, 2.0, 1.0), (-1.3, -.4, 5.6, 2.1, 1.2), (.4, -1.2, 5.0, 1.7, 1.1)):
        n = 26; p.tube([V((x, y, z - w * l * cos(pi * i / n))) for i in range(n + 1)], [max(.03, w * sin(pi * i / n)) for i in range(n + 1)], "HeartFlesh", 30)
    from mathutils.bvhtree import BVHTree
    rock = get("Mine_Rock"); rock = BVHTree.FromPolygons([v.co for v in rock.vertices], [tuple(f.vertices) for f in rock.polygons]); mid = V((-98, -50, -25))
    for k in range(11):
        a = k * 2 * pi / 11 + r.uniform(-.2, .2); d = V((cos(a), sin(a), 0)); u, v = d * r.uniform(3.4, 6) + V((0, 0, 12.4)), d * r.uniform(5, 8.5) + V((0, 0, 14.4)); hit = rock.ray_cast(mid + d * 2.6 + V((0, 0, 10.2)), u - d * 2.6 - V((0, 0, 10.2)))[0]; hit = hit - mid if hit else v
        if (hit - u).length < 1.5 or (hit - d * 2.6 - V((0, 0, 10.2))).length < (u - d * 2.6 - V((0, 0, 10.2))).length: u = (d * 2.6 + V((0, 0, 10.2))).lerp(hit, .6)
        cord(p, [d * 1.0 + V((0, 0, 8.4)), d * 2.6 + V((0, 0, 10.2)), u, hit + (hit - u).normalized() * .8], [.8, .5, .45, .9], "HeartFlesh", 14, step=.4)  # each one goes into the roof, wherever the roof is
    for k in range(9): a = k * 2 * pi / 9 + r.uniform(-.2, .2); d = V((cos(a), sin(a), 0)); cord(p, [d * .9 + V((0, 0, 4.2)), d * 1.4 + V((0, 0, 2.4)), d * 2.5 + V((0, 0, .8)), d * r.uniform(4, 5.6) + V((0, 0, .05)), d * r.uniform(6, 7.4) + V((0, 0, -.4))], [.7, .45, .4, .28, .12], "HeartFlesh", 14, step=.4)
    for k in range(26): a, b = r.uniform(0, 2 * pi), r.uniform(-.9, 1.1); q = [V((cos(a + t * .5) * cos(b - t * .5), sin(a + t * .5) * cos(b - t * .5), sin(b - t * .5) * 1.12)) * (2.86 + .1 * sin(t * 3)) + V((0, 0, 7.0)) for t in (i / 5 for i in range(6))]; cord(p, q, [.05, .16, .13, .04], "HeartFlesh", 8, step=.3)
    own = random.Random(5)
    for k in range(34):  # its veins stand out like ropes
        a, b, q = r.uniform(0, 2 * pi), r.uniform(-1.1, 1.2), []; w = r.uniform(.03, .085)
        for e in range(22): q.append(V((cos(a) * cos(b), sin(a) * cos(b), sin(b) * 1.12)) * 3.1 + V((0, 0, 7.0))); a += .12 * (.6 + N(V((e * .3, k, 1)))) * (1 if k % 2 else -1); b += .10 * N(V((e * .3, k, 9))) - .02
        p.fine.append(("reach", "BadVein", q, [w * (1.1 - .04 * e) * (1 + .5 * N(V((e * .5, k, 4)))) for e in range(22)]))
    for k in range(5): a, b = r.uniform(0, 2 * pi), r.uniform(-1.2, 1.1); boils(p, V((cos(a) * cos(b) * 3, sin(a) * cos(b) * 3, 7 + 3.3 * sin(b))), r.uniform(.3, .8), own)
    for k in range(26): a, d = r.uniform(0, 2 * pi), r.uniform(.3, 2.4); l = r.uniform(.4, 2.2); q = V((cos(a) * d, sin(a) * d, 4.6 + d * .35)); w = r.uniform(.008, .022); p.fine.append(("lie", "Slime", [q, q - V((0, 0, l * .15)), q - V((0, 0, l * .8)), q - V((0, 0, l * .94)), q - V((0, 0, l))], [w * 3, w, w * .6, w * 2.4, w * .4]))
    guts(p, (1.2, -2.4, .1), 1.3, .20, 5, own); guts(p, (-1.9, 1.2, .1), 1.0, .16, 4, own); guts(p, (0, -1.6, 4.4), 1.3, .15, 4, own, 1.7)
@piece
def Heart_Veins(p):
    """Veins from the great heart's roots, over the floor and up the walls of its chamber, forking as they go. They tighten after each beat."""
    from mathutils.bvhtree import BVHTree
    r = p.rnd; N = mathutils.noise.noise; rock = get("Mine_Rock"); rock = BVHTree.FromPolygons([v.co for v in rock.vertices], [tuple(f.vertices) for f in rock.polygons]); mid = V((-98, -50, -25))
    def on(a, out, up):
        """A place on the rock: along the floor while up is 0, then up the wall."""
        d = V((cos(a), sin(a), 0))
        if up <= 0:
            wall = rock.ray_cast(mid + V((0, 0, .8)), d)[3] or 14; h = rock.ray_cast(mid + d * min(out, wall - .1) + V((0, 0, 1.6)), V((0, 0, -1)))[0]; return h and h - mid
        h = rock.ray_cast(mid + V((0, 0, .5 + up)), d)[0]; return h and h - mid
    def run(a, out, up, w, n, far=0):
        q, ws, bend = [], [], r.uniform(-1, 1); ph = r.uniform(0, 90)
        for i in range(n):
            a += (.045 * bend + .10 * N(V((i * .22, ph, 0)))) * 5 / max(4, out); edge = rock.ray_cast(mid + V((0, 0, .8)), V((cos(a), sin(a), 0)))[3] or 14
            if out < edge - .3: out += .34
            else: up += .30
            at = on(a, out, up)
            if at is None or q and (at - q[-1]).length > 1.6: break
            q.append(at); ws.append(w * (1 - .8 * i / n) * (1 + .35 * N(V((i * .5, ph, 7)))))
            if far < 2 and i > 3 and r.random() < (.12, .09)[far]: run(a + r.choice((-1, 1)) * .05, out, up, ws[-1] * r.uniform(.45, .75), int((n - i) * r.uniform(.4, .9)) + 4, far + 1)
        if len(q) > 3: p.tube(q, ws, "BadVein" if w < .05 or r.random() < .3 else "Growth", 9 if w > .06 else 6)
    for k in range(22): run(k * 2 * pi / 22 + r.uniform(-.12, .12), r.uniform(4.2, 6.2), 0, r.choice((.05, .07, .09, .13, .17)), r.randint(26, 58))
def hew():
    """The mine: every chamber and tunnel in undercity.py as one skin of rock, seen from inside, with a floor you can walk on."""
    import undercity as U
    from mathutils.kdtree import KDTree
    N = mathutils.noise.noise; p = P("Mine_Rock"); floor = []
    for n, (r, q) in U.LINES.items():
        c = [V((x, y, z + r * .62)) for x, y, z in q]; mouth = lambda v: max([0] + [(w - r) * (1 - smooth01((math.hypot(v.x - m[0], v.y - m[1]) - .4) / 3.2)) for m, w in U.MOUTHS.items()])
        wide = [r + mouth(v) + .22 * N(v / 3) for v in c]; c = [v + V((0, 0, .3 * mouth(v))) for v in c]; p.tube([c[0] + (c[0] - c[1])] + c + [c[-1] + (c[-1] - c[-2])], [wide[0]] + wide + [wide[-1]], "CaveRock", 20); floor += [(V(v), v[2]) for v in q]
    for x, y, z, r, h in U.CAVES.values():
        n = 20
        for a, b, s in [(0, 0, 1)] + [(cos(k * 1.7 + x) * r * .45, sin(k * 1.7 + x) * r * .45, .62) for k in range(4)]: k = h * (1 if s == 1 else .8) / 1.35; p.tube([V((x + a, y + b, z + k * .35 - k * cos(pi * i / n))) for i in range(n + 1)], [max(.04, (r / .94) * s * sin(pi * i / n)) for i in range(n + 1)], "CaveRock", 36)
        floor += [(V((x + r * f * cos(a), y + r * f * sin(a), z)), z) for f in (0, .25, .5, .75, .95) for a in (i * pi / 9 for i in range(18))]
    me = p.mesh(); o = bpy.data.objects.new("x", me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = .30; s = o.modifiers.new("s", "SMOOTH"); s.factor = .5; s.iterations = 2
    bpy.context.view_layer.update(); new = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    T = KDTree(len(floor)); [T.insert(q, i) for i, (q, z) in enumerate(floor)]; T.balance(); out, normal = [], [v.normal.copy() for v in new.vertices]
    for v, nm in zip(new.vertices, normal):
        q = v.co.copy(); near = T.find_n(q, 6); w = [1 / (.15 + d) ** 2 for _, _, d in near]; z = sum(floor[i][1] * k for (_, i, _), k in zip(near, w)) / sum(w); up = smooth01((q.z - z) / 1.0)
        rough = .55 * N(q / 2.6) + .26 * abs(N(q / 1.1 + V((5, 0, 0)))) * 2 + .10 * N(q / .45) + .16 * sin(q.z * 3.2 + N(q / 3) * 4); hold = min([1.] + [smooth01((math.hypot(q.x - m[0], q.y - m[1]) - .5) / 2.5) for m in U.MOUTHS]); q2 = q + nm * (rough * .62 - .02) * up * hold
        if q.z < z + .02: q2 = V((q.x, q.y, z + .05 * N(q / .9) * hold))
        out.append((q2, z))
    b = P("Mine_Rock"); b.v = [q for q, _ in out]; faces = []
    for f in new.polygons:
        c = f.center
        if any(abs(c.x - x) < w and abs(c.y - y) < d and abs(c.z - z) < 8 for x, y, z, w, d in ((-85.6, -2, -8, 4.0, 5), (-67, 9.05, -8, 5, 4.0), (-45, -9.4, -8, 3, 4.0))): continue
        k = tuple(f.vertices)[::-1]; q = [b.v[i] for i in k]; mid = sum(q, V()) / len(q); z = out[k[0]][1]; raw = lambda w: smooth01((smooth01((-13 - w.z) / 7) * .72 + .75 * N(w / 5) + .25 * N(w / 1.7) - (.25 * smooth01((z + .6 - w.z) / .6)) - .34) / .56); mat, tile = "MineRock", 3.5  # raw: how much of it is flesh, which the material blends
        nm = (q[1] - q[0]).cross(q[2] - q[0]); ax = max(range(3), key=lambda i: abs(nm[i])); b.f.append(k); b.m.append(mat); b.sm.append(True); b.c.append([((.50 + .5 * smooth01(.5 + .9 * N(w / 1.6))) * (.62 + .38 * smooth01((w.z - z) / 1.2)), raw(w)) for w in q]); b.uv.append([((w.y, w.z) if ax == 0 else (w.x, w.z) if ax == 1 else (w.x, w.y)) for w in q]); b.uv[-1] = [(u / tile, v / tile) for u, v in b.uv[-1]]
    bpy.data.meshes.remove(new); once = {}
    for f in b.f: [once.__setitem__(frozenset(e), None if frozenset(e) in once else e) for e in zip(f, f[1:] + f[:1])]
    for x, y, z, way in ((-89.6, -2, -8, V((1, 0, 0))), (-67, 13.05, -8, V((0, -1, 0))), (-45, -13.4, -8, V((0, 1, 0)))):  # where it meets something built, the rock turns outwards behind the stonework, and the floor runs on under it
        for e in [e for e in once.values() if e and all(abs((b.v[i] - V((x, y, z))).dot(way)) < .8 and (b.v[i] - V((x, y, z))).length < 9 for i in e)]:
            q = [b.v[i].copy() for i in e]; low = max(v.z for v in q) < z + .3; o = V((x, y, z + 1.6)); far = []
            for v in q: t = v - o; t -= way * t.dot(way); far.append(v + way * 1.4 - V((0, 0, .05)) if low else v + t.normalized() * 2.6)
            f = [q[0], q[1], far[1], far[0]]; nm = (f[1] - f[0]).cross(f[2] - f[1]); f = f[::-1] if nm.dot(V((0, 0, 1)) if low else way) < 0 else f; b._add(f, "MineRock", [(.45, .0)] * 4, False, [(0, 0), (1, 0), (1, 1), (0, 1)])
    return b.mesh()
K["Mine_Rock"] = None  # made by hew()
for _n in ("Shopfront_Dark", "Shopdoor", "Shopdoor_Boarded", "Door_Boarded", "Door_Recessed", "Wall_ArchSmashed", "Wall_ArchBoarded", "Shopfront", "Shopdoor_Open", "Shopfront_Boarded", "Wall_ArchWindow", "Wall_ArchDark", "Wall_SashDark", "Wall_SashSmashed", "Wall_SashBoarded", "Wall_SashLit", "Door_Open"): K[_n + "_Clear"] = K[_n]
MELT = {"Growth_Facade": (.07, .5), "Growth_Root": (.06, .5), "Growth_Span": (.055, .5), "Growth_Root_B": (.06, .5), "Growth_Root_C": (.06, .5), "Growth_Root_D": (.06, .5), "Growth_Facade_B": (.07, .5), "Growth_Facade_C": (.07, .5), "Growth_Shaft": (.07, .5), "Growth_Minster": (.10, .45), "Cave_Veins": (.38, .33, 3.2), "Cave_Trunks": (.42, .4, 3.2), "Heart_Great": (.11, .5, 2.4), "Statue_Delver": (.035, .35)}
BOTH = {"Warehouse": "Brick", "Warehouse_Shut": "Brick", "Depot_Bay": "Ashlar", "Depot_Centre": "Ashlar", "Minster_Bay": "GreatStone", "Minster_BayBroken": "GreatStone", "Minster_Front": "GreatStone", "Minster_Tower": "GreatStone", "Minster_TowerB": "GreatStone", "Boiler": "Iron"}
def lined(p, n):
    """Big hollow pieces you can get inside or behind: every face of their main stuff gets a back."""
    for i in range(len(p.f)) if n in BOTH else ():
        if p.m[i] == BOTH[n]:
            q = [p.v[k] for k in p.f[i]]; d = (q[1] - q[0]).cross(q[2] - q[0])
            if d.length > 1e-9: d = d.normalized() * -.004; u, c = p.uv[i], p.c[i]; p._add([a + d for a in q][::-1], p.m[i], c[::-1] if isinstance(c, list) else c, p.sm[i], u[::-1] if u else u)
def shard(p, pts): p.face([(x / 100, y / 100, 0) for x, y in pts], "Pane", .9, both=True)  # what falls out of a broken window (Content/Python/panes.py), lying flat
for _n, _q in {"A": ((-9, -6), (10, -3), (-2, 11)), "B": ((-6, -4), (5, -7), (8, 5), (-3, 4)), "C": ((-14, -2), (12, -4), (3, 4))}.items():
    def _one(p, q=_q): shard(p, q)
    _one.__name__ = "Shard_" + _n; piece(_one)
import station_kit; station_kit.add(sys.modules[__name__])  # Lowgate Station and the Circle Line
import exchange_kit; exchange_kit.add(sys.modules[__name__])  # the Exchange
import terraces_kit; terraces_kit.add(sys.modules[__name__])  # and the Terraces
import infirmary_kit; infirmary_kit.add(sys.modules[__name__])  # and the Infirmary
import gardens_kit; gardens_kit.add(sys.modules[__name__])  # and the Gardens
import docks_kit; docks_kit.add(sys.modules[__name__])  # and the Docks
import gaol_kit; gaol_kit.add(sys.modules[__name__])  # and the Gaol
import theatre_kit; theatre_kit.add(sys.modules[__name__])  # and the Theatre
import ways_kit; ways_kit.add(sys.modules[__name__])  # and the ways between them that are not the railway
import blood_kit; blood_kit.add(sys.modules[__name__])  # and the Bloodmere, across the middle of them all
import far_kit; far_kit.add(sys.modules[__name__])  # what you see past the edge of the map
import exits_kit; exits_kit.add(sys.modules[__name__])  # and the ways out in the south
import perch_kit; perch_kit.add(sys.modules[__name__])  # and the high places to shoot from
import range_kit; range_kit.add(sys.modules[__name__])  # and the shooting gallery behind the gunsmith
import ornament_kit; ornament_kit.add(sys.modules[__name__])  # the trimmings the fronts of the houses wear
import damage_kit; damage_kit.add(sys.modules[__name__])  # brickwork that has come away
import blight_kit; blight_kit.add(sys.modules[__name__])  # the corruption, eating what it can reach
import scraps_kit; scraps_kit.add(sys.modules[__name__])  # loose paper, every sheet its own
import litter_kit; litter_kit.add(sys.modules[__name__])  # what lies about underfoot, everywhere
import remains_kit, traces_kit; traces_kit.add(sys.modules[__name__])  # what the people left on the walls, the furniture and the floor
import fittings_kit; fittings_kit.add(sys.modules[__name__])  # skirtings, cornices, doorframes and pipes, and what breaks up a bare wall
import places_kit; places_kit.add(sys.modules[__name__])  # what each district has of its own, and what stands in its open floors
import stir_kit; stir_kit.add(sys.modules[__name__])  # and what moves by itself: moths, drops, steam
def _skins(n):
    def one(p): p.rnd = random.Random(n); K[n](p)
    one.__name__ = n + "_Skins"; piece(one)
for _n in SACS: _skins(_n)
_cache = {}
def get(n):
    if n == "Mine_Rock" and n not in _cache: _cache[n] = hew()
    if n.startswith("Blight_") and n not in _cache: _cache[n] = (blight_kit.organ if n in blight_kit.ORGANS else blight_kit.wound)(sys.modules[__name__], n)
    if n not in _cache: p = P(n); K[n](p); lined(p, n); me = p.mesh(); _cache[n] = melt(me, *MELT[n], mat="Gunmetal" if n.startswith("Statue") else "CaveVein" if n.startswith("Cave") else "HeartFlesh" if n == "Heart_Great" else "Growth", ropes=() if n == "Statue_Delver" else p.ropes, fine=p.fine, smooth=3 if n.startswith(("Growth", "St_Growth")) else 7) if n in MELT else me
    return _cache[n]

# ---------------------------------------------------------------- assemble, export, render
_preview, _eye = [], []  # not empty while a picture is being made
def falling(n):
    """For previews: falling things, stopped at one moment, as the material would have them."""
    if n not in ("Fx_Ash", "Fx_Ember", "Fx_Drips", "Fx_Drip40"): return get(n)
    if n + "!" in _cache: return _cache[n + "!"]
    import cave_life as CL; me = get(n).copy(); high, _, part, _, drop = CL.FALLS[me.materials[0].name[2:]]; uv = me.uv_layers.active.data
    for f in me.polygons:
        t = (math.floor(uv[f.loop_indices[0]].uv[0]) * .6180339 + .31) % 1; s = min(1, t / part)
        for i in f.vertices: me.vertices[i].co.z -= high / 100 * (s * s if drop else s)
    _cache[n + "!"] = me; return me
def place(n, x, y, z, yaw, s, col):
    if n == "Water":
        me = bpy.data.meshes.get("Water") or bpy.data.meshes.new("Water")
        if not me.vertices: me.from_pydata([(-40, -9, 0), (40, -9, 0), (40, 9, 0), (-40, 9, 0)], [], [(0, 1, 2, 3)]); me.materials.append(material("Water"))
    elif n == "Cobble_Back":
        me = bpy.data.meshes.get("Back") or bpy.data.meshes.new("Back")
        if not me.vertices: me.from_pydata([(-4, -3, 0), (4, -3, 0), (4, 2, 0), (-4, 2, 0), (-4, -2, 0), (4, -2, 0), (4, -2, 8), (-4, -2, 8)], [], [(0, 1, 2, 3), (4, 5, 6, 7)]); me.materials.append(material("Stone")); me.uv_layers.new(name="UVMap"); [setattr(me.uv_layers[0].data[i], "uv", (me.vertices[l.vertex_index].co.x / 2, (me.vertices[l.vertex_index].co.y + me.vertices[l.vertex_index].co.z) / 2)) for i, l in enumerate(me.loops)]; c = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER"); [setattr(d, "color", (.5, .5, .5, 1)) for d in c.data]
    else: me = falling(n) if _preview else get(n)
    if _eye and n in ("Fx_Plume", "Fx_Steam", "Fx_Mist"): me = puffed(n, V((x, y, z)), s); yaw, s = 0, 1
    o = bpy.data.objects.new(n, me); col.objects.link(o); o.location = (x, y, z); o.rotation_euler = (0, 0, math.radians(yaw)); o.scale = (s,) * 3; a = math.radians(yaw); o["shift"] = (x * cos(a) + y * sin(a) + .37 * (y * cos(a) - x * sin(a)), z, 0.); o["shift_y"] = (y * cos(a) - x * sin(a) - .37 * (x * cos(a) + y * sin(a)), z, 0.); o["shift_f"] = (x * cos(a) + y * sin(a), y * cos(a) - x * sin(a), 0.); return o
def scene(): bpy.ops.wm.read_factory_settings(use_empty=True); _cache.clear(); return bpy.context.scene
def setup(sc, w, h, spp):
    sc.render.engine = "CYCLES"; c = sc.cycles; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .04; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.transparent_max_bounces = 32; c.max_bounces = 6; c.transparent_max_bounces = 12; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 30; c.caustics_reflective = c.caustics_refractive = False
    sc.render.resolution_x, sc.render.resolution_y = w, h; sc.view_settings.view_transform = "Raw"; sc.render.use_persistent_data = True
    wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; bg = next(n for n in wd.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.005, .007, .0085, 1); bg.inputs[1].default_value = 1
    sc.render.image_settings.media_type = "MULTI_LAYER_IMAGE"; sc.render.image_settings.file_format = "OPEN_EXR_MULTILAYER"; bpy.context.view_layer.use_pass_z = True
def camera(sc, at, to, lens):
    cd = bpy.data.cameras.new("c"); cd.lens = lens; cd.clip_end = 400; o = bpy.data.objects.new("c", cd); sc.collection.objects.link(o); o.location = at; o.rotation_euler = (V(to) - V(at)).to_track_quat("-Z", "Y").to_euler(); sc.camera = o; bpy.context.view_layer.update(); return o
HAZE = (.0085, .0095, .0095)
def graded(c, place):
    """What build_lantern_row.py asks of Unreal for a district's picture (lamps.py), near enough: tints for the dark and the bright parts, then colourfulness and contrast round mid grey."""
    import numpy as np, lamps as LA
    g = LA.grade(place); lum = (c @ np.array((.2126, .7152, .0722), np.float32))[..., None]; step = lambda a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((lum - a) / (b - a), 0, 1))
    c = np.maximum(lum + (c - lum) * g["color_saturation"][3], 0); c = .18 * (c / .18) ** g["color_contrast"][3]; dark, bright = 1 - step(0, .09), step(.5, 1.)
    return c * (dark * np.array(g["color_gain_shadows"][:3]) + bright * np.array(g["color_gain_highlights"][:3]) + (1 - dark - bright)).astype(np.float32)
def grade(exr, out, cam, lights, fog=True, exposure=1., place=None):
    """Fog, lamp halos, bloom and grade. Unreal does these with height fog, bloom and a post-process volume."""
    import numpy as np, cv2, OpenEXR
    with OpenEXR.File(exr) as f:
        ch = {}
        for part in f.parts:
            for k, c in part.channels.items():
                a = c.pixels; pre = k.rsplit(".", 1)[0]
                if a.ndim == 3: ch[k] = a[..., :3]
                else: ch.setdefault(pre, {})[k.rsplit(".", 1)[1]] = a
    key = lambda s: next(v for k, v in ch.items() if s in k)
    c = key("Combined"); c = np.dstack([c["R"], c["G"], c["B"]]) if isinstance(c, dict) else c; z = key("Depth"); z = (next(iter(z.values())) if isinstance(z, dict) else z).astype(np.float32); z = z[..., 0] if z.ndim == 3 else z
    c = np.nan_to_num(c).astype(np.float32); H, Wd = z.shape; z = np.minimum(z, 160)
    if fog:
        rg = np.random.default_rng(3); n = sum(cv2.resize(rg.random((3 * 2 ** i, 5 * 2 ** i)).astype(np.float32), (Wd, H), interpolation=cv2.INTER_CUBIC) * .55 ** i for i in range(6)); n = (n - n.min()) / np.ptp(n)
        yy = np.linspace(1, 0, H, dtype=np.float32)[:, None]; T = np.exp(-z / 95 * (.65 + .8 * n)); c = c * T[..., None] + np.array(HAZE, np.float32) * (1 - T[..., None]) * (.6 + 1.1 * n[..., None])
        M = cam.matrix_world.inverted(); sx = .5 * Wd / math.tan(cam.data.angle_x / 2); X, Y = np.meshgrid(np.arange(Wd) - Wd / 2, np.arange(H) - H / 2)
        for (x, y, zz, col, w, r, kind) in lights:
            if kind in ("Ambient", "Moon", "Cave"): continue
            q = M @ V((x, y, zz)); d = -q.z
            if d < 1.2: continue
            u, v = q.x / d * sx, -q.y / d * sx; rr = np.sqrt((X - u) ** 2 + (Y - v) ** 2) * d / sx; vis = np.clip((z - d) / 2.5 + 1, 0, 1); a = w ** .72 * .00062 * np.exp(-d / 75) * (.55 + .9 * n) / (.10 + rr ** 1.55); a = np.minimum(a, .45) * vis * (.35 if kind == "Window" else 1 if place is None else .8 if kind == "Lamp" else .55 if kind == "Inside" else 1); c += a[..., None] * np.array(col, np.float32)
    s = Wd / 1280; b = np.maximum(c - .8, 0); b = np.minimum(b, 12) * (1 if place is None else .63); c = c + .10 * cv2.GaussianBlur(b, (0, 0), 4 * s) + .10 * cv2.GaussianBlur(b, (0, 0), 16 * s) + .07 * cv2.GaussianBlur(b, (0, 0), 55 * s)
    X, Y = np.meshgrid(np.linspace(-1, 1, Wd), np.linspace(-1, 1, H)); c = c if place is None else graded(c, place); c = c * (1 - (.28 if place is None else .16) * (X * X * .8 + Y * Y * .7))[..., None] * exposure
    c = np.clip(c * (2.51 * c + .03) / (c * (2.43 * c + .59) + .14), 0, 1); c = np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, 1) ** (1 / 2.4) - .055); c += np.random.default_rng(1).normal(0, .008, c.shape)
    cv2.imwrite(out, (np.clip(c, 0, 1)[..., ::-1] * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
def opt(k, d): return type(d)(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
def district(n):
    import importlib; return importlib.import_module(n)
def cave_glow(x):
    """How far the ichor has swelled at x, --t seconds in."""
    sys.path.insert(0, HERE + "/../Content/Python"); import cave_life; return cave_life.swell(x * 100, opt("--t", .3))
INDOORS = ("Ichor_Ceiling", "Ichor_Sconce", "Ichor_Portable", "Ichor_Stand", "Ichor_Tank", "Ichor_Case", "Chandelier", "Th_Chandelier", "In_Lamp")   # as in build_lantern_row.py
def lamp_glass(look):
    import lamps as LA; m = bpy.data.materials.get("M_Lamp_" + look)
    if not m: m = material("Lamp").copy(); m.name = "M_Lamp_" + look; b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); c = tuple(v ** 1.25 for v in LA.LOOKS[look]); b.inputs["Base Color"].default_value = b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = 1.5 * LA.glows(look)
    return m
def render_street(out):
    global HAZE
    _preview.append(1)
    LR = district(opt("--map", "lantern_row")); HAZE = getattr(LR, "FOG", HAZE); _eye[:] = LR.CAMS[opt("--cam", "street")][:2]
    sc = scene(); w = opt("--w", 1280); setup(sc, w, w * 9 // 16, opt("--spp", 48)); sky = getattr(LR, "SKY", None); bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (*sky, 1) if sky else bg.inputs[0].default_value
    import lamps as LA, districts; near, at = opt("--near", 0.), LR.CAMS[opt("--cam", "street")][0]; lit = LA.ON and "--old" not in sys.argv and opt("--map", "lantern_row") == "lantern_row"   # --near 90: only what is within 90 m, or the whole city won't fit in memory. --old: before lamps.py
    P = [q for q in LR.P if not near or math.dist(q[1:4], at) < near and not q[0].startswith("Cave_")]; Ls = [q for q in LR.L if not near or math.dist(q[:3], at) < near]
    for q in P:
        o = place(*q, sc.collection); look = LA.glass(q[1], -q[2], q[3], q[0] in INDOORS) if lit else None
        for i, m in enumerate(o.data.materials) if look else ():
            if m and m.name == "M_Lamp": o.material_slots[i].link = "OBJECT"; o.material_slots[i].material = lamp_glass(look)
    if lit: Ls = [(x, y, z, *LA.look(kind, x, -y, z, tuple(map(float, c)), pw), r, kind) for x, y, z, c, pw, r, kind in Ls] + [(x, -y, z, LA.WATERY, LA.WATER_CD / .29 * .9, 1.5, "Ambient") for x, y, z in LA.SHIMMER if math.dist((x, -y, z), at) < (near or 999)]
    for x, y, z, c, pw, r, kind in Ls:
        d = bpy.data.lights.new("l", "POINT"); d.color = c; d.energy = pw * 1.5 * (cave_glow(x) if kind == "Cave" else 1); d.shadow_soft_size = r; o = bpy.data.objects.new("l", d); o.location = (x, y, z); sc.collection.objects.link(o)
    cam = camera(sc, *LR.CAMS[opt("--cam", "street")]); sc.render.filepath = "/tmp/delvers.exr"; bpy.ops.render.render(write_still=True); grade("/tmp/delvers.exr", out, cam, Ls, exposure=opt("--ev", 2.0), place=LA.zone(at[0], -at[1], at[2]) if lit else None)
def render_sheet(out):
    ONLY = set(opt("--only", "").split(",")) - {""}
    sc = scene(); w = opt("--w", 1800); setup(sc, w, w * 9 // 16, opt("--spp", 32)); skip = {"Cathedral_Front", "Headframe"}; x = y = 0.; row = 0.; xs = []
    names = [n for n in K if n not in skip and (not ONLY or n in ONLY)]; rows, cur, wid = [], [], 0
    for n in names:
        b = [V(v) for v in get(n).vertices and [v.co for v in get(n).vertices]]; lo = [min(q[i] for q in b) for i in range(3)]; hi = [max(q[i] for q in b) for i in range(3)]
        if wid + hi[0] - lo[0] > 50: rows.append(cur); cur, wid = [], 0
        cur.append((n, lo, hi)); wid += hi[0] - lo[0] + .8
    rows.append(cur); z = 0
    for r in reversed(rows):
        x = -sum(h[0] - l[0] + .8 for _, l, h in r) / 2
        for n, l, h in r: place(n, x - l[0], 0, z - l[2], 0, 1, sc.collection); x += h[0] - l[0] + .8
        z += max(h[2] - l[2] for _, l, h in r) + .9
    for q, e, c in (((-22, -26, z + 8), 26000, (1, .82, .62)), ((26, -30, z * .5), 9000, (.55, .72, 1)), ((0, -30, -4), 5000, (1, .7, .5))): d = bpy.data.lights.new("l", "AREA"); d.energy = e; d.color = c; d.size = 12; o = bpy.data.objects.new("l", d); o.location = q; o.rotation_euler = (V((0, 0, z / 2)) - V(q)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
    cam = camera(sc, (0, -70, z / 2 + 3), (0, 0, z / 2), 36 * 70 / max(53, z * 16 / 9 * 1.03)); sc.render.filepath = "/tmp/sheet.exr"; bpy.ops.render.render(write_still=True); grade("/tmp/sheet.exr", out, cam, [], False, 1.5)
def export(only=None):
    """Meshes as FBX, and the street as text in Unreal units (cm, Y flipped, yaw negated). only: which pieces, and then no street."""
    d = HERE + "/Meshes"; os.makedirs(d, exist_ok=True); sc = scene()
    for n in only or K:
        o = place(n, 0, 0, 0, 0, 1, sc.collection); o.name = "SM_" + n; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True)
        bpy.ops.export_scene.fbx(filepath=f"{d}/SM_{n}.fbx", use_selection=True, object_types={"MESH"}, mesh_smooth_type="FACE", colors_type="LINEAR", add_leaf_bones=False, bake_anim=False, path_mode="STRIP"); bpy.data.objects.remove(o)
    for m in ("lantern_row", "surface") if not only else (): layout(m)
def layout(m):
    LR = district(m)
    with open(f"{HERE}/{m}.tsv", "w") as f:
        for n, x, y, z, a, s in LR.P: f.write(f"mesh\t{n}\t{x*100:.1f}\t{-y*100:.1f}\t{z*100:.1f}\t{-a:.2f}\t{s:.3f}\n")
        for (x, y, z), (a, b, c) in LR.BLOCK: f.write(f"block\t-\t{x*100:.1f}\t{-y*100:.1f}\t{z*100:.1f}\t{a:.2f}\t{b:.2f}\t{c:.2f}\n")
        for x, y, z, c, w, r, k in LR.L: f.write(f"light\t{k}\t{x*100:.1f}\t{-y*100:.1f}\t{z*100:.1f}\t{c[0]}\t{c[1]}\t{c[2]}\t{w}\t{r*100:.1f}\n")
if __name__ == "__main__" and len(sys.argv) > 1:
    if sys.argv[1] == "render": render_street(sys.argv[2])
    if sys.argv[1] == "sheet": render_sheet(sys.argv[2])
    if sys.argv[1] == "export": export()
