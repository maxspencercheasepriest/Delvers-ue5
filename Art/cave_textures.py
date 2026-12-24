"""The cave's own surfaces: wet flesh, old bone and glowing sac. Every picture repeats without a seam.
  python3 Art/cave_textures.py        writes T_CaveFlesh, T_CaveBone and T_CaveSac (colour, bumps, roughness) into Art/Textures"""
import os, sys
import cv2, numpy as np
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Textures")
f32 = np.float32


class Maker:
    def __init__(s, n, seed):
        s.n, s.r = n, np.random.default_rng(seed); s.y, s.x = np.mgrid[0:n, 0:n].astype(f32)
    def noise(s, cells, fall=1.9, sx=1., sy=1.):
        """Smooth repeating noise, 0 to 1. cells: how many swellings across. sx, sy: more than 1 draws it out that way."""
        n = s.n; fy, fx = np.fft.fftfreq(n)[:, None] * n * sy, np.fft.rfftfreq(n)[None] * n * sx; k = np.hypot(fx, fy); a = np.where(k < cells * .5, 0, (np.maximum(k, 1e-6) / cells) ** -(fall + 1)) * (k > 0)
        q = np.fft.irfft2(np.fft.rfft2(s.r.standard_normal((n, n))) * a, s=(n, n)).astype(f32); q /= q.std() * 5; return np.clip(q + .5, 0, 1)
    def ridge(s, cells, thin, **k):
        """Raised branching lines."""
        return np.clip(1 - np.abs(s.noise(cells, **k) - .5) * thin, 0, 1)
    def warp(s, img, by, cells=4):
        a, b = s.noise(cells, 2.2) - .5, s.noise(cells, 2.2) - .5; return cv2.remap(img, (s.x + a * by * s.n) % s.n, (s.y + b * by * s.n) % s.n, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    def dots(s, count):
        """Distance to the nearest of some scattered points, 0 at a point, about 1 half way to the next."""
        n, p = s.n, s.n // 4; m = np.full((n, n), 255, np.uint8); m[s.r.integers(0, n, count), s.r.integers(0, n, count)] = 0; d = cv2.distanceTransform(np.pad(m, p, mode="wrap"), cv2.DIST_L2, 5)[p:-p, p:-p]; return np.clip(d / (n / count ** .5) * 1.4, 0, 1)
    def soft(s, img, r): p = int(r * 4) + 2; return cv2.GaussianBlur(np.pad(img, p, mode="wrap"), (0, 0), r)[p:-p, p:-p]
def ease(a, b, t): t = np.clip((t - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): t = t[..., None]; return np.asarray(a, f32) * (1 - t) + np.asarray(b, f32) * t


def save(name, colour, height, rough, bump):
    """colour is linear light, 0 to 1."""
    gx, gy = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * bump, (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * bump; nz = 1 / np.sqrt(gx * gx + gy * gy + 1)
    N = np.dstack([-gx * nz, -gy * nz, nz]) * .5 + .5; c = np.clip(colour, 0, 1); c = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)
    b8 = lambda q: (np.clip(q, 0, 1) * 255 + .5).astype(np.uint8)
    for k, q in (("B", c[..., ::-1]), ("N", N[..., ::-1]), ("R", rough)): cv2.imwrite(f"{OUT}/T_{name}_{k}.png", b8(q))


def flesh():
    m = Maker(2048, 11); n = m.n / 2048
    folds = m.warp(m.ridge(7, 3.2, fall=1.6), .06); fine = m.warp(m.ridge(26, 2.8, fall=1.5), .02); fibre = m.warp(m.noise(60, 1.2, sx=6), .09); lump = m.noise(5, 1.7)
    vein = m.warp(m.ridge(5, 16, fall=2.4), .05, 7); small = m.warp(m.ridge(13, 15, fall=2.4), .03, 11); vein, small = ease(.35, 1, vein), ease(.4, 1, small) * ease(.35, .65, m.noise(4))
    pores = m.dots(5200); pits = 1 - ease(.05, .34, pores); pits *= .6 * ease(.55, .8, m.noise(6)); fat = ease(.58, .76, m.noise(6, 1.4)) * ease(.2, .7, m.dots(2600))
    h = .55 * lump + .85 * folds ** 1.6 + .14 * fine + .07 * fibre + .20 * vein + .09 * small + .10 * fat - .12 * pits; deep = ease(-.10, .16, h - m.soft(h, 26 * n))
    c = mix((.15, .016, .017), (.40, .050, .040), deep * (.45 + .55 * fibre)); c = mix(c, (.52, .15, .105), ease(.7, 1, folds) * .22 * fine); c = mix(c, (.34, .13, .065), fat * .38); c = mix(c, (.085, .010, .030), vein * .75); c = mix(c, (.16, .012, .022), small * .7); c = mix(c, (.03, .003, .004), pits * .8)
    c *= (.72 + .56 * m.noise(3, 1.8))[..., None]
    wet = m.noise(8, 1.5); save("CaveFlesh", c, m.soft(h, .8), .34 + .28 * wet + .14 * (1 - deep) + .10 * fat + .06 * fibre, 17)


def bone():
    m = Maker(1024, 23); grain = m.warp(m.noise(70, 1.1, sx=1, sy=9), .02); lump = m.noise(6, 1.7); crack = ease(.55, 1, m.warp(m.ridge(6, 26, fall=2.2, sy=2.5), .05, 9)); p = m.warp(m.dots(700), .02, 20); pits = .55 * (1 - ease(.04, .34, p)) * ease(.52, .75, m.noise(4))
    stain = ease(.42, .72, m.warp(m.noise(4, 1.6), .08)); h = .6 * lump + .16 * grain - .30 * crack - .34 * pits
    c = mix((.42, .33, .215), (.27, .175, .095), grain); c = mix(c, (.17, .045, .025), stain * .75); c = mix(c, (.035, .010, .008), np.maximum(crack, pits) * .85); save("CaveBone", c, m.soft(h, .7), .34 + .26 * grain + .12 * stain, 22)


def sac():
    m = Maker(1024, 37); vein = ease(.35, 1, m.warp(m.ridge(4, 15, fall=2.4), .06, 6)); small = ease(.4, 1, m.warp(m.ridge(11, 13, fall=2.4), .04, 9)); cloud = m.warp(m.noise(4, 1.6), .08); cell = m.dots(420); fibre = m.warp(m.noise(34, 1.1, sy=9), .05, 4); sinew = ease(.55, 1, m.warp(m.ridge(8, 9, fall=2., sy=6), .05, 4))
    c = mix((.55, .065, .010), (1., .36, .055), ease(.3, .75, cloud)); c = mix(c, (1., .52, .14), (1 - ease(.1, .5, cell)) * .5); c = c * (.55 + .8 * fibre)[..., None]; c = mix(c, (.13, .008, .004), np.maximum(vein * .92, np.maximum(small * .6, sinew * .7))); save("CaveSac", c, m.soft(.3 * cloud + .3 * vein + .12 * small + .3 * sinew + .22 * fibre, .8), .24 + .14 * cloud + .1 * vein + .12 * fibre, 22)


def sacskin():
    """The skin of a sac: thin, milky and wet, with veins branching in it. Its R picture is how much you can't see through it."""
    m = Maker(1024, 61); vein = ease(.42, 1, m.warp(m.ridge(4, 13, fall=2.4), .06, 6)); small = ease(.45, 1, m.warp(m.ridge(10, 14, fall=2.4), .04, 9)); net = ease(.5, 1, m.warp(m.ridge(26, 9, fall=2.2), .02, 11)); cloud = m.warp(m.noise(4, 1.5), .08); fibre = m.warp(m.noise(30, 1.1, sy=7), .05, 4)
    c = mix((.46, .20, .085), (.60, .36, .19), ease(.3, .75, cloud)); c = c * (.7 + .5 * fibre)[..., None]; c = mix(c, (.30, .045, .025), net * .4); c = mix(c, (.095, .018, .022), np.maximum(vein * .95, small * .75))
    save("SacSkin", c, m.soft(.3 * cloud + .14 * fibre + .5 * vein + .26 * small + .06 * net, .8), np.clip(.06 + .20 * ease(.45, .8, cloud) + .10 * fibre + .12 * net + .42 * small + .62 * vein, 0, .92), 16)


def growth():
    """Sick sinew: long fibres running up the picture, and over a good part of them a thin wet skin with swollen veins under it, pink, bruised and shot with blood."""
    m = Maker(2048, 71); n = m.n / 1024; bend = lambda q: m.warp(q, .035, 3)
    bundle, thread, hair = bend(m.ridge(9, 2.6, fall=1.4, sy=7)), bend(m.noise(38, 1.1, sy=14)), bend(m.noise(95, 1., sy=18)); split = ease(.62, 1, bend(m.ridge(7, 12, fall=2., sy=5))) * ease(.4, .62, m.noise(4)); knot = ease(.66, .85, m.noise(7, 1.5, sy=2))
    h = .62 * bundle + .42 * thread + .20 * hair + .3 * knot - .75 * split; deep = ease(-.16, .2, h - m.soft(h, 14 * n)); low = m.soft(h, 7 * n)
    c = mix((.030, .006, .008), (.24, .038, .034), deep * (.45 + .55 * thread)); c = mix(c, (.33, .11, .075), ease(.7, .98, thread) * deep * .4); c = mix(c, (.010, .002, .003), split * .85)
    # the skin: where it is, what it hides, and the torn edge of it
    where = m.warp(m.noise(4, 1.35), .05, 9); skin = ease(.44, .50, where); lip = ease(.41, .46, where) * (1 - ease(.48, .54, where)); vein = ease(.3, 1, m.warp(m.ridge(4, 8, fall=2.3), .07, 6)); small = ease(.4, 1, m.warp(m.ridge(10, 11, fall=2.3), .05, 9)); net = ease(.45, 1, m.warp(m.ridge(24, 9, fall=2.2), .03, 14))
    pale = mix((.50, .165, .135), (.60, .30, .235), ease(.35, .65, m.noise(5, 1.5))); pale = mix(pale, (.15, .042, .075), ease(.5, .72, m.noise(5, 1.4)) * .85); pale = mix(pale, (.33, .045, .035), ease(.56, .76, m.noise(7, 1.4)) * .75)   # membrane, bruise, blood
    pale = mix(pale, (.24, .025, .025), net * .45); pale = mix(pale, (.085, .040, .115), np.maximum(vein * .95, small * .8)); pale = pale * (.65 + .6 * m.noise(60, 1.2))[..., None]
    c = mix(c, (.10, .018, .040), np.maximum(vein * .7, small * .5)); c = mix(c, pale, skin * .88); c = mix(c, (.38, .20, .12), lip * .45)
    h = h * (1 - .72 * skin) + .72 * skin * low + .20 * skin + .16 * lip + (.62 * vein + .34 * small + .09 * net) * (.4 + .6 * skin)
    wet = ease(.40, .62, m.noise(5, 1.5)); save("Growth", c * 1.05, m.soft(h, 1.), np.clip(.46 - .22 * wet + .12 * (1 - deep) * (1 - skin) + .08 * hair - .12 * skin, .10, 1), 30)


def rock():
    """Wet black slate, split in layers, with thin seams of ichor in it."""
    m = Maker(2048, 53); n = m.n / 2048; bed = m.warp(m.noise(9, 1.5, sx=.6, sy=1.3), .06); chip = 1 - m.warp(m.dots(900), .05, 14); fine = m.noise(90, 1.0); lump = m.noise(6, 1.6); split = ease(.5, 1, m.warp(m.ridge(5, 20, fall=2.2), .04, 9)); seam = ease(.62, 1, m.warp(m.ridge(4, 20, fall=2.4), .07, 8)) * ease(.52, .7, m.noise(3))
    h = .7 * lump + .40 * bed + .42 * m.soft(np.floor(chip * 4 + bed * 3 + lump * 3) / 5, 2.2) + .08 * fine - .35 * split; deep = ease(-.10, .12, h - m.soft(h, 22 * n)); c = mix((.028, .027, .030), (.150, .142, .140), deep * (.5 + .5 * fine)); c = mix(c, (.10, .055, .035), ease(.55, .8, m.noise(4, 1.5)) * .5); c = mix(c, (.006, .005, .005), split * .8)
    wet = ease(.45, .7, m.noise(5, 1.5)); save("CaveRock", c, m.soft(h, .8), .72 - .42 * wet + .1 * fine, 26)


def cloud():
    """One soft grey cloud picture, for smoke and mist."""
    m = Maker(512, 71); a = m.warp(m.noise(4, 1.5), .10); b = m.warp(m.noise(11, 1.3), .05); cv2.imwrite(f"{OUT}/T_FxCloud_R.png", (np.clip(ease(.22, .80, .68 * a + .32 * b), 0, 1) * 255 + .5).astype(np.uint8))


def puff():
    """Three soft puffs of smoke, one in each colour, thick in the middle and gone well before the edge."""
    m = Maker(512, 83); r = np.hypot(m.x / 256 - 1, m.y / 256 - 1); out = []
    for k in range(3): n = m.warp(.46 * m.noise(3, 1.7) + .30 * m.noise(8, 1.3) + .24 * m.noise(22, 1.1), .16, 4); edge = r + (m.noise(3, 1.8) - .5) * .55; out.append(cv2.GaussianBlur((ease(1.0, .05, edge) * (.15 + 1.35 * n) * ease(.98, .66, r)).astype(f32), (0, 0), 1.6))
    cv2.imwrite(f"{OUT}/T_FxPuff_R.png", (np.clip(np.dstack(out), 0, 1) * 255 + .5).astype(np.uint8))
def ripple():
    """Small waves crossing each other on still water, for the sewers: only their slope matters."""
    m = Maker(1024, 71); h = sum(m.warp(m.noise(c, 1.2), .03, 5) * k for c, k in ((7, 1.), (15, .5), (34, .22))); s = m.soft(h, 1.6) * 34
    dx, dy = (np.roll(s, -1, 1) - np.roll(s, 1, 1)) / 2, (np.roll(s, -1, 0) - np.roll(s, 1, 0)) / 2; q = np.sqrt(dx * dx + dy * dy + 1); cv2.imwrite(OUT + "/T_Ripple_N.png", (np.dstack([1 / q, -dy / q, -dx / q]) * 127.5 + 127.5).astype(np.uint8))
if __name__ == "__main__":
    for f in [globals()[n] for n in sys.argv[1:]] or (flesh, bone, sac, sacskin, growth, rock, cloud, puff, ripple): f()  # or only the ones named
