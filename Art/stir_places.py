"""Finds where the finished map would drip and where a steam pipe could run up a wall, and writes Art/stir.tsv. It looks at the real map: a flat dry floor with a roof over it that a drop can
fall from; a flat bare wall with floor in front of it; flat paving for a grate; flat ground under the open cavern; two walls to hang washing between. Run it again after moving things about (it takes about six minutes):  python3 Art/stir_places.py"""
import math, os, random, sys
import kit
from kit import V
sys.path.append(kit.HERE + "/../Content/Python")
import districts, stir, water, wading
LEAKS, PIPES, GRATES, FALLS = 7, 3, 6, 6                                                    # at most, to a district
LINES = {"OldTown": 12, "Terraces": 12, "Docks": 6, "Exchange": 4, "Gaol": 0, "Theatre": 4, "Infirmary": 3, "Lowgate": 4, "Gardens": 0}   # washing, where people lived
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


STEAM = [V((float(q[2]) / 100, -float(q[3]) / 100, float(q[4]) / 100)) for q in (l.split("\t") for l in open(kit.HERE + "/lantern_row.tsv")) if q[1] == "Fx_Steam"]
def flat(T, hit, offs, off=.007):
    for x, y in offs:
        h, n, _, _ = T.ray_cast(hit + V((x, y, .4)), V((0, 0, -1)), .6)
        if h is None or abs(h.z - hit.z) > off or n.z < .99: return False
    return True


def grate(T, s, r):
    """Paving out of doors, flat for as far as a grate reaches, with room over it for the steam. It lies square to the nearest wall."""
    old = [q for q in STEAM if (q - s).length < 6]                     # steam that comes out of nothing gets a grate to come out of
    if old: s = V((old[0].x + r.uniform(-.5, .5), old[0].y + r.uniform(-.5, .5), old[0].z))
    hit, nm, _, _ = T.ray_cast(s + V((0, 0, 1.2)), V((0, 0, -1)), 2.5)
    if hit is None or nm.z < .995 or wet(hit): return None
    if T.ray_cast(hit + V((0, 0, .3)), V((0, 0, 1)), 7)[0] is not None: return None
    near, yaw = 9, 0.
    for i in range(16):
        a = i * math.pi / 8; h, n, _, d = T.ray_cast(hit + V((0, 0, 1)), V((math.cos(a), math.sin(a), 0)), 9)
        if h is not None and d < near and abs(n.z) < .1: near, yaw = d, math.atan2(n.y, n.x) + math.pi / 2
    if near < .8 or near > 8: return None
    c, w = math.cos(yaw), math.sin(yaw)
    if not flat(T, hit, [(x * c - y * w, x * w + y * c) for x in (-.66, -.33, 0, .33, .66) for y in (-.41, -.2, 0, .2, .41)]): return None
    if not old and not lit(T, hit + V((0, 0, 1.2))): return None
    return hit, 0. if old else 1., math.degrees(yaw)


def fall(T, s):
    """Flat ground with nothing over it but the cavern."""
    hit, nm, _, _ = T.ray_cast(s + V((0, 0, 1.2)), V((0, 0, -1)), 2.5)
    if hit is None or nm.z < .995 or wet(hit) or not flat(T, hit, [(R * math.cos(a * math.pi / 5), R * math.sin(a * math.pi / 5)) for R in (.3, .6, .9) for a in range(10)], .012): return None
    high = min((T.ray_cast(hit + V((.6 * x, .6 * y, .1)), V((0, 0, 1)), 99)[3] or 99) for x, y in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
    if high < 13: return None                                          # that is a roof, and not the cave's
    return (hit, 100 * min(high, stir.FALL["HIGHEST"] / 100)) if lit(T, hit + V((0, 0, .5))) else None


def line(T, s, r):
    """Two walls facing each other over a street, for a washing line between them, high enough to walk under."""
    floor = T.ray_cast(s + V((0, 0, 1.2)), V((0, 0, -1)), 2.5)[0]
    if floor is None: return None
    a, z = r.uniform(0, math.pi), r.uniform(4.0, 6.2); d = V((math.cos(a), math.sin(a), 0)); at = floor + V((0, 0, z)); p, n, _, _ = T.ray_cast(at, d, 11)
    if p is None or abs(n.z) > .15: return None
    d = V((n.x, n.y, 0)).normalized(); d = d if d.dot(p - at) > 0 else -d   # straight across from the wall it met
    p, n, _, _ = T.ray_cast(at, d, 11); q, m, _, _ = T.ray_cast(at, -d, 11)
    if p is None or q is None or abs(n.dot(d)) < .9 or abs(m.dot(d)) < .9: return None
    far = (p - q).length; kind = "line6" if far < 7.6 else "line9"; size = far / (6 if kind == "line6" else 9)
    if not .72 < size < 1.2: return None
    if T.ray_cast(at, V((0, 0, 1)), 5)[0] is not None and r.random() < .7: return None
    side = V((-d.y, d.x, 0))
    for o in (-.6, 0, .6):   # nothing where the washing hangs or blows
        for low in (.3, .9, 1.5):
            if T.ray_cast(q + d * .3 + side * o - V((0, 0, low * size)), d, far - .6)[0] is not None: return None
    for u in (.2, .5, .8):   # and 2.2 m to walk under it, all along
        if T.ray_cast(q + d * far * u - V((0, 0, 1.7 * size)), V((0, 0, -1)), 2.2)[0] is not None: return None
    mid = (p + q) / 2
    return (mid, size, math.degrees(math.atan2(d.y, d.x)), kind) if lit(T, mid - V((0, 0, .8 * size))) else None


def more(T, spots, seed=11):
    """Grates, falling drops and washing lines."""
    r = random.Random(seed); by, out = {}, []
    for s in spots: by.setdefault(districts.of(*game(s)), []).append(s)
    for name, all_ in sorted(by.items()):
        if name not in districts.HALLS and name != districts.OLD: continue
        if name == districts.OLD: all_ = [s for s in all_ if s.z < 2.5]     # its streets, and not up the Minster
        two = 2 if name == districts.OLD else 1; got = []
        for kind, make, most, apart in (("grate", lambda s: grate(T, s, r), GRATES * two, 12.), ("fall", lambda s: fall(T, s), FALLS * two, 14.), ("line", lambda s: line(T, s, r), LINES.get(name, 0), 7.)):
            n = 0
            for _ in range(14000):
                if n >= most: break
                q = make(r.choice(all_) + V((r.uniform(-.9, .9), r.uniform(-.9, .9), 0)))
                if q and all((q[0] - o[1][0]).length > (apart if o[0] == kind else 2.5) for o in got): got.append((kind, q)); n += 1
        for kind, q in got: x, y, z = game(q[0]); out.append((q[3] if kind == "line" else kind, x * 100, y * 100, z * 100, -q[2] if len(q) > 2 else 0., q[1]))
        print(name, {k: sum(o[0] == k for o in got) for k in ("grate", "fall", "line")}, flush=True)
    return out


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
    kit.scene(); got = find(kit.city(), kit.standing()); got += more(kit.city(), kit.standing())
    with open(kit.HERE + "/stir.tsv", "w") as f: f.writelines("\t".join([q[0], *("%.1f" % v for v in q[1:5]), "%.3g" % q[5] if q[5] < 10 else "%.1f" % q[5]]) + "\n" for q in got)
