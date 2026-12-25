"""The Exchange, the third district of the ring: a square, a glass-roofed arcade of shops, the trading floor under its dome, and the bank with its vault.
The railway goes by underneath; a stair climbs from it to the square. Laid out in its own axes: a runs in from the railway towards the core of the
beast, b along the ring (away from the station), z up from the street. lantern_row.py adds it to the map."""
import math, random
import lowgate as LG
WARM, FIRE, RED, COLD, GREEN = (1, .47, .17), (1, .38, .11), (1, .09, .05), (.42, .58, .72), (.55, .80, .42)
P, L = [], []; R = random.Random(8); BED = LG.BED

# ---------------------------------------------------------------- the line, on from the station: 8 m at a time, bending round the ring
TURN, DOOR, N = 1.5, 7, 10  # degrees each piece bends; which piece has the door in it; how many pieces
TRACK, at, head = [], [*LG.world(LG.LEN + 24, 0)], -LG.A
for i in range(N):
    t = math.radians(head - TURN * (i + .5)); TRACK.append((at[0] + 4 * math.cos(t), at[1] + 4 * math.sin(t), math.degrees(t))); at = [at[0] + 8 * math.cos(t), at[1] + 8 * math.sin(t)]
def on_line(k, v=0., du=0.):
    """A place in the k-th piece: v to the left of its middle, du along it."""
    x, y, h = TRACK[k]; t = math.radians(h); return x + du * math.cos(t) - v * math.sin(t), y + du * math.sin(t) + v * math.cos(t), h
def tput(n, k, v=0., du=0., z=BED, yaw=0., s=1): x, y, h = on_line(k, v, du); P.append((n, x, y, z, h + yaw, s))
def tlight(k, v, du, z, c, w, r=.1, kind="Lamp"): x, y, _ = on_line(k, v, du); L.append((x, y, BED + z, c, w, r, kind))
for k in range(N): tput("St_TunnelDoor" if k == DOOR else "St_Tunnel", k)
tput("Rubble", N - 1, 3.0, 1.6, s=1.3, yaw=30); tput("Growth_Root", N - 1, 3.6, 3.0, yaw=0, s=1.1); tlight(N - 1, 2.6, 1.4, 1.7, RED, 70, .5, "Growth")  # (the line goes on from here to the Terraces: terraces.py)
for k, on in ((0, 1), (2, 0), (4, 1), (6, 1), (7, 1)): tput("IchorLamp_Wall" if on else "IchorLamp_WallDead", k, 3.72, 2., BED + 2.3); (tlight(k, 2.95, 2., 2.4, WARM, 240) if on else None)
tput("St_CarriageDead", 3, 1.86, 1.0); tlight(3, 2.3, 1, 2.4, RED, 26, .3, "Growth"); tput("Crate", 5, -2.6, 0, yaw=12); tput("Crate", 5, -2.6, 1.3, yaw=40, s=.8); tput("Suitcase_Open", 6, -.1, 1, yaw=70); tput("Growth_Root", 1, 3.6, 0, s=.8)
for k in (1, 3, 5, 7, 9): tput("Fx_Mist", k, 0, 0, BED, k * 47 % 180, .75)

# ---------------------------------------------------------------- the district's own axes
X0, Y0, H = TRACK[DOOR]; T = math.radians(H - 90); C, S = math.cos(T), math.sin(T)
def world(a, b): b -= 1; return X0 + a * C - b * S, Y0 + a * S + b * C  # (the door is at b = 1, so that the square's paving falls right)
def local(x, y): x, y = x - X0, y - Y0; return x * C + y * S, -x * S + y * C + 1
def put(n, a, b=0., z=0., yaw=0., s=1): P.append((n, *world(a, b), z, yaw + H - 90, s))
def light(a, b, z, c, w, r=.12, kind="Lamp"): L.append((*world(a, b), z, c, w, r, kind))
def lamp(n, a, b, z, yaw, on=1, w=220):
    put(n if on else n + "Dead", a, b, z, yaw); t = math.radians(yaw); o = .92 if n.endswith("Post") else .8
    if on: light(a + o * math.sin(t), b - o * math.cos(t), z + (2.8 if n.endswith("Post") else .1), WARM, w, .09)
def hang(a, b, z, w, s=1): put("Ichor_Ceiling" if w else "Ichor_CeilingDead", a, b, z); (light(a, b, z - .92, WARM, w, .08, "Inside") if w else None)
put("Ex_Cave", 62, 4); put("Fx_ExchangeHaze", 62, 4)

# ---------------------------------------------------------------- the stair up, and the square
A0, A1, W = 11.5, 35.5, 16
put("Sewer_Stair", 5.1, 1, BED); put("Ex_Way", 15.5, 0, 0, -90); light(6.4, 1, BED + 2.4, WARM, 60, .1)
for i in range(6):
    for j in range(8):
        a, b = A0 + 2 + 4 * i, -14 + 4 * j
        if i < 2 and j in (3, 4): continue
        put("Ground_Puddle" if (i, j) in ((3, 1), (4, 6), (2, 5)) else "Ground_Damaged" if (i, j) in ((5, 0), (1, 6)) else "Ground_Cobble", a, b, 0, 90 * ((i * 3 + j) % 4))
CYC = (("Shopfront_Boarded", "Wall_SashDark", "Wall_ArchWindow"), ("Door_Recessed", "Wall_ArchDark", "Wall_SashSmashed"), ("Door_Boarded", "Wall_SashBoarded", "Wall_SashDark"), ("Shopfront_Dark", "Wall_ArchWindow", "Wall_SashLit"), ("Shopdoor_Boarded", "Wall_SashSmashed", "Wall_ArchDark"), ("Wall_ArchBoarded", "Wall_Overgrown", "Wall_SashDark"))
def terrace(at, yaw, k):
    """A column of dark house front, three storeys and a roof."""
    for f, n in enumerate(CYC[k % 6]):
        if f == 0 and at == (A0 + 10, W): put("Wy_SmokeDoor", *at, 0, yaw); lamp("IchorLamp_Wall", at[0] + 1.5, W - .06, 2.6, 0, 1, 240); continue  # the Smoke Gallery (ways.py) starts here
        put(n, *at, 4 * f, yaw); (put("Blackout", *at, 4 * f, yaw) if not n.startswith(("Ground", "Wall_Overgrown")) else None)
    put("StringCourse", *at, 4, yaw); put("Cornice", *at, 12, yaw); put("Roof_Dormer" if k % 3 == 1 else "Roof_Mansard", *at, 12.6, yaw)
for j in range(8): terrace((A0, -14 + 4 * j), 90, j * 5 + 1)
for i in range(6): terrace((A0 + 2 + 4 * i, W), 0, i * 5 + 2); terrace((A0 + 2 + 4 * i, -W), 180, i * 5 + 4)
put("Growth_Facade", 22, 15.8, 9.4); put("Growth_Root", 30, 15.6, 0, 0, 1.1); light(30, 14.2, 1.6, RED, 70, .5, "Growth"); put("Growth_Facade", 11.8, -9, 10, 90)
put("Statue_Plinth", 27.5, 0, 0, 0); put("Statue_Delver", 27.5, 0, 3.84, -90); lamp("IchorLamp_Post", 23.5, -5.4, 0, 90); lamp("IchorLamp_Post", 23.5, 5.4, 0, -90, 0); lamp("IchorLamp_Post", 32.6, 7.6, 0, 0); lamp("IchorLamp_Post", 14, 9, 0, 180, 0)
put("Stall_Provisions", 29, -11.4, 0, 180); put("Tent", 19.4, -11.6, 0, 20); put("Tent_Plain", 20, 11.0, 0, -160); light(29, -11.4, 2.2, WARM, 60, .1); light(20, 10.8, 1.6, FIRE, 40, .2)
for n, a, b, y, s in (("Crate", 25.6, -14.2, 8, 1.1), ("Crate", 26.9, -14.4, 35, .8), ("Barrel", 24.4, -14.4, 0, 1), ("Bench", 27.5, 4.2, 180, 1), ("Bench", 27.5, -4.2, 0, 1), ("Pram", 33.0, -3.6, 60, 1), ("Suitcase_Open", 22, 2.6, 30, 1), ("Suitcase_Open", 31.5, 11.6, 110, 1), ("Crate", 14.0, 13.8, 0, 1.1), ("Barrel", 15.6, 14.0, 0, 1), ("Rubble", 33.4, 14.0, 20, 1.3), ("Rubble", 13.6, -13.8, 70, 1.2), ("Papers", 24, 8, 0, 1), ("Papers", 32, -7, 60, 1)): put(n, a, b, .02 if n in ("Suitcase_Open", "Papers") else 0, y, s)

# ---------------------------------------------------------------- the arcade: twelve shops a side on two floors, a walkway along each at the upper one
SHOP, BAYS = 6, 12
put("Ex_Gate", A1, 0, 0, -90); put("Ex_Fan", A1 + .4, 0, 8.6, 90); put("Ex_Fan", A1 + 47.7, 0, 8.6, 90)
for q in (-1, 1): put("Ex_End", A1, q * 10.3, 0, -90)
put("Wall_Overgrown", A1, 14.5, 0, -90); put("Wall_Overgrown", A1, 14.5, 4, -90); put("Wall_Plain", A1, 14.5, 8, -90)
for i in range(BAYS):
    put("Ex_VaultBroken" if i in (4, 5) else "Ex_Vault", A1 + 2 + 4 * i, 0, 8.6)
    for b in (-4, 0, 4): put("Ex_Floor", A1 + 2 + 4 * i, b)
def bay(n, side, i, z=0., out=0.): put(n, A1 + 2 + 4 * i, side * (SHOP - out), z, 0 if side > 0 else 180)
#        which side, the first bay, how many, where its stair goes up; the rest are shut
OPEN = [(1, 0, 3, 0), (1, 6, 3, None), (1, 9, 3, 11), (-1, 3, 3, 3), (-1, 9, 3, None)]
rooms = {(q, i) for q, i0, n, _ in OPEN for i in range(i0, i0 + n)}
LOW, HIGH = ("Shopfront", "Shopdoor_Open", "Shopfront"), ("Wall_SashDark", "Wall_Doorway", "Wall_ArchWindow"); SHUT = (("Shopfront_Boarded", "Wall_SashDark"), ("Shopdoor_Boarded", "Wall_ArchDark"), ("Shopfront_Dark", "Wall_SashLit"))
for q in (-1, 1):
    for i in range(BAYS):
        if (q, i) in rooms: m = i % 3; bay(LOW[m] + "_Clear", q, i); bay(HIGH[m] + ("_Clear" if m != 1 else ""), q, i, 4)
        else: [(bay(n, q, i, 4 * f), bay("Blackout", q, i, 4 * f)) for f, n in enumerate(SHUT[i % 3])]
        bay("StringCourse", q, i, 4); bay("Cornice", q, i, 8); bay("Ex_Lead", q, i, 8.0); bay("House_Back", q, i, 0); bay("House_Back", q, i, 4)
        if i % 2 == 0: put("Column_Iron", A1 + 4 * i + (.5 if i == 0 else 0), q * 4.3, 0, 0, 1.045)
    for j in range(24):
        a = A1 + 1 + 2 * j; put("Platform", a, q * 5, 4)
        if not ((q > 0 and j == 6) or (q < 0 and j == 17) or j == 12): put("Railing", a, q * 4.08, 4, 0 if q > 0 else 180)
    put("Railing", A1 + .08, q * 5, 4, 90); put("Railing", A1 + 47.92, q * 5, 4, -90)
put("Bridge", A1 + 25, 0, 4, 90, .9302)
for q, c, back in ((1, A1 + 13, 0), (-1, A1 + 35, 180)):  # a stair up each side, from opposite ends
    e = -1 if back else 1; put("Works_Stair", c - 6.2 * e, q * 3, 0, back); put("Platform", c, q * 3, 4); put("Railing", c, q * 2.08, 4, 0 if q > 0 else 180); put("Railing", c + .92 * e, q * 3, 4, -90 if e > 0 else 90); put("Column_Iron", c, q * 2.3, 0, 0, 1.045)
def inn(n, q, i, z=0.): bay(n, q, i, z)
for q, i0, n, stair in OPEN:
    for i in range(i0, i0 + n):
        # a piece's own left and right swap over on the far side
        k = None if stair != i else ("L" if (i == i0) == (q > 0) else "R")
        inn("Int_Floor", q, i, .14); inn("Int_Floor", q, i, 8); inn("Int_FloorStair" + k if k else "Int_Floor", q, i, 4); inn("Int_Back", q, i); inn("Int_Back", q, i, 4)
        if k: inn("Int_Stair" + k, q, i)
    for e in (i0, i0 + n):  # its two side walls
        [put("Int_Side", A1 + 4 * e + 2 * q, q * SHOP, z, 0 if q > 0 else 180) for z in (0, 4)] if not any((q2, e2) == (q, e) for q2, e2, *_ in OPEN if e == i0 + n) else None
def room(q, a, d, n, z=.14, yaw=0., s=1): put(n, A1 + a, q * (SHOP + d), z, yaw + (0 if q > 0 else 180), s)
def glow(q, a, d, z, w): hang(A1 + a, q * (SHOP + d), z, w)
# the jeweller, by the gate; the pharmacy; the coffee house; the draper; the pawnbroker
for q, a, d, n, z, yaw, s in ((1, 6.4, 3.6, "Counter", .14, 0, 1), (1, 9.8, 3.4, "Ichor_Case", .14, -90, 1), (1, 9.0, 5.9, "Shelf_Goods", .14, 0, 1), (1, 6.2, 5.9, "Shelf_Goods", .14, 0, 1), (1, 6.8, 3.6, "Scales", 1.18, 0, 1), (1, 7.0, 5.6, "Bed_Iron", 4, 90, 1), (1, 10.6, 5.6, "Wardrobe", 4, 0, 1), (1, 9.8, 2.6, "Table", 4, 20, 1), (1, 9.0, 1.9, "Chair_Fallen", 4, 60, 1),
    (1, 29.6, 3.6, "Counter", .14, 0, 1), (1, 26.2, 5.9, "Shelf_Goods", .14, 0, 1), (1, 29.0, 5.9, "Shelf_Goods", .14, 0, 1), (1, 32.0, 5.9, "Shelf_Goods", .14, 0, 1), (1, 34.6, 3.2, "Ichor_Case", .14, -90, 1), (1, 26.0, 3.0, "Crate", .14, 10, 1), (1, 26.4, 4.4, "Bed_Iron", 4, 0, 1), (1, 33.6, 5.7, "Wardrobe", 4, 0, 1), (1, 31.6, 3.4, "Table", 4, 80, 1), (1, 29.2, 5.0, "Suitcase_Open", 4.02, 30, 1),
    (1, 38.4, 4.4, "Bar", .14, 0, 1), (1, 38.0, 1.7, "Table", .14, 10, 1), (1, 39.2, 1.9, "Chair", .14, -80, 1), (1, 43.4, 1.9, "Table", .14, 80, 1), (1, 44.7, 2.2, "Chair_Fallen", .14, 40, 1), (1, 38.2, 5.6, "Bench", 4, 0, 1), (1, 40.4, 3.4, "Table", 4, 5, 1), (1, 41.6, 3.5, "Chair", 4, -90, 1),
    (-1, 20.6, 3.8, "Counter", .14, 0, 1), (-1, 18.4, 5.9, "Shelf_Goods", .14, 0, 1), (-1, 21.4, 5.9, "Shelf_Goods", .14, 0, 1), (-1, 22.4, 2.2, "Wardrobe", .14, 90, 1), (-1, 20.6, 5.6, "Wardrobe", 4, 0, 1), (-1, 22.6, 4.6, "Table", 4, 0, 1), (-1, 18.6, 2.6, "Suitcase_Open", 4.02, 60, 1),
    (-1, 42.4, 3.6, "Counter", .14, 0, 1), (-1, 38.2, 5.9, "Shelf_Goods", .14, 0, 1), (-1, 41.0, 5.9, "Shelf_Goods", .14, 0, 1), (-1, 44.4, 5.7, "Wardrobe", .14, 0, 1), (-1, 37.4, 2.6, "Pram", .14, 30, 1), (-1, 46.4, 2.6, "Barrel", .14, 0, 1), (-1, 39.6, 5.2, "Bed_Iron", 4, 90, 1), (-1, 44.6, 5.6, "Wardrobe", 4, 0, 1), (-1, 43.0, 2.4, "Crate", 4, 12, 1), (-1, 46.2, 4.2, "Crate", 4, 40, .9)): room(q, a, d, n, z, yaw, s)
for q, a, d, z, w in ((1, 6, 2.2, 3.74, 120), (1, 9, 3, 7.74, 0), (1, 30, 2.2, 3.74, 0), (1, 31, 2.6, 7.74, 80), (1, 42, 2.4, 3.74, 130), (1, 41, 2.4, 7.74, 0), (-1, 19, 2.2, 3.74, 80), (-1, 21, 2.4, 7.74, 60), (-1, 42, 2.2, 3.74, 0), (-1, 41, 2.4, 7.74, 60)): glow(q, a, d, z, w)
for n, q, i in (("Ex_Jeweller", 1, 1), ("Ex_Chemist", 1, 7), ("Ex_Coffee", 1, 10), ("Ex_Draper", -1, 4)): bay(n, q, i, 3.62, .30)
for q, i, z, on in ((1, 3, 2.6, 1), (-1, 1, 2.6, 0), (-1, 7, 2.6, 1), (1, 5, 6.6, 0), (-1, 2, 6.6, 1), (-1, 8, 6.6, 1), (1, 9, 6.9, 0)): lamp("IchorLamp_Wall", A1 + 4 * i, q * (SHOP - .02), z, 0 if q > 0 else 180, on, 200)
for n, a, b, y, s in (("Bench", 8, 0, 90, 1), ("Bench", 30, .5, 90, 1), ("Suitcase_Open", 14.4, -1.4, 40, 1), ("Crate", 20.6, 1.6, 15, 1), ("Crate", 33.6, -3.2, 50, .9), ("Pram", 40, 1.8, 200, 1), ("Papers", 11, 1, 0, 1), ("Papers", 38, -1.2, 50, 1), ("Rubble", 19.4, -.8, 10, 1.4), ("Rubble", 22.2, .6, 80, 1.1), ("Planks_Fallen", 26.6, -1.8, 20, 1), ("Chair_Fallen", 35.4, 2.2, 0, 1), ("St_Trolley", 4.4, 2.6, 80, 1)): put(n, A1 + a, b, .02 if n in ("Suitcase_Open", "Papers", "Planks_Fallen") else 0, y, s)
put("Growth_Span", A1 + 20, 0, 8.6, 90); light(A1 + 19, 0, 7.4, RED, 160, .6, "Growth"); put("Growth_Root", A1 + 47, -5.8, 0, 180, .9)

# ---------------------------------------------------------------- the lane behind the shops, from the square to the trading floor
B0, B1 = -(SHOP + 6.86), -16.6
for i in range(18): put("Ground_Puddle" if i in (4, 11) else "Ground_Damaged" if i in (7, 14) else "Ground_Cobble", A1 + 2 + 4 * i, -14.75, -.012 if i % 2 else 0, 90 * (i % 4))
for i in range(9): put("Works_WallSmashed" if i in (2, 6) else "Works_Wall", A1 + 4 + 8 * i, B1, 0, 180)
put("Works_Wall", A1 + 70.4, -14, 0, -90)
for a, on in ((6, 0), (18, 1), (34, 0), (46, 1), (62, 1)): lamp("IchorLamp_Wall", A1 + a, B1 + .06, 3.0, 180, on)
for n, a, b, y, s in (("Crate", 10, -15.7, 6, 1.1), ("Crate", 11.3, -15.8, 30, .8), ("Barrel", 26, -13.6, 0, 1), ("Coal_Bin", 28.6, -13.7, 180, 1), ("Crate", 40, -15.1, 12, 1), ("Barrel", 41.2, -15.7, 0, 1), ("Barrel", 54, -15.7, 0, 1), ("Crate", 68.6, -15.4, 20, 1.1), ("Rubble", 22, -15.6, 0, 1.2), ("Rubble", 50.4, -15.8, 60, 1.2), ("Suitcase_Open", 36, -14, 80, 1), ("Minecart", 58, -15.2, 0, 1)): put(n, A1 + a, b, .02 if n == "Suitcase_Open" else -.068 if n == "Minecart" else 0, y, s)
put("Growth_Root", A1 + 30.6, B1 + .2, 0, 180); light(A1 + 30.6, B1 + 1.6, 1.6, RED, 60, .5, "Growth")

# ---------------------------------------------------------------- the trading floor: 24 m square, 9 m to the wall heads, a dome over it
F0 = A1 + 48; M = F0 + 12
for i in range(6):
    for j in range(6): put("Ex_Floor", F0 + 2 + 4 * i, -10 + 4 * j)
    c = F0 + 2 + 4 * i; put("Wy_PostDoor" if i == 3 else "Hall_WallWindow" if i in (1, 4) else "Hall_Wall", F0 + 24, -10 + 4 * i, 0, -90); put("Ex_HallDoor" if i == 4 else "Hall_WallWindow" if i in (0, 2) else "Hall_Wall", c, -12, 0, 180)
    if i not in (2, 3): put("Hall_Wall", c, 12, 0, 0)
put("Ex_Arch", F0, 0, 0, 90); put("Hall_Wall", F0, 10, 0, 90); put("Hall_Wall", F0, -10, 0, 90); put("Ex_Portico", M, 12); put("Ex_Dome", M, 0, 9)
put("Ex_Rostrum", M, 0, 0, 0); put("Ex_Prices", F0 + 23.5, 0, 3.4, -90)
for a, b, y in ((4.4, 8.0, 90), (4.4, -7.6, 90), (19.6, 8.4, -90), (19.4, 3.4, -80), (15, -9.4, 0), (8.6, -9.6, 6)): put("Ex_Desk", F0 + a, b, 0, y)
put("St_Growth", F0 + 18.4, -6.2, -1, 150, .62); light(F0 + 16.6, -4.6, 1.6, RED, 220, .5, "Growth"); light(F0 + 18, -4.2, 7.0, (1, .30, .12), 420, .5, "Growth"); put("Rubble", F0 + 14.6, -5.2, 0, 0, 1.4); put("Rubble", F0 + 21.4, -2.6, 0, 50, 1.2)
for a, b, y in ((F0 + .5, 8.0, 90), (F0 + 23.5, 8.0, -90), (F0 + 6, 11.8, 0), (F0 + 22, 11.8, 0)): lamp("IchorLamp_Wall", a, b, 3.6, y, a != F0 + 22, 260)
light(M, 0, 6.6, WARM, 260, .4, "Inside"); put("Contract_Board", F0 + 2.4, 11.74); put("Bench", F0 + 21.6, 11.2, 0, 0)
for n, a, b, y, s in (("Papers", 8, 3, 0, 1), ("Papers", 13, 6.4, 70, 1), ("Papers", 16, 2, 30, 1), ("Papers", 7, -4, 130, 1), ("Suitcase_Open", 6.6, 5.0, 50, 1), ("Chair_Fallen", 14.8, 7.6, 20, 1), ("Crate", 2.2, -10.4, 10, 1), ("Barrel", 3.6, -10.8, 0, 1), ("Table", 8.0, 9.6, 5, 1)): put(n, F0 + a, b, .02 if n in ("Papers", "Suitcase_Open") else 0, y, s)

# ---------------------------------------------------------------- the bank: its hall, the counters, and the vault behind them
K, V0 = 12.4, 29.4
for i in range(4):
    c = M - 6 + 4 * i
    for j in range(4): put("Ex_Floor", c, K + 2 + 4 * j); put("Hall_Ceiling", c, K + 4 * j, 9)
    put("Hall_Wall", M - 8, K + 2 + 4 * i, 0, 90); put("Hall_WallWindow" if i in (0, 3) else "Hall_Wall", M + 8, K + 2 + 4 * i, 0, -90)
    if i in (0, 3): put("Hall_Wall", c, K, 0, 180); put("Hall_Wall", c, V0 - 1, 0, 0)
    if i != 2: put("Counter_Grille", c, K + 8.4)
for b in (4, 8, 12): put("Hall_Truss", M, K + b, 9)
put("Ex_VaultWall", M, V0 - 1); put("Ex_VaultDoor", M - 2.5, V0 - 2.7, 0, 66); put("Ex_Strong", M, V0); put("Chandelier", M, K + 4.4, 8.7); light(M, K + 4.4, 4.7, WARM, 420, .8, "Inside")
for a, b, y in ((-2, 7.68, 0), (3.68, 2.2, -90), (-3.68, 2.4, 90), (-3.68, 6.0, 90), (3.68, 6.0, -90)): put("Ex_Boxes", M + a, V0 + b - (.3 if y == 0 else 0), 0, y)
put("Ex_Bullion", M + 1.4, V0 + 4.4, 0, 20); put("Table", M - 1.0, V0 + 4.6, 0, 80); put("Suitcase_Open", M + .6, V0 + 2.2, .02, 40); put("Ichor_Portable", M - 1.0, V0 + 4.6, .8); light(M - 1.0, V0 + 4.6, 1.5, WARM, 90, .1, "Inside"); light(M + 2.4, V0 + 1.6, 2.6, RED, 24, .3, "Growth")
lamp("IchorLamp_Wall", M - 7.5, K + 12, 3.4, 90, 1, 180); lamp("IchorLamp_Wall", M + 7.5, K + 12, 3.4, -90, 1, 160)
for n, a, b, y, s in (("Bench", -5.6, 3.4, 90, 1), ("Bench", 5.6, 3.4, -90, 1), ("Ex_Desk", -5.4, 11.6, 0, 1), ("Ex_Desk", 5.2, 12.0, 8, 1), ("Chair_Fallen", -4.8, 13.2, 40, 1), ("Wardrobe", 7.0, 14.0, -90, 1), ("Papers", 1.8, 6.6, 20, 1), ("Papers", -2, 11, 80, 1), ("Suitcase_Open", 3.0, 10.4, 120, 1), ("Table", -6.6, 14.4, 0, 1)): put(n, M + a, K + b, .02 if n in ("Papers", "Suitcase_Open") else 0, y, s)

# ---------------------------------------------------------------- underfoot
def strew(names, a0, a1, b0, b1, n, z=0., apart=3.4):
    """n flat pieces over a rectangle, never two on top of each other."""
    got = []
    for _ in range(n * 30):
        a, b = R.uniform(a0, a1), R.uniform(b0, b1)
        if len(got) < n and all(math.dist((a, b), q) > apart for q in got): got.append((a, b)); put(names[len(got) % len(names)], a, b, z + .002, R.uniform(0, 360))
strew(("Ex_Litter_B", "St_Litter_B", "Ex_Litter_A"), A0 + 9.5, A1 - 1.5, -13, 13, 11); strew(("Ex_Litter_B", "St_Litter_C", "Ex_Litter_A", "St_Litter_B"), A1 + 2, A1 + 46, -2.6, 2.6, 13); strew(("St_Litter_B", "St_Litter_C"), A1 + 3, A1 + 68, -14.8, -14.4, 9)
strew(("Ex_Litter_A", "Ex_Litter_B"), F0 + 2, F0 + 22, 4.4, 10, 7); strew(("Ex_Litter_A", "St_Litter_C"), F0 + 2, F0 + 13, -9.8, -3.6, 5); strew(("Ex_Litter_A",), M - 6, M + 6, K + 1.6, K + 7, 3); strew(("Ex_Litter_A", "Ex_Litter_B"), M - 5.6, M + 5.6, K + 10, K + 14, 2); strew(("Ex_Litter_B",), M - 1.6, M + 1.6, V0 + 1.6, V0 + 3.4, 1)
for n, a, b, y in ((2, A1 + 12, 0, 0), (3, A1 + 36, 0, 180), (1, F0 + 5, 11.86, 0), (7, F0 + 7.2, 11.86, 0)): put("St_Hoarding" if b == 0 else "St_Poster_%d_Framed" % n, a, b if b else 1.6 * (1 if y else -1), 0 if b == 0 else 2.2, y + (90 if b == 0 else 0))
# ---------------------------------------------------------------- smoke, steam and ash, and what little light the cave gives
for a, b in ((22, 0), (A1 + 20, 0), (M, 0)): put("Fx_Ash", a, b)
for a, b, z in ((14, -8, 0), (24, 9, 0), (32, -9, 0), (24, -2, 0), (A1 + 6, 1, 0), (A1 + 20, -1, 0), (A1 + 34, 1, 0), (A1 + 8, -14.7, 0), (A1 + 26, -14.7, 0), (A1 + 44, -14.7, 0), (A1 + 62, -14.7, 0), (F0 + 6, 5, 0), (F0 + 17, -6, 0), (M, K + 5, 0), (9, 1, -5.4)): put("Fx_Mist", a, b, z, (a * 47 + b * 11) % 180, .85)
for a, b in ((33.6, 5.4), (A1 + 21, 3.0), (A1 + 48.6, -14), (A1 + 15, -15.8)): put("Fx_Steam", a, b, 0, a * 53 % 180)
for a, b in ((24, 19), (18, -19), (8, 6)): put("Fx_Plume", a, b, 16, a * 37 % 90)
light(24, 0, 24, COLD, 6000, 5, "Cave"); light(A1 + 20, 0, 22, (1, .30, .15), 6500, 5, "Cave"); light(M - 2, -2, 24, (1, .34, .16), 8000, 5, "Cave"); light(A1 + 34, -16, 24, COLD, 5000, 5, "Cave")
light(24, 0, 9, COLD, 1500, 6, "Ambient"); light(A1 + 26, 0, 10, COLD, 1500, 6, "Ambient"); light(M, 0, 12, COLD, 1500, 6, "Ambient")

def cam(a, b, lens): return ((*world(a[0], a[1]), a[2]), (*world(b[0], b[1]), b[2]), lens)
CAMS = {"e_square": cam((13, -7, 1.7), (40, 3, 6.5), 17), "e_back": cam((34, 3, 1.7), (12, -5, 7), 17), "e_arcade": cam((A1 + 1.5, -1.6, 1.7), (A1 + 40, 1.6, 4.6), 18), "e_gallery": cam((A1 + 46, 5, 5.7), (A1 + 16, -2, 4.2), 18), "e_floor": cam((F0 - 2, -3.6, 1.7), (M + 6, 2.4, 4.6), 16), "e_dome": cam((F0 + 3, 9, 1.7), (M + 5, -5, 8), 15),
        "e_bank": cam((M + 5.4, K + 1.6, 1.7), (M - 2, K + 15, 2.4), 18), "e_vault": cam((M + 1.8, V0 - 4.4, 1.7), (M - .4, V0 + 4, 1.3), 20), "e_strong": cam((M + 3.0, V0 + .7, 1.7), (M - 2.6, V0 + 7, 1.2), 17), "e_lane": cam((A1 + 1, -14.2, 1.7), (A1 + 40, -14.8, 2.4), 20), "e_shop": cam((A1 + 11.2, SHOP + 1.0, 1.8), (A1 + 5, SHOP + 5, 1.3), 17), "e_stair": cam((3.4, .2, BED + 1.7), (14, 1.2, -1.5), 20)}
PLACES = {"stair, top": (19.8, 1, 0), "square": (22, 8, 0), "arcade": (A1 + 24, 0, 0), "walkway, left": (A1 + 24, 5, 4), "walkway, right": (A1 + 24, -5, 4), "footbridge": (A1 + 25, 0, 4), "jeweller": (A1 + 6, 8, .14), "over the jeweller": (A1 + 6, 9, 4), "pharmacy": (A1 + 28, 8, .14), "over the pharmacy": (A1 + 30, 8, 4), "coffee house": (A1 + 42, 8, .14), "over the coffee house": (A1 + 40, 8, 4), "draper": (A1 + 18, -8, .14), "over the draper": (A1 + 20, -9, 4), "pawnbroker": (A1 + 42, -8, .14), "over the pawnbroker": (A1 + 42, -9, 4),
          "lane": (A1 + 30, -14.4, 0), "trading floor": (F0 + 8, 6, 0), "rostrum": (M + 1.4, .2, .6), "bank": (M, K + 3, 0), "behind the counters": (M + 2, K + 12, 0), "vault": (M, V0 + 2.8, 0)}
PLACES = {"Exchange: " + n: (*world(a, b), z) for n, (a, b, z) in PLACES.items()}
PLACES.update({"Exchange: line, at the door": (*on_line(DOOR)[:2], BED), "Exchange: line, near the station": (*on_line(0)[:2], BED)})
def inside(x, y, z):
    a, b = local(x, y)
    if z < -2.5: return any(math.dist((x, y), q[:2]) < 5.8 for q in TRACK) or 3.5 < a < 14 and -.5 < b < 2.5
    return z < 5.6 and (A0 - 1.7 < a < A1 + .6 and -W - 1.7 < b < W + 1.7 or A1 <= a < F0 + .6 and -12.8 < b < 12.8 or F0 - .5 < a < F0 + 24.3 and -12.5 < b < 12.5 or M - 8.3 < a < M + 8.3 and K - .5 < b < V0 or M - 4.1 < a < M + 4.1 and V0 - 1 <= b < V0 + 8.1 or A1 - .5 < a < A1 + 70.6 and B1 - .8 < b < B0 + .4)
def in_hall(x, y, z):
    """Where every sound rings: the arcade, the trading floor and the bank."""
    a, b = local(x, y); return z > -1 and (A1 < a < F0 + 24 and abs(b) < (6 if a < F0 else 12) or M - 8 < a < M + 8 and K < b < V0 + 8)
