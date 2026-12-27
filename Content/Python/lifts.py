"""The four lifts out, and how each comes down its shaft and goes back up with you in it. trip.Lift is the timetable; Lifts moves the things themselves by it.
Where each stands is in Content/Data/exits.tsv (the pit's is in trip.py). The shafts and cages are made in Art/exits_kit.py. Metres and seconds, the game's directions, no Unreal except in Lifts."""
import math

RAMP, FAST = 3., 5.4                                                   # how long it takes to get up to speed, and how fast that is
#        the model that moves, how far its walls are from the middle, how high its floor is, where its lamp hangs, how bright (candelas) and what colour
CARS = {"lift": ("Lift_Car", 1.45, .16, 2.75, 30., (255, 196, 128)), "hoist": ("Out_Hoist_Car", .98, .12, 2.0, 22., (255, 190, 118)),
        "trap": ("Out_Trap_Car", 1.1, .12, 2.6, 26., (255, 190, 118)), "room": ("Out_Room_Car", 1.2, .18, 2.4, 30., (255, 204, 140))}
FADE = 1.8                                                             # how much of the end of the ride goes dark


def climbed(t):
    """How far up it is this long after it starts."""
    t = max(0., t)
    return FAST * t * t / (2. * RAMP) if t < RAMP else FAST * (t - RAMP / 2.)


def height(state, left, leaves):
    """How far above the floor of the cave the cage is, or None when it is away out of sight. leaves: how long going up takes."""
    if state == "open":
        return 0.
    t = left if state == "coming" else leaves - left if state == "leaving" else leaves
    return climbed(t) if t < leaves else None                          # it comes down as it goes up, only backwards


def within(name, at, yaw, p):
    """Is somebody whose feet are there standing in that cage, down at the bottom?"""
    c, s, dx, dy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), p[0] - at[0], p[1] - at[1]
    far = CARS[name][1] - .1
    return max(abs(dx * c + dy * s), abs(dy * c - dx * s)) < far and -.5 < p[2] - at[2] < 1.4


class Lifts:
    """The cages in the map. One that is missing is left out: that lift still takes you, only you can't see it."""
    def __init__(self, world, unreal, ways):
        self.unreal, self.cages = unreal, {}
        find = lambda tag: next(iter(unreal.GameplayStatics.get_all_actors_with_tag(world, tag)), None)
        for w in ways:
            car = find("Lift_%s_Car" % w.name)
            if car:
                self.cages[w.name] = [car, find("Lift_%s_Lamp" % w.name), None, None]   # and how high it was last put, and whether you can bump into it
                self.show(self.cages[w.name], False)
                self.solid(self.cages[w.name], False)

    def show(self, c, on):
        for a in c[:2]:
            if a:
                a.set_actor_hidden_in_game(not on)

    def solid(self, c, on):
        if c[3] != on:
            c[3] = on
            c[0].set_actor_enable_collision(on)

    def tick(self, w):
        """Once a frame, with one lift's timetable. Returns how high it is, or None."""
        h = height(w.state, w.left, w.LEAVES)
        c = self.cages.get(w.name)
        if not c or h == c[2]:
            return h
        if (h is None) != (c[2] is None):
            self.show(c, h is not None)
        c[2] = h
        self.solid(c, h is not None and (h == 0. or w.riding))         # a cage on the move goes past whoever is under it, and is only solid once it is down
        if h is not None:
            u = self.unreal
            for a, up in ((c[0], 0.), (c[1], CARS[w.name][3])):
                if a:
                    a.set_actor_location_and_rotation(u.Vector(w.at[0] * 100., w.at[1] * 100., (w.at[2] + h + up) * 100.), u.Rotator(roll=0., pitch=0., yaw=w.yaw), False, True)
        return h
