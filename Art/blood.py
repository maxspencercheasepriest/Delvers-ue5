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

# ---------------------------------------------------------------- the lake: two landing stages, three islands, and the camp on the middle one
put("Bl_Jetty", 483.2, -179.8, -8.5, -52); put("Bl_Jetty", 506., -232.9, -8.5, 128); put("Wy_Punt", 489.8, -181.6, TOP, 20); put("Wy_Punt", 500.2, -229.4, TOP, 100); put("Wy_Punt", 536.6, -204.2, TOP - .05, -35)
post(480.4, -172.9, 230, 20); post(510., -236.4, 230, 190)
put("Tent_Plain", 523.4, -210.6, None, 24); put("Do_Chest", 526.6, -211.4, None, 200); put("Crate", 520.4, -205.2, None, 14); put("Crate", 520.3, -206.6, None, 50, .8); put("Barrel", 521.2, -203.9, None, 0, .9); put("In_Body", 526.2, -206.2, None, 70); put("In_Body", 531.6, -211.2, None, 190); put("Papers", 524.6, -207.4)
put("Ichor_Portable", 524.4, -206.3); light(524.4, -206.3, B.ground(524.4, -206.3) + .5, WARM, 40, .06); post(528.6, -206.6, 260, 150)
put("Tomb", 505.6, -197.4, None, 30); put("Suitcase_Open", 507.9, -195.6, None, 110); put("Barrel", 503.2, -195., None); put("Do_Chest", 517.2, -224.2, None, 130); put("In_Body", 514.4, -223.4, None, 20)
put("Rubble", 457.5, -171.9, None, 0); put("Rubble", 548.8, -184.6, None, 70); put("Rubble", 549., -232.9, None, 20); put("Rubble", 474., -205., None, 110); put("Crate", 559.2, -188.6, None, 30); put("Suitcase_Open", 535.4, -234.6, None, 40); put("Barrel", 497., -229.4, None); post(531., -182.4, 0, 10); post(563.4, -224.6, 200, 215); post(470.4, -200.8, 0, 300)
for i, (x, y) in enumerate(((493, -207), (536, -222), (556, -200), (505, -213), (572, -207), (468, -184), (531, -192), (432, -174), (318, -216), (360, -185))): put("Bl_Scum", x, y, TOP, i * 67, .8 + .1 * (i % 4))

# ---------------------------------------------------------------- what you see by: a few lamps, and the dull red that comes off the blood and the roof. None of that casts a shadow
for x, y, up, w in ((277.4, -236.6, 2.4, 1100), (290, -231, 3.6, 900), (308, -221, 4.6, 700), (331, -207, 3.6, 420), (352, -192.5, 4.6, 700), (385, -169, 3.6, 420), (411, -167.5, 3.8, 420), (444, -178.5, 6., 900), (471, -185, 7.5, 1500), (493, -198, 10.5, 2800), (517, -206, 12.5, 4600), (545, -208, 12., 4200), (572, -202, 8.5, 1700), (597, -197, 4.6, 600)): light(x, y, TOP + up, DEEP, w * 1.9, 2., "Cave")
for x, y, z in ((468, -177, 0), (488, -199, 0), (509, -189, 0), (510, -217, 0), (533, -201, 0), (541, -224, 0), (563, -209, 0), (583, -199, 0), (444, -180, 0), (420, -169, 0), (352, -192, 0), (310, -220, 0)): P.append(("Fx_Mist", x, y, TOP, x * 47 % 180, 1.1 if 480 < x < 580 else .6))

CAMS = {"bl_mouth": ((441.5, -174.6, -6.4), (436.4, -166.9, -6.2), 16), "bl_lake": ((479.6, -173.6, -6.1), (521, -211, -6.6), 14), "bl_camp": ((530.6, -211.6, -6.3), (505, -193, -6.4), 16), "bl_line": ((435.6, -165.6, -6.3), (446., -182, -8.2), 14), "bl_ford": ((491., -186., -8.1), (520, -206, -7.2), 15), "bl_south": ((508.2, -236.2, -6.2), (523, -204, -6.), 14),
        "bl_post": ((303.2, -211.2, -6.2), (312, -229, -8.4), 14), "bl_cut": ((341.2, -185., -6.), (360, -196.5, -8.3), 14), "bl_dead": ((574.6, -182.4, -6.2), (588, -209, -8.2), 14), "bl_source": ((288.5, -230.6, -7.5), (272., -239.4, -7.2), 20), "bl_east": ((562., -189.2, -6.9), (520, -212, -6.), 15), "bl_shore": ((571.5, -215.6, -6.8), (500, -206, -3.6), 14)}
PLACES = {"Bloodmere: " + n: (x, y, B.ground(x, y)) for n, (x, y) in {"railway, north bank": beside("Line north", 3., 1.), "railway, in the ford": beside("Line north", 11.5, 0), "railway, south bank": beside("Line south", 3., 0), "Post Tube ford": beside("Post north", 10., 0), "Post Tube, south bank": beside("Post south", 2., 0),
          "Robbers' Cut ford": beside("Cut north", 11., 0), "Robbers' Cut, south bank": beside("Cut south", 2., 0), "Dead Line ford": beside("Dead north", 15., 0), "north shore": (468., -172.8), "north-east shore": (531., -183.5), "first island": (506.5, -198.6), "great island": (527.6, -209.4), "long ford": (541.6, -220.), "last island": (515.6, -227.2), "south shore": (473.5, -204.), "south-east shore": (549., -231.6)}.items()}
def inside(x, y, z): return B.washed(x, y, 3.5) and -11.2 < z < -3.
def in_hall(x, y, z): return B.washed(x, y, 0.) and x > 440. and z < -3.
