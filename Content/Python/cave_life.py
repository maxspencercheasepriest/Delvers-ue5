"""What makes the underground feel alive: the slow pulse of the ichor, the smoke, the drips. The numbers are shared by the materials, which
build_lantern_row.py draws, and by the lights, which are turned up and down here while you play. Plain numbers, no Unreal, except Lights."""
import math

BEAT, WAVE = 15., 26000.                                               # seconds between swells, and how far apart they are (cm) as they travel along the cave
REST, SHARP = .10, 5.                                                  # how bright it is between swells, and how sudden they are


def swell(x, t):
    """How bright the ichor is at x (cm) at time t (seconds): REST to 1. The dark lasts longer than the light."""
    return REST + (1. - REST) * (.5 + .5 * math.sin(2. * math.pi * (t / BEAT - x / WAVE))) ** SHARP


AMBER = (1., .36, .075)
YOLK, SKIN, MILK = .85, .50, .60                                       # the sacs: how bright inside, how much of that the skin catches, and how much milkier the skin is at its edge than its middle

#        smoke     how strong, how fast it rises (pictures a second), colour, how much light of its own, size of the picture across and up, thins out over (cm)
SMOKE = {"FxPlume": (.62, .055, (.34, .30, .28), .010, (.5, .45), 120.), "FxSteam": (.42, .16, (.60, .58, .55), .012, (.6, .5), 60.), "FxMist": (.30, .006, (.38, .30, .27), .010, (.6, .4), 90.), "FxCeiling": (.80, .0012, (.10, .050, .042), .020, (3.2, 1.9), 900.)}
#        falls     from how high (cm), seconds each time round, how much of that it is falling, sway (cm), speeds up like a real drop
FALLS = {"FxAsh": (900., 26., 1., 45., False), "FxEmber": (-700., 11., 1., 60., False), "FxDrip4": (340., 2.8, .30, 0., True), "FxDrip40": (4300., 9., .33, 0., True)}

#        the great heart: where its middle is (cm), seconds from one beat to the next, and how long after the first thump the second one comes
HEART, PULSE, SECOND = (-9800., 5000., -1800.), 5., .46
SPEED, LATE, NEAR = 1500., .22, 2600.                                  # how fast the beat runs out along the veins (cm a second), how long the nearest take to answer, and how far off they answer strongly (cm)
#        throb     whose pictures it wears (or a flat colour), how far it moves (cm), True for the heart itself, which swells; the rest tighten just after it. Light of its own
THROB = {"Growth": ("Growth", .45, False, .0), "BadVein": ((.105, .030, .098), .7, False, .0), "HeartFlesh": ("Growth", 2.4, True, .04), "HeartVein": ((.105, .030, .098), 2.8, True, .0)}
THROB_FAR = 3000                                                       # nothing further off than this moves (cm): you couldn't see it, and it costs


def thump(t):
    """How full the heart is at time t (seconds), 0 to 1: one slow swell with a smaller one on its heels. The materials draw the same curve."""
    one = lambda q: (.5 + .5 * math.cos(2. * math.pi * q)) ** 8
    return min(1., one(t / PULSE) + .55 * one((t - SECOND) / PULSE))


def carried(d):
    """How loud the heart is after d metres of tunnel: how much of the close sound, and how much of the far one, which is only the bottom of it."""
    k = max(0., 1. - d / REACH)
    near = max(0., 1. - d / 34.)
    return .60 * near ** 1.2, .62 * k ** 1.15 * (1. - .7 * near)


REACH = 150.                                                           # metres of tunnel before the heart can't be heard at all


class Beat:
    """The heart, heard through the tunnels: faint and dull a long way off, close and wet beside it, always on the beat you can see.
    Nothing here is told to the Hollowed. sound: plays a sound, given its name and how loud."""
    def __init__(self, sound):
        self.sound, self.map, self.off, self.work, self.last, self.loud = sound, None, {}, None, None, 0.

    def learn(self, m):
        """How far every place is from the heart by way of the tunnels. A generator, so it never holds the game up."""
        import heapq
        mid, off = (HEART[0] / 100., HEART[1] / 100., -25.), {}         # the floor under it
        for i in range(-6, 7):
            for j in range(-6, 7):
                for q in m.cells.get((int(mid[0] // 2) + i, int(mid[1] // 2) + j), ()):
                    d = math.dist(m.at[q], mid)
                    if d < 12.:
                        off[q] = d
        heap, n = sorted((d, q) for q, d in off.items()), 0
        while heap:
            d, k = heapq.heappop(heap)
            if d > off[k]:
                continue
            for q, l in m.air[k]:
                if d + l < off.get(q, REACH):
                    off[q] = d + l
                    heapq.heappush(heap, (d + l, q))
            n += 1
            if n % 40 == 0:
                yield
        self.off = off

    def tick(self, t, at, m, hush=0.):
        """t: the game's clock. at: your feet, in metres. m: the sound map, or None until it is read. hush: 0 to 1, for when something else matters more."""
        if m is not self.map:
            self.map, self.off, self.work = m, {}, self.learn(m) if m else None
        if self.work:
            try:
                next(self.work)
            except StopIteration:
                self.work = None
        k = math.floor(t / PULSE + .03)                                # (a touch early: the sound takes a moment to get going)
        if k == self.last:
            return
        first, self.last = self.last is None, k
        spot = m.nearest(at) if m and self.off and not first else None
        d = self.off.get(spot)
        if d is None:
            return
        close, dull = carried(d)
        for name, v in (("Beat_Near", close), ("Beat_Far", dull)):
            if v * (1. - .8 * hush) > .004:
                self.sound(name, v * (1. - .8 * hush))


class Lights:
    """The big lights by the ichor sacs, swelling with them."""
    def __init__(self, world, unreal):
        self.time = lambda: unreal.GameplayStatics.get_time_seconds(world)
        self.all = [(a.point_light_component, a.get_actor_location().x, a.point_light_component.get_editor_property("intensity")) for a in unreal.GameplayStatics.get_all_actors_with_tag(world, "CaveLight")]
        self.next = 0.

    def tick(self):
        t = self.time()
        if t < self.next:
            return
        self.next = t + .05
        for c, x, full in self.all:
            c.set_intensity(full * swell(x, t))
