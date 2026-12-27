"""How the Hollowed take a stair: the height the body rides at, and which moment of which climbing move belongs there.
Plain numbers, no Unreal, checked by Scripts/test_stairs.py. Metres and seconds.

It feels the floor a little way ahead along its path and remembers what it has passed. The body rides on the average of that, which on a stair is
the straight line through the middle of every step. The climbing moves (A_*_Up0.fbx and so on) are wound on by how many steps the body has passed, not by
the clock, so each foot comes down on a step whatever the speed."""
import math

FEEL, EVERY = .45, .05                                                 # how far each way it feels, and how far apart
LEVEL, HIGHEST = .05, .3                                               # less than the first is just rough ground; more than the second isn't a step
RUNS = (.195, .26, .345)                                               # how deep the steps are that the moves were made for
UP, DOWN = .8, .4                                                      # where a foot lands, in strides ahead of the body: as in climb.py, which made the moves
STEPS = {False: (1, 2), True: (2, 3)}                                  # how many steps a foot passes over, slow and fast; the boss is the second
QUICK, MOST = 1.9, {False: 2.6, True: 2.}                              # strides a second when it changes to the fast one, and the most its legs can do
BEAT = {False: (.80, .56), True: (1.36, .76)}                          # seconds the walk and the run last
NAMES = [way + fast + str(k) for k in range(3) for fast in ("", "Fast") for way in ("Up", "Down")]


def rate(pace, run):
    """How fast to play the walk or the run, for the feet not to slide."""
    return max(.6, pace / 5.) if run else max(.35, pace / 1.9)


class Feet:
    def __init__(self, big=False):
        self.big = big
        self.marks, self.s, self.at = [], 0., None                     # [(how far along, x, y, height)], how far along it is, where it was last
        self.edges = []                                                # [(how far along, how much the floor goes up there)]
        self.gap = 0.                                                  # how far above the line it is: it eases on to the line as it sets off, and on to the step under it as it stops
        self.steps = None                                              # (rise, depth, 1 if they go up ahead or -1) while on a stair
        self.line = self.phase = 0.
        self.kind, self.fast, self.deep = 0, False, RUNS[1]
        self.climb = None                                              # the climbing move to show, as a place in NAMES

    # ---- the ground
    def forget(self):
        self.marks, self.edges, self.at, self.steps, self.climb = [], [], None, None, None

    def along(self, at, path, d):
        """The point d further on: (x, y, height there if the path knows, is it on the path)."""
        x, y, z = at
        way = None
        for p in path:
            r = math.hypot(p[0] - x, p[1] - y)
            if r > 1e-4:
                way = ((p[0] - x) / r, (p[1] - y) / r)
                if d <= r:
                    return x + way[0] * d, y + way[1] * d, z + (p[2] - z) * d / r, True
            d -= r
            x, y, z = p
        return (x + way[0] * d, y + way[1] * d, z, False) if way else (x, y, z, False)

    def feel(self, floor, at, path):
        """Moves along to `at`, on its way down `path`. Returns the height to stand at, or None if there is no floor to feel."""
        new, was = False, None                                         # was: the line before the ground ahead turned out to be other ground
        if self.at is None or math.hypot(at[0] - self.at[0], at[1] - self.at[1]) > .6 or abs(at[2] - self.at[2]) > 1.:
            ground = floor(*at)
            if ground is None:
                self.forget()
                return None
            self.marks, self.edges, self.s, self.gap, new = [(0., at[0], at[1], ground)], [], 0., 0., True
        else:
            self.s += math.hypot(at[0] - self.at[0], at[1] - self.at[1])
        front = self.marks[-1]
        if front[0] > self.s:                                          # has it turned off since?
            x, y, _, _ = self.along(at, path, front[0] - self.s)
            if math.hypot(x - front[1], y - front[2]) > .2:
                was = self.line
                self.marks = [m for m in self.marks if m[0] <= self.s] or self.marks[:1]
                self.edges = [e for e in self.edges if e[0] <= self.marks[-1][0]]
        while self.marks[-1][0] < self.s + FEEL:
            s = max(self.marks[-1][0] + EVERY, self.s - FEEL)
            x, y, z, sure = self.along(at, path, max(0., s - self.s))
            last = self.marks[-1][3]
            ground = floor(x, y, last)
            if ground is None or abs(ground - last) > .35 and not sure:  # past the end of the path: a wall, or a drop it isn't going to take
                ground = z if sure and abs(z - last) < 1. else last
            if abs(ground - last) > LEVEL:
                self.edge(floor, self.marks[-1], (s, x, y, ground))
            self.marks.append((s, x, y, ground))
        while len(self.marks) > 1 and self.marks[1][0] < self.s - FEEL * 1.5:
            self.marks.pop(0)
        while self.edges and self.edges[0][0] < self.s - FEEL:
            self.edges.pop(0)
        self.at = at
        self.line = self.average()
        if new:
            self.gap = max(-.4, min(.4, at[2] - self.line))             # from where it stands now, so it never jumps
        elif was is not None:
            self.gap += was - self.line
        self.steps = self.look()
        return self.height()

    def average(self):
        """The floor averaged over what it can feel. The steps are taken out, averaged by where exactly they are, and put back, or it would tremble as marks come and go."""
        total = weight = up = 0.
        k = 0
        for s, _, _, z in self.marks:
            while k < len(self.edges) and self.edges[k][0] < s:
                up += self.edges[k][1]
                k += 1
            w = max(0., FEEL - abs(s - self.s))
            total, weight = total + w * (z - up), weight + w
        line = total / weight if weight > 0. else self.marks[0][3]
        for s, up in self.edges:
            d = max(-1., min(1., (self.s - s) / FEEL))
            line += up * (.5 + d - d * abs(d) / 2)
        return line

    def height(self):
        return self.line + self.gap

    def under(self):
        """The height of the step it is over."""
        return min(self.marks, key=lambda m: abs(m[0] - self.s))[3]

    def edge(self, floor, a, b):
        """The floor changes height between two marks: finds where."""
        low, high = 0., 1.
        for _ in range(3):
            k = (low + high) / 2
            z = floor(a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k, a[3])
            if z is None or abs(z - a[3]) < abs(z - b[3]):
                low = k
            else:
                high = k
        s, up = a[0] + (b[0] - a[0]) * (low + high) / 2, b[3] - a[3]
        if self.edges and s - self.edges[-1][0] < .08 and self.edges[-1][1] * up > 0.:   # a worn edge that takes two
            up += self.edges.pop()[1]
        self.edges.append((s, up))

    def look(self):
        """Is this a stair? Two steps the same way within reach: (rise, depth, up or down)."""
        best = None
        near = [e for e in self.edges if e[0] > self.s - FEEL * .9]
        for (a, up), (b, more) in zip(near, near[1:]):
            if up * more > 0. and max(abs(up), abs(more)) < HIGHEST and .12 < b - a < .75:
                off = abs((a + b) / 2 - self.s)
                if best is None or off < best[0]:
                    best = off, ((abs(up) + abs(more)) / 2, b - a, 1 if up > 0. else -1)
        if best:
            return best[1]
        if self.steps and any(e[1] * self.steps[2] > 0. and e[0] > self.s - .25 for e in near):   # crossing one slantwise, the steps are far apart
            return self.steps
        return None

    # ---- the legs
    def limit(self):
        """The fastest it can take this stair, m/s along the ground."""
        return 2 * STEPS[self.big][1] * self.steps[1] * MOST[self.big] if self.steps else 99.

    def tread(self, dt, pace, ahead=1.):
        """Winds the legs on. ahead: 1 if it goes the way it faces, -1 if it backs away."""
        going = pace > .12
        if self.marks:
            to = 0. if going else self.under() - self.line
            self.gap += max(-dt * .5, min(dt * .5, to - self.gap))
        if not self.steps or not going or not self.marks:
            self.climb = None
            run = pace >= 3.
            self.phase = (self.phase + dt * rate(pace, run) / BEAT[self.big][run]) % 1.
            return
        rise, deep, up = self.steps
        up *= 1 if ahead >= 0. else -1                                 # seen from the way it faces: backing down is climbing played backwards
        fresh = self.climb is None
        self.deep = deep if fresh else self.deep + (deep - self.deep) * min(1., dt * 4.)
        off = [abs(k - self.deep) - (.02 if RUNS[self.kind] == k and not fresh else 0.) for k in RUNS]
        self.kind = off.index(min(off))
        slow = pace / (2 * STEPS[self.big][0] * self.deep)
        self.fast = slow > QUICK * (.7 if self.fast and not fresh else 1.)
        n = STEPS[self.big][self.fast]
        self.phase = (self.phase + (1 if ahead >= 0. else -1) * pace * dt / deep / (2 * n)) % 1.
        past = up * (self.line - self.under()) / rise + (UP if up > 0 else DOWN) * n   # how far the body is past the middle of a step
        off = (past - self.phase * 2 * n + .5) % 1. - .5
        self.phase = (self.phase + off / (2 * n) * min(1., dt * 8.)) % 1.
        self.climb = self.kind * 4 + 2 * self.fast + (up < 0)
