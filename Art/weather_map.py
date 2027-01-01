"""Works out how each piece of the city has aged from where it stands, for Content/Python/weather.py. Run it after moving things in a map, or after new models.
  python3 Art/weather_map.py       writes Art/weather_lantern_row.tsv and Art/weather_surface.tsv (for each piece: how high its floor is, the water, growths and dripping pipes
                                   near it, how much plaster it still wears, how it leans), Art/Textures/T_Ground_R.png (every place where something meets the ground, seen from
                                   above) and Content/Python/ground_marks.py (where that picture lies)
  python3 Art/weather_map.py art   draws T_Weather_R.png, the stains and cracks everything is made of
Metres and Blender's directions in here, as in the layouts; what it writes is in Unreal's, cm and y the other way round."""
import math, os, sys, zlib
import cv2, numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + "/../Content/Python"]
import read_fbx as R, weather as W
MAPS = {"lantern_row": HERE + "/../Content/Data/underground_sound.tsv", "surface": HERE + "/surface_floor.tsv"}   # where you can stand
#        what each thing in a map does, by how its name starts (or by a word in it)
GROWTHS = ("Growth_", "Heart_Great", "Heart_Veins", "Ooze_Pool", "Wall_Overgrown", "Blight_"); GROWS = "_Growth"
WET = ("Canal_Ichor", "Sewer_Water", "Sewer_Pool", "Works_Water", "Do_Water", "Wy_Water", "Ga_Pond", *(f"Bl_Blood_{i}" for i in range(1, 15)))
PIPES = ("Pipe", "Downpipe", "Sewer_Main", "Ichor_Tank", "Boiler", "Tank_Large", "Wy_Main_")
PLASTERED = {"Int_": .75, "House_Room": .7, "Hall_": .6, "Te_House": .35, "Te_Doss": .5, "In_": .7, "Th_": .55, "Do_Customs": .6, "Do_House": .55, "Go_Block": .4, "Go_Governor": .7, "Wy_Mourners": .5, "St_Waiting": .6, "St_Booking": .6, "St_Tea": .6, "Wall_Broken": .3, "End_Pier": .4, "Out_Room": .4}
AIRY = ("Fx_", "Litter_", "Trace_", "Fit_", "Blight_", "Ooze_", "Blackout", "Papers", "Water", "Sky_", "Cobble_Back", "Cave_", "Canal_Ichor", "Sewer_Water", "Sewer_Pool", "Do_Water", "Wy_Water", "Ga_Pond", "Ga_Lily", "St_Litter", "Ex_Litter", "Do_Litter", "Ga_Litter", "In_Litter", "Go_Litter", "Th_Litter", "St_Ballast", "Te_Washing", "Break_")   # nothing here meets the ground, or it is all ground
ROOFS = ("Roof_", "House_Roof", "House_Gable", "Chimney"); SAG = 7.   # cm, at the most. Only ever down, so no gap opens over a wall
LEANS = {"Chimney": 1.1, "IchorLamp_PostDead": 2.2, "Gravestone": 3.5, "Tomb": 1.2, "Statue_Plinth": 0., "Ga_Urn": 1.6, "St_Semaphore": .8}   # degrees, either way
DOT = .1                                                                # metres to a dot of the ground picture while it is drawn


def rows(m):
    with open(f"{HERE}/{m}.tsv") as f: return [l.rstrip("\n") for l in f if l.startswith("mesh")]


def there(n): return os.path.exists(f"{HERE}/Meshes/SM_{n}.fbx")


def rand(*q): return zlib.crc32(repr(q).encode()) / 2 ** 32


def noise(x, y, seed=0):
    """Slow and smooth, 0 to 1."""
    i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); g = lambda a, b: rand("n", i + a, j + b, seed)
    return (g(0, 0) * (1 - u) + g(1, 0) * u) * (1 - v) + (g(0, 1) * (1 - u) + g(1, 1) * u) * v


class Piece:
    def __init__(s, row):
        q = row.split("\t"); s.row, s.name = row, q[1]; s.at = np.array([float(q[2]) / 100, -float(q[3]) / 100, float(q[4]) / 100]); s.yaw, s.k = -math.radians(float(q[5])), float(q[6]); s.c, s.s = math.cos(s.yaw), math.sin(s.yaw)
        if s.name == "Water": s.lo, s.hi = np.array([-40., -9, 0]), np.array([40., 9, 0])
        elif there(s.name): s.lo, s.hi = bounds(s.name)
        else: s.lo, s.hi = np.zeros(3), np.zeros(3)
    def out(s, p):
        p = np.asarray(p) * s.k; return np.stack([p[..., 0] * s.c - p[..., 1] * s.s, p[..., 0] * s.s + p[..., 1] * s.c, p[..., 2]], -1) + s.at
    def into(s, p):
        p = np.asarray(p) - s.at; return np.stack([p[..., 0] * s.c + p[..., 1] * s.s, -p[..., 0] * s.s + p[..., 1] * s.c, p[..., 2]], -1) / s.k
    def off(s, p):
        """How far some places are from the box round it, metres."""
        q = s.into(p); return np.linalg.norm(np.maximum(np.maximum(s.lo - q, q - s.hi), 0), axis=-1) * s.k
    def cm(s, p): x, y, z = s.into(p); return x * 100, -y * 100, z * 100


_b = {}
def bounds(n):
    if n not in _b: v = R.model(n)["v"]; _b[n] = (v.min(0).astype(float), v.max(0).astype(float))
    return _b[n]


def lumps(p):
    """A growth as a few balls: [(middle, how far it soaks)]."""
    if p.name == "Wall_Overgrown": return [(p.out([0, 0, 2.]), 3.4)]
    v = p.out(R.model(p.name)["v"]); k = np.floor(v / 5.).astype(int); got = []
    for c in np.unique(k, axis=0):
        q = v[(k == c).all(1)]
        if len(q) < 12: continue
        m = q.mean(0); r = float(np.percentile(np.linalg.norm(q - m, axis=1), 80)); got.append((m, min(r + 1.9, 6.)))
    return got


def weigh(m):
    """The numbers for every piece of one map."""
    P = [Piece(r) for r in rows(m)]; stand = np.array([l.split()[1:4] for l in open(MAPS[m]) if l[0] == "n"], float); tree = cKDTree(stand[:, :2])
    G = [q for p in P if (p.name.startswith(GROWTHS) or GROWS in p.name) and there(p.name) for q in lumps(p)]; g_at, g_r = np.array([q[0] for q in G]).reshape(-1, 3), np.array([q[1] for q in G]); g_tree = cKDTree(g_at) if len(G) else None
    wet = [p for p in P if p.name.startswith(WET)]; drips = []
    for p in P:
        if any(w in p.name for w in PIPES) and "Sewer_Water" not in p.name and there(p.name):
            v = R.model(p.name)["v"]; big = p.hi - p.lo; many = 1 if big.max() < 6 else 3
            for i in range(many):
                if rand(p.row, i) < .75: q = v[int(rand(p.row, i, "v") * len(v)) % len(v)]; q = v[np.argmin(((v[:, :2] - q[:2]) ** 2).sum(1) * 4 + v[:, 2] * .2)]; drips.append((p.out(q), .45 + .55 * rand(p.row, i, "r")))
    d_at = np.array([d[0] for d in drips]).reshape(-1, 3); out = []; none = 0
    for p in P:
        v = [0.] * W.FLOATS; v[0], v[1], v[2], v[29] = 1. if m == "lantern_row" else 2., W.NOWHERE, W.NOWHERE, p.at[2] * 100; mid = p.out((p.lo + p.hi) / 2); size = (p.hi - p.lo) * p.k; reach = math.hypot(*size[:2]) / 2
        # the floor: where somebody could stand, in front of it if it is a wall, under it, and not far below its foot
        near = stand[tree.query_ball_point(mid[:2], reach + 1.6)]
        if len(near):
            near = near[p.off(near * [1, 1, 0] + [0, 0, mid[2]]) < 1.6]; foot = p.at[2] + p.lo[2] * p.k
            if max(size[:2]) > 9.: near = near[(near[:, 2] > foot - 1.) & (near[:, 2] < foot + size[2] + .2)]   # a whole room, or a whole street of ground: the floor most of it has
            else:
                near = near[near[:, 2] < max(foot, p.at[2]) + .7]; front = p.into(near)[:, 1] < .1 if len(near) else near
                if size[1] < 1.6 and len(near) and front.any() and p.name.startswith(("Wall_", "Shop", "Door_", "Works_", "Hall_", "Pilaster", "Downpipe", "Ground_Arch", "House_")): near = near[front]
        if len(near):
            z = near[:, 2]
            if max(size[:2]) > 9.: b = np.round(z / .4); u, c = np.unique(b, return_counts=True); z = z[b == u[c.argmax()]].mean()
            else: z = z[z > z.max() - .5]; z = float(np.median(z))
            v[1] = (z - p.at[2]) / p.k * 100
        else: none += 1
        best = 0.
        for w in wet:
            if w is p or np.linalg.norm(w.at[:2] - mid[:2]) > reach + 45: continue
            top = w.at[2] + w.hi[2] * w.k; lo = p.at[2] + p.lo[2] * p.k
            if not lo - 1.2 < top < lo + size[2] + .6: continue
            corners = p.out(np.array([[x, y, 0] for x in np.linspace(p.lo[0], p.hi[0], 5) for y in np.linspace(p.lo[1], p.hi[1], 5)])) * [1, 1, 0] + [0, 0, w.at[2] + w.lo[2]]
            k = float(np.clip((5. - w.off(corners).min()) / 3., 0, 1))
            if k > best: best = k; v[2], v[3] = (top - p.at[2]) / p.k * 100, k
        if len(drips):
            d = np.linalg.norm(np.maximum(np.maximum(p.lo - p.into(d_at), p.into(d_at) - p.hi), 0)[:, :2], axis=1) * p.k; low = p.at[2] + p.lo[2] * p.k; c = np.flatnonzero((d < .9) & (d_at[:, 2] > low - .05) & (d_at[:, 2] < low + size[2] + 9.))
            for j, i in enumerate(c[np.argsort(d[c] + .05 * abs(d_at[c, 2] - mid[2]))][:2]): v[4 + 4 * j:8 + 4 * j] = [*p.cm(d_at[i]), drips[i][1] / p.k * 100]
        if g_tree:
            c = np.array(g_tree.query_ball_point(mid, float(np.linalg.norm(size)) / 2 + 7.), int)
            if len(c): d = p.off(g_at[c]) / g_r[c]; c, d = c[d < 1.25], d[d < 1.25]
            for j, i in enumerate(c[np.argsort(d)][:4] if len(c) else ()): v[12 + 4 * j:16 + 4 * j] = [*p.cm(g_at[i]), g_r[i] / p.k * 100]
        v[28] = next((k * (.55 + .75 * noise(p.at[0] / 14, p.at[1] / 14, 5)) for n, k in PLASTERED.items() if p.name.startswith(n)), 0.)
        lean = ()
        if p.name.startswith(ROOFS):                                    # one slow sag through every roof, so that neighbours still meet
            sag = lambda x, y: SAG * noise(x / 9., y / 9., 1) ** 1.3; e = 1.; a, b = (sag(p.at[0] + dx * e, p.at[1] + dy * e) - sag(p.at[0] - dx * e, p.at[1] - dy * e) for dx, dy in ((p.c, p.s), (-p.s, p.c)))
            lean = [-math.degrees(math.atan(a / 200)), -math.degrees(math.atan(b / 200)), sag(*p.at[:2])]   # (in Unreal more pitch lifts the +X end, and more roll drops the right hand side)
        most = next((k for n, k in LEANS.items() if p.name.startswith(n)), 0.)
        if most: lean = lean or [0., 0., 0.]; lean[0] += most * (rand(p.row, "a") * 2 - 1); lean[1] += most * (rand(p.row, "b") * 2 - 1)
        out.append(W.called(p.row) + "\t" + " ".join(f"{i}:{n:.6g}" for i, n in enumerate(np.round(v, 2)) if n) + "\t" + " ".join(f"{n:.2f}" for n in lean) + "\n")
    with open(f"{HERE}/weather_{m}.tsv", "w") as f: f.writelines(out)
    print(f"{m}: {len(P)} pieces, {none} with no floor under them, {len(G)} lumps of growth, {len(drips)} drips, {sum(' 3:' in o for o in out)} by water, {sum('12:' in o.split(chr(9))[1] for o in out)} going bad"); return P, stand


_s = {}
def sides(n):
    """Dots all over the steep sides of a model."""
    if n not in _s:
        m = R.model(n); a, b, c = (m["v"][m["t"][:, i]] for i in range(3)); x = np.cross(b - a, c - a); L = np.linalg.norm(x, axis=1); ok = (L > 1e-7) & (abs(x[:, 2]) < .8 * L); a, b, c, L = a[ok], b[ok], c[ok], L[ok]
        many = np.ceil(L / 2 / .06 ** 2 / 2.2).astype(int) + 1; i = np.repeat(np.arange(len(a)), many); r = np.random.default_rng(1); u, w = r.random((2, len(i), 1)).astype(np.float32); f = u + w > 1; u, w = np.where(f, 1 - u, u), np.where(f, 1 - w, w); _s[n] = a[i] + (b[i] - a[i]) * u + (c[i] - a[i]) * w
    return _s[n]


def ground(P, stand, lo, hi):
    """Two floors, one over the other: how close each dot is to something standing on it, and how high it is."""
    n = np.ceil((hi - lo) / 1.).astype(int); g = np.floor(stand[:, :2] - lo).astype(int); z = stand[:, 2]; tree = cKDTree(stand / [8, 8, 1.5]); size = tree.query_ball_point(stand / [8, 8, 1.5], 1., return_length=True); H = np.full((2, n[1], n[0]), np.nan)
    order = np.lexsort((-size, g[:, 0], g[:, 1]))
    for i in order:
        x, y = g[i]
        for k in (0, 1):
            if np.isnan(H[k, y, x]): H[k, y, x] = z[i]; break
            if abs(H[k, y, x] - z[i]) < 1.5: break
    out = []
    for k in (0, 1):
        no = np.isnan(H[k]); far, (iy, ix) = ndimage.distance_transform_edt(no, return_indices=True); H[k] = H[k][iy, ix] if not no.all() else 0; H[k][far > 3.] = -999
        lo_, hi_ = ndimage.minimum_filter(H[k], 3), ndimage.maximum_filter(np.where(H[k] < -900, -999, H[k]), 3); out.append((H[k], (lo_ > -900) & (hi_ - lo_ < .22)))
    k = round(1 / DOT); hit = np.zeros((2, n[1] * k, n[0] * k), np.uint8)
    for p in P:
        if p.name.startswith(AIRY) or "Cave" in p.name or not there(p.name): continue
        v = p.out(sides(p.name)); x, y = ((v[:, i] - lo[i]) / DOT for i in (0, 1)); x, y = x.astype(int), y.astype(int); ok = (x >= 0) & (y >= 0) & (x < hit.shape[2]) & (y < hit.shape[1]); x, y, z_ = x[ok], y[ok], v[ok, 2]
        for j in (0, 1): h, flat = out[j]; up = z_ - h[y // k, x // k]; q = flat[y // k, x // k] & (up > .05) & (up < .32); hit[j, y[q], x[q]] = 1
    got = []
    for j in (0, 1):
        d = cv2.distanceTransform(1 - hit[j], cv2.DIST_L2, 5) * DOT if hit[j].any() else np.full(hit[j].shape, 9., np.float32); got.append(np.clip(.72 * np.exp(-np.maximum(d - .06, 0) / .13) + .46 * np.exp(-d / .60), 0, 1)); got.append(np.kron(out[j][0].astype(np.float32), np.ones((k, k), np.float32)))
    return got


def picture(under, over):
    """Both maps on one picture: the square goes where there is nothing of the Delve."""
    side = 819.2; N = 8192; lo = np.floor(under[1][:, :2].min(0)) - 6; hi = np.ceil(under[1][:, :2].max(0)) + 6; a = ground(*under, lo, hi); lo2 = np.floor(over[1][:, :2].min(0)) - 6; hi2 = np.ceil(over[1][:, :2].max(0)) + 6; b = ground(*over, lo2, hi2)
    assert max(hi - lo) < side, "the city has outgrown its picture: make side bigger, and size in the shader follows"
    full = [np.zeros((N, N), np.float32), np.full((N, N), -99., np.float32), np.zeros((N, N), np.float32), np.full((N, N), -99., np.float32)]
    for f, q in zip(full, a): f[:q.shape[0], :q.shape[1]] = q
    used = cv2.resize((np.maximum(full[1], full[3]) > -30).astype(np.uint8), (1024, 1024), interpolation=cv2.INTER_AREA); h, w = (int(np.ceil(s / 8)) + 4 for s in b[0].shape); free = cv2.boxFilter(used.astype(np.float32), -1, (w, h), anchor=(0, 0), normalize=False, borderType=cv2.BORDER_CONSTANT)[:1024 - h, :1024 - w]; y, x = np.unravel_index(free.argmin(), free.shape); assert free[y, x] < .5, "no room for the square"
    y, x = y * 8 + 16, x * 8 + 16
    for f, q in zip(full, b): f[y:y + q.shape[0], x:x + q.shape[1]] = q
    # Unreal's y runs the other way, and the first line of a picture is where y is 0
    full = [f[::-1] for f in full]; D = DOT; low, high = -30., 80.
    place = lambda o, px, py: ((-(o[0] - px * D) / side) % 1., ((o[1] - py * D + side) / side) % 1.)       # what to add to where you are / side
    e = lambda z: np.clip((z - low) / (high - low) * 255 + .5, 1, 255); img = np.dstack([full[2] * 255, e(full[1]), full[0] * 255, e(full[3])]).astype(np.uint8)
    cv2.imwrite(HERE + "/Textures/T_Ground_R.png", img, (cv2.IMWRITE_PNG_COMPRESSION, 9))
    with open(HERE + "/../Content/Python/ground_marks.py", "w") as f: f.write(f'"""Where Art/Textures/T_Ground_R.png lies on the maps. Written by Art/weather_map.py."""\nGROUND = {{"size": ({side * 100!r}, {side * 100!r}), "Delve": ({place(lo, 0, 0)[0]:.7f}, {place(lo, 0, 0)[1]:.7f}), "Square": ({place(lo2, x, y)[0]:.7f}, {place(lo2, x, y)[1]:.7f}), "low": {low * 100!r}, "high": {high * 100!r}}}\n')
    print("the ground:", (hi - lo).tolist(), "m, the square at", (x, y), f"{(full[0] > .5).sum() * D * D:.0f} and {(full[2] > .5).sum() * D * D:.0f} square metres of corners")


def art():
    """Red: slow blotches. Green: what runs down a wall. Blue: how readily it flakes. The last: clumps of moss. It comes round again without a seam."""
    N = 2048; m = __import__("cave_textures").Maker(N, 77); r = np.random.default_rng(8); up = lambda a: np.clip((a - np.percentile(a, 2)) / np.ptp(np.percentile(a, (2, 98))), 0, 1)
    even = lambda a: (np.argsort(np.argsort(a[::4, ::4].ravel())).reshape(N // 4, N // 4) / (N * N / 16)).astype(np.float32)
    level = lambda a: np.interp(a, np.quantile(a, np.linspace(0, 1, 65)), np.linspace(0, 1, 65)).astype(np.float32)      # as much of every shade
    blot = level(.55 * m.warp(m.noise(4, 1.7), .05) + .30 * m.noise(13, 1.5) + .15 * m.noise(50, 1.2))
    f = np.fft.fft2(r.normal(size=(N, N))); ky, kx = np.fft.fftfreq(N)[:, None] * N, np.fft.fftfreq(N)[None] * N; run = np.fft.ifft2(f * np.exp(-(ky / 5.) ** 2) * np.exp(-(kx / 210.) ** 2) / (1 + (abs(kx) / 26.) ** 1.0)).real; run = up(run); gate = level(m.warp(m.noise(6, 1.4), .04)); run = np.clip(run * 1.25 - .45 + .55 * gate, 0, 1)
    # flakes: cells with ragged edges, a few big ones and many small
    def cells(k):
        p = r.random((k, 2)); p = np.vstack([p + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]); v = np.tile(r.random(k), 9); y, x = np.mgrid[0:N // 2, 0:N // 2] / (N / 2); wx, wy = (cv2.resize(m.noise(24, 1.1), (N // 2, N // 2)) - .5) * .05, (cv2.resize(m.noise(27, 1.1), (N // 2, N // 2)) - .5) * .05; d, i = cKDTree(p).query(np.stack([y + wy, x + wx], -1).reshape(-1, 2), 1, workers=-1); return cv2.resize(v[i].reshape(N // 2, N // 2).astype(np.float32), (N, N))
    flake = level(.62 * level(m.warp(m.noise(5, 1.6), .06)) + .16 * cells(420) + .12 * cells(2600) + .10 * m.noise(120, 1.0))
    clump = level(.45 * m.noise(9, 1.5) + .35 * m.noise(60, 1.1) + .20 * m.noise(260, .8))
    cv2.imwrite(HERE + "/Textures/T_Weather_R.png", (np.dstack([flake, run, blot, np.clip(clump, .01, 1)]) * 255 + .5).astype(np.uint8), (cv2.IMWRITE_PNG_COMPRESSION, 9))


if __name__ == "__main__":
    if "art" in sys.argv: art()
    else: picture(weigh("lantern_row"), weigh("surface"))
