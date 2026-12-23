"""A side-on picture of every gun, cut out, for the screen and the menus.  python3 Art/gun_icons.py"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "Content", "Python")]
import kit, bpy, guns as GU, gun_preview as GP, weapons_more as M_, held as H
from PIL import Image, ImageEnhance
def main():
    sc = kit.scene(); kit.setup(sc, 1200, 400, 48); sc.render.film_transparent = True
    for n in [n for n in GU.ORDER if n in sys.argv] or GU.ORDER:
        g = GU.GUNS[n]; q = GU.pose(g, dict(aim=0., run=0., wall=0.), None, 0., 0., g["holds"]); lo, hi = [9] * 3, [-9] * 3
        for k, at in q["parts"].items():
            if at is None or k.startswith("Hand"): continue
            o = bpy.data.objects.new(k, GP.mesh(g["parts"][k].mesh or k)); sc.collection.objects.link(o); o.matrix_world = H.ue(*at); bpy.context.view_layer.update()
            for c in o.bound_box: w = o.matrix_world @ kit.V(c); lo = [min(a, b) for a, b in zip(lo, w)]; hi = [max(a, b) for a, b in zip(hi, w)]
        c = kit.V([(a + b) / 2 for a, b in zip(lo, hi)]); d = bpy.data.cameras.new("c"); d.type = "ORTHO"; d.ortho_scale = max(hi[0] - lo[0], (hi[2] - lo[2]) * 3) * 1.04; cam = bpy.data.objects.new("c", d); sc.collection.objects.link(cam); cam.location = c + kit.V((0, -3, 0)); cam.rotation_euler = (math.pi / 2, 0, 0); sc.camera = cam
        for p, col, e in (((-.3, -1.4, 1.5), (1, .84, .66), 60), ((1.2, -1.6, .2), (.8, .88, 1), 40), ((0, 1.2, 1.2), (1, .9, .8), 40)): l = bpy.data.lights.new("l", "POINT"); l.color = col; l.energy = e; l.shadow_soft_size = .5; o = bpy.data.objects.new("l", l); o.location = c + kit.V(p); sc.collection.objects.link(o)
        sc.view_settings.view_transform = "Standard"; sc.render.image_settings.media_type = "IMAGE"; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"; sc.render.filepath = "/tmp/icon.png"; bpy.ops.render.render(write_still=True)
        i = Image.open("/tmp/icon.png").convert("RGBA"); b = i.getchannel("A").getbbox(); i = i.crop(b); short = i.width < 2.6 * i.height; k = min((370 if short else 560) / i.width, (150 if short else 174) / i.height); i = i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS); f = Image.new("RGBA", (576, 180), (0, 0, 0, 0)); a = i.getchannel("A"); i = ImageEnhance.Brightness(i.convert("RGB")).enhance(max(1.6, min(6., 105 / (sum(x * n for x, n in enumerate(i.convert("L").histogram(a))) / max(1, sum(i.convert("L").histogram(a))))))); i.putalpha(a); f.paste(i, (576 - 20 - i.width if short else (576 - i.width) // 2, (180 - i.height) // 2)); f.save(f"{HERE}/Hud/T_Hud_Gun_{n}.png"); print(n, i.size)
        [bpy.data.objects.remove(o) for o in list(sc.objects)]
if __name__ == "__main__": main()
