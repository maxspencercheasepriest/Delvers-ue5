"""What bullets leave behind: T_FxMarks_B and _N, small marks, four across and eight down in the order of ROWS in Content/Python/impacts.py, and
T_FxSplats_B and _N, big ones, two by two (three splashes of blood and a scorch). Each is worked out as a dent, so its light and shade come from the same numbers as its colour.
  python3 Art/impact_art.py"""
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "Content", "Python"))
import impacts as I

OUT, C, BIG = os.path.join(HERE, "Textures"), 256, 512
r = np.random.default_rng(577)


def noise(n, cells, octaves=4, stretch=1):
    """Smooth random numbers about 0, roughly from -1 to 1. stretch: how much longer than wide the lumps are."""
    q, s = np.zeros((n, n), np.float32), 0.
    for o in range(octaves):
        k = cells * 2 ** o
        q += cv2.resize(r.normal(0, .5, (max(2, k // stretch) + 1, k + 1)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC) * .5 ** o
        s += .5 ** o
    return q / s


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def round_(n, rough, points=0, sharp=0.):
    """How far each dot is from the middle, 1 at the edge of the picture, with an uneven outline. points, sharp: corners knocked out of it."""
    y, x = (np.mgrid[0:n, 0:n].astype(np.float32) + .5) / n * 2 - 1
    d, a = np.hypot(x, y), np.arctan2(y, x)
    d = d * (1 + rough * noise(n, 5))
    if points:
        at, out = np.sort(r.uniform(0, 2 * np.pi, points)), r.uniform(1 - sharp, 1 + sharp, points)
        d = d / np.interp(a % (2 * np.pi), np.r_[at[-1] - 2 * np.pi, at, at[0] + 2 * np.pi], np.r_[out[-1], out, out[0]]).astype(np.float32)
    return d, a, x, y


def mix(a, b, k):
    return a * (1 - k[..., None]) + np.asarray(b, np.float32) * k[..., None]


def cracks(n, many, start, longest, wide):
    q = np.zeros((n * 2, n * 2), np.uint8)
    for _ in range(many):
        a, far = r.uniform(0, 2 * np.pi), r.uniform(.45, 1.) * longest
        p, d = np.array([np.cos(a), np.sin(a)]) * start, start
        while d < far:
            a += r.normal(0, .28)
            new = p + np.array([np.cos(a), np.sin(a)]) * .05
            w = max(1, round(wide * 2 * (1 - d / far)))
            cv2.line(q, *[tuple(int(v) for v in (c + 1) * n) for c in (p, new)], 255, w, cv2.LINE_AA)
            p, d = new, d + .05
    return cv2.resize(q, (n, n), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def chipped(fresh, pale, size, points, rough, crack, k):
    """Stone, brick and tile: a broken-out dish with a deep hole in the middle and pale dust round it."""
    d, a, x, y = round_(C, rough, points, .30)
    grain = noise(C, 24, 3)
    dish, hole = 1 - step(size * .55, size, d), 1 - step(size * .20, size * .36, d)
    lines = cracks(C, crack, size * .8, .92, 1.6) * (1 - dish) if crack else np.zeros_like(d)
    dust = (1 - step(size * .8, .95, np.hypot(x, y) * (1 + .25 * noise(C, 6)))) * .34
    c = mix(np.broadcast_to(np.float32(pale), (C, C, 3)), fresh, dish)
    c = c * (1 + .28 * grain)[..., None]
    c = mix(mix(c, (14, 12, 11), hole * .92), (10, 9, 8), lines * .9)
    h = -dish * 5 - hole * 9 + dish * grain * 3.2 - lines * 2
    return c, np.clip(np.maximum(np.maximum(dish * 1.6, lines * .85), dust), 0, 1), h


def wood(k):
    """A hole, with the grain (up and down) torn open above and below it."""
    d, a, x, y = round_(C, .10)
    grain, fibre = noise(C, 10, 3), cv2.GaussianBlur(np.repeat(r.normal(0, 1, (1, C)).astype(np.float32), C, 0), (0, 0), 1.1)
    reach = np.interp(x[0], np.linspace(-1, 1, 44), np.abs(r.normal(.30, .24, 44)) + .04).astype(np.float32)
    other = np.interp(x[0], np.linspace(-1, 1, 44), np.abs(r.normal(.30, .24, 44)) + .04).astype(np.float32)
    thin = np.exp(-(x / .24) ** 2)
    torn = step(1.0, .72, np.abs(y) / (np.where(y > 0, reach, other) * 2.1 * thin + .10)) * step(.40, .10, np.abs(x) + .10 * noise(C, 12))
    hole = step(.19, .13, d * (1 + .12 * fibre))
    c = np.broadcast_to(np.float32((150, 108, 66)), (C, C, 3)) * (1 + .20 * fibre + .15 * grain)[..., None]
    c = mix(c, (52, 32, 18), step(.42, .18, d) * .75)
    c = mix(c, (8, 6, 5), hole)
    return c, np.clip(np.maximum(torn, hole), 0, 1), -torn * 2.5 + torn * fibre * 2.6 - hole * 10


def metal(k):
    """A dent with bright bare metal where the paint and rust came off, or a hole punched clean through."""
    d, a, x, y = round_(C, .10, 8, .10)
    scratch = np.abs(np.sin(a * r.integers(5, 9) + 7 * noise(C, 3))) ** 5 * (.5 + .5 * np.sin(a * 2 + r.uniform(0, 6)))
    bare = step(.40, .27, d * (1 + .22 * noise(C, 9))) + step(.72, .34, d) * scratch * .5
    dent, hole = step(.34, .05, d), step(.17, .13, d) * (k % 2)
    ring = np.exp(-((d - .33) / .05) ** 2)
    c = np.broadcast_to(np.float32((150, 146, 138)), (C, C, 3)) * (1 + .20 * noise(C, 30, 2))[..., None]
    c = mix(mix(c, (58, 54, 50), dent * .7), (6, 6, 6), hole)
    c = mix(c, (34, 24, 18), step(.36, .46, d) * .55)
    return c, np.clip(np.maximum(bare, hole), 0, 1), ring * 3 - dent * 8 - hole * 6


def earth(k):
    d, a, x, y = round_(C, .30, 9, .22)
    lump = noise(C, 14, 4)
    pit, rim = step(.44, .10, d), np.exp(-((d - .46) / .11) ** 2)
    c = np.broadcast_to(np.float32((50, 38, 28)), (C, C, 3)) * (1 + .5 * lump)[..., None]
    c = mix(c, (15, 11, 8), pit * .85)
    return c, np.clip(step(.80, .42, d + .25 * lump), 0, 1), rim * 4 - pit * 8 + lump * 3


def flesh(k):
    d, a, x, y = round_(C, .22, 7, .25)
    wet = noise(C, 9, 3)
    lips, hole = np.exp(-((d - .26) / .09) ** 2), step(.25, .15, d)
    run = step(.10, .03, np.abs(x + .05 * noise(C, 3) - r.uniform(-.06, .06))) * step(-.05, .1, y) * step(r.uniform(.6, .9), .3, y)
    c = np.broadcast_to(np.float32((74, 17, 17)), (C, C, 3)) * (1 + .35 * wet)[..., None]
    c = mix(mix(c, (36, 7, 8), step(.30, .60, d) * .8), (12, 2, 3), hole)
    return c, np.clip(np.maximum(step(.62, .36, d), run * .9), 0, 1), lips * 6 - hole * 8 + wet


def scrape(k):
    """Two scrapes where something glanced off, going up the picture, then two holes in cloth."""
    d, a, x, y = round_(C, .10)
    if k < 2:
        fibre = cv2.GaussianBlur(np.repeat(r.normal(0, 1, (1, C)).astype(np.float32), C, 0), (0, 0), 1.6)
        w = .13 * step(-.88, -.45, y) * step(.92, -.1, y) + .004
        cut = step(1.25, .7, np.abs(x + .05 * noise(C, 5)) / w * (1 - .3 * fibre) + .9 * noise(C, 12)) * step(.9, .5, np.abs(y) + .25 * noise(C, 9))
        c = np.broadcast_to(np.float32((98, 92, 84)), (C, C, 3)) * (1 + .25 * noise(C, 26, 2) + .16 * fibre)[..., None]
        c = mix(c, (36, 34, 32), step(.045, .01, np.abs(x)) * step(-.7, -.2, y) * .7)
        return c, np.clip(cut, 0, 1), -cut * 5 + cut * fibre
    fray = np.abs(np.sin(a * 7 + 9 * noise(C, 5))) * .13 * (.6 + noise(C, 4))
    hole = step(.24, .17, d - fray)
    c = np.broadcast_to(np.float32((44, 36, 30)), (C, C, 3)) * (1 + .3 * noise(C, 40, 2))[..., None]
    return mix(c, (6, 5, 5), hole), np.clip(np.maximum(hole, step(.44, .2, d - fray) * .65), 0, 1), -hole * 7


def blood(k):
    """A splash: a thick middle, tongues thrown out of it, drops beyond those, and runs down from the wettest places."""
    n, q = BIG, np.zeros((BIG * 2, BIG * 2), np.uint8)
    at = lambda x, y: (int((x + 1) * n), int((y + 1) * n))
    for _ in range(44):
        a, d = r.uniform(0, 2 * np.pi), abs(r.normal(0, .19))
        cv2.circle(q, at(d * np.cos(a), d * np.sin(a)), int(n * r.uniform(.02, .10)), 255, -1, cv2.LINE_AA)
    heading = r.uniform(0, 2 * np.pi, 5)                               # most of it goes a few ways, not evenly all round
    for _ in range(58):
        a, far = r.choice(heading) + r.normal(0, .42), .16 + min(.68, r.exponential(.24))
        w = n * r.uniform(.006, .022)
        for t in np.linspace(.06, far, 160):                           # a tongue, narrower as it goes and pinched here and there
            cv2.circle(q, at(t * np.cos(a), t * np.sin(a)), max(1, round(w * (1 - .75 * t / far) * (1 + .3 * np.sin(t * 31 + a * 9)))), 255, -1, cv2.LINE_AA)
        far += r.uniform(0, .05)
        cv2.ellipse(q, at(far * np.cos(a), far * np.sin(a)), (int(n * r.uniform(.010, .030)), int(n * r.uniform(.006, .014))), np.degrees(a), 0, 360, 255, -1, cv2.LINE_AA)
    for _ in range(150):
        a, d = r.uniform(0, 2 * np.pi), min(.93, abs(r.normal(.5, .22)))
        cv2.circle(q, at(d * np.cos(a), d * np.sin(a)), max(1, int(n * r.exponential(.005))), 255, -1, cv2.LINE_AA)
    m = cv2.resize(q, (n, n), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)                       # a rough wall pulls its outline about
    m = cv2.remap(m, x + 9 * noise(n, 14, 4), y + 9 * noise(n, 14, 4), cv2.INTER_LINEAR)
    m = np.clip(m * (1.15 + .55 * noise(n, 50, 2)) - .12 * (1 - cv2.GaussianBlur(m, (0, 0), 5)), 0, 1)
    thick = cv2.GaussianBlur(m, (0, 0), 7) * m
    c = mix(np.broadcast_to(np.float32((66, 8, 9)), (n, n, 3)), (24, 3, 4), np.clip(thick * 1.1, 0, 1)) * (1 + .15 * noise(n, 12))[..., None]
    return c, np.clip(m * (.72 + .3 * thick), 0, 1), cv2.GaussianBlur(m, (0, 0), 3) * 5


def scorch(k):
    d, a, x, y = round_(BIG, .20)
    ray = (np.abs(np.sin(a * 11 + 6 * noise(BIG, 3))) ** 2) * .5 + (np.abs(np.sin(a * 27 + 9 * noise(BIG, 4))) ** 3) * .3
    soot = step(.95, .12, d + .30 * (1 - ray) * step(.1, .5, d) + .10 * noise(BIG, 20))
    pit = step(.26, .06, d + .08 * noise(BIG, 12))
    c = mix(np.broadcast_to(np.float32((15, 13, 12)), (BIG, BIG, 3)), (46, 41, 36), pit * .6) * (1 + .4 * noise(BIG, 40, 2))[..., None]
    edge = step(1., .88, np.hypot(x, y))
    return c, np.clip(soot * .95, 0, 1) * edge, -pit * 9 + pit * noise(BIG, 26) * 9


DRAW = {"Stone": lambda k: chipped((112, 105, 94), (104, 98, 88), .44, 11, .20, 5, k), "Brick": lambda k: chipped((112, 66, 48), (100, 72, 60), .48, 9, .22, 3, k),
        "Tile": lambda k: chipped((150, 138, 120), (120, 114, 104), .36, 7, .10, 11, k), "Wood": wood, "Metal": metal, "Earth": earth, "Flesh": flesh, "Scrape": scrape}


def sheet(name, cells, across, size):
    down = len(cells) // across
    B, N = np.zeros((down * size, across * size, 4), np.uint8), np.zeros((down * size, across * size, 3), np.uint8)
    for i, (c, a, h) in enumerate(cells):
        y, x = np.mgrid[0:size, 0:size]
        a = a * np.clip(np.minimum(np.minimum(x, y), size - 1 - np.maximum(x, y)) / (size * .05) - .3, 0, 1)    # nothing at the very edge, so that neighbours don't show from afar
        gx, gy = cv2.Sobel(h.astype(np.float32), -1, 1, 0, scale=.125 * C / 128), cv2.Sobel(h.astype(np.float32), -1, 0, 1, scale=.125 * C / 128)
        n = np.dstack([-gx, -gy, np.ones_like(gx)])                    # (Unreal's green points down the picture, as DirectX has it)
        n /= np.linalg.norm(n, axis=2, keepdims=True)
        at = np.s_[(i // across) * size:(i // across + 1) * size, (i % across) * size:(i % across + 1) * size]
        B[at] = np.dstack([np.clip(c, 0, 255)[..., ::-1], a * 255]).round()
        N[at] = ((n * .5 + .5)[..., ::-1] * 255).round()
    cv2.imwrite(f"{OUT}/T_Fx{name}_B.png", B)
    cv2.imwrite(f"{OUT}/T_Fx{name}_N.png", N)


if __name__ == "__main__":
    sheet("Marks", [DRAW[n](k) for n in I.ROWS for k in range(4)], 4, C)
    sheet("Splats", [blood(0), blood(1), blood(2), scorch(0)], 2, BIG)
