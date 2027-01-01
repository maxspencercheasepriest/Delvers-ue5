"""The Bloodmere, laid out: what stands in the blood and round it, and what you can see by. Its shape, the fords and the shores are in blood_kit.py. Metres, heights as in the map."""
import math
import blood_kit as B
from blood_kit import TOP, FORD, SPINE

WARM, FIRE, RED, DEEP = (1, .60, .26), (1, .50, .18), (1, .16, .09), (1, .22, .12)
P, L = [], []
M = {n: (a, d, wide, high) for n, a, d, wide, high in B.mouths()}
def put(n, x, y, z=None, yaw=0., size=1): P.append((n, x, y, B.ground(x, y) if z is None else z, yaw, size))
def light(x, y, z, c, w, r=.1, kind="Lamp"): L.append((x, y, z, c, w, r, kind))
def beside(n, on, v=0.):
    """So far out from the mouth of a way, and so far to the left of it as you come out. And which way that is."""
    a, d, _, _ = M[n]; return a.x + d.x * on - d.y * v, a.y + d.y * on + d.x * v
def heading(n): d = M[n][1]; return math.degrees(math.atan2(d.y, d.x))
def post(x, y, w=230, yaw=0):
    put("IchorLamp_Post" if w else "IchorLamp_PostDead", x, y, None, yaw); t = math.radians(yaw)
    if w: light(x + .92 * math.sin(t), y - .92 * math.cos(t), B.ground(x, y) + 2.8, WARM, w, .09)

for i in range(len(SPINE) - 1): o = B.origin(i); P += [(f"{n}_{i + 1}", o.x, o.y, o.z, 0, 1) for n in ("Bl_Rock", "Bl_Bed", "Bl_Blood")]
o = B.origin(9); P += [(n, o.x, o.y, o.z, 0, 1) for n in ("Bl_Mouths", "Bl_Ribs", "Bl_Veins")]
put("Bl_Source", 273.6, -238.6, TOP, 28)

# ---------------------------------------------------------------- the railway: what fell in when the ground went
put("Bl_Rails", *beside("Line north", -.1), -8., heading("Line north")); put("St_CarriageDead", *beside("Line north", 12.6, -6.6), -10.3, heading("Line north") + 9)
for q, v in ((6.5, 4.9), (16., 4.7)): put("Bl_Pier", *beside("Line north", q, v), TOP, heading("Line north") + 90)
post(*beside("Line north", 2.4, 3.1), 240, heading("Line north") - 90); post(*beside("Line south", 2.6, 2.9), 0, heading("Line south") - 90)
put("In_Body", *beside("Line south", 2.2, -1.8), None, 40); put("St_Luggage_B", *beside("Line south", 1.2, -2.7), None, 20); put("Suitcase_Open", *beside("Line north", 2.6, -2.0), None, 70)
# the Post Tube and the Robbers' Cut
post(*beside("Post north", 2.2, 3.), 230, heading("Post north") - 90); post(*beside("Cut south", 1.8, -2.2), 200, heading("Cut south") + 90)
put("Wy_PostCar", *beside("Post north", 8.4, 3.4), -10., heading("Post north") + 34); put("Wy_PostCar", *beside("Post south", 6.6, 3.5), -10.1, heading("Post south") - 20); put("Wy_Sacks", *beside("Post south", .8, -1.1), None, 30, .7)
put("Planks_Fallen", *beside("Cut north", 1.6, .9), None, 30); put("Barrel", *beside("Cut south", 1.4, 1.3), None, 0, .9)
# the Dead Line
put("Minecart", *beside("Dead north", 9., 3.9), -9.9, heading("Dead north") + 24); put("Minecart", *beside("Dead south", 8., -4.1), -10., heading("Dead south") + 70); post(*beside("Dead north", 2., 2.7), 220, heading("Dead north") - 90); put("Rubble", *beside("Dead south", 2.2, -2.9), None, 30)

# ---------------------------------------------------------------- the lake: two landing stages, its islands, the camp on the middle one, and what is on the far one for whoever wades out that far
put("Bl_Jetty", 483.4, -179.4, -8.5, -50); put("Bl_Jetty", 505.6, -232.9, -8.5, 128); put("Bl_Jetty", 531.6, -163.6, -8.5, -88); put("Wy_Punt", 491.8, -180.2, TOP, 20); put("Wy_Punt", 499.4, -224.6, TOP, 100); put("Wy_Punt", 544.6, -199.4, TOP - .05, -35); put("Wy_Punt", 529.2, -169.4, TOP, 75); put("Wy_Punt", 624.6, -173.4, TOP, 40)
post(480.6, -172.9, 230, 20); post(510.4, -236.6, 230, 190)
put("Tent_Plain", 531.4, -207.4, None, 24); put("Tent_Plain", 540.6, -211., None, -30); put("Do_Chest", 534.6, -208.4, None, 200); put("Crate", 526.6, -201.4, None, 14); put("Crate", 526.5, -202.8, None, 50, .8); put("Barrel", 527.6, -200.1, None, 0, .9); put("In_Body", 533.2, -203., None, 70); put("In_Body", 543.6, -206.8, None, 190); put("Papers", 531.8, -204.3)
put("Ichor_Portable", 532.4, -203.2); light(532.4, -203.2, B.ground(532.4, -203.2) + .5, WARM, 40, .06); post(537.2, -203.2, 260, 150)
put("Tomb", 505.4, -196.4, None, 30); put("Suitcase_Open", 509.4, -194.4, None, 110); put("Barrel", 502.8, -193.4, None); put("Do_Chest", 518.6, -219.8, None, 130); put("In_Body", 515.4, -219.6, None, 20)
put("Tomb", 540.8, -180.6, None, 100); put("Tomb", 538.2, -183.2, None, 60); put("In_Body", 541.4, -177.2, None, 130)
put("Locomotive", 630.6, -181.8, -9.3, 24); put("Do_Chest", 637.4, -180.4, None, 220); put("Crate", 635.2, -175.6, None, 30); put("Crate", 636.6, -175.2, None, 75, .8); put("In_Body", 634.6, -178.6, None, 250); put("Tools_Dropped", 632.2, -177.4, None, 10); put("Barrel", 639.4, -177.6, None, 0, .9); post(629.4, -176.2, 250, 200); put("Tomb", 609.4, -185.6, None, 15)
put("St_CarriageDead", 600.5, -204.5, -11.4, 62); put("Minecart", 575.6, -189.6, None, 40); put("Crate", 581.8, -199.4, None, 10); put("Suitcase_Open", 578.6, -195.4, None, 200); post(579.4, -192.2, 230, 100)
put("Rubble", 457.5, -171.9, None, 0); put("Rubble", 536.8, -160.9, None, 70); put("Rubble", 548.6, -236.2, None, 20); put("Rubble", 472., -205., None, 110); put("Crate", 552.2, -162.4, None, 30); put("Suitcase_Open", 534.4, -236.2, None, 40); put("Barrel", 499.4, -231.6, None); post(521., -159.4, 0, 10); post(574.4, -232.4, 200, 215); post(469.6, -200.8, 0, 300); post(545.4, -161.6, 200, 20)
for i, (x, y) in enumerate(((493, -211), (560, -222), (562, -186), (505, -212), (590, -211), (468, -184), (526, -178), (432, -174), (318, -216), (360, -185), (395, -158), (606, -172), (617, -198), (512, -174))): put("Bl_Scum", x, y, TOP, i * 67, .8 + .1 * (i % 4))

# ---------------------------------------------------------------- what you see by: a few lamps, and the dull red that comes off the blood and the roof. None of that casts a shadow
for x, y, up, w in ((277.4, -236.6, 2.4, 1100), (290, -231, 3.6, 900), (308, -221, 4.6, 700), (331, -207, 3.6, 420), (352, -192.5, 4.6, 700), (373, -172, 4., 600), (396, -159, 4.8, 2000), (421, -170, 3.8, 420), (444, -178.5, 6., 900), (469, -184.5, 7.5, 1500), (492, -198, 11., 3000), (518, -184, 15., 7000), (516, -213, 15., 7000), (552, -184, 15.5, 7600), (554, -215, 15.5, 7600), (590, -178, 13., 6000), (592, -204, 13., 6000), (614, -184, 10.5, 3400), (634, -178, 7., 2200)): light(x, y, TOP + up, DEEP, w * 1.9, 2., "Cave")
for x, y, z in ((468, -177, 0), (488, -199, 0), (513, -180, 0), (508, -213, 0), (540, -193, 0), (553, -225, 0), (565, -204, 0), (583, -180, 0), (610, -199, 0), (444, -180, 0), (420, -169, 0), (394, -159, 0), (352, -192, 0), (310, -220, 0)): P.append(("Fx_Mist", x, y, TOP, x * 47 % 180, 1.1 if x > 480 else .6))

CAMS = {"bl_mouth": ((441.5, -174.6, -6.4), (436.4, -166.9, -6.2), 16), "bl_lake": ((486.4, -176.2, -6.0), (536, -203, -5.6), 13), "bl_camp": ((541.4, -208.6, -6.1), (512, -190, -6.0), 15), "bl_line": ((435.6, -165.6, -6.3), (446., -182, -8.2), 14), "bl_ford": ((491., -186., -8.1), (526, -202, -7.0), 15), "bl_south": ((508.4, -236.4, -6.1), (534, -196, -5.4), 13),
        "bl_post": ((303.2, -211.2, -6.2), (312, -229, -8.4), 14), "bl_cut": ((341.2, -185., -6.), (360, -196.5, -8.3), 14), "bl_dead": ((560.4, -161.6, -6.2), (590, -212, -7.2), 14), "bl_source": ((288.5, -230.6, -7.5), (272., -239.4, -7.2), 20), "bl_east": ((583.4, -195.6, -6.5), (634, -180, -5.), 14), "bl_shore": ((591.5, -226.2, -6.5), (530, -190, -3.6), 13), "bl_far": ((637.6, -176.4, -6.3), (560, -200, -4.), 13), "bl_pool": ((419., -169.5, -7.4), (386, -158, -7.6), 15)}
PLACES = {"Bloodmere: " + n: (x, y, B.ground(x, y)) for n, (x, y) in {"railway, north bank": beside("Line north", 3., 1.), "railway, in the ford": beside("Line north", 11.5, 0), "railway, south bank": beside("Line south", 3., 0), "Post Tube ford": beside("Post north", 10., 0), "Post Tube, south bank": beside("Post south", 2., 0),
          "Robbers' Cut ford": beside("Cut north", 11., 0), "Robbers' Cut, south bank": beside("Cut south", 2., 0), "Dead Line ford": beside("Dead north", 18., 0), "Dead Line, half way": (577.4, -194.), "Dead Line, south bank": beside("Dead south", 3., 0), "north shore": (468., -173.6), "north-east shore": (520., -160.9), "first island": (506.6, -198.), "great island": (536.6, -206.), "north island": (541., -179.2), "long ford": (552., -221.), "last island": (516.6, -223.), "south shore": (471.3, -203.6), "south-east shore": (549.4, -234.8), "east island": (609., -183.6), "far island": (634., -177.8)}.items()}
def inside(x, y, z): return B.washed(x, y, 3.5) and -11.2 < z < -3.
def in_hall(x, y, z): return B.washed(x, y, 0.) and x > 440. and z < -3.
