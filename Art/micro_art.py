"""The grain you only see with your nose to it: small bump pictures laid over every surface on top of its own, so that nothing goes soft close up. Which surface has which: MICRO in Content/Python/relief.py.
  python3 Art/micro_art.py       writes T_Micro*_N"""
import os, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from cave_textures import Maker
n = 1024; yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)


def grit(m): pits = np.clip((m.noise(120, .8) - .64) * 5, 0, 1); return .55 * m.noise(90, .7) + .35 * m.noise(26, 1.2) - .8 * pits          # stone, brick, plaster, rust
def brushed(m):                                                         # long fine scratches along the metal, and a few that cross them
    h = .7 * m.noise(260, .5, sx=60.) + .4 * m.noise(120, .7, sx=24.); r = np.random.default_rng(8); s = np.zeros((n, n), np.uint8)
    for _ in range(90):
        p = r.integers(0, n, 2); a = r.normal(0, .35) + (r.random() < .2) * 1.2; q = p + np.array((np.cos(a), np.sin(a))) * r.uniform(60, 420)
        for ox in (-n, 0, n):
            for oy in (-n, 0, n): cv2.line(s, (int(p[0] + ox), int(p[1] + oy)), (int(q[0] + ox), int(q[1] + oy)), int(r.integers(60, 200)), 1, cv2.LINE_AA)
    return h - s / 255. * .5
def weave(m): k = 2 * np.pi * 64 / n; over = np.sign(np.sin(xx * k / 2) * np.sin(yy * k / 2)); return .30 * (np.abs(np.sin(xx * k / 2)) * (over > 0) + np.abs(np.sin(yy * k / 2)) * (over < 0)) * (.75 + .5 * m.noise(30)) + .12 * m.noise(200, .6)
def grain(m): return .6 * m.noise(110, .7, sx=22.) + .25 * m.noise(40, 1., sx=12.) + .1 * m.noise(200, .5)   # wood, along the board
def glaze(m): return .8 * m.noise(9, 1.8) + .25 * m.noise(40, 1.6) - .5 * np.clip((m.noise(150, .8) - .72) * 8, 0, 1)      # orange peel, and pinholes


if __name__ == "__main__":
    for i, (f, up) in enumerate(((grit, 5.), (brushed, 3.2), (weave, 6.), (grain, 4.5), (glaze, 4.))):
        h = f(Maker(n, 70 + i)).astype(np.float32) * up; v = np.dstack([np.ones_like(h), np.roll(h, -1, 0) - np.roll(h, 1, 0), np.roll(h, 1, 1) - np.roll(h, -1, 1)]); v /= np.linalg.norm(v, axis=2, keepdims=True)
        print(f.__name__, "lean", round(float(np.degrees(np.arccos(v[..., 0])).mean()), 1)); cv2.imwrite(f"{HERE}/Textures/T_Micro{f.__name__.title()}_N.png", (v * 127.5 + 128).clip(0, 255).astype(np.uint8))
