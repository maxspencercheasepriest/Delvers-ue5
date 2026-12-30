"""Builds big stone walls out of the single blocks in the painted sheets, so nothing repeats for 12 metres: every block is picked, flipped,
stretched and tinted at random, and damp, lime and soot run over the whole lot.  python3 Art/great_wall.py"""
import os, sys, cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + "/../Content/Python"]; import height_art, wide_art; SRC, OUT = HERE + "/Source/", HERE + "/Textures/"
# blocks as left, top, right, bottom in the 1254 px sheets, just inside their joints
CUTS = {"GreatStone": [(534, 420, 1246, 992), (6, 422, 516, 990), (234, 8, 1064, 402), (20, 1010, 640, 1246), (640, 1010, 1240, 1246)],
        "Ashlar": [(350, 144, 830, 332), (852, 146, 1250, 332), (6, 140, 334, 330), (212, 346, 594, 532), (612, 346, 1022, 534), (1036, 346, 1250, 530), (62, 552, 448, 756), (464, 552, 792, 754), (806, 550, 1250, 756), (4, 772, 316, 968), (330, 772, 632, 966), (646, 772, 976, 964), (144, 984, 530, 1172), (546, 984, 1206, 1166), (636, 6, 1080, 128)],
        "MossStone": [(716, 162, 1108, 332), (454, 166, 700, 330), (64, 352, 496, 502), (514, 346, 896, 506), (914, 348, 1248, 502), (280, 520, 764, 706), (126, 722, 552, 900), (578, 720, 860, 900), (890, 722, 1248, 814), (480, 914, 716, 1060), (948, 912, 1250, 1062), (180, 914, 468, 1056), (4, 1078, 410, 1216), (422, 1078, 760, 1216)]}
def noise(r, n, cx, cy, oct=4):
    o = np.zeros((n, n), np.float32)
    for i in range(oct):
        a, b = max(2, cy * 2 ** i), max(2, cx * 2 ** i); g = r.random((a, b)).astype(np.float32); g = np.pad(g, ((1, 2), (1, 2)), mode="wrap"); y, x = np.meshgrid(np.linspace(1, 1 + a, n, endpoint=False, dtype=np.float32), np.linspace(1, 1 + b, n, endpoint=False, dtype=np.float32), indexing="ij"); o += cv2.remap(g, x, y, cv2.INTER_CUBIC) * .55 ** i
    return (o - o.min()) / np.ptp(o)
def grit(r, n, fine):
    """What a painted block hasn't got once it is drawn bigger than it was painted: grain in the stone, from one dot up to a few. About -1 to 1."""
    w = r.standard_normal((n, n)).astype(np.float32); o = 0
    for s, k in ((.6, .8), (1.3, 1.), (3., 1.), (7., .8)): p = int(s * fine * 4) + 1; q = cv2.GaussianBlur(np.pad(w, p, mode="wrap"), (0, 0), s * fine)[p:-p, p:-p]; o = o + q / q.std() * k
    return np.clip(o / o.std() / 2.5, -1, 1)
def calm(q):
    """The paintings are made of little worms, which drawn as big as a wall look like hammered metal. Cracks, chips and edges stay; the worms go."""
    return .12 * q + .88 * cv2.bilateralFilter(cv2.GaussianBlur(q, (0, 0), 1.1), 15, .12, 4.)
def wall(name, size, metres, mixture, courses, wide, seed, damp, soot):
    r = np.random.default_rng(seed); px = size / metres; fine = px / 256; rough = np.zeros((size, size), np.float32); im = np.zeros((size, size, 3), np.float32); art = {k: calm(cv2.imread(SRC + k + ".png").astype(np.float32) / 255) for k in mixture}; hs = []
    while sum(hs) < metres - courses[0]: hs.append(r.uniform(*courses))
    hs = np.round(np.cumsum(np.array(hs) * metres / sum(hs)) * px).astype(int); y0 = 0; joint = np.zeros((size, size), np.float32); last = None
    for y1 in hs:
        ws = []; h = (y1 - y0) / px
        while sum(ws) < metres - wide[0]: ws.append(r.uniform(*wide) * (.75 + .5 * h / courses[1]))
        xs = np.round(np.cumsum(np.array(ws) * metres / sum(ws)) * px).astype(int); off = int(r.integers(0, size)); x0 = 0
        for x1 in xs:
            w_, h_ = x1 - x0, y1 - y0; k = r.choice(list(mixture), p=list(mixture.values())); fits = sorted(CUTS[k], key=lambda c: abs(np.log(((c[2] - c[0]) / (c[3] - c[1])) / (w_ / h_))))[:5]; fits = [c for c in fits if (k, c) != last] or fits; c = fits[int(r.integers(len(fits)))]; last = (k, c)
            a, b = r.uniform(0, .16, 2); W, H = c[2] - c[0], c[3] - c[1]; q = art[k][int(c[1] + H * b * r.random()):int(c[3] - H * b * r.random()), int(c[0] + W * a * r.random()):int(c[2] - W * a * r.random())]; q = q[:, ::-1] if r.random() < .5 else q
            q = cv2.resize(q, (w_, h_), interpolation=cv2.INTER_CUBIC if w_ > q.shape[1] else cv2.INTER_AREA); up = w_ / max(1, (c[2] - c[0]) * .84)
            m = q.mean(); q = q * ((.20 + .8 * m) / m) if 0 else q * (.205 / m) ** .75; warm = r.normal(0, .020); q = q * np.array([1 - warm, 1, 1 + warm], np.float32) * r.uniform(.86, 1.13)
            d = np.minimum.reduce(np.broadcast_arrays(np.arange(w_)[None], np.arange(w_)[::-1][None], np.arange(h_)[:, None], np.arange(h_)[::-1][:, None])).astype(np.float32) / px; chip = noise(r, 64, 3, 3, 3); chip = cv2.resize(chip, (w_, h_)); e = np.clip((d - .004 - .020 * np.clip(chip - .62, 0, 1) * 3) / .012, 0, 1)
            ix = (np.arange(x0, x1) + off) % size; im[y0:y1][:, ix] = q * (.18 + .82 * e[..., None]); joint[y0:y1][:, ix] = 1 - e; rough[y0:y1][:, ix] = np.clip(up - .8, 0, 1) * e; x0 = x1
        y0 = y1
    fill = grit(r, size, max(1., fine * .6)) * (.6 + .4 * rough); im *= (1 + .34 * fill)[..., None]
    big, mid = noise(r, size, 2, 2, 5), noise(r, size, 9, 7, 4); run = noise(r, size, 90, 3, 3); run = np.clip((run - .52) * 4, 0, 1) * np.clip((noise(r, size, 14, 5, 3) - .45) * 4, 0, 1); lime = np.clip((noise(r, size, 130, 3, 2) - .66) * 5, 0, 1) * np.clip((noise(r, size, 8, 5, 2) - .60) * 6, 0, 1)
    im *= (.62 + .76 * big)[..., None] * (.86 + .28 * mid)[..., None]; im *= (1 - soot * np.clip((noise(r, size, 3, 4, 4) - .45) * 2.4, 0, 1))[..., None]; im *= (1 - damp * run)[..., None] * (1 - (1 - np.array([.90, 1.0, .90], np.float32)) * (damp * np.clip((big - .5) * 3, 0, 1))[..., None]); im = im + (lime * .11)[..., None] * np.array([.86, .95, 1.0], np.float32)
    im = np.clip(im, 0, 1); l = im.mean(2); W = lambda a, s: cv2.GaussianBlur(np.pad(a, int(90 * fine), mode="wrap"), (0, 0), s * fine)[int(90 * fine):-int(90 * fine), int(90 * fine):-int(90 * fine)]; h = .5 * W(l, 1.0) + .8 * (W(l, 5) - W(l, 28)) - .22 * W(joint, 1.2); gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 6 * fine; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 6 * fine; s = 1 / np.sqrt(gx * gx + gy * gy + 1)
    w = lambda k, v: cv2.imwrite(f"{OUT}T_{name}Wide_{k}.jpg", (np.clip(v, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93]); w("B", im); w("N", np.dstack([s, -gy * s, -gx * s]) * .5 + .5); R = .72 - .34 * damp * run - .12 * (big - .5) + .2 * joint + .12 * (.5 - l)
    H = height_art.write(name); wide_art.rough(name, (np.clip(R, 0, 1) * 255).astype(np.uint8), cv2.resize(H, (size, size), interpolation=cv2.INTER_LINEAR)); print(name, size)   # its green is how hollow each dot is
if __name__ == "__main__":  # as sharp as the other walls: about 5 dots to a centimetre
    wall("GreatStone", 4096, 12.0, {"GreatStone": .62, "Ashlar": .28, "MossStone": .10}, (.55, 1.30), (.95, 2.7), 7, .55, .35)
    wall("Ashlar", 4096, 8.0, {"Ashlar": .80, "GreatStone": .15, "MossStone": .05}, (.28, .52), (.45, 1.25), 21, .35, .30)
    wall("MossStone", 4096, 8.0, {"MossStone": .75, "Ashlar": .10, "GreatStone": .15}, (.30, .60), (.45, 1.35), 33, .70, .15)
