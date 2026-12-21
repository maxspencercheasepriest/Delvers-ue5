"""Lantern Row, laid out from kit pieces. Metres, Blender axes: the street runs along +X, left side is +Y.
Each placement is (piece, x, y, z, yaw, scale). Lights are (x, y, z, colour, watts, radius, kind).
The street is mostly dead: about one window in six is lit, and every pool of light has real darkness either side."""
W = 6.0  # half the street's width
WARM, FIRE, RED, COLD = (1, .47, .17), (1, .38, .11), (1, .09, .05), (.42, .58, .72)
P, L = [], []
def put(n, x, y=0, z=0, yaw=0, s=1): P.append((n, x, y, z, yaw, s))
def left(n, bay, z=0, out=0, dx=0): put(n, bay * 4 + 2 + dx, W - out, z, 0)
def right(n, bay, z=0, out=0, dx=0): put(n, bay * 4 + 2 + dx, -W + out, z, 180)
def light(x, y, z, c, w, r=.12, kind="Lamp"): L.append((x, y, z, c, w, r, kind))
def glow(bay, z, w, dx=0): light(bay * 4 + 2 + dx, W - .9, z, FIRE, w, .45, "Window")
def stack(bay, *pieces):
    for i, n in enumerate(pieces): left(n, bay, i * 4)

# --- ground: mostly plain, a few puddles, one dug-up stretch, nothing in a pattern
wet, dug = {(1, -6), (3, 2), (6, 2), (4, -6), (9, -2), (8, 6)}, {(0, 2), (4, 2), (5, -6), (7, 2), (2, -6)}
for x in range(-3, 13):
    for y in (-6, -2, 2, 6): put("Ground_Puddle" if (x, y) in wet else "Ground_Damaged" if (x, y) in dug else "Ground_Cobble", x * 4 + 2, y, 0, 90 * ((x * 7 + y * 3) % 4))
    left("Kerb_Broken" if x in (1, 5, 7) else "Kerb", x, 0, 1.55); right("Kerb_Broken" if x in (2, 3, 8) else "Kerb", x, 0, 1.55)
    put("Rail_Track", x * 4 + 2, -1.6)
put("Water", 20, 0, -.012, 0, 1)

# --- the Crow & Lantern: the one place still open
stack(0, "Shopfront_Boarded", "Wall_ArchDark", "Wall_SashBoarded"); stack(1, "Shopdoor", "Wall_ArchWindow", "Wall_SashDark"); stack(2, "Shopfront", "Wall_ArchSmashed", "Wall_SashSmashed")
for b in range(3): left("StringCourse", b, 8); left("Cornice", b, 12)
glow(1, 1.9, 24, 1.3); glow(2, 1.9, 48, -.6); glow(1, 6.2, 20)
for b in (0, 3): left("Pilaster", b, 4, 0, -2); left("Pilaster", b, 8, 0, -2)
left("Roof_Mansard", 0, 12.6); left("Roof_Dormer", 1, 12.6); left("Roof_Mansard", 2, 12.6); put("Chimney", 11.4, 8, 13.6); put("Chimney", .4, 8, 13.6)
left("Sign_CrowLantern", 1, 3.12, .12); left("Awning", 2, 3.5, .25); left("Sign_Hanging", 1, 5.2, .05, 1.7); left("Balcony", 0, 8.4)
# --- Merrick & Holloway: shut, four storeys of dead glass
stack(3, "Door_Recessed", "Wall_ArchBoarded", "Wall_SashSmashed", "Wall_ArchDark"); stack(4, "Ground_Arch", "Wall_ArchSmashed", "Wall_SashDark", "Wall_ArchWindow")
for b in (3, 4): left("Cornice", b, 16); left("StringCourse", b, 4); left("StringCourse", b, 12)
glow(4, 14.2, 8)
for b in (3, 5): [left("Pilaster", b, z, .02, -2) for z in (4, 8, 12)]
left("Sign_Merrick", 3, 7.55, .12, 2); left("Roof_Mansard", 3, 16.6); left("Roof_Dormer", 4, 16.6); put("Chimney", 16, 8, 17.6); put("Banner", 20.0, W - .5, 7.4); left("Balcony", 4, 8.4); left("Sign_Lodgings", 5, 3.95, .22)
# --- lodging house, taken by the growth
stack(5, "Door_Recessed", "Wall_SashLit"); stack(6, "Wall_Overgrown", "Wall_Overgrown"); stack(7, "Shopfront_Dark", "Wall_SashSmashed")
for b in (5, 6, 7): left("Cornice", b, 8); left("Roof_Mansard", b, 8.6)
glow(5, 6, 9, -1); left("Balcony", 5, 4.3); left("Growth_Facade", 6, 9.2, .1); left("Growth_Facade", 7, 9.4, .1, 1); left("Growth_Root", 6, 0, .1, 1.4)
light(27.4, W - 1.9, 3.4, RED, 26, .5, "Growth")
for b, q in ((8, ("Ground_Arch", "Wall_ArchDark", "Wall_SashDark", "Wall_SashSmashed")), (9, ("Shopfront_Boarded", "Wall_ArchWindow", "Wall_SashBoarded", "Wall_SashDark")), (10, ("Door_Recessed", "Wall_ArchBoarded", "Wall_SashLit", "Wall_SashDark"))): stack(b, *q); left("Cornice", b, 16); left("Roof_Mansard", b, 16.6)
glow(9, 6.2, 12); left("Sign_Blackwell", 9, 7.6, .1); left("Balcony", 8, 8.4)
# rainwater goods at every party wall
for b, top in ((0, 2), (3, 2), (5, 1), (8, 3), (10, 3)): left("Downpipe_Shoe", b, 0, .34 if b in (0, 3) else .05, -2.35); [left("Downpipe", b, z * 4, .05, -2.35) for z in range(1, top)]; left("Downpipe_Hopper", b, top * 4, .05, -2.35)
# --- right: railway viaduct with the pipe main along it
for i in range(-1, 6): put("Viaduct", i * 8 + 4, -W, 0, 180); [put("Railing", i * 8 + 1 + k * 2, -W - .15, 8, 180) for k in range(4)]; put("Cobble_Back", i * 8 + 4, -W - 5, 0)
light(20, -W - 2.8, 1.2, FIRE, 90, .3); light(12.4, -W - 3.0, 1.4, RED, 20, .5, "Growth")
for i in range(-2, 11): put("Pipe_Straight", i * 4 + 2, -W + .55, 6.75)
put("Banner", 24, -W + .75, 6.0, 180); put("Growth_Root", 13.2, -W + .55, 0, 180); put("Growth_Facade", 14, -W + .3, 8.6, 180); put("Growth_Root", 32, -W + .4, 0, 180, .8); put("Sign_Lift", 8, -W + .62, 5.6, 180)
cyc = ("Wall_SashDark", "Wall_ArchDark", "Wall_SashSmashed", "Wall_SashBoarded", "Wall_SashLit", "Wall_ArchBoarded", "Wall_SashDark")
for b in range(-2, 10): put(cyc[(b * 3) % 7], b * 4 + 2, -W - 7, 8, 180); put(cyc[(b * 5 + 2) % 7], b * 4 + 2, -W - 7, 12, 180); put("Cornice", b * 4 + 2, -W - 7, 16, 180); put("Roof_Dormer" if b % 3 == 1 else "Roof_Mansard", b * 4 + 2, -W - 7, 16.6, 180)
# --- overhead and beyond
put("Gantry", 19, 0, 10.6, 90); put("Gantry_Leg", 19, -W - .6, 8, 90); put("Growth_Span", 28.5, 0, 7.9, 86)
for y in (-4, 4): put("Viaduct", 46, y, 0, -90); [put("Railing", 46.15, y - 3 + k * 2, 8, -90) for k in range(4)]
for y in (-4, 4): put("Viaduct", -9, y, 0, 90); put("Wall_SashDark", -9.4, y - 2, 8, 90); put("Wall_ArchDark", -9.4, y + 2, 8, 90); put("Cornice", -9.4, y - 2, 12, 90); put("Cornice", -9.4, y + 2, 12, 90); put("Roof_Mansard", -9.4, y - 2, 12.6, 90); put("Roof_Dormer", -9.4, y + 2, 12.6, 90)
light(51, 3, 3.0, FIRE, 90, .3); put("Cathedral_Front", 84, 5, 5, -90, 1.15); put("Headframe", 66, -19, 6, 20, 1.1); put("Pipe_Straight", 45, -2, 7, 90); put("Pipe_Straight", 45, 2, 7, 90)
light(74, 8, 9, WARM, 1700, 2.5, "Ambient"); light(68, -8, 28, COLD, 5200, 4, "Ambient"); light(60, -14, 14, WARM, 300, .5)
# --- lamps: five alight, three dead
for x, on in ((1.4, 0), (13.6, 1), (24.6, 0), (37.0, 1)):
    put("GasLamp_Post" if on else "GasLamp_PostDead", x, W - 1.95)
    if on: light(x, W - 2.87, 2.8, WARM, 250, .09)
for x, on in ((0, 0), (8, 1), (24, 1), (40, 1)):
    put("GasLamp_Wall" if on else "GasLamp_WallDead", x, -W + .35, 3.6, 180)
    if on: light(x, -W + 1.13, 3.7, WARM, 210, .09)
# --- wreckage, tools and cover
put("Minecart", 10.2, -1.6, .19, 0); put("Minecart", 12.7, -1.6, .19, 0); put("Wall_Broken", 8.6, 2.7, 0, 62); put("Rubble", 9.4, 1.7, 0, 20)
for x, y, a, s in ((3.4, .7, 40, .8), (15.6, -4.2, 70, 1), (17.6, 1.6, 10, .7), (29.6, 3.3, 0, 1.3), (22.4, -3.6, 130, .8), (34, .8, 60, .9)): put("Rubble", x, y, 0, a, s)
for x, y, a in ((1.9, 1.5, 25), (18.6, 2.6, 200), (13.8, -4.0, 100)): put("Tools_Dropped", x, y, .02, a)
for x, y, a in ((5.6, 3.9, 20), (2.4, -4.3, 75), (20.6, -4.4, 10), (30.4, 1.6, 50)): put("Planks_Fallen", x, y, .02, a)
for x, y, z, a, s in ((10.9, 4.9, .13, 40, .75), (18.6, 4.5, .13, 5, 1.05), (19.6, 4.3, .13, 25, .8), (9.0, -4.7, .13, 15, 1.0), (22, -4.6, .13, 60, .9), (22.1, -4.7, 1.03, 10, .7), (3.2, 4.9, .13, 8, .9)): put("Crate", x, y, z, a, s)
for x, y in ((8.6, 4.9), (17.4, 4.6), (10.3, -4.8), (11.1, -4.5), (31, 4.4)): put("Barrel", x, y, .13, x * 40)
light(20, -2, 26, COLD, 4200, 6, "Ambient")
CAMS = {"street": ((-3.4, -.4, 1.7), (24, .5, 5.0), 24), "back": ((41, -1.2, 1.8), (12, 1.0, 4.6), 26), "pub": ((1.0, -4.4, 1.9), (11, 5.4, 4.6), 24)}
