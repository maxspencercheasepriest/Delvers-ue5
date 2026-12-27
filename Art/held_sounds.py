"""Plain stand-in sounds, made from noise and ringing tones: the shot, the lever, a round going in, an empty chamber, footsteps.  python3 Art/held_sounds.py"""
import os, wave, numpy as np
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Sounds"); R = 44100; rg = np.random.default_rng(7)
T = lambda s: np.arange(int(R * s)) / R
def low(x, f): 
    X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / R); return np.fft.irfft(X / (1 + (q / f) ** 4), len(x))
def high(x, f): return x - low(x, f)
def noise(s): return rg.normal(0, 1, int(R * s))
def ring(s, fs, d): t = T(s); return sum(np.sin(2 * np.pi * f * t + i) * np.exp(-t * d * (1 + .3 * i)) / (1 + .5 * i) for i, f in enumerate(fs))
def at(out, x, t, g=1.): i = int(t * R); n = min(len(x), len(out) - i); out[i:i + n] += g * x[:n]; return out
REAL = set(l[2:].split(":")[0] for l in open(OUT + "/CREDITS.md") if l.startswith("- ")) if os.path.exists(OUT + "/CREDITS.md") else set()  # real recordings have taken these places (free_sounds.py): don't write over them
def save(n, x, peak):
    if n in REAL: return
    x = x / np.abs(x).max() * peak; x[-400:] *= np.linspace(1, 0, 400); w = wave.open(f"{OUT}/{n}.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x * 32767).astype("<i2").tobytes()); w.close()
def clack(fs, d=55, g=.5): t = T(.16); return ring(.16, fs, d) * .5 + high(noise(.16), 1800) * np.exp(-t * 170) * g + low(noise(.16), 500) * np.exp(-t * 60) * 1.5
def shot():
    t = T(2.6); x = high(noise(2.6), 900) * np.exp(-t * 70) * 1.6 + low(noise(2.6), 700) * np.exp(-t * 14) * 5 + np.sin(2 * np.pi * (46 * t + 9 * (1 - np.exp(-t * 26)))) * np.exp(-t * 11) * 3.2
    x = np.tanh(x * 1.2); wet = low(noise(2.6), 1300) * np.exp(-t * 2.6); L = 2 ** int(np.ceil(np.log2(2 * len(x)))); w = np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(wet, L), L)[:len(x)]; x = x + w / np.abs(w).max() * .42                                                # the street answering
    for d, g in ((.21, .22), (.37, .14), (.61, .09)): x = at(x, low(x[:int(R * .5)].copy(), 900), d, g)
    return x
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    save("Shot", shot(), .95)
    x = np.zeros(int(R * .45)); at(x, clack((1450, 2310, 3720)), 0, .6); at(x, clack((880, 1730, 2950), 40), .17); save("Lever_Open", x, .5)
    x = np.zeros(int(R * .4)); at(x, clack((1900, 3100), 70), 0, .5); at(x, clack((690, 1540, 2600), 38), .13); save("Lever_Shut", x, .6)
    x = np.zeros(int(R * .35)); at(x, high(noise(.12), 2500) * np.hanning(int(R * .12)) * .25, 0); at(x, clack((2700, 4100), 80, .3), .13); save("Round_In", x, .35)
    x = np.zeros(int(R * .9)); [at(x, ring(.4, (3900 + 70 * i, 6350, 8900), 16 + 6 * i), d, g) for i, (d, g) in enumerate(((.02, 1), (.22, .5), (.35, .3), (.44, .16)))]; save("Case_Drop", x, .22)
    save("Dry", clack((2100, 3300), 90), .3)
    t = T(.5); x = low(noise(.5), 900) * np.exp(-t * 38) * 4 + high(noise(.5), 2600) * np.exp(-t * 60); [at(x, high(noise(.03), 1500) * np.exp(-T(.03) * 160), d, g) for d, g in ((.09, .5), (.14, .3), (.2, .35), (.29, .2), (.36, .12))]; save("Hit_Stone", x, .7)
    t = T(.35); save("Hit_Wood", ring(.35, (190, 410, 735), 34) * 1.6 + low(noise(.35), 1500) * np.exp(-t * 55) * 2.5 + high(noise(.35), 1500) * np.exp(-t * 90) * .5, .7)
    t = T(.9); save("Hit_Metal", ring(.9, (612, 1430, 2275, 3910), 7) + high(noise(.9), 1200) * np.exp(-t * 90), .7)
    x = high(noise(.8), 3000) * np.exp(-T(.8) * 50); [at(x, ring(.25, (r, r * 1.52, r * 2.1), 26), d, g) for r, d, g in zip(rg.uniform(2600, 6200, 16), np.sort(rg.uniform(0, .5, 16)), np.linspace(.6, .12, 16))]; save("Hit_Glass", x, .6)
    t = T(.3); save("Hit_Soft", low(noise(.3), 320) * np.exp(-t * 24), .6)
    t = T(.8); f = 2600 * np.exp(-t * 1.5) + 90 * np.sin(2 * np.pi * 31 * t); save("Glance", np.sin(2 * np.pi * np.cumsum(f) / R) * np.exp(-t * 4.5) * (1 - np.exp(-t * 90)) + high(noise(.8), 2000) * np.exp(-t * 80), .5)
    def boom(sec, crack, body, thump, f0, room, seed_gain=1.):
        t = T(sec); x = high(noise(sec), 1000) * np.exp(-t * 80) * crack + low(noise(sec), 800) * np.exp(-t * 16) * body + np.sin(2 * np.pi * (f0 * t + 8 * (1 - np.exp(-t * 28)))) * np.exp(-t * 12) * thump; x = np.tanh(x * 1.25); wet = low(noise(sec), 1500) * np.exp(-t * 3.2); L = 2 ** int(np.ceil(np.log2(2 * len(x)))); w = np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(wet, L), L)[:len(x)]; x = x + w / np.abs(w).max() * room
        for d, g in ((.19, .20), (.34, .12), (.55, .07)): x = at(x, low(x[:int(R * .4)].copy(), 1000), d, g)
        return x
    save("Shot_Crack", boom(1.8, 3.2, 2.2, 1.0, 95, .28), .85); save("Shot_Heavy", boom(2.2, 2.2, 4, 2.6, 62, .36), .92); save("Shot_Pistol", boom(1.9, 2.4, 3.2, 1.8, 76, .32), .88); save("Shot_Rifle2", boom(2.4, 2.6, 3.8, 2.4, 58, .38), .93); save("Shot_Shotgun", boom(2.4, 1.6, 6, 3.4, 44, .40), .95)
    x = boom(3.0, 2.0, 7, 4.2, 36, .55); [at(x, boom(.8, 2.4, 4, 2, 50, .1), d, .5) for d in (.012, .021, .035)]; save("Shot_Volley", x, .97)
    t = T(.9); x = low(noise(.9), 420) * np.exp(-t * 26) * 5 + high(noise(.9), 2400) * np.exp(-t * 7) * .5; at(x, ring(.5, (310, 640, 1180), 22), .01, .7); save("Shot_Harpoon", x, .7)
    save("Hiss", high(noise(1.0), 3000) * np.exp(-T(1.0) * 4.5), .22); save("Hiss_Small", high(noise(.4), 3500) * np.exp(-T(.4) * 11), .16)
    save("Case_Small", sum(at(np.zeros(int(R * .7)), ring(.3, (5200 + 90 * i, 7900), 22 + 7 * i), d, g) for i, (d, g) in enumerate(((.02, 1), (.17, .5), (.27, .3)))), .16)
    c2 = lambda *q, sec=.4: sum(at(np.zeros(int(R * sec)), clack(f, d, .4), when, g) for f, d, when, g in q)
    save("Mag_Out", c2(((1300, 2500), 60, 0, .7), ((700, 1500), 45, .10, .6)), .42); save("Mag_In", c2(((620, 1350, 2400), 42, .02, 1)), .5); save("Bolt", c2(((1500, 2700), 70, 0, .6), ((900, 1900, 3300), 45, .07, 1)), .55); save("Cock", c2(((1900, 3000), 85, 0, .5), ((2300, 3700), 80, .06, .8)), .34); save("Ratchet", c2(*[((2100 + 120 * i, 3400), 95, .035 * i, .6) for i in range(3)]), .3)
    save("Crank", c2(*[((1100 + 40 * i, 2050), 70, .075 * i, .6) for i in range(8)], sec=.75), .4); save("Clunk", c2(((420, 980, 1700), 36, .01, 1)), .55); save("Break", c2(((950, 1800), 55, 0, .6), ((380, 860), 34, .12, 1)), .5); save("Snap", c2(((520, 1240, 2600), 38, .01, 1), ((1700, 2900), 70, .03, .5)), .62)
    save("Shells", c2(((1500, 2200), 60, .02, .5), ((1650, 2500), 60, .12, .6)), .3); t = T(.4); save("Rod", high(low(noise(.4), 3800), 900) * np.hanning(len(t)) * .4 + ring(.4, (2600, 4100), 20) * .15, .25); save("Ram", c2(((300, 700), 40, .01, 1)) + at(np.zeros(int(R * .4)), low(noise(.2), 300) * np.exp(-T(.2) * 30), .01, 2), .5); t = T(.45); save("Pump", low(high(noise(.45), 500), 2600) * np.hanning(len(t)) * .6 + at(np.zeros(len(t)), clack((600, 1300), 50, .3), .36, .8), .4)
    t = T(1.4); x = low(noise(1.4), 700) * np.exp(-t * 9) * 6 + high(low(noise(1.4), 6000), 900) * np.exp(-t * 4.5) * (1 - np.exp(-t * 30)); [at(x, ring(.12, (f, f * 1.6), 40), d, .25) for f, d in zip(rg.uniform(500, 1500, 9), rg.uniform(.35, 1.1, 9))]; save("Splash", x, .7)
    t = T(.9); save("Gasp", high(low(noise(.9), 3600), 700) * np.sin(np.pi * np.minimum(1, t / .62)) ** 1.5, .45)
    n = int(R * 6); k = int(R * 1); x = low(noise(7), 420) * 3 + high(low(noise(7), 2400), 500) * (1 + .35 * np.sin(2 * np.pi * T(7) * 2 / 6)); f = np.sqrt(np.linspace(0, 1, k)); y = x[:n].copy(); y[:k] = x[:k] * f + x[n:n + k] * f[::-1]
    if "River" not in REAL: w = wave.open(f"{OUT}/River.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((y / np.abs(y).max() * .4 * 32767).astype("<i2").tobytes()); w.close()  # its end runs into its beginning
    for k in range(4): t = T(.26); x = low(noise(.26), 260 + 40 * k) * np.exp(-t * 34) * 3 + high(low(noise(.26), 4200), 1100) * np.exp(-(t - .012) ** 2 * 9000) * .5 + high(low(noise(.26), 5200), 1500) * np.exp(-np.abs(t - .075 - .008 * k) * 65) * .22; save(f"Step_{k}", x, .38)
