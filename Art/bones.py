"""The dead Delvers you can search: Flick's skeleton (UA Dungeon skeleton 2.0) in what is left of a Delver's coat, boots and kit. Metres, on 0,0,0; the sitting
one faces +X. The pack itself stays out of the repository: unpack it and give the folder, with lying.fbx, sitting.fbx, standing.fbx, color.png, normal.png and spec.png
(the last with its gloss in alpha) in it.   python3 Art/bones.py FOLDER export | render OUT.jpg
Makes Art/Models/SM_Bones_*.fbx and T_Bones_*.png. Which lie where is in Content/Python/loose.py."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import held, kit, bpy, numpy as np
from kit import P, V
FROM = sys.argv[1]
TALL = .91                                                             # the pack's is nearly two metres
MODELS = kit.HERE + "/Models/"
POSES = ("standing", "lying", "sitting")


def poses():
    """{pose: {bone: corners in the world, facing +X}}, and {bone: its mesh}."""
    got, shapes = {}, {}
    for n in POSES:
        was = set(bpy.data.objects); bpy.ops.wm.fbx_import(filepath=f"{FROM}/{n}.fbx"); bpy.context.view_layer.update(); mine = [o for o in bpy.data.objects if o not in was]; got[n] = {}
        for o in mine:
            if o.type == "MESH":
                b = o.name.split(".")[0].rstrip("0123456789").replace("fore_hand", "fore_arm").replace("up_hand", "up_arm"); q = np.array([o.matrix_world @ v.co for v in o.data.vertices])
                got[n][b] = np.stack([-q[:, 1], q[:, 0], q[:, 2]], 1) * TALL
                if n == "standing": shapes[b] = o.data
        for o in mine: bpy.data.objects.remove(o)
        every = np.concatenate(list(got[n].values()))
        if every[:, 2].max() - every[:, 2].min() > 10:                 # it came in as centimetres
            for b in got[n]: got[n][b] = got[n][b] / 100.
    return got, shapes


def moved(a, b):
    """How a bone got from corners a to corners b: (turn, shift)."""
    p, q = a.mean(0), b.mean(0); u, _, w = np.linalg.svd((a - p).T @ (b - q)); d = np.sign(np.linalg.det(w.T @ u.T)); r = w.T @ np.diag([1, 1, d]) @ u.T
    assert np.abs((a - p) @ r.T + q - b).max() < .02; return r, q - r @ p


def turned(q, about, axis, deg):
    from mathutils import Matrix
    r = np.array(Matrix.Rotation(math.radians(deg), 3, axis)); return (q - about) @ r.T + about


def rest(q, z=0.): return q + (0, 0, z - q[:, 2].min())


class Clothes:
    """Drawn on the skeleton standing up, then carried along by whichever bone wears them. What would go through the floor lies on it instead."""
    def __init__(s, p, stand, now): s.p, s.stand, s.now, s.r = p, stand, now, random.Random(p.name)
    def carry(s, bone, q):
        r, t = moved(s.stand[bone], s.now[bone]); q = np.array(q, float) @ r.T + t; mid = s.now[bone].mean(0); low = q[:, 2] < .006
        out = q[:, :2] - mid[:2]; far = np.maximum(np.linalg.norm(out, axis=1, keepdims=True), .02); q[:, :2] += np.where(low[:, None], out / far * np.clip(-q[:, 2:], 0, .22), 0); q[low, 2] = .006 + .010 * np.abs(np.sin(q[low, 0] * 37 + q[low, 1] * 23)); return q
    def sheet(s, bone, rows, mat, shade=.6, holes=0, torn=0., sag=0.):
        """rows of the same number of corners, top to bottom. holes: how many; torn: how much of its length the hem has lost at worst; sag: how far it has sunk on to the bone."""
        n, k, r, f = len(rows), len(rows[0]), s.r, 2; q = np.array(rows, float); up = lambda q: np.stack([(q[int(i)] * (1 - i % 1) + q[min(int(i) + 1, len(q) - 1)] * (i % 1)) for i in np.arange(0, len(q) - 1 + 1e-6, 1 / f)])
        q = up(np.swapaxes(up(np.swapaxes(q, 0, 1)), 0, 1)); n, k, _ = q.shape; q = s.carry(bone, q.reshape(-1, 3))
        if sag: m = s.now[bone].mean(0); a = s.now[bone]; d = np.linalg.svd(a - m)[2][0]; axis = m + ((q - m) @ d)[:, None] * d; high = np.maximum(q[:, 2] - axis[:, 2], 0); q[:, 2] -= high * sag
        q = q.reshape(n, k, 3); shut = np.allclose(q[:, 0], q[:, -1])
        if holes or torn:
            j = np.array([[[r.gauss(0, .0016) for _ in range(3)] for _ in range(k)] for _ in range(n)]); j[0] = 0; j[:, -1] = j[:, 0] if shut else j[:, -1]; q = q + j; q[..., 2] = np.maximum(q[..., 2], .004)
        d = np.cross(np.gradient(q, axis=0), np.gradient(q, axis=1)); d /= np.maximum(np.linalg.norm(d, axis=2, keepdims=True), 1e-9); back = q + d * .0016   # its other side, a thread's width away, so that each is smooth by itself
        blobs = [(r.uniform(.15, 1.) * n, r.uniform(0, 1) * k, r.uniform(.6, 2.2), r.uniform(.6, 1.8)) for _ in range(holes)]; waves = [(r.uniform(.5, 1), w, r.uniform(0, 6.3)) for w in (2, 5, 11, 23)]
        lost = lambda c: torn * sum(h * abs(math.sin(w * c * 3.14 + o)) for h, w, o in waves) / 2.2
        for i in range(n - 1):
            for j in range(k - 1):
                c = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
                for t in ((c,) if not (holes or torn) else (c[:3], [c[0], c[2], c[3]]) if (i + j) % 2 else (c[:2] + c[3:], c[1:])):
                    y, x = sum(a for a, _ in t) / len(t), sum(b for _, b in t) / len(t)
                    if y / (n - 1) > 1 - lost(x / k) or any(((y - a) / u) ** 2 + ((x - b) / v) ** 2 < 1 for a, b, u, v in blobs): continue
                    s.p.face([tuple(q[a][b]) for a, b in t], mat, shade, True, both=False); s.p.face([tuple(back[a][b]) for a, b in t[::-1]], mat, shade, True, both=False)
    def coat(s):
        c = s.stand["chest"]; lo, hi = c.min(0), c.max(0); mid = (lo + hi) / 2; rows = []; deep, wide = (hi[0] - lo[0]) / 2 + .022, (hi[1] - lo[1]) / 2 + .026
        for i in range(13):                                            # from the collar down to the hips, open in front
            t = i / 12; w = 1 - .42 * max(0, .16 - t) / .16; rows.append([(mid[0] + math.cos(a) * deep * w * (1 + .05 * math.sin(a * 7 + i * .4)), mid[1] + math.sin(a) * wide * w * (1 + .05 * math.sin(a * 9 + i * .3)), hi[2] - .01 - t * (hi[2] - lo[2])) for a in np.linspace(math.radians(62), math.radians(298), 27)])
        s.sheet("chest", rows, "Wool", .55, 7, .22)
        c = s.stand["pelvis"]; lo, hi = c.min(0), c.max(0); mid = (lo + hi) / 2; rows = []
        for i in range(12):                                            # and its skirts
            t = i / 11; rows.append([(mid[0] + math.cos(a) * (.13 + .10 * t) * (1 + .10 * t * math.sin(a * 11 + i * .2)), mid[1] + math.sin(a) * (.175 + .10 * t) * (1 + .10 * t * math.sin(a * 13)), hi[2] + .05 - t * .52) for a in np.linspace(math.radians(78), math.radians(282), 27)])
        s.sheet("pelvis", rows, "Wool", .5, 6, .45)
    def round_(s, bone, top, end, wide, mat, shade, holes=3, torn=.3, n=14):
        """A sleeve or a leg along a bone, from a part of its length to another."""
        q = s.stand[bone]; a, b = q[q[:, 2] > q[:, 2].max() - .03].mean(0), q[q[:, 2] < q[:, 2].min() + .03].mean(0); rows = []
        for i in range(8):
            t = top + (end - top) * i / 7; m = a + (b - a) * t; rows.append([m + (math.cos(u) * wide * (1 + .10 * math.sin(u * 3 + i)), math.sin(u) * wide * (1 + .10 * math.sin(u * 2 + i * .8)), 0) for u in np.linspace(0, 2 * math.pi, n)]); rows[-1][-1] = rows[-1][0]
        s.sheet(bone, rows, mat, shade, holes, torn, .45)
    def boot(s, side):
        foot, calf = s.stand[side + "_foot"], s.stand[side + "_calf"]; lo, hi = foot.min(0), foot.max(0); y = foot[:, 1]; fx = foot[:, 0]; L = hi[0] - lo[0]
        line = lambda x: float(np.mean(y[np.abs(fx - x) < .03])); p = P(s.p.name); rows = []
        for t, w, h in ((-.055, .001, .002), (-.05, .022, .045), (.02, .036, .085), (.15, .040, .105), (.32, .042, .100), (.50, .046, .080), (.70, .052, .062), (.88, .048, .052), (1.0, .034, .042), (1.06, .018, .030), (1.075, .001, .002)):
            x = lo[0] + t * L; m = line(min(max(x, lo[0] + .02), hi[0] - .02)); rows.append([(x, m + math.cos(a) * w, lo[2] - .012 + max(0, .5 + .5 * math.sin(a)) * h * 1.02) for a in np.linspace(0, 2 * math.pi, 17)])
        s.sheet(side + "_foot", rows, "Leather", .55)
        a = calf[calf[:, 2] < calf[:, 2].min() + .03].mean(0); base = lo[2] + .05; rows = [[(a[0] + math.cos(u) * w * 1.12, a[1] + math.sin(u) * w, z) for u in np.linspace(0, 2 * math.pi, 17)] for i, (z, w) in enumerate(((base, .046), (base + .04, .045), (base + .08, .048), (base + .12, .053), (base + .16, .057), (base + .19, .059), (base + .20, .060)))]
        s.sheet(side + "_calf", rows, "Leather", .5)


def hat(p, at, tip=0.):
    x, y, z = at; k = math.sin(math.radians(tip)); p.tube([(x, y, z + .004), (x - .008 * k, y, z + .012)], .148, "Wool", 28, .4); p.tube([(x, y, z + .01), (x + .01, y, z + .07), (x + .012, y, z + .105), (x + .012, y, z + .112)], [.092, .090, .080, .045], "Wool", 24, .45); p.tube([(x, y, z + .014), (x + .003, y, z + .034)], .094, "Leather", 24, .5)
def satchel(p, at, yaw):
    x, y, z = at; c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); go = lambda a, b, h: (x + a * c - b * s, y + a * s + b * c, z + h)
    p.box(go(0, 0, .050), (.30, .22, .09), "Leather", (0, 0, yaw), .02, shade=.7); p.box(go(0, -.03, .099), (.31, .17, .012), "Leather", (0, 0, yaw), .004, shade=.85); [p.box(go(a, -.085, .106), (.022, .07, .006), "Leather", (0, 0, yaw), .002, shade=.5) for a in (-.08, .08)]; [p.box(go(a, -.105, .110), (.028, .020, .006), "OldBrass", (0, 0, yaw), .002) for a in (-.08, .08)]
    p.tube([go(-.15, 0, .07), go(-.22, .07, .012), (go(-.20, .22, .010)), go(-.02, .30, .010), go(.17, .24, .010), go(.21, .10, .012), go(.15, 0, .07)], .009, "Leather", 8, .55)
def lantern(p, at, yaw):
    """On its side, out for good."""
    x, y, z = at; c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); go = lambda a, b=0., h=0.: (x + a * c - b * s, y + a * s + b * c, z + .062 + h)
    p.tube([go(-.11), go(-.085)], .060, "Iron", 18, .5); p.tube([go(-.085), go(-.06)], [.058, .040], "OldBrass", 18, .6); p.tube([go(.07), go(.09), go(.12), go(.15)], [.056, .058, .038, .020], "Iron", 18, .5); [p.tube([go(-.09, .05 * math.cos(a), .05 * math.sin(a)), go(.075, .05 * math.cos(a), .05 * math.sin(a))], .0045, "Iron", 6, .5) for a in (.8, 2.4, 3.9, 5.5)]
    p.tube([go(-.06), go(-.03)], .012, "Dark", 8); p.tube([go(.10, .05), go(.16, .09, -.03), go(.22, .03, -.052), go(.20, -.06, -.052), go(.10, -.05)], .004, "Iron", 6, .5)


def body(name, got, shapes):
    now = dict(got["sitting" if name == "Bones_Sitting" else "lying"]); now = {b: q.copy() for b, q in now.items()}; low = min(q[:, 2].min() for q in now.values()); mid = now["pelvis"].mean(0) if name == "Bones_Sitting" else (now["pelvis"].mean(0) + now["chest"].mean(0)) / 2; now = {b: q - (mid[0], mid[1], low + .004) for b, q in now.items()}
    if name != "Bones_Sitting": now = {b: np.stack([-q[:, 0], -q[:, 1], q[:, 2]], 1) for b, q in now.items()}   # head towards +X
    p, flip = P(name), name == "Bones_Scattered"; wear = Clothes(p, got["standing"], now)
    if flip:                                                           # something has been at this one: the skull has rolled, an arm is off and a shin is turned out
        h = now["head"].mean(0); near = now["neck"].mean(0); shift = np.array((.10, -.26, 0)); q = turned(turned(now["head"], h, "X", 74), h, "Z", 35) + shift; now["head"] = rest(q, .002); j = now["jaw"].mean(0); now["jaw"] = rest(turned(now["jaw"], j, "Z", 130) + (.02, .16, 0), .002)
        k = now["left_fore_arm"].mean(0); [now.__setitem__(b, turned(now[b], k, "Z", 58) + (-.16, .13 * np.sign(k[1]), 0)) for b in ("left_fore_arm", "left_hand")]; both = min(now[b][:, 2].min() for b in ("left_fore_arm", "left_hand")); [now.__setitem__(b, now[b] - (0, 0, both - .002)) for b in ("left_fore_arm", "left_hand")]
        q = now["right_calf"]; k = q[np.argmin(np.linalg.norm(q - now["right_thigh"].mean(0), axis=1))]; [now.__setitem__(b, turned(now[b], k, "Z", 34 * np.sign(k[1]))) for b in ("right_calf", "right_foot")]
    wear.coat(); [wear.boot(s) for s in ("left", "right")]; [wear.round_(s + "_up_arm", .02, .92, .046, "Wool", .5) for s in ("left", "right")]; [wear.round_(s + "_thigh", .06, 1., .072, "Canvas", .32) for s in ("left", "right")]
    if name != "Bones_Scattered": wear.round_("right_fore_arm", .0, .6, .042, "Wool", .5)
    wear.round_("left_calf", .0, .5, .058, "Canvas", .32, 4, .5)
    top = now["head"].mean(0)
    if name == "Bones_Lying": hat(p, (top[0] + .20, top[1] - .30, 0)); satchel(p, (.44, .52, 0), 20); lantern(p, (.36, -.62, 0), 70)
    elif name == "Bones_Sitting": hat(p, (.34, -.52, 0)); satchel(p, (.20, .50, 0), -70)
    else: hat(p, (.95, .36, 0)); lantern(p, (-.62, .62, 0), 200)
    me = p.mesh(); gear = bpy.data.objects.new("gear", me); parts = [gear]; bpy.context.scene.collection.objects.link(gear)
    for b, q in now.items():
        if b.endswith("_foot"): continue                               # in the boots
        m = shapes[b].copy(); m.vertices.foreach_set("co", q.astype(np.float32).ravel()); m.uv_layers[0].name = "UVMap"; m.materials.clear(); [m.color_attributes.remove(a) for a in list(m.color_attributes)]; m.materials.append(bpy.data.materials.get("M_Bones") or skin()); m.normals_split_custom_set([(0, 0, 0)] * len(m.loops)); m.shade_smooth(); m.color_attributes.new("Col", "BYTE_COLOR", "CORNER"); m.update()
        o = bpy.data.objects.new(b, m); bpy.context.scene.collection.objects.link(o); parts.append(o)
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in parts]; bpy.context.view_layer.objects.active = gear; bpy.ops.object.join(); gear.name = gear.data.name = "SM_" + name; gear.data.validate()
    if flip:
        import bmesh; b = bmesh.new(); b.from_mesh(gear.data); [setattr(v.co, "y", -v.co.y) for v in b.verts]; bmesh.ops.reverse_faces(b, faces=b.faces); b.to_mesh(gear.data); b.free()
    return gear


def skin():
    """Only for pictures: Unreal has its own (bodies.py)."""
    m = bpy.data.materials.new("M_Bones"); m.use_nodes = True; t = m.node_tree; s = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); pic = lambda k, data: (lambda n: (setattr(n, "image", bpy.data.images.load(MODELS + f"T_Bones_{k}.png")), data and setattr(n.image.colorspace_settings, "name", "Non-Color"), n)[2])(t.nodes.new("ShaderNodeTexImage"))
    t.links.new(pic("B", 0).outputs[0], s.inputs["Base Color"]); sep = t.nodes.new("ShaderNodeSeparateColor"); t.links.new(pic("R", 1).outputs[0], sep.inputs[0]); t.links.new(sep.outputs[0], s.inputs["Roughness"])
    c = t.nodes.new("ShaderNodeSeparateColor"); j = t.nodes.new("ShaderNodeCombineColor"); i = t.nodes.new("ShaderNodeInvert"); n = t.nodes.new("ShaderNodeNormalMap"); t.links.new(pic("N", 1).outputs[0], c.inputs[0]); t.links.new(c.outputs[0], j.inputs[0]); t.links.new(c.outputs[1], i.inputs["Color"]); t.links.new(i.outputs[0], j.inputs[1]); t.links.new(c.outputs[2], j.inputs[2]); t.links.new(j.outputs[0], n.inputs["Color"]); t.links.new(n.outputs[0], s.inputs["Normal"]); return m


def pictures():
    """Its own colours, darker and dirtier for lying in the wet so long; relief the way Unreal reads it; how rough it is, from its gloss."""
    import cv2
    c = cv2.imread(FROM + "/color.png").astype(np.float32) / 255; grey = c.mean(2, keepdims=True); c = grey + (c - grey) * .72; c = c ** 1.25 * .82; c *= .72 + .28 * np.clip(grey * 1.9, 0, 1); cv2.imwrite(MODELS + "T_Bones_B.png", np.clip(c * 255 + .5, 0, 255).astype(np.uint8))
    n = cv2.imread(FROM + "/normal.png"); n[..., 1] = 255 - n[..., 1]; cv2.imwrite(MODELS + "T_Bones_N.png", n)
    g = cv2.resize(cv2.imread(FROM + "/spec.png", -1)[..., 3], (1024, 1024), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; r = np.zeros((1024, 1024, 3), np.uint8); r[..., 2] = np.clip((1 - g * 2.) * 255, 110, 240); cv2.imwrite(MODELS + "T_Bones_R.png", r)


NAMES = ("Bones_Lying", "Bones_Sitting", "Bones_Scattered")
if __name__ == "__main__":
    sc = kit.scene(); pictures() if sys.argv[2] == "export" else None; got, shapes = poses(); made = [body(n, got, shapes) for n in NAMES]
    for o in made: c = np.array([v.co for v in o.data.vertices]); print(o.name, sum(len(f.vertices) - 2 for f in o.data.polygons), "triangles", c.min(0).round(3), c.max(0).round(3), [m.name for m in o.data.materials])
    if sys.argv[2] == "export":
        for o in made: bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.export_scene.fbx(filepath=f"{MODELS}{o.name}.fbx", use_selection=True, object_types={"MESH"}, mesh_smooth_type="FACE", colors_type="LINEAR", bake_anim=False, path_mode="STRIP")
    else:
        import cv2
        w, h = 640, 520; kit.setup(sc, w, h, 24); out = []; [o.__setattr__("hide_render", True) for o in made]; g = P("Floor"); g.face([(-6, -6, 0), (6, -6, 0), (6, 6, 0), (-6, 6, 0)], "Cobble", 1., out=(0, 0, -9)); q = bpy.data.objects.new("g", g.mesh()); sc.collection.objects.link(q); bpy.data.worlds[-1].node_tree.nodes["Background"].inputs[0].default_value = (.03, .03, .035, 1)
        for at, col, e in (((1.6, -1.4, 1.8), (1, .75, .5), 90), ((1.2, 1.8, 1.6), (.6, .75, 1), 50), ((-1.5, -.6, 1.9), (1, .85, .7), 40)): d = bpy.data.lights.new("l", "POINT"); d.color = col; d.energy = e; d.shadow_soft_size = .15; l = bpy.data.objects.new("l", d); l.location = at; sc.collection.objects.link(l)
        for o in made:
            o.hide_render = False; mid = (.1, 0, .35) if "Sit" in o.name else (-.05, 0, .1)
            for at in ((1.5, -1.9, 1.5), (-.2, -.5, 2.9)):
                cam = kit.camera(sc, at, mid, 34); sc.render.filepath = "/tmp/bo.exr"; bpy.ops.render.render(write_still=True); kit.grade("/tmp/bo.exr", "/tmp/bo.jpg", cam, [], False, 3.); out.append(cv2.imread("/tmp/bo.jpg"))
            o.hide_render = True
        cv2.imwrite(sys.argv[3], np.vstack([np.hstack(out[k::2]) for k in (0, 1)]), [cv2.IMWRITE_JPEG_QUALITY, 90])
