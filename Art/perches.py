"""Where the high places to shoot from stand (perch_kit.py): five of them, one in each open district that had nowhere like it. The Old Town has its belfries, Lowgate its footbridge and the
Docks their harbour light as well. The Terraces climb a hill and the Theatre is all indoors and alleys, so a tower there would look at roofs."""
import math, sys
sys.path.append(__file__.rsplit("/", 1)[0] + "/../Content/Python")
from districts import HALLS
from perch_kit import SHAPES, LAND, RUN, WIDE, DECK, NEST, TURN, nest, feet, top
WARM = (1, .47, .17)
P, L, PLACES = [], [], {}
#        which hall, how far along it and across it the first stair's top landing is, and the height of the ground
WHERE = {"Pe_Docks": ("Docks", 31.1, -35., -8.), "Pe_Gardens": ("Gardens", 19.6, -24.5, -8.), "Pe_Infirmary": ("Infirmary", 51.1, -33., -8.), "Pe_Gaol": ("Gaol", 34.1, -31.5, -8.), "Pe_Exchange": ("Exchange", 14.1, -5., 0.)}
def at(n, x, y):
    hall, u, v, _ = WHERE[n]; (x0, y0), turn = HALLS[hall][:2]; t = math.radians(turn); u, v = u + x, v + y; return x0 + u * math.cos(t) + v * math.sin(t), -y0 - u * math.sin(t) + v * math.cos(t)
CAMS = {}  # from below, and from the lookout across the hall
VIEW = {"Pe_Docks": ((-9, 15, 1.7), (21, 45)), "Pe_Gardens": ((-12, -9, 1.7), (36, 31)), "Pe_Infirmary": ((27, 9, 1.7), (19, 44)), "Pe_Gaol": ((22, 14, 1.7), (48, 10)), "Pe_Exchange": ((17, 12, 1.7), (44, -5))}
for n, (hall, u, v, floor) in WHERE.items():
    P.append((n, *at(n, 0, 0), floor, -HALLS[hall][1], 1)); c = nest(n); H = floor + top(n); PLACES[f"{hall}: perch"] = (*at(n, *c), H)
    for i, (x, y, d) in enumerate(feet(n)):  # one small lamp at the foot of each stair, too weak to cost a shadow. None in the lookout: it is for hiding in
        a = (x - d[0] * .69 - d[1] * 1.585, y - d[1] * .69 + d[0] * 1.585); P.append(("Mine_Lamp", *at(n, *a), floor + 2.1, 0, 1)); L.append((*at(n, *a), floor + 2.0, WARM, 55, .1, "Lamp")); PLACES[f"{hall}: perch, stair {i + 1}"] = (*at(n, x - d[0] * .5, y - d[1] * .5), floor)
for n, (a, b) in VIEW.items():
    floor, c, H = WHERE[n][3], nest(n), top(n); e = (c[0] - b[0], c[1] - b[1]); d = math.hypot(*e); k = n[3:].lower()
    CAMS["perch_" + k] = ((*at(n, *a[:2]), floor + a[2]), (*at(n, *c), floor + H * .62), 16); CAMS["from_" + k] = ((*at(n, c[0] - e[0] / d * 1.05, c[1] - e[1] / d * 1.05), floor + H + 1.65), (*at(n, *b), floor + 1), 20)
def on(x, y, z):
    """Is this on a perch, or on one of its stairs? For how footsteps sound."""
    for n, (hall, u, v, floor) in WHERE.items():
        (x0, y0), turn = HALLS[hall][:2]; t = math.radians(turn); X, Y = x - x0, -y - y0; a, long, *_ = SHAPES[n]; p, q = X * math.cos(t) + Y * math.sin(t) - u, X * math.sin(t) - Y * math.cos(t) - v; s, w = (p, q) if a == 0 else (q, p)
        if z > floor + .15 and -7.5 < s < long + 7.5 and abs(w) < 7.5: return n
def inside(x, y, z):
    """Is this a place you are meant to stand on a perch or its stairs? For check_routes.py: some perches rise above what their hall counts as inside. Little more than its own timbers, so that stepping off onto a roof still shows."""
    for n, (hall, u, v, floor) in WHERE.items():
        (x0, y0), turn = HALLS[hall][:2]; t = math.radians(turn); X, Y = x - x0, -y - y0; p, q = X * math.cos(t) + Y * math.sin(t) - u, X * math.sin(t) - Y * math.cos(t) - v; a, long, _, turns, *_ = SHAPES[n]
        if not floor - .2 < z < floor + top(n) + 1.1: continue  # up to the top of its handrail
        s, w = (p, q) if a == 0 else (q, p); c = nest(n)
        if -1.6 < s < long + 1.6 and abs(w) < DECK + .9 or abs(p - c[0]) < NEST[a] + .35 and abs(q - c[1]) < NEST[1 - a] + .35: return True
        for (ox, oy), k in zip(((0, 0), (long, 0) if a == 0 else (0, long)), turns):
            d = TURN[k]; e, f = (p - ox) * d[0] + (q - oy) * d[1], (q - oy) * d[0] - (p - ox) * d[1]
            if -LAND - .35 < e < 3 * LAND + RUN + .35 and abs(f) < WIDE + .35: return True
    return False
