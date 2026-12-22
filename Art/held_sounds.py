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
def save(n, x, peak): x = x / np.abs(x).max() * peak; x[-400:] *= np.linspace(1, 0, 400); w = wave.open(f"{OUT}/{n}.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x * 32767).astype("<i2").tobytes()); w.close()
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
    for k in range(4): t = T(.26); x = low(noise(.26), 260 + 40 * k) * np.exp(-t * 34) * 3 + high(low(noise(.26), 4200), 1100) * np.exp(-(t - .012) ** 2 * 9000) * .5 + high(low(noise(.26), 5200), 1500) * np.exp(-np.abs(t - .075 - .008 * k) * 65) * .22; save(f"Step_{k}", x, .38)
