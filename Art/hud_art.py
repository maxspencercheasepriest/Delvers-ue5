"""Draws the HUD pictures from the painted UI sheet (Art/UI) in the style of Flick's picture of Hunger: flat dark plates with a pale edge, white keys, thin lines. All drawn here; nothing is copied from that game.  python3 Art/hud_art.py
overlay() lays them over a preview using the same layout as the game."""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "Content", "Python"))
import hud_layout as HL
S = 1440; OUT = HERE + "/Hud/"; SS = 3
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-"
BONE, DIM, GOLD, RED = (238, 232, 218), (160, 153, 140), (226, 178, 86), (196, 20, 30)
PLATE, EDGE, INK = (17, 17, 18), (205, 199, 186), (28, 24, 22)         # the plates things lie on, their edges, and what is written on a key
F = lambda s, w="Regular": ImageFont.truetype(f"{FONT}{w}.ttf", int(s * SS))
if "--fonts" in sys.argv: FONT = sys.argv[sys.argv.index("--fonts") + 1] + "/CrimsonText-"
def condensed(s):
    """The narrow figures."""
    f = os.path.join(os.path.dirname(FONT), "BebasNeue-Regular.ttf"); return ImageFont.truetype(f if os.path.exists(f) else "/usr/share/fonts/truetype/google-fonts/ofl/bebasneue/BebasNeue-Regular.ttf", int(s * SS))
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
    def art(s, name, box, tint=None, bright=1., pale=0.):
        """pale: how much of its colour it has lost, from 0 to 1."""
        i = Image.open(f"{HERE}/UI/{name}.png").convert("RGBA"); x0, y0, x1, y1 = [int(v * SS) for v in box]; k = min((x1 - x0) / i.width, (y1 - y0) / i.height); i = i.resize((int(i.width * k), int(i.height * k)), Image.LANCZOS)
        if pale: a = i.getchannel("A"); i = ImageEnhance.Color(i.convert("RGB")).enhance(1. - pale); i.putalpha(a)
        if bright != 1: a = i.getchannel("A"); i = ImageEnhance.Brightness(i.convert("RGB")).enhance(bright); i.putalpha(a)
        s.im.alpha_composite(i, (x0 + (x1 - x0 - i.width) // 2, y0 + (y1 - y0 - i.height) // 2))
    def done(s, shadow=True):
        """The finished picture, at its own size."""
        if shadow:
            a = s.im.getchannel("A").filter(ImageFilter.GaussianBlur(3 * SS)).point(lambda v: int(v * .75)); b = Image.new("RGBA", s.im.size, (0, 0, 0, 0)); b.putalpha(a); b.alpha_composite(s.im); s.im = b
        return s.im.resize((s.w, s.h), Image.LANCZOS)
    def save(s, name, shadow=True): s.done(shadow).save(f"{OUT}T_Hud_{name}.png")
def sheet(name): w, h = SIZE[name]; return Sheet(round(w * S), round(h * S))
def block(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def plate(s, x0, y0, x1, y1, dark=150, edge=90, sides=False):
    """A flat dark plate with a pale line along its top and bottom, or all the way round."""
    s.poly(block(x0, y0, x1, y1), PLATE + (dark,)); t = Image.new("RGBA", s.im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(t); k = 1.8 * SS; x0, y0, x1, y1 = (v * SS for v in (x0, y0, x1, y1))
    for q in [(x0, y0, x1, y0 + k), (x0, y1 - k, x1, y1)] + ([(x0, y0, x0 + k, y1), (x1 - k, y0, x1, y1)] if sides else []): d.rectangle(q, EDGE + (edge,))
    s.im.alpha_composite(t)
def key(s, x, y, label, high, anchor="m"):
    """A key: a pale square with its letter in dark ink, wider for a longer word. x is its middle, or with anchor "r" its right side."""
    f = F(high * (.90 if len(label) < 3 else .68), "SemiBoldItalic" if len(label) < 3 else "SemiBold"); w = max(high, f.getlength(label) / SS + high * .44); x0 = x - w if anchor == "r" else x - w / 2
    s.poly(block(x0, y - high / 2, x0 + w, y + high / 2), (232, 227, 215, 240)); b = f.getbbox("X", anchor="ls"); s.text(x0 + w / 2, y - (b[1] + b[3]) / 2 / SS, label, f, INK, "ms")
def cartridge(s, x, y, k=1.):
    """A small cartridge lying on its side, its middle at x, y."""
    s.poly([(x + a * k, y + b * k) for a, b in ((-13, -5), (-10.5, -5), (-10.5, -4), (3, -4), (3, 4), (-10.5, 4), (-10.5, 5), (-13, 5))], EDGE + (255,)); s.poly([(x + a * k, y + b * k) for a, b in ((4.5, -4), (8, -3.7), (12, -1.8), (13, 0), (12, 1.8), (8, 3.7), (4.5, 4))], EDGE + (255,))

def places():
    w, h = SIZE["Places"]; w, h = round(w * S), round(h * S); s = Sheet(w, h * len(HL.PLACES)); [(s.text(w - 10, h * i + h / 2, p.upper(), F(28, "SemiBold"), BONE, "rm", 3)) for i, p in enumerate(HL.PLACES)]; s.save("Places")
def draw():
    os.makedirs(OUT, exist_ok=True)
    vitals()
    s = sheet("Blood"); w, h = s.w, s.h                                # flat red, a little lighter along the top, with a fine line at every tenth
    for i in range(h): k = 1.16 if i < h * .30 else .98 - .22 * (i / h); s.d.rectangle((0, i * SS, w * SS, (i + 1) * SS), tuple(int(min(255, v * k)) for v in RED) + (255,))
    for i in range(1, 10): s.d.rectangle((w * i / 10 * SS - SS, 0, w * i / 10 * SS + SS, h * SS), (226, 84, 86, 255))
    s.d.rectangle((0, 0, w * SS, 1.4 * SS), (255, 130, 124, 255)); s.save("Blood", False)
    s = sheet("AmmoPanel"); w, h = s.w, s.h; plate(s, 2, 2, w - 2, h - 2, 165, 70); cartridge(s, 30, h / 2, 1.1); x = (.130 - .110 + .080) * S + 4; s.line([(x, 16), (x, h - 16)], DIM + (110,), 1.6); s.save("AmmoPanel")
    s = sheet("PlateHeld"); plate(s, 2, 2, s.w - 2, s.h - 2, 215, 150); s.save("PlateHeld")
    s = sheet("PlateOther"); plate(s, 2, 2, s.w - 2, s.h - 2, 140, 70); cartridge(s, (.195 - .264 + .145) * S, s.h / 2, 1.); s.save("PlateOther")
    w, h = (round(v * S) for v in SIZE["Numbers"]); s = Sheet(w, h * 9); [key(s, w / 2, h * i + h / 2, str(i + 1), h - 6) for i in range(9)]; s.save("Numbers", False)
    gun_names(); scope(); struck()
    f = condensed(80); cw, ch = 48, 78; s = Sheet(cw * 10, ch); [s.text(cw * i + cw / 2, ch * .86, str(i), f, BONE, "ms") for i in range(10)]; s.save("Digits")
    W = round(SIZE["Compass"][0] * S * 360 / HL.SPAN); h = round(SIZE["Compass"][1] * S); s = Sheet(W, h); s.line([(0, h - 9), (W, h - 9)], EDGE + (190,), 2)
    for a, n in ((0, "N"), (45, "NE"), (90, "E"), (135, "SE"), (180, "S"), (225, "SW"), (270, "W"), (315, "NW"), (360, "N")): s.text(a / 360 * W, h * .44, n, F(40 if len(n) == 1 else 33, "SemiBold"), BONE if len(n) == 1 else BONE + (205,), "mm")
    s.save("Compass"); s = sheet("Needle"); s.line([(s.w / 2 - 8, s.h - 4), (s.w / 2, 4), (s.w / 2 + 8, s.h - 4)], BONE, 2); s.save("Needle")
    s = sheet("Diamond"); c = s.w / 2; r = c - 6; s.poly([(c, c - r), (c + r * .78, c), (c, c + r), (c - r * .78, c)], GOLD, (28, 20, 8), 2); s.save("Diamond")
    places()
    s = sheet("Dot"); c = s.w / 2; s.poly([(c + 3.2 * math.cos(t * math.pi / 10), c + 3.2 * math.sin(t * math.pi / 10)) for t in range(20)], BONE + (235,)); s.save("Dot")
    s = sheet("Slots"); w, h = s.w, s.h; eight = lambda r: [(w / 2 + r * math.cos(math.pi / 8 + i * math.pi / 4), h / 2 + r * math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(8)]   # the lantern, in an eight-sided frame
    s.poly(eight(w / 2 - 6), PLATE + (190,), EDGE + (190,), 2.2); s.art("Lantern", (w * .2, h * .17, w * .8, h * .83), bright=.55, pale=.5); s.save("Slots")
    s = sheet("LampLit"); glow = Image.new("RGBA", s.im.size, (255, 120, 40, 0)); m = Image.new("L", s.im.size, 0); ImageDraw.Draw(m).polygon([(x * SS, y * SS) for x, y in eight(w / 2 - 8)], fill=48); glow.putalpha(m.filter(ImageFilter.GaussianBlur(3 * SS))); s.im.alpha_composite(glow); s.poly(eight(w / 2 - 6), None, (255, 150, 84), 2.6); s.art("Lantern", (w * .2, h * .17, w * .8, h * .83), bright=1.35); s.save("LampLit", False)
    s = sheet("Hint"); s.text(s.w / 2, s.h / 2, "Load a round", F(31, "SemiBold"), BONE, "mm", 1); s.save("Hint")
    fade = Image.new("L", (256, 4)); [fade.paste(int(255 * max(0, min(1, min(x, 255 - x) / 44))), (x, 0, x + 1, 4)) for x in range(256)]; Image.merge("RGB", [fade] * 3).save(OUT + "T_Hud_Fade.png"); Image.new("RGB", (8, 8), (255,) * 3).save(OUT + "T_Hud_White.png")
    import random; r = random.Random(4); n = 256                                                                                  # gun smoke, muzzle flash
    im = Image.new("L", (n, n), 0)
    for _ in range(60): a, d, R = r.uniform(0, 6.28), r.uniform(0, 66), r.uniform(14, 40); t = Image.new("L", (n, n), 0); ImageDraw.Draw(t).ellipse((n / 2 + d * math.cos(a) - R, n / 2 + d * math.sin(a) - R, n / 2 + d * math.cos(a) + R, n / 2 + d * math.sin(a) + R), fill=22); im = ImageChops.add(im, t)
    w_ = Image.new("RGBA", (n, n), (200, 196, 188, 255)); w_.putalpha(im.filter(ImageFilter.GaussianBlur(9))); w_.save(OUT + "T_Fx_Smoke.png")
    im = Image.new("RGBA", (n, n), (255, 120, 30, 0)); a = Image.new("L", (n, n), 0); d = ImageDraw.Draw(a)
    for i in range(11): t = i * 6.283 / 11 + r.uniform(-.2, .2); R = r.uniform(50, 118); d.polygon([(n / 2 + 16 * math.cos(t - 1), n / 2 + 16 * math.sin(t - 1)), (n / 2 + R * math.cos(t), n / 2 + R * math.sin(t)), (n / 2 + 16 * math.cos(t + 1), n / 2 + 16 * math.sin(t + 1))], fill=170)
    a = a.filter(ImageFilter.GaussianBlur(6)); core = Image.new("L", (n, n), 0); ImageDraw.Draw(core).ellipse((88, 88, 168, 168), fill=255); core = core.filter(ImageFilter.GaussianBlur(14)); hot = Image.new("RGBA", (n, n), (255, 226, 160, 255)); im.paste(hot, (0, 0), core); im.putalpha(ImageChops.lighter(a, core)); im.save(OUT + "T_Fx_Flash.png")

def vitals():
    """The dark the red lies on, with a thin pale edge."""
    s = sheet("Vitals"); plate(s, 6, 6, s.w - 6, s.h - 6, 170, 120, True); s.save("Vitals")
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
    for i, n in enumerate(GU.ORDER):                                   # in one line if it fits, or two
        says = GU.GUNS[n]["label"].upper(); wide = lambda t, f, k: f.getlength(t) / SS + k * (len(t) - 1); f = F(29, "SemiBold"); y = h * i + h / 2
        if wide(says, f, 3) <= w - 10: s.text(5, y, says, f, BONE, "lm", 3); continue
        q = says.split(); f = F(25 if len(q) > 1 else 29 * (w - 10) / wide(says, f, 3) - .5, "SemiBold")
        if len(q) < 2: s.text(5, y, says, f, BONE, "lm", 2.5); continue
        a, b = min(((" ".join(q[:k]), " ".join(q[k:])) for k in range(1, len(q))), key=lambda p: max(len(t) for t in p)); f = F(25 * min(1., (w - 14) / max(wide(t, f, 2) for t in (a, b))), "SemiBold"); s.text(5, y - 15, a, f, BONE, "lm", 2); s.text(5, y + 15, b, f, BONE, "lm", 2)
    s.save("GunNames")
def overlay(path, st, save=None):
    im = Image.open(path).convert("RGBA"); W, H = im.size; all_ = st
    import guns as GU
    for card in sorted(HL.BASE, key=lambda c: c[5]):
        n, pic = card[0], card[1]; cell, size, shift, fade = (0, 0, 1, 1), None, (0, 0), False
        also, two = n.startswith("Also"), all_.get("also")             # the pistol in your other hand: also=dict(gun, loaded, spare); the gun you aren't holding: other=dict(gun, key, rounds)
        if also and not two or n.startswith("Other") and (two or not all_.get("other")): continue
        if two and n in HL.PLATES: shift = (0, HL.LOWER)
        st = dict(all_, **two) if also else all_; n = n[4:] if also else n; g, o = st.get("gun", "Rifle"), all_.get("other") or {}
        if n == "Blood": k = st["health"] / 100; cell = (0, 0, k, 1); size = (card[4][0] * k, card[4][1]); shift = (-card[4][0] * (1 - k) / 2, 0)
        if n == "Gun": pic = "Gun_" + g
        if n == "GunName": cell = (0, GU.ORDER.index(g) / len(GU.ORDER), 1, 1 / len(GU.ORDER))
        if n == "OtherGun": pic = "Gun_" + o["gun"]
        if n == "OtherKey": cell = (0, (o["key"] - 1) / 9, 1, 1 / 9)
        tens = {"Loaded1": st["loaded"], "Spare1": st["spare"], "OtherN1": o.get("rounds", 0)}; ones = {"Loaded": st["loaded"], "Spare0": st["spare"], "OtherN0": o.get("rounds", 0)}
        if n in tens:
            if tens[n] < 10: continue
            cell = HL.digit(tens[n] // 10)
        if n in ones: cell = HL.digit(ones[n])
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
if __name__ == "__main__": struck() if "struck" in sys.argv else vitals() if "vitals" in sys.argv else (gun_names(), scope()) if "guns" in sys.argv else draw()          # "guns": only what a new gun changes
