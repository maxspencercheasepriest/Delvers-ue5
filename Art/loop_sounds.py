"""Stand-in sounds for the hunt, the searching and the lift, made the same way as held_sounds.py.  python3 Art/loop_sounds.py"""
from held_sounds import *
def throat(sec, f0, f1, rough, breath, open_=(620, 1150, 2500)):
    """Something like a voice: a rough buzz and breath, through a mouth."""
    t = T(sec); f = np.linspace(f0, f1, len(t)) * (1 + .03 * np.sin(2 * np.pi * 5.3 * t) + rough * low(noise(sec), 40) * 3); p = 2 * np.pi * np.cumsum(f) / R; buzz = sum(np.sin(p * k + k) / k for k in range(1, 26)); x = buzz * (1 - breath) + noise(sec) * breath * 1.3; X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / R); return np.fft.irfft(X * sum(1 / (1 + ((q - c) / (90 + c * .10)) ** 2) / (1 + i) for i, c in enumerate(open_)), len(x))
def swell(n, a, b): t = np.linspace(0, 1, n); return np.minimum(1, t / a) * np.minimum(1, (1 - t) / b)
def hall(x, sec, g): n = len(x) + int(R * sec); w = noise(n / R + .01)[:n] * np.exp(-np.arange(n) / R * 4 / sec); w = low(w, 1800); L = 2 ** int(np.ceil(np.log2(2 * n))); y = np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(w, L), L)[:n]; out = y / np.abs(y).max() * g * np.abs(x).max(); out[:len(x)] += x; return out
if __name__ == "__main__":
    a, b = throat(1.1, 70, 62, .02, .82, (420, 1300, 2700)), throat(1.3, 58, 48, .03, .74, (360, 950, 2300)); x = np.zeros(int(R * 2.9)); at(x, a * swell(len(a), .5, .3), .05); at(x, b * swell(len(b), .2, .6), 1.35, 1.2); save("Hollow_Breath", x, .5)
    x = throat(1.7, 150, 96, .03, .28, (520, 1000, 2600)); save("Hollow_Call", hall(x * swell(len(x), .18, .5), 1.6, .5), .8)
    x = throat(.55, 210, 130, .06, .4, (800, 1500, 2900)); save("Hollow_Hurt", hall(x * swell(len(x), .04, .6), .6, .3), .8); x = throat(2.0, 140, 44, .05, .5, (560, 980, 2400)); save("Hollow_Die", hall(x * swell(len(x), .05, .75), 1.0, .3), .8)
    x = throat(2.4, 74, 40, .09, .6, (380, 820, 2100)); y = throat(2.4, 111, 57, .12, .5, (300, 700, 1700)); save("Hollow_Roar", np.tanh(hall((x / abs(x).max() + .7 * y / abs(y).max()) * swell(len(x), .10, .45), 2.2, .5) * 1.6), .95)
    t = T(1.6); x = low(noise(1.6), 150) * np.exp(-t * 7) * 9 + high(low(noise(1.6), 3800), 500) * np.exp(-t * 11) * 2.2; [at(x, clack((f, f * 1.7, f * 2.9), 30, .8), d, g) for f, d, g in ((310, .10, .5), (240, .27, .45), (420, .46, .3), (350, .71, .2))]; save("Hollow_Crash", np.tanh(hall(x, 1.6, .35)), .9)
    x = throat(.5, 95, 190, .05, .5, (700, 1300, 2800)); save("Hollow_Wind", x * swell(len(x), .5, .12), .75); t = T(.6); save("Hollow_Strike", low(noise(.6), 260) * np.exp(-t * 18) * 6 + np.sin(2 * np.pi * (62 * t + 5 * (1 - np.exp(-t * 30)))) * np.exp(-t * 13) * 3 + high(low(noise(.6), 5000), 900) * np.exp(-(t - .03) ** 2 * 2500) * 1.1, .9)
    for k in range(2):
        x = np.zeros(int(R * .85)); [at(x, high(low(noise(.12), 5200), 700 + 300 * k) * np.hanning(int(R * .12)) * rg.uniform(.3, 1), d) for d in np.sort(rg.uniform(0, .7, 7))]; [at(x, clack((f, f * 1.7), 60, .3), d, .35) for f, d in zip(rg.uniform(300, 1100, 3), rg.uniform(.05, .65, 3))]; save(f"Search_{k}", x, .4)
    x = np.zeros(int(R * .4)); at(x, high(low(noise(.18), 4200), 600) * np.hanning(int(R * .18)), 0, .8); at(x, clack((1700, 2600), 60, .3), .14, .5); save("Take", x, .4)
    x = np.zeros(int(R * .8)); [at(x, ring(.35, (3100 + 210 * i, 5200 + 90 * i, 7900), 15), .02 + .07 * i, .9 - .12 * i) for i in range(6)]; save("Coins", x, .4)
    x = np.zeros(int(R * 2.5)); [at(x, high(low(noise(.34), 5200), 1300) * np.hanning(int(R * .34)), d, .7) for d in (.05, .5, .95, 1.4)]; at(x, high(noise(.3), 1800) * np.exp(-T(.3) * 9) * np.hanning(int(R * .3)) * 2.5, 1.95); save("Bandage", x, .35)
    x = np.zeros(int(R * .7)); [at(x, np.sin(2 * np.pi * 46 * T(.22)) * np.exp(-T(.22) * 17) + low(noise(.22), 120) * np.exp(-T(.22) * 25) * 3, d, g) for d, g in ((0, 1), (.24, .7))]; save("Heart", x, .8)
    x = np.zeros(int(R * 2.4)); [at(x, ring(1.8, (640, 1290, 1935, 2710, 3480), 2.6), d) for d in (0, .42)]; save("Bell", x, .6)
    t = T(4.); x = low(noise(4.), 150) * 5 + sum(at(np.zeros(len(t)), clack((280 + 20 * (i % 3), 720, 1500), 34, .4), .21 * i, .8) for i in range(18)); x = x * swell(len(x), .06, .10); save("Winch", x, .6)
    t = T(1.5); x = high(low(noise(1.5), 3300), 600) * (np.exp(-(t - .30) ** 2 * 40) + .8 * np.exp(-(t - .98) ** 2 * 30)); save("Pant", x, .4)
    for k in range(3): t = T(.24); x = low(noise(.24), 420 + 90 * k) * np.exp(-t * 30) * 3 + high(low(noise(.24), 2600), 700) * np.exp(-(t - .05 - .01 * k) ** 2 * 2200) * .5; save("Pad_%d" % k, x, .5)   # bare and wet
    for k in range(2): t = T(.34); save("Thud_%d" % k, low(low(noise(.34), 170 + 30 * k), 260) * np.minimum(1, t * 90) * np.exp(-t * 17), .6)
    t = T(.34); save("Stab", high(low(noise(.34), 5200), 700) * np.exp(-(t - .11) ** 2 * 420), .5)
    t = T(1.4); save("Fuse", high(noise(1.4), 3000) * (.5 + .5 * low(np.abs(noise(1.4)), 30) / .3) * np.minimum(1, t * 12) * np.minimum(1, (1.4 - t) * 4) + at(np.zeros(len(t)), high(noise(.05), 2000) * np.hanning(int(R * .05)) * 3, 0), .3)
    t = T(2.6); x = low(noise(2.6), 110) * np.exp(-t * 2.6) * 9 + low(noise(2.6), 900) * np.exp(-t * 7) * 4 + high(noise(2.6), 1500) * np.exp(-t * 30) * 2 + np.sin(2 * np.pi * (44 * t + 7 * (1 - np.exp(-t * 18)))) * np.exp(-t * 4) * 3 + low(noise(2.6), 3000) * swell(len(t), .15, .7) * np.exp(-t * 2.4) * .5; save("Blast", np.tanh(hall(x, 1.8, .4) * .5), .95)
    x = np.zeros(int(R * 1.3)); [at(x, np.sin(2 * np.pi * (180 * T(.11) - 380 * T(.11) ** 2)) * np.hanning(int(R * .11)) + low(noise(.11), 900) * np.hanning(int(R * .11)), d) for d in (.18, .46, .74)]; at(x, high(noise(.05), 900) * np.exp(-T(.05) * 60) * 2, .02); save("Drink", x, .5)
    x = np.zeros(int(R * .8)); [at(x, clack((f, f * 1.9, f * 3.1), 48, .3), d, g) for f, d, g in ((1300, .03, .4), (1500, .12, .4), (900, .30, .5), (420, .46, 1.))]; save("Unlock", x, .55)
    t = T(.5); x = low(noise(.5), 700) * np.exp(-t * 26) * 5 + high(low(noise(.5), 5500), 1200) * np.exp(-t * 11) * (1 - np.exp(-t * 60)) + sum(at(np.zeros(len(t)), np.sin(2 * np.pi * (f * T(.07) + 900 * T(.07) ** 2)) * np.exp(-T(.07) * 60), d, .8) for f, d in ((420, .12), (560, .19), (690, .27))); save("Hit_Water", x, .6)
