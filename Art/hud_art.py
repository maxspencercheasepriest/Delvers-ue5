"""Draws the HUD pictures from the painted UI sheet (Art/UI) in the style of the concept screen.  python3 Art/hud_art.py
overlay() lays them over a preview using the same layout as the game."""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "Content", "Python"))
import hud_layout as HL
S = 1440; OUT = HERE + "/Hud/"; SS = 3
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-"
BONE, DIM, GOLD, RED = (226, 214, 190), (150, 138, 116), (214, 162, 74), (150, 26, 22)
F = lambda s, w="Regular": ImageFont.truetype(f"{FONT}{w}.ttf", int(s * SS))
if "--fonts" in sys.argv: FONT = sys.argv[sys.argv.index("--fonts") + 1] + "/CrimsonText-"
SIZE = {c[1]: c[4] for c in HL.CARDS}

class Sheet:
    """Draws oversize then shrinks, so lines stay smooth. Coordinates are final pixels."""
    def __init__(s, w, h): s.w, s.h = w, h; s.im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def line(s, p, c, w=1.5): s.d.line([(x * SS, y * SS) for x, y in p], c, int(w * SS), "curve")
    def poly(s, p, fill=None, line=None, w=1.5):
        if fill: t = Image.new("RGBA", s.im.size, (0, 0, 0, 0)); ImageDraw.Draw(t).polygon([(x * SS, y * SS) for x, y in p], fill); s.im.alpha_composite(t)
        if line: s.line(list(p) + [p[0], p[1]], line, w)
    def text(s, x, y, t, f, c, anchor="lm", track=0):
        if not track: s.d.text((x * SS, y * SS), t, c, f, anchor); return
        W = sum(f.getlength(k) for k in t) + track * SS * (len(t) - 1); x = x * SS - (W if anchor[0] == "r" else W / 2 if anchor[0] == "m" else 0)
        for k in t: s.d.text((x, y * SS), k, c, f, "l" + anchor[1]); x += f.getlength(k) + track * SS
    def art(s, name, box, tint=None, bright=1.):
        i = Image.open(f"{HERE}/UI/{name}.png").convert("RGBA"); x0, y0, x1, y1 = [int(v * SS) for v in box]; k = min((x1 - x0) / i.width, (y1 - y0) / i.height); i = i.resize((int(i.width * k), int(i.height * k)), Image.LANCZOS)
        if bright != 1: a = i.getchannel("A"); i = ImageEnhance.Brightness(i.convert("RGB")).enhance(bright); i.putalpha(a)
        s.im.alpha_composite(i, (x0 + (x1 - x0 - i.width) // 2, y0 + (y1 - y0 - i.height) // 2))
    def save(s, name, shadow=True):
        if shadow:
            a = s.im.getchannel("A").filter(ImageFilter.GaussianBlur(3 * SS)).point(lambda v: int(v * .75)); b = Image.new("RGBA", s.im.size, (0, 0, 0, 0)); b.putalpha(a); b.alpha_composite(s.im); s.im = b
        i = s.im.resize((s.w, s.h), Image.LANCZOS); clear = Image.new("RGBA", i.size, (0, 0, 0, 0)); i.save(f"{OUT}T_Hud_{name}.png")
def sheet(name): w, h = SIZE[name]; return Sheet(round(w * S), round(h * S))
def notched(x0, y0, x1, y1, n): return [(x0 + n, y0), (x1 - n, y0), (x1, y0 + n), (x1, y1 - n), (x1 - n, y1), (x0 + n, y1), (x0, y1 - n), (x0, y0 + n)]
def dagger(x0, x1, y, h, t): return [(x0, y - h), (x1 - t, y - h), (x1, y), (x1 - t, y + h), (x0, y + h)]

def places():
    w, h = SIZE["Places"]; w, h = round(w * S), round(h * S); s = Sheet(w, h * len(HL.PLACES)); [(s.text(w - 10, h * i + h / 2, p.upper(), F(30, "SemiBold"), BONE, "rm", 3)) for i, p in enumerate(HL.PLACES)]; s.save("Places")
def draw():
    os.makedirs(OUT, exist_ok=True)
    s = sheet("Vitals"); w, h = s.w, s.h; cx, cy, rx, ry = 92, h / 2, 79, 79                                                       # heart in an oval frame, bar to its right
    oval = lambda a: [(cx + rx * a * math.cos(t * math.pi / 60), cy + ry * a * math.sin(t * math.pi / 60)) for t in range(121)]
    s.poly(oval(1.), (8, 7, 7, 205)); s.line(oval(1.), DIM, 3); s.line(oval(.91), (90, 78, 58), 1.2)
    for t in range(12): a = t * math.pi / 6; k = 1.07 if t % 3 else 1.16; s.line([(cx + rx * 1.02 * math.cos(a), cy + ry * 1.02 * math.sin(a)), (cx + rx * k * math.cos(a), cy + ry * k * math.sin(a))], DIM, 3)
    s.art("Heart", (cx - 58, cy - 64, cx + 58, cy + 64), bright=1.15)
    bw, bh = SIZE["Blood"]; bx = (.302 - .262) * S + w / 2 - bw * S / 2; by = h / 2 - (.101 - .098) * S; s.poly(dagger(bx - 8, bx + bw * S + 20, by, bh * S / 2 + 7, 22), (10, 8, 8, 215), DIM, 2); s.save("Vitals")
    s = sheet("Blood"); n = 40; pts = dagger(0, s.w, s.h / 2, s.h / 2, 14)
    for i in range(s.h): t = i / s.h; k = 1.25 - .75 * abs(t - .32) * 1.5; s.d.rectangle((0, i * SS, s.w * SS, (i + 1) * SS), tuple(int(min(255, v * k)) for v in RED) + (255,))
    m = Image.new("L", s.im.size, 0); ImageDraw.Draw(m).polygon([(x * SS, y * SS) for x, y in pts], 255); s.im.putalpha(m); s.save("Blood", False)
    s = sheet("AmmoPanel"); w, h = s.w, s.h; q = notched(8, 8, w - 8, h - 8, 14); s.poly(q, (9, 8, 8, 200), DIM, 2.4); s.line([(24, h - 47), (w - 24, h - 47)], (92, 80, 60), 1.2)
    for x, y, a, b in ((8, 8, 1, 1), (w - 8, 8, -1, 1), (8, h - 8, 1, -1), (w - 8, h - 8, -1, -1)): s.line([(x + a * 34, y + b * 5), (x + a * 5, y + b * 34)], GOLD, 1.4)
    s.art("Ammo", (22, 26, 96, h - 58), bright=1.25); lx = (-.200 + .182 + .155) * S + 22; s.line([(lx + 2, h * .66 - 8), (lx + 14, h * .66 - 44)], DIM, 2.4); s.save("AmmoPanel")
    gun_names(); scope(); struck()
    f = F(74, "SemiBold"); cw, ch = 48, 78; s = Sheet(cw * 10, ch); [s.text(cw * i + cw / 2, ch * .74, str(i), f, BONE, "ms") for i in range(10)]; s.save("Digits")
    W = round(SIZE["Compass"][0] * S * 360 / HL.SPAN); h = round(SIZE["Compass"][1] * S); s = Sheet(W, h); s.line([(0, h - 10), (W, h - 10)], DIM, 1.6)
    names = {0: "N", 45: "NE", 90: "E", 135: "SE", 180: "S", 225: "SW", 270: "W", 315: "NW"}
    for a in range(0, 375, 5):
        x = a / 360 * W; big = a % 45 == 0; s.line([(x, h - 10), (x, h - (22 if big else 17 if a % 15 == 0 else 14))], BONE if big else DIM, 2 if big else 1.3)
        if a % 15 == 0: s.text(x, h - 40, names.get(a % 360, str(a % 360)), F(30 if big and len(names[a % 360]) == 1 else 25 if big else 21, "SemiBold" if big else "Regular"), BONE if big else DIM, "mm")
    s.save("Compass")
    s = sheet("Diamond"); c = s.w / 2; r = c - 4; s.poly([(c, c - r), (c + r, c), (c, c + r), (c - r, c)], (10, 8, 6, 170), GOLD, 3); s.poly([(c, c - 5), (c + 5, c), (c, c + 5), (c - 5, c)], GOLD); s.save("Diamond")
    places()
    s = sheet("Dot"); c = s.w / 2; s.poly([(c + 3.2 * math.cos(t * math.pi / 10), c + 3.2 * math.sin(t * math.pi / 10)) for t in range(20)], BONE + (235,)); s.save("Dot")
    s = sheet("Slots"); w, h = s.w, s.h; g = w / 2
    for i, (n, label) in enumerate((("Rifle", "1"), ("Lantern", "F"))):
        x = i * g; s.poly(notched(x + 5, 5, x + g - 5, h - 5, 8), (9, 8, 8, 195), GOLD if i == 0 else DIM, 3 if i == 0 else 2); i and s.art(n, (x + 14, 14, x + g - 14, h - 14), bright=.55); i or s.text(x + 14, 21, label, F(23, "SemiBold"), BONE)
    s.save("Slots")
    s = sheet("LampLit"); w, h = s.w, s.h; glow = Image.new("RGBA", s.im.size, (255, 140, 50, 0)); m = Image.new("L", s.im.size, 0); ImageDraw.Draw(m).ellipse((w * .22 * SS, h * .25 * SS, w * .78 * SS, h * .9 * SS), fill=120); glow.putalpha(m.filter(ImageFilter.GaussianBlur(14 * SS))); s.im.alpha_composite(glow); s.art("Lantern", (12, 12, w - 12, h - 12), bright=1.35); s.save("LampLit", False)
    s = sheet("Hint"); s.text(s.w / 2, s.h / 2, "Load a round", F(31, "SemiBold"), BONE, "mm", 1); s.save("Hint")
    fade = Image.new("L", (256, 4)); [fade.paste(int(255 * max(0, min(1, min(x, 255 - x) / 44))), (x, 0, x + 1, 4)) for x in range(256)]; Image.merge("RGB", [fade] * 3).save(OUT + "T_Hud_Fade.png"); Image.new("RGB", (8, 8), (255,) * 3).save(OUT + "T_Hud_White.png")
    import random; r = random.Random(4); n = 256                                                                                  # gun smoke, muzzle flash, bullet mark
    im = Image.new("L", (n, n), 0)
    for _ in range(60): a, d, R = r.uniform(0, 6.28), r.uniform(0, 66), r.uniform(14, 40); t = Image.new("L", (n, n), 0); ImageDraw.Draw(t).ellipse((n / 2 + d * math.cos(a) - R, n / 2 + d * math.sin(a) - R, n / 2 + d * math.cos(a) + R, n / 2 + d * math.sin(a) + R), fill=22); im = ImageChops.add(im, t)
    w_ = Image.new("RGBA", (n, n), (200, 196, 188, 255)); w_.putalpha(im.filter(ImageFilter.GaussianBlur(9))); w_.save(OUT + "T_Fx_Smoke.png")
    im = Image.new("RGBA", (n, n), (255, 120, 30, 0)); a = Image.new("L", (n, n), 0); d = ImageDraw.Draw(a)
    for i in range(11): t = i * 6.283 / 11 + r.uniform(-.2, .2); R = r.uniform(50, 118); d.polygon([(n / 2 + 16 * math.cos(t - 1), n / 2 + 16 * math.sin(t - 1)), (n / 2 + R * math.cos(t), n / 2 + R * math.sin(t)), (n / 2 + 16 * math.cos(t + 1), n / 2 + 16 * math.sin(t + 1))], fill=170)
    a = a.filter(ImageFilter.GaussianBlur(6)); core = Image.new("L", (n, n), 0); ImageDraw.Draw(core).ellipse((88, 88, 168, 168), fill=255); core = core.filter(ImageFilter.GaussianBlur(14)); hot = Image.new("RGBA", (n, n), (255, 226, 160, 255)); im.paste(hot, (0, 0), core); im.putalpha(ImageChops.lighter(a, core)); im.save(OUT + "T_Fx_Flash.png")
    im = Image.new("L", (128, 128), 0); d = ImageDraw.Draw(im); [d.line([(64, 64), (64 + R * math.cos(t), 64 + R * math.sin(t))], 190, 2) for t, R in ((r.uniform(0, 6.28), r.uniform(18, 50)) for _ in range(13))]; d.ellipse((46, 46, 82, 82), fill=255); im = im.filter(ImageFilter.GaussianBlur(2.2)); w_ = Image.new("RGBA", (128, 128), (10, 8, 7, 255)); w_.putalpha(im); w_.save(OUT + "T_Fx_Hole.png")

def struck():
    """Four strokes round the place you aim, bone for a hit; for a kill, red, longer and barbed."""
    w = round(SIZE["Struck"][0] * S * 1.6); s = Sheet(w, w * 2); c = w / 2
    for row, a, b, t, ink in ((0, .15, .33, 3.4, BONE), (1, .13, .43, 5.2, (206, 40, 30))):
        for i in range(4):
            q = math.pi / 4 + i * math.pi / 2; x, y = math.cos(q), math.sin(q); at = lambda r, o: (c + (x * r - y * o) * 1., c + w * row + (y * r + x * o) * 1.)
            s.poly([at(a * w, 0), at((a + .05) * w, t), at(b * w, t * .5), at((b + .03) * w, 0), at(b * w, -t * .5), at((a + .05) * w, -t)], ink + (245,))
    s.save("Struck")
def scope():
    """The telescope: brass-dark all round, a soft edge, a fine cross with marks below the middle for how far a shot drops."""
    import numpy as np
    w, h = 2048, 1024; k = h / SIZE["Scope"][1]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); x, y = (x - w / 2 + .5) / k, (y - h / 2 + .5) / k; r = np.hypot(x, y); R = .325                                       # in screen heights
    st = lambda a, lo, hi: (lambda t: t * t * (3 - 2 * t))(np.clip((a - lo) / (hi - lo), 0, 1)); black = np.maximum(st(r, R - .004, R + .002), .80 * st(r, R - .085, R) + .22 * st(r, R * .3, R)); rgb = np.zeros((h, w, 3), np.float32) + np.float32([5, 4, 4])
    ring = np.exp(-((r - R - .011) / .0045) ** 2) * (.55 + .45 * np.cos(np.arctan2(y, x) * 2 + 2.2)); rgb += ring[..., None] * np.float32([120, 84, 40]); line = lambda d, t: np.clip(1.25 - np.abs(d) / t, 0, 1); a = 1.05 / k
    inside = r < R - .003; cross = np.maximum(line(y, a) * ((np.abs(x) > .012)), line(x, a) * (np.abs(y) > .012)); thick = np.maximum(line(y, 3.6 * a) * (np.abs(x) > .17), line(x, 3.6 * a) * ((y > .17) | (y < -.17))); marks = sum(line(y - d, a) * (np.abs(x) < q) for d, q in ((.045, .016), (.09, .011), (.135, .007))); dot = np.clip(1.6 - r * k / 1.6, 0, 1)
    rgb += dot[..., None] * np.float32([235, 120, 40]); ink = np.clip(np.maximum(np.maximum(cross, thick), np.maximum(marks, dot)), 0, 1) * inside; alpha = np.clip(np.maximum(black, ink * .92), 0, 1); Image.fromarray(np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype(np.uint8), "RGBA").save(OUT + "T_Hud_Scope.png")
def gun_names():
    import guns as GU
    w, h = SIZE["GunNames"]; w, h = round(w * S), round(h * S); s = Sheet(w, h * len(GU.ORDER))
    for i, n in enumerate(GU.ORDER): g = GU.GUNS[n]; s.text(6, h * i + h / 2, g["label"].upper(), F(23, "SemiBold"), BONE, "lm", 2); s.text(w - 6, h * i + h / 2, g["calibre"], F(19, "SemiBold"), DIM, "rm", 1)
    s.save("GunNames")
def overlay(path, st, save=None):
    im = Image.open(path).convert("RGBA"); W, H = im.size
    for card in HL.BASE:
        n, pic = card[0], card[1]; cell, size, shift, fade = (0, 0, 1, 1), None, (0, 0), False
        if n == "Blood": k = st["health"] / 100; cell = (0, 0, k, 1); size = (card[4][0] * k, card[4][1]); shift = (-card[4][0] * (1 - k) / 2, 0)
        g = st.get("gun", "Rifle"); import guns as GU
        if n in ("Gun", "SlotGun"): pic = "Gun_" + g
        if n == "GunName": cell = (0, GU.ORDER.index(g) / len(GU.ORDER), 1, 1 / len(GU.ORDER))
        if n == "Loaded1":
            if st["loaded"] < 10: continue
            cell = HL.digit(st["loaded"] // 10)
        if n == "Loaded": cell = HL.digit(st["loaded"])
        if n == "Spare1": cell = HL.digit(st["spare"] // 10)
        if n == "Spare0": cell = HL.digit(st["spare"])
        if n == "Compass": cell = HL.compass(st["yaw"]); fade = True
        if n == "Exit": shift = (HL.exit_mark(0, math.cos(math.radians(st["exit"] - st["yaw"])), math.sin(math.radians(st["exit"] - st["yaw"]))), 0)
        if n == "Place": cell = (0, st["place"] / len(HL.PLACES), 1, 1 / len(HL.PLACES))
        if n == "Scope" and not st.get("scope"): continue
        if n == "Air" or n == "Struck" or (n == "Dot" and st["aim"]) or (n == "LampLit" and not st["lamp"]) or (n == "Hint" and (st["loaded"] or st["load"])): continue
        t = Image.open(f"{OUT}T_Hud_{pic}.png").convert("RGBA"); x, y, w, h = HL.on_screen(card, size, shift, W / H); t2 = Image.new("RGBA", (t.width * 2, t.height)); t2.paste(t, (0, 0)); t2.paste(t, (t.width, 0))
        t = t2.crop((int(cell[0] * t.width), int(cell[1] * t.height), int((cell[0] + cell[2]) * t.width), int((cell[1] + cell[3]) * t.height))).resize((max(1, round(w * H)), max(1, round(h * H))), Image.LANCZOS)
        if fade: t.putalpha(ImageChops.multiply(t.getchannel("A"), Image.open(OUT + "T_Hud_Fade.png").convert("L").resize(t.size)))
        at = round(W / 2 + (x - w / 2) * H), round(H / 2 - (y + h / 2) * H); im.alpha_composite(t, (max(0, at[0]), max(0, at[1])), (max(0, -at[0]), max(0, -at[1])))
    im.convert("RGB").save(save or path, quality=93)
if __name__ == "__main__": struck() if "struck" in sys.argv else (gun_names(), scope()) if "guns" in sys.argv else draw()          # "guns": only what a new gun changes
