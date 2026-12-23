"""Turns the hand-made textures in Art/Source into material sets, and generates the few that are missing.
Tileable textures for the Delvers kit: BaseColor (B), Normal (N, DirectX/Unreal green) and Roughness (R).
Run: python3 Art/textures.py"""
import numpy as np, cv2, os
S = 1024; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Textures"); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(1831)
f = np.hypot(*np.meshgrid(np.fft.fftfreq(S) * S, np.fft.fftfreq(S) * S)); f[0, 0] = 1

def noise(lo, hi, slope=1.0, sx=1.0, sy=1.0):
    """Band-limited noise that tiles, 0..1. sx/sy stretch it."""
    fx, fy = np.meshgrid(np.fft.fftfreq(S) * S * sx, np.fft.fftfreq(S) * S * sy); r = np.hypot(fx, fy); r[0, 0] = 1
    a = np.where((r >= lo) & (r <= hi), r ** -slope, 0)
    n = np.fft.ifft2(np.fft.fft2(rng.standard_normal((S, S))) * a).real
    n = (n - n.mean()) / n.std(); return np.clip(.5 + n * .2, 0, 1)

def ramp(t, *cols):
    t = np.clip(t, 0, 1) * (len(cols) - 1); i = np.minimum(t.astype(int), len(cols) - 2); u = (t - i)[..., None]; c = np.array(cols, float); return c[i] * (1 - u) + c[i + 1] * u

def save(name, col, h, rough, depth):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * depth; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * depth
    n = np.dstack([-gx, -gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    srgb = np.where(col <= .0031308, col * 12.92, 1.055 * np.clip(col, 1e-6, 1) ** (1 / 2.4) - .055)
    w = lambda k, a: cv2.imwrite(f"{OUT}/T_{name}_{k}.png", (np.clip(a, 0, 1) * 255).astype(np.uint8))
    w("B", srgb[..., ::-1]); w("N", (n * .5 + .5)[..., ::-1]); w("R", np.clip(rough, .03, 1))

big, mid, fine = noise(1, 12, 1.2), noise(8, 60, 1.1), noise(40, 400, .7)
pits = np.clip((noise(25, 90, .4) - .68) * 5, 0, 1); drips = noise(2, 60, 1.0, .12, 1); wet = np.clip((noise(1, 9, 1.0) - .42) * 3, 0, 1)

def lin(p):
    a = cv2.resize(cv2.imread(p), (S, S), interpolation=cv2.INTER_AREA)[..., ::-1] / 255.; return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def blur(a, r): return cv2.GaussianBlur(cv2.copyMakeBorder(a, 96, 96, 96, 96, cv2.BORDER_WRAP), (0, 0), r)[96:-96, 96:-96]
def from_art(name, col, wetness, depth, rough=.62, unshine=0.):
    """Height is guessed from brightness: dark joints and hollows sit low. Painted highlights are pulled down so real lights make the shine."""
    if unshine:
        l = col.mean(2); base = blur(col, 14); k = np.clip((l - blur(l, 14) * 1.9) / (l + 1e-4), 0, 1)[..., None] * unshine; col = col * (1 - k) + base * k
    l = np.sqrt(col.mean(2)); h = .55 * (blur(l, 1.2)) + .9 * (blur(l, 5) - blur(l, 45)); h = (h - h.min()) / (np.ptp(h) + 1e-6)
    save(name, np.clip(col, 0, 1), h, np.clip(rough + .10 - wetness * (.25 + .75 * wet) + .25 * (.5 - h), .16, 1), depth * .5)
SRC = os.path.join(os.path.dirname(OUT), "Source") + "/"
from_art("Stone", lin(SRC + "Stone.png") * 1.15, .30, 11)



from_art("Slate", lin(SRC + "Slate.png"), .28, 11, .55)
from_art("Planks", lin(SRC + "Planks.png"), .25, 9)
from_art("Panel", lin(SRC + "Panel.png"), .22, 9, .5)
from_art("Plate", lin(SRC + "Plate.png"), .25, 9, .55)
from_art("Corrugated", lin(SRC + "Corrugated.png"), .25, 9, .55)
from_art("Cobble", lin(SRC + "Cobble.png"), .42, 13, .52, .9)
from_art("Flesh", lin(SRC + "Flesh.png"), .16, 10, .30, .8)
g = lin(SRC + "Growth.png"); red = np.clip(g[..., 0] - g[..., 1:].mean(2), 0, 1)[..., None]
from_art("Growth", g * 1.1 + red * np.array([3.2, .08, .06]), .1, 11, .24, .5)
from_art("Earth", lin(SRC + "Earth.png") * 1.1, .32, 11, .62, .4)
# Brick and mortar are close in tone, so the joints are found by position and by their flatter, greyer colour, then sunk
b = lin(SRC + "Brick.png"); y = np.arange(S)[:, None] * 1254 / S; tops = [4, 67, 129, 193, 256, 319, 383, 448, 513, 578, 643, 709, 775, 840, 903, 968, 1034, 1099, 1164, 1230]
wob = 5 * (blur(np.tile(noise(2, 14, 1.0), 1), 8) - .5); bed = sum(np.exp(-((y + wob - t) / 4.6) ** 2) for t in tops); l = np.sqrt(b.mean(2))
# upright joints: tall, thin, slightly lighter lines inside a course
v = blur(cv2.blur(l, (1, 21)), .8); ridge = np.clip((v - np.maximum(np.roll(v, 7, 1), np.roll(v, -7, 1))) * 26, 0, 1); perp = blur(ridge, 1.2) * (1 - bed)
# the art has almost no upright joints, so lay a proper bond over it: six bricks to the tile, every other course shifted half a brick
X = np.arange(S)[None, :] * 1254 / S; L = 1254 / 6; bond = np.zeros((S, S)); wx = 6 * (blur(np.tile(noise(2, 14, 1.0), 1), 8) - .5)
for i, t in enumerate(tops):
    row = ((y + wob - t) % 1254) < ((tops[(i + 1) % len(tops)] - t) % 1254); d = np.full((S, S), 1e3)
    for k in range(6): c = (k + .5 * (i % 2)) * L + rng.uniform(-9, 9); q = (X + wx - c + 627) % 1254 - 627; d = np.minimum(d, np.abs(q))
    bond = np.where(row, np.exp(-(d / 4.2) ** 2), bond)
joint = np.clip(np.maximum(bed, bond) + .25 * perp, 0, 1); hb = .8 * (1 - blur(joint, 1.0)) + .35 * blur(l, 1.2)
save("Brick", b * 2.1 * (1 - .5 * joint[..., None]) * (.85 + .3 * big[..., None]), hb, np.clip(.74 - .30 * wet * drips * 1.5 + .25 * joint, .2, 1), 2.6)
from_art("Iron", lin(SRC + "Iron.png") * .8, .22, 6, .56)
from_art("Glass", lin(SRC + "Glass.png") * .45, .06, .7, .30)
from_art("Window", lin(SRC + "Window.png") ** 1.25 * np.array([1.9, 1.15, .75]), .05, 3, .30)
from_art("BoneWeb", lin(SRC + "BoneWeb.png"), .2, 10, .42, .4)
from_art("BrickFlesh", lin(SRC + "BrickFlesh.png"), .25, 11, .5, .6)
from_art("IchorRock", lin(SRC + "IchorRock.png"), .15, 10, .6)
from_art("IchorFluid", lin(SRC + "IchorFluid.png"), .1, 5, .15, .9)
# The only surface the art set doesn't have yet
save("Cloth", ramp(.5 * big + .5 * drips, (.03, .004, .004), (.10, .010, .010), (.17, .022, .018)), .5 * mid + .3 * fine, .85 - .2 * wet, 1.6)
if __name__ == "__main__":  # canvas for the market, cloud for the surface
    weave = .5 + .5 * np.sin(np.arange(S) * 2 * np.pi / 6)[None, :] * np.sin(np.arange(S) * 2 * np.pi / 6)[:, None]; st = .6 * big + .4 * mid
    save("Canvas", ramp(st, (.10, .075, .045), (.27, .215, .145), (.42, .36, .26)) * (.85 + .15 * weave[..., None]), .3 * weave + .2 * mid, .82 + .1 * (mid - .5), .5)
    cl = noise(1, 40, 1.7, 1, 2.2); save("Sky", ramp(np.clip((cl - .2) * 1.5, 0, 1), (.075, .085, .10), (.19, .205, .225), (.36, .375, .39)), cl * 0, cl * 0 + 1, 0)
    for k in "BNR": cv2.imwrite(f"{OUT}/T_Vial_{k}.png", cv2.imread(f"{OUT}/T_RifleArt_{k}.png")) if os.path.exists(f"{OUT}/T_RifleArt_{k}.png") else None
