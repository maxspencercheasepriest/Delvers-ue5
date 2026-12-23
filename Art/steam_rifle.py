"""Flick's steam rifle, made ready for the game: turned to face the way our guns do, its grip where our hands expect one, our metals and woods on it, and the parts that move on their own.
  python3 Art/steam_rifle.py export steamgun.blend     writes Art/Weapons/SM_Steam_*.fbx (needs the original, which isn't in the project)
load(n) gives the previews the finished parts back."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import kit, bpy, held                                                   # held adds the leathers
from kit import V, Matrix
K, PIN = .22, (-.99, 0.)                                               # its size, and where its trigger turns in the original (along, up)
X = lambda y: (y - PIN[0]) * K * 100 + 5.5                             # along and up in the original to cm from our grip: Content/Python/guns.py uses these two
Z = lambda z: (z - PIN[1]) * K * 100 + .54
MOVES = {"Steam_Trigger": ["Cube.016"], "Steam_Mag": ["Cylinder.035", "Cylinder.036", "Cylinder.037"]}
LOOKS = dict(Walnut="Cube.005 Cylinder.066 Cube.001 Cube.003", Copper="Cylinder.029 Cylinder.036 Cylinder.037 Cylinder.051 BezierCurve Cylinder.031 Cylinder.064 Cylinder.012 Cylinder.049 Cylinder.022 Cube.008",
             Brass="Cylinder.047 Cylinder.046 Cylinder.050 Cylinder.053 Cylinder.054 Cylinder.055 Cylinder.056 Cylinder.057 Cylinder.018 Cylinder.019 Cylinder.015 Cylinder.042 Cylinder.043 Cylinder.002 Cylinder.060 Cylinder.040 Cylinder.063 Cylinder.045 Cylinder.071 Sphere Sphere.001 Cylinder.005 Cylinder.001 Cylinder.003 Cylinder.219 Cylinder.007 Cylinder.008 Cylinder.025 Cylinder.067 Cylinder.068 Cylinder.069 Cylinder.070",
             Leather="Circle.001 Plane.001 Cube.010", Iron="Cube.014 Cube.012 Cube.023 Cube.024 Cube.017 Cube.006 Cube.013")
#        look -> our material, and the shade over it
PAINT = dict(Walnut=("Walnut", (.9, .9, .9)), Copper=("Bright", (.62, .27, .14)), Brass=("OldBrass", (.95, .95, .95)), Leather=("Leather", (.8, .8, .8)), Iron=("Gunmetal", (.8, .8, .8)), Steel=("Blued", (.85, .85, .85)))
def export(src):
    with bpy.data.libraries.load(src) as (a, b): b.objects = list(a.objects)
    sc = bpy.context.scene; [sc.collection.objects.link(o) for o in b.objects]; bpy.context.view_layer.update()
    look = {n: k for k, v in LOOKS.items() for n in v.split()}; part = {n: k for k, v in MOVES.items() for n in v}; out = {}
    for o in [o for o in b.objects if o.type == "MESH"]:
        n = o.name.replace("_low", ""); me = o.data.copy(); M = Matrix.Translation((X(0) / 100, 0, Z(0) / 100)) @ Matrix.Rotation(-math.pi / 2, 4, "Z") @ Matrix.Scale(K, 4) @ o.matrix_world; me.transform(M); flip = M.determinant() < 0
        if flip: me.flip_normals()
        mat, c = PAINT[look.get(n, "Steel")]; me.materials.clear(); me.materials.append(kit.material(mat)); me.polygons.foreach_set("material_index", [0] * len(me.polygons)); T = kit.MATS[mat][0] or 1
        while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
        while me.color_attributes: me.color_attributes.remove(me.color_attributes[0])
        uv = me.uv_layers.new(name="UVMap").data; col = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER").data
        for p in me.polygons:
            ax = max(range(3), key=lambda i: abs(p.normal[i]))
            for i in p.loop_indices: w = me.vertices[me.loops[i].vertex_index].co; uv[i].uv = [q / T for q in ((w.y, w.z) if ax == 0 else (w.x, w.z) if ax == 1 else (w.x, w.y))]; col[i].color = (*c, 1)
        q = bpy.data.objects.new(n, me); sc.collection.objects.link(q); out.setdefault(part.get(n, "Steam_Body"), []).append(q)
    for n, obs in out.items():
        bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]
        if len(obs) > 1: bpy.ops.object.join()
        o = obs[0]; o.name = "SM_" + n; z = [v.co * 100 for v in o.data.vertices]; print(n, len(o.data.polygons), [[round(f(v[i] for v in z), 1) for i in range(3)] for f in (min, max)], [m.name for m in o.data.materials])
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.export_scene.fbx(filepath=f"{HERE}/Weapons/SM_{n}.fbx", use_selection=True, object_types={"MESH"}, mesh_smooth_type="FACE", colors_type="LINEAR", bake_anim=False, path_mode="STRIP")
def load(n):
    had, mats = set(bpy.data.objects), set(bpy.data.materials); bpy.ops.import_scene.fbx(filepath=f"{HERE}/Weapons/SM_{n}.fbx", colors_type="LINEAR"); new = [o for o in bpy.data.objects if o not in had]; o = next(o for o in new if o.type == "MESH"); me = o.data; me.transform(o.matrix_world); names = [m.name.split(".")[0][2:] for m in me.materials]
    for m in set(bpy.data.materials) - mats: m.name = "read_" + m.name                         # or our own materials would be taken for made already
    for i, m in enumerate(names): me.materials[i] = kit.material(m)
    [bpy.data.objects.remove(q) for q in new]; return me
if __name__ == "__main__" and sys.argv[1] == "export": kit.scene(); export(sys.argv[2])
