"""The Minster and its close: the cathedral you see over the viaduct from Lantern Row. World axes. Through the far tram gate (or the
end of the back alley) into the close, over the ichor cut, up the steps and in. lantern_row.py adds it to the map."""
import random
P, L = [], []; R = random.Random(11); K, CX, CY, CZ = 1.15, 84, 5, 5
WARM, FIRE, RED, COLD = (1, .47, .17), (1, .38, .11), (1, .09, .05), (.42, .58, .72)
def put(n, x, y=0, z=0, yaw=0, s=1): P.append((n, x, y, z, yaw, s))
def light(x, y, z, c, w, r=.12, kind="Lamp"): L.append((x, y, z, c, w, r, kind))
def nave(n, X, Y, Z=0, turn=0, s=1): put(n, CX + K * Y, CY - K * X, CZ + .06 + K * Z, turn - 90, K * s)  # cathedral axes: X across, Y towards the altar
def nlight(X, Y, Z, c, w, r=.12, kind="Lamp"): light(CX + K * Y, CY - K * X, CZ + K * Z, c, w, r, kind)
DARK = ("Wall_SashDark", "Wall_ArchDark", "Wall_SashSmashed", "Wall_SashBoarded", "Wall_ArchBoarded", "Wall_ArchSmashed")
LOW = ("Door_Boarded", "Shopfront_Dark", "Wall_SashBoarded", "Ground_Arch", "Shopdoor_Boarded", "Wall_ArchBoarded", "Wall_Overgrown", "Door_Recessed")
def house(x, y, yaw, low, floors=3, skip=()):
    for f in range(floors):
        n = low if f == 0 else R.choice(DARK)
        if f in skip: continue
        put(n, x, y, f * 4, yaw)
        if not n.startswith(("Wall_Over", "Wall_Plain", "Ground")): put("Blackout", x, y, f * 4, yaw)
    if 0 not in skip: put("Sill", x, y, 0, yaw)
    put("StringCourse", x, y, 4, yaw); put("Cornice", x, y, floors * 4, yaw); put("Roof_Dormer" if R.random() < .3 else "Roof_Mansard", x, y, floors * 4 + .6, yaw)
WATER = -1.15  # how high the river stands in the cut. It is 2.8 m deep, runs towards y = -26, and Content/Python/water.py drowns you in it
# --- the close: ground either side of the cut
for x in list(range(46, 56, 4)) + list(range(66, 80, 4)):
    for y in range(-26, 32, 4): put("Ground_Damaged" if R.random() < .16 else "Ground_Cobble", x, y, 0, 90 * R.randrange(4))
for y in range(-26, 32, 4):
    if y not in (2, 6): put("Quay_Wall", 56, y, 0, 90); put("Quay_Wall", 64, y, 0, -90)
    else: put("Quay_Wall", 56, y, -.12, 90); put("Quay_Wall", 64, y, -.12, -90)
    put("Canal_Bed", 60, y, -4.0); put("Canal_Ichor", 60, y, WATER)
put("Cut_Bridge", 60, 5); put("Quay_Steps", 56, -9, 0, 90); put("Quay_Steps", 64, 17, 0, -90); put("Quay_Steps", 56, -23.6, 0, 90); put("Quay_Steps", 64, -13.6, 0, -90); put("Barge", 60, -16.5, -1.0, 84); put("Planks_Fallen", 60, 13, -1.2, 20)
for y, yaw in ((30, 0), (-26, 180)): put("Viaduct", 60, y, -2.1, yaw); put("Arch_Gate", 60, y, -2.1, yaw); put("Canal_Sill", 60, y, -2.1, yaw); put("Works_Wall", 60, y + (2.6 if y > 0 else -2.6), 5.9, yaw); light(60, y + (1.6 if y > 0 else -1.6), .2, RED, 24, .4, "Growth")
# houses round it, all dead
for y in (12, 16, 20, 24, 28): house(47.5, y, 90, LOW[(y // 4) % 8])
for y in (-8, -12, -16, -20, -24): house(47.5, y, 90, LOW[(y // 4 + 3) % 8], skip=(0,) if y == -12 else ())
for x in (50, 54): house(x, 30, 0, LOW[(x // 4) % 8]); house(x, -26, 180, LOW[(x // 4 + 2) % 8])
for x in (66, 70, 74, 78): house(x, -26, 180, LOW[(x // 4 + 1) % 8])
house(78, 30, 0, "Door_Boarded")
# one you can climb: three floors, stairs at the left, a hole in the first floor
T = 64
def ten(n, bay, z=0, out=0, dx=0): put(n, T + bay * 4 + 2 + dx, 30 - out, z, 0)
for b, q in enumerate((("Shopfront_Boarded_Clear", "Wall_ArchSmashed", "Wall_SashSmashed"), ("Shopdoor_Open_Clear", "Wall_SashSmashed", "Wall_Doorway"), ("Shopfront_Dark", "Wall_ArchSmashed", "Wall_SashBoarded_Clear"))):
    for f, n in enumerate(q): ten(n, b, f * 4)
    ten("Cornice", b, 12); ten("Roof_Mansard", b, 12.6); ten("StringCourse", b, 8); ten("Int_Floor", b, .14); ten("Int_Floor", b, 12); [ten("Int_Back", b, z) for z in (0, 4, 8)]
ten("Int_FloorStairL", 0, 4); ten("Int_FloorBroken", 1, 4); ten("Int_Floor", 2, 4); ten("Int_FloorStairL", 0, 8); ten("Int_Floor", 1, 8); ten("Int_Floor", 2, 8); ten("Int_StairL", 0, 0); ten("Int_StairL", 0, 4)
for z in (0, 4, 8): ten("Int_Side", 0, z); ten("Int_Side", 3, z, 0, -.1)
ten("Balcony", 1, 7.95)
for n, x, y, z, a in (("Bed_Iron", 74.4, 34.6, 4, 0), ("Wardrobe", 72.6, 35.9, 4, 0), ("Table", 73.4, 33.4, .14, 12), ("Chair_Fallen", 71.8, 34.8, .14, 60), ("Suitcase_Open", 73.0, 32.2, 4, 30), ("Bed_Iron", 70.8, 35.0, 8, 90), ("Papers", 73, 33.4, 8, 0), ("Pram", 74.6, 32.2, 8, 40), ("Crate", 74.8, 35.6, .14, 9)): put(n, x, y, z, a)
def lamp(x, y, z, w): put("Ichor_Portable", x, y, z); light(x, y - .14, z + .5, WARM, w, .06, "Inside")
lamp(72.0, 35.4, .14, 30); lamp(74.0, 35.8, 8, 36)
# the way through from the back alley
put("Pend", 44, -12, 0, -90); light(45.6, -12, 2.4, WARM, 16, .1, "Inside"); put("Rubble", 49.4, -11.6, 0, 40, .9)
# high way: from the lookout on the viaduct, over the close to the cathedral terrace
for i in range(4): put("Bridge", 49.9 + 8.6 * i, 9, 8.02)
put("Platform", 80.9 + .1, 9, 7.98); put("Railing", 81.92, 9, 8, -90); put("Railing", 81, 8.08, 8); put("Works_Stair", 81.0, 13.9, 5.0, -90, .75)
for x in (54.9, 65.2, 73.6): put("Column_Iron", x, 9, 0, 0, 1.94)
# --- steps, terrace and graveyard
put("Minster_Steps", 70, 5, 0)
for y in range(-26, 32, 4):
    if y not in (2, 6): put("Podium_Wall", 80, y if not (-2 <= y <= 10) else (-3.7 if y == -2 else 13.7), 0, -90)
for x in range(82, 138, 4):
    for y in range(-26, 32, 4):
        if not (x >= 86 and -6 <= y <= 14): put("Ground_Damaged" if R.random() < .2 else "Ground_Cobble", x, y, 5, 90 * R.randrange(4))
for y in range(-26, 32, 4):  # paved right up to the walls and under the church, so there is no strip to fall down behind it
    put("Ground_Cobble", 138, y, 5, 90 * (y // 4 % 4)); [put("Ground_Cobble", x, y, 5, 90 * ((x + y) // 4 % 4)) for x in range(86, 138, 4) if -6 <= y <= 14]
for x in range(84, 136, 8): put(R.choice(("Works_Wall", "Works_WallSmashed")), x, 30, 5, 0); put(R.choice(("Works_Wall", "Works_WallSmashed")), x, -26, 5, 180)
for y in (-22, -14, -6, 2, 10, 18, 26): put("Works_Wall", 138, y, 5, -90)
put("Works_Wall", 140, 30, 5, 0); put("Works_Wall", 140, -26, 5, 180)
for y in (-.6, 10.6): put("Podium_Wall", 80.6, y, 0, -90)  # behind the ends of the steps
for x, y, a in ((48, -26, 180), (48, 30, 0)):  # the corners of the close
    for z in (0, 4, 8): [put("End_Pier", q, y, z, a) for q in ((47.86, 48.01) if a == 0 else (47.49, 47.64))]
for x in (62, 102, 142): put("Ground_Far", x, -46.5, -.15); put("Ground_Far", x, 57, -.15)
for i in range(46):
    x, y = 87 + (i % 12) * 3.7 + R.uniform(-.5, .5), -23.4 + (i // 12) * 3.4 + R.uniform(-.3, .3)
    if R.random() < .84: put(R.choice(("Gravestone_A", "Gravestone_B", "Gravestone_A", "Gravestone_C")), x, y, 5, 180 + R.uniform(-9, 9), R.uniform(.9, 1.15))
for x, y in ((99, 23.6), (112, 24.6), (124, 23.2)): put("Tomb", x, y, 5, 90 + R.uniform(-6, 6))
put("Growth_Root", 100, -9.0, 5, 0, 1.3); put("Growth_Root", 121, 19.2, 5, 180, 1.2); put("Growth_Facade", 116, 29.8, 14); put("Growth_Facade", 96, -25.8, 14.5, 180)
# --- inside
nave("Minster_Front", 0, 0); nave("Minster_Tower", -8.6, 0); nave("Minster_TowerB", 8.6, 0); nave("Minster_East", 0, 44)
for i in range(5):
    Y = 8 + 8 * i; nave("Minster_BayBroken" if i == 3 else "Minster_Bay", 6, Y, 0, -90); nave("Minster_BayBroken" if i == 1 else "Minster_Bay", -6, Y, 0, 90); nave("Minster_RoofBroken" if i == 3 else "Minster_Roof", 0, Y, 22)
    if i != 3: nave("Minster_Truss", 0, Y - 4, 22)
nave("Minster_Roof", 0, 3.9, 21.96); nave("Minster_Truss", 0, 43.4, 22)
for X in range(-10, 12, 4):
    for Y in range(-1, 46, 4): nave("Minster_Floor", X, Y + 1.2)
nave("Altar", 0, 35.4); nave("Growth_Minster", 0, 39.6); nave("Bell_Fallen", .4, 28.2, 0, 30)
for i in range(11):
    Y = 8.6 + i * 1.62
    for q in (-1, 1):
        k = R.random()
        if k < .78: nave("Pew", q * 3.05 + R.uniform(-.06, .06), Y, 0, 180 + R.uniform(-2, 2))
        elif k < .9: nave("Pew", q * 3.05, Y + .1, 0, 180 + q * R.uniform(14, 26))
for q, Y in ((-1, 12), (-1, 28), (1, 20), (1, 36), (-1, 36)): nave("Tomb", q * 9.5, Y, 0, 0, .9)
for n, X, Y, Z, a, s in (("Rubble", .4, 31.2, 0, 0, 1.5), ("Rubble", -3.6, 30.4, 0, 50, 1.2), ("Rubble", 3.8, 31.0, 0, 110, 1.3), ("Rubble", 8.0, 15, 0, 20, .9), ("Planks_Fallen", -2.2, 32.0, .02, 30, 1.2), ("Planks_Fallen", 3.0, 28.6, .02, 100, 1.2), ("Papers", -1.0, 11, .02, 0, 1), ("Suitcase_Open", -8.8, 22.4, .02, 30, 1), ("Crate", -9.8, 41.4, 0, 12, 1), ("Barrel", -8.6, 41.8, 0, 0, 1), ("Ichor_Tank", 9.8, 42.4, 0, 0, 1), ("Crate", 9.6, 17.0, 6, 20, .9), ("Chair_Fallen", -9.6, 24, 6, 40, 1), ("Papers", 8.6, 26, 6, 0, 1)): nave(n, X, Y, Z, a, s)
def stand(X, Y, w=70, Z=0): nave("Ichor_Stand", X, Y, Z); nlight(X, Y, Z + 1.75, WARM, w, .12, "Inside")
stand(-5.0, 5.6, 110); stand(5.0, 14.4, 60); stand(-5.2, 26.9, 80); stand(-5.2, 31.4, 110); stand(5.3, 32.0, 80); stand(-9.0, 18.6, 50); stand(9.6, 32.2, 50); stand(-9.8, 13.0, 50, 6); stand(9.6, 37, 50, 6)
nlight(-8.6, 2.2, 8.4, WARM, 34, .1, "Inside"); nlight(8.6, 2.2, 8.4, WARM, 34, .1, "Inside"); nlight(-7.2, .8, 2.6, WARM, 16, .1, "Inside")
[(nlight(x, .9, 21.6, WARM, 420, .12, "Inside"), nlight(x, 3.0, 13.6, WARM, 24, .1, "Inside")) for x in (-8.6, 8.6)]; nlight(0, 2.6, 16.6, WARM, 160, .3, "Inside")  # the belfries and the loft, so the high windows still glow from the street
nlight(0, 38.4, 5.0, RED, 420, 1.0, "Growth"); nlight(-1.8, 36.6, 1.4, RED, 60, .5, "Growth"); nlight(0, 42, 11, FIRE, 420, 2.0, "Window"); nlight(0, 3, 15, FIRE, 260, 2.0, "Window")
nlight(0, 32, 19, COLD, 3000, 1.6, "Moon")  # what little light there is falls through the broken bay
nlight(0, 18, 14, COLD, 900, 6, "Ambient")
# --- lamps in the close
def post(x, y, on=1): put("IchorLamp_Post" if on else "IchorLamp_PostDead", x, y); (light(x, y - .92, 2.8, WARM, 260, .09) if on else None)
post(52.6, 1.2); post(53.4, 14.8, 0); post(66.4, 12.4); post(67.2, -10.6, 0); post(53.0, -18.6); post(75, 24.6)
for y in (-.4, 10.4): put("Ichor_Stand", 82.6, y, 5); light(82.6, y, 6.8, WARM, 120, .12)
put("IchorLamp_Wall", 47.75, -14.6, 3.6, 90); light(48.5, -14.6, 3.7, WARM, 120, .09)
for n, x, y, a, s in (("Crate", 49.6, 20.6, 10, 1), ("Barrel", 49.4, 22.2, 0, 1), ("Crate", 53.6, -7.0, 30, 1), ("Rubble", 52, 24, 0, 1.2), ("Rubble", 70, -20, 40, 1.3), ("Wall_Broken", 67.6, 21.6, 20, 1), ("Wall_Broken", 51.6, -5.6, 80, 1), ("Minecart", 53.6, 8.6, 12, 1), ("Pram", 73, 16.4, 200, 1), ("Bed_Iron", 76.6, -13, 60, 1), ("Rubble", 77.6, 20, 0, .9), ("Tools_Dropped", 50.4, 2.8, 20, 1), ("Crate", 78, -22.4, 16, 1.1), ("Barrel", 76.4, -22.8, 0, 1)): put(n, x, y, -.07 if n == "Minecart" else .02 if n == "Tools_Dropped" else 0, a, s)
light(62, 2, 24, COLD, 3600, 7, "Ambient"); light(100, 26, 20, COLD, 900, 6, "Ambient"); light(104, -18, 20, COLD, 1500, 6, "Ambient"); light(76, 5, 18, WARM, 500, 2.5, "Ambient")
for y, w in ((-12, 60), (-1, 45), (14, 70), (23, 40)): light(60, y, -.4, RED, w, .5, "Growth")  # the cut glows faintly from below
put("IchorLamp_Post", 97, -13.4, 5); light(97, -14.32, 7.8, WARM, 230, .09); put("IchorLamp_PostDead", 117, -13.6, 5)
BLOCK = [((109, 30.9, 16), (58, 1, 40)), ((55, 30.9, 16), (17, 1, 40)), ((70, 37.4, 10), (14, 1, 24)), ((92, -26.9, 16), (92, 1, 40)), ((138.9, 2, 16), (1, 60, 40)), ((46.4, 20.5, 22), (1, 20, 28)), ((46.4, -16, 25), (1, 20, 34))]
def inside(x, y, z): return 43 < x < 138 and -26.4 < y < 36.6 and (y < 30.4 or 63.5 < x < 76.6)
CAMS = {"m_towers": ((63, 1, 9.75), (86, 5.4, 19), 17), "m_belfry": ((86.6, 13.4, 27.4), (40, 2, 8), 17), "m_loft": ((88.2, 1.2, 20.5), (76, 7.5, 19.3), 15), "m_close": ((48.4, -1.4, 1.75), (84, 6.5, 11), 20), "m_bridge": ((55.0, 21.5, 1.75), (61, -4, -1.2), 22), "m_nave": ((85.6, 5.6, 7.0), (130, 4.6, 12), 18), "m_altar": ((106, 7.4, 7.0), (130, 4.0, 13), 19), "m_gallery": ((101.6, 12.6, 13.75), (125, 2.5, 9.5), 17), "m_back": ((112, 1.6, 6.9), (84, 5.4, 15), 19), "m_aisle": ((90.4, 14.6, 6.9), (128, 15.6, 7.6), 20), "m_yard": ((88, -10.6, 6.8), (122, -21, 7.4), 21), "m_street": ((20, -.6, 1.7), (84, 4, 13), 30), "m_high": ((46.0, 6.4, 9.75), (84, 9, 11), 22)}
PLACES = {"the close": (52, -2, 0), "back alley passage": (45.5, -12, 0), "stone bridge": (60, 5, .1), "far quay": (68, -14, 0), "canal steps": (56.7, -8, -.55), "canal steps, last way out": (56.7, -22.6, -.55), "tenement": (70, 32, .14), "tenement, first floor": (74, 34, 4), "tenement, second floor": (74, 34, 8), "high bridge": (64, 9, 8), "cathedral terrace": (82, 2, 5), "graveyard": (100, -14, 5), "nave": (100, 5, 5.06), "altar": (122.5, 5, 5.6), "north aisle": (110, 15.6, 5.06), "south aisle": (110, -5.6, 5.06), "north gallery": (120, 15.4, 11.96), "south gallery": (100, -5.4, 11.96), "loft behind the rose window": (86.6, 5, 18.8), "north belfry": (85, 14.9, 25.76), "south belfry": (85, -4.9, 25.76)}
PLACES = {"Minster: " + k: v for k, v in PLACES.items()}
