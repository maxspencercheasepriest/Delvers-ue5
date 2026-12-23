"""Deep water: when you are in it, how it carries you, and how it drowns you. Plain numbers, no Unreal, so Scripts/test_water.py can check it.
Lengths are cm in Unreal's directions; feet is the height of the bottom of your boots."""
import math

#        map            where it is, how high it stands, and which way and how fast it runs (cm a second)
RIVERS = {"LanternRow": dict(x=(5600., 6400.), y=(-3200., 2800.), top=-115., flow=(0., 110.))}
EYES = 162.                                                            # how high your eyes are above your feet
IN, OUT = 115., 95.                                                    # depth at which you start to swim, and at which you can stand again
FLOAT = 147.                                                           # how deep your feet hang when you keep your head up
SWIM = 170.
TIRES = 25.                                                            # seconds in a heavy coat before you can't keep your head up
AIR = 14.                                                              # seconds you can hold your breath
CHOKE = 12.                                                            # health lost each second after that
DEAD = 2.6                                                             # seconds in the dark before you are back at the start


def struck(name, a, b):
    """Where a bullet going from a to b (metres) meets the river: metres from a, or None. The river itself is nothing to bump into, so it has to be asked."""
    r = RIVERS.get(name)
    top = r["top"] / 100. if r else 0.
    if not r or not a[2] > top >= b[2]:
        return None
    k = (a[2] - top) / (a[2] - b[2])
    x, y = (a[0] + (b[0] - a[0]) * k) * 100., (a[1] + (b[1] - a[1]) * k) * 100.
    return k * math.dist(a, b) if r["x"][0] < x < r["x"][1] and r["y"][0] < y < r["y"][1] else None


class Swimmer:
    def __init__(self, name):
        self.river = RIVERS.get(name)
        self.swimming, self.under = False, False
        self.tired, self.air, self.health, self.dead = 0., AIR, 100., 0.
        self.vx = self.vy = self.vz = 0.

    def over(self, x, y):
        r = self.river
        return bool(r) and r["x"][0] < x < r["x"][1] and r["y"][0] < y < r["y"][1]

    def loud(self, x, y):
        """How loud the river is from here, 0 to 1."""
        r = self.river
        if not r:
            return 0.
        away = math.hypot(max(r["x"][0] - x, 0., x - r["x"][1]), max(r["y"][0] - y, 0., y - r["y"][1]))
        return max(0., 1. - away / 2200.) ** 2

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
            before, self.tired = self.tired, min(TIRES, self.tired + dt)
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
