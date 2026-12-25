"""The ways round that are not the railway: the Dead Road, from the Infirmary's mortuary to the Docks; the Gullet, from under the Gaol to the Gardens;
the Mourners' Way, from the Minster's graveyard to Lowgate; the Robbers' Cut, from the Exchange's strongroom to the Infirmary; and the Cleft, from the Terraces to the Gardens.
Three of them cross over the railway: the Smoke Gallery, the Navvies' Crossing and the Convicts' Walk.
Two are long and miss districts out: the Post Tube, from the Exchange to the Theatre, and the Dead Line, from the Terraces to the Gaol.
Where they run is in ways_kit.py. Everything here is laid out by how far along one it is, and how far to the left of its middle."""
import math, random
from ways_kit import WAYS, CUTS, start, WATER, VENTS, bridge_ends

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
    for i, s in enumerate(CUTS[way][:-1]): x, y, z = WAYS[way].at(start(way, i))[0]; P.append((f"Wy_{way}_{i + 1}", x, y, BED + z, 0, 1))  # at its own depth: districts.py goes by where a thing's origin is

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

# ---------------------------------------------------------------- the Mourners' Way: from the Minster's graveyard down to Lowgate, for the funeral trains
mo = WAYS["Mourners"]; HALL = [s for s, *_, wide, high in mo.fine if wide > 2.9]; H0, H1 = HALL[0], HALL[-1]; HM = (H0 + H1) / 2
for s, side, w in ((4.5, 1, 130), (22.5, -1, 0), (H0 + 1.4, 1, 150), (H1 - 1.4, -1, 150), (44, 1, 90), (60, 1, 130), (69, -1, 0), (75, 1, 110)): lamp("Mourners", s, side, w)
put("Wy_Bier", "Mourners", HM - 1.0, -1.7, 0, 3); put("Wy_Bier", "Mourners", HM + 2.6, 1.55, 0, -4); put("Wy_Bier", "Mourners", 65.5, -.55, 0, 14)
put("Bench", "Mourners", HM - 2.2, 2.55, 0, 180); put("Bench", "Mourners", HM + 1.8, -2.55, 0, 0); put("Papers", "Mourners", HM, .3, .005, 20); put("Suitcase_Open", "Mourners", HM - .6, 2.2, .02, 200)
light("Mourners", HM + .4, 0, 1.3, FIRE, 40, .1, "Fire"); light("Mourners", 55, .3, 1.5, COLD, 26, .3, "Inside"); light("Mourners", 14, 0, 2.2, COLD, 24, .3, "Inside")
put("Growth_Root", "Mourners", H1 - .8, 2.75, 0, 90, .5); light("Mourners", H1 - 1.2, 2.2, .7, RED, 26, .3, "Growth"); put("In_Body", "Mourners", 50.6, .55, 0, 4)
for s in (HM, 58, 72): put("Fx_Mist", "Mourners", s, 0, 0, s * 47 % 180, .4)

# ---------------------------------------------------------------- the Robbers' Cut: out of the back of the Exchange's strongroom
cut = WAYS["Cut"]
lamp("Cut", 6.0, 1, 100); light("Cut", 17.5, -.4, .5, FIRE, 40, .08, "Fire"); light("Cut", 34, .8, .6, FIRE, 46, .08, "Fire"); lamp("Cut", 48, -1, 100)
put("Tools_Dropped", "Cut", 17.0, .35, 0, 60); put("Crate", "Cut", 32.2, -1.15, 0, 12, .9); put("Barrel", "Cut", 33.5, -1.2, 0, 0, .9); put("Crate", "Cut", 34.6, -1.15, 0, 80, .8); put("In_Body", "Cut", 30.6, .8, 0, 10); put("Suitcase_Open", "Cut", 35.8, .9, .02, 60)
put("Suitcase_Open", "Cut", 37.4, -1.1, .02, 90)
for s in (25, 52): put("Fx_Mist", "Cut", s, 0, 0, s * 47 % 180, .35)

# ---------------------------------------------------------------- the Cleft: a crack in the rock from the Terraces to the Gardens, and a rope bridge
cl = WAYS["Cleft"]; ba, bb = bridge_ends(); DEEP = (ba + bb) / 2; far = lambda v: min(cl.fine, key=lambda q: math.dist(q[1:3], (v.x, v.y)))[0]; C0, C1 = far(ba), far(bb); CM = (C0 + C1) / 2
P.append(("Wy_Bridge", ba.x, ba.y, BED + ba.z, math.degrees(math.atan2(bb.y - ba.y, bb.x - ba.x)), 1))
lamp("Cleft", 5, 1, 110); [L.append((v.x, v.y, BED + v.z + 1.6, WARM, 150, .1, "Lamp")) or P.append(("Mine_Lamp", v.x, v.y, BED + v.z + 1.6, 0, 1)) for v in (ba.lerp(bb, -.035) + (ba - bb).cross((0, 0, 1)).normalized() * .72, bb.lerp(ba, -.035) + (ba - bb).cross((0, 0, 1)).normalized() * .72)]
for s, v, z, w in ((CM - 8, 3.4, 1.2, 130), (CM + 1, -3.6, 1.4, 190), (CM + 9, 3.2, 1.6, 120)): light("Cleft", s, v, z, RED, w, .6, "Growth")
light("Cleft", CM, 0, 13, COLD, 260, 1.5, "Inside"); light("Cleft", C1 + 14, .4, 1.8, RED, 50, .4, "Growth"); lamp("Cleft", cl.long - 6, -1, 110)
for n, s, v, yaw, size in (("Growth_Root", CM - 8, 4.4, 90, .9), ("Growth_Root_C", CM + 1, -4.6, -90, 1.), ("Growth_Root_D", CM + 9, 4.2, 90, .8), ("Growth_Root", C1 + 14, 1.4, 90, .5), ("In_Body", CM + 2.2, .8, 40, 1), ("In_Body", CM - 1.4, -1.6, 160, 1), ("Suitcase_Open", CM + 3.4, -.6, 70, 1), ("Planks_Fallen", CM + .6, 1.4, 30, 1), ("Rubble", CM - 4.6, -2.8, 0, 1), ("Rubble", CM + 6, 2.2, 80, .8), ("Barrel", C0 - 4.4, 1.2, 0, .9), ("Crate", C1 + 4.6, -1.8, 20, .9)): put(n, "Cleft", s, v, 0, yaw, size)
for s, z in ((CM - 6, 0), (CM + 5, 0), (CM, 3), (C1 + 20, 0)): put("Fx_Mist", "Cleft", s, 0, z, s * 47 % 180, .9 if s < C1 else .4)

# ---------------------------------------------------------------- the Scenery Canal: from under the Theatre's stage to the Docks
ca = WAYS["Canal"]; K0, K1 = ca.span("drain")[0]; KP = ca.span("pit")[0]
lamp("Canal", 8.2, -1, 110); lamp("Canal", K0 + 11, -1, 130); lamp("Canal", K1 + 2.4, 1, 130); light("Canal", K0 + 3.4, -.6, 1.3, FIRE, 34, .08, "Fire"); light("Canal", K0 + 18.6, -.7, 1.4, COLD, 40, .3, "Growth")
for i in range(3): put("Wy_Water", "Canal", K0 + .2 + (K1 - K0 - .4) * (i + .5) / 3, -.55, WATER)
put("Wy_Punt", "Canal", K0 + 6.4, -.85, WATER, 3); put("Wy_Punt", "Canal", K0 + 16.8, -.95, WATER, -6)
put("Th_Flat_A", "Canal", 7.6, .75, 0, 4, .8); put("Do_Rope", "Canal", K1 + 1.6, -.8); put("Crate", "Canal", K1 + 4.4, .8, 0, 12, .9); put("Papers", "Canal", 6.4, 0, .005, 40); put("In_Body", "Canal", K1 + 7.4, .5, 0, 3)
for s in (K0 + 5, K0 + 17, K1 + 6): put("Fx_Mist", "Canal", s, 0, 0, s * 47 % 180, .4)

# ---------------------------------------------------------------- the Main: the gallery of the great ichor pipe, from Lowgate to the Terraces
ma = WAYS["Main"]; ROUND = [s for s, *_, wide, high in ma.fine if wide > 3.2]; V0, V1 = ROUND[0], ROUND[-1]; VM = (V0 + V1) / 2
for s, w in ((3.4, 160), (17, 170), (33, 0), (47, 170), (V0 + .6, 190), (V1 + 11, 0), (V1 + 24, 170), (V1 + 38, 160), (V1 + 54, 0), (V1 + 66, 170), (ma.long - 4, 100)): lamp("Main", s, -1, w)
put("Ichor_Tank", "Main", VM, -2.2, 0, 90, 1); light("Main", VM, -1.2, 1.3, WARM, 90, .3, "Inside"); put("Tools_Dropped", "Main", VM - 1.6, .4, 0, 30); put("Crate", "Main", V1 - .4, -2.5, 0, 20, .9); put("Barrel", "Main", V0 + 1.0, -2.5, 0, 0, .9)
for s in (25.2, V1 + 18.4): put("Fx_Steam", "Main", s, .9, .95, 0, .5); light("Main", s, .4, 1.5, RED, 20, .3, "Growth")
put("In_Body", "Main", 39.5, -.6, 0, 5); put("Growth_Root", "Main", V1 + 46, .5, 0, 90, .5); light("Main", V1 + 46, .1, 1.3, RED, 36, .3, "Growth"); put("Bench", "Main", V1 + 31, -1.3, 0, 0, .9)
for s in (20, VM, V1 + 30, V1 + 58): put("Fx_Mist", "Main", s, 0, 0, s * 47 % 180, .4)

# ---------------------------------------------------------------- the three that go over the railway
def room(way): S = [s for s, *_, wide, high in WAYS[way].fine if wide > 3.6]; return S[0], S[-1], (S[0] + S[-1]) / 2
for way in VENTS:  # the grating, and what comes up through it
    x, y, turn, floor = VENTS[way]; P.append(("Wy_Grate_" + way, x, y, BED + floor, turn, 1)); L.append((x, y, BED + 4.2, WARM, 210, .3, "Inside")); P.append(("Fx_Steam", x, y, BED + floor - .6, 0, .9)); L.append((x, y, BED + floor + 1.1, WARM, 46, .5, "Inside"))
sg = WAYS["Smoke"]; G0, G1, GM = room("Smoke"); GU = sg.span("stair")[0]
lamp("Smoke", 3, 1, 140); lamp("Smoke", G0 - 1.6, -1, 0); lamp("Smoke", GM + .6, -1, 230); lamp("Smoke", GU[1] + 1.8, 1, 140); lamp("Smoke", (GU[0] + GU[1]) / 2, -1, 110); light("Smoke", G1 - .6, 2.8, .7, FIRE, 40, .08, "Fire")
put("Tools_Dropped", "Smoke", G0 + .5, 2.6, 0, 30); put("Crate", "Smoke", G1 - .1, 3.1, 0, 14, .9); put("Barrel", "Smoke", G1 - .2, -3.1, 0, 0, .9); put("In_Body", "Smoke", G0 + .7, -2.9, 0, 80); put("Papers", "Smoke", 9, .3, .005, 40); lamp("Smoke", 15, -1, 130); put("Crate", "Smoke", 19, 1.0, 0, 6, .8); put("Growth_Root", "Smoke", G1 - 3., 3.8, 0, 90, .6); light("Smoke", G1 - 3., 3., .8, RED, 44, .4, "Growth")
nv = WAYS["Navvy"]; N0, N1, NM = room("Navvy"); NA, NB = nv.span("stair"); P.append(("Wy_Hump", 479.63, -285.22, BED, -81.41, 1))
lamp("Navvy", NA[1] + 1.4, 1, 120); lamp("Navvy", NB[1] + 2, -1, 120); [(P.append(("Mine_Lamp", *on("Navvy", s, v)[:2], on("Navvy", s, v)[2] + 2.4, 0, 1)), light("Navvy", s, v, 2.3, WARM, w)) for s, v, w in ((N0 + 1.6, 1.8, 190), (N1 - 1.6, -1.6, 170))]
put("Ga_Barrow", "Navvy", N0 + 1.4, -2.4, 0, 30); put("Tools_Dropped", "Navvy", N0 + 2.8, 2.6, 0, 70); put("Planks_Fallen", "Navvy", N1 - 1.2, 2.3, 0, 20); put("Crate", "Navvy", N1 - .6, -2.9, 0, 30, .9); put("Barrel", "Navvy", N1 - 1.8, -3.1, 0, 0, .9); put("In_Body", "Navvy", N0 + .2, 2., 0, 60); put("Suitcase_Open", "Navvy", N1 - .4, 1.4, .02, 200)
light("Navvy", N0 + 2.2, -1.6, .5, FIRE, 40, .08, "Fire"); put("Growth_Root_C", "Navvy", NM, 3.9, 0, 90, .7); light("Navvy", NM, 2.9, .8, RED, 60, .4, "Growth")
cv = WAYS["Convict"]; Q0, Q1, QM = room("Convict"); QA, QB = cv.span("stair")
lamp("Convict", 1.8, 1, 130); lamp("Convict", (QA[0] + QA[1]) / 2, 1, 110); lamp("Convict", Q0 - 1.4, 1, 0); lamp("Convict", QM + .6, -1, 230); lamp("Convict", QB[1] + 1.6, 1, 140); lamp("Convict", QB[1] + 14, 1, 0); lamp("Convict", QB[1] + 26, 1, 130); lamp("Convict", (QB[0] + QB[1]) / 2, 1, 100)
put("Go_Bunk", "Convict", Q0 + 1.0, 3.2, 0, 0); put("Go_Shackles", "Convict", Q0 + .6, -2.9, 0, 0); put("Go_Pail", "Convict", Q0 + 2.4, 3.3); put("In_Body", "Convict", Q1 - .6, -2.8, 0, 100); put("Suitcase_Open", "Convict", Q1 - .4, 2.9, .02, 150); put("In_Body", "Convict", QB[1] + 19, .6, 0, 4); put("Go_Shackles", "Convict", QB[1] + 9.6, .7, 0, 0)
put("Growth_Root_D", "Convict", QB[1] + 21, 1.3, 0, 90, .45); light("Convict", QB[1] + 21, .5, .9, RED, 40, .3, "Growth"); light("Convict", Q1 - .6, 2.6, .7, FIRE, 36, .08, "Fire")
for way, S in (("Smoke", (4, G0 + 1, GU[1] + 2)), ("Navvy", (3, NM, NB[1] + 4)), ("Convict", (3, Q0 + 1, QB[1] + 8, QB[1] + 24))):
    for s in S: put("Fx_Mist", way, s, 0, 0, s * 47 % 180, .4)

# ---------------------------------------------------------------- the two long ones that miss districts out
def by(way, x, y): return min(WAYS[way].fine, key=lambda q: math.dist(q[1:3], (x, y)))[0]
def swing(way, s, v, z, w): put("Mine_Lamp", way, s, v, z); light(way, s, v, z - .1, WARM, w)
po = WAYS["Post"]; OF, FA, U0, U1 = by("Post", 302.6, -210.2), by("Post", 363.5, -415.5), by("Post", 338, -303), by("Post", 342, -329); UM = (U0 + U1) / 2; PS = po.span("stair")[0]
lamp("Post", 8.2, 1, 120); lamp("Post", 17, 1, 0); lamp("Post", (PS[0] + PS[1]) / 2, 1, 110)
put("Wy_Pigeonholes", "Post", OF - 1.6, 4.0, 0, 0); put("Wy_Pigeonholes", "Post", OF + 1.8, 4.0, 0, 0); put("Wy_Sacks", "Post", OF + 2.2, -2.5, 0, 40); put("Wy_Sacks", "Post", OF - 2.6, -2.7, 0, 200); put("Bench", "Post", OF - .2, -3.4, 0, 0, .9); put("Papers", "Post", OF, 1.4, .005, 30); put("Papers", "Post", OF + 2.4, .6, .005, 130)
swing("Post", OF - .6, 1.3, 2.7, 210); light("Post", OF + 2.6, -1.4, .5, FIRE, 38, .08, "Fire"); put("Wy_PostCar", "Post", OF + .6, 0, .04)
for x, y, side, w in ((311, -227, 1, 120), (319, -245.5, -1, 170), (328, -266.5, 1, 170), (331.6, -278.5, -1, 0), (349, -364, -1, 160), (354.6, -388, 1, 160), (370.6, -430, -1, 120), (375.4, -443, 1, 120)): lamp("Post", by("Post", x, y), side, w)
put("Wy_PostCar", "Post", by("Post", 323, -254.6), .5, .04, 9); put("Papers", "Post", by("Post", 324.6, -258), -.5, .01, 60); put("In_Body", "Post", by("Post", 317, -240), .8, 0, 4)
put("Wy_PostCar", "Post", UM - 6.5, 1.5, .02, 38); put("Wy_PostCar", "Post", UM + 2.4, -2.1, -.12, 205); put("Wy_PostCar", "Post", UM + 5.4, 1.9, -.1, 100); put("Wy_Sacks", "Post", UM - 1.4, 2.4, -.04, 90)
put("Papers", "Post", UM + .4, .6, .01, 80); put("In_Body", "Post", UM - 2.6, -2.6, .02, 120); light("Post", UM - 1.6, .9, .5, FIRE, 40, .08, "Fire")
for s, v, z, w in ((UM - 9, -2.2, 2.4, 110), (UM - 2, 3.2, 3.4, 190), (UM + 5, -3.0, 3.0, 190), (UM + 12, 2.0, 2.4, 110), (U0 - 11, .6, 1.7, 48), (U1 + 9, -.7, 1.7, 48)): light("Post", s, v, z, RED, w, .6 if w > 90 else .4, "Growth")
put("Growth_Root", "Post", UM - 3.6, 4.4, 0, 90, .9); put("Growth_Root_D", "Post", UM + 6, -4.3, 0, -90, .9); put("Growth_Root_C", "Post", by("Post", 351, -374), 1.5, 0, 90, .45); light("Post", by("Post", 351, -374), .7, .9, RED, 34, .3, "Growth")
put("Wy_Fan", "Post", FA + .4, 2.9, 0, 0, .88); put("Tools_Dropped", "Post", FA - 2., -2.4, 0, 60); put("Crate", "Post", FA + 2.6, -2.9, 0, 12, .9); put("Barrel", "Post", FA + 1.4, -3.1, 0, 0, .9); swing("Post", FA - .6, -.9, 2.6, 220); put("In_Body", "Post", FA - 3., 2.3, 0, 70)
for s in (12, OF, by("Post", 316, -238), UM - 5, UM + 6, by("Post", 352, -378), FA): put("Fx_Mist", "Post", s, 0, 0, s * 47 % 180, .4)

dl = WAYS["Dead"]; J0, J1 = dl.span("dug")[0][0], dl.span("dug")[-1][1]; JM = by("Dead", 610.4, -294.)
for s, w in ((3, 120), (dl.long - 3, 120), (dl.long - 13, 0)): lamp("Dead", s, 1, w)
for x, y, side, w in ((520, -123.0, 1, 120), (534, -132.2, 1, 120), (547, -145, 1, 230), (554, -153.6, -1, 230), (566, -169.4, -1, 210), (577, -187, -1, 210), (590, -213, 1, 210), (598.6, -238, -1, 210), (613, -334, 1, 220), (612.4, -349, -1, 220), (609.6, -374, 1, 0), (606, -389, 1, 220), (600.4, -410, -1, 190), (595, -424, -1, 170), (582, -447, 1, 150)): lamp("Dead", by("Dead", x, y), side, w)
W0 = by("Dead", 556, -155); put("Locomotive", "Dead", W0, 0, .1, 180); put("Minecart", "Dead", W0 + 7., .1, .08, 2); put("Minecart", "Dead", W0 + 9.8, -.2, .02, 24); put("Crate", "Dead", W0 - 6.6, 2.3, 0, 14); put("Barrel", "Dead", W0 - 5.4, 2.5, 0, 0, .9)
put("Planks_Fallen", "Dead", W0 + 13, 1.7, 0, 20); put("Tools_Dropped", "Dead", W0 + 11.8, -1.6, 0, 50); put("In_Body", "Dead", W0 + 15, -1.8, 0, 8)
for s, v in ((JM - 13, 2.4), (JM + 1, -3.), (JM + 13, 2.8)): swing("Dead", s, v, 3.2, 210)
put("Ga_Barrow", "Dead", JM - 8, 3.2, 0, 40); put("Yard_Crane", "Dead", JM + 2.5, 3.0, 0, 200, .8); put("Rubble", "Dead", JM - 2, -3.8, 0, 20); put("Rubble", "Dead", JM + 9, -3.4, 0, 110, .9); put("Tools_Dropped", "Dead", JM + 6, .8, 0, 80); put("Crate", "Dead", JM + 7.4, 4.0, 0, 30); put("Barrel", "Dead", JM - 4.6, 4.1); put("In_Body", "Dead", JM - 6, -1.6, 0, 60); put("In_Body", "Dead", JM + 11, 1.2, 0, 130); light("Dead", JM + 4.8, -.6, .5, FIRE, 46, .08, "Fire")
C9 = by("Dead", 612, -350); put("St_CarriageDead", "Dead", C9, .15, .08, 0); light("Dead", C9 + 1, 0, 2., COLD, 40, .4, "Inside")
D9 = by("Dead", 601, -409); put("Rubble", "Dead", D9, 2.1, 0, 30); put("Growth_Root_D", "Dead", D9 + 4, -3.1, 0, -90, .8); put("Growth_Root", "Dead", D9 + 9, 3.1, 0, 90, .7); [light("Dead", D9 + a, b, 1.3, RED, 60, .4, "Growth") for a, b in ((4, -2.1), (9, 2.1))]
for x, y in ((548, -145), (572, -178), (600, -244), (610, -290), (612, -312), (612, -345), (606, -390), (590, -434)): put("Fx_Mist", "Dead", by("Dead", x, y), 0, 0, x * 47 % 180, .7)

for way in ("Road", "Gullet", "Canal"):  # a street lamp beside each way out, so that you can find it from above
    s = WAYS[way].long - 2.2; put("IchorLamp_Post", way, s, -2.3, WAYS[way].at(WAYS[way].long)[0].z - WAYS[way].at(s)[0].z); q = P[-1]; L.append((q[1], q[2], q[3] + 3.3, WARM, 260, .12, "Lamp"))

def cam(way, a, va, za, b, vb, zb, lens): p, q = on(way, a, va), on(way, b, vb); return ((p[0], p[1], p[2] + za), (q[0], q[1], q[2] + zb), lens)
CAMS = {"y_shelves": cam("Road", 14.6, .5, 1.7, 22, -.4, 1.2, 15), "y_skulls": cam("Road", S0 + .2, .5, 1.75, ROOM + 1, -.6, 1.7, 14), "y_drain": cam("Road", D0 - .4, 1.2, 1.7, D0 + 9, -.3, .8, 15), "y_pit": (tuple(on("Road", road.long, 2.6)[:2]) + (BED + 1.7,), on("Road", PIT[0], -.4), 14), "y_mortuary": cam("Road", -3.4 + 3.5, 0, 1.7, 9, 0, .6, 15),
        "y_mourn": cam("Mourners", 1.2, .5, 1.7, 9, -.2, 1.3, 16), "y_biers": cam("Mourners", H0 + .2, 1.6, 1.75, H1, -1.2, 1.2, 14), "y_platform": cam("Mourners", 62, .7, 1.7, 72, -.3, 1.2, 15), "y_cut": cam("Cut", 9, .3, 1.7, 17, -.1, 1.0, 15), "y_store": cam("Cut", 27.4, .5, 1.7, 34.4, -.5, .8, 14),
        "y_bridge": cam("Cleft", C0 + 1.2, .15, 1.8, C0 + 14, 0, 4.6, 13), "y_below": cam("Cleft", CM - 7, -2.6, 1.7, CM + 7, 1.2, 7.4, 13), "y_crack": cam("Cleft", C1 + 7, .3, 1.7, C1 + 16, 0, 1.6, 15),
        "y_canal": cam("Canal", K0 - 1.2, .9, 1.7, K0 + 9, -.5, .7, 14), "y_main": cam("Main", 9, -.6, 1.75, 19, .2, 1.1, 14), "y_valves": cam("Main", V0 - 1.2, -.3, 1.8, VM + 3, .1, 1.1, 13),
        "y_smoke": cam("Smoke", G0 + .1, 1.2, 1.75, GM + 2.4, -.5, .3, 13), "y_door": ((348.6, -100.6, 1.7), (356.2, -104.8, 1.7), 15), "y_grate": cam("Smoke", GM - 2.6, .9, 1.7, GM + .3, 0, -2.4, 13), "y_navvy": cam("Navvy", N0 + .1, .8, 1.75, NM + 3, -.6, .7, 13), "y_navup": cam("Navvy", NA[0] - 1.6, 0, 1.7, NA[0] + 8, 0, 4.4, 14),
        "y_convict": cam("Convict", Q0 + .1, 1.4, 1.75, QM + 2.4, -.6, .4, 13), "y_chain": cam("Convict", QB[1] + 3.4, .5, 1.7, QB[1] + 12, -.6, 1.1, 15), "y_under": ((VENTS["Smoke"][0] - 4.6, VENTS["Smoke"][1] + 4.2, BED + 1.7), (VENTS["Smoke"][0], VENTS["Smoke"][1], BED + 5.6), 13),
        "y_office": cam("Post", OF - 3.8, -1.9, 1.75, OF + 3.4, 1.3, 1.0, 13), "y_tube": cam("Post", by("Post", 318.6, -244), -.5, 1.7, by("Post", 326, -262), .3, 1.1, 15), "y_burst": cam("Post", UM - 9.4, -1.2, 1.8, UM + 5, .6, 1.3, 13), "y_fan": cam("Post", FA - 3.6, -2.2, 1.75, FA + 1.6, 1.4, 1.5, 13), "y_postdoor": ((286.4, -157.5, 1.7), (291.4, -164.0, 1.6), 15),
        "y_works": cam("Dead", W0 - 12, 1.2, 1.8, W0 + 2, -.2, 1.4, 14), "y_dead": cam("Dead", by("Dead", 575, -183), -1.2, 1.8, by("Dead", 590, -214), .4, 1.6, 15), "y_cavern": cam("Dead", JM - 15, -2.6, 1.8, JM + 5, 1.2, 1.7, 13), "y_wreck": cam("Dead", C9 - 13, 1.6, 1.8, C9 + 2, -.4, 1.6, 14), "y_fall": cam("Dead", D9 - 7, -.8, 1.8, D9 + 8, .3, 1.5, 14),
        "y_dug": cam("Gullet", 8.2, .2, 1.7, 15, 0, 1.2, 15), "y_gullet": cam("Gullet", F0 + 6, 0, 1.7, F0 + 14, .1, 1.3, 14), "y_belly": cam("Gullet", B0 + 1.2, -1.6, 1.8, B1 - 3, 1.2, 1.7, 14), "y_up": cam("Gullet", UP0 - 6.4, 0, 1.7, UP0 + 4, 0, 2.6, 15)}
SPOTS = {("Road", "Dead Road"): {"under the mortuary": (11, 0), "among the shelves": (24, 0), "round room": (ROOM - 2.6, 0), "round room, far side": (ROOM + 2.4, 1.), "drain, dry side": ((D0 + D1) / 2, 1.4), "near the Docks": (PIT[0] - 9, 0), "out in the yard": (road.long, 0)},
         ("Canal", "Scenery Canal"): {"under the stage": (1.4, 0), "by the water": (8.4, 0), "on the ledge": ((K0 + K1) / 2, 1.4), "near the Docks": (K1 + 5, 0), "out on the quay": (ca.long, 0)},
         ("Main", "Main"): {"by the platform": (2, 0), "valve room": (VM, .5), "far part": (V1 + 40, -.4), "by the Terraces": (ma.long - 2, 0)},
         ("Smoke", "Smoke Gallery"): {"just inside": (2, 0), "through the cave": (24, 0), "beside the grating": (GM, 3.), "other side of it": (GM, -3.), "foot of the stair": (GU[1] + 2, 0), "by the Terraces": (sg.long, 0)},
         ("Navvy", "Navvies' Crossing"): {"by the Infirmary": (2, 0), "over the tunnel": (NM, 0), "far side": (NB[0] - .6, 0), "by the Gardens": (nv.long - 1, 0)},
         ("Convict", "Convicts' Walk"): {"by the Docks": (2, 0), "beside the grating": (QM, 3.), "other side of it": (QM, -3.), "foot of the stair": (QB[1] + 2, 0), "in the yard": (cv.long, 0)},
         ("Post", "Post Tube"): {"behind the trading floor": (3, 0), "despatch office": (OF - 2, 1.4), "burst open": (UM, 0), "fan room": (FA, 0), "by the Theatre": (po.long, 0)},
         ("Dead", "Dead Line"): {"by the Terraces": (1, 0), "foot of the stair": (by("Dead", 540.6, -138), 0), "past the works engine": (W0 + 12, 0), "cavern": (JM, 0), "past the carriage": (C9 + 9, 0), "past the fall": (D9 + 6, 0), "by the Gaol": (dl.long, 0)},
         ("Mourners", "Mourners' Way"): {"by the graveyard": (3, 0), "where the coffins wait": (HM, 0), "between the stairs": (43, 0), "by the station": (mo.long - 2, 0)},
         ("Cut", "Robbers' Cut"): {"behind the strongroom": (2, 0), "their store": (32, .5), "by the Infirmary": (cut.long - 2, 0), "out in the yard": (cut.long + 0, 0)},
         ("Cleft", "Cleft"): {"by the Terraces": (3, 0), "near lip": (C0 - 1, 0), "far lip": (C1 + 1.5, 0), "the bottom": (CM, 0), "by the Gardens": (cl.long - 3, 0)},
         ("Gullet", "Gullet"): {"where they broke through": (3, 0), "first of the flesh": (F0 + 4, 0), "in its belly": ((B0 + B1) / 2, -2.), "past the belly": (B1 + 9, 0), "near the Gardens": (UP0 - 9, 0), "behind the glasshouse": (gut.long, 0)}}
PLACES = {f"{name}: {what}": on(way, *q) for (way, name), spots in SPOTS.items() for what, q in spots.items()}
PLACES["Cleft: middle of the bridge"] = (DEEP.x, DEEP.y, BED + DEEP.z - 1.5)
def near(way, x, y): return min((math.dist((x, y), q[1:3]) - q[4], q[3]) for q in WAYS[way].fine[::4])
def inside(x, y, z):
    for way in WAYS:
        d, f = near(way, x, y)
        if d < 1.1 and f - 1.2 < z - BED < f + (12 if way == "Cleft" else 3): return True
    return False
