"""What makes the underground feel alive: the slow pulse of the ichor, the smoke, the drips. The numbers are shared by the materials, which
build_lantern_row.py draws, and by the lights, which are turned up and down here while you play. Plain numbers, no Unreal, except Lights."""
import math

BEAT, WAVE = 15., 26000.                                               # seconds between swells, and how far apart they are (cm) as they travel along the cave
REST, SHARP = .10, 5.                                                  # how bright it is between swells, and how sudden they are


def swell(x, t):
    """How bright the ichor is at x (cm) at time t (seconds): REST to 1. The dark lasts longer than the light."""
    return REST + (1. - REST) * (.5 + .5 * math.sin(2. * math.pi * (t / BEAT - x / WAVE))) ** SHARP


#        smoke     how strong, how fast it rises (pictures a second), colour, how much light of its own, size of the picture across and up, thins out over (cm)
SMOKE = {"FxPlume": (.62, .055, (.34, .30, .28), .010, (.5, .45), 120.), "FxSteam": (.42, .16, (.60, .58, .55), .012, (.6, .5), 60.), "FxMist": (.30, .006, (.38, .30, .27), .010, (.6, .4), 90.), "FxCeiling": (.80, .0012, (.10, .050, .042), .020, (3.2, 1.9), 900.)}
#        falls     from how high (cm), seconds each time round, how much of that it is falling, sway (cm), speeds up like a real drop
FALLS = {"FxAsh": (900., 26., 1., 45., False), "FxEmber": (-700., 11., 1., 60., False), "FxDrip4": (340., 2.8, .30, 0., True), "FxDrip40": (4300., 9., .33, 0., True)}

#        throb     whose pictures it wears (or a flat colour), how far it swells (cm), seconds for one beat, a double beat like a heart's, light of its own
THROB = {"Growth": ("Growth", .9, 4.2, False, .0), "BadVein": ((.105, .030, .098), 1.4, 4.2, False, .0), "HeartFlesh": ("Growth", 5., 3.2, True, .04), "HeartVein": ((.105, .030, .098), 5.6, 3.2, True, .0)}
THROB_FAR = 3000                                                       # nothing further off than this moves (cm): you couldn't see it, and it costs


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
