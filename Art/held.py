"""What you see in your own hands: gloves and sleeves that fit the B.R.Co rifle, its empty case, and the flat card the HUD is drawn on.
Metres, in the rifle's own space (muzzle +X, up +Z, your left +Y), so everything hangs off the rifle at 0,0,0.
  python3 Art/held.py textures | export | render OUT.jpg [hip|aim|run|load] [--map lantern_row --cam street]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Content", "Python"))
import kit, bpy, cv2, numpy as np
import weapons as G
from kit import P, V
HERE = kit.HERE
kit.MATS.update(Leather=(.17, 0, 0), Wool=(.20, 0, 0), Skin=(.13, 0, 0), Strap=(1, 0, 0))

def textures():
    """Colour comes straight from the painted sheets in Art/Source; relief and shine are worked out from it."""
    def one(name, src, crop, size, relief, rough, dip, bright=1.):
        im = cv2.imread(f"{HERE}/Source/Hand_{src}.jpg"); x0, y0, x1, y1 = crop or (0, 0, im.shape[1], im.shape[0]); im = cv2.resize(im[y0:y1, x0:x1], size, interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        l = im.mean(2); pad = lambda v, r: cv2.GaussianBlur(np.pad(v, 64, mode="wrap"), (0, 0), r)[64:-64, 64:-64]; h = l - pad(l, 18); f = pad(h, .8)
        gx = (np.roll(f, -1, 1) - np.roll(f, 1, 1)) * relief; gy = (np.roll(f, -1, 0) - np.roll(f, 1, 0)) * relief; m = np.dstack([-gx, gy, np.ones_like(f)]); m /= np.linalg.norm(m, axis=2, keepdims=True)
        w = lambda k, v: cv2.imwrite(f"{kit.TEX}T_{name}_{k}.png", (np.clip(v, 0, 1) * 255).astype(np.uint8)); w("B", im * bright); w("N", (m * .5 + .5)[..., ::-1]); w("R", rough - dip * h / max(.01, h.std()) * .25)
    one("Leather", "Leather", None, (1024, 1024), 5., .62, .16); one("Wool", "Sleeve", None, (1024, 1024), 6., .84, .06); one("Skin", "Skin", None, (1254, 1254), 3.0, .56, .10, .85); one("Strap", "Strap", (0, 183, 2172, 545), (2048, 341), 5., .50, .20)

def fuse(p, mat, vox, keep):
    """Join the tubes into one skin, with a texture mapping sized for something this close."""
    me = kit.melt(p.mesh(), vox, keep, mat=mat); s = kit.MATS[mat][0]; uv = me.uv_layers.active.data
    for l in uv: l.uv = (l.uv[0] * 1.6 / s, l.uv[1] * 1.6 / s)
    for c in me.color_attributes["Col"].data: c.color = (1, 1, 1, 1)
    return me

def join(name, parts):
    obs = []
    for m in parts: o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); obs.append(o)
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); m = obs[0].data; bpy.data.objects.remove(obs[0]); return m

#        each finger on the painted sheet, first finger to little one then thumb: (tip, base, half width) for the back, then the palm side
SHEET = {"Hand_L": [(((374, 588), (350, 800), 37), ((868, 12), (905, 215), 34)), (((251, 565), (262, 800), 35), ((980, 5), (990, 205), 35)), (((143, 590), (182, 800), 34), ((1087, 12), (1072, 210), 34)), (((42, 662), (108, 850), 30), ((1190, 68), (1140, 245), 30)), (((556, 818), (455, 965), 37), ((575, 232), (430, 370), 40))],
         "Hand_R": [(((880, 592), (905, 800), 37), ((385, 12), (350, 210), 34)), (((1005, 568), (992, 800), 35), ((273, 5), (265, 205), 35)), (((1113, 590), (1080, 800), 34), ((167, 12), (183, 215), 34)), (((1212, 660), (1150, 850), 30), ((65, 68), (110, 240), 30)), (((700, 820), (800, 965), 37), ((680, 232), (825, 360), 40))]}
def glove(name, fingers, thumb, wrist, elbow, r=.0096, sheet=None, core=None, edge=(.47, .60)):
    p = P(name); wr, el = V(wrist), V(elbow); d = (el - wr).normalized()
    for f in fingers:
        q = [V(a) for a in f]; k = len(q); p.tube(q, [r * (1.08 - .20 * i / (k - 1)) for i in range(k)], "Growth", 12); a = q[0]
        p.tube([a, a.lerp(wr, .35), a.lerp(wr, .75), wr], [r * 1.25, .0190, .0275, .0335], "Growth", 14)                          # back of the hand
    t = [V(a) for a in thumb]; p.tube(t, [r * (1.12 - .24 * i / (len(t) - 1)) for i in range(len(t))], "Growth", 12); p.tube([t[0], t[0].lerp(wr, .5), wr], [r * 1.28, .0215, .0310], "Growth", 14)
    p.tube([wr - d * .016, wr + d * .012, wr + d * .030, wr + d * .046], [.0355, .0370, .0385, .0390], "Growth", 18)                    # gauntlet cuff
    hand = fuse(p, "Leather", .0022, .45); hand.materials.append(kit.material("Skin")); cut = []                                        # fingerless: skin past the cut on each finger
    for f, at in [(f, edge[0] if len(f) < 8 else edge[1]) for f in fingers] + [(thumb, .50)]:
        q = [V(a) for a in f]; run = [0.]; [run.append(run[-1] + (b - a).length) for a, b in zip(q, q[1:])]; cut.append((q, run, at * run[-1]))
    def skin(c):
        best = (9, False)
        for q, run, at in cut:
            for i, (a, b) in enumerate(zip(q, q[1:])): t = max(0, min(1, (c - a).dot(b - a) / (b - a).length_squared)); best = min(best, ((c - a.lerp(b, t)).length, run[i] + t * (run[i + 1] - run[i]) > at))
        return best[1] and best[0] < r * 1.3
    l_ = hand.uv_layers.active.data; mid = .036 if name == "Hand_L" else .020; strips = SHEET[sheet or name]; every = fingers + [thumb]
    for g in hand.polygons:                                                                                                                # each bare finger wears its own painted one, nail side out
        if not skin(g.center): continue
        g.material_index = 1; best = None
        for k, (q, run, at) in enumerate(cut):
            for i, (a, b) in enumerate(zip(q, q[1:])):
                t = max(0, min(1, (g.center - a).dot(b - a) / (b - a).length_squared)); m = (g.center - a.lerp(b, t)).length
                if best is None or m < best[0]: best = (m, k)
        q, run, _ = cut[best[1]]; back = None
        for li in g.loop_indices:
            c = hand.vertices[hand.loops[li].vertex_index].co; near = None
            for i, (a, b) in enumerate(zip(q, q[1:])):
                t = (c - a).dot(b - a) / (b - a).length_squared; t = max(0, min(1.6 if i == len(q) - 2 else 1, t)); m = (c - a.lerp(b, t)).length
                if near is None or m < near[0]: near = (m, run[i] + t * (run[i + 1] - run[i]), a.lerp(b, t), (b - a).normalized())
            _, l, o, T = near; O = core(o) if core else V((0, o.y, o.z - mid)); O = (O - T * O.dot(T)).normalized(); S_ = T.cross(O)
            if back is None: back = g.normal.dot(O) > -.15
            (x0, y0), (x1, y1), hw = strips[best[1]][0 if back else 1]; f = max(.012, min(1, (run[-1] + r * .85 - l) / .078)); w = max(-1, min(1, (c - o).dot(S_) / (r * 1.0))) * .84 * hw * min(1, .45 + f * 6)
            dx, dy = x1 - x0, y1 - y0; L_ = math.hypot(dx, dy); x, y = x0 + dx * f + dy / L_ * w, y0 + dy * f - dx / L_ * w; l_[li].uv = (x / 1254, 1 - y / 1254)
    e = P(name + "_Hems")
    for q, run, at in cut:                                                                                                                 # rolled leather edge where each finger comes out
        i = max(k for k in range(len(run) - 1) if run[k] <= at); a, b = q[i], q[i + 1]; c = a.lerp(b, (at - run[i]) / (run[i + 1] - run[i])); u = (b - a).normalized(); w = r * (1.06 if q[0] == V(thumb[0]) else 1.05)
        e.tube([c - u * .0035, c - u * .0020, c, c + u * .0014], [w * .94, w * 1.07, w * 1.09, w * .93], "Leather", 16)
    S = P(name + "_Strap"); u = d.cross(V((0, 0, 1))).normalized(); v = u.cross(d).normalized(); up = (V((0, .35, 1)) if name == "Hand_L" else V((0, .35, 1)) if "Pistol" in name else V((0, .15, 1))); a0 = math.atan2(up.dot(v), up.dot(u)); n = 32; R = .0382
    ring = lambda k, z, g=0: wr + d * z + (u * math.cos(a0 + 2 * math.pi * (k / n - .5)) + v * math.sin(a0 + 2 * math.pi * (k / n - .5))) * (R + g)
    for k in range(n):
        A, B = k / n, (k + 1) / n; c = wr + d * .004
        S.face([ring(k, -.010), ring(k + 1, -.010), ring(k + 1, .018, .0012), ring(k, .018, .0012)], "Strap", 1, True, [(A, 0), (B, 0), (B, 1), (A, 1)], out=c)
        for z, g, z2 in ((-.010, 0, -.009), (.018, .0012, .017)): S.face([ring(k, z, g), ring(k + 1, z, g), ring(k + 1, z2, -.004), ring(k, z2, -.004)], "Leather", .7, True, out=c + d * (-.05 if z < .0 else .05) * -1)
    q = P(name + "_Sleeve"); n = 14; L = (el - wr).length; pts = [wr + d * (.021 + (L - .021) * i / n) for i in range(n + 1)]
    q.tube(pts, [.0475 + .021 * i / n + .0030 * math.sin(i * 2.3) + (.004 if i == 0 else 0) for i in range(n + 1)], "Growth", 22); q.tube([pts[0], pts[0] + d * .022], [.0530, .0530], "Growth", 22)
    return join(name, [hand, e.mesh(), S.mesh(), fuse(q, "Wool", .0045, .35)])

def bare(name, fingers, thumb, wrist, elbow, **_):
    """Flick's arm, bare to the wrist, in a wool sleeve with the leather strap buckled over its end."""
    import arms
    hand, w = arms.hand(name, fingers, thumb, wrist, elbow, left=name == "Hand_L"); wr, el = V(tuple(w)), V(elbow); d = (el - wr).normalized(); q = P(name + "_Sleeve"); n = 14; L = (el - wr).length; a = .040; pts = [wr + d * (a + (L - a) * i / n) for i in range(n + 1)]
    q.tube(pts, [.0385 + .028 * i / n + .0026 * math.sin(i * 2.3) + (.003 if i == 0 else 0) for i in range(n + 1)], "Growth", 22); q.tube([pts[0], pts[0] + d * .024], [.0430, .0440], "Growth", 22)
    return join(name, [hand, fuse(q, "Wool", .0040, .35)])

def hand_l():  # under the fore-end: thumb your side, fingers round the far side
    ring = [(.014, -.001), (-.008, .001), (-.0235, .009), (-.0295, .025), (-.0285, .041), (-.0215, .051)]
    return bare("Hand_L", [[(x + .004 * i, y, z - .001 * j) for i, (y, z) in enumerate(ring)] for j, x in enumerate((.262, .241, .220, .200))], [(.205, .031, .000), (.225, .0325, .018), (.248, .0305, .032), (.268, .0290, .039)], (.182, .050, -.040), (.035, .165, -.27))
def hand_r():  # round the wrist of the stock, first finger on the trigger, thumb over the top
    ring = [(-.029, .030), (-.0325, .010), (-.0245, -.009), (-.006, -.0165), (.012, -.0115), (.0255, .003), (.0275, .016), (.0265, .029), (.0220, .038)]
    f = [[(x - .002 * i, y, z - .001 * j) for i, (y, z) in enumerate(ring)] for j, x in enumerate((.000, -.021, -.041))]
    return bare("Hand_R", [[(.004, -.029, .034), (.028, -.0305, .020), (.050, -.0265, .000), (.0605, -.012, -.0125), (.0600, .000, -.0135)]] + f, [(-.070, -.029, .030), (-.050, -.028, .043), (-.028, -.0235, .0475), (-.008, -.0225, .0455)], (-.084, -.044, .006), (-.28, -.14, -.19))
def hand_p():
    """Round a pistol grip that leans back 15 degrees; its centre passes through 0,0 at the top. First finger on a trigger 48 mm ahead."""
    cx = lambda z: .004 + z * .30; f = []; A, W2 = .0165 + .0085, .0145 + .0085
    for z, k in ((-.004, 1.0), (-.0255, 1.0), (-.0460, .93)): f.append([(cx(z) + A * k * math.cos(math.radians(t)), W2 * k * math.sin(math.radians(t)), z + .002 * (i > 4)) for i, t in enumerate((-138, -105, -72, -38, -5, 28, 62, 92))])
    return bare("Hand_Pistol", [[(-.012, -.0270, .016), (.012, -.0265, .0175), (.033, -.0225, .0175), (.048, -.0110, .0165), (.0500, .0010, .0160)]] + f, [(-.030, -.020, .006), (-.031, .004, .021), (-.013, .0245, .0225), (.010, .0245, .0215)], (-.072, -.022, -.030), (-.29, -.085, -.17), r=.0088, sheet="Hand_R", core=lambda o: V((o.x - cx(o.z), o.y, 0)), edge=(.52, .55))
def hand_pistol_left():
    """The same hand the other way round, for a pistol in your left."""
    m = hand_p(); m.transform(kit.Matrix.Diagonal((1, -1, 1, 1))); m.flip_normals(); m.name = "Hand_Pistol_Left"; return m
def hand_reach():
    """The left hand going out to something: wrist at 0, fingers forward and a little curled, palm down, the arm straight back towards your shoulder."""
    f = [[(.090 - .006 * abs(j - 1), y, .010), (.128 - .007 * abs(j - 1), y * 1.12, .006), (.150 - .007 * abs(j - 1), y * 1.16, -.008), (.164 - .008 * abs(j - 1), y * 1.16, -.026)] for j, y in enumerate((-.030, -.009, .012, .031))]
    return bare("Hand_L", f, [(.030, -.032, -.004), (.062, -.052, -.012), (.088, -.056, -.022), (.106, -.052, -.034)], (0., 0., 0.), (-.62, .0, -.03))
def case():
    p = P("Case_577"); p.sheet = .0002; p.lathe((0, 0, 0), [(.0096, 0), (.0096, .0016), (.0083, .002), (.0083, .034), (.0077, .037), (.0076, .044), (.0070, .044), (.0072, .010)], "Brass", 18); return p.mesh()
def card():
    """1 m square facing you (-X), right way round: u runs to your right, v up."""
    m = bpy.data.meshes.new("Hud_Card"); m.from_pydata([(0, .5, -.5), (0, -.5, -.5), (0, -.5, .5), (0, .5, .5)], [], [(0, 1, 2, 3)]); u = m.uv_layers.new(name="UVMap").data
    for l, c in zip(u, ((0, 0), (1, 0), (1, 1), (0, 1))): l.uv = c
    m.materials.append(bpy.data.materials.get("M_Hud") or bpy.data.materials.new("M_Hud")); return m
PARTS = {"Hand_Pistol": hand_p, "Hand_Pistol_Left": hand_pistol_left, "Hand_L": hand_l, "Hand_R": hand_r, "Hand_Reach": hand_reach, "Case_577": case, "Hud_Card": card}

def export():
    sc = kit.scene()
    for n, f in PARTS.items():
        if len(sys.argv) > 2 and n not in sys.argv: continue              # export Hand_L Hand_R: only those
        o = bpy.data.objects.new("SM_" + n, f()); sc.collection.objects.link(o); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.export_scene.fbx(filepath=f"{HERE}/Held/SM_{n}.fbx", use_selection=True, object_types={"MESH"}, mesh_smooth_type="FACE", colors_type="LINEAR", bake_anim=False, path_mode="STRIP"); print(n, len(o.data.polygons)); bpy.data.objects.remove(o)

def ue(x, y, z, pitch=0, yaw=0, roll=0):
    """Unreal's place and turn (cm, degrees, left-handed) as a Blender matrix."""
    M = kit.Matrix; r = math.radians
    return M.Translation(V((x / 100, -y / 100, z / 100))) @ M.Rotation(r(-yaw), 4, "Z") @ M.Rotation(r(-pitch), 4, "Y") @ M.Rotation(r(roll), 4, "X")

def render(out, pose):
    import hud_layout as HL
    LR = kit.district(kit.opt("--map", "lantern_row")); sc = kit.scene(); w = kit.opt("--w", 1280); kit.setup(sc, w, w * 9 // 16, kit.opt("--spp", 40)); [kit.place(*q, sc.collection) for q in LR.P]
    sky = getattr(LR, "SKY", None); bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (*sky, 1) if sky else bg.inputs[0].default_value; kit.HAZE = getattr(LR, "FOG", kit.HAZE); lamps = list(LR.L)
    if pose == "gloves": lamps = []
    for x, y, z, c, pw, r, kind in lamps: d = bpy.data.lights.new("l", "POINT"); d.color = c; d.energy = pw * 1.5; d.shadow_soft_size = r; o = bpy.data.objects.new("l", d); o.location = (x, y, z); sc.collection.objects.link(o)
    at, to, _ = LR.CAMS[kit.opt("--cam", "street")]; at = V(at); at.z = kit.opt("--z", at.z); g = V(to) - at; to = at + V((g.x, g.y, 0)).normalized() * 10 + V((0, 0, 10 * math.tan(math.radians(HL.droop(HL.zoomed(HL.TALL, HL.AIM_FOV if pose == "aim" else HL.FOV)))))); cam = kit.camera(sc, at, to, 18); cam.data.clip_start = .02
    t = kit.opt("--t", 0.); P_ = HL.pose({"aim": 1. if pose == "aim" else 0., "run": 1. if pose == "run" else 0., "wall": 0.}, t if pose == "load" else None); fov = P_["fov"]; cam.data.angle_x = math.radians(fov)
    f = (cam.matrix_world.to_3x3() @ V((0, 0, -1))).normalized(); yaw, pit = math.atan2(f.y, f.x), math.asin(f.z); eye = kit.Matrix.Translation(at) @ kit.Matrix.Rotation(yaw, 4, "Z") @ kit.Matrix.Rotation(-pit, 4, "Y")
    if "--lamp" in sys.argv: d = bpy.data.lights.new("lamp", "POINT"); d.color = (1, .56, .24); d.energy = 34; d.shadow_soft_size = .06; o = bpy.data.objects.new("lamp", d); o.matrix_world = eye @ ue(*HL.LAMP); sc.collection.objects.link(o)
    gun = eye @ ue(*P_["gun"])
    for n, q in P_["parts"].items():
        if q is None: continue
        o = bpy.data.objects.new(n, (PARTS.get(n) or (lambda: G.build(n)))()); sc.collection.objects.link(o); o.matrix_world = gun @ ue(*q)
    sc.render.filepath = "/tmp/held.exr"; bpy.ops.render.render(write_still=True); kit.grade("/tmp/held.exr", out, cam, lamps, exposure=kit.opt("--ev", 2.0))
    import hud_art; hud_art.overlay(out, dict(loaded=0 if pose == "load" else 1, spare=23, health=100, yaw=-math.degrees(yaw), place=kit.opt("--place", 1), aim=pose == "aim", lamp="--lamp" in sys.argv, exit=kit.opt("--exit", 160.), load=pose == "load"))
if __name__ == "__main__":
    if sys.argv[1] == "textures": textures()
    if sys.argv[1] == "export": export()
    if sys.argv[1] == "render": render(sys.argv[2], sys.argv[3])
