"""Every gun as you see it in the game, frame by frame, from the same numbers the game uses (Content/Python/guns.py).
  python3 Art/gun_preview.py OUT.jpg Rifle Shotgun ... [--clip load|fire|look] [--n 6] [--w 480]      a strip for each gun: hip, aim, then the clip"""
import os, sys, math, cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "Content", "Python")]
import kit, bpy, steam_rifle, weapons_found, weapons as G, weapons_more as M_, weapons_new, held as H, guns as GU, hud_layout as HL
from kit import V
cache = {}
def mesh(n):
    if n not in cache: cache[n] = (H.PARTS.get(n) or (lambda: steam_rifle.load(n) if n.startswith(("Steam_", "Flintlock_", "Triple_", "Krag_", "Clockwork_")) else M_.build(n) if n in M_.PARTS else G.build(n)))()
    return cache[n]
def frames(g):
    c = kit.opt("--clip", "load"); n = kit.opt("--n", 6); clip = GU.LOOK if c == "look" else g["clips"][c]; still = dict(aim=0., run=0., wall=0.); out = [("hip", still, None, 0., g["holds"], 0.), ("aim", dict(still, aim=1.), None, 0., g["holds"], 0.)]
    for i in range(n): t = clip["time"] * (i + .5) / n; out.append((f"{t:.2f}s", still, clip, t, (0 if c == "load" else g["holds"] - 1), g["holds"] * 1. if c == "load" and not g.get("wheel") else GU.turning(clip, t)))
    return out
def main(out, names):
    w = kit.opt("--w", 480); h = w * 9 // 16; rows = []; sc = kit.scene(); kit.setup(sc, w, h, kit.opt("--spp", 14))
    for name in names:
        g = GU.GUNS[name]; row = []
        for say, st, clip, t, loaded, turned in frames(g):
            q = GU.pose(g, st, clip, t, 0., loaded, turned); cam = kit.camera(sc, (0, 0, 0), (math.cos(0), 0, 0), 18); cam.data.angle_x = math.radians(q["fov"]); cam.data.clip_start = .02
            eye = kit.Matrix.Identity(4); gun = eye @ H.ue(*q["gun"])
            for n, at in q["parts"].items():
                if at is None: continue
                o = bpy.data.objects.new(n, mesh(g["parts"][n].mesh or n)); sc.collection.objects.link(o); o.matrix_world = gun @ H.ue(*at)
            bpy.data.worlds[-1].node_tree.nodes["Background"].inputs[0].default_value = (.035, .035, .04, 1)
            for p, c, e, r in (((-.2, .9, .7), (1, .72, .45), 26, .3), ((1.2, -1.0, .8), (.6, .75, 1), 22, .4), ((-.3, -.6, .2), (1, .85, .7), 5, .3)): d = bpy.data.lights.new("l", "POINT"); d.color = c; d.energy = e; d.shadow_soft_size = r; o = bpy.data.objects.new("l", d); o.location = p; sc.collection.objects.link(o)
            sc.render.filepath = f"/tmp/gp{os.getpid()}.exr"; bpy.ops.render.render(write_still=True); kit.grade(f"/tmp/gp{os.getpid()}.exr", f"/tmp/gp{os.getpid()}.jpg", cam, [], False, 1.7); im = cv2.imread(f"/tmp/gp{os.getpid()}.jpg")
            cv2.putText(im, (name + "  " if say == "hip" else "") + say, (10, 24), cv2.FONT_HERSHEY_DUPLEX, .6, (150, 205, 235), 1, cv2.LINE_AA); y = int(h / 2 + HL.DROP * h); cv2.circle(im, (w // 2, y), 2, (190, 215, 230), -1, cv2.LINE_AA); row.append(im)
            [bpy.data.objects.remove(o) for o in list(sc.objects)]
        k = 4; row += [np.zeros_like(row[0])] * (-len(row) % k); rows += [np.hstack(row[i:i + k]) for i in range(0, len(row), k)]
    cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 90])
if __name__ == "__main__": main(sys.argv[1], [a for a in sys.argv[2:] if a in GU.GUNS] or GU.ORDER)
