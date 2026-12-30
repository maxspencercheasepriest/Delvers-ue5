"""T_Stains_B: soot, rust and the marks of water, with how strong each dot is in the alpha. Which is where: LOOKS in Content/Python/stains.py.
  python3 Art/stains_art.py"""
import os, sys
import cv2
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../Content/Python")
from stains import LOOKS
N, r = 2048, np.random.default_rng(88)


def noise(h, w, cx, cy, octaves=5):
    """Smooth random numbers from about -1 to 1, with cx lumps across and cy down."""
    q, s = np.zeros((h, w), np.float32), 0.
    for o in range(octaves):
        k = 2 ** o; q += cv2.resize(r.normal(0, .55, (cy * k + 2, cx * k + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * .55 ** o; s += .55 ** o
    return q / s


def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return np.asarray(a, np.float32) * (1 - t[..., None]) + np.asarray(b, np.float32) * t[..., None]
def edge(h, w):
    """1 in the middle, nothing at the rim, so that no picture ends in a line."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); return step(0, w * .1, np.minimum(x, w - 1 - x)) * step(0, w * .06, np.minimum(y, h - 1 - y))


def soot(h, w):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); up = 1 - y / h; x = x / w * 2 - 1 + noise(h, w, 2, 4, 3) * .16 * up
    wide = .24 + .60 * up ** .8; body = np.exp(-(x / wide) ** 2 * 1.5) * step(0, .07, up) * (1 - step(.3, 1, up)) ** .8
    a = body * (1 + .55 * noise(h, w, 5, 7) + .2 * noise(h, w, 40, 60, 3)); hot = np.exp(-(x / .1) ** 2 - ((up - .09) / .06) ** 2)      # scorched brown just over the flame
    return mix((.0025, .0023, .0021), (.022, .013, .008), np.clip(hot, 0, 1)), a * 1.35


def runs(h, w, many, thick, start=.05):
    """Streaks that start near the top, wander a little, and give out one after another."""
    a = np.zeros((h, w), np.float32); y = np.arange(h, dtype=np.float32); xs = np.arange(w, dtype=np.float32)[None]
    for _ in range(many):
        x0 = w * np.clip(r.normal(.5, .15), .17, .83); long = h * r.uniform(.25, .92) * (1 - 1.1 * abs(x0 / w - .5)); wide = w * thick * r.uniform(.35, 1.6)
        way = x0 + np.cumsum(cv2.GaussianBlur(r.normal(0, 1, (h, 1)).astype(np.float32), (1, 0), 14, sigmaY=14)[:, 0]) * w * .0016; t = y / long
        s = np.where(t < 1, np.clip(1 - t, 0, 1) ** .55, 0) * step(h * start * .3, h * start, y) * r.uniform(.45, 1); g = np.exp(-((xs - way[:, None]) / (wide * (1 + .5 * t[:, None]))) ** 2); a = 1 - (1 - a) * (1 - g * s[:, None])
    return a


def rust(h, w):
    a = runs(h, w, 17, .011); y, x = np.mgrid[0:h, 0:w].astype(np.float32); top = (y / h) / (.05 + .05 * (noise(h, w, 16, 1, 3) + 1)); pool = np.exp(-((x / w - .5) / .14) ** 2 - ((y / h - .08) / .05) ** 2) * (.55 + .6 * noise(h, w, 14, 20))
    a = np.clip(1 - (1 - a * .85) * (1 - np.clip(pool, 0, 1)), 0, 1) * step(.2, 1.1, top); a *= .85 + .75 * noise(h, w, 12, 9) + .4 * noise(h, w, 70, 14, 3); return mix((.20, .075, .022), (.075, .024, .010), np.clip(a * 1.1 - .1 + .4 * noise(h, w, 20, 14, 3), 0, 1)), a * 1.05


def water(h, w):
    a = runs(h, w, 13, .04, .02); y = np.mgrid[0:h, 0:w][0].astype(np.float32) / h; f = (a + .16 * noise(h, w, 9, 6)) * step(.0, .05 + .04 * noise(h, w, 12, 1, 3), y); body = step(.12, .5, f); rim = step(.08, .2, f) * (1 - step(.24, .4, f))          # damp and dirty inside, salts at the edge
    down = np.linspace(1, 0, h, dtype=np.float32)[:, None] ** .4
    c = mix(mix((.030, .026, .019), (.034, .042, .018), step(0, .6, noise(h, w, 4, 7))), (.33, .31, .26), rim * step(-.3, .4, noise(h, w, 14, 10))); return c, np.maximum(body * .8, rim * .6 * step(-.35, .45, noise(h, w, 8, 12, 4))) * down * (1 + .3 * noise(h, w, 30, 40, 3))


def about(h, w, wob=.13):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); x, y = x / w * 2 - 1, y / h * 2 - 1; return np.hypot(x, y) + wob * noise(h, w, 4, 4, 4) * 1.6


def soot_round(h, w):
    d = about(h, w); return np.full((h, w, 3), (.0025, .0023, .0021), np.float32), np.exp(-(d / .42) ** 2) * (1 + .5 * noise(h, w, 7, 7)) * 1.2


def rust_round(h, w):
    d = about(h, w); a = np.maximum(np.exp(-(d / .3) ** 2), .5 * np.exp(-((d - .5) / .07) ** 2)); return mix((.20, .075, .022), (.07, .024, .010), np.clip(a, 0, 1)), a * (1 + .6 * noise(h, w, 16, 16))


def ring(h, w):
    d = about(h, w, .17); a = .30 * (1 - step(.3, .8, d)); c = np.zeros((h, w), np.float32)                                                       # each wetting has left its own brown line
    for q in sorted(r.uniform(.22, .76, 4)): g = np.where(d < q, np.exp(-((q - d) / .085) ** 1.0 * 1.0), np.exp(-((d - q) / .012) ** 2)) * r.uniform(.5, .95); c = np.maximum(c, g)
    mid = np.exp(-(d / .2) ** 2) * step(-.1, .5, noise(h, w, 9, 9)); a = np.maximum(np.maximum(a, c * .85), mid * .9); return mix(mix((.060, .040, .021), (.150, .095, .043), c), (.012, .012, .010), mid), a * (1 + .3 * noise(h, w, 10, 10))


if __name__ == "__main__":
    out = np.zeros((N, N, 4), np.float32); draw = dict(Soot=soot, Rust=rust, Water=water, Ring=ring, SootRound=soot_round, RustRound=rust_round)
    for n, ((x, y, w, h), _, most, _) in LOOKS.items():
        w, h, x, y = (int(v * N) for v in (w, h, x, y)); c, a = draw[n.split("_")[0]](h, w); a = np.clip(a * edge(h, w), 0, 1) * most
        out[y:y + h, x:x + w] = np.concatenate([np.clip(c, 0, 1) ** (1 / 2.2), a[..., None]], -1)
    cv2.imwrite(HERE + "/Textures/T_Stains_B.png", (out[..., [2, 1, 0, 3]] * 255 + .5).astype(np.uint8))
