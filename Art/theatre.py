"""The Theatre, the ninth district of the ring: the Palace of Varieties, a music hall that never stopped burning its lamps, with something on the stage and its cords all over the circle.
The brightest place on the ring outside and in, which is no kindness: you can be seen from every seat. It is in a cave on the core's side of the line.
Laid out in its own axes: x along the line, y away from it, z up from the street. lantern_row.py adds it to the map."""
import math, random
import gaol as GO
from theatre_kit import FRONT, HALL, STAGE, BACK, END, UP, STEP, LOW, DROP, PIT, DEEP, FLY, LEDGE, rake
WARM, FIRE, RED, COLD, AMBER = (1, .47, .17), (1, .38, .11), (1, .09, .05), (.42, .58, .72), (1, .50, .16)
P, L = [], []; R = random.Random(71); BED = GO.BED

# ---------------------------------------------------------------- the line, on from the Gaol
TURN, DOOR, N = 1.5, 6, 9
TRACK, at, head = [], [*GO.at], math.degrees(math.atan2(GO.at[1] - GO.TRACK[-1][1], GO.at[0] - GO.TRACK[-1][0]))
for i in range(N):
    t = math.radians(head - TURN * (i + .5)); TRACK.append((at[0] + 4 * math.cos(t), at[1] + 4 * math.sin(t), math.degrees(t))); at = [at[0] + 8 * math.cos(t), at[1] + 8 * math.sin(t)]
def on_line(k, v=0., du=0.): x, y, h = TRACK[k]; t = math.radians(h); return x + du * math.cos(t) - v * math.sin(t), y + du * math.sin(t) + v * math.cos(t), h
def tput(n, k, v=0., du=0., z=BED, yaw=0., s=1): x, y, h = on_line(k, v, du); P.append((n, x, y, z, h + yaw, s))
def tlight(k, v, du, z, c, w, r=.1, kind="Lamp"): x, y, _ = on_line(k, v, du); L.append((x, y, BED + z, c, w, r, kind))
for k in range(N): tput("St_TunnelDoor" if k == DOOR else "St_Tunnel", k)
tput("St_TunnelEnd", N - 1, 0, 3.4, yaw=-90); tput("Rubble", N - 1, 1.4, 1.6, s=1.8, yaw=30); tput("Rubble", N - 1, -1.6, 2.2, s=1.5); tput("Growth_Root", N - 1, 0, 3.0, yaw=-90, s=1.2); tlight(N - 1, 0, -.4, 1.7, RED, 70, .5, "Growth")
for k, on in ((1, 1), (3, 0), (5, 1), (7, 0)): tput("IchorLamp_Wall" if on else "IchorLamp_WallDead", k, 3.72, 2., BED + 2.3); (tlight(k, 2.95, 2., 2.4, WARM, 220) if on else None)
tput("St_CarriageDead", 3, 2.15, 1.0); tput("Th_Basket", 5, -2.3, 1, yaw=80); tput("Th_Litter_B", 5, -.6, 2.4); tput("Th_Litter_A", 6, 0, 0); tput("St_Litter_A", 1, .6, 2); tput("In_Body", 7, -1.8, 1, yaw=70)
for k in (0, 3, 6): tput("Fx_Mist", k, 0, 0, BED, k * 47 % 180, .75)
tput("St_Ballast", 2, 0, 0, BED + .01)

# ---------------------------------------------------------------- the district's own axes
X0, Y0, HH = TRACK[DOOR]; T = math.radians(HH - 90); C, S = math.cos(T), math.sin(T); GAP = 10.
def world(x, y): a, b = y + GAP, -x; return X0 + a * C - b * S, Y0 + a * S + b * C
def local(x, y): x, y = x - X0, y - Y0; return x * S - y * C, x * C + y * S - GAP
def put(n, x=0., y=0., z=0., yaw=0., s=1):
    """yaw 0 looks back at the railway."""
    P.append((n, *world(x, y), BED + z, yaw + HH + 180, s))
def light(x, y, z, c, w, r=.12, kind="Lamp"): L.append((*world(x, y), BED + z, c, w, r, kind))
def post(x, y, on=1, w=240):
    put("IchorLamp_Post" if on else "IchorLamp_PostDead", x, y)
    if on: light(x, y - .5, 3.3, WARM, w, .1)
def lamp(x, y, z, yaw=0, on=1, w=200, kind="Lamp"):
    put("IchorLamp_Wall" if on else "IchorLamp_WallDead", x, y, z, yaw); t = math.radians(yaw)
    if on: light(x + .8 * math.sin(t), y - .8 * math.cos(t), z + .1, WARM, w, .09, kind)
def hang(x, y, z, w): put("Ichor_Ceiling" if w else "Ichor_CeilingDead", x, y, z); (light(x, y, z - .92, WARM, w, .08, "Inside") if w else None)
for n in ("Th_Ground", "Th_Cave", "Th_Front", "Th_House", "Th_Stage", "Th_Stalls", "Th_Circle", "Th_Growth_House", "Fx_TheatreHaze"): put(n)
put("Th_Way", 0, 4.8 - GAP); light(0, 7.4 - GAP, 1.9, WARM, 60, .1)

# ---------------------------------------------------------------- the street outside
for x in (-3.4, 3.4): light(x, FRONT - 1.2, 3.2, WARM, 210, .3)          # under the canopy
light(-3, FRONT - 2.2, 8.6, WARM, 330, .5); light(3, FRONT - 2.2, 8.6, WARM, 330, .5)                                 # the name
for x, yaw in ((-6.7, 0), (6.7, 0)): put("Th_Bill", x, FRONT, .1, yaw)
for x, y, on in ((-9.6, 6.4, 1), (10.4, 6.0, 0), (-17.4, 27, 1), (17.4, 21, 1), (-17.2, 49, 0), (17.6, 43, 1), (16.6, 62, 0)): post(x, y, on)
put("In_Ambulance", 14.8, 9.4, 0, 80); put("Stall_Provisions", -15.6, 9.2, 0, 30); light(-15.4, 8.0, 2.2, WARM, 80, .1); put("Bench", -5.8, 9.4, 0, 0); put("Pram", 6.6, 8.2, 0, 40); put("St_Luggage_C", 4.6, 5.6, 0, 20); put("Suitcase_Open", -3.4, 7.4, 0, 60); put("In_Body", 8.8, 11.4, 0, 20); put("Barrel", -13.2, 13.4); put("Crate", -13.6, 14.6, 0, 8)
row = ("Te_House_Shut", "Te_House_Tall", "Te_House_Lit", "Te_House_ShutB", "Te_House_TallLit", "Te_House_Shut")
for i, n in enumerate(row): put(n, -23.6, 19.4 + 5.32 * i, 0, 90)
for i, n in enumerate(row[3:5] + row[:3]): put(n, 23.6, 22.0 + 5.32 * i, 0, -90)
for x, y, w in ((-22.4, 30.2, 120), (22.4, 27.4, 120)): light(x, y, 2.4, WARM, w, .1)
put("Coal_Bin", -13.4, 31, 0, -90); put("Barrel", 13.6, 34); put("Barrel", 14.4, 34.6); put("Crate", 13.7, 38.4, 0, 6); put("Do_Sacks", -14.0, 42.0, 0, 80); put("Wagon_Crates", 16.2, 53.4, 0, 90); put("Th_Flat_A", 13.6, 58.6, 0, 90); put("Th_Flat_B", -14.4, 55.0, 0, -96); put("Tent_Plain", -22, 60.4, 0, 60); light(-22, 60.4, 1.7, FIRE, 40, .2)
put("Th_Basket", 11.4, 68.0, 0, 200); put("Coal_Bin", 4.6, 67.0, 0, 180); put("Barrel", 6.6, 66.9); put("Crate", -4.6, 67.4, 0, 12); put("Do_Chest", -7.0, 67.2, 0, 180); lamp(6.9, END, 2.5, 180, 1, 190)
for n, x, y, a, s in (("Growth_Root", -24, 70, 140, 1.7), ("Growth_Root_D", 34, 60, -100, 1.6), ("Growth_Root_C", -38, 38, 80, 1.5), ("Growth_Root_B", 26, 72, -140, 1.5), ("Growth_Root", 36, 24, -60, 1.3), ("Rubble", -30, 57, 0, 1.8), ("Rubble", 28, 54, 40, 1.7), ("Rubble", -27, 11, 0, 1.6), ("Rubble", 29, 13, 60, 1.6)): put(n, x, y, 0, a, s)
light(-22.6, 68.4, 1.8, RED, 110, .5, "Growth"); light(32, 58.8, 1.8, RED, 90, .5, "Growth"); light(24.6, 70.4, 1.8, RED, 90, .5, "Growth"); put("St_Growth", 2, 80, -1, 20, .8); light(1, 76.6, 5, (1, .34, .13), 240, .6, "Growth")

# ---------------------------------------------------------------- the foyers
put("Th_Office", 0, 20.3, .03); light(0, 20.9, 2.2, WARM, 40, .08, "Inside"); hang(-6, 18, 3.8, 130); hang(6, 18, 3.8, 0); hang(0, 17, 3.8, 110)
for x in (-1.75, 1.75): put("Ga_Urn", x, 21.4, .03, 0, .8)
put("Bench", -8.4, 21.6, .03, 0); put("St_Luggage_A", 8.6, 21.0, .03, 10); put("Chair_Fallen", 6.8, 16.2, .03, 40); put("Th_Bill", 7.6, HALL - .2, .05); put("Th_Bill", -7.0, HALL - .2, .05)
put("Bar", 0, 20.4, UP + .01, 0); hang(-4, 18, 10.6, 160); hang(4, 18, 10.6, 160)
for x, y, a in ((-6.6, 16.8, 12), (6.4, 17.0, 40), (1.8, 16.0, 75)): put("Table", x, y, UP + .01, a, .8); put("Chair", x + 1.2, y + .3, UP + .01, a + 90); 
put("Chair_Fallen", -4.6, 17.8, UP + .01, 200); put("In_Body", 3.6, 18.4, UP + .01, 60); put("Papers", -1.8, 17.4, UP + .015)

# ---------------------------------------------------------------- the house
put("Th_Chandelier", 0, 33, 11.6); hang(-5.5, 26, 11.5, 170); hang(5.5, 26, 11.5, 170); light(0, 33, 7.4, WARM, 900, .9, "Inside")
for q in (-1, 1):
    for y, on in ((25.4, 1), (31.4, q > 0), (38.4, q < 0)): lamp(q * 12.0, y, rake(y) + 2.1, 90 if q < 0 else -90, on, 70, "Inside")
    for y, on in ((34.6, q > 0), (41.2, 1)): lamp(q * 12.0, y, LOW + 2.1, 90 if q < 0 else -90, on, 60, "Inside")
    for y in (32.1, 35.0, 38.2, 41.4): put("Chair" if (y > 34) == (q > 0) else "Chair_Fallen", q * 10.15, y, LOW + .01, q * 60 + y * 31 % 50)
put("Do_Chest", 10.2, 40.9, LOW + .01, 180, .8); put("In_Body", -10.1, 37.6, LOW + .01, 85); put("Suitcase_Open", -10.2, 32.3, LOW + .01, 30); put("St_Luggage_B", -10.8, 23.2, 0.01, 80); put("Pram", 10.6, 23.4, .01, 200); put("In_Body", 9.8, 34.6, rake(34.6), 10)
for x, y, a in ((-4.4, 39.4, 20), (3.2, 39.0, 200)): put("Chair_Fallen", x, y, DROP, a)
for x, y, z in ((-3, 40.2, DROP + .005), (4, 39.6, DROP + .005), (0, 38.4, DROP + .005), (0, 23.2, .01), (-10.4, 24, .01), (10.4, 40.2, DROP + .005)): put("Th_Litter_A", x, y, z, x * 40 % 180, .7)
put("Th_Lime", 0, 29.95, LOW + .01, 180); light(0, 31.6, LOW + 1.6, WARM, 120, .1, "Inside"); put("Th_Litter_B", -5, 30.0, LOW + .01, 0, .35)
# the band
put("Th_Piano", 3.6, 43.2, DEEP + .01, 0); put("Chair", 3.6, 42.3, DEEP + .01, 180); put("Th_Bass", -2.6, 42.0, DEEP + .01, 8)
for i, x in enumerate((-6.2, -.8, 1.4)): put("Th_Stand", x, 43.3, DEEP + .01, 180 + i * 23); put("Chair" if i % 2 else "Chair_Fallen", x + .3, 42.3, DEEP + .01, i * 70)
light(-3.6, 42.8, DEEP + 1.9, WARM, 60, .1, "Inside"); light(5.6, 42.8, DEEP + 1.9, WARM, 40, .1, "Inside")

# ---------------------------------------------------------------- the stage, over it and under it
put("Th_Curtain", 0, STAGE + .62); put("Th_Growth_Stage", 0, 50.2); light(0, 47.6, 2.4, RED, 260, .8, "Growth"); light(0, STAGE + .1, .5, WARM, 240, .4, "Inside"); light(-4.6, STAGE + .1, .5, WARM, 130, .3, "Inside"); light(4.6, STAGE + .1, .5, WARM, 130, .3, "Inside")
for n, x, y, a in (("Th_Flat_A", -5.2, 54.2, 0), ("Th_Flat_B", -2.1, 54.4, 0), ("Th_Flat_A", 1.0, 54.2, 0), ("Th_Flat_B", -8.4, 49.6, 24), ("Th_Flat_A", 7.9, 48.6, -24)): put(n, x, y, .005, a)
put("Th_Moon", 3.9, 51.2, 2.2, 8); put("Th_Basket", -11.2, 52.4, .005, 90); put("Th_Clothes", -11.4, 55.6, .005, 90); put("Do_Rope", 9.6, 47.2, .005); put("Do_Chest", 8.4, 57.4, .005, 0); put("Crate", -11.2, 50.4, .005, 6); put("Chair", -10.2, 47.4, .005, 70)
lamp(-11.98, 48.6, 2.3, 90, 1, 90, "Inside"); lamp(3.6, 58.0, 2.4, 0, 1, 90, "Inside")
put("Th_Lime", -10.75, 47.2, FLY + .01, 106, .9); light(-9.6, 47.5, FLY + 1.3, WARM, 200, .12, "Inside"); put("Do_Rope", 10.1, 56.9, FLY + .01, 0, .8); put("Do_Sacks", -11.4, 53.0, FLY + .01, 90, .7); put("Do_Chest", 11.3, 57.45, FLY + .01, 0, .8); hang(-4, 57.2, 9.4, 90); put("In_Body", 9.9, 49.4, FLY + .01, 90)
for x, y, w in ((-3, 50, 90), (3, 56.4, 60)): light(x, y, -1.0, WARM, w, .1, "Inside")
put("Th_Basket", -5.6, 57.2, DEEP + .01, 0); put("Th_Basket", 5.6, 48.2, DEEP + .01, -90); put("Do_Chest", -6.4, 53.6, DEEP + .01, 90); put("Th_Flat_A", 2.2, 57.3, DEEP + .01, 0, .62); put("Th_Clothes", -6.4, 49.4, DEEP + .01, 90); put("Barrel", 6.2, 45.6, DEEP + .01); put("Workbench", 1.4, 46.0, DEEP + .01, 180, .9); put("Go_Cage", -2.4, 55.6, DEEP + .01, 20, .7)
for x, y in ((3.0, 50), (-2.4, 52.4)): put("Th_Litter_B", x, y, DEEP + .012, 40, .8)

# ---------------------------------------------------------------- the dressing rooms
for x, a in ((-10.9, 90), (-4.9, 90), (4.9, -90)): put("Th_Dresser", x - .5 if x < 0 else x + .5, 62.6, .03, 90 if x < 0 else -90); light(x, 62.6, 1.6, WARM, 70, .2, "Inside"); put("Chair", x + (.55 if x < 0 else -.55), 62.4, .03, a + 20)
put("Th_Clothes", -7.4, 64.9, .03); put("Th_Clothes", -1.6, 61.6, .03, 90); put("Th_Clothes", 1.3, 63.4, .03, 90); put("Th_Basket", -8.0, 61.2, .03, 180); put("Wardrobe", 3.6, 64.9, .03, 0); put("In_Body", -3.0, 63.6, .03, 40); put("Suitcase_Open", 2.6, 61.6, .03, 20); put("Papers", -8.6, 63, .034); put("Th_Bill", -6.1, 60.1, .04)
hang(-4, 59.3, 3.36, 90); hang(9, 63, 3.36, 90); put("Go_Keys", 11.98, 62, 1.7, -90); put("Chair", 11.2, 63.4, .03, -70); put("Bench", 6.7, 63.2, .03, 90)

# ---------------------------------------------------------------- what lies about, fog, light
def strew(names, xa, xb, ya, yb, n, z, apart=3.2, clear=()):
    """n flat pieces over a rectangle, never two on top of each other."""
    got = []
    for _ in range(n * 30):
        a, b = R.uniform(xa, xb), R.uniform(ya, yb)
        if len(got) < n and all(math.dist((a, b), q) > apart for q in got) and all(math.dist((a, b), q[:2]) > q[2] for q in clear): got.append((a, b)); put(names[len(got) % len(names)], a, b, z + .004, R.uniform(0, 360))
mine = ("Th_Litter_A", "Th_Litter_B", "Papers"); strew(mine, -20, 20, 2, 11.4, 17, 0); strew(mine, -21, -14.4, 16, 60, 13, 0); strew(mine, 14.4, 21, 16, 60, 13, 0); strew(mine, -20, 20, 68, 74, 8, 0); strew(mine, -9, 9, 15.8, 19, 5, .024, 2.6); strew(mine, -8, 8, 15.6, 19, 5, UP, 2.6); strew(("Th_Litter_B", "Papers"), -9, 9, 45.8, 47.4, 4, 0, 3)
for x, y, z in ((0, 4, 0), (-18, 8, 0), (18, 8, 0), (-18, 30, 0), (18, 30, 0), (-18, 52, 0), (18, 54, 0), (0, 72, 0), (-22, 68, 0), (22, 66, 0), (0, 47.6, 0), (-3, 40, DROP), (0, 51, DEEP)): put("Fx_Mist", x, y, z, (x * 47 + y * 13) % 180)
for x, y in ((-12.8, 24), (20, 47)): put("Fx_Steam", x, y, 0, x * 53 % 180)
for x, y, z in ((-34, 44, 5), (34, 40, 4), (6, 62, 6.2)): put("Fx_Plume", x, y, z, x * 37 % 90)
put("Fx_Ash", -14, 14, 0); put("Fx_Ash", 16, 46, 0); put("Fx_Ash", 0, 33, 0)
light(0, 8, 21, COLD, 3000, 5, "Cave"); light(-27, 38, 24, (1, .34, .16), 2100, 5, "Cave"); light(27, 44, 24, (1, .32, .15), 2000, 5, "Cave"); light(0, 73, 21, COLD, 2400, 5, "Cave")
light(0, 6, 9, COLD, 1500, 6, "Ambient"); light(-18, 34, 9, COLD, 1300, 6, "Ambient"); light(18, 36, 9, COLD, 1300, 6, "Ambient"); light(0, 72, 8, COLD, 1200, 6, "Ambient")

def cam(a, b, lens): return ((*world(a[0], a[1]), BED + a[2]), (*world(b[0], b[1]), BED + b[2]), lens)
CAMS = {"p_front": cam((-6.4, -.4, 1.7), (.4, 14, 5.6), 15), "p_foyer": cam((-9.6, 15, 1.7), (3, 21, 1.6), 14), "p_circle": cam((-1.4, 23.2, UP + 1.75), (.4, 45, 2.6), 16), "p_stalls": cam((.2, 25.0, 1.5), (0, 46, 2.6), 16), "p_stage": cam((-4.4, 46.4, 1.7), (2, 30, 4.4), 14), "p_star": cam((4.6, 39.2, .4), (-1, 50, 3.0), 17), "p_fly": cam((9.8, 56.8, FLY + 1.7), (-3, 47, 1), 14), "p_under": cam((6.0, 46.6, DEEP + 1.7), (-3, 54, DEEP + 1), 14),
        "p_dress": cam((-6.6, 61.0, 1.7), (-11.4, 63.2, 1.1), 15), "p_side": cam((-14.6, 14, 1.7), (-19, 44, 4), 15), "p_back": cam((14, 73, 1.7), (2, 65, 4), 15), "p_box": cam((11.3, 41.8, LOW + 1.7), (-2, 40, .4), 14), "p_line": cam((*[on_line(2)[0], on_line(2)[1]], 0), (0, 0, 0), 15), "p_bar": cam((9.6, 15, UP + 1.7), (-3, 21, UP + 1), 14), "p_pit": cam((7.6, 43.2, DEEP + 2.0), (-5, 42.6, DEEP + .8), 14)}
CAMS["p_line"] = ((*on_line(1)[:2], BED + 1.7), (*on_line(6)[:2], BED + 1.6), 18)
PLACES = {"way in": (0, 3, 0), "street": (0, 9, 0), "foyer": (-3, 18, .03), "circle foyer": (0, 17.4, UP), "bar, behind": (0, 21.2, UP), "stalls": (0, 30, rake(30)), "stalls, front": (0, 39.4, DROP), "band's pit": (.2, 42.6, DEEP), "circle": (0, 26, UP - 2 * STEP), "left box": (-11.3, 41, LOW), "right box": (11.3, 41, LOW), "stage": (-6, 47, 0), "stage, right": (8.6, 52, 0), "under the stage": (3, 53, DEEP), "gallery, right": (9.8, 50, FLY), "gallery, left": (-11.1, 50, FLY), "gallery, back": (0, 57.2, FLY),
          "dressing room 1": (-8.4, 62.6, .03), "dressing room 2": (-2.6, 62.6, .03), "dressing room 3": (2.8, 62.8, .03), "stage door": (9, 64.4, .03), "yard": (0, 71, 0), "left alley": (-17, 40, 0), "right alley": (17, 40, 0)}
PLACES = {"Theatre: " + n: (*world(x, y), BED + z) for n, (x, y, z) in PLACES.items()}
PLACES.update({"Theatre: line, at the door": (*on_line(DOOR)[:2], BED), "Theatre: line, near the Gaol": (*on_line(0)[:2], BED)})
def inside(x, y, z):
    a, b = local(x, y)
    if z < -2.5 and any(math.dist((x, y), q[:2]) < 5.8 for q in TRACK): return True
    return 3.5 < b + GAP < 10.5 and abs(a) < 1.6 or 5.3 - GAP < b < 82 and abs(a) < 46
def in_hall(x, y, z): a, b = local(x, y); return abs(a) < 12 and HALL < b < BACK and z - BED > -1.8
