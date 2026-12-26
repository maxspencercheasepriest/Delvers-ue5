"""The shooting gallery behind Crowther & Vale: iron figures at 10, 20 and 30 m that stand in for the Hollowed. They are as big,
and what would kill one of those (Hollowed.shot in hollowed.py) knocks one of these down; less only rocks it. Then it gets up again. A line at the top left says where you hit.
Behind them a Delver runs from side to side with his gun up. He takes what another player would (PLAYER in guns.py), wherever his body really is that moment.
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
# the Delver: how far off, the middle of his run and how far it goes each side; m/s, and how quickly he turns about; health; seconds on the floor, and until a wound is forgotten (the volley gun takes 12 to load)
BACK, MIDDLE, RUNS, PACE, TURN, HEALTH, LIES, MENDS = 28., -18.75, 2.7, 4.2, 14., 100., 3., 15.
JOG = 4.6                                                              # m/s Unreal's jog is made for, so that his feet don't slide
#        where he can be hit: from this bone to that one, and how thick. The first is his head, which carries on past the bone at its foot
LIMBS = [("neck_01", "head", .125), ("pelvis", "neck_01", .19), ("thigh_l", "calf_l", .085), ("thigh_r", "calf_r", .085), ("calf_l", "foot_l", .06), ("calf_r", "foot_r", .06)]
CROWN = .09                                                            # from the bone at the foot of the skull to the middle of the head
#        those bones on somebody standing still, if his own can't be read: forward, to his right, up
STANDING = {"neck_01": (0., 0., 1.50), "head": (.02, 0., 1.60), "pelvis": (0., 0., .95), "thigh_l": (0., -.10, .92), "thigh_r": (0., .10, .92), "calf_l": (.03, -.12, .50), "calf_r": (.03, .12, .50), "foot_l": (0., -.13, .09), "foot_r": (0., .13, .09),
            "hand_r": (.14, .16, 1.38), "hand_l": (.52, .02, 1.40)}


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

    def place(self, loop):
        now = (self.at[1], self.tip)
        if now != self.drawn:
            self.drawn = now
            loop.stand_at(self.actor, self.at, -90., -self.tip)        # it faces +X, and goes over backwards

    def take(self, gun, metres, at, power, cart):
        """A bullet has gone into it: gives back whether that was the head, and whether it is down."""
        up = at[2] - self.at[2]
        self.health -= self.shot(gun, metres, up, power, cart)
        self.struck, dead = 0., self.health <= 0.
        if dead and self.since is None:
            self.since = 0.
        return H.part(self.shape, up) > 1., dead

    def verdict(self, harm):
        return "That kills one of the Hollowed" if self.health <= 0. else "It would have %.0f%% of its health left" % (100. * self.health / self.full)


def rod(a, b, p, q, r):
    """Where a bullet going from a to b first comes within r of the line from p to q: (distance, facing), or None."""
    L = math.dist(a, b)
    if L < 1e-9:
        return None
    w = [(v - u) / L for u, v in zip(a, b)]
    best = None
    axis = [v - u for u, v in zip(p, q)]
    n = max(1, int(math.sqrt(sum(c * c for c in axis)) / (r * .5)) + 1)   # as a row of balls, close enough together to be smooth
    for i in range(n + 1):
        c = [u + v * i / n for u, v in zip(p, axis)]
        o = [u - v for u, v in zip(a, c)]
        h = sum(u * v for u, v in zip(o, w))
        away = sum(u * u for u in o) - r * r
        k = h * h - away
        if k <= 0. or away < 0.:
            continue
        d = -h - math.sqrt(k)
        if 0. <= d <= L and (best is None or d < best[0]):
            best = d, tuple((u + v * d) / r for u, v in zip(o, w))
    return best


class Delver:
    alive, boss, sound, far = True, False, "Hit_Soft", BACK

    def __init__(self, actor, rifle, moves, armed):
        """moves: his animations {left, right, fwd, die}, None for any there isn't. armed: do they hold a gun? If not it is held out in front of him."""
        self.actor, self.rifle, self.moves, self.armed = actor, rifle, moves, armed
        self.sides = bool(moves.get("left") and moves.get("right"))    # he can keep his front to you
        self.at, self.v, self.way = (LINE - BACK, MIDDLE, FLOOR), 0., 1.
        self.yaw, self.health, self.struck, self.since, self.felt, self.tip, self.doing = 0., HEALTH, 99., None, (None, 0.), 0., None
        self.bones, self.gun_at = {}, None
        self.read()

    # ---- where he is
    def front(self):
        a = math.radians(self.yaw)
        return math.cos(a), math.sin(a)

    def read(self):
        """Where his bones are this frame, in metres."""
        f, c = self.front(), getattr(self.actor, "skeletal_mesh_component", None)
        for n, (on, side, up) in STANDING.items():
            if c is not None and c.does_socket_exist(n):
                p = c.get_socket_location(n)
                self.bones[n] = p.x / 100., p.y / 100., p.z / 100.
            else:
                self.bones[n] = self.at[0] + f[0] * on - f[1] * side, self.at[1] + f[1] * on + f[0] * side, self.at[2] + up
        p, q = self.bones["neck_01"], self.bones["head"]
        k = CROWN / max(.01, math.dist(p, q))
        self.crown = tuple(v + (v - u) * k for u, v in zip(p, q))

    def met(self, a, b):
        if self.since is not None:
            return None
        got = []
        for p, q, r in LIMBS:
            h = rod(a, b, self.crown, self.crown, r) if q == "head" else rod(a, b, self.bones[p], self.bones[q], r)
            if h:
                got.append(h)
        return (*min(got), "MI_Flesh", self) if got else None

    # ---- what he does
    def do(self, what, again=True):
        m = self.moves.get(what)
        if what != self.doing and m:
            self.actor.skeletal_mesh_component.play_animation(m, again)
        self.doing = what

    def tick(self, dt):
        self.struck += dt
        if self.since is not None:
            self.since += dt
            if not self.moves.get("die"):
                self.tip = FLAT * min(1., self.since / FALL) ** 2
            if self.since > LIES:                                      # and he is up and running again
                self.since, self.tip, self.health, self.doing, self.v, self.gun_at = None, 0., HEALTH, None, 0., None
            return
        if self.struck > MENDS:
            self.health = HEALTH
        if (self.at[1] - MIDDLE) * self.way > RUNS - PACE * PACE / (2. * TURN):   # starts to stop in time
            self.way = -self.way
        self.v += max(-TURN * dt, min(TURN * dt, self.way * PACE - self.v))
        self.at = (self.at[0], max(MIDDLE - RUNS, min(MIDDLE + RUNS, self.at[1] + self.v * dt)), self.at[2])
        if self.sides:
            self.do("right" if self.v > 0. else "left")                # he faces +X, which has +Y on its right
        else:
            self.do("fwd")
            off = (90. * self.way - self.yaw + 180.) % 360. - 180.
            self.yaw += max(-540. * dt, min(540. * dt, off))
        self.actor.skeletal_mesh_component.set_play_rate(max(.35, abs(self.v) / JOG))

    def place(self, loop):
        loop.stand_at(self.actor, self.at, self.yaw - 90., -self.tip)  # (a body's front is its own +Y)
        if self.since is None:
            self.read()                                                # his bones go with him, so this has to come after
            r, l = self.bones["hand_r"], self.bones["hand_l"]
            if not self.armed or math.dist(r, l) < .1:
                f, p = self.front(), self.bones["neck_01"]
                r = p[0] + f[0] * .22 - f[1] * .1, p[1] + f[1] * .22 + f[0] * .1, p[2] - .14
                l = r[0] + f[0], r[1] + f[1], r[2]
            k = 1. / math.dist(r, l)
            way = tuple((v - u) * k for u, v in zip(r, l))             # the barrel lies from his right hand to his left
            self.gun_at = (r[0] + way[0] * .06, r[1] + way[1] * .06, r[2] + .04), math.degrees(math.atan2(way[1], way[0])), math.degrees(math.asin(max(-1., min(1., way[2])))), 0.
        elif self.gun_at:                                              # it drops where he stood
            (x, y, z), yaw, pitch, _ = self.gun_at
            z = max(self.at[2] + .04, z - 5. * self.since * .033)
            self.gun_at = (x, y, z), yaw, pitch * .8, min(90., 300. * self.since)
        if self.rifle and self.gun_at:
            loop.stand_at(self.rifle, self.gun_at[0], self.gun_at[1], self.gun_at[3], self.gun_at[2])

    # ---- being shot
    def take(self, gun, metres, at, power, cart):
        head = math.dist(at, self.crown) < LIMBS[0][2] + .01
        if head:
            much = HEALTH * power * 1.001
        else:
            had = self.felt[1] if self.felt[0] is cart else 0.         # everything fired by one pull of the trigger does no more than one full shot
            much = min(gun["player"] - had, gun["player"] * G.share(gun) * power)
            self.felt = cart, had + much
        self.health -= much
        self.struck, dead = 0., self.health <= 0.
        if dead and self.since is None:
            self.since = 0.
            self.do("die", False)
        return head, dead

    def verdict(self, harm):
        return "%.0f damage, which kills a Delver" % harm if self.health <= 0. else "%.0f damage. He has %.0f of %.0f left" % (harm, self.health, HEALTH)


class Gallery:
    def __init__(self, loop, actors, lamps, delver=None):
        """delver: what Delver wants, or None if there is nobody to run about. actors: {number: the figure}. lamps: the room's lights, which are out while nobody is near."""
        self.loop, self.held, self.lamps, self.lit = loop, loop.held, lamps, None
        self.all = [Figure(i, a) for i, a in sorted(actors.items()) if i < len(FIGURES)]
        self.delver = Delver(*delver) if delver else None
        if self.delver:
            self.all.append(self.delver)
        self.told, self.wait = None, 0.                                # the shot there is something to say about, and how long until it is said
        self.held.targets = self.all
        for f in self.all:
            f.actor.set_actor_enable_collision(False)                  # met() is what stops bullets
            f.place(loop)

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
                f.place(self.loop)
        if within:
            for n, q in self.held.guns.items():
                q["spare"] = G.GUNS[n]["carry"] - G.GUNS[n]["holds"]

    def hit(self, b, f, at, metres):
        """A bullet has gone into one. Pellets from one cartridge are added up."""
        if self.told is not None and (self.told[0] is not b.shot or self.told[3] is not f):
            self.tell()
        before = f.health
        head, dead = f.take(G.GUNS[b.name], metres, at, getattr(b, "power", 1.), b.shot)
        was = self.told or (None, False, 0., f, 0.)
        self.told = (b.shot, was[1] or head, metres, f, was[4] + before - f.health)
        self.wait = .12
        self.held.struck(dead)

    def tell(self):
        _, head, metres, f, harm = self.told
        self.held.say("%s, %.0f m. %s" % ("Head" if head else "Body", metres, f.verdict(harm)))
        self.told = None
