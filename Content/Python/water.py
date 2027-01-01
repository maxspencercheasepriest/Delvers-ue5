"""Deep water: when you are in it, how it carries you, and how it drowns you. Plain numbers, no Unreal, so Scripts/test_water.py can check it.
Lengths are cm in Unreal's directions; feet is the height of the bottom of your boots."""
import math

#        map            for each water: where it is, how high it stands, which way and how fast it runs (cm a second), and how loud it is.
#                       x and y are measured from "at", along axes turned by "turn" degrees
RIVERS = {"LanternRow": [dict(at=(0., 0.), turn=0., x=(5600., 6400.), y=(-3200., 2800.), top=-115., flow=(0., 110.), loud=1.),
                         dict(at=(42978.6, 38691.1), turn=-78.337, x=(-3200., 3200.), y=(-1800., 1800.), top=-915., flow=(0., 0.), loud=.35)]}   # the dock basin, which only laps
SHALLOW = {}                                                           # the same for water you can wade in, filled in by wading.py
EYES = 162.                                                            # how high your eyes are above your feet
IN, OUT = 115., 95.                                                    # depth at which you start to swim, and at which you can stand again
FLOAT = 147.                                                           # how deep your feet hang when you keep your head up
SWIM = 170.
HEARD = 2200.                                                          # how far from its edge you hear water running
TIRES = 25.                                                            # seconds in a heavy coat before you can't keep your head up
AIR = 14.                                                              # seconds you can hold your breath
CHOKE = 12.                                                            # health lost each second after that
DEAD = 2.6                                                             # seconds in the dark before you are back at the start


def within(r, x, y):
    """A place in a water's own axes."""
    c, s, x, y = math.cos(math.radians(r["turn"])), math.sin(math.radians(r["turn"])), x - r["at"][0], y - r["at"][1]
    return x * c + y * s, y * c - x * s


def covers(r, x, y):
    u, v = within(r, x, y)
    return r["x"][0] < u < r["x"][1] and r["y"][0] < v < r["y"][1]


def struck(name, a, b):
    """Where a bullet going from a to b (metres) meets water: metres from a, or None. Water is nothing to bump into, so it has to be asked."""
    first = None
    for r in (*RIVERS.get(name, ()), *SHALLOW.get(name, ())):
        top = r["top"] / 100.
        if a[2] > top >= b[2]:
            k = (a[2] - top) / (a[2] - b[2])
            if (first is None or k < first) and covers(r, (a[0] + (b[0] - a[0]) * k) * 100., (a[1] + (b[1] - a[1]) * k) * 100.):
                first = k
    return None if first is None else first * math.dist(a, b)


class Swimmer:
    def __init__(self, name):
        self.all = RIVERS.get(name, [])
        self.river = self.all[0] if self.all else None                 # the one you are in, or were in last
        self.swimming, self.under = False, False
        self.tired, self.air, self.health, self.dead = 0., AIR, 100., 0.
        self.vx = self.vy = self.vz = 0.
        self.strong = 1.                                               # how much longer you last than most (perks.py)

    def over(self, x, y):
        for r in self.all:
            if covers(r, x, y):
                self.river = r
                return True
        return False

    def loud(self, x, y, z=None):
        """How loud the nearest water is from here, 0 to 1. z: how high you are, because it isn't heard floors above or down in the mine either."""
        most = 0.
        for r in self.all:
            u, v = within(r, x, y)
            away = math.hypot(max(r["x"][0] - u, 0., u - r["x"][1]), max(r["y"][0] - v, 0., v - r["y"][1]))
            if z is not None:
                away = math.hypot(away, max(0., abs(z - r["top"]) - 400.))
            most = max(most, r["loud"] * max(0., 1. - away / HEARD) ** 2)
        return most

    def tick(self, dt, x, y, feet, speed, ground=None, step=None, want=(0., 0.), dive=False):
        """speed: how fast you were moving (x, y, z) when you came to this moment. ground: height of what is under you, step: of what is just
        ahead, or None. want: which way you are trying to go, length up to 1. Returns (velocity to swim at or None, what happened)."""
        said = []
        if self.dead > 0.:
            self.dead -= dt
            if self.dead <= 0.:
                self.__dict__.update(swimming=False, under=False, tired=0., air=AIR, health=100., dead=0.)
                return None, ["back"]
            return (0., 0., -25.), said
        here = self.over(x, y)
        depth = self.river["top"] - feet if here else 0.
        if not self.swimming and depth > IN:
            self.swimming = True
            self.vx, self.vy, self.vz = speed
            said.append("splash")
        elif self.swimming and (not here or depth < 10. or (depth < OUT and ground is not None and feet - ground < 25.)):
            self.swimming = False
            said.append("out")
        self.under = here and feet + EYES < self.river["top"]
        if not self.swimming:
            self.tired = max(0., self.tired - dt * 3.)
        else:
            before, self.tired = self.tired, min(TIRES, self.tired + dt / self.strong)
            for when, what in ((TIRES * .65, "tiring"), (TIRES, "sinking")):
                if before < when <= self.tired:
                    said.append(what)
        if self.under:
            self.air = max(0., self.air - dt)
            if self.air <= 0.:
                self.health = max(0., self.health - CHOKE * dt)
                if self.health <= 0.:
                    self.dead = DEAD
                    return (0., 0., -25.), said + ["drowned"]
        else:
            if self.air < AIR * .5 and self.swimming:
                said.append("gasp")
                self.air = AIR * .5
            self.air = min(AIR, self.air + dt * 6.)
        if not self.swimming:
            return None, said
        spent = self.tired >= TIRES
        deep = self.river["top"] - (400. if dive or spent else FLOAT)
        if ground is not None:
            deep = max(deep, ground + 2.)
        if step is not None and feet - 60. < step < feet + 50. and (want[0] or want[1]):
            deep = max(deep, step + 4.)                                 # the steps lift you out, even when you are spent
        slow = .7 if spent else 1.
        rise = max(-60. if spent and not dive else -150., min(150., (deep - feet) * 3.))
        k = min(1., dt * 3.)
        fx, fy = self.river["flow"]
        self.vx += (fx + want[0] * SWIM * slow - self.vx) * k
        self.vy += (fy + want[1] * SWIM * slow - self.vy) * k
        self.vz += (rise - self.vz) * min(1., dt * 5.)
        return (self.vx, self.vy, self.vz), said
