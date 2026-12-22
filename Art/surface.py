"""Company Square: the district above ground that supplies the delvers. Its own map. Looking along +X: the gunsmith on the left,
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
        for f, n in enumerate(c[:3]): put(n, X, Y, f * 4, yaw)
        put("StringCourse", X, Y, 4, yaw); put("Cornice", X, Y, 12, yaw); put("Roof_Dormer" if i % 3 == 1 else "Roof_Mansard", X, Y, 12.6, yaw)
def up(lit=.6): return R.choice(("Wall_SashLit", "Wall_SashLit", "Wall_ArchWindow") if R.random() < lit else ("Wall_SashDark", "Wall_ArchDark"))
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
row([("Shopfront", up(), up()), ("Shopdoor", up(), up()), ("Shopfront", up(), up()), ("Door_Recessed", up(), up()), ("Shopfront", up(), up())], 6, -12, 180, -4, 0)
row([("Wall_Plain", up(), up()), ("Wall_SashLit", up(), up()), ("Door_Recessed", up(), up()), ("Wall_SashLit", up(), up())], 8.4, 10, 90, 0, 4); row([("Wall_SashLit", up(), up()), ("Shopfront", up(), up()), ("Shopdoor", up(), up())], 8.4, -14, 90, 0, -4)
row([(G[i % 6], up(), up()) for i in range(12)], 10, 22, 0, 4, 0); row([(G[(i + 2) % 6], up(), up()) for i in range(12)], 54, -22, 180, -4, 0)
row([("Door_Recessed" if i == 2 else "Wall_SashLit" if i % 2 else "Shopfront", up(), up()) for i in range(5)], -12, 6, 90, 0, -4)
for x, y in ((9, 21), (28, 26), (44, 26), (20, -26), (40, -26), (-6, 12), (-8, -16)): put("Chimney", x, y, 13.6)
put("Sign_Crowther", 2, 7.62, 3.55); [put("Awning", x, 7.72, 2.95) for x in (-2, 6)]; put("Sign_Apothecary", -2, -11.8, 3.6, 180); put("Sign_Outfitter", 22, 21.8, 3.6); put("Sign_Assay", 30, -21.8, 3.6, 180); put("Awning", 6, -11.8, 3.2, 180); put("Awning", 18, 21.8, 3.2); put("Awning", 34, 21.8, 3.2); put("Awning", 38, -21.8, 3.2, 180); put("Sign_Hanging", 8.45, 12, 5.0, 90)
# inside the gunsmith
for x in (-2, 2, 6): put("Int_Floor", x, 8, .14); put("Int_Floor", x, 8, 4); put("Int_Back", x, 8)
put("Int_Side", -2, 8); put("Int_Side", 9.9, 8)
put("Counter", 3.4, 12.2, .14); put("Gun_Wall", 3.4, 14.3, .14); put("Gun_Wall", -1.6, 14.3, .14)
for c in (3.4, -1.6):  # rifles and volley guns on their pegs
    for i in range(8): n = "Gun_Volley" if (i + (c > 0)) % 3 == 0 else "Gun_Rifle"; put(n, c + (-1.42 if i % 2 else 1.08), 14.12, .14 + (.95, 1.45, 1.95, 2.35)[i // 2] + (.035 if "Rifle" in n else .06))
for n, x in (("Gun_Broomhandle", 1.9), ("Gun_Crank", 2.9), ("Gun_Broomhandle", 4.0), ("Gun_Crank", 4.9)): put("Gun_Stand", x + .02, 12.1, 1.18); put(n, x, 12.1, 1.18 + (.24 if "Crank" in n else .26))
for n, x, y, z, a, s in (("Workbench", -3.3, 10.4, .14, 90, 1), ("Crate", 7.0, 9.4, .14, 8, .9), ("Crate", 7.1, 10.5, .14, 30, .7), ("Barrel", 7.2, 13.4, .14, 0, 1), ("Table", -1.8, 12.2, .14, 0, 1)): put(n, x, y, z + (.03 if n == "Suitcase_Open" else 0), a, s)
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
put("Statue_Plinth", 27, 7); put("Statue_Delver", 27, 7, 3.88)
for i, (n, x, y, a) in enumerate((("Tent", 17, 15, 20), ("Tent_Plain", 24, 16.5, -8), ("Tent", 37, 14, 10), ("Tent_Plain", 44, 11, -30), ("Tent", 27, -14, 180), ("Tent_Plain", 34, -13, 170), ("Tent", 43, -11, 200), ("Tent_Plain", 19, -16.5, 160))): put(n, x, y, .05, a); light(x, y, 2.0, WARM, 70 if i % 2 else 100, .1, "Inside"); put("Ichor_Portable", x + .9, y + .3, .05)
put("Stall_Provisions", -4.4, -9.6, .05, 180); light(-4.4, -9.0, 2.5, WARM, 120, .1, "Inside")
def post(x, y, on=1): put("IchorLamp_Post" if on else "IchorLamp_PostDead", x, y); (light(x, y, 3.62, WARM, 330, .1) if on else None)
for x, y in ((10.5, 5.2), (22, 2.2), (22, -10.4), (33, 1.5), (47, 6), (47, -6), (34, -18), (34, 18.6), (-9, -5)): post(x, y)
put("Mast_Rifles", 8.9, 6.9, 0, -90); put("Mast_Crest", 9.4, -11.2, 0, 90); put("Mast_Crest", 40, 4.0, 0, -90); put("Mast_Rifles", 40, -4.0, 0, 90)
for n, x, y, z, a, s in (("Crate", 9.6, 7.2, 0, 8, 1), ("Crate", -3.6, 7.0, .1, 4, .9), ("Crate", -4.6, 6.9, .1, 20, .8), ("Crate", -4.0, 6.9, 1.0, 40, .6), ("Barrel", -5.6, 7.1, .1, 0, 1), ("Crate", -7.4, -9.2, 0, 10, 1.1), ("Barrel", -8.4, -9.8, 0, 0, 1), ("Crate", -1.4, -10.2, 0, -6, 1), ("Barrel", -1.0, -9.2, 0, 0, 1), ("Crate", 20.4, 16.6, 0, 30, 1), ("Crate", 40.6, 15.6, 0, 12, 1), ("Barrel", 41.8, 15.4, 0, 0, 1), ("Crate", 30.4, -15.8, 0, 50, 1), ("Barrel", 38.0, -14.0, 0, 0, 1), ("Crate", 47.0, -12.2, 0, 25, 1.1), ("Coal_Bin", 11.6, 16.6, 0, 90, 1), ("Minecart", 13.4, 19.2, .02, 84, 1), ("Crate", 24.6, -5.6, 0, 14, 1), ("Crate", 24.4, -4.4, 0, 40, .8), ("Barrel", 24.2, -2.8, 0, 0, 1)): put(n, x, y, z, a, s)
# --- the Company Depot
for i in range(4): put("Depot_Bay", 56, 8 + i * 4, 0, -90); put("Depot_Bay", 56, -8 - i * 4, 0, -90); put("Roof_Dormer" if i % 2 else "Roof_Mansard", 56.8, 8 + i * 4, 11.4, -90, 1); put("Roof_Dormer" if i % 2 else "Roof_Mansard", 56.8, -8 - i * 4, 11.4, -90, 1)
put("Depot_Centre", 54, 0, 0, -90); put("Clock_Tower", 58.4, 0, 14.6, -90)
for y in (12, 20, -12, -20): put("Chimney", 60.5, y, 13.4, 90, 1.3)
for y, n in ((10, "Banner_Supply"), (-10, "Banner_Depot")): put(n, 55.5, y, 9.9, -90)
for y in (-2.6, 2.6): put("IchorLamp_Wall", 53.1, y, 3.2, -90); light(52.3, y, 3.3, WARM, 160, .09)
put("Sky_Dome", 24, 0, 0)
light(20, 0, 26, COLD, 2600, 8, "Ambient")
BLOCK = [((-12.3, 0, 10), (.6, 60, 30)), ((8, 22.4, 10), (110, .6, 30)), ((8, -22.4, 10), (110, .6, 30)), ((55.8, 0, 10), (.6, 60, 30))]
START = (-8, 2, 0, 0)  # x, y, z, yaw
SQ = (-12, 56, -22.2, 22.2)
def inside(x, y, z): return SQ[0] < x < SQ[1] and SQ[2] < y < SQ[3]
CAMS = {"street": ((-7.5, .6, 1.85), (22, -1.2, 4.4), 21), "stairs": ((1.5, -4, 1.7), (16, -4, -1.2), 20), "square": ((13, 3.6, 1.75), (52, 1.0, 7.5), 20), "shop": ((-1.6, 9.2, 1.75), (4.4, 13.8, 1.35), 19), "guns": ((2.6, 10.6, 1.72), (3.0, 14.2, 1.5), 30), "market": ((14, -9, 1.75), (44, -13, 3), 20), "back": ((48, 3.5, 1.75), (4, -1, 4), 20), "tunnel": ((12.6, -4, -4.0), (32, -4, -3.8), 22), "statue": ((25.0, 0.6, 1.7), (27.2, 7.0, 4.7), 24)}
PLACES = {"start": (-8, 2, 0), "gunsmith": (1, 11, .14), "behind the counter": (.6, 13.2, .14), "foot of the stairs": (14.6, -4, -5.6), "lift down": (32.2, -4, -5.4), "statue": (23, 8, 0), "market, left": (30, 14, 0), "market, right": (31, -18, 0), "Depot steps": (51.4, 0, 0), "winch deck": (21.4, -6, 1.1)}
