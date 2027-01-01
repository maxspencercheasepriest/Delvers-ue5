"""The city is a ring of districts, joined by railway tunnels you can't see far along. Only the ones you could see are drawn and lit; the
rest wait in the dark until you come near. Everything stays solid the whole time, so whatever lives there can still walk about.
build_lantern_row.py tags every model and lamp with the district it is in; init_unreal.py runs Switch while you play.
Metres, in the game's directions (y the other way round from the layouts in Art). Plain numbers, no Unreal, except Switch."""
import math

CORE, RADIUS = (26., 400.), 440.                                       # the heart of the beast, and the circle the railway follows round it
OLD = "OldTown"
#        a hall and everything round it: a corner, which way it runs (degrees), along from and to, across from and to, down and up to
#        (the last pair is from how deep to how high. Where a lift goes up through the roof it is all the way up the shaft)
HALLS = {"Lowgate": ((218.285, 4.239), 25.913, (-1., 100.), (-45., 45.), (-13., 45.)),
         "Exchange": ((355.674, 77.548), 127.163, (4.6, 150.), (-60., 60.), (-9., 50.)),
         "Terraces": ((422.620, 145.838), 324.413, (4.6, 105.), (-52., 52.), (-10., 50.)),
         "Infirmary": ((460.877, 215.861), 158.663, (4.6, 92.), (-56., 56.), (-12.5, 44.)),
         "Gardens": ((482.277, 309.067), 355.913, (4.6, 106.), (-58., 58.), (-12., 95.)),
         "Docks": ((476.794, 396.615), 191.663, (4.6, 106.), (-58., 58.), (-13.5, 44.)),
         "Gaol": ((457.955, 457.672), 22.913, (4.6, 106.), (-50., 50.), (-14., 95.)),
         "Theatre": ((422.988, 520.440), 215.663, (4.6, 94.), (-48., 48.), (-13., 95.))}
#        a tunnel on the circle: metres along it, from and to, with 0 due north of the core
LINES = {"Line1": (-24., 199.)}
#        a tunnel that goes its own way: the middle of it, bend by bend
TRACKS = {"Way in": [(142.3, -71.8), (145.9, -67.6), (151.0, -61.6), (156.4, -55.8), (162.0, -50.2), (167.8, -44.9), (173.9, -39.9), (180.2, -35.1), (186.7, -30.6), (193.4, -26.4), (200.3, -22.5), (207.3, -18.9), (214.5, -15.4), (221.7, -11.9)], "Way out": [(293.6, 23.1), (300.8, 26.6), (308.0, 30.1), (315.2, 33.3), (322.5, 36.3), (330.0, 39.0), (337.5, 41.3), (345.1, 43.3), (352.9, 45.0), (360.6, 46.3), (368.5, 47.3), (376.4, 47.9), (384.2, 48.2), (389.7, 48.4)],
          "Line2": [(283.2, 35.8), (304.6, 46.2), (308.2, 48.0), (315.3, 51.7), (322.3, 55.5), (329.2, 59.6), (336.0, 63.8), (342.7, 68.2), (349.2, 72.8), (355.7, 77.5), (362.0, 82.5), (368.2, 87.5), (371.2, 90.1)],
          "Line3": [(371.2, 90.1), (374.2, 92.7), (380.2, 98.1), (386.1, 103.5), (391.7, 109.2), (397.3, 114.9), (402.7, 120.8), (407.9, 126.9), (413.0, 133.1), (417.9, 139.4), (422.6, 145.8), (427.2, 152.4), (431.6, 159.1), (433.7, 162.5)],
          "Line4": [(433.7, 162.5), (435.9, 165.9), (438.0, 169.3)], "Line4 south": [(449.5, 190.3), (451.3, 193.9), (454.7, 201.1), (457.9, 208.4), (460.9, 215.9), (463.7, 223.3), (466.3, 230.9), (467.6, 234.7)],
          "Line5": [(467.6, 234.7), (468.8, 238.5), (471.1, 246.2), (473.2, 253.9), (475.1, 261.7), (476.8, 269.5), (478.3, 277.3), (479.6, 285.2), (480.7, 293.1), (481.6, 301.1), (482.3, 309.1), (482.7, 317.1), (483.0, 325.0), (483.1, 329.0)],
          "Line6": [(483.1, 329.0), (483.1, 333.0), (483.0, 341.0), (482.8, 349.0), (482.3, 357.0), (481.6, 365.0), (480.7, 372.9), (479.6, 380.9), (478.3, 388.8), (476.8, 396.6), (475.1, 404.4), (473.2, 412.2), (472.1, 416.1)],
          "Line7": [(472.1, 416.1), (471.1, 419.9), (468.8, 427.6), (466.4, 435.2), (463.8, 442.8), (461.0, 450.3), (458.0, 457.7), (454.7, 465.0), (451.3, 472.2), (449.6, 475.8)],
          "Line8": [(449.6, 475.8), (447.8, 479.4), (444.1, 486.5), (440.2, 493.5), (436.2, 500.4), (432.0, 507.2), (427.6, 513.9), (423.0, 520.4), (418.2, 526.9), (413.3, 533.2), (410.8, 536.3)],
          "Dead Road": [(406.5, 226.7), (400.1, 229.4), (396.8, 235.5), (395.5, 242.4), (394.8, 249.3), (393.4, 256.2), (391.5, 262.9), (390.5, 269.8), (390.2, 276.8), (391.2, 283.8), (392.6, 290.6), (394.0, 297.5), (395.4, 304.3), (397.3, 311.1), (399.2, 317.8), (400.5, 324.7), (401.0, 331.7), (400.2, 338.6), (399.0, 345.5), (397.6, 352.4)],
          "Gullet": [(547.5, 489.8), (550.4, 483.5), (553.7, 477.3), (556.5, 470.9), (559.3, 464.5), (562.4, 458.2), (565.6, 452.0), (569.1, 445.9), (573.0, 440.1), (577.1, 434.5), (580.8, 428.5), (583.8, 422.2), (586.5, 415.7), (588.4, 409.0), (588.6, 402.0), (587.4, 395.1), (584.9, 388.6), (582.1, 382.2), (579.4, 375.8), (577.2, 369.1), (575.7, 362.3), (574.1, 355.5), (572.1, 348.8), (570.6, 341.9), (569.8, 335.0), (569.3, 328.0)],
          "Mourners Way": [(143.0, 14.0), (149.2, 14.0), (155.5, 14.0), (161.7, 14.2), (167.9, 14.5), (174.1, 14.8), (180.3, 15.1), (186.5, 15.2), (192.8, 15.2), (198.7, 13.6), (204.5, 11.3), (210.2, 9.0)],
          "Robbers Cut": [(330.1, 178.9), (336.3, 182.2), (342.4, 185.7)], "Robbers Cut south": [(362.1, 197.5), (368.0, 201.4), (373.9, 205.5)],
          "Cleft": [(473.0, 163.9), (475.9, 168.0), (478.7, 172.2)], "Cleft south": [(515.6, 240.2), (519.3, 247.9)],
          "Scenery Canal": [(382.0, 476.4), (385.6, 471.4), (388.5, 465.9), (391.0, 460.3), (393.4, 454.6), (395.9, 448.9), (396.5, 442.8), (396.5, 436.6), (397.5, 430.5)],
          "The Main": [(297.8, 16.4), (303.5, 18.3), (309.4, 19.8), (315.3, 21.1), (321.3, 22.2), (327.3, 23.1), (333.4, 23.7), (339.4, 24.4), (345.4, 25.2), (351.4, 25.9), (357.4, 26.9), (363.4, 28.1), (369.2, 29.9), (375.0, 31.6), (380.7, 33.8), (386.0, 36.6), (390.9, 40.2), (395.4, 44.3), (399.5, 48.8), (403.2, 53.6), (406.3, 58.8), (409.1, 64.2), (411.6, 69.8), (414.1, 75.3), (416.4, 80.9), (418.5, 86.6), (421.3, 92.0)],
          "Smoke Gallery": [(359.0, 106.9), (364.6, 109.2), (370.7, 109.9), (376.7, 109.8), (382.8, 109.4), (388.9, 109.2), (395.0, 109.2), (401.0, 110.2), (406.8, 111.7), (412.7, 113.2), (418.7, 114.4)],
          "Navvies Crossing": [(445.2, 269.5), (449.6, 273.4), (453.7, 277.5), (458.0, 281.4), (463.1, 284.3), (468.6, 286.0), (474.5, 285.8), (480.3, 285.3), (485.6, 283.2), (489.3, 278.7), (492.3, 273.7), (495.3, 268.7), (498.6, 263.9), (504.0, 265.0)],
          "Convicts Walk": [(444.5, 432.0), (447.3, 437.1), (451.8, 440.8), (456.6, 444.1), (462.4, 443.2), (468.1, 441.6), (473.3, 438.9), (478.0, 435.4), (482.8, 431.9), (487.5, 428.3), (492.6, 425.4), (498.4, 424.6), (504.2, 425.2), (509.4, 427.7), (511.2, 433.3)],
          "Post Tube": [(287.8, 171.3), (287.7, 177.6), (289.0, 183.8), (291.5, 189.6), (294.6, 195.1), (297.6, 200.7), (300.6, 206.3), (303.5, 211.9)], "Post Tube south": [(312.6, 230.3), (315.2, 236.3), (317.9, 242.3), (320.5, 248.3), (323.1, 254.3), (325.6, 260.3), (327.9, 266.4), (330.0, 272.6), (331.9, 278.9), (333.8, 285.2), (335.4, 291.5), (336.9, 297.9), (338.3, 304.3), (339.6, 310.7), (340.7, 317.1), (341.4, 323.6), (342.2, 330.1), (343.1, 336.6), (344.2, 343.1), (345.9, 349.4), (347.3, 355.8), (348.6, 362.2), (349.9, 368.6), (351.3, 375.0), (352.8, 381.4), (354.2, 387.8), (355.8, 394.1), (357.4, 400.5), (359.4, 406.7), (362.1, 412.6), (364.9, 418.5), (367.9, 424.3), (370.8, 430.2), (373.4, 436.2), (375.1, 442.6), (376.2, 449.0)],
          "Dead Line": [(511.6, 119.9), (517.9, 122.2), (524.1, 125.0), (529.8, 128.6), (535.0, 133.0), (540.1, 137.5), (544.7, 142.5), (548.9, 147.8), (553.2, 153.0), (557.5, 158.3)], "Dead Line south": [(595.9, 228.5), (597.8, 234.7), (599.5, 240.9), (601.2, 247.1), (602.8, 253.3), (604.3, 259.5), (605.7, 265.8), (606.9, 272.1), (608.1, 278.5), (609.1, 284.8), (610.1, 291.2), (610.8, 297.6), (611.5, 304.0), (612.1, 310.4), (612.7, 316.8), (613.0, 323.2), (613.0, 329.6), (612.9, 336.1), (612.8, 342.5), (612.5, 348.9), (612.1, 355.3), (611.5, 361.7), (610.7, 368.1), (609.7, 374.5), (608.5, 380.8), (607.2, 387.1), (605.7, 393.3), (604.0, 399.5), (602.1, 405.7), (600.0, 411.8), (597.6, 417.7), (595.1, 423.6), (592.3, 429.5), (589.5, 435.2), (586.5, 440.9), (582.7, 446.1), (578.6, 451.0), (574.0, 455.6), (568.8, 459.3), (563.2, 462.4), (557.3, 465.0), (551.4, 467.6)],
          # the Bloodmere, which cuts four of those and the railway in two: how wide each stretch of it is, is in WIDE. What is left of each way counts as one place still (WITH)
          "Bloodmere": [(518., 198.), (556., 200.5)], "Blood west": [(278., 237.), (308., 221.), (331., 207.), (352., 192.5), (374., 172.)], "Blood pool": [(389., 161.5), (402., 161.5)], "Blood narrows": [(402., 161.5), (423., 171.), (436., 176.)],
          "Blood line": [(436., 176.), (443., 178.5), (452., 180.)], "Blood middle": [(452., 180.), (466., 183.), (489., 197.)], "Blood bay": [(489., 197.), (497., 197.)], "Blood east": [(556., 200.5), (598., 190.)], "Blood far": [(598., 190.), (632., 180.), (648., 176.)]}
BELOW = {"Dead Road": (-15., -9.3), "Gullet": (-16., -9.3), "Mourners Way": (-7.6, 9.), "Robbers Cut": (-9., 3.2), "Cleft": (-15., 14.), "Scenery Canal": (-15., -9.3), "The Main": (-7.6, 1.), "Smoke Gallery": (-8.6, 4.6), "Navvies Crossing": (-8.6, 2.2), "Convicts Walk": (-8.6, 3.2), "Post Tube": (-10.4, 3.4), "Dead Line": (-9.4, 10.6),
         "Post Tube south": (-10.4, 3.4), "Robbers Cut south": (-9., 3.2), "Cleft south": (-15., 14.), "Dead Line south": (-9.4, 10.6), **{n: (-15., 11.) for n in ("Bloodmere", "Blood west", "Blood pool", "Blood narrows", "Blood line", "Blood middle", "Blood bay", "Blood east", "Blood far")}}  # the ways that are not the railway: from what height to what
WIDE = {"Cleft": 8., "Post Tube": 5.8, "Dead Line": 6., "Post Tube south": 5.8, "Dead Line south": 6., "Bloodmere": 43., "Blood west": 12., "Blood pool": 20., "Blood narrows": 11.5, "Blood line": 10.5, "Blood middle": 17., "Blood bay": 24., "Blood east": 38., "Blood far": 25.}                                                     # how far to each side of its middle a way goes, where 4.6 m is not enough
WITH = {"Way in": "Lowgate", "Way out": "Lowgate", "Line4 south": "Line4", "Post Tube south": "Post Tube", "Robbers Cut south": "Robbers Cut", "Cleft south": "Cleft", "Dead Line south": "Dead Line",
        **{n: "Bloodmere" for n in ("Blood west", "Blood pool", "Blood narrows", "Blood line", "Blood middle", "Blood bay", "Blood east", "Blood far")}}                      # the train's two tunnels, drawn whenever the station is
#        a way from one to another: where it is, and from how far off you can see through it on the first side, and on the second
DOORS = [("OldTown", "Line1", (29., -36., -8.), 60., 60.), ("Line1", "Lowgate", (218.3, 4.2, -8.), 175., 999.),
         ("Lowgate", "Line2", (283.0, 35.7, -8.), 999., 175.), ("Line1", "Line2", (250., 20., -8.), 165., 165.),  # straight through the station
         ("Line2", "Exchange", (352.9, 81.2, -8.), 60., 40.),
         ("Line2", "Line3", (371.2, 90.1, -8.), 175., 175.), ("Lowgate", "Line3", (371.2, 90.1, -8.), 999., 60.),  # (the last looks right down the line into the station)
         ("Line3", "Terraces", (425.8, 143.6, -8.), 60., 85.),
         ("Line3", "Line4", (433.7, 162.5, -8.), 175., 175.), ("Line2", "Line4", (433.7, 162.5, -8.), 115., 40.), ("Exchange", "Line3", (371.2, 90.1, -8.), 28., 0.), ("Line4", "Infirmary", (456.1, 217.7, -8.), 60., 85.),
         ("Line4", "Line5", (467.6, 234.7, -8.), 175., 175.), ("Line3", "Line5", (467.6, 234.7, -8.), 145., 60.), ("Line5", "Gardens", (487.1, 308.7, -8.), 60., 110.),
         ("Line5", "Line6", (483.1, 329.0, -8.), 175., 175.), ("Line4", "Line6", (483.1, 329.0, -8.), 145., 60.), ("Line6", "Docks", (472.1, 395.6, -8.), 60., 110.),
         ("Line6", "Line7", (472.1, 416.1, -8.), 175., 175.), ("Line5", "Line7", (472.1, 416.1, -8.), 145., 60.), ("Line7", "Gaol", (462.4, 459.5, -8.), 60., 110.), ("Line7", "Docks", (472.1, 395.6, -8.), 42., 0.),
         ("Line7", "Line8", (449.6, 475.8, -8.), 175., 175.), ("Line6", "Line8", (449.6, 475.8, -8.), 145., 68.), ("Line8", "Theatre", (419.2, 517.7, -8.), 60., 110.), ("Line8", "Gaol", (462.4, 459.5, -8.), 75., 0.),
         # the ways that are not the railway: down inside a building at one end, a pit in the open with a railing round it at the other
         ("Infirmary", "Dead Road", (407.6, 226.3, -11.4), 24., 40.), ("Docks", "Dead Road", (398.5, 348., -9.), 110., 45.),
         ("Gaol", "Gullet", (547., 491., -12.8), 40., 70.), ("Gardens", "Gullet", (569.6, 332.1, -8.), 110., 45.),
         ("OldTown", "Mourners Way", (138.6, 14., 5.), 65., 70.), ("Lowgate", "Mourners Way", (214.4, 11.2, -7.), 90., 40.), ("Exchange", "Robbers Cut", (326.4, 176.5, 0.), 60., 24.), ("Infirmary", "Robbers Cut", (377.6, 207.9, -8.), 120., 60.),
         ("Terraces", "Cleft", (468.6, 157.9, -5.), 95., 105.), ("Gardens", "Cleft", (522.6, 254.7, -8.), 125., 100.),
         ("Theatre", "Scenery Canal", (379.4, 480., -10.9), 24., 30.), ("Docks", "Scenery Canal", (397.5, 430.5, -9.), 110., 45.), ("Lowgate", "The Main", (293.9, 14.3, -7.), 130., 95.), ("Terraces", "The Main", (424.1, 95.6, -5.), 95., 65.),
         # and what you see from the mouth of one of those across the hall it opens on
         ("Mourners Way", "Line2", (214.4, 11.2, -7.), 25., 115.), ("The Main", "Line1", (293.9, 14.3, -7.), 25., 110.), ("The Main", "Mourners Way", (293.9, 14.3, -7.), 25., 95.),
         ("The Main", "Cleft", (424.1, 95.6, -5.), 25., 155.), ("The Main", "Line3", (424.1, 95.6, -5.), 15., 0.), ("Dead Road", "Robbers Cut", (407.6, 226.3, -11.4), 15., 0.),
         # over the railway, two of them with a grating you can see through
         ("Exchange", "Smoke Gallery", (355., 104., 0.), 75., 40.), ("Terraces", "Smoke Gallery", (418.7, 114.4, -8.), 100., 45.), ("Line3", "Smoke Gallery", (391.7, 109.2, -4.), 14., 14.),
         ("Infirmary", "Navvies Crossing", (445.2, 269.5, -8.), 110., 45.), ("Gardens", "Navvies Crossing", (504., 265., -8.), 115., 45.),
         ("Docks", "Convicts Walk", (444.5, 432., -8.), 110., 45.), ("Gaol", "Convicts Walk", (511.2, 433.3, -8.), 110., 45.), ("Cleft", "Navvies Crossing", (522.6, 254.7, -8.), 15., 26.), ("Navvies Crossing", "Line5", (479.6, 285.2, -2.), 45., 0.), ("Line7", "Convicts Walk", (463.8, 442.8, -4.), 14., 14.),
         # the two long ones
         ("Exchange", "Post Tube", (291.3, 164.2, 0.), 60., 45.), ("Theatre", "Post Tube", (376.2, 449., -8.), 110., 60.), ("Terraces", "Dead Line", (505.8, 118.6, 7.), 110., 45.), ("Gaol", "Dead Line", (551.4, 467.6, -8.), 110., 60.), ("Dead Line", "Convicts Walk", (551.4, 467.6, -8.), 45., 68.),
         # out on to the blood, and what you see across it or through it
         ("Post Tube", "Bloodmere", (303.5, 211.9, -7.9), 70.0, 70.0), ("Post Tube", "Bloodmere", (312.6, 230.3, -8.0), 70.0, 70.0),
         ("Robbers Cut", "Bloodmere", (342.4, 185.7, -7.6), 45.0, 70.0), ("Robbers Cut", "Bloodmere", (362.1, 197.5, -7.9), 45.0, 70.0),
         ("Cleft", "Bloodmere", (478.7, 172.2, -5.2), 45.0, 170.0), ("Cleft", "Bloodmere", (515.6, 240.2, -7.3), 45.0, 170.0),
         ("Dead Line", "Bloodmere", (557.5, 158.3, -7.9), 80.0, 170.0), ("Dead Line", "Bloodmere", (595.9, 228.5, -7.9), 80.0, 170.0),
         ("Line4", "Bloodmere", (438.0, 169.3, -8.0), 70.0, 205.0), ("Line4", "Bloodmere", (449.5, 190.3, -8.0), 70.0, 205.0),
         ("Line3", "Bloodmere", (438.0, 169.3, -8.), 110., 150.), ("Line5", "Bloodmere", (449.5, 190.3, -8.), 125., 60.), ("Line2", "Bloodmere", (438.0, 169.3, -8.), 142., 45.), ("Terraces", "Bloodmere", (468.6, 157.9, -5.), 110., 40.), ("The Main", "Bloodmere", (468.6, 157.9, -5.), 104., 25.), ("Gardens", "Bloodmere", (522.6, 254.7, -8.), 90., 45.), ("Infirmary", "Bloodmere", (377.6, 207.9, -8.), 90., 45.),
         ("Line3", "Cleft", (438.0, 169.3, -8.), 70., 115.), ("Line4", "Cleft", (438.0, 169.3, -8.), 60., 70.), ("Line4", "Cleft", (449.5, 190.3, -8.), 40., 90.), ("Cleft", "Dead Line", (595.9, 228.5, -7.9), 30., 16.), ("Line4", "Dead Line", (438.0, 169.3, -8.), 40., 30.), ("Cleft", "Dead Line", (557.5, 158.3, -7.9), 115., 45.), ("Line4", "Dead Line", (595.9, 228.5, -7.9), 30., 40.), ("Gardens", "Cleft", (478.7, 172.2, -5.2), 30., 20.), ("Post Tube", "Robbers Cut", (327., 209., -8.), 55., 45.)]
SPREAD = 150                                                           # how many things are switched in one frame, so that it never stutters


def along(x, y):
    return RADIUS * math.atan2(x - CORE[0], CORE[1] - y)


def off(x, y, a, b):
    """How far a place is from the straight line between two others."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0., min(1., ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.dist((x, y), (a[0] + t * dx, a[1] + t * dy))


def of(x, y, z):
    """Which district a place is in."""
    for name, q in TRACKS.items():
        lo, hi = BELOW.get(name, (-9., -3.))
        if lo < z < hi and min(off(x, y, a, b) for a, b in zip(q, q[1:])) < WIDE.get(name, 4.6):
            return WITH.get(name, name)
    for name, ((x0, y0), turn, (u0, u1), (v0, v1), (z0, z1)) in HALLS.items():
        c, s, dx, dy = math.cos(math.radians(turn)), math.sin(math.radians(turn)), x - x0, y - y0
        if u0 <= dx * c + dy * s <= u1 and v0 <= dx * s - dy * c <= v1 and z0 < z < z1:
            return name
    for name, (a, b) in LINES.items():
        if a <= along(x, y) <= b and abs(math.dist((x, y), CORE) - RADIUS) < 5. and -9. < z < -3.:
            return name
    return OLD


def seen(x, y, z):
    """The districts to draw for somebody standing there."""
    here = of(x, y, z)
    out = {here}
    for a, b, at, first, second in DOORS:
        if here in (a, b) and math.dist(at, (x, y, z)) < (first if here == a else second):
            out |= {a, b}
    return out


class Switch:
    """Turns districts on and off as you walk. Things nobody tagged are left alone."""
    def __init__(self, world, unreal):
        find = unreal.GameplayStatics.get_all_actors_with_tag
        self.all = {n: list(find(world, "District:" + n)) for n in [OLD] + list(HALLS) + list(LINES) + [n for n in TRACKS if n not in WITH]}
        self.on, self.todo = {n: True for n in self.all}, []           # todo: [district, on, how far through it]

    def tick(self, x, y, z, also=None):
        """also: somewhere else you can see from, if you can."""
        want = seen(x, y, z) | (seen(*also) if also else set())
        for n in self.all:
            if self.on[n] != (n in want):
                self.on[n] = n in want
                self.todo = [t for t in self.todo if t[0] != n] + [[n, self.on[n], 0]]
        self.todo.sort(key=lambda t: not t[1])                         # what you are about to see comes first
        left = SPREAD
        while self.todo and left > 0:
            t = self.todo[0]
            part = self.all[t[0]][t[2]:t[2] + left]
            for a in part:
                a.set_actor_hidden_in_game(not t[1])
            t[2] += len(part)
            left -= len(part)
            if t[2] >= len(self.all[t[0]]):
                self.todo.pop(0)
