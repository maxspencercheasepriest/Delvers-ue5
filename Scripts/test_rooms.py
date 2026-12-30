"""The rooms behind the lit windows: that the material joins up, that there is a plain glow if it is refused, and that every lit window on the models says how big it is.
It can't say that Unreal accepts the sums.  python3 Scripts/test_rooms.py"""
import os, re, sys, types
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
T = types.ModuleType("test_relief"); T.__file__ = HERE + "/test_relief.py"   # its stand-in for Unreal
try: exec(compile(open(T.__file__).read(), T.__file__, "exec"), T.__dict__)
except SystemExit: pass
B, Mel = T.B, T.Mel; import rooms, panes, ballistics; bad = [0]
def ok(name, good): bad[0] += not good; print(("ok    " if good else "FAIL  ") + name)
def draw(): del B.WRONG[:]; B.room_material(); return Mel.made[f"{B.KIT}/Materials/MI_Room"]
own = lambda m: [b for b in m.into["boxes"] if "Custom" in b.kind]
m = draw(); c = own(m); ok("one lot of sums, with all it needs", len(c) == 1 and set(c[0].into) == {"U", "V", "S", "O", "Far", "Dirt"} and not B.WRONG)
ok("a plain glow at Low", "QualitySwitch" in m.into["MP_EMISSIVE_COLOR"].kind and m.into["MP_EMISSIVE_COLOR"].into["Low"] is not c[0] and m.into["MP_EMISSIVE_COLOR"].into["Default"] is c[0])
old = Mel.recompile_material; Mel.recompile_material = staticmethod(lambda q: ["no"] if any("Custom" in b.kind for b in q.into.get("boxes", [])) else [])
try: B.room_material(); told = False
except RuntimeError: told = True
Mel.recompile_material = staticmethod(old); m = Mel.made[f"{B.KIT}/Materials/MI_Room"]; ok("refused: the plain glow, and it says so", told and not own(m) and "MP_EMISSIVE_COLOR" in m.into)
s = rooms.code(); ok("the numbers are written into the sums", not re.search(r"\b(HALL|TALL|BROAD|FADE\d|GLOW_)\b", s)); ok("every bracket is closed", all(s.count(a) == s.count(b) for a, b in ("()", "{}", "[]")))
ok("a bullet goes through it, and it breaks", "Room" in panes.GLASS and ballistics.KIND["Room"] == "pane")
sys.path.insert(0, ROOT + "/Art"); import numpy as np, read_fbx as R
seen = 0; wrong = []
for f in sorted(os.listdir(ROOT + "/Art/Meshes")):
    if b"M_Room" not in open(f"{ROOT}/Art/Meshes/{f}", "rb").read(): continue
    g = R.model(f[3:-4]); on = np.array([n == "Room" for n in g["names"]])[g["m"]]; seen += on.sum(); u, k = g["uv"][on].reshape(-1, 2), g["col"][on].reshape(-1, 3 if g["col"].shape[-1] == 3 else 4)
    if not len(u): continue
    high, wide = k[:, 0] * rooms.TALL, k[:, 1] * rooms.BROAD
    if (np.abs(u[:, 0]) > wide / 2 + .05).any() or (u[:, 1] < -.05).any() or (u[:, 1] > high + .06).any() or high.max() > 7.9 or wide.max() > 7.9: wrong.append(f)
print("   ", seen, "triangles", *wrong); ok("every lit window knows how big it is", seen > 50 and not wrong)
sys.exit(bad[0] > 0)
