"""How deep the joints and hollows are, for the surfaces listed in Content/Python/relief.py. The heights are worked back out of
each surface's own bump picture, so the two always agree. White is the face of the stone, black is the deepest joint.
  python3 Art/height_art.py            writes T_*_H.png into Art/Textures. Run it after changing one of those surfaces' N pictures"""
import os, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../Content/Python")
import relief
T = HERE + "/Textures/T_"


def heights(name, metres, flat, size=relief.DOTS):
    n = cv2.imread(next(q for q in (f"{T}{name}_N.png", f"{T}{name}Wide_N.jpg") if os.path.exists(q))).astype(np.float32)[..., ::-1] / 127.5 - 1; z = np.maximum(n[..., 2], .15); gx, gy = -n[..., 0] / z, -n[..., 1] / z
    if len(gx) != size: gx, gy = (cv2.resize(q, (size, size), interpolation=cv2.INTER_AREA) for q in (gx, gy))
    fy, fx = np.fft.fftfreq(size)[:, None] * 2 * np.pi, np.fft.rfftfreq(size)[None] * 2 * np.pi; k = fx * fx + fy * fy; k[0, 0] = 1
    sx, sy = np.sin(fx), np.sin(fy); d = sx * sx + sy * sy; d = np.where(d < 1e-4, np.maximum(k, 1e-6), d)  # the pictures were made with a step of one dot either side
    h = np.fft.irfft2((-1j * sx * np.fft.rfft2(gx) - 1j * sy * np.fft.rfft2(gy)) / d * np.exp(-k * .9 ** 2 / 2), s=(size, size))
    # level it: each stone's face near the top whatever big swell it sits on, so only joints and hollows go in
    wide = max(8., .16 / metres * size); p = int(wide * 3); soft = lambda a, s: cv2.GaussianBlur(np.pad(a, p, mode="wrap").astype(np.float32), (0, 0), s)[p:-p, p:-p]
    h = h - .8 * soft(h, wide); lo, hi = np.percentile(h, (1.5, 80)); return np.clip((h - lo) / (hi - lo) * flat, 0, 1)


def write(name):
    metres, _, flat = relief.DEEP[name]; h = (heights(name, metres, flat) * 255 + .5).astype(np.uint8); cv2.imwrite(f"{T[:-2]}{relief.picture(name, 'H')}.png", h); return h


if __name__ == "__main__":
    for name in relief.DEEP:
        if name in relief.WIDE or name in relief.BIG: continue          # wide_art.py and great_wall.py make those
        write(name); print(name)
