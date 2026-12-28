"""Your own body as the game poses it (Content/Python/stride.py, weight.py), on the real models, without Unreal.
  python3 Art/body_preview.py OUT.jpg down   [--who Baker] [--gun Rifle] [--pitch -62]    what you see when you look down: standing, walking, running, creeping
  python3 Art/body_preview.py OUT.jpg side   [--who Marine]                               from outside, walking up a stair: the one that throws your shadow
  python3 Art/body_preview.py OUT.jpg shadow [--gun Rifle]                                your shadow on a wall
  python3 Art/body_preview.py OUT.jpg reach  [--gun Rifle]                                your hand going out to a crate"""
import math, os, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(HERE), "Content", "Python")]
import kit, bpy
sys.path.insert(0, HERE)
import gun_preview as GP, held as H, guns as G, hud_layout as HL, stride as ST, weight as W
from kit import V
RISE, DEEP = 17., 29.                                                  # cm: the stair in the preview

def load(who):
    """(rest places, points, faces, uv, {bone: weights}) in cm, as Unreal has them."""
    had = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f"{HERE}/Models/SK_{who}.fbx"); new = [o for o in bpy.data.objects if o not in had]
    arm, body = next(o for o in new if o.type == "ARMATURE"), next(o for o in new if o.type == "MESH"); ue = lambda p: (p.x * 100, -p.y * 100, p.z * 100)
    rest = {b.name: (ue(arm.matrix_world @ b.head_local), (0., 0., 0., 1.)) for b in arm.data.bones}; up = {b.name: b.parent and b.parent.name for b in arm.data.bones}; me = body.data
    pts = np.array([ue(body.matrix_world @ v.co) for v in me.vertices]); names = [g.name for g in body.vertex_groups]; w = np.zeros((len(pts), len(names)))
    for v in me.vertices:
        for g in v.groups: w[v.index, g.group] = g.weight
    w /= np.maximum(1e-9, w.sum(1, keepdims=True)); faces = [tuple(p.vertices) for p in me.polygons]; uv = [tuple(d.uv) for d in me.uv_layers.active.data]
    [bpy.data.objects.remove(o) for o in new]; return rest, up, pts, faces, uv, names, w
def turned(q, p):
    q = np.array(q); t = 2 * np.cross(q[:3], p); return p + q[3] * t + np.cross(q[:3], t)
def skin(body, pose, whole, hands=None, legs=None):
    """What Unreal does with the bones it is given: each point goes with those that hold it."""
    rest, up, pts, faces, uv, names, w = body; full = {}; only = whole == 'head'; new, small = legs.seen(pose, hands or {}) if not whole else ({}, ()); pose = dict(pose, **new); gone = [ST.ARMS[s][3] for s in (-1, 1) if ST.ARMS[s][2] in small]
    if only: pose, small = {'pelvis': (pose['neck'][0], pose['pelvis'][1]), 'head': pose['head']}, {'pelvis'}
    def at(n):
        if n not in full:
            if n in pose and n not in gone: full[n] = pose[n] + (ST.NOWHERE if n in small else 1.,)
            elif up[n] is None: full[n] = rest[n] + (1.,)
            else: p, q, k = at(up[n]); full[n] = (ST.add(p, ST.turned(q, ST.add(rest[n][0], rest[up[n]][0], -1.)), k), q, k)
        return full[n]
    out = np.zeros_like(pts)
    for i, n in enumerate(names):
        if w[:, i].any(): p, q, k = at(n); out += w[:, [i]] * (turned(q, (pts - np.array(rest[n][0])) * k) + np.array(p))
    return out
def skin_material(who):
    m = bpy.data.materials.get("M_Who") or bpy.data.materials.new("M_Who"); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(f"{HERE}/Models/T_{who}_B.png", check_existing=True); t.links.new(i.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .8; return m
def stand(sc, body, who, legs, pose, whole, hands=None):
    pts = skin(body, pose, whole, hands, legs); a = math.radians(legs.yaw); x, y = -pts[:, 0], pts[:, 1]                                # its own places to the world's: right is -x, ahead is y
    wx, wy = legs.at[0] + math.cos(a) * y - math.sin(a) * x, legs.at[1] + math.sin(a) * y + math.cos(a) * x; me = bpy.data.meshes.new("you"); me.from_pydata(list(zip(wx / 100, -wy / 100, (pts[:, 2] + legs.at[2]) / 100)), [], body[3])
    u = me.uv_layers.new().data
    for l, c in zip(u, body[4]): l.uv = c
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.materials.append(skin_material(who)); o = bpy.data.objects.new("you", me); sc.collection.objects.link(o); return o

def ground(kind):
    if kind != "stair": return lambda x, y, a, b: (0., (0., 0., 1.))
    return lambda x, y, a, b: (max(0., min(12, math.floor(x / DEEP))) * RISE if x > 0 else 0., (0., 0., 1.))
def walk(body, speed, seconds, eye=162., kind="flat", gun="Rifle", yaw=0., start=0., pitch=0., after=None, turn=0.):
    """Plays it at 60 frames a second and stops there."""
    legs, w, floor = ST.Stride(body[0]), W.Weight(), ground(kind); x = start; paces, gone = 0, 0.; dt = 1 / 60.; t = 0.; z = 0.
    while t < seconds:
        now = speed if not after or t < after else 0.; vx, vy = now * math.cos(math.radians(yaw)), now * math.sin(math.radians(yaw)); x += vx * dt; t += dt; long_ = ST.STEP[ST.gait(now)]; gone += now * dt
        if gone > long_: gone, paces = 0., paces + 1
        z = floor(x + 20., 0, 0, 0)[0]; yaw += turn * dt; legs.tick(dt, (x, 0., z), yaw, (vx, vy, 0.), eye, paces, min(1., gone / long_), False, floor)
        w.tick(dt, gun, yaw, pitch, (now / 100, 0., 0.), ST.gait(now), min(1., gone / long_), paces, min(1., now / 120.), float(now > 420))
    return legs, w
def arms(sc, legs, w, gun, pitch, eye, run=0., show=True, aim=0., out=0., goal=None):
    """The gun in your hands, and where your wrists are."""
    g = G.GUNS[gun]; low = HL.droop(HL.zoomed(HL.TALL, HL.FOV)); q = G.pose(g, {"aim": aim, "run": run, "wall": 0.}); hip = g["stance"]["hip"]; at = w.held(q["gun"], aim, hip[1] / math.tan(math.radians(-hip[4])), low); k = ST.smooth(out)
    at = (at[0] - 2 * k, at[1] + 1.5 * k, at[2] - 5 * k, at[3] - 7 * k, at[4] - 5 * k, at[5] + 9 * k); view = ((legs.at[0], legs.at[1], legs.at[2] + eye), G.spun(pitch, legs.yaw, 0.)); base = kit.Matrix.Translation(V((view[0][0] / 100, -view[0][1] / 100, view[0][2] / 100))) @ H.ue(0, 0, 0, pitch, legs.yaw, 0); hands = {}
    for n, p in q["parts"].items():
        if p is None: continue
        if n in ST.WRISTS:
            hands[ST.WRISTS[n][0]] = ST.wrist(ST.within(ST.within(view, ST.basis(at)), ST.basis(p)), n)
            if n == "Hand_L" and out: continue
        if show or n not in ST.WRISTS: o = bpy.data.objects.new(n, GP.mesh(g["parts"][n].mesh or n)); sc.collection.objects.link(o); o.matrix_world = base @ H.ue(*at) @ H.ue(*p)
    if out:
        c = goal; r = ST.mix(ST.WAITS, ST.arm(c), k); r = ST.reaching(ST.add(r, (0, 0, 1), 4 * math.sin(math.pi * k)), ST.arm(c)); o = bpy.data.objects.new("Reach", GP.mesh("Hand_Reach")); sc.collection.objects.link(o); o.matrix_world = base @ H.ue(*r); hands[-1] = ST.wrist(ST.within(view, ST.basis(r)), "Reach")
    if -1 not in hands and show:
        pose = legs.pose(pitch, hands); end, elbow = (legs.outside(pose[n][0]) for n in ("hand_l", "forearm_l")); r = ST.hanging(ST.without(view, end), ST.without(view, elbow)); o = bpy.data.objects.new("Reach", GP.mesh("Hand_Reach")); sc.collection.objects.link(o); o.matrix_world = base @ H.ue(*r); hands[-1] = end, elbow
    return hands
def settle(legs, look, hands): return [legs.pose(look, hands) for _ in range(40)][-1]
def lamp(sc, at, energy, colour=(1, .72, .45), size=.06): d = bpy.data.lights.new("l", "POINT"); d.color = colour; d.energy = energy; d.shadow_soft_size = size; o = bpy.data.objects.new("l", d); o.location = at; sc.collection.objects.link(o)
def box(sc, x, y, z, a, b, c, mat="Stone"):
    p = [(x + i * a, y + j * b, z + k * c) for i in (0, 1) for j in (0, 1) for k in (0, 1)]; f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; me = bpy.data.meshes.new("b"); me.from_pydata(p, [], f); m = bpy.data.materials.get("Plain" + mat) or bpy.data.materials.new("Plain" + mat); m.use_nodes = True
    n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); n.inputs["Base Color"].default_value = {"Stone": (.16, .15, .14, 1), "Wood": (.13, .075, .04, 1)}[mat]; n.inputs["Roughness"].default_value = .85; me.materials.append(m); o = bpy.data.objects.new("b", me); sc.collection.objects.link(o)
def slabs(sc, x0=-3, x1=5, n=1.0):
    for i in range(int((x1 - x0) / n)):
        for j in range(-3, 3): box(sc, x0 + i * n + .006, j * n + .006 + (.5 * n if i % 2 else 0), -.1, n - .012, n - .012, .1)
def shoot(sc, name, w=720, h=405, spp=20, exposure=1.7):
    f = f"/tmp/bp{os.getpid()}"; sc.render.filepath = f + ".exr"; bpy.ops.render.render(write_still=True); kit.grade(f + ".exr", f + ".jpg", sc.camera, [], False, exposure); im = cv2.imread(f + ".jpg"); cv2.putText(im, name, (12, 28), cv2.FONT_HERSHEY_DUPLEX, .65, (170, 215, 240), 1, cv2.LINE_AA); return im
def clear(sc): [bpy.data.objects.remove(o) for o in list(sc.objects)]
def eyes(sc, legs, eye, pitch, fov=90.):
    f = G.spun(pitch, legs.yaw, 0.)[0]; at = V((legs.at[0] / 100, -legs.at[1] / 100, (legs.at[2] + eye) / 100)); up = G.spun(pitch, legs.yaw, 0.)[2]; cam = kit.camera(sc, at, at + V((f[0], -f[1], f[2])), 18); cam.data.angle_x = math.radians(fov); cam.data.clip_start = .1
    z = -V((f[0], -f[1], f[2])); y = V((up[0], -up[1], up[2])); cam.matrix_world = kit.Matrix.Translation(at) @ kit.Matrix((y.cross(z), y, z)).transposed().to_4x4(); bpy.context.view_layer.update(); return at
def main(out, what):
    who, gun, pitch = kit.opt("--who", "Baker"), kit.opt("--gun", "Rifle"), kit.opt("--pitch", -62.); sc = kit.scene(); kit.setup(sc, 720, 405, kit.opt("--spp", 20)); body = load(who); ims = []; print("body:", ST.sound(body[0]) or "sound")
    if what == "down":
        for name, sp, t, eye, r in (("standing", 0, 1., 162., 0.), ("walking", 340, 1.35, 162., 0.), ("running", 600, 1.3, 162., 1.), ("creeping", 170, 1.4, 72., 0.), ("looking straight down", 0, 1., 162., 0.), ("straight down, creeping", 170, 1.4, 72., 0.)):
            clear(sc); p = -84. if "straight" in name else pitch; legs, w = walk(body, sp, t, eye, gun=gun, pitch=p); x = legs.at[0] / 100; hands = arms(sc, legs, w, gun, p, eye, r); stand(sc, body, who, legs, settle(legs, p, hands), False, hands); slabs(sc, int(x) - 2, int(x) + 4); eyes(sc, legs, eye, p); lamp(sc, (x + .08, .48, eye / 100 - .38), 16); lamp(sc, (x + .9, -1.1, 2.6), 75, (1, .9, .8), .15); lamp(sc, (x - 1.5, 1., 2.8), 14, (.6, .75, 1.), .3); ims.append(shoot(sc, name))
    if what == "side":
        for i in range(8):
            clear(sc); legs, w = walk(body, 340 if i < 4 else 170, (.62 + i * .11) if i < 4 else 1.25 + (i - 4) * .2, 162., "stair", gun, start=-110.); x, z = legs.at[0] / 100, legs.at[2] / 100; stand(sc, body, who, legs, settle(legs, -10., arms(sc, legs, w, gun, 0., 162., show=False)), True)
            for k in range(1, 13): box(sc, k * DEEP / 100, -1.5, 0, DEEP / 100, 3., k * RISE / 100)
            box(sc, -4, -1.5, -.1, 4.29, 3., .1); box(sc, -5, 1.6, -1, 14, .1, 6); kit.camera(sc, (x + .3, -4.2, z + 1.2), (x, 0, z + .85), 40); lamp(sc, (x - 1.5, -2.5, z + 3), 160, size=.1); lamp(sc, (x + 2.5, -3, z + 1.5), 60, (.6, .75, 1.), .4); ims.append(shoot(sc, "walking up a stair" if i < 4 else "slower", 720, 720 if False else 405))
    if what == "shadow":
        for name, sp, t, aim in (("standing", 0, 1., 0.), ("walking", 340, 1.35, 0.), ("running", 600, 1.36, 0.), ("aiming", 0, 1., 1.)):
            clear(sc); legs, w = walk(body, sp, t, 162., gun=gun); x = legs.at[0] / 100; hands = arms(sc, legs, w, gun, 0., 162., 1. if sp > 400 else 0., aim=aim); a, b = stand(sc, body, who, legs, settle(legs, 0., hands), 'head'), stand(sc, body, who, legs, settle(legs, 0., hands), False, hands); a.visible_camera = a.visible_diffuse = False; a.data.materials.clear()
            slabs(sc, int(x) - 4, int(x) + 5); box(sc, x - 4, -2.6, 0, 9, .1, 4); lamp(sc, (x - .4, 2.6, 1.9), 170, size=.04); lamp(sc, (x + 2, 1.5, 3), 8, (.6, .75, 1.), .4); kit.camera(sc, (x - 1.3, 1.9, 1.75), (x + .5, -2.6, .95), 20); ims.append(shoot(sc, name))
    if what == "reach":
        for name, o in (("before", 0.), ("going out", .5), ("there", 1.)):
            clear(sc); legs, w = walk(body, 0, 1.); p = -38.; q = (120., -6., 45.); d = ST.add(q, (0, 0, 162.), -1.); f = G.spun(p, 0., 0.); goal = tuple(ST.dot(d, a) for a in f); hands = arms(sc, legs, w, gun, p, 162., out=o, goal=goal); stand(sc, body, who, legs, settle(legs, p, hands), False, hands); slabs(sc); box(sc, 1.02, -.42, 0, .75, .95, .52, "Wood"); eyes(sc, legs, 162., p); lamp(sc, (.08, .48, 1.24), 16); lamp(sc, (1.5, -1.6, 2.8), 60, size=.1); lamp(sc, (-1.5, 1., 2.8), 14, (.6, .75, 1.), .3); ims.append(shoot(sc, name))
    k = 2 if len(ims) < 5 else 4 if what == "side" else 3; k = 3 if what == "reach" else k; ims += [np.zeros_like(ims[0])] * (-len(ims) % k); cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + k]) for i in range(0, len(ims), k)]), [cv2.IMWRITE_JPEG_QUALITY, 90])
if __name__ == "__main__": main(sys.argv[1], sys.argv[2])
