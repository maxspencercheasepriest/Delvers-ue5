"""Weapons, modelled in Blender by script from the concept sheets. Lengths in metres, muzzle along +X, up +Z, origin at the grip.
Sides carry the concept art itself, so engraving and wear come through; tops and hidden faces use plain walnut, steel and brass.
  python3 Art/weapons.py render out.jpg     three views        python3 Art/weapons.py export     FBX parts for Unreal"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, bpy, cv2, numpy as np
from kit import P, V, pi, sin, cos
HERE = kit.HERE; X0, Y0, CW, CH = 40, 92, 2112, 372; K = 1.25 / 2092  # crop of the sheet; metres per pixel
W = lambda x, y: ((x - 600) * K, (245 - y) * K)
def textures():
    import textures as T  # also refreshes the kit's own maps
    im = cv2.imread(HERE + "/Source/Rifle_Sheet.png")[Y0:Y0 + CH, X0:X0 + CW]; a = cv2.resize(im, (2048, 512), interpolation=cv2.INTER_CUBIC).astype(float) / 255; a = np.clip(a * .98, 0, 1)
    l = cv2.GaussianBlur(a.mean(2), (0, 0), 1.2); h = l - cv2.GaussianBlur(l, (0, 0), 20); gx, gy = np.gradient(h, axis=1) * 4, np.gradient(h, axis=0) * 4; n = np.dstack([-gx, -gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    w = lambda k, v: cv2.imwrite(f"{T.OUT}/T_RifleArt_{k}.png", (np.clip(v, 0, 1) * 255).astype(np.uint8)); w("B", a); w("N", (n * .5 + .5)[..., ::-1]); w("R", .46 - .5 * h)
    g = T.noise(5, 260, .9, 1, .05); T.save("Walnut", T.ramp(.7 * g + .3 * T.big, (.022, .010, .006), (.085, .037, .018), (.17, .078, .038)), g, .42 + .2 * (g - .5), 1.6)
    s = .6 * T.mid + .4 * T.fine; T.save("Gunmetal", T.ramp(s, (.020, .019, .018), (.055, .050, .045), (.12, .10, .085)), .5 * T.fine + .3 * T.mid, .34 + .25 * (s - .5), 1.0); T.save("Brass", T.ramp(s, (.06, .035, .015), (.24, .15, .06), (.42, .29, .13)), .4 * T.fine, .36 + .3 * (s - .5), 1.0)
kit.MATS.update(RifleArt=(1, .35, 0), Vial=(1, 0, 0), Walnut=(.35, 0, 0), Gunmetal=(.3, .85, 0), Brass=(.3, .85, 0))
_m = kit.material
def material(n):
    if n != "Vial": return _m(n)
    m = bpy.data.materials.get("M_Vial")
    if m: return m
    m = bpy.data.materials.new("M_Vial"); m.use_nodes = True; t = m.node_tree; b = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED"); i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(kit.TEX + "T_RifleArt_B.png", check_existing=True)
    t.links.new(i.outputs[0], b.inputs["Base Color"]); t.links.new(i.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.1; b.inputs["Roughness"].default_value = .08; return m
kit.material = material
uv = lambda p: ((p[0] / K + 600 - X0) / CW, 1 - (245 - p[2] / K - Y0) / CH)
def skin(p, pts, mat, shade=1., art=True, smooth=True, force=None, out=None):
    """One face: concept art if it looks sideways, plain material if it looks up, down or along."""
    a, b, c = V(pts[0]), V(pts[1]), V(pts[2]); n = (b - a).cross(c - a)
    if n.length < 1e-14: n = (V(pts[2]) - a).cross(V(pts[-1]) - a)
    side = n.length > 0 and abs(n.normalized().y) > .52
    if force: p.face(pts, force, shade, smooth, [uv(q) for q in pts], out=out)
    elif art and side: p.face(pts, "RifleArt", shade, smooth, [uv(q) for q in pts], out=out)
    else: p.face(pts, mat, shade, smooth, out=out)
def loft(p, st, mat, n=20, e=2.6, art=True, force=None):
    """st = [(px, top, bottom, half width m)]. Rounded cross-sections joined up; e is how square they are."""
    R = []
    for x, t, b, w in st:
        X, zt = W(x, t); _, zb = W(x, b); c, h = (zt + zb) / 2, (zt - zb) / 2; f = lambda v: math.copysign(abs(v) ** (2 / e), v); R.append([(X, w * f(cos(2 * pi * i / n + pi / n)), c + h * f(sin(2 * pi * i / n + pi / n))) for i in range(n)])
    C = [sum((V(q) for q in r), V((0, 0, 0))) / n for r in R]
    for k, (A, B) in enumerate(zip(R, R[1:])):
        for i in range(n): j = (i + 1) % n; skin(p, [A[i], A[j], B[j], B[i]], mat, 1, art, True, force, (C[k] + C[k + 1]) / 2)
    skin(p, R[0], mat, .8, False, out=C[1]); skin(p, R[-1], mat, .8, False, out=C[-2])
def rod(p, x0, x1, y, r, mat, n=18, art=True, r1=None, force=None): r1 = r1 or r; loft(p, [(x0, y - r / K, y + r / K, r), (x1, y - r1 / K, y + r1 / K, r1)], mat, n, 2, art, force)
def plate(p, poly, hw, mat, bev=.0018, art=True):
    """Flat-sided part cut from a side-view outline (pixels, clockwise)."""
    q = [W(*a) for a in poly]; n = len(q); sg = 1 if sum(q[i][0] * q[(i + 1) % n][1] - q[(i + 1) % n][0] * q[i][1] for i in range(n)) > 0 else -1; cx, cz = sum(a[0] for a in q) / n, sum(a[1] for a in q) / n; inn = [(x + (cx - x) * bev / max(.004, math.hypot(cx - x, cz - z)), z + (cz - z) * bev / max(.004, math.hypot(cx - x, cz - z))) for x, z in q]
    skin(p, [(x, -hw, z) for x, z in inn], mat, 1, art, False, None, (cx, 0, cz)); skin(p, [(x, hw, z) for x, z in inn], mat, 1, art, False, None, (cx, 0, cz))
    for i in range(n):
        j = (i + 1) % n
        for s in (-1, 1): f = [(q[i][0], s * (hw - bev), q[i][1]), (q[j][0], s * (hw - bev), q[j][1]), (inn[j][0], s * hw, inn[j][1]), (inn[i][0], s * hw, inn[i][1])]; p.face(f, mat, 1.25, out=((q[i][0] + q[j][0]) / 2 - (q[j][1] - q[i][1]) * sg, 0, (q[i][1] + q[j][1]) / 2 + (q[j][0] - q[i][0]) * sg))
        p.face([(q[i][0], -hw + bev, q[i][1]), (q[j][0], -hw + bev, q[j][1]), (q[j][0], hw - bev, q[j][1]), (q[i][0], hw - bev, q[i][1])], mat, 1, out=((q[i][0] + q[j][0]) / 2 - (q[j][1] - q[i][1]) * sg, 0, (q[i][1] + q[j][1]) / 2 + (q[j][0] - q[i][0]) * sg))
def wire(p, pts, r, mat): p.tube([(W(x, y)[0], 0, W(x, y)[1]) for x, y in pts], r, mat, 10)
SIGHT = .0915                                                                                                                       # height of the line you look along
def sights(p):
    """Raised ladder at the back with a notch, ringed post at the front: tall enough to see over the ichor vial."""
    b = lambda x, y0, y1, z0, z1, t, m="Gunmetal", v=.0004: p.box((x, (y0 + y1) / 2, (z0 + z1) / 2), (t, y1 - y0, z1 - z0), m, bev=v, shade=1.)
    x = W(884, 0)[0]; b(x, -.0115, .0115, .0600, .0690, .0100, v=.0010); [b(x, s * .0092 - .0014, s * .0092 + .0014, .0680, .0850, .0024) for s in (-1, 1)]; b(x, -.0106, .0106, .0838, .0886, .0026)
    for s in (-1, 1): y = sorted((s * .0017, s * .0106)); b(x, *y, .0880, SIGHT + .0002, .0026)
    p.tube([(x, -.0125, .0660), (x, .0125, .0660)], .0022, "Brass", 12)
    x = W(2091, 0)[0]; b(x, -.0040, .0040, .0590, .0690, .0180, v=.0010); b(x, -.0016, .0016, .0680, .0830, .0060); b(x, -.00075, .00075, .0800, SIGHT, .0040, "Brass", .0002)
    n = 28; p.tube([(x, .0092 * cos(2 * pi * i / n), SIGHT + .0092 * sin(2 * pi * i / n)) for i in range(n + 1)], .0011, "Gunmetal", 10)
def body(p):
    loft(p, [(46, 236, 447, .0205), (60, 231, 451, .0225), (100, 226, 438, .0225), (180, 218, 402, .0220), (260, 211, 366, .0210), (340, 207, 330, .0195), (400, 206, 304, .0182), (425, 210, 295, .0176), (450, 211, 284, .0172), (490, 200, 268, .0168), (530, 183, 256, .0168), (572, 164, 246, .0172)], "Walnut", 24, 2.5)
    loft(p, [(40, 240, 446, .0195), (50, 233, 452, .0215)], "Gunmetal", 24, 2.6, False)                                          # butt plate
    plate(p, [(560, 170), (585, 146), (612, 129), (640, 128), (672, 137), (705, 145), (738, 139), (756, 126), (778, 128), (790, 148), (790, 226), (586, 244)], .0178, "Gunmetal")
    loft(p, [(786, 154, 226, .0182), (900, 154, 222, .0186), (1040, 154, 217, .0182), (1200, 154, 211, .0176), (1400, 154, 204, .0168), (1600, 155, 198, .0160), (1800, 156, 192, .0152), (1944, 157, 185, .0142)], "Walnut", 22, 3.0)
    loft(p, [(1942, 156, 187, .0146), (1965, 158, 184, .0142), (1978, 162, 180, .0120)], "Gunmetal", 20, 3)                          # nose cap
    for a, b, r, r1 in ((786, 905, .0122, .0118), (905, 1300, .0100, .0094), (1300, 2136, .0094, .0084)): rod(p, a, b, 151, r, "Gunmetal", 20, True, r1)
    rod(p, 2131, 2138, 151, .0092, "Gunmetal", 20, False); xm = W(2138.6, 151); p.face([(xm[0], .0056 * cos(a * pi / 8), xm[1] + .0056 * sin(a * pi / 8)) for a in range(16)], "Dark", out=(0, 0, xm[1]))
    for x, w, t, b, hw in ((1216, 30, 134, 212, .0192), (1888, 34, 135, 206, .0166)): loft(p, [(x - w / 2, t, b, hw), (x + w / 2, t, b, hw)], "Brass", 22, 2.6)
    sights(p); plate(p, [(722, 140), (728, 124), (742, 120), (750, 128), (752, 140)], .006, "Gunmetal", .001)
    rod(p, 1850, 2100, 190, .0026, "Gunmetal", 10); rod(p, 2094, 2118, 190, .0044, "Gunmetal", 12)                                   # cleaning rod
    p.tube([(W(1884, 0)[0], .0105 * sin(a * pi / 10), W(0, 236)[1] - .0105 * cos(a * pi / 10)) for a in range(21)], .0019, "Brass", 8); plate(p, [(1874, 204), (1894, 204), (1892, 228), (1876, 228)], .004, "Gunmetal", .0008)
    wire(p, [(655, 240), (658, 262), (668, 282), (690, 292), (720, 294), (748, 288), (764, 272), (770, 250), (772, 230)], .0030, "Gunmetal")
    for s in (-1, 1): p.tube([(W(638, 0)[0], s * .0185, W(0, 184)[1]), (W(646, 0)[0], s * .0215, W(0, 200)[1]), (W(657, 0)[0], s * .0225, W(0, 216)[1]), (W(661, 0)[0], s * .021, W(0, 223)[1])], [.0012, .0034, .0044, .002], "Brass", 10)
    for x, y in ((622, 143), (768, 210)): [p.tube([(W(x, 0)[0], s * .0172, W(0, y)[1]), (W(x, 0)[0], s * .0190, W(0, y)[1])], .0050, "Brass", 14) for s in (-1, 1)]
def trigger(p): wire(p, [(692, 236), (684, 252), (682, 266), (688, 279)], .0024, "Gunmetal")
def vial(p):
    rod(p, 1034, 1142, 127, .0066, "Brass", 18, True, None, "Vial")
    for a, b, r in ((1016, 1036, .0076), (1140, 1158, .0076), (990, 1016, .0036), (1158, 1178, .0030), (905, 990, .0030)): rod(p, a, b, 127, r, "Brass", 16)
    rod(p, 925, 1162, 114, .0018, "Brass", 8); [plate(p, [(x - 6, 111), (x + 6, 111), (x + 7, 142), (x - 7, 142)], .0050, "Brass", .0008) for x in (926, 1024, 1150)]; rod(p, 1076, 1090, 110, .0042, "Brass", 12); rod(p, 1079, 1087, 104, .0026, "Brass", 10)
def cloth(p):
    r = p.rnd; n = 22
    for x0, x1, L0, mat, sh in ((1346, 1420, 58, "Paper", .30), (1398, 1470, 84, "Cloth", .42), (1448, 1498, 46, "Cloth", .6)):
        for i in range(8):
            a, b = x0 + (x1 - x0) * i / 8, x0 + (x1 - x0) * (i + 1) / 8; f = lambda px, k: (W(px, 0)[0], (.0186 + .0012 * sin(px * .11)) * sin(2 * pi * k / n), W(0, 172)[1] + .0265 * cos(2 * pi * k / n))
            for k in range(n): p.face([f(a, k), f(b, k), f(b, k + 1), f(a, k + 1)], mat, sh, True)
            for s in (-1, 1):
                la, lb = (L0 * (.45 + .55 * abs(sin(v * .09 + s))) * r.uniform(.8, 1.1) for v in (a, b)); g = lambda px, d: (W(px, 0)[0] + .0008 * sin(d), s * (.0186 + .003 * sin(px * .16 + d * .05)), W(0, 190 + d)[1])
                p.face([g(a, 0), g(b, 0), g(b, lb), g(a, la)][::s], mat, sh, True)
def lever(p): wire(p, [(660, 243), (620, 249), (585, 255), (552, 266), (530, 280), (514, 302), (498, 322), (474, 334), (448, 331), (430, 320), (421, 308)], .0030, "Gunmetal"); wire(p, [(428, 318), (418, 306), (416, 296)], .0042, "Gunmetal")
def block(p): plate(p, [(676, 139), (752, 131), (770, 135), (770, 168), (676, 168)], .0095, "Gunmetal", .001)
def cartridge(p):
    p.lathe((0, 0, 0), [(.0096, 0), (.0096, .0016), (.0083, .002), (.0083, .034), (.0077, .037), (.0076, .044)], "Brass", 18); p.lathe((0, 0, .044), [(.0073, 0), (.0072, .010), (.0058, .018), (.003, .0225), (.0004, .024)], "Gunmetal", 18)
PARTS = {"Rifle_Body": body, "Rifle_Vial": vial, "Rifle_Cloth": cloth, "Rifle_Lever": lever, "Rifle_Block": block, "Rifle_Trigger": trigger, "Round_577": cartridge}
def build(n): p = P(n); p.sheet = .0002; PARTS[n](p); return p.mesh()
def lights(sc, L):
    for at, to, e, c, s in L: d = bpy.data.lights.new("l", "AREA"); d.energy = e; d.color = c; d.size = s; o = bpy.data.objects.new("l", d); o.location = at; o.rotation_euler = (V(to) - V(at)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
def render(out):
    shots = []
    for i, (at, to, lens, fire) in enumerate((((.31, -2.35, .05), (.31, 0, .02), 64, 0), ((-.62, -.62, .36), (.33, 0, .02), 40, 0), ((-.30, -.33, .20), (.16, 0, .035), 42, 1))):
        sc = kit.scene(); kit.setup(sc, 1500, 520 if i == 0 else 760, 48)
        for n in PARTS:
            if n == "Round_577" and not fire: continue
            o = bpy.data.objects.new(n, build(n)); sc.collection.objects.link(o)
            if fire and n == "Rifle_Lever": pv = V((W(660, 0)[0], 0, W(0, 243)[1])); R = kit.Matrix.Rotation(math.radians(-38), 4, "Y"); o.matrix_world = kit.Matrix.Translation(pv) @ R @ kit.Matrix.Translation(-pv)
            if fire and n == "Rifle_Block": pv = V((W(676, 0)[0], 0, W(0, 140)[1])); o.matrix_world = kit.Matrix.Translation(pv) @ kit.Matrix.Rotation(math.radians(13), 4, "Y") @ kit.Matrix.Translation(-pv)
            if n == "Round_577": o.location = (W(772, 0)[0] - .055, 0, W(0, 118)[1] + .002); o.rotation_euler = (0, math.radians(84), 0)
        lights(sc, [((-.3, -1.4, 1.5), (.3, 0, 0), 24, (1, .84, .68), .8), ((1.6, .9, .7), (.4, 0, 0), 15, (.55, .72, 1), .7), ((.3, -1.6, -.5), (.3, 0, 0), 7, (1, .72, .5), 1.2)]); cam = kit.camera(sc, at, to, lens); cam.data.clip_start = .01
        f = f"/tmp/gun{i}"; sc.render.filepath = f + ".exr"; bpy.ops.render.render(write_still=True); kit.grade(f + ".exr", f + ".jpg", cam, [], False, 2.0); shots.append(cv2.imread(f + ".jpg"))
    cv2.imwrite(out, np.vstack(shots), [cv2.IMWRITE_JPEG_QUALITY, 92])
def export():
    os.makedirs(HERE + "/Weapons", exist_ok=True); sc = kit.scene()
    for n in PARTS:
        o = bpy.data.objects.new("SM_" + n, build(n)); sc.collection.objects.link(o); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.export_scene.fbx(filepath=f"{HERE}/Weapons/SM_{n}.fbx", use_selection=True, object_types={"MESH"}, mesh_smooth_type="FACE", colors_type="LINEAR", bake_anim=False, path_mode="STRIP"); print(n, len(o.data.polygons)); bpy.data.objects.remove(o)
if __name__ == "__main__":
    if not os.path.exists(kit.TEX + "T_RifleArt_B.png") or "textures" in sys.argv: textures()
    if sys.argv[1] == "render": render(sys.argv[2])
    if sys.argv[1] == "export": export()
