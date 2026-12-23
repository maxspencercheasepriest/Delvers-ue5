"""The knife and the dynamite. Metres, lying along +X with the middle of the grip at 0,0,0; belt.py says how they sit in the hand.
  python3 Art/tools.py export | render OUT.jpg"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Content", "Python"))
import kit, bpy, weapons_more, held as H, belt
from kit import P, V
def knife():
    p = P("Knife"); p.sheet = .0002
    p.tube([(-.054, 0, 0), (-.050, 0, 0), (-.030, 0, 0), (0, 0, 0), (.030, 0, 0), (.046, 0, 0)], [.0105, .0128, .0112, .0126, .0112, .0118], "GunWood", 18)
    p.tube([(-.062, 0, 0), (-.058, 0, 0), (-.053, 0, 0)], [.0080, .0122, .0122], "OldBrass", 18); p.box((.050, 0, 0), (.007, .016, .050), "OldBrass", bev=.002)
    for x in (-.034, .024): p.tube([(x, -.0126, 0), (x, .0126, 0)], .0026, "OldBrass", 10)
    spine, edge, t = [(.053, .012), (.150, .013), (.196, .010), (.236, .000)], [(.053, -.012), (.140, -.014), (.196, -.009), (.236, .000)], .0024   # clip point, sharp below
    for s in (-1, 1):
        for (a, b), (c, d) in zip(zip(spine, spine[1:]), zip(edge, edge[1:])):
            m = lambda q, r: ((q[0] + r[0]) / 2, s * (t if q[0] < .23 else 0), (q[1] + r[1]) / 2 + .003 * (q[0] < .23)); A, B_, C, D = (a[0], s * t * .8, a[1]), (b[0], s * t * .8 * (b[0] < .23), b[1]), (c[0], 0, c[1]), (d[0], 0, d[1])
            p.face([A, B_, m(b, d), m(a, c)], "Bright", 1, out=((a[0] + b[0]) / 2, 0, 0)); p.face([m(a, c), m(b, d), D, C], "Bright", 1.25, out=((a[0] + b[0]) / 2, 0, 0))
    for a, b in zip(spine, spine[1:]): k = t * .8 * (b[0] < .23); p.face([(a[0], -t * .8, a[1]), (b[0], -k, b[1]), (b[0], k, b[1]), (a[0], t * .8, a[1])], "Bright", .8, out=((a[0] + b[0]) / 2, 0, 0))
    return p.mesh()
def dynamite():
    p = P("Dynamite"); p.sheet = .0002
    for i in range(3):
        a = i * 2 * math.pi / 3 + math.pi / 2; y, z = .0125 * math.cos(a), .0125 * math.sin(a); p.tube([(-.090, y, z), (-.088, y, z), (.088, y, z), (.090, y, z)], [.0098, .0108, .0108, .0098], "Cloth", 16, 1.5)
        for x in (-.0905, .0905): p.tube([(x - .0004, y, z), (x + .0004, y, z)], .0096, "Paper", 14)
    for x in (-.055, .055): p.tube([(x - .008, 0, 0), (x + .008, 0, 0)], .0245, "Strap", 20)
    p.tube([(.090, 0, .010), (.104, .002, .014), (.116, .008, .026), (.124, .006, .040)], .0022, "Rope" if "Rope" in kit.MATS else "Paper", 8); return p.mesh()
PARTS = {"Knife": knife, "Dynamite": dynamite}
if __name__ == "__main__" and sys.argv[1] == "export":
    sc = kit.scene()
    for n, f in PARTS.items():
        o = bpy.data.objects.new("SM_" + n, f()); sc.collection.objects.link(o); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.export_scene.fbx(filepath=f"{kit.HERE}/Held/SM_{n}.fbx", use_selection=True, object_types={"MESH"}, mesh_smooth_type="FACE", colors_type="LINEAR", bake_anim=False, path_mode="STRIP"); print(n, len(o.data.polygons)); bpy.data.objects.remove(o)
elif __name__ == "__main__":
    import cv2, numpy as np; w = 640; h = 360; sc = kit.scene(); kit.setup(sc, w, h, 24); out = []; hand = H.PARTS["Hand_Pistol"](); made = {n: f() for n, f in PARTS.items()}
    for n in PARTS:
        for t in (.5, 1., 1.5):
            cam = kit.camera(sc, (0, 0, 0), (1, 0, 0), 18); cam.data.angle_x = math.radians(90); cam.data.clip_start = .02; k = belt.MOVES[n]; M = H.ue(*belt.moved(n, t * k["hits"]))
            for m, q in ((hand, M), (made[n], M @ H.ue(*belt.GRIP[n]))): o = bpy.data.objects.new("x", m); sc.collection.objects.link(o); o.matrix_world = q
            bpy.data.worlds[-1].node_tree.nodes["Background"].inputs[0].default_value = (.035, .035, .04, 1)
            for p, c, e, r in (((-.2, .9, .7), (1, .72, .45), 26, .3), ((1.2, -1.0, .8), (.6, .75, 1), 22, .4), ((-.3, -.6, .2), (1, .85, .7), 5, .3)): d = bpy.data.lights.new("l", "POINT"); d.color = c; d.energy = e; d.shadow_soft_size = r; o = bpy.data.objects.new("l", d); o.location = p; sc.collection.objects.link(o)
            sc.render.filepath = "/tmp/gp.exr"; bpy.ops.render.render(write_still=True); kit.grade("/tmp/gp.exr", "/tmp/gp.jpg", cam, [], False, 1.7); out.append(cv2.imread("/tmp/gp.jpg")); [bpy.data.objects.remove(o) for o in list(sc.objects)]
    cv2.imwrite(sys.argv[2], np.vstack([np.hstack(out[i:i + 3]) for i in (0, 3)]), [cv2.IMWRITE_JPEG_QUALITY, 90])
