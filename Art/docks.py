"""The Docks, the seventh district of the ring: a flooded basin with a steamer that never sailed, a ship on the slip that was never finished, and the sheds round them.
Black water and little light: the lamps are far apart, and the way across is over the steamer's deck. It is in a cave on the core's side of the line.
Laid out in its own axes: x along the line, y away from it, z up from the quay. lantern_row.py adds it to the map."""
import math, random
import gardens as GA
from docks_kit import BASIN, WATER, SHIP, DECK, HOLD, BRIDGE, GANG, SLIP, TALL
WARM, FIRE, RED, COLD, AMBER = (1, .47, .17), (1, .38, .11), (1, .09, .05), (.42, .58, .72), (1, .50, .16)
P, L = [], []; R = random.Random(53); BED = GA.BED

# ---------------------------------------------------------------- the line, on from the Gardens
TURN, DOOR, N = 1.5, 8, 11
TRACK, at, head = [], [*GA.at], math.degrees(math.atan2(GA.at[1] - GA.TRACK[-1][1], GA.at[0] - GA.TRACK[-1][0]))
for i in range(N):
    t = math.radians(head - TURN * (i + .5)); TRACK.append((at[0] + 4 * math.cos(t), at[1] + 4 * math.sin(t), math.degrees(t))); at = [at[0] + 8 * math.cos(t), at[1] + 8 * math.sin(t)]
def on_line(k, v=0., du=0.): x, y, h = TRACK[k]; t = math.radians(h); return x + du * math.cos(t) - v * math.sin(t), y + du * math.sin(t) + v * math.cos(t), h
def tput(n, k, v=0., du=0., z=BED, yaw=0., s=1): x, y, h = on_line(k, v, du); P.append((n, x, y, z, h + yaw, s))
def tlight(k, v, du, z, c, w, r=.1, kind="Lamp"): x, y, _ = on_line(k, v, du); L.append((x, y, BED + z, c, w, r, kind))
for k in range(N): tput("St_TunnelDoor" if k == DOOR else "St_Tunnel", k)
tput("St_TunnelEnd", N - 1, 0, 3.4, yaw=-90); tput("Rubble", N - 1, 1.4, 1.6, s=1.8, yaw=30); tput("Rubble", N - 1, -1.6, 2.2, s=1.5); tput("Growth_Root", N - 1, 0, 3.0, yaw=-90, s=1.2); tlight(N - 1, 0, -.4, 1.7, RED, 70, .5, "Growth")
for k, on in ((1, 1), (3, 0), (5, 1), (7, 1), (9, 0)): tput("IchorLamp_Wall" if on else "IchorLamp_WallDead", k, 3.72, 2., BED + 2.3); (tlight(k, 2.95, 2., 2.4, WARM, 220) if on else None)
tput("St_CarriageDead", 4, 2.15, 1.0); tput("Do_Sacks", 7, 1.9, -1, yaw=20); tput("Do_Chest", 6, -2.4, 1.6, yaw=70); tput("Do_Rope", 7, -1.9, 1.4); tput("Do_Litter_A", 6, 0, 1); tput("Do_Litter_B", 7, .4, 0); tput("St_Litter_A", 2, .6, 2); tput("Crate", 5, -2.2, 0, yaw=12); tput("Barrel", 7, 2.7, 2.2)
for k in (0, 3, 6, 8, 10): tput("Fx_Mist", k, 0, 0, BED, k * 47 % 180, .75)
for k in (1, 5): tput("St_Ballast", k, 0, 0, BED + .01)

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
def hang(x, y, z, w): put("Ichor_Ceiling" if w else "Ichor_CeilingDead", x, y, z); (light(x, y, z - .92, WARM, w, .08, "Inside") if w else None)
for n in ("Do_Ground", "Do_Water", "Do_Cave", "Do_Ship", "Do_House", "Fx_DocksHaze"): put(n)
put("Do_Way", 0, 4.8 - GAP); light(0, 7.4 - GAP, 1.9, WARM, 60, .1)

# ---------------------------------------------------------------- the basin
x0, x1, y0, y1 = BASIN
for i in range(16): put("Quay_Wall", x0 + 2 + 4 * i, y0, 0, 180); put("Quay_Wall", x0 + 2 + 4 * i, y1, 0, 0)
for i in range(9): put("Quay_Wall", x0, y0 + 2 + 4 * i, 0, 90); put("Quay_Wall", x1, y0 + 2 + 4 * i, 0, -90)
for x, y, a in ((-30, y0, 180), (29, y0, 180), (-26, y1, 0), (15, y1, 0), (x0, 48, 90), (x1, 36, -90)): put("Quay_Steps", x, y, 0, a)   # ways out of the water
sx, sy = SHIP
put("Do_Gangway", sx + GANG[0], y0 - .1); put("Do_Ladder", sx + GANG[1], sy + 4.35)
for i, (x, y, a) in enumerate(((14.6, 34.6, 0), (14.2, 43.3, 3), (14.8, 51.6, -2))): put("Do_Lighter", x, y, WATER, a)
put("Do_Bales", 15.4, 44.6, WATER + .3, 90); put("Do_Sacks", 13.7, 37.4, WATER + .3, 80); put("Barrel", 15.8, 36.8, WATER + .3)
put("Do_Smack", -20, 46.6, WATER, 24); put("Do_Lighter", -28.2, 34, WATER - .5, 100); put("Do_Smack", 26, 48.8, WATER - .35, 105, .8)
put("Do_Growth_Stern", sx, sy); light(sx + 17.4, sy + .4, DECK + 2.6, RED, 240, .8, "Growth")
for x in (-27, -14, 5.6, 17, 26): put("Do_Bollard", x, y0 - 1.0); put("Do_Bollard", x + 1.6, y1 + 1.0)
for y in (26, 40, 52): put("Do_Bollard", x0 - 1.0, y); put("Do_Bollard", x1 + 1.0, y)

# ---------------------------------------------------------------- aboard the Perseverance
light(sx - 9, sy, HOLD + 2.2, WARM, 90, .1, "Inside"); put("Crate", sx - 13.8, sy - 2.2, HOLD, 10); put("Crate", sx - 13.6, sy - 1.0, HOLD, -8); put("Crate", sx - 13.8, sy - 1.9, HOLD + 1, 20); put("Do_Bales", sx - 11.4, sy - 2.3, HOLD); put("Do_Chest", sx - 14.2, sy + 1.8, HOLD, 90); put("Do_Sacks", sx - 6.6, sy - 2.2, HOLD, 6); put("Do_Litter_A", sx - 9.6, sy - .4, HOLD + .004); put("In_Body", sx - 11.2, sy + 2.2, HOLD, 80)
hang(sx + 3.6, sy, BRIDGE - .16, 120); put("Do_Chest", sx - .2, sy + 2.0, DECK, 90); put("Chair_Fallen", sx + 3.2, sy - 1.1, DECK, 40); put("Do_Litter_B", sx + 2.2, sy + .1, DECK + .004, 0, .7)
light(sx + 1.6, sy, BRIDGE + 1.9, WARM, 40, .08, "Inside"); put("Chair", sx + 2.6, sy + .2, BRIDGE, 160); put("Do_Rope", sx - 17.6, sy - 1.6, DECK); put("Do_Anchor", sx - 19.2, sy - .2, DECK, 100, .8); put("Barrel", sx + 8.4, sy + 2.6, DECK); put("Do_Litter_A", sx - 5.6, sy - 1.6, DECK + .004, 0, .8); put("Do_Pots", sx - 7, sy - 2.6, DECK)
light(sx - 16.2, sy, DECK + 5.4, WARM, 260, .12); put("Do_Lamp", sx - 16.4, sy, DECK + 5.4); light(sx + 16.1, sy, DECK + 4.6, WARM, 240, .12); put("Do_Lamp", sx + 16.2, sy, DECK + 4.6)
put("IchorLamp_Wall", sx - 1.07, sy - .6, DECK + 1.75, -90); light(sx - 1.9, sy - .6, DECK + 1.9, WARM, 200, .09)

# ---------------------------------------------------------------- the near quay
put("Do_Customs", 13.4, 13.4, 0, 180); hang(12.0, 9.6, 3.55, 150); hang(12.0, 9.2, 7.45, 130); put("In_Desk", 9.8, 6.7, .12, 0); put("Do_Locker", 15.2, 6.0, .12, 180); put("Bench", 17.6, 12.4, .12, 0); put("Papers", 14, 11.4, .13); put("Chair_Fallen", 11, 7.4, .12, 50)
put("In_Desk", 10.6, 11.2, 3.8, 180); put("Do_Locker", 8.6, 6.0, 3.8, 180); put("Do_Locker", 12.8, 6.0, 3.8, 180); put("Chair", 10.6, 12.2, 3.8, 20); put("Table", 15.4, 9.6, 3.8, 10); put("Papers", 13, 10, 3.805); put("Do_Chest", 17.6, 6.4, 3.8, 180)
put("IchorLamp_Wall", 11.9, 13.4, 2.6, 180); light(11.9, 14.2, 2.7, WARM, 230, .09)
for i, x in enumerate((-8.4, -16.4)): put("Do_Store", x, 13.2, 0, 180)
put("IchorLamp_Wall", -6.4, 7.15, 2.6, 0); light(-6.4, 6.3, 2.7, WARM, 200, .09); put("Yard_Crane", -9.6, 17.4, 0, 18); put("Do_Sacks", -5.4, 15.4, 0, 20); put("Do_Bales", -13.8, 15.2, 0, 4); put("Crate", -18.4, 15.0, 0, 8); put("Crate", -18.6, 16.3, 0, -20); put("Barrel", -20, 14.6); put("Do_Chest", 4.6, 16.2, 0, -20); put("Do_Rope", 7.4, 18.0); put("Do_Pots", 21.8, 16.6, 0, 30); put("Do_Net", 26, 15.2, 0, 14); put("St_Luggage_A", 2.9, 9.4, 0, 70); put("St_Luggage_B", -2.6, 6.2, 0, 100); put("Suitcase_Open", 1.8, 12.6, 0, 40); put("Bench", 5.6, 14.4, 0, 0)
for x, y, on in ((-3.0, 14.2, 1), (6.2, 19.0, 0), (-22.4, 18.6, 1), (24.6, 18.4, 1), (-34.6, 22.6, 0), (35, 23.4, 1), (-30, 58.6, 1), (3, 58.8, 0), (35.4, 58.0, 0)): post(x, y, on)

# ---------------------------------------------------------------- the slip, and the harbour light
put("Do_Ribs", SLIP[0], SLIP[1]); put("Do_Growth_Ribs", SLIP[0], SLIP[1]); light(SLIP[0], SLIP[1] + 15, 3.4, RED, 170, .8, "Growth"); light(SLIP[0] + 1.2, SLIP[1] + 3, 2.0, WARM, 90, .1)
put("Do_Blocks", -35.8, 30.4, 0, 84); put("Do_Blocks", -36, 50, 0, 95); put("Workbench", -35.6, 39.6, 0, 90, .9); put("Do_Anchor", -35.2, 44.8, 0, 160); put("Do_Chest", SLIP[0], 48.6, 1.27, 90, .9); put("In_Body", -36.6, 35.2, 0, 20); put("Do_Litter_B", -40.4, 33, .004)
put("Do_Light", 40.4, 38.6, 0, -90); light(43, 38.6, 3.6, WARM, 60, .1, "Inside"); light(43, 38.6, TALL + 2.6, WARM, 200, .15); light(43, 38.6, TALL + 5.6, AMBER, 520, .4); put("Do_Chest", 41.4, 40.4, TALL, 0); put("Do_Net", 40.4, 28.6, 0, 80); put("Do_Pots", 37.6, 30.6, 0, 0); put("Do_Pots", 38.2, 47.6, 0, 60); put("Barrel", 36.8, 46.0); put("Do_Rope", 35.6, 33.2)

# ---------------------------------------------------------------- the far quay and the shed
put("Do_Crane", -6.4, 59.6); put("Do_Shed", -2, 66); [hang(x, 72.4, 5.2, w) for x, w in ((-14, 170), (-2, 0), (10, 190))]
put("Wagon_Crates", -12, 69.4, .05, 0); put("Do_Bales", -4.6, 70.4, .05, 8); put("Do_Bales", -4.4, 72.6, .05, -6); put("Do_Bales", -1.6, 71.4, .05, 90); put("Do_Sacks", 3.4, 76.4, .05, 0); put("Do_Sacks", 5.6, 76.2, .05, 12); put("Do_Locker", 13.4, 78.9, .05, 0); put("In_Desk", 14.0, 70.4, .05, -90); put("Do_Chest", -17.0, 77.6, .05, 90); put("Do_Chest", 0.6, 78.6, .05, 0); put("Papers", 11.6, 71, .056); put("In_Body", 6.4, 72.2, .05, 70)
for x, y, z, a in ((-8.4, 76.6, .05, 5), (-7.2, 76.8, .05, -12), (-8.0, 76.6, 1.05, 30), (-16.6, 74.4, .05, 10), (8.4, 69.0, .05, 20), (8.3, 70.3, .05, -4)): put("Crate", x, y, z, a)
for x, y in ((12.6, 68.0), (13.4, 68.2), (-15.8, 68.2), (1.6, 68.6)): put("Barrel", x, y, .05)
put("Do_Sacks", -16, 60.2, 0, 10); put("Do_Bales", 8.6, 61.4, 0, 20); put("Do_Rope", -1.2, 58.6); put("Do_Anchor", 21.4, 62.6, 0, 40); put("Do_Pots", 24, 60.4, 0, -20); put("Tent_Plain", 26.4, 70.6, 0, 20); light(26.4, 70.4, 1.7, FIRE, 40, .2); put("Do_Net", -26.8, 66.0, 0, -30); put("Do_Blocks", -24.4, 72.6, 0, 20)
put("Te_Shaft", 20, 82.6, 0, 0); light(20, 84.4, 3.4, WARM, 60, .1, "Inside"); put("IchorLamp_Wall", 22.02, 84.4, 2.3, 90); light(22.9, 84.4, 2.4, WARM, 160, .09)
for n, x, y, a, s in (("Growth_Root", -20, 84, 160, 1.6), ("Growth_Root_D", 34, 72, -80, 1.5), ("Growth_Root_C", -46, 26, 70, 1.5), ("Growth_Root_B", 48, 52, -90, 1.4), ("Growth_Root", 44, 24, -60, 1.3), ("Rubble", -33, 72, 0, 1.8), ("Rubble", 36, 66, 40, 1.6), ("Rubble", -26, 11.6, 0, 1.7), ("Coal_Bin", -2.6, 82.4, 0, 1), ("Barrel", 6.2, 82.0, 0, 1), ("Crate", 7.4, 82.4, 20, 1)): put(n, x, y, 0, a, s)
light(-19, 82, 1.8, RED, 110, .5, "Growth"); light(46, 50.6, 1.8, RED, 80, .5, "Growth"); light(42.6, 25, 1.8, RED, 80, .5, "Growth")
put("St_Growth", -6, 88, -1, 20, .9); light(-6, 85, 5, (1, .34, .13), 260, .6, "Growth")

# ---------------------------------------------------------------- what lies about, fog, light
def strew(names, xa, xb, ya, yb, n, z, apart=3.2, clear=()):
    """n flat pieces over a rectangle, never two on top of each other."""
    got = []
    for _ in range(n * 30):
        a, b = R.uniform(xa, xb), R.uniform(ya, yb)
        if len(got) < n and all(math.dist((a, b), q) > apart for q in got) and all(math.dist((a, b), q[:2]) > q[2] for q in clear): got.append((a, b)); put(names[len(got) % len(names)], a, b, z + .004, R.uniform(0, 360))
mine = ("Do_Litter_A", "Do_Litter_B", "Papers"); strew(mine, -28, 28, 14.4, 17.6, 12, 0); strew(mine, -4, 5, 2, 12, 4, 0); strew(mine, -26, 30, 58.4, 63.8, 13, 0); strew(mine, -18, 14, 67.5, 78, 10, .05); strew(("Do_Litter_A", "St_Coal", "Do_Litter_B"), -45, -35, 26, 56, 6, 0); strew(mine, 34.4, 39, 25, 55, 6, 0); strew(("Do_Litter_B", "St_Litter_B"), -16, 16, 81.6, 86, 5, 0)
for x, y, z in ((0, 4, 0), (-20, 16, 0), (20, 16, 0), (-24, 28, WATER), (-20, 40, WATER), (-6, 38, WATER), (2, 48, WATER), (24, 40, WATER), (24, 28, WATER), (-14, 52, WATER), (-42, 40, 0), (40, 34, 0), (0, 61, 0), (-24, 64, 0), (24, 64, 0), (0, 72, 0), (4, 84, 0)): put("Fx_Mist", x, y, z, (x * 47 + y * 13) % 180)
for x, y, z in ((-9, 24, DECK), (-28, 60, 0)): put("Fx_Steam", x, y, z, x * 53 % 180)
for x, y, z in ((sx + 11.6, sy + .6, DECK + 7.4), (-44, 58, 5), (40, 60, 4)): put("Fx_Plume", x, y, z, x * 37 % 90)
put("Fx_Ash", -10, 36, 0); put("Fx_Ash", 18, 62, 0)
light(0, 14, 24, COLD, 3600, 5, "Cave"); light(-30, 40, 27, (1, .34, .16), 2300, 5, "Cave"); light(30, 54, 27, (1, .32, .15), 2100, 5, "Cave"); light(0, 78, 26, COLD, 3000, 5, "Cave")
light(0, 12, 9, COLD, 2000, 6, "Ambient"); light(-6, 43, 15, COLD, 4200, 6, "Ambient"); light(16, 40, 15, COLD, 3600, 6, "Ambient"); light(0, 63, 10, COLD, 2000, 6, "Ambient"); light(-41, 30, 8, COLD, 1100, 6, "Ambient")

def cam(a, b, lens): return ((*world(a[0], a[1]), BED + a[2]), (*world(b[0], b[1]), BED + b[2]), lens)
CAMS = {"d_quay": cam((-26, 15.4, 1.7), (2, 28, 4.6), 16), "d_ship": cam((-24, 58.4, 1.7), (6, 28, 3.6), 17), "d_deck": cam((sx - 20.6, sy + .5, DECK + 1.9), (sx + 4, sy - .4, DECK + 2.4), 15), "d_hold": cam((sx - 5.2, sy - .4, HOLD + 1.7), (sx - 14, sy - .2, HOLD + 1.2), 14), "d_saloon": cam((sx - .4, sy + 1.6, DECK + 1.7), (sx + 6, sy - .4, DECK + .9), 14),
        "d_slip": cam((SLIP[0], SLIP[1] - 4.6, 1.7), (SLIP[0], SLIP[1] + 14, 3.8), 14), "d_light": cam((34.6, 28, 1.7), (43, 39, 7.6), 15), "d_lookout": cam((39.0, 36.6, TALL + 1.7), (-6, 36, 0), 15), "d_shed": cam((15, 67, 1.75), (-10, 74, 1.9), 15), "d_customs": cam((18.6, 12.2, 1.8), (10, 7, 1.4), 14), "d_office": cam((17.4, 7.4, 5.5), (9, 12.6, 4.8), 14), "d_rail": cam((sx - 12, sy + .6, DECK + 1.8), (sx - 9, sy + 4.4, DECK + .4), 20), "d_far": cam((14.6, 47.4, .85), (-2, 27, 5), 15), "d_shaft": cam((13, 80.6, 1.7), (20, 83.6, 2.4), 18), "d_arrive": cam((-.4, .6, 1.7), (-3, 24, 5), 16), "d_line": cam((*local(*on_line(6, .8, -3)[:2]), 1.75), (*local(*on_line(8, -1.5)[:2]), 1.4), 18)}
PLACES = {"way in": (0, 3, 0), "near quay": (-12, 16.6, 0), "Custom House": (11, 12, .12), "Custom House, behind the counter": (12, 7.2, .12), "Custom House, upstairs": (13, 8.4, 3.8), "steamer, deck": (sx - 2.6, sy - 2.6, DECK), "steamer, bow": (sx - 18, sy + .4, DECK), "steamer, hold": (sx - 8, sy - .6, HOLD), "steamer, saloon": (sx + 2.2, sy + 1.4, DECK), "steamer, bridge": (sx + 2.4, sy + 2.6, BRIDGE), "steamer, wheelhouse": (sx + 2.3, sy - .6, BRIDGE), "first lighter": (14.6, 33, WATER + .3), "last lighter": (14.6, 53, WATER + .3),
          "slip, inside the ribs": (SLIP[0], 40, 1.27), "left quay": (-34, 44, 0), "right quay": (36, 42, 0), "harbour light, foot": (42.6, 38.6, .04), "harbour light, lookout": (43, 38.6, TALL), "far quay": (10, 59, 0), "shed": (4, 74, .05), "yard": (12, 83, 0), "air shaft": (20, 84.8, 0)}
PLACES = {"Docks: " + n: (*world(x, y), BED + z) for n, (x, y, z) in PLACES.items()}
PLACES.update({"Docks: line, at the door": (*on_line(DOOR)[:2], BED), "Docks: line, near the Gardens": (*on_line(0)[:2], BED)})
def inside(x, y, z):
    a, b = local(x, y)
    if z < -2.5 and any(math.dist((x, y), q[:2]) < 5.8 for q in TRACK): return True
    return 3.5 < b + GAP < 10.5 and abs(a) < 1.6 or 5.3 - GAP < b < 95 and abs(a) < 57
def in_hall(x, y, z): a, b = local(x, y); return abs(a) < 30 and 20 < b < 56 and z - BED < 12
