"""The Works, joined to Lantern Row through the tram gate beside the start. Laid out in its own axes: u runs away from
the street, v to the left as you walk in, z up. lantern_row.py adds it to the map."""
WARM, FIRE, RED, COLD = (1, .47, .17), (1, .38, .11), (1, .09, .05), (.42, .58, .72)
P, L = [], []
X0, Y0 = -28, -2  # where the hall starts in the world
def put(n, u, v=0, z=0, yaw=0, s=1): P.append((n, X0 - u, Y0 - v, z, yaw + 180, s))
def light(u, v, z, c, w, r=.12, kind="Lamp"): L.append((X0 - u, Y0 - v, z, c, w, r, kind))
def walk(u0, v0, nu, nv, z, rails=""):
    """Iron walkway of 2 m tiles from a corner. rails: which sides have railings, from l r n f (left, right, near, far)."""
    for i in range(nu):
        for j in range(nv): put("Platform", u0 + 1 + 2 * i, v0 + 1 + 2 * j, z)
        if "l" in rails: put("Railing", u0 + 1 + 2 * i, v0 + 2 * nv - .08, z, 180)
        if "r" in rails: put("Railing", u0 + 1 + 2 * i, v0 + .08, z)
    for j in range(nv):
        if "n" in rails: put("Railing", u0 + .08, v0 + 1 + 2 * j, z, 90)
        if "f" in rails: put("Railing", u0 + 2 * nu - .08, v0 + 1 + 2 * j, z, -90)
# --- tunnel from the street, then the ground
for i in range(4): put("Tunnel", -15.25 + 3.5 * i)
for u in (-14, -10, -6, -2):
    for v in (-4, 0, 4): put("Ground_Cobble" if u != -10 else "Ground_Damaged", u, v, 0, 90 * ((u + v) % 4))
for u in range(-14, 36, 4): (put("Rail_Track", u, -.4) if u < 34 else None)
wet, dug = {(6, 2), (14, -2), (18, 2), (26, -2), (22, -6), (10, -6)}, {(10, 2), (22, 2), (2, -10), (30, 6)}
for u in range(2, 32, 4):
    for v in range(-10, 12, 4): put("Ground_Puddle" if (u, v) in wet else "Ground_Damaged" if (u, v) in dug else "Ground_Cobble", u, v, 0, 90 * ((u // 4 * 3 + v) % 4))
put("Works_Water", 16, 0, -.012)
# --- the engine hall
put("Viaduct", 0, 0, 0, 90); put("Wall_Plain", 0, 2, 8, 90); put("Wall_Plain", 0, -2, 8, 90); [put("Works_Wall", 0, v, 0, 90) for v in (-8, 8)]
put("Works_SignBay", 4, 5.4); [put("Works_Arcade", u, 5.4) for u in (12, 20, 28)]
for u, a, b in ((4, "Works_Wall", "Works_Wall"), (12, "Works_WallLit", "Works_WallSmashed"), (20, "Works_Wall", "Works_WallLit"), (28, "Works_WallSmashed", "Works_Wall")): put(a, u, 12.4); put(b, u, -12.4, 0, 180)
[put("Works_Arcade", 32, v, 0, -90) for v in (-8, 0, 8)]
for u in (.4, 8, 16, 24, 31.6): put("Works_Truss", u, 0, 12, 90)
for u in (4, 12, 20, 28): put("Works_Roof", u, 0, 12)
put("Works_Gable", 0, 0, 12, 90); put("Works_Gable", 32, 0, 12, -90)
# mezzanine over the workshops, and its stair
for u in range(2, 32, 4): put("Int_Floor", u, 5.7, 4)
for u in range(9, 32, 2): put("Railing", u, 6.3, 4) if u not in (19, 21) else None
for u in (8, 16, 24): put("Column_Iron", u, 8.6)
put("Works_Stair", 13.8, 4.2); put("Platform", 20, 4.4, 4); put("Platform", 20, 5.4, 3.99); put("Railing", 20, 3.5, 4); put("Column_Iron", 20.6, 3.7, 0, 0, 1.075)  # comes up in the middle of an arch, not behind a pier
[put("Railing", 20.92, v, 4, -90) for v in (4.4, 5.36)]; put("Railing", 19.08, 5.86, 4, 90); [put("Railing", u, 6.31, 4) for u in (18, 22)]
# boilers and the engine down the right
for u in (5, 11, 17): put("Boiler", u, -6.6, 0, 180); light(u, -5.7, 2.1, FIRE, 130 if u != 11 else 60, .3, "Fire")
put("Flywheel", 25.4, -8.6, 0, -90)
for u in range(2, 32, 4): put("Pipe_Straight", u, -12.0, 9.4, 180); put("Pipe_Straight", u, 4.9, 10.6)
put("Coal_Bin", 8, -5.4, 0, 10); put("Coal_Bin", 14.2, -5.2, 0, -14); put("Tank_Large", 21.2, -10.2)
put("Minecart", 9.6, -.4, .11); put("Minecart", 20.6, -.4, .11); put("Minecart", 23.1, -.4, .11)
put("Crane_Hook", 8, 1.6, 12); put("Crane_Bucket", 16, -2.6, 12.4); put("Crane_Hook", 24, 2.2, 12)
# workshops
put("Workbench", 3.0, 11.3); put("Workbench", 11.2, 11.4); put("Machine_Lathe", 13.8, 8.4, 0, 14); put("Workbench", 19.6, 11.4); put("Machine_Lathe", 21.6, 8.6, 0, -10); put("Machine_Lathe", 28, 9.4, 0, 95); put("Workbench", 26.2, 11.4)
for n, u, v, z, a, s in (("Crate", 5.4, 10.8, 0, 12, 1), ("Crate", 6.6, 11.0, 0, 50, .7), ("Barrel", 9.2, 9.6, 0, 0, 1), ("Barrel", 9.4, 10.6, 0, 0, 1), ("Crate", 30.6, 11, 0, 5, 1.1), ("Crate", 30.6, 11, 1.1, 32, .7), ("Barrel", 30.4, 9.4, 0, 0, 1), ("Crate", 6.7, 4.2, 0, 20, 1), ("Barrel", 2.2, 4.4, 0, 0, 1), ("Barrel", 1.4, 3.7, 0, 0, 1), ("Rubble", 11.2, 2.9, 0, 30, .9), ("Rubble", 27.6, 2.4, 0, 0, 1.1), ("Rubble", 20.0, -4.2, 0, 60, .8), ("Tools_Dropped", 15.6, 7.0, .02, 0, 1), ("Tools_Dropped", 6.0, 1.6, -.02, 90, 1), ("Planks_Fallen", 11.4, .9, .02, 60, 1), ("Planks_Fallen", 28.6, -3.0, .02, 10, 1), ("Papers", 4.6, 9.0, .02, 0, 1),
    ("Crate", 13, 10.9, 4, 8, 1), ("Crate", 14.2, 11.0, 4, 30, .8), ("Table", 18.6, 9.8, 4, 4, 1), ("Chair", 18.5, 10.75, 4, 4, 1), ("Papers", 20.4, 9.2, 4, 0, 1), ("Wardrobe", 22.6, 11.3, 4, 0, 1), ("Bed_Iron", 28.8, 10.6, 4, 90, 1), ("Barrel", 10.2, 11.1, 4, 0, 1), ("Crate", 3.4, 10.4, 4, 15, 1.1), ("Chair_Fallen", 25.4, 8.8, 4, 40, 1)): put(n, u, v, z, a, s)
# --- the pit: 24 m square, 8 m deep, walled with viaduct bays whose tops make the walkway round it
C, H = 47, 12  # centre along u, half width
for k, d in enumerate((-8, 0, 8)):
    for n, u, v, yaw in (("near", C - H, d, 90), ("far", C + H, d, -90), ("left", C + d, H, 0), ("right", C + d, -H, 180)):
        put("Viaduct", u, v, -8, yaw); (n, k) in (("near", 2), ("right", 0)) or put({("near", 1): "Arch_Gate", ("far", 1): "Arch_GateOpen", ("left", 0): "Arch_Bricked", ("right", 2): "Arch_Bricked", ("far", 0): "Arch_Bricked"}.get((n, k), "Arch_Alcove"), u, v, -8, yaw)
for u in (C - 13.5, C + 13.5):
    for v in (-13.5, 13.5): put("Works_Deck3", u, v)
for u, v in ((C - 14, -15), (C - 14, 15), (C + 15, 15), (C + 15, -15)): put("Works_Corner", u + (0 if u < C else .6), v + (.6 if v > 0 else -.6))
for z in (0, 12):
    if z: [put("Works_Corner", C + a * 15.3, b * 15.3, z) for a in (-1, 1) for b in (-1, 1)]
    for k, d in enumerate((-8, 0, 8)):
        put(("Works_Wall", "Works_WallSmashed", "Works_WallLit")[(k + z // 12) % 3], C + d, 15.2, z); put(("Works_WallSmashed", "Works_WallLit", "Works_Wall")[(k + z // 12) % 3], C + d, -15.2, z, 180); put(("Works_WallLit", "Works_Wall", "Works_WallSmashed")[(k + z // 12) % 3], C + 15.2, d, z, -90)
        if z: put("Works_Wall", C - 15, d, z, 90)
    for a in (-1, 1):
        put("Works_Fill", C + a * 13.4, 15.2, z); put("Works_Fill", C + a * 13.4, -15.2, z, 180); put("Works_Fill", C + 15.2, a * 13.4, z, -90)
        put("Works_Fill", C - 15 if z else 32, a * 13.4, z, 90)
# floor and shaft, running on into the arches
for q in range(-10, 12, 4):
    for u, v in ((C + q, 14), (C + q, -14), (C - 14, q), (C + 14, q)):
        du, dv = (0, 1) if v == -14 and q < -5 else (1, 0) if u == C - 14 and q > 5 else (-1, 0) if u == C + 14 and abs(q) < 4 else (0, 0)  # pulled back where a tunnel carries on: undercity.py
        put("Ground_Cobble", u + du, v + dv, -8.01 if du or dv else -8, 90 * (q % 4))
for u in range(C - 10, C + 12, 4):
    for v in range(-10, 12, 4):
        if not (abs(u - C) < 4 and abs(v) < 4): put("Ground_Damaged" if (u + v) % 5 == 0 else "Ground_Cobble", u, v, -8, 90 * ((u + v) // 4 % 4))
put("Shaft", C, 0, -8); put("Headframe", C, 0, -7.95); put("Growth_Shaft", C, 0, -8)
light(C, 0, -10.2, RED, 420, .8, "Growth"); light(C - 3.6, 3.4, -6.4, RED, 60, .4, "Growth")
# railings round the top, with gaps where stairs start
for k in range(12):
    q = -11 + 2 * k
    if k not in (0,): put("Railing", C + q, H - .15 + .3, 0, 0)
    put("Railing", C + q, -H - .15, 0, 180)
    if k not in (0,): put("Railing", C - H - .15, q, 0, 90)
    put("Railing", C + H + .15, q, 0, -90)
# way down 1: along the left wall to -4, round the far side, and on down the right wall
s = C - H
put("Platform", s + 1.0, H - 1.4, -.02); put("Railing", s + 1, H - 2.3, -.02); put("Works_Stair", s + 7.2, H - 1.4, -4, 180)
walk(s + 7.2, H - 2.4, 6, 1, -4, "r"); walk(s + 19.2, H - 2.4, 2, 1, -4, "")
walk(C + H - 2.4, -H + 2.4 - .8, 1, 10, -4, "n"); walk(C + H - 2.4, -H + .4, 1, 1, -4, "")
put("Railing", C + H - 3.4 + .0, H - 2.3, -4)
walk(C + H - 8.4, -H + .4, 3, 1, -4, "l"); put("Works_Stair", C + H - 13.6, -H + 1.4, -8)
# way down 2: along the near wall, straight flight with a landing half way
put("Platform", s + 1.4, -H + 1.0, -.02); put("Railing", s + 2.3, -H + 1.0, -.02, -90); put("Works_Stair", s + 1.4, -H + 7.2, -4, -90); walk(s + .4, -H + 7.2, 1, 1, -4, "f"); put("Works_Stair", s + 1.4, -H + 14.4, -8, -90)
for k in range(6): put("Bracket", s + 8.2 + 2.6 * k, H - .1, -4)
for k in range(8): put("Bracket", C + H - .1, -9 + 2.6 * k, -4, -90)
# upper way: from the mezzanine, round the left and far walls at 4 m, over the pit and down on the right
put("Platform", 32.6, 8, 4.0); put("Platform", 32.6, 10, 4.0); walk(33.6, 7, 1, 4, 4, ""); [put("Railing", 35.5, v, 4, -90) for v in (8, 10, 12)]; [put("Railing", u, 7.08, 4) for u in (32.6, 34.6)]
walk(35.6, 13, 12, 1, 4, ""); [put("Railing", 36.6 + 2 * k, 13.08, 4) for k in range(12) if k not in (7,)]
put("Railing", 59.5, 14, 4, -90)
[put("Bridge", 50.6, 13.0 - 4.33 - 8.66 * i, 4, 90, 1.007) for i in range(3)]
walk(49.6, -15, 3, 1, 4, ""); [put("Railing", u, -13.08, 4, 180) for u in (52.6, 54.6)]; put("Railing", 55.5, -14, 4, -90); put("Works_Stair", 44.4, -14, 0)
for u in range(37, 60, 4): put("Bracket", u, 15.1, 4)
for u in (50.6, 54.6): put("Bracket", u, -15.1, 4, 180)
put("Column_Iron", 34.6, 7.6, 0, 0, 1.075); put("Column_Iron", 34.6, 11, 0, 0, 1.075)
# bottom of the pit: the lift out, and cover
put("Lift_Rails", C + 7.0, 6.0, -8, -90); light(C + 6.4, 6.0, -5.5, WARM, 170, .1); light(C + 3.6, 6.0, -4.6, WARM, 60, .1)
for n, u, v, z, a, s_ in (("Minecart", C - 7, 3.4, -8.07, 30, 1), ("Crate", C - 9.0, 9.0, -8, 10, 1.1), ("Crate", C - 7.6, 9.2, -8, 40, .9), ("Barrel", C + 9.6, -5.0, -8, 0, 1), ("Barrel", C + 8.8, -5.6, -8, 0, 1), ("Coal_Bin", C - 1.0, 9.4, -8, 6, 1), ("Coal_Bin", C + 1.5, -7.2, -8, 80, 1), ("Rubble", C - 6.4, -6.4, -8, 0, 1.4), ("Rubble", C + 6.6, .6, -8, 50, 1.2), ("Rubble", C + 2, 7.4, -8, 0, 1), ("Wall_Broken", C - 6.6, -2.6, -8, 80, 1), ("Wall_Broken", C + 6.0, -4.8, -8, 20, 1), ("Planks_Fallen", C - 4.4, 7.4, -7.98, 30, 1), ("Tools_Dropped", C + 5.6, -8.0, -7.98, 0, 1), ("Tank_Large", C - 5.2, -9.4, -8, 180, 1),
    ("Barrel", 61, 3.0, 0, 0, 1), ("Crate", 60.6, -5, 0, 20, 1), ("Crate", 61.0, 9.6, 0, 6, 1.1), ("Barrel", 38.6, -14.2, 0, 0, 1), ("Crate", 41.0, 14.0, 0, 0, 1)): put(n, u, v, z, a, s_)
put("Growth_Root", C + 3.5, H - .35, -8, 0); put("Growth_Root", C - 12.2, -H + .35, -8, 180, .75); put("Growth_Facade", C + 6, 15.0, 9); put("Growth_Facade", C + 14.8, 5, 13, -90); put("Growth_Root", 31.9, 4.2, 0, -90); put("Growth_Facade", 31.9, 4.0, 10, -90); put("Growth_Facade", 9.4, 5.3, 11.4); put("Growth_Root", -6, 2.3, 0, 0, .7)
put("Pit_Roof", C, 0, 24); put("Chain_Long", C - 7, 3, 24.1); put("Crane_Hook", C - 7, 3, 13.2, 0, 1.4); put("Pipe_Straight", C - 2, 15.0, 10); put("Pipe_Straight", C - 6, 15.0, 10); put("Pipe_Straight", C - 10, 15.0, 10)
# --- light: pools of it, with dark between
def wall_lamp(u, v, z, yaw, du, dv, on=1, w=200):
    put("IchorLamp_Wall" if on else "IchorLamp_WallDead", u, v, z, yaw)
    if on: light(u + du * .78, v + dv * .78, z + .1, WARM, w, .09)
wall_lamp(-3.8, 2.35, 3.0, 0, 0, -1, 1, 90); wall_lamp(-14.4, -2.35, 3.0, 180, 0, 1, 1, 130); light(-12, 0, 4.6, RED, 14, .4, "Growth")
wall_lamp(8, 5.3, 4.9, 0, 0, -1); wall_lamp(16, 5.3, 4.9, 0, 0, -1, 0); wall_lamp(24.4, 5.3, 6.6, 0, 0, -1); wall_lamp(31.9, -4, 4.9, -90, -1, 0); wall_lamp(14, -12.2, 5.4, 180, 0, 1, 0)
def hang(u, v, z, w):
    put("Ichor_Ceiling" if w else "Ichor_CeilingDead", u, v, z)
    if w: light(u, v, z - .92, WARM, w, .08, "Inside")
hang(3.6, 9.4, 3.7, 110); hang(12.4, 9.6, 3.7, 130); hang(20.2, 9.8, 3.7, 0); hang(27.2, 9.8, 3.7, 100)
def lamp(u, v, z, w): put("Ichor_Portable", u, v, z); light(u, v - .14, z + .5, WARM, w, .06, "Inside")
lamp(12.2, 9.4, 4, 30); lamp(29.8, 8.6, 4, 40); lamp(C - 9.6, -4.4, -8, 40); lamp(C + 1.0, 13.4, 0, 30)
wall_lamp(C - 12 + 15.2, 15.0, 3.2, 0, 0, -1); wall_lamp(C + 15.0, -4, 3.6, -90, -1, 0); wall_lamp(C - 4, -15.0, 3.2, 180, 0, 1); wall_lamp(C + 15.0, 4, 8.4, -90, -1, 0); wall_lamp(C + 11.8, -4, -2.2, -90, -1, 0, 1, 260); wall_lamp(C - 4, H - .2, -5.0, 0, 0, -1, 1, 260); wall_lamp(C - H + .2, 4, -4.6, 90, 1, 0, 1, 260); wall_lamp(C + 4, -H + .2, -5.6, 180, 0, 1, 0)
light(16, 0, 11, COLD, 260, 3, "Ambient"); light(C, 0, 20, COLD, 4200, 6, "Ambient"); light(C, 0, 5, WARM, 420, 4, "Ambient")
# fires and lamps left burning in the arches
for u, v, c, w in ((C + 8, 13.2, FIRE, 120), (C - 13.2, 0, RED, 60), (C + 13.2, 8, FIRE, 120), (C, -13.4, WARM, 90), (C + 13.4, 0, RED, 50)): light(u, v, -6.4, c, w, .3, "Fire")
def cam(a, b, lens): return ((X0 - a[0], Y0 - a[1], a[2]), (X0 - b[0], Y0 - b[1], b[2]), lens)
CAMS = {"w_hall": cam((1.0, -2.6, 1.8), (26, 2.0, 5.0), 20), "w_boilers": cam((1.5, 3.6, 1.75), (15, -7.4, 3.6), 22), "w_shop": cam((8.6, 7.2, 1.75), (24, 9.6, 2.4), 18), "w_mezz": cam((10, 8.2, 5.75), (30, -3, 3.4), 20), "w_pit": cam((33.4, 1.5, 1.75), (48, -.5, 0), 17), "w_bottom": cam((38.4, 4.5, -6.3), (54, -4, -2.2), 17), "w_puddle": cam((15, 0, 1.7), (20.5, 2.4, 0), 26), "w_over": cam((57.6, 13.8, 5.8), (40, -8, -5), 17), "w_gate": ((-3, .8, 1.7), (-20, -2.4, 2.2), 24), "w_lift": cam((44, 10.6, -6.3), (55, 5.0, -5.4), 22)}
PLACES = {"tunnel": (-6, 0, 0), "engine hall": (16, 1.4, 0), "workshops": (12, 7, 0), "mezzanine": (16, 8, 4), "pit edge, near": (33.6, -2, 0), "pit edge, far": (60.5, 0, 0), "upper walkway": (45, 14, 4), "bridge": (50.6, 0, 4), "bridge, far side": (52, -14, 4), "half way down, left": (50, 10.6, -4), "half way down, far": (57.6, 0, -4), "half way down, near": (36.4, -4, -4), "pit floor": (40, 6, -8), "pit floor, far": (55, -8, -8), "the lift": (53.4, 6, -7.8)}
PLACES = {"Works: " + k: (X0 - a, Y0 - b, c) for k, (a, b, c) in PLACES.items()}
