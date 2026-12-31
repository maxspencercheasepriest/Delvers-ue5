"""Three guns from models Flick sent, made ready for the game: the flintlock pistol (four finishes), the three-barrelled pistol and the Krag-Petersson.
Turned to face the way our guns do (cm in Content/Python/guns.py: muzzle +X, up +Z, 0,0,0 where the hand is), cut into the parts that move, their pictures made smaller.
  python3 Art/flick_guns.py export DIR     writes Art/Weapons/SM_{Flintlock,Triple,Krag}_*.fbx and Art/Textures/T_*. DIR holds the originals, which aren't in the project:
                                           SM_Flintlock.fbx  Gunold.FBX  Krag.obj  Pistol[A-D]_[DNR].png  Pistol_AO.png  Pistol_M.png  Gun_*.jpg|png  altogether_low_*.tga
load(n) gives the previews the finished parts back (Art/steam_rifle.py does it)."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "Content", "Python"))
import kit, bpy, cv2, numpy as np
from kit import V, Matrix
#        the original's own places to cm from our grip: (size, where its trigger turns, where that goes, which way it lies)
TURNS = {"Flintlock": (90., (.0029, -.1055, .1107), (4.05, 2.1), Matrix.Rotation(-math.pi / 2, 4, "Z")),
         "Triple": (2.05, (-2.70, 0., -.15), (4.2, 2.0), Matrix.Identity(4)),
         "Krag": (.377, (98.5, 0., 0.), (5.0, 1.8), Matrix(((-1, 0, 0, 0), (0, 0, -1, 0), (0, -1, 0, 0), (0, 0, 0, 1))))}
OFF = {"Triple": (0., 0.), "Flintlock": (0., 0.), "Krag": (-56.25, -78.)}  # the Krag's middle, across, and how high its trigger turns
def lay(g):
    k, pin, to, turn = TURNS[g]
    if g == "Krag": pin = (pin[0], OFF[g][1], OFF[g][0])
    return Matrix.Translation(V((to[0], 0, to[1])) / 100) @ Matrix.Scale(k / 100, 4) @ turn @ Matrix.Translation(-V(pin))
def spot(g, *p):
    """A place in the original to (forward, up) in cm from our grip: what guns.py wants."""
    q = lay(g) @ V(p) * 100; return round(q.x, 2), round(q.z, 2)

# ---- pictures
def pictures(src):
    def get(f):
        i = cv2.imread(f"{src}/{f}", cv2.IMREAD_UNCHANGED)
        if i is None:
            from PIL import Image; i = np.array(Image.open(f"{src}/{f}").convert("RGB"))[..., ::-1]
        i = i.astype(np.float32) / (65535 if i.dtype == np.uint16 else 255); return i if i.ndim == 2 else i[..., :3]
    def put(n, k, i, size): cv2.imwrite(f"{HERE}/Textures/T_{n}_{k}.jpg", (np.clip(cv2.resize(i, (size, size), interpolation=cv2.INTER_AREA), 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93 if k != "N" else 95])
    gl = lambda n: np.dstack([n[..., 0], 1 - n[..., 1], n[..., 2]])       # their green points up, Unreal's points down
    grey = lambda i: i if i.ndim == 2 else i[..., 0]
    ao = grey(get("Pistol_AO.png"))[..., None]
    for c, n in zip("ABCD", ("Flintlock", "FlintlockB", "FlintlockC", "FlintlockD")): put(n, "B", get(f"Pistol{c}_D.png") * (.45 + .55 * ao), 2048 if c == "A" else 1024); put(n, "N", gl(get(f"Pistol{c}_N.png")), 1024); put(n, "R", grey(get(f"Pistol{c}_R.png")), 1024)
    put("Krag", "B", get("Gun_Base_color.jpg") * (.45 + .55 * grey(get("Gun_Mixed_AO.jpg"))[..., None]), 2048); put("Krag", "N", gl(get("Gun_Normal_OpenGL.png")), 2048); put("Krag", "R", grey(get("Gun_Roughness.jpg")), 1024)
    for q, n, size in (("kabza", "TripleGrip", 2048), ("namlu", "TripleBarrel", 1024), ("mekanizma", "TripleLock", 1024)):
        orm = get(f"altogether_low_{q}_OcclusionRoughnessMetallic.tga"); put(n, "B", get(f"altogether_low_{q}_BaseColor.tga") * (.45 + .55 * orm[..., 2:]), size); put(n, "N", get(f"altogether_low_{q}_Normal.tga"), size); put(n, "R", orm[..., 1], 1024)
    return {"Flintlock": grey(get("Pistol_M.png")), "Krag": grey(get("Gun_Metallic.jpg")), "TripleGrip": get("altogether_low_kabza_OcclusionRoughnessMetallic.tga")[..., 0]}
#        surface -> what it is where the maker's metal picture says metal
STEEL = {"Flintlock": "FlintlockSteel", "Krag": "KragSteel", "TripleGrip": "TripleGold"}

# ---- shapes
def pieces(me):
    """Which loose piece each corner belongs to, counting corners in the same place as one."""
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); r = co.max(0) - co.min(0); key = np.unique((co / r.max() * 2e5).round(), axis=0, return_inverse=True)[1].ravel(); up = list(range(key.max() + 1))
    def root(a):
        while up[a] != a: up[a] = up[up[a]]; a = up[a]
        return a
    for e in me.edges:
        a, b = (root(key[i]) for i in e.vertices)
        if a != b: up[a] = b
    of = np.array([root(k) for k in key]); return co, of
def bring(f): had = set(bpy.data.objects); (bpy.ops.import_scene.fbx if f.lower().endswith("fbx") else bpy.ops.wm.obj_import)(filepath=f); return [o for o in bpy.data.objects if o not in had]
def cut(o, part):
    """Splits a model: part(which face) -> name. Keeps the maker's own smoothness."""
    out = {}
    for name in sorted(set(part)):
        q = o.copy(); q.data = o.data.copy(); bpy.context.scene.collection.objects.link(q); bpy.ops.object.select_all(action="DESELECT"); q.select_set(True); bpy.context.view_layer.objects.active = q
        q.data.polygons.foreach_set("select", [p != name for p in part]); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_mode(type="FACE"); bpy.ops.object.mode_set(mode="OBJECT"); q.data.polygons.foreach_set("select", [p != name for p in part])
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.delete(type="FACE"); bpy.ops.object.mode_set(mode="OBJECT"); out[name] = q
    return out
def dress(o, looks, metal):
    """looks: the surface for each of its materials. Faces the maker painted as metal get the metal one."""
    me = o.data; names = []; slot = []; uv = me.uv_layers.active.data
    for p in me.polygons:
        n = looks[p.material_index]; m = metal.get(n)
        if m is not None:
            u = [uv[i].uv for i in p.loop_indices]; c = [sum(q[k] for q in u) / len(u) for k in (0, 1)]; pts = [c] + [[(q[k] + c[k]) / 2 for k in (0, 1)] for q in u]; h, w = m.shape
            if np.mean([m[int((1 - y) % 1 * (h - 1)), int(x % 1 * (w - 1))] for x, y in pts]) > .25: n = STEEL[n]
        if n not in names: names.append(n)
        slot.append(names.index(n))
    order = sorted(names, key=lambda n: (n not in STEEL.values(), n)); slot = [order.index(names[i]) for i in slot]; names = order   # metal first, so that guns.py knows where the wood is
    me.materials.clear(); [me.materials.append(kit.material(n)) for n in names]; me.polygons.foreach_set("material_index", slot); me.uv_layers.active.name = "UVMap"
    while me.color_attributes: me.color_attributes.remove(me.color_attributes[0])
    c = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER"); c.data.foreach_set("color", [1.] * 4 * len(me.loops))
def fewer(o, share):
    if share < 1: bpy.context.view_layer.objects.active = o; m = o.modifiers.new("d", "DECIMATE"); m.ratio = share; bpy.ops.object.modifier_apply(modifier=m.name)
def save(o, n):
    o.name = "SM_" + n; q = np.array([v.co * 100 for v in o.data.vertices]); print(f"{n:18s} {sum(len(p.vertices) - 2 for p in o.data.polygons):6d}", q.min(0).round(1), q.max(0).round(1), [m.name for m in o.data.materials])
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.export_scene.fbx(filepath=f"{HERE}/Weapons/SM_{n}.fbx", use_selection=True, object_types={"MESH"}, mesh_smooth_type="FACE", colors_type="LINEAR", bake_anim=False, path_mode="STRIP")
def settle(o, g):
    """Into our place and size, with nothing left on the object itself."""
    M = lay(g) @ o.matrix_world; o.parent = None; o.modifiers.clear(); o.vertex_groups.clear(); o.animation_data_clear(); o.data.transform(M); o.matrix_world = Matrix.Identity(4)
    if M.determinant() < 0: o.data.flip_normals()
def flintlock(src, metal):
    o = next(q for q in bring(f"{src}/SM_Flintlock.fbx") if q.type == "MESH"); names = [g.name for g in o.vertex_groups]; at = [max(v.groups, key=lambda g: g.weight).group if v.groups else 0 for v in o.data.vertices]
    co = np.array([o.matrix_world @ v.co for v in o.data.vertices]); _, of = pieces(o.data)
    rod = {r for r in set(of) if (lambda a, b: .06 < a[1] < .08 and .20 < b[1] < .24 and b[2] < .125)(co[of == r].min(0), co[of == r].max(0))}; assert len(rod) == 1, "the ramrod"
    inv = o.matrix_world.inverted()
    for v in o.data.vertices:                                              # it stops just inside the wood: make it as long as the barrel, back where you can't see
        if of[v.index] in rod and co[v.index][1] < .085: w = V(co[v.index]); w.y -= .135; v.co = inv @ w
    part = []
    for p in o.data.polygons: v = p.vertices[0]; part.append("Ramrod" if of[v] in rod else {"Hammer": "Cock"}.get(names[at[v]], names[at[v]]).replace("Root", "Body"))
    for n, q in cut(o, part).items(): settle(q, "Flintlock"); dress(q, ["Flintlock"], metal); fewer(q, .55); save(q, "Flintlock_" + n)
def triple(src, metal):
    o = next(q for q in bring(f"{src}/Gunold.FBX") if q.type == "MESH"); looks = [{"mekanizma": "TripleLock", "22 - Default22": "TripleGrip", "22 - Default2": "TripleBarrel"}[m.name.split(".")[0]] for m in o.data.materials]
    co = np.array([o.matrix_world @ v.co for v in o.data.vertices]); _, of = pieces(o.data); big = {}
    for r in set(of):
        a, b = co[of == r].min(0), co[of == r].max(0); m = (a + b) / 2; barrel = b[0] > 2.5
        big[r] = "Barrels" if barrel else "Trigger" if -3.1 < a[0] < -2.9 and b[0] < -2.5 else "Frizzen" if b[2] > 3.4 else "Cock" if -2.7 < a[0] and b[0] < -.2 and a[2] > .35 and b[1] < -.4 and (a[1] < -.95 or b[2] > 2.3) else "Body"
    for n, q in cut(o, [big[of[p.vertices[0]]] for p in o.data.polygons]).items(): settle(q, "Triple"); dress(q, looks, metal); save(q, "Triple_" + n)
def krag(src, metal):
    got = {q.name.split(".")[0] if not q.name.startswith("Bullets") else q.name: q for q in bring(f"{src}/Krag.obj") if q.type == "MESH"}
    for a, n in (("Krag_Petersson_M1876", "Body"), ("Bolt", "Block"), ("Plane023", "Hammer"), ("Trigger", "Trigger")): settle(got[a], "Krag"); dress(got[a], ["Krag"], metal); save(got[a], "Krag_" + n)
    for a, n, looks in (("Bullets", "Round", "Brass"), ("Bullets.001", "Case", "Brass")):  # nose forward, its middle at 0,0,0
        q = got[a]; settle(q, "Krag"); c = np.array([v.co for v in q.data.vertices]); mid = (c.min(0) + c.max(0)) / 2; q.data.transform(Matrix.Translation(-V(mid))); dress(q, [looks], {}); save(q, "Krag_" + n)
def export(src):
    metal = pictures(src)
    for f in (flintlock, triple, krag): kit.scene(); f(src, metal)
if __name__ == "__main__" and sys.argv[1] == "export": export(sys.argv[2])
