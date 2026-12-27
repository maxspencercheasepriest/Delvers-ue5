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

#        smoke     the haze under the roof: how strong, how fast it moves (pictures a second), colour, how much light of its own, size of the picture across and up, thins out over (cm)
SMOKE = {"FxCeiling": (.80, .0012, (.10, .050, .042), .020, (3.2, 1.9), 900.)}
#        puffs     everything that rises or drifts: soft puffs that turn to face you, grow, thin out and start again. All in cm and seconds
PUFFS = {"FxPlume": dict(MANY=13, LIFE=19., LOW=-300., RISE=1750., WIDE=170., SIZE0=190., SIZE1=720., FLAT=1., SWAY=120., TURN=1.6, STRONG=.34, colour=(.34, .30, .28), own=.010, soft=160.),
         "FxSteam": dict(MANY=10, LIFE=3.4, LOW=-10., RISE=330., WIDE=16., SIZE0=22., SIZE1=165., FLAT=1., SWAY=26., TURN=2.4, STRONG=.42, colour=(.60, .58, .55), own=.010, soft=50.),
         "FxMist": dict(MANY=8, LIFE=26., LOW=25., RISE=55., WIDE=880., SIZE0=330., SIZE1=560., FLAT=.42, SWAY=110., TURN=.5, STRONG=.20, colour=(.38, .30, .27), own=.008, soft=130.)}


def puff(kind, i, t, phase=0.):
    """Puff number i of a kind at time t: (where its middle is, how wide it is, how far it has turned, how old it is from 0 to 1, how thick). build_lantern_row.PUFF_MOVE is the same sums."""
    k = PUFFS[kind]
    f = lambda v: v - math.floor(v)
    h, g, u = f(i * .6180 + phase), f(i * .7549 + phase * 1.7), f(i * .5698 + phase * 2.3)
    t = f(t / k["LIFE"] + i / k["MANY"] + phase)
    s = (k["SIZE0"] + (k["SIZE1"] - k["SIZE0"]) * t ** .7) * (.75 + .5 * g)
    at = ((h - .5) * k["WIDE"] + math.sin(t * 5. + g * 6.3) * k["SWAY"] * t, (u - .5) * k["WIDE"] + math.cos(t * 4. + u * 6.3) * k["SWAY"] * t, k["LOW"] + k["RISE"] * t ** .85)
    a = min(1., t / .18)
    return at, s, 6.2832 * u + (h - .5) * k["TURN"] * t, t, k["STRONG"] * a * a * (3. - 2. * a) * (1. - t) ** 1.3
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
