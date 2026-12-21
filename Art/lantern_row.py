"""Lantern Row, laid out from kit pieces. Metres, Blender axes: the street runs along +X, left side is +Y.
Each placement is (piece, x, y, z, yaw, scale). Lights are (x, y, z, colour, watts, radius, kind).
The street is mostly dead: about one window in six is lit, and every pool of light has real darkness either side."""
W = 6.0  # half the street's width
WARM, FIRE, RED, COLD = (1, .47, .17), (1, .38, .11), (1, .09, .05), (.42, .58, .72)
P, L = [], []
def put(n, x, y=0, z=0, yaw=0, s=1): P.append((n, x, y, z, yaw, s))
def left(n, bay, z=0, out=0, dx=0): put(n, bay * 4 + 2 + dx, W - out, z, 0)
def right(n, bay, z=0, out=0, dx=0): put(n, bay * 4 + 2 + dx, -W + out, z, 180)
def light(x, y, z, c, w, r=.12, kind="Lamp"): L.append((x, y, z, c, w, r, kind))
def glow(bay, z, w, dx=0): light(bay * 4 + 2 + dx, W - .9, z, FIRE, w, .45, "Window")
def stack(bay, *pieces):
    for i, n in enumerate(pieces):
        left(n + "_Clear" if (bay, i) in ROOMS and n in CLEAR else n, bay, i * 4)
        if (bay, i) not in ROOMS and not n.startswith(("Ground", "Wall_Over")): left("Blackout", bay, i * 4)
CLEAR = {"Shopfront", "Shopdoor_Open", "Shopfront_Boarded", "Wall_ArchWindow", "Wall_ArchDark", "Wall_SashDark", "Wall_SashSmashed", "Wall_SashBoarded", "Wall_SashLit", "Door_Open"}  # real glass where there is a room behind
ROOMS = {(b, f) for b in (0, 1, 2) for f in (0, 1, 2)} | {(b, f) for b in (3, 4) for f in (1, 2)} | {(5, 0), (5, 1)}

# --- ground: mostly plain, a few puddles, one dug-up stretch, nothing in a pattern
wet, dug = {(1, -6), (3, 2), (6, 2), (4, -6), (9, -2), (8, 6)}, {(0, 2), (4, 2), (5, -6), (7, 2), (2, -6)}
for x in range(-3, 13):
    for y in (-6, -2, 2, 6): put("Ground_Puddle" if (x, y) in wet else "Ground_Damaged" if (x, y) in dug else "Ground_Cobble", x * 4 + 2, y, 0, 90 * ((x * 7 + y * 3) % 4))
    left("Kerb_Broken" if x in (1, 5, 7) else "Kerb", x, 0, 1.55); right("Kerb_Broken" if x in (2, 3, 8) else "Kerb", x, 0, 1.55)
    put("Rail_Track", x * 4 + 2, -1.6)
put("Water", 20, 0, -.012, 0, 1)

# --- the Crow & Lantern: the one place still open
stack(0, "Shopfront_Boarded", "Wall_ArchSmashed", "Wall_Doorway"); stack(1, "Shopdoor_Open", "Wall_ArchWindow", "Wall_SashDark"); stack(2, "Shopfront", "Wall_ArchSmashed", "Wall_SashSmashed")
for b in range(3): left("StringCourse", b, 8); left("Cornice", b, 12)

for b in (0, 3): left("Pilaster", b, 4, 0, -2); left("Pilaster", b, 8, 0, -2)
left("Roof_Mansard", 0, 12.6); left("Roof_Dormer", 1, 12.6); left("Roof_Mansard", 2, 12.6); put("Chimney", 11.4, 8, 13.6); put("Chimney", .4, 8, 13.6)
left("Sign_CrowLantern", 1, 3.12, .12); left("Awning", 2, 3.5, .25); left("Sign_Hanging", 1, 5.2, .05, 1.7); left("Balcony", 0, 7.95)
# --- Merrick & Holloway: shut, four storeys of dead glass
stack(3, "Door_Boarded", "Wall_ArchBoarded", "Wall_SashSmashed", "Wall_ArchDark"); stack(4, "Ground_Arch", "Wall_ArchSmashed", "Wall_Doorway", "Wall_ArchWindow")
for b in (3, 4): left("Cornice", b, 16); left("StringCourse", b, 4); left("StringCourse", b, 12)
glow(4, 14.2, 8)
for b in (3, 5): [left("Pilaster", b, z, .02, -2) for z in (4, 8, 12)]
left("Sign_Merrick", 3, 7.5, .12); left("Roof_Mansard", 3, 16.6); left("Roof_Dormer", 4, 16.6); put("Chimney", 16, 8, 17.6); put("Banner", 20.0, W - .5, 7.4); left("Sign_Lodgings", 5, 3.95, .22)
# --- lodging house, taken by the growth
stack(5, "Door_Open", "Wall_Doorway"); stack(6, "Wall_Overgrown", "Wall_Overgrown"); stack(7, "Shopfront_Dark", "Wall_SashSmashed")
for b in (5, 6, 7): left("Cornice", b, 8); left("Roof_Mansard", b, 8.6)
left("Balcony", 5, 3.95); left("Growth_Facade", 6, 9.2, .1); left("Growth_Facade", 7, 9.4, .1, 1); left("Growth_Root", 6, 0, .1, 1.4)
light(27.4, W - 1.9, 3.4, RED, 26, .5, "Growth")
for b, q in ((8, ("Ground_Arch", "Wall_ArchDark", "Wall_SashDark", "Wall_SashSmashed")), (9, ("Shopfront_Boarded", "Wall_ArchWindow", "Wall_SashBoarded", "Wall_SashDark")), (10, ("Door_Boarded", "Wall_ArchBoarded", "Wall_SashLit", "Wall_SashDark"))): stack(b, *q); left("Cornice", b, 16); left("Roof_Mansard", b, 16.6)
glow(9, 6.2, 12); left("Sign_Blackwell", 9, 7.6, .1); left("Balcony", 8, 7.95)
# rainwater goods at every party wall
for b, top in ((0, 2), (3, 2), (5, 1), (8, 3), (10, 3)): left("Downpipe_Shoe", b, 0, .34 if b in (0, 3) else .05, -2.35); [left("Downpipe", b, z * 4, .05, -2.35) for z in range(1, top)]; left("Downpipe_Hopper", b, top * 4, .05, -2.35)
# --- right: railway viaduct with the pipe main along it
for i in range(-1, 6): put("Viaduct", i * 8 + 4, -W, 0, 180); [put("Railing", i * 8 + 1 + k * 2, -W - .15, 8, 180) for k in range(4) if i * 8 + 1 + k * 2 not in (17, 19, 33)]; [put("Railing", i * 8 + 1 + k * 2, -W - 2.85, 8) for k in range(4)]; put("Cobble_Back", i * 8 + 4, -W - 5, 0)
light(20, -W - 2.8, 1.2, FIRE, 90, .3); light(12.4, -W - 3.0, 1.4, RED, 20, .5, "Growth")
for i in range(-2, 11): put("Pipe_Straight", i * 4 + 2, -W + .55, 6.75)
put("Banner", 24, -W + .75, 6.0, 180); put("Growth_Root", 13.2, -W + .55, 0, 180); put("Growth_Facade", 14, -W + .3, 8.6, 180); put("Sign_Lift", 8, -W + .62, 5.6, 180)
cyc = ("Wall_SashDark", "Wall_ArchDark", "Wall_SashSmashed", "Wall_SashBoarded", "Wall_SashLit", "Wall_ArchBoarded", "Wall_SashDark")
for b in range(-2, 10): put(cyc[(b * 3) % 7], b * 4 + 2, -W - 7, 8, 180); put(cyc[(b * 5 + 2) % 7], b * 4 + 2, -W - 7, 12, 180); put("Cornice", b * 4 + 2, -W - 7, 16, 180); put("Roof_Dormer" if b % 3 == 1 else "Roof_Mansard", b * 4 + 2, -W - 7, 16.6, 180)
# --- overhead and beyond
put("Gantry", 18, 0, 6.86, 90); put("Growth_Span", 26, 0, 8.6, 87); put("Stair_Iron", 34, -W + 2.85, 0)
for y in (-4, 4): put("Viaduct", 46, y, 0, -90); [put("Railing", 46.15, y - 3 + k * 2, 8, -90) for k in range(4)]
for y in (-4, 4): put("Viaduct", -9, y, 0, 90); put("Wall_SashDark", -9.4, y - 2, 8, 90); put("Wall_ArchDark", -9.4, y + 2, 8, 90); put("Cornice", -9.4, y - 2, 12, 90); put("Cornice", -9.4, y + 2, 12, 90); put("Roof_Mansard", -9.4, y - 2, 12.6, 90); put("Roof_Dormer", -9.4, y + 2, 12.6, 90)
light(51, 3, 3.0, FIRE, 90, .3); put("Cathedral_Front", 84, 5, 5, -90, 1.15); put("Headframe", 66, -19, 6, 20, 1.1); put("Pipe_Straight", 45, -2, 7, 90); put("Pipe_Straight", 45, 2, 7, 90)
light(74, 8, 9, WARM, 1700, 2.5, "Ambient"); light(68, -8, 28, COLD, 5200, 4, "Ambient"); light(60, -14, 14, WARM, 300, .5)
# --- lamps: five alight, three dead
for x, on in ((1.4, 0), (13.6, 1), (24.6, 0), (37.0, 1)):
    put("IchorLamp_Post" if on else "IchorLamp_PostDead", x, W - 1.95)
    if on: light(x, W - 2.87, 2.8, WARM, 250, .09)
for x, on in ((0, 0), (8, 1), (24, 1), (31, 1)):
    put("IchorLamp_Wall" if on else "IchorLamp_WallDead", x, -W + .35, 3.6, 180)
    if on: light(x, -W + 1.13, 3.7, WARM, 210, .09)
# --- wreckage, tools and cover
put("Minecart", 10.2, -1.6, .19, 0); put("Minecart", 12.7, -1.6, .19, 0); put("Wall_Broken", 8.6, 2.7, 0, 62); put("Rubble", 9.4, 1.7, 0, 20)
for x, y, a, s in ((3.4, .7, 40, .8), (15.6, -4.2, 70, 1), (17.6, 1.6, 10, .7), (29.6, 3.3, 0, 1.3), (22.4, -3.6, 130, .8), (34, .8, 60, .9)): put("Rubble", x, y, 0, a, s)
for x, y, a in ((1.9, 1.5, 25), (18.6, 2.6, 200), (13.8, -4.0, 100)): put("Tools_Dropped", x, y, .02, a)
for x, y, a in ((5.6, 3.9, 20), (2.4, -4.3, 75), (20.6, -4.4, 10), (30.4, 1.6, 50)): put("Planks_Fallen", x, y, .02, a)
for x, y, z, a, s in ((10.9, 4.9, .13, 40, .75), (18.6, 4.5, .13, 5, 1.05), (19.6, 4.3, .13, 25, .8), (9.0, -4.7, .13, 15, 1.0), (22, -4.6, .13, 60, .9), (22.1, -4.7, 1.03, 10, .7), (3.2, 4.9, .13, 8, .9)): put("Crate", x, y, z, a, s)
for x, y in ((8.6, 4.9), (17.4, 4.6), (10.3, -4.8), (11.1, -4.5), (31, 4.4)): put("Barrel", x, y, .13, x * 40)
light(20, -2, 26, COLD, 4200, 6, "Ambient")
# --- inside. Pub: ground, first and second floors, stairs in the first bay
for b in (0, 1, 2):
    left("Int_Floor", b, .14); left("Int_Floor", b, 12)
    for f in range(3): left("Int_Back", b, f * 4); (left("Int_Beam", b, f * 4) if b < 2 else None)
left("Int_FloorStairL", 0, 4); left("Int_Floor", 1, 4); left("Int_FloorBroken", 2, 4); left("Int_FloorStairL", 0, 8); left("Int_Floor", 1, 8); left("Int_Floor", 2, 8)
[put("End_Pier", 0, W, z) for z in (0, 4, 8)]; left("Int_StairL", 0, 0); left("Int_StairL", 0, 4); [left("Int_Side", 0, z) for z in (0, 4, 8)]; left("Int_Side", 3, 0); left("Int_Side", 3, 4); left("Int_SideDoor", 3, 8)
# Merrick & Holloway: first and second floors. Lodging house: ground and first
for b in (3, 4): left("Int_Floor", b, 12); [left("Int_Back", b, z) for z in (4, 8)]
left("Int_Floor", 3, 4); left("Int_Floor", 4, 4); left("Int_Floor", 3, 8); left("Int_FloorStairL", 4, 8); left("Int_StairL", 4, 4); [left("Int_Beam", 3, z) for z in (4,)]
left("Int_Side", 5, 0); left("Int_SideHole", 5, 4); left("Int_Side", 5, 8); left("Int_Side", 6, 0); left("Int_Side", 6, 4)
left("Int_Floor", 5, .14); left("Int_FloorStairR", 5, 4); left("Int_Floor", 5, 8); left("Int_StairR", 5, 0); left("Int_Back", 5, 0); left("Int_Back", 5, 4)
def lamp(x, y, z, w): put("Ichor_Portable", x, y, z); light(x, y - .14, z + .5, WARM, w, .06, "Inside")
def hang(x, y, z, w):  # z is the ceiling
    put("Ichor_Ceiling" if w else "Ichor_CeilingDead", x, y, z)
    if w: light(x, y, z - .92, WARM, w, .08, "Inside")
def sconce(x, y, z, w):  # on the back wall
    put("Ichor_Sconce" if w else "Ichor_SconceDead", x, y, z)
    if w: light(x, y - .32, z + .22, WARM, w, .06, "Inside")
D = W + .5  # just inside the front wall
put("Bar", 9.9, D + 3.3, .14); put("Table", 5.4, D + 1.6, .14, 12); put("Table", 5.2, D + 4.4, .14, 80)
for x, y, z, a, n in ((4.6, 1.2, .14, 70, "Chair"), (6.4, 1.8, .14, 250, "Chair_Fallen"), (5.0, 5.1, .14, 10, "Chair"), (3.0, 3.2, .14, 130, "Chair_Fallen"), (8.0, 2.4, .14, 40, "Chair_Fallen"), (7.4, 4.6, 4, 20, "Chair_Fallen"), (13.4, 1.4, 8, 200, "Chair"), (14.4, 4.7, 8, 60, "Chair_Fallen"), (17.9, 4.6, 4, 110, "Chair_Fallen")): put(n, x, D + y, z, a)
put("Bed_Iron", 6.7, D + 4.7, 4, 90); put("Bed_Iron", 5.0, D + 1.7, 4, 4); put("Wardrobe", 10.9, D + 5.4, 4, 0); put("Suitcase_Open", 6.6, D + 2.6, 4, 30); put("Papers", 8.0, D + 1.2, 4)
put("Bed_Iron", 9.8, D + 4.6, 8, 90); put("Suitcase_Open", 5.4, D + 1.5, 8, 200); put("Papers", 8, D + 3.2, 8); put("Wardrobe", 6, D + 5.4, 8)
put("Table", 14, D + 2.0, 8, 5); put("Papers", 14.4, D + 3.2, 8); put("Papers", 13.2, D + 4.6, 8); put("Wardrobe", 15, D + 5.4, 8)
put("Table", 14, D + 3.6, 4, 90); put("Papers", 15, D + 2.2, 4); put("Crate", 13, D + 5.0, 4, 10, .9); put("Barrel", 18.6, D + 5.2, 4); put("Rubble", 19.2, D + 2.9, 4, 90, .5); lamp(18.4, D + 1.6, 4, 26)
put("Bed_Iron", 21.0, D + 5.0, 4, 90); put("Suitcase_Open", 21.4, D + .9, 4, 110); put("Chair_Fallen", 21, D + 3.6, .14, 30); put("Table", 21.4, D + 4.8, .14, 90); lamp(21.5, D + 4.6, .92, 34)
BACK = D + 5.84
hang(10, D + 2.2, 3.74, 150); hang(6, D + 2.2, 3.74, 120); hang(2, D + 2.2, 3.74, 0); put("Ichor_Tank", 11.4, D + 5.2, .14); light(11.4, D + 4.6, 1.2, WARM, 10, .1, "Inside")
sconce(5.6, BACK, 5.7, 70); sconce(9.4, BACK, 5.7, 0); hang(6, D + 2.0, 7.74, 80); hang(10, D + 2.0, 7.74, 0)
sconce(8.6, BACK, 9.7, 60); sconce(4.4, BACK, 9.7, 0); hang(6, D + 2.4, 11.74, 0)
hang(14, D + 2.4, 11.74, 95); hang(18, D + 2.0, 11.74, 60); hang(14, D + 2.4, 7.74, 0); sconce(15.2, BACK, 5.7, 45); put("Ichor_Tank", 12.8, D + 1.0, 8)
hang(22, D + 2.0, 3.74, 0); sconce(21.4, BACK, 5.7, 40)
# belongings dumped in the street
put("Pram", 5.0, 2.4, .02, 30); put("Suitcase_Open", 4.2, 3.4, .02, 200); put("Chair_Fallen", 14.6, 3.6, .02, 60); put("Wardrobe", 11.7, 5.1, .13, 8); put("Bed_Iron", 23.6, 3.2, .02, 70); put("Suitcase_Open", 21.6, 3.6, .02, 20); put("Papers", 6.8, 3.6, .02); put("Papers", 20.0, 1.6, .02); put("Chair", 42, 4.3, .13, 150); put("Papers", 41, 3.4, .02)
CAMS = {"fix_end": ((-4.2, 2.6, 1.7), (1.5, 6.2, 2.6), 22), "fix_barrel": ((9.6, 3.0, 1.5), (8.5, 5.1, .6), 26), "fix_chair": ((9.3, 8.0, 1.5), (7.2, 9.6, .5), 24), "in_pub": ((11.3, 7.0, 1.75), (3.6, 10.4, 1.35), 17), "in_first": ((9.6, 11.9, 5.65), (3.2, 7.6, 4.9), 17), "in_second": ((5.2, 8.6, 9.65), (13.6, 10.1, 9.2), 18), "in_hole": ((17.0, 7.3, 5.65), (21.6, 10.2, 4.9), 18), "gantry": ((18.0, 7.1, 9.7), (20.5, -6, 7.6), 17), "deck": ((31.5, -7.6, 9.7), (13, 4.5, 5.6), 20),
        "street": ((-3.4, -.4, 1.7), (24, .5, 5.0), 24), "back": ((41, -1.2, 1.8), (12, 1.0, 4.6), 26), "pub": ((1.0, -4.4, 1.9), (11, 5.4, 4.6), 24)}
