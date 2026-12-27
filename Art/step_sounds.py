"""Stand-in footsteps for each kind of ground, made from noise and ringing tones: Step_Wood_0 to 3, and so on. Which material makes which is
Content/Python/ground.py's business. A recording of the same name in Art/MySounds wins over these.  python3 Art/step_sounds.py"""
import numpy as np
import held_sounds as H
from held_sounds import T, R, low, high, noise, ring, at, save
H.rg = np.random.default_rng(31)


def grit(sec, many, lo, hi, until):
    """A scatter of tiny crunches."""
    x = np.zeros(int(R * sec))
    for d in np.sort(H.rg.uniform(.005, until, many)):
        n = H.rg.uniform(.006, .022); at(x, high(low(noise(n), hi), lo) * np.hanning(int(R * n)), d, H.rg.uniform(.25, 1.))
    return x


def heel_toe(sec, make, gap, toe):
    """A step is two sounds: the heel, then the rest of the foot."""
    x = np.zeros(int(R * sec)); at(x, make(1.), 0.); at(x, make(1.12), gap, toe); return x


if __name__ == "__main__":
    for k in range(4):
        f = 1. + .07 * (k - 1.5); gap = .075 + .008 * k
        def wood(p): t = T(.2); return ring(.2, (118 * f * p, 236 * f * p, 415 * f * p), 30) * 1.3 + low(noise(.2), 700) * np.exp(-t * 48) * 2.2 + high(low(noise(.2), 3200), 900) * np.exp(-t * 130) * .5
        save("Step_Wood_%d" % k, heel_toe(.32, wood, gap, .45), .42)
        def metal(p): t = T(.42); return ring(.42, (287 * f * p, 731 * f * p, 1240 * f * p, 2110 * f * p), 13) * .8 + low(noise(.42), 420) * np.exp(-t * 40) * 2.2 + high(noise(.42), 2200) * np.exp(-t * 190) * .4
        save("Step_Metal_%d" % k, heel_toe(.55, metal, gap, .4), .40)
        t = T(.3); x = low(noise(.3), 210 * f) * np.exp(-t * 32) * 3.; x = x / np.abs(x).max() * .8; g = grit(.3, 26, 1100, 6500, .17); save("Step_Earth_%d" % k, x + g / np.abs(g).max() * .7, .36)
        def tile(p): t = T(.16); return ring(.16, (980 * f * p, 1830 * f * p, 3020 * f * p), 85) * .8 + low(noise(.16), 340) * np.exp(-t * 48) * 2.4 + high(noise(.16), 2600) * np.exp(-t * 260) * .6
        save("Step_Tile_%d" % k, heel_toe(.27, tile, gap, .5), .38)
        t = T(.26); x = low(noise(.26), 170 * f) * np.exp(-t * 30) * 3.; x = x / np.abs(x).max(); y = low(high(noise(.26), 500), 1500) * np.exp(-(t - .07) ** 2 * 900); save("Step_Cloth_%d" % k, x + y / np.abs(y).max() * .22, .24)
        t = T(.4); x = low(noise(.4), 260 * f) * np.exp(-t * 26) * 3.; x = x / np.abs(x).max() * .8                 # the foot sinks in, then comes away with a suck
        w = np.sin(2 * np.pi * np.cumsum(190 * f + 900 * np.maximum(0., t - .1)) / R) * np.exp(-(t - .2) ** 2 * 420) * .35; y = high(low(noise(.4), 2300), 450) * np.exp(-(t - .17) ** 2 * 330); save("Step_Flesh_%d" % k, x + w + y / np.abs(y).max() * .5, .40)
