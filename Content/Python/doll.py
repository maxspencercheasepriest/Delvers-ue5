"""Another player's body: how they walk, where their gun is and where a bullet meets them, out of the little that is sent about them (net.State).
Plain numbers, no Unreal: mates.py puts it in the level, Art/mates_preview.py draws it and Scripts/test_mates.py checks it. It walks by stride.py, as your own does.
Metres for where they are, cm and degrees for bones and guns."""
import math

from gallery import rod
import guns as G
import net
import stride as ST

#      where the middle of a whole gun lying on its side (SM_Find_, Art/weapons_found.py) is from the grip it is held by: along it, to its right, up. Art/mates_preview.py places prints them
LYING = {"Rifle": (29.24, -2.69, -1.07), "Turret": (28.36, -2.27, -2.32), "Shotgun": (6.05, -3.12, .08), "Volley": (12.54, -2.4, -4.3), "Harpoon": (19.44, -6.69, .27), "Revolver": (10.04, -2.21, .01), "Broomhandle": (11.76, -1.76, .52), "Harmonica": (11.68, -9.62, -1.82),
         "Crank": (14.72, -9.7, -.87), "Steam": (27.18, -4.52, .28), "Derringer": (3.19, -1.54, 1.04), "Musket": (36.44, -2.2, .96), "Flintlock": (13.5, -2.73, 2.67), "Triple": (9.74, -2.26, 2.31), "Krag": (34.65, -1.9, 1.51), "Clockwork": (22.95, -2.5, .83)}
#      where they can be hit: from this bone to that one, and how thick, m. As the Delver in the shooting gallery
LIMBS = [("pelvis", "neck", .19), ("thigh_l", "calf_l", .085), ("thigh_r", "calf_r", .085), ("calf_l", "foot_l", .06), ("calf_r", "foot_r", .06)]
HEAD, CROWN = .125, .09                                                # the head, and how far its middle is above the bone at its foot
ROUND = 1.3                                                            # nothing further than this from their middle needs a closer look
KICK = .22                                                             # seconds a shot throws the gun up for
TUCKED = 15.                                                           # cm: a body stands behind its eyes (stride.BACK), so from outside the gun is held that much closer, or its left hand wouldn't reach


def turn(axes):
    """(pitch, yaw, roll) of something whose forward, right and up are these."""
    f, s, u = axes
    return math.degrees(math.asin(max(-1., min(1., f[2])))), math.degrees(math.atan2(f[1], f[0])), math.degrees(math.atan2(-s[2], u[2]))


def ease(v, to, dt, over):
    return max(0., min(1., v + (dt if to else -dt) / over))


class Doll:
    def __init__(self, rest):
        """rest: {bone: (place, turn)} as the model was made."""
        self.legs = ST.Stride(rest)
        self.paces, self.stride, self.aim, self.run, self.kick, self.low = 0, 0., 0., 0., 9., 0.
        self.s = self.pose = self.gun = None                           # the last State; its bones, in the body's own places; where the gun is in the world: (place, (forward, right, up)), or None
        self.bones = {}                                                # the ones a bullet can meet, in the world, m

    def fired(self):
        self.kick = 0.

    def tick(self, dt, s, floor):
        """s: where they are now. floor(x, y, from, to): as stride.py wants it, cm. Returns True when a foot comes down."""
        was, self.s = self.s, s
        on = lambda flag: bool(s.flags & flag)
        speed = 100. * math.hypot(*s.v[:2])
        kind, step = ST.gait(speed), False
        if on(net.FALLING):
            self.stride = 100.
        else:
            self.stride += speed * dt
            if speed > 20. and self.stride > ST.STEP[kind]:
                self.stride, self.paces, step = 0., self.paces + 1, True
        self.aim, self.run = ease(self.aim, on(net.AIM), dt, .24), ease(self.run, on(net.RUN), dt, .25)
        self.kick += dt
        at = tuple(100. * c for c in s.at)
        rise = 100. * (s.at[2] - was.at[2]) / max(dt, .001) if was and math.dist(was.at, s.at) < 1.3 else 0.
        self.legs.tick(dt, at, s.yaw, (100. * s.v[0], 100. * s.v[1], rise), s.eye, self.paces, min(1., self.stride / ST.STEP[kind]), on(net.FALLING), floor)
        view = (at[0], at[1], at[2] + s.eye), G.spun(s.pitch, s.yaw, 0.)
        self.gun, wrists = None, {}
        if not on(net.AWAY):
            g = G.GUNS[G.ORDER[s.gun % len(G.ORDER)]]
            q = G.pose(g, {"aim": self.aim, "run": self.run, "wall": 0.}, None, 0., 0., g["holds"])
            k = math.sin(math.pi * min(1., self.kick / KICK) ** .5) if self.kick < KICK else 0.
            x, y, z, pitch, yaw, roll = q["gun"]
            self.gun = ST.within(view, ST.basis((x - TUCKED - 5. * k, y, z + 2. * k, pitch + 7. * k, yaw, roll)))
            for n, p in q["parts"].items():
                if p is not None and n in ST.WRISTS:
                    wrists[ST.WRISTS[n][0]] = ST.wrist(ST.within(self.gun, ST.basis(p)), n)
        self.pose = self.legs.pose(s.pitch, wrists)
        world = lambda p: tuple(c / 100. for c in self.legs.outside(p))
        self.bones = {n: world(self.pose[n][0]) for n in ("pelvis", "neck", "head") + ST.LEGS[-1][:3] + ST.LEGS[1][:3]}
        p, q = self.bones["neck"], self.bones["head"]
        k = CROWN / max(.01, math.dist(p, q))
        self.crown = tuple(v + (v - u) * k for u, v in zip(p, q))
        return step

    def lying(self):
        """Where the model of the whole gun goes, which was made lying on its side: (place, (pitch, yaw, roll))."""
        at, (f, s, u) = self.gun
        x, y, z = LYING[G.ORDER[self.s.gun % len(G.ORDER)]]
        return tuple(a + b * x + c * y + d * z for a, b, c, d in zip(at, f, s, u)), turn((f, tuple(-c for c in u), s))

    def muzzle(self):
        """The end of the barrel, m, and which way it points."""
        if not self.gun:
            return None
        x, z = G.GUNS[G.ORDER[self.s.gun % len(G.ORDER)]]["muzzle"]
        at, (f, _, u) = self.gun
        return tuple((a + b * x + c * z) / 100. for a, b, c in zip(at, f, u)), f

    def met(self, a, b):
        """Where a bullet going from a to b meets them: (distance, which way it faces there, whether that is the head), or None."""
        m, L = self.bones["pelvis"], math.dist(a, b)
        if L < 1e-9:
            return None
        k = max(0., min(1., sum((q - p) * (c - p) for p, q, c in zip(a, b, m)) / (L * L)))
        if math.dist([p + (q - p) * k for p, q in zip(a, b)], m) > ROUND:
            return None
        got = [(*h, False) for h in (rod(a, b, self.bones[p], self.bones[q], r) for p, q, r in LIMBS) if h]
        h = rod(a, b, self.crown, self.crown, HEAD)
        return min(got + ([(*h, True)] if h else []), key=lambda q: q[0], default=None)
