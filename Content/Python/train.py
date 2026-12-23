"""The train out: it comes up out of the deep city, stops at the north platform of Lowgate Station, and goes on to the surface.
trip.Train is its timetable; this puts the engine and its two carriages where that says they should be. loop.py runs it, makes its sounds, and sees to who is aboard and who is in the way.
Where it runs is in Content/Data/train.tsv, written by Art/lowgate.py. Metres, in the game's directions (y the other way round from the layouts). Plain numbers, no Unreal, except Train."""
import bisect
import math
import os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Data", "train.tsv")
FAST, BRAKING, LEAVING = 12., 7., 12.                                  # m/s through the tunnel; seconds to stop in; seconds from standing to out of sight
HALF, WIDE, TALL, FLOOR = 6.4, 1.45, 3.9, .75                          # half the length of a vehicle and its coupling, half its width, its height, and above what height you are in a carriage and not under it (the floor is 1.05)
IDLE = -300.                                                           # where it waits, along the line: far down the tunnel
#         what moves with it: name, which vehicle, where on it (metres along, across, up), and for a lamp: candelas, colour, reach in cm, casts shadows
LAMPS = [("Headlamp", 0, (6.6, 0., 2.9), 80., (255, 196, 120), 3200., False), ("Fire", 0, (-3.4, 0., 2.3), 14., (255, 120, 50), 700., False),
         ("Lamp0", 1, (-2.6, 0., 2.9), 14., (255, 178, 104), 800., False), ("Lamp1", 1, (2.6, 0., 2.9), 14., (255, 178, 104), 800., False),
         ("Lamp2", 2, (-2.6, 0., 2.9), 14., (255, 178, 104), 800., False), ("Lamp3", 2, (2.6, 0., 2.9), 14., (255, 178, 104), 800., False)]
SMOKE = [("Fx_Steam", 0, (2.9, 0., 4.6), 1.5), ("Fx_Steam", 0, (2.4, 1.3, .9), .9), ("Fx_Steam", 0, (2.4, -1.3, .9), .9)]


class Line:
    """The track, and where the train is along it at any time."""
    def __init__(self, path=PATH):
        self.rail, self.cars, stop = [], [], None
        with open(path) as f:
            for row in f:
                q = row.split("#")[0].split()
                if not q:
                    continue
                if q[0] == "car":
                    self.cars.append((q[1], float(q[2])))
                else:
                    x, y, z = float(q[1]), -float(q[2]), float(q[3])
                    if q[0] == "rail":
                        self.rail.append((x, y, z))
                    else:
                        stop = (x, y, z)
        self.at = [0.]                                                 # how far along the track each bend is
        for a, b in zip(self.rail, self.rail[1:]):
            self.at.append(self.at[-1] + math.dist(a, b))
        self.stop = min((abs(math.dist(a, stop) + math.dist(stop, b) - math.dist(a, b)), s + math.dist(a, stop)) for a, b, s in zip(self.rail, self.rail[1:], self.at))[1]
        self.pull = 2. * (self.at[-1] - self.stop + self.cars[-1][1] + HALF) / LEAVING ** 2     # hard enough that the last carriage has gone when the time is up

    def place(self, s):
        """The point that far along, and which way the track runs there (degrees). It carries on straight past both ends."""
        i = min(max(bisect.bisect_right(self.at, s) - 1, 0), len(self.rail) - 2)
        a, b = self.rail[i], self.rail[i + 1]
        t = (s - self.at[i]) / (self.at[i + 1] - self.at[i])
        return [p + (q - p) * t for p, q in zip(a, b)], math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))

    def vehicle(self, s):
        """Like place, for something 8 m between its wheels, so that it swings into a bend instead of jumping round it."""
        a, b = self.place(s - 4.)[0], self.place(s + 4.)[0]
        return [(p + q) / 2. for p, q in zip(a, b)], math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))

    def engine(self, state, left):
        """How far along the engine is, and how fast it goes."""
        if state == "coming":
            if left >= BRAKING:
                return self.stop - FAST * BRAKING / 2. - FAST * (left - BRAKING), FAST
            return self.stop - FAST / BRAKING * left * left / 2., FAST * left / BRAKING
        if state == "leaving":
            t = LEAVING - left
            return self.stop + self.pull * t * t / 2., self.pull * t
        return (self.stop, 0.) if state == "open" else (IDLE, 0.)


class Train:
    def __init__(self, world, unreal):
        self.unreal, self.line = unreal, Line()
        find = lambda name: next(iter(unreal.GameplayStatics.get_all_actors_with_tag(world, "Train_" + name)), None)
        self.cars = [find("Car%d" % i) for i in range(len(self.line.cars))]
        if None in self.cars:
            raise RuntimeError("part of the train is missing from the map")
        self.rest = [(find(q[0]), q[1], q[2]) for q in LAMPS] + [(find("Smoke%d" % i), q[1], q[2]) for i, q in enumerate(SMOKE)]
        self.along, self.speed, self.here, self.moved, self.shown = IDLE, 0., False, (0., 0.), None
        self.where = []                                                # each vehicle: its middle, and which way it points
        self.set(IDLE)
        self.show(False)

    front = property(lambda self: tuple(self.line.place(self.along + 4.2)[0]))

    def set(self, s):
        self.along = s
        self.where = [self.line.vehicle(s - back) for _, back in self.line.cars]

    def show(self, on):
        if on == self.shown:
            return
        self.shown = on
        for a in self.cars + [q[0] for q in self.rest if q[0]]:
            a.set_actor_hidden_in_game(not on)
        for a in self.cars:                                            # nothing may bump into a train that isn't there
            a.set_actor_enable_collision(on)

    def tick(self, way, dt):
        """Once a frame, with the timetable."""
        before, was = self.where[-1][0], self.shown
        s, self.speed = self.line.engine(way.state, way.left)
        self.here = way.state == "open"
        moving = s != self.along
        self.set(s)
        self.show(way.state != "idle" and s > -4.)                     # until then it is all behind the end of the tunnel
        after = self.where[-1][0]
        self.moved = (after[0] - before[0], after[1] - before[1]) if was and self.shown else (0., 0.)
        if self.shown and (moving or not was):
            u = self.unreal
            for a, (at, yaw) in zip(self.cars, self.where):
                a.set_actor_location_and_rotation(u.Vector(*[c * 100. for c in at]), u.Rotator(roll=0., pitch=0., yaw=yaw), False, True)
            for a, car, (x, y, z) in self.rest:
                if a:
                    at, yaw = self.where[car]
                    c, n = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
                    a.set_actor_location_and_rotation(u.Vector((at[0] + x * c - y * n) * 100., (at[1] + x * n + y * c) * 100., (at[2] + z) * 100.), u.Rotator(roll=0., pitch=0., yaw=yaw), False, True)

    def on(self, p):
        """Which vehicle somebody's feet are in or under, and how high above the bottom of it."""
        if self.shown:
            for i, (at, yaw) in enumerate(self.where):
                c, n, dx, dy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), p[0] - at[0], p[1] - at[1]
                if abs(dx * c + dy * n) < (HALF if i else 4.6) and abs(dy * c - dx * n) < WIDE and -1. < p[2] - at[2] < TALL:
                    return i, p[2] - at[2]
        return None, 0.

    def hits(self, x, y, z):
        """Is somebody standing there under it? In a carriage is safe, and so is the edge of the platform."""
        i, up = self.on((x, y, z))
        return i is not None and (i == 0 or up < FLOOR)

    def inside(self, p):
        """Is somebody standing there in one of the carriages?"""
        i, up = self.on(p)
        return bool(i) and FLOOR <= up < 2.4
