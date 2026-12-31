"""The recordings that were cut for the game, and the air of each place.  python3 Scripts/test_sounds.py"""
import os, re, sys, types, wave
from unittest.mock import MagicMock
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "Content", "Python"))
import ambience as A
import numpy as np
n = [0, 0]
def ok(name, good, note=""): n[0] += 1; n[1] += not good; print(("ok    " if good else "FAIL  ") + name, "" if good else note)
S = os.path.join(ROOT, "Art", "Sounds"); have = {f[:-4] for f in os.listdir(S) if f.endswith(".wav")}; credit = open(os.path.join(S, "CREDITS.md")).read()
named = set(re.findall(r"^- (\w+): ", credit, re.M)); ok("every credited sound is there", named <= have, str(named - have)); ok("the credit Oculus asks for is there", "by Oculus VR, LLC" in credit and "CC BY 4.0" in credit)
bad, quiet, odd, joins = [], [], [], []
for f in sorted(named):
    w = wave.open(os.path.join(S, f + ".wav")); x = np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768.
    if (w.getnchannels(), w.getframerate(), w.getsampwidth()) != (1, 44100, 2): bad.append(f)
    if not .15 < np.abs(x).max() < .97: quiet.append(f)
    if abs(x[-1]) > .02 and f not in ("River", "Cave_Air", "Square_Air", "Menu_Music"): odd.append(f)
    if f in ("River", "Cave_Air", "Square_Air", "Menu_Music") and abs(x[0] - x[-1]) > 4. * np.abs(np.diff(x)).max(): joins.append(f)
ok("all one channel, 44100", not bad, str(bad)); ok("none silent or clipped", not quiet, str(quiet)); ok("none cut off with a click", not odd, str(odd)); ok("the long ones join up", not joins, str(joins))
for who, more in (("Turnkey", ("Crash", "Keys")), ("Lighterman", ("Surface", "Swim")), ("Surgeon", ("Crash", "Swell", "Burst"))): need = {who + "_" + k for k in ("Breath", "Roar", "Hurt", "Strike", "Wind", "Die") + more}; ok("the %s has a voice" % who, need <= have, str(need - have))
for where, (loop, _, odd) in A.PLACES.items(): need = {loop} | {k + "_%d" % i if k in A.TAKES else k for k in odd for i in range(A.TAKES.get(k, 1))}; ok("%s has its air" % where, need <= have, str(need - have))
def go(name, sec, hush=0.):
    u = MagicMock(); u.load_asset = lambda p: p.split("/")[-1]; hum, played = MagicMock(), []; u.GameplayStatics.spawn_sound2d = lambda *a: hum; u.GameplayStatics.play_sound_at_location = lambda w, s, *a: played.append(s)
    a = A.Air(None, u, name, lambda: 1., 5)
    for _ in range(int(sec * 30)): a.tick(1 / 30., types.SimpleNamespace(x=0., y=0., z=0.), hush)
    return hum.set_volume_multiplier.call_args, played
v, p = go("LanternRow", 300.); ok("the cave hums and drips", abs(v[0][0] - .30) < .02 and sum(s.startswith("Drip") for s in p) > 20 and "Far_Groan" in p, str((v, p)))
v, p = go("LanternRow", 20., 1.); ok("and goes quiet when it matters", abs(v[0][0] - .30 * A.QUIET) < .02, str(v)); v, p = go("Surface", 300.); ok("the square has its horse and crows", {"Horse", "Crows"} <= set(p), str(p)); v, p = go("Somewhere", 5.); ok("nowhere else has any", v is None and not p)
def gone(*a): raise Exception("AudioComponent: Internal Error - ObjectInstance is null!")
lost = types.SimpleNamespace(set_volume_multiplier=gone, fade_out=gone); ok("a sound Unreal has thrown away does no harm", not A.turn(lost, .5) and not A.turn(lost, 0., 1.5) and A.turn(MagicMock(), .5))
print(n[0], "checks,", n[1], "failed"); sys.exit(bool(n[1]))
