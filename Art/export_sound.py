"""How sound and light move through the real map, for the game rules. Writes Content/Data/underground_sound.tsv.
Nodes are places to stand, about 1 m apart. Links are open air between them: along floors, round corners, down holes and across drops.
  python3 Art/export_sound.py"""
import sys, math, random
sys.argv = sys.argv[:1]; sys.path.insert(0, __file__.rsplit("/", 1)[0])
import check_routes as C, lantern_row as LR
from mathutils import Vector as V
seen = C.walk((0, 1, .1)); G, T = C.G, C.T; r = random.Random(3); cell, nodes = {}, []
for (i, j), v in ((k[:2], v) for k, v in seen.items()):
    k = (math.floor(i * G), math.floor(j * G), round(v[0] / 1.2)); cell.setdefault(k, []).append((i * G, j * G, v[0], (i, j)))
at = {}
for k, q in cell.items():
    c = min(q, key=lambda p: abs(p[0] - k[0] - .5) + abs(p[1] - k[1] - .5)); nodes.append(V(c[:3]))
    for p in q: at.setdefault(p[3], []).append((p[2], len(nodes) - 1))
links = {}
def join(a, b, d): links[(min(a, b), max(a, b))] = min(d, links.get((min(a, b), max(a, b)), 1e9))
for (i, j), q in at.items():
    for z, a in q:
        for di, dj in ((1, 0), (0, 1), (1, 1), (1, -1)):
            for z2, b in at.get((i + di, j + dj), ()):
                if a != b and abs(z - z2) < .4: join(a, b, (nodes[a] - nodes[b]).length)
def clear(a, b):
    d = b - a; return T.ray_cast(a, d.normalized(), d.length - .05)[0] is None
ear = [n + V((0, 0, 1.5)) for n in nodes]; near = {}
for i, n in enumerate(nodes): near.setdefault((int(n.x // 8), int(n.y // 8)), []).append(i)
for i, n in enumerate(nodes):  # drops and holes: a clear line to somewhere on another level; and long views across open space
    c = [j for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2) for j in near.get((int(n.x // 8) + a, int(n.y // 8) + b), ()) if j > i and abs(nodes[j].z - n.z) > .9 and (nodes[j] - n).length < 14]
    for j in r.sample(c, min(40, len(c))):
        hi, lo = (ear[i], ear[j]) if ear[i].z > ear[j].z else (ear[j], ear[i]); up = hi + V((0, 0, 1.6))  # sound also gets over a parapet
        if clear(hi, lo): join(i, j, (hi - lo).length)
        elif clear(hi, up) and clear(up, lo): join(i, j, 1.6 + (up - lo).length)
    c = [j for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2) for j in near.get((int(n.x // 8) + a, int(n.y // 8) + b), ()) if j > i and abs(nodes[j].z - n.z) <= .9 and 5 < (nodes[j] - n).length < 18]
    for j in r.sample(c, min(14, len(c))):  # straight across a room or a drop
        if clear(ear[i], ear[j]): join(i, j, (ear[i] - ear[j]).length)
    for _ in range(5):
        j = r.randrange(len(nodes))
        if j != i and (nodes[j] - n).length < 32 and clear(ear[i], ear[j]): join(i, j, (ear[i] - ear[j]).length)
IRON = [p for p in LR.P if p[0] in ("Platform", "Bridge", "Works_Stair", "Gantry", "Stair_Iron")]; WOOD = [p for p in LR.P if p[0].startswith(("Int_Floor", "Barge", "Planks", "Te_Bridge", "Te_House_Through", "Te_House_Open", "Te_Shack", "Te_Doss", "Do_Lighter"))]; RUB = [p for p in LR.P if p[0] == "Rubble"]
def under(n):
    f = lambda L, R, h: any(abs(p[1] - n.x) < R and abs(p[2] - n.y) < R and abs(p[3] - n.z) < h for p in L)
    perch = LR.PE.on(n.x, n.y, n.z)
    if perch: return 1 if "Exchange" in perch else 2  # boards, or iron
    return 5 if n.z < -9.1 and LR.BL.inside(*n) else 3 if n.z < -1.9 and 55 < n.x < 65 and n.y < 33 else 2 if any(abs(p[1] - n.x) < (4.4 if p[0] == "Bridge" else 1.1) and abs(p[2] - n.y) < (4.4 if p[0] == "Bridge" else 1.1) and abs(p[3] - n.z) < 1 and (p[0] != "Bridge" or min(abs(p[1] - n.x), abs(p[2] - n.y)) < 1) for p in IRON if p[0] in ("Platform", "Bridge")) or f([p for p in IRON if p[0] == "Works_Stair"], 2.6, 4) else 4 if f(RUB, 1, .6) else 1 if any(abs(p[1] - n.x) < 2.1 and -.2 < (n.y - p[2]) * (1 if abs(p[4]) < 90 else -1) < 6.6 and abs(p[3] - n.z) < .4 for p in WOOD if p[0].startswith("Int")) else 0
def echo(n):  # big roofed spaces ring
    x, y, z = n; return 1.5 if LR.LG.in_hall(*n) or LR.EX.in_hall(*n) or LR.TE.in_hall(*n) or LR.IN.in_hall(*n) or LR.GA.in_hall(*n) or LR.DO.in_hall(*n) or LR.GO.local(n.x, n.y)[1] > -9 and abs(LR.GO.local(n.x, n.y)[0]) < 50 and LR.GO.in_hall(*n) or LR.TH.in_hall(*n) or LR.BL.in_hall(*n) or 84 < x < 135 and -8.5 < y < 18.5 and z > 4.5 else 1.35 if -60 < x < -28 or -28 <= x < -11 and z < 3 else 1.25 if z < -3 else 1.
M = [(p[0], p[1], p[2], p[3]) for p in LR.P if p[0] in ("Boiler", "Flywheel")] + [("Winding engine", -75, -2, 10)]
LOUD = {"Boiler": (.35, 9), "Flywheel": (.9, 18), "Winding engine": (.6, 16)}
out = C.kit.HERE + "/../Content/Data/underground_sound.tsv"
with open(out, "w") as f:
    for n in nodes: f.write(f"n\t{n.x:.2f}\t{n.y:.2f}\t{n.z:.2f}\t{under(n)}\t{echo(n):.2f}\n")
    for (a, b), d in sorted(links.items()): f.write(f"l\t{a}\t{b}\t{d:.2f}\n")
    for n, x, y, z in M: f.write(f"m\t{x:.2f}\t{y:.2f}\t{z:.2f}\t{LOUD[n][0]}\t{LOUD[n][1]}\t{n}\n")
    for x, y, z, c, w, rr, k in LR.L:
        if k in ("Lamp", "Inside", "Fire"): f.write(f"a\t{x:.2f}\t{y:.2f}\t{z:.2f}\t{w:.0f}\t{int(k != 'Fire')}\n")
print(len(nodes), "nodes", len(links), "links", len(M), "machines")
