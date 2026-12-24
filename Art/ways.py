"""The ways round that are not the railway: the Dead Road, from the Infirmary's mortuary to the Docks, and the Gullet, from under the Gaol to the Gardens.
Where they run is in ways_kit.py. Everything here is laid out by how far along one it is, and how far to the left of its middle."""
import math, random
from ways_kit import WAYS, CUTS, WATER

BED = -8.
P, L, R = [], [], random.Random(41)
WARM, FIRE, RED, COLD = (1, .60, .26), (1, .50, .18), (1, .16, .09), (.60, .55, .62)
def on(way, s, v=0.): c, wide, high, d = WAYS[way].at(s); return c.x - d.y * v, c.y + d.x * v, BED + c.z
def put(n, way, s, v=0., z=0., yaw=0., size=1): x, y, f = on(way, s, v); P.append((n, x, y, f + z, WAYS[way].heading(s) + yaw, size))
def light(way, s, v, z, c, w, r=.1, kind="Lamp"): x, y, f = on(way, s, v); L.append((x, y, f + z, c, w, r, kind))
def lamp(way, s, side, w=170):
    wide = WAYS[way].at(s)[1]; put("IchorLamp_Wall" if w else "IchorLamp_WallDead", way, s, side * (wide - .12), 1.75, 0 if side > 0 else 180); (light(way, s, side * (wide - .7), 1.85, WARM, w) if w else None)
def middle(way, kind): a, b = WAYS[way].span(kind)[0][0], WAYS[way].span(kind)[-1][1]; return a, b
for way in WAYS:
    for i, s in enumerate(CUTS[way][:-1]): x, y, z = WAYS[way].at(s)[0]; P.append((f"Wy_{way}_{i + 1}", x, y, BED + z, 0, 1))  # at its own depth: districts.py goes by where a thing's origin is

# ---------------------------------------------------------------- the Dead Road
road = WAYS["Road"]; S0, S1 = middle("Road", "skulls"); ROOM = (S0 + S1) / 2 + .1; D0, D1 = road.span("drain")[0]; PIT = road.span("pit")[0]
lamp("Road", 2.0, 1, 90); lamp("Road", 13.5, -1, 0); lamp("Road", 28.4, 1, 120); lamp("Road", D0 - 3.4, 1, 130); lamp("Road", D1 + 3.0, -1, 150); lamp("Road", PIT[0] - 8.4, 1, 0)
put("Wy_Pillar", "Road", ROOM); [light("Road", ROOM + 1.35 * math.cos(a), 1.35 * math.sin(a), .75, FIRE, 42, .1, "Fire") for a in (.4, 2.5, 4.6)]; light("Road", ROOM, 2.6, 3.4, FIRE, 40, .5, "Inside")
n = 3
for i in range(n): s = D0 + .3 + (D1 - D0 - .6) * (i + .5) / n; put("Wy_Water", "Road", s, -.55, WATER)
light("Road", (D0 + D1) / 2, -.4, 1.5, COLD, 60, .3, "Growth"); light("Road", D0 + 5, -1.2, .5, RED, 34, .3, "Growth"); light("Road", 18, .7, 1.2, FIRE, 34, .08, "Fire"); light("Road", 45, -.6, 1.2, FIRE, 30, .08, "Fire")
put("Growth_Root", "Road", D0 + 5.4, -1.8, -.7, -90, .55); put("Growth_Root_C", "Road", D0 + 17, -1.85, -.7, -90, .5)
put("Barrel", "Road", D1 + 4.6, .82, 0, 20, .9); put("Crate", "Road", D1 + 6.0, .78, 0, 8, .9); put("Crate", "Road", PIT[0] - 6.8, -.8, 0, 90, .8); put("Tools_Dropped", "Road", D1 + 4.4, -.5)  # what the lightermen brought in this way and did not declare
put("In_Body", "Road", 24.8, .5, 0, 6); put("Papers", "Road", ROOM - 2.6, .6, .005, 30)
for s in (16, 34, D0 + 4, D0 + 18, D1 + 12): put("Fx_Mist", "Road", s, 0, 0, s * 47 % 180, .4)

# ---------------------------------------------------------------- the Gullet
gut = WAYS["Gullet"]; F0, F1 = gut.span("flesh")[0][0], gut.span("flesh")[-1][1]; B0, B1 = middle("Gullet", "belly"); UP0 = gut.span("pit")[0][0]
put("Wy_Frame", "Gullet", .55, 0, 0, 90)
lamp("Gullet", 4.6, 1, 110); light("Gullet", 14.5, .3, 1.5, FIRE, 40, .08, "Fire"); lamp("Gullet", UP0 - 12.0, -1, 110)
put("Tools_Dropped", "Gullet", 12.2, .45, 0, 40); put("In_Body", "Gullet", F0 - 3.4, -.45, 0, -8)
for i in range(9):
    s = F0 + 3 + (B0 - F0 - 5) * i / 4 if i < 5 else B1 + 3 + (F1 - B1 - 5) * (i - 5) / 3; light("Gullet", s, .7 * (-1) ** i, 1.7, RED, 52, .4, "Growth")
for s, v, w in ((B0 + 3, -2.6, 130), ((B0 + B1) / 2, 2.4, 170), (B1 - 2.6, -2.2, 110)): light("Gullet", s, v, 3.1, RED, w, .6, "Growth")
put("St_CarriageDead", "Gullet", (B0 + B1) / 2 + .2, 1.7, -.82, 183)  # it swallowed a carriage once, and has been at it ever since
light("Gullet", (B0 + B1) / 2 - 2, 1.7, 1.6, FIRE, 26, .08, "Fire"); put("Suitcase_Open", "Gullet", B0 + 2.6, -1.6, .02, 30); put("In_Body", "Gullet", B1 - 2.4, -1.6, .02, 70); put("St_Luggage_A", "Gullet", B1 - 4.6, -2.5, .02, 12)
for s in (F0 + 6, B0 + 4, B1 - 2, F1 - 6): put("Fx_Mist", "Gullet", s, 0, 0, s * 47 % 180, .4)

for way in ("Road", "Gullet"):  # a street lamp beside each way out, so that you can find it from above
    s = WAYS[way].long - 2.2; put("IchorLamp_Post", way, s, -2.3, WAYS[way].at(WAYS[way].long)[0].z - WAYS[way].at(s)[0].z); q = P[-1]; L.append((q[1], q[2], q[3] + 3.3, WARM, 260, .12, "Lamp"))

def cam(way, a, va, za, b, vb, zb, lens): p, q = on(way, a, va), on(way, b, vb); return ((p[0], p[1], p[2] + za), (q[0], q[1], q[2] + zb), lens)
CAMS = {"y_shelves": cam("Road", 14.6, .5, 1.7, 22, -.4, 1.2, 15), "y_skulls": cam("Road", S0 + .2, .5, 1.75, ROOM + 1, -.6, 1.7, 14), "y_drain": cam("Road", D0 - .4, 1.2, 1.7, D0 + 9, -.3, .8, 15), "y_pit": (tuple(on("Road", road.long, 2.6)[:2]) + (BED + 1.7,), on("Road", PIT[0], -.4), 14), "y_mortuary": cam("Road", -3.4 + 3.5, 0, 1.7, 9, 0, .6, 15),
        "y_dug": cam("Gullet", 8.2, .2, 1.7, 15, 0, 1.2, 15), "y_gullet": cam("Gullet", F0 + 6, 0, 1.7, F0 + 14, .1, 1.3, 14), "y_belly": cam("Gullet", B0 + 1.2, -1.6, 1.8, B1 - 3, 1.2, 1.7, 14), "y_up": cam("Gullet", UP0 - 6.4, 0, 1.7, UP0 + 4, 0, 2.6, 15)}
SPOTS = {("Road", "Dead Road"): {"under the mortuary": (11, 0), "among the shelves": (24, 0), "round room": (ROOM - 2.6, 0), "round room, far side": (ROOM + 2.4, 1.), "drain, dry side": ((D0 + D1) / 2, 1.4), "near the Docks": (PIT[0] - 9, 0), "out in the yard": (road.long, 0)},
         ("Gullet", "Gullet"): {"where they broke through": (3, 0), "first of the flesh": (F0 + 4, 0), "in its belly": ((B0 + B1) / 2, -2.), "past the belly": (B1 + 9, 0), "near the Gardens": (UP0 - 9, 0), "behind the glasshouse": (gut.long, 0)}}
PLACES = {f"{name}: {what}": on(way, *q) for (way, name), spots in SPOTS.items() for what, q in spots.items()}
def near(way, x, y): return min((math.dist((x, y), q[1:3]) - q[4], q[3]) for q in WAYS[way].fine[::4])
def inside(x, y, z):
    for way in WAYS:
        d, f = near(way, x, y)
        if d < 1.1 and f - 1.2 < z - BED < f + 3: return True
    return False
