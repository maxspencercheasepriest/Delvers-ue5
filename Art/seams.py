"""Finds the sides on which each piece meets the next one flush, from the two maps, so that kit.py leaves those edges square: rounded, they would show as a groove every few metres.
  python3 Art/seams.py     after a change to the maps or a piece's size. Writes Art/seams.json; a piece that isn't in it is rounded all over.

For each piece: [axis (0, 1, 2), side (-1 or 1), where in metres]."""
import sys, os, json, math, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
SHARE = .4        # how many of a piece's copies have a neighbour there before it counts as a joint
CLOSE = .06       # m: how nearly the two have to touch


def sizes(names):
    import kit
    kit.scene(); got = {}
    for n in names:
        p = kit.P(n); kit.K[n](p)
        if p.v: got[n] = [[f(v[i] for v in p.v) for i in range(3)] for f in (min, max)]
    return got


def plain(n): return not n.startswith(("Cave_", "Fx_", "Ooze_", "Heart_", "Growth", "Litter_", "Trace_", "Fit_", "St_Cave", "Ex_Cave", "Mine_Rock"))


def find(maps, size):
    count, meets = collections.Counter(), collections.defaultdict(collections.Counter)
    for m in maps:
        at = collections.defaultdict(list); all_ = []
        for l in open(f"{HERE}/{m}.tsv"):
            q = l.split("\t")
            if q[0] != "mesh" or q[1] not in size or abs(float(q[6]) - 1) > .01: continue
            all_.append((q[1], float(q[2]) / 100, -float(q[3]) / 100, float(q[4]) / 100, -float(q[5])))
        for a in all_: at[round(a[1] / 8), round(a[2] / 8), round(a[3] / 8)].append(a)
        for n, x, y, z, yaw in all_:
            count[n] += 1; lo, hi = size[n]; c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); seen = set(); k = [round(v / 8) for v in (x, y, z)]
            for o in ((i, j, l) for i in (-1, 0, 1) for j in (-1, 0, 1) for l in (-1, 0, 1)):
                for n2, x2, y2, z2, w2 in at.get((k[0] + o[0], k[1] + o[1], k[2] + o[2]), ()):
                    if abs((w2 - yaw + 180) % 360 - 180) > .5: continue
                    d = ((x2 - x) * c + (y2 - y) * s, (y2 - y) * c - (x2 - x) * s, z2 - z); lo2, hi2 = size[n2]
                    for a in range(3):
                        u, v = (a + 1) % 3, (a + 2) % 3
                        if abs(d[u]) > .02 or abs(d[v]) > .02 or abs(d[a]) < .3: continue
                        g = 1 if d[a] > 0 else -1; mine = (hi if g > 0 else lo)[a]; other = d[a] + (lo2 if g > 0 else hi2)[a]
                        if abs(mine - other) < CLOSE: seen |= {(a, g, round(mine, 3)), (a, g, round(other, 3))}
                        if abs(abs(d[a]) - 4) < .01 and a == 0 and abs(mine - other) < .5: seen.add((a, g, round(d[a] / 2, 3)))     # 4 m bays, with something that sticks out past the joint
            meets[n].update(seen)
    return {n: sorted(k for k, v in meets[n].items() if v >= SHARE * count[n]) for n in sorted(meets)}


if __name__ == "__main__":
    import kit; known = kit.K; maps = ("lantern_row", "surface"); names = {l.split("\t")[1] for m in maps for l in open(f"{HERE}/{m}.tsv") if l.startswith("mesh")}
    got = {n: q for n, q in find(maps, sizes(sorted(n for n in names if plain(n) and n in known))).items() if q}
    with open(HERE + "/seams.json", "w") as f: f.write("{\n" + ",\n".join(f"{json.dumps(n)}: {json.dumps(q)}" for n, q in got.items()) + "\n}\n")
    print(len(got), "pieces meet others flush")
