"""The people in the square cost far more than they look: a moving body has its shadow drawn again every frame, for every lamp that reaches it.
So only those near you cast one, and nobody moves while you can't see them. build_lantern_row.py calls thrifty; init_unreal.py runs Crowd while you play,
and loop.py does the same for the Hollowed, which are never in one place.
Plain numbers, no Unreal, except the two that are handed it."""
import math

NEAR, FAR = 11., 13.                                                   # metres: a shadow comes on closer than the first and goes off beyond the second, so it never flickers
HUNTER, CORPSE = (32., 36.), (11., 13.)                                # the same two for the Hollowed: far enough that you still see one coming by its shadow round a corner
EVERY = .2                                                             # seconds between looks
TAGS = ("People", "Keepers", "Chatters")


def casts(now, away, near=NEAR, far=FAR):
    return away < (far if now else near)


def thrifty(c, unreal):
    """Told once, when the map is built: stand still when out of sight."""
    c.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ONLY_TICK_POSE_WHEN_RENDERED)


class Crowd:
    def __init__(self, world, unreal):
        self.all, self.wait = [], 0.                                   # [body, where it stands, casting a shadow]
        for tag in TAGS:
            for a in unreal.GameplayStatics.get_all_actors_with_tag(world, tag):
                c = getattr(a, "skeletal_mesh_component", None)
                if c:
                    at = a.get_actor_location()
                    self.all.append([c, (at.x / 100., at.y / 100., at.z / 100.), True])

    def tick(self, dt, me):
        self.wait -= dt
        if self.wait > 0.:
            return
        self.wait = EVERY
        for q in self.all:
            on = casts(q[2], math.dist(q[1], me))
            if on != q[2]:
                q[2] = on
                q[0].set_cast_shadow(on)
