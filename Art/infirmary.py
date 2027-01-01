"""The Infirmary, the fifth district of the ring: a hospital with two long wards, a theatre behind them, and a mortuary under the yard. It stands in a cave on the
core's side of the line. Laid out in the building's own axes: x along its front, y in through the front door, z up from the yard. lantern_row.py adds it to the map."""
import math, random
import terraces as TE
from blood_kit import LINE as GONE
from infirmary_kit import F, DEEP, FRONT, EYE, AREA
WARM, RED, COLD, GAS = (1, .47, .17), (1, .09, .05), (.42, .58, .72), (.95, .74, .42)
P, L = [], []; R = random.Random(31); BED = TE.BED

# ---------------------------------------------------------------- the line, on from the Terraces
TURN, DOOR, N = 1.5, 7, 10
TRACK, at, head = [], [*TE.at], math.degrees(math.atan2(TE.at[1] - TE.TRACK[-1][1], TE.at[0] - TE.TRACK[-1][0]))
for i in range(N):
    t = math.radians(head - TURN * (i + .5)); TRACK.append((at[0] + 4 * math.cos(t), at[1] + 4 * math.sin(t), math.degrees(t))); at = [at[0] + 8 * math.cos(t), at[1] + 8 * math.sin(t)]
def on_line(k, v=0., du=0.): x, y, h = TRACK[k]; t = math.radians(h); return x + du * math.cos(t) - v * math.sin(t), y + du * math.sin(t) + v * math.cos(t), h
def tput(n, k, v=0., du=0., z=BED, yaw=0., s=1):
    if k in GONE: return  # the Bloodmere washed it away: blood_kit.py
    x, y, h = on_line(k, v, du); P.append((n, x, y, z, h + yaw, s))
def tlight(k, v, du, z, c, w, r=.1, kind="Lamp"):
    if k in GONE: return
    x, y, _ = on_line(k, v, du); L.append((x, y, BED + z, c, w, r, kind))
for k in range(N): tput("St_TunnelDoor" if k == DOOR else "St_Tunnel", k)
tput("Rubble", N - 1, 3.0, 1.6, s=1.3, yaw=30); tput("Growth_Root", N - 1, 3.6, 3.0, yaw=0, s=1.1); tlight(N - 1, 2.6, 1.4, 1.7, RED, 70, .5, "Growth")  # (the line goes on from here to the Gardens: gardens.py)
for k, on in ((0, 1), (2, 0), (4, 1), (6, 1), (8, 0)): tput("IchorLamp_Wall" if on else "IchorLamp_WallDead", k, 3.72, 2., BED + 2.3); (tlight(k, 2.95, 2., 2.4, WARM, 240) if on else None)
tput("In_Stretcher", 6, .4, 2.2, BED, 24); tput("In_Stretcher", 5, -1.2, -1, BED, -70); tput("In_Body", 5, -1.2, -1, BED + .87, -70); tput("In_Litter_A", 6, -.4, 0); tput("In_Litter_C", 4, .5, 1); tput("St_Litter_A", 2, 0, 0); tput("St_Luggage_B", 3, -2.2, 1, yaw=70)
for k in (0, 3, 6, 8): tput("Fx_Mist", k, 0, 0, BED, k * 47 % 180, .75)
for k in (1, 4): tput("St_Ballast", k, 0, 0, BED + .01)

# ---------------------------------------------------------------- the building's own axes. Its front is 22 m from the line and looks back at it
X0, Y0, HH = TRACK[DOOR]; T = math.radians(HH - 90); C, S = math.cos(T), math.sin(T); GAP = 22.
def world(x, y): a, b = y + GAP, -x; return X0 + a * C - b * S, Y0 + a * S + b * C
def local(x, y): x, y = x - X0, y - Y0; return x * S - y * C, x * C + y * S - GAP
def put(n, x, y=0., z=F, yaw=0., s=1):
    """yaw 0 looks out of the front of the building."""
    P.append((n, *world(x, y), BED + z, yaw + HH + 180, s))
def light(x, y, z, c, w, r=.12, kind="Inside"): L.append((*world(x, y), BED + z, c, w, r, kind))
def lamp(x, y, z, yaw=0, on=1, w=200):
    put("IchorLamp_Wall" if on else "IchorLamp_WallDead", x, y, z, yaw); t = math.radians(yaw)
    if on: light(x + .8 * math.sin(t), y - .8 * math.cos(t), z + .1, WARM, w, .09, "Lamp" if y < 0 or y > 31 else "Inside")
def hang(x, y, z, w): put("Ichor_Ceiling" if w else "Ichor_CeilingDead", x, y, z); (light(x, y, z - .92, WARM, w, .08) if w else None)
for n in ("In_Ground", "In_Cave", "In_Upper", "In_Hall", "In_Ward_L", "In_Ward_R", "In_Corridor", "In_Theatre", "In_Dispensary", "In_Surgery", "In_Baths", "In_Isolation", "In_Mortuary", "In_Growth_Theatre", "In_Growth_Isolation", "In_Sacs", "Fx_InfirmaryHaze"): put(n, 0, 0, 0)
put("In_Way", 0, 4.8 - GAP, 0, 0); light(0, 7.4 - GAP, 1.9, WARM, 60, .1, "Lamp")

# ---------------------------------------------------------------- the forecourt
put("In_Gate", 0, -8.6, 0); put("In_Ambulance", 5.6, -4.6, 0, 62); put("In_Stretcher", 1.9, -5.6, 0, 70); put("In_Wheelchair", -4.6, -4.4, 0, -30); put("In_Body", 1.9, -5.6, .87, 70)
for x, y, on in ((-9, -.28, 1), (9, -.28, 1), (-19, -.28, 0), (21.6, -.28, 1)): lamp(x, y, 2.9, 0, on, 240)
for q in (-1, 1): lamp(q * 2.15, -8.94, 2.0, 0, 1, 130)
for n, x, y, a, s in (("Barrel", -9.4, -1.2, 0, 1), ("Crate", -10.4, -1.3, 20, 1), ("Rubble", -24, -9, 0, 1.6), ("Rubble", 25, -10, 40, 1.8), ("Bench", 11.8, -1.0, 0, 1), ("Bench", -13.4, -1.0, 0, 1), ("Suitcase_Open", 12.8, -1.7, 30, 1), ("St_Luggage_B", -12.6, -1.9, 10, 1), ("Tent_Plain", -15.6, -5.4, 20, 1), ("Tent_Plain", 16.4, -5.8, -25, 1), ("Bed_Iron", -20.0, -4.6, 74, 1), ("Bed_Iron", -20.4, -6.4, 100, 1), ("In_Screen", -18.4, -7.6, 160, 1), ("Pram", 8.2, -9.9, 40, 1)): put(n, x, y, 0, a, s)
light(-15.6, -5.6, 1.7, WARM, 40, .2, "Lamp"); light(16.4, -6, 1.7, WARM, 40, .2, "Lamp")

# ---------------------------------------------------------------- the hall and the corridor
put("In_Desk", -2.9, 7.4, F, 0); put("Bench", 4.7, 1.9, F, 90); put("Bench", -5.1, 2.2, F, -90); put("In_Wheelchair", 4.6, 8.4, F, 40); put("Suitcase_Open", 3.5, 3.4, F, 60); put("St_Luggage_A", -4.7, 9.1, F, 0, .8)
hang(0, 4.6, 9.7, 0); light(0, 4, 6.5, WARM, 170, .2); lamp(-2.9, 9.78, 2.5, 0, 1, 170); lamp(2.9, 9.78, 2.5, 0, 0); light(-1.55, 7.35, 1.9, GAS, 60, .06)
for x, on in ((-29, 1), (-22, 0), (-17.5, 1), (-8, 1), (0, 0), (8.6, 1), (17.6, 0), (22, 1), (29.6, 0)): hang(x, 11.8, 4.55, 110 * on)
for n, x, y, a in (("In_Stretcher", -20.2, 10.9, 84), ("In_Stretcher", 10.6, 12.8, 96), ("In_Wheelchair", 19.6, 12.9, 200), ("Bench", -10.4, 10.55, 180), ("Bench", 5.2, 10.55, 180), ("Bed_Iron", 22.0, 10.95, 90), ("In_Trolley", -6.2, 13.0, 0), ("Chair_Fallen", -23.2, 12.8, 40), ("Crate", 28.6, 11.0, 10)): put(n, x, y, F, a)
put("In_Body", -20.2, 10.9, F + .87, 84); put("In_Body", 10.6, 12.8, F + .87, 96)

# ---------------------------------------------------------------- the wards: a bed between every pair of windows, and another across from it
for q in (-1, 1):
    for i, x in enumerate(FRONT):
        for side, y in ((0, 1.45), (1, 8.5)):
            m = q * (x + 2.0) if side == 0 else q * (x + (.2 if i else 1.4)); j = (i * 2 + side + (q > 0)) % 7
            if not 7.4 < abs(m) < 29.8 or side and abs(abs(m) - 26) < 2.2: continue
            if j == 3 and side: put("Bed_Iron", m + .5, y - 1.1, F, 63); put("In_Litter_C", m, y - 1.8, F + .004); continue
            put("Bed_Iron", m, y, F, 180 * (1 - side)); put("In_Locker", m + .95, y + (.55 if side else -.75), F, 0 if side else 180)
            if j in (1, 4): put("In_Body", m, y, F + .53, 180 * side)
            if j in (2, 5): put("In_Screen", m - 1.35, y + (-.2 if side else .2), F, 90)
    put("In_Trolley", q * 19.8, 4.6, F, 78); put("Chair", q * 13.4, 4.3, F, 100 * q); put("Table", q * 11.2, 5.0, F, 90); put("Ichor_Portable", q * 11.2, 5.0, F + .78); light(q * 11.2, 5, F + 1.75, WARM, 150, .15); put("In_Wheelchair", q * 22.6, 5.5, F, 130)
    for x, on in ((9, 0), (17, 1), (28.4, q > 0)): hang(q * x, 5, 4.55, 120 * on)
    light(q * 19, -3.2, 4.4, COLD, 260, .6, "Lamp")

# ---------------------------------------------------------------- the theatre
put("In_Table", 0, EYE, F, 0); put("In_Lamp", 0, EYE - .2, 8.0); light(0, EYE - .2, 3.6, GAS, 300, .35); put("In_Trolley", 1.6, EYE - .5, F, 78); put("In_Trolley", -1.7, EYE - .9, F, 100); put("In_Cabinet", -5.6, 14.05, F, 180); put("In_Specimens", 5.4, 14.05, F, 180); put("Chair_Fallen", 1.7, EYE - 2.4, F, 30); put("In_Litter_C", .4, EYE - 1.9, F + .004); put("In_Litter_A", -2.2, EYE + .9, F + .004)
light(0, EYE, 7.6, RED, 150, .6, "Growth"); light(0, EYE + .3, 11.4, COLD, 600, 1.2, "Ambient"); light(5.4, 14.9, 1.5, (1, .36, .1), 30, .2)
for x, a in ((-7.78, 90), (7.78, -90)): lamp(x, 23.4, 4.2, a, 1, 230)
lamp(-3.6, 27.58, 4.2, 0, 0)

# ---------------------------------------------------------------- the rooms behind
for i, x in enumerate((-18.9, -17.5, -16.1)): put("In_Cabinet", x, 21.75 if i != 1 else 21.75, F) if abs(x + 17.5) > .7 else None
put("In_Cabinet", -19.72, 15.6, F, 90); put("In_Cabinet", -19.72, 19.2, F, 90); put("In_Cabinet", -8.25, 17.4, F, -90); put("In_Cabinet", -8.25, 19.0, F, -90); put("Table", -15.6, 19.7, F, 0); put("In_Litter_A", -14.6, 15.6, F + .004); put("In_Litter_B", -13.4, 20.2, F + .004); put("Ichor_Portable", -14.2, 17.4, F + 1.1); light(-14.2, 17.4, F + 2.0, WARM, 170, .12); hang(-11, 16.4, 4.55, 0)
put("In_Specimens", 10.3, 14.05, F, 180); put("Wardrobe", 8.75, 18.6, F, 90); put("In_Trolley", 12.6, 17.6, F, 30); put("Table", 15.2, 18.2, F, 90); put("Chair", 14.2, 18.2, F, 80); put("In_Stretcher", 16.7, 16.0, F, 8); put("In_Litter_A", 13.2, 16.0, F + .004); hang(13.6, 17.6, 4.55, 150); lamp(19.78, 17.2, 2.5, -90, 1, 90)
for y in (15.6, 18.0, 20.4, 22.8, 25.2, 27.6):
    for q in (-1, 1):
        if y == 15.6 and q < 0: continue
        put("In_Bath", -25.5 + q * 3.4, y, F, 90 * q)
hang(-25.5, 17.6, 4.55, 100); hang(-25.5, 25.6, 4.55, 60); put("Chair", -23.6, 30.2, F, 10); put("In_Wheelchair", -28.6, 30.0, F, 60); put("In_Litter_B", -24.2, 20, F + .004); put("In_Litter_C", -27, 26.4, F + .004)
for x, y, a in ((21.3, 20.6, 180), (29.6, 20.4, 180), (21.3, 25.0, 180), (29.4, 24.6, 170), (21.4, 29.6, 180)): put("Bed_Iron", x, y, F, a); put("In_Locker", x + (.95 if x < 25 else -.95), y + .5, F)
put("In_Body", 21.3, 25.0, F + .53); put("In_Stretcher", 25.6, 24.4, F, 12); put("In_Litter_B", 25.4, 19.6, F + .004); put("In_Litter_A", 25.2, 28.2, F + .004); hang(25.5, 16.4, 4.55, 90); light(28.6, 29.6, 2.4, RED, 190, .5, "Growth"); light(29.2, 25, 2.6, RED, 110, .5, "Growth")
# the mortuary
B = DEEP
put("In_Drawers", 9.5 - .1, 25.1, B, 90); put("In_Drawers", 9.4, 28.6, B, 90)
for y, body in ((24.6, 1), (27.2, 0), (29.8, 1)): put("In_Slab", 14, y, B, 90); (put("In_Body", 14, y, B + .9, 90) if body else None)
put("In_Cabinet", 19.72, 27.2, B, -90); put("In_Trolley", 15.8, 27.8, B, 90); put("In_Stretcher", 17.9, 30.0, B, 90); put("In_Body", 17.9, 30, B + .87, 90); put("In_Litter_C", 15.9, 25.9, B + .004); light(14, 25.8, B + 2.6, GAS, 150, .2); put("Ichor_CeilingDead", 14, 25.8, -.4); light(18.6, 23, B + 2.2, COLD, 70, .3); lamp(16.6, 31.38, B + 2.0, 0, 1, 100)

# ---------------------------------------------------------------- the yards behind
for n, x, y, a, s in (("Crate", 9.4, 24.2, 10, 1.1), ("Barrel", 9.5, 26.3, 0, 1), ("Bench", -14, 22.95, 180, 1), ("Rubble", -11, 30, 20, 1.3), ("Coal_Bin", -18.4, 26, 0, 1), ("Rubble", 33.8, 22, 0, 1.6), ("Rubble", -34.4, 25, 60, 1.6), ("Tent_Plain", -4, 36.4, 160, 1), ("Bed_Iron", 6.2, 33.6, 20, 1), ("Bed_Iron", 8.4, 34.2, 100, 1), ("In_Bath", -9.4, 34.4, 30, 1), ("In_Ambulance", 17.6, 41.0, -76, 1), ("Growth_Root", 4, 50, 180, 1.7), ("Growth_Root", -24, 44, 150, 1.4), ("Growth_Root", 34.8, 36, 220, 1.4)): put(n, x, y, 0, a, s)
light(-4, 36.2, 1.8, (1, .38, .11), 45, .2, "Lamp"); light(4, 48.4, 1.8, RED, 130, .6, "Growth"); light(-23, 42.6, 1.8, RED, 80, .5, "Growth"); light(33.6, 35, 1.8, RED, 80, .5, "Growth")
for x, y, a, on in ((-22.6, 31.92, 180, 1), (28.8, 31.92, 180, 0), (-31.35, 12.0 + 3.2, -90 + 180, 1), (31.35, 15.2, 90, 1), (-6, 28.12, 180, 1), (12.2, 22.32, 180, 1)): lamp(x, y, 2.7, a, on, 200)
put("St_Growth", -2, 58, -1, 40, .9); put("St_Sacs", -2, 58, -1, 40, .9); light(-2, 55.6, 3, (1, .30, .12), 280, .5, "Growth"); light(-2, 55.6, 8, (1, .30, .12), 420, .5, "Growth")
def strew(names, x0, x1, y0, y1, n, z, apart=3.2):
    """n flat pieces over a rectangle, never two on top of each other."""
    got = []
    for _ in range(n * 30):
        a, b = R.uniform(x0, x1), R.uniform(y0, y1)
        if len(got) < n and all(math.dist((a, b), q) > apart for q in got): got.append((a, b)); put(names[len(got) % len(names)], a, b, z + .004, R.uniform(0, 360))
strew(("In_Litter_A", "In_Litter_C", "Papers", "St_Litter_B"), -26, 26, -13, -2, 13, 0); strew(("In_Litter_A", "In_Litter_B", "In_Litter_C"), -29, 29, 11.2, 12.4, 9, F); strew(("In_Litter_A", "Papers"), -4, 4, 2, 8, 3, F)
for q in (-1, 1): strew(("In_Litter_A", "In_Litter_C", "Papers"), *sorted((q * 8, q * 29)), 4, 6, 5, F)
strew(("In_Litter_B", "St_Coal", "St_Litter_B"), -28, 28, 33.4, 46, 10, 0)
for x, y, z in ((-14, -8, 0), (14, -9, 0), (0, -13, 0), (-36, 14, 0), (37, 14, 0), (-14, 28, 0), (0, 40, 0), (24, 42, 0), (-24, 40, 0), (0, 12, F), (14, 26, B)): put("Fx_Mist", x, y, z, (x * 47 + y * 13) % 180)
for x, y in ((-8.6, -11), (20, 38)): put("Fx_Steam", x, y, 0, x * 53 % 180)
for x, y, z in ((30, 52, 4), (-34, 40, 6)): put("Fx_Plume", x, y, z, x * 37 % 90)
put("Fx_Ash", 0, -8, 0); put("Fx_Ash", 0, 44, 0)
light(0, -10, 24, COLD, 5200, 5, "Cave"); light(-26, 20, 27, (1, .30, .15), 2800, 5, "Cave"); light(26, 40, 25, (1, .34, .16), 3000, 5, "Cave"); light(0, 48, 28, COLD, 3600, 5, "Cave")
light(0, -10, 8, COLD, 2300, 6, "Ambient"); light(0, 42, 9, COLD, 1500, 6, "Ambient")

def cam(a, b, lens): return ((*world(a[0], a[1]), BED + a[2]), (*world(b[0], b[1]), BED + b[2]), lens)
CAMS = {"i_front": cam((1.0, -11.0, 1.7), (-2.5, 0, 7.2), 13), "i_hall": cam((4.4, .6, 1.8), (-2, 9, 2.6), 15), "i_ward": cam((-7.2, 5.6, 1.85), (-30, 4.4, 1.5), 17), "i_corridor": cam((-29.6, 11.9, 1.85), (20, 11.7, 1.8), 20), "i_theatre": cam((0, 14.4, 1.85), (0, 21, 2.9), 15), "i_gallery": cam((-5.6, 24.6, 3.6), (1.2, 17.6, 1.4), 15),
        "i_dispensary": cam((-9.4, 14.6, 1.85), (-18, 20, 1.3), 16), "i_baths": cam((-24, 14.6, 1.85), (-26.5, 28, 1.0), 16), "i_isolation": cam((25.6, 15, 1.85), (27.4, 28, 1.6), 16), "i_mortuary": cam((19, 22.8, B + 1.75), (11, 28.4, B + 1.0), 15), "i_yard": cam((-12, 44, 1.7), (4, 24, 5), 16), "i_stair": cam((17, 14.8, 1.85), (19, 21, -.6), 16), "i_line": cam((*local(*on_line(5)[:2]), 1.75), (*local(*on_line(7, -3)[:2]), 1.5), 18)}
PLACES = {"forecourt": (0, -12, 0), "hall": (0, 4, F), "men's ward": (-20, 6.2, F), "women's ward": (20, 6.2, F), "corridor, one end": (-28, 11.8, F), "corridor, other end": (28, 11.8, F), "theatre floor": (0, 15.2, F), "theatre, top step": (0, 27.2, F + 1.7), "theatre, top step at the side": (-7.2, 22, F + 1.7), "behind the counter": (-12.6, 19.2, F), "surgeons' room": (11.4, 19.6, F), "mortuary": (16, 25.6, B), "bath house": (-26.6, 29.6, F), "shut ward": (25.4, 26, F), "back yard": (0, 40, 0), "yard between, one side": (-14, 28, 0), "yard between, other side": (16, 28, 0), "side yard": (-36, 12, 0), "other side yard": (36, 12, 0)}
PLACES = {"Infirmary: " + n: (*world(x, y), BED + z) for n, (x, y, z) in PLACES.items()}
PLACES.update({"Infirmary: line, at the door": (*on_line(DOOR)[:2], BED), "Infirmary: line, near the Terraces": (*on_line(0)[:2], BED)})
def inside(x, y, z):
    a, b = local(x, y)
    if z < -2.5 and any(math.dist((x, y), q[:2]) < 5.8 for q in TRACK): return True
    return 3.5 < b + GAP < 10.5 and abs(a) < 1.6 or 5.3 - GAP < b < 68 and abs(a) < 54
def in_hall(x, y, z): a, b = local(x, y); return abs(a) < 31 and -.6 < b < 31.6 and z - BED < 9
