"""The hiss of a split steam pipe, made from noise. Its end runs into its beginning.  python3 Art/stir_sounds.py"""
import os, wave
import numpy as np
R, SEC = 44100, 9
rg = np.random.default_rng(11); n = R * SEC; q = np.fft.rfftfreq(n, 1 / R)
def band(lo, hi, soft=2.): return np.fft.irfft(np.fft.rfft(rg.normal(size=n)) / (1 + (lo / np.maximum(q, 1)) ** (2 * soft)) / (1 + (q / hi) ** (2 * soft)), n)
unit = lambda x: x / np.abs(x).max()
gust = .62 + .38 * unit(band(.05, 1.3)); spit = np.maximum(0, unit(band(2, 22))) ** 2
x = unit(band(2300, 8200)) * gust + .55 * unit(band(700, 2400)) * gust ** 2 + .5 * unit(band(3500, 9500)) * spit
with wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "Sounds", "Pipe_Hiss.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((unit(x) * .6 * 32767).astype("<i2").tobytes())
