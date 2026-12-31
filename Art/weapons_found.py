"""What you can only find: a derringer, a musket, a cavalry sabre, a sledgehammer and a fire axe; and the bear trap. The spear, the sword cane, the rapier, the machete and the bone katana are Flick's own (melee_models.py).
The guns are like weapons_new.py's: millimetres, muzzle +X, up +Z, origin at the grip, moving parts separate. The others are metres, lying along +X with the middle of the grip at 0,0,0;
belt.py says how they sit in the hand. SM_Find_* are the guns in one piece, for lying about.
  python3 Art/weapons_found.py export | render OUT.jpg | swing OUT.jpg [Sabre|Sledge|Axe|Spear|Hurl|Cane|Rapier|Machete|Katana|Trap] | sheet OUT.jpg (the newest)"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Content", "Python"))
import kit, belt, melee_models as MM, bpy, cv2, numpy as np, weapons as G, weapons_more as M_, weapons_new as N_, held as H
from kit import P, V, pi, sin, cos
from weapons_more import plate, strip, limb, rod, screw, ell, side, bore, scale, at
from weapons_new import mm, tube, STOCK
M, B, W_ = "Blued", "OldBrass", "GunWood"

# ---------------------------------------------------------------- derringer: two short barrels, one over the other, that tip up
LOW, HIGH = 37, 55                                                                                                                         # the heights of the two bores
def dr_body(p):
    limb(p, [(12, -20, 12, .0092), (5, -8, 14, .0112), (-3, 8, 14.5, .0126), (-12, 24, 15, .0130), (-21, 37, 13, .0120), (-28, 46, 8, .0086), (-30, 49, 4, .005)], W_, 28, 2.2); screw(p, -8, 14, .0130, .0036, B)
    plate(p, [(-10, -30), (-4, -46), (8, -56), (20, -68), (28, -70), (28, -60), (22, -58), (22, -28), (50, -26), (54, -20), (46, -14), (16, -10), (2, -8), (-6, -16)], .0084, B, .0014)
    for s in (-1, 1): side(p, s * .0085, lambda: strip(p, [(-2, -38), (8, -48), (16, -46), (18, -34), (10, -26), (0, -26)], 2, .0004, M, .0002)); screw(p, 25, -65, .0090, .0034, "Bright")
    plate(p, [(28, -18), (48, -18), (46, -8), (34, -5), (28, -10)], .0046, B, .0010)                                                       # the sheath the trigger sits in
def dr_barrels(p):
    for z in (LOW, HIGH):
        tube(p, 24, 98, 0, z, 8.8, "Bright", 28, 8.4); bore(p, .0982, z / 1000, .0053); bore(p, .0238, z / 1000, .0056)
        p.face([(.0237, .0056 * cos(a * pi / 10), z / 1000 + .0056 * sin(a * pi / 10)) for a in range(20)], "Dark", out=(.2, 0, z / 1000))
    plate(p, [(24, -50), (97, -50), (97, -42), (24, -42)], .0078, "Bright", .0008); plate(p, [(26, -64.5), (96, -63.5), (96, -61), (26, -61)], .0036, "Bright", .0005)
    plate(p, [(88, -62), (91, -68), (95, -67), (96, -62)], .0012, B, .0003); plate(p, [(24, -72), (30, -70), (30, -60), (24, -60)], .0050, "Bright", .0006)
def dr_hammer(p): plate(p, [(6, -44), (14, -52), (20, -54), (21, -58), (8, -60), (-4, -70), (-8, -68), (0, -56), (2, -46)], .0034, "Bright", .0008)
def dr_trigger(p): strip(p, [(38, -14), (37, -7), (40, -1), (45, 3)], [6, 5, 4, 2.6], .0024, "Bright")
def dr_rounds(p):
    for z in (LOW, HIGH):
        p.tube([(.0205, 0, z / 1000), (.0218, 0, z / 1000)], .0068, B, 18); p.tube([(.0218, 0, z / 1000), (.0330, 0, z / 1000)], .0053, B, 18); p.tube([(.0330, 0, z / 1000), (.0372, 0, z / 1000), (.0395, 0, z / 1000)], [.0050, .0042, .0016], "Bright", 16)

# ---------------------------------------------------------------- musket: a flintlock as long as you are to the shoulder
BZ = 48                                                                                                                                    # the height of the bore
def lock(): scale(.0008, -128, 48)                                                                                                         # its lock is drawn like the volley gun's
def mu_body(p):
    limb(p, [(x, y + 4, h, w) for x, y, h, w in STOCK[:-2]] + [(52, -32, 25, .0200), (90, -33, 23, .0206), (150, -34, 20, .0196), (300, -35, 17, .0178), (600, -36, 15, .0164), (900, -37, 13.5, .0152), (968, -38, 12, .0144)], W_, 32, 2.4)
    limb(p, [(-346, 30, 59, .0196), (-338, 30, 63, .0214), (-334, 29, 62, .0216)], B, 32, 2.4); limb(p, [(958, -38, 13, .0154), (978, -38.5, 12.6, .0152)], B, 28, 2.4)
    tube(p, 92, 300, 0, BZ, 13.4, M, 32, 12.0); tube(p, 300, 1078, 0, BZ, 12.0, M, 32, 10.2); tube(p, 1078, 1081, 0, BZ, 10.4, "Bright"); bore(p, 1.0813, BZ / 1000, .0080); tube(p, 84, 96, 0, BZ, 13.8, "Bright", 8, smooth=False)
    plate(p, [(1052, -57.5), (1056, -65), (1062, -65), (1066, -57.5)], .0017, B, .0004)
    for x in (360, 620, 850): tube(p, x, x + 34, 0, 23.5, 5.6, B, 18)                                                                       # what the rod sits in
    p.tube([(.700, 0, .016), (.700, .0, .004), (.712, 0, -.008), (.730, 0, -.010), (.742, 0, .002), (.742, 0, .016)], .0022, "Bright", 10)
    for x in (300, 640, 880): p.tube([(x / 1000, -.0185, .046), (x / 1000, .0185, .046)], .0016, "Bright", 10)
    lock()
    side(p, -.0186, lambda: plate(p, [(-96, 2), (-82, -13), (-50, -20), (0, -22), (44, -18), (54, -4), (40, 12), (-20, 18), (-60, 18), (-86, 12)], .0034, "Bright"))
    for x, y in ((-84, 0), (38, 2)): side(p, -.0220, lambda: screw(p, x, y, .0006, .0026, M))
    side(p, -.0262, lambda: plate(p, [(-22, -20), (18, -22), (16, -10), (6, -4), (-10, -4), (-20, -10)], .0060, "Bright")); side(p, -.0246, lambda: strip(p, [(46, 4), (30, 8), (10, 6), (2, 2), (8, -2), (36, -8)], 4, .0016, "Bright", .0004))
    strip(p, [(-150, 58), (-128, 62), (-112, 80), (-92, 90), (-68, 88), (-52, 74), (-44, 56), (-20, 50), (30, 44), (60, 40)], [7, 6, 6, 7, 7, 6, 6, 7, 8, 5], .0060, B); mm()
def mu_cock(p): lock(); M_.vo_cock(p); p.v[:] = [V((q[0], q[1] + .004, q[2])) for q in p.v]; mm()
def mu_frizzen(p): lock(); M_.vo_frizzen(p); p.v[:] = [V((q[0], q[1] + .003, q[2])) for q in p.v]; mm()
def mu_trigger(p): lock(); M_.vo_trigger(p); mm()
def mu_ramrod(p): tube(p, 128, 1072, 0, 23.5, 3.1, "Bright", 12); tube(p, 1058, 1074, 0, 23.5, 4.4, "Bright", 14, 5.4)
def mu_charge(p): p.sheet = .0002; p.tube([(-.034, 0, 0), (-.032, 0, 0), (.030, 0, 0), (.040, 0, 0), (.048, 0, 0)], [.006, .0088, .0088, .0060, .0030], "Paper", 14)
NEW = {"Derringer": {"Derringer_Body": dr_body, "Derringer_Barrels": dr_barrels, "Derringer_Hammer": dr_hammer, "Derringer_Trigger": dr_trigger, "Derringer_Rounds": dr_rounds},
       "Musket": {"Musket_Body": mu_body, "Musket_Cock": mu_cock, "Musket_Frizzen": mu_frizzen, "Musket_Trigger": mu_trigger, "Musket_Ramrod": mu_ramrod, "Musket_Charge": mu_charge}}
for g, d in NEW.items(): M_.GUNS[g] = (mm, d); M_.PARTS.update(d)

# ---------------------------------------------------------------- to hit things with
def sabre():
    p = P("Sabre"); p.sheet = .0003; n = 26
    p.tube([(-.066, 0, -.004), (-.040, 0, 0), (0, 0, .002), (.040, 0, 0), (.058, 0, 0)], [.0118, .0134, .0146, .0132, .0120], "Leather", 18)
    for i in range(12): x = -.056 + i * .0095; p.tube([(x + .0016 * sin(a), .0148 * sin(a), .0150 * cos(a)) for a in [2 * pi * k / 14 for k in range(15)]], .0011, B, 6, cap=False)
    p.tube([(-.082, 0, -.006), (-.076, 0, -.005), (-.066, 0, -.004)], [.008, .0150, .0142], B, 18); p.tube([(.058, 0, 0), (.066, 0, 0)], .0160, B, 18)
    guard = [(.062, 0, -.014), (.064, 0, -.052), (.044, 0, -.070), (0, 0, -.074), (-.044, 0, -.062), (-.074, 0, -.030), (-.079, 0, -.008)]
    p.tube(guard, .0042, B, 12); [p.tube([(x, y + s * .024 * math.sin(math.pi * (i + 1) / 8), z) for i, (x, y, z) in enumerate(guard)], .0030, B, 10) for s in (-1, 1)]
    p.box((.064, 0, -.004), (.006, .058, .050), B, bev=.002); p.tube([(.064, 0, .020), (.060, 0, .040), (.050, 0, .046)], [.005, .004, .006], B, 12)
    L = .80; path = []                                                                                                                     # curved, one edge, a groove along each side, clipped at the point
    for i in range(n + 1): t = i / n; x = .066 + L * t; mid = -.052 * t * t + .012 * t; h = .0165 * (1 - .22 * t) * min(1, (1 - t) * 9 + .06); path.append((x, mid + h + 0, mid - h, .0042 * (1 - .55 * t)))
    for (x0, a0, b0, t0), (x1, a1, b1, t1) in zip(path, path[1:]):
        for s in (-1, 1):
            m0, m1, e0, e1 = a0 + (b0 - a0) * .42, a1 + (b1 - a1) * .42, a0 + (b0 - a0) * .72, a1 + (b1 - a1) * .72; c = ((x0 + x1) / 2, 0, (m0 + m1) / 2)
            for q, sh in (([(x0, s * t0, a0), (x1, s * t1, a1), (x1, s * t1 * .55, m1), (x0, s * t0 * .55, m0)], .8), ([(x0, s * t0 * .55, m0), (x1, s * t1 * .55, m1), (x1, s * t1 * .8, e1), (x0, s * t0 * .8, e0)], 1.), ([(x0, s * t0 * .8, e0), (x1, s * t1 * .8, e1), (x1, 0, b1), (x0, 0, b0)], 1.3)): p.face(q, "Bright", sh, out=(c[0], -s * 0, c[2]))
        p.face([(x0, -t0, a0), (x1, -t1, a1), (x1, t1, a1), (x0, t0, a0)], "Bright", .8, out=((x0 + x1) / 2, 0, b0))
    return p.mesh()
def haft(p, a, b, r, bend=0.):
    k = 9; p.tube([(a + (b - a) * i / k, 0, bend * sin(pi * i / k)) for i in range(k + 1)], [r * (1.18 if i == 0 else .95 + .16 * abs(i / k - .55)) for i in range(k + 1)], "GunWood", 18, 1.6)
def sledge():
    p = P("Sledge"); p.sheet = .0003; haft(p, -.24, .60, .0165); X = .565
    for s in (-1, 1):
        p.tube([(X, 0, s * .010), (X, 0, s * .040)], [.0310, .0290], "Gunmetal", 8, smooth=False); p.tube([(X, 0, s * .040), (X, 0, s * .064)], [.0270, .0290], "Gunmetal", 8, smooth=False); p.tube([(X, 0, s * .064), (X, 0, s * .072), (X, 0, s * .074)], [.0310, .0300, .0260], "Bright", 20)
    p.box((X, 0, 0), (.056, .062, .046), "Gunmetal", bev=.006); p.box((.604, 0, 0), (.010, .020, .012), "Bright", bev=.001)
    for x in (.44, .49): p.tube([(x, 0, 0), (x + .012, 0, 0)], .0186, "Strap", 18)
    for i in range(11): p.tube([(-.12 + i * .017, 0, 0), (-.108 + i * .017, 0, 0)], .0178 + .0006 * (i % 2), "Strap", 18)
    return p.mesh()
def axe():
    p = P("Axe"); p.sheet = .0003; haft(p, -.24, .56, .0152, .012); X = .515
    for (y0, y1, z0, z1, h0, h1) in ((.0165, .0150, -.026, .010, .030, .027), (.0150, .0090, .010, .050, .027, .036), (.0090, .0045, .050, .088, .036, .055), (.0045, .0002, .088, .112, .055, .068)):
        for s in (-1, 1): p.face([(X - h0, s * y0, z0), (X + h0, s * y0, z0), (X + h1, s * y1, z1), (X - h1, s * y1, z1)], "Bright" if z0 > .08 else "RedPaint" if "RedPaint" in kit.MATS else "Iron", 1., out=(X, 0, (z0 + z1) / 2))
        for s in (-1, 1): p.face([(X + s * h0, -y0, z0), (X + s * h0, y0, z0), (X + s * h1, y1, z1), (X + s * h1, -y1, z1)], "Iron", .9, out=(X, 0, (z0 + z1) / 2))
    p.tube([(X, 0, -.024), (X, 0, -.060), (X - .004, 0, -.098), (X - .012, 0, -.128)], [.0170, .0120, .0075, .0010], "Iron", 4, smooth=False)     # the spike at the back
    p.box((X, 0, -.026), (.060, .033, .010), "Iron", bev=.002); p.box((.562, 0, .004), (.010, .018, .012), "Bright", bev=.001)
    for i in range(9): z = .012 * sin(pi * (.146 + i * .017) / .80); p.tube([(-.10 + i * .017, 0, z), (-.088 + i * .017, 0, z)], .0166 + .0006 * (i % 2), "Strap", 18)
    return p.mesh()
JAW, TEETH = .165, 9
def trap(shut):
    """Lying on the ground, its springs along X. Open, the jaws lie flat; shut, they stand up and meet."""
    p = P("Trap_" + ("Shut" if shut else "Open")); p.sheet = .0003; m = "Gunmetal"; lift = math.radians(80 if shut else 6)
    p.box((0, 0, .006), (.44, .030, .010), m, bev=.002); p.box((0, 0, .006), (.030, .26, .010), m, bev=.002)
    for s in (-1, 1):                                                                                                                      # a bent leaf at each end: up when it is shut, squeezed down when it is set
        h = .085 if shut else .040; bow = [(s * .19, .010), (s * .245, .012), (s * .295, .016 + h * .25), (s * .300, .020 + h * .55), (s * .262, .018 + h * .9), (s * .20, .016 + h), (s * (JAW - .002), .014 + h)]
        for y in (-.013, 0, .013): p.tube([(x, y, z) for x, z in bow], .0065, "Gunmetal", 10)
        p.tube([(s * (JAW + .004), .030 * sin(a), .014 + h + .0 * cos(a)) for a in [2 * pi * k / 16 for k in range(17)]], .0060, "Gunmetal", 10, cap=False)      # the eye that rides up the jaws
        p.box((s * JAW, 0, .022), (.012, .048, .034), m, bev=.002); p.tube([(s * JAW, -.028, .024), (s * JAW, .028, .024)], .0040, "Bright", 10)
        q = [(JAW * cos(pi * k / 22), s * JAW * .92 * sin(pi * k / 22)) for k in range(23)]; up = lambda x, r, o=0.: (x, s * .010 + r * cos(lift) - s * o * sin(lift), .024 + abs(r) * sin(lift) + o * cos(lift))
        p.tube([up(x, r) for x, r in q], .0068, m, 10)
        for k in range(TEETH):
            a = pi * (k + (.5 if s > 0 else 1.) - (0 if s > 0 else .25)) / (TEETH + .25); x, r = JAW * cos(a), s * JAW * .92 * sin(a); p.tube([up(x, r, .003), up(x, r, .018), up(x, r, .036)], [.0085, .0055, .0006], "Bright", 6, smooth=False)
    z = .012 if shut else .026; p.tube([(0, 0, z), (0, 0, z + .004)], .040, "Iron", 24); p.tube([(0, 0, .008), (0, 0, z)], .007, m, 10); p.box((0, .075, z), (.012, .10, .005), m, bev=.001)
    for i in range(7):                                                                                                                     # a bit of chain, and the ring it is pegged down by
        c = (.20 + .024 * i, .040 + .020 * i + .010 * sin(i * 1.4), .008); f = V((.77, .64, 0)); g = V((-.64, .77, 0)) if i % 2 else V((0, 0, 1)); p.tube([tuple(V(c) + f * (.017 * cos(a)) + g * ((.010 if i % 2 else .007) * sin(a))) for a in [2 * pi * k / 12 for k in range(13)]], .0028, m, 8, cap=False)
    p.tube([(.375 + .022 * cos(a), .180 + .022 * sin(a), .006) for a in [2 * pi * k / 18 for k in range(19)]], .0040, m, 8, cap=False); return p.mesh()
def trap_open(): return trap(False)
def trap_shut(): return trap(True)
MELEE = {"Sabre": sabre, "Sledge": sledge, "Axe": axe, **{n: (lambda n=n: MM.load(n)) for n in ("Spear", "Cane", "Rapier", "Machete", "Katana")}}
MORE = {"Cane_Sheath": lambda: MM.load("Cane_Sheath"), "Trap_Open": trap_open, "Trap_Shut": trap_shut}
LYING, PICTURE = {"Cane": lambda: MM.both(("Cane", 0), ("Cane_Sheath", .175)), "Katana": lambda: MM.both(("Katana", 0), ("Katana_Sheath", 0))}, {"Cane": lambda: MM.both(("Cane", 0), ("Cane_Sheath", .40)), "Trap": trap_open}                                                               # ones that look different on the floor, or in their picture

def save(o, path): bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, mesh_smooth_type="FACE", colors_type="LINEAR", bake_anim=False, path_mode="STRIP"); print(os.path.basename(path), len(o.data.polygons), [round(v, 3) for v in o.dimensions]); bpy.data.objects.remove(o)
def lie(o):
    """On its left side, its middle over 0,0 and its underneath at 0."""
    o.data.transform(kit.Matrix.Rotation(-pi / 2, 4, "X")); q = [v.co for v in o.data.vertices]; lo, hi = [[f(v[i] for v in q) for i in range(3)] for f in (min, max)]
    o.data.transform(kit.Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))); return o
def whole(g):
    """A gun in one piece, as it lies."""
    import guns as GU, gun_preview as GP
    q = GU.pose(GU.GUNS[g], dict(aim=0., run=0., wall=0.), None, 0., 0., GU.GUNS[g]["holds"]); obs = []
    for n, a in q["parts"].items():
        if a is None or n.startswith("Hand"): continue
        o = bpy.data.objects.new(n, GP.mesh(GU.GUNS[g]["parts"][n].mesh or n).copy()); bpy.context.scene.collection.objects.link(o); o.data.transform(H.ue(*a)); obs.append(o)
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1: bpy.ops.object.join()
    return obs[0]
def export():
    sc = kit.scene(); only = sys.argv[2:]                                                                                                  # export Spear Cane: only those
    if only:
        import guns as GU
        for g in [g for g in only if g in GU.ORDER]: o = lie(whole(g)); o.name = "SM_Find_" + g; save(o, f"{kit.HERE}/Held/SM_Find_{g}.fbx")
        only = [n for n in only if n not in GU.ORDER]
        for n in only: n in MM.FIT or (o := bpy.data.objects.new("SM_" + n, {**MELEE, **MORE}[n]()), sc.collection.objects.link(o), save(o, f"{kit.HERE}/Held/SM_{n}.fbx")); n in MELEE and (o := bpy.data.objects.new("SM_Find_" + n, LYING.get(n, MELEE[n])()), sc.collection.objects.link(o), save(lie(o), f"{kit.HERE}/Held/SM_Find_{n}.fbx"))
        return
    for d in NEW.values():
        for n in d: o = bpy.data.objects.new("SM_" + n, M_.build(n)); sc.collection.objects.link(o); save(o, f"{kit.HERE}/Weapons/SM_{n}.fbx")
    for n, f in {**MELEE, **MORE}.items():
        if n in MM.FIT: continue                                                                                                           # melee_models.py wrote those
        o = bpy.data.objects.new("SM_" + n, f()); sc.collection.objects.link(o); save(o, f"{kit.HERE}/Held/SM_{n}.fbx")
    import guns as GU
    for g in GU.ORDER: o = lie(whole(g)); o.name = "SM_Find_" + g; save(o, f"{kit.HERE}/Held/SM_Find_{g}.fbx")
    for n, f in MELEE.items(): o = bpy.data.objects.new("SM_Find_" + n, LYING.get(n, f)()); sc.collection.objects.link(o); save(lie(o), f"{kit.HERE}/Held/SM_Find_{n}.fbx")
def shot(sc, objs, a, b, l, w=800, h=420):
    [sc.collection.objects.link(o) for o in objs]; M_.light_up(sc, b); cam = kit.camera(sc, a, b, l); cam.data.clip_start = .01; sc.render.filepath = f"/tmp/f{os.getpid()}.exr"; bpy.ops.render.render(write_still=True); kit.grade(f"/tmp/f{os.getpid()}.exr", f"/tmp/f{os.getpid()}.jpg", cam, [], False, 2.1); [bpy.data.objects.remove(o) for o in list(sc.objects)]; return cv2.imread(f"/tmp/f{os.getpid()}.jpg")
def render(out):
    sc = kit.scene(); kit.setup(sc, 800, 420, 24); rows = []
    for g, cams in (("Derringer", (((.03, -.42, .06), (.03, 0, .02), 60), ((-.14, -.26, .16), (.03, 0, .03), 56))), ("Musket", (((.36, -2.6, .05), (.36, 0, .02), 50), ((-.16, -.42, .24), (.09, 0, .04), 45)))):
        rows.append(np.hstack([shot(sc, [bpy.data.objects.new(n, M_.build(n)) for n in NEW[g] if n != "Musket_Charge"], *c) for c in cams]))
    rows.append(np.hstack([shot(sc, [bpy.data.objects.new(n, MELEE[n]())], *c) for n, c in (("Sabre", ((.38, -1.7, .3), (.38, 0, 0), 55)), ("Sledge", ((.4, -1.1, .5), (.2, 0, 0), 45)))])); a = shot(sc, [bpy.data.objects.new("Axe", axe())], (.4, -1.1, .5), (.2, 0, 0), 45); rows.append(np.hstack([a, np.zeros_like(a)]))
    cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 90])
NEWER = ("Spear", "Hurl", "Cane", "Rapier", "Machete", "Katana", "Trap")
def sheet(out):
    sc = kit.scene(); kit.setup(sc, 800, 420, 32); new = lambda *f: [bpy.data.objects.new("x", g()) for g in f]
    a = [shot(sc, new(MELEE["Spear"]), (.35, -2.3, .5), (.35, 0, 0), 42), shot(sc, new(PICTURE["Cane"]), (.35, -1.6, .4), (.35, 0, 0), 42), shot(sc, new(MELEE["Rapier"]), (.40, -1.7, .4), (.40, 0, 0), 42), shot(sc, new(MELEE["Machete"]), (.22, -.95, .2), (.22, 0, 0), 42), shot(sc, new(MELEE["Katana"]), (.36, -1.6, .3), (.36, 0, 0.04), 42), shot(sc, new(LYING["Katana"]), (.36, -1.6, .3), (.36, 0, 0.04), 42), shot(sc, new(trap_open), (.35, -.75, .55), (.03, 0, .02), 48), shot(sc, new(trap_shut), (.35, -.75, .45), (.03, 0, .06), 48)]
    cv2.imwrite(out, np.vstack([np.hstack(a[i:i + 2]) for i in (0, 2, 4, 6)]), [cv2.IMWRITE_JPEG_QUALITY, 90])
def swing(out, only):
    """What you see in your hand, at moments through a swing."""
    w, h = 480, 270; sc = kit.scene(); kit.setup(sc, w, h, 12); hand, left = H.PARTS["Hand_Pistol"](), H.PARTS["Hand_L"](); rows = []
    for n in only:
        me, row, k = {**MELEE, "Trap": trap_shut}[belt.MODEL.get(n, n)](), [], belt.MOVES[n]; stick = MM.load("Cane_Sheath") if n == "Cane" else None; times = [k["hits"] * v for v in (.35, .6, .8, 1.)] + [k["hits"] + (k["time"] - k["hits"]) * v for v in (.25, .6)] if n in NEWER else [k["time"] * v for v in (.12, .25, .4, .5, .6, .8)]
        for t in times:
            m = H.ue(*belt.moved(n, t)); g = m @ H.ue(*belt.gripped(n, t)); cam = kit.camera(sc, (0, 0, 0), (1, 0, 0), 18); cam.data.angle_x = math.radians(90); cam.data.clip_start = .02
            for q, a in [(hand, m), (me, g)] + ([(left, H.ue(*belt.other(n, t)))] if belt.other(n, t) else []) + ([(stick, H.ue(*belt.other(n, t)) @ H.ue(*belt.SHEATH))] if stick else []): o = bpy.data.objects.new("x", q); sc.collection.objects.link(o); o.matrix_world = a
            bpy.data.worlds[-1].node_tree.nodes["Background"].inputs[0].default_value = (.035, .035, .04, 1)
            for p, c, e, r in (((-.2, .9, .7), (1, .72, .45), 26, .3), ((1.2, -1.0, .8), (.6, .75, 1), 22, .4), ((-.3, -.6, .2), (1, .85, .7), 5, .3)): d = bpy.data.lights.new("l", "POINT"); d.color = c; d.energy = e; d.shadow_soft_size = r; d.energy *= 1.6 if n in NEWER else 1; o = bpy.data.objects.new("l", d); o.location = p; sc.collection.objects.link(o)
            sc.render.filepath = f"/tmp/f{os.getpid()}.exr"; bpy.ops.render.render(write_still=True); kit.grade(f"/tmp/f{os.getpid()}.exr", f"/tmp/f{os.getpid()}.jpg", cam, [], False, 1.7); im = cv2.imread(f"/tmp/f{os.getpid()}.jpg"); cv2.putText(im, f"{n} {t:.2f}", (8, 22), cv2.FONT_HERSHEY_DUPLEX, .6, (150, 205, 235), 1); row.append(im); [bpy.data.objects.remove(o) for o in list(sc.objects)]
        rows += [np.hstack(row[:3]), np.hstack(row[3:])]
    cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 90])
if __name__ == "__main__": render(sys.argv[2]) if sys.argv[1] == "render" else swing(sys.argv[2], [a for a in sys.argv[3:] if a in belt.MOVES] or list(MELEE)) if sys.argv[1] == "swing" else sheet(sys.argv[2]) if sys.argv[1] == "sheet" else export()
