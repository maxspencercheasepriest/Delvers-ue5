"""Plan of everywhere a player can stand.  python3 Art/check_routes.py plan.npz && python3 Art/draw_map.py plan.npz out.png"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
p = np.load(sys.argv[1])["p"]; S = 12; X0, X1, Y0, Y1 = -92, 49, -19, 15; W, H = (X1 - X0) * S + 60, (Y1 - Y0) * S
F = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", s)
B = [("UPPER WAYS", 2.6, 9.5, [("FOOTBRIDGE", 18, 0), ("LOOKOUT", 45, 6), ("VIADUCT", 6, -7.5), ("FLOOR OVER THE WORKSHOPS", -45, -10.5), ("BRIDGE", -78.6, -1), ("WALKWAY", -73, -16), ("UPSTAIRS ROOMS", 12, 9.5)]),
     ("STREET LEVEL", -1.5, 2.6, [("START", -3, 0), ("LANTERN ROW", 22, 0), ("PUB", 6, 9), ("BACK ALLEY", 18, -11), ("TUNNEL", -18, -2), ("ENGINE HALL", -42, -3), ("WORKSHOPS", -44, -11), ("PIT EDGE", -62, -2)]),
     ("THE PIT  (8 m down)", -9, -1.5, [("SHAFT", -75, -2), ("LIFT OUT", -82, -8), ("NEAR STAIR", -64.4, 5), ("PIT FLOOR", -70, -9)])]
im = Image.new("RGB", (W, 3 * (H + 46) + 70), (14, 13, 12)); d = ImageDraw.Draw(im); d.text((30, 16), "LANTERN ROW AND THE WORKS", font=F(30), fill=(214, 196, 160))
for i, (t, lo, hi, tags) in enumerate(B):
    o = 70 + i * (H + 46); d.text((30, o), t, font=F(18), fill=(200, 150, 80)); o += 28; P = lambda x, y: (30 + (x - X0) * S, o + (Y1 - y) * S)
    for x, y, z in p[(p[:, 2] > lo) & (p[:, 2] <= hi)]: a = P(x - .125, y + .125); st = abs(z - round(z / 4) * 4) > .45; d.rectangle([a[0], a[1], a[0] + S / 4, a[1] + S / 4], fill=(196, 120, 48) if st else (86, 80, 72) if x > -9 else (110, 72, 56))
    for n, x, y in tags: a = P(x, y); w = d.textlength(n, font=F(14)); d.text((a[0] - w / 2, a[1] - 8), n, font=F(14), fill=(255, 214, 140), stroke_width=3, stroke_fill=(20, 17, 14))
d.line([(W - 40 - 20 * S, H * 3 + 180), (W - 40, H * 3 + 180)], fill=(190, 176, 150), width=3); d.text((W - 40 - 20 * S, H * 3 + 158), "20 metres", font=F(14), fill=(190, 176, 150)); im.save(sys.argv[2])
