"""Draws the pack, the prompts and what you find, in the style of the rest of the display (hud_art.py), and the splash a bullet makes in water.
  python3 Art/loop_art.py [FONT FOLDER]        overlay() lays them over a picture as the game would"""
import json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance
import hud_art as A, factions as FA, hud_layout as HL, loop_layout as LL, guns as G, quests as Q, trip as T, belt as B_, tuning, item_art as IA
if len(sys.argv) > 1 and __name__ == "__main__": A.FONT = os.path.join(sys.argv[1], "CrimsonText-")
S, SS, F, BONE, DIM, GOLD, RED = A.S, A.SS, A.F, A.BONE, A.DIM, A.GOLD, A.RED
def size(pic): return next(c[4] for c in LL.CARDS if c[1] == pic)
TALLEST = 16384                                                        # Unreal takes no picture higher than this
def rows(pic, lines, draw, small=1., shadow=True):
    """One picture, a row for each line. small: how much smaller than it is drawn it is kept, for a long list."""
    w, h = size(pic); w, h = round(w * S), round(h * S); part = []
    for i, line in enumerate(lines): s = A.Sheet(w, h); draw(s, w, h / 2, line); part.append(s.done(shadow).resize((round(w * small), round(h * small)), Image.LANCZOS) if small != 1. else s.done(shadow))
    im = Image.new("RGBA", (part[0].width, part[0].height * len(part))); [im.paste(p, (0, p.height * i)) for i, p in enumerate(part)]
    if im.height > TALLEST: raise SystemExit("%s is %d high, more than Unreal takes: draw it smaller" % (pic, im.height))
    im.save(A.OUT + "T_Hud_%s.png" % pic)
def icon(s, name, x, y, high):
    """The picture of a thing (item_art.py), in the middle of x, y. Says so if there isn't one yet."""
    if os.path.exists(IA.path(name)): s.art("Items/" + IA.slug(name), (x - high / 2, y - high / 2, x + high / 2, y + high / 2))
    else: print("NO PICTURE of", name, "- run Art/item_art.py")
def draw():
    semi = lambda n: F(n, "SemiBold")
    rows("Prompts", LL.PROMPTS, lambda s, w, y, t: s.text(w / 2, y, t, semi(32), BONE, "mm", .5), .75)                # (nearly 300 lines: at full size there was no room for more)
    def item(s, w, y, t): name, worth = t.split("|"); icon(s, name, 36, y, 64); s.text(82, y, name, semi(31), BONE, "lm"); s.text(w - 82, y, worth, semi(28), GOLD, "rm")
    rows("Items", LL.ITEMS, item)
    rows("Titles", LL.TITLES, lambda s, w, y, t: s.text(w / 2, y, t.upper(), semi(56), BONE, "mm", 6)); rows("Subs", LL.SUBS, lambda s, w, y, t: s.text(w / 2, y, t, F(30), DIM if t[:2] != "E " else GOLD, "mm", .5))
    def want(s, w, y, q):
        t, got = q; x = 22; s.poly([(x, y - 11), (x + 11, y), (x, y + 11), (x - 11, y)], GOLD + (255,) if got else (10, 8, 6, 200), GOLD if got else DIM, 2.2); s.text(48, y, t, semi(31), GOLD if got else BONE, "lm")
    rows("Wants", [(t, g) for t in LL.WANTS for g in (0, 1)], want)
    w, h = (round(v * S) for v in size("Panel")); s = A.Sheet(w, h); A.plate(s, 8, 8, w - 8, h - 8, 232, 130)
    at = lambda x, y: (w / 2 + x * S, h / 2 - (y - .020) * S)
    for x0, x1, y in ((-.42, .42, .256), (-.42, .42, -.222)): s.line([at(x0, y), at(x1, y)], (96, 92, 84), 1.6)
    s.line([at(.055, .232), at(.055, -.198)], (74, 71, 65), 1.4); s.text(*at(.065, .205), "Asked for", F(30), DIM, "lm", 1); s.save("Panel")
    w, h = (round(v * S) for v in size("Haul")); s = A.Sheet(w, h); A.plate(s, 8, 8, w - 8, h - 8, 232, 130)   # the two lists
    e, X = LL.HAUL_EDGE[0] - .025, LL.HAUL_X; at = lambda x, y: (w / 2 + x * S, h / 2 - (y - .020) * S); half = X[2] / 2
    for x0, x1, y in ((-e, -half - .008, .274), (-half + .008, half - .008, .274), (half + .008, e, .274), (-e, half - .008, -.252)): s.line([at(x0, y), at(x1, y)], (96, 92, 84), 1.6)
    s.line([at(-half, .352), at(-half, -.252)], (74, 71, 65), 1.4); s.line([at(half, .352), at(half, -.335)], (74, 71, 65), 1.4); t = LL.TOOL_SIZE / 2
    for i, (_, says) in enumerate(LL.TOOLS): x, y = LL.tool_at(i); A.plate(s, *at(x - t, y + t), *at(x + t, y - t), 120, 80, True); s.text(*at(x, y - t - .012), says, F(22), DIM, "mm", .5)
    s.text(*at(X[2] - .195, -.166), "Asked for", F(28), DIM, "lm", 1); s.save("Haul")
    arms = lambda s, w, y, n: s.text(0, y, G.GUNS[n]["label"], semi(28), BONE, "lm"); rows("Arms", G.ORDER, arms); w, h = (round(v * S) for v in size("Shots")); s = A.Sheet(w, h); s.text(48, h / 2, "loaded", F(24), DIM, "lm"); s.text(181, h / 2, "spare", F(24), DIM, "lm"); s.save("Shots")
    q = 150; s = Image.new("RGBA", (q * LL.ICON_WIDE, q * LL.ICON_HIGH), (0, 0, 0, 0))
    for i, n in enumerate(LL.ICONS):
        if os.path.exists(IA.path(n)): t = Image.open(IA.path(n)).resize((q - 6, q - 6), Image.LANCZOS); s.paste(t, (i % LL.ICON_WIDE * q + 3, i // LL.ICON_WIDE * q + 3))
    s.save(A.OUT + "T_Hud_Icons.png")
    rows("Heads", LL.HEADS, lambda s, w, y, t: s.text(w / 2, y, ("The " * (t in LL.said.BIG) + t).upper(), semi(44 if len(t) < 18 else 34), BONE, "mm", 4))
    rows("HaulSays", list(LL.HAUL_SAYS.values()), lambda s, w, y, t: s.text(w / 2, y, t, F(31), BONE, "mm", .5)); rows("HaulDoes", [t for _, t in LL.HAUL_DOES], lambda s, w, y, t: s.text(4, y, t, F(30), GOLD, "lm", .5))
    w, h = (round(v * S) for v in size("Lit")); s = A.Sheet(w, h); s.poly([(0, 1), (w, 1), (w, h - 1), (0, h - 1)], GOLD + (46,)); s.save("Lit"); s = A.Sheet(w, h); s.poly([(2, 3), (w - 2, 3), (w - 2, h - 3), (2, h - 3)], GOLD + (20,), GOLD, 2); s.save("Sought")
    w, h = (round(v * S) for v in size("Pointer")); s = A.Sheet(w, h); s.poly([(w * a, h * b) for a, b in ((.12, .04), (.12, .80), (.32, .62), (.46, .94), (.60, .87), (.46, .57), (.73, .55))], BONE, (10, 8, 6), 2.5); s.save("Pointer")
    Image.new("RGBA", (8, 8), BONE + (150,)).save(A.OUT + "T_Hud_Bone.png")
    people()
    w, h = (round(v * S) for v in size("Purse")); s = A.Sheet(w, h); s.art("Coins", (58, 12, 112, h - 12), bright=1.2, pale=.4); s.text(w - 20, h / 2 + 2, "s", semi(34), GOLD, "mm"); s.save("Purse")
    w, h = (round(v * S) for v in size("WindBack")); s = A.Sheet(w, h); s.line([(4, h / 2), (w - 4, h / 2)], A.PLATE + (150,), 7); [s.line([(x, h / 2 - 7), (x, h / 2 + 7)], GOLD, 2.4) for x in (4, w - 4)]; s.save("WindBack", False)   # only its two ends are always bright
    jobs(); mates(); box("Bandages", "Bandage")
    Image.new("RGBA", (8, 8), GOLD + (255,)).save(A.OUT + "T_Hud_Gold.png"); Image.new("RGBA", (8, 8), (8, 7, 7, 205)).save(A.OUT + "T_Hud_BarBack.png")
    n = 256; m = Image.new("L", (n, n)); m.putdata([int(255 * min(1., max(0., math.hypot((x - 127.5) / 127.5 * 1.0, (y - 127.5) / 127.5) - .52) / .62) ** 1.5) for y in range(n) for x in range(n)]); i = Image.new("RGBA", (n, n), (120, 10, 8, 255)); i.putalpha(m); i.save(A.OUT + "T_Hud_Hurt.png")
    r = random.Random(5); m = Image.new("L", (128, 256), 0)  # water thrown up: thin threads and drops, widest and brightest at the bottom
    for _ in range(26): x = r.gauss(0, 9); top = r.uniform(10, 150); d = ImageDraw.Draw(m); lean = x * r.uniform(1.2, 2.6); d.line([(64 + x * .5, 255), (64 + x * .8 + lean * .35, (255 + top) / 2), (64 + x + lean, top)], r.randrange(110, 210), r.choice((2, 3, 5)))
    for _ in range(70): y = r.uniform(4, 200); q = r.uniform(1, 3.4); x = 64 + r.gauss(0, 12 + (200 - y) * .10); ImageDraw.Draw(m).ellipse((x - q, y - q, x + q, y + q), fill=r.randrange(120, 240))
    ImageDraw.Draw(m).ellipse((34, 226, 94, 270), fill=190); m = m.filter(ImageFilter.GaussianBlur(1.6)); i = Image.new("RGBA", m.size, (190, 205, 215, 255)); i.putalpha(m); i.save(A.OUT + "T_Fx_Spout.png")
    m = Image.new("L", (n, n), 0)
    for R, a, wd in ((118, 210, 5), (92, 130, 7), (60, 90, 9)): t = Image.new("L", (n, n), 0); ImageDraw.Draw(t).ellipse((128 - R, 128 - R, 128 + R, 128 + R), outline=a, width=wd); m = ImageChops.lighter(m, t)
    i = Image.new("RGBA", (n, n), (170, 185, 200, 255)); i.putalpha(m.filter(ImageFilter.GaussianBlur(3))); i.save(A.OUT + "T_Fx_Ripple.png")
def box(name, art, like=None):
    """Something you can use: its picture, nearly white, in a dark square."""
    w, h = (round(v * S) for v in size(like or name)); s = A.Sheet(w, h); A.plate(s, 3, 3, w - 3, h - 3, 165, 100, True); s.art(art, (12, 12, w - 12, h - 12), bright=1.35, pale=.72); s.save(name)
def jobs():
    """What you have been asked for, down the right of the screen: what it is, a thin line, and what to do about it."""
    def job(s, w, y, q):
        f, g = F(36, "SemiBoldItalic"), F(33, "SemiBold"); k = 2 * y; s.text(w - 8, k * .24, q[0], f, BONE, "rm"); s.text(w - 8, k * .73, q[1], g, BONE, "rm"); assert g.getlength(q[1]) < (w - 16) * SS, q[1]
        for i in range(40): a = w * .30 + (w * .70 - 8) * i / 40; s.d.rectangle((a * SS, k * .47 * SS, (a + w * .70 / 40) * SS, (k * .47 + 1.5) * SS), A.EDGE + (int(150 * (i + 1) / 40),))
    rows("Jobs", LL.NOTES, job, .75)
def mates():
    """The people you came with: their faces (and grey, for the dead), a small mark for how they are, and their names, in a colour for each."""
    w, h = (round(v * S) for v in size("Faces")); own = {"Baker": (385, 0, 270), "Marine": (345, 0, 280), "Explorer": (345, 0, 300)}; im = Image.new("RGBA", (w, h * 2 * len(LL.FACES)))   # middle, top and width of each face in the menu's pictures
    for i, n in enumerate(LL.FACES):
        p = Image.open(os.path.join(A.HERE, "Menu", "src", "img", n.lower() + ".webp")).convert("RGBA"); x, y, d = own[n]; p = p.crop((x - d // 2, y, x + d // 2, y + d)).resize((w * SS, h * SS), Image.LANCZOS)
        for dead in (0, 1):
            s = A.Sheet(w, h); s.poly(A.block(3, 3, w - 3, h - 3), (58, 50, 42, 255)); s.im.alpha_composite(p); g = s.im.convert("L"); rgb = s.im.convert("RGB"); rgb = Image.merge("RGB", [g.point(lambda v: int(v * .5))] * 3) if dead else ImageEnhance.Brightness(rgb).enhance(1.35); s.im = rgb.convert("RGBA")
            m = Image.new("L", s.im.size, 0); ImageDraw.Draw(m).rectangle((3 * SS, 3 * SS, (w - 3) * SS, (h - 3) * SS), fill=255); s.im.putalpha(m); s.line(A.block(3, 3, w - 3, h - 3) + [(3, 3)], DIM if dead else A.EDGE, 2); im.paste(s.done(False), (0, h * (i + len(LL.FACES) * dead)))
    im.save(A.OUT + "T_Hud_Faces.png")
    def how(s, w, y, k):
        c = w / 2; r = c - 4; q = [(c, y - r), (c + r, y), (c, y + r), (c - r, y)]; inner = [(c + (a - c) * .42, y + (b - y) * .42) for a, b in q]; s.poly(q, (16, 14, 12, 255), {"dead": DIM, "proof": (255, 90, 70)}.get(k, GOLD), 2.4)
        if k == "below": s.poly(inner, GOLD)
        if k == "proof": s.poly(inner, (230, 36, 30))
        if k == "dead": [s.line([(c - 6, y - 6 * e), (c + 6, y + 6 * e)], DIM, 2.6) for e in (1, -1)]
    rows("MateHow", LL.HOW, how); inks = [(104, 214, 132), (116, 178, 238), (240, 212, 96), (150, 146, 140)]
    rows("MateNames", [(n, c) for n in LL.CALLED for c in inks], lambda s, w, y, q: s.text(6, y, q[0], F(34, "SemiBold"), q[1], "lm"))
def wrapped(t, f, wide):
    """Splits a line into as many as it takes."""
    out = [""]
    for q in t.split(): out = out[:-1] + [(out[-1] + " " + q).strip()] if f.getlength((out[-1] + " " + q).strip()) <= wide * SS else out + [q]
    return out
def people():
    """What people say, one picture for each quest with a row each for asking, waiting and thanking; the gunsmith's list; and the panel behind them."""
    w, h = (round(v * S) for v in size("Plain")); s = A.Sheet(w, h); A.plate(s, 8, 8, w - 8, h - 8, 232, 130)
    for y in (.256, -.250): s.line([(w / 2 + x * S, h / 2 - (y - .020) * S) for x in (-.42, .42)], (96, 92, 84), 1.6)
    s.save("Plain"); w, h = (round(v * S) for v in size("Talk_0")); f, g = F(42), F(33, "SemiBold")
    for i, q in enumerate(Q.QUESTS):
        s = A.Sheet(w, h * 3)
        for k, says in enumerate(q.says):
            for j, t in enumerate(wrapped(says, f, w - 80)): s.text(40, h * k + 48 + 54 * j, t, f, BONE, "lm")
            side = FA.ALL.get(q.side); ends = [("Pays", f"{q.pays}s" + (f" and {q.thanks} standing with {side.name.replace('The', 'the')}" if side else ""))]
            if k < 2: ends = [("What", q.thing), ("How" if q.deed else "Where", q.place)] + ([] if q.deed else [("Room", "%g in your pack" % q.room)]) + ends
            k < 2 and not q.deed and icon(s, q.thing, w - 150, h * (k + 1) - 124, 220)
            for j, (a, b) in enumerate(ends): y = h * (k + 1) - 48 * len(ends) + 48 * j - 6; s.text(40, y, a, F(33), DIM, "lm"); s.text(170, y, b, g, GOLD, "lm")
            if side: s.poly([(8, h * k + 14), (18, h * k + 14), (18, h * (k + 1) - 14), (8, h * (k + 1) - 14)], side.colour + (255,))
        s.save(f"Talk_{i}", False)
    def ware(s, w, y, q): n, mine = q; g = Image.open(f"{A.OUT}T_Hud_Gun_{n}.png").convert("RGBA"); g = g.crop(g.getbbox()); k = min(150 / g.width, 56 / g.height) * SS; g = g.resize((round(g.width * k), round(g.height * k)), Image.LANCZOS); s.im.alpha_composite(g, (round(82 * SS - g.width / 2), round(y * SS - g.height / 2))); s.text(172, y, G.GUNS[n]["label"], F(31, "SemiBold"), DIM if mine else BONE, "lm"); s.text(486, y, G.BLURBS[n], F(28), DIM, "lm"); s.text(w - 14, y, "Yours" if mine else f"{T.GUN_COSTS.get(n, 0)}s", F(30, "SemiBold"), DIM if mine else GOLD, "rm")
    def good(s, w, y, q):
        if type(q[1]) is int: return ware(s, w, y, q)
        n, what, price = q; icon(s, {"Bandage": "Clean bandage", "Pack": "Biggest pack"}.get(n, n), 82, y, 66); s.text(172, y, n, F(31, "SemiBold"), BONE if price else DIM, "lm"); s.text(486, y, what, F(28), DIM, "lm"); price and s.text(w - 14, y, f"{price}s", F(30, "SemiBold"), GOLD, "rm")
    rows("Wares", [(n, m) for n in G.ORDER for m in (0, 1)] + LL.GOODS, good)
    wants = dict(zip(LL.WANTS, (LL.loot.NAMES[q[0]] for q in LL.loot.REQUESTS))); of = lambda t: wants.get(t, t)
    rows("Notes", LL.NOTES, lambda s, w, y, q: (of(q[0]) in LL.loot.NAMES and icon(s, of(q[0]), 26, y, 50), s.text(64, y, q[0], F(31, "SemiBold"), BONE, "lm"), s.text(w - 20, y, q[1], F(29), GOLD, "rm")))
    for n, art, key in (("Dynamite", "Dynamite", "3"), ("Medkit", "Medkit", "4"), ("Tonic", "Tonic", "5"), ("Key", "Keys", ""), ("Trap", "Items/Bear_trap", "6"), ("Parasite", "Items/Parasite", "7"), *[("Blade_" + k, "Items/" + IA.slug(B_.THINGS[i][0]), "V") for i, k in ((i, b.name) for i, b in B_.MELEE.items())], ("Knife", "Knife", "V")):
        blade = n.startswith("Blade_"); box(n, art, "Knife" if blade else n)
    names = [tuning.LABELS[k] for k in tuning.ORDER]                    # the keys, which may have been moved: small on the belt, larger in front of a line of words
    semi = lambda n: F(n, "SemiBold"); rows("Caps", names, lambda s, w, y, t: A.key(s, w / 2, y, t, 2 * y - 8), shadow=False); rows("KeyNames", names, lambda s, w, y, t: A.key(s, w - 4, y, t, 2 * y - 12, "r"), shadow=False)
    words = {}                                                          # where the words start, after the key, so the key can be changed
    for pic, lines, f, track in (("Prompts", LL.PROMPTS, semi(32), .5), ("Subs", LL.SUBS, F(30), .5)):
        long = lambda t: sum(f.getlength(k) for k in t) + track * SS * (len(t) - 1); full = size(pic)[0] * S * SS
        words[pic] = [round(.5 + (long(t[:4]) - long(t) / 2) / full, 4) if t[1:4] == "   " else 0 for t in lines]
    json.dump(words, open(os.path.join(A.HERE, "..", "Content", "Data", "words.json"), "w"))
    w, h = (round(v * S) for v in size("Eye")); s = A.Sheet(w, h * 3)                                    # shut, half open, wide open
    for i, open_ in enumerate((.0, .45, 1.)):
        c, y, r, up = w / 2, h * i + h / 2, w * .30, h * .36 * open_; k = [j / 24 for j in range(25)]; col = (DIM, GOLD, BONE)[i]
        top = [(c - r + 2 * r * t, y - up * 4 * t * (1 - t) + (h * .20 * 4 * t * (1 - t) if not i else 0)) for t in k]; bot = [(c - r + 2 * r * t, y + max(up, h * .2) * 4 * t * (1 - t)) for t in k]
        if i: s.poly(top + bot[::-1], (9, 8, 8, 200), col, 2.5); q = min(h * .22, up * .95); s.poly([(c + q * math.cos(a * math.pi / 12), y + q * math.sin(a * math.pi / 12)) for a in range(24)], col)
        else: s.poly(top + [(x, y_ - 2.5) for x, y_ in top[::-1]], col); [s.poly([(top[j][0], top[j][1]), (top[j][0] + d + 2, top[j][1] + h * .17), (top[j][0] + d, top[j][1] + h * .17)], col) for j, d in ((5, -6), (12, 0), (19, 6))]
    s.save("Eye")
    w, h = (round(v * S) for v in size("Colours")); s = A.Sheet(w, h * len(FA.ALL))   # a small shield in the colours you wear
    for i, f in enumerate(FA.ALL.values()): s.poly([(w * a, h * (i + b)) for a, b in ((.14, .10), (.5, .18), (.86, .10), (.86, .52), (.5, .92), (.14, .52))], f.colour + (255,), BONE, 2.5); s.line([(w * .5, h * (i + .20)), (w * .5, h * (i + .86))], (20, 14, 10), 2)
    s.save("Colours")
    w, h = (round(v * S) for v in size("Mark")); s = A.Sheet(w, h); c = w / 2; s.poly([(c, 4), (w - 7, c), (c, h - 4), (7, c)], (206, 34, 30, 255), (255, 214, 196), 2); s.save("Mark")
def overlay(path, loop, save, faint=0.):
    """loop: anything with loop.Loop's card()."""
    im = Image.open(path).convert("RGBA"); W, H = im.size
    for c in sorted(LL.CARDS, key=lambda c: c[5]):
        on, cell, sz, shift = loop.card(c[0])
        if not on: continue
        t = Image.open(f"{A.OUT}T_Hud_{f'Talk_{loop.page}' if c[0] == 'Talk' else 'Gun_' + loop.haul.guns[int(c[0][-1])][0] if c[0].startswith('HaulGun') else c[1]}.png").convert("RGBA"); x, y, w, h = HL.on_screen(c, sz, shift, W / H); t = t.crop((round(cell[0] * t.width), round(cell[1] * t.height), max(1, round((cell[0] + cell[2]) * t.width)), max(1, round((cell[1] + cell[3]) * t.height)))).resize((max(1, round(w * H)), max(1, round(h * H))), Image.LANCZOS)
        if c[0] == "Hurt": t.putalpha(t.getchannel("A").point(lambda v: int(v * faint)))
        im.alpha_composite(Image.new("RGBA", im.size), (0, 0)); lay = Image.new("RGBA", im.size); lay.paste(t, (round(W / 2 + (x - w / 2) * H), round(H / 2 - (y + h / 2) * H))); im.alpha_composite(lay)
    im.convert("RGB").save(save, quality=92)
if __name__ == "__main__": draw(); A.places()   # and the names of the districts
