"""Flick's spear, sword cane, rapier, machete and bone katana, made ready for the game: life size, the grip at the middle and the point along +X, the edge down.
  python3 Art/melee_models.py export FOLDER [name ...]     writes Art/Held/SM_*.fbx and the pictures in Art/Textures. FOLDER holds the originals, which aren't in the project:
                                                           Spear.obj, Cane.obj, Machete.obj, Rapier.blend, Katana.blend, machete/*_2K.png, katana/*.png
load(n) gives the previews the finished parts back. The spear, the cane and the rapier came without pictures, so they wear our own steel, wood and leather."""
import os, sys, math, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import kit, bpy, bmesh, cv2, numpy as np
sys.path.insert(0, HERE); import held                                   # adds the leathers (ours in Art, not the game's own held.py)
from kit import V, Matrix
kit.MATS.update(MacheteSteel=(1, .85, 0), MacheteGrip=(1, 0, 0), KatanaSteel=(1, .85, 0), KatanaGrip=(1, 0, 0), KatanaBone=(1, 0, 0))
rows = lambda *r: Matrix([(*q, 0) for q in r] + [(0, 0, 0, 1)])
#         size, how it is turned, and where your hand goes in the original
FIT = {"Spear": (1.15, rows((0, 0, 1), (0, 1, 0), (-1, 0, 0)), (0, 0, .5362)), "Cane": (.15, rows((0, 0, -1), (1, 0, 0), (0, -1, 0)), (0, 0, 5.36)), "Cane_Sheath": (.15, rows((0, 0, -1), (1, 0, 0), (0, -1, 0)), (0, -.603, 4.896 - .10 / .15)),
       "Rapier": (.128, rows((0, 0, 1), (0, 1, 0), (-1, 0, 0)), (0, 0, .04)), "Machete": (.047, rows((-1, 0, 0), (0, -1, 0), (0, 0, 1)), (4.75, 0, 9.64)), "Katana": (1., rows((0, 0, -1), (0, 1, 0), (1, 0, 0)), (.033, 0, .385)), "Katana_Sheath": (1., rows((0, 0, -1), (0, 1, 0), (1, 0, 0)), (.033, 0, .385))}
FILES = {"Cane_Sheath": "Cane", "Katana_Sheath": "Katana"}
ONLY = {"Rapier": ("RapierLOD0",), "Katana": ("Handle_low",), "Katana_Sheath": ("Sheath_low",), "Cane": ("Blade", "Gagang", "Holder"), "Cane_Sheath": ("Holster",)}
S, G_, L, W, B, D = ("Bright", (1, 1, 1)), ("Gunmetal", (.9, .9, .9)), ("Strap", (.9, .9, .9)), ("GunWood", (1, 1, 1)), ("OldBrass", (.95, .95, .95)), ("Dark", (1, 1, 1))
def look(n, ob, lo, hi):
    """What a loose piece is made of, from where it is in the original."""
    z0, z1, wide = lo.z, hi.z, hi.x - lo.x
    if n == "Spear": return S if z1 > 1.66 else G_ if z0 > 1.39 or z0 < -.01 else B if wide > .031 else L if z0 > .1 else W
    if n == "Cane": return {"Blade": S, "Gagang": S, "Holder": ("Walnut", (.75, .7, .65))}[ob]
    if n == "Cane_Sheath": return D
    if n == "Rapier": return L if wide < .28 and z0 < -.4 and z1 > .4 else S if z1 > 7 else B if abs(z1 - z0) < .1 else G_
    if n == "Machete": return ("MacheteSteel" if lo.x < -5 else "MacheteGrip", (1, 1, 1))
    if n == "Katana": return ("KatanaSteel" if lo.z < -.4 else "KatanaGrip", (1, 1, 1))
    return ("KatanaBone", (1, 1, 1))
PICS = {"MacheteSteel": ("machete/Machete_%s_2K.png", 1024, 512), "MacheteGrip": ("machete/Machete_%s_2K.png", 512, 512), "KatanaSteel": ("katana/Bone-Katana-Handle_%s.png", 1024, 1024), "KatanaGrip": ("katana/Bone-Katana-Handle_%s.png", 512, 512), "KatanaBone": ("katana/Bone-Katana-Sheal_%s.png", 1024, 1024)}
def pictures(src, mat, box):
    """Cuts a material's own part out of the big sheet, no bigger than a hand weapon needs. Our green points down, like Unreal's."""
    f, w, h = PICS[mat]; ours = mat.startswith("Katana"); u0, v0, u1, v1 = box
    def cut(k):
        im = cv2.imread(os.path.join(src, f % k), cv2.IMREAD_COLOR); H_, W_ = im.shape[:2]; a, b, c, d = round(u0 * W_), round((1 - v1) * H_), round(u1 * W_), round((1 - v0) * H_); return cv2.resize(im[b:d, a:c], (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)
    base, n, r, ao = cut("BaseColor" if ours else "Diffuse"), cut("Normal_DirectX" if ours else "Normal"), cut("Roughness"), cut("AO")
    if not ours: n[..., 1] = 255 - n[..., 1]
    for k, v in (("B", base * (.45 + .55 * ao / 255)), ("N", n), ("R", np.maximum(r, 60)[..., 0])): cv2.imwrite(f"{HERE}/Textures/T_{mat}_{k}.png", np.clip(v, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 9])
def make(src, n):
    f = FILES.get(n, n); had = set(bpy.data.objects); path = os.path.join(src, f)
    if os.path.exists(path + ".obj"): bpy.ops.wm.obj_import(filepath=path + ".obj")
    else:
        with bpy.data.libraries.load(path + ".blend") as (a, b): b.objects = [k for k in a.objects if k in ONLY[n]]
        [bpy.context.scene.collection.objects.link(o) for o in b.objects]
    bpy.context.view_layer.update(); new = [o for o in bpy.data.objects if o not in had]; k, turn, at_ = FIT[n]; M = Matrix.Scale(k, 4) @ turn @ Matrix.Translation(-V(at_)); done = []
    for o in [o for o in new if o.type == "MESH" and o.name.split(".")[0] in ONLY.get(n, (o.name.split(".")[0],))]:
        me = o.data.copy(); me.transform(o.matrix_world); me.materials.clear(); bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); of, mats, left = {}, [], set(range(len(bm.faces)))
        while left:
            st, isl = [left.pop()], []
            while st:
                i = st.pop(); isl.append(i)
                for v in bm.faces[i].verts:
                    for g in v.link_faces:
                        if g.index in left: left.discard(g.index); st.append(g.index)
            P = [v.co for i in isl for v in bm.faces[i].verts]; q = look(n, o.name.split(".")[0], V([min(p[j] for p in P) for j in range(3)]), V([max(p[j] for p in P) for j in range(3)])); q in mats or mats.append(q)
            for i in isl: of[i] = mats.index(q)
        bm.free(); [me.materials.append(kit.material(m)) if m in ("Dark",) or os.path.exists(kit.TEX + f"T_{m}_B.png") else me.materials.append(bpy.data.materials.get("M_" + m) or bpy.data.materials.new("M_" + m)) for m, _ in mats]
        while me.color_attributes: me.color_attributes.remove(me.color_attributes[0])
        col = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER").data; me.uv_layers[0].name = "UVMap"; uv = me.uv_layers[0].data; me.transform(M)
        for i, (m, c) in enumerate(mats):
            fs = [p for p in me.polygons if of[p.index] == i]; T = kit.MATS[m][0] or 1; loops = [l for p in fs for l in p.loop_indices]
            if m in PICS:
                a = [(uv[l].uv.x, uv[l].uv.y) for l in loops]; box = [max(0, min(q[0] for q in a) - .006), max(0, min(q[1] for q in a) - .006), min(1, max(q[0] for q in a) + .006), min(1, max(q[1] for q in a) + .006)]; pictures(src, m, box)
                for l in loops: x, y = uv[l].uv; uv[l].uv = ((x - box[0]) / (box[2] - box[0]), (y - box[1]) / (box[3] - box[1]))
            for p in fs:
                p.material_index = i; ax = max(range(3), key=lambda j: abs(p.normal[j]))
                for l in p.loop_indices:
                    col[l].color = (*c, 1); w = me.vertices[me.loops[l].vertex_index].co
                    if m not in PICS: uv[l].uv = [q / T for q in ((w.y, w.z) if ax == 0 else (w.x, w.z) if ax == 1 else (w.x, w.y))]
        q = bpy.data.objects.new("m", me); bpy.context.scene.collection.objects.link(q); done.append(q)
    [bpy.data.objects.remove(o) for o in new]; return joined(done)
def joined(obs):
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1: bpy.ops.object.join()
    return obs[0]
def save(o, n):
    o.name = "SM_" + n; z = [v.co for v in o.data.vertices]; print(n, len(o.data.polygons), [[round(f(v[i] for v in z), 3) for i in range(3)] for f in (min, max)], [m.name for m in o.data.materials])
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.export_scene.fbx(filepath=f"{HERE}/Held/SM_{n}.fbx", use_selection=True, object_types={"MESH"}, mesh_smooth_type="FACE", colors_type="LINEAR", bake_anim=False, path_mode="STRIP")
def export(src, only):
    for n in only or FIT: save(make(src, n), n)
def load(n):
    had, mats = set(bpy.data.objects), set(bpy.data.materials); bpy.ops.import_scene.fbx(filepath=f"{HERE}/Held/SM_{n}.fbx", colors_type="LINEAR"); new = [o for o in bpy.data.objects if o not in had]; o = next(o for o in new if o.type == "MESH"); me = o.data; me.transform(o.matrix_world); names = [m.name.split(".")[0][2:] for m in me.materials]
    for m in set(bpy.data.materials) - mats: m.name = "read_" + m.name
    for i, m in enumerate(names): me.materials[i] = kit.material(m)
    [bpy.data.objects.remove(q) for q in new]; return me
def both(*parts):
    """Several in one: (name, how far along)."""
    obs = []
    for n, x in parts: me = load(n); me.transform(Matrix.Translation((x, 0, 0))); o = bpy.data.objects.new("m", me); bpy.context.scene.collection.objects.link(o); obs.append(o)
    o = joined(obs); me = o.data; bpy.data.objects.remove(o); return me
if __name__ == "__main__" and sys.argv[1] == "export": kit.scene(); export(sys.argv[2], sys.argv[3:])
