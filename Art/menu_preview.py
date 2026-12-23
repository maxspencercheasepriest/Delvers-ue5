"""What the menu should look like in the game: the real map, a grey stand-in for Unreal's mannequin, and the panels.  python3 Art/menu_preview.py OUT_DIR [screen/state ...]"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "Content", "Python")]
import kit, bpy, menu_layout as ML
from kit import P, V
from PIL import Image
def dummy():
    p = P("Dummy"); G = "Gunmetal"; t = lambda pts, r: p.tube([V(a) for a in pts], r, G, 18)
    t([(0, 0, 1.44), (0, 0, 1.56)], [.055, .05]); t([(0, .005, 1.53), (0, .0, 1.58), (0, -.01, 1.68), (0, 0, 1.77), (0, .01, 1.82)], [.045, .072, .088, .075, .03])
    t([(0, 0, .90), (0, 0, .98), (0, 0, 1.12), (0, -.01, 1.30), (0, 0, 1.43), (0, 0, 1.49)], [.135, .155, .128, .165, .150, .06])
    for s in (-1, 1): t([(s * .15, 0, 1.44), (s * .215, .0, 1.40), (s * .25, .02, 1.14), (s * .27, -.04, .90), (s * .275, -.07, .80)], [.07, .062, .044, .034, .045]); t([(s * .09, 0, .93), (s * .105, -.01, .55), (s * .11, .015, .12), (s * .11, .0, .06)], [.092, .066, .045, .05]); t([(s * .11, .05, .045), (s * .12, -.16, .035)], [.05, .04])
    m = kit.melt(p.mesh(), .012, .5, mat=G); return m
def main(out, wanted):
    LR = kit.district("surface"); sc = kit.scene(); w = kit.opt("--w", 1600); kit.setup(sc, w, w * 9 // 16, kit.opt("--spp", 40)); [kit.place(*q, sc.collection) for q in LR.P]
    bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (*LR.SKY, 1); kit.HAZE = LR.FOG
    for x, y, z, c, pw, r, kind in LR.L: d = bpy.data.lights.new("l", "POINT"); d.color = c; d.energy = pw * 1.5; d.shadow_soft_size = r; o = bpy.data.objects.new("l", d); o.location = (x, y, z); sc.collection.objects.link(o)
    lv = "Surface"; (x, y, z), (pit, yaw) = ML.VIEW[lv]; at = V((x / 100, -y / 100, z / 100)); a, b = math.radians(-yaw), math.radians(pit); cam = kit.camera(sc, at, at + V((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))) * 10, 18); cam.data.angle_x = math.radians(ML.SEE)
    me = dummy(); mat = bpy.data.materials.new("Grey"); mat.use_nodes = True; q = mat.node_tree.nodes["Principled BSDF"]; q.inputs["Base Color"].default_value = (.32, .32, .33, 1); q.inputs["Roughness"].default_value = .5; me.materials.clear(); me.materials.append(mat)
    [setattr(f, "use_smooth", True) for f in me.polygons]
    screens = json.load(open(HERE + "/Menu/Menu.json")); extra = []
    for key in wanted:
        [bpy.data.objects.remove(o) for o in extra]; extra = []; screen, st = key.split("/"); look = st if screen == "choose" else st.split(":")[1 if screen == "delvers" else 0]
        def lamp(p, c, cd): d = bpy.data.lights.new("k", "POINT"); d.color = c; d.energy = cd * 4 * math.pi * .9; d.shadow_soft_size = .18; o = bpy.data.objects.new("k", d); o.location = (p[0] / 100, -p[1] / 100, p[2] / 100); sc.collection.objects.link(o); extra.append(o)
        for side, w_ in zip(ML.STAND[screen], ML.WHO if screen == "choose" else [look]):
            near = 38. if screen == "choose" and w_ == look else 0.; gx, gy = ML.across(lv, side, near); o = bpy.data.objects.new("man", me); o.location = (gx / 100, -gy / 100, 0); o.rotation_euler = (0, 0, math.radians(-(yaw + 180 - 90 - 180) + 12)); sc.collection.objects.link(o); extra.append(o)
            if w_ != "scrapper" and (screen != "choose" or near): lamp(ML.key(lv, side, near), (1, .55, .24), ML.KEY)
            if screen != "choose" or near: lamp(ML.rim(lv, side), (.33, .5, .78), ML.RIM)
        f = f"{out}/menu_{key.replace('/', '_').replace(':', '_')}.jpg"; sc.render.filepath = "/tmp/menu.exr"; bpy.ops.render.render(write_still=True); kit.grade("/tmp/menu.exr", f, cam, LR.L, exposure=kit.opt("--ev", 2.0))
        im = Image.open(f).convert("RGBA"); k = im.height
        for n, *box in screens[key]["cards"]: cx, cy, cw, ch = ML.on_screen(*box, 16 / 9); c = Image.open(f"{HERE}/Menu/{n}.png").convert("RGBA").resize((max(1, round(cw * k)), max(1, round(ch * k))), Image.LANCZOS); L = Image.new("RGBA", im.size); L.paste(c, (round(im.width / 2 + (cx - cw / 2) * k), round(k / 2 - (cy + ch / 2) * k))); im = Image.alpha_composite(im, L)
        im.convert("RGB").save(f, quality=92); print(f, flush=True)
if __name__ == "__main__": main(sys.argv[1], [a for a in sys.argv[2:] if "/" in a])
