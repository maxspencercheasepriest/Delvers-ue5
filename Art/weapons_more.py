"""Three more weapons, built the same way as the rifle in weapons.py: metres, muzzle along +X, up +Z, origin at the grip, moving parts separate.
  python3 Art/weapons_more.py render out.jpg --gun Broomhandle|Crank|Volley [--fire]     python3 Art/weapons_more.py export"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, bpy, cv2, numpy as np, weapons as G
from kit import P, V, pi, sin, cos
CZ = 25
M, B, W_ = "Blued", "OldBrass", "GunWood"
kit.MATS.update(Blued=(.25, .9, 0), Bright=(.25, .95, 0), OldBrass=(.25, .9, 0), GunWood=(.35, 0, 0))
def scale(k, x0, y0): G.K = k; G.W = lambda x, y: ((x - x0) * k, (y0 - y) * k)
def at(x, y): return G.W(x, y)
def textures():
    """Smooth gun metals and close-grained walnut."""
    import textures as T
    s = .5 * T.mid + .5 * T.fine; n = s.shape[0]; rng = np.random.default_rng(4); sc = np.zeros((n, n), np.float32)
    for i in range(150): x, y = rng.integers(0, n, 2); a, l = rng.normal(0, .5), rng.integers(20, 200); cv2.line(sc, (int(x), int(y)), (int(x + l * cos(a)), int(y + l * sin(a))), float(rng.uniform(.15, .8)), 1, cv2.LINE_AA)
    sc = cv2.GaussianBlur(sc, (0, 0), .7); k = sc[..., None]; big = T.big
    T.save("Blued", T.ramp(s, (.012, .014, .019), (.026, .029, .037), (.06, .062, .068)) * (1 - k) + k * .22, .15 * s - .3 * sc, .30 + .16 * (big - .5) + .10 * (s - .5), .25)
    T.save("Bright", T.ramp(s, (.10, .095, .088), (.24, .23, .215), (.36, .35, .33)) * (1 - .5 * k), .15 * s - .3 * sc, .30 + .2 * (big - .5) + .1 * (s - .5), .25)
    T.save("OldBrass", T.ramp(.5 * s + .5 * big, (.05, .034, .016), (.19, .125, .050), (.38, .27, .115)) * (1 - .3 * k), .2 * s - .3 * sc, .33 + .25 * (big - .5), .3)
    g = T.noise(5, 260, .9, 1, .05); T.save("GunWood", T.ramp(.65 * g + .35 * big, (.014, .006, .004), (.045, .018, .009), (.095, .040, .018)), g, .36 + .15 * (g - .5), .35)
def plate(p, poly, hw, mat=M, bev=.0012, caps=True):
    """Flat part cut from a side-view outline. Its edges are rounded off and rubbed bright."""
    q = [at(*a) for a in poly]; n = len(q); sg = 1 if sum(q[i][0] * q[(i + 1) % n][1] - q[(i + 1) % n][0] * q[i][1] for i in range(n)) > 0 else -1; N = []
    for i in range(n): a, b = q[i], q[(i + 1) % n]; d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; N.append(((b[1] - a[1]) / d * sg, -(b[0] - a[0]) / d * sg))
    inn = []
    for i in range(n): m, o = N[i - 1], N[i]; k = max(.35, 1 + m[0] * o[0] + m[1] * o[1]); inn.append((q[i][0] - (m[0] + o[0]) / k * bev, q[i][1] - (m[1] + o[1]) / k * bev))
    edge, sh = ("Bright", .45) if mat == M else (mat, 1.2)
    for s in (-1, 1): p.face([(x, s * hw, z) for x, z in inn], mat, 1, out=(inn[0][0], 0, inn[0][1]))
    for i in range(n):
        j = (i + 1) % n; o = ((q[i][0] + q[j][0]) / 2 - N[i][0], 0, (q[i][1] + q[j][1]) / 2 - N[i][1])
        for s in (-1, 1): p.face([(q[i][0], s * (hw - bev), q[i][1]), (q[j][0], s * (hw - bev), q[j][1]), (inn[j][0], s * hw, inn[j][1]), (inn[i][0], s * hw, inn[i][1])], edge, sh, out=(o[0], 0, o[2]))
        p.face([(q[i][0], bev - hw, q[i][1]), (q[j][0], bev - hw, q[j][1]), (q[j][0], hw - bev, q[j][1]), (q[i][0], hw - bev, q[i][1])], mat, 1, out=o)
def loft(p, st, mat=M, n=22, e=2.6): G.loft(p, st, mat, n, e, False)
def rod(p, a, b, y, r, mat=M, n=32, r1=None): G.rod(p, a, b, y, r, mat, n, False, r1)
def strip(p, pts, w, hw, mat=M, bev=.0006):
    """Flat bar w pixels wide bent along a line, in one piece."""
    R, C = [], []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]; d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; n = (-(b[1] - a[1]) / d, (b[0] - a[0]) / d); h = (w[i] if isinstance(w, list) else w) * G.K / 2; X, Z = at(x, y); e = min(bev, h * .5, hw * .5)
        R.append([(X + n[0] * u, v, Z - n[1] * u) for u, v in ((h, e - hw), (h, hw - e), (h - e, hw), (e - h, hw), (-h, hw - e), (-h, e - hw), (e - h, -hw), (h - e, -hw))]); C.append(V((X, 0, Z)))
    for i in range(len(R) - 1):
        for k in range(8): j = (k + 1) % 8; worn = k % 2 and mat == M; p.face([R[i][k], R[i][j], R[i + 1][j], R[i + 1][k]], "Bright" if worn else mat, .45 if worn else 1, out=(C[i] + C[i + 1]) / 2)
    p.face(R[0], mat, out=C[1]); p.face(R[-1], mat, out=C[-2])
def limb(p, st, mat=W_, n=24, e=2.3):
    """Rounded shape along any line: st = [(x, y, half height px, half width m)]."""
    R, C = [], []; f = lambda v: math.copysign(abs(v) ** (2 / e), v)
    for i, (x, y, h, hw) in enumerate(st):
        a, b = st[max(0, i - 1)], st[min(len(st) - 1, i + 1)]; d = math.hypot(b[0] - a[0], b[1] - a[1]); nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d; ring = []
        for k in range(n): t = 2 * pi * k / n; X, Z = at(x + nx * h * f(cos(t)), y + ny * h * f(cos(t))); ring.append((X, hw * f(sin(t)), Z))
        R.append(ring); X, Z = at(x, y); C.append(V((X, 0, Z)))
    run = 0; T = kit.MATS[mat][0]; arc = max(q[2] for q in st) * G.K * 5
    for k, (a, b) in enumerate(zip(R, R[1:])):
        nx = run + (C[k + 1] - C[k]).length
        for i in range(n): j = (i + 1) % n; p.face([a[i], a[j], b[j], b[i]], mat, 1, True, [(run / T, i / n * arc / T), (run / T, (i + 1) / n * arc / T), (nx / T, (i + 1) / n * arc / T), (nx / T, i / n * arc / T)], out=(C[k] + C[k + 1]) / 2)
        run = nx
    p.face(R[0], mat, .8, out=C[1]); p.face(R[-1], mat, .8, out=C[-2])
def screw(p, x, y, hw, r, mat=M):
    X, Z = at(x, y)
    for s in (-1, 1): p.tube([(X, s * (hw - .001), Z), (X, s * (hw + .0008), Z), (X, s * (hw + .0014), Z)], [r, r, r * .7], mat, 18); p.box((X, s * (hw + .0014), Z), (r * 1.3, .0005, r * .22), "Dark", (0, p.rnd.uniform(0, 180), 0), .0001)
def ell(cx, cy, rx, ry, a0, a1, n=14): return [(cx + rx * cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def side(p, y, fn): k = len(p.v); fn(); p.v[k:] = [V((q[0], q[1] + y, q[2])) for q in p.v[k:]]
def bore(p, x, y, r, dy=0.): p.face([(x, dy + r * cos(a * pi / 10), y + r * sin(a * pi / 10)) for a in range(20)], "Dark", out=(x - 1, dy, y))

# ---------------------------------------------------------------- broomhandle automatic
def bh(): scale(.308 / 757, 172, 300)
def bh_body(p):
    plate(p, [(138, 214), (143, 190), (152, 179), (168, 172), (372, 172), (372, 236), (360, 236), (340, 226), (318, 222), (294, 225), (276, 238), (264, 262), (262, 270), (216, 268), (152, 264), (145, 240)], .0106)
    for q in ([(166, 184), (366, 184)], [(368, 184), (368, 238)], [(166, 248), (262, 248)], [(164, 184), (160, 216), (165, 248)], [(262, 248), (280, 226), (318, 216), (346, 222), (368, 240)]): strip(p, q, 6, .0118)
    for q in (-1, 1): side(p, q * .0117, lambda: plate(p, [(364, 172), (497, 172), (497, 300), (492, 318), (362, 318), (362, 262), (368, 236)], .0011, bev=.0007))  # the magazine well is hollow
    plate(p, [(488, 173), (497, 173), (497, 300), (492, 318), (487, 318)], .0112); plate(p, [(364, 173), (371, 173), (371, 318), (362, 318), (362, 262)], .0112); plate(p, [(370, 173), (489, 173), (489, 188), (370, 188)], .0112, "Dark")
    for q in ([(380, 180), (484, 180)], [(484, 180), (484, 308)], [(490, 176), (490, 296)]): strip(p, q, 4, .0134)
    strip(p, ell(317, 270, 49, 47, 196, -8, 26), 8, .0052)                          # trigger guard
    limb(p, [(186, 262, 31, .0112), (180, 292, 32, .0124), (171, 325, 35, .0138), (160, 360, 39, .0150), (149, 395, 44, .0160), (140, 425, 48, .0163), (135, 446, 45, .0155), (131, 461, 33, .0128), (129, 469, 16, .0075)], W_, 28, 2.3)
    screw(p, 152, 366, .0152, .0058); X, Z = at(127, 478); p.tube([(X + .0042 * cos(a * pi / 9), 0, Z + .0042 * sin(a * pi / 9)) for a in range(19)], .0011, M, 8, cap=False)
    for x, y, r in ((162, 212, .0040), (216, 247, .0030), (478, 304, .0022)): screw(p, x, y, .0118 if x < 400 else .0128, r)
    strip(p, [(114, 187), (124, 183), (140, 188), (152, 192)], [16, 10, 9, 8], .0040); strip(p, [(248, 240), (262, 222), (276, 214)], [20, 16, 10], .0126)
def bh_upper(p):
    """Barrel and extension: slides back a little when it fires."""
    plate(p, [(194, 172), (194, 151), (264, 151), (264, 128), (398, 128), (404, 126), (420, 133), (446, 133), (480, 125), (508, 119), (510, 108), (549, 108), (549, 160), (518, 162), (518, 172)], .0086)
    plate(p, [(400, 134), (474, 134), (474, 127), (468, 125.4), (404, 125.4)], .0060, "Dark", .0002)  # the open breech, seen when the bolt is back
    for s in (-1, 1): side(p, s * .0072, lambda: plate(p, [(264, 130), (264, 106), (298, 105), (312, 99), (354, 100), (358, 109), (394, 109), (404, 126), (404, 130)], .0016, bev=.0005))
    plate(p, [(264, 124), (264, 106), (298, 105), (312, 99), (354, 100), (358, 110), (358, 124)], .0086)
    strip(p, [(196, 156), (518, 156)], 6, .0104); strip(p, [(196, 168), (518, 168)], 6, .0104); strip(p, [(330, 162), (346, 162)], 12, .0104)
    rod(p, 547, 558, 132, .0098); rod(p, 556, 600, 132, .0086, r1=.0078); rod(p, 600, 838, 132, .0078, r1=.0068); rod(p, 838, 842, 132, .0068, r1=.0060); X, Z = at(842.4, 132); bore(p, X, Z, .0039)
    plate(p, [(806, 118), (809, 98), (828, 95), (835, 100), (838, 118)], .0017, bev=.0005); plate(p, [(192, 152), (194, 104), (208, 104), (210, 152)], .0058)
    X, Z = at(201, 104)                                                               # rear leaf: two ears with an open notch between them
    for q in (-1, 1): p.box((X, q * .0044, Z + .0036), (.0050, .0034, .0092), M, bev=.0005)
    X, Z = at(828, 95); p.tube([(X - .0012, 0, Z - .0012), (X + .0012, 0, Z - .0012)], .0016, B, 12);  plate(p, [(206, 108), (262, 100), (262, 107), (206, 114)], .0050, bev=.0006)
def bh_bolt(p):
    plate(p, [(206, 116), (400, 112), (400, 121), (474, 121), (474, 131), (400, 131), (206, 140)], .0052, "Bright"); plate(p, [(208, 122), (218, 116), (250, 116), (258, 122), (258, 136), (250, 140), (216, 140), (208, 134)], .0118, "Bright", .002)
    for i in range(5): strip(p, [(222 + i * 7, 120), (222 + i * 7, 137)], 2.4, .0123, "Bright", .0003)
def bh_hammer(p):
    plate(p, [(122, 106), (122, 95), (142, 94), (149, 106), (166, 113), (174, 122), (174, 172), (158, 172), (156, 150), (146, 128), (134, 112)], .0040, "Bright"); plate(p, [(172, 110), (192, 108), (192, 152), (186, 168), (172, 172)], .0052, "Bright")
    for i in range(7): strip(p, [(176, 113 + i * 6), (190, 113 + i * 6)], 2, .0057, "Bright", .0003)
def bh_trigger(p): strip(p, [(288, 236), (284, 256), (288, 276), (300, 290), (320, 297)], [13, 12, 9, 7, 4], .0034, "Bright")
def bh_mag(p):
    plate(p, [(374, 216), (485, 216), (485, 468), (373, 468)], .0102, bev=.0012); plate(p, [(370, 465), (488, 465), (488, 474), (370, 474)], .0122); plate(p, [(414, 317), (436, 317), (436, 326), (414, 326)], .0106, "Bright", .0004)
    for q in (-1, 1): side(p, q * .0094, lambda: plate(p, [(374, 197), (470, 194), (485, 204), (485, 217), (374, 217)], .0008, bev=.0003))  # feed lips, with rounds between them
    for k, y in enumerate((203, 212)):
        X, Z = at(378, y); Y = (.0028, -.0034)[k]; q = lambda x: (X + x, Y, Z); p.tube([q(0), q(.0012)], .0050, B, 14); p.tube([q(.0012), q(.022), q(.0245)], [.0046, .0046, .0041], B, 16); p.tube([q(.0245), q(.029), q(.033), q(.0342)], [.0038, .0034, .0018, .0005], B, 14, .6)
    for x in (386, 474): strip(p, [(x, 326), (x, 460)], 3, .0105, bev=.0003)
def bh_round(p): p.lathe((0, 0, 0), [(.0050, 0), (.0050, .0012), (.0042, .0018), (.0042, .0026), (.0050, .0032), (.0048, .019), (.0042, .0215), (.0042, .025)], B, 16); p.lathe((0, 0, .025), [(.0039, 0), (.0036, .005), (.0022, .0088), (.0004, .0098)], B, 16, .6)
def bh_case(p): p.lathe((0, 0, 0), [(.0050, 0), (.0050, .0012), (.0042, .0018), (.0042, .0026), (.0050, .0032), (.0048, .019), (.0042, .0215), (.0042, .025), (.0038, .025), (.0038, .008), (.0002, .008)], B, 16)
GUNS = {"Broomhandle": (bh, {"Broomhandle_Body": bh_body, "Broomhandle_Upper": bh_upper, "Broomhandle_Bolt": bh_bolt, "Broomhandle_Hammer": bh_hammer, "Broomhandle_Trigger": bh_trigger, "Broomhandle_Magazine": bh_mag, "Round_763": bh_round, "Case_763": bh_case})}
#            what moves when it fires: part -> (axis or slide, pivot pixel, amount)
FIRE = {"Broomhandle_Bolt": ("slide", (-70, 0)), "Broomhandle_Upper": ("slide", (-8, 0)), "Broomhandle_Hammer": ("turn", (180, 178), -48), "Broomhandle_Trigger": ("turn", (290, 232), 14), "Broomhandle_Magazine": ("slide", (0, 0))}
VIEW = {"Broomhandle": (((.105, -.9, .02), (.105, 0, .02), 86), ((-.24, -.34, .20), (.09, 0, .02), 50), ((.40, -.26, .10), (.12, 0, .02), 50))}
PARTS = {n: f for _, d in GUNS.values() for n, f in d.items()}
def build(n):
    k, w = G.K, G.W; g = next(q for q in GUNS.values() if n in q[1]); g[0](); p = P(n); p.sheet = .0001; g[1][n](p); G.K, G.W = k, w; return p.mesh()
COPIES = {"Crank_Cylinder": ((0, CZ), [45 * i for i in range(8)])}  # one model used several times round an axis
CYCLE = {  # what each step looks like: part -> move
 "Broomhandle": [("Ready", {"Broomhandle_Hammer": -48}), ("Fires: bolt back, case out", {"Broomhandle_Bolt": (-66, 0), "Broomhandle_Upper": (-8, 0), "Broomhandle_Hammer": -56, "Broomhandle_Trigger": 14, "case": (430, 60)}), ("Empty: magazine out", {"Broomhandle_Bolt": (-66, 0), "Broomhandle_Hammer": -56, "Broomhandle_Magazine": (0, 190)}), ("Loaded: bolt home", {"Broomhandle_Hammer": -48})],
 "Crank": [("Ready", {}), ("Cocked: cylinder turns to the next chamber", {"Crank_Hammer": -35, "top": 30}), ("Empty: crank turns the wheel", {"Crank_Wheel": 24, "Crank_Arm": 62}), ("Next cylinder in line", {})],
 "Volley": [("Cocked", {"Volley_Cock": -34}), ("Fires: flint strikes, frizzen opens", {"Volley_Cock": 24, "Volley_Frizzen": 62, "Volley_Trigger": 12}), ("Reloading with the ramrod", {"Volley_Cock": -14, "Volley_Ramrod": (330, -34)})]}
def move(o, f, amt):
    if f[0] == "slide": return kit.Matrix.Translation((amt[0] * G.K, 0, -amt[1] * G.K))
    x, z = at(*f[1]); pv = V((x, 0, z)); return kit.Matrix.Translation(pv) @ kit.Matrix.Rotation(math.radians(amt), 4, "Y" if f[0] == "turn" else "X") @ kit.Matrix.Translation(-pv)
def cycle(out, gun):
    """A picture of each step of firing and reloading."""
    k, w = G.K, G.W; GUNS[gun][0](); shots = []; a, b, lens = {"Broomhandle": ((-.16, -.42, .22), (.10, 0, 0), 46), "Crank": ((.46, -.52, .16), (.12, 0, -.01), 50), "Volley": ((-.30, -.62, .30), (.20, 0, .0), 34)}[gun]
    for i, (say, mv) in enumerate(CYCLE[gun]):
        sc = kit.scene(); kit.setup(sc, 1000, 620, 32)
        for n in GUNS[gun][1]:
            if n.startswith("Round") or n.startswith("Case") and "case" not in mv: continue
            me = build(n); M0 = move(None, FIRE[n], mv[n]) if n in mv and n in FIRE else kit.Matrix.Identity(4)
            if n in COPIES:
                for d in COPIES[n][1]: o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); o.matrix_world = move(None, ("spin", COPIES[n][0]), d + mv.get("Crank_Wheel", 0)) @ (move(None, FIRE[n], mv["top"]) if d == 0 and "top" in mv else kit.Matrix.Identity(4))
                continue
            o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); o.matrix_world = M0
            if n.startswith("Case"): x, z = at(*mv["case"]); o.matrix_world = kit.Matrix.Translation((x, -.03, z)) @ kit.Matrix.Rotation(1.1, 4, "Y") @ kit.Matrix.Rotation(.5, 4, "X")
        light_up(sc, b); cam = kit.camera(sc, a, b, lens); cam.data.clip_start = .01; f = f"/tmp/c{i}"; sc.render.filepath = f + ".exr"; bpy.ops.render.render(write_still=True); kit.grade(f + ".exr", f + ".jpg", cam, [], False, 2.2)
        im = cv2.imread(f + ".jpg"); cv2.putText(im, f"{i + 1}. {say}", (26, 48), cv2.FONT_HERSHEY_DUPLEX, .95, (150, 205, 235), 2, cv2.LINE_AA); shots.append(im)
    if len(shots) % 2: shots.append(np.full_like(shots[0], 34))
    G.K, G.W = k, w; cv2.imwrite(out, np.vstack([np.hstack(shots[i:i + 2]) for i in range(0, len(shots), 2)]), [cv2.IMWRITE_JPEG_QUALITY, 92])
def light_up(sc, b):
    c = V(b); G.lights(sc, [(c + V((-.3, -1.0, 1.1)), c, 14, (1, .86, .72), .9), (c + V((.9, .7, .6)), c, 9, (.6, .76, 1), .8), (c + V((.1, -1.1, -.5)), c, 5, (1, .78, .6), 1.2), (c + V((.7, -1.0, .25)), c, 4, (1, .9, .8), .15)]); w = bpy.data.worlds[-1].node_tree.nodes; w["Background"].inputs[0].default_value = (.018, .019, .021, 1)
def pose(n, o, gun):
    k, w = G.K, G.W; GUNS[gun][0](); f = FIRE.get(n)
    if f and f[0] == "slide": o.location = (f[1][0] * G.K, 0, -f[1][1] * G.K)
    if f and f[0] == "turn": x, z = at(*f[1]); pv = V((x, 0, z)); o.matrix_world = kit.Matrix.Translation(pv) @ kit.Matrix.Rotation(math.radians(f[2]), 4, "Y") @ kit.Matrix.Translation(-pv)
    if f and f[0] == "spin": x, z = at(*f[1]); pv = V((x, 0, z)); o.matrix_world = kit.Matrix.Translation(pv) @ kit.Matrix.Rotation(math.radians(f[2]), 4, "X") @ kit.Matrix.Translation(-pv)
    G.K, G.W = k, w
def render(out, gun, fire):
    shots = []
    for i, (a, b, lens) in enumerate(VIEW[gun]):
        sc = kit.scene(); kit.setup(sc, 1200, 640 if i == 0 else 700, 40)
        for n in GUNS[gun][1]:
            if n.startswith(("Round", "Case")): continue
            o = bpy.data.objects.new(n, build(n)); sc.collection.objects.link(o)
            if fire and i: pose(n, o, gun)
        c = V(b); L = [(c + V((-.3, -1.0, 1.1)), c, 14, (1, .86, .72), .9), (c + V((.9, .7, .6)), c, 9, (.6, .76, 1), .8), (c + V((.1, -1.1, -.5)), c, 5, (1, .78, .6), 1.2), (c + V((.7, -1.0, .25)), c, 4, (1, .9, .8), .15)]
        G.lights(sc, L); cam = kit.camera(sc, a, b, lens); cam.data.clip_start = .01; bpy.data.worlds[-1].node_tree.nodes["Background"].inputs[0].default_value = (.018, .019, .021, 1) if "Background" in bpy.data.worlds[-1].node_tree.nodes else (0, 0, 0, 1)
        f = f"/tmp/m{i}"; sc.render.filepath = f + ".exr"; bpy.ops.render.render(write_still=True); kit.grade(f + ".exr", f + ".jpg", cam, [], False, 2.0); shots.append(cv2.imread(f + ".jpg"))
    cv2.imwrite(out, np.vstack(shots), [cv2.IMWRITE_JPEG_QUALITY, 92])
def crank():
    scale(.001, 0, 0)  # laid out straight in millimetres, y down
CR, NC = 76, 8  # wheel axis below the grip line, distance out to the cylinders, how many
def cr_body(p):
    X, Z = at(105, -51); z = -51
    p.tube([(.096, 0, .051), (.352, 0, .051), (.358, 0, .051)], [.0135, .0128, .0118], M, 8, smooth=False); bore(p, .3584, .051, .0062); p.tube([(.340, 0, .062), (.340, 0, .0665)], .0016, "Bright", 10)
    p.tube([(.094, 0, .051), (.104, 0, .051)], .0150, "Bright", 24)
    plate(p, [(100, -44), (128, -44), (128, -30), (118, -24), (100, -24)], .0095); plate(p, [(101, -26), (113, -26), (113, CZ + 32), (101, CZ + 32)], .0060, B)                 # lug, then the post that carries the wheel
    p.tube([(.099, 0, -CZ / 1000), (.118, 0, -CZ / 1000)], .0125, B, 6, smooth=False); p.tube([(.112, 0, -CZ / 1000), (.150, 0, -CZ / 1000)], .0052, "Bright", 18); p.tube([(.124, 0, -CZ / 1000), (.138, 0, -CZ / 1000)], .0082, "Bright", 20)
    strip(p, [(114, -30), (180, -32), (262, -34), (276, -34)], [12, 9, 7, 9], .0062, B); p.tube([(.268, 0, .034), (.268, 0, .022), (.268, 0, .018)], [.0035, .0035, .0055], "Bright", 14)
    # sights, stood up high enough to see over the cocked hammer: a notch behind the cylinder, a brass bead at the muzzle
    p.box((.094, 0, .0850), (.0090, .0070, .0340), M, bev=.0010); [p.box((.092, q * .0043, .1015), (.0040, .0046, .0060), M, bev=.0005) for q in (-1, 1)]
    p.tube([(.336, 0, .058), (.336, 0, .1000)], [.0030, .0014], M, 12); p.tube([(.336, 0, .0998), (.336, 0, .1008), (.336, 0, .1026), (.336, 0, .1036)], [.0010, .0019, .0019, .0008], B, 14)
    p.tube([(.020, 0, .051), (.043, 0, .051)], .0222, M, 32); p.tube([(.0425, 0, .051), (.045, 0, .051)], .0205, "Bright", 32)
    plate(p, [(28, -72), (40, -76), (104, -68), (104, -62), (44, -69), (28, -64)], .0065); plate(p, [(-8, -66), (30, -72), (30, -30), (20, -22), (-2, -26)], .0125, bev=.002)
    limb(p, [(16, -50, 22, .0130), (-4, -48, 22, .0138), (-24, -38, 20, .0146), (-38, -20, 18.5, .0152), (-44, 2, 18.5, .0156), (-44, 24, 20, .0160), (-41, 40, 20, .0156), (-40, 46, 16, .0120)], W_, 28, 2.4)
    strip(p, [(-28, 47), (-54, 46)], 3, .0150, B); X, Z = at(-60, 30); screw(p, -38, 4, .0152, .0052, B)
    strip(p, [(-6, -24), (-8, -6), (0, 8), (14, 12), (26, 4), (30, -12), (30, -26)], 3.4, .0045, B)
def cr_wheel(p):
    """Eight spare cylinders on a pierced brass wheel. Turns about the shaft along X."""
    c = V((0, 0, -CZ / 1000)); R = lambda a, r, x: V((x, sin(a) * r, cos(a) * r)) + c; n = 160; prof = [.060 + .0125 * abs(cos(NC * (2 * pi * i / n) / 2 + pi / 2)) ** .5 for i in range(n)]; q = lambda i, x, d=0: R(2 * pi * i / n, prof[i % n] - d, x)
    for x, o in ((.0985, 0), (.0958, 1)): p.face([q(i, x, .0005) for i in range(n)], B, 1, out=c + V((o, 0, 0)))
    for i in range(n): p.face([q(i, .0958), q(i + 1, .0958), q(i + 1, .0982), q(i, .0982)], B, 1.2, out=c + V((.097, 0, 0))); p.face([q(i, .0982), q(i + 1, .0982), q(i + 1, .0985, .0005), q(i, .0985, .0005)], B, 1.5, out=c)
    for i in range(NC):
        a = 2 * pi * i / NC; m = a + pi / NC; f = lambda r, t, k=a: R(k, r, .0988) + V((0, cos(k) * t, -sin(k) * t))
        for k, r0, s in ((m, .040, 1.0), (a, .030, .72)):   # pierced four-point stars, drawn as dark inlay with an island in the middle
            star = []
            for j in range(4):
                A = [(0, .013), (.008, 0), (0, -.013), (-.008, 0)]; u, w = A[j], A[(j + 1) % 4]
                for h in range(5): t = h / 5; g = 1 - 1.0 * t * (1 - t) * 2; star.append(f(r0 + (u[1] + (w[1] - u[1]) * t) * g * s, (u[0] + (w[0] - u[0]) * t) * g * s, k))
            p.face(star, "Dark", 1, out=c); C = f(r0, 0, k); p.tube([C, C + V((.0005, 0, 0))], .0022 * s, B, 4, smooth=False)
        C = f(.0560, 0, m); p.tube([C - V((.001, 0, 0)), C + V((.0012, 0, 0))], .0022, "Bright", 12); C = f(.0615, .0, a); [p.tube([C + V((.0001, cos(j * pi / 8) * .0042, sin(j * pi / 8) * .0042)) for j in range(17)], .0003, "Dark", 5, cap=False)]
        p.beam(R(a, .012, .0905), R(a, .056, .0905), .006, B, .003, bev=.0005)
    p.tube([R(0, 0, .050), R(0, 0, .0958)], .0085, "Bright", 20); p.tube([R(0, 0, .054), R(0, 0, .057)], .060, B, 48)
def cr_cylinder(p):
    """One loaded cylinder, drawn in the firing place at the top. Eight of them ride on the wheel."""
    c = V((0, 0, -CZ / 1000)); R = lambda a, r, x: V((x, sin(a) * r, cos(a) * r)) + c; a = 0.
    # cylinder: fluted, five chambers showing at the front
    P0, P1 = R(a, CR / 1000, .0462), R(a, CR / 1000, .0935); p.tube([P0, P0 + V((.0015, 0, 0)), P1 - V((.0015, 0, 0)), P1], [.0195, .0208, .0208, .0195], M, 30)
    p.tube([P0 + V((.004, 0, 0)), P0 + V((.0055, 0, 0))], .0211, "Bright", 30, .6)
    for j in range(6): b = j * pi / 3 + .3; C = P1 + V((.0002, cos(b) * .0125, sin(b) * .0125)); p.face([C + V((0, cos(t * pi / 8) * .0050, sin(t * pi / 8) * .0050)) for t in range(16)], "Dark", 1, out=C - V((1, 0, 0))); C = P0 + V((0, cos(b) * .0125, sin(b) * .0125)); p.tube([C, C - V((.0018, 0, 0))], .0020, B, 10)

def cr_arm(p):
    X, Z = .148, -CZ / 1000; p.tube([(X - .004, 0, Z), (X + .012, 0, Z), (X + .016, 0, Z)], [.0115, .0115, .0085], B, 24); p.tube([(X + .0155, 0, Z), (X + .0175, 0, Z)], .0050, "Bright", 6, smooth=False)
    strip(p, [(156, CZ), (164, CZ - 14), (176, CZ - 26), (194, CZ - 36), (216, CZ - 43), (240, CZ - 45), (262, CZ - 45), (276, CZ - 44)], [13, 11, 9, 8, 7, 7, 8, 9], .0058, B)
def cr_hammer(p): plate(p, [(18, -70), (30, -73), (32, -80), (22, -86), (10, -90), (0, -88), (2, -84), (10, -80), (12, -70)], .0038, "Bright")
def cr_trigger(p): strip(p, [(12, -26), (10, -16), (12, -6), (17, 1)], [8, 6, 4.5, 3], .0030, "Bright")

def volley(): scale(.00083, -120, 0)
VB = [(0, 0)] + [(18.6 * cos(i * pi / 3), 18.6 * sin(i * pi / 3)) for i in range(6)]
def vo_body(p):
    K_ = .00083; ax = 0
    limb(p, [(-524, 117, 76, .0205), (-500, 114, 74, .0225), (-450, 99, 66, .0225), (-390, 82, 56, .0218), (-330, 65, 47, .0205), (-285, 50, 39, .0192), (-250, 37, 33, .0180), (-215, 26, 29, .0172), (-170, 14, 29, .0176), (-125, 5, 32, .0190), (-80, 1, 35, .0212), (-30, 0, 36, .0232), (20, 1, 35, .0240), (46, 2, 34, .0236)], W_, 32, 2.4)
    limb(p, [(-532, 119, 75, .0195), (-524, 117, 78, .0216), (-519, 116, 77, .0220)], B, 32, 2.4)
    for i, (y, z) in enumerate(VB):
        x0 = at(40, 0)[0]; x1 = at(612, 0)[0]; Y, Z = y * K_, -z * K_; p.tube([(x0, Y, Z), (x0 + .09, Y, Z), (x1 - .001, Y, Z), (x1, Y, Z)], [.0079, .0077, .0076, .0070], M, 20); bore(p, x1 + .0002, Z, .0050, Y)
    for u, w in ((44, 14), (330, 7), (604, 5)): p.tube([(at(u - w / 2, 0)[0], 0, 0), (at(u + w / 2, 0)[0], 0, 0)], .0238 if u < 100 else .0236, "Bright" if u < 100 else M, 6 if u > 100 else 30, .7, smooth=u < 100) if u < 100 else None
    plate(p, [(596, -27), (600, -34), (606, -34), (608, -27)], .0014, "Bright", .0004)
    for u in (120, 300, 480): rod(p, u, u + 26, 33, .0048, B, 14); rod(p, u - 3, u + 1, 33, .0056, B, 14); plate(p, [(u + 4, 18), (u + 22, 18), (u + 22, 30), (u + 4, 30)], .003, B)
    side(p, -.0215, lambda: plate(p, [(-96, 2), (-82, -13), (-50, -20), (0, -22), (44, -18), (48, 0), (30, 14), (-20, 20), (-60, 18), (-86, 12)], .0032))                       # lock plate
    for x, y in ((-84, 0), (36, 2)): side(p, -.0245, lambda: screw(p, x, y, .0008, .0030, "Bright"))
    side(p, -.0270, lambda: plate(p, [(-22, -20), (18, -22), (16, -10), (6, -4), (-10, -4), (-20, -10)], .0062, B)); side(p, -.0262, lambda: strip(p, [(46, 4), (30, 8), (10, 6), (2, 2), (8, -2), (36, -8)], 4, .0016, "Bright", .0004))
    strip(p, [(-168, 40), (-150, 48), (-128, 58), (-112, 78), (-92, 90), (-68, 88), (-52, 72), (-44, 50), (-20, 40), (30, 38), (52, 38)], [10, 8, 6, 6, 7, 7, 6, 6, 7, 8, 5], .0058, B); plate(p, [(-60, -34), (-34, -39), (40, -30), (40, -26), (-50, -28)], .006, M)
    for s in (-1, 1):                                                                                                  # chequered wrist
        for i in range(15):
            for j in range(8):
                u = -222 + i * 8; f = (u + 250) / 125; c = 37 + (5 - 37) * f; z = (j - 3.5) * 5.6; hw = .0181 if u < -160 else .0188; X, Z = at(u, c + z); y = hw * (1 - abs(z / 33) ** 2.4) ** (1 / 2.4); p.box((X, s * y, Z), (.0042, .0012, .0042), W_, (0, 45, 0), .0005, shade=.8)
def vo_ramrod(p): rod(p, 60, 596, 34, .0030, W_, 12); rod(p, 588, 606, 34, .0042, B, 14)
def vo_cock(p):
    def f():
        limb(p, [(-66, 0, 12, .0040), (-80, -14, 10, .0042), (-84, -30, 8, .0042), (-74, -44, 8, .0042), (-58, -50, 9, .0044), (-46, -51, 8, .0044)], "Bright", 16, 2.6); X, Z = at(-68, -2); p.tube([(X, -.0052, Z), (X, .003, Z)], .0085, "Bright", 20); p.tube([(X, -.0068, Z), (X, -.005, Z)], .0050, M, 16); p.box((X, -.0068, Z), (.008, .0004, .0010), "Dark", (0, 30, 0), .0001)
        plate(p, [(-54, -46), (-26, -50), (-26, -55), (-54, -55)], .0085, "Bright"); plate(p, [(-54, -66), (-28, -65), (-28, -70), (-54, -72)], .0085, "Bright"); plate(p, [(-48, -56), (-20, -57), (-12, -60), (-20, -64), (-48, -65)], .0070, "Stone", .0014)
        X, Z = at(-44, -72); p.tube([(X, 0, Z - .020), (X, 0, Z + .005), (X, 0, Z + .007), (X, 0, Z + .012), (X, 0, Z + .0145)], [.0022, .0022, .0048, .0050, .0022], "Bright", 14); strip(p, [(-56, -48), (-58, -64), (-56, -78)], 4, .0025, "Bright")
    side(p, -.0300, f)
def vo_frizzen(p): side(p, -.0280, lambda: (strip(p, [(-6, -22), (-4, -38), (2, -54), (10, -70), (22, -86)], [6, 6, 5, 5, 3], .0075, "Bright"), strip(p, [(-8, -24), (10, -25), (26, -22), (34, -14)], [5, 5, 7, 5], .0070, "Bright")))
def vo_trigger(p): strip(p, [(-92, 38), (-94, 54), (-90, 68), (-80, 78)], [9, 7, 5, 4], .0034, "Bright")
GUNS["Crank"] = (crank, {"Crank_Body": cr_body, "Crank_Wheel": cr_wheel, "Crank_Cylinder": cr_cylinder, "Crank_Arm": cr_arm, "Crank_Hammer": cr_hammer, "Crank_Trigger": cr_trigger})
GUNS["Volley"] = (volley, {"Volley_Body": vo_body, "Volley_Cock": vo_cock, "Volley_Frizzen": vo_frizzen, "Volley_Trigger": vo_trigger, "Volley_Ramrod": vo_ramrod})
PARTS.update({n: f for _, d in GUNS.values() for n, f in d.items()})
FIRE.update({"Crank_Wheel": ("spin", (0, CZ), 22.5), "Crank_Arm": ("spin", (0, CZ), 70), "Crank_Hammer": ("turn", (20, -62), -35), "Volley_Cock": ("turn", (-68, -2), -42), "Volley_Frizzen": ("turn", (30, -16), 62), "Volley_Trigger": ("turn", (-92, 40), 12), "Volley_Ramrod": ("slide", (560, 0)), "Crank_Trigger": ("turn", (12, -24), 14), "Crank_Cylinder": ("spin", (0, -51), 60)})
VIEW["Crank"] = (((.14, -1.05, .0), (.14, 0, -.008), 80), ((.62, -.50, .16), (.12, 0, -.01), 62), ((-.26, -.42, .22), (.09, 0, -.01), 50))
VIEW["Volley"] = (((.13, -1.9, -.02), (.13, 0, -.03), 66), ((-.42, -.60, .26), (.10, 0, -.01), 42), ((.34, -.30, .14), (.05, -.01, .01), 60))
def export():
    os.makedirs(kit.HERE + "/Weapons", exist_ok=True); sc = kit.scene(); piv = {}
    for n in PARTS:
        o = bpy.data.objects.new("SM_" + n, build(n)); sc.collection.objects.link(o); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.export_scene.fbx(filepath=f"{kit.HERE}/Weapons/SM_{n}.fbx", use_selection=True, object_types={"MESH"}, mesh_smooth_type="FACE", colors_type="LINEAR", bake_anim=False, path_mode="STRIP"); print(n, len(o.data.polygons)); bpy.data.objects.remove(o)
        if n in FIRE:
            k, w = G.K, G.W; next(q for q in GUNS.values() if n in q[1])[0](); f = FIRE[n]; piv[n] = {"moves": f[0], "by_cm": [round(f[1][0] * G.K * 100, 2), round(-f[1][1] * G.K * 100, 2)]} if f[0] == "slide" else {"moves": f[0], "pivot_cm": [round(q * 100, 2) for q in at(*f[1])], "degrees": f[2]}; piv[n].update({"copies_round_pivot_cm": [round(q * 100, 2) for q in at(*COPIES[n][0])], "at_degrees": COPIES[n][1]} if n in COPIES else {}); G.K, G.W = k, w
    json.dump(piv, open(kit.HERE + "/Weapons/moving_parts.json", "w"), indent=1)
if __name__ == "__main__":
    if "textures" in sys.argv or not os.path.exists(kit.TEX + "T_Blued_B.png"): textures()
    if sys.argv[1] == "render": render(sys.argv[2], kit.opt("--gun", "Broomhandle"), "--fire" in sys.argv)
    if sys.argv[1] == "cycle": cycle(sys.argv[2], kit.opt("--gun", "Broomhandle"))
    if sys.argv[1] == "export": export()
