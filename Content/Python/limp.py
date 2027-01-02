"""The dead go limp: Unreal's own physics takes over a body, joint by joint, and throws it the way it was hit. loop.py says who and how hard.
bodies.py gives each body its joints when the project is opened. If a body has none, or anything here fails, it falls the old way instead: Limp.failed says so.
Metres and seconds, except where it says cm."""
import math

import unreal

V = unreal.Vector
#       how far each joint bends either way, in degrees. Two names where our bodies and the Rocketbox people differ; Unreal passes over any a body hasn't got
BENDS = {"spine_01": 18., "spine_02": 18., "spine": 14., "spine1": 14., "spine2": 14., "neck": 28., "head": 28., "clavicle": 15., "upperarm": 85., "lowerarm": 50., "forearm": 50., "hand": 30., "thigh": 65., "calf": 60., "foot": 30.}
WIDE = {"upperarm": 150., "lowerarm": 80., "forearm": 80., "hand": 60., "thigh": 100., "calf": 100., "foot": 90.}   # to begin with: a run or a blow bends them this far, and a joint that starts out past its end snaps back
EASE = .7                                                              # seconds from the one to the other, in steps of a quarter
SIDED = ("clavicle", "upperarm", "lowerarm", "forearm", "hand", "thigh", "calf", "foot")
ENDS = [n + s for n in BENDS for s in (("_l", "_r") if n in SIDED else ("",))]
MIDDLE, CHEST, NECK = "pelvis", ("spine_02", "spine1"), "neck"
FASTEST = 9.                                                           # m/s: thrown harder than this it could go through a wall
HEAVY = .45                                                            # what a big one feels of the same blow
PROOF = .6                                                             # by when it has to have moved, or there is no physics in it
LOOK = .25                                                             # seconds between looks at where it has got to
STILL, LONGEST = .02, 12.                                              # m between looks that count as lying still; and it is laid to rest after this long whatever it does
LOST = 30.                                                             # m from where it fell: it has gone through the floor
ALWAYS, USUAL = "ALWAYS_TICK_POSE_AND_REFRESH_BONES", "ALWAYS_TICK_POSE"


def blow(way, chest=0., head=0., all_=0., up=0.):
    """way: which way it is knocked, any length. The rest are m/s: what the chest and all above it get, the head, the whole body, and the whole body upwards."""
    n = math.sqrt(sum(c * c for c in way)) or 1.
    return tuple(c / n for c in way), chest, head, all_, up


def shot(way, share, head):
    """A bullet. share: how much of a full shot it was (guns.share), so that one pellet does less than a rifle ball."""
    k = .5 + .5 * min(1., share * 2.)
    return blow(way, 1.1 * k, 5. * k, .5 * k) if head else blow(way, 3.4 * k, 0., .9 * k)


STAB, HIT, SLUMP, BLAST, TRAIN = dict(chest=1.1, all_=.3), dict(chest=2.4, all_=1.2), dict(chest=.7, all_=.2), dict(chest=1.5, all_=4.5, up=3.2), dict(chest=1., all_=7.5, up=2.6)


def slower(v):
    n = math.sqrt(sum(c * c for c in v))
    return v if n <= FASTEST else tuple(c * FASTEST / n for c in v)


class Limp:
    def __init__(self, actor, at, going=(0., 0., 0.), hit=None, heavy=False):
        """at: where its feet are. going: how fast it was moving, m/s. hit: from blow()."""
        self.a, self.c, self.at = actor, actor.skeletal_mesh_component, at
        self.t, self.wait, self.calm, self.rest, self.failed, self.proved = 0., LOOK, 0, False, False, False
        c, k = self.c, HEAVY if heavy else 1.
        self.first, self.was = None, self.where()
        self.has = [n for n in (MIDDLE, NECK) + CHEST + tuple(ENDS) if c.does_socket_exist(n)]   # (a bone is as good as a socket)
        c.set_editor_property("visibility_based_anim_tick_option", getattr(unreal.VisibilityBasedAnimTickOption, ALWAYS))   # or one that falls behind your back never seems to move
        c.set_play_rate(0.)
        c.set_collision_profile_name("Ragdoll", True)                  # it meets the ground and other bodies, but you walk through it and shots fly on, as before
        actor.set_actor_enable_collision(True)
        c.set_simulate_physics(True)
        self.eased = 0
        self.bend(0.)
        way, chest, head, all_, up = hit or blow((0., 0., 0.))
        self.push(MIDDLE, slower(tuple(g + w * all_ * k + u * k for g, w, u in zip(going, way, (0., 0., up)))))
        if chest:
            for n in CHEST:
                self.push(n, tuple(w * chest * k for w in way))
        if head:
            self.push(NECK, tuple(w * head * k for w in way))

    def bend(self, k):
        """How far the joints give: k is 0 at first, 1 once it has settled into being dead."""
        for n in ENDS:
            what = n[:-2] if n.endswith(("_l", "_r")) else n
            if n in self.has and (what in WIDE or not k):
                b = WIDE.get(what, BENDS[what]) * (1. - k) + BENDS[what] * k
                self.c.set_angular_limits(n, b, b, b)

    def push(self, bone, v):
        """Changes the speed of this part and everything that hangs from it, m/s."""
        if bone in self.has:
            self.c.add_impulse_to_all_bodies_below(V(*[q * 100. for q in v]), bone, True, True)

    def where(self):
        p = self.c.get_socket_location(MIDDLE)
        return p.x / 100., p.y / 100., p.z / 100.

    def high(self):
        p = self.c.get_socket_location("head")
        return p.x / 100., p.y / 100., p.z / 100.

    def tick(self, dt):
        """Returns True each time it has looked at where the body is, which is then in self.was."""
        if self.rest or self.failed:
            return False
        self.t += dt
        self.first = self.first or self.high()
        if self.eased < min(4, int(self.t / EASE * 4.)):
            self.eased += 1
            self.bend(self.eased / 4.)
        if not self.proved and self.t >= PROOF:
            self.proved = math.dist(self.high(), self.first) > .08
            if not self.proved:
                self.stop()
                return False
        self.wait -= dt
        if self.wait > 0.:
            return False
        self.wait, now = LOOK, self.where()
        if not all(map(math.isfinite, now)) or math.dist(now, self.at) > LOST:
            self.stop()
            return False
        self.calm = self.calm + 1 if math.dist(now, self.was) < STILL and self.t > 1.5 else 0
        self.was = now
        if self.calm >= 4 or self.t > LONGEST:
            self.settle()
        return True

    def settle(self):
        """Lies as it is from now on, and costs next to nothing."""
        self.rest = True
        for n in self.has:
            self.c.put_rigid_body_to_sleep(n)
        self.c.set_editor_property("visibility_based_anim_tick_option", getattr(unreal.VisibilityBasedAnimTickOption, USUAL))

    def wake(self):
        """Somebody else needs the body, upright."""
        if not self.failed:
            self.stop()
        self.c.set_editor_property("visibility_based_anim_tick_option", getattr(unreal.VisibilityBasedAnimTickOption, USUAL))

    def stop(self):
        """There is no physics in it, or it has got out of the world: an ordinary body again."""
        self.failed = True
        self.c.set_simulate_physics(False)
        self.c.set_collision_profile_name("NoCollision", True)
        self.a.set_actor_enable_collision(False)
