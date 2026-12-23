"""The city is a ring of districts, joined by railway tunnels you can't see far along. Only the ones you could see are drawn and lit; the
rest wait in the dark until you come near. Everything stays solid the whole time, so whatever lives there can still walk about.
build_lantern_row.py tags every model and lamp with the district it is in; init_unreal.py runs Switch while you play.
Metres, in the game's directions (y the other way round from the layouts in Art). Plain numbers, no Unreal, except Switch."""
import math

CORE, RADIUS = (26., 400.), 440.                                       # the heart of the beast, and the circle the railway follows round it
OLD = "OldTown"
#        a hall and everything round it: a corner, which way it runs (degrees), along from and to, across from and to, down and up to
HALLS = {"Lowgate": ((218.285, 4.239), 25.913, (-1., 100.), (-45., 45.), (-13., 45.))}
#        a tunnel on the circle: metres along it, from and to, with 0 due north of the core
LINES = {"Line1": (-24., 199.)}
#        a way from one to another: where it is, and from how far off you can see through it on the first side, and on the second
DOORS = [("OldTown", "Line1", (29., -36., -8.), 60., 60.), ("Line1", "Lowgate", (218.3, 4.2, -8.), 175., 999.)]
SPREAD = 150                                                           # how many things are switched in one frame, so that it never stutters


def along(x, y):
    return RADIUS * math.atan2(x - CORE[0], CORE[1] - y)


def of(x, y, z):
    """Which district a place is in."""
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
        self.all = {n: list(find(world, "District:" + n)) for n in [OLD] + list(HALLS) + list(LINES)}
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
