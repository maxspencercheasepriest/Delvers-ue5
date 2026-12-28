"""What a place sounds like when nothing is happening: the air of the cave with water dripping somewhere, and people in the square.
One long loop for each level, and now and then something small a little way off. The Hollowed don't hear any of it."""
import math
import random
import stir

#        level: (the loop, how loud, {something heard now and then: (least seconds between, most, how loud, metres off)})
PLACES = {"LanternRow": ("Cave_Air", .30, {"Drip": (3., 11., .45, 7.), "Far_Groan": (70., 190., .30, 12.)}),
          "Surface": ("Square_Air", .22, {"Horse": (45., 130., .30, 10.), "Crows": (80., 200., .16, 12.)})}
TAKES = {"Drip": 3}                                                    # Drip_0, Drip_1, Drip_2
QUIET = .35                                                            # how much of it is left when you are nearly dead, or a train is coming



def turn(sound, loud, over=None):
    """Sets how loud a sound that is already playing is, or fades it to that over some seconds. False if Unreal has thrown the sound away,
    which it does with every sound when the map changes or you stop playing: after that, touching it is an error."""
    try:
        sound.set_volume_multiplier(loud) if over is None else sound.fade_out(over, loud)
        return True
    except Exception:
        return False


class Air:
    def __init__(self, world, unreal, name, loud, seed=None):
        """loud: gives the Volume setting."""
        self.world, self.S, self.unreal, self.loud, self.r = world, unreal.GameplayStatics, unreal, loud, random.Random(seed)
        loop, self.level, self.odd = PLACES.get(name, (None, 0., {}))
        load = lambda n: unreal.load_asset("/Game/Kit/Sounds/" + n)
        self.sounds = {n: [load(k) for k in ([n + "_%d" % i for i in range(TAKES[n])] if n in TAKES else [n])] for n in self.odd}
        self.next = {n: self.r.uniform(q[0], q[1]) for n, q in self.odd.items()}
        self.near = load("ATT_Near")
        tune = load(loop) if loop else None
        self.hum = self.S.spawn_sound2d(world, tune, .001) if tune else None
        self.now, self.told = 0., None
        self.jets, self.steam = [a.audio_component for a in self.S.get_all_actors_with_tag(world, "Hiss")], None   # the split pipes, which hiss where they are

    def tick(self, dt, at, hush=0.):
        """at: where you are, in Unreal's cm. hush: 0 to 1, for when something else matters more."""
        dt, keep = min(dt, .1), 1. - (1. - QUIET) * hush
        self.now += (self.level * keep - self.now) * min(1., dt * .8)  # it comes up slowly
        want = max(.001, self.now * self.loud())
        if self.hum and (self.told is None or abs(want - self.told) > .004):
            self.told = want
            if not turn(self.hum, want):
                self.hum = None
        hiss = max(.001, stir.HISS[0] * keep * self.loud())
        if self.steam is None or abs(hiss - self.steam) > .004:
            self.steam = hiss
            self.jets = [j for j in self.jets if turn(j, hiss)]
        for n, (least, most, loud, off) in self.odd.items():
            self.next[n] -= dt
            if self.next[n] > 0.:
                continue
            self.next[n] = self.r.uniform(least, most)
            s, a = self.r.choice(self.sounds[n]), self.r.uniform(0., 2. * math.pi)
            if s:                                                      # from some side of you, not from inside your head
                self.S.play_sound_at_location(self.world, s, self.unreal.Vector(at.x + 100. * off * math.cos(a), at.y + 100. * off * math.sin(a), at.z + 150.), self.unreal.Rotator(),
                                              loud * keep * self.loud(), self.r.uniform(.88, 1.12), 0., self.near)
