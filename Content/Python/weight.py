"""What a gun in your hands weighs. It hangs back when you turn and swings past when you stop, drags behind when you set off, floats when you fall and drops when you land.
Plain numbers, no Unreal, checked by Scripts/test_weight.py. Cm and degrees, in the order of guns.py: (forward, right, up, pitch, yaw, roll).

The barrel still points where you aim: whatever moves the gun with your steps or your breath also turns it back on to the dot, and down the sights nothing takes
the sights off the spot. All that is left there is a little roll about the line you look along, and the gun coming back at you."""
import math

import guns as G

#       kilos. Heavier is slower to follow, and slower to settle
WEIGHS = {"Rifle": 3.9, "Turret": 4.6, "Shotgun": 3.4, "Volley": 5.4, "Harpoon": 4.8, "Revolver": 1.1, "Broomhandle": 1.2, "Harmonica": 1.0, "Crank": 1.6, "Steam": 5.8, "Derringer": .4, "Musket": 4.5, "Flintlock": 1.3, "Triple": 1.5, "Krag": 4.4, "Clockwork": 4.2}
LIGHT, HEAVY = 1., 5.5
QUICK, SLOW = 3.6, 2.                                                  # how many times a second it would swing if you let it
DAMP = .58                                                             # 1 would come to rest without swinging past
HANGS = .30, .42                                                       # how much of a turn it is late by, light and heavy
MOST = (4.5, 5., 6., 6., 7., 9.)                                       # it never gets further out than this
BOB = {"creep": .45, "walk": .8, "run": 1.7}                           # cm from side to side with each step
BLOWN = 6.                                                             # seconds of running until you breathe as hard as you will
STEADY = .35                                                           # how much of the roll is left down the sights


def smooth(t):
    t = max(0., min(1., t))
    return t * t * (3. - 2. * t)


def heft(name):
    """0 for the lightest, 1 for the heaviest."""
    return max(0., min(1., (WEIGHS.get(name, 3.5) - LIGHT) / (HEAVY - LIGHT)))


class Weight:
    def __init__(self):
        self.x, self.v = [0.] * 6, [0.] * 6
        self.was = self.going = None
        self.puffed = self.clock = self.gone = 0.
        self.sway = 0.

    def fired(self, name, r):
        """The kick itself is in guns.py. This is the twist that is different every time. r: a random.Random."""
        k = 1.25 - .6 * heft(name)
        self.v[5] += r.uniform(-1., 1.) * 95. * k
        self.v[4] += r.uniform(-.6, 1.) * 26. * k
        self.v[0] -= 14. * k

    def nudge(self, *by):
        """A push, cm/s and degrees/s."""
        self.v = [a + b for a, b in zip(self.v, by)]

    def tick(self, dt, name, yaw, pitch, going, kind, beat, paces, moving, run):
        """yaw, pitch: where you look. going: how fast you go, m/s: (ahead, right, up). kind: stride.gait(). beat, paces: as in stride.py. moving: 0 to 1. run: 0 to 1."""
        dt = max(1e-4, min(dt, .1))
        h = heft(name)
        w, late = 2. * math.pi * (QUICK + (SLOW - QUICK) * h), HANGS[0] + (HANGS[1] - HANGS[0]) * h
        x, v, turn = self.x, self.v, [0.] * 6                          # turn: how far this much looking round leaves it behind
        if self.was:
            dy, dp = (yaw - self.was[0] + 180.) % 360. - 180., pitch - self.was[1]
            if abs(dy) < 40. and abs(dp) < 40.:                        # otherwise you were put somewhere else
                turn[4] = -dy * late
                turn[3] = -dp * late
                turn[5] = -dy * late * .5
            for i, k, d in zip((0, 1, 2), (1.1, 1.5, .75), (a - b for a, b in zip(going, self.going))):
                x[i] -= max(-3., min(3., d)) * k * (.6 + .7 * h)
            x[5] += max(-3., min(3., going[1] - self.going[1])) * 1.4
        self.was, self.going = (yaw, pitch), tuple(going)
        n = max(1, int(math.ceil(dt * 240.)))
        for i in range(6):
            for _ in range(n):
                v[i] += (-w * w * x[i] - 2. * DAMP * w * v[i]) * dt / n
                x[i] += (v[i] * dt + turn[i]) / n
            if abs(x[i]) > MOST[i]:
                x[i] = math.copysign(MOST[i], x[i])
                v[i] = 0. if v[i] * x[i] > 0. else v[i]
        self.puffed = max(0., min(1., self.puffed + (dt / BLOWN if run > .5 else -dt / 5.)))
        self.clock += dt * (1.5 + 2.6 * self.puffed)
        self.gone += (moving - self.gone) * min(1., dt * 7.)
        self.sway += (BOB[kind] * (.75 + .5 * h) - self.sway) * min(1., dt * 5.)
        side = 1. if paces % 2 else -1.
        a = self.sway * self.gone
        self.bob = (0., side * math.sin(math.pi * beat) * a, (math.sin(math.pi * beat) - .6) * a * .9, side * math.sin(math.pi * beat) * a * .5)
        self.breath = math.sin(self.clock) * (.18 + .5 * self.puffed)

    def held(self, at, aim, away, low):
        """The gun's place with all of it added. at: from guns.pose. aim: how far to your eye. away: cm from the grip to where the barrel's line meets the dot. low: how many degrees under the middle you aim."""
        x, hip = self.x, 1. - smooth(aim)
        y, z = x[1] + self.bob[1], x[2] + self.bob[2] + self.breath
        roll, on, a = x[5] + self.bob[3], x[0] * (.35 + .65 * hip), math.radians(low)
        out = (at[0] + on * math.cos(a), at[1] + (y + x[4] * .25) * hip, at[2] - on * math.sin(a) + (z + x[3] * .2) * hip,
               at[3] + (x[3] - math.degrees(math.atan2(z, away))) * hip, at[4] + (x[4] - math.degrees(math.atan2(y, away))) * hip, at[5] + roll * hip)
        return rolled(out, roll * STEADY * (1. - hip), a) if hip < 1. else out


def rolled(at, degrees, low):
    """Tipped over about the line you look along, which goes from your eye to the dot. low: how far under the middle that is, in radians."""
    line, r = (math.cos(low), 0., -math.sin(low)), math.radians(-degrees)
    c, s = math.cos(r), math.sin(r)
    def go(v):
        d = sum(p * q for p, q in zip(v, line)) * (1. - c)
        w = line[1] * v[2] - line[2] * v[1], line[2] * v[0] - line[0] * v[2], line[0] * v[1] - line[1] * v[0]
        return tuple(p * c + q * s + l * d for p, q, l in zip(v, w, line))
    f, side, up = (go(v) for v in G.spun(*at[3:]))
    return go(at[:3]) + (math.degrees(math.asin(max(-1., min(1., f[2])))), math.degrees(math.atan2(f[1], f[0])), math.degrees(math.atan2(-side[2], up[2])))
