"""Three guns of our own, in the same style as weapons_more.py: millimetres, muzzle +X, up +Z, origin at the grip, moving parts separate.
The long ones are shaped so the rifle's hands fit them; the revolver takes the pistol hand.
  python3 Art/weapons_new.py render OUT.jpg [Shotgun|Revolver|Harpoon] | export"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, bpy, cv2, numpy as np, weapons as G, weapons_more as M_
from kit import P, V, pi, sin, cos
from weapons_more import plate, strip, limb, rod, screw, ell, side, bore, scale, at
M, B, W_ = "Blued", "OldBrass", "GunWood"
def mm(): scale(.001, 0, 0)
def tube(p, x0, x1, y, z, r, mat=M, n=28, r1=None, smooth=True): p.tube([(x0 / 1000, y / 1000, z / 1000), (x1 / 1000, y / 1000, z / 1000)], [r / 1000, (r1 or r) / 1000], mat, n, smooth=smooth)
STOCK = [(-338, 26, 60, .0195), (-330, 24, 63, .0215), (-290, 16, 58, .0220), (-220, 3, 47, .0212), (-150, -9, 36, .0200), (-95, -16, 28, .0186), (-50, -19.5, 23.5, .0174), (-14, -22, 23, .0174), (20, -28, 24, .0184), (52, -36, 27, .0196), (70, -40, 27, .0190)]

# ---------------------------------------------------------------- coach gun: two barrels, two hammers, opens at the breech
HINGE = (124, -30)
def sg_body(p):
    limb(p, STOCK, W_, 32, 2.4); limb(p, [(-346, 27, 58, .0190), (-338, 26, 63, .0212), (-334, 25, 62, .0214)], B, 32, 2.4)
    plate(p, [(40, -62), (58, -70), (112, -70), (112, -38), (134, -34), (134, -24), (112, -20), (56, -18), (40, -26)], .0205, bev=.002)
    plate(p, [(108, -72), (112, -72), (112, -34), (108, -34)], .0236, "Bright", .0006)                                                      # standing breech
    for s in (-1, 1):
        side(p, s * .0206, lambda: plate(p, [(30, -50), (52, -60), (100, -58), (106, -40), (96, -26), (58, -22), (34, -32)], .0016, B, .0006)); screw(p, 92, -40, .0222, .0036, "Bright"); screw(p, 52, -30, .0222, .0030, "Bright")
        for y in (1.15,): pass
    strip(p, [(14, -8), (30, -6), (36, 8), (50, 17), (70, 18), (86, 10), (94, -6), (104, -18)], [9, 7, 5, 5, 5, 5, 6, 8], .0065, B)        # guard
    plate(p, [(34, -70), (48, -72), (86, -71), (86, -69), (40, -67)], .0062, "Bright", .0008); screw(p, 118, -29, .0212, .0050, B)
    for i in range(9):
        for j in range(6):
            for s in (-1, 1): X, Z = at(-58 + i * 7, -20 + (j - 2.5) * 6 - i * .4); p.box((X, s * .0172, Z), (.0040, .0014, .0040), W_, (0, 45, 0), .0005, shade=.8)
def sg_barrels(p):
    for s in (-1, 1):
        tube(p, 112, 200, s * 11.5, 52, 12.6, M, 28, 11.2); tube(p, 200, 470, s * 11.5, 52, 11.2, M, 28, 10.6); tube(p, 470, 474, s * 11.5, 52, 11.3, "Bright"); bore(p, .4742, .052, .0088, s * .0115); bore(p, .1118, .052, .0094, s * .0115)
        p.face([(.1117, s * .0115 + .0094 * cos(a * pi / 10), .052 + .0094 * sin(a * pi / 10)) for a in range(20)], "Dark", out=(.2, s * .0115, .052))
    plate(p, [(112, -62), (474, -61), (474, -57), (112, -56)], .0042, M, .0008); p.tube([(.462, 0, .061), (.462, 0, .0705)], .0019, B, 12); p.tube([(.462, 0, .0705), (.462, 0, .0725)], [.0026, .0012], B, 12)
    plate(p, [(114, -70), (124, -70), (124, -58), (114, -58)], .0060, M, .0006); plate(p, [(112, -44), (150, -44), (146, -28), (134, -24), (112, -34)], .0070, "Bright")
    for s in (-1, 1): p.box((.119, s * .0042, .0712), (.0040, .0030, .0030), M, bev=.0004)                                                    # rear notch
    limb(p, [(140, -37, 14, .0205), (150, -35, 18, .0228), (200, -33, 20, .0236), (260, -33, 19, .0230), (300, -36, 14, .0205), (312, -39, 9, .0150)], W_, 30, 2.6); plate(p, [(206, -16), (232, -16), (232, -12.5), (206, -12.5)], .0060, B)
    for x in (322, 440): p.tube([(x / 1000 - .004, 0, .052), (x / 1000 + .004, 0, .052)], .0236, B, 6, .8, smooth=False) if 0 else [tube(p, x - 3, x + 3, s * 11.5, 52, 11.8, B) for s in (-1, 1)]
def sg_hammer(s):
    def f(p): side(p, s * .0255, lambda: (plate(p, [(44, -40), (54, -44), (62, -54), (60, -64), (74, -70), (102, -68), (104, -61), (78, -60), (70, -50), (64, -36), (52, -32)], .0032, "Bright", .0010), strip(p, [(62, -64), (50, -74), (40, -84), (28, -88)], [10, 7, 6, 7], .0040, "Bright"), screw(p, 54, -38, .0033, .0040, M)))
    return f
def sg_trigger(p): strip(p, [(48, -18), (46, -6), (50, 6), (56, 11)], [7, 6, 4, 3], .0026, "Bright"); strip(p, [(66, -18), (64, -6), (68, 6), (74, 11)], [7, 6, 4, 3], .0026, "Bright")
def shell(p): p.sheet = .0002; p.lathe((0, 0, 0), [(.0112, 0), (.0112, .0018), (.0101, .0022), (.0101, .0180)], B, 22); p.lathe((0, 0, .018), [(.0099, 0), (.0099, .042), (.0090, .0445), (.0070, .0440)], "Cloth", 22); p.face([(.0072 * cos(a * pi / 9), .0072 * sin(a * pi / 9), .0618) for a in range(18)], "Paper", out=(0, 0, 0))
def shell_empty(p): p.sheet = .0002; p.lathe((0, 0, 0), [(.0112, 0), (.0112, .0018), (.0101, .0022), (.0101, .0180)], B, 22); p.lathe((0, 0, .018), [(.0099, 0), (.0099, .044), (.0088, .044), (.0088, .002), (.0004, .002)], "Cloth", 22, .8)

# ---------------------------------------------------------------- break-open revolver
RHINGE, RC = (88, -26), 50                                                                                                                  # hinge; height of the cylinder's axis
def rv_body(p):
    limb(p, [(12, -20, 14, .0100), (6, -8, 17, .0122), (-2, 10, 17, .0138), (-11, 30, 18.5, .0150), (-18, 50, 20.5, .0156), (-22, 64, 17, .0138), (-24, 72, 9, .0085)], W_, 28, 2.3); screw(p, -8, 24, .0148, .0042, B); X, Z = at(-26, 79); p.tube([(X + .0048 * cos(a * pi / 9), 0, Z + .0048 * sin(a * pi / 9)) for a in range(19)], .0011, M, 8, cap=False)
    plate(p, [(-16, -40), (-10, -62), (2, -68), (22, -70), (24, -66), (24, -26), (92, -30), (96, -24), (92, -18), (62, -14), (24, -10), (6, -6), (-8, -14)], .0082, bev=.0014)
    for s in (-1, 1): side(p, s * .0083, lambda: plate(p, [(-8, -54), (18, -60), (20, -24), (0, -16), (-8, -30)], .0010, M, .0004)); screw(p, 88, -26, .0086, .0050, "Bright"); screw(p, 10, -28, .0094, .0026, "Bright")
    strip(p, ell(44, -10, 25, 21, 178, 4, 22), 5, .0042); plate(p, [(12, -74), (22, -74), (24, -66), (12, -66)], .0062, "Bright", .0006)
def rv_barrel(p):
    """Swings down with the cylinder when it opens."""
    plate(p, [(14, -82), (84, -82), (84, -74), (18, -75)], .0070, M, .0010); plate(p, [(72, -82), (92, -80), (98, -70), (98, -30), (92, -20), (82, -20), (74, -28)], .0080, M, .0014)
    p.tube([(.090, 0, .0625), (.236, 0, .0625), (.239, 0, .0625)], [.0098, .0090, .0080], M, 8, smooth=False); bore(p, .2393, .0625, .0050); rod(p, 96, 176, -44, .0050, "Bright", 16); rod(p, 172, 180, -44, .0062, M, 16); plate(p, [(96, -56), (200, -56), (190, -48), (96, -40)], .0040)
    plate(p, [(216, -70), (222, -84), (230, -84), (234, -70)], .0016, M, .0004); p.tube([(.2262, 0, .0835), (.2262, 0, .0850)], [.0016, .0008], B, 10)
    for s in (-1, 1): p.box((.0185, s * .0036, .0835), (.0045, .0030, .0032), M, bev=.0004)
def rv_cyl(p):
    n = 72; x0, x1 = .0265, .0690; prof = [.0208 - .0034 * max(0, cos(6 * 2 * pi * i / n)) ** 3 for i in range(n)]; q = lambda i, x, d=0.: V((x, sin(2 * pi * i / n) * (prof[i % n] if x > .042 else .0208) - 0, RC / 1000 + cos(2 * pi * i / n) * (prof[i % n] if x > .042 else .0208)))
    c = V((.045, 0, RC / 1000)); xs = [x0, x0 + .001, .0420, .0421, .0465, x1 - .001, x1]
    for a, b in zip(xs, xs[1:]):
        for i in range(n): p.face([q(i, a), q(i + 1, a), q(i + 1, b), q(i, b)], M, 1, True, out=V(((a + b) / 2, 0, RC / 1000)))
    for x, o in ((x0, 1), (x1, -1)):
        p.face([q(i, x) for i in range(n)], "Bright" if o > 0 else M, .9, out=c)
        for j in range(6): a = j * pi / 3 + pi / 6; a = j * pi / 3; C = V((x - o * .0002, sin(a) * .0125, RC / 1000 + cos(a) * .0125)); p.face([C + V((0, cos(t * pi / 8) * .0050, sin(t * pi / 8) * .0050)) for t in range(16)], "Dark", out=c)
    for j in range(6): a = (j + .5) * pi / 3; p.box((.0295, sin(a) * .0206, RC / 1000 + cos(a) * .0206), (.004, .003, .003), "Dark", (math.degrees(-a), 0, 0), .0003)
def rv_shells(p):
    """The six in the cylinder: rims at the back, lead at the front. They come out together."""
    for j in range(6):
        a = j * pi / 3; y, z = sin(a) * .0125, RC / 1000 + cos(a) * .0125; t = lambda x0, x1, r, m, r1=None: p.tube([(x0, y, z), (x1, y, z)], [r, r1 or r], m, 14)
        t(.0250, .0264, .0056, B); t(.0264, .0480, .0047, B); t(.0480, .0560, .0044, "Gunmetal", .0022); p.tube([(.0249, y, z), (.0251, y, z)], .0018, "Bright", 10)
def rv_hammer(p): plate(p, [(-6, -44), (4, -46), (8, -58), (20, -66), (20, -72), (8, -72), (0, -66), (-8, -76), (-20, -80), (-22, -76), (-12, -68), (-10, -54)], .0036, "Bright", .0010)
def rv_trigger(p): strip(p, [(40, -20), (39, -9), (43, 0), (51, 6)], [8, 6.5, 5, 3.5], .0032, "Bright")

# ---------------------------------------------------------------- pressure harpoon gun
def hp_body(p):
    limb(p, STOCK, W_, 32, 2.4); limb(p, [(-346, 27, 58, .0190), (-338, 26, 63, .0212), (-334, 25, 62, .0214)], "Gunmetal", 32, 2.4); plate(p, [(38, -64), (120, -72), (120, -20), (52, -18), (38, -26)], .0200, "Gunmetal", .003)
    tube(p, 112, 540, 0, 50, 19, "Gunmetal", 26); tube(p, 536, 552, 0, 50, 22, B, 26); bore(p, .5524, .050, .0120)
    for x in (128, 330, 470): tube(p, x - 6, x + 6, 0, 50, 21.5, B, 26)
    limb(p, [(150, -36, 12, .0215), (160, -33, 18, .0236), (220, -32, 19, .0240), (280, -33, 17, .0230), (296, -36, 10, .0190)], W_, 30, 2.6)
    for a, b, r, m in ((-24, 20, 15, B), (20, 128, 21, B), (128, 140, 17, B), (140, 156, 7, M)): p.tube([(a / 1000, 0, .086), (b / 1000, 0, .086)], r / 1000, m, 26) if 0 else p.tube([((a + 60) / 1000, .036, .046), ((b + 60) / 1000, .036, .046)], r / 1000, m, 26)  # pressure bottle on the left
    for x in (92, 168): p.tube([(x / 1000 - .003, .036, .046), (x / 1000 + .003, .036, .046)], .0222, "Gunmetal", 26)
    p.tube([(.214, .036, .046), (.232, .034, .050), (.240, .020, .056), (.246, .012, .060)], .0044, B, 12); [p.tube([(.150, .054, .060), (.150, .060, .064)], [.0125, .0125], B, 22), p.tube([(.150, .0600, .0640), (.150, .0606, .0644)], [.0105, .0105], "Paper", 22), p.box((.150, .0612, .0648), (.0008, .0008, .013), "Dark", (0, 40, 0), .0001)]
    strip(p, [(14, -8), (30, -6), (36, 8), (50, 17), (70, 18), (86, 10), (94, -6), (104, -18)], [9, 7, 5, 5, 5, 5, 6, 8], .0070, "Gunmetal")
    C = V((.130, -.040, .040)); p.tube([C + V((0, -.012, 0)), C + V((0, .014, 0))], .016, "Gunmetal", 20); [p.tube([C + V((0, s * .013, 0)), C + V((0, s * .015, 0))], .036, B, 28) for s in (-1, 1)]
    for k in range(3): p.tube([C + V((cos(a * pi / 12) * (.022 + .004 * k), -.008 + .008 * k + .002 * sin(a), sin(a * pi / 12) * (.022 + .004 * k))) for a in range(25)], .0046, "Canvas", 8, .8, cap=False)
    plate(p, [(514, -70), (518, -92), (526, -92), (530, -70)], .0016, "Gunmetal", .0004); p.box((.100, .0060, .0885), (.006, .006, .010), "Gunmetal", bev=.0006); p.box((.100, -.0060, .0885), (.006, .006, .010), "Gunmetal", bev=.0006); p.box((.100, 0, .0790), (.010, .020, .012), "Gunmetal", bev=.001)
def hp_spear(p):
    """Drawn in the barrel, ready to go."""
    L = lambda pts, r, m, n=14: p.tube([(x / 1000, 0, .050) for x in pts], [q / 1000 for q in r], m, n); L((150, 660), (6.4, 6.4), "Bright"); L((150, 162), (10, 10), "Gunmetal"); L((640, 668), (9.5, 7.5), "Gunmetal")
    plate(p, [(660, -58), (690, -64), (742, -50), (690, -36), (660, -42)], .0026, "Bright", .0016)
    for s in (-1, 1): p.tube([(.700, 0, .050 + s * .006), (.668, 0, .050 + s * .020), (.650, 0, .050 + s * .030)], [.0032, .0030, .0010], "Bright", 10)
    p.tube([(.640 + .0004 * a, cos(a * 1.05) * .0098, .050 + sin(a * 1.05) * .0098) for a in range(-40, 1)], .0024, "Canvas", 6, .8)
def hp_pump(p): p.tube([(.330, 0, .024), (.500, 0, .024)], .0048, "Bright", 14); limb(p, [(326, -24, 8, .010), (334, -24, 13, .0150), (392, -24, 13, .0150), (400, -24, 8, .010)], W_, 22, 2.4); plate(p, [(494, -34), (506, -34), (506, -16), (494, -16)], .008, "Gunmetal")
def hp_trigger(p): strip(p, [(52, -18), (50, -6), (54, 6), (61, 11)], [8, 7, 5, 3.5], .0034, "Bright")

# ---------------------------------------------------------------- turret rifle, from the picture: a drum on edge carries nine charges past the barrel
TX, TY, TK, TH = 1614, 335, .000575, 540; ART = "TurretArt"; HUB, LEVER, RAM, COCK = (1393, 250), (1462, 292), (1246, 208), (1500, 226)
kit.MATS.update({ART: (1, .35, 0)})
def turret(): G.K = TK; G.W = lambda x, y: ((TX - x) * TK, (TY - y) * TK)
def turret_textures():
    art_textures("Turret", ART, (2048, 512)); art_textures("Harmonica", HART, (2048, 1024))
def art_textures(sheet, ART, size):
    im = cv2.resize(cv2.imread(kit.HERE + f"/Source/{sheet}_Sheet.png"), size, interpolation=cv2.INTER_AREA).astype(np.float32) / 255; im = np.clip(im * 1.06, 0, 1); l = cv2.GaussianBlur(im.mean(2), (0, 0), 1.0); h = l - cv2.GaussianBlur(l, (0, 0), 18)
    gx, gy = np.gradient(h, axis=1) * 4, np.gradient(h, axis=0) * 4; n = np.dstack([-gx, -gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); w = lambda k, v: cv2.imwrite(f"{kit.TEX}T_{ART}_{k}.png", (np.clip(v, 0, 1) * 255).astype(np.uint8)); w("B", im); w("N", (n * .5 + .5)[..., ::-1]); w("R", .50 - .5 * h)
def wrapped(p, fn, back="Gunmetal", steep=.80, art=None):
    """Builds something, then lays the picture on its sides. Faces that look up or down get plain metal or wood."""
    k = len(p.f); fn()
    for i in range(k, len(p.f)):
        q = [p.v[j] for j in p.f[i]]; c = sum(q, V((0, 0, 0))) / len(q); n = sum(((a - c).cross(b - c) for a, b in zip(q, q[1:] + q[:1])), V((0, 0, 0)))
        if n.length < 1e-14 or abs(n.normalized().y) < 1 - steep: p.m[i] = back; p.uv[i] = None; continue
        m, x0, y0, k_, w_, h_, top = art or (ART, TX, TY, TK, 2243, TH, 130); p.m[i] = m; p.uv[i] = [((x0 - a.x / k_) / w_, 1 - (y0 - a.z / k_ - top) / h_) for a in q]; p.c[i] = 1.
def tr_body(p):
    R = lambda f, back="Gunmetal", s=.80: wrapped(p, f, back, s)
    def stock():
        limb(p, [(1590, 291, 40, .0185), (1622, 297, 42, .0180), (1668, 313, 42, .0176), (1716, 332, 43, .0178), (1756, 346, 50, .0184), (1800, 361, 62, .0192), (1870, 391, 76, .0204), (1960, 427, 88, .0214), (2060, 463, 100, .0218), (2130, 486, 108, .0214), (2166, 497, 106, .0200)], W_, 30, 2.5)
    R(stock, W_, .78); R(lambda: plate(p, [(2140, 374), (2200, 384), (2168, 424), (2150, 480), (2148, 540), (2168, 612), (2132, 594), (2126, 480)], .0205, W_, .002), "Gunmetal")
    R(lambda: plate(p, [(1254, 212), (1310, 210), (1476, 210), (1530, 218), (1572, 232), (1604, 246), (1594, 318), (1520, 298), (1462, 294), (1318, 292), (1256, 290)], .0170, M, .0022)); R(lambda: plate(p, [(1218, 222), (1256, 218), (1256, 288), (1218, 284)], .0185, M, .002))
    for s in (-1, 1): side(p, s * .0172, lambda: R(lambda: plate(p, ell(HUB[0], HUB[1], 26, 26, 0, 344, 21), .0016, "Bright", .0006)))
    for x0, x1, r in ((1224, 42, .0143),): X0, X1 = at(x0, 255)[0], at(x1, 255)[0]; Z = at(0, 255)[1]; R(lambda: p.tube([(X0, 0, Z), (X1, 0, Z)], [r, r * .98], M, 8, smooth=False), "Gunmetal", .75); bore(p, X1 + .0003, Z, .0062)
    p.box((at(112, 0)[0], 0, at(0, 224)[1]), (.016, .010, .008), "Gunmetal", bev=.001); X, Z = at(112, 150); strip(p, [(112, 226), (112, 166)], 5, .0014, "Gunmetal"); p.tube([(X, .0088 * cos(i * pi / 14), Z + .0088 * sin(i * pi / 14)) for i in range(29)], .0011, "Gunmetal", 10); p.box((X, 0, Z - .0045), (.003, .0016, .009), B, bev=.0002)  # raised, to see over the drum
    for q in (-1, 1): side(p, q * .0152, lambda: strip(p, [(1330, 214), (1352, 158), (1372, 153)], [14, 9, 9], .0014, "Gunmetal"))
    X, Z = at(1366, 150); p.box((X, 0, Z - .0040), (.006, .033, .0040), "Gunmetal", bev=.0006); [p.box((X, q * .0068, Z - .0008), (.005, .0100, .0050), "Gunmetal", bev=.0005) for q in (-1, 1)]
    X, Z = at(983, 224); p.tube([(X - .003, 0, at(0, 255)[1]), (X + .003, 0, at(0, 255)[1])], .0166, "Gunmetal", 8, smooth=False); strip(p, [(1452, 300), (1450, 328), (1466, 352), (1494, 362), (1524, 356), (1546, 340)], 7, .0045)
    R(lambda: limb(p, [(1744, 324, 40, .0206), (1772, 340, 52, .0222), (1810, 362, 76, .0226), (1850, 382, 82, .0228), (1886, 398, 70, .0216)], "Canvas", 26, 2.4), "Canvas", .72)
    for s, pts in ((1, [(1836, 440), (1888, 440), (1880, 520), (1872, 612), (1852, 618), (1848, 540)]), (-1, [(1836, 440), (1888, 440), (1880, 500), (1868, 560), (1852, 540)])): side(p, s * .018, lambda: R(lambda: plate(p, pts, .0012, "Canvas", .0002), "Canvas"))
    strip(p, [(1700, 392), (1712, 404), (1716, 430), (1718, 462)], 5, .0012, B); R(lambda: plate(p, ell(1718, 485, 21, 24, 0, 344, 18), .0022, B, .0006), B)
def tr_drum(p):
    """Turns one ninth each time the lever is worked."""
    R = lambda f: wrapped(p, f, "Gunmetal"); X, Z = at(*HUB)
    R(lambda: plate(p, ell(HUB[0], HUB[1], 86, 86, 0, 352, 44), .0135, M, .0018))
    for i in range(9): a = 2 * pi * i / 9; r = 86.3 * TK; C = V((X + cos(a) * r, 0, Z + sin(a) * r)); u = V((-sin(a), 0, cos(a))); p.face([C + u * cos(t * pi / 9) * .0068 + V((0, sin(t * pi / 9) * .0068, 0)) for t in range(18)], "Dark", out=(X, 0, Z))
def tr_lever(p):
    strip(p, [(1462, 292), (1448, 318), (1452, 344), (1476, 364), (1506, 366), (1532, 356), (1548, 340), (1566, 332), (1606, 346), (1650, 366), (1676, 388), (1672, 408), (1650, 418), (1616, 408), (1572, 384), (1552, 362), (1548, 342)], [9, 8, 7, 7, 7, 7, 8, 7, 7, 7, 8, 8, 8, 7, 7, 7, 7], .0062, "Gunmetal", .0008)
def tr_ram(p):
    strip(p, [(986, 182), (1006, 202), (1040, 204), (1084, 194), (1128, 200), (1164, 216), (1204, 218), (1246, 206), (1276, 190), (1290, 172)], [6, 9, 10, 10, 10, 10, 12, 13, 14, 15], .0056, "Gunmetal", .001); plate(p, [(1282, 184), (1276, 166), (1306, 156), (1314, 170), (1300, 182)], .0068, "Gunmetal", .001)
def tr_cock(p): strip(p, [(1500, 232), (1502, 208), (1508, 190), (1506, 178)], [10, 7, 6, 9], .0040, "Bright"); strip(p, [(1494, 210), (1514, 212), (1532, 208)], [6, 5, 4], .0050, "Bright")
def tr_trigger(p): strip(p, [(1500, 298), (1512, 312), (1516, 330), (1508, 348)], [9, 7, 5, 3.5], .0030, "Bright")

# ---------------------------------------------------------------- harmonica pistol, from the picture: nine chambers in a block that slides through the frame
HX, HY, HK = 1370, 450, .00023; HART = "HarmonicaArt"; HLEAN = (.0923, .2727); kit.MATS.update({HART: (1, .35, 0)})
def harm(): G.K = HK; G.W = lambda x, y: ((HX - x) * HK, (HY - y) * HK)
def HR(p, f, back="Gunmetal", s=.80): wrapped(p, f, back, s, (HART, HX, HY, HK, 1774, 887, 0))
def hm_body(p):
    HR(p, lambda: limb(p, [(1218, 352, 88, .0125), (1290, 372, 100, .0142), (1370, 430, 112, .0152), (1430, 520, 112, .0160), (1484, 620, 116, .0166), (1530, 710, 122, .0170), (1562, 800, 126, .0170), (1574, 842, 118, .0160)], W_, 30, 2.4), W_, .74)
    HR(p, lambda: plate(p, [(1080, 236), (1180, 228), (1290, 256), (1376, 296), (1368, 312), (1290, 280), (1240, 268), (1206, 300), (1206, 440), (1190, 462), (1110, 470)], .0135, M, .0016))
    HR(p, lambda: limb(p, [(1500, 654, 128, .0176), (1520, 700, 134, .0186), (1546, 750, 136, .0186), (1560, 780, 132, .0180)], "Canvas", 28, 2.5), W_, .62)
    HR(p, lambda: plate(p, [(548, 252), (640, 250), (852, 262), (850, 372), (640, 374), (548, 376)], .0142, M, .0016)); X0, X1 = at(552, 0)[0], at(40, 0)[0]; Z = at(0, 319)[1]
    HR(p, lambda: p.tube([(X0, 0, Z), (X1, 0, Z)], [.0124, .0122], M, 30), "Gunmetal", .85); HR(p, lambda: p.tube([(at(72, 0)[0], 0, Z), (X1 + .0004, 0, Z)], [.0131, .0131], B, 30), B, .85); bore(p, X1 + .0007, Z, .0078)
    X, Z = at(962, 319)                                                                                                                    # the frame the block runs through, open at both sides
    p.box((X, 0, Z + .0150), (.0560, .0300, .0052), M, bev=.0012); p.box((X, 0, Z - .0150), (.0560, .0300, .0060), M, bev=.0012); p.box((X + .0226, 0, Z), (.0106, .0300, .0350), M, bev=.0010); p.box((X - .0226, 0, Z), (.0106, .0300, .0350), M, bev=.0010)
    plate(p, [(838, 250), (1106, 238), (1110, 254), (1110, 268), (838, 268)], .0150, M, .0014)                                              # top strap
    plate(p, [(838, 372), (1112, 372), (1200, 392), (1216, 440), (1196, 470), (1130, 470), (1060, 446), (980, 436), (900, 430), (838, 408)], .0138, M, .0016)  # lower frame: holds the trigger and both ends of the guard
    for q in (-1, 1): side(p, q * .0139, lambda: strip(p, [(852, 392), (900, 414), (990, 422), (1064, 432), (1130, 454), (1180, 452)], 5, .0006, B)); screw(p, 1150, 424, .0140, .0036, "Bright"); screw(p, 880, 396, .0140, .0026, "Bright")
    for q in (-1, 1): [p.box((X + e * .0195, q * .0154, Z), (.0040, .0014, .0290), B, bev=.0004) for e in (-1, 1)]
    HR(p, lambda: plate(p, [(574, 384), (620, 376), (850, 376), (872, 440), (800, 424), (720, 396), (600, 398)], .0065, M, .001))
    strip(p, [(1180, 462), (1230, 482), (1248, 530), (1222, 588), (1160, 636), (1080, 658), (1010, 646), (954, 600), (930, 546), (918, 490), (912, 424)], [14, 16, 18, 16, 14, 14, 14, 14, 13, 13, 16], .0052, B); strip(p, [(1248, 540), (1290, 520), (1336, 538), (1372, 590)], [16, 14, 12, 10], .0052, B); limb(p, [(1004, 654, 6, .0014), (994, 676, 8, .0020), (974, 700, 15, .0036), (962, 716, 9, .0022)], B, 14, 2)
    for q, y in ((1, .0),): X, Z2 = at(1150, 312); screw(p, 1150, 312, .0137, .0030, "Bright")
    X, _ = at(108, 0); p.tube([(X, 0, .041), (X, 0, .0555)], [.0022, .0013], B, 12); p.tube([(X, 0, .0555), (X, 0, .0570), (X, 0, .0584), (X, 0, .0595)], [.0013, .0021, .0021, .0008], B, 14)                            # bead, stood up so you can see it over the hammer
    X, _ = at(872, 0); p.box((X, 0, .0530), (.006, .0150, .0060), B, bev=.0006); [p.box((X, q * .0048, .0575), (.003, .0058, .0050), B, bev=.0004) for q in (-1, 1)]
def hm_block(p):
    """Lies across the barrel and slides from left to right, drawn with the fifth chamber in line. One chamber every 10.6 mm."""
    X, Z = at(962, 319); n, pitch, hx, hz = 9, .0106, .0165, .0112; H = n * pitch / 2 + .0040
    p.box((X, 0, Z), (hx * 2, H * 2, hz * 2), "Gunmetal", bev=.0012, shade=1.); [p.box((X, q * H, Z), (hx * 2 + .0022, .0042, hz * 2 + .0022), B, bev=.0007) for q in (-1, 1)]
    p.box((X - .0065, 0, Z + hz + .0004), (.0115, H * 2 - .004, .0012), "Blued", bev=.0004); [p.box((X - .0065 + e * .0062, 0, Z + hz + .0009), (.0011, H * 2 - .004, .0014), B, bev=.0003) for e in (-1, 1)]
    for i in range(n):
        y = (i - 4) * pitch
        for e in (-1, 1): p.tube([(X + e * (hx - .0006), y, Z), (X + e * (hx + .0007), y, Z)], [.0049, .0047], "Bright", 20); p.face([(X + e * (hx + .0009), y + cos(t * pi / 9) * .0037, Z + sin(t * pi / 9) * .0037) for t in range(18)], "Dark" if e > 0 else B, out=(X, y, Z))
        p.tube([(X - .0065, y, Z + hz + .0008), (X - .0065, y, Z + hz + .0018)], [.0034, .0032], B, 16); p.face([(X - .0065 + cos(t * pi / 8) * .0024, y + sin(t * pi / 8) * .0024, Z + hz + .0020) for t in range(16)], "Dark", out=(X, y, Z))
def hm_latch(p): HR(p, lambda: plate(p, [(630, 232), (644, 228), (800, 216), (1010, 218), (1066, 236), (1086, 258), (1060, 262), (884, 262), (780, 268), (660, 262), (640, 256)], .0110, B, .0014), B)
def hm_hammer(p): HR(p, lambda: limb(p, [(984, 214, 16, .0050), (1010, 204, 22, .0068), (1050, 204, 22, .0070), (1090, 206, 17, .0060), (1116, 184, 13, .0052), (1132, 156, 12, .0052), (1160, 146, 12, .0056), (1172, 150, 6, .0040)], "Bright", 18, 2.4), "Bright")
def hm_trigger(p): strip(p, [(1068, 420), (1074, 470), (1068, 520), (1048, 564), (1014, 594)], [30, 27, 22, 16, 9], .0036, "Bright")

NEW = {"Shotgun": {"Shotgun_Body": sg_body, "Shotgun_Barrels": sg_barrels, "Shotgun_Hammer_L": sg_hammer(1), "Shotgun_Hammer_R": sg_hammer(-1), "Shotgun_Trigger": sg_trigger, "Round_12": shell, "Case_12": shell_empty},
       "Revolver": {"Revolver_Body": rv_body, "Revolver_Barrel": rv_barrel, "Revolver_Cylinder": rv_cyl, "Revolver_Shells": rv_shells, "Revolver_Hammer": rv_hammer, "Revolver_Trigger": rv_trigger},
       "Harpoon": {"Harpoon_Body": hp_body, "Harpoon_Spear": hp_spear, "Harpoon_Pump": hp_pump, "Harpoon_Trigger": hp_trigger}}
NEW["Turret"] = {"Turret_Body": tr_body, "Turret_Drum": tr_drum, "Turret_Lever": tr_lever, "Turret_Ram": tr_ram, "Turret_Cock": tr_cock, "Turret_Trigger": tr_trigger}
NEW["Harmonica"] = {"Harmonica_Body": hm_body, "Harmonica_Block": hm_block, "Harmonica_Latch": hm_latch, "Harmonica_Hammer": hm_hammer, "Harmonica_Trigger": hm_trigger}
for g, d in NEW.items(): M_.GUNS[g] = (turret if g == "Turret" else harm if g == "Harmonica" else mm, d); M_.PARTS.update(d)
CAMS = {"Harmonica": (((.07, -.62, .02), (.075, 0, -.004), 62), ((-.12, .34, .14), (.07, 0, .0), 52), ((.34, -.28, -.02), (.07, 0, .0), 56)), "Turret": (((.27, -2.0, .02), (.27, 0, .0), 50), ((-.26, -.55, .30), (.10, 0, .02), 42), ((.36, -.42, .20), (.08, 0, .03), 48)), "Shotgun": (((.06, -1.25, .05), (.06, 0, .03), 58), ((-.20, -.55, .34), (.10, 0, .03), 46), ((.40, -.40, .22), (.10, 0, .04), 50)), "Revolver": (((.10, -.80, .03), (.10, 0, .03), 78), ((-.20, -.30, .22), (.08, 0, .04), 50), ((.36, -.26, .14), (.08, 0, .04), 52)), "Harpoon": (((.18, -1.5, .04), (.18, 0, .03), 50), ((-.22, .60, .32), (.14, 0, .04), 42), ((.46, -.46, .24), (.14, 0, .04), 44))}
def render(out, only):
    rows = []
    for g in only:
        row = []
        for i, (a, b, l) in enumerate(CAMS[g]):
            sc = kit.scene(); kit.setup(sc, kit.opt("--w", 640), kit.opt("--w", 640) * 21 // 32, 24)
            for n in NEW[g]:
                if not n.startswith(("Round_", "Case_")): o = bpy.data.objects.new(n, M_.build(n)); sc.collection.objects.link(o)
            M_.light_up(sc, b); cam = kit.camera(sc, a, b, l); cam.data.clip_start = .01; sc.render.filepath = "/tmp/n.exr"; bpy.ops.render.render(write_still=True); kit.grade("/tmp/n.exr", "/tmp/n.jpg", cam, [], False, 2.1); row.append(cv2.imread("/tmp/n.jpg"))
        rows.append(np.hstack(row))
    cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 92])
def export():
    sc = kit.scene()
    for d in NEW.values():
        for n in d: o = bpy.data.objects.new("SM_" + n, M_.build(n)); sc.collection.objects.link(o); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.export_scene.fbx(filepath=f"{kit.HERE}/Weapons/SM_{n}.fbx", use_selection=True, object_types={"MESH"}, mesh_smooth_type="FACE", colors_type="LINEAR", bake_anim=False, path_mode="STRIP"); print(n, len(o.data.polygons)); bpy.data.objects.remove(o)
if __name__ == "__main__" and sys.argv[1] == "textures": turret_textures()
elif __name__ == "__main__": render(sys.argv[2], [a for a in sys.argv[3:] if a in NEW] or list(NEW)) if sys.argv[1] == "render" else export()
