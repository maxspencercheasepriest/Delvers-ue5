"""The Gardens, the sixth district of the ring: a public park with a pond and a maze, and a great glasshouse on the terrace behind it. The plants died, and something else took the beds.
Little to hide behind, and the brightest ichor in the city. It is in a cave on the side of the line away from the core.
Laid out in its own axes: x along the line, y away from it, z up from the park. lantern_row.py adds it to the map."""
import math, random
import infirmary as IN
from gardens_kit import UP, EDGE, MID, HALF, WING, SPAN, GALLERY, DOWN, POND, BEDS, AREA, STEPS
WARM, FIRE, RED, COLD, AMBER, GREEN = (1, .47, .17), (1, .38, .11), (1, .09, .05), (.42, .58, .72), (1, .50, .16), (.62, .80, .52)
P, L = [], []; R = random.Random(41); BED = IN.BED

# ---------------------------------------------------------------- the line, on from the Infirmary
TURN, DOOR, N = 1.5, 9, 12
TRACK, at, head = [], [*IN.at], math.degrees(math.atan2(IN.at[1] - IN.TRACK[-1][1], IN.at[0] - IN.TRACK[-1][0]))
for i in range(N):
    t = math.radians(head - TURN * (i + .5)); TRACK.append((at[0] + 4 * math.cos(t), at[1] + 4 * math.sin(t), math.degrees(t))); at = [at[0] + 8 * math.cos(t), at[1] + 8 * math.sin(t)]
def on_line(k, v=0., du=0.): x, y, h = TRACK[k]; t = math.radians(h); return x + du * math.cos(t) - v * math.sin(t), y + du * math.sin(t) + v * math.cos(t), h
def tput(n, k, v=0., du=0., z=BED, yaw=0., s=1): x, y, h = on_line(k, v, du); P.append((n, x, y, z, h + yaw, s))
def tlight(k, v, du, z, c, w, r=.1, kind="Lamp"): x, y, _ = on_line(k, v, du); L.append((x, y, BED + z, c, w, r, kind))
for k in range(N): tput("St_TunnelDoor" if k == DOOR else "St_Tunnel", k, yaw=180 if k == DOOR else 0)
tput("St_TunnelEnd", N - 1, 0, 3.4, yaw=-90); tput("Rubble", N - 1, 1.4, 1.6, s=1.8, yaw=30); tput("Rubble", N - 1, -1.6, 2.2, s=1.5); tput("Growth_Root", N - 1, 0, 3.0, yaw=-90, s=1.2); tlight(N - 1, 0, -.4, 1.7, RED, 70, .5, "Growth")
for k, on in ((1, 1), (3, 1), (5, 0), (7, 1), (10, 0)): tput("IchorLamp_Wall" if on else "IchorLamp_WallDead", k, 3.72, 2., BED + 2.3); (tlight(k, 2.95, 2., 2.4, WARM, 240) if on else None)
tput("St_CarriageDead", 3, -2.15, 1.0); tlight(3, -2.3, 1, 2.4, RED, 26, .3, "Growth"); tput("Ga_Growth_Fern", 7, 2.7, 0); tput("Ga_Growth_Fern_B", 8, -2.6, 1); tput("Ga_Growth_Fern_B", 8, 2.7, -2, s=.8); tput("Ga_Bloom", 8, 1.7, 1.6, s=.7); tlight(8, 1.7, 1.4, .9, AMBER, 22, .15, "Growth"); tput("Ga_Growth_Vine", 9, -3.5, 0, yaw=180, s=.6)
tput("Ga_Barrow", 6, .4, 0, yaw=60); tput("Ga_Litter_A", 8, 0, 0); tput("Ga_Litter_A", 7, .5, -1); tput("St_Litter_A", 4, .6, 2); tput("Crate", 5, 2.0, 0, yaw=12)
for k in (0, 3, 6, 9, 11): tput("Fx_Mist", k, 0, 0, BED, k * 47 % 180, .75)
for k in (1, 5): tput("St_Ballast", k, 0, 0, BED + .01)

# ---------------------------------------------------------------- the district's own axes
X0, Y0, HH = TRACK[DOOR]; T = math.radians(HH + 90); C, S = math.cos(T), math.sin(T); GAP = 10.
def world(x, y): a, b = y + GAP, -x; return X0 + a * C - b * S, Y0 + a * S + b * C
def local(x, y): x, y = x - X0, y - Y0; return x * S - y * C, x * C + y * S - GAP
def put(n, x=0., y=0., z=0., yaw=0., s=1):
    """yaw 0 looks back at the railway."""
    P.append((n, *world(x, y), BED + z, yaw + HH, s))
def light(x, y, z, c, w, r=.12, kind="Lamp"): L.append((*world(x, y), BED + z, c, w, r, kind))
def post(x, y, z=0., on=1, w=260):
    put("IchorLamp_Post" if on else "IchorLamp_PostDead", x, y, z)
    if on: light(x, y - .5, z + 3.3, WARM, w, .1)
def bloom(n, x, y, z, yaw=0, s=1., w=24): put(n, x, y, z, yaw, s); (light(x, y, z + .8 * s, AMBER, w, .15, "Growth") if w else None)
for n in ("Ga_Ground", "Ga_Cave", "Ga_House", "Ga_Boilers", "Fx_GardenHaze"): put(n)
put("Ga_Way", 0, 4.8 - GAP); light(0, 7.4 - GAP, 1.9, WARM, 60, .1)

# ---------------------------------------------------------------- the gates, and the park
put("In_Gate", 0, 6.4); put("Ga_Turnstile", 1.1, 5.4, 0, 0); put("Te_House_OpenB", -18.4, 8.6, 0, 0); put("Bench", 7, 5.5, 0, 0); put("Pram", 4.6, 3.6, 0, 50); put("Papers", -3, 3.4, .004)
light(-17.6, 11.6, 2.0, WARM, 50, .15, "Inside"); put("Table", -18, 11.4, .08, 12); put("Ichor_Portable", -18, 11.4, .86); put("Bed_Iron", -18.8, 14.0, 3.01, 90); put("Wardrobe", -17.6, 14.2, .08, 0)
for x, y, on in ((-2.9, 10, 1), (2.9, 15, 0), (-9.2, 25.2, 1), (9.2, 27, 1), (-2.9, 38.6, 0), (2.9, 38.6, 1), (-20, 39.6, 1), (22, 39.6, 0)): post(x, y, 0, on)
put("Ga_Fountain", POND[0], POND[1]); put("Ga_Pond", POND[0], POND[1], .10); light(0, 23.4, 1.7, AMBER, 260, .8, "Growth"); light(0, 28.8, 1.7, AMBER, 220, .8, "Growth")
for x, y, s, a in ((-3.6, 23.6, 1, 0), (2.6, 29.6, 1.2, 80), (4.2, 25.0, .8, 200), (-2.4, 30.0, .7, 140), (.6, 21.6, .9, 300)): put("Ga_Lily", x, y, .11, a, s)
for a in (20, 70, 160, 250, 340): t = math.radians(a); put("Bench", 9.0 * math.cos(t), 26 + 9.0 * math.sin(t), 0, a - 90 + 180)
put("Ga_Bandstand", -23, 27.6, 0, 60); [put("Chair" if i % 3 else "Chair_Fallen", -23 + 1.9 * math.cos(i * 1.1), 27.6 + 1.9 * math.sin(i * 1.1), .9, i * 63 + 40) for i in range(5)]; put("Papers", -23.2, 27.4, .905); light(-23, 27.6, 3.3, WARM, 160, .2)
for i in range(10): x, y = -15.6 - (i % 5) * 1.3, 21.6 - (i // 5) * 1.5; put("Chair" if i % 4 else "Chair_Fallen", x, y, 0, 170 + R.uniform(-30, 30))
# the maze: # is hedge, two metres to a letter
MAZE = ["#######.####",
        "#.....#....#",
        "#.###.####.#",
        "#.#.#......#",
        "#.#.####.###",
        "#.#...#..#.#",
        "#.###.#.##.#",
        "#.....#....#",
        "####.#######"]
MX, MY, G = 13.4, 13.4, 2.3
def bush(i, j): return 0 <= j < len(MAZE) and 0 <= i < len(MAZE[0]) and MAZE[j][i] == "#"
for j, row in enumerate(MAZE):
    for i, c in enumerate(row):
        if c != "#": continue
        x, y = MX + i * G, MY + j * G; put("Ga_Hedge_End", x, y, 0, (i * 37 + j * 91) % 360)
        if bush(i + 1, j): put("Ga_Hedge", x + G / 2, y, 0, 180 * (i % 2), .575 * 1.0)
        if bush(i, j + 1): put("Ga_Hedge", x, y + G / 2, 0, 90, .575)
put("Statue_Plinth", MX + 3 * G, MY + 3.2 * G, 0, 0, .5); bloom("Ga_Blooms", MX + 4.2 * G, MY + 5 * G, 0, 20, .8, 40); put("In_Body", MX + 10 * G, MY + 5.4 * G, 0, 10); put("Ga_Case", MX + 7.4 * G, MY + 3 * G, 0, 10); bloom("Ga_Bloom", MX + 1 * G, MY + 4 * G, 0, 0, .7, 20)
for n, x, y, a, s in (("Ga_Tree", -9.6, 12.8, 20, 1.2), ("Ga_Tree_B", -31, 17, 90, 1.3), ("Ga_Tree", -36.6, 30, 200, 1.4), ("Ga_Tree_B", 10.4, 11.2, 250, 1.1), ("Ga_Tree", -13.4, 34.8, 130, 1.1), ("Ga_Tree_B", 42, 30, 10, 1.4), ("Ga_Tree", 11.0, 37.2, 300, 1.0)): put(n, x, y, 0, a, s); light(x, y, 3.6 * s, AMBER, 60, .5, "Growth")
for n, x, y, a, s in (("Ga_Growth_Stalk", -29, 34.6, 0, 1), ("Ga_Growth_Stalk", -38.4, 22, 80, 1.2), ("Ga_Growth_Fern", -11.6, 15.6, 0, 1), ("Ga_Growth_Fern_B", -33, 20.6, 0, 1.1), ("Ga_Growth_Fern", 10.6, 33.8, 50, .9), ("Ga_Growth_Fern_B", -10.8, 37.4, 10, 1), ("Growth_Root_C", -42, 36, 60, 1.5), ("Growth_Root", 45, 22, -70, 1.5), ("Rubble", -30, 10, 0, 1.6), ("Rubble", 34, 9.4, 40, 1.6), ("Ga_Barrow", -8.6, 33.0, 200, 1), ("Tent_Plain", -27.6, 14.0, 30, 1), ("Suitcase_Open", -24.2, 11.6, 80, 1), ("Crate", -14.2, 9.2, 20, 1)): put(n, x, y, 0, a, s)
light(-27.4, 13.8, 1.7, FIRE, 40, .2); light(-41, 34.8, 1.8, RED, 90, .5, "Growth"); light(43.6, 21.6, 1.8, RED, 90, .5, "Growth")
for x, y, s, a in ((-7.4, 17.8, .9, 0), (-30.6, 36.8, 1.1, 40), (-39.6, 26.4, 1, 0), (6.8, 12.0, .8, 100)): bloom("Ga_Blooms", x, y, 0, a, s, 46)

# ---------------------------------------------------------------- the terrace
for a, b in ((-29.6, -5.4), (5.4, 29.6), (-41.4, -33.4), (33.4, 41.4)):
    m = int((b - a) / 4)
    for i in range(m): put("Ga_Balustrade", a + (b - a) * (i + .5) / m, EDGE - .1, UP + .08)
for x in (-5.2, 5.2, -29.8, 29.8): put("Ga_Urn", x, EDGE + .7, UP); light(x, EDGE + .5, UP + 2.0, AMBER, 34, .15, "Growth")
for x, on in ((-14, 1), (14, 1), (-26, 0), (26, 1)): post(x, 49.4, UP, on)
put("Bench", -9, 50.6, UP); put("Bench", 19, 51.7, UP); put("Statue_Plinth", -20, 49.6, UP, 0, .6); bloom("Ga_Bloom", -20, 49.6, UP + .9, 0, 1, 30)
for x, y, a in ((-25.4, 53.5, 0), (13.8, 53.5, 0), (24, 53.5, 0), (-15, 53.6, 0)): put("Ga_Growth_Vine", x, y, UP, a, .9)

# ---------------------------------------------------------------- the glasshouse
F = UP + .045
put("Ga_Growth_Palm", 0, MID, UP + .5); put("Ga_Sacs", 0, MID, UP + .5); light(1.6, MID - 1.8, UP + 9.4, AMBER, 700, 1.2, "Growth"); light(-1.6, MID + 1.2, UP + 6.6, AMBER, 420, .9, "Growth"); light(1.3, MID - 1.6, UP + 3.6, AMBER, 200, .6, "Growth"); light(0, MID, UP + 15.4, COLD, 500, 1.4, "Ambient")
KINDS = ("Ga_Growth_Fern", "Ga_Growth_Stalk", "Ga_Blooms", "Ga_Growth_Fern_B", "Ga_Blooms", "Ga_Growth_Fern")
for i, (x, y) in enumerate(BEDS):
    for j, dx in enumerate((-.95, .95)):
        n = KINDS[(i * 2 + j) % 6]; yy = y + .3 * (-1) ** (i + j)
        if n == "Ga_Blooms": bloom(n, x + dx, yy, UP + .48, i * 50, .85, 60)
        else: put(n, x + dx, yy, UP + .46, i * 77 % 360, .9)
for i in range(7): t = 2 * math.pi * i / 7 + .3; (bloom("Ga_Bloom", 2.7 * math.cos(t), MID + 2.7 * math.sin(t), UP + .5, i * 40, .75, 26) if i % 2 else put("Ga_Growth_Fern_B", 2.7 * math.cos(t), MID + 2.7 * math.sin(t), UP + .48, i * 40, .6))
put("Ga_Bench", 8.9, MID - 8.4, F, -90); put("Ga_Case", -8.6, MID - 8.8, F, 90); put("Ga_Case", -8.75, MID + 8.9, UP + GALLERY, 0, .9); put("Chair_Fallen", -6.4, MID - 6.6, F, 40); put("Ga_Case", 25.8, MID - 4.4, F, -90); put("Ga_Barrow", 17.4, MID + .6, F, 74); put("In_Body", 21.4, MID - .7, F, 80); put("Suitcase_Open", -14.6, MID - .9, F, 20); put("Ga_Cupboard", 25.7, MID + 4.4, F, -90); put("Table", -5.6, MID - 8.6, F, 4); put("Ichor_Portable", -5.6, MID - 8.6, F + .78); light(-5.6, MID - 8.6, F + 1.8, WARM, 90, .15, "Inside")
for x in (-20.6, -13.6, 13.6, 20.6): on = x in (-13.6, 20.6); put("Ichor_Ceiling" if on else "Ichor_CeilingDead", x, MID, UP + 8.2); (light(x, MID, UP + 7.2, WARM, 200, .1, "Inside") if on else None)
for x, y, a in ((-17.4, MID + 6.7, 0), (19, MID + 6.7, 0)): put("Ga_Growth_Vine", x, y, F, a, .8)

# ---------------------------------------------------------------- the boiler room, and the yard behind
B = DOWN; light(-20.4, 60.2, B + 1.0, FIRE, 150, .3, "Inside"); light(-14, 68.6, B + 2.3, WARM, 90, .1, "Inside"); put("IchorLamp_Wall", -14, 70.36, B + 1.9); put("Ga_Cupboard", -24.72, 66.8, B, 90); put("Workbench", -21.8, 69.5, B, 0, .9); put("Coal_Bin", -13.2, 61.6, B, -90); put("Chair", -18.4, 62.0, B, 200); put("Ga_Barrow", -16.2, 66.2, B, 130); put("St_Coal", -17, 63.8, B + .005); put("Growth_Root_B", -12.6, 58.4, B, -90, .5)
put("Ga_Shed", 12, 77, UP, 0); put("Ga_Bench", 10.6, 80.3, UP + .04, 0); put("Ga_Bench", 14.3, 78.8, UP + .04, -90); put("Ga_Case", 9.7, 78.6, UP + .04, 90); light(12, 79, UP + 2.1, WARM, 90, .12, "Inside"); put("Ga_Litter_B", 12, 78.4, UP + .04, 0, .7)
for i, (x, y) in enumerate(((-2, 78), (-2, 81), (3, 78), (3, 81), (-7, 81), (-7, 84))): put("Ga_Frame", x, y, UP, 4 * (-1) ** i); light(x, y - .2, UP + .9, AMBER, 24, .2, "Growth")
for n, x, y, a, s in (("Ga_Tree", 24, 80, 0, 1.2), ("Ga_Tree_B", -32, 74, 120, 1.3), ("Ga_Growth_Stalk", 34, 64, 0, 1.2), ("Ga_Growth_Stalk", -28.4, 82, 40, 1), ("Growth_Root", 6, 89.6, 180, 1.6), ("Growth_Root_D", -38, 62, 90, 1.4), ("Coal_Bin", -21.8, 73.4, 0, 1), ("Barrel", -15.6, 72.4, 0, 1), ("Barrel", -15.0, 73.2, 0, 1), ("Ga_Barrow", 6.4, 76.2, 20, 1), ("Crate", 16.4, 76.0, 20, 1), ("Rubble", 38, 72, 0, 1.8), ("Bed_Iron", 32.4, 56.6, 40, 1), ("Tent_Plain", 34.0, 54.0, -40, 1)): put(n, x, y, UP, a, s)
light(6, 88.0, UP + 1.8, RED, 120, .5, "Growth"); light(-36.4, 62, UP + 1.8, RED, 90, .5, "Growth"); light(34, 54.2, UP + 1.7, FIRE, 40, .2); light(24, 80, UP + 4, AMBER, 60, .5, "Growth"); post(-10.4, 74.4, UP, 1); post(18.4, 74.2, UP, 0)
for x, y, s, a in ((-34.6, 66, 1.1, 0), (28.6, 71.6, 1, 60), (-23, 84, .9, 20), (31, 76, .8, 200)): bloom("Ga_Blooms", x, y, UP, a, s, 46)

# ---------------------------------------------------------------- leaves, smoke, light
def strew(names, x0, x1, y0, y1, n, z, apart=3.2, clear=()):
    """n flat pieces over a rectangle, never two on top of each other."""
    got = []
    for _ in range(n * 30):
        a, b = R.uniform(x0, x1), R.uniform(y0, y1)
        if len(got) < n and all(math.dist((a, b), q) > apart for q in got) and all(math.dist((a, b), q[:2]) > q[2] for q in clear): got.append((a, b)); put(names[len(got) % len(names)], a, b, z + .004, R.uniform(0, 360))
pond = ((POND[0], POND[1], 8.5),)
strew(("Ga_Litter_A", "Papers", "Ga_Litter_A"), -34, 10, 8, 40, 26, 0, clear=pond + ((-18.4, 11.6, 5), (-23, 27.6, 5))); strew(("Ga_Litter_A",), 14, 38, 14, 32, 9, 0); strew(("Ga_Litter_A", "Ga_Litter_B"), -30, 30, 48, 51, 9, UP); strew(("Ga_Litter_A", "St_Litter_B"), -30, 32, 73, 86, 10, UP, clear=((-18.2, 74, 5), (12, 79, 4)))
for q in (-1, 1): strew(("Ga_Litter_B", "Ga_Litter_A"), *sorted((q * 11, q * 21)), MID - .7, MID + .7, 3, F)
strew(("Ga_Litter_B", "Ga_Litter_A"), -7, 7, MID - 8, MID - 5, 4, F)
for x, y, z in ((0, 3, 0), (-16, 18, 0), (12, 20, 0), (0, 26, .2), (28, 26, 0), (-30, 30, 0), (0, 42, 0), (-20, 61, UP), (18, 61, UP), (0, 80, UP), (34, 66, UP), (-34, 70, UP), (-18, 64, B)): put("Fx_Mist", x, y, z, (x * 47 + y * 13) % 180)
for x, y, z in ((-3, 24, .1), (4.6, 65, UP), (-22, 78, UP)): put("Fx_Steam", x, y, z, x * 53 % 180)
for x, y, z in ((38, 44, 3), (-40, 52, 5)): put("Fx_Plume", x, y, z, x * 37 % 90)
put("Fx_Ash", -10, 20, 0); put("Fx_Ash", 0, 61, UP); put("Fx_Ash", 22, 34, 0)
put("St_Growth", 40, 82, UP - 1, 60, 1.); put("St_Sacs", 40, 82, UP - 1, 60, 1.); light(38, 79, 4, (1, .34, .13), 280, .5, "Growth"); light(38, 79, 10, (1, .34, .13), 420, .5, "Growth")
light(0, 14, 25, COLD, 4600, 5, "Cave"); light(-30, 40, 29, (1, .34, .16), 3000, 5, "Cave"); light(30, 56, 30, (1, .32, .15), 3000, 5, "Cave"); light(0, 80, 28, COLD, 3600, 5, "Cave")
light(0, 12, 9, COLD, 1500, 6, "Ambient"); light(-26, 30, 9, COLD, 900, 6, "Ambient"); light(24, 34, 10, COLD, 1100, 6, "Ambient"); light(0, 84, 10, COLD, 1300, 6, "Ambient")

def cam(a, b, lens): return ((*world(a[0], a[1]), BED + a[2]), (*world(b[0], b[1]), BED + b[2]), lens)
CAMS = {"g_gate": cam((-1.2, 2.4, 1.7), (1, 40, 6.5), 17), "g_pond": cam((-7.6, 15.4, 1.7), (3, 50, 6), 17), "g_house": cam((-9, 41.4, 1.75), (4, 58, 9), 14), "g_inside": cam((8.0, MID - 9, F + 1.7), (-3, MID + 2, UP + 5.6), 13), "g_wing": cam((10.6, MID + .6, F + 1.7), (26, MID - .6, UP + 2.4), 15), "g_gallery": cam((8.7, MID + 7.4, UP + GALLERY + 1.7), (-2, MID - 3, UP + 4.6), 13), "g_maze": cam((MX + 5 * G, MY + 7 * G, 1.7), (MX + 1 * G, MY + 6.6 * G, 1.4), 16),
        "g_boilers": cam((-15, 69.6, B + 1.7), (-20.6, 57, B + 1.2), 15), "g_yard": cam((-6, 88, UP + 1.7), (2, 64, 9), 16), "g_band": cam((-14, 20, 1.7), (-24, 28.6, 2.6), 18), "g_line": cam((*local(*on_line(7, -.8, -3)[:2]), 1.75), (*local(*on_line(9, 1.5)[:2]), 1.4), 18)}
PLACES = {"gates": (0, 3, 0), "park": (-12, 24, 0), "bandstand": (-23, 28, .9), "keeper's cottage, upstairs": (-19, 10.4, 3), "maze, in at the front": (MX + 4 * G, MY + 8 * G, 0), "maze, middle": (MX + 3 * G, MY + 4 * G, 0), "maze, far corner": (MX + 10 * G, MY + 7 * G, 0), "terrace": (0, 49, UP), "terrace, one side": (-31.5, 49, UP), "terrace, other side": (31.5, 49, UP), "glasshouse, centre": (-6, MID - 5, F), "glasshouse, one end": (-26, MID, F), "glasshouse, other end": (26, MID, F), "gallery, front": (0, MID - 8.8, UP + GALLERY), "gallery, back": (8.6, MID + 8, UP + GALLERY), "boiler room": (-18.6, 64.6, B), "yard behind": (0, 75, UP), "potting shed": (12, 78.4, UP), "far side": (0, 87, UP)}
PLACES = {"Gardens: " + n: (*world(x, y), BED + z) for n, (x, y, z) in PLACES.items()}
PLACES.update({"Gardens: line, at the door": (*on_line(DOOR)[:2], BED), "Gardens: line, near the Infirmary": (*on_line(0)[:2], BED)})
def inside(x, y, z):
    a, b = local(x, y)
    if z < -2.5 and any(math.dist((x, y), q[:2]) < 5.8 for q in TRACK): return True
    return 3.5 < b + GAP < 10.5 and abs(a) < 1.6 or 5.3 - GAP < b < 94 and abs(a) < 56
def in_hall(x, y, z): a, b = local(x, y); return abs(a) < WING and abs(b - MID) < HALF and z - BED < 12
