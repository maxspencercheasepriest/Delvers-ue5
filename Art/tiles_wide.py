"""Draws the tiled walls and floors big, 8 m across, with every tile its own: its shade, how far it stands out, how it leans, how crazed its glaze is, and whether it is chipped, cracked,
loose or gone. Tiles come away in patches, where the damp has got behind them, and the odd one is a replacement that never quite matched.
  python3 Art/tiles_wide.py       writes T_Tile*Wide_B, _N, _R (jpg) and _H (png). In R: red is roughness, green how hollow it is"""
import os, zlib
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
D = os.path.dirname(os.path.abspath(__file__)) + "/Textures/T_"; S = 4096; f32 = np.float32
#        tiles across and down in 8 m; colours (blue, green, red); grout; laid as a chequer rather than in bond; how many are gone, in the worst patches; cracked; how many cracks run on from tile to tile
KINDS = {"TileWhite": (64, 128, [(178, 196, 200)], (70, 84, 92), False, .55, .07, 7), "TileGreen": (64, 128, [(52, 82, 38)], (40, 52, 56), False, .45, .07, 6),
         "TileFloor": (32, 32, [(150, 168, 176), (34, 34, 36)], (52, 60, 64), True, .30, .13, 9)}


def draw(name):
    nx, ny, colours, grout, floor, worst, cracked, runs = KINDS[name]; r = np.random.default_rng(zlib.crc32(name.encode())); w, h = S // nx, S // ny
    def noise(f, octaves=4, size=S):
        t = np.zeros((size, size), f32)
        for i in range(octaves):
            n = f * 2 ** i
            if n > size // 2: break
            g = np.pad(r.random((n, n), f32), 2, mode="wrap"); k = size // n if size % n == 0 else size / n; m = np.float32([[k, 0, k * .5 - .5 - 2 * k], [0, k, k * .5 - .5 - 2 * k]]); t += .5 ** i * cv2.warpAffine(g, m, (size, size), flags=cv2.INTER_CUBIC)
        return (t - t.min()) / np.ptp(t)
    up = lambda a: cv2.resize(a, (S, S), interpolation=cv2.INTER_LINEAR); yy, xx = np.mgrid[0:S, 0:S].astype(np.int32); row = yy // h; x = (xx + (0 if floor else row % 2 * (w // 2))) % S; cx = x // w; u, v = (x % w).astype(f32), (yy % h).astype(f32); at = lambda a: a[row, cx].astype(f32)
    rnd = lambda *q: r.random((ny, nx, *q), f32); damp = noise(4, 4); wet = cv2.resize(damp, (nx, ny), interpolation=cv2.INTER_AREA); wet = (np.argsort(np.argsort(wet.ravel())) / wet.size).reshape(ny, nx)
    gone = rnd() < worst * np.clip((wet - .86) / .12, 0, 1) + .006; half = ~gone & (rnd() < .018 + .16 * np.clip((wet - .8) / .2, 0, 1)); crack = (rnd() < cracked * (.5 + wet)) | half; new = ~gone & (rnd() < .012)
    # the tile's own edge: not quite straight, its corners knocked
    e = noise(256, 3); wob = (e - .5) * 2.4; near = np.minimum(np.minimum(u + .5, w - .5 - u), np.minimum(v + .5, h - .5 - v)) + wob * .5; bite = at(rnd()); hit = at(rnd()) < .10
    qx, qy = at((rnd() < .5) * w), at((rnd() < .5) * h); knock = np.hypot(u - qx, v - qy) + (e - .5) * 9 < (2 + bite * h * .38); knock &= hit
    a = at(rnd() * np.pi); o = at((rnd() - .5) * .5 * h); far = (u - w / 2) * np.cos(a) + (v - h / 2) * np.sin(a) - o + (noise(128, 3) - .5) * 9; line = (np.abs(far) < 1.05) & (at(crack) > 0); lost = (at(half) > 0) & (far > 0) | knock
    for _ in range(runs):                                              # cracks in the wall itself, through one tile after another
        p, t, q = r.random(2) * S, r.random() * 2 * np.pi, []
        for _ in range(int(r.integers(40, 110))): q.append(p.copy()); t += r.normal(0, .22); p = p + np.array((np.cos(t), np.sin(t))) * 14
        m = np.zeros((S, S), np.uint8); q = np.array(q)
        for ox in (-S, 0, S):
            for oy in (-S, 0, S): cv2.polylines(m, [np.int32(q + (ox, oy))], False, 255, 2, cv2.LINE_AA)
        line |= m > 110
    bare = (at(gone) > 0) & (near > -.5) | lost & (near > 1); face = np.clip((near - 1.6) / 2.6, 0, 1) * ~bare; line &= ~bare & (near > 0)
    # heights, 0 to 1: the joints, the bed where one has gone, and each tile a little in or out and leaning
    fine = noise(512, 2); sink = at(rnd() ** 2 * .22 + (rnd() < .025) * -.10) ; lx, ly = at(r.normal(0, .055, (ny, nx))), at(r.normal(0, .055, (ny, nx))); top = .88 - sink + lx * (u / w - .5) * 2 + ly * (v / h - .5) * 2
    H = np.where(bare, .16 + .16 * fine + .05 * (np.sin(v * 1.1) > .3), .46 + .10 * fine); H = H * (1 - face) + top * face; H = np.where(line, H - .30, H); H = np.clip(cv2.GaussianBlur(H.astype(f32), (0, 0), .7), 0, 1)
    c = [np.array(q, f32) for q in colours]; C = np.where(((row + cx) % 2)[..., None] > 0, c[-1], c[0]) if floor else np.broadcast_to(c[0], (S, S, 3)).copy()
    tone = np.clip(r.normal(1, .085, (ny, nx)), .66, 1.22); tone[new] *= 1.22; warm = r.normal(0, .022, (ny, nx)) + .06 * new; C = C * at(tone)[..., None] * np.dstack([1 - at(warm), np.ones((S, S), f32), 1 + at(warm)])
    # crazing: a net of hairlines in some of the glazes, brown with age
    k = 1024; pt = r.integers(0, k, (5200, 2)); f = np.full((k, k), 255, np.uint8); f[pt[:, 1], pt[:, 0]] = 0; f = np.tile(f, (3, 3))[k - 64:2 * k + 64, k - 64:2 * k + 64]; _, lab = cv2.distanceTransformWithLabels(f, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); net = (cv2.morphologyEx(lab.astype(f32), cv2.MORPH_GRADIENT, np.ones((2, 2))) > 0)[64:-64, 64:-64]; net = np.tile(net, (4, 4)); old = at(np.clip(rnd() * 1.7 - .75, 0, 1)); C *= (1 - .22 * old * net)[..., None]
    mid = noise(24, 4); C *= (.88 + .20 * mid)[..., None]; dirt = np.clip((noise(6, 6) * .6 + damp * .55 - .52) * 2.1, 0, 1); edge = np.clip(1 - (near - 1) / 9, 0, 1); dirt = np.clip(dirt + .45 * edge * at(rnd()), 0, 1) * (1 - .6 * at(new))
    C = C * (1 - .42 * dirt[..., None]) + np.array((30, 48, 66), f32) * (.42 * dirt)[..., None]
    if not floor:                                                      # rust and worse, run down from where one is missing and from nowhere in particular
        q = cv2.resize(noise(96, 2), (1024, 1024)); q = q * .6 + .9 * cv2.resize((bare | line).astype(f32), (1024, 1024), interpolation=cv2.INTER_AREA); q = cv2.blur(np.tile(q, (3, 1)), (3, 151), anchor=(1, 150))[1024:2048]; q = np.clip((q - np.quantile(q, .87)) / (q.max() - np.quantile(q, .87)) * 1.6, 0, 1); q = up(q)[..., None]; C = C * (1 - .55 * q) + np.array((24, 42, 74), f32) * .55 * q
    G = np.array(grout, f32) * (.62 + .5 * fine[..., None]) * (.75 + .4 * mid[..., None]); C = C * face[..., None] + G * (1 - face[..., None]); bed = np.array((92, 104, 112), f32) * (.45 + .5 * fine[..., None]) * (.75 + .4 * mid[..., None]); C = np.where(bare[..., None], bed, C); C = np.where(line[..., None], C * .32, C)
    rim = lost & (far < 4) & (at(half) > 0) | knock & (np.hypot(u - qx, v - qy) + (e - .5) * 9 > bite * h * .38 - .5); C = np.where((rim & ~line)[..., None], C * .4 + np.array((150, 176, 190), f32) * .6, C)       # the pale clay where it broke
    z = H * 5.5; n = np.dstack([np.full_like(z, 2.2), np.roll(z, -1, 0) - np.roll(z, 1, 0), np.roll(z, 1, 1) - np.roll(z, -1, 1)]); n[..., 1] -= ly * 2; n[..., 2] -= lx * 2; n /= np.linalg.norm(n, axis=2, keepdims=True)
    R = (.30 if floor else .15) + at(rnd()) * .13 + .45 * dirt + .10 * mid + .10 * old * net; R = np.where((face < .5) | bare | line, .9, R)
    J = (cv2.IMWRITE_JPEG_QUALITY,); full = (cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444); b8 = lambda q: np.clip(q, 0, 255).astype(np.uint8)
    cv2.imwrite(f"{D}{name}Wide_B.jpg", b8(C + .5), (*J, 90)); cv2.imwrite(f"{D}{name}Wide_N.jpg", b8(n * 127.5 + 128), (*J, 92)); cv2.imwrite(f"{D}{name}Wide_R.jpg", b8(np.dstack([np.zeros_like(R), 1 - H, R]) * 255), (*J, 90, *full))
    cv2.imwrite(f"{D}{name}Wide_H.png", b8(cv2.resize(H, (2048, 2048), interpolation=cv2.INTER_AREA) * 255 + .5)); return f"{name}: {gone.mean():.1%} gone, {half.mean():.1%} broken, {crack.mean():.1%} cracked"


if __name__ == "__main__":
    cv2.setNumThreads(1)
    with ProcessPoolExecutor(3) as pool:
        for said in pool.map(draw, KINDS): print(said, flush=True)
