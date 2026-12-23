"""Draws the Infirmary's surfaces: white tiles, bottle green ones, a black and white floor, and the enamel of its baths. 2 m a sheet, and they join up at the edges.  python3 Art/tiles_art.py"""
import os
import cv2
import numpy as np
r = np.random.default_rng(4); S = 1024; D = os.path.dirname(os.path.abspath(__file__)) + "/Textures/T_"


def noise(f, octaves=4):
    t = np.zeros((S, S), np.float32)
    for i in range(octaves):
        g = np.tile(r.random((f * 2 ** i,) * 2, np.float32), (3, 3)); t += .5 ** i * cv2.resize(g, (3 * S, 3 * S), interpolation=cv2.INTER_CUBIC)[S:2 * S, S:2 * S]
    return (t - t.min()) / (t.max() - t.min())


def sheet(name, nx, ny, colours, grout, floor=False, plain=False):
    """colours are blue, green, red, as OpenCV has them."""
    w, h = S // nx, S // ny; yy, xx = np.mgrid[0:S, 0:S]; row = yy // h; x = (xx + (0 if floor else row % 2 * w // 2)) % S; cx, u, v = x // w, x % w, yy % h
    each = lambda: r.random((ny, nx), np.float32)[row, cx]
    H = np.clip((np.minimum(np.minimum(u, w - 1 - u), np.minimum(v, h - 1 - v)).astype(np.float32) - 1.5) / 4., 0, 1); H = np.ones_like(H) if plain else H; tone, gone, tx, ty = each(), each() < (0 if plain else .02 if floor else .03), each() - .5, each() - .5
    c = [np.array(q, np.float32) for q in colours]; base = np.where(((row + cx) % 2)[..., None] > 0, c[-1], c[0]); n1, n2, n3 = noise(4), noise(16), noise(3, 5); C = base * (.86 + .2 * tone[..., None]) * (.88 + .16 * n2[..., None])
    p = r.integers(0, S, (700, 2)); f = np.full((S, S), 255, np.uint8); f[p[:, 1], p[:, 0]] = 0; _, lab = cv2.distanceTransformWithLabels(f, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    crack = (cv2.morphologyEx(lab.astype(np.float32), cv2.MORPH_GRADIENT, np.ones((2, 2))) > 0) & (n1 > .5); C[crack] *= .8
    dirt = np.clip((n3 - .45) * 2.2, 0, 1)[..., None]; C = C * (1 - .4 * dirt) + np.array((30, 48, 66), np.float32) * .4 * dirt
    if not floor:  # rust and worse, run down the wall
        q = np.tile(noise(24, 2), (3, 1)); q = cv2.blur(q, (3, 181))[S:2 * S]; q = (q - q.min()) / (q.max() - q.min()); q = np.clip(q * 3 - 1.9, 0, 1)[..., None]; C = C * (1 - .5 * q) + np.array((24, 42, 74), np.float32) * .5 * q
    m = H[..., None]; C = C * m + np.array(grout, np.float32) * (.7 + .5 * n2[..., None]) * (1 - m); bare = gone & (H > .2); C[bare] = (np.array((92, 104, 112), np.float32) * (.6 + .5 * n2[..., None]))[bare]
    z = H * 3 + np.where(bare, -3., 0) + n2 * .5 + H * (tx * (u / w - .5) + ty * (v / h - .5)) * 2
    n = np.dstack([np.full_like(z, 2.2), np.roll(z, -1, 0) - np.roll(z, 1, 0), np.roll(z, 1, 1) - np.roll(z, -1, 1)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    R = np.clip((.30 if floor else .16) + .1 * tone + .45 * dirt[..., 0] + .12 * n2, 0, 1); R = np.where((H < .5) | bare, .9, R)
    for k, a in (("B", C), ("N", (n * .5 + .5) * 255), ("R", R * 255)): cv2.imwrite(f"{D}{name}_{k}.png", np.clip(a, 0, 255).astype(np.uint8))


if __name__ == "__main__":
    sheet("TileWhite", 16, 32, [(178, 196, 200)], (70, 84, 92)); sheet("TileGreen", 16, 32, [(52, 82, 38)], (40, 52, 56)); sheet("TileFloor", 8, 8, [(150, 168, 176), (34, 34, 36)], (52, 60, 64), True); sheet("Enamel", 1, 1, [(172, 192, 198)], (70, 84, 92), plain=True)
