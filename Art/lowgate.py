"""Lowgate Station, the second district of the ring, and the length of Circle Line that joins it to the sewers. Laid out in its own axes:
u runs along the hall away from the old city, v to the left, z up; the platforms are 1 m above the track bed at BED. lantern_row.py adds it to the map.
The ring is a circle round the core of the beast, which is at CORE. The line follows it 8 m at a time."""
import math, random
CORE, R0, BED, STEP = (26., -400.), 440., -8., math.degrees(8 / 440.)
FIRST, PIECES = math.degrees(math.asin(3 / 440.)), 24  # the bearing of the piece with the sewer door in it, and how many come after it
WARM, FIRE, RED, COLD = (1, .47, .17), (1, .38, .11), (1, .09, .05), (.42, .58, .72)
P, L = [], []; R = random.Random(21)
def ring(a, r=R0): t = math.radians(a); return CORE[0] + r * math.sin(t), CORE[1] + r * math.cos(t)
A = FIRST + (PIECES + .5) * STEP; X0, Y0 = ring(A); T = math.radians(-A); C, S = math.cos(T), math.sin(T); PLAT, UP = BED + 1, BED + 5
def world(u, v): return X0 + u * C - v * S, Y0 + u * S + v * C
def put(n, u, v=0, z=PLAT, yaw=0, s=1): v += 8; P.append((n, *world(u, v), z, yaw - A, s))  # v is measured from the middle of the hall; the ring line is the track bed at v = -8
def light(u, v, z, c, w, r=.12, kind="Lamp"): L.append((*world(u, v + 8), z, c, w, r, kind))
def local(x, y): x, y = x - X0, y - Y0; return x * C + y * S, -x * S + y * C - 8

# ---------------------------------------------------------------- the Circle Line, from the sewers
def on_line(k, v=0., du=0.):
    """A place in the k-th piece of tunnel: v to the left of its middle, du along it."""
    a = FIRST + k * STEP; x, y = ring(a, R0 + v); t = math.radians(-a); return x + du * math.cos(t), y + du * math.sin(t), -a
def tput(n, k, v=0., du=0., z=BED, yaw=0., s=1): x, y, a = on_line(k, v, du); P.append((n, x, y, z, a + yaw, s))
def tlight(k, v, du, z, c, w, r=.1, kind="Lamp"): x, y, _ = on_line(k, v, du); L.append((x, y, BED + z, c, w, r, kind))
def tlamp(k, on=1, w=240): tput("IchorLamp_Wall" if on else "IchorLamp_WallDead", k, 3.72, 2., BED + 2.3, 0); (tlight(k, 2.95, 2., 2.4, WARM, w) if on else None)
for y in (25, 29, 33): P.append(("Sewer_Pipe", 29, y, BED, 90, 1))
L.append((29, 28, BED + 1.9, WARM, 24, .1, "Lamp"))
for k in range(-2, PIECES + 1): tput("St_TunnelDoor" if k == 0 else "St_Tunnel", k)
tput("St_TunnelEnd", -2, 0, -3.3, yaw=90); tput("Rubble", -2, 1.4, -1.6, s=1.7, yaw=30); tput("Rubble", -2, -1.6, -2.0, s=1.5); tput("Growth_Root", -2, 0, -3.1, yaw=90); tlight(-2, 0, 0, 1.6, RED, 40, .5, "Growth")
for k, on in ((0, 1), (2, 1), (4, 0), (6, 0), (8, 1), (14, 1), (17, 1), (19, 0), (21, 1), (23, 0)): tlamp(k, on)
# the last train out never got there: an engine, two carriages still on the line and one across it
RAIL = BED + .23
tput("Locomotive", 13, 1.5, 3.2, BED + .07, yaw=3); tput("St_CarriageDead", 12, 1.86, .4, yaw=.6); tput("St_CarriageDead", 10, 1.86, 4.0, yaw=-.6); tput("St_Carriage", 9, -.75, -.6, yaw=-13)
tput("St_Step", 9, -1.37, -5.16, yaw=-13); tlight(9, -.7, -.6, 2.9, WARM, 60, .1, "Inside"); tlight(12, 2.3, 0, 2.4, RED, 26, .3, "Growth"); tlight(13, 2.3, 7.8, 2.0, FIRE, 30, .2, "Fire")
for n, k, v, du, a, s in (("Suitcase_Open", 7, 0, 2.0, 80, 1), ("Suitcase_Open", 6, -.1, -2.6, 260, 1), ("Crate", 5, -3.0, 0, 14, 1), ("Barrel", 5, -3.0, 1.2, 0, 1), ("Crate", 17, 2.9, 0, 5, 1.1), ("Crate", 17, 2.9, 1.3, 40, .8), ("Tools_Dropped", 16, 0, 1, 70, 1), ("Minecart", 19, -.1, 0, 4, 1), ("Rubble", 20, 2.0, 0, 20, 1.3), ("Planks_Fallen", 21, -1.6, 0, 50, 1), ("Pram", 14, -2.6, 2, 160, 1)): tput(n, k, v, du, BED + {"Minecart": -.08, "Suitcase_Open": .02, "Crate": .09, "Barrel": .09, "Pram": .09}.get(n, 0), a, s)
tput("Growth_Root", 20, 3.6, 0, s=.85); tlight(20, 2.6, 0, 1.5, RED, 40, .5, "Growth"); tput("Growth_Root", 7, -3.6, 0, yaw=180, s=.8)

# ---------------------------------------------------------------- the hall: 72 m by 40, two pairs of tracks, three platforms
LEN = 72
for i in range(9):
    u = 8 * i + 4; put("St_Bed", u, -8, BED); put("St_Bed", u, 8, BED); put("St_RoofBroken" if i == 3 else "St_Roof", u, 0, BED + 10); put("St_Frieze", u, 20, BED + 9); [put("St_Pad", u, v, BED) for v in (-16.5, 0, 16, 24)]
    put(("St_Side", "St_SideName", "St_SideBills")[i % 3], u, -20, PLAT, 180)
for i in range(18):
    u = 4 * i + 2
    for v, yaw in ((-12, 180), (-16, 180), (-4, 0), (4, 180), (12, 0), (16, 0)): put("Dock", u, v, BED, yaw)
for u, yaw in ((0, 90), (LEN, -90)):
    for v in (-16, 0, 16): put("Wy_StationWall" if (u, v) == (0, -16) else "Wy_MainWall" if (u, v) == (LEN, 16) else "St_End", u, v, BED, yaw)  # (the Mourners' Way comes in by one of them, and the Main goes out by another: ways_kit.py)
    put("St_Portal", u, -8, BED, yaw); put("St_Portal", u, 8, BED, yaw); put("St_Fan", u + (.2 if u == 0 else -.2), 0, BED + 10, 90)
put("St_Cave", LEN / 2, 0, BED + 10)
for k in range(3): put("St_Tunnel", LEN + 4 + 8 * k, -8, BED)  # on into the dark: the ring carries on to the Exchange (exchange.py)
# --- the other line: up out of the deep city by one tunnel, through the platform and on to the surface by the other. Both bend out of sight. The train runs on it
PIECE, STRAIGHT, BENDS, BEND = 8, 3, 10, 2.5
def way_out(e):
    """The tunnel at one end of the hall (e = 1 or -1), as the middles of its pieces: u, v, heading."""
    u, v, h, out = LEN if e > 0 else 0., 8., 0., []
    for i in range(STRAIGHT + BENDS):
        h += 0 if i < STRAIGHT else BEND * e; t = math.radians(h); g = 4 if i < STRAIGHT else 3.9; out.append((u + e * g * math.cos(t), v + e * g * math.sin(t), h)); u, v = u + e * 2 * g * math.cos(t), v + e * 2 * g * math.sin(t)  # (in the bend they overlap a little, so that no gap opens on the outside)
    return out, (u, v, h)
RAILS = []  # the middle of the train's track, from one end to the other
for e in (-1, 1):
    pieces, (u, v, h) = way_out(e); t = math.radians(h)
    for i, (a, b, y) in enumerate(pieces):
        put("St_Tunnel", a, b, BED, y); q = math.radians(y)
        if i in (0, 3, 6): put("IchorLamp_Wall", a + 3.72 * math.sin(q), b - 3.72 * math.cos(q), BED + 2.3, y + 180); light(a + 2.95 * math.sin(q), b - 2.95 * math.cos(q), BED + 2.4, WARM, 200, .1)
        if i % 3 == 1: put("Fx_Mist", a, b, BED, (a * 47) % 180, .75)
    put("St_TunnelDark", u, v, BED, h - 90 * e)
    track = [(a - 2.3 * math.sin(math.radians(y)), b + 2.3 * math.cos(math.radians(y))) for a, b, y in pieces]; RAILS += track[::-1] if e < 0 else [(12. * i, 10.3) for i in range(7)] + track
MIDDLE = [world(u, v + 8 - 2.3) for u, v in RAILS]
RAILS = [(*world(u, v + 8), BED) for u, v in RAILS]; STOP = (*world(62, 10.3 + 8), BED); CARS = (("St_Engine", 0.), ("St_Carriage", 10.6), ("St_Carriage", 23.))  # where the engine stands at the platform, and how far behind it the carriages are
# --- trains
put("Buffer_Stop", 1.7, 5.7, BED + .1, 90)
put("Wagon_Crates", 14, 5.7, RAIL); put("Wagon_Ichor", 20.2, 5.7, RAIL); put("Wagon_Crates", 26.6, 5.7, RAIL)
put("St_CarriageDead", 33, -5.7, BED, 180); put("St_CarriageDead", 45.4, -5.7, BED, 180)
light(20.2, 3.9, BED + 2.6, WARM, 50, .3, "Growth"); light(45.4, -5.7, BED + 2.2, RED, 30, .3, "Growth")
# --- ways up from the tracks
for u, v, yaw in ((6, -12, 180), (6, -4, 0), (66, -12, 180), (66, -4, 0), (7, 4, 180), (66, 4, 180)): put("St_Flight", u, v, BED, yaw)
# --- the footbridge, 4 m above the platforms
F = 50
for v0 in (-20, -4, 12):
    for j in range(4):
        v = v0 + 1 + 2 * j; put("Platform", F, v, PLAT + 4)
        gap = {-20: {(0, 0)}, -4: {(3, 0), (0, 1), (1, 1)}, 12: {(1, 0)}}[v0]
        for e in (0, 1): (put("Railing", F + (.92 if e else -.92), v, PLAT + 4, -90 if e else 90) if (j, e) not in gap else None)
    for v in (v0 + .4, v0 + 7.6): put("Column_Iron", F, v, PLAT, 90, 1.045)
for v in (-8, 8): put("Bridge", F, v, PLAT + 4, 90, .9302)
put("Works_Stair", F - 6.2, -19, PLAT); put("Works_Stair", F - 6.2, 3, PLAT); put("Works_Stair", F - 6.2, 15, PLAT)  # (the last is the only way up to the train: it needs the whole of its own line)
# the signal cabin stands over the island, with a gangway to it from the bridge
put("Platform", F + 2, -2, PLAT + 4); put("Platform", F + 4, -2, PLAT + 4); put("Platform", F + 4, 0, PLAT + 4); put("Platform", F + 5.6, 0, PLAT + 3.99); put("Platform", F + 2, 0, PLAT + 4)
for u, v, a in ((F + 2, -2.92, 0), (F + 4, -2.92, 0), (F + 4.92, -2, -90), (F + 2, .92, 180), (F + 4, .92, 180), (F + 5.7, .92, 180), (F + 5.9, -.92, 0)): put("Railing", u, v, PLAT + 4, a)
put("St_SignalBox", F + 10.65, 0, PLAT); put("Column_Iron", F + 4.4, -2.4, PLAT, 0, 1.045); light(F + 10.4, -.3, PLAT + 5.8, WARM, 130, .1, "Inside"); light(F + 15.8, -1.4, PLAT + 3.4, WARM, 110, .1); put("Ichor_Ceiling", F + 10.4, -.3, PLAT + 6.72)
# --- the island
put("St_Growth", 28, 0); put("St_Sacs", 28, 0); put("St_Clock", 9, -14, PLAT); put("St_GreatClock", 40, 0, 2.4); light(38.2, 0, 3.4, WARM, 60, .2); light(41.8, 0, 3.4, WARM, 60, .2); put("St_Kiosk", 14, -1.0, PLAT, 0)
for u, v, a in ((20.5, -1.6, 0), (20.5, -1.0, 180), (36.6, 1.6, 0), (43.6, -1.4, 180)): put("Bench", u, v, PLAT, a)
put("St_Trolley", 8.4, 1.4, PLAT, 24); put("St_Semaphore", 69.6, -3.0, PLAT, 90); put("St_Semaphore", 69.6, 3.0, PLAT, 90)
for z, w in ((1.6, 200), (5.2, 240), (9.2, 260)): light(28 + (1.9 if z < 5 else -2), 2.1, PLAT + z, (1, .30, .12), w, .5, "Growth")
light(26, -2.6, PLAT + 1.2, RED, 90, .5, "Growth")
def post(u, v, on=1, w=250, yaw=0): put("IchorLamp_Post" if on else "IchorLamp_PostDead", u, v, PLAT, yaw); (light(u + .92 * math.sin(math.radians(yaw)), v - .92 * math.cos(math.radians(yaw)), PLAT + 2.8, WARM, w, .09) if on else None)
post(10.6, -2.4); post(34.2, -2.2, 0); post(47.4, -2.6, 1); post(67.8, 2.8, 1, yaw=180); post(22, 2.6, 0, yaw=180)
# --- the dark side: the south platform
for u, on in ((8, 0), (24, 1), (40, 0), (64, 1)): put("IchorLamp_Wall" if on else "IchorLamp_WallDead", u, -19.62, PLAT + 3.4, 180); (light(u, -18.84, PLAT + 3.5, WARM, 200, .09) if on else None)
for u in (12, 28, 36, 60): put("Bench", u + (R.random() - .5), -18.95, PLAT, 180)
for n, u, v, a, s in (("St_Trolley", 17.6, -15.6, 160, 1), ("Suitcase_Open", 21.4, -16.8, 70, 1), ("Suitcase_Open", 38.2, -14.6, 200, 1), ("Crate", 55.4, -18.6, 6, 1.1), ("Crate", 56.8, -18.7, 30, .9), ("Barrel", 58.0, -18.8, 0, 1), ("Pram", 31.0, -15.4, 30, 1), ("Crate", 2.0, -18.4, 10, 1.1), ("Barrel", 2.2, -16.6, 0, 1), ("Wall_Broken", 26.6, -14.2, 80, 1), ("Rubble", 4.6, -18.2, 10, 1.1), ("Rubble", 69, -18, 40, 1.4), ("Papers", 33, -17, 0, 1), ("Planks_Fallen", 45, -14.4, 80, 1)): put(n, u, v, PLAT + (.02 if n in ("Suitcase_Open", "Papers", "Planks_Fallen") else 0), a, s)
put("Growth_Root", 34, -19.5, PLAT, 180, 1.1); light(34, -18, PLAT + 1.6, RED, 60, .5, "Growth"); put("Growth_Facade", 47, -19.6, PLAT + 8.6, 180)

# ---------------------------------------------------------------- the north side: a terrace of railway rooms, two storeys, open behind
def bay(n, b, z=0., out=0., dx=0.): put(n, 4 * b + 2 + dx, 20 - out, PLAT + z, 0)
ROOMS = {(b, f) for b in range(4, 14) for f in (0, 1)}  # (7 to 10 are the booking hall)
def front(b, *q):
    for f, n in enumerate(q): bay(n, b, 4 * f); (bay("Blackout", b, 4 * f) if (b, f) not in ROOMS and n not in ("St_Arch", "Wall_Plain", "Wall_Overgrown") and not n.startswith("Ground") else None)
for b, q in enumerate((("Wall_Plain", "Wall_SashDark"), ("Door_Boarded", "Wall_SashBoarded"), ("Ground_Arch", "Wall_ArchDark"), ("Wall_ArchBoarded", "Wall_SashSmashed"), ("Shopfront_Clear", "Wall_SashDark_Clear"), ("Shopdoor_Open_Clear", "Wall_ArchWindow_Clear"), ("Shopfront_Clear", "Wall_SashSmashed_Clear"),
                       ("St_Arch", "Wall_ArchDark_Clear"), ("St_Arch", "Wall_ArchDark_Clear"), ("St_Arch", "Wall_ArchDark_Clear"), ("St_Arch", "Wall_ArchDark_Clear"), ("Wall_ArchWindow_Clear", "Wall_SashDark_Clear"), ("Door_Open_Clear", "Wall_Doorway"), ("Wall_ArchWindow_Clear", "Wall_SashSmashed_Clear"),
                       ("Door_Recessed", "Wall_SashDark"), ("Ground_Arch", "Wall_ArchBoarded"), ("Wall_Overgrown", "Wall_SashSmashed"), ("Shopdoor_Boarded", "Wall_SashDark"))): front(b, *q); bay("StringCourse", b, 4)
put("St_Booking", 36, 19.86, PLAT + 4.0); put("St_Tea", 22, 19.72, PLAT + 3.86); put("St_Waiting", 46.2, 19.8, PLAT + 3.75)
# tea room and waiting room, each with a floor above
for a, b, c, stair in ((4, 5, 6, "L"), (11, 12, 13, "R")):
    end = a if stair == "L" else c
    for q in (a, b, c):
        bay("Int_Floor", q, .14); bay("Int_Floor", q, 8); bay("Int_FloorStair" + stair if q == end else "Int_Floor", q, 4); bay("Int_Back", q, 0); bay("Int_Back", q, 4)
    bay("Int_Stair" + stair, end, 0); bay("Int_Beam", a, 0); (bay("Int_Beam", b, 0) if stair == "R" else None); [bay("Int_Side", a if stair == "L" else c + 1, z) for z in (0, 4)]
D = 20.5
for n, u, v, z, a, s in (("Bar", 25.2, D + 3.4, .14, 0, 1), ("Table", 25.4, D + 1.5, .14, 10, 1), ("Chair", 26.6, D + 1.6, .14, -80, 1), ("Chair_Fallen", 22.2, D + 3.2, .14, 60, 1), ("Table", 21.2, D + 4.6, .14, 84, 1), ("Shelf_Goods", 26.2, 26.27, .14, 0, 1), ("Bed_Iron", 24.8, D + 4.6, 4, 90, 1), ("Wardrobe", 22.0, D + 5.4, 4, 0, 1), ("Suitcase_Open", 23.2, D + 1.6, 4, 30, 1), ("Table", 26.6, D + 1.4, 4, 90, 1),
                         ("Bench", 46.0, D + 5.3, .14, 0, 1), ("Bench", 48.8, D + 5.3, .14, 0, 1), ("Bench", 45.6, D + 2.6, .14, -90, 1), ("Suitcase_Open", 49.4, D + 2.8, .14, 150, 1), ("Chair_Fallen", 51.0, D + 3.4, .14, 20, 1), ("Table", 46.6, D + 3.4, 4, 0, 1), ("Chair", 46.6, D + 4.3, 4, 0, 1), ("Wardrobe", 48.9, D + 5.4, 4, 0, 1), ("Papers", 48.2, D + 2.2, 4, 0, 1), ("Bed_Iron", 45.2, D + 4.7, 4, 0, 1)): put(n, u, v, PLAT + z, a, s)
def hang(u, v, z, w): put("Ichor_Ceiling" if w else "Ichor_CeilingDead", u, v, PLAT + z); (light(u, v, PLAT + z - .92, WARM, w, .08, "Inside") if w else None)
hang(22, D + 2.4, 3.74, 130); hang(26, D + 2.0, 3.74, 0); hang(24, D + 2.2, 7.74, 60); hang(48, D + 2.4, 3.74, 60); hang(46.6, D + 2.2, 7.74, 90); hang(52.4, D + 1.4, 7.74, 0)
# the booking hall: 16 m square, open to the platform through four arches
for i in range(4):
    for j in range(4): put("Hall_Floor", 30 + 4 * i, 20.4 + 4 * j, PLAT); put("Hall_Ceiling", 30 + 4 * i, 20.4 + 4 * j, PLAT + 9)
    put("Hall_WallWindow" if i in (0, 2) else "Hall_Wall", 30 + 4 * i, 36, PLAT, 0); put("Hall_Wall", 28, 22.4 + 4 * i, PLAT, 90); put("Hall_Wall", 44, 22.4 + 4 * i, PLAT, -90)
for v in (24.4, 28.4, 32.4): put("Hall_Truss", 36, v, PLAT + 9)
for v in (26, 30): put("Counter_Grille", 30.4, v, PLAT, 90)
put("Counter_Grille", 41.6, 28, PLAT, -90); put("Contract_Board", 36, 35.74, PLAT); put("St_WayOut", 41.8, 35.7, PLAT + 3.2); put("Chandelier", 36, 28, PLAT + 8.7); light(36, 28, PLAT + 4.7, WARM, 300, .8, "Inside")
for v in (25.4, 30.6): put("Bench", 35.6, v, PLAT, 0); put("Bench", 35.6, v + .56, PLAT, 180)
put("Growth_Root", 41.8, 35.6, PLAT, 0, 1.2); light(41.6, 33.8, PLAT + 1.6, RED, 80, .5, "Growth"); put("Rubble", 41, 34.4, PLAT, 0, 1.3); put("St_Trolley", 39.0, 24.4, PLAT, 110); put("Suitcase_Open", 33.4, 23.4, PLAT + .02, 40); put("Papers", 34, 27.6, PLAT + .02); put("Suitcase_Open", 38.6, 32.6, PLAT + .02, 170); put("Crate", 29.6, 34.6, PLAT, 8, 1.1)
# the north platform
for u, on in ((8, 1), (15.9, 0), (57.8, 1), (68, 0)): put("IchorLamp_Wall" if on else "IchorLamp_WallDead", u, 19.95, PLAT + 3.0, 0); (light(u, 19.15, PLAT + 3.1, WARM, 200, .09) if on else None)
post(30, 13.4, 1, yaw=180); post(56.4, 13.0, 1, yaw=180); post(20, 13.4, 0, yaw=180)
for n, u, v, a, s in (("St_Trolley", 26.6, 15.6, 12, 1), ("Crate", 5.0, 18.6, 8, 1.1), ("Crate", 6.4, 18.8, 40, .8), ("Barrel", 3.4, 18.9, 0, 1), ("Suitcase_Open", 36.4, 15.2, 130, 1), ("Bench", 17.9, 18.9, 0, 1), ("Bench", 55.0, 18.95, 0, 1), ("Crate", 65.2, 18.7, 4, 1.1), ("Crate", 66.6, 18.6, 60, .9), ("Barrel", 63.2, 18.7, 0, 1), ("Coal_Bin", 69.4, 14.6, 80, 1), ("Rubble", 1.8, 14.8, 0, 1.2), ("Papers", 40, 16.4, 0, 1)): put(n, u, v, PLAT + (.02 if n in ("Suitcase_Open", "Papers") else 0), a, s)
put("Growth_Facade", 66, 19.8, PLAT + 8.6); put("Growth_Root", 66.4, 19.6, PLAT, 0, .9)
# --- posters and luggage: how it looked on the last evening
for i, u in enumerate((4, 28, 52)):
    for j, d in enumerate((-1.45, 0, 1.45)): put("St_Poster_%d" % ((i * 3 + j) % 8 + 1), u + d, -20.48, PLAT + 2.75 + .06 * ((i + j) % 2), 180)
for i, (u, v, a) in enumerate(((28.0, 24.4, 90), (28.0, 28.4, 90), (44.0, 24.4, -90), (44.0, 32.4, -90), (34, 36, 0))): put("St_Poster_%d_Framed" % ((1, 7, 4, 5, 6)[i]), u + .12 * (a == 90) - .12 * (a == -90), v - .12 * (a == 0), PLAT + 3.72 if a else PLAT + 1.4, a)
for u, n in ((1.4, 6), (2.9, 8), (64.6, 2), (59.2, 7)): put("St_Poster_%d" % n, u, 19.97, PLAT + 1.75, 0)
put("St_Hoarding", 34.6, 1.7, PLAT, 4); put("St_Hoarding", 30, -14.2, PLAT, -8); put("St_Hoarding", 61.4, 14.6, PLAT, 3)
for n, u, v, a in (("A", 24.0, 14.6, 20), ("B", 40.4, 13.6, -30), ("C", 53.4, 19.2, 0), ("A", 48.6, -17.6, 180), ("B", 24.4, -15.0, 60), ("C", 20.4, -19.1, 180), ("B", 46.0, 1.4, 110), ("A", 12.0, 1.7, 200), ("C", 42.9, 30.6, -90), ("B", 37.6, 22.4, 15)): put("St_Luggage_" + n, u, v, PLAT, a)
# --- underfoot: litter where people waited and ran, glass and slate below the holes in the roof, stones and coal along the lines
def strew(names, u0, u1, v0, v1, n, z=PLAT, apart=3.4):
    """n flat pieces over a rectangle, never two on top of each other."""
    got = []
    for _ in range(n * 30):
        u, v = R.uniform(u0, u1), R.uniform(v0, v1)
        if len(got) < n and all(math.dist((u, v), q) > apart for q in got): got.append((u, v)); put(names[len(got) % len(names)], u, v, z + .001, R.uniform(0, 360))
strew(("St_Litter_C", "St_Litter_A", "St_Litter_B"), 6, 68, -17.6, -13.9, 11); strew(("St_Litter_A", "St_Litter_C", "St_Litter_B", "St_Litter_C"), 8, 54, -2.1, 2.1, 9); strew(("St_Litter_B", "St_Litter_A", "St_Litter_C", "St_Litter_A"), 4, 68, 13.9, 18.0, 12)
strew(("St_Litter_A", "St_Litter_B"), 30.5, 41.5, 22.5, 33.5, 6, PLAT + .02); strew(("St_Litter_B", "St_Litter_A"), 45.6, 50.4, D + 1.6, D + 3.6, 1, PLAT + .16); strew(("St_Litter_B",), 21.6, 26.4, D + 1.8, D + 3.2, 1, PLAT + .16)
for v in (-10.3, -8, -5.7, 5.7, 8): strew(("St_Ballast",), 5, 67, v, v, 5, BED + .01, 8)
for u, v in ((66.0, 8.2), (63.4, 11.4), (58.6, 8.4), (19.5, -8.1)): put("St_Coal", u, v, BED + .01, u * 40 % 360)
# --- what little light the cave gives
light(28, 0, BED + 17, (1, .34, .16), 5200, 3, "Cave"); light(28, 0, BED + 26, (1, .30, .15), 16000, 5, "Cave"); light(56, 6, BED + 25, COLD, 9000, 5, "Cave"); light(6, -6, BED + 24, COLD, 7000, 5, "Cave")
light(20, 0, BED + 13, COLD, 1500, 6, "Ambient"); light(52, 0, BED + 13, COLD, 1500, 6, "Ambient")

# --- smoke, steam and ash (old_city_air.py does the old city)
put("Fx_StationHaze", LEN / 2, 0, BED + 10); put("Fx_Ash", 28, 0, BED); put("Fx_Ash", 52, 2, BED)
for u, v, z in ((60.5, 7.6, BED), (66.8, 12.6, BED), (47.0, 7.7, BED), (24.5, -7.5, BED), (31.4, 3.2, PLAT)): put("Fx_Steam", u, v, z, u * 53 % 180)
for u, v, z in [(u, v, BED) for u in (5, 21, 37, 55, 69) for v in (-8, 8)] + [(13, -16, PLAT), (45, -16, PLAT), (28, 3, PLAT), (60, 0, PLAT), (20, 16, PLAT), (39, 30, PLAT)]: put("Fx_Mist", u, v, z, (u * 47 + v * 11) % 180, .85)
for k in (-1, 2, 5, 9, 12, 14, 18, 21, 24): tput("Fx_Mist", k, 0, 0, BED, k * 47 % 180, .75)
tput("Fx_Steam", 13, -1.2, 5.0); tput("Fx_Steam", 4, 3.0, 1.0)

def cam(a, b, lens): return ((*world(a[0], a[1] + 8), BED + a[2]), (*world(b[0], b[1] + 8), BED + b[2]), lens)
def tcam(k, v, z, k2, v2, z2, lens): return ((*on_line(k, v)[:2], BED + z), (*on_line(k2, v2)[:2], BED + z2), lens)
CAMS = {"s_arrive": cam((-3, -8, 1.7), (40, 2, 6.5), 17), "s_platform": cam((57.6, 15.6, 2.7), (26, 4, 5.4), 18), "s_bridge": cam((50, -9, 6.7), (22, 3, 5.0), 17), "s_south": cam((62, -17, 2.7), (26, -8, 5.0), 18), "s_booking": cam((29.4, 21.6, 2.7), (40, 34, 4.2), 15), "s_clock": cam((47.5, 2.2, 2.7), (39.6, -.2, 9.0), 22), "s_growth": cam((33, 13.5, 2.7), (21.5, 0, 5.0), 17), "s_box": cam((70.5, -1.5, 2.7), (60, 1.2, 6.6), 18), "s_levers": cam((57.4, -1.0, 6.7), (63.4, 1.6, 6.2), 16), "s_posters": cam((31.6, -15.4, 2.7), (26, -20.4, 3.5), 24), "s_luggage": cam((44.6, 16.8, 2.6), (37.6, 12.0, 1.6), 22), "s_hall": cam((29.8, 34, 2.7), (42, 22.5, 3.4), 18), "s_cabin": cam((58.2, .9, 6.65), (36, -2, 3.4), 16), "s_exit": cam((33, 14.8, 2.7), (54, 10.6, 2.6), 20), "s_tea": cam((26.8, 21.4, 2.8), (19, 25, 2.3), 17), "s_inside": cam((33.6, 10.3, 2.75), (45, 10.3, 2.3), 18), "s_far": cam((69, -1.6, 2.7), (30, 2, 6.4), 18),
        "s_tunnel": tcam(2.5, -1.2, 1.7, 8, -.4, 1.8, 20), "s_wreck": tcam(7.2, -2.0, 1.7, 9.4, .4, 1.8, 18), "s_door": tcam(1.2, 1.5, 1.7, -.2, -3, 1.5, 18)}
PLACES = {"south platform": (20, -15, 1), "south platform, far end": (62, -15, 1), "island": (9, 0, 1), "island, far end": (68, 0, 1), "north platform": (12, 16, 1), "north platform, far end": (60, 16, 1), "booking hall": (36, 23, 1), "booking hall, back": (33, 33, 1), "tea room": (22.4, 23.6, 1.14), "tea room, upstairs": (21.4, 23, 5), "waiting room": (48, 22.6, 1.14), "station master": (48, 22.4, 5), "footbridge, south": (50, -14, 5), "footbridge, north": (50, 14, 5), "signal cabin": (59.4, -.2, 5), "beside the train": (39, 12.8, 1), "the lever that calls it": (59.88, .6, 5), "dead carriage": (33, -5.7, 1.05)}
PLACES = {k: (*world(u, v + 8), BED + z) for k, (u, v, z) in PLACES.items()}
PLACES.update({"line, sewer door": (*on_line(0)[:2], BED), "line, blocked end": (*on_line(-1)[:2], BED), "line, past the wreck": (*on_line(15, -1)[:2], BED), "inside the wreck": (*on_line(9, -.75, -.6)[:2], BED + 1.05)})
PLACES = {"Lowgate: " + k: v for k, v in PLACES.items()}
def inside(x, y, z):
    if not -8.6 < z < -1: return False
    u, v = local(x, y); r = math.hypot(x - CORE[0], y - CORE[1])
    if min(math.dist((x, y), q) for q in MIDDLE) < 8: return True
    return -.5 < u < LEN + 24.5 and -20.6 < v < 36.2 or abs(r - R0) < 4 and y > -20 or 27.6 < x < 30.4 and 22 < y < 37
def in_hall(x, y, z):
    """Under the great roof, where every sound rings."""
    u, v = local(x, y); return 0 < u < LEN and -20 < v < 20 and z < BED + 10
def write_train():
    """Where the train runs, for Content/Python/train.py. Metres, in the layouts' directions."""
    import os
    with open(os.path.dirname(os.path.abspath(__file__)) + "/../Content/Data/train.tsv", "w") as f:
        f.write("# The extraction train. Written by Art/lowgate.py: python3 Art/lowgate.py. Metres, in the layouts' directions.\n# rail x y z: the middle of its track, in order of travel. stop: where the engine's middle stands at the platform. car: a model, and how far its middle is behind the engine's\n")
        for q in RAILS: f.write("rail\t%.3f\t%.3f\t%.3f\n" % q)
        f.write("stop\t%.3f\t%.3f\t%.3f\n" % STOP)
        for n, d in CARS: f.write("car\t%s\t%.2f\n" % (n, d))
if __name__ == "__main__": write_train()
