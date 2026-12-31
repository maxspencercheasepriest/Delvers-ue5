"""Every gun in the street with the display on, a picture each.  python3 Art/gun_street.py OUT.jpg [Gun:hip|aim|load@seconds ...] or Pistol+Pistol:hip for one in each hand [--cam street] [--w 960]"""
import os, sys, math, cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "Content", "Python")]
import gun_preview as GP, kit, bpy, held as H, guns as GU, hud_layout as HL, hud_art   # (gun_preview first: there are two called held)
from kit import V
def main(out, wants):
    LR = kit.district(kit.opt("--map", "lantern_row")); sc = kit.scene(); w = kit.opt("--w", 960); kit.setup(sc, w, w * 9 // 16, kit.opt("--spp", 28)); [kit.place(*q, sc.collection) for q in LR.P]; kit.HAZE = getattr(LR, "FOG", kit.HAZE); lamps = list(LR.L); shots = []
    for x, y, z, c, pw, r, kind in lamps: d = bpy.data.lights.new("l", "POINT"); d.color = c; d.energy = pw * 1.5; d.shadow_soft_size = r; o = bpy.data.objects.new("l", d); o.location = (x, y, z); sc.collection.objects.link(o)
    eye0, to, _ = LR.CAMS[kit.opt("--cam", "street")]; eye0 = V(eye0)
    for want in wants:
        name, _, how = want.partition(":"); name, _, two = name.partition("+"); how, _, t = (how or "hip").partition("@"); g = GU.GUNS[name]; t = float(t or 0); load = how == "load"; still = dict(aim=float(how == "aim"), run=0., wall=0.); before = set(sc.objects)
        q = GU.pose(g, still, g["clips"]["load"] if load else None, t, 0., 0 if load else g["holds"], float(g["holds"]) if load else 0., pair=float(bool(two))); d = V(to) - eye0; cam = kit.camera(sc, eye0, eye0 + V((d.x, d.y, 0)).normalized() * 10 + V((0, 0, 10 * math.tan(math.radians(HL.droop(still["aim"]))))), 18); cam.data.clip_start = .02; cam.data.angle_x = math.radians(q["fov"])
        f = (cam.matrix_world.to_3x3() @ V((0, 0, -1))).normalized(); yaw = math.atan2(f.y, f.x); eye = kit.Matrix.Translation(eye0) @ kit.Matrix.Rotation(yaw, 4, "Z") @ kit.Matrix.Rotation(-math.asin(f.z), 4, "Y"); gun = eye @ H.ue(*q["gun"])
        l = bpy.data.lights.new("lamp", "POINT"); l.color = (1, .56, .24); l.energy = 34; l.shadow_soft_size = .06; o = bpy.data.objects.new("lamp", l); o.matrix_world = eye @ H.ue(*HL.LAMP); sc.collection.objects.link(o)
        for n, at in q["parts"].items():
            if at is not None and not GU.through(g, still["aim"]): o = bpy.data.objects.new(n, GP.mesh(g["parts"][n].mesh or n)); sc.collection.objects.link(o); o.matrix_world = gun @ H.ue(*at)
        if two:
            q2 = GU.left(GU.GUNS[two], still, None, 0., 0., GU.GUNS[two]["holds"], 0.)
            for n, at in q2["parts"].items():
                if at is not None: o = bpy.data.objects.new(n, GP.mesh(n if n == GU.OTHER else GU.GUNS[two]["parts"][n].mesh or n)); sc.collection.objects.link(o); o.matrix_world = eye @ H.ue(*q2["gun"]) @ H.ue(*at)
        sc.render.filepath = "/tmp/gs.exr"; bpy.ops.render.render(write_still=True); kit.grade("/tmp/gs.exr", "/tmp/gs.jpg", cam, lamps, exposure=kit.opt("--ev", 2.0))
        hud_art.overlay("/tmp/gs.jpg", dict(gun=name, loaded=0 if load else g["holds"], spare=g["carry"] - g["holds"], health=100, yaw=-math.degrees(yaw), place=1, aim=how == "aim" and not two, also=two and dict(gun=two, loaded=GU.GUNS[two]["holds"], spare=GU.GUNS[two]["carry"] - GU.GUNS[two]["holds"]), scope=GU.through(g, still["aim"]), lamp=True, exit=160., load=load)); shots.append(cv2.imread("/tmp/gs.jpg")); print("did", want, flush=True)
        [bpy.data.objects.remove(o) for o in set(sc.objects) - before]
    k = kit.opt("--across", 2); shots += [np.zeros_like(shots[0])] * (-len(shots) % k); cv2.imwrite(out, np.vstack([np.hstack(shots[i:i + k]) for i in range(0, len(shots), k)]), [cv2.IMWRITE_JPEG_QUALITY, 90])
if __name__ == "__main__": main(sys.argv[1], [a for a in sys.argv[2:] if a.split(":")[0].split("+")[0] in GU.GUNS] or GU.ORDER)
