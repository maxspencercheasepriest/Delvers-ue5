"""Holds every surface's sheen (Content/Python/sheen.py) to what it says, and sees that surfaces that should differ do.  python3 Scripts/test_sheen.py"""
import contextlib, io, os, sys, types
HERE = os.path.dirname(os.path.abspath(__file__))
T = types.ModuleType("test_relief"); T.__file__ = HERE + "/test_relief.py"   # its stand-in for Unreal, as in test_weather.py
with open(T.__file__) as f, contextlib.redirect_stdout(io.StringIO()), contextlib.suppress(SystemExit): exec(compile(f.read(), T.__file__, "exec"), T.__dict__)
import relief, sheen
B = T.B; bad = [0]
def ok(name, good): bad[0] += not good; print(("ok    " if good else "FAIL  ") + name)
g = T.go(); ok("nothing went wrong", not B.WRONG); print("   ", *B.WRONG)
at = lambda n, r: (lambda q: r * q["DullBy"] + q["DullTo"])(sheen.looks(n, B.BORROWS.get(n)))
ok("every line is for a surface there is", all(n in B.TEXTURED for n in sheen.SHEEN))
ok("each lands where its line says", all(abs(at(n, r) - q[i]) < 1e-6 for n, q in sheen.SHEEN.items() for i, r in enumerate(sheen.IS[B.BORROWS.get(n, n)])))
ok("the pictures are as dull as sheen.py thinks", not [n for n, q in sheen.IS.items() if max(abs(a - b) for a, b in zip(q, sheen.measure(n))) > .02])
ok("every surface is told", all(g("MI_" + n).p[k] == v for n in B.TEXTURED for k, v in sheen.looks(n, B.BORROWS.get(n)).items()))
mid = lambda n: sum(sheen.SHEEN[n][:2]) / 2
ok("dry wood and brick are dull, glaze is not, flesh is wet", min(mid("Brick"), mid("Planks"), mid("Cloth")) > .8 and sheen.SHEEN["TileWhite"][0] < .2 and mid("Flesh") < .4 and mid("Iron") > .6)
ok("wet stone shines, and wet wood and cloth only darken", sheen.SHEEN["Stone"][4] > .7 and max(sheen.SHEEN[n][4] for n in ("Planks", "Cloth", "Wool")) < .2)
ok("rust is no metal", all(g("MI_" + n).p["Metallic"] == q[0] and g("MI_" + n).p["Rusts"] == 1. for n, q in sheen.RUSTS.items()) and g("MI_Blued").p["Rusts"] == 0.)
ok("the grain stays faint", max(q[2] for q in relief.MICRO.values()) <= .2)
for n in ("M_Kit", "M_KitDeep", "M_KitMetal", "M_KitSway"): ok(n + " has its glint, dullness and metal", {"MP_SPECULAR", "MP_ROUGHNESS", "MP_METALLIC"} <= set(g(n).into))
sys.exit(bad[0] > 0)
