"""The city past the edge of the map (Art/far_kit.py): nothing shows through it, nothing hangs in the gaps, nobody can climb out, and it costs little.  python3 Scripts/test_far.py   (about half a minute)"""
import math, os, random, sys
import bpy  # (mathutils comes with it)
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path[:0] = [ROOT + "/Art", ROOT + "/Content/Python"]
import districts, far_kit as F, read_fbx as R, weather_map as M
bad = []; DEBUG = "--where" in sys.argv; ONLY = [a for a in sys.argv[1:] if a in F.VIEWS] or list(F.VIEWS)
def ok(what, right, more=""): print("ok  " if right else "BAD ", what, more); right or bad.append(what)
P = [M.Piece(r) for r in M.rows("lantern_row")]; one = lambda n: next(q for q in P if q.name == n)
with open(M.MAPS["lantern_row"]) as f: stand = np.array([l.split()[1:4] for l in f if l[0] == "n"], float)
size = lambda n: len(R.model(n)["t"])
ok("every view is in the map once", all(sum(q.name == n for q in P) == 1 for n in [*F.VIEWS, "Far_OldTown"])); ok("none is heavy", max(size(n) for n in [*F.VIEWS, "Far_OldTown"]) < 14000, str({n[4:]: size(n) for n in F.VIEWS}))
def stopped(p, e, d, far):
    """Whether a tunnel's own walls (Wy_) stand in the way: a line can leave the cave by a tunnel's mouth."""
    for q in P:
        if q.name.startswith("Wy_") and M.there(q.name) and np.linalg.norm(p.into(q.at)[:2] - np.array(e)[:2]) < 80 and len(R.model(q.name)["t"]):
            hit = BVHTree.FromPolygons(p.into(q.out(R.model(q.name)["v"])).tolist(), R.model(q.name)["t"].tolist()).ray_cast(e, d, far)
            if hit[0] is not None: return True
    return False
for n in ONLY:
    v, p, cave = F.view(n), one(n), one(F.view(n).cave); r = random.Random(n); a, b = R.model(n), R.model(v.cave); skin = BVHTree.FromPolygons(b['v'].tolist(), b['t'].tolist()); under = lambda e: (lambda h: h[1] is not None and V(b['n'][h[2]].mean(0)).z < 0)(skin.ray_cast(e, V((0, 0, 1))))   # (not in a tunnel behind the wall)
    names = lambda g: np.array(g["names"])[g["m"]]
    ok(n + ": is in the same place as its cave, and comes and goes with it", np.allclose(p.at, cave.at) and districts.of(p.at[0], -p.at[1], p.at[2]) == {"Terraces": "Terraces"}.get(n[4:], n[4:]))
    pts, tri = np.concatenate([a["v"], b["v"]]), np.concatenate([a["t"], b["t"] + len(a["v"])]); T = BVHTree.FromPolygons(pts.tolist(), tri.tolist()); painted = np.concatenate([names(a) == "Far", np.zeros(len(b["t"]), bool)]); way = np.concatenate([a["n"], b["n"]]).mean(1)
    A, B, O = F.MIDDLE[v.cave]; s = p.into(stand); s = s[((s[:, 0] / A) ** 2 + ((s[:, 1] - O) / B) ** 2 < 1) & (s[:, 2] > -1)] + [0, 0, 1.6]; eyes = [e for e in (V(s[r.randrange(len(s))]) for _ in range(440)) if v.into(e)[1] < -3 and under(e)][:400]; miss = behind = stray = 0
    for e in eyes:
        for _ in range(40):
            to = v.w(r.uniform(-1.5, 1.5) * v.wide, r.uniform(-1, 1), v.mid + r.uniform(-1.4, 1.4) * v.high); d = (to - e).normalized(); at = e
            for step in range(14):                                       # on through whatever is only seen from its other side, as Unreal does
                hit, _, i, _ = T.ray_cast(at, d, 900)
                if hit is None and step < 12: d = (d + V((2e-4, 1e-4, -2e-4))).normalized(); at = e; continue   # (a ray that slips exactly between two faces)
                if hit is None or V(way[i]).dot(d) < 0: break
                at = hit + d * .002
            if hit is None:
                miss += 1; DEBUG and miss < 5 and print('   miss', [round(x, 1) for x in v.into(e)], '->', [round(x, 1) for x in v.into(e + d * ((v.at - e).dot(v.out) / d.dot(v.out)))])
            elif painted[i]:
                cross = [v.into(e + d * ((v.at + v.out * x - e).dot(v.out) / max(1e-6, d.dot(v.out)))) for x in (0, -3, -6)]; out = d.dot(v.out) > .5 and not any(v.holds(v.w(t, 0, z), 4.) for t, _, z in cross) and not stopped(p, e, d, (hit - e).length); stray += out
                if out and DEBUG and stray < 5: print("   stray", [round(x, 1) for x in v.into(e)], "->", [round(x, 1) for x in cross[0]], "hits", [round(x, 1) for x in v.into(hit)])
    ok(n + ": no line of sight ever gets past it", miss == 0, f"{miss} of 16000"); ok(n + ": and none gets through the wall beside the tear", stray == 0, f"{stray}")
    near = [q for q in s - [0, 0, 1.6] if abs(v.into(V(q))[1]) < 7 and abs(v.into(V(q))[0]) < v.wide + 3]; rim = [(v.wide * v.edge(x) * math.cos(x), v.mid + v.high * v.edge(x) * math.sin(x)) for x in (i / 60 for i in range(377))]; up = min((z - q[2] for q in near for t, z in rim if abs(t - v.into(V(q))[0]) < 2.5), default=99.); ok(n + ": nobody can climb into it", up > 3.2, f"it starts {up:.1f} m over the nearest floor")
    inside, hanging = [], []
    for q in P:
        if q.name.startswith(("Far_", "Fx_")) or q.name == v.cave or not M.there(q.name) or np.linalg.norm(p.into(q.at)[:2] - np.array(v.at)[:2]) > 60 + v.deep + np.linalg.norm(q.hi - q.lo): continue
        w = p.into(q.out(R.model(q.name)["v"])); e = w - np.array(v.at); t, d, z = e @ np.array(v.side), e @ np.array(v.out), w[:, 2]
        mid = (v.base(d) + v.top(d)) / 2; far = (d > 7) & (d < v.deep) & (np.abs(t) < v.half(d) - 1) & (np.abs(z - mid) < (v.top(d) - v.base(d)) / 2 - 1)
        if far.any(): inside.append(q.name)
        gap = (np.abs(d) < 3.5) & (np.hypot(t / v.wide, (z - v.mid) / v.high) < 1.)
        if gap.sum() > 3 and not q.name.startswith(("St_Growth", "Growth_Root")): hanging.append((q.name, int(gap.sum())))   # (those stand on the ground, in front of it)
    ok(n + ": nothing else of the map stands in the view", not inside, str(sorted(set(inside))[:8])); ok(n + ": nothing of the map hangs in the gap", not hanging, str(hanging[:8]))
import ways_kit
FAR = [(n, BVHTree.FromPolygons(one(n).out(R.model(n)["v"]).tolist(), R.model(n)["t"].tolist())) for n in F.VIEWS]; poke = set()
for way, w in ways_kit.WAYS.items():
    for i in range(int(w.long / 3)):
        if ways_kit.gone(way, i * 3.): continue
        c, wide, high, d = w.at(i * 3.); e = V((c.x, c.y, c.z - 8 + high * .45)); side = V((-d.y, d.x, 0))
        for to, far in ((side, wide - .2), (-side, wide - .2), (V((0, 0, 1)), high * .5), (V((0, 0, -1)), high * .4), (d, 3.)): poke |= {(way, n) for n, T in FAR if T.ray_cast(e, to.normalized(), far)[0] is not None}
ok("none of it stands in a tunnel", not poke, str(sorted(poke)))
print("\n%d wrong" % len(bad) if bad else "\nall right"); sys.exit(bool(bad))
