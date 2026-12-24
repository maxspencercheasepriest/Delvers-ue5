"""The shooting gallery behind Crowther & Vale: iron figures at 10, 20 and 30 m that stand in for the Hollowed. They are as big,
and what would kill one of those (Hollowed.shot in hollowed.py) knocks one of these down; less only rocks it. Then it gets up again. A line at the top left says where you hit.
Shooting costs nothing in here: what you fire goes straight back in your pocket. Metres, in Unreal's directions. The room itself is Art/range_kit.py."""
import math

import guns as G
import hollowed as H

BOX = (-37.1, .9, -22.7, -14.7)                                        # the room: x from, to, y from, to
FLOOR, LINE = .14, -3.9                                                # its floor, and where your eye is when you stand at the counter (x)
DOOR, LIT = (-2., -14.6), 20.                                          # the doorway, and how near you must be to it, or in the room, for the lamps to be on
FIGURES = [(10., -21.35, 0.), (20., -18.9, 1.35), (30., -20.1, 0.)]    # how far off, where across the room, and how far to each side it travels
BOARDS = [(10., -16.65), (20., -21.75), (30., -17.95)]                 # the round targets, which keep their bullet holes
SPEED = 1.3                                                            # m/s, about what one of them walks at
FALL, DOWN, RISE, FLAT = .28, 2.6, .8, 84.                             # seconds to go down, to stay there and to get up; degrees it goes over
ROCK, SWAY, HEAL = 9., .35, 4.                                         # how far a hit that isn't enough tips it, for how long, and how long until it counts as fresh again
STILL = 20.                                                            # tipped further than this there is nothing to hit
LOW, WAIST, CHEST, EYES, SKULL = .25, .17, .25, H.EYES, .14            # the plate: where the body starts, half its width low down and at the chest, the middle of the head and its radius
SHOULDER = H.SHAPES["Hollowed"][1]


def wide(z):
    """Half the plate's width this far above the floor, or None where there is no plate. A post holds it up."""
    if abs(z - EYES) < SKULL:
        return math.sqrt(SKULL ** 2 - (z - EYES) ** 2)
    if LOW <= z <= SHOULDER:
        return WAIST + (CHEST - WAIST) * (z - LOW) / (SHOULDER - LOW)
    return .05 if SHOULDER < z < EYES else None


class Figure:
    alive, boss, sound = True, False, "Hit_Metal"                      # sound: what a bullet makes on it (held.py)
    shape, shot = H.SHAPES["Hollowed"], H.Hollowed.shot

    def __init__(self, i, actor=None):
        far, y, self.runs = FIGURES[i]
        self.i, self.actor, self.far, self.mid = i, actor, far, y
        self.at, self.way = (LINE - far, y, FLOOR), 1.
        self.since, self.tip, self.drawn = None, 0., None              # since: how long ago it was knocked down
        self.full, self.health, self.felt, self.struck = H.HEALTH, H.HEALTH, (None, 0.), 9.   # struck: how long ago it was last hit

    def met(self, a, b):
        """Where a bullet going from a to b meets the plate, as hollowed.py gives it."""
        x, y, z = self.at
        if self.tip > STILL or (a[0] - x) * (b[0] - x) > 0. or a[0] == b[0]:
            return None
        k = (x - a[0]) / (b[0] - a[0])
        half = wide(a[2] + (b[2] - a[2]) * k - z)
        if half is None or abs(a[1] + (b[1] - a[1]) * k - y) > half:
            return None
        return k * math.dist(a, b), (1. if a[0] > x else -1., 0., 0.), "MI_Plate", self

    def tick(self, dt):
        self.struck += dt
        if self.since is None:
            self.tip = ROCK * math.sin(math.pi * self.struck / SWAY) if self.struck < SWAY else 0.
            if self.struck > HEAL:
                self.health = self.full
        if self.since is not None:
            self.since += dt
            t = self.since
            self.tip = FLAT * (min(1., t / FALL) ** 2 if t < FALL + DOWN else max(0., 1. - (t - FALL - DOWN) / RISE))
            if t >= FALL + DOWN + RISE:
                self.since, self.tip, self.health = None, 0., self.full
        elif self.runs:
            y = self.at[1] + self.way * SPEED * dt
            if abs(y - self.mid) > self.runs:
                y, self.way = self.mid + math.copysign(self.runs, y - self.mid), -self.way
            self.at = (self.at[0], y, self.at[2])


class Gallery:
    def __init__(self, loop, actors, lamps):
        """actors: {number: the figure}. lamps: the room's lights, which are out while nobody is near."""
        self.loop, self.held, self.lamps, self.lit = loop, loop.held, lamps, None
        self.all = [Figure(i, a) for i, a in sorted(actors.items()) if i < len(FIGURES)]
        self.told, self.wait = None, 0.                                # the shot there is something to say about, and how long until it is said
        self.held.targets = self.all
        for f in self.all:
            f.actor.set_actor_enable_collision(False)                  # met() is what stops bullets
            self.place(f)

    @staticmethod
    def inside(p):
        return BOX[0] < p[0] < BOX[1] and BOX[2] < p[1] < BOX[3] and abs(p[2] - FLOOR) < 2.5

    def tick(self, dt, me):
        within = self.inside(me)
        lit = within or math.dist(me[:2], DOOR) < LIT
        if lit != self.lit:
            self.lit = lit
            for a in self.lamps:
                a.set_actor_hidden_in_game(not lit)
        if self.told is not None:
            self.wait -= dt
            if self.wait <= 0.:
                self.tell()
        for f in self.all:
            if within or f.since is not None:
                f.tick(dt)
                self.place(f)
        if within:
            for n, q in self.held.guns.items():
                q["spare"] = G.GUNS[n]["carry"] - G.GUNS[n]["holds"]

    def place(self, f):
        now = (f.at[1], f.tip)
        if now != f.drawn:
            f.drawn = now
            self.loop.stand_at(f.actor, f.at, -90., -f.tip)            # it faces +X, and goes over backwards

    def hit(self, b, f, at, metres):
        """A bullet has gone into one. Pellets from one cartridge are added up."""
        up = at[2] - f.at[2]
        if self.told is not None and self.told[0] is not b.shot:
            self.tell()
        f.health -= f.shot(G.GUNS[b.name], metres, up, getattr(b, "power", 1.), b.shot)
        f.struck, dead = 0., f.health <= 0.
        if dead and f.since is None:
            f.since = 0.
        self.told = (b.shot, "Head" if H.part(f.shape, up) > 1. or self.told and self.told[1] == "Head" else "Body", metres, f)
        self.wait = .12
        self.held.struck(dead)

    def tell(self):
        _, where, metres, f = self.told
        left = 100. * f.health / f.full
        self.held.say("%s, %.0f m. %s" % (where, metres, "That kills one of the Hollowed" if left <= 0. else "It would have %.0f%% of its health left" % left))
        self.told = None
