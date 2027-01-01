"""How sound, light and feet travel through the underground. The rules are Core/DelveSound.h's; the map is Content/Data/underground_sound.tsv.
Plain numbers, no Unreal. Places are metres in Unreal's directions, so (x, y, z) here is (x, y, z) * 100 in the level.
Anything slow is a generator: Jobs runs a little of it each frame, so the game never stops to think."""
import array
import heapq
import math
import time

STONE, WOOD, IRON, ICHOR, RUBBLE, BLOOD = range(6)                       # ICHOR: the river, where nothing goes. BLOOD: the Bloodmere's fords, where everything does
STILL, CROUCH, WALK, SPRINT = range(4)
FLOOR_LOSS = 4.5                                                       # metres of carry lost for each floor or wall
FAR = 1e9

far = math.dist
flat = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1])


def step_carry(gait, under):
    """How far a footstep carries across open ground."""
    return (0., 2., 11., 24.)[gait] * (1., 1.25, 1.7, 1.8, 1.4, 1.8)[under]


def seen_from(light, gait, lantern):
    """How far off you can be seen. Standing in the dark hides you; your own lantern does the opposite."""
    return (3. + 27. * max(light, .9 if lantern else 0.)) * (.75, .6, 1., 1.2)[gait]


class Heard:
    def __init__(self, level=0., seems=None, doubt=0., dull=False):
        self.level, self.seems, self.doubt, self.dull = level, seems, doubt, dull   # dull: through floors or walls, so the storey is unknown


class Links:
    """Who is next to whom, and how far: links[k] gives (place, metres) pairs. Kept as plain numbers in three long rows, because a list of pairs for each place takes ten times the memory, and the map is still growing."""
    def __init__(self, many=0):
        self.first, self.to, self.long = array.array("i", bytes(4 * (many + 1))), array.array("i"), array.array("f")

    def fill(self, a, b, d):
        """A generator. a[i] and b[i] are the two ends of a link and d[i] its length."""
        first, n = self.first, len(self.first) - 1
        for part in (a, b):
            for i, k in enumerate(part):
                first[k + 1] += 1
                if i % 6000 == 0:
                    yield
        for k in range(n):
            first[k + 1] += first[k]
        self.to, self.long = array.array("i", bytes(8 * len(a))), array.array("f", bytes(8 * len(a)))
        put, to, long = array.array("i", first), self.to, self.long
        for i, (p, q, l) in enumerate(zip(a, b, d)):
            j = put[p]
            to[j], long[j], put[p] = q, l, j + 1
            j = put[q]
            to[j], long[j], put[q] = p, l, j + 1
            if i % 3000 == 0:
                yield

    def __getitem__(self, k):
        a, b = self.first[k], self.first[k + 1]
        return zip(self.to[a:b], self.long[a:b])

    def __len__(self):
        return len(self.first) - 1


class SoundMap:
    def __init__(self):
        self.at, self.under, self.echo, self.air, self.walk = [], [], [], Links(), Links()    # places; links through open air; links you can walk
        self.machines, self.lamps, self.cells, self.lit = [], [], {}, []
        self.by_lamp = {}, []                                          # light() fills this in

    def load(self, path):
        """A generator. The file has y the other way round, as the layouts in Art do."""
        air, walk = [[array.array(t) for t in "iif"] for _ in range(2)]
        with open(path) as f:
            for i, line in enumerate(f):
                q = line.split("\t")
                if q[0] == "n":
                    self.at.append((float(q[1]), -float(q[2]), float(q[3])))
                    self.under.append(int(q[4]))
                    self.echo.append(float(q[5]))
                elif q[0] == "l":
                    a, b, d = int(q[1]), int(q[2]), float(q[3])
                    for row, v in zip(air, (a, b, d)):
                        row.append(v)
                    if d < 2.2 and abs(self.at[a][2] - self.at[b][2]) < .9 and ICHOR not in (self.under[a], self.under[b]):   # they won't go in the river
                        for row, v in zip(walk, (a, b, d)):
                            row.append(v)
                elif q[0] == "m":
                    self.machines.append(((float(q[1]), -float(q[2]), float(q[3])), float(q[4]), float(q[5])))
                elif q[0] == "a":
                    self.lamps.append(((float(q[1]), -float(q[2]), float(q[3])), float(q[4]), int(q[5]) != 0))
                    self.lit.append(True)
                if i % 1500 == 0:
                    yield
        self.air, self.walk = Links(len(self.at)), Links(len(self.at))
        yield from self.air.fill(*air)
        yield from self.walk.fill(*walk)
        for i, p in enumerate(self.at):
            self.cells.setdefault((int(p[0] // 2), int(p[1] // 2)), []).append(i)
        yield from self.whole()

    def whole(self):
        """Marks the one big piece of floor that all joins up, so nothing is ever sent to a place it can't walk to."""
        best, seen = set(), set()
        for s in range(len(self.at)):
            if s in seen:
                continue
            piece, todo = {s}, [s]
            while todo:
                for m, _ in self.walk[todo.pop()]:
                    if m not in piece:
                        piece.add(m)
                        todo.append(m)
                if len(piece) % 400 == 0:
                    yield
            seen |= piece
            if len(piece) > len(best):
                best = piece
        self.main, self.main_list = best, sorted(best)

    def nearest(self, p, reach=6., main=False):
        """The place to stand nearest a point, or None if there is nothing within reach. Being on the right storey counts for more."""
        best, near = None, FAR
        cx, cy = int(p[0] // 2), int(p[1] // 2)
        for r in range(int(reach // 2) + 2):
            for i in range(cx - r, cx + r + 1):
                for j in (range(cy - r, cy + r + 1) if abs(i - cx) == r else {cy - r, cy + r}):
                    for n in self.cells.get((i, j), ()):
                        q = self.at[n]
                        d = math.hypot(q[0] - p[0], q[1] - p[1]) + 3. * abs(q[2] - p[2])
                        if d < near and (not main or n in self.main):
                            best, near = n, d
            if near <= r * 2.:
                break
        return best if near <= reach * 2. else None

    def way(self, a, b, limit=FAR, walk=False, shut=()):
        """A generator that ends with (length, [places from a to b]) or None. shut: links found to be blocked."""
        links, at, goal = self.walk if walk else self.air, self.at, self.at[b]
        cost, came, heap, n = {a: 0.}, {}, [(far(at[a], goal), 0., a)], 0
        while heap:
            _, d, k = heapq.heappop(heap)
            if k == b:
                out = [b]
                while out[-1] != a:
                    out.append(came[out[-1]])
                return d, out[::-1]
            if d > cost[k]:
                continue
            for m, l in links[k]:
                w = d + l
                if w < cost.get(m, FAR) and (not shut or (k, m) not in shut):
                    guess = w + far(at[m], goal)
                    if guess <= limit:
                        cost[m], came[m] = w, k
                        heapq.heappush(heap, (guess, w, m))
            n += 1
            if n % (60 if walk else 10) == 0:
                yield
        return None

    def masking(self, ear):
        """Machinery near the listener drowns things out: 0 nothing, up to .85."""
        return min(.85, max([0.] + [s * max(0., min(1., 1.4 * (1. - far(at, ear) / r))) for at, s, r in self.machines]))

    def hear(self, source, ear, carry):
        """A generator that ends with a Heard, or None for silence."""
        a, b = self.at[source], self.at[ear]
        straight = far(a, b)
        carry *= self.echo[source] * (1. - self.masking(b))
        if carry <= 0. or straight >= carry:
            return None
        if straight > 40.:                                             # a shot half the map away: which way, but not much more
            return Heard(1. - straight / carry, a, .5 + .12 * straight)
        found = yield from self.way(source, ear, carry)
        clear = found[0] if found else FAR
        walls = 0 if clear <= straight * 1.12 + .5 else max(1, round(abs(a[2] - b[2]) / 4.))
        through = straight + walls * FLOOR_LOSS
        if min(through, clear) >= carry:
            return None
        level = 1. - min(through, clear) / carry
        if walls and through < clear:
            return Heard(level, (a[0], a[1], b[2]), 2.5 + .25 * straight, True)     # right on the plan, storey unknown
        # a clear sound seems to come from the last corner it turned
        last, gone, back = ear, 0., found[1][::-1]
        for n, m in zip(back, back[1:]):
            gone += far(self.at[n], self.at[m])
            if gone > far(self.at[m], b) * 1.15 + 1.8:
                if abs(self.at[m][2] - self.at[last][2]) > 1.8:
                    last = m
                break
            last = m
        return Heard(level, self.at[last], .5 + .08 * clear * self.echo[source])

    def light(self, p):
        """0 pitch dark, 1 under a lamp."""
        t = 0.
        if len(self.by_lamp[1]) != len(self.lamps):                    # sorted into squares, because there are a great many
            self.by_lamp = {}, list(self.lamps)
            for k, (at, _, _) in enumerate(self.lamps):
                self.by_lamp[0].setdefault((int(at[0] // 16.), int(at[1] // 16.)), []).append(k)
        i, j = int(p[0] // 16.), int(p[1] // 16.)
        for k in [k for x in (i - 1, i, i + 1) for y in (j - 1, j, j + 1) for k in self.by_lamp[0].get((x, y), ())]:
            (at, power, _), on = self.lamps[k], self.lit[k]
            if on and abs(at[2] - p[2]) < 5.:
                d = far(at, p)
                if d < 16.:
                    t += power / 200. * (1. - d / 16.) / (1. + d * d / 14.)
        return min(1., t)


class Jobs:
    """Slow questions, answered a little each frame. The answer is handed to whoever asked."""
    def __init__(self):
        self.todo = []

    def ask(self, work, then):
        self.todo.append((work, then))

    def run(self, seconds):
        end = time.perf_counter() + seconds
        while self.todo:
            work, then = self.todo[0]
            try:
                while True:
                    next(work)
                    if time.perf_counter() > end:
                        self.todo.append(self.todo.pop(0))             # somebody else's turn next time
                        return
            except StopIteration as done:
                self.todo.pop(0)
                then(done.value)
