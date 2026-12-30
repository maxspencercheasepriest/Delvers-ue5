"""The district above ground that supplies the delvers: Company Square, Station Road, the goods yard and Chandlers Lane. Its own map. Looking along +X: the gunsmith on the left,
the stairs down into The Delve in the middle, the market and statue beyond, and the Company Depot closing the far side."""
import random
P, L = [], []; R = random.Random(9)
WARM, FIRE, COLD = (1, .47, .17), (1, .38, .11), (.55, .66, .78)
SKY, FOG = (.050, .058, .068), (.040, .045, .051)  # daylight in the previews, colour of the haze
def put(n, x, y=0, z=0, yaw=0, s=1): P.append((n, x, y, z, yaw, s))
def light(x, y, z, c, w, r=.12, kind="Lamp"): L.append((x, y, z, c, w, r, kind))
def row(cells, x, y, yaw, dx, dy):
    """Terrace from a start point: each cell is (ground, first, second, extras)."""
    for i, c in enumerate(cells):
        X, Y = x + dx * i, y + dy * i
        for f, n in enumerate(c[:3]):
            put(n, X, Y, f * 4, yaw)
            if not n.endswith("_Clear") and n != "Wall_Plain": put("Blackout", X, Y, f * 4, yaw)
        put("Sill", X, Y, 0, yaw)
        put("StringCourse", X, Y, 4, yaw); put("Cornice", X, Y, 12, yaw); put("Roof_Dormer" if i % 3 == 1 else "Roof_Mansard", X, Y, 12.6, yaw)
def up(lit=.6): return R.choice(("Wall_SashLit", "Wall_SashLit", "Wall_ArchWindow") if R.random() < lit else ("Wall_SashDark", "Wall_ArchDark"))
def room(cx, y, yaw, w=12, tuck=0):
    """Inside of a ground-floor shop behind a front wall. Returns a placer: fit(name, along, depth, z, turn)."""
    s = 1 if yaw == 0 else -1
    def fit(n, a, d, z=.14, turn=0, k=1): put(n, cx + s * a, y + s * d, z, yaw + turn, k)
    for i in range(w // 4): a = -w / 2 + 2 + i * 4; fit("Int_Floor", a, 0); fit("Int_Floor", a, 0, 4); fit("Int_Back", a, 0, 0)
    fit("Int_Side", -w / 2 + 2 + tuck, 0, 0); fit("Int_Side", w / 2 + 1.9, 0, 0)
    fit.lamp = lambda a, d, p, on=1: (put("Ichor_Ceiling" if on else "Ichor_CeilingDead", cx + s * a, y + s * d, 3.7), light(cx + s * a, y + s * d, 2.78, WARM, p, .08, "Inside") if on else None)
    return fit
SHOP = [("Shopfront_Clear",), ("Shopdoor_Open_Clear",), ("Shopfront_Clear",)]
def cells(names): return [((n,) if isinstance(n, str) else n) + (up(), up()) for n in names]
# --- ground, with a hole for the stair
wet = {(-6, 2), (2, 2), (6, 6), (22, 2), (26, -10), (34, 6), (38, -6), (46, 2), (-2, -10), (30, 14), (18, 10)}
for x in range(-14, 60, 4):
    for y in range(-26, 28, 4):
        if x in (6, 10, 14) and y in (-6, -2): continue
        put("Ground_Puddle" if (x, y) in wet else "Ground_Cobble", x, y, 0, 90 * ((x // 4 * 3 + y) % 4))
[put("Water_Tile", x, y, -.012) for x, y in sorted(wet)]
# --- Crowther & Vale, and the shops round the square
G = ("Shopfront", "Shopdoor", "Shopfront", "Door_Recessed", "Shopfront", "Wall_SashLit")
row([("Door_Recessed", up(), up()), ("Wall_SashLit", up(), up())], -10, 8, 0, 4, 0)
row([("Shopfront_Clear", "Wall_SashLit", "Wall_SashDark"), ("Shopdoor_Open_Clear", "Wall_SashLit", "Wall_SashLit"), ("Shopfront_Clear", "Wall_SashLit", "Wall_SashLit")], -2, 8, 0, 4, 0)
row(cells(SHOP + ["Door_Recessed", "Shopfront"]), 6, -12, 180, -4, 0)
row([("Wall_Plain", up(), up()), ("Wall_SashLit", up(), up()), ("Door_Recessed", up(), up()), ("Wall_SashLit", up(), up())], 8.4, 10, 90, 0, 4); row([("Wall_SashLit", up(), up()), ("Shopfront", up(), up()), ("Shopdoor", up(), up())], 8.4, -14, 90, 0, -4)
row(cells(["Shopfront", "Shopdoor"] + SHOP + ["Door_Recessed", "Shopfront", "Wall_SashLit", "Shopdoor", "Shopfront"]), 10, 22, 0, 4, 0)
row(cells(["Shopfront", "Door_Recessed", "Shopfront", "Wall_SashLit", "Shopdoor"] + SHOP + ["Door_Recessed", "Shopfront", "Shopdoor", "Shopfront"]), 54, -22, 180, -4, 0)
row(cells(["Shopfront"]), -12, 6, 90, 0, -4); row(cells(["Shopfront", "Wall_SashLit"]), -12, -6, 90, 0, -4)
for x, y in ((9, 21), (28, 26), (44, 26), (20, -26), (40, -26), (-6, 12), (-8, -16)): put("Chimney", x, y, 13.6)
put("Sign_Crowther", 2, 7.62, 3.55); [put("Awning", x, 7.72, 2.95) for x in (-2, 6)]; put("Sign_Apothecary", 2, -11.8, 3.6, 180); put("Sign_Outfitter", 22, 21.8, 3.6); put("Sign_Assay", 30, -21.8, 3.6, 180); put("Awning", 6, -11.8, 3.2, 180); put("Awning", 26, 21.8, 3.2); put("Awning", 34, 21.8, 3.2); put("Awning", 38, -21.8, 3.2, 180); put("Sign_Hanging", 8.45, 12, 5.0, 90)
for z in (0, 4, 8): put("End_Pier", 8.4, 8, z); put("End_Pier", 8.0, -12, z, 180)  # where those houses meet the shops
# inside the gunsmith
for x in (-2, 2, 6): put("Int_Floor", x, 8, .14); put("Int_Floor", x, 8, 4); put("Int_Back", x, 8)
put("Int_Side", -2, 8); put("Int_Side", 9.6, 8)
put("Counter", 3.4, 12.2, .14); put("Gun_Wall", 3.4, 14.3, .14)
for c in (3.4,):  # rifles and volley guns on their pegs
    for i in range(8): n = "Gun_Volley" if (i + (c > 0)) % 3 == 0 else "Gun_Rifle"; put(n, c + (-1.42 if i % 2 else 1.08), 14.12, .14 + (.95, 1.45, 1.95, 2.35)[i // 2] + (.035 if "Rifle" in n else .06))
for n, x in (("Gun_Broomhandle", 1.9), ("Gun_Crank", 2.9), ("Gun_Broomhandle", 4.0), ("Gun_Crank", 4.9)): put("Gun_Stand", x + .02, 12.1, 1.18); put(n, x, 12.1, 1.18 + (.24 if "Crank" in n else .26))
for n, x, y, z, a, s in (("Workbench", -3.3, 10.4, .14, 90, 1), ("Crate", 6.7, 9.4, .14, 8, .9), ("Crate", 6.75, 10.5, .14, 30, .7), ("Barrel", 7.0, 13.4, .14, 0, 1), ("Table", -1.8, 12.2, .14, 0, 1)): put(n, x, y, z + (.03 if n == "Suitcase_Open" else 0), a, s)
for x, y, w in ((3.4, 11.2, 130), (-1.8, 10.8, 90)): put("Ichor_Ceiling", x, y, 3.7); light(x, y, 2.78, WARM, w, .08, "Inside")
light(3.4, 13.4, 2.2, WARM, 26, .3, "Inside")
# --- the stair down into The Delve
put("Delve_Stair", 4, -4); put("Delve_Portal", 16, -4, -5.6, -90); put("Delve_Collar", 16.9, -4, -5.6, -90); put("Delve_Plinth", 16.05, -4, -.1); put("Winch", 18.6, -4, 1.1, -90)
for y in (-7.5, -.5): put("Delve_Pier", 4.5, y, .2); put("Delve_Pier", 15.4, y, .2); [put("Railing", 6.0 + 2 * k, y, .24) for k in range(5)]
for y in (-8, 0): [put("Railing", 17.1 + 2 * k, y + (.1 if y < 0 else -.1), 1.2, 180 if y < 0 else 0) for k in range(3)]
put("Railing", 16.25, -5.2, 1.2, 90); put("Railing", 16.25, -2.8, 1.2, 90); put("Railing", 16.25, -7, 1.2, 90); put("Railing", 16.25, -1, 1.2, 90)
for i in range(6): put("Tunnel", 18.6 + 2.94 * i, -4, -5.6, 180 if i == 5 else 0, .84)
for x in (14, 18, 22, 26, 30, 34):
    for y in (-6, -2): put("Ground_Cobble", x, y, -5.6, 90 * ((x + y) // 4 % 4))
put("Wall_Stone", 34.2, -4, -5.7, -90, 1.4); put("Lift_Cage_Low", 32.2, -4, -5.6, -90)
for x, w in ((10.8, 120), (19.8, 150), (25.6, 110)): put("Ichor_Ceiling", x, -4, -.75 if x > 16 else -.1) if x > 16 else None; light(x, -4, -1.75 if x > 16 else -2.6, WARM, w, .1)
for y, a, d in ((-1.35, 0, -1), (-6.65, 180, 1)): put("IchorLamp_Wall", 15.95, y + d * -.35, -2.6, -90); light(15.2, y + d * -.35, -2.5, WARM, 90, .09)
light(32.2, -4, -3.2, WARM, 90, .1)
# --- the square
put("Statue_Plinth", 27, 7); put("Statue_Delver", 27, 7, 3.84)
for i, (n, x, y, a) in enumerate((("Tent", 17, 15, 20), ("Tent_Plain", 24, 16.5, -8), ("Tent", 37, 14, 10), ("Tent_Plain", 44, 11, -30), ("Tent", 27, -14, 180), ("Tent_Plain", 34, -13, 170), ("Tent", 43, -11, 200), ("Tent_Plain", 19, -16.5, 160))): put(n, x, y, .02, a); light(x, y, 2.0, WARM, 70 if i % 2 else 100, .1, "Inside"); put("Ichor_Portable", x + .9, y + .3, .02)
put("Stall_Provisions", -4.4, -9.6, .02, 180); light(-4.4, -9.0, 2.5, WARM, 120, .1, "Inside")
def post(x, y, on=1): put("IchorLamp_Post" if on else "IchorLamp_PostDead", x, y); (light(x, y, 3.62, WARM, 330, .1) if on else None)
for x, y in ((10.5, 5.2), (22, 2.2), (22, -10.4), (33, 1.5), (47, 6), (47, -6), (34, -18), (34, 18.6), (-9, -5)): post(x, y)
put("Mast_Rifles", 8.9, 6.9, 0, -90); put("Mast_Crest", 9.4, -11.2, 0, 90); put("Mast_Crest", 40, 4.0, 0, -90); put("Mast_Rifles", 40, -4.0, 0, 90)
for n, x, y, z, a, s in (("Crate", 9.6, 7.2, 0, 8, 1), ("Crate", -3.6, 7.0, 0, 4, .9), ("Crate", -4.6, 6.9, 0, 20, .8), ("Crate", -3.6, 7.0, .9, 40, .6), ("Barrel", -5.6, 7.1, 0, 0, 1), ("Crate", -7.4, -9.2, 0, 10, 1.1), ("Barrel", -8.4, -9.8, 0, 0, 1), ("Crate", -1.4, -10.2, 0, -6, 1), ("Barrel", -1.0, -9.2, 0, 0, 1), ("Crate", 20.4, 16.6, 0, 30, 1), ("Crate", 40.6, 15.6, 0, 12, 1), ("Barrel", 41.8, 15.4, 0, 0, 1), ("Crate", 30.4, -15.8, 0, 50, 1), ("Barrel", 38.0, -14.0, 0, 0, 1), ("Crate", 47.0, -12.2, 0, 25, 1.1), ("Coal_Bin", 11.6, 16.6, 0, 90, 1), ("Minecart", 13.4, 19.2, -.07, 84, 1), ("Crate", 24.6, -5.6, 0, 14, 1), ("Crate", 24.4, -4.4, 0, 40, .8), ("Barrel", 24.2, -2.8, 0, 0, 1)): put(n, x, y, z, a, s)
# --- the Company Depot
for i in range(4): put("Depot_Bay", 56, 8 + i * 4, 0, -90); put("Depot_Bay", 56, -8 - i * 4, 0, -90); put("Roof_Dormer" if i % 2 else "Roof_Mansard", 56.8, 8 + i * 4, 11.4, -90, 1); put("Roof_Dormer" if i % 2 else "Roof_Mansard", 56.8, -8 - i * 4, 11.4, -90, 1)
put("Depot_Centre", 54, 0, 0, -90); put("Clock_Tower", 58.4, 0, 14.6, -90)
for y in (12, 20, -12, -20): put("Chimney", 60.5, y, 13.4, 90, 1.3)
for y, n in ((10, "Banner_Supply"), (-10, "Banner_Depot")): put(n, 55.5, y, 9.9, -90)
for y in (-2.6, 2.6): put("IchorLamp_Wall", 53.1, y, 3.2, -90); light(52.3, y, 3.3, WARM, 160, .09)
put("Sky_Dome", 0, 4, 0)
light(20, 0, 26, COLD, 2600, 8, "Ambient")
# --- shops you can go into
f = room(2, -12, 180, tuck=.3)  # the apothecary
for a in (-4.2, -1.75, .7, 3.15): f("Shelf_Goods", a, 6.32)
f("Counter", 1.6, 4.3); f("Shelf_Goods", 5.6, 2.6, .14, -90); f("Shelf_Goods", -5.28, 3.4, .14, 90); f("Table", 3.9, 2.2, .14, 6); f("Chair", 3.9, 3.05, .14, 4); f("Bench", -3.8, 1.2, .14, 180); f("Scales", 2.6, 4.2, 1.21); f("Ichor_Portable", .3, 4.3, 1.18); f.lamp(1.6, 3.2, 130); f.lamp(-3.4, 3.2, 0, 0)
f = room(22, 22, 0)  # rope and lantern
f("Shelf_Rope", -4.2, 6.32); f("Shelf_Rope", -1.0, 6.32); f("Shelf_Goods", 1.9, 6.32); f("Shelf_Rope", 5.6, 3.2, .14, -90); f("Counter", 3.0, 4.4); f("Crate", -4.9, 1.7, .14, 8); f("Crate", -4.8, 1.8, 1.14, 30, .7); f("Barrel", -3.8, 1.3); f("Coal_Bin", -4.6, 4.4, .14, 0, .8); f("Suitcase_Open", 3.4, 4.35, 1.19, 8, .8); f.lamp(1.0, 3.0, 130); f.lamp(-3.6, 3.2, 70)
f = room(30, -22, 180)  # the assay office
f("Counter_Grille", 1.8, 4.0); f("Counter_Grille", -2.2, 4.0); f("Ichor_Case", -4.6, 1.5, .14, 90); f("Ichor_Case", 4.7, 1.6, .14, -90); f("Shelf_Goods", 1.4, 6.32); f("Shelf_Goods", 3.9, 6.32); f("Wardrobe", -3.6, 6.0); f("Workbench", -.4, 5.5, .14, 0); f("Scales", -.4, 5.4, 1.10); f("Bench", 2.6, 1.0, .14, 180); f.lamp(0, 2.6, 130); f.lamp(1.6, 5.3, 60)
light(30.4, -27.2, 1.5, (1, .14, .07), 9, .2, "Growth")
# --- Station Road, going west
row(cells(["Wall_SashLit", "Shopfront"] + SHOP + ["Door_Recessed", "Wall_SashLit", "Shopfront"]), -14, 4, 0, -4, 0); row(cells(["Shopdoor", "Shopfront", "Door_Recessed", "Wall_SashLit", "Shopfront", "Shopdoor", "Wall_SashLit", "Door_Recessed"]), -14, -4, 180, -4, 0)
for x in range(-42, -14, 4):
    for y in (-2, 2): put("Ground_Damaged" if (x, y) == (-30, -2) else "Ground_Cobble", x, y, 0, 90 * ((x // 4 + y) % 4))
f = room(-26, 4, 0)  # The Last Light
f("Bar", 1.6, 4.2); f("Table", -3.8, 1.9, .14, 10); f("Chair", -3.7, 2.85, .14, 6); f("Chair", -3.9, 1.0, .14, 186); f("Table", -3.6, 4.7, .14, 84); f("Chair", -2.7, 4.8, .14, -84); f("Chair", -4.6, 4.6, .14, 98); f("Table", 4.4, 1.7, .14, 0); f("Chair", 4.4, 2.6, .14, 3); f("Barrel", 5.2, 5.6); f("Barrel", 5.3, 4.7); f("Ichor_Portable", -3.3, 1.2, .14); f.lamp(1.4, 2.8, 130); f.lamp(-3.6, 3.3, 90)
put("Sign_LastLight", -26, 3.8, 3.6); put("Awning", -18, 3.8, 3.2); put("Sign_Hanging", -20.2, 3.95, 5.2)
for x in (-14, -34): put("Chimney", x, 7, 13.6); put("Chimney", x - 5, -7, 13.6)
# --- the goods yard
for x in range(-74, -42, 4):
    for y in range(-14, 38, 4): put("Ground_Puddle" if (x, y) in {(-54, 2), (-50, 26), (-62, -2), (-58, 30)} else "Ground_Damaged" if (x * 3 + y) % 28 == 0 else "Ground_Cobble", x, y, 0, 90 * ((x // 4 * 3 + y) % 4))
[put("Water_Tile", x, y, -.012) for x, y in ((-54, 2), (-50, 26), (-62, -2), (-58, 30))]
for y in (-12, -4, 28): put("Warehouse_Shut" if y < 0 else "Warehouse", -72, y, 0, 90)
for y in (4,): put("Warehouse", -72, y, 0, 90)
for y in (12, 20): put("Viaduct", -72, y, 0, 90); put("Arch_Gate", -72, y, 0, 90); put("Works_Wall", -75.2, y, 8, 90); light(-73.8, y, 2.4, FIRE, 40, .4, "Window")
row(cells(["Wall_Plain"]), -72, 34, 90, 0, 4)
for x in (-68, -60, -52): put("Warehouse" if x == -60 else "Warehouse_Shut", x, -16, 0, 180)
row(cells(["Wall_SashLit"]), -46, -16, 180, 4, 0); row(cells(["Wall_SashLit", "Door_Recessed", "Wall_Plain"]), -44, -14, -90, 0, 4); row(cells(["Wall_Plain", "Wall_SashLit", "Door_Recessed", "Wall_SashLit", "Shopfront", "Wall_Plain"]), -44, 6, -90, 0, 4); row(cells(["Wall_Plain"]), -44.06, 28, -90, 0, 4)
for y in (12, 20): [put("Rail_Wide", x, y) for x in range(-74, -48, 4)]; put("Buffer_Stop", -48.6, y, 0, -90)
put("Locomotive", -57.5, 12, .23); light(-53.0, 12, 3.2, WARM, 180, .1); light(-60.6, 12, 2.2, FIRE, 40, .25, "Fire")
put("Wagon_Crates", -66.4, 12, .23); put("Wagon_Ichor", -54, 20, .23); put("Wagon_Crates", -60, 20, .23, 180); put("Wagon_Ichor", -66, 20, .23)
for i in range(5): put("Dock", -69.7 + 4.6 * i, 13.7, 0, 0, 1.15)
put("Dock_Steps", -47.55, 16, 0, 90, 1.15); [put("Canopy_Island", x, 13.7, 1.15) for x in (-66, -58)]; [(put("Ichor_Ceiling", x, 16, 4.45), light(x, 16, 3.5, WARM, 130, .1)) for x in (-66, -58)]
put("Yard_Crane", -51.5, 5.4, 0, 122); put("Sign_Yard", -44.35, 8, 3.6, -90)
for x, y in ((-69.4, -12.4), (-64.4, -12.4), (-59.4, -12.4)): put("Tank_Large", x, y, 0, 0)
light(-64.4, -10.0, 3.0, WARM, 90, .2)
# --- Chandlers Lane, behind the square, and the way through beside the Depot
for x in range(-42, 58, 4):
    for y in (30, 34): put("Ground_Puddle" if (x, y) in {(-26, 30), (6, 34), (34, 30)} else "Ground_Damaged" if x in (-14, 22) and y == 30 else "Ground_Cobble", x, y, 0, 90 * ((x // 4 + y) % 4))
[put("Water_Tile", x, y, -.012) for x, y in ((-26, 30), (6, 34), (34, 30))]
for i, x in enumerate(range(52, -76, -8)): put("Warehouse" if i % 3 != 1 else "Warehouse_Shut", x, 36)
back = ("Wall_Plain", "Wall_SashBoarded", "Door_Recessed", "Wall_SashLit", "Wall_Plain", "Shopdoor_Boarded", "Wall_SashDark")
row([(back[i % 7], up(.35), up(.35)) for i in range(23)], 46, 30, 180, -4, 0); row(cells(["Shopfront", "Door_Recessed"]), 48, 24, 90, 0, 4); row(cells(["Wall_SashLit", "Door_Recessed", "Wall_Plain", "Wall_SashLit"]), 56, 24, -90, 0, 4)
put("Sign_Stores", 12, 35.9, 3.75); [put("Downpipe_Shoe", x, 30.05, 0, 180) or put("Downpipe", x, 30.05, 4, 180) or put("Downpipe_Hopper", x, 30.05, 8, 180) for x in (36, 8, -20)]
# --- the Depot's great hall
F = .45
for x in range(57, 77, 4):
    for y in (-8, -4, 0, 4): put("Hall_Floor", x, y, F); put("Hall_Ceiling", x, y, 9.4)
    put("Hall_WallWindow" if x % 8 == 1 else "Hall_Wall", x, 8, F); put("Hall_WallWindow" if x % 8 == 1 else "Hall_Wall", x, -8, F, 180)
for y in (-6, -2, 2, 6): put("Hall_WallWindow" if abs(y) == 2 else "Hall_Wall", 75, y, F, -90)
for y in (-7.6, 7.6): put("Hall_Wall", 56.85, y, F, 90)
for x in (59, 63, 67, 71): put("Hall_Truss", x, 0, 9.35, 90)
for x in (61, 69): put("Chandelier", x, 0, 9.2); light(x, 0, 5.3, WARM, 360, .5, "Inside")
put("Contract_Board", 65, 7.46, F); light(65, 5.6, 3.6, WARM, 80, .2, "Inside")
for x in (61, 65.1): put("Counter_Grille", x, -4.6, F, 180)
for x in (60, 62.5, 65, 67.5): put("Shelf_Goods", x, -7.5, F, 180)
put("Sign_Quartermaster", 63.05, -4.5, 3.6, 180); light(63, -6, 3.0, WARM, 90, .2, "Inside"); put("Map_Table", 69.4, .4, F, 90); light(69.4, .4, 2.9, WARM, 40, .2, "Inside")
for n, x, y, a in (("Bench", 60, 2.4, 0), ("Bench", 60, -.6, 180), ("Bench", 72.6, 6.9, 0), ("Crate", 73.6, -6.6, 10), ("Crate", 72.3, -6.8, 34), ("Barrel", 71.0, -6.9, 0)): put(n, x, y, F, a)
for y in (-4, 4): put("Banner_Depot", 74.4, y, 8.3, -90)
for n, x in (("Gun_Crank", 61.1), ("Gun_Broomhandle", 65.3)): put("Gun_Stand", x, -4.4, F + 1.12, 180); put(n, x, -4.4, F + 1.36, 180)
# --- lamps and clutter through the new streets
for x, y, on in ((-15.2, 2.6, 1), (-24, -2.7, 1), (-33.5, 2.6, 0), (-41, -2.7, 1), (-47, 26.4, 1), (-47.2, -8, 1), (-60, -6, 0), (-60, 27.6, 1), (-36, 31.2, 1), (-20, 34.8, 0), (-6, 31.2, 1), (12, 34.6, 1), (28, 31.2, 0), (42, 34.6, 1), (49.4, 27, 1)): post(x, y, on)
for x, y in ((-10, 35.75), (36, 35.75)): put("IchorLamp_Wall", x + 2.6, y, 3.6); light(x + 2.6, y - .78, 3.7, WARM, 150, .09)
R2 = random.Random(4); spots = [(-38.6, 2.9), (-16.6, -2.9), (-36, -2.9), (-46.6, 11), (-46.4, 24.4), (-69.5, 26), (-68, 33.6), (-54, 33.8), (-56, -13.6), (-49, -13.4), (-70, -2), (-69.6, 6), (-40, 34.4), (-29, 34.5), (-15, 31.6), (1, 34.4), (17, 31.6), (24, 34.5), (33, 34.5), (45, 31.5), (54.2, 34.4), (54.6, 26.5)]
for i, (x, y) in enumerate(spots):
    k = R2.random(); turn, size = R2.uniform(0, 90), R2.uniform(.85, 1.15); put("Crate", x, y, 0, turn, size)
    if k < .5: put("Crate", x + .05, y, size, R2.uniform(0, 90), .7)  # a crate is as tall as its size
    if k > .3: put("Barrel", x + (1.25 if x < 50 else -1.25), y + (.1 if y < 0 else -.1), 0, 40 * i)
for n, x, y, a in (("Minecart", -10, 32.6, 12), ("Coal_Bin", 20, 33.8, 4), ("Planks_Fallen", -24, 33.4, 20), ("Papers", -31, .6, 0), ("Tools_Dropped", -52, 8.4, 40), ("Wagon_Crates", 39, 32, 0)): put(n, x, y, -.07 if n == "Minecart" else .02, a)
light(-58, 2, 24, COLD, 2600, 8, "Ambient"); light(-20, 32, 22, COLD, 1300, 8, "Ambient"); light(30, 32, 22, COLD, 1300, 8, "Ambient"); light(-28, 0, 20, COLD, 900, 8, "Ambient")
import closed  # backs, ends and roofs for every house, so you never see behind a front
import kit, ornaments  # and what the fronts are dressed with
kit.vary(P); closed.windows(P, kit.K); P += closed.houses(P); kit.range_kit.lay(P, light, WARM); P += ornaments.dress(P, "surface"); kit.litter_kit.lay(P, "surface"); P += kit.damage_kit.scars("surface"); kit.lay_traces(P, "surface"); kit.lay_fittings(P, "surface")  # brick that has come away: Art/damage_kit.py
BLOCK = [((-73.2, 10, 10), (.6, 60, 40)), ((0, 37.2, 10), (156, .6, 40)), ((0, -30, 10), (156, .6, 40)), ((76, 0, 10), (.6, 76, 40))]
START = (-8, 2, 0, 0)  # x, y, z, yaw
def inside(x, y, z): return -72.8 < x < 75 and -29 < y < 36.4
CAMS = {"yard": ((-45.4, 1.6, 1.8), (-64, 12, 3.2), 20), "platform": ((-49.4, 16.6, 2.8), (-70, 15.4, 2.6), 20), "station_road": ((-15, .4, 1.75), (-44, 0, 3.4), 24), "lane": ((-40, 32, 1.75), (10, 33.6, 3.6), 24), "lane2": ((46, 33.4, 1.75), (5, 33, 4), 22), "hall": ((56.6, .6, 2.2), (75, -.6, 3.6), 18), "hall2": ((73.4, 5.6, 2.2), (60, -4, 2.4), 19), "pub": ((-30.6, 5.4, 1.75), (-22.6, 9.6, 1.4), 18), "rope": ((17.4, 23.2, 1.75), (25, 28, 1.4), 18), "apothecary": ((6.6, -13.3, 1.75), (-1.5, -18, 1.4), 18), "assay": ((34.4, -23.2, 1.75), (27, -27, 1.4), 18), "street": ((-7.5, .6, 1.85), (22, -1.2, 4.4), 21), "stairs": ((1.5, -4, 1.7), (16, -4, -1.2), 20), "square": ((13, 3.6, 1.75), (52, 1.0, 7.5), 20), "shop": ((-1.6, 9.2, 1.75), (4.4, 13.8, 1.35), 19), "guns": ((2.6, 10.6, 1.72), (3.0, 14.2, 1.5), 30), "market": ((14, -9, 1.75), (44, -13, 3), 20), "back": ((48, 3.5, 1.75), (4, -1, 4), 20), "tunnel": ((12.6, -4, -4.0), (32, -4, -3.8), 22), "gallery": ((-2.2, 18.2, 1.84), (-34, 18.8, 1.5), 24), "gallery_door": ((2.0, 9.4, 1.8), (-2.4, 14.6, 1.7), 20), "gallery_back": ((-14, 17.4, 1.84), (0, 19, 1.5), 22), "statue": ((25.0, 0.6, 1.7), (27.2, 7.0, 4.7), 24)}
PLACES = {"apothecary": (3.6, -14.6, .14), "outfitter": (21, 25, .14), "assay office": (30, -24.5, .14), "The Last Light": (-27.5, 7, .14), "Station Road": (-28, 0, 0), "goods yard": (-52, 0, 0), "platform": (-60, 16, 1.15), "Chandlers Lane": (-10, 30.8, 0), "lane, east end": (52, 32, 0), "Depot hall": (64, 0, .45), "behind the quartermaster": (62, -6, .45), "start": (-8, 2, 0), "gunsmith": (1, 11, .14), "behind the counter": (.6, 13.2, .14), "shooting gallery": (-2, 19, .14), "past the counter": (-10, 18, .14), "furthest target": (-33.5, 18, .14), "foot of the stairs": (14.6, -4, -5.6), "lift down": (32.2, -4, -5.4), "statue": (23, 8, 0), "market, left": (30, 14, 0), "market, right": (31, -18, 0), "Depot steps": (51.4, 0, 0), "winch deck": (21.4, -6, 1.1)}
