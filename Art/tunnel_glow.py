"""The faint light that finds its way down the tunnels from one lamp to the next: half a lux or so where there would be nothing at all. It stands in for
light thrown back by the walls, has no shadow and no lamp to be seen, and stops within the tunnel. Halls have their own ("Ambient", "Cave").
It goes where a lamp's own light has worn thin, and not where a hall's soft light already comes in. python3 Art/tunnel_glow.py puts it into the map again."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.append(HERE + "/../Content/Python")
import districts
STRONG, EVERY, CLEAR, HIGH, COLD = 44, 9., 7., 2.9, (.42, .58, .72)   # candela-ish like every "light" here, m between, m from any lamp, m over the floor


def fills(lamps):
    """lamps: (x, y, z, colour, strength, radius, kind), metres, Blender's axes. Gives more of the same."""
    from ways_kit import WAYS
    BED, spots = -8., []
    for name, q in districts.TRACKS.items():
        if name.startswith("Line"):
            spots += walk(q)
    a, b = districts.LINES["Line1"]; (cx, cy), r = districts.CORE, districts.RADIUS
    spots += walk([(cx + r * math.sin(s / r), cy - r * math.cos(s / r)) for s in [a + (b - a) * i / 40 for i in range(41)]])
    spots = [(x, -y, BED + HIGH) for x, y in spots]
    for w in WAYS.values():
        for i in range(int(w.long / EVERY)):
            c, wide, high, d = w.at((i + .5) * EVERY); spots.append((c.x, c.y, BED + c.z + min(HIGH, high * .8)))
    out = []
    for p in spots:
        here = districts.of(p[0], -p[1], p[2])
        if here in districts.HALLS or here == districts.OLD: continue
        if any(math.dist(p, l[:3]) < (CLEAR if l[4] >= 60 else 3.) for l in lamps if l[6] not in ("Ambient", "Cave")): continue
        if sum(l[4] / max(1., math.dist(p, l[:3])) ** 2 * .163 for l in lamps if l[6] in ("Ambient", "Cave") and math.dist(p, l[:3]) < min(40., l[4] ** .5)) > .7: continue
        out.append((*(round(v, 2) for v in p), COLD, STRONG, 6., "Ambient"))
    return out


def walk(q):
    """Points along a bent line, EVERY metres."""
    out, left = [], EVERY / 2
    for a, b in zip(q, q[1:]):
        n = math.dist(a, b)
        while left <= n: out.append((a[0] + (b[0] - a[0]) * left / n, a[1] + (b[1] - a[1]) * left / n)); left += EVERY
        left -= n
    return out


if __name__ == "__main__":
    path = HERE + "/lantern_row.tsv"; rows = open(path).read().splitlines(True); mine = lambda q: q[0] == "light" and q[1] == "Ambient" and float(q[8]) == STRONG
    rows = [r for r in rows if not mine(r.split("\t"))]; lit = [r.split("\t") for r in rows if r.startswith("light\t")]
    L = [(float(q[2]) / 100, -float(q[3]) / 100, float(q[4]) / 100, tuple(map(float, q[5:8])), float(q[8]), float(q[9]) / 100, q[1]) for q in lit]; new = fills(L)
    at = max(i for i, r in enumerate(rows) if r.startswith("light\t")) + 1
    rows[at:at] = [f"light\t{k}\t{x*100:.1f}\t{-y*100:.1f}\t{z*100:.1f}\t{c[0]}\t{c[1]}\t{c[2]}\t{w}\t{r*100:.1f}\n" for x, y, z, c, w, r, k in new]
    open(path, "w").write("".join(rows)); print(len(new), "faint lights in the tunnels")
