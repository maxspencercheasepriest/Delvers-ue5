"""How a bullet flies and what it does to what it meets. Metres and seconds, no Unreal, so it can be tested on its own (Scripts/test_shots.py).
The .577 is a big slow lead slug: about 1.2 times the speed of sound, it drops, and it takes time to arrive."""
import math
import random

G = 9.81
SOUND = 343.
RIFLE = dict(speed=410., drag=.00144, zero=50., keep=60.)      # drag: share of its speed lost per metre. zero: where the sights are dead on
SPREAD = dict(aim=.05, hip=1.1, walk=.9, air=3.)               # degrees; walk and air are added on top
STEP = 1 / 240.
WIDTH = .01155                                                 # .455 inch: two bullets touch when their middles come this close
#            goes through up to (m), speed lost per cm (m/s), glances off below (degrees), what it sounds like
STUFF = {"stone": (0., 0., 11., "Stone"), "iron": (0., 0., 24., "Metal"), "wood": (.16, 8., 5., "Wood"), "glass": (.05, 8., 0., "Glass"), "pane": (.05, 8., 0., "Glass"), "cloth": (.10, 3., 0., "Soft"),
         "flesh": (.22, 14., 0., "Soft"), "earth": (0., 0., 7., "Soft"), "water": (0., 0., 6., "Water")}
KIND = {"Planks": "wood", "Panel": "wood", "Walnut": "wood", "CarriageWood": "wood", "GunWood": "wood", "Plate": "iron", "Corrugated": "iron", "Iron": "iron", "Gunmetal": "iron", "Brass": "iron", "Blued": "iron", "Bright": "iron", "OldBrass": "iron", "TurretArt": "iron", "HarmonicaArt": "iron", "Gilt": "iron",
        "Glass": "pane", "Pane": "pane", "Window": "pane", "Room": "pane", "Lamp": "glass", "Bulb": "glass", "Cloth": "cloth", "Canvas": "cloth", "Paper": "cloth", "Scraps": "cloth", "Flesh": "flesh", "Growth": "flesh", "BlightFlesh": "flesh", "BlightSkin": "flesh", "BlightVein": "flesh", "BlightMucus": "flesh", "BoneWeb": "flesh", "BrickFlesh": "stone", "Earth": "earth", "IchorFluid": "water", "SewerWater": "water", "Water": "water"}

BOARD = .025                                                   # wood drawn as a bare sheet counts as a board this thick, m

add = lambda a, b, k=1.: (a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k)
dot = lambda a, b: a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
size = lambda a: math.sqrt(dot(a, a))


def unit(a):
    s = size(a) or 1.
    return (a[0] / s, a[1] / s, a[2] / s)


def kind(material):
    """The kit's material name (MI_Planks) to what it is."""
    name = str(material).split("MI_")[-1].split(".")[0]
    return KIND.get("Lamp" if name.startswith("Lamp_") else name, "stone")   # (a lamp's glass comes in several colours)


def flight(distance, gun=RIFLE):
    """Seconds to get there and speed on arrival."""
    k, v = gun["drag"], gun["speed"]
    return (math.exp(k * distance) - 1) / (k * v), v * math.exp(-k * distance)


def lift(gun=RIFLE):
    """How far the barrel points above the line of sight, as a slope, so the drop is cancelled at the zero distance."""
    t, _ = flight(gun["zero"], gun)
    return .5 * G * t * t / gun["zero"]


class Bullet:
    """trace(a, b) must give None or (distance from a, facing (x, y, z), material name, thing)."""

    def __init__(self, at, way, spread=0., gun=RIFLE, rnd=random):
        self.gun, self.at, self.start, self.line = gun, at, at, unit(way)
        side = unit((-self.line[1], self.line[0], 0.)) if abs(self.line[2]) < .999 else (0., 1., 0.)
        up = (side[1] * -self.line[2], self.line[2] * side[0], self.line[0] * side[1] - self.line[1] * side[0])
        a, r = rnd.uniform(0, 2 * math.pi), math.radians(spread) * math.sqrt(rnd.random())
        level = math.hypot(self.line[0], self.line[1])                # straight up or down there is no drop to cancel
        way = add(add(add(self.line, side, r * math.cos(a)), up, r * math.sin(a)), (0., 0., 1.), lift(gun) * level)
        way = unit(way)
        self.v = (way[0] * gun["speed"], way[1] * gun["speed"], way[2] * gun["speed"])
        self.time, self.gone, self.alive, self.spare, self.rnd = 0., 0., True, 0., rnd
        self.skins = []                                                # the material of each thing in what fly() gave, in the same order. Whoever reads those takes these too

    power = 1.                                                         # how much of its harm it still has: going through wood takes some of it
    shot = None                                                        # pellets fired together share one of these

    def drop(self):
        """How far below (-) or above (+) the line of sight it is now, in metres."""
        d = add(self.at, self.start, -1.)
        along = dot(d, self.line)
        return d[2] - self.line[2] * along

    def fly(self, dt, trace):
        """Moves on by dt. Returns what it met: [(what, kind, place, facing, speed, thing)], what being hit, through, out or glance."""
        met = []
        self.spare += dt
        while self.alive and self.spare >= STEP - 1e-9:
            self.spare -= STEP
            self.time += STEP
            s = size(self.v)
            k = 1. - self.gun["drag"] * s * STEP
            new = (self.v[0] * k, self.v[1] * k, self.v[2] * k - G * STEP)
            move = tuple((a + b) * .5 * STEP for a, b in zip(self.v, new))
            self.v = new
            self.go(move, trace, met)
            if self.gone > 600. or self.time > 3. or size(self.v) < self.gun["keep"]:
                self.alive = False
        return met

    def go(self, move, trace, met):
        for _ in range(6):                                             # a step can cross several thin things
            far = size(move)
            if not self.alive or far < 1e-6:
                return
            way, h = unit(move), trace(self.at, add(self.at, move))
            if not h:
                self.at, self.gone = add(self.at, move), self.gone + far
                return
            d, face, name, thing = h
            what = kind(name)
            deep, cost, graze, _ = STUFF[what]
            self.at, self.gone = add(self.at, way, d), self.gone + d
            if dot(way, face) > 0.:                                    # coming out of something it was inside
                face = tuple(-c for c in face)
            speed, slope = size(self.v), math.degrees(math.asin(max(0., min(1., -dot(way, face)))))
            if slope < graze:                                          # skips off, slower and a bit wild
                self.skins.append(name)
                met.append(("glance", what, self.at, face, speed, thing))
                bounce = add(way, face, -2 * dot(way, face))
                bounce = unit(tuple(c + self.rnd.uniform(-.05, .05) for c in bounce))
                if dot(bounce, face) < .02:
                    bounce = unit(add(bounce, face, .05))
                self.v = tuple(c * speed * .55 for c in bounce)
                self.at = add(self.at, face, .004)
                move = tuple(c * (far - d) * .55 for c in bounce)
                continue
            if what == "wood":                                         # panelling on a brick wall ends where the brick starts
                on = trace(add(self.at, way, .004), add(self.at, way, deep))
                if on and kind(on[2]) != "wood":
                    deep = on[0] + .002
            back = trace(add(self.at, way, deep), self.at) if deep else None
            thick = deep - back[0] if back else (.02 if what in ("glass", "pane", "cloth") else None)
            if what == "wood" and thick is not None:
                thick = max(thick, min(BOARD, deep))
            left = speed - cost * thick * 100. if thick is not None else 0.
            if left < self.gun["keep"]:
                self.skins.append(name)
                met.append(("hit", what, self.at, face, speed, thing))
                self.alive = False
                return
            if what == "wood":
                self.power *= (left / speed) ** 2                      # it hits as hard as the push it has left
            self.skins += [name, name]
            met.append(("through", what, self.at, face, speed, thing))
            self.at, self.gone = add(self.at, way, thick + .003), self.gone + thick
            met.append(("out", what, self.at, back[1] if back else tuple(-c for c in face), left, thing))
            self.v = tuple(c * left for c in way)
            move = tuple(c * max(0., far - d - thick) for c in way)


class Air:
    """Every bullet in flight, all moved on the same clock, so that one can hit another. Near enough impossible, but not faked:
    each step checks how close every pair really came. In multiplayer this has to run on the server, with everybody's shots in it."""

    def __init__(self):
        self.bullets, self.spare = [], 0.

    def add(self, bullet):
        self.bullets.append(bullet)

    def fly(self, dt, trace):
        """Returns [(bullet, met)], met being what Bullet.fly gives. Two bullets colliding is met as "clash" by both."""
        out = []
        self.spare += dt
        while self.spare >= STEP - 1e-9:
            self.spare -= STEP
            if not self.bullets:
                self.spare = 0.
                break
            paths = []
            for b in self.bullets:
                p, before = b.at, len(out)
                b.spare = 0.
                out += [(b, m) for m in b.fly(STEP, trace)]
                paths.append((b, p, b.at, before, len(out)))
            for i, (a, a0, a1, i0, i1) in enumerate(paths):
                for b, b0, b1, j0, j1 in paths[i + 1:]:
                    if i1 > i0 or j1 > j0 or not (a.alive and b.alive) or (a.shot is not None and a.shot is b.shot):  # one of them met something else this step, or they are pellets from one cartridge
                        continue
                    gap, move = add(a0, b0, -1.), add(add(a1, a0, -1.), add(b1, b0, -1.), -1.)
                    m2 = dot(move, move)
                    t = max(0., min(1., -dot(gap, move) / m2)) if m2 > 1e-12 else 0.
                    if size(add(gap, move, t)) > WIDTH:
                        continue
                    for c, c0, c1, other in ((a, a0, a1, b), (b, b0, b1, a)):
                        c.at, c.alive = add(c0, add(c1, c0, -1.), t), False
                        out.append((c, ("clash", "bullet", c.at, unit(add(a0, b0, -1.)), size(c.v), other)))
            self.bullets = [b for b in self.bullets if b.alive]
        return out
