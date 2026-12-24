"""The city is a ring of districts, joined by railway tunnels you can't see far along. Only the ones you could see are drawn and lit; the
rest wait in the dark until you come near. Everything stays solid the whole time, so whatever lives there can still walk about.
build_lantern_row.py tags every model and lamp with the district it is in; init_unreal.py runs Switch while you play.
Metres, in the game's directions (y the other way round from the layouts in Art). Plain numbers, no Unreal, except Switch."""
import math

CORE, RADIUS = (26., 400.), 440.                                       # the heart of the beast, and the circle the railway follows round it
OLD = "OldTown"
#        a hall and everything round it: a corner, which way it runs (degrees), along from and to, across from and to, down and up to
HALLS = {"Lowgate": ((218.285, 4.239), 25.913, (-1., 100.), (-45., 45.), (-13., 45.)),
         "Exchange": ((355.674, 77.548), 127.163, (4.6, 150.), (-60., 60.), (-9., 50.)),
         "Terraces": ((422.620, 145.838), 324.413, (4.6, 105.), (-52., 52.), (-10., 50.)),
         "Infirmary": ((460.877, 215.861), 158.663, (4.6, 92.), (-56., 56.), (-12.5, 44.)),
         "Gardens": ((482.277, 309.067), 355.913, (4.6, 106.), (-58., 58.), (-12., 46.)),
         "Docks": ((476.794, 396.615), 191.663, (4.6, 106.), (-58., 58.), (-13.5, 44.)),
         "Gaol": ((457.955, 457.672), 22.913, (4.6, 106.), (-50., 50.), (-14., 42.)),
         "Theatre": ((422.988, 520.440), 215.663, (4.6, 94.), (-48., 48.), (-13., 38.))}
#        a tunnel on the circle: metres along it, from and to, with 0 due north of the core
LINES = {"Line1": (-24., 199.)}
#        a tunnel that goes its own way: the middle of it, bend by bend
TRACKS = {"Way in": [(142.3, -71.8), (145.9, -67.6), (151.0, -61.6), (156.4, -55.8), (162.0, -50.2), (167.8, -44.9), (173.9, -39.9), (180.2, -35.1), (186.7, -30.6), (193.4, -26.4), (200.3, -22.5), (207.3, -18.9), (214.5, -15.4), (221.7, -11.9)], "Way out": [(293.6, 23.1), (300.8, 26.6), (308.0, 30.1), (315.2, 33.3), (322.5, 36.3), (330.0, 39.0), (337.5, 41.3), (345.1, 43.3), (352.9, 45.0), (360.6, 46.3), (368.5, 47.3), (376.4, 47.9), (384.2, 48.2), (389.7, 48.4)],
          "Line2": [(283.2, 35.8), (304.6, 46.2), (308.2, 48.0), (315.3, 51.7), (322.3, 55.5), (329.2, 59.6), (336.0, 63.8), (342.7, 68.2), (349.2, 72.8), (355.7, 77.5), (362.0, 82.5), (368.2, 87.5), (371.2, 90.1)],
          "Line3": [(371.2, 90.1), (374.2, 92.7), (380.2, 98.1), (386.1, 103.5), (391.7, 109.2), (397.3, 114.9), (402.7, 120.8), (407.9, 126.9), (413.0, 133.1), (417.9, 139.4), (422.6, 145.8), (427.2, 152.4), (431.6, 159.1), (433.7, 162.5)],
          "Line4": [(433.7, 162.5), (435.9, 165.9), (440.0, 172.7), (443.9, 179.7), (447.7, 186.7), (451.3, 193.9), (454.7, 201.1), (457.9, 208.4), (460.9, 215.9), (463.7, 223.3), (466.3, 230.9), (467.6, 234.7)],
          "Line5": [(467.6, 234.7), (468.8, 238.5), (471.1, 246.2), (473.2, 253.9), (475.1, 261.7), (476.8, 269.5), (478.3, 277.3), (479.6, 285.2), (480.7, 293.1), (481.6, 301.1), (482.3, 309.1), (482.7, 317.1), (483.0, 325.0), (483.1, 329.0)],
          "Line6": [(483.1, 329.0), (483.1, 333.0), (483.0, 341.0), (482.8, 349.0), (482.3, 357.0), (481.6, 365.0), (480.7, 372.9), (479.6, 380.9), (478.3, 388.8), (476.8, 396.6), (475.1, 404.4), (473.2, 412.2), (472.1, 416.1)],
          "Line7": [(472.1, 416.1), (471.1, 419.9), (468.8, 427.6), (466.4, 435.2), (463.8, 442.8), (461.0, 450.3), (458.0, 457.7), (454.7, 465.0), (451.3, 472.2), (449.6, 475.8)],
          "Line8": [(449.6, 475.8), (447.8, 479.4), (444.1, 486.5), (440.2, 493.5), (436.2, 500.4), (432.0, 507.2), (427.6, 513.9), (423.0, 520.4), (418.2, 526.9), (413.3, 533.2), (410.8, 536.3)],
          "Dead Road": [(406.5, 226.7), (400.1, 229.4), (396.8, 235.5), (395.5, 242.4), (394.8, 249.3), (393.4, 256.2), (391.5, 262.9), (390.5, 269.8), (390.2, 276.8), (391.2, 283.8), (392.6, 290.6), (394.0, 297.5), (395.4, 304.3), (397.3, 311.1), (399.2, 317.8), (400.5, 324.7), (401.0, 331.7), (400.2, 338.6), (399.0, 345.5), (397.6, 352.4)],
          "Gullet": [(547.5, 489.8), (550.4, 483.5), (553.7, 477.3), (556.5, 470.9), (559.3, 464.5), (562.4, 458.2), (565.6, 452.0), (569.1, 445.9), (573.0, 440.1), (577.1, 434.5), (580.8, 428.5), (583.8, 422.2), (586.5, 415.7), (588.4, 409.0), (588.6, 402.0), (587.4, 395.1), (584.9, 388.6), (582.1, 382.2), (579.4, 375.8), (577.2, 369.1), (575.7, 362.3), (574.1, 355.5), (572.1, 348.8), (570.6, 341.9), (569.8, 335.0), (569.3, 328.0)]}
BELOW = {"Dead Road": (-15., -9.3), "Gullet": (-16., -9.3)}              # these run deeper than the railway, and under other things: from what height to what
WITH = {"Way in": "Lowgate", "Way out": "Lowgate"}                      # the train's two tunnels, drawn whenever the station is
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
         # the two ways that are not the railway: down inside a building at one end, a pit in the open with a railing round it at the other
         ("Infirmary", "Dead Road", (407.6, 226.3, -11.4), 24., 40.), ("Docks", "Dead Road", (398.5, 348., -9.), 110., 45.),
         ("Gaol", "Gullet", (547., 491., -12.8), 40., 70.), ("Gardens", "Gullet", (569.6, 332.1, -8.), 110., 45.)]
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
        if lo < z < hi and min(off(x, y, a, b) for a, b in zip(q, q[1:])) < 4.6:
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

    def tick(self, x, y, z):
        want = seen(x, y, z)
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
