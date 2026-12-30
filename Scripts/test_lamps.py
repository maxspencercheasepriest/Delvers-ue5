"""How many lamps with shadows light any one spot, which is what the graphics card pays for at every dot, and how much of the light is left after keeping their reach short."""
import ast
import collections
import math
import os
import random
import sys

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HOME, "Content", "Python"))
import districts
import speed

bad = 0


def ok(what, good, more=""):
    global bad
    bad += not good
    print(("ok    " if good else "WRONG ") + what + (": " + more if more else ""))


# build_lantern_row.py can't be opened without Unreal, so the few lines wanted are taken out of it
tree = ast.parse(open(os.path.join(HOME, "Content", "Python", "build_lantern_row.py")).read())
want = {"REACH", "FILL", "BELOW", "CROWDED", "FILL_BELOW", "SOFT_REACH", "SOFT_FAR", "SMALL", "SQUARE"}
names = lambda t: {n.id for n in ast.walk(t) if isinstance(n, ast.Name)}
took = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "lamp_reach" or isinstance(n, ast.Assign) and names(n.targets[0]) & want]
R = {"districts": districts}
exec(compile(ast.Module(took, []), "lamps", "exec"), R)
SOFT = ("Ambient", "Cave")
lamps, old = [], lambda w: max(6., min(90., (w * 12.) ** .5))
for line in open(os.path.join(HOME, "Art", "lantern_row.tsv")):
    q = line.rstrip("\n").split("\t")
    if q[0] in ("mesh", "block") or len(q) < 10:
        continue
    at, w = tuple(float(v) / 100. for v in q[2:5]), float(q[8])
    lamps.append((q[1], at, w, R["lamp_reach"](q[1], w, at, True) / 100., q[1] not in SOFT and w >= 60, 70. if q[1] not in SOFT and w < 1000 else 1e9, districts.of(*at)))
random.seed(3)
near, kept, by = [], [], collections.defaultdict(list)


def light(w, d, reach, much):
    return much * w / max(d * d, .25) * (1. - (d / reach) ** 4) ** 2 if d < reach else 0.


for kind, at, *_, home in lamps:
    if kind in SOFT + ("Range",):
        continue
    for _ in range(3):
        p = (at[0] + random.uniform(-9, 9), at[1] + random.uniform(-9, 9), at[2] - 1.5)
        there, many, was, now = districts.seen(*p), 0, 0., 0.
        for k, a, w, reach, shadow, far, d in lamps:
            if d in there:
                gap, soft = math.dist(a, p), k in SOFT
                many += shadow and gap < min(reach, far)
                was += light(w, gap, 9.5 if k == "Range" else old(w), .45 if soft else 1.) if not soft or gap < R["SOFT_FAR"] else 0.   # (what came from further off came through walls)
                now += light(w, gap, reach, .45 * R["FILL_BELOW"] if soft else 1.)
        near.append(many)
        by[home].append(many)
        kept.append(now / was if was else 1.)
kept.sort()
worst = max(by, key=lambda k: sum(by[k]) / len(by[k]))
ok("few lamps with shadows meet in one spot", sum(near) / len(near) < 12., "%.1f on average, %d at most" % (sum(near) / len(near), max(near)))
ok("and never more than Unreal can do at once", max(near) <= 32)
ok("no hall is much worse than the rest", sum(by[worst]) / len(by[worst]) < 18., "%s, %.1f" % (worst, sum(by[worst]) / len(by[worst])))
ok("the soft light stops before it is far into other rooms", all(l[3] <= R["SOFT_FAR"] for l in lamps if l[0] in SOFT))
# walls aren't reckoned with here. Traced against the models, nine tenths of the light you should see is kept, and four tenths of what came through walls
ok("it is about as light as it was", kept[len(kept) // 2] > .77 and kept[len(kept) // 10] > .53, "%.2f in the middle, %.2f in the darkest tenth" % (kept[len(kept) // 2], kept[len(kept) // 10]))

# the square on the surface, which is also what is behind the main menu
square = [(q[1], tuple(float(v) / 100. for v in q[2:5]), float(q[8])) for q in (l.rstrip("\n").split("\t") for l in open(os.path.join(HOME, "Art", "surface.tsv"))) if q[0] == "light"]
square = [(k, a, w, R["lamp_reach"](k, w, a, False) / 100.) for k, a, w in square]
near, kept = [], []
for _ in range(3000):
    p = random.uniform(-35, 35), random.uniform(-30, 27), 0.
    near.append(sum(k not in SOFT and w >= 60 and math.dist(a, p) < reach for k, a, w, reach in square))
    soft = lambda k, much: .45 * much if k in SOFT else 1.
    was = sum(light(w, math.dist(a, p), reach if k in SOFT + ("Range",) else max(6., (w * 6.) ** .5), soft(k, 1.4)) for k, a, w, reach in square)
    kept.append(sum(light(w, math.dist(a, p), reach, soft(k, R["FILL"])) for k, a, w, reach in square) / was)
kept.sort()
ok("no more of them meet in the square", sum(near) / len(near) < 12. and max(near) <= 24, "%.1f on average, %d at most" % (sum(near) / len(near), max(near)))
ok("and it is about as light there", kept[len(kept) // 2] > .8 and kept[len(kept) // 10] > .65, "%.2f in the middle, %.2f in the darkest tenth" % (kept[len(kept) // 2], kept[len(kept) // 10]))

# the report on F7, with a stand-in for Unreal
import tempfile
import types
root, sent = tempfile.mkdtemp(), []
os.makedirs(os.path.join(root, "Saved", "Logs"))
log = os.path.join(root, "Saved", "Logs", "Delvers.log")
open(log, "w").write("before\n")
U = types.SimpleNamespace(SystemLibrary=types.SimpleNamespace(get_console_variable_float_value=lambda n: 1., execute_console_command=lambda w, c, pc: sent.append(c)))
s, said = speed.Speed(None, U, root, 9), []
for i in range(400):
    said.append(s.tick(1 / 50., i < 100, "LanternRow", (0., 0., 0.), (3840, 2160), None))
    if sent and sent[-1] == "ProfileGPU":
        sent.append("done")
        open(log, "a").write("Lights 9 ms\n")
got = open(os.path.join(root, "Saved", "FrameRate.txt")).read()
ok("F7 writes down the frame rate and the card's times, once", "50 frames a second" in got and "Lights 9 ms" in got and "before" not in got and len([x for x in said if x]) == 3 and got.count("Version") == 1, str([x for x in said if x]))
rate, slow = speed.sums([.01] * 95 + [.05] * 5)
ok("and the slowest frames count for themselves", abs(slow - 20.) < .1 and 80 < rate < 90)
sys.exit(bool(bad))
