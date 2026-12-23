"""The Terraces, the fourth district of the ring: five rows of slum houses standing on each other's shoulders up the wall of a cave, with a green and a lodging
house at the top. The gut, an open drain, runs down the middle, and rope bridges cross it. The railway goes by at the bottom.
Laid out in its own axes: a runs uphill from the railway, b along the lanes, z up from the yard. lantern_row.py adds it to the map."""
import math, random
import exchange as EX
from terraces_kit import W, D, H, GUT, FRONTS, EDGES, gut
WARM, FIRE, RED, COLD = (1, .47, .17), (1, .38, .11), (1, .09, .05), (.42, .58, .72)
P, L = [], []; R = random.Random(21); BED = EX.BED

# ---------------------------------------------------------------- the line, on from the Exchange
TURN, DOOR, N = 1.5, 9, 12
TRACK, at, head = [], [*EX.at], math.degrees(math.atan2(EX.at[1] - EX.TRACK[-1][1], EX.at[0] - EX.TRACK[-1][0]))
for i in range(N):
    t = math.radians(head - TURN * (i + .5)); TRACK.append((at[0] + 4 * math.cos(t), at[1] + 4 * math.sin(t), math.degrees(t))); at = [at[0] + 8 * math.cos(t), at[1] + 8 * math.sin(t)]
def on_line(k, v=0., du=0.): x, y, h = TRACK[k]; t = math.radians(h); return x + du * math.cos(t) - v * math.sin(t), y + du * math.sin(t) + v * math.cos(t), h
def tput(n, k, v=0., du=0., z=BED, yaw=0., s=1): x, y, h = on_line(k, v, du); P.append((n, x, y, z, h + yaw, s))
def tlight(k, v, du, z, c, w, r=.1, kind="Lamp"): x, y, _ = on_line(k, v, du); L.append((x, y, BED + z, c, w, r, kind))
for k in range(N): tput("St_TunnelDoor" if k == DOOR else "St_Tunnel", k, yaw=180 if k == DOOR else 0)  # (this door is on the side away from the core)
tput("St_TunnelEnd", N - 1, 0, 3.4, yaw=-90); tput("Rubble", N - 1, 1.4, 1.6, s=1.8, yaw=30); tput("Rubble", N - 1, -1.6, 2.2, s=1.5); tput("Growth_Root", N - 1, 0, 3.0, yaw=-90, s=1.2); tlight(N - 1, 0, -.4, 1.7, RED, 70, .5, "Growth")
for k, on in ((1, 1), (3, 0), (5, 1), (7, 0), (10, 1)): tput("IchorLamp_Wall" if on else "IchorLamp_WallDead", k, 3.72, 2., BED + 2.3); (tlight(k, 2.95, 2., 2.4, WARM, 240) if on else None)
tput("St_CarriageDead", 4, -2.15, 1.0); tlight(4, -2.3, 1, 2.4, RED, 26, .3, "Growth"); tput("Growth_Root", 2, 3.6, 0, s=.8); tput("St_Luggage_B", 6, -.2, 1, yaw=70); tput("St_Litter_A", 7, 0, 0); tput("St_Litter_B", 2, .3, 1); tput("Crate", 8, -2.4, 0, yaw=12)
for k in (0, 3, 6, 9, 11): tput("Fx_Mist", k, 0, 0, BED, k * 47 % 180, .75)
for k in (1, 5, 8): tput("St_Ballast", k, 0, 0, BED + .01)

# ---------------------------------------------------------------- the district's own axes: a outwards from the core, through the door
X0, Y0, HH = TRACK[DOOR]; T = math.radians(HH + 90); C, S = math.cos(T), math.sin(T)
def world(a, b): return X0 + a * C - b * S, Y0 + a * S + b * C
def local(x, y): x, y = x - X0, y - Y0; return x * C + y * S, -x * S + y * C
def put(n, a, b=0., z=0., yaw=0., s=1):
    """yaw 0 looks back down the hill, at the railway."""
    P.append((n, *world(a, b), BED + z, yaw + HH, s))
def light(a, b, z, c, w, r=.12, kind="Lamp"): L.append((*world(a, b), BED + z, c, w, r, kind))
def lamp(a, b, z, yaw=0, on=1, w=200):
    put("IchorLamp_Wall" if on else "IchorLamp_WallDead", a, b, z, yaw)
    if on: light(a - .8, b, z + .1, WARM, w, .09)
def hang(a, b, z, w): put("Ichor_Ceiling" if w else "Ichor_CeilingDead", a, b, z); (light(a, b, z - .92, WARM, w, .08, "Inside") if w else None)
put("Te_Way", 4.8); light(7.4, 0, 1.9, WARM, 50, .1); put("Te_Ground", 10); put("Te_Cave", 10); put("Fx_TerraceHaze", 10)

# ---------------------------------------------------------------- the rows. Each half of each row, outwards from the gut. T through house, t the brick one, O open, o brick, X shut, x brick, L lit, H three storeys, h lit, K shack, R ruin, S steps
ROWS = [("TSLOx", "oHSRK"), ("OhStK", "LTSoL"), ("KHSOL", "RSthO"), ("oLKSh", "HTSKo"), ("SRtOL", "SoLTh")]
KIND = dict(T="Te_House_Through", t="Te_House_ThroughB", O="Te_House_Open", o="Te_House_OpenB", X="Te_House_Shut", x="Te_House_ShutB", L="Te_House_Lit", H="Te_House_Tall", h="Te_House_TallLit", K="Te_Shack", R="Te_Ruin", S="Te_Steps")
OPEN, STEPS, ends, G_ = [], [], [], EDGES[4]
for k, row in enumerate(ROWS):
    for q, half in zip((1, -1), row):
        b = GUT + .5
        for c in half:
            w = 2.3 if c == "S" else W + .04; m = q * (b + w / 2); put(KIND[c], FRONTS[k] + (1.1 if c == "S" else 0), m, H * k)
            if c in "TtOoKR": OPEN.append((c, k, m))
            if c == "S": STEPS.append((k, m))
            if c in "Hh" : light(FRONTS[k] - 1.2, m, H * k + 7.2, WARM, 40, .2) if c == "h" else None
            if c == "L": light(FRONTS[k] - 1.4, m - 1.3, H * k + 4.5, WARM, 60, .2)
            b += w
        ends.append((k, q, b))
        for j in range(3): put("Railing", EDGES[k] + .1, q * (b + 1.1 + 2 * j), H * (k + 1), 0)
# where the hill runs out they built on stilts, up the walls of the cave: nobody can get to these
for i, (a, q, z, n) in enumerate(((25, 1, 10, "ShutB"), (24, -1, 11.5, "TallLit"), (33, 1, 16, "Lit"), (35, -1, 14.5, "Shut"), (43, 1, 14.5, "TallLit"), (45, -1, 19, "Lit"), (53, 1, 21, "Shut"), (55, -1, 18.5, "TallLit"), (64, 1, 23, "Lit"), (66, -1, 24, "Shut"), (39, 1, 25, "Lit"), (30, -1, 21, "Lit"))):
    y = 90 * q; b = q * (35.0 - .10 * max(0, z - 12) ** 1.3 - .012 * (a - 48) ** 2); put("Te_Stilts", a, b, z, y); put("Te_House_" + n, a, b, z, y)
    if "Lit" in n: light(a, b - q * 1.4, z + 4.6, WARM, 70, .2)
for i, (b, z, n) in enumerate(((-15, 27, "Lit"), (-6, 31, "TallLit"), (4, 27.5, "Shut"), (13, 30, "Lit"))): a = G_ + 9 + (30 - z) * .6; put("Te_Stilts", a, b, z, 0); put("Te_House_" + n, a, b, z, 0); light(a - 1.4, b, z + 4.6, WARM, 80, .2) if "Lit" in n else None
# rope bridges carry the lanes over the gut, but not all of them
for k in (0, 2, 3): put("Te_Bridge", EDGES[k] + 2, 0, H * (k + 1), 0)
put("Planks_Fallen", G_ + 5.6, -3.4, H * 5, 30, 1.2)

# ---------------------------------------------------------------- indoors
def room(k, m, up, x, y, n, yaw=0., s=1, z=0.):
    """Something in a house: x across its front (as you look at it from the lane, from the left), y in from the door."""
    put(n, FRONTS[k] + y, m - x, H * k + (H if up else .07) + z + .005, yaw, s)
SETS = [[(0, .6, 5.5, "Bed_Iron", 90), (0, 0, 2.6, "Table", 12), (0, .2, 3.7, "Chair", 80), (1, 1.2, 5.55, "Bed_Iron", 90), (1, .8, 1.2, "Suitcase_Open", 40)],
        [(0, .4, 3.0, "Table", 80), (0, .5, 4.4, "Chair_Fallen", 30), (0, .3, 5.55, "Shelf_Goods", 0), (1, 1.6, 1.4, "Wardrobe", -90), (1, .6, 5.2, "Bed_Iron", 90)],
        [(0, .7, 5.7, "Wardrobe", 0), (0, .2, 2.8, "Bench", 90), (1, .9, 1.2, "Table", 5), (1, 1.2, 5.55, "Bed_Iron", 90), (1, 1.7, 2.8, "Suitcase_Open", -90)],
        [(0, .3, 5.4, "Bed_Iron", 90), (0, .6, 2.4, "Crate", 20), (0, 1.7, 2.1, "Barrel", 0), (1, .9, 1.3, "Bed_Iron", 90), (1, 1.4, 5.7, "Wardrobe", 0)]]
for i, (c, k, m) in enumerate(OPEN):
    if c == "R": light(FRONTS[k] + 4.6, m + 1, H * k + 1.8, RED, 80, .5, "Growth"); continue
    if c == "K": room(k, m, 0, -1.5, 5.0, "Bed_Iron", 0); room(k, m, 0, .4, 4.6, "Table", 8); room(k, m, 0, 1.8, 5.6, "Crate", 10, .9); room(k, m, 0, 0, 3.0, "St_Litter_B", 30, .8); continue
    for up, x, y, n, a in SETS[i % 4]:
        if c in "Tt" and up and y > 4.4: x, y, a = 1.5, 2.6, 0  # (leave the way to the back door clear)
        if c in "Tt" and up and n == "Wardrobe" and y < 2: continue
        room(k, m, up, x, y, n, a)
    room(k, m, 0, .3, 3.4, ("St_Litter_B", "Papers", "St_Litter_A")[i % 3], 50 * i, .8)
    if i % 3 != 1: x = .4; put("Ichor_Portable", FRONTS[k] + 2.7, m - x * .3, H * k + .86, 0) if i % 4 == 0 else None; light(FRONTS[k] + 3.0, m - .4, H * k + 2.1, WARM, 45, .15, "Inside")
    else: light(FRONTS[k] + 3.4, m - .4, H * k + H + 1.9, WARM, 40, .15, "Inside")

# ---------------------------------------------------------------- the yard, and the green at the top
G = EDGES[4]; Z = H * 5
put("Te_Pump", 15.4, 5.4, 0, 90); put("Stall_Provisions", 13.4, 14.5, 0, 160); put("Tent_Plain", 14.6, -13.5, 0, 25); light(13.4, 14.4, 2.2, WARM, 50, .1); light(14.6, -13.4, 1.7, FIRE, 40, .2)
for n, a, b, y, s in (("Crate", 11.6, 6.8, 10, 1.1), ("Crate", 13.0, 7.4, 40, .8), ("Barrel", 11.8, -6.4, 0, 1), ("Barrel", 12.7, -6.8, 0, 1), ("Bench", 17.8, -7.4, 0, 1), ("Pram", 19.0, 10.6, 60, 1), ("St_Luggage_B", 13.8, -3.6, 40, 1), ("Coal_Bin", 20.6, -20.4, 0, 1), ("Table", 16.8, -17.2, 20, 1), ("Chair_Fallen", 16.0, -18.4, 70, 1), ("Rubble", 14.6, 22.4, 0, 1.4), ("Rubble", 20, 27, 40, 1.6), ("Rubble", 17, -26, 0, 1.6), ("St_Hoarding", 12.6, 10.2, 200, 1)): put(n, a, b, 0, y, s)
put("Te_Doss", G + 9.5, 0, Z + .02); lamp(G + 9.4, 0, Z + 2.9, 0, 1, 240); hang(G + 12, -4.4, Z + 6.0, 90); hang(G + 12, 4.6, Z + 6.0, 0); light(G + 15, 0, Z + 5.0, WARM, 90, .2, "Inside"); put("Ichor_Portable", G + 11.6, .5, Z + .86); light(G + 11.7, .5, Z + 1.9, WARM, 150, .15, "Inside")
for n, a, b, y, s in (("Table", 11.6, 0, 6, 1), ("Bench", 12.6, .2, 0, 1), ("Suitcase_Open", 11.4, -2.8, 40, 1), ("St_Luggage_A", 11.0, 2.9, 180, .9), ("St_Litter_B", 12.4, -4.6, 0, 1)): put(n, G + a, b, Z + .09, y, s)
for n, a, b, y in (("Wardrobe", 16.6, 6.4, 0), ("Bed_Iron", 15.4, 3.4, 90), ("Bed_Iron", 15.4, .4, 90), ("Suitcase_Open", 15.2, -2.2, 60), ("Chair", 14.8, -4.8, 30)): put(n, G + a, b, Z + 3.42, y)
put("Te_Shaft", G + 6, 23, Z, 90); light(G + 6, 24.8, Z + 3.4, WARM, 60, .1, "Inside"); put("Tent", G + 5.4, 14.4, Z, -20); put("Bench", G + 7.4, -9.6, Z, 0); put("Barrel", G + 8.6, 9.0, Z); put("Crate", G + 8.4, -10.8, Z, 12); put("Growth_Root", G + 12, -14.6, Z, 60, 1.5); light(G + 10, -12.8, Z + 1.8, RED, 90, .5, "Growth"); light(G + 5.4, 14.2, Z + 1.8, FIRE, 40, .2)
put("St_Growth", 70, -12.5, Z - 1, 60, .8); put("St_Sacs", 70, -12.5, Z - 1, 60, .8); light(68.4, -10.6, Z + 2.6, (1, .30, .12), 260, .5, "Growth"); light(68.6, -11, Z + 7, (1, .30, .12), 380, .5, "Growth")

# ---------------------------------------------------------------- washing, lamps, litter, smoke
for k in range(5):
    for j, (b, turn) in enumerate(((8.6, 82), (-11.4, 97), (17.5, 90), (-21.6, 84))):
        if (k + j) % 5 != 4: put("Te_Washing_A", FRONTS[k] - 2.2, b, H * k + 4.7 + .25 * (j % 2), turn, .72)
for a, b, z, n in ((31, 0, 8.4, "B"), (45, .4, 11.6, "B"), (55, -.6, 15.6, "B"), (24, 0, 5.4, "B"), (66, 0, 17.0, "B")): put("Te_Washing_" + n, a, b, z, 4, 1)
for n, a, b, y, s in (("Rubble", 27, 2.6, 0, 1), ("Barrel", 24.4, -3.2, 30, 1), ("Rubble", 38, -2.8, 70, 1.3), ("Crate", 25.2, 3.0, 20, 1), ("Rubble", 53.6, 2.4, 10, 1.2), ("Planks_Fallen", 23.4, 1.6, 40, 1)): put(n, a, b, gut(a) - .02, y, s)
for a, q in ((29.4, 1), (47, -1), (57.6, 1)): put("Growth_Root", a, q * 3.9, gut(a), 90 * q, .5)
for k, b, on in ((0, 7.05, 1), (0, -17.2, 1), (0, 20.6, 0), (0, 25.6, 1), (0, -7.0, 1), (1, 7.0, 1), (2, 20.2, 1), (2, -13.6, 1), (3, -24, 1), (4, 9.2, 1), (1, 14.6, 1), (1, -9.6, 1), (1, 25.4, 1), (2, 9.6, 1), (2, -21.8, 1), (3, 19.6, 0), (3, -14.6, 1), (3, 9.6, 1), (4, -12, 0), (4, 17, 1)): lamp(FRONTS[k] - .02, b, H * k + 2.62, 0, on)
def strew(names, a0, a1, b0, b1, n, z, apart=3.2):
    """n flat pieces over a rectangle, never two on top of each other."""
    got = []
    for _ in range(n * 30):
        a, b = R.uniform(a0, a1), R.uniform(b0, b1)
        if len(got) < n and all(math.dist((a, b), q) > apart for q in got): got.append((a, b)); put(names[len(got) % len(names)], a, b, z + .002, R.uniform(0, 360))
strew(("St_Litter_B", "St_Litter_C", "Papers", "St_Coal"), 11.5, 20.5, -24, 24, 12, 0)
for k in range(1, 5):
    for q in (-1, 1): strew(("St_Litter_B", "St_Litter_C", "St_Coal")[::q], EDGES[k - 1] + 1.6, EDGES[k - 1] + 2.4, *sorted((q * 6, q * 25)), 4, H * k)
strew(("St_Litter_B", "St_Litter_C"), G + 1.6, G + 7.4, -9, 22, 6, Z)
for k, b in ((1, 27.6), (2, -28), (3, 27), (1, -29), (2, 28.6), (3, -28)): put("Rubble", EDGES[k - 1] + 2.4, b, H * k, b * 7 % 180, 1.4)
for a, b, z in ((14, -8, 0), (17, 12, 0), (24, 0, 0), (36, 0, gut(36)), (30, 15, 3), (30.4, -17, 3), (41, 14, 6), (41, -12, 6), (51, 18, 9), (51.4, -16, 9), (62, 12, 12), (72, 4, 15), (74, -8, 15)): put("Fx_Mist", a, b, z, (a * 47 + b * 13) % 180)
for a, b, z in ((13, 3, 0), (33, 1.8, gut(33)), (48, -1.6, gut(48)), (40.6, 20, 6)): put("Fx_Steam", a, b, z, a * 53 % 180)
for a, b, z in ((20, 26, 6), (52, -30, 14), (78, 24, 18)): put("Fx_Plume", a, b, z, a * 37 % 90)
for a, b, z in ((22, 0, 0), (52, 0, 8)): put("Fx_Ash", a, b, z)
light(16, 0, 26, COLD, 5000, 5, "Cave"); light(40, 14, 32, (1, .30, .15), 2600, 5, "Cave"); light(62, -10, 38, (1, .34, .16), 3200, 5, "Cave"); light(74, 16, 36, COLD, 3400, 5, "Cave")
light(18, 0, 9, COLD, 1500, 6, "Ambient"); light(42, 0, 18, COLD, 1800, 6, "Ambient"); light(66, 0, 25, COLD, 1500, 6, "Ambient")

def cam(a, b, lens): return ((*world(a[0], a[1]), BED + a[2]), (*world(b[0], b[1]), BED + b[2]), lens)
CAMS = {"t_yard": cam((11, 1.5, 1.7), (40, 0, 11), 16), "t_down": cam((G + 3, 6, Z + 1.7), (20, -2, 5), 16), "t_bridge": cam((EDGES[2] + 2, 8.5, 10.7), (EDGES[2] + 3, -12, 11.0), 18), "t_lane": cam((EDGES[0] + 2.2, 6, 4.7), (EDGES[0] + 2.6, 26, 5.4), 18), "t_gut": cam((24, .5, 1.7), (60, 0, 13), 17), "t_ark": cam((G + 1.2, 11, Z + 1.7), (G + 11, -1, Z + 3.4), 18), "t_inark": cam((G + 10.2, 6.8, Z + 1.75), (G + 15, -3, Z + 2.2), 15)}
PLACES = {"yard": (14, 0, 0), "gut, half way": (48, 0, gut(48)), "green": (G + 4, 4, Z), "the air shaft": (G + 6, 24.6, Z), "the Ark": (G + 11.6, 1.5, Z + .1), "the Ark, loft": (G + 15.4, -3.6, Z + 3.4)}
for k in range(1, 5): PLACES.update({f"lane {k}, one side": (EDGES[k - 1] + 2, 14, H * k), f"lane {k}, other side": (EDGES[k - 1] + 2, -14, H * k)})
for c, k, m in OPEN:
    if c in "TtOo": PLACES[f"house {k} {m:.0f}, upstairs"] = (FRONTS[k] + 1.4, m - .6, H * (k + 1))
PLACES = {"Terraces: " + n: (*world(a, b), BED + z) for n, (a, b, z) in PLACES.items()}
PLACES.update({"Terraces: line, at the door": (*on_line(DOOR)[:2], BED), "Terraces: line, near the Exchange": (*on_line(0)[:2], BED)})
def inside(x, y, z):
    a, b = local(x, y)
    if a < 5 and z < -2.5 and any(math.dist((x, y), q[:2]) < 5.8 for q in TRACK): return True
    return 3.5 < a < 10.5 and abs(b) < 1.6 or 5.3 < a < 98 and abs(b) < 46
def in_hall(x, y, z): a, b = local(x, y); return False
