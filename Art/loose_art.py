"""The loose things loop.py moves about from trip to trip: what there is to search, and what gives you away. Metres, standing on 0,0,0, the front towards +X;
the chain hangs down from 0,0,0. Their rules are in Content/Python/loose.py.   python3 Art/loose_art.py export | render OUT.jpg"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, bpy, held
from kit import P, V
def ring(p, at, r, thick, mat, axis="x", n=20, k=8, s=1., tall=1.):
    """A hoop round an axis; tall stretches it upwards."""
    def spot(a, b):
        q = r + thick * math.cos(b); u, v, w = q * math.cos(a), q * math.sin(a) * tall, thick * math.sin(b); return {"x": (at[0] + w, at[1] + u, at[2] + v), "y": (at[0] + u, at[1] + w, at[2] + v), "z": (at[0] + u, at[1] + v, at[2] + w)}[axis]
    for i in range(n):
        for j in range(k):
            a, b, c, d = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n, 2 * math.pi * j / k, 2 * math.pi * (j + 1) / k; m = (a + b) / 2; mid = {"x": (at[0], at[1] + r * math.cos(m), at[2] + r * math.sin(m) * tall), "y": (at[0] + r * math.cos(m), at[1], at[2] + r * math.sin(m) * tall), "z": (at[0] + r * math.cos(m), at[1] + r * math.sin(m), at[2])}[axis]
            p.face([spot(a, c), spot(b, c), spot(b, d), spot(a, d)], mat, s, out=mid)
def loft(p, rows, mat, n=14, bump=0., s=1.):
    """A lump lying along X: rows of (x, middle y, half width, height)."""
    r = random.Random(p.name); f = [[1 + bump * (r.random() - .5) for _ in range(n + 1)] for _ in rows]
    q = [[(x, y + w * math.cos(math.pi * j / n) * f[i][j], max(0, h * math.sin(math.pi * j / n) ** .8 * f[i][j]) if 0 < j < n else 0) for j in range(n + 1)] for i, (x, y, w, h) in enumerate(rows)]
    for i in range(len(rows) - 1):
        for j in range(n): p.face([q[i][j], q[i + 1][j], q[i + 1][j + 1], q[i][j + 1]], mat, s, True, out=((rows[i][0] + rows[i + 1][0]) / 2, (rows[i][1] + rows[i + 1][1]) / 2, 0))
    for i, x in ((0, 1), (-1, -1)): p.face(q[i], mat, s, out=(rows[i][0] + x, rows[i][1], .05))
def safe():
    p = P("Safe"); p.sheet = .0006; p.box((0, 0, .52), (.60, .66, .92), "Iron", shade=.8, bev=.015); p.box((.305, 0, .53), (.03, .56, .80), "Iron", shade=1.05, bev=.008)
    for y in (-.25, .25): p.tube([(-.2, y, 0), (-.2, y, .07)], .035, "Iron", 10); p.tube([(.2, y, 0), (.2, y, .07)], .035, "Iron", 10)
    for z in (.27, .79): p.tube([(.318, -.285, z - .05), (.318, -.285, z + .05)], .018, "OldBrass", 10)
    ring(p, (.352, .10, .50), .075, .009, "OldBrass"); [p.tube([(.352, .10, .50), (.352, .10 + .075 * math.cos(a), .50 + .075 * math.sin(a))], .006, "OldBrass", 8) for a in (.5, 2.6, 4.7)]; p.tube([(.31, .10, .50), (.365, .10, .50)], .016, "OldBrass", 12); p.tube([(.318, .10, .70), (.334, .10, .70)], .030, "OldBrass", 16); p.box((.322, -.06, .80), (.004, .26, .05), "OldBrass", shade=.8); return p.mesh()
def cabinet():
    p = P("Medicine_Cabinet"); r = random.Random(9); p.sheet = .0006   # a cupboard below, open shelves of bottles above
    p.box((-.165, 0, .85), (.02, .74, 1.50), "Walnut", shade=.7, bev=.003); [p.box((0, y, .85), (.32, .03, 1.50), "Walnut", shade=.9, bev=.004) for y in (-.355, .355)]
    p.box((0, 0, .05), (.33, .72, .10), "Walnut", shade=.6); p.box((0, 0, 1.62), (.38, .82, .06), "Walnut", shade=1.1, bev=.01); [p.box((0, 0, z), (.31, .69, .024), "Walnut", shade=1., bev=.003) for z in (.78, 1.05, 1.32)]
    for y in (-.17, .17): p.box((.145, y, .44), (.022, .325, .64), "Walnut", shade=1.2, bev=.006); p.box((.158, y, .44), (.006, .22, .50), "Paper", bev=.002); p.tube([(.150, y * .2, .46), (.178, y * .2, .46)], .012, "OldBrass", 10)
    p.box((.166, 0, 1.52), (.006, .34, .07), "OldBrass", shade=1.1, bev=.002)
    for z in (.792, 1.062, 1.332):
        y = -.29
        while y < .30:
            w, h, m = r.uniform(.022, .036), r.uniform(.09, .15), r.choice(("Glass", "Glass", "OldBrass", "Leather")); x = r.uniform(-.02, .09)
            if r.random() < .85: p.tube([(x, y, z), (x, y, z + h), (x, y, z + h + .015), (x, y, z + h + .04)], [w, w, w * .4, w * .4], m, 12, 2.2 if m == "Glass" else 1.); p.box((x + w, y, z + h * .5), (.003, w * 1.1, h * .5), "Paper", bev=.0005)
            y += w * 2 + r.uniform(.012, .05)
    return p.mesh()
def pump():
    p = P("Steam_Pump"); p.sheet = .0006; p.box((0, 0, .05), (.70, 1.15, .10), "Iron", shade=.7, bev=.01); p.tube([(0, -.30, .10), (0, -.30, .14), (0, -.30, .86), (0, -.30, .92)], [.21, .19, .19, .21], "Iron", 24); p.tube([(0, -.30, .92), (0, -.30, .99)], [.21, .10], "Iron", 24)
    for z in (.30, .55, .80): p.tube([(0, -.30, z - .012), (0, -.30, z + .012)], .197, "OldBrass", 24)
    p.tube([(0, -.30, .97), (0, -.30, 1.20)], .022, "Bright", 12); ring(p, (.02, .28, .56), .40, .035, "Iron", "x", 32, 8); [p.tube([(.02, .28, .56), (.02, .28 + .40 * math.cos(a * math.pi / 3), .56 + .40 * math.sin(a * math.pi / 3))], .018, "Iron", 8) for a in range(6)]; p.tube([(-.16, .28, .56), (.16, .28, .56)], .045, "Bright", 14)
    for x in (-.16, .16): p.box((x, .28, .33), (.05, .16, .48), "Iron", shade=.8, bev=.008)
    p.tube([(.06, .28, .72), (.03, 0, 1.0), (0, -.30, 1.19)], .018, "Bright", 10); p.tube([(.18, -.30, .70), (.26, -.30, .70), (.26, -.30, .82)], .014, "OldBrass", 10); p.tube([(.245, -.30, .89), (.280, -.30, .89)], .070, "OldBrass", 24); p.tube([(.280, -.30, .89), (.283, -.30, .89)], .060, "Paper", 24, 2.6); p.box((.286, -.285, .905), (.003, .006, .05), "Dark"); return p.mesh()
def corpse():
    p = P("Corpse"); p.sheet = .0006   # somebody on their back in a long coat, hat rolled off, one arm flung out
    loft(p, [(.44, 0, .07, .10), (.38, 0, .17, .17), (.28, 0, .235, .22), (.05, 0, .215, .235), (-.12, 0, .195, .21), (-.24, 0, .215, .20)], "Wool", 16, .05, .8)
    for s, k in ((-1, .16), (1, .30)):   # legs, boots, and the skirts of the coat fallen open between them
        p.tube([(-.16, s * .10, .10), (-.50, s * k, .11), (-.62, s * (k + .01), .115), (-.95, s * (k - .02), .075)], [.092, .078, .070, .052], "Canvas", 14, .45); p.tube([(-.80, s * (k - .01), .085), (-1.0, s * (k - .02), .07), (-1.05, s * (k - .02), .075)], [.062, .056, .055], "Leather", 14, .7); p.tube([(-1.03, s * (k - .02), .06), (-1.055, s * (k + .01), .16), (-1.06, s * (k + .05), .27)], [.050, .048, .034], "Leather", 12, .7)
        p.tube([(-.10, s * .17, .09), (-.36, s * (k + .13), .035), (-.60, s * (k + .16), .02)], [.10, .055, .03], "Wool", 10, .7)
    p.tube([(.33, .19, .15), (.42, .42, .08), (.62, .58, .055)], [.075, .060, .048], "Wool", 12, .8); p.tube([(.61, .575, .055), (.68, .63, .045), (.74, .67, .025)], [.030, .040, .014], "Skin", 10, .6)
    p.tube([(.33, -.19, .15), (.12, -.30, .10), (-.04, -.12, .25)], [.075, .060, .046], "Wool", 12, .8); p.tube([(-.03, -.13, .25), (-.07, -.06, .265), (-.10, .0, .262)], [.030, .038, .014], "Skin", 10, .6)
    p.tube([(.42, 0, .11), (.50, .01, .12)], .050, "Skin", 12, .5); p.tube([(.47, .01, .11), (.50, .015, .12), (.56, .02, .125), (.64, .025, .125), (.70, .03, .115), (.725, .03, .11)], [.03, .066, .084, .088, .064, .02], "Skin", 16, .55); p.tube([(.56, .035, .20), (.585, .036, .228), (.61, .037, .205)], [.010, .014, .010], "Skin", 8, .55); p.tube([(.62, .02, .10), (.68, .03, .10), (.735, .035, .10)], [.094, .088, .03], "Wool", 14, .3)
    p.box((.10, .0, .235), (.40, .012, .012), "Dark"); [p.tube([(x, .025, .230), (x, .025, .240)], .009, "OldBrass", 8) for x in (0., .10, .20)]
    p.tube([(.86, -.30, .10), (.855, -.30, .108)], .15, "Wool", 24, .25); p.tube([(.86, -.30, .10), (.99, -.31, .085)], [.095, .100], "Wool", 24, .25); return p.mesh()
def glass():
    p = P("Glass_Broken"); r = random.Random(4); p.sheet = .0002
    for i in range(150):
        a, d, q, w = r.uniform(0, 6.3), .80 * r.random() ** .6, r.uniform(0, 6.3), r.uniform(.03, .12); x, y, h = d * math.cos(a), d * math.sin(a), r.uniform(.004, .022); t = [(x + w * r.uniform(.5, 1.2) * math.cos(q + k * 2.1), y + w * r.uniform(.5, 1.2) * math.sin(q + k * 2.1), h + r.uniform(-.003, .035)) for k in range(3)]; p.face(t, "Bright" if i % 3 else "Paper", r.uniform(1.2, 2.4), out=(x, y, -1))
    for i in range(5): a = r.uniform(0, 6.3); x, y = .5 * math.cos(a), .5 * math.sin(a); p.box((x, y, .012), (r.uniform(.2, .4), .03, .02), "Walnut", shade=.8)
    return p.mesh()
def chain():
    p = P("Chain_Loose"); p.sheet = .0004
    for x, y, long in ((0, 0, 2.55), (.13, .09, 2.1), (-.10, .14, 1.7)):
        n = int(long / .062)
        for i in range(n): ring(p, (x, y, -.03 - i * .062), .020, .0055, "Iron", "xy"[i % 2], 10, 5, .9, 1.9)
    p.tube([(0, 0, -2.58), (0, 0, -2.64), (0, .05, -2.70), (0, .06, -2.77), (0, .0, -2.80), (0, -.05, -2.76), (0, -.055, -2.72)], [.012, .013, .014, .014, .013, .011, .004], "Iron", 10); return p.mesh()
def crow(up=None):
    p = P("Crow" if up is None else "Crow_Up" if up else "Crow_Down"); p.sheet = .0004; z = .13
    p.tube([(-.20, 0, z - .03), (-.10, 0, z), (0, 0, z + .02), (.08, 0, z + .05), (.115, 0, z + .085), (.15, 0, z + .09), (.165, 0, z + .088)], [.012, .035, .055, .045, .034, .030, .012], "Dark", 12, 2.); p.tube([(.160, 0, z + .088), (.215, 0, z + .076)], [.012, .002], "Iron", 8, .4); [p.tube([(.10 + .035, y, z + .10), (.10 + .038, y * 1.12, z + .10)], .005, "Bright", 6) for y in (-.029, .029)]
    p.face([(-.18, -.02, z - .02), (-.18, .02, z - .02), (-.32, .045, z - .045), (-.32, -.045, z - .045)], "Dark", 2., both=1)
    if up is None: [p.tube([(0, y, z - .02), (.01, y, .06), (0, y, .0)], .004, "Iron", 6) for y in (-.022, .022)]; [p.face([(.05, y * .8, z + .05), (.0, y, z + .02), (-.22, y * .5, z - .03), (-.08, y, z - .02)], "Dark", 2.6, both=1) for y in (-.062, .062)]
    else:
        h = .20 if up else -.13
        for s in (-1, 1): p.face([(.06, s * .03, z + .04), (.10, s * .22, z + .04 + h * .55), (-.03, s * .24, z + .03 + h * .55), (-.09, s * .03, z + .02)], "Dark", 2.4, both=1); p.face([(.10, s * .22, z + .04 + h * .55), (.02, s * .46, z + .03 + h), (-.08, s * .42, z + .02 + h), (-.03, s * .24, z + .03 + h * .55)], "Dark", 2.8, both=1)
    return p.mesh()
PARTS = {"Safe": safe, "Medicine_Cabinet": cabinet, "Steam_Pump": pump, "Corpse": corpse, "Glass_Broken": glass, "Chain_Loose": chain, "Crow": crow, "Crow_Up": lambda: crow(True), "Crow_Down": lambda: crow(False)}
if __name__ == "__main__" and sys.argv[1] == "export":
    sc = kit.scene()
    for n, f in PARTS.items():
        o = bpy.data.objects.new("SM_" + n, f()); sc.collection.objects.link(o); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.export_scene.fbx(filepath=f"{kit.HERE}/Held/SM_{n}.fbx", use_selection=True, object_types={"MESH"}, mesh_smooth_type="FACE", colors_type="LINEAR", bake_anim=False, path_mode="STRIP"); print(n, len(o.data.polygons)); bpy.data.objects.remove(o)
elif __name__ == "__main__":
    import cv2, numpy as np; w, h = 480, 400; sc = kit.scene(); kit.setup(sc, w, h, 20); out = []
    for n, f in PARTS.items():
        o = bpy.data.objects.new(n, f()); sc.collection.objects.link(o); c = [V(b) for b in o.bound_box]; mid = sum(c, V()) / 8; big = max((a - mid).length for a in c); cam = kit.camera(sc, tuple(mid + V((1.7, -1.1, .9)) * big * 1.25), tuple(mid), 35)
        g = P("Floor"); g.face([(-4, -4, min(q.z for q in c) - .002), (4, -4, min(q.z for q in c) - .002), (4, 4, min(q.z for q in c) - .002), (-4, 4, min(q.z for q in c) - .002)], "Cobble", 1., out=(0, 0, -9)); q = bpy.data.objects.new("g", g.mesh()); sc.collection.objects.link(q); bpy.data.worlds[-1].node_tree.nodes["Background"].inputs[0].default_value = (.03, .03, .035, 1)
        for at, col, e in (((1.6, -1.4, 1.8), (1, .75, .5), 90), ((1.2, 1.8, 1.4), (.6, .75, 1), 50), ((-1.5, -.6, 1.6), (1, .85, .7), 30)): d = bpy.data.lights.new("l", "POINT"); d.color = col; d.energy = e * big * big; d.shadow_soft_size = .3 * big; l = bpy.data.objects.new("l", d); l.location = mid + V(at) * big * 1.3; sc.collection.objects.link(l)
        sc.render.filepath = "/tmp/lo.exr"; bpy.ops.render.render(write_still=True); kit.grade("/tmp/lo.exr", "/tmp/lo.jpg", cam, [], False, 3.); i = cv2.imread("/tmp/lo.jpg"); cv2.putText(i, n, (10, 24), 0, .7, (255, 255, 255), 2); out.append(i); [bpy.data.objects.remove(x) for x in list(sc.objects)]
    cv2.imwrite(sys.argv[2], np.vstack([np.hstack(out[i:i + 5]) for i in (0, 5)]), [cv2.IMWRITE_JPEG_QUALITY, 90])
