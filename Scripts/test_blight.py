"""The corruption's movement and light: that what the graphics card works out is what cave_life.py says, that it stays gentle, and that what the maps ask for is there.
  python3 Scripts/test_blight.py"""
import contextlib, io, math, os, random, re, subprocess, sys, tempfile, types
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "Content", "Python"))
import cave_life as CL, districts
bad = [0]
def ok(name, good, note=""): bad[0] += not good; print(("ok    " if good else "FAIL  ") + name, note)
src = open(os.path.join(ROOT, "Content", "Python", "build_lantern_row.py")).read()
code = {n: re.search(r'^%s = ("""(.*?)"""|"(.*?)")' % n, src, re.S | re.M) for n in ("CLENCHED", "RUNNING", "GONE_DARK", "THROUGH")}; code = {n: m[2] or m[3] for n, m in code.items()}
def filled(s, **k):
    for a, v in k.items(): s = s.replace(a, str(float(v)))
    return s
code["CLENCHED"] = filled(code["CLENCHED"], APART=CL.CLENCH[2], EVERY=CL.CLENCH[1], SHARP=CL.CLENCH[3]); code["RUNNING"] = filled(code["RUNNING"], APART=CL.RUN[0], SPEED=CL.RUN[1], SHARP=CL.RUN[2], REST=CL.RUN[3])
CPP = r"""#include <cmath>
#include <cstdio>
struct float2 { double x, y; }; struct float3 { double x, y, z; float3(double a, double b, double c) : x(a), y(b), z(c) {} float3 operator*(double k) { return {x * k, y * k, z * k}; } };
double frac(double a) { return a - floor(a); } double saturate(double a) { return a < 0 ? 0 : a > 1 ? 1 : a; } double smoothstep(double a, double b, double v) { double t = saturate((v - a) / (b - a)); return t * t * (3 - 2 * t); }
float3 normalize(float3 a) { return a * (1 / sqrt(a.x * a.x + a.y * a.y + a.z * a.z)); }
double abs(double a) { return fabs(a); }
#define float double
double clenched(float3 P, double T) { CLENCHED } double running(float2 U, double T) { RUNNING } double gone(float3 P) { GONE_DARK } double through(float3 D, double T) { THROUGH }
int main() { double x, y, z, t; while (scanf("%lf %lf %lf %lf", &x, &y, &z, &t) == 4) printf("%.6f %.6f %.6f %.6f\n", clenched({x, y, z}, t), running({0, 1 - x / 9000}, t), gone({x, y, z}), through({x, y, z}, t)); }"""
for n, s in code.items(): CPP = CPP.replace("{ %s }" % n, "{ %s }" % s)
random.seed(4); spots = [(random.uniform(-9e3, 6e4), random.uniform(-6e4, 5e4), random.uniform(-3e3, 2e3), random.uniform(0, 3000)) for _ in range(400)]
with tempfile.TemporaryDirectory() as d:
    open(d + "/a.cpp", "w").write(CPP); subprocess.run([os.environ.get("CXX", "c++"), "-std=c++17", "-w", "-o", d + "/a", d + "/a.cpp"], check=True)
    got = [tuple(map(float, l.split())) for l in subprocess.run([d + "/a"], input="\n".join("%r %r %r %r" % q for q in spots), capture_output=True, text=True, check=True).stdout.split("\n") if l]
def way(x, y, z): L = math.hypot(x, y, z); return x / L, y / L, z / L
want = [(CL.clenched(x, y, z, t), CL.running(x / 9000, t), CL.gone_dark(x / 100, y / 100, z / 100), CL.through(way(x, y, z), t)) for x, y, z, t in spots]
for i, n in enumerate(("tightening", "light in the veins", "dark patches", "organs' shadows")): ok("the graphics card and cave_life.py agree about the " + n, len(got) == len(want) and max(abs(a[i] - b[i]) for a, b in zip(got, want)) < 1e-3)
v = [q[2] for q in want]; ok("about half the growth has gone dark", .35 < sum(v) / len(v) < .65, "%.2f" % (sum(v) / len(v)))
v = [q[3] for q in want]; ok("the organs let light and shadow through", min(v) < .15 and max(v) > .9 and .35 < sum(v) / len(v) < .8, "%.2f on average" % (sum(v) / len(v)))
speed = max(abs(CL.clenched(x, y, z, t + .1) - CL.clenched(x, y, z, t)) * CL.CLENCH[0] * 10 for x, y, z, t in spots); ok("it tightens slowly", speed < 2.5, "%.1f cm a second at most" % speed)

rows = [l.rstrip("\n").split("\t") for l in open(os.path.join(ROOT, "Art", "lantern_row.tsv"))]
mesh = [q for q in rows if q[0] == "mesh" and q[1].startswith("Blight_")]; organs = [q for q in mesh if q[1].startswith("Blight_Organ_")]; lamps = [q for q in rows if q[0] == "light"]
have = lambda n: os.path.exists(os.path.join(ROOT, "Art", "Meshes", "SM_%s.fbx" % n))
ok("every piece in the map has its model", len(mesh) > 90 and all(have(q[1]) for q in mesh) and have("Railing_Bent_A") and have("Railing_Bent_B"), str([q[1] for q in mesh if not have(q[1])][:5]))
used = {q[1] for q in mesh}; left = [f for f in os.listdir(os.path.join(ROOT, "Art", "Meshes")) if f.startswith("SM_Blight_") and f[3:-4] not in used]; ok("and no model is left over", not left, str(left[:5]))
ok("each organ hangs round a lamp of its own", len(organs) == len([q for q in lamps if q[1] == "Organ"]) > 5 and all(any(q[1] == "Organ" and math.dist(list(map(float, q[2:5])), list(map(float, o[2:5]))) < 5 for q in lamps) for o in organs), str(len(organs)))
kind = {}
for q in lamps:
    if q[1] in ("Growth", "Organ"): r, g, b = map(float, q[5:8]); kind.setdefault((r, g, b), []).append(districts.of(*(float(v) / 100 for v in q[2:5])))
total = sum(map(len, kind.values())); red = sum(len(v) for (r, g, b), v in kind.items() if g < .4 and b < .3); ok("most of the growths' light isn't red", red < total * .3, "%d of %d" % (red, total)); ok("and none of it is white or teal", all(min(r, g, b) < .6 and not (g > r and b > r) for r, g, b in kind))

# the materials, drawn against test_relief's stand-in for Unreal. (It stops when it is done, so it can't just be imported.) It can't say that Unreal accepts them
T = types.ModuleType("test_relief"); T.__file__ = os.path.join(ROOT, "Scripts", "test_relief.py")
with open(T.__file__) as f, contextlib.redirect_stdout(io.StringIO()), contextlib.suppress(SystemExit): exec(compile(f.read(), T.__file__, "exec"), T.__dict__)
B, Mel = T.B, T.Mel; g = lambda n: Mel.made[f"{B.KIT}/Materials/MI_{n}"]; OWN = ("BlightFlesh", "BlightSkin", "BlightVein", "BlightMucus", "OrganLight")
def draw(): del B.WRONG[:]; B.blight_materials()
draw(); ok("nothing went wrong in the materials", not B.WRONG, " ".join(B.WRONG)[-400:])
ok("every one ends somewhere", all(set(g(n).into) - {"boxes"} for n in OWN)); box = g("BlightFlesh").into["MP_MATERIAL_ATTRIBUTES"]
ok("the flesh has real folds, and moves", "Displacement" in box.into and "WorldPositionOffset" in box.into and g("BlightFlesh").p["enable_tessellation"]); ok("the skin and the slime move too", all("MP_WORLD_POSITION_OFFSET" in g(n).into for n in ("BlightSkin", "BlightMucus")))
ok("the numbers are written into the sums", not any(re.search(r"\b(APART|EVERY|SHARP|SPEED|REST|LONG)\b", b.p["code"]) for n in OWN for b in g(n).into["boxes"] if "Custom" in b.kind))
was = Mel.recompile_material; Mel.recompile_material = staticmethod(lambda m: ["no"] if m.p.get("enable_tessellation") else was(m)); draw(); Mel.recompile_material = staticmethod(was)
ok("flat folds instead, if Unreal won't have them", not B.WRONG and not g("BlightFlesh").p["enable_tessellation"] and not g("BlightFlesh").p["use_material_attributes"] and "MP_BASE_COLOR" in g("BlightFlesh").into)

# the breathing: Content/Python/breath.py, run through clang
import numpy as np, breath as BR; sys.path.insert(0, os.path.join(ROOT, "Scripts")); import stir_sums; S = stir_sums.Sums(); R = np.random.default_rng(5); size = lambda v: np.linalg.norm(v, axis=1)
P_ = R.uniform((-9e3, -6e4, -3e3), (6e4, 5e4, 2e3), (20000, 3)); N_ = R.normal(size=(20000, 3)); N_ /= size(N_)[:, None]; T_ = R.uniform(0, 3000, (20000, 1)); move = lambda P, N, t, more=1., alive=1.: S("GROWTH_MOVE", P=P, N=N, T=t, MORE=more, ALIVE=alive)
a = move(P_, N_, T_); ok("the growths breathe, a little", 1. < size(a).max() < 5. and size(a).mean() > .5, "%.1f cm at most, %.1f on average" % (size(a).max(), size(a).mean())); ok("and what isn't alive stays still", not move(P_, N_, T_, 1., 0.).any())
v = size(move(P_, N_, T_ + .05) - a) / .05; ok("gently", v.max() < 6., "%.1f cm a second at most" % v.max())
b = move(P_ + N_[:, [1, 2, 0]] * 5., N_, T_); ok("nothing is torn: 5 cm apart stays about 5 cm apart", size(a - b).max() < 1.6, "%.2f cm" % size(a - b).max())
sunk = ((move(P_, N_, T_, BR.VEIN) - a) * N_).sum(1); ok("the veins never sink into the flesh", sunk.min() > -.02, "%.2f cm" % sunk.min())
f = S("FILLED", P=P_, T=T_)[:, 0]; ok("full and empty are 0 and 1", 0 <= f.min() < .05 and .95 < f.max() <= 1.001); ok("they are not all in step", .15 < S("FILLED", P=P_, T=40.)[:, 0].std())
A_ = np.array([list(map(float, o[2:5])) for o in organs]); far = 0.
for A in A_:
    for t in R.uniform(0, 3000, 40): q = S("ORGAN_MOVE", P=[A + (100., 0, 0)], A=A, T=t, ALIVE=1.)[0]; far = max(far, abs(q[0] / 100. - BR.ORGAN["BEAT"] * BR.beat(A[0], A[1], t) - BR.ORGAN["FILL"] * math.sin(t * .9 + (A[0] * .00137 + A[1] * .00171) % 1. * 2 * math.pi)))
ok("the organs beat when their light does", far < 4e-3, "%.4f" % far); ok("and what they hang from stays put", not S("ORGAN_MOVE", P=A_ + (0, 0, BR.ORGAN["GONE"] + 1.), A=A_, T=3., ALIVE=1.).any())
sp = Mel.made[f"{B.KIT}/Materials/SP_Flesh"] = T.Box("SP_Flesh"); sp.p["settings"] = T.Box("settings"); draw(); flesh = g("BlightFlesh"); ok("light sinks into the flesh the good way", "SUBSURFACE_PROFILE" in str(flesh.p["shading_model"]) and flesh.p.get("subsurface_profile") is sp and sp.p["settings"].p["mean_free_path_distance"] == BR.FLESH["FAR"] and "Opacity" in flesh.into["MP_MATERIAL_ATTRIBUTES"].into)
was = B.flesh_profile; B.flesh_profile = lambda: 1 / 0; draw(); B.flesh_profile = was; ok("or the simple way, with a colour of its own, if Unreal won't have that", not B.WRONG and "SubsurfaceColor" in g("BlightFlesh").into["MP_MATERIAL_ATTRIBUTES"].into)
ok("no number is left as a word", not any(re.search(r"\b(EVERY|FILL|SLIDE|LUMP|GULP|APART|TAKES|BEAT|SECOND|NEAR|GONE)\b", BR.sums(n)) for n in BR.NUMBERS))
B.cave_materials(); L_ = g("LiveGrowth"); ok("the growths' own material moves and lets light in", all(k in L_.into for k in ("MP_WORLD_POSITION_OFFSET", "MP_OPACITY", "MP_SPECULAR")) and not B.WRONG, " ".join(B.WRONG)[-300:])
sys.exit(bad[0] > 0)
