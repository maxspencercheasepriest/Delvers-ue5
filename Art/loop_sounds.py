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
    for k in range(2):   # glass underfoot, and a board that gives
        x = np.zeros(int(R * .7)); [at(x, ring(.16, (f, f * 1.47, f * 2.09), 38), d, g) for f, d, g in zip(rg.uniform(2600, 5200, 16), np.sort(rg.uniform(0, .34, 16)), rg.uniform(.2, .8, 16))]; at(x, high(noise(.2), 2600) * np.exp(-T(.2) * 16), .01, .9); at(x, high(noise(.12), 3200) * np.exp(-T(.12) * 24), .20 + .05 * k, .6); save("Glass_%d" % k, x, .55)
        t = T(.95); f = (215 + 60 * k) * (1 + .32 * np.sin(np.pi * t / .95) + .05 * low(noise(.95), 14) * 6); p = 2 * np.pi * np.cumsum(f) / R; x = np.tanh(4 * np.sin(p + 2.2 * np.sin(p * .125))) * (.35 + .65 * np.abs(np.sin(2 * np.pi * (17 + 5 * k) * t))) * swell(len(t), .25, .5); save("Creak_%d" % k, low(high(x, 260), 2400) + np.concatenate([low(noise(.12), 300) * np.exp(-T(.12) * 30) * 2, np.zeros(len(t) - len(T(.12)))]), .5)
    x = np.zeros(int(R * 2.4)); [at(x, clack((f, f * 1.63, f * 2.71, f * 3.9), 26, .5), d, g) for f, d, g in zip(rg.uniform(900, 1900, 34), np.sort(2.0 * rg.random(34) ** 1.6), np.linspace(1, .15, 34))]; save("Chain", x, .55)
    x = np.zeros(int(R * 3.4))   # crows: harsh calls over a clatter of wings
    for i, d in enumerate((.02, .30, .62, .95, 1.5, 2.1)): t = T(.30); f = (560 + 50 * (i % 3)) * (1 - .22 * t / .3); p = 2 * np.pi * np.cumsum(f * (1 + .10 * low(noise(.3), 90) * 4)) / R; y = np.tanh(3 * (np.sin(p) + .8 * np.sin(2 * p) + .6 * np.sin(3 * p))) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 88 * t))); at(x, high(low(y, 3800), 700) * swell(len(t), .12, .4), d, .9 - .1 * i)
    for i in range(26): at(x, low(noise(.09), 1500) * np.hanning(len(T(.09))) * 2.2, .05 + .095 * i, .8 * (1 - i / 30))
    save("Crows", x, .75)
    # the train: the lever in the signal box, a whistle down the tunnel, wheels, the engine working, brakes and steam
    x = np.zeros(int(R * 2.6)); [at(x, clack((f, f * 1.8, f * 3.2), 34, .7), d, g) for f, d, g in ((520, .02, .6), (310, .34, 1.), (760, .40, .5))]; [at(x, ring(1.2, (1180, 2360, 3310, 4720), 4.), d, .45) for d in (.85, 1.15)]; save("Train_Lever", x, .7)
    t = T(2.6); f = 1 + .012 * np.exp(-t * 6) - .02 * np.maximum(0, t - 2.0); p = 2 * np.pi * np.cumsum(f) / R; x = sum(g * np.sin(p * k + .15 * np.sin(2 * np.pi * 6 * t)) for k, g in ((466, 1.), (587, .8), (698, .7), (932, .3), (1174, .22))) * .5 + high(low(noise(2.6), 3600), 500) * .35; save("Train_Whistle", hall(x * swell(len(x), .05, .16), 2.6, .7), .8)
    t = T(3.); x = low(noise(3.), 95) * 7 + low(noise(3.), 260) * 1.6 + np.sin(2 * np.pi * 34 * t) * .5; [at(x, low(clack((150, 310), 30, .3), 700), d, 1.1) for d in (.4, .62, 1.6, 1.82, 2.5)]; save("Train_Rumble", x * swell(len(x), .3, .35), .7)
    for k in range(2): t = T(.62); x = (high(low(noise(.62), 2100 + 300 * k), 160) * 1.6 + low(noise(.62), 240) * 4) * np.minimum(1, t * 60) * np.exp(-t * (8.5 + k)); save("Train_Chuff_%d" % k, x, .75)
    t = T(4.8); f = 2350 - 260 * t / 4.8 + 30 * low(noise(4.8), 9) * 8; p = 2 * np.pi * np.cumsum(f) / R; x = (np.sin(p) + .6 * np.sin(1.503 * p) + .35 * np.sin(2.01 * p)) * (.6 + .4 * low(np.abs(noise(4.8)), 18)) * .5 + high(low(noise(4.8), 5200), 1500) * .3 + low(noise(4.8), 140) * 3; x = x * swell(len(x), .3, .12); at(x, low(noise(.3), 160) * np.exp(-T(.3) * 14) * 9, 4.4); save("Train_Brakes", hall(x, 1.4, .3), .65)
    t = T(2.8); x = high(noise(2.8), 1400) * np.minimum(1, t * 25) * np.exp(-t * 1.5) + low(noise(2.8), 500) * np.exp(-t * 3) * 1.2; save("Train_Steam", x * np.minimum(1, (2.8 - t) * 2), .5)
    # the great heart: one slow thump and a softer one, close and wet, and then the bottom of it, as it comes through half a mile of rock
    def beat(f, d, g, wet):
        t = T(.95); y = np.sin(2 * np.pi * (f * t + 1.6 * (1 - np.exp(-t * 16)))) * np.minimum(1, t * 26) * np.exp(-t * d) + .45 * np.sin(2 * np.pi * (2.02 * f * t + 1.2 * (1 - np.exp(-t * 20)))) * np.minimum(1, t * 30) * np.exp(-t * d * 1.5); return g * (y + wet * high(low(noise(.95), 420), 90) * np.exp(-(t - .10) ** 2 * 160) * 1.6)
    x = np.zeros(int(R * 3.0)); at(x, beat(44, 6.5, 1., .5), 0); at(x, beat(52, 8.5, .62, .35), .46); at(x, low(noise(1.4), 300) * swell(int(R * 1.4), .4, .5) * .5, .62); save("Beat_Near", hall(x, 1.4, .30), .85)
    x = np.zeros(int(R * 3.0)); at(x, beat(41, 4.2, 1., 0), 0); at(x, beat(47, 5.2, .6, 0), .46); save("Beat_Far", low(np.tanh(hall(x, 2.2, .55) * 1.6), 170), .8)
    for k in range(4):   # wading: the foot goes in, the water closes, and drips fall off the boot
        x = np.zeros(int(R * .75)); t = T(.3); at(x, low(noise(.3), 520 + 90 * k) * np.minimum(1, t * 45) * np.exp(-t * 15) * 4, 0); t = T(.42); at(x, high(low(noise(.42), 3600 - 300 * k), 500) * np.minimum(1, t * 14) * np.exp(-t * 9) * 1.5, .05 + .015 * k)
        for d in np.sort(rg.uniform(.16, .62, 6)): t = T(.05); f = rg.uniform(520, 1250); at(x, np.sin(2 * np.pi * (f * t + 1500 * t ** 2)) * np.exp(-t * 75), d, rg.uniform(.15, .45))
        save("Wade_%d" % k, x, .55)
    x = np.zeros(int(R * 1.1)); t = T(.6); at(x, low(noise(.6), 420) * np.minimum(1, t * 50) * np.exp(-t * 9) * 6 + high(low(noise(.6), 4200), 600) * np.minimum(1, t * 25) * np.exp(-t * 6) * 1.6, 0)
    for d in np.sort(rg.uniform(.2, 1., 12)): t = T(.05); f = rg.uniform(480, 1300); at(x, np.sin(2 * np.pi * (f * t + 1500 * t ** 2)) * np.exp(-t * 75), d, rg.uniform(.15, .5))
    save("Wade_In", x, .6)
