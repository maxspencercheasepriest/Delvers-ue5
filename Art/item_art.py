"""A picture of everything you can carry, cut out, 256 pixels square: Art/UI/Items/<name>.png. loop_art.py and the menu's pages put them beside the names.
Most are modelled here and rendered; PAINTED ones come from the painted sheet in Art/UI, GUNS from gun_icons.py's side views.
  python3 Art/item_art.py ["Name of a thing" ...]     (all of them without a name; needs bpy). Run loop_art.py and menu_art.py afterwards"""
import math, os, random, sys
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "Content", "Python")]
OUT, SIDE, TMP = HERE + "/UI/Items/", 256, "/tmp/item_art/"
PAINTED = {"Clean bandage": "Bandage", "Pocket watch": "Watch", "Box of cartridges": "Ammo", "Flask of ichor": "Ichor", "Dynamite": "Dynamite", "Medkit": "Medkit", "Tonic": "Tonic", "Key": "Keys",
           "Knife": "Knife", "Journal": "Journal", "Lantern": "Lantern", "Lamplighter's round": "Journal"}
GUNS = {"Francis's pistol": "Broomhandle", "Voss's rifle": "Rifle", "Harbour volley gun": "Volley"}
CLEAN = ("Family photograph", "Surveyor's map", "String of pearls")    # already as spotted as they should be
HELD = {"Cavalry sabre": "Sabre", "Sledgehammer": "Sledge", "Fire axe": "Axe", "Spear": "Spear", "Sword cane": "Cane", "Bear trap": "Trap", "Rapier": "Rapier", "Machete": "Machete", "Bone katana": "Katana"}   # things with a model in Art/Held
DRAFT = "--draft" in sys.argv                                         # quick and rough, to look at a shape
pi, sin, cos = math.pi, math.sin, math.cos


def slug(name):
    return "".join(c if c.isalnum() else "_" for c in name.replace("'", ""))


def path(name):
    return OUT + slug(name) + ".png"


# ---- flat pictures that go on the things: labels, dials, maps
def font(n, bold=True):
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif%s.ttf" % ("-Bold" if bold else ""), n)


def aged(w, h, base, seed=1, much=1.):
    """Old paper: blotches, and darker towards its edges."""
    r = random.Random(seed); i = Image.new("RGB", (w, h), base); m = Image.new("L", (w // 8 + 1, h // 8 + 1), 0); d = ImageDraw.Draw(m)
    for _ in range(26): x, y, q = r.uniform(0, w / 8), r.uniform(0, h / 8), r.uniform(2, w / 40); d.ellipse((x - q, y - q, x + q, y + q), fill=r.randrange(20, 110))
    d.rectangle((0, 0, m.width - 1, m.height - 1), outline=230, width=max(1, m.width // 26)); m = m.filter(ImageFilter.GaussianBlur(3)).resize((w, h), Image.BICUBIC).point(lambda v: int(v * .8 * much))
    i.paste(tuple(int(c * .45) for c in base[:2]) + (int(base[2] * .3),), (0, 0), m); return i


def label(lines, w=512, h=360, base=(196, 176, 134), ink=(52, 30, 18), frame=True, seed=1):
    i = aged(w, h, base, seed); d = ImageDraw.Draw(i)
    if frame: d.rectangle((16, 16, w - 16, h - 16), outline=ink, width=6); d.rectangle((28, 28, w - 28, h - 28), outline=ink, width=2)
    for t, size, y in lines: d.text((w / 2, y * h), t, ink, font(size), "mm")
    return i


def scribble(d, x0, x1, y, r, ink, w=3):
    x = x0
    while x < x1: q = r.uniform(14, 46); d.line([(x + k * q / 6, y + r.uniform(-7, 7)) for k in range(7)], ink, w); x += q + r.uniform(7, 14)


def people_photo():
    i = Image.new("RGB", (400, 520), (178, 150, 108)); d = ImageDraw.Draw(i); d.rectangle((26, 26, 374, 430), fill=(150, 122, 84)); d.rectangle((26, 330, 374, 430), fill=(92, 70, 46)); d.rectangle((40, 40, 130, 330), fill=(138, 112, 76))
    def one(x, foot, tall, dress, coat):
        hd = tall * .085; top = foot - tall; d.polygon([(x - hd * (2.6 if dress else 1.3), foot), (x + hd * (2.6 if dress else 1.3), foot), (x + hd * 1.1, foot - tall * .45), (x + hd * 1.7, foot - tall * .78), (x - hd * 1.7, foot - tall * .78), (x - hd * 1.1, foot - tall * .45)], coat)
        d.ellipse((x - hd, top, x + hd, top + hd * 2.5), fill=(226, 200, 158)); d.pieslice((x - hd * 1.10, top - 5, x + hd * 1.10, top + hd * 1.5), 180, 360, fill=(46, 32, 20)); d.polygon([(x - hd * .4, top + hd * 2.6), (x + hd * .4, top + hd * 2.6), (x, top + hd * 4.4)], (214, 192, 152))
    one(130, 400, 300, False, (44, 32, 22)); one(262, 402, 280, True, (62, 44, 30)); one(200, 412, 190, True, (150, 124, 88)); one(82, 414, 160, False, (74, 54, 36)); one(322, 414, 140, True, (166, 140, 102))
    i = i.filter(ImageFilter.GaussianBlur(1.3)); d = ImageDraw.Draw(i); d.text((200, 474), "Hobb & Sons, Station Road", (92, 66, 38), font(19, False), "mm"); return ImageChops.multiply(i, aged(400, 520, (255, 244, 220), 4, .6))


def coin_height():
    """The Queen's side of a sovereign, as heights."""
    i = Image.new("L", (512, 512), 90); d = ImageDraw.Draw(i)
    for k in range(80): a = k * pi / 40; x, y = 256 + 236 * cos(a), 256 + 236 * sin(a); d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=210)
    f = font(40)
    for k, c in enumerate("VICTORIA * DEI * GRATIA * 1887 * "):
        a = -pi / 2 + (k - 16) * 2 * pi / 33; t = Image.new("L", (60, 60), 0); ImageDraw.Draw(t).text((30, 30), c, 230, f, "mm"); t = t.rotate(-math.degrees(a) - 90, Image.BICUBIC); i.paste(230, (int(256 + 200 * cos(a) - 30), int(256 + 200 * sin(a) - 30)), t)
    d.ellipse((196, 140, 316, 280), fill=205); d.polygon([(196, 210), (180, 236), (198, 250), (200, 276), (240, 286), (226, 330), (176, 372), (340, 372), (310, 300), (316, 210)], 205); d.ellipse((278, 150, 352, 224), fill=215)
    d.polygon([(214, 150), (222, 112), (240, 134), (256, 102), (272, 132), (292, 110), (296, 152)], 240); [d.arc((206 + 14 * k, 152 + 6 * k, 316, 290), 200, 330, 150, 5) for k in range(4)]; d.ellipse((214, 212, 226, 222), fill=140)
    return i.filter(ImageFilter.GaussianBlur(2.2))


def gauge():
    i = aged(512, 512, (206, 190, 154), 3, .7); d = ImageDraw.Draw(i)
    for k in range(41):
        a = math.radians(135 + 270 * k / 40); r0 = 176 if k % 5 == 0 else 194; d.line([(256 + r0 * cos(a), 256 + r0 * sin(a)), (256 + 216 * cos(a), 256 + 216 * sin(a))], (30, 20, 14) if k < 32 else (140, 20, 14), 9 if k % 5 == 0 else 5)
        if k % 10 == 0: d.text((256 + 140 * cos(a), 256 + 140 * sin(a)), str(k * 5), (30, 20, 14), font(42), "mm")
    d.text((256, 356), "LBS", (30, 20, 14), font(34), "mm"); a = math.radians(135 + 270 * .84); d.line([(256 - 44 * cos(a), 256 - 44 * sin(a)), (256 + 188 * cos(a), 256 + 188 * sin(a))], (20, 12, 10), 13); d.ellipse((234, 234, 278, 278), fill=(20, 12, 10)); return i


def blueprint():
    i = aged(700, 500, (38, 66, 104), 5, .7); d = ImageDraw.Draw(i); q = (190, 206, 214)
    for x in range(0, 700, 50): d.line([(x, 0), (x, 500)], (54, 84, 122), 1)
    for y in range(0, 500, 50): d.line([(0, y), (700, y)], (54, 84, 122), 1)
    d.rectangle((18, 18, 682, 482), outline=q, width=4); d.ellipse((370, 80, 640, 350), outline=q, width=7); d.ellipse((475, 185, 535, 245), outline=q, width=6); [d.line([(505, 215), (505 + 130 * cos(k * pi / 4), 215 + 130 * sin(k * pi / 4))], q, 5) for k in range(8)]
    d.rectangle((60, 170, 240, 260), outline=q, width=7); d.line([(240, 215), (505, 300)], q, 8); d.rectangle((110, 150, 150, 280), outline=q, width=5); d.line([(60, 390), (640, 390)], q, 3); [d.line([(x, 378), (x, 402)], q, 3) for x in (60, 240, 370, 640)]; d.text((180, 440), "WINDING ENGINE No 4", q, font(24), "mm"); return i


def survey():
    i = aged(700, 560, (204, 184, 138), 6); d = ImageDraw.Draw(i); r = random.Random(3)
    for k in range(9): d.line([(270 + (38 + 26 * k) * cos(a / 12) * (1 + .18 * sin(a / 4 + k * .3)), 240 + (28 + 20 * k) * sin(a / 12) * (1 + .15 * cos(a / 5))) for a in range(77)], (132, 88, 48), 3)
    d.line([(0, 420), (120, 390), (260, 430), (420, 400), (560, 440), (700, 410)], (62, 92, 108), 14); d.line([(40, 60), (200, 210), (420, 250), (660, 90)], (60, 40, 24), 4); d.line([(420, 250), (520, 520)], (60, 40, 24), 4)
    [d.rectangle((x, y, x + 18, y + 14), fill=(74, 48, 30)) for x, y in ((r.uniform(430, 640), r.uniform(120, 360)) for _ in range(22))]; d.line([(222, 172), (252, 202)], (156, 24, 16), 9); d.line([(252, 172), (222, 202)], (156, 24, 16), 9)
    for x in (175, 350, 525): d.line([(x, 0), (x, 560)], (150, 126, 86), 5)
    d.line([(0, 280), (700, 280)], (150, 126, 86), 5); return i


def written(seed, base=(206, 188, 148), figures=False, w=420, h=560):
    i = aged(w, h, base, seed); d = ImageDraw.Draw(i); r = random.Random(seed)
    for k in range(13):
        y = 50 + 36 * k
        if figures: d.text((34, y), "  ".join("%02d" % r.randrange(100) for _ in range(8)), (46, 28, 20), font(24), "lm")
        else: scribble(d, 34, w - (150 if k == 12 else 40), y, r, (56, 36, 28))
    return i


def bond():
    i = aged(700, 460, (190, 190, 150), 8, .7); d = ImageDraw.Draw(i); g = (38, 78, 52)
    for k in range(5): d.rectangle((14 + 9 * k, 14 + 9 * k, 686 - 9 * k, 446 - 9 * k), outline=g, width=4 if k % 2 == 0 else 2)
    for x in range(30, 680, 20): d.ellipse((x - 9, 22, x + 9, 40), outline=g, width=2); d.ellipse((x - 9, 420, x + 9, 438), outline=g, width=2)
    d.text((350, 100), "DELVE & LOWGATE RAILWAY", g, font(33), "mm"); d.text((350, 165), "BEARER BOND", (40, 26, 20), font(50), "mm"); d.text((350, 240), "ONE HUNDRED POUNDS", (40, 26, 20), font(30), "mm"); scribble(d, 110, 320, 330, random.Random(4), (40, 26, 60)); d.ellipse((500, 285, 610, 395), fill=(140, 30, 22)); d.ellipse((520, 305, 590, 375), outline=(196, 90, 70), width=5); return i


# ---- modelling: things are about one unit across, seen from the front (-Y) and a little above
def models():
    global bpy, bmesh, V, noise
    import bpy, bmesh
    from mathutils import Vector as V, noise


#         colour, metal, roughness, how much dirt, how deep its grain, how fine
STUFF = {"Tin": ((.42, .40, .36), 1, .42, .7, .15, 6), "Steel": ((.46, .46, .46), 1, .33, .6, .10, 7), "Iron": ((.13, .115, .10), .8, .55, .8, .45, 7), "Rust": ((.20, .085, .04), .4, .8, .8, .6, 8), "Brass": ((.60, .40, .15), 1, .34, .75, .12, 6),
         "Gold": ((.95, .62, .20), 1, .24, .40, .08, 6), "Silver": ((.70, .68, .63), 1, .27, .65, .08, 6), "Leather": ((.13, .052, .026), 0, .55, 1., .45, 14), "Black": ((.030, .024, .022), 0, .38, .5, .35, 14), "Red": ((.27, .028, .020), 0, .75, .5, .2, 12), "Velvet": ((.20, .012, .014), 0, .95, .3, .1, 9),
         "Wood": ((.19, .090, .038), 0, .65, 1., .3, 5), "Pale": ((.44, .27, .13), 0, .62, .7, .3, 5), "Cloth": ((.50, .43, .31), 0, .95, .7, .45, 26), "Canvas": ((.21, .19, .12), 0, .95, 1., .5, 24), "Paper": ((.56, .47, .31), 0, .9, .6, .06, 5), "Rope": ((.42, .29, .15), 0, .95, .7, .6, 30), "Cork": ((.42, .26, .13), 0, .9, .5, .5, 20),
         "Wax": ((.70, .60, .42), 0, .45, .35, .15, 4), "Seal": ((.42, .020, .014), 0, .33, .3, .2, 6), "Pearl": ((.95, .90, .82), 0, .16, .12, .0, 4), "Jet": ((.022, .020, .024), 0, .22, .1, .0, 4), "Flesh": ((.34, .050, .036), 0, .30, .6, .9, 5), "Bone": ((.60, .50, .34), 0, .6, .7, .3, 7), "Blue": ((.05, .09, .20), 0, .7, .4, .2, 12), "Ruby": ((.42, .006, .012), 0, .06, .0, .0, 4), "Water": ((.5, .1, .02), 0, .1, 0, 0, 4)}
GLASS = {"Glass": ((.86, .90, .84), .06), "Amber": ((.62, .27, .06), .07), "Green": ((.20, .32, .13), .06), "Cobalt": ((.10, .18, .62), .06), "Diamond": ((.93, .96, 1.), .03)}


def node(t, kind, **v):
    n = t.nodes.new("ShaderNode" + kind); [setattr(n, k, w) for k, w in v.items()]; return n


def stuff(name, picture=None, bump=None):
    """picture: a flat picture laid on by its UVs instead of a colour. bump: one read as heights."""
    key = name + (picture or "") + (bump or ""); m = bpy.data.materials.get(key)
    if m: return m
    m = bpy.data.materials.new(key); m.use_nodes = True; t = m.node_tree; L = t.links.new; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); I = b.inputs
    if name in GLASS:
        c, r = GLASS[name]; I["Base Color"].default_value = (*c, 1); I["Roughness"].default_value = r; I["Transmission Weight"].default_value = 1.; I["IOR"].default_value = 1.75 if name == "Diamond" else 1.45
        q = node(t, "TexNoise"); q.inputs["Scale"].default_value = 5; u = node(t, "Bump"); u.inputs["Strength"].default_value = .10; L(q.outputs[0], u.inputs["Height"]); L(u.outputs[0], I["Normal"]); return m
    if name in ("Glow", "Ichor"):
        c, much = ((1., .34, .05), 7.) if name == "Glow" else ((1., .13, .02), 1.6); q = node(t, "TexNoise"); q.inputs["Scale"].default_value = 3.4; q.inputs["Detail"].default_value = 6; q.inputs["Distortion"].default_value = 1.4; w = node(t, "ValToRGB"); w.color_ramp.elements[0].position, w.color_ramp.elements[1].position = .40, .62
        w.color_ramp.elements[0].color, w.color_ramp.elements[1].color = (*(v * .10 for v in c), 1), (*c, 1); at = node(t, "TexCoord"); L(at.outputs["Object"], q.inputs[0]); L(q.outputs[0], w.inputs[0]); L(w.outputs[0], I["Base Color"]); L(w.outputs[0], I["Emission Color"]); I["Emission Strength"].default_value = much; I["Roughness"].default_value = .2; return m
    c, metal, rough, dirt, deep, fine = STUFF[name]; I["Metallic"].default_value = metal
    at = node(t, "TexCoord"); big, small = node(t, "TexNoise"), node(t, "TexNoise"); big.inputs["Scale"].default_value = 2.6; small.inputs["Scale"].default_value = fine; [q.inputs.__getitem__("Detail").__setattr__("default_value", 8) for q in (big, small)]
    if name in ("Wood", "Pale"): st = node(t, "Mapping"); st.inputs["Scale"].default_value = (5, 5, .7); L(at.outputs["Object"], st.inputs[0]); L(st.outputs[0], small.inputs[0])
    else: L(at.outputs["Object"], small.inputs[0])
    L(at.outputs["Object"], big.inputs[0]); src = None
    if picture: i = node(t, "TexImage"); i.image = bpy.data.images.load(picture); src = i.outputs[0]
    ao = node(t, "AmbientOcclusion", samples=8, only_local=True); ao.inputs["Distance"].default_value = .10
    def math_(op, a, k): n = node(t, "Math", operation=op, use_clamp=True); L(a, n.inputs[0]); L(k, n.inputs[1]) if hasattr(k, "node") else setattr(n.inputs[1], "default_value", k); return n.outputs[0]
    def spread(a, lo, hi, to0, to1): n = node(t, "MapRange"); L(a, n.inputs[0]); [setattr(n.inputs[k + 1], "default_value", v) for k, v in enumerate((lo, hi, to0, to1))]; return n.outputs[0]
    clean = math_("MULTIPLY", math_("MULTIPLY", spread(big.outputs[0], .34, .60, 1 - .62 * dirt, 1.), spread(small.outputs[0], .30, .66, 1 - .40 * dirt, 1.15 if not picture else 1.)), spread(ao.outputs["AO"], .25, .95, 1 - .9 * min(1, dirt + .1), 1.))
    x = node(t, "Mix", data_type="RGBA"); L(clean, x.inputs[0]); x.inputs[6].default_value = (c[0] * .13 + .006, c[1] * .10 + .003, c[2] * .07 + .001, 1)
    L(src, x.inputs[7]) if src else setattr(x.inputs[7], "default_value", (*c, 1)); L(x.outputs[2], I["Base Color"]); L(spread(clean, 0., 1., min(1., rough + .38), rough), I["Roughness"])
    u = node(t, "Bump"); u.inputs["Strength"].default_value = min(1., deep * 1.3); u.inputs["Distance"].default_value = .02; L(small.outputs[0], u.inputs["Height"])
    if bump: i = node(t, "TexImage"); i.image = bpy.data.images.load(bump); i.image.colorspace_settings.name = "Non-Color"; w = node(t, "Bump"); w.inputs["Strength"].default_value = 1.; w.inputs["Distance"].default_value = .035; L(i.outputs[0], w.inputs["Height"]); L(u.outputs[0], w.inputs["Normal"]); u = w
    L(u.outputs[0], I["Normal"])
    if name == "Flesh": I["Coat Weight"].default_value = .7; I["Coat Roughness"].default_value = .12; I["Subsurface Weight"].default_value = .25; I["Subsurface Radius"].default_value = (.12, .03, .02)
    if name == "Wax": I["Subsurface Weight"].default_value = .4; I["Subsurface Radius"].default_value = (.12, .07, .04)
    if name == "Pearl": I["Coat Weight"].default_value = .8
    return m


def pic(name, image):
    os.makedirs(TMP, exist_ok=True); p = TMP + name + ".png"; image.save(p); return p


def add(verts, faces, mat, smooth=True, uvs=None, at=(0, 0, 0), turn=(0, 0, 0), size=1., bevel=0., sub=0):
    me = bpy.data.meshes.new("m"); me.from_pydata([tuple(v) for v in verts], [], faces); me.materials.append(mat if not isinstance(mat, str) else stuff(mat))
    if uvs: q = me.uv_layers.new(); [setattr(q.data[k], "uv", uvs[f.index][j]) for f in me.polygons for j, k in enumerate(f.loop_indices)]
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.recalc_face_normals(b, faces=b.faces) if not uvs else None; b.to_mesh(me); b.free()
    [setattr(f, "use_smooth", smooth) for f in me.polygons]; o = bpy.data.objects.new("o", me); bpy.context.scene.collection.objects.link(o); o.location = at; o.rotation_euler = [math.radians(a) for a in turn]; o.scale = (size,) * 3 if not isinstance(size, tuple) else size
    if bevel: q = o.modifiers.new("b", "BEVEL"); q.width = bevel; q.segments = 3; q.limit_method = "ANGLE"; q.angle_limit = math.radians(40)
    if sub: q = o.modifiers.new("s", "SUBSURF"); q.levels = q.render_levels = sub
    return o


def lathe(prof, mat, n=64, **k):
    """prof: [(radius, height)], turned about the upright."""
    v = [(r * cos(2 * pi * j / n), r * sin(2 * pi * j / n), z) for r, z in prof for j in range(n)]; return add(v, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n)] , mat, **k)


def wrap(r, z0, z1, picture, a0=-150, a1=-30, n=48, mat="Paper", **k):
    """A label round something turned."""
    A = [math.radians(a0 + (a1 - a0) * j / n) for j in range(n + 1)]; v = [(r * cos(a), r * sin(a), z) for z in (z0, z1) for a in A]; return add(v, [(j, j + 1, n + 2 + j, n + 1 + j) for j in range(n)], stuff(mat, picture), uvs=[[(j / n, 0), ((j + 1) / n, 0), ((j + 1) / n, 1), (j / n, 1)] for j in range(n)], **k)


def box(c, d, mat, turn=(0, 0, 0), bevel=.02, taper=1., **k):
    x, y, z = (q / 2 for q in d); s = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; v = [(a * x, b * y, -z) for a, b in s] + [(a * x * taper, b * y * taper, z) for a, b in s]
    return add(v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat, smooth=False, at=c, turn=turn, bevel=bevel, **k)


def sheet(w, h, picture, at=(0, 0, 0), turn=(0, 0, 0), bend=lambda u, v: (0, 0, 0), n=24, thick=.006, mat="Paper"):
    """A piece of paper with a picture on it, lying flat, moved by bend(u, v) with u and v from 0 to 1."""
    p = lambda i, j: (lambda u, v: tuple(a + b for a, b in zip(((u - .5) * w, (v - .5) * h, 0), bend(u, v))))(i / n, j / n); v = [p(i, j) for j in range(n + 1) for i in range(n + 1)]
    o = add(v, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], stuff(mat, picture), uvs=[[((i + a) / n, (j + b) / n) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))] for j in range(n) for i in range(n)], at=at, turn=turn)
    q = o.modifiers.new("t", "SOLIDIFY"); q.thickness = thick; q.offset = -1; return o


def tube(pts, r, mat, close=False, smooth=True, **k):
    """r: one radius or one for each point."""
    c = bpy.data.curves.new("c", "CURVE"); c.dimensions = "3D"; c.bevel_depth = 1.; c.bevel_resolution = 6; c.use_fill_caps = True; c.resolution_u = 8; s = c.splines.new("NURBS" if smooth else "POLY"); s.points.add(len(pts) - 1); s.use_cyclic_u = close; s.use_endpoint_u = not close; s.order_u = 3 if smooth else 2
    for i, p in enumerate(pts): s.points[i].co = (*p, 1); s.points[i].radius = r[i] if isinstance(r, (list, tuple)) else r
    c.materials.append(stuff(mat)); o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); o.location = k.get("at", (0, 0, 0)); o.rotation_euler = [math.radians(a) for a in k.get("turn", (0, 0, 0))]; return o


def ball(c, r, mat, squash=(1, 1, 1), lumps=0., fine=2., sub=4, turn=(0, 0, 0), shape=None):
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1.); v = [q.co.copy() for q in b.verts]; f = [[q.index for q in w.verts] for w in b.faces]; b.free()
    v = [q * (1 + lumps * noise.fractal(q * fine + V(c) * 3, 1., 2., 3)) for q in v]; v = [V(shape(q)) if shape else q for q in v]; rr = r; return add([(q.x * rr * squash[0], q.y * rr * squash[1], q.z * rr * squash[2]) for q in v], f, mat, at=c, turn=turn)


def ring(c, R, r, mat, turn=(0, 0, 0), n=64): return tube([(R * cos(2 * pi * k / n), R * sin(2 * pi * k / n), 0) for k in range(n)], r, mat, close=True, at=c, turn=turn)


def cut(pts, thick, mat, **k):
    """A flat shape cut out of a board: pts are (x, z)."""
    n = len(pts); v = [(x, -thick / 2, z) for x, z in pts] + [(x, thick / 2, z) for x, z in pts]; return add(v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], mat, smooth=False, bevel=k.pop("bevel", .02), **k)


def cork(z, r): lathe([(0, z), (r, z), (r * 1.1, z + r * 1.5), (r * .95, z + r * 1.65), (0, z + r * 1.65)], "Cork")
def flask(prof, glass, wall=.03):
    """A bottle with an inside, so that it looks like glass."""
    lathe(prof + [(max(.001, r - wall), z + (wall if i == len(prof) - 1 and False else 0)) for i, (r, z) in reversed(list(enumerate(prof)))][:-1] + [(.0, wall)], glass)
def drink(prof, mat): lathe([(0, prof[0][1])] + prof + [(0, prof[-1][1])], mat)
def string(pts, r=.012, mat="Rope"): return tube(pts, r, mat)
def bow(at, s=1., mat="Rope", r=.012):
    x, y, z = at
    for k in (-1, 1): tube([(x, y, z), (x + k * .10 * s, y - .02, z + .06 * s), (x + k * .17 * s, y - .02, z + .01 * s), (x + k * .09 * s, y - .02, z - .02 * s), (x, y, z)], r, mat); tube([(x, y, z), (x + k * .05 * s, y - .02, z - .10 * s), (x + k * .08 * s, y - .01, z - .20 * s)], r, mat)
    ball(at, .025 * s, mat)


# ---- the things. look = (degrees above, degrees round) for the camera
D = {}
def thing(name, look=(20, 24)):
    def keep(f): D[name] = (f, look); return f
    return keep


@thing("Tin of beef")
def _():
    lathe([(0, 0), (.40, 0), (.42, .02), (.42, .05), (.40, .07), (.40, .55), (.42, .57), (.42, .61), (.40, .63), (.38, .60), (.36, .60), (.35, .615), (0, .615)], "Tin"); wrap(.404, .09, .53, pic("beef", label([("PRIME", 44, .22), ("CORNED BEEF", 58, .48), ("Lowgate Cannery", 34, .74)], 760, 330, (150, 44, 30), (232, 206, 150))), -178, -2)
    tube([(.1, -.12, .64), (.1, .04, .64), (.16, .1, .65), (.22, .04, .65), (.17, -.02, .65), (.1, -.12, .64)], .015, "Steel")
@thing("Bottle of brandy", (12, 20))
def _():
    p = [(.0, 0), (.25, 0), (.27, .03), (.27, .56), (.24, .66), (.12, .76), (.095, .84), (.095, 1.02), (.12, 1.03), (.12, 1.08), (.09, 1.08)]; flask(p, "Green"); drink([(.235, .03), (.235, .5), (.21, .56)], "Leather"); cork(1.05, .085); lathe([(.10, .90), (.105, .91), (.13, 1.02), (.13, 1.10), (.10, 1.13), (0, 1.13)], "Seal"); wrap(.273, .12, .50, pic("brandy", label([("COGNAC", 74, .30), ("FINE OLD BRANDY", 36, .56), ("1868", 46, .78)])), -152, -28)
@thing("Tin of tea", (20, 32))
def _():
    box((0, 0, .32), (.56, .56, .64), "Black", bevel=.03); box((0, 0, .665), (.50, .50, .05), "Black", bevel=.02); lathe([(.19, .69), (.20, .70), (.20, .80), (.18, .82), (0, .825)], "Brass")
    sheet(.44, .46, pic("tea", label([("LOTUS", 60, .20), ("TEA", 130, .50), ("Finest Leaf", 40, .80)], 440, 460, (158, 112, 44), (54, 16, 10))), (0, -.285, .32), (90, 0, 0)); sheet(.44, .46, TMP + "tea.png", (-.285, 0, .32), (90, 0, -90)); [box((x, y, .32), (.035, .035, .62), "Brass", bevel=.01) for x in (-.275, .275) for y in (-.275, .275)]
def sack(w, h, name, words, base, neck=.30, tie="Rope"):
    def shape(q): q = V((q.x, q.y, max(-1., min(1., q.z)))); z = (q.z + 1) / 2; k = 1. if z < .60 else neck + max(0., z - .86) * 2.4 if z > .83 else max(neck, 1 - ((z - .60) / .23) ** 1.5 * (1 - neck)); fold = 1 + (.10 if z > .6 else .03) * sin(math.atan2(q.y, q.x) * 11) * min(1, z * 1.4); s = max(.05, (1 - abs(q.z) ** 5) ** .5) if q.z < 0 else 1.; e = math.hypot(q.x, q.y) or 1e-6; r = k * fold * s * min(1., 1.6 * (1 - max(0, q.z) ** 14) ** .5 + .12); return (q.x / e * r * min(1, e * 2.6), q.y / e * r * .80 * min(1, e * 2.6), q.z)
    body = ball((0, 0, h / 2), 1., stuff("Cloth"), (w / 2, w / 2, h / 2), .05, 1.6, 6, shape=shape); setattr(ring((0, 0, h * .845), w * .5 * neck * 1.10, .022, tie), "scale", (1, .86, 1)); bow((0, -w * .5 * neck * 1.0, h * .845), .8, tie)
    n = 20; i = Image.new("RGBA", (512, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(i); [d.text((256, y), t, base, font(s), "mm") for t, s, y in words]; p = pic(name, i)
    A = [math.radians(-125 + 70 * j / n) for j in range(n + 1)]; v = [(w * .535 * cos(a), w * .535 * .80 * sin(a) - .010, z) for z in (h * .26, h * .58) for a in A]; m = stuff("Paper", p); t = m.node_tree; g = next(q for q in t.nodes if q.type == "TEX_IMAGE"); b = next(q for q in t.nodes if q.type == "BSDF_PRINCIPLED"); t.links.new(g.outputs[1], b.inputs["Alpha"])
    R = 14; v = [tuple(a + (b - a) * q / R for a, b in zip(v[j], v[n + 1 + j])) for q in range(R + 1) for j in range(n + 1)]; o = add(v, [(q * (n + 1) + j, q * (n + 1) + j + 1, (q + 1) * (n + 1) + j + 1, (q + 1) * (n + 1) + j) for q in range(R) for j in range(n)], m, uvs=[[((j + a) / n, (q + b) / R) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))] for q in range(R) for j in range(n)])
    g = o.modifiers.new("w", "SHRINKWRAP"); g.target = body; g.offset = .003; g.wrap_method = "NEAREST_SURFACEPOINT"; g.wrap_mode = "OUTSIDE_SURFACE"
@thing("Sack of flour", (14, 14))
def _(): sack(.78, .98, "flour", [("FLOUR", 128, 90), ("56 LBS", 66, 190)], (60, 34, 24, 235))
@thing("Bag of salt", (14, 14))
def _(): sack(.62, .66, "salt", [("SALT", 150, 128)], (34, 52, 84, 235), .34, "Red")
@thing("Jar of honey", (14, 20))
def _():
    p = [(0, 0), (.29, 0), (.32, .03), (.32, .48), (.28, .56), (.25, .58), (.25, .64)]; flask(p, "Glass", .02); m = stuff("Amber"); drink([(.292, .03), (.292, .47), (.25, .545)], m)
    n = 96; lathe([(0, .70), (.24, .695), (.275, .67), (.275, .60)], "Cloth"); v = [((.275 + .07 * k + .03 * k * sin(j * 2 * pi / n * 12)) * cos(2 * pi * j / n), (.275 + .07 * k + .03 * k * sin(j * 2 * pi / n * 12)) * sin(2 * pi * j / n), .60 - .11 * k) for k in (0, 1) for j in range(n)]; add(v, [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)], "Cloth"); ring((0, 0, .605), .283, .016, "Rope"); bow((0, -.29, .60), .8); wrap(.324, .12, .38, pic("honey", label([("HONEY", 96, .5)], 512, 260)), -140, -40)
@thing("Bottle of laudanum", (12, 18))
def _():
    p = [(0, 0), (.21, 0), (.23, .02), (.23, .50), (.19, .58), (.08, .62), (.07, .64), (.07, .74), (.10, .75), (.10, .79)]; flask(p, "Cobalt", .022); drink([(.20, .03), (.20, .38)], "Jet"); cork(.75, .066); wrap(.234, .10, .44, pic("laud", label([("LAUDANUM", 62, .24), ("POISON", 78, .54), ("Ten drops", 38, .82)], 470, 360, (206, 190, 150), (120, 18, 14))), -150, -30)
@thing("Surgeon's case", (38, 20))
def _():
    box((0, 0, .06), (.98, .56, .14), "Black", bevel=.025); box((0, 0, .130), (.90, .48, .02), "Velvet", bevel=.01); box((0, .33, .36), (.98, .07, .50), "Black", (-14, 0, 0), .025); box((0, .285, .36), (.90, .03, .42), "Velvet", (-14, 0, 0), .01)
    cut([(-.40, 0), (.02, 0), (.02, .09), (-.40, .05)], .012, "Steel", at=(0, -.08, .16), turn=(-90, 0, 0), bevel=.002); tube([(.02, -.13, .165), (.12, -.14, .17), (.20, -.09, .17), (.12, -.04, .17), (.03, -.05, .165)], .022, "Wood"); [tube([(x, .16, .165), (x + .24, .16, .165)], [.012, .016], "Silver") or tube([(x + .24, .16, .165), (x + .30, .17, .165)], [.02, .002], "Steel") for x in (-.38, .02)]
    tube([(.26, -.18, .16), (.36, .02, .165), (.35, .10, .165)], .012, "Silver"); tube([(.36, -.18, .16), (.28, .02, .165), (.29, .10, .165)], .012, "Silver"); [ring((x, -.19, .162), .035, .009, "Silver") for x in (.25, .37)]; [box((x, -.285, .07), (.07, .02, .07), "Brass", bevel=.005) for x in (-.3, .3)]
    [tube([(x, .30, .28), (x, .235, .53)], .014, "Silver") for x in (-.3, -.2, -.1)]; ring((.2, .245, .42), .07, .012, "Silver", (76, 0, 0))
@thing("Wedding ring", (24, 20))
def _(): lathe([(.40 + .055 * cos(a * pi / 8) * (1 if cos(a * pi / 8) > 0 else .35), .10 * sin(a * pi / 8)) for a in range(17)], "Gold", 128, at=(0, 0, .42), turn=(62, 14, 0))
@thing("String of pearls", (48, 0))
def _():
    P = [(.50 * cos(a) * (1 + .22 * sin(2 * a + .6)), .36 * sin(a) * (1 + .18 * cos(3 * a)), 0) for a in [2 * pi * k / 400 for k in range(400)]]; gone, last = 0., P[0]; out = []
    for p in P + P[:1]:
        gone += math.dist(p, last); last = p
        if gone > .088: gone = 0.; out.append(p)
    [ball((*p[:2], .045), .036 + .012 * abs(sin(pi * i / len(out))), "Pearl", sub=4) for i, p in enumerate(out[1:])]; tube(P, .008, "Rope", close=True, at=(0, 0, .045)); ball((*out[0][:2], .05), .05, "Gold", (1.3, .8, .7))
@thing("Silver spoon", (52, -40))
def _():
    n = 40; v, f = [], []
    for i in range(9):
        for j in range(n): a = 2 * pi * j / n; k = i / 8; w = .155 * k * (1 + .12 * cos(a)); v.append((w * 1.45 * cos(a), w * sin(a), -.075 * (1 - k * k)))
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(8) for j in range(n)]; o = add(v, f, "Silver", at=(-.5, 0, .10)); q = o.modifiers.new("t", "SOLIDIFY"); q.thickness = .016
    for k in range(1): tube([(-.28, 0, .10), (-.20, 0, .12), (.05, 0, .15), (.35, 0, .13), (.52, 0, .10), (.60, 0, .095)], [.030, .018, .017, .027, .042, .012], "Silver").scale = (1, 1.5, .55)
@thing("Gold sovereign", (30, 14))
def _():
    lathe([(0, -.03), (.44, -.03), (.46, -.02), (.46, .03), (.435, .04), (.425, .028)], "Gold", 160, at=(0, 0, .45), turn=(68, 0, 0)); n = 96; p = pic("coin", coin_height()); v = [(0, 0, 0)] + [(.43 * cos(2 * pi * j / n), .43 * sin(2 * pi * j / n), 0) for j in range(n)]
    add(v, [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)], stuff("Gold", None, p), uvs=[[(.5, .5)] + [(.5 + .5 * cos(2 * pi * q / n), .5 + .5 * sin(2 * pi * q / n)) for q in (j, j + 1)] for j in range(n)], at=(0, -.0278, .4612), turn=(68, 0, 0))
@thing("Mourning brooch", (40, 0))
def _():
    s = lambda o: setattr(o, "scale", (1.2, .92, 1)) or o; s(lathe([(0, 0), (.44, 0), (.47, .02), (.46, .06), (.40, .08), (.39, .06), (.36, .07), (.30, .10), (0, .135)], "Jet", 96)); s(ring((0, 0, .055), .455, .022, "Gold")); s(ring((0, 0, .092), .315, .013, "Gold"))
    [ball((1.2 * .385 * cos(k * pi / 14), .92 * .385 * sin(k * pi / 14), .085), .032, "Pearl", sub=3) for k in range(28)]; z = .135
    for q in range(3): tube([(-.22 + .44 * k / 30, .045 * sin(k * .62 + q * 2.1), z + .012 + .012 * cos(k * .62 + q * 2.1)) for k in range(31)], .021, "Leather")
    [ball((x, 0, z + .01), .038, "Gold", (.7, 1.5, .9)) for x in (-.23, .23)]
@thing("Family photograph", (46, -12))
def _(): sheet(.76, .99, pic("photo", people_photo()), (0, 0, .03), (0, 0, 7), lambda u, v: (0, 0, .10 * (u - .5) ** 2 + .16 * max(0, u + v - 1.55) ** 1.5), thick=.012)
def letters(tie, seed):
    r = random.Random(seed)
    for k in range(7): e = Image.new("RGB", (560, 380)); e = aged(560, 380, (196 + r.randrange(-16, 14), 176, 134), seed + k, .8); d = ImageDraw.Draw(e); [scribble(d, 150, 400 - 30 * j, 170 + 48 * j, r, (52, 34, 40), 4) for j in range(3)]; d.rectangle((464, 28, 528, 104), fill=(120, 40, 34)); d.ellipse((410, 40, 490, 120), outline=(50, 40, 36), width=5); sheet(.92, .62, pic("env%d_%d" % (seed, k), e), (r.uniform(-.02, .02), r.uniform(-.02, .02), .03 + .036 * k), (0, 0, r.uniform(-4, 4)), lambda u, v: (0, 0, .02 * (2 * u - 1) ** 2), thick=.03)
    z = .275
    for a, b in (((-.48, 0), (.48, 0)), ((0, -.33), (0, .33))): n = V((b[0] - a[0], b[1] - a[1], 0)).normalized() * .02; tube([(*a, .0), (a[0] - n.x, a[1] - n.y, .14), (*a, z), (0, 0, z + .004), (*b, z), (b[0] + n.x, b[1] + n.y, .14), (*b, 0)], .015, tie, smooth=False)
    for k in (-1, 1): tube([(0, 0, z + .01), (k * .13, .06, z + .05), (k * .19, -.02, z + .03), (k * .10, -.05, z + .02), (0, 0, z + .01)], .015, tie); tube([(0, 0, z + .01), (k * .07, -.12, z + .015), (k * .13, -.21, z + .01)], .015, tie)
@thing("Bundle of letters", (44, 22))
def _(): letters("Rope", 11)
@thing("Nell's letters", (44, 22))
def _(): letters("Blue", 31)
@thing("Child's toy", (14, 22))
def _():
    cut([(-.36, .30), (-.33, .56), (-.20, .62), (.14, .60), (.24, .84), (.30, .96), (.36, .90), (.50, .80), (.52, .72), (.44, .70), (.36, .74), (.34, .56), (.30, .30), (.36, .10), (.24, .10), (.20, .30), (.10, .40), (-.14, .40), (-.22, .30), (-.20, .10), (-.32, .10)], .17, "Pale", bevel=.03); box((0, 0, .08), (.98, .34, .05), "Red", bevel=.012)
    [lathe([(0, -.025), (.10, -.025), (.11, -.01), (.11, .01), (.10, .025), (0, .025)], "Wood", at=(x, y, .05), turn=(90, 0, 0)) for x in (-.34, .34) for y in (-.21, .21)]; box((-.03, 0, .615), (.26, .20, .05), "Red", (0, 2, 0), .015); [tube([(.10 + .035 * k, -.02 + .03 * (k % 2), .60 + .075 * k), (.05 + .03 * k, 0, .58 + .075 * k)], .022, "Black") for k in range(5)]; tube([(-.34, 0, .56), (-.45, 0, .50), (-.46, 0, .30)], [.03, .03, .008], "Black"); [ball((.38, y, .825), .017, "Jet") for y in (-.088, .088)]; tube([(.49, 0, .08), (.62, -.05, .02), (.70, -.20, .01), (.58, -.32, .01)], .012, "Rope")
def book(w, h, d, cover, title=None, clasps=True, cross=False, seed=2):
    t = (-90 + 64, 0, 0); box((0, 0, d / 2), (w - .05, h - .06, d - .06), "Paper", bevel=.005); [box((0, 0, z), (w, h, .04), cover, bevel=.012) for z in (.02, d - .02)]; o = lathe([(d / 2, -h / 2), (d / 2, h / 2)], cover, at=(-w / 2 + .01, 0, d / 2), turn=(90, 0, 0)); o.scale = (.45, 1, 1); [setattr(ring((-w / 2 + .01, y, d / 2), d / 2, .014, cover, (90, 0, 0)), "scale", (.45, 1, 1)) for y in (-h * .3, -h * .1, h * .1, h * .3)]
    [box((x * (w / 2 - .05), y * (h / 2 - .05), d - .004), (.12, .12, .02), "Brass", bevel=.006) for x in (-1, 1) for y in (-1, 1)]
    if clasps: [(box((w / 2 - .06, y, d + .002), (.16, .07, .014), "Brass", bevel=.004), box((w / 2 + .008, y, d / 2), (.014, .06, d), "Brass", bevel=.004)) for y in (-h * .24, h * .24)]
    if cross: box((0, 0, d + .004), (.06, .46, .02), "Gold", bevel=.006); box((0, .08, d + .004), (.30, .06, .02), "Gold", bevel=.006)
    if title: sheet(w * .62, h * .24, pic("title%d" % seed, label(title, 420, 200, (178, 156, 112))), (.02, .10, d + .004))
@thing("Parish register", (42, 26))
def _(): book(.72, .96, .24, "Leather", cross=True)
@thing("Burial book", (42, 26))
def _(): book(.74, .94, .17, "Black", [("BURIALS", 62, .36), ("1841 to 1889", 34, .70)], False, seed=5)
@thing("Silver chalice", (16, 0))
def _(): lathe([(0, 0), (.27, 0), (.28, .025), (.25, .05), (.12, .10), (.055, .16), (.045, .26), (.10, .30), (.11, .335), (.10, .37), (.045, .41), (.05, .47), (.17, .53), (.255, .64), (.285, .80), (.30, .96), (.285, .96), (.268, .80), (.235, .66), (.15, .56), (0, .54)], "Silver", 96); [ball((.115 * cos(k * pi / 3 - .5), .115 * sin(k * pi / 3 - .5), .335), .026, "Ruby") for k in range(6)]; ring((0, 0, .72), .275, .010, "Gold"); ring((0, 0, .955), .293, .012, "Gold")
@thing("Altar candlestick", (12, 0))
def _():
    lathe([(0, 0), (.25, 0), (.26, .03), (.23, .06), (.21, .06), (.17, .11), (.07, .15), (.055, .20), (.09, .25), (.055, .30), (.04, .48), (.045, .60), (.085, .64), (.045, .69), (.06, .74), (.17, .78), (.18, .80), (.17, .81), (.06, .80)], "Brass", 80); lathe([(0, .79), (.062, .79), (.060, 1.16), (.045, 1.18), (0, 1.165)], "Wax"); tube([(0, 0, 1.16), (.005, 0, 1.20), (.016, 0, 1.225)], .008, "Black")
    [tube([(.058 * cos(a), .058 * sin(a), 1.17), (.066 * cos(a), .066 * sin(a), 1.17 - q * .6), (.068 * cos(a), .068 * sin(a), 1.17 - q)], [.012, .013, .020], "Wax") for a, q in ((-1.2, .20), (-2.1, .13), (-.3, .28), (2, .2))]
@thing("Relic", (18, 28))
def _():
    box((0, 0, .06), (.92, .52, .07), "Gold", bevel=.015); [ball((x, y, .02), .06, "Gold") for x in (-.38, .38) for y in (-.19, .19)]; box((0, 0, .30), (.80, .40, .42), "Gold", bevel=.012); v = [(-.45, -.25, .50), (.45, -.25, .50), (.45, .25, .50), (-.45, .25, .50), (-.45, 0, .78), (.45, 0, .78)]; add(v, [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)], "Gold", smooth=False, bevel=.012)
    for x in (-.26, 0, .26): lathe([(0, 0), (.10, 0), (.10, .012), (.085, .014), (0, .014)], "Velvet", at=(x, -.198, .31), turn=(90, 0, 0)).scale = (1, 1.45, 1); setattr(ring((x, -.212, .31), .10, .014, "Gold", (90, 0, 0)), "scale", (1, 1.45, 1))
    tube([(-.012, -.225, .20), (.005, -.23, .30), (-.006, -.225, .42)], [.034, .020, .032], "Bone"); [ball((x, -.215, .31), .045, "Ruby", (1, .5, 1.4)) for x in (-.26, .26)]
    [ball((-.36 + .12 * k, 0, .815), .028, "Gold") for k in range(7)]; [ball((-.32 + .16 * k, -.135, .645), .026, ("Ruby", "Pearl")[k % 2]) for k in range(5)]; box((0, 0, .94), (.035, .035, .22), "Gold", bevel=.008); box((0, 0, .97), (.14, .035, .035), "Gold", bevel=.008)
def chain(P, R, r, mat, n):
    """Links along a path, every other one on its edge."""
    d = [0.]
    for a, b in zip(P, P[1:]): d.append(d[-1] + math.dist(a, b))
    for k in range(n):
        s = d[-1] * (k + .5) / n; i = next(j for j in range(1, len(d)) if d[j] >= s); a, b = V(P[i - 1]), V(P[i]); q = a + (b - a) * ((s - d[i - 1]) / max(1e-6, d[i] - d[i - 1])); way = (b - a).normalized()
        side = way.cross(V((0, 0, 1))).normalized(); side = side if k % 2 else (side * .35 + V((0, 0, 1)) * .94).normalized(); L = d[-1] / n * .82
        tube([tuple(q + way * (L * cos(t)) + side * (R * sin(t))) for t in [2 * pi * j / 14 for j in range(14)]], r, mat, close=True)
@thing("Verger's chain", (56, 0))
def _():
    P = [(.50 * sin(t) * (1 - .30 * max(0, -cos(t))), .10 + .46 * cos(t), .05) for t in [2 * pi * k / 80 for k in range(81)]]; P = P[40:] + P[1:41]; chain(P, .046, .015, "Silver", 34)
    lathe([(0, -.03), (.13, -.03), (.15, -.01), (.15, .015), (.13, .035), (.11, .02), (0, .02)], "Silver", 64, at=(0, -.40, .05)); box((0, -.60, .05), (.075, .40, .05), "Silver", bevel=.014); box((0, -.56, .05), (.27, .075, .05), "Silver", bevel=.014); ball((0, -.40, .075), .058, "Ruby", (1, 1, .6)); [ball((x, y, .07), .028, "Ruby", (1, 1, .6)) for x, y in ((-.105, -.56), (.105, -.56), (0, -.77))]
    r = random.Random(4); [tube([(x, y, .06), (x + r.uniform(-.08, .08), y - .06, .085), (x + r.uniform(-.14, .14), y - .15, .05)], [.026, .018, .006], "Flesh") for x, y in ((.10, -.36), (-.10, -.44), (.02, -.55), (-.40, .20), (.36, -.06), (.44, .24))]; [ball((x, y, .07), .034, stuff("Ichor"), (1.2, 1, .6)) for x, y in ((-.41, .18), (.37, -.07), (.09, -.47))]
@thing("Lighterman's hook", (34, -28))
def _():
    lathe([(0, -.80), (.045, -.80), (.050, -.78), (.046, .12), (0, .12)], "Wood", 24, at=(-.02, 0, .10), turn=(0, 90, 0)); lathe([(.052, -.06), (.066, -.05), (.066, .10), (.050, .18), (.034, .24), (0, .24)], "Iron", 24, at=(0, 0, .10), turn=(0, 90, 0)); [lathe([(.050, z), (.058, z + .008), (.058, z + .03), (.050, z + .038)], "Iron", 24, at=(0, 0, .10), turn=(0, 90, 0)) for z in (-.78, -.40)]
    tube([(.20, 0, .10), (.36, 0, .10), (.52, .0, .10), (.66, .0, .10)], [.036, .034, .026, .003], "Iron"); tube([(.27, 0, .10), (.36, -.08, .10), (.42, -.22, .10), (.34, -.34, .10), (.20, -.33, .10), (.13, -.24, .10)], [.034, .036, .034, .030, .020, .003], "Iron")
    for k in range(9): ring((-.56 + .034 * k, 0, .10), .052, .017, "Rope", (0, 86, 0), 24)
    r = random.Random(6); [tube([(x, -.03, .14), (x + .04, -.07, .10), (x + r.uniform(-.06, .06), -.12 - r.uniform(0, .10), .05)], [.022, .016, .005], "Flesh") for x in (-.28, -.18, -.02, .10)]; [ball((x, y, .13), q, stuff("Ichor"), (1.3, 1, .7)) for x, y, q in ((.37, -.10, .040), (.41, -.24, .032), (-.10, -.02, .036))]
@thing("Turnkey's manacles", (44, 12))
def _():
    for x, a in ((-.36, 14), (.36, -20)):
        o = lathe([(.215, -.075), (.245, -.085), (.262, -.06), (.262, .06), (.245, .085), (.215, .075), (.215, -.075)], "Rust", 72, at=(x, -.10, .10), turn=(0, 0, a)); o.scale = (1, .86, 1); c, s = cos(math.radians(a - 90)), sin(math.radians(a - 90))
        box((x + .27 * c, -.10 + .24 * s, .10), (.16, .12, .17), "Iron", (0, 0, a), .02); lathe([(0, 0), (.026, 0), (.026, .008), (0, .008)], "Jet", 24, at=(x + .33 * c, -.10 + .30 * s - .006, .11), turn=(90, 0, a)); [ball((x + .262 * cos(math.radians(a + q)), -.10 + .226 * sin(math.radians(a + q)), .10), .024, "Steel") for q in (0, 180)]; ring((x, .14, .10), .045, .018, "Iron", (0, 0, 0), 24)
    chain([(-.36, .17, .06), (-.24, .34, .05), (0, .42, .05), (.24, .34, .05), (.36, .17, .06)], .054, .020, "Iron", 9)
    r = random.Random(8); [tube([(x, y, .17), (x + r.uniform(-.08, .08), y - .05, .20), (x + r.uniform(-.12, .12), y - .16, .10)], [.030, .020, .006], "Flesh") for x, y in ((-.50, -.02), (-.30, .10), (.24, .06), (.52, -.04))]; [ball((x, y, .185), .034, stuff("Ichor"), (1.2, 1, .6)) for x, y in ((-.55, -.10), (.26, .08))]
@thing("Surgeon's bonesaw", (30, -24))
def _():
    box((.18, .02, .06), (1.14, .20, .016), "Steel", bevel=.004); box((.14, .135, .06), (1.10, .045, .036), "Steel", bevel=.012); [box((-.36 + .0366 * k, -.088, .06), (.030, .030, .014), "Steel", (0, 0, 45)) for k in range(30)]
    tube([(-.40, .10, .06), (-.58, .16, .06), (-.76, .12, .06), (-.80, -.04, .06), (-.70, -.20, .06), (-.52, -.18, .06), (-.44, -.04, .06), (-.40, .10, .06)], [.050, .056, .050, .054, .058, .048, .046, .050], "Wood"); box((-.41, .02, .06), (.12, .20, .07), "Wood", bevel=.02); [ball((-.41, y, .098), .020, "Brass", (1, 1, .5)) for y in (-.04, .08)]
    r = random.Random(11); [tube([(x, .02, .07), (x + r.uniform(-.06, .06), -.06, .10), (x + r.uniform(-.10, .10), -.20, .05)], [.026, .018, .005], "Flesh") for x in (.02, .20, .31, .52)]; [ball((x, y, .085), q, stuff("Ichor"), (1.3, 1, .6)) for x, y, q in ((.10, .05, .042), (.25, .0, .034), (.60, .06, .030), (-.62, .17, .034))]
@thing("Coil of good rope", (34, 18))
def _():
    T, n = 5, 150; r = random.Random(2); w = [r.uniform(-.018, .018) for _ in range(T * 2)]
    for s in range(3): tube([((.36 + w[i // n] + .026 * cos(i * .42 + s * 2.094)) * cos(2 * pi * i / n), (.36 + w[i // n] + .026 * cos(i * .42 + s * 2.094)) * sin(2 * pi * i / n), .06 + .078 * i / n + .026 * sin(i * .42 + s * 2.094)) for i in range(T * n)], .028, "Rope")
    for a in (-1.35, 1.9):
        for k in range(5): c, d = cos(a + k * .13 - .26), sin(a + k * .13 - .26); tube([((.36 + .10 * cos(t)) * c, (.36 + .10 * cos(t)) * d, .235 + .25 * sin(t)) for t in [2 * pi * q / 16 for q in range(16)]], .026, "Rope", close=True)
@thing("Lantern glass", (12, 0))
def _(): lathe([(.20, 0), (.20, .08), (.23, .14), (.32, .30), (.33, .42), (.27, .60), (.19, .74), (.17, .92), (.18, 1.0), (.16, 1.0), (.15, .92), (.17, .74), (.25, .60), (.31, .42), (.30, .30), (.21, .14), (.18, .08), (.18, 0), (.20, 0)], "Glass", 96); lathe([(.215, -.03), (.225, -.02), (.225, .05), (.215, .06), (.205, .05), (.205, -.03)], "Brass")
@thing("Lathe tool", (30, -34))
def _():
    lathe([(0, -.52), (.055, -.52), (.085, -.48), (.090, -.40), (.065, -.26), (.080, -.12), (.070, -.03), (.05, 0), (0, 0)], "Wood", at=(-.05, 0, .1), turn=(0, 90, 0)); lathe([(.052, -.03), (.056, .07), (.035, .075), (0, .075)], "Brass", at=(-.05, 0, .1), turn=(0, 90, 0)); box((.28, 0, .1), (.56, .07, .045), "Steel", bevel=.006); add([(.55, -.035, .078), (.55, .035, .078), (.55, .035, .122), (.55, -.035, .122), (.70, -.035, .078), (.64, .035, .078)], [(0, 1, 2, 3), (3, 2, 5, 4), (0, 3, 4), (1, 5, 2), (0, 4, 5, 1)], "Steel", smooth=False)
@thing("Pressure gauge", (14, 18))
def _():
    t = dict(at=(0, 0, .56), turn=(90, 0, 0)); lathe([(0, -.10), (.36, -.10), (.40, -.06), (.41, .06), (.43, .07), (.43, .11), (.40, .125), (.375, .11), (.375, .08)], "Brass", 96, **t); n = 64; p = pic("gauge", gauge()); add([(0, 0, .082)] + [(.38 * cos(2 * pi * j / n), .38 * sin(2 * pi * j / n), .082) for j in range(n)], [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)], stuff("Paper", p), uvs=[[(.5, .5)] + [(.5 + .5 * cos(2 * pi * q / n), .5 + .5 * sin(2 * pi * q / n)) for q in (j, j + 1)] for j in range(n)], **t)
    lathe([(.055, 0), (.055, .04), (.085, .04), (.085, .11), (.055, .11), (.055, .20)], "Brass", 6); [lathe([(.062, z), (.068, z + .01), (.062, z + .02)], "Brass") for z in (-.06, -.035, -.01)]; lathe([(0, -.07), (.058, -.07), (.058, .02)], "Brass"); [ball((.405 * cos(k * pi / 3), -.11, .56 + .405 * sin(k * pi / 3)), .022, "Steel") for k in range(6)]
def scroll(p, w, h, roll, at=(0, 0, 0), turn=(0, 0, 0)):
    """Half unrolled, with a roll at the far end."""
    def bend(u, v):
        if v < .62: return (0, 0, .03 * (1 - v / .62) ** 3)
        s = (v - .62) * h * 3.4; a = s / roll; r = roll - .010 * a / 2; return (0, -(v - .62) * h + r * sin(a), roll - r * cos(a))
    sheet(w, h, p, at, turn, bend, 72)
@thing("Engine drawings", (40, 20))
def _():
    scroll(pic("blue", blueprint()), .92, 1.0, .085); q = pic("blue2", ImageEnhance.Brightness(blueprint()).enhance(.8)); o = lathe([(.075, -.50), (.075, .50)], stuff("Paper", q), at=(.06, .46, .08), turn=(0, 90, -8)); [lathe([(r, x), (r + .008, x)], "Paper", at=(.06, .46, .08), turn=(0, 90, -8)) for x in (.50,) for r in (.02, .035, .05, .065)]; ring((-.18, .49, .08), .082, .012, "Red", (0, 90, -8))
@thing("Surveyor's map", (46, -16))
def _(): sheet(1., .80, pic("survey", survey()), bend=lambda u, v: (0, 0, .055 * abs(((u * 4) % 2) - 1) + .035 * abs(((v * 2) % 2) - 1) + .10 * max(0, .16 - v) * 2), n=64, thick=.006)
@thing("Dead delver's tag", (52, 0))
def _():
    for (x, y, a), t in (((.10, .06, 14), [("DELVE & CO", 46, .28)]), ((-.04, -.10, -9), [("T. HOLT", 74, .36), ("No 1141", 62, .60), ("LOWGATE", 40, .80)])):
        i = Image.new("L", (512, 512), 170); d = ImageDraw.Draw(i); [d.text((256, q * 512), s, 40, font(k), "mm") for s, k, q in t]; d.ellipse((14, 14, 498, 498), outline=90, width=9); p = pic("tag" + t[0][0][:2], i.filter(ImageFilter.GaussianBlur(1.6))); z = .03 if x > 0 else .075; lathe([(0, -.02), (.30, -.02), (.312, -.01), (.312, .012), (.30, .02)], "Brass", 96, at=(x, y, z)); n = 64
        add([(0, 0, .0205)] + [(.302 * cos(2 * pi * j / n), .302 * sin(2 * pi * j / n), .0205) for j in range(n)], [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)], stuff("Brass", None, p), uvs=[[(.5, .5)] + [(.5 + .5 * cos(2 * pi * q / n), .5 + .5 * sin(2 * pi * q / n)) for q in (j, j + 1)] for j in range(n)], at=(x, y, z), turn=(0, 0, a)); b = math.radians(90 + a); lathe([(0, .0), (.030, .0)], "Jet", at=(x + .245 * cos(b), y + .245 * sin(b), z + .023))
    c = [(.06 + .0 * k, .14, .10) for k in range(1)]; P = [(.02 + .46 * sin(t) * (.35 + .65 * sin(t / 2)), .16 + .62 * sin(t / 2) ** 1.2 * (.75 + .25 * cos(t)), .10 - .06 * sin(t / 2)) for t in [2 * pi * k / 46 for k in range(47)]]; [ball(p, .017, "Steel", sub=2) for p in P]
@thing("Red-veined ichor", (12, 16))
def _():
    drink([(.05, .06), (.27, .10), (.30, .30), (.30, .56), (.24, .70), (.12, .76)], stuff("Ichor")); p = [(0, .03), (.27, .04), (.335, .10), (.335, .58), (.27, .73), (.13, .81), (.13, .90)]; flask(p, "Glass", .018)
    lathe([(.0, -.02), (.36, -.02), (.37, .0), (.37, .08), (.345, .09)], "Iron"); lathe([(.14, .80), (.19, .80), (.20, .82), (.20, .92), (.12, .96), (.07, .98), (0, .98)], "Iron"); [tube([(.352 * cos(a), .352 * sin(a), .06), (.36 * cos(a), .36 * sin(a), .30), (.355 * cos(a), .355 * sin(a), .60), (.27 * cos(a), .27 * sin(a), .78), (.18 * cos(a), .18 * sin(a), .85)], .018, "Iron") for a in [k * pi / 3 - .55 for k in range(6)]]; ring((0, 0, .36), .357, .015, "Iron"); ring((0, 0, 1.02), .07, .014, "Iron", (90, 0, 20))
@thing("Cutting of the growth", (16, 10))
def _():
    r = random.Random(9); ball((0, 0, .30), .30, "Flesh", (1.1, .9, .9), .42, 1.7, 5)
    def limb(p, d, l, w, k):
        q = [V(p)]
        for i in range(6): d = (d + V((r.uniform(-.5, .5), r.uniform(-.4, .4), r.uniform(-.25, .45)))).normalized(); q.append(q[-1] + d * l / 6)
        tube(q, [w * (1 - .13 * i) for i in range(7)], "Flesh"); ball(tuple(q[-1]), w * .55, "Flesh", lumps=.3)
        if k: [limb(q[j], (d + V((r.uniform(-1, 1), r.uniform(-.6, .6), r.uniform(-.2, .8)))).normalized(), l * .6, w * .6, k - 1) for j in (3, 5)]
    [limb((.20 * cos(a), .14 * sin(a), .38), V((cos(a) * .9, sin(a) * .5, .75)), .52, .062, 1) for a in (-2.7, -1.7, -.5, .4, 1.5, 2.5)]; [ball((.26 * cos(a) * 1.05, -.22 + .05 * sin(a * 3), .26 + .16 * sin(a)), .05 + .02 * (k % 3), stuff("Ichor")) for k, a in enumerate((-2.6, -1.7, -.6, .2, 1.4, 2.4))]; box((.02, 0, .03), (.34, .30, .12), "Bone", (0, 6, 12), .05)
@thing("Sealed strongbox", (24, 30))
def _():
    box((0, 0, .27), (.96, .60, .52), "Iron", bevel=.02); box((0, 0, .575), (1.0, .64, .09), "Iron", bevel=.02); [box((x, 0, .32), (.09, .67, .62), "Rust", bevel=.012) for x in (-.32, .32)]; [ball((x, -.337, z), .020, "Steel", (1, .5, 1)) for x in (-.32, .32) for z in (.08, .24, .40, .55)]; [ball((x, y, .632), .020, "Steel", (1, 1, .5)) for x in (-.32, .32) for y in (-.24, -.08, .08, .24)]
    box((0, -.325, .42), (.24, .05, .26), "Brass", bevel=.012); ball((0, -.352, .45), .028, "Jet", (1, .3, 1)); box((0, -.352, .41), (.018, .01, .06), "Jet", bevel=.002); [tube([(k * .52, -.05, .40), (k * .60, -.09, .38), (k * .60, .09, .38), (k * .52, .05, .40)], .022, "Iron") for k in (-1, 1)]
    for x, z in ((-.13, .57), (.13, .57)): lathe([(0, 0), (.075, 0), (.08, .012), (.06, .024), (0, .02)], "Seal", at=(x, -.325, z), turn=(90, 0, 0)); tube([(-.40, -.335, .555), (0, -.34, .55), (.40, -.335, .555)], .012, "Red")
@thing("Bar of gold", (30, 28))
def _():
    i = Image.new("L", (640, 256), 190); d = ImageDraw.Draw(i); d.text((320, 80), "BANK OF LOWGATE", 60, font(48), "mm"); d.text((320, 160), "999  OZ 400", 60, font(56), "mm"); d.rectangle((16, 16, 624, 240), outline=90, width=6); p = pic("ingot", i.filter(ImageFilter.GaussianBlur(2)))
    box((0, 0, .15), (1.06, .50, .30), "Gold", bevel=.035, taper=.78); add([(-.36, -.135, .302), (.36, -.135, .302), (.36, .135, .302), (-.36, .135, .302)], [(0, 1, 2, 3)], stuff("Gold", None, p), uvs=[[(0, 0), (1, 0), (1, 1), (0, 1)]])
@thing("Uncut diamond", (16, 20))
def _():
    r = random.Random(5); b = bmesh.new(); [b.verts.new((V((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized() * r.uniform(.36, .44) + V((0, 0, .42)))) for _ in range(17)]; bmesh.ops.convex_hull(b, input=b.verts); b.verts.ensure_lookup_table(); b.verts.index_update(); v = [tuple(q.co) for q in b.verts]; f = [[q.index for q in w.verts] for w in b.faces]; b.free(); add(v, f, "Diamond", smooth=False, bevel=.006)
@thing("Bearer bonds", (46, 18))
def _():
    p = pic("bond", bond()); r = random.Random(3); [sheet(1., .66, p, (r.uniform(-.03, .03), r.uniform(-.02, .02), .016 * k), (0, 0, r.uniform(-5, 5)), lambda u, v, k=k: (0, 0, .05 * (max(0, u - .72)) * k / 6), thick=.012) for k in range(9)]; box((-.20, 0, .10), (.10, .685, .17), "Red", (0, 0, 0), .008)
@thing("Brown suitcase", (20, 28))
def _(): case("Leather")
def case(m):
    box((0, 0, .34), (1.0, .32, .66), m, bevel=.05); box((0, -.0, .34), (1.012, .02, .672), "Black", bevel=.004); [box((x, 0, .34), (.07, .34, .68), "Wood", bevel=.012) for x in (-.28, .28)]; [box((x * .47, y * .15, z), (.12, .06, .12), "Brass", bevel=.02) for x in (-1, 1) for y in (-1, 1) for z in (.06, .62)]
    tube([(-.13, 0, .67), (-.12, 0, .76), (0, 0, .79), (.12, 0, .76), (.13, 0, .67)], .028, m); [box((x, -.172, .50), (.08, .02, .10), "Brass", bevel=.006) for x in (-.28, .28)]; sheet(.24, .16, pic("tie", label([("NELL P.", 90, .36), ("Lowgate", 60, .72)], 480, 300)), (.0, -.175, .26), (90, 0, 0))
@thing("Assay scales", (12, 20))
def _():
    box((0, 0, .04), (.70, .34, .08), "Wood", bevel=.02); lathe([(.10, .08), (.09, .11), (.035, .15), (.028, .40), (.045, .44), (.026, .48), (.024, .86), (.05, .89), (.03, .94), (0, .97)], "Brass"); tube([(-.42, 0, .80), (-.2, 0, .86), (0, 0, .85), (.2, 0, .84), (.42, 0, .78)], [.012, .020, .030, .020, .012], "Brass"); tube([(0, -.03, .85), (0, -.035, .60)], [.012, .004], "Steel")
    for x, z in ((-.42, .36), (.42, .32)): lathe([(0, -.05), (.10, -.035), (.17, 0), (.18, .012), (.165, .010), (.095, -.022), (0, -.036)], "Brass", at=(x, 0, z)); [tube([(x, 0, z + .44), (x + .17 * cos(a), .17 * sin(a), z + .01)], .005, "Brass", smooth=False) for a in (-1.57, .52, 2.62)]
    [lathe([(0, 0), (.05, 0), (.05, .08), (.02, .10), (.028, .13), (0, .14)], "Brass", at=(-.42 + q, .02, .325), size=1 - 2 * abs(q)) for q in (-.05, .06)]; ball((.42, 0, .32), .07, stuff("Ichor"), lumps=.4)
def barrel(m="Wood"):
    P = [(0, .03), (.27, .03), (.285, 0)] + [(.285 + .075 * sin(pi * k / 12), .80 * k / 12) for k in range(13)] + [(.27, .77), (0, .77)]; lathe(P, m, 64); R = lambda z: .287 + .075 * sin(pi * z / .8); [lathe([(R(z), z), (R(z) + .012, z + .005), (R(z + .06) + .012, z + .055), (R(z + .06), z + .06)], "Iron") for z in (.03, .20, .54, .71)]
    [tube([((R(z) - .002) * cos(a), (R(z) - .002) * sin(a), z) for z in (0, .2, .4, .6, .8)], .0045, "Black") for a in [k * pi / 11 for k in range(22)]]
@thing("Cask of the good stuff", (16, 0))
def _(): barrel(); [setattr(o, "matrix_world", __import__("mathutils").Matrix.Translation((0, 0, .36)) @ __import__("mathutils").Euler((math.radians(76), 0, math.radians(38))).to_matrix().to_4x4() @ __import__("mathutils").Matrix.Translation((0, 0, -.4)) @ o.matrix_world) for o in list(bpy.context.scene.collection.objects)]; [box((x, y, .02), (.10, .74, .09), "Wood", (0, 0, 38), .015) for x, y in ((-.16, .05), (.18, -.06))]
def lamp(metal, glow="Glow"):
    lathe([(0, 0), (.25, 0), (.27, .02), (.27, .13), (.22, .17), (.18, .18)], metal); drink([(.07, .20), (.13, .26), (.15, .38), (.12, .50), (.06, .56)], stuff(glow)); lathe([(.17, .18), (.21, .30), (.21, .46), (.16, .60), (.15, .60), (.20, .46), (.20, .30), (.16, .18)], "Glass"); lathe([(.17, .60), (.20, .61), (.20, .66), (.14, .70), (.12, .78), (.15, .80), (.10, .86), (0, .88)], metal)
    [tube([(.245 * cos(a), .245 * sin(a), .15), (.25 * cos(a), .25 * sin(a), .40), (.19 * cos(a), .19 * sin(a), .64)], .013, metal) for a in [k * pi / 2 + .5 for k in range(4)]]; ring((0, 0, .38), .25, .011, metal); tube([(-.20, 0, .63), (-.27, 0, .85), (-.14, 0, 1.04), (.14, 0, 1.04), (.27, 0, .85), (.20, 0, .63)], .015, metal)
@thing("Survey lamp", (12, 16))
def _(): lamp("Iron")
@thing("First runner's lamp", (12, 16))
def _(): lamp("Brass")
@thing("Sanctus bell", (14, 10))
def _(): lathe([(.36, 0), (.37, .02), (.33, .10), (.25, .22), (.215, .38), (.17, .47), (.06, .51), (0, .51)], "Brass", 96); lathe([(.35, 0), (.22, .2), (0, .3)], "Black"); [ring((0, 0, z), r, .010, "Brass") for z, r in ((.13, .312), (.36, .222), (.055, .355))]; ball((.03, -.05, .0), .07, "Iron"); lathe([(.05, .50), (.045, .54), (.07, .57), (.05, .61), (.055, .72), (.075, .86), (.06, .93), (0, .95)], "Wood")
@thing("Company pay chest", (22, 30))
def _():
    box((0, 0, .24), (1.0, .56, .46), "Wood", bevel=.015); n = 14; P = [(-.29 * cos(pi * k / n), .47 + .20 * sin(pi * k / n)) for k in range(n + 1)]; add([(x, y, z) for x in (-.5, .5) for y, z in P], [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)] + [tuple(range(n + 1)), tuple(range(2 * n + 1, n, -1)), (0, n + 1, 2 * n + 1, n)], "Wood", smooth=False, bevel=.01)
    for x in (-.36, 0, .36): tube([(x, y * 1.02, z + .004) for y, z in P], .001, "Iron"); add([(x + d, y * 1.035, .47 + (z - .47) * 1.04) for d in (-.045, .045) for y, z in P], [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], "Iron"); box((x, -.285, .24), (.09, .02, .47), "Iron", bevel=.005); [ball((x, -.298, z), .017, "Brass", (1, .5, 1)) for z in (.06, .20, .34)]
    box((0, -.305, .44), (.17, .04, .20), "Brass", bevel=.01); ball((0, -.328, .46), .022, "Jet", (1, .3, 1)); box((0, -.326, .425), (.015, .008, .05), "Jet", bevel=.002); sheet(.30, .11, pic("co", label([("COMPANY", 84, .5)], 480, 176, (150, 124, 78), frame=False)), (.18, -.292, .12), (90, 0, 0))
def key(m="Iron"): ring((-.36, 0, 0), .15, .036, m); tube([(-.21, 0, 0), (.46, 0, 0)], .036, m, smooth=False); [ring((x, 0, 0), .040, .016, m, (0, 90, 0)) for x in (-.18, -.13, .20)]; cut([(.26, -.03), (.26, -.24), (.31, -.24), (.31, -.16), (.345, -.16), (.345, -.24), (.42, -.24), (.42, -.03)], .035, m, bevel=.006)
@thing("Bell ringer's key", (4, 20))
def _():
    key("Rust"); tube([(-.42, -.02, .13), (-.56, -.06, .18), (-.70, -.02, .02), (-.62, .02, -.22), (-.42, .0, -.32), (-.30, -.04, -.20), (-.36, -.05, -.11)], .016, "Leather"); sheet(.30, .18, pic("ktag", label([("BELL TOWER", 60, .5)], 480, 288)), (-.42, -.05, -.42), (90, 8, 0), thick=.012)
@thing("Hale's whistle", (26, 24))
def _():
    lathe([(0, -.34), (.085, -.34), (.095, -.32), (.095, -.02), (.080, 0), (.080, .10), (.095, .12), (.095, .16), (.07, .18), (0, .18)], "Silver", at=(.12, 0, .1), turn=(0, 90, 0)); box((-.30, 0, .10), (.20, .15, .10), "Silver", bevel=.03); box((-.10, 0, .185), (.07, .13, .05), "Jet", bevel=.004); ring((.33, 0, .1), .05, .013, "Silver", (0, 90, 60))
    [ring((.38 + .042 * k * cos(k * .16), -.042 * k * sin(k * .16) * 1.1, .07 - .003 * k), .032, .010, "Silver", (90 * (k % 2), 0, -12 * k)) for k in range(15)]
@thing("Ichor sample", (14, 14))
def _():
    for x, a, h in ((-.17, -7, .62), (.02, 0, .70), (.21, 6, .56)): m = [flask([(0, 0), (.055, .01), (.080, .05), (.080, h), (.095, h + .01), (.095, h + .04)], "Glass", .014), drink([(.03, .025), (.060, .06), (.060, h * .66)], stuff("Ichor")), cork(h, .066)]
    o = list(bpy.context.scene.collection.objects); per = len(o) // 3; from mathutils import Matrix, Euler
    for k, (x, a) in enumerate(((-.19, -6), (0, 0), (.19, 6))): [setattr(q, "matrix_world", Matrix.Translation((x, 0, .04)) @ Euler((0, math.radians(a), 0)).to_matrix().to_4x4() @ q.matrix_world) for q in o[k * per:(k + 1) * per]]
    box((0, 0, .06), (.66, .26, .12), "Wood", bevel=.015); box((0, 0, .34), (.68, .24, .05), "Wood", bevel=.012); [box((x, 0, .20), (.05, .24, .32), "Wood", bevel=.01) for x in (-.33, .33)]
@thing("Governor's cipher", (46, -14))
def _():
    r = random.Random(2); [sheet(.70, .94, pic("cip%d" % k, written(40 + k, figures=True)), (.06 * k - .06, .02 * k, .02 + .03 * k), (0, 0, -10 + 11 * k), lambda u, v: (0, 0, .05 * abs(((v * 3) % 2) - 1)), n=36) for k in range(3)]; lathe([(0, 0), (.085, 0), (.09, .012), (.07, .03), (.05, .026), (0, .024)], "Seal", at=(.22, -.30, .135))
@thing("Fitter's tools", (40, 24))
def _():
    sheet(1.1, .62, pic("roll", aged(500, 300, (92, 84, 58), 3)), (0, 0, .01), bend=lambda u, v: (0, 0, .015 * sin(u * 22) + .02), n=48, thick=.02, mat="Canvas"); lathe([(0, -.32), (.10, -.32), (.10, .32), (0, .32)], "Canvas", at=(-.56, 0, .10), turn=(90, 0, 0)); [ring((-.56, -.325, .10), r, .010, "Canvas", (90, 0, 0)) for r in (.03, .06, .09)]
    for k in range(5):
        x, s = -.34 + .19 * k, .74 + .09 * k; z = .075; box((x, 0, z), (.052 * s, .50 * s, .032), "Steel", bevel=.008)
        for e in (-1, 1): q = .055 * s * (1.25 if e > 0 else 1); y = e * .27 * s; tube([(x + q * cos(t), y + q * sin(t) * 1.05, z) for t in [(pi / 2 * e) + .55 + (2 * pi - 1.1) * j / 14 for j in range(15)]], .024 * s, "Steel")
    box((.05, -.10, .10), (1.02, .09, .012), "Leather", bevel=.004)
@thing("Betting satchel", (18, 24))
def _():
    box((0, 0, .32), (.84, .24, .58), "Leather", bevel=.05); box((0, -.135, .42), (.86, .03, .40), "Leather", bevel=.014); [box((x, -.158, .34), (.07, .02, .42), "Black", bevel=.006) for x in (-.24, .24)]; [box((x, -.172, .24), (.10, .02, .08), "Brass", bevel=.012) for x in (-.24, .24)]; r = random.Random(8)
    for k in range(9): sheet(.20, .28, pic("slip%d" % k, label([("2 to 1", 60, .3), ("WIN", 50, .6)], 300, 420, ((206, 186, 140), (178, 120, 96), (150, 166, 150))[k % 3], seed=k)), (-.34 + .085 * k, r.uniform(-.06, .06), .66 + r.uniform(-.02, .05)), (90 + r.uniform(-10, 10), r.uniform(-24, 24), r.uniform(-12, 12)))
    tube([(-.41, 0, .52), (-.50, .03, .80), (-.22, .06, 1.02), (.22, .06, 1.02), (.50, .03, .80), (.41, 0, .52)], .024, "Leather")
def pack(s, extra):
    ball((0, 0, .44 * s), 1., "Canvas", (.36 * s, .24, .44 * s), .05, 1.8, 5, shape=lambda q: tuple(math.copysign(abs(c) ** .62, c) for c in q)); ball((0, -.03, .74 * s), 1., "Leather", (.375 * s, .27, .17 * s), .03, 2, 5, shape=lambda q: tuple(math.copysign(abs(c) ** .6, c) for c in q)); [box((x * s, -.285, .52 * s), (.05, .02, .42 * s), "Leather", bevel=.006) for x in (-.17, .17)]; [box((x * s, -.298, .46 * s), (.08, .02, .07), "Brass", bevel=.012) for x in (-.17, .17)]
    ball((0, -.22, .22 * s), 1., "Canvas", (.24 * s, .10, .15 * s), .04, 2, 4, shape=lambda q: tuple(math.copysign(abs(c) ** .6, c) for c in q)); tube([(-.08, .05, .90 * s), (0, .05, .97 * s), (.08, .05, .90 * s)], .018, "Leather")
    if extra: lathe([(0, -.40 * s), (.11, -.40 * s), (.11, .40 * s), (0, .40 * s)], "Red", at=(0, 0, .98 * s), turn=(0, 90, 0)); [ring((x, 0, .98 * s), .115, .016, "Leather", (0, 90, 0)) for x in (-.17, .17)]; [(ball((x * .40 * s, -.02, .28 * s), 1., "Canvas", (.09, .15, .17 * s), .04, 2, 4)) for x in (-1, 1)]
@thing("Bigger pack", (12, 22))
def _(): pack(1., False)
@thing("Biggest pack", (12, 22))
def _(): pack(1., True)


def held(name):
    """One with a model of its own in Art/Held, lying on its side."""
    import weapons_found as WF
    o = bpy.data.objects.new(name, {**WF.MELEE, **WF.PICTURE}[HELD[name]]()); bpy.context.scene.collection.objects.link(o)
    for m in o.data.materials:                                         # flat steel only mirrors the dark round it, so it is painted as grey here
        b = next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"); [m.node_tree.links.remove(k) for k in list(b.inputs["Metallic"].links)]; b.inputs["Metallic"].default_value = .25


@thing("Parasite", (24, 38))
def _():
    """Flick's model, from the files the game uses."""
    standing()


def standing():
    """The parasite on its feet, with its pictures on."""
    had = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=HERE + "/Models/SK_Parasite.fbx"); new = [o for o in bpy.data.objects if o not in had]
    m = bpy.data.materials.new("Parasite"); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    pic = lambda k: node(t, "TexImage", image=bpy.data.images.load(f"{HERE}/Models/T_Parasite_{k}.png"))
    c, r, g, n = (pic(k) for k in "BRGN"); [setattr(q.image.colorspace_settings, "name", "Non-Color") for q in (r, n)]
    rm, split, flip, join, bump = node(t, "SeparateColor"), node(t, "SeparateColor"), node(t, "Math", operation="SUBTRACT"), node(t, "CombineColor"), node(t, "NormalMap"); flip.inputs[0].default_value = 1.   # Unreal's green points the other way
    for a, z in ((n.outputs[0], split.inputs[0]), (split.outputs[0], join.inputs[0]), (split.outputs[1], flip.inputs[1]), (flip.outputs[0], join.inputs[1]), (split.outputs[2], join.inputs[2]), (join.outputs[0], bump.inputs["Color"]), (bump.outputs[0], b.inputs["Normal"]),
                 (c.outputs[0], b.inputs["Base Color"]), (r.outputs[0], rm.inputs[0]), (rm.outputs[0], b.inputs["Roughness"]), (rm.outputs[1], b.inputs["Metallic"]), (g.outputs[0], b.inputs["Emission Color"])): t.links.new(a, z)
    b.inputs["Emission Strength"].default_value = 3.
    for o in new:
        if o.type == "MESH": o.data.materials.clear(); o.data.materials.append(m)
    return new


def grime(i):
    """The mottling the painted pictures have, laid over a rendered one so they belong together."""
    r = random.Random(i.width * 7 + i.height); m = Image.new("L", i.size, 128)
    for cell, much in ((38, .17), (11, .20), (4, .24)):
        t = Image.new("L", (i.width // cell + 2, i.height // cell + 2)); t.putdata([max(0, min(255, int(r.gauss(128, 62)))) for _ in range(t.width * t.height)]); m = Image.blend(m, ImageChops.overlay(m, t.resize(i.size, Image.BICUBIC)), much * 2)
    a = i.getchannel("A"); q = Image.merge("RGB", [ImageChops.overlay(c, m.point(lambda v: int(118 + (v - 128) * .75))) for c in i.convert("RGB").split()]); q.putalpha(a); return q


def finish(i, name, tilt=0):
    """Cut to its edges, brought to one brightness, and set in the middle of its square."""
    i = i.convert("RGBA"); i = i.rotate(tilt, Image.BICUBIC, expand=True) if tilt else i; i = i.crop(i.getchannel("A").point(lambda v: 255 if v > 12 else 0).getbbox()); a = i.getchannel("A"); g = i.convert("L"); h = g.histogram(a); mean = sum(x * n for x, n in enumerate(h)) / max(1, sum(h))
    if name not in PAINTED or name in ("Clean bandage",): i = ImageEnhance.Contrast(ImageEnhance.Brightness(i.convert("RGB")).enhance(max(.85, min(1.9, 92 / max(1., mean))))).enhance(1.08); i = ImageEnhance.Color(i).enhance(.80); i.putalpha(a)
    elif mean < 88: i = ImageEnhance.Brightness(i.convert("RGB")).enhance(min(1.6, 88 / max(1., mean))); i.putalpha(a)
    if name not in PAINTED and name not in GUNS and name not in CLEAN: i = grime(i)
    k = (SIDE - 16) / max(i.size); i = i.resize((max(1, round(i.width * k)), max(1, round(i.height * k))), Image.LANCZOS); o = Image.new("RGBA", (SIDE, SIDE), (0, 0, 0, 0)); o.paste(i, ((SIDE - i.width) // 2, (SIDE - i.height) // 2)); o.save(path(name))


def render(names):
    models(); from mathutils import Euler, Matrix
    for name in names:
        bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; f, (up, round_) = D.get(name) or (lambda: held(name), (42, 28) if name == "Bear trap" else (14, 0))
        try: f()
        except Exception as why: print("FAILED", name, repr(why), "line", why.__traceback__.tb_next.tb_lineno, flush=True); continue
        bpy.context.view_layer.update()
        sc.render.engine = "CYCLES"; c = sc.cycles; c.samples = 14 if DRAFT else 72; c.use_denoising = True; c.max_bounces = 10; c.transmission_bounces = 8; c.device = "CPU"; sc.render.resolution_x = sc.render.resolution_y = 256 if DRAFT else 448; sc.render.film_transparent = True; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
        w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; t = w.node_tree; bg = next(n for n in t.nodes if n.type == "BACKGROUND"); g, r = node(t, "TexCoord"), node(t, "ValToRGB"); s = node(t, "SeparateXYZ"); t.links.new(g.outputs["Generated"], s.inputs[0]); t.links.new(s.outputs[2], r.inputs[0]); r.color_ramp.elements[0].color = (.012, .009, .008, 1); r.color_ramp.elements[1].color = (.34, .29, .24, 1); r.color_ramp.elements[0].position = .35; t.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 5. if name == "Uncut diamond" else 2.2 if name == "Lantern glass" else .9
        R = Euler((math.radians(90 - up), 0, math.radians(round_))).to_matrix(); dep = bpy.context.evaluated_depsgraph_get(); lo, hi = V((9,) * 3), V((-9,) * 3)
        for o in sc.objects:
            if o.type not in ("MESH", "CURVE"): continue
            e = o.evaluated_get(dep); m = e.to_mesh()
            for q in m.vertices: p = R.transposed() @ (o.matrix_world @ q.co); lo = V(map(min, lo, p)); hi = V(map(max, hi, p))
            e.to_mesh_clear()
        mid = (lo + hi) / 2; far = max(hi - lo); cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = max(hi.x - lo.x, hi.y - lo.y) * 1.06; o = bpy.data.objects.new("c", cam); sc.collection.objects.link(o); o.rotation_euler = R.to_euler(); o.location = R @ (mid + V((0, 0, 6))); sc.camera = o
        for (x, y, z), col, e, size in (((-1.5, 1.9, 2.2), (1, .83, .64), 125, 1.1), ((2.1, .3, 1.2), (.74, .84, 1), 34, 1.6), ((.9, 1.5, -2.2), (1, .74, .48), 110, .7)):   # warm from above on the left, cold from the right, and one behind to pick out its edge
            l = bpy.data.lights.new("l", "AREA"); l.energy = e * far * far; l.color = col; l.size = size * far; q = bpy.data.objects.new("l", l); sc.collection.objects.link(q); q.location = R @ (mid + V((x, y, z)) * far); q.rotation_euler = (R @ (V((x, y, z)))).to_track_quat("Z", "Y").to_euler()
        os.makedirs(TMP, exist_ok=True); sc.render.image_settings.media_type = "IMAGE"; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"; sc.render.filepath = TMP + "out_" + slug(name) + ".png"; bpy.ops.render.render(write_still=True); finish(Image.open(sc.render.filepath), name, 45 if name in HELD and name != "Bear trap" else 0); print(name, flush=True)


def main(names):
    os.makedirs(OUT, exist_ok=True); every = [*D, *PAINTED, *GUNS] + [n for n, f in HELD.items() if os.path.exists(f"{HERE}/Held/SM_{'Trap_Open' if f == 'Trap' else f}.fbx")]; names = names or every
    for n in names:
        if n in PAINTED:
            i = Image.open(f"{HERE}/UI/{PAINTED[n]}.png").convert("RGBA")
            if n == "Clean bandage":                                   # the painted one has been used: this is the same without the blood
                import cv2, numpy as np
                q = np.asarray(i).copy(); f = q[..., :3].astype(np.float32); solid = q[..., 3:] > 128; red = ((f[..., 0] - f[..., 1] > .36 * f[..., 0]) & solid[..., 0]).astype(np.uint8); red = cv2.dilate(cv2.morphologyEx(red, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), np.ones((9, 9), np.uint8))
                lum = f.max(-1); rel = np.clip((lum + 30) / (cv2.GaussianBlur(lum, (0, 0), 7) + 30), .70, 1.35)[..., None]; clean = solid[..., 0] & (red == 0); cloth = np.median(f[clean], 0); soft = cv2.GaussianBlur(red.astype(np.float32), (0, 0), 4)[..., None]; q[..., :3] = (f * (1 - soft) + cloth * rel * soft).clip(0, 255); i = Image.fromarray(q, "RGBA")
            finish(i, n, 45 if n == "Knife" else 0)
        elif n in GUNS: finish(Image.open(f"{HERE}/Hud/T_Hud_Gun_{GUNS[n]}.png"), n, 45)
    render([n for n in names if n in D or n in HELD])


if __name__ == "__main__": main([a for a in sys.argv[1:] if a != "--draft"])
