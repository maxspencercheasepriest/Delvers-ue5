"""The Gaol, the eighth district of the ring: a gatehouse with a wall you can walk along, a cell block three tiers high, and the diggings under it, where the lowest cells were cut into bone.
Close and enclosed: long views down the hall, short ones everywhere else. It is in a cave on the side of the line away from the core.
Laid out in its own axes: x along the line, y away from it, z up from the yard. lantern_row.py adds it to the map."""
import math, random
import docks as DO
from gaol_kit import WALL, WALK, EDGE, Y0 as BLOCK, Y1 as END, CELLS, TIER, SHUT, CROSS, DEEP, cell
from ways_kit import VENTS
WARM, FIRE, RED, COLD, AMBER = (1, .47, .17), (1, .38, .11), (1, .09, .05), (.42, .58, .72), (1, .50, .16)
P, L = [], []; R = random.Random(67); BED = DO.BED

# ---------------------------------------------------------------- the line, on from the Docks
TURN, DOOR, N = 1.5, 5, 8
TRACK, at, head = [], [*DO.at], math.degrees(math.atan2(DO.at[1] - DO.TRACK[-1][1], DO.at[0] - DO.TRACK[-1][0]))
for i in range(N):
    t = math.radians(head - TURN * (i + .5)); TRACK.append((at[0] + 4 * math.cos(t), at[1] + 4 * math.sin(t), math.degrees(t))); at = [at[0] + 8 * math.cos(t), at[1] + 8 * math.sin(t)]
def on_line(k, v=0., du=0.): x, y, h = TRACK[k]; t = math.radians(h); return x + du * math.cos(t) - v * math.sin(t), y + du * math.sin(t) + v * math.cos(t), h
def tput(n, k, v=0., du=0., z=BED, yaw=0., s=1): x, y, h = on_line(k, v, du); P.append((n, x, y, z, h + yaw, s))
def tlight(k, v, du, z, c, w, r=.1, kind="Lamp"): x, y, _ = on_line(k, v, du); L.append((x, y, BED + z, c, w, r, kind))
over = lambda k: math.dist(on_line(k)[:2], VENTS["Convict"][:2]) < 1  # where a grating looks down into it
for k in range(N): tput("St_TunnelDoor" if k == DOOR else "St_TunnelVent" if over(k) else "St_Tunnel", k, yaw=180 if k == DOOR else 0)
tput("Rubble", N - 1, 3.0, 1.6, s=1.3, yaw=30); tput("Growth_Root", N - 1, -3.6, 3.0, yaw=180, s=1.1); tlight(N - 1, -2.6, 1.4, 1.7, RED, 70, .5, "Growth")  # (the line goes on from here to the Theatre: theatre.py)
for k, on in ((1, 0), (2, 1), (4, 1), (6, 0)): tput("IchorLamp_Wall" if on else "IchorLamp_WallDead", k, 3.72, 2., BED + 2.3); (tlight(k, 2.95, 2., 2.4, WARM, 220) if on else None)
tput("St_CarriageDead", 1, -1.86, 1.0, yaw=180); tput("Go_Shackles", 4, -3.68, -1.4, yaw=180); tput("In_Body", 4, -2.2, 0, yaw=80); tput("Go_Litter_B", 4, 0, 0); tput("St_Litter_A", 3, .6, 2); tput("Crate", 3, 2.3, 0, yaw=12)
for k in (0, 3, 6): tput("Fx_Mist", k, 0, 0, BED, k * 47 % 180, .75)
tput("St_Ballast", 2, 0, 0, BED + .01)

# ---------------------------------------------------------------- the district's own axes
X0, Y0, HH = TRACK[DOOR]; T = math.radians(HH + 90); C, S = math.cos(T), math.sin(T); GAP = 10.
def world(x, y): a, b = y + GAP, -x; return X0 + a * C - b * S, Y0 + a * S + b * C
def local(x, y): x, y = x - X0, y - Y0; return x * S - y * C, x * C + y * S - GAP
def put(n, x=0., y=0., z=0., yaw=0., s=1):
    """yaw 0 looks back at the railway."""
    P.append((n, *world(x, y), BED + z, yaw + HH, s))
def light(x, y, z, c, w, r=.12, kind="Lamp"): L.append((*world(x, y), BED + z, c, w, r, kind))
def post(x, y, on=1, w=240):
    put("IchorLamp_Post" if on else "IchorLamp_PostDead", x, y)
    if on: light(x, y - .5, 3.3, WARM, w, .1)
def lamp(x, y, z, yaw=0, on=1, w=200, kind="Lamp"):
    put("IchorLamp_Wall" if on else "IchorLamp_WallDead", x, y, z, yaw); t = math.radians(yaw)
    if on: light(x + .8 * math.sin(t), y - .8 * math.cos(t), z + .1, WARM, w, .09, kind)
def hang(x, y, z, w): put("Ichor_Ceiling" if w else "Ichor_CeilingDead", x, y, z); (light(x, y, z - .92, WARM, w, .08, "Inside") if w else None)
for n in ("Go_Ground", "Go_Cave", "Go_Gate", "Go_Front", "Go_Swallowed", "Go_Growth_Front", "Go_Block", "Go_Porch", "Go_Diggings", "Fx_GaolHaze"): put(n)
put("Go_Way", 0, 4.8 - GAP); light(0, 7.4 - GAP, 1.9, WARM, 60, .1)

# ---------------------------------------------------------------- before the gate, and the gatehouse
for x, on in ((-2.6, 1), (2.6, 1)): lamp(x, WALL - 3, 2.9, 0, on, 220)
lamp(-18, WALL, 3.2, 0, 1, 180); lamp(18, WALL, 3.2, 0, 0); put("In_Ambulance", 7.4, 6.6, 0, 70); put("Bench", -9.4, 14.4, 0, 0); put("St_Luggage_B", -3.8, 9.6, 0, 20); put("Suitcase_Open", -4.6, 9.0, 0, 60); put("Barrel", 9.6, 13.6); put("Crate", 10.8, 13.8, 0, 8); put("Rubble", -31, 10, 0, 20, 1.6); put("Rubble", 32, 11, 0, 70, 1.6); put("Growth_Root_C", -27, 13.4, 0, 0, 1.3); light(-26.6, 11.6, 1.7, RED, 70, .5, "Growth")
light(-3, WALL - 1, 12.4, WARM, 260, .2, "Inside"); light(3, WALL + 1, 16.6, WARM, 220, .2, "Inside")  # somebody is still up there
for x, y, z in ((-9, 11.4, 20), (9, 11.0, 20), (0, 8.4, 21), (-24, 11.6, 15), (24, 11.6, 14)): light(x, y, z, RED, 210, .9, "Growth")
G = WALL + 1; put("In_Desk", -3.2, G + 2.6, .04, 0); put("Go_Keys", -5.35, G - .4, 1.7, 90); put("Go_Press", -3.6, 13.2, .04, 180, .8); put("Chair_Fallen", -4.4, G + .8, .04, 40); light(-3.6, G + .4, 2.8, WARM, 90, .1, "Inside"); light(4.4, G + .4, 2.9, WARM, 60, .1, "Inside")
put("Table", -1.6, G + .6, WALK, 14); put("Chair", -1.4, G + 1.6, WALK, 190); put("Go_Bunk", -4.2, G + 2.6, WALK, 0); put("Crate", 4.6, G + 2.4, WALK, 10); put("Papers", -.4, G + .2, WALK + .005); put("Go_Litter_B", .6, G + .6, WALK + .004, 30, .8); hang(-.6, G, 8.6, 130)
put("In_Body", 31.6, WALL + 1.0, WALK, 84)

# ---------------------------------------------------------------- the yard
for x, y, on in ((-3.4, 24, 1), (12.6, 27.6, 1), (-13, 33, 0), (16, 47, 1), (-14.6, 60, 1), (27.6, 60, 0)): post(x, y, on)
put("Go_Governor", 19.4, 33.4, 0, 0); light(19.4, 36, 2.6, WARM, 120, .1, "Inside"); light(19.4, 38.2, 2.5, WARM, 50, .1, "Inside"); put("In_Desk", 18.0, 35.6, .1, 180); put("Bench", 21.7, 35.0, .1, 180); put("Go_Press", 17.6, 38.75, .1, 0); put("Do_Locker", 20.1, 38.6, .1, 0); put("Papers", 20.4, 35.4, .11); lamp(18.2, 33.4, 2.5, 0, 1, 150)
put("Go_Wheel", -22, 43, 0, 60); light(-19.6, 42.4, 3.0, WARM, 200, .1); put("Go_Oakum", -13.4, 41.2, 0, 20); put("Go_Oakum", -14.2, 47.6, 0, 110); put("Do_Sacks", -12.6, 52.6, 0, 80); put("Workbench", -10.6, 66.4, 0, 90, .9); put("Coal_Bin", 10.4, 41.6, 0, -90); put("Barrel", 10.2, 43.8); put("Crate", 10.4, 52, 0, 12); put("In_Stretcher", 13.6, 60.6, 0, 30); put("In_Body", 13.6, 60.6, .87, 30)
put("Statue_Plinth", 0, 27.6, 0, 0, .7); put("Bench", -8.6, 34.6, 0, 0); put("Bench", 7.0, 34.6, 0, 0); put("Tent_Plain", -26.6, 30.6, 0, 10); light(-26.6, 30.4, 1.7, FIRE, 40, .2); put("Coal_Bin", 27.4, 66.8, 0, 180)
for n, x, y, a, s in (("Growth_Root", -30, 62, 70, 1.6), ("Growth_Root_D", 37, 40, -90, 1.4), ("Growth_Root_B", 33, 76, -130, 1.5), ("Growth_Root_C", -14, 82, 160, 1.4), ("Rubble", -36, 26, 0, 1.8), ("Rubble", 32, 52, 40, 1.7), ("Rubble", -20, 74, 0, 1.6), ("Barrel", 24.8, 65.6, 0, 1), ("Crate", 9.8, 72, 20, 1)): put(n, x, y, 0, a, s)
light(-28, 60.6, 1.8, RED, 110, .5, "Growth"); light(35, 40, 1.8, RED, 90, .5, "Growth"); light(31.4, 74, 1.8, RED, 90, .5, "Growth"); light(-13, 80, 1.8, RED, 90, .5, "Growth")

# ---------------------------------------------------------------- the block
for y, on in ((40, 1), (50.4, 0), (56.2, 1), (66, 1)): hang(0, y, 9.0, 190 * on)
for q, y, z, on in ((-1, 38.0, 0, 1), (1, 46.6, 0, 1), (-1, 57.9, 0, 0), (1, 63.3, 0, 1), (-1, 52.2, TIER, 1), (1, 60.6, TIER, 1), (-1, 66.2, 2 * TIER, 1), (1, 40.8, 2 * TIER, 0)): lamp(q * 4.25, y + .14, z + 2.45, -90 if q > 0 else 90, on, 110, "Inside")
seen = 0
for t in range(3):
    for q in (-1, 1):
        for i in range(CELLS):
            if (q, t, i) in SHUT: continue
            x, y = cell(q, i); z = t * TIER + .02; seen += 1; way = 90 if q < 0 else -90   # the bed along the outer wall's end, off the doorway's line
            put("Go_Bunk", x + q * 1.08, y + .33, z, way); put("Go_Pail", x + q * 1.4, y - 1.0, z)
            if seen % 4 == 1: put("Go_Oakum", x + q * .2, y - .7, z, seen * 47)
            if seen % 5 == 2: put("In_Body", x + q * 1.4, y + .33, z + .6, 90)
            if seen % 3 == 0: put("Go_Shackles", x + q * .9, y - 1.3, z, 180)
            if seen % 7 == 3: put("Suitcase_Open", x - q * .35, y + .72, z, 90 * (seen % 4) + 6)
            if seen % 6 == 4: put("Papers", x - q * .3, y - .3, z + .004, seen * 20, .6)
            if seen % 9 == 5: light(x + q * .6, y - .4, z + 1.0, FIRE, 26, .1, "Inside")
put("In_Desk", 2.0, 38.6, .02, -90); put("Bench", -2.6, 47.6, .02, 90); put("Table", 1.6, 59.8, .02, 8); put("Chair_Fallen", 1.0, 58.4, .02, 70); put("In_Stretcher", -1.4, 62.6, .02, 78); put("Go_Growth_Hall", 0, END - .4); light(0, END - 2.4, 1.4, RED, 170, .6, "Growth"); light(-2.4, END - 1.6, 6.6, RED, 110, .5, "Growth")
lamp(0, 77.2 + 1.2, .3, 0, 0)

# ---------------------------------------------------------------- the diggings
D = DEEP; put("Go_Growth_Bone", 1.6, 86.4, D); light(1.6, 85.4, D + 2.6, RED, 260, .7, "Growth"); light(-1.0, 81.0, D + 2.4, WARM, 60, .1, "Inside"); light(13, 88.6, D + 1.9, FIRE, 50, .1, "Inside"); light(21.8, 80.4, D + 1.9, WARM, 60, .1, "Inside"); light(0, 73, 1.0, WARM, 50, .1, "Inside"); light(22, 70.4, 1.7, WARM, 60, .1, "Inside")
put("Go_Cage", -3.2, 83.4, D, 64); put("Go_Cage", 4.0, 82.6, D, -62); put("In_Body", -4.0, 84.4, D, 50); put("Go_Bunk", 12.6, 89.8, D, 0, .8); put("Go_Pail", -2.0, 82.0, D); put("Workbench", 19.5, 86.4, D, -40, .7); put("Do_Chest", -1.6, 88.6, D, 200); put("Crate", 20.9, 82.8, D, 24, .8); put("Go_Litter_A", .4, 82.6, D + .01, 0, .8); put("Go_Litter_B", 14, 88.8, D + .01, 0, .6)

# ---------------------------------------------------------------- what lies about, smoke, light
def strew(names, xa, xb, ya, yb, n, z, apart=3.2, clear=()):
    """n flat pieces over a rectangle, never two on top of each other."""
    got = []
    for _ in range(n * 30):
        a, b = R.uniform(xa, xb), R.uniform(ya, yb)
        if len(got) < n and all(math.dist((a, b), q) > apart for q in got) and all(math.dist((a, b), q[:2]) > q[2] for q in clear): got.append((a, b)); put(names[len(got) % len(names)], a, b, z + .004, R.uniform(0, 360))
mine = ("Go_Litter_A", "Go_Litter_B", "Papers"); strew(mine, -12, 14, 3, 11, 8, 0); strew(mine, -20, 12, 22, 32, 11, 0); strew(mine, -2, 2, 38, 67, 9, .02); strew(("Go_Litter_B", "St_Litter_B"), 12, 26, 44, 64, 6, 0); strew(("Go_Litter_B", "St_Coal"), -15, -11, 38, 68, 4, 0); strew(("Go_Litter_B",), -8, 18, 80, 90, 5, 0)
for x, y, z in ((0, 4, 0), (-16, 10, 0), (16, 10, 0), (-10, 27, 0), (8, 27, 0), (-28, 40, 0), (28, 44, 0), (-14, 64, 0), (16, 66, 0), (0, 50, .02), (0, 64, .02), (0, 84, D), (12, 88, D), (4, 84, 0)): put("Fx_Mist", x, y, z, (x * 47 + y * 13) % 180)
for x, y, z in ((12, 72, 0), (-24, 24, 0)): put("Fx_Steam", x, y, z, x * 53 % 180)
for x, y, z in ((-34, 48, 5), (34, 62, 4), (-5, BLOCK + 8, 14.2)): put("Fx_Plume", x, y, z, x * 37 % 90)
put("Fx_Ash", -8, 26, 0); put("Fx_Ash", 14, 54, 0)
light(0, 10, 22, COLD, 3600, 5, "Cave"); light(-26, 34, 25, (1, .34, .16), 2300, 5, "Cave"); light(26, 50, 25, (1, .32, .15), 2300, 5, "Cave"); light(0, 80, 25, COLD, 3000, 5, "Cave")
light(0, 8, 9, COLD, 1500, 6, "Ambient"); light(-14, 28, 13, COLD, 2200, 6, "Ambient"); light(20, 26, 13, COLD, 1500, 6, "Ambient"); light(22, 56, 11, COLD, 1500, 6, "Ambient"); light(-22, 58, 11, COLD, 1500, 6, "Ambient"); light(0, 48, 5, COLD, 420, 3, "Ambient"); light(0, 62, 7.4, COLD, 360, 3, "Ambient"); light(1, 85, D + 3, (1, .5, .4), 160, 3, "Ambient")

def cam(a, b, lens): return ((*world(a[0], a[1]), BED + a[2]), (*world(b[0], b[1]), BED + b[2]), lens)
CAMS = {"j_front": cam((-10.5, .8, 1.7), (.6, 14, 14.5), 12), "j_back": cam((11, 33, 1.7), (-3, 17, 11.5), 13), "j_gate": cam((-5.6, 1.2, 1.7), (1.4, 15, 5.4), 15), "j_yard": cam((-12, 21.6, 1.7), (3, 38, 6.2), 15), "j_hall": cam((-.5, 37.4, 1.75), (.3, 60, 4.1), 14), "j_gallery": cam((3.7, 66.6, 2 * TIER + 1.7), (-1.6, 46, 3.4), 14), "j_cell": cam((-4.9, cell(-1, 3)[1] - .3, 1.72), (-8, cell(-1, 3)[1] + .3, .9), 14), "j_bone": cam((-.6, 80.2, D + 1.75), (2.2, 87.6, D + 1.5), 14), "j_wheel": cam((-12.6, 36.6, 1.7), (-22, 44, 1.8), 17), "j_walk": cam((-24, 15.95, WALK + 1.7), (14, 40, 5), 14), "j_office": cam((22.6, 34.4, 1.8), (17, 37, 1.3), 14), "j_lodge": cam((-2.4, 18.4, 1.75), (-5, 14, 1.3), 14), "j_end": cam((1.4, 57, 1.75), (-.6, 70, 3.2), 16)}
PLACES = {"before the gate": (0, 5, 0), "porter's lodge": (-3.4, 16.2, .04), "gate room": (0, 14.4, WALK), "wall, left end": (-33, 15.95, WALK), "wall, right end": (30, 15.95, WALK), "yard": (4, 25, 0), "governor": (20.6, 36.2, .1), "property store": (21.6, 38, .1), "treadwheel": (-17.4, 38, 0), "hall": (0, 50, .02), "first gallery, left": (-3.4, 60, TIER), "first gallery, right": (3.4, 40, TIER), "second gallery, right": (3.4, 66, 2 * TIER), "second gallery, left": (-3.4, 40, 2 * TIER),
          "a cell below": (cell(-1, 3)[0], cell(-1, 3)[1] - .5, .02), "a cell above": (cell(-1, 6)[0], cell(-1, 6)[1] - .5, 2 * TIER), "a cell on the first": (cell(1, 7)[0], cell(1, 7)[1] - .5, TIER), "chamber in the bone": (-1.6, 82.2, D), "diggings": (15, 88.2, D), "out by the well house": (22, 66.4, 0), "behind the block": (8, 78, 0)}
PLACES = {"Gaol: " + n: (*world(x, y), BED + z) for n, (x, y, z) in PLACES.items()}
PLACES.update({"Gaol: line, at the door": (*on_line(DOOR)[:2], BED), "Gaol: line, near the Docks": (*on_line(0)[:2], BED)})
def inside(x, y, z):
    a, b = local(x, y)
    if z < -2.5 and any(math.dist((x, y), q[:2]) < 5.8 for q in TRACK): return True
    return 3.5 < b + GAP < 10.5 and abs(a) < 1.6 or 5.3 - GAP < b < 95 and abs(a) < 49
def in_hall(x, y, z): a, b = local(x, y); return abs(a) < 8.4 and BLOCK < b < END and z - BED < 10 or z < BED - 2
