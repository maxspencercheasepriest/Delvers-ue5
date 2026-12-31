"""Your own body: where each foot comes down, and how the rest of you follows. Plain numbers, no Unreal, checked by Scripts/test_stride.py and drawn by Art/body_preview.py.

A foot that is on the ground stays where it was put until it is lifted, so it never slides. It is lifted and put down in time with your footsteps (held.py counts
them), and the ground is felt where it is about to land, so on a stair each foot finds its own step. Knees and elbows bend to reach.
Places in the world are cm and degrees, as Unreal has them. A body's own places are cm from between its feet, in the way its model was brought in: it faces along +y, its right
is -x. A turn is (x, y, z, w)."""
import math

import guns as G

BACK, BOW = 16., 15.                                                   # how far your neck is behind your eyes, so that you look down at your chest and not out of it;
#                                                                        and how much further when you look straight down, or your chest would be where your gun is
STEP = {"creep": 105., "walk": 150., "run": 190.}                      # from one footfall to the next. held.py plays the footsteps by the same numbers
TALL, NECK = 162., 10.                                                 # how high your eyes are standing, and how far your neck is under them
APART, OUT = 10.5, 7.                                                  # each foot from the middle, and how far the toes turn out, degrees
SOFT = 3.                                                              # how far the knees give when you stand still
STRAY, TWIST, SETTLE = 13., 32., .30                                   # standing still: a foot is moved when it is this far from where it belongs, or turned this far, and takes this long
FEEL = (62., 62.)                                                      # how far above and below you the ground is felt for
LOST = 130.                                                            # a foot further off than this was left behind: a lift, or you were put somewhere else
SPINE = (("pelvis", .32, 0.), ("spine", .55, .3), ("spine1", .8, .7), ("spine2", 1., 1.))   # how much of a lean each part has, and of a turn
BLADED = 16.                                                           # how far your left shoulder comes round when you hold something with both hands, degrees
LEGS = {-1: ("thigh_l", "calf_l", "foot_l", "toe0_l"), 1: ("thigh_r", "calf_r", "foot_r", "toe0_r")}
ARMS = {-1: ("clavicle_l", "upperarm_l", "forearm_l", "hand_l"), 1: ("clavicle_r", "upperarm_r", "forearm_r", "hand_r")}
NEEDS = [n for n, _, _ in SPINE] + ["neck", "head"] + [n for s in (-1, 1) for n in LEGS[s] + ARMS[s]]
NOWHERE = .002                                                         # the size of a part that isn't to be seen


# ---- arithmetic
def add(a, b, k=1.): return a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]
def mix(a, b, k): return tuple(p + (q - p) * k for p, q in zip(a, b))
def clamp(v, a, b): return max(a, min(b, v))


def unit(v, other=(0., 0., 1.)):
    n = math.sqrt(dot(v, v))
    return (v[0] / n, v[1] / n, v[2] / n) if n > 1e-6 else other


def smooth(t):
    t = clamp(t, 0., 1.)
    return t * t * (3. - 2. * t)


def times(a, b):
    """The turn b and then the turn a."""
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz


def about(axis, degrees):
    a = math.radians(degrees) / 2.
    s = math.sin(a)
    return axis[0] * s, axis[1] * s, axis[2] * s, math.cos(a)


def turned(q, v):
    t = cross(q[:3], v)
    t = 2. * t[0], 2. * t[1], 2. * t[2]
    return add(add(v, t, q[3]), cross(q[:3], t))


def from_axes(x, y, z):
    """The turn that takes the three axes to these three."""
    m = x[0] + y[1] + z[2]
    if m > 0.:
        s = math.sqrt(m + 1.) * 2.
        q = (y[2] - z[1]) / s, (z[0] - x[2]) / s, (x[1] - y[0]) / s, s / 4.
    elif x[0] > y[1] and x[0] > z[2]:
        s = math.sqrt(max(1e-12, 1. + x[0] - y[1] - z[2])) * 2.
        q = s / 4., (y[0] + x[1]) / s, (z[0] + x[2]) / s, (y[2] - z[1]) / s
    elif y[1] > z[2]:
        s = math.sqrt(max(1e-12, 1. + y[1] - x[0] - z[2])) * 2.
        q = (y[0] + x[1]) / s, s / 4., (z[1] + y[2]) / s, (z[0] - x[2]) / s
    else:
        s = math.sqrt(max(1e-12, 1. + z[2] - x[0] - y[1])) * 2.
        q = (z[0] + x[2]) / s, (z[1] + y[2]) / s, s / 4., (x[1] - y[0]) / s
    n = math.sqrt(sum(c * c for c in q))
    return tuple(c / n for c in q)


def back(q): return -q[0], -q[1], -q[2], q[3]


def framed(along, pole):
    """The turn whose z runs along something and whose y leans towards something else."""
    z = unit(along)
    y = unit(add(pole, z, -dot(pole, z)), (0., 1., 0.))
    return from_axes(cross(y, z), y, z)


def aim(was, was_pole, now, now_pole):
    """The turn that takes a bone and the way its joint bends to where they should be."""
    return times(framed(now, now_pole), back(framed(was, was_pole)))


def bent(root, end, a, b, pole):
    """Two bones, a and b long, from root towards end: (the joint between them, where the far end gets to)."""
    way = add(end, root, -1.)
    far = math.sqrt(dot(way, way))
    way = unit(way)
    r = clamp(far, abs(a - b) + .5, (a + b) * .998)
    on = (a * a - b * b + r * r) / (2. * r)
    side = unit(add(pole, way, -dot(pole, way)), (0., 1., 0.))
    return add(add(root, way, on), side, math.sqrt(max(0., a * a - on * on))), add(root, way, r)


# ---- the feet
def gait(speed, low=False):
    return "run" if speed > 420. else "walk" if speed > 200. else "creep"


class Foot:
    def __init__(self, side):
        self.side = side
        self.at, self.yaw, self.face = None, 0., (0., 0., 1.)           # where its sole is, which way it points, which way the ground there faces
        self.away = self.go = self.go_yaw = self.go_face = None        # while it is in the air: (where it left the ground, its yaw), and where it is going
        self.q = self.q0 = 0.                                          # how far through the step, and how far through it was when it began
        self.clock = None                                              # seconds, if it is one you take standing still
        self.up = 0.                                                   # how far off the ground, for the look of the ankle

    def lift(self, q=0.):
        self.away, self.q, self.q0, self.clock = (self.at, self.yaw), q, q, None

    def land(self):
        if self.go:
            self.at, self.yaw, self.face = self.go, self.go_yaw, self.go_face
        self.away = self.go = self.clock = None
        self.q = self.up = 0.


class Stride:
    """tick() moves the feet and works out the hips. pose() is every bone."""
    def __init__(self, rest):
        """rest: {bone: (place, turn)} as the model was made, in its own places."""
        self.rest = rest
        self.feet = {-1: Foot(-1), 1: Foot(1)}
        self.long = {s: tuple(math.dist(rest[a][0], rest[b][0]) for a, b in zip(LEGS[s], LEGS[s][1:3])) for s in (-1, 1)}
        self.reach = {s: tuple(math.dist(rest[a][0], rest[b][0]) for a, b in zip(ARMS[s][1:], ARMS[s][2:])) for s in (-1, 1)}
        self.ankle = rest["foot_l"][0][2]
        self.ball = {s: abs(rest[LEGS[s][3]][0][1] - rest[LEGS[s][2]][0][1]) for s in (-1, 1)}   # from the ankle to where the foot bends
        self.was, self.dip, self.falling, self.lean, self.low, self.sag, self.still, self.turn_, self.blade = None, [0., 0.], 0., 0., 0., 0., 0., 0, 0.
        self.at, self.yaw, self.eye = (0., 0., 0.), 0., TALL

    def forget(self):
        self.was = None

    def home(self, side, ahead=0., aside=0.):
        """Where a foot belongs when you stand still."""
        a = math.radians(self.yaw)
        f, s = self.under() + ahead, side * APART + aside
        return self.at[0] + math.cos(a) * f - math.sin(a) * s, self.at[1] + math.sin(a) * f + math.cos(a) * s, self.at[2]

    def under(self):
        """How far ahead of your eyes your feet are: behind them, more so when you are down low."""
        return -BACK - 14. * self.low

    def ground(self, floor, p):
        """The ground under a place: (place on it, which way it faces). Where there is none within a step, the height you stand at."""
        got = floor(p[0], p[1], self.at[2] + FEEL[0], self.at[2] - FEEL[1])
        if not got or got[1][2] < .5:
            return (p[0], p[1], self.at[2]), (0., 0., 1.)
        return (p[0], p[1], got[0]), got[1]

    def tick(self, dt, at, yaw, v, eye, paces, beat, air, floor):
        """at: between your feet. v: how fast you go, cm/s. eye: how high your eyes are. paces: footfalls so far; beat: how far to the next, 0 to 1.
        floor(x, y, from, to): (height, way it faces) of the ground there, or None."""
        dt = clamp(dt, 0., .1)
        if self.was and math.dist(at, self.was) > LOST:
            self.was = None
        new, carried = self.was is None, None
        if not new:                                                    # whatever you moved that you didn't walk: a lift, or the train
            off = tuple(p - q - w * dt for p, q, w in zip(at, self.was, v))
            speed_ = math.hypot(v[0], v[1])
            if not air and (math.hypot(off[0], off[1]) > 2. + speed_ * dt * .7 or speed_ < 5. and .05 < abs(off[2]) < 12.):
                carried = off
        self.at, self.yaw, self.eye = at, yaw, eye
        speed = math.hypot(v[0], v[1])
        self.low += (clamp((TALL - eye) / 90., 0., 1.) - self.low) * (1. if new else min(1., dt * 12.))
        if new:
            for s, f in self.feet.items():
                f.land()
                f.at, f.face = self.ground(floor, self.home(s))
                f.yaw = yaw + s * OUT
            self.dip, self.falling = [0., 0.], 0.
        elif carried:
            for f in self.feet.values():
                f.at = add(f.at, carried)
                f.away = f.away and (add(f.away[0], carried), f.away[1])
        self.was = at
        if air:
            self.falling += dt
            self.still = 0.
            if self.falling > .06:
                self.dangle(dt, v)
        else:
            if self.falling > .06:                                     # down again: feet under you, knees take it
                for s, f in self.feet.items():
                    f.away = f.go = None
                    a = math.radians(yaw)
                    on = dot(add(f.at, at, -1.), (math.cos(a), math.sin(a), 0.))
                    f.at, f.face = self.ground(floor, self.home(s, clamp(on - self.under(), -22., 26.)))
                self.dip[1] -= 60. + 130. * min(1., self.falling / .8)
            self.falling = 0.
            self.still = self.still + dt if speed < 12. else 0.
            if speed >= 12.:
                self.walk(v, speed, paces, beat, floor, dt)
            else:
                self.stand(dt, floor)
            f = self.feet[(-1, 1)[self.turn_]]
            self.turn_ = 1 - self.turn_
            if not f.away:                                             # the ground under one that is down, in case it isn't there any more
                f.at, f.face = self.ground(floor, f.at)
        d = self.dip                                                   # knees: a spring that has just been sat on
        n = max(1, int(math.ceil(dt * 120.)))
        for _ in range(n):
            d[1] += (-170. * d[0] - 19. * d[1]) * dt / n
            d[0] = clamp(d[0] + d[1] * dt / n, -20., 4.)
        want = 4. * smooth((speed - 60.) / 280.) + 9. * smooth((speed - 380.) / 200.)
        self.lean += (want * (-.6 if speed > 1. and v[0] * math.cos(math.radians(yaw)) + v[1] * math.sin(math.radians(yaw)) < 0. else 1.) - self.lean) * min(1., dt * 7.)
        need = 0.                                                      # and hips low enough for both feet to be where they are
        for s, f in self.feet.items():
            if f.away or air:
                continue
            hip, L = self.home(s), sum(self.long[s]) * .985
            flat = min(L * .92, math.hypot(f.at[0] - hip[0], f.at[1] - hip[1]))
            need = max(need, self.hips() - (f.at[2] - at[2] + self.ankle + math.sqrt(L * L - flat * flat)))
        need = min(need, 9. if speed > 60. else 34.)
        self.sag += (need - self.sag) * (1. if new else min(1., dt * 14.))

    def hips(self):
        """How high the tops of your legs are, before anything pulls them down."""
        return self.rest["thigh_l"][0][2] - SOFT - 50. * self.low

    def walk(self, v, speed, paces, beat, floor, dt):
        kind = gait(speed)
        way, L = (v[0] / speed, v[1] / speed), STEP[kind]
        long_ = {"creep": 1.12, "walk": 1.34, "run": 1.58}[kind]       # how long a foot is in the air, in steps: over 1 there are moments with neither down
        for s, f in self.feet.items():
            due = 1. if (paces % 2 == 0) == (s < 0) else 2.
            q = (beat + long_ - due) / long_
            if q <= 0.:
                if f.away and f.clock is None:
                    f.land()
                elif f.away:                                           # it was shuffling when you set off
                    self.shuffle(f, dt, floor)
                continue
            if not f.away or f.clock is not None:
                had = f.away
                f.lift(q)
                f.away = had or f.away
            f.q = max(f.q, q)
            left = (1. - q) * long_ * L + (2. - long_) * L * .5        # how far you will be by the middle of when it is down
            f.go, f.go_face = self.ground(floor, add(self.home(s), (way[0], way[1], 0.), left))
            f.go_yaw = self.yaw + s * OUT
            self.fly(f, clamp((q - f.q0) / max(.05, 1. - f.q0), 0., 1.), {"creep": 7., "walk": 11., "run": 17.}[kind])

    def stand(self, dt, floor):
        for s, f in self.feet.items():                                 # finish what was begun
            if f.away:
                if f.clock is None:
                    f.clock = clamp((f.q - f.q0) / max(.05, 1. - f.q0), 0., 1.) * SETTLE
                self.shuffle(f, dt, floor)
        if any(f.away for f in self.feet.values()):
            return
        worst, who = 1., None
        k = 1. if self.still < .3 else .45                             # once you have really stopped they go where they belong
        for s, f in self.feet.items():
            h = self.home(s)
            off = max(math.hypot(h[0] - f.at[0], h[1] - f.at[1]) / (STRAY * k), abs((self.yaw + s * OUT - f.yaw + 180.) % 360. - 180.) / TWIST)
            if off > worst:
                worst, who = off, f
        if who:
            who.lift()
            who.clock = 0.
            self.shuffle(who, dt, floor)

    def shuffle(self, f, dt, floor):
        f.clock += dt
        f.go, f.go_face = self.ground(floor, self.home(f.side))
        f.go_yaw = self.yaw + f.side * OUT
        self.fly(f, min(1., f.clock / SETTLE), 5.)
        if f.clock >= SETTLE:
            f.land()

    def fly(self, f, q, high):
        """Between where it left the ground and where it will land, over anything in between."""
        a, yaw = f.away
        k, rise = smooth(q), f.go[2] - a[2]
        z = a[2] + rise * (smooth(q * 1.7) if rise > 0. else smooth(q * 1.7 - .7))   # up before it goes over an edge, and over before it goes down
        f.up = high * math.sin(math.pi * q)
        f.at = a[0] + (f.go[0] - a[0]) * k, a[1] + (f.go[1] - a[1]) * k, z + f.up
        f.yaw = yaw + ((f.go_yaw - yaw + 180.) % 360. - 180.) * k
        f.face = unit(mix(f.face, f.go_face, .25))
        f.q = max(f.q, f.q0 + q * (1. - f.q0)) if f.clock is not None else f.q

    def dangle(self, dt, v):
        for s, f in self.feet.items():
            f.away, f.go, f.clock = None, None, None
            h = self.home(s, 16. if s < 0 else -10.)
            h = h[0], h[1], h[2] + (19. if s < 0 else 6.) - 10. * smooth((-v[2] - 200.) / 500.)
            f.at = tuple(p + w * dt for p, w in zip(f.at, v))
            f.at = mix(f.at, h, min(1., dt * 9.))
            f.yaw += ((self.yaw + s * OUT - f.yaw + 180.) % 360. - 180.) * min(1., dt * 9.)
            f.face = 0., 0., 1.

    # ---- the body
    def inside(self, p):
        """A place in the world as one of the body's own."""
        a = math.radians(self.yaw)
        d = add(p, self.at, -1.)
        f, r = d[0] * math.cos(a) + d[1] * math.sin(a), -d[0] * math.sin(a) + d[1] * math.cos(a)
        return -r, f, d[2]

    def outside(self, p):
        """And back."""
        a = math.radians(self.yaw)
        return self.at[0] + p[1] * math.cos(a) + p[0] * math.sin(a), self.at[1] + p[1] * math.sin(a) - p[0] * math.cos(a), self.at[2] + p[2]

    def pose(self, look=0., hands=None):
        """{bone: (place, turn)} for every bone in NEEDS. look: how far up you are looking, degrees. hands: {-1: (where your left wrist is, where that elbow is), 1: the right}, in the world."""
        rest, out = self.rest, {}
        lean = self.lean + 74. * self.low
        across = (-1., 0., 0.)                                         # a lean is a turn about the line through your hips
        hands = hands or {}
        self.blade += (BLADED * (-1 in hands) - self.blade) * .15
        moved = {n: times(about(across, lean * k), about((0., 0., 1.), self.blade * t)) for n, k, t in SPINE}
        moved["neck"] = about(across, lean * .8 - clamp(look, -70., 60.) * .3)
        at, last = rest["pelvis"][0], None
        for n in [n for n, _, _ in SPINE] + ["neck"]:
            if last:
                at = add(out[last][0], turned(moved[last], add(rest[n][0], rest[last][0], -1.)))
            out[n], last = (at, None), n
        hips = turned(moved["pelvis"], add(mix(rest["thigh_l"][0], rest["thigh_r"][0], .5), rest["pelvis"][0], -1.))
        high = self.hips() - self.sag + self.dip[0]
        high -= max(0., high - out["pelvis"][0][2] - hips[2] + out["neck"][0][2] - (self.eye - NECK * .6))   # never with your chin over your eyes
        shift = 0., -BACK - BOW * smooth((-look - 42.) / 36.) - out["neck"][0][1], high - out["pelvis"][0][2] - hips[2]
        for n in out:
            out[n] = add(out[n][0], shift), times(moved[n], rest[n][1])
        head = about(across, lean * .5 - clamp(look, -70., 60.) * .8)
        out["head"] = add(out["neck"][0], turned(moved["neck"], add(rest["head"][0], rest["neck"][0], -1.))), times(head, rest["head"][1])
        for s in (-1, 1):
            self.leg(s, out, moved["pelvis"])
            self.arm(s, out, moved["spine2"], hands.get(s))
        return out

    def leg(self, s, out, tilt):
        (thigh, calf, foot, toe), rest, f = LEGS[s], self.rest, self.feet[s]
        hip = add(out["pelvis"][0], turned(tilt, add(rest[thigh][0], rest["pelvis"][0], -1.)))
        a, b = self.long[s]
        sole, turn = self.inside(f.at), about((0., 0., 1.), f.yaw - self.yaw - s * OUT)   # (its toes turn out as the model was made)
        ahead = turned(turn, (0., 1., 0.))
        n = f.face
        c = math.radians(self.yaw)
        n = n[0] * math.sin(c) - n[1] * math.cos(c), n[0] * math.cos(c) + n[1] * math.sin(c), n[2]   # the slope it stands on, in the body's own way
        slope = -math.degrees(math.atan2(dot(n, ahead), max(.3, n[2]))) * (0. if f.away else 1.)
        side = turned(turn, (1., 0., 0.))
        tip = slope                                                    # how far its toes are up
        if f.away and not self.falling:
            q = clamp(f.q, 0., 1.)
            tip += (-34. * math.sin(math.pi * min(1., q * 1.6)) + 14. * smooth((q - .55) / .3)) * min(1., f.up / 5. + .3 * (f.clock is None))
        elif self.falling:
            tip = -22.
        ankle = add(sole, (0., 0., self.ankle))
        way = add(ankle, hip, -1.)
        far, most = math.sqrt(dot(way, way)), (a + b) * .985
        heel = 0.
        if far > most and dot(way, ahead) < 0. and not self.falling:   # it trails: the heel comes up and it rolls over its ball
            ball = add(sole, ahead, self.ball[s])
            for _ in range(12):
                heel += 5.
                c_, s_ = math.cos(math.radians(heel)), math.sin(math.radians(heel))
                L, h = self.ball[s], self.ankle
                ankle = add(add(ball, ahead, -L * c_ + h * s_), (0., 0., 1.), L * s_ + h * c_)
                if math.dist(ankle, hip) <= most:
                    break
        elif tip and not self.falling:                                 # a foot pitched toes down in the air turns about its ball, so that it doesn't dig in
            ankle = add(ankle, (0., 0., 1.), max(0., -tip) * .12)
        knee, ankle = bent(hip, ankle, a, b, add(ahead, (-s * .12, 0., 0.)))
        fold = rest[calf][0]
        pole = 0., 1., 0.
        out[thigh] = hip, times(aim(add(fold, rest[thigh][0], -1.), pole, add(knee, hip, -1.), ahead), rest[thigh][1])
        out[calf] = knee, times(aim(add(rest[foot][0], fold, -1.), pole, add(ankle, knee, -1.), ahead), rest[calf][1])
        roll = times(about(side, tip - heel), turn)
        out[foot] = ankle, times(roll, rest[foot][1])
        flat = times(about(side, tip * .5), turn)                      # the toes stay down while the heel comes up
        out[toe] = add(ankle, turned(roll, add(rest[toe][0], rest[foot][0], -1.))), times(flat if heel else roll, rest[toe][1])

    def seen(self, pose, hands):
        """What is different about the body you see: ({bone: (place, turn)}, the bones that are too small to see). It has no head, and an arm that ends in a hand on the gun stops at the
        elbow, where that one begins."""
        new, small = {}, {"head"}
        for s, (_, elbow) in hands.items():
            _, upper, fore, _ = ARMS[s]
            sh, rest = pose[upper][0], self.rest
            to = add(sh, unit(add(self.inside(elbow), sh, -1.)), self.reach[s][0])
            pole = 0., 0., 1.
            new[upper] = sh, times(aim(add(rest[fore][0], rest[upper][0], -1.), pole, add(to, sh, -1.), pole), rest[upper][1])
            new[fore] = to, pose[fore][1]
            small.add(fore)
        return new, small

    def arm(self, s, out, tilt, wrist):
        (collar, upper, fore, hand), rest = ARMS[s], self.rest
        root = add(out["spine2"][0], turned(tilt, add(rest[collar][0], rest["spine2"][0], -1.)))
        out[collar] = root, times(tilt, rest[collar][1])
        sh = add(root, turned(tilt, add(rest[upper][0], rest[collar][0], -1.)))
        a, b = self.reach[s]
        swing = 0.
        if wrist is None:                                              # it hangs, and swings against the leg on its side
            f = self.inside(self.feet[s].at)
            swing = clamp(-(f[1] - self.under()) * .35, -16., 16.) if not self.falling else 14.
            to = add(sh, (-s * 7., 4. + swing, -(a + b) * .93))
        else:
            to = self.inside(wrist[0])
        elbow, end = bent(sh, to, a, b, (-s * .75, -.5, -.8))
        bone = add(rest[fore][0], rest[upper][0], -1.)
        pole = add(rest[fore][0], mix(rest[upper][0], rest[hand][0], .5), -1.)
        new = add(elbow, mix(sh, end, .5), -1.)
        out[upper] = sh, times(aim(bone, pole, add(elbow, sh, -1.), new), rest[upper][1])
        low = aim(add(rest[hand][0], rest[fore][0], -1.), pole, add(end, elbow, -1.), new)
        out[fore], out[hand] = (elbow, times(low, rest[fore][1])), (end, times(low, rest[hand][1]))


# ---- your hands
#        from a hand's own middle to its wrist and its elbow, cm: forward, right, up (as in Art/held.py)
WRISTS = {"Hand_L": (-1, (18.2, -5., -4.), (3.5, -16.5, -27.)), "Hand_R": (1, (-8.4, 4.4, .6), (-28., 14., -19.)), "Hand_Pistol": (1, (-7.2, 2.2, -3.), (-29., 8.5, -17.)), "Hand_Pistol_Left": (-1, (-7.2, -2.2, -3.), (-29., -8.5, -17.)), "Reach": (-1, (0., 0., 0.), (-27., 0., -1.))}
SHOULDER = (-6., -19., -24.)                                           # your left one, from your eye
ARM, NEAR = 60., 34.                                                   # how far that hand gets from it, and no nearer than this
HAND = 14.                                                             # from its wrist to the fingers that do the touching
WAITS = (18., -19., -30.)                                              # where it comes from if it wasn't on the gun, from your eye


def basis(q):
    """A place and turn from guns.py as (place, (forward, right, up))."""
    return tuple(q[:3]), G.spun(*q[3:])


def within(outer, inner):
    """inner, given from outer, as outer itself is given."""
    o, ax = outer
    go = lambda p: tuple(sum(p[k] * ax[k][i] for k in range(3)) for i in range(3))
    return add(o, go(inner[0])), tuple(go(a) for a in inner[1])


def wrist(where, name):
    """(wrist, elbow) of a hand that is somewhere, both as `where` is given."""
    _, a, b = WRISTS[name]
    flat = ((1., 0., 0.), (0., 1., 0.), (0., 0., 1.))
    return within(where, (a, flat))[0], within(where, (b, flat))[0]


def reaching(at, to):
    """The left hand (Art/held.py hand_reach: wrist at 0, fingers forward, palm down) at one place with the arm coming from your shoulder: (x, y, z, pitch, yaw, roll) from your eye."""
    d = add(at, SHOULDER, -1.)
    return tuple(at) + (math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), math.degrees(math.atan2(d[1], d[0])), 14.)


def without(outer, p):
    """Undoes `within` for one place."""
    d = add(p, outer[0], -1.)
    return tuple(dot(d, a) for a in outer[1])


def hanging(end, elbow):
    """The same hand at the end of an arm that isn't doing anything, back of the hand outwards. Both from your eye, and so is what it gives."""
    f = unit(add(end, elbow, -1.))
    u = 0., -1., 0.
    u = unit(add(u, f, -dot(u, f)), (0., 0., 1.))
    return tuple(end) + turn(f, cross(u, f), u)


def turn(f, s, u):
    """The pitch, yaw and roll that have these for forward, right and up."""
    pitch, yaw = math.atan2(f[2], math.hypot(f[0], f[1])), math.atan2(f[1], f[0])
    flat = -math.sin(yaw), math.cos(yaw), 0.
    return math.degrees(pitch), math.degrees(yaw), math.degrees(math.atan2(dot(u, flat), dot(s, flat)))


def between(a, b, k):
    """Part of the way from one place and turn to another."""
    (p, (f, _, u)), (q, (g, _, v)) = basis(a), basis(b)
    f = unit(mix(f, g, k), g)
    u = mix(u, v, k)
    u = unit(add(u, f, -dot(u, f)), v)
    return mix(p, q, k) + turn(f, cross(u, f), u)


def arm(p):
    """No further from your shoulder than your arm is long."""
    d = add(p, SHOULDER, -1.)
    n = math.sqrt(dot(d, d)) or 1.
    return add(SHOULDER, d, max(NEAR, min(ARM, n - HAND)) / n)


def sound(rest):
    """Is this a body we can pose? Returns what is wrong with it, or None."""
    gone = [n for n in NEEDS if n not in rest]
    if gone:
        return "it has no " + ", ".join(gone[:4])
    p = {n: rest[n][0] for n in rest}
    if not 60. < p["thigh_l"][2] < 120. or not p["head"][2] > p["pelvis"][2] > p["calf_l"][2] > p["foot_l"][2] > 0.:
        return "its bones aren't where a standing body's are: hips at %.0f, head at %.0f" % (p["thigh_l"][2], p["head"][2])
    if p["toe0_l"][1] <= p["foot_l"][1] or p["foot_l"][0] <= p["foot_r"][0]:
        return "it faces another way"
    return None
