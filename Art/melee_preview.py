"""What you swing, throw and set, in a yard, from the numbers the game uses (Content/Python/belt.py): a preview, not a grab from Unreal.
  python3 Art/melee_preview.py OUT.jpg [Spear@.30 Hurl@.36 Trap@.8 ...] [ground] [wall] [--w 800] [--spp 24]      ground: a trap set and one sprung; wall: a spear you threw"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "Content", "Python")]
import weapons_found as WF, kit, bpy, belt, held as H, hud_layout as HL, cv2, numpy as np
from kit import V, Matrix
def main(out, wants):
    sc = kit.scene(); w = kit.opt("--w", 800); kit.setup(sc, w, w * 9 // 16, kit.opt("--spp", 24)); shots, tmp = [], f"/tmp/mp{os.getpid()}"
    def sheet(name, pts, mat, T):                                       # a yard: cobbles, and brick on two sides. (All of Lantern Row takes many minutes to put up)
        me = bpy.data.meshes.new(name); me.from_pydata(pts, [], [(0, 1, 2, 3)]); me.materials.append(kit.material(mat)); uv = me.uv_layers.new(name="UVMap").data; col = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER").data; o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
        for i, p in enumerate(pts): uv[i].uv = ((p[0] + p[1]) / T if pts[0][2] != pts[2][2] else p[0] / T, p[2] / T if pts[0][2] != pts[2][2] else p[1] / T); col[i].color = (.8, .8, .8, 1)
    sheet("Ground", [(-4, -5, 0), (9, -5, 0), (9, 5, 0), (-4, 5, 0)], "Cobble", 2); sheet("Back", [(9, 5, 0), (9, -5, 0), (9, -5, 6), (9, 5, 6)], "Brick", 4 / 3); sheet("Side", [(-4, 3.2, 0), (9, 3.2, 0), (9, 3.2, 6), (-4, 3.2, 6)], "Brick", 4 / 3); lamps = [((5.5, 2.4, 3.2), (1, .55, .25), 260, .12), ((2., -3.4, 3.6), (.55, .7, 1.), 120, .5)]
    def lamp(at, c, e, r): d = bpy.data.lights.new("l", "POINT"); d.color = c; d.energy = e; d.shadow_soft_size = r; o = bpy.data.objects.new("l", d); o.location = at; sc.collection.objects.link(o)
    [lamp(*q) for q in lamps]
    eye0 = V((0, 0, 1.65)); d = V((1, .08, 0)); level = V((d.x, d.y, 0)).normalized(); yaw0 = math.atan2(level.y, level.x)
    ray = lambda a, b: sc.ray_cast(bpy.context.evaluated_depsgraph_get(), a, b)
    def add(me, at): o = bpy.data.objects.new("m", me); sc.collection.objects.link(o); o.matrix_world = at
    for want in wants:
        before = set(sc.objects); name, _, t = want.partition("@"); t = float(t or 0); eye, look = eye0, level + V((0, 0, math.tan(math.radians(HL.droop(0.))))); wide = 90
        if name == "ground":
            at = eye0 + level * 2.0; g = ray(at, V((0, 0, -1)))[1].z; side = V((-level.y, level.x, 0)); add(WF.trap_open(), Matrix.Translation((*(at - side * .30)[:2], g)) @ Matrix.Rotation(yaw0 + 1.2, 4, "Z")); add(WF.trap_shut(), Matrix.Translation((*(at + side * .42 + level * .25)[:2], g)) @ Matrix.Rotation(yaw0 + 1.9, 4, "Z")); look = (V((*at[:2], g)) - eye0).normalized(); eye = eye0 + look * .75; wide = 62
        elif name == "wall":
            a = yaw0; best = None
            for k in range(-60, 61, 4):
                b = yaw0 + math.radians(k); ok, p, n, *_ = ray(eye0, V((math.cos(b), math.sin(b), -.02)))
                if ok and abs(n.z) < .1 and 2.6 < (p - eye0).length < 9 and (best is None or -n.dot(V((math.cos(b), math.sin(b), 0))) > best[0]): best = (-n.dot(V((math.cos(b), math.sin(b), 0))), p, b)
            _, p, b = best; way = V((math.cos(b + .35), math.sin(b + .35), -.16)).normalized(); add(WF.MELEE["Spear"](), Matrix.Translation(p + way * (.10 - 1.32)) @ way.to_track_quat("X", "Z").to_matrix().to_4x4()); eye = p - V((math.cos(b), math.sin(b), 0)) * 2.4 + V((-math.sin(b), math.cos(b), 0)) * 1.0 + V((0, 0, .1)); look = p - way * .6 - eye; wide = 62; print("wall", p, flush=True)
        cam = kit.camera(sc, eye, eye + look * 10, 18); cam.data.clip_start = .02; cam.data.angle_x = math.radians(wide); f = (cam.matrix_world.to_3x3() @ V((0, 0, -1))).normalized(); me = Matrix.Translation(eye) @ Matrix.Rotation(math.atan2(f.y, f.x), 4, "Z") @ Matrix.Rotation(-math.asin(f.z), 4, "Y"); q = (me @ H.ue(*HL.LAMP)).translation; lamp(q, (1, .56, .24), 34, .06)
        if name in belt.MOVES:
            m = me @ H.ue(*belt.moved(name, t)); add(H.PARTS["Hand_Pistol"](), m); add({**WF.MELEE, "Trap": WF.trap_shut}[belt.MODEL.get(name, name)](), m @ H.ue(*belt.gripped(name, t))); o = belt.other(name, t)
            if o: add(H.PARTS["Hand_L"](), me @ H.ue(*o))
            if name == "Cane": add(WF.MM.load("Cane_Sheath"), me @ H.ue(*o) @ H.ue(*belt.SHEATH))
        sc.render.filepath = tmp + ".exr"; bpy.ops.render.render(write_still=True); kit.grade(tmp + ".exr", tmp + ".jpg", cam, [], exposure=kit.opt("--ev", 2.2)); shots.append(cv2.imread(tmp + ".jpg")); print("did", want, flush=True); [bpy.data.objects.remove(o) for o in set(sc.objects) - before]
    shots += [np.zeros_like(shots[0])] * (len(shots) % 2); cv2.imwrite(out, np.vstack([np.hstack(shots[i:i + 2]) for i in range(0, len(shots), 2)]), [cv2.IMWRITE_JPEG_QUALITY, 90])
if __name__ == "__main__": main(sys.argv[1], [a for a in sys.argv[2:] if a.split("@")[0] in list(belt.MOVES) + ["ground", "wall"]])
