"""Draws T_Scraps: the loose paper that lies about underfoot, on one sheet: newspapers, letters, forms, hymns, tickets, envelopes, handbills, wallpaper, playing cards and plain torn paper.
  python3 Art/scraps_art.py FONTS      FONTS: the same folder of free fonts notices_art.py wants. Only needed to draw it again.
CELLS says where each thing is on the sheet (x, y, w, h in dots, from the top left) and how big it is in the world (metres). scraps_kit.py cuts them out by it."""
import os, random, sys
S = 2048
CELLS = {}


def row(names, x, y, w, h, wide):
    for i, n in enumerate(names): CELLS[n] = (x + i * w, y, w, h, wide, wide * h / w)


row(["news_0", "news_1", "news_2"], 0, 0, 384, 512, .39); row(["map"], 1152, 0, 512, 512, .44); row(["music"], 1664, 0, 384, 512, .25)
row(["letter_0", "letter_1", "letter_2", "letter_3", "ledger", "form", "book", "programme"], 0, 512, 256, 330, .20)
row(["bill_0", "bill_1", "bill_2", "bill_3", "wallpaper", "wrapping", "pulp", "telegram"], 0, 842, 256, 330, .21)
row(["envelope_0", "envelope_1", "envelope_2"], 0, 1172, 320, 200, .22); row(["photo_0", "photo_1", "photo_2"], 960, 1172, 256, 200, .13); row(["card_0", "card_1"], 1728, 1172, 160, 200, .064)
row([f"ticket_{i}" for i in range(8)], 0, 1372, 256, 128, .085)
row(["cream", "white", "grey", "brown", "blue", "pink", "tea", "burnt"], 0, 1500, 256, 256, .20)
row(["column"], 0, 1756, 1024, 292, .52); row(["lined", "sums", "drawing", "receipt"], 1024, 1756, 256, 292, .17)


def draw(fonts):
    import cv2, numpy as np
    from PIL import Image, ImageDraw, ImageFont
    FONT = dict(fat="AbrilFatface-Regular", slab="AlfaSlabOne-Regular", text="CrimsonText-SemiBold", wild="Rye-Regular", old="OldStandard-Bold", hand="ReenieBeanie", pen="HomemadeApple-Regular", girl="Cedarville-Cursive")
    im = Image.new("RGB", (S, S), (150, 136, 108)); d = ImageDraw.Draw(im); r = random.Random(1888); INK, FADED, RED = (34, 30, 28), (78, 70, 60), (120, 34, 24)
    PAPER = dict(news=(158, 148, 124), letter=(182, 172, 146), ledger=(150, 158, 140), form=(176, 174, 160), book=(180, 164, 126), programme=(172, 140, 118), wrapping=(122, 92, 60), pulp=(92, 80, 62), telegram=(172, 148, 92), envelope=(166, 146, 112), photo=(120, 104, 84), card=(188, 182, 164), map=(168, 158, 126), music=(180, 170, 140), wallpaper=(74, 88, 70),
                 cream=(184, 172, 140), white=(186, 184, 172), grey=(132, 130, 122), brown=(116, 86, 56), blue=(104, 124, 136), pink=(164, 118, 108), tea=(140, 110, 72), burnt=(120, 98, 70), column=(156, 146, 122), lined=(180, 176, 158), sums=(168, 170, 150), drawing=(178, 166, 136), receipt=(180, 160, 150))
    def font(f, z): return ImageFont.truetype(f"{fonts}/{FONT[f]}.ttf", int(z))
    def say(cx, y, t, f, wide, c=INK, most=200):
        z = most
        while z > 7 and d.textlength(t, font=font(f, z)) > wide: z -= 1
        ft = font(f, z); b = d.textbbox((0, 0), t, font=ft); d.text((cx - (b[2] - b[0]) / 2 - b[0], y - b[1]), t, font=ft, fill=c); return y + b[3] - b[1]
    def print_(x, y, w, h, c=FADED, step=6, thick=2, para=9):
        """Small print, too small to read: rows of broken lines."""
        v, i = y, 0
        while v < y + h - 2:
            i += 1; u = x + (8 if i % para == 1 else 0); end = x + w * (r.uniform(.3, .8) if i % para == 0 else 1)
            while u < end - 4: a = min(end, u + r.randint(6, 24)); d.line((u, v, a, v), fill=c, width=thick); u = a + 4
            v += step
    def scrawl(x, y, w, h, step=22, c=(44, 42, 66), f="pen", words=()):
        """Handwriting: a few words you can make out, then rows of joined-up loops."""
        v = y
        for t in words: ft = font(f, 19 if f == "pen" else 27); d.text((x, v), t, font=ft, fill=c); v += step + 5
        while v < y + h - step:
            u, end, pts = x, x + w * r.uniform(.55, 1), []
            while u < end:
                for _ in range(r.randint(5, 13)): pts.append((u, v + step * .5 + r.choice((-1, 1)) * r.uniform(1, 5) - (7 if r.random() < .14 else 0))); u += r.uniform(3, 6)
                if len(pts) > 1: d.line(pts, fill=c, width=2)
                pts = []; u += 8
            v += step
    for n, (x, y, w, h, *_) in CELLS.items():
        c = PAPER.get(n) or PAPER.get(n.split("_")[0]) or (160, 150, 120)
        if n.startswith("bill_"): c = ((166, 116, 106), (176, 146, 66), (108, 128, 92), (178, 168, 138))[int(n[-1])]
        d.rectangle((x, y, x + w - 1, y + h - 1), fill=c)
    HEAD = [("THE LANTERN", "SHAFT NINE SILENT", "Forty men below"), ("LOWER CITY MAIL", "THE LIFTS STOP", "Board gives no reason"), ("THE EVENING ROW", "IT IS NOT THUNDER", "Dean appeals for calm")]
    for i, (a, b, c) in enumerate(HEAD):
        x, y, w, h = CELLS[f"news_{i}"][:4]; say(x + w / 2, y + 14, a, "wild" if i == 1 else "fat", w - 40, most=44); d.line((x + 14, y + 62, x + w - 14, y + 62), fill=INK, width=3); v = say(x + w / 2, y + 74, b, "slab", w - 36, most=40) + 8; v = say(x + w / 2, v, c, "text", w - 60, most=24) + 14; m = (w - 40) / 3
        for j in range(3): print_(x + 14 + j * (m + 6), v, m, y + h - 16 - v, INK if i == 0 else FADED)
        px, py = x + 14 + i * (m + 6), v + 40 + i * 50; d.rectangle((px, py, px + m, py + 96), fill=(96, 88, 74)); d.polygon([(px + 8, py + 90), (px + m * .4, py + 20 + 10 * i), (px + m * .7, py + 90)], fill=(50, 46, 42)); d.ellipse((px + m * .62, py + 14, px + m * .84, py + 38), fill=(136, 126, 104))
    x, y, w, h = CELLS["column"][:4]
    for j in range(8): print_(x + 12 + j * 126, y + 14 + (40 if j % 3 == 0 else 0), 114, h - 28 - (40 if j % 3 == 0 else 0)); say(x + 12 + j * 126 + 57, y + 14, ("WANTED", "", "", "LOST", "", "", "DEATHS", "")[j], "slab", 100, most=26) if j % 3 == 0 else None
    x, y, w, h = CELLS["map"][:4]; pts = []
    for i in range(9): a = [(x + 20 + i * 58 + r.uniform(-12, 12), y + 20 + j * 118 + r.uniform(-14, 14)) for j in range(5)]; pts.append(a); d.line(a, fill=(108, 92, 66), width=r.choice((2, 2, 6)))
    for j in range(5): d.line([a[j] for a in pts], fill=(108, 92, 66), width=r.choice((2, 5)))
    d.line([(x, y + 330), (x + 130, y + 300), (x + 260, y + 372), (x + 400, y + 340), (x + 511, y + 390)], fill=(84, 104, 112), width=20); d.ellipse((x + 218, y + 178, x + 262, y + 222), outline=RED, width=4); say(x + 380, y + 456, "Lower City", "old", 220, most=34)
    x, y, w, h = CELLS["music"][:4]; say(x + w / 2, y + 16, "Lamp of the Deep", "old", w - 80, most=30)
    for i in range(7):
        v = y + 70 + i * 60; [d.line((x + 20, v + j * 6, x + w - 20, v + j * 6), fill=FADED, width=1) for j in range(5)]
        for q in range(14): u = x + 40 + q * 23 + r.uniform(-4, 4); e = v + r.randrange(-1, 8) * 3; d.ellipse((u, e, u + 8, e + 6), fill=INK); d.line((u + 7, e + 3, u + 7, e - 17), fill=INK, width=2)
        print_(x + 34, v + 36, w - 70, 6, FADED)
    WORDS = [("My dear Ruth,", "do not come down"), ("Dearest,", "the walls are warm"), ("Sir,", "I regret to say"), ("Mama,", "I heard it again")]
    for i, q in enumerate(WORDS): x, y, w, h = CELLS[f"letter_{i}"][:4]; scrawl(x + 20, y + 20, w - 44, h - 40, (22, 26, 19, 30)[i], ((44, 42, 66), (40, 34, 30), (30, 30, 34), (66, 46, 34))[i], ("pen", "girl", "pen", "hand")[i], q)
    x, y, w, h = CELLS["ledger"][:4]; [d.line((x + 8, y + v, x + w - 8, y + v), fill=(112, 126, 126), width=1) for v in range(30, 322, 17)]; [d.line((x + v, y + 8, x + v, y + h - 8), fill=(140, 72, 62), width=2) for v in (36, 176, 212)]
    for v in range(32, 300, 17): scrawl(x + 42, y + v - 4, 120, 20, 19) if r.random() < .8 else None; d.text((x + 180, y + v - 4), f"{r.randint(1, 60)}  {r.randint(0, 11)}", font=font("girl", 15), fill=(44, 42, 66))
    x, y, w, h = CELLS["form"][:4]; say(x + w / 2, y + 14, "INFIRMARY", "slab", 150, most=24); say(x + w / 2, y + 44, "Record of admission", "text", 190, most=20)
    for v in range(78, 310, 29): d.line((x + 16, y + v + 20, x + w - 16, y + v + 20), fill=FADED, width=1); print_(x + 16, y + v + 8, 60, 8, INK); scrawl(x + 86, y + v - 2, 140, 24, 22) if r.random() < .75 else None
    x, y, w, h = CELLS["book"][:4]; say(x + w / 2, y + 16, "CHAPTER IX", "old", 110, most=18); print_(x + 24, y + 50, w - 48, h - 76, INK, 9, 2, 7)
    x, y, w, h = CELLS["programme"][:4]; d.rectangle((x + 9, y + 9, x + w - 10, y + h - 10), outline=RED, width=4); v = y + 28
    for t, f in (("PALACE", "fat"), ("OF VARIETIES", "slab"), ("Programme", "old"), ("One Penny", "text")): v = say(x + w / 2, v, t, f, w - 60, RED if f in ("fat", "slab") else INK, 44) + 16
    print_(x + 50, v + 6, w - 100, y + h - 30 - v, INK, 10)
    for i, q in enumerate(((("SOUP", "fat"), ("at noon", "text"), ("ST BRIDE'S", "slab")), (("SALE", "wild"), ("Everything", "old"), ("must go up", "old")), (("VOTE", "slab"), ("GARROW", "fat"), ("Air for all", "text")), (("REPENT", "fat"), ("He turns", "text"), ("in his sleep", "text")))):
        x, y, w, h = CELLS[f"bill_{i}"][:4]; v = y + 26
        for t, f in q: v = say(x + w / 2, v, t, f, w - 36, INK, 62) + 20
        print_(x + 34, v + 6, w - 68, y + h - 26 - v, INK, 9)
    x, y, w, h = CELLS["wallpaper"][:4]
    for i in range(5):
        for j in range(6): u, v = x + 26 + i * 52 + (26 if j % 2 else 0), y + 28 + j * 56; [d.ellipse((u + a * 11 - 7, v + b * 11 - 7, u + a * 11 + 7, v + b * 11 + 7), fill=(136, 120, 82)) for a, b in ((0, 1), (1, 0), (0, -1), (-1, 0)) if u + a * 11 + 7 < x + w]; d.line((u, v + 14, u - 6, v + 34), fill=(136, 120, 82), width=3)
    x, y, w, h = CELLS["wrapping"][:4]; d.line((x, y + 150, x + w, y + 160), fill=(86, 62, 40), width=4); d.line((x + 120, y, x + 110, y + h), fill=(86, 62, 40), width=4); d.ellipse((x + 150, y + 200, x + 230, y + 280), outline=(70, 40, 34), width=5); say(x + 190, y + 232, "PELL", "slab", 54, (70, 40, 34), 22)
    x, y, w, h = CELLS["pulp"][:4]; print_(x + 8, y + 8, w - 16, h - 16, (74, 64, 50), 7)
    x, y, w, h = CELLS["telegram"][:4]; say(x + w / 2, y + 14, "TELEGRAPH", "slab", 200, most=30); d.line((x + 12, y + 50, x + w - 12, y + 50), fill=INK, width=3)
    for i, t in enumerate(("DO NOT OPEN", "THE LOWER GATE", "STOP", "IT KNOWS", "YOUR NAME", "STOP")): d.rectangle((x + 16, y + 70 + i * 38, x + w - 20 - r.randint(0, 40), y + 96 + i * 38), fill=(186, 172, 132)); d.text((x + 22, y + 72 + i * 38), t, font=font("old", 19), fill=INK)
    for i in range(3):
        x, y, w, h = CELLS[f"envelope_{i}"][:4]
        if i == 2: d.line([(x, y), (x + w / 2, y + 116), (x + w, y)], fill=(118, 98, 70), width=4); d.ellipse((x + 138, y + 92, x + 182, y + 136), fill=(108, 24, 20))
        else: scrawl(x + 70, y + 80, 190, 100, 26, words=()); d.rectangle((x + w - 58, y + 14, x + w - 16, y + 66), fill=((128, 40, 34), (52, 78, 62))[i]); d.ellipse((x + w - 100, y + 18, x + w - 44, y + 74), outline=INK, width=3)
    for i in range(3):
        x, y, w, h = CELLS[f"photo_{i}"][:4]; d.rectangle((x, y, x + w, y + h), fill=(166, 152, 122)); d.rectangle((x + 14, y + 14, x + w - 15, y + h - 32), fill=(104, 88, 68))
        for j in range((1, 2, 5)[i]): u = x + w * (j + 1) / ((1, 2, 5)[i] + 1); z = (40, 30, 17)[i]; b = y + h - 33; d.polygon([(u - z, b), (u - z * .7, b - z * 1.4), (u + z * .7, b - z * 1.4), (u + z, b)], fill=(42, 36, 32)); d.ellipse((u - z * .42, b - z * 2.4, u + z * .42, b - z * 1.35), fill=(148, 130, 102))
    for i in range(2):
        x, y, w, h = CELLS[f"card_{i}"][:4]; d.rectangle((x + 5, y + 5, x + w - 6, y + h - 6), outline=(120, 40, 34) if i else INK, width=3)
        if i: [d.line((x + 8 + max(0, q - h + 16), y + 8 + min(q, h - 16), x + 8 + min(q, w - 16), y + 8 + max(0, q - w + 16)), fill=(120, 40, 34), width=3) for q in range(10, w + h - 40, 14)]
        else: say(x + 24, y + 16, "A", "fat", 30, most=34); d.polygon([(x + 80, y + 54), (x + 118, y + 110), (x + 88, y + 118), (x + 98, y + 146), (x + 62, y + 146), (x + 72, y + 118), (x + 42, y + 110)], fill=INK)
    for i, (t, c) in enumerate((("CIRCLE LINE", (166, 146, 98)), ("STALLS 1s", (160, 100, 92)), ("LOWGATE", (120, 138, 120)), ("ADMIT ONE", (176, 164, 128)), ("PAWNED", (150, 160, 162)), ("LIFT  1d", (176, 134, 70)), ("GARDENS", (110, 136, 96)), ("SOUP", (172, 160, 142)))):
        x, y, w, h = CELLS[f"ticket_{i}"][:4]; d.rectangle((x, y, x + w - 1, y + h - 1), fill=c); d.rectangle((x + 8, y + 8, x + w - 9, y + h - 9), outline=INK, width=2); say(x + w / 2, y + 24, t, "slab", w - 40, most=34); d.text((x + 80, y + 78), f"No. {r.randint(1000, 9999)}", font=font("old", 24), fill=RED)
    x, y, w, h = CELLS["lined"][:4]; [d.line((x, y + v, x + w - 1, y + v), fill=(120, 134, 142), width=1) for v in range(24, 290, 22)]; scrawl(x + 14, y + 6, w - 30, 150, 22, words=("milk", "candles", "NOT the back stair"), f="hand")
    x, y, w, h = CELLS["sums"][:4]; [d.text((x + r.randint(14, 150), y + 14 + v * 26), f"{r.randint(12, 990)} {r.choice('+-x')} {r.randint(2, 99)}", font=font("girl", 22), fill=INK) for v in range(10)]
    x, y, w, h = CELLS["drawing"][:4]; d.line([(x + 40, y + 250), (x + 40, y + 130), (x + 90, y + 84), (x + 140, y + 130), (x + 140, y + 250), (x + 40, y + 250)], fill=(60, 60, 120), width=5); d.ellipse((x + 176, y + 140, x + 206, y + 172), outline=RED, width=5); d.line((x + 191, y + 172, x + 191, y + 226), fill=RED, width=5); [d.line((x + 120 + q * 14, y + 6, x + 96 + q * 20, y + 60 + (q % 3) * 14), fill=INK, width=5) for q in range(8)]
    x, y, w, h = CELLS["receipt"][:4]; say(x + w / 2, y + 16, "MERRICK & HOLLOWAY", "slab", w - 30, most=24); [(print_(x + 18, y + 64 + q * 28, 110, 8, INK), d.text((x + 170, y + 54 + q * 28), f"{r.randint(0, 9)}s {r.randint(0, 11)}d", font=font("girl", 18), fill=INK)) for q in range(7)]
    a = np.asarray(im)[..., ::-1].astype(np.float32).copy(); rg = np.random.default_rng(9)
    # --- age, wet and folds, each cell its own
    def noise(f, o=4): return sum(cv2.resize(rg.random((f * 2 ** i,) * 2).astype(np.float32), (S, S), interpolation=cv2.INTER_CUBIC) * .55 ** i for i in range(o)) / sum(.55 ** i for i in range(o))
    n1, n2 = noise(14), noise(70); a *= (.80 + .34 * n2)[..., None]; z = n2 * 5 + noise(300, 2) * 2; rough = 216 + 30 * n2; brown = np.array((40, 62, 88), np.float32)
    for n, (x, y, w, h, wide, tall) in CELLS.items():
        q = a[y:y + h, x:x + w]; m, u, v = n1[y:y + h, x:x + w], *np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h)); e = np.clip((np.maximum(abs(u), abs(v)) - .7) * 3.3, 0, 1) * .35; tide = np.exp(-((m - r.uniform(.5, .6)) / .012) ** 2) * .5; soak = np.clip((m - .56) * 9, 0, 1) * .34; f = np.clip(e + soak + tide, 0, .8)[..., None]; q[:] = q * (1 - f) + brown * f
        if n == "burnt": b = np.clip((abs(v) * .6 + abs(u) * .5 + m - 1.0) * 6, 0, 1)[..., None]; q[:] = q * (1 - b) + 12 * b
        for ax, at in ([(0, r.uniform(.33, .67))] if wide > .1 and r.random() < .75 else []) + ([(1, r.uniform(.4, .6))] if wide > .15 and r.random() < .5 else []) + ([(0, .25), (0, .75)] if n.startswith(("map", "news", "wrapping")) else []):  # where it was folded
            i = int((h if ax == 0 else w) * at); s = (slice(i - 1, i + 2), slice(None)) if ax == 0 else (slice(None), slice(i - 1, i + 2)); q[s] *= .74; z[y:y + h, x:x + w][s] -= 3
    z = cv2.GaussianBlur(z, (0, 0), 1.5); N = np.dstack([np.full_like(z, 2.), np.roll(z, -1, 0) - np.roll(z, 1, 0), np.roll(z, 1, 1) - np.roll(z, -1, 1)]); N /= np.linalg.norm(N, axis=2, keepdims=True)
    O = os.path.dirname(os.path.abspath(__file__)) + "/Textures/T_Scraps_"; cv2.imwrite(O + "B.jpg", np.clip(a * .82, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90]); cv2.imwrite(O + "N.jpg", ((N * .5 + .5) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88]); cv2.imwrite(O + "R.jpg", cv2.resize(np.clip(rough, 0, 250), (S // 2, S // 2), interpolation=cv2.INTER_AREA).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88])


if __name__ == "__main__": draw(sys.argv[1])
