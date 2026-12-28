"""Shows what a shot does to each surface, without Unreal: the real pictures, and the specks where the graphics card's own lines put them.
  python3 Art/impact_preview.py out.jpg"""
import math, os, random, sys
import bpy, cv2, numpy as np
from mathutils import Vector as V
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + "/../Content/Python", HERE + "/../Scripts"]
import impacts as I, shader
TEX, TMP, W, N = HERE + "/Textures/", "/tmp/impacts/", .72, 1024
os.makedirs(TMP, exist_ok=True); random.seed(7)
#        name, the kit's surface, how wide its picture is laid (m), marks, how old the burst is
SHOTS = [("Stone", "Ashlar", 8, .07), ("Brick", "Brick", 4 / 3, .07), ("Wood", "Planks", 2, .07), ("Metal", "Plate", 2, .035), ("Tile", "TileWhite", 2, .07), ("Earth", "Earth", 2, .09), ("Cloth", "Cloth", 2, .09), ("Blood", "Brick", 4 / 3, None)]


def piece(name, wide):
    """A square of a surface as wide as a panel."""
    p = cv2.imread(TEX + name + ".png"); n = max(8, round(p.shape[0] * W / wide)); y, x = p.shape[0] // 3, p.shape[1] // 3
    return cv2.resize(p[np.ix_((np.arange(n) + y) % p.shape[0], (np.arange(n) + x) % p.shape[1])], (N, N), interpolation=cv2.INTER_CUBIC).astype(np.float32)


def lay(b, n, r, kind, k, at, wide, turn):
    """Puts one mark on, as the decal does."""
    sheet, l, t, w, h = I.CELLS[kind][k]; B, D = cv2.imread(TEX + f"T_Fx{sheet}_B.png", -1), cv2.imread(TEX + f"T_Fx{sheet}_N.png"); H, Q = B.shape[:2]; s = np.s_[int(t * H):int((t + h) * H), int(l * Q):int((l + w) * Q)]; B, D = B[s].astype(np.float32), D[s].astype(np.float32)
    k_ = wide / 100 / W * N / B.shape[1]; c = B.shape[0] / 2; m = cv2.getRotationMatrix2D((c, c), turn, k_); m[:, 2] += np.array(at) * N - c; go = lambda q: cv2.warpAffine(q, m, (N, N), flags=cv2.INTER_AREA)
    B, D = go(B), go(D); a = B[..., 3:] / 255; b[:], n[:] = b * (1 - a) + B[..., :3] * a, n * (1 - a) + D * a; r[:] = r * (1 - a) + I.MARK[kind][1] * 255 * a


s = bpy.data.scenes[0]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
def material(name): m = bpy.data.materials.new(name); m.use_nodes = True; return m, m.node_tree, next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
def image(t, path, plain): i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(path); i.image.colorspace_settings.name = "Non-Color" if plain else "sRGB"; return i
def mesh(name, vs, faces, mat, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], faces); me.materials.append(mat); o = bpy.data.objects.new(name, me); s.collection.objects.link(o)
    if uv: q = me.uv_layers.new(name="UVMap").data; [setattr(q[l.index], "uv", uv[l.vertex_index]) for l in me.loops]
    return o
eye = V((0, -4.6, .1))
for j, (kind, surface, wide, age) in enumerate(SHOTS):
    cx, cz = (j % 4 - 1.5) * (W + .05), (.5 - j // 4) * (W + .05); b, n, r = piece(f"T_{surface}_B", wide), piece(f"T_{surface}_N", wide), piece(f"T_{surface}_R", wide)[..., 2:]
    if kind == "Blood": lay(b, n, r, "Blood", 1, (.5, .48), 68, 20); lay(b, n, r, "Brick", 1, (.47, .46), 18, 0)
    else:
        for i, at in enumerate(((.24, .30), (.72, .70), (.30, .78), (.5, .5))): lay(b, n, r, kind, i % len(I.CELLS[kind]), at, I.MARK[kind][0], 90 if kind == "Wood" else random.uniform(0, 360))
        if kind in ("Stone", "Brick", "Tile", "Metal"): lay(b, n, r, "Scrape", 0, (.78, .26), I.MARK["Scrape"][0], 62)
    n[..., 1] = 255 - n[..., 1]                                        # (Blender's green points the other way)
    for q, x in (("B", b), ("N", n), ("R", np.repeat(r, 3, 2))): cv2.imwrite(f"{TMP}{j}{q}.png", np.clip(x, 0, 255).astype(np.uint8))
    m, t, p = material("w%d" % j); L = t.links.new; L(image(t, f"{TMP}{j}B.png", False).outputs[0], p.inputs["Base Color"]); L(image(t, f"{TMP}{j}R.png", True).outputs[0], p.inputs["Roughness"]); nm = t.nodes.new("ShaderNodeNormalMap"); L(image(t, f"{TMP}{j}N.png", True).outputs[0], nm.inputs["Color"]); L(nm.outputs[0], p.inputs["Normal"])
    h = W / 2; mesh("wall", [(cx - h, 0, cz - h), (cx + h, 0, cz - h), (cx + h, 0, cz + h), (cx - h, 0, cz + h)], [(0, 1, 2, 3)], m, [(0, 0), (1, 0), (1, 1), (0, 1)])
    if age is None: continue
    look = (V((cx, 0, cz)) - eye).normalized(); q = shader.specks(kind, age, .1 * j + .13, (0., -1., 0.), tuple(look))[1:]
    for half, colour in enumerate(I.BURST[kind][10:12]):
        m, t, p = material("c"); p.inputs["Base Color"].default_value = p.inputs["Emission Color"].default_value = (*colour, 1); p.inputs["Emission Strength"].default_value = I.BURST[kind][9]; p.inputs["Roughness"].default_value = .7
        g = [c for i, c in enumerate(q) if ((i + 1) * .4142 % 1 > .5) == half]; mesh("chips", [(cx + p_[0] / 100, p_[1] / 100, cz + p_[2] / 100) for c in g for p_ in c], [tuple(range(i, i + 4)) for i in range(0, 4 * len(g), 4)], m)
    colour, big, thick = I.DUST[kind]; g = age / .9; d = (7 + 38 * g ** .5) * big / 100 / 2; u = look.cross(V((0, 0, 1))).normalized(); w = u.cross(look); at = V((cx, -(.04 + .25 * g ** .5), cz)); m, t, p = material("d"); L = t.links.new
    sp, k = t.nodes.new("ShaderNodeSeparateColor"), t.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = 1.3 * thick * (1 - g) ** 1.6; L(image(t, TEX + "T_FxPuff_R.png", True).outputs[0], sp.inputs[0]); L(sp.outputs[j % 3], k.inputs[0]); L(k.outputs[0], p.inputs["Alpha"]); p.inputs["Base Color"].default_value = (*colour, 1); p.inputs["Roughness"].default_value = 1; p.inputs["Emission Color"].default_value = (*colour, 1); p.inputs["Emission Strength"].default_value = .09
    mesh("dust", [at - u * d - w * d, at + u * d - w * d, at + u * d + w * d, at - u * d + w * d], [(0, 1, 2, 3)], m, [(0, 0), (1, 0), (1, 1), (0, 1)])
for at, power, colour, size in (((-2.2, -2.2, 1.7), 150, (1, .80, .58), .25), ((2.6, -3., -.4), 40, (.6, .75, 1), .8)):
    l = bpy.data.lights.new("l", "AREA"); l.energy, l.color, l.size = power, colour, size; o = bpy.data.objects.new("l", l); o.location = at; o.rotation_euler = (V((0, 0, 0)) - V(at)).to_track_quat("-Z", "Y").to_euler(); s.collection.objects.link(o)
c = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", c); o.location = eye; o.rotation_euler = (V((0, 0, 0)) - eye).to_track_quat("-Z", "Y").to_euler(); c.lens = 50; s.collection.objects.link(o); s.camera = o
s.render.engine = "CYCLES"; s.cycles.samples = 40; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = 2000, 1010; s.render.image_settings.file_format = "JPEG"; s.render.image_settings.quality = 92; s.view_settings.exposure = .6; c.angle = 2 * math.atan((2 * W + .12) / 4.6)
s.render.filepath = os.path.abspath(sys.argv[1]); bpy.ops.render.render(write_still=True)
