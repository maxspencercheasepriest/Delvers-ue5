"""Makes big pictures out of the small ones, so that a wall goes 5 to 8 m before anything comes round again, where it was 1.3 to 2 m. Each starts as the small picture laid
out four by four; then hundreds of odd-shaped pieces are swapped for other parts of the same picture, cut along the joints where the two agree. Last, every brick, stone and
slate gets its own height, lean and shade.   python3 Art/wide_art.py [names]       (or: hollow [names], only the green of the R pictures)       writes T_*Wide_B, _N, _R (jpg) and _H (png) into Art/Textures"""
import os, sys, zlib
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
from scipy import ndimage
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + "/../Content/Python"]
import height_art, relief
T, N, f32 = HERE + "/Textures/T_", 4, np.float32
#        which way pieces may be moved: how many equal steps down the picture (0 is anywhere) and across; how much each stone may sink (0 to 1), lean, and change shade; how big the pieces are
HOW = {"Brick": (10, 6, .42, .08, .16, 150), "Cobble": (0, 0, .45, .09, .13, 210), "Stone": (0, 0, .30, .05, .14, 330), "Slate": (0, 0, .40, .12, .20, 230), "Planks": (0, 0, .30, .04, .18, 300),
       "Earth": (0, 0, 0, 0, 0, 260), "IchorRock": (0, 0, 0, 0, 0, 260), "BrickFlesh": (0, 0, 0, 0, 0, 240), "BoneWeb": (0, 0, 0, 0, 0, 260), "Corrugated": (0, 0, 0, 0, 0, 260), "Iron": (0, 0, 0, 0, 0, 260), "Plate": (2, 2, 0, 0, 0, 300)}
STONE = {"Brick": (43, 13), "Cobble": (34, 24), "Slate": (43, 36), "Stone": (76, 43), "Planks": (400, 32)}  # how wide and high one is, in fourth dots
FLIP = {"Cobble", "Earth", "IchorRock", "Iron"}


def ring(cost, near, far):
    """The cheapest closed way round, as a distance for each angle. cost: angles by distances."""
    a, r = cost.shape; c = np.vstack([cost, cost]); best = c[0].copy(); back = np.zeros((2 * a, r), np.int8)
    for i in range(1, 2 * a):
        three = np.stack([np.r_[1e9, best[:-1]], best, np.r_[best[1:], 1e9]]); k = three.argmin(0); back[i] = k - 1; best = c[i] + three[k, np.arange(r)]
    j = int(best.argmin()); way = np.zeros(2 * a, int)
    for i in range(2 * a - 1, -1, -1): way[i] = j; j = min(max(j + back[i, j], 0), r - 1)
    way = way[a // 2:a // 2 + a]; return near + np.roll(way, a // 2) * (far - near) / (r - 1)


def worn(name, B, nm, R, H, lab, ok, r):
    """What a hundred years did to brick: corners knocked off, whole faces burst by frost, mortar washed out in patches and a few bricks gone. The deep places are really deep, so Content/Python/relief.py sinks them."""
    many, W, S = WORN[name], lab.shape[0], len(H); m = __import__("cave_textures").Maker(1024, 31); up = lambda v, s=0: cv2.resize(cv2.GaussianBlur(np.pad(v.astype(f32), 16, mode="wrap"), (0, 0), s)[16:-16, 16:-16] if s else v.astype(f32), (S, S), interpolation=cv2.INTER_LINEAR); step = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1)
    rag, lump, gate, wash = up(m.noise(150, .9)), up(m.noise(45, 1.2)), up(m.noise(5, 1.6)), up(m.noise(6, 1.6)); n = len(ok); bad = gate[::S // W, ::S // W]; often = ndimage.mean(bad, lab, range(n)); luck = r.random(n); gone = ok & (luck < many[1] * (.2 + 3 * step(.5, .8, often))); burst = ok & ~gone & (luck < (many[0] + many[1]) * (.25 + 2.6 * step(.45, .75, often)))
    joint = 1 - up(cv2.resize(H, (W, W), interpolation=cv2.INTER_AREA), 2.2); joint = step(np.percentile(joint, 55), np.percentile(joint, 97), joint); g, b = up(gone[lab], .8), up(burst[lab], .8); b = b * step(.44, .54, rag * .5 + lump * .6 - joint * .1); chip = step(.62, .70, joint * .55 + rag * .30 + lump * .30) * step(.42, .62, gate) * (1 - g); lost = joint * step(.52, .70, wash)
    down = np.clip(.40 * b * (.6 + .8 * rag) + .38 * chip + .55 * lost + .9 * g, 0, 1); new = np.clip(H * (1 - g) - down * (1 - g) + g * .02 * rag, 0, 1); dx, dy = np.roll(new - H, -2, 1) - np.roll(new - H, 2, 1), np.roll(new - H, -2, 0) - np.roll(new - H, 2, 0); soft = lambda v: cv2.GaussianBlur(v, (0, 0), 1.2); nm[..., 2] -= soft(dx) * 2.2; nm[..., 1] -= soft(dy) * 2.2; face = np.clip(b + chip * .8, 0, 1)
    grey = B.mean(2); grain = np.clip(grey / (cv2.GaussianBlur(grey, (0, 0), 14) + 1), .45, 1.7); shade = np.clip(cv2.GaussianBlur(grey, (0, 0), 40) / (grey.mean() + 1), .6, 1.3); raw = np.array(WORN[name][2], f32)[::-1] * ((.45 + .75 * rag) * grain * shade * (1 - .35 * joint))[..., None]; B = B * (1 - .6 * face[..., None]) + raw * .6 * face[..., None]; B = B * (1 - .55 * lost - .82 * g)[..., None]; R = R + (242 - R) * np.clip(face + g, 0, 1) * .8; print(f"{name}: {burst.sum()} bricks burst, {gone.sum()} gone, {(chip > .5).mean():.1%} chipped, {(lost > .5).mean():.1%} mortar lost", flush=True); return B, nm, R, new


WORN = {"Brick": (.055, .010, (104, 62, 46))}                              # how many faces have burst, how many bricks are gone, and what brick is like inside


def hollow(name):
    """Puts how hollow each dot is into the green of the roughness picture: dirt, moss and water settle there (Content/Python/weather.py)."""
    R = cv2.imread(f"{T}{name}Wide_R.jpg")[..., 2]; H = cv2.resize(cv2.imread(f"{T}{name}Wide_H.png", 0), R.shape, interpolation=cv2.INTER_LINEAR); rough(name, R, H); return f"{name}: hollows"


def rough(name, R, H): cv2.imwrite(f"{T}{name}Wide_R.jpg", np.dstack([np.zeros_like(R), 255 - H, R]), (cv2.IMWRITE_JPEG_QUALITY, 88, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444))


#           how much of the pits and grain on the faces of its stones a surface keeps, in its bumps and in its height, and how wide a pit counts as one (dots)
TRODDEN = {"Cobble": (.14, .12, 9.), "Brick": (.50, .40, 5.), "Stone": (.45, .35, 7.)}
def trodden(name, nm, H):
    """The faces of the stones worn smooth: a thousand tiny steep pits glitter under a lamp and look like crumpled foil. Joints and edges stay. nm: which way it looks, H: height, 0 to 1."""
    keep, high, wide = TRODDEN[name]; slow = cv2.GaussianBlur(H, (0, 0), wide * .6); hollow = np.clip((.52 - slow) / .30, 0, 1); hollow = hollow * hollow * (3 - 2 * hollow)       # 0 on a stone, 1 down in a joint
    flat = .82 + (slow - .75) * .35 + (H - slow) * high; H = np.clip(flat + (np.minimum(slow, H) - flat) * hollow, 0, 1); k = keep + (1 - keep) * hollow
    lean = nm[..., 1:]; low = cv2.GaussianBlur(lean, (0, 0), wide); lean = low + (lean - low) * k[..., None]
    return np.dstack([np.sqrt(np.clip(1 - (lean ** 2).sum(2), .05, 1)), lean]).astype(f32), H.astype(f32)


def widen(name):
    down, across, sink, lean, shade, size = HOW[name]; r = np.random.default_rng(zlib.crc32(name.encode())); s = 1024; S = N * s
    B, nm, R = (cv2.resize(cv2.imread(f"{T}{name}_{k}.png"), (s, s), interpolation=cv2.INTER_AREA) for k in "BNR"); H = height_art.heights(name, 2., 1., 1024).astype(f32)
    # what two places are compared by: shape first, then colour
    q = 4; g = s // q; look = np.dstack([cv2.resize(H, (g, g), interpolation=cv2.INTER_AREA) * 2.2, cv2.resize(B, (g, g), interpolation=cv2.INTER_AREA).astype(f32) / 90]); joint = look[..., 0] / 2.2
    if name == "IchorRock": look[..., 1:] *= 2.5
    off = np.zeros((S // q, S // q, 3), np.int32)                      # for every fourth dot: where it comes from, less where it is, and whether it is turned over
    yy, xx = np.mgrid[0:S // q, 0:S // q]; W = S // q
    def of(img, y, x, o): return img[(y + o[..., 0]) % g, np.where(o[..., 2] > 0, -x - 1 + o[..., 1], x + o[..., 1]) % g]
    many = int((7. if name in ("Stone", "Planks", "Slate") else 3.2) * (S / size) ** 2 / 4); ang = 256; A = np.linspace(0, 2 * np.pi, ang, endpoint=False)
    for n in range(many):
        rad = size / q * r.uniform(.7, 1.35); wide = r.uniform(1., 1.7) if name in ("Brick", "Stone", "Planks", "Slate", "BrickFlesh") else 1.; cy, cx = r.integers(0, W, 2); p = int(rad * 1.7) + 2
        Y, X = np.mgrid[cy - p:cy + p + 1, cx - p:cx + p + 1]; old = off[Y % W, X % W]; here = of(look, Y, X, old); hj = of(joint, Y, X, old); best = None
        for _ in range(36):
            o = [r.integers(0, down) * g / down if down else r.integers(0, g), r.integers(0, across) * g / across if across else r.integers(0, g), int(name in FLIP and r.random() < .5)]
            if name in ("Stone", "Planks", "Slate") and r.random() < .6: o[0] = int(old[p, p, 0] + r.integers(-2, 3))   # the same course, somewhere else along it
            o = np.array(o, np.int32); there = of(look, Y, X, np.broadcast_to(o, old.shape)); d = ((there - here) ** 2).sum(-1); m = np.hypot((X - cx) / wide, Y - cy); e = d[(m > rad * .75) & (m < rad)].mean()
            if np.minimum(abs(o - old[p, p])[:2] % g, -abs(o - old[p, p])[:2] % g).max() < (12 if across else 45) and o[2] == old[p, p, 2]: continue
            if best is None or e < best[0]: best = (e, o, d, there)
        if best is None: continue
        _, o, d, _ = best; tj = of(joint, Y, X, np.broadcast_to(o, old.shape)); cost = cv2.GaussianBlur(d, (0, 0), .8) + .22 * np.maximum(hj, tj) + .01
        rr = np.linspace(rad * .45, rad, 48); mx, my = (np.cos(A)[:, None] * rr * wide + p).astype(f32), (np.sin(A)[:, None] * rr + p).astype(f32); edge = ring(cv2.remap(cost, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), rad * .45, rad)
        th = np.arctan2(Y - cy, (X - cx) / wide) % (2 * np.pi); inside = np.hypot((X - cx) / wide, Y - cy) < np.interp(th, np.r_[A, 2 * np.pi], np.r_[edge, edge[0]]); off[Y[inside] % W, X[inside] % W] = o
    same = float((off == 0).all(-1).mean())
    # up to full size: each dot looked up four times, a little to each side, so that no cut is a hard line
    flat = np.dstack([B, nm, R[..., :1], (H * 255)[..., None]]).astype(f32); full = np.zeros((S, S, 8), f32); y, x = np.mgrid[0:S, 0:S].astype(np.int32)
    for dy, dx in ((-1.5, -1.5), (-1.5, 1.5), (1.5, -1.5), (1.5, 1.5)):
        o = off[((y + dy + r.uniform(-1.5, 1.5, (S, S))) / q).astype(np.int32) % W, ((x + dx + r.uniform(-1.5, 1.5, (S, S))) / q).astype(np.int32) % W]; t = flat[(y + o[..., 0] * q) % s, np.where(o[..., 2] > 0, -x - 1 + o[..., 1] * q, x + o[..., 1] * q) % s]
        t[..., 5] = np.where(o[..., 2] > 0, 255 - t[..., 5], t[..., 5]); full += t / 4                                      # (the pictures are blue, green, red, so 5 is the bumps' left and right)
    B, nm, R, H = full[..., :3], full[..., 3:6] / 127.5 - 1, full[..., 6], full[..., 7] / 255; del full, o, t
    if sink:                                                           # every stone by itself
        w_, h_ = STONE[name]; tiny = np.pad(cv2.resize(H, (W, W), interpolation=cv2.INTER_AREA), 64, mode="wrap"); hump = cv2.GaussianBlur(tiny, (0, 0), sigmaX=w_ * .20, sigmaY=h_ * .20)   # each stone is a hump; water let in at the tops meets along the joints
        top = (hump == ndimage.maximum_filter(hump, (max(3, int(h_ * .55)), max(3, int(w_ * .55))))) & (hump > hump.mean() * .9); marks, n = ndimage.label(top); lab = ndimage.watershed_ift((np.clip(1 - cv2.GaussianBlur(tiny, (0, 0), .8), 0, 1) * 255).astype(np.uint8), marks.astype(np.int32))[64:-64, 64:-64]; size_ = np.bincount(lab.ravel(), minlength=n + 1)
        for a, b in ((lab[0], lab[-1]), (lab[:, 0], lab[:, -1])):       # one that runs over the edge of the picture is one stone
            for i, j in {(i, j) for i, j in zip(a, b) if i and j and i != j}: lab[lab == max(i, j)] = min(i, j)
        cy, cx = (ndimage.mean(np.sin(v * 2 * np.pi / W), lab, range(n + 1)) for v in (yy, xx)); ay, ax = (np.arctan2(c, ndimage.mean(np.cos(v * 2 * np.pi / W), lab, range(n + 1))) % (2 * np.pi) * W / (2 * np.pi) for c, v in ((cy, yy), (cx, xx)))
        ok = (size_ > 30) & (np.arange(n + 1) > 0); ok &= size_ < 5 * w_ * h_
        lab = lab[tuple(ndimage.distance_transform_edt(~ok[lab], return_distances=False, return_indices=True))] if ok.any() else lab   # what belongs to none goes with the nearest
        down_, lx, ly, sh, warm = (np.where(ok, v, 0).astype(f32) for v in (sink * r.random(n + 1) ** 1.6, r.normal(0, lean, n + 1), r.normal(0, lean, n + 1), r.normal(0, shade, n + 1), r.normal(0, .03, n + 1)))
        dx, dy = (xx - ax[lab] + W / 2) % W - W / 2, (yy - ay[lab] + W / 2) % W - W / 2; low_ = down_[lab] + (lx[lab] * dx + ly[lab] * dy) * .030 / max(size / 150, 1); up = lambda v: cv2.resize(cv2.GaussianBlur(v.astype(f32), (0, 0), .9), (S, S), interpolation=cv2.INTER_LINEAR)
        H = H * (1 - np.clip(up(low_), 0, .7)); nm[..., 2] += up(lx[lab]); nm[..., 1] += up(ly[lab]); k = up(np.clip(1 + sh[lab], .55, 1.5)); w = up(warm[lab]); B = B * k[..., None] * np.dstack([1 - w, np.ones_like(w), 1 + w])
        if name in WORN: B, nm, R, H = worn(name, B, nm, R, H, lab, ok, r)
    m = __import__("cave_textures").Maker(1024, 5 + zlib.crc32(name.encode()) % 999); big = cv2.resize(.5 * m.noise(3, 1.6) + .3 * m.noise(9, 1.5) + .2 * m.noise(26, 1.3), (S, S)); B = B * (.76 + .48 * big)[..., None]; R = R * (1.12 - .24 * big)  # and slow stains over the lot
    nm = nm / np.linalg.norm(nm, axis=2, keepdims=True)
    if name in TRODDEN: nm, H = trodden(name, nm, H)
    H = cv2.resize(H, (relief.DOTS,) * 2, interpolation=cv2.INTER_AREA); w = lambda k, v, e, *q: cv2.imwrite(f"{T}{name}Wide_{k}.{e}", np.clip(v, 0, 255).astype(np.uint8), q); J = (cv2.IMWRITE_JPEG_QUALITY,)
    w("B", B + .5, "jpg", *J, 90); w("N", nm * 127.5 + 128, "jpg", *J, 92); w("H", H * 255 + .5, "png"); rough(name, np.clip(R, 0, 255).astype(np.uint8), cv2.resize(np.clip(H * 255 + .5, 0, 255).astype(np.uint8), (S, S), interpolation=cv2.INTER_LINEAR)); return f"{name}: {size_[ok].sum() / W / W if sink else 0:.0%} is stones with a height of their own, {many} pieces swapped, {same:.0%} left where it was"


def grime():
    """Slow stains, for the whole city: one picture over 23 m."""
    m = __import__("cave_textures").Maker(1024, 404); a = .45 * m.noise(3, 1.5) + .30 * m.warp(m.noise(8, 1.4), .06) + .25 * m.noise(30, 1.1); a = (a - a.min()) / np.ptp(a); cv2.imwrite(T + "Grime_R.png", (np.clip((a - .5) * 1.25 + .5, 0, 1) * 255).astype(np.uint8))


if __name__ == "__main__":
    cv2.setNumThreads(1); only = "hollow" in sys.argv; names = [n for n in sys.argv[1:] if n != "hollow"] or list(HOW)
    if not sys.argv[1:]: grime()
    with ProcessPoolExecutor(3) as pool:
        for said in pool.map(hollow if only else widen, names): print(said, flush=True)
