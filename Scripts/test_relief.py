"""Draws the brick, stone, rock and water materials against a stand-in for Unreal: every box joined, and the flat look left standing if the depth can't be made.
It can't say that Unreal accepts them.  python3 Scripts/test_relief.py"""
import os, sys, types
from unittest.mock import MagicMock
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + "/Content/Python")
bad = [0]
def ok(name, good): bad[0] += not good; print(("ok    " if good else "FAIL  ") + name)
class Box:
    """One box, or material, or surface."""
    def __init__(s, kind): s.kind, s.p, s.into = kind, {}, {}
    def set_editor_property(s, k, v): s.p[k] = v
    def get_editor_property(s, k): return s.p.get(k)
    def get_name(s): return s.kind
class Mel:
    refuse = no_pins = no_water = False; made = {}
    def create_material_expression(m, cls, x=0, y=0): b = Box(cls); b.home = m; m.into.setdefault("boxes", []).append(b); return b
    def delete_all_material_expressions(m): left = m.into.get("boxes", [])[1::2]; m.into.clear(); m.into["boxes"] = left   # Unreal 5.8 only takes every other one
    def get_num_material_expressions(m): return len(m.into.get("boxes", []))
    def get_material_expression_input_names(e): return ["UVs", "Tex"] + (["DDX(UVs)", "DDY(UVs)"] if e.p.get("mip_value_mode") == "TMVM_DERIVATIVE" and not Mel.no_pins else [])
    def connect_material_expressions(a, out, b, into):
        assert a.home is b.home, "joined across two materials"
        if "Custom" in b.kind: assert into in [q.p["input_name"] for q in b.p["inputs"]], into
        b.into[into] = a; return True
    def connect_material_property(a, out, what): a.home.into[what] = a; return True
    def recompile_material(m):
        ways = sum("SingleLayerWater" in b.kind for b in m.into.get("boxes", []))
        if ways > 1 or ways and Mel.no_water: return ["The material can contain only one Single Layer Water Material node"]
        return ["no"] if Mel.refuse and any("Custom" in b.kind and "HSampler" in b.p["code"] for b in m.into.get("boxes", [])) else []
    def set_material_instance_parent(i, p): i.p["parent"] = p
    def set_material_instance_scalar_parameter_value(i, k, v): i.p[k] = v
    set_material_instance_vector_parameter_value = set_material_instance_texture_parameter_value = set_material_instance_scalar_parameter_value
    def get_material_instance_scalar_parameter_value(i, k): return i.p.get(k, 0.)
    def update_material_instance(i): pass
for k, f in list(vars(Mel).items()):
    if callable(f) and not k.startswith("__"): setattr(Mel, k, staticmethod(f))
class Eal:
    does_asset_exist = staticmethod(lambda p: p in Mel.made); load_asset = staticmethod(lambda p: Mel.made.get(p) or p); save_loaded_asset = staticmethod(lambda a: True)
class Names(type):
    def __getattr__(s, k): return k
class U(types.ModuleType):
    def __getattr__(s, k):
        if k.startswith("__"): raise AttributeError(k)
        if k.startswith("MaterialExpression"): return k
        if k in ("MaterialSamplerType", "TextureMipValueMode", "MaterialProperty", "CustomMaterialOutputType", "MaterialVectorCoordTransformSource", "MaterialVectorCoordTransform", "MaterialPositionTransformSource", "SamplerSourceMode", "BlendMode"): return Names(k, (), {})
        return MagicMock()
u = U("unreal"); u.MaterialEditingLibrary, u.EditorAssetLibrary = Mel, Eal; u.CustomInput = lambda: Box("CustomInput")
def create(name, folder, *q): b = Mel.made[folder + "/" + name] = Box(name); return b
tools = types.SimpleNamespace(create_asset=create); u.AssetToolsHelpers = types.SimpleNamespace(get_asset_tools=lambda: tools); u.Paths = types.SimpleNamespace(project_dir=lambda: ROOT, convert_relative_path_to_full=lambda p: p); u.log_error = u.log_warning = u.log = lambda *a: None
sys.modules["unreal"] = u
import build_lantern_row as B, relief
def go():
    del B.WRONG[:]; B.instances(*B.masters()); B.cave_materials(); g = lambda n: Mel.made[f"{B.KIT}/Materials/{n}"]; return g
def deep(m): return [b for b in m.into["boxes"] if "Custom" in b.kind and "HSampler" in b.p["code"]]
g = go(); d = g("M_KitDeep")
ok("nothing went wrong", not B.WRONG); print("   ", *B.WRONG)
ok("every surface in relief.py hangs from the deep one, with its own numbers", all(g("MI_" + n).p["parent"] is d and g("MI_" + n).p["Deep"] == q[1] and g("MI_" + n).p["H"].endswith("/" + relief.picture(n, "H")) for n, q in relief.DEEP.items()))
ok("nothing else does", all(g("MI_" + n).p["parent"] is g("M_KitMetal" if n in relief.BRUSHED else "M_Kit") for n in B.TEXTURED if n not in relief.DEEP))
c = deep(d); ok("one look-up, with all it needs", len(c) == 1 and set(c[0].into) == {"U", "V", "H", "Far", "Wide", "Deep"})
ok("its pictures are read where it says, as sharp as before", all(b.into[""] is c[0] and "DDX(UVs)" in b.into and "DDY(UVs)" in b.into for b in d.into["boxes"] if "TextureSampleParameter" in b.kind and b.p["parameter_name"] != "Micro"))
small = [b for b in d.into["boxes"] if b.p.get("parameter_name") == "Micro"]; ok("the fine grain is laid on top of the bumps, as sharp as they are", len(small) == 1 and small[0].into[""].into["A"] is c[0] and "DDX(UVs)" in small[0].into and "Add" in d.into["MP_NORMAL"].into["Default"].kind)
ok("every surface has the grain relief.py says", all(g("MI_" + n).p["Micro"].endswith(relief.fine(n)[1]) and g("MI_" + n).p["MicroMuch"] == relief.fine(n)[0]["MicroMuch"] for n in B.TEXTURED) and all(os.path.exists(f"{ROOT}/Art/Textures/{relief.fine(n)[1]}.png") for n in B.TEXTURED) and not set(relief.MICRO) - set(B.TEXTURED))
ok("each grain is as wide as it should be", all(abs(q[3] - relief.WIDE[n][1]) < 1e-6 for n, q in relief.MICRO.items() if n in relief.WIDE))
ok("only metal has streaks", "MP_ANISOTROPY" in g("M_KitMetal").into and not any("MP_ANISOTROPY" in g(n).into for n in ("M_Kit", "M_KitDeep")) and not set(relief.BRUSHED) & set(relief.DEEP))
ok("the plain one has no depth", not deep(g("M_Kit")))
ok("big pictures are laid at the size of the small ones, and moved along from piece to piece", all(g("MI_" + n).p["B"].endswith(f"/T_{n}Wide_B") and abs(g("MI_" + n).p["Zoom"] * w[1] - w[0]) < 1e-6 and abs(g("MI_" + n).p["Across"] * w[1] * 100 - 1) < 1e-6 for n, w in relief.WIDE.items()) and g("MI_Leather").p["Zoom"] == 1 and g("MI_Leather").p["Across"] == 0)
ok("nothing that moves is stained by where it is", not any(g("MI_" + n).p["Grime"] for n in ("GunWood", "Iron", "Plate", "CarriageWood", "Cloth", "Skin", "Leather")))
r = g("MI_MineRock"); ok("the mine's rock has it", len(deep(r)) == 1 and set(deep(r)[0].into) == {"P", "V", "N", "G", "H", "Far", "Wide", "Deep"})
ok("there is a height picture for each", all(any(os.path.exists(f"{ROOT}/Art/Textures/{relief.picture(n, k)}.{e}") for e in ("png", "jpg")) for n in {*relief.DEEP, *relief.WIDE} for k in ("BNRH" if n in relief.DEEP else "BNR")))
outs = lambda n: sum("SingleLayerWater" in b.kind for b in g("MI_" + n).into["boxes"])
many = {n: len(m.into["boxes"]) for n, m in Mel.made.items() if "boxes" in m.into}; g = go()
ok("drawn again, nothing is left over from before", many == {n: len(m.into["boxes"]) for n, m in Mel.made.items() if "boxes" in m.into} and not B.WRONG)
ok("all three waters are clear, with one way out each", len(B.WATERS) == 3 and all(outs(n) == 1 for n in B.WATERS))
Mel.no_water = True; g = go(); Mel.no_water = False; ok("if clear water is refused there is plain water instead", all(outs(n) == 0 and "MP_BASE_COLOR" in g("MI_" + n).into and "MP_OPACITY" not in g("MI_" + n).into for n in B.WATERS) and not B.WRONG); g = go()
for what in ("refuse", "no_pins"):
    setattr(Mel, what, True); g = go(); setattr(Mel, what, False)
    ok("flat again, and it says so, if Unreal won't have it: " + what, all(g("MI_" + n).p["parent"] is g("M_Kit") for n in relief.DEEP) and not deep(g("MI_MineRock")) and any("depth in brick" in w for w in B.WRONG))
old = Mel.recompile_material; Mel.recompile_material = staticmethod(lambda m: ["no"] if "MP_ANISOTROPY" in m.into else old(m)); g = go(); Mel.recompile_material = staticmethod(old); ok("without the streaks metal is as it was, and it says so", g("MI_Blued").p["parent"] is g("M_Kit") and g("MI_Brick").p["parent"] is g("M_KitDeep") and any("streaks" in w for w in B.WRONG))
g = go(); ok("deep again next time", g("MI_Brick").p["parent"] is g("M_KitDeep") and not B.WRONG)
ok("the numbers are written into the sums", not any(k in relief.code(q) for q in (relief.MARCH, relief.MARCH_ROCK) for k in ("STRENGTH", "REACH", "NEAR", "MOST", "LEAST", "DOTS")))
sys.exit(bad[0] > 0)
