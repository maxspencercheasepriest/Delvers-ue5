"""A pistol in each hand, as you see it, from the same numbers the game uses (Content/Python/guns.py).
  python3 Art/pair_preview.py OUT.jpg [Revolver Harmonica] [--w 640] [--spp 16]      from the hip, brought in close, running, the left one firing, and loading"""
import math, os, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "Content", "Python")]
import gun_preview as GP, held as H, guns as G, hud_layout as HL, kit, bpy
def put(sc, g, q):
    for n, at in q["parts"].items():
        if at is None: continue
        o = bpy.data.objects.new(n, GP.mesh(n if n == G.OTHER else g["parts"][n].mesh or n)); sc.collection.objects.link(o); o.matrix_world = H.ue(*q["gun"]) @ H.ue(*at)
def main(out, a, b):
    w = kit.opt("--w", 640); h = w * 9 // 16; sc = kit.scene(); kit.setup(sc, w, h, kit.opt("--spp", 16)); ims = []; still = dict(aim=0., run=0., wall=0.); A, B = G.GUNS[a], G.GUNS[b]; load = A["clips"]["load"]
    for say, st, fire, t, up in (("from the hip", still, None, 0., 1.), ("held in close to aim", dict(still, aim=1.), None, 0., 1.), ("running", dict(still, run=1.), None, 0., 1.), ("left one firing", still, "fire", .04, 1.), ("loading: the left one is put down", still, "load", load["time"] * .45, 0.), ("on their way up", still, None, 0., .6)):
        q = G.pose(A, st, load if fire == "load" else None, t, 0., A["holds"], 0., pair=1.); p = G.left(B, st, B["clips"]["fire"] if fire == "fire" else None, t, 0., B["holds"], 0., up=up); put(sc, A, q)
        if fire == "fire": k = B["kick"]; x, y, z, n, yaw, r = p["gun"]; p = dict(p, gun=(x - k[0], y, z + k[1], n + k[2], yaw, r))
        if up > 0.: put(sc, B, p)
        cam = kit.camera(sc, (0, 0, 0), (1, 0, 0), 18); cam.data.angle_x = math.radians(q["fov"]); cam.data.clip_start = .02; bpy.data.worlds[-1].node_tree.nodes["Background"].inputs[0].default_value = (.035, .035, .04, 1)
        for at, c, e, r in (((-.2, .9, .7), (1, .72, .45), 26, .3), ((1.2, -1.0, .8), (.6, .75, 1), 22, .4), ((-.3, -.6, .2), (1, .85, .7), 5, .3)): d = bpy.data.lights.new("l", "POINT"); d.color = c; d.energy = e; d.shadow_soft_size = r; o = bpy.data.objects.new("l", d); o.location = at; sc.collection.objects.link(o)
        f = f"/tmp/pp{os.getpid()}"; sc.render.filepath = f + ".exr"; bpy.ops.render.render(write_still=True); kit.grade(f + ".exr", f + ".jpg", cam, [], False, 1.7); im = cv2.imread(f + ".jpg"); cv2.putText(im, say, (12, 26), cv2.FONT_HERSHEY_DUPLEX, .6, (150, 205, 235), 1, cv2.LINE_AA); cv2.circle(im, (w // 2, int(h / 2 + HL.DROP * h)), 3, (190, 215, 230), -1, cv2.LINE_AA); ims.append(im); [bpy.data.objects.remove(o) for o in list(sc.objects)]
    cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + 2]) for i in (0, 2, 4)]), [cv2.IMWRITE_JPEG_QUALITY, 90])
if __name__ == "__main__": main(sys.argv[1], *([a for a in sys.argv[2:] if a in G.GUNS] + ["Revolver", "Harmonica"])[:2])
