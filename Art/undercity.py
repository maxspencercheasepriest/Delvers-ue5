"""Below Lantern Row: the mine that runs off the bottom of the pit, and the old sewer that joins the pit, the mine and the river.
World axes, metres. lantern_row.py adds it to the map; kit.py hews the mine's rock from CAVES and DRIFTS."""
import math, random
P, L, CAMS = [], [], {}; R = random.Random(5)
WARM, FIRE, RED, SICK, COLD = (1, .47, .17), (1, .38, .11), (1, .09, .05), (.55, .80, .42), (.42, .58, .72)
def put(n, x, y=0, z=0, yaw=0, s=1): P.append((n, x, y, z, yaw, s))
def light(x, y, z, c, w, r=.12, kind="Lamp"): L.append((x, y, z, c, w, r, kind))
def cam(a, b, lens): return (a, b, lens)

# ---------------------------------------------------------------- the mine
#        chambers: middle, floor, how wide, how high
CAVES = {"hub": (-112, -2, -8, 7.5, 6.0), "workings": (-106, 42, -12, 8.5, 6.5), "gallery": (-72, 44, -10, 6.5, 4.8), "nest": (-124, -30, -16, 6.0, 4.6), "heart": (-98, -50, -25, 15.5, 14.0), "cut": (-60, -40, -15, 5.5, 4.4)}
#        tunnels: how wide (radius), then the line of the floor
DRIFTS = {"way in": (2.15, [(-89.4, -2, -8), (-94, -2, -8), (-100, -2.6, -8), (-106, -2, -8), (-112, -2, -8)]),
          "north": (2.0, [(-112, -2, -8), (-113, 5, -8), (-117, 14, -9), (-114, 24, -10.6), (-109, 33, -12), (-106, 42, -12)]),
          "seam": (2.0, [(-106, 42, -12), (-97, 45, -12), (-89, 50, -11.4), (-80, 47, -10.4), (-72, 44, -10)]),
          "short cut": (1.9, [(-113, 9, -8.3), (-104, 13, -8.6), (-95, 21, -9.2), (-86, 30, -9.8), (-78, 39, -10), (-72, 44, -10)]),
          "back way": (2.0, [(-72, 44, -10), (-68, 36, -10), (-71, 27, -9.2), (-67, 19, -8), (-67, 12.4, -8)]),
          "south": (2.0, [(-112, -2, -8), (-116, -9, -8.4), (-122, -17, -11.5), (-125, -24, -15), (-124, -30, -16)]),
          "down": (2.1, [(-124, -30, -16), (-128, -38, -18), (-125, -48, -21.5), (-118, -54, -24.6), (-110, -53, -25), (-98, -50, -25)]),
          "crawl": (1.8, [(-124, -30, -16), (-115, -29, -17.4), (-107, -33, -21), (-103, -38.5, -24.4), (-100, -44, -25)]),
          "up": (2.0, [(-98, -50, -25), (-86, -54, -25), (-79, -53, -23), (-70, -48, -18.8), (-64, -43, -15.6), (-60, -40, -15)]),
          "to the sewer": (2.0, [(-60, -40, -15), (-53, -36, -14), (-48, -30, -11.4), (-45, -22, -8.4), (-45, -17, -8), (-45, -12.7, -8)])}
MOUTHS = {(-89.6, -2, -8): 4.2, (-67, 12.7, -8): 4.2, (-45, -13, -8): 1.95}  # where it opens into something built, and how wide it has to be there
def line(pts, step=.5):
    """Smooth line through the points, about one step apart."""
    e = [[2 * a - b for a, b in zip(pts[0], pts[1])]] + [list(q) for q in pts] + [[2 * a - b for a, b in zip(pts[-1], pts[-2])]]; out = []
    for a, b, c, d in zip(e, e[1:], e[2:], e[3:]):
        k = max(1, int(math.dist(b, c) / step))
        for i in range(k): t = i / k; out.append(tuple(.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3) for p, q, r, s in zip(a, b, c, d)))
    return out + [tuple(pts[-1])]
LINES = {n: (r, line(q)) for n, (r, q) in DRIFTS.items()}
def in_cave(x, y, more=0.): return any(math.hypot(x - a, y - b) < r + more for a, b, z, r, h in CAVES.values())
def along(name, every, start=0., clear=.6):
    """Places down a tunnel, outside the chambers: x, y, floor, heading."""
    q = LINES[name][1]; run, due = 0., start
    for a, b in zip(q, q[1:]):
        run += math.dist(a, b)
        if run >= due:
            due += every
            if not in_cave(b[0], b[1], clear): yield b[0], b[1], b[2], math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), abs(b[2] - a[2]) / max(.01, math.dist(a, b))
put("Mine_Rock", 0); k = 0
for name in DRIFTS:  # props, with a lamp left burning on about one in three
    for x, y, z, a, slope in along(name, 4.4, 5.5 if name in ("way in", "back way") else 1.):
        if any(math.hypot(x - m[0], y - m[1]) < 2.6 for m in MOUTHS) or name in ("down", "crawl") and k % 2: k += 1; continue
        put("Mine_Prop" if R.random() < .78 else "Mine_PropBroken", x, y, z, a + 90); k += 1
        if k % 3 == 1: put("Ichor_Ceiling", x, y, z + 2.52, a); light(x, y, z + 1.6, WARM, 120, .08, "Inside")
for x in (-92, -96): put("Rail_Track", x, -2.1, -8)
put("Rail_Track", -110, -2.2, -8); put("Rail_Track", -114, -2.2, -8); put("Rail_Track", -106, -2.2, -8); put("Minecart", -110.4, -2.2, -7.89); put("Minecart", -114.6, -2.2, -7.89)
def things(*q):
    for n, x, y, z, a, s in q: put(n, x, y, z, a, s)
def lamp(x, y, z, w=60): put("Ichor_Portable", x, y, z); light(x, y - .14, z + .5, WARM, w, .06, "Inside")
things(("Workbench", -112.5, 3.6, -8, 0, 1), ("Crate", -108.4, 1.8, -8, 20, 1.1), ("Crate", -108.9, -6.0, -8, 50, .9), ("Barrel", -117.0, -4.6, -8, 0, 1), ("Barrel", -117.2, -3.6, -8, 60, 1), ("Coal_Bin", -115.6, 1.8, -8, 35, 1), ("Tools_Dropped", -110.8, .6, -7.98, 40, 1)); lamp(-107.6, 1.0, -8); put("Ichor_Ceiling", -112, .4, -2.9); light(-112, .4, -3.85, WARM, 300, .12, "Lamp"); put("Ichor_Tank", -114.2, 3.2, -8)
things(("Crate", -110.6, 45.6, -12, 10, 1.1), ("Crate", -111.4, 44.2, -12, 60, .8), ("Coal_Bin", -103.4, 36.6, -12, -20, 1), ("Minecart", -106.6, 41.4, -12.07, 24, 1), ("Minecart", -101.6, 47.0, -12.07, 80, 1), ("Barrel", -109.2, 47.2, -12, 0, 1), ("Tools_Dropped", -105, 44, -11.98, 100, 1), ("Suitcase_Open", -110.8, 40.2, -11.98, 200, 1)); lamp(-110.4, 42.4, -12); light(-103, 45, -8.4, RED, 170, .6, "Growth"); light(-108, 40, -7.4, WARM, 150, .5)
things(("Bed_Iron", -75.6, 46.2, -10.04, 30, 1), ("Bed_Iron", -73.6, 48.4, -10, 10, 1), ("Table", -69.6, 47.0, -10, 15, 1), ("Suitcase_Open", -72.4, 46.6, -9.98, 80, 1), ("Crate", -67.6, 44.8, -10, 5, 1), ("Wardrobe", -77.0, 42.4, -10, 100, 1), ("Chair_Fallen", -70.6, 45.4, -10, 60, 1)); lamp(-69.6, 47.0, -9.21, 90); light(-72, 44, -6.6, WARM, 140, .4)
things(("Crate", -120.6, -32.0, -16, 30, 1), ("Barrel", -121.6, -33.6, -16, 0, 1), ("Suitcase_Open", -127.4, -30.6, -15.98, 40, 1)); light(-124, -30, -13.2, RED, 210, .7, "Growth")
things(("Crate", -57.4, -42.8, -15, 12, 1.1), ("Crate", -58.7, -43.8, -15, 40, .8), ("Coal_Bin", -63.4, -39.0, -15, 80, 1), ("Barrel", -61.6, -42.4, -15.03, 0, 1)); lamp(-58.8, -41.6, -15); light(-60, -40, -11.6, WARM, 130, .4)
# the bottom of it all: something the size of a house, still beating
put("Heart_Great", -98, -50, -25)
for i in range(6): a = i * math.pi / 3 + .4; light(-98 + math.cos(a) * 7.4, -50 + math.sin(a) * 7.4, -22.4 + 2.6 * (i % 2), (1, .30, .12) if i % 2 else (1, .47, .17), (90, 260)[i % 2], .8, "Growth")
light(-98, -50, -13.2, (1, .22, .10), 500, 2, "Cave"); light(-104, -44, -14.5, COLD, 420, 3, "Ambient"); [put("Heart_Sacs", -98, -50, -25), put("Heart_Veins", -98, -50, -25)]
things(("Crate", -89.4, -42.4, -25, 25, 1.1), ("Crate", -88.6, -43.6, -25, 60, .8), ("Tomb", -107.6, -58.4, -25, 40, 1), ("Barrel", -90.0, -58.6, -25, 0, 1), ("Suitcase_Open", -105.2, -43.6, -24.98, 130, 1), ("Minecart", -87.6, -48.0, -25.1, 100, 1)); lamp(-90.4, -43.2, -25)

# ---------------------------------------------------------------- the sewer: floor at -8, 4 m lengths, 6 m vaults
Z = -8.
def run(x0, y0, dx, dy, n, piece="Sewer_Main", wet=True):
    for i in range(n):
        x, y, a = x0 + dx * (4 * i + 2), y0 + dy * (4 * i + 2), 0 if dx else 90; put(piece, x, y, Z, a); k = i
        if piece == "Sewer_Main" and wet: put("Sewer_Water", x, y, Z - .22, a)
def vaults(xs, ys, name="Sewer", wet=(), **walls):
    """A room of 6 m vaults. walls: {side: {bay: "Main" or "Pipe"}}, everything else is closed."""
    for i, x in enumerate(xs):
        for j, y in enumerate(ys): put(name + ("_VaultWet" if (i, j) in wet else "_Vault"), x, y, Z); (put("Sewer_Pool", x, y, Z - .20) if (i, j) in wet else None)
    for side, at, bays, yaw in (("s", ys[0] - 3, xs, 180), ("n", ys[-1] + 3, xs, 0), ("w", xs[0] - 3, ys, 90), ("e", xs[-1] + 3, ys, -90)):
        for i, q in enumerate(bays): kind = walls.get(side, {}).get(i, "Blind"); put(f"{name}_Wall{kind}", *((q, at) if side in "sn" else (at, q)), Z, yaw)
def bulb(x, y, z, w, c=WARM):
    put("Ichor_Ceiling" if w else "Ichor_CeilingDead", x, y, z)
    if w: light(x, y, z - .92, c, w, .08, "Lamp")
put("Cistern_WallMain", -60, -10, Z, -90); run(-60, -10, 1, 0, 3)
vaults([-45], [-10], w={0: "Main"}, e={0: "Main"}, s={0: "Pipe"}, n={0: "Pipe"}); run(-45, -7, 0, 1, 2, "Sewer_Pipe"); vaults([-45], [4], s={0: "Pipe"}); put("Sewer_Ladder", -45, 6.96, Z); bulb(-45, 3.4, Z + 4.62, 90)  # the service tunnel: a way out. loop.py decides when
run(-42, -10, 1, 0, 7)
vaults([-11, -5, 1, 7], [-16, -10, -4, 2], "Cistern", {(1, 0), (2, 0), (1, 2), (2, 2), (2, 3), (3, 2), (0, 3)}, w={1: "Main"}, e={1: "Main"}, n={2: "Pipe"}); run(10, -10, 1, 0, 4)
run(1, 5, 0, 1, 3, "Sewer_Pipe"); vaults([1, 7], [20, 26], s={0: "Pipe"}, e={0: "Pipe"}); run(10, 20, 1, 0, 4, "Sewer_Pipe")
vaults([29], [20], w={0: "Pipe"}, s={0: "Pipe"}, n={0: "Pipe"}); run(29, -7, 0, 1, 6, "Sewer_Pipe")
vaults([29], [-10], w={0: "Main"}, e={0: "Main"}, n={0: "Pipe"}); run(32, -10, 1, 0, 4)
vaults([51], [-10], w={0: "Main"}, n={0: "Main"}); run(51, -7, 0, 1, 3); put("Sewer_WallPipe", 51, 5, Z, 0); put("Sewer_Stair", 51, 5.6, Z, 90); put("Sewer_Exit", 52, 16, 0)
light(51, 11, -3.4, WARM, 90, .1); light(51, 18.8, 1.9, WARM, 110, .1); put("IchorLamp_Post", 53.4, 19.2, 0, 180)
for x, w in ((-56, 0), (-50, 130), (-36, 0), (-30, 120), (-20, 0), (14, 120), (22, 0), (36, 110), (43, 0)): put("IchorLamp_Wall" if w else "IchorLamp_WallDead", x, -7.32, Z + 2.3, 0); (light(x, -8.1, Z + 2.4, WARM, w, .09) if w else None)
for x, y, w in ((-45, -10, 170), (29, -10, 0), (51, -10, 170), (29, 20, 120), (1, 20, 0), (7, 26, 190)): bulb(x, y, Z + 4.62, w)
for x, y in ((-5, -10), (7, -10), (1, 2)): bulb(x, y, Z + 6.3, 240)
light(-5, -16, Z + .7, SICK, 90, .5, "Growth"); light(1, -4, Z + .7, SICK, 90, .5, "Growth"); light(-11, 2, Z + .8, RED, 60, .5, "Growth"); light(51, 3, Z + 2.4, WARM, 60, .1); light(1, 11, Z + 1.9, RED, 16, .3, "Growth"); light(29, 5, Z + 1.9, WARM, 22, .1); light(20, 20, Z + 1.9, WARM, 26, .1)
put("Sewer_Pump", 7, 27.4, Z, 0); put("Sewer_Pump", 3.0, 27.4, Z, 0); put("Workbench", -.6, 22.4, Z, 90)
things(("Crate", 8.8, 22.0, Z, 10, 1.1), ("Coal_Bin", -.4, 26.0, Z, 90, 1), ("Barrel", 8.9, 23.6, Z, 0, 1), ("Crate", 30.6, 21.6, Z, 15, 1), ("Suitcase_Open", 27.4, 21.7, Z + .02, 30, 1), ("Barrel", 30.8, 18.4, Z, 0, 1), ("Bed_Iron", 50.2, -11.9, Z, 90, 1), ("Suitcase_Open", 49.4, -10.2, Z + .02, 160, 1), ("Crate", 52.8, -11.7, Z, 8, 1), ("Table", 53.0, -9.0, Z, 90, 1),
       ("Crate", -46.9, -8.2, Z, 12, 1), ("Barrel", -43.2, -11.9, Z, 0, 1), ("Crate", -47.0, 2.2, Z, 10, 1), ("Tools_Dropped", -43.6, 3.0, Z + .02, 60, 1), ("Crate", 9.0, -18.0, Z, 20, 1.1), ("Crate", 8.9, -16.7, Z, 50, .8), ("Barrel", -12.8, -17.8, Z, 0, 1), ("Barrel", -12.9, -16.8, Z, 40, 1), ("Coal_Bin", -11.0, -5.2, Z, 0, 1), ("Crate", 8.6, 3.9, Z, 5, 1), ("Wardrobe", 6.6, 4.2, Z, 0, 1), ("Bed_Iron", 8.8, .6, Z, 0, 1), ("Suitcase_Open", 6.2, 1.2, Z + .02, 50, 1))
put("Growth_Root", -47.6, -12.8, Z, 180, .9); put("Growth_Root", -13.5, 3.6, Z, 90); put("Growth_Root", 3.6, 28.7, Z, 0, .8); put("Growth_Root", 27.0, -12.8, Z, 180, .9)
CAMS.update({"u_sewer": cam((-58, -11.6, -6.3), (-40, -9.6, -6.2), 18), "u_cistern": cam((-13.2, -8.2, -6.3), (8, -12, -5.2), 16), "u_hub": cam((-105.6, -3.6, -6.3), (-118, 1, -6.0), 15), "u_drift": cam((-92, -2.4, -6.3), (-106, -1.8, -6.6), 18), "u_heart": cam((-110.4, -56.5, -23.2), (-96, -48.6, -18.6), 14), "u_exit": cam((48.9, 24.5, 1.9), (51.2, 13, -1.0), 20), "u_stair": cam((51.0, 1.0, -6.2), (51, 14, -3.4), 18)})
PLACES = {"mine, " + n: (c[0] + (5.5 if n == "heart" else 0) + (9 if n == "heart" else -2.2), c[1] + (0 if n == "heart" else 1.4), c[2]) for n, c in CAVES.items()}
PLACES["mine, heart"] = (-98, -62.5, -25)
PLACES.update({"sewer, pit end": (-55, -12, Z), "sewer, mine turning": (-45, -10, Z), "service tunnel": (-45, 5.2, Z), "cistern": (-8, -9, Z), "pump room": (5, 21, Z), "sewer, far turning": (29, 20, Z), "sewer, river end": (51, -9, Z), "river end of the sewer stair": (51, 19.6, 0)})
PLACES = {"Below: " + k: v for k, v in PLACES.items()}
def inside(x, y, z): return z < -3.4 and (-134 < x < 56 and -72 < y < 60) or 49 < x < 53 and 5 < y < 19 and z < .1
