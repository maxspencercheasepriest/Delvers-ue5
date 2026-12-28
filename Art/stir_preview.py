"""Pictures of what moves, a moment at a time, from the graphics card's own sums (Scripts/stir_sums.py).
  python3 Art/stir_preview.py out_folder --at x,y,z --to x,y,z [--lens 22 --w 960 --spp 24 --t 20 --n 1 --fps 12 --near 40 --ev 2]     Metres, Blender's directions, as in the layouts"""
import math, os, sys
import numpy as np
import kit
from kit import V, bpy, opt
sys.path[:0] = [kit.HERE + "/../Content/Python", kit.HERE + "/../Scripts"]
import breath, cave_life, stir, stir_sums
S = stir_sums.Sums()


def ready(n):
    """A model from its exported file, which is much quicker than making the big ones again."""
    if n in kit._cache or n in ("Water", "Cobble_Back"): return
    for m in bpy.data.materials: m.use_fake_user = True
    had, mats = set(bpy.data.objects), set(bpy.data.materials); bpy.ops.import_scene.fbx(filepath=f"{kit.HERE}/Meshes/SM_{n}.fbx"); new = [o for o in bpy.data.objects if o not in had]; o = next(o for o in new if o.type == "MESH"); me = o.data; me.transform(o.matrix_world); names = [m.name[2:].split(".")[0] for m in me.materials]
    for m in set(bpy.data.materials) - mats: bpy.data.materials.remove(m)   # the importer's own idea of them
    which = [f.material_index for f in me.polygons]; me.materials.clear(); [me.materials.append(kit.material(k)) for k in names]; me.polygons.foreach_set("material_index", which)
    [bpy.data.objects.remove(o) for o in new]; kit._cache[n] = me


def flying(n, x, y, z, yaw, F, high, sc):
    """One lot of specks as a model of its own: (set it to a time). The camera's directions are given to the sums."""
    me = kit.get(n).copy(); mat = me.materials[0].name[2:]; uv = np.array([d.uv[:] for d in me.uv_layers.active.data]); loops = np.array([l.vertex_index for l in me.loops]); U = np.zeros((len(me.vertices), 2)); U[loops] = uv; own = np.array([v.co[:] for v in me.vertices]) * 100
    o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); at = np.array([x, y, z]); gone = np.floor(U[:, 0]) < 0
    if mat in ("FxJet", "FxVent", "FxMoth"): me.materials.clear(); me.materials.append(look(mat)); col = me.color_attributes["Col"].data if "Col" in me.color_attributes else me.color_attributes.new("Col", "BYTE_COLOR", "CORNER").data
    def when(t, cam):
        if mat == "FxMote": q = np.array(cam) * (100, -100, 100) + S("MOTE_MOVE", U=U, T=t, C=[(c * k / stir.MOTES["BOX"]) % 1 for c, k in zip(cam, (100, -100, 100))])
        elif mat == "FxJet": a = math.radians(yaw); q = at + S("JET_MOVE", U=U, T=t, F=F, D=(math.cos(a), math.sin(a), 0))
        elif mat == "FxVent": q = at + S("VENT_MOVE", U=U, T=t, F=F)
        else: q = at + S({"FxFall": "FALL_MOVE", "FxMoth": "MOTH_MOVE", "FxSpore": "SPORE_MOVE", "FxLeak": "DROP_MOVE"}[mat], U=U, T=t, F=F, **({"HIGH": high} if mat in ("FxLeak", "FxFall") else {}))
        q = np.where(gone[:, None], (0, 0, -90000), q) * (.01, -.01, .01); me.vertices.foreach_set("co", q.astype(np.float32).ravel()); me.update()
        if mat in ("FxJet", "FxVent"):   # how thick each puff is, and which of the three pictures it wears
            thick = S(mat[2:].upper() + "_THICK", U=U, T=t, F=F, K=(.8, .8, .8))[:, 0]
            for l, i in enumerate(loops): w = int(U[i, 0]) % 3; col[l].color = (0 if gone[i] else thick[i], w / 2, 0, 1)
    return when


def look(n):
    m = bpy.data.materials.get("P_" + n)
    if m: return m
    m = bpy.data.materials.new("P_" + n); m.use_nodes = True; t = m.node_tree; b = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED"); L = t.links.new; N = lambda k: t.nodes.new("ShaderNode" + k)
    uv = N("UVMap"); fr = N("VectorMath"); fr.operation = "FRACTION"; L(uv.outputs[0], fr.inputs[0]); sub = N("VectorMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = (.1, .1, 0); L(fr.outputs[0], sub.inputs[0]); sc = N("VectorMath"); sc.operation = "SCALE"; sc.inputs["Scale"].default_value = 1.25; L(sub.outputs[0], sc.inputs[0])
    if n in ("FxJet", "FxVent"):
        i = N("TexImage"); i.image = bpy.data.images.load(kit.TEX + "T_FxPuff_R.png", check_existing=True); i.image.colorspace_settings.name = "Non-Color"; L(sc.outputs[0], i.inputs[0]); s, v, k = N("SeparateColor"), N("VertexColor"), N("SeparateColor"); v.layer_name = "Col"; L(i.outputs[0], s.inputs[0]); L(v.outputs[0], k.inputs[0]); mu = N("Math"); mu.operation = "MULTIPLY"; L(s.outputs[0], mu.inputs[0]); q = N("Math"); q.operation = "MULTIPLY"; q.inputs[1].default_value = 1.7; L(k.outputs[0], q.inputs[0]); L(q.outputs[0], mu.inputs[1])
        d, tr, mx = N("BsdfTranslucent"), N("BsdfTransparent"), N("MixShader"); d.inputs[0].default_value = (.62, .60, .57, 1); e, both = N("BsdfDiffuse"), N("AddShader"); e.inputs[0].default_value = (.62, .60, .57, 1); L(d.outputs[0], both.inputs[0]); L(e.outputs[0], both.inputs[1]); L(mu.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(both.outputs[0], mx.inputs[2]); L(mx.outputs[0], next(x for x in t.nodes if x.type == "OUTPUT_MATERIAL").inputs["Surface"]); return m
    xy = N("SeparateXYZ"); L(sc.outputs[0], xy.inputs[0])   # a moth's wing: MOTH_SHAPE
    def op(k, a, c):
        x = N("Math"); x.operation = k; [L(q, x.inputs[j]) if hasattr(q, "node") else setattr(x.inputs[j], "default_value", q) for j, q in enumerate((a, c))]; return x.outputs[0]
    a = op("SUBTRACT", xy.outputs[0], .42); c = op("MULTIPLY", op("SUBTRACT", xy.outputs[1], .5), op("SUBTRACT", 1.55, op("MULTIPLY", xy.outputs[0], .5))); far = op("SQRT", op("ADD", op("MULTIPLY", a, a), op("MULTIPLY", c, c)), 0); L(op("LESS_THAN", far, .43), b.inputs["Alpha"]); b.inputs["Base Color"].default_value = (.36, .29, .20, 1); b.inputs["Roughness"].default_value = .85; return m


def simple(n, colour, glow, rough):
    m = kit.material(n); b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = b.inputs["Emission Color"].default_value = (*colour, 1); b.inputs["Emission Strength"].default_value = glow; b.inputs["Roughness"].default_value = rough


def puddle(o, F, code="RING_LEAN", wide=.62):
    """The film of water, cut fine, with the rings as they stand worked into how it is lit."""
    n = int(145 * wide); g = np.linspace(-wide, wide, n); X, Y = np.meshgrid(g, g); from mathutils import bvhtree
    me0 = o.data; T = bvhtree.BVHTree.FromPolygons([v.co for v in me0.vertices], [f.vertices[:] for f in me0.polygons]); c0 = np.zeros(len(me0.vertices)); [c0.__setitem__(l.vertex_index, me0.color_attributes["Col"].data[l.index].color[0]) for l in me0.loops]
    deep = np.zeros(n * n)
    for i, (x, y) in enumerate(zip(X.ravel(), Y.ravel())):
        h = T.ray_cast(V((x, y, 1)), V((0, 0, -1)))
        if h[0]: f = me0.polygons[h[2]].vertices; w = [1 / ((me0.vertices[k].co - h[0]).length + 1e-4) for k in f]; deep[i] = sum(c0[k] * q for k, q in zip(f, w)) / sum(w)
    me = bpy.data.meshes.new("Puddle"); me.from_pydata([(x, y, .008) for x, y in zip(X.ravel(), Y.ravel())], [], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); c = me.color_attributes.new("Deep", "FLOAT_COLOR", "POINT").data; k = np.clip((deep - .02) / .28, 0, 1); k = k * k * (3 - 2 * k) * .74; [setattr(d, "color", (v, v, v, 1)) for d, v in zip(c, k)]
    m = bpy.data.materials.new("P_Puddle"); m.use_nodes = True; t = m.node_tree; b = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (.007, .008, .008, 1); b.inputs["Roughness"].default_value = .04; v = t.nodes.new("ShaderNodeVertexColor"); v.layer_name = "Deep"; t.links.new(v.outputs[0], b.inputs["Alpha"]); me.materials.append(m); o.data = me
    P = np.stack([X.ravel(), -Y.ravel()], 1) * 100
    def when(t, cam): q = S(code, P=P, T=t, F=F); me.normals_split_custom_set_from_vertices([(a, -b_, c_) for a, b_, c_ in q])
    return when


def hanging(o, name, x, y, z, yaw):
    """Cloth and chains, bent as they are at one moment. Only what is made of the right stuff moves."""
    slots = stir.swayed(name)[0]; me = o.data = o.data.copy(); on = {i for i, m in enumerate(me.materials) if m.name[2:].split(".")[0] in slots}; can = np.zeros(len(me.vertices), bool)
    for f in me.polygons:
        if f.material_index in on: can[list(f.vertices)] = True
    rest = np.array([v.co[:] for v in me.vertices]); L = rest * (100, -100, 100)
    how, top, long, far = stir.hangs(name, x, y, z, yaw, np.ptp(L[:, 2]))
    def when(t, cam): q = S("SWAY_MOVE", L=L, T=t, HOW=how, TOP=top, LONG=long, FAR=far) * (.01, -.01, .01); me.vertices.foreach_set("co", np.where(can[:, None], rest + q, rest).astype(np.float32).ravel()); me.update()
    return when


def alive(o, name, at):
    """A growth, breathing: the same sums as throb() and blight_materials() in build_lantern_row.py, but for the great heart's beat and the light in the veins, which stay as they are."""
    me = o.data = o.data.copy(); n = len(me.vertices); M = np.array(o.matrix_world); rest = np.array([v.co[:] for v in me.vertices]); turn = M[:3, :3] / np.linalg.norm(M[:3, 0]); flip = np.array((1, -1, 1)); own = np.linalg.norm(M[:3, 0])
    P = (rest @ M[:3, :3].T + M[:3, 3]) * flip * 100; N = np.array([v.normal[:] for v in me.vertices]) @ turn.T * flip
    of, much = np.full(n, "", object), np.zeros(n); mats = [m.name[2:].split(".")[0] for m in me.materials]; col = me.color_attributes.get("Col")
    for f in me.polygons:
        for l in f.loop_indices: v = me.loops[l].vertex_index; of[v] = mats[f.material_index]; much[v] = col.data[l].color[3] if col else 0
    growth, vein, soft, hung = of == "Growth", of == "BadVein", np.isin(of, ("BlightFlesh", "BlightSkin")), "Organ" in name; A = np.array(at) * flip * 100
    def when(t, cam):
        q = np.zeros((n, 3))
        for w, more in ((growth, 1.), (vein, breath.VEIN)):
            if w.any(): q[w] = S("GROWTH_MOVE", P=P[w], N=N[w], T=t, MORE=more, ALIVE=1.)
        if soft.any():
            p = P[soft]; k = (p @ (1, .6, 1.3)) / cave_life.CLENCH[2]; drawn = (.5 + .5 * np.sin(2 * np.pi * (t / cave_life.CLENCH[1] - k) + 1.7 * np.sin(k * 1.9 + t * .13))) ** cave_life.CLENCH[3]
            q[soft] = N[soft] * (((cave_life.REST_AT - drawn) * cave_life.CLENCH[0] + S("FILLED", P=p, T=t)[:, 0] * breath.WALL) * much[soft])[:, None]
        if hung: q += S("ORGAN_MOVE", P=P, A=A, T=t, ALIVE=1.)
        me.vertices.foreach_set("co", (rest + (q * flip * .01 / own) @ turn).astype(np.float32).ravel()); me.update()
    return when


def inside(l, x, y):
    """The lamp in an organ: what cave_life.through lets out of it, as bright as breath.beat says."""
    l.use_nodes = True; t = l.node_tree; e = next(n for n in t.nodes if n.type == "EMISSION"); full = l.energy; at = t.nodes.new("ShaderNodeValue").outputs[0]
    def m(o, *a): q = t.nodes.new("ShaderNodeMath"); q.operation = o; [t.links.new(v, q.inputs[i]) if hasattr(v, "node") else setattr(q.inputs[i], "default_value", v) for i, v in enumerate(a)]; return q.outputs[0]
    g, s = t.nodes.new("ShaderNodeNewGeometry"), t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(g.outputs["Incoming"], s.inputs[0]); X = (s.outputs[0], m("MULTIPLY", s.outputs[1], -1.), s.outputs[2])
    def dot(*k): r = m("MULTIPLY", at, k[3]); [r := m("ADD", r, m("MULTIPLY", v, c)) for v, c in zip(X, k)]; return r
    def step(v, a, c): q = t.nodes.new("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHSTEP"; q.inputs[1].default_value, q.inputs[2].default_value = a, c; t.links.new(v, q.inputs[0]); return q.outputs[0]
    n = m("DIVIDE", m("ADD", m("ADD", m("SINE", dot(5., 2., 3., .22)), m("SINE", dot(-3., 5.5, 2., -.17))), m("SINE", dot(2., -4., 6., .13))), 3.); v = m("ABSOLUTE", m("SINE", m("ADD", dot(9., 0., 7., 0.), m("MULTIPLY", m("SINE", dot(0., 4., 0., .11)), 3.))))
    t.links.new(m("MULTIPLY", m("ADD", m("MULTIPLY", step(n, -.42, .20), .9), .1), m("ADD", m("MULTIPLY", step(v, 0., .22), .45), .55)), e.inputs["Strength"])
    def when(T, cam): at.default_value = T; l.energy = full * (breath.DIM + (1 - breath.DIM) * breath.beat(x * 100, -y * 100, T))
    return when


if __name__ == "__main__":
    out, three = sys.argv[1], lambda k: tuple(float(v) for v in opt(k, "0,0,0").split(",")); at, to, near = three("--at"), three("--to"), opt("--near", 40.); os.makedirs(out, exist_ok=True)
    rows = [l.rstrip("\n") for l in open(kit.HERE + "/lantern_row.tsv") if l.strip()]; sc = kit.scene(); w = opt("--w", 960); kit.setup(sc, w, w * 9 // 16, opt("--spp", 24)); sc.render.use_persistent_data = opt("--n", 1) > 1; kit._preview.append(1); kit._eye[:] = (at, to); kit.HAZE = (.0085, .0052, .0045)
    mid = (V(at) + V(to)) / 2; moves, lights = [], []; skip = ("Cave_", "Ooze_City", "Fx_Ceiling", "Fx_Drips", "Fx_Plume", "Block")
    for q in (r.split("\t") for r in rows):
        if q[0] == "block": continue
        x, y, z = float(q[2]) / 100, -float(q[3]) / 100, float(q[4]) / 100; far = (V((x, y, z)) - mid).length
        if q[0] == "mesh" and not q[1].startswith(skip) and far < near * (3 if q[1][:3] in ("Te_", "Do_", "Ga_", "Go_", "In_", "Th_", "St_", "Ex_") else 1):
            ready(q[1]); o = kit.place(q[1], x, y, z, -float(q[5]), float(q[6]), sc.collection)
            if stir.swayed(q[1]): moves.append(hanging(o, q[1], *map(float, q[2:6])))
        elif q[0] == "light" and far < near: lights.append((x, y, z, tuple(map(float, q[5:8])), float(q[8]), float(q[9]) / 100, q[1]))
    bpy.context.view_layer.update()
    for o in [o for o in sc.collection.objects if o.type == "MESH" and {m.name[2:].split(".")[0] for m in o.data.materials if m} & {"Growth", "BadVein", "BlightFlesh", "BlightSkin"}]:
        n = o.data.name
        if n.startswith("Blight_"): o.visible_shadow = False
        if ("Growth" in n or n.startswith("Blight_")) and (o.location - V(at)).length < 30: moves.append(alive(o, n, o.location[:]))
    for n, x, y, z, yaw, (F, high) in stir.spots(rows, stir.read(kit.HERE + "/stir.tsv")) + [("Fx_Motes", 0., 0., 0., 0., (0., 0.))]:
        if n != "Fx_Motes" and (V((x / 100, -y / 100, z / 100)) - mid).length > near: continue
        ready(n)
        if stir.swayed(n): moves.append(hanging(kit.place(n, x / 100, -y / 100, z / 100, -yaw, high, sc.collection), n, x, y, z, yaw))
        elif n in ("Street_Grate", "Fall_Pool"): o = kit.place(n, x / 100, -y / 100, z / 100, -yaw, 1, sc.collection); moves += [puddle(o, F, "POOL_LEAN", 1.35)] if n == "Fall_Pool" else []
        elif n.startswith("Leak_"): o = kit.place(n, x / 100, -y / 100, z / 100, -yaw, 1, sc.collection); moves += [puddle(o, F)] if n == "Leak_Puddle" else []
        else: moves.append(flying(n, x, y, z, yaw, F, high, sc))
    for n, c, g, r in (("FxMote", (.42, .38, .32), .0, .9), ("FxSpore", (1, .42, .10), stir.SPORES["GLOW"], .8), ("FxLeak", (.30, .33, .33), .012, .05), ("FxFall", (.42, .46, .46), .03, .05)): simple(n, c, g, r)
    for x, y, z, c, pw, r, kind in lights: d = bpy.data.lights.new("l", "POINT"); d.color = c; d.energy = pw * 1.5; d.shadow_soft_size = r; o = bpy.data.objects.new("l", d); o.location = (x, y, z); sc.collection.objects.link(o); moves += [inside(d, x, y)] if kind == "Organ" else []
    cam = kit.camera(sc, at, to, opt("--lens", 22)); M = cam.matrix_world; right, up = M.col[0][:3], M.col[1][:3]; S.look((right[0], -right[1], right[2]), (up[0], -up[1], up[2])); exr = f"{out}/f.exr"; print("things that move:", len(moves))
    for i in range(opt("--from", 0), opt("--n", 1), opt("--step", 1)):
        t = opt("--t", 20.) + i / opt("--fps", 12.); [f(t, at) for f in moves]; bpy.context.view_layer.update(); sc.render.filepath = exr; bpy.ops.render.render(write_still=True); kit.grade(exr, f"{out}/{i:04d}.jpg", cam, [l for l in lights if (V(l[:3]) - V(at)).length > 5], exposure=opt("--ev", 2.0))
