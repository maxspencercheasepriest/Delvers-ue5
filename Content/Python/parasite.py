"""The parasite: a small thing off your belt that you let go of and steer, through its own eyes or from just behind it. It walks on whatever it touches,
walls and ceilings too, and bursts when you tell it to. Plain numbers, no Unreal, checked by Scripts/test_parasite.py; parasite_play.py joins it to the
game. Metres and seconds, in Unreal's directions: right is up x ahead."""
import math

LIFE = 60.                                                             # how long one lives once it is out of your hand, seconds
TETHER, FAINT = 70., 58.                                               # how far from you it still does as it is told; and where it begins to lose you
WALK, RUN = 1.9, 4.6                                                   # how fast it goes, m/s
LEAP, HOP, FALLS = 4.8, 3.0, 9.8                                       # how it jumps: ahead, and away from whatever it is standing on; and how it drops
HARM, REACH, LOUD = 260., 4.5, 90.                                     # bursting: at the middle of it, how far it reaches, how far it is heard. Dynamite is 340, 7.5 and 140
SOFT, SKITTER = 2.5, 9.                                                # how far off its feet are heard, walking and running: they go and look, so it can lead them away
PACE = .33                                                             # seconds between those
TOSS = 3.5                                                             # how fast it leaves your hand
STEPS = {"Walk": .39, "Run": .598}                                     # how fast its moves carry it when they play at their own speed (parasite.py in the model tools prints them)
QUICK = 3.                                                             # and the most they are hurried
HIGH, BOLD = .10, .06                                                  # how high above a surface it feels for the next one, and how far it goes between one feel and the next
SEE = {"back": .85, "up": .14, "pivot": .24, "eyes": (.17, .15)}       # where you see it from: how far behind and above; what it turns about; and its own eyes, ahead and up
LOOK, LOWEST, HIGHEST = -24., -75., 60.                                # degrees up or down that you look: to begin with, and the ends

add = lambda a, b, k=1.: (a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k)
dot = lambda a, b: a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def unit(a):
    far = math.sqrt(dot(a, a))
    return (a[0] / far, a[1] / far, a[2] / far) if far > 1e-9 else (0., 0., 0.)


def turned(a, axis, angle):
    """a, turned about an axis."""
    c, s = math.cos(angle), math.sin(angle)
    x, k = cross(axis, a), dot(axis, a) * (1. - c)
    return tuple(p * c + q * s + r * k for p, q, r in zip(a, x, axis))


def aside(a, n):
    """What is left of a when none of it goes along n."""
    return unit(add(a, n, -dot(a, n)))


def carried(ahead, old, new):
    """Which way is ahead once it has gone from one surface to another."""
    axis, c = cross(old, new), dot(old, new)
    if c < -.9999:                                                     # straight over: ahead becomes back, as it does when you go over a ledge
        return aside(tuple(-v for v in ahead), new)
    s = math.sqrt(dot(axis, axis))
    return aside(turned(ahead, unit(axis), math.atan2(s, c)) if s > 1e-6 else ahead, new)


class Crawler:
    """One of them. hit(a, b): the first thing in the way: (place, which way it faces, whether it can be held on to), or None."""
    def __init__(self, at, way, thrown=(0., 0., 0.)):
        """at: where it leaves your hand; way: where you were looking; thrown: how fast it was going."""
        self.at, self.n, self.v, self.left, self.alive = at, (0., 0., 1.), thrown, LIFE, True   # n: away from what it stands on; v: how it is flying, or None on its feet
        self.f = aside(way, self.n)                                    # ahead
        if not any(self.f):
            self.f = (1., 0., 0.)
        self.want = self.close = 0.                                    # how far you have gone over to its own eyes, because there is no room behind it
        self.seen_at, self.up, self.on, self.pitch = at, self.n, self.f, LOOK   # the same, following more gently: what you see
        self.pace, self.air, self.stuck = 0., 0., False                # how fast it is going; seconds since it touched anything; whether it can't go that way

    right = property(lambda self: cross(self.n, self.f))
    spent = property(lambda self: 1. - max(0., self.left) / LIFE)

    def tick(self, dt, hit, ahead=0., side=0., fast=False, leap=False, home=None):
        """ahead and side: -1 to 1. home: where you are. Returns what happened: "land", "leap", "far", "lost" (it fell out of the world) or "dead" (its time is up), or None."""
        if not self.alive:
            return None
        self.left -= dt
        self.close += (self.want - self.close) * min(1., dt * 9.)
        said = None
        if self.left <= 0.:
            self.alive, said = False, "dead"
        elif self.v is not None:
            said = self.fly(dt, hit)
        else:
            far = math.hypot(ahead, side)
            way = unit(tuple(f * ahead + r * side for f, r in zip(self.f, self.right))) if far > .01 else None
            self.pace = (RUN if fast and ahead > 0. else WALK) * min(1., far)
            if leap:
                self.v, self.air, said = add(tuple(c * HOP for c in self.n), way or self.f, LEAP), 0., "leap"
                self.at = add(self.at, self.n, .05)
            elif way:
                said = self.crawl(self.pace * dt, way, hit, home)
            elif not self.stands(hit):                                 # what it was standing on has gone
                self.v, self.air = (0., 0., 0.), 0.
        self.follow(dt)
        return said

    def stands(self, hit):
        h = hit(add(self.at, self.n, HIGH), add(self.at, self.n, -.12))
        return h is not None and h[2]

    def onto(self, at, face):
        """It has set its feet on something."""
        face = unit(face)
        self.f, self.at, self.n = carried(self.f, self.n, face), at, face

    def crawl(self, far, way, hit, home):
        self.stuck = False
        while far > 1e-6:
            step = min(BOLD, far)
            far -= step
            was = self.at, self.n, self.f
            if not self.step(step, way, hit):
                self.stuck, self.pace = True, 0.
                if not self.stands(hit):
                    self.v, self.air = (0., 0., 0.), 0.
                return None
            if home and math.dist(self.at, home) > TETHER and math.dist(self.at, home) > math.dist(was[0], home):
                (self.at, self.n, self.f), self.pace = was, 0.
                return "far"
            way = carried(way, was[1], self.n)
        return None

    def step(self, step, way, hit):
        """One short step along what it is on, up what is in front of it, or round the edge it has come to. False if it can do none of them."""
        over = add(self.at, self.n, HIGH)
        h = hit(over, add(over, way, step + .10))
        if h:                                                          # something in front: up it
            if not h[2] or dot(h[1], way) > 0.:
                return False
            self.onto(h[0], h[1])
            return True
        on = add(over, way, step)
        h = hit(on, add(on, self.n, -HIGH - .13))
        if h:
            if not h[2]:
                return False
            self.onto(h[0], h[1])
            return True
        for deep in (.04, .13):                                        # nothing there: is there a side to this, to go down?
            low = add(on, self.n, -HIGH - deep)
            h = hit(low, add(low, way, -step - .16))
            if h and h[2] and dot(h[1], way) > .2:
                self.onto(h[0], h[1])
                return True
        return False

    def fly(self, dt, hit):
        self.air += dt
        self.pace = 0.
        self.v = (self.v[0], self.v[1], self.v[2] - FALLS * dt)
        to = add(self.at, self.v, dt)
        h = hit(self.at, to)
        if not h:
            self.at = to
            if self.air > 6.:
                self.alive = False
                return "lost"
            return None
        if not h[2]:                                                   # nothing it can hold: it drops down the front of it
            into = dot(self.v, h[1])
            self.at, self.v = add(h[0], h[1], .04), add(self.v, h[1], -into * 1.2)
            return None
        hard = math.sqrt(dot(self.v, self.v))
        self.v = None
        self.onto(h[0], h[1])
        return "land" if hard > 1. else None

    # ---- what you see
    def look(self, yaw, pitch):
        """The mouse, in degrees. It turns where it stands, whichever way up it is."""
        a = math.radians(yaw)
        self.f, self.on = aside(turned(self.f, self.n, a), self.n), aside(turned(self.on, self.up, a), self.up)
        self.pitch = max(LOWEST, min(HIGHEST, self.pitch + pitch))

    def follow(self, dt):
        """What you see swings round after it, or every corner would be a jolt."""
        k = 1. - math.exp(-dt * 9.)
        now, to = (self.on, cross(self.up, self.on), self.up), (self.f, self.right, self.n)
        axis = tuple(sum(q) / 2. for q in zip(*(cross(a, b) for a, b in zip(now, to))))
        s, c = math.sqrt(dot(axis, axis)), (sum(dot(a, b) for a, b in zip(now, to)) - 1.) / 2.
        angle = math.atan2(s, c)
        axis = unit(axis) if s > 1e-4 else cross(self.up, self.on)     # half way round exactly: over the top
        if angle > 1e-5:
            self.up = unit(turned(self.up, axis, angle * k))
            self.on = aside(turned(self.on, axis, angle * k), self.up)
        q = 1. - math.exp(-dt * 16.)
        self.seen_at = add(self.seen_at, add(self.at, self.seen_at, -1.), q)

    def eye(self, hit, own=0.):
        """(where you see from, which way you look, which way is up). own: 0 from behind it, 1 through its eyes."""
        own = max(own, self.close)
        p = math.radians(self.pitch - LOOK * .8 * own)                 # (from behind you look down on it; its own eyes look ahead)
        way = tuple(a * math.cos(p) + b * math.sin(p) for a, b in zip(self.on, self.up))
        turn, clear = add(self.seen_at, self.up, SEE["pivot"]), add(self.at, self.n, .06 if self.v is None else 0.)
        h = hit(clear, turn)                                           # (half way round a corner that could be inside the wall)
        if h:
            turn = add(clear, add(turn, clear, -1.), max(0., math.dist(clear, h[0]) - .03) / math.dist(clear, turn))
        back = add(add(turn, way, -SEE["back"]), self.up, SEE["up"])
        h = hit(turn, back)
        if h:                                                          # never from inside a wall
            room = max(0., math.dist(turn, h[0]) - .06) / math.dist(turn, back)
            back = add(turn, add(back, turn, -1.), room)
            over = add(back, self.up, .26 * (1. - room))               # with its back to something you look over it, not into it
            h = hit(back, over)
            back = add(back, self.up, max(0., math.dist(back, h[0]) - .06)) if h else over
        self.want = max(0., min(1., 1.6 - math.dist(turn, back) / .25))   # in a gap too narrow to be followed into, you see through its eyes until it is out
        ahead, high = SEE["eyes"]
        eyes = add(add(self.seen_at, self.on, ahead), self.up, high)
        h = hit(clear, eyes)
        if h:
            eyes = add(clear, add(eyes, clear, -1.), max(0., math.dist(clear, h[0]) - .05) / math.dist(clear, eyes))
        k = own * own * (3. - 2. * own)
        return add(back, add(eyes, back, -1.), k), way, self.up


def move(pace, flying):
    """(which of its moves to play, how fast)"""
    if flying:
        return "Run", 2.
    if pace < .05:
        return "Idle", 1.
    name = "Run" if pace > WALK * 1.2 else "Walk"
    return name, min(QUICK, pace / STEPS[name])
