"""How a window breaks: T_Shard_R.png. Red is one shade for each splinter, green is the cracks between them. It tiles.
  python3 Art/glass_art.py"""
import os
import cv2
import numpy as np
S, N = 512, 90
r = np.random.default_rng(1888)
at, shade = r.random((N, 2)) * S, r.random(N)
near = np.full((S, S), 1e9, np.float32); second = near.copy(); red = np.zeros((S, S), np.float32)
Y, X = np.mgrid[0:S, 0:S].astype(np.float32)
for (x, y), v in zip(at, shade):
    dx, dy = np.abs(X - x), np.abs(Y - y)
    d = np.hypot(np.minimum(dx, S - dx), np.minimum(dy, S - dy)).astype(np.float32)
    first = d < near
    second = np.where(first, near, np.minimum(second, d)); red = np.where(first, v, red); near = np.where(first, d, near)
green = np.clip(1.6 - (second - near) / 1.6, 0, 1)
out = np.dstack([np.zeros_like(red), green, red])                        # (OpenCV writes blue first)
cv2.imwrite(os.path.join(os.path.dirname(os.path.abspath(__file__)), "Textures", "T_Shard_R.png"), (out * 255 + .5).astype(np.uint8))
