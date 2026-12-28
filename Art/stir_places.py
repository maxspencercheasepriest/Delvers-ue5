"""Finds where the finished map would drip and where a steam pipe could run up a wall, and writes Art/stir.tsv. It looks at the real map: a flat dry floor with a roof over it that a drop can
fall from; a flat bare wall with floor in front of it. Run it again after moving things about (it takes about six minutes):  python3 Art/stir_places.py"""
import math, os, random, sys
import kit
from kit import V
sys.path.append(kit.HERE + "/../Content/Python")
import districts, stir, water, wading
LEAKS, PIPES = 7, 3                                                    # at most, to a district
WAYS = 3                                                               # leaks in a tunnel between districts
game = lambda q: (q.x, -q.y, q.z)
def wet(q):
    x, y, z = (100 * c for c in game(q)); return any(water.covers(r, x, y) and abs(r["top"] - z) < 200 for r in (*water.RIVERS["LanternRow"], *WATER))


LAMPS = [(V((float(q[2]) / 100, -float(q[3]) / 100, float(q[4]) / 100)), float(q[8])) for q in (l.split("\t") for l in open(kit.HERE + "/lantern_row.tsv")) if q[0] == "light" and q[1] not in ("Ambient", "Cave", "Moon")]
def lit(T, q):
    """Whether a lamp shines on a place: nobody sees a drop fall in the dark."""
    for at, w in LAMPS:
        d = at - q; far = d.length
        if far < 9 and w / max(far, 1) ** 2 > 5 and (T.ray_cast(q, d / far, far - .5)[0] is None): return True
    return False


def leak(T, s):
    """The floor under a place to stand, and the roof over it, if a puddle would lie there."""
    hit, nm, _, _ = T.ray_cast(s + V((0, 0, 1.2)), V((0, 0, -1)), 2.5)
    if hit is None or nm.z < .995 or wet(hit): return None
    for i in range(24):   # the floor has to be flat, and all of it there
        a = i * math.pi / 4; r = (.2, .38, .56)[i // 8]; h = T.ray_cast(hit + V((r * math.cos(a), r * math.sin(a), .4)), V((0, 0, -1)), .6)[0]
        if h is None or abs(h.z - hit.z) > .006: return None
    top = T.ray_cast(hit + V((0, 0, .1)), V((0, 0, 1)), stir.ROOF / 100)[0]
    return None if top is None or top.z - hit.z < 2.3 or not lit(T, hit + V((0, 0, .5))) else (hit, top.z - hit.z - .03)


def pipe(T, s, r):
    """The foot of a flat bare wall near a place to stand, and which way it faces."""
    a = r.uniform(0, 2 * math.pi); hit, nm, _, far = T.ray_cast(s + V((0, 0, 1.4)), V((math.cos(a), math.sin(a), 0)), 6)
    if hit is None or far < .9 or abs(nm.z) > .02: return None
    if nm.x * math.cos(a) + nm.y * math.sin(a) > 0: nm = -nm
    out = V((nm.x, nm.y, 0)).normalized(); along = V((-out.y, out.x, 0))
    floor = T.ray_cast(hit + out * .14, V((0, 0, -1)), 2.2)[0]
    if floor is None or wet(floor): return None
    for z in (.1, .5, .9, 1.4, 1.9, 2.4, 2.6):   # bare: nothing stands out of it, no window or door in it
        for u in (-.45, -.22, 0, .22, .45):
            h, n, _, d = T.ray_cast(V((hit.x, hit.y, floor.z + z)) + along * u + out * .6, -out, .8)
            if h is None or abs(d - .6) > .035 or abs(n.dot(out)) < .96: return None
    for u in (.4, .9, 1.3):   # and room for the steam
        if T.ray_cast(V((hit.x, hit.y, floor.z + 1.42)) + out * (.2 + u * .5), along, u)[0] is not None: return None
        if T.ray_cast(V((hit.x, hit.y, floor.z + 1.42)) + out * (.2 + u * .5) + along * u, V((0, 0, -1)), 2.2)[0] is None: return None
    if not lit(T, V((hit.x, hit.y, floor.z + 1.4)) + out * .5): return None
    foot = V((hit.x, hit.y, floor.z)); return foot, math.degrees(math.atan2(out.x, -out.y))   # models face -y


def find(T, spots, seed=7):
    r = random.Random(seed); by, out = {}, []
    for s in spots: by.setdefault(districts.of(*game(s)), []).append(s)
    for name, all_ in sorted(by.items()):
        hall = name in districts.HALLS or name == districts.OLD; got = {"leak": [], "pipe": []}
        for kind, most, apart in (("leak", LEAKS * (2 if name == districts.OLD else 1) if hall else WAYS, 9.), ("pipe", PIPES * (2 if name == districts.OLD else 1) if hall else 0, 16.)):
            for _ in range(9000 if hall else 2500):
                if len(got[kind]) >= most: break
                s = r.choice(all_) + V((r.uniform(-.9, .9), r.uniform(-.9, .9), 0)); q = leak(T, s) if kind == "leak" else pipe(T, s, r)
                if q and all((q[0] - o[0]).length > (apart if o in got[kind] else 1.5) for o in got["leak"] + got["pipe"]): got[kind].append(q)
            for q, v in got[kind]: x, y, z = game(q); out.append((kind, x * 100, y * 100, z * 100, 0. if kind == "leak" else -v, v * 100 if kind == "leak" else 0.))
        print(name, {k: len(v) for k, v in got.items()})
    return out


WATER = wading.read(kit.HERE + "/lantern_row.tsv", "LanternRow")
if __name__ == "__main__":
    kit.scene(); got = find(kit.city(), kit.standing())
    with open(kit.HERE + "/stir.tsv", "w") as f: f.writelines("\t".join([q[0], *("%.1f" % v for v in q[1:])]) + "\n" for q in got)
