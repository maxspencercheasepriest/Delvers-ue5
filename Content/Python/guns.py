"""Every gun: what it fires, how it is held, and all of its animations. Plain numbers, no Unreal, shared with the previews and the tests.

Places are (forward, right, up, pitch, yaw, roll) in cm and degrees from the gun's own grip, or from your eye for the gun itself.
A clip is an animation: {"time": seconds, "gun": keys that move the whole gun, "parts": {part: keys}, "cues": [(time, sound or event)], "show": {part: (from, to)}}.
Keys are [(time, value)], eased from each to the next. What a value means depends on how the part moves:
  turn   degrees about a pin (nose up is +)        slide  (forward, up) in cm        spin   degrees about a line running along the gun
  free   a whole place, for hands, rounds and cases"""
import math

import hud_layout as HL
from hud_layout import W, lowered, mix, smooth

Z6 = (0.,) * 6


def ease(keys, t):
    first = keys[0][1]
    if not isinstance(first, tuple):
        return HL.track([(a, (v,)) for a, v in keys], t)[0]
    return HL.track(keys, t)


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


class Part:
    def __init__(self, how="fixed", pin=(0., 0.), rest=None, mesh=None, base=0., on=None, hidden=False):
        self.how, self.pin, self.mesh, self.base, self.on, self.hidden = how, pin, mesh, base, on, hidden
        self.rest = rest if rest is not None else {"turn": 0., "spin": 0., "slide": (0., 0.)}.get(how, Z6)

    def place(self, v):
        px, pz = self.pin
        if self.how == "turn":
            return HL.about(px, pz, v)
        if self.how == "slide":
            return (v[0], 0., v[1], 0., 0., 0.)
        if self.how == "spin":
            a = math.radians(v + self.base)
            return (0., -math.sin(a) * pz, pz * (1 - math.cos(a)), 0., 0., v + self.base)
        return v


def carried(outer, inner):
    """inner's place when outer (a thing it rides on) has moved. Both only tip nose up or down, or the inner one only slides and rolls."""
    x, y, z, p, yaw, r = outer
    c, s = math.cos(math.radians(p)), math.sin(math.radians(p))
    return (x + inner[0] * c - inner[2] * s, y + inner[1], z + inner[0] * s + inner[2] * c, p + inner[3], yaw + inner[4], r + inner[5])


def aimed(back, eye_z, tip):
    """The gun's place when its sights are lined up: eye `back` cm behind the grip and `eye_z` above it, looking at the front sight."""
    a = math.atan2(eye_z - tip[1], tip[0] + back)
    c, s = math.cos(a), math.sin(a)
    return (back * c + eye_z * s, 0., back * s - eye_z * c, math.degrees(a), 0., 0.)


def spun(p, y, r):
    """Which way forward, right and up point after a turn."""
    p, y, r = (math.radians(v) for v in (p, y, r))
    cp, sp, cy, sy, cr, sr = math.cos(p), math.sin(p), math.cos(y), math.sin(y), math.cos(r), math.sin(r)
    return ((cp * cy, cp * sy, sp), (sr * sp * cy - cr * sy, sr * sp * sy + cr * cy, -sr * cp), (-(cr * sp * cy + sr * sy), cy * sr - cr * sp * sy, cr * cp))


def palm(x, y, z, p=0., yaw=0., r=0.):
    """Puts the left hand so that whatever it is holding is at x, y, z. (It was modelled round a rifle's fore-end, 23 cm ahead of the grip.)"""
    f, s, u = spun(p, yaw, r)
    return tuple(c - 23.1 * a - 2.7 * b for c, a, b in zip((x, y, z), f, u)) + (p, yaw, r)


# ---- stances shared by the long guns and by the pistols. These are for aiming dead ahead; pose() swings them down to where you really aim
LONG = dict(hip=(36., 12.5, -10.5, 1.5, -3., 0.), run=(32., 9., -17., 2., -52., -14.), wall=(18., 13., -26., 44., -6., 0.), off=(24., 20., -48., -38., -20., -10.))
SHORT = dict(hip=(35., 11., -9., 2., -2., 0.), run=(36., 14., -20., 34., -18., -8.), wall=(30., 14., -20., 48., -6., 0.), off=(30., 16., -44., -46., -8., 0.))
LEFT = (0.,) * 6                                                        # the left hand's own place under a long gun's fore-end


def gun(name, **k):
    k.setdefault("spread", dict(aim=.05, hip=1.1, walk=.9, air=3.))
    k.setdefault("pellets", 1)
    k.setdefault("auto", False)
    k.setdefault("kick", (7., .6, 7.))                                    # back cm, up cm, nose up degrees
    k.setdefault("climb", 1.2)                                            # degrees your view jumps
    k.setdefault("smoke", 1.)
    k.setdefault("calm", 0.)                                              # how much slower than usual it swings about
    k["name"] = name
    k["stance"] = dict(k["stance"], hip=trued(k["stance"]["hip"], k["muzzle"][1]))
    return k


def trued(hip, bore):
    """Tips a gun held at the hip so that the line of its barrel runs through the crosshair. bore = how far the barrel is above the grip."""
    x, y, z, _, yaw, roll = hip
    away = y / math.tan(math.radians(-yaw))                               # how far past the grip the line crosses the middle of your view
    p = 0.
    for _ in range(20):
        p = math.atan2(-(z + bore * math.cos(p)), away + bore * math.sin(p))
    return (x, y, z, math.degrees(p), yaw, roll)


GUNS = {}

# ================================================================ B.R.Co Mk II: one round at a time, lever under the wrist
_SEAT = (W(772, 0)[0] - 5.5, W(0, 118)[1] + .2)
GUNS["Rifle"] = gun("Rifle", label="B.R.Co Mk II", calibre=".577 MARTINI", holds=1, carry=24, shot="Shot", stance=LONG, sight=aimed(21., 9.15, (W(2091, 0)[0], 9.15)), fov=52., muzzle=(W(2145, 0)[0], W(0, 151)[1]), damage=130, reach=130.,
    ballistics=dict(speed=410., drag=.00144, zero=50., keep=60.),
    parts={"Rifle_Body": Part(), "Rifle_Vial": Part(), "Rifle_Cloth": Part(), "Rifle_Trigger": Part("turn", W(692, 236)), "Rifle_Lever": Part("turn", W(660, 243)), "Rifle_Block": Part("turn", W(676, 140)),
           "Round_577": Part("free", hidden=True), "Case_577": Part("free", hidden=True), "Hand_L": Part("free", rest=LEFT), "Hand_R": Part("free")}, trigger=("Rifle_Trigger", 8.),
    clips={"fire": {"time": .35, "parts": {}, "cues": []},
        "load": {"slow": 1.5, "time": 2.3, "gives": 1, "gun": [(0., Z6), (.25, (1., -3.5, -.5, 8.5, -11., -20.)), (.46, (1., -3.5, -1.6, 12., -11., -20.)), (.9, (1., -3.5, -.5, 8.5, -11., -22.)), (1.42, (.2, -3.5, -.2, 7., -11., -20.)), (1.70, (1., -3.5, .8, 9.5, -11., -18.)), (1.95, (1., -3.5, -.5, 8.5, -11., -20.)), (2.3, Z6)],
            "parts": {"Rifle_Lever": [(.20, 0.), (.48, 38.), (1.62, 38.), (1.90, 0.)], "Rifle_Block": [(.24, 0.), (.48, -13.), (1.62, -13.), (1.86, 0.)],
                "Round_577": [(.95, (_SEAT[0] - 9., 8., _SEAT[1] - 9., -40., 0., 0.)), (1.25, (_SEAT[0] - 1.5, 0., _SEAT[1] + 1.2, -84., 0., 0.)), (1.45, (_SEAT[0] + 5.6, 0., _SEAT[1] - 2.0, -88., 0., 0.))],
                "Case_577": [(.44, (_SEAT[0], 0., _SEAT[1] - .8, -84., 0., 0.)), (.62, (_SEAT[0] - 9., 7., _SEAT[1] + 6., -150., 30., 0.)), (.85, (_SEAT[0] - 17., 16., _SEAT[1] - 22., -330., 60., 0.))],
                "Hand_R": HL.HAND}, "show": {"Round_577": (.95, 1.62), "Case_577": (.44, .85)}, "cues": [(.22, "Lever_Open"), (.62, "Case_Drop"), (1.30, "Round_In"), (1.30, "gives"), (1.70, "Lever_Shut")]}})

# ================================================================ broomhandle: ten shots, as fast as you can pull
_b = .0407
_B = lambda x, y: ((x - 172) * _b, (300 - y) * _b)
_BP = dict(rest=(0.8, 0., .4, 2., 0., 0.))
_HAMMER, _BOLT = 48., (-66 * _b, 0.)
GUNS["Broomhandle"] = gun("Broomhandle", label="Broomhandle", calibre=".30 QUICKFIRER", holds=10, carry=60, shot="Shot_Crack", stance=SHORT, sight=aimed(44., 8.75, (_B(828, 95)[0], 8.45)), fov=62., muzzle=(_B(842, 0)[0], _B(0, 132)[1]), damage=34, reach=60.,
    ballistics=dict(speed=430., drag=.0032, zero=25., keep=70.), spread=dict(aim=.35, hip=1.7, walk=.8, air=3.), kick=(3.2, .8, 9.), climb=.8, smoke=.35,
    parts={"Broomhandle_Body": Part(), "Broomhandle_Upper": Part("slide"), "Broomhandle_Bolt": Part("slide"), "Broomhandle_Hammer": Part("turn", _B(180, 178), rest=_HAMMER), "Broomhandle_Trigger": Part("turn", _B(290, 232)), "Broomhandle_Magazine": Part("free"),
           "Case_763": Part("free", hidden=True), "Hand_Pistol": Part("free", **_BP), "Hand_L": Part("free", hidden=True)}, trigger=("Broomhandle_Trigger", -14.), empty={"Broomhandle_Bolt": _BOLT, "Broomhandle_Hammer": 56.},
    clips={"fire": {"time": .16, "parts": {"Broomhandle_Bolt": [(0., (0., 0.)), (.035, _BOLT), (.055, _BOLT), (.11, (0., 0.))], "Broomhandle_Upper": [(0., (0., 0.)), (.02, (-.33, 0.)), (.08, (0., 0.))], "Broomhandle_Hammer": [(0., 0.), (.03, 56.), (.12, _HAMMER)],
                "Case_763": [(.03, (_B(430, 0)[0], 0., 7.4, 10., 0., 0.)), (.10, (8., 6., 14., 140., 40., 0.)), (.30, (2., 22., 2., 420., 90., 0.)), (.42, (-4., 30., -22., 600., 90., 0.))]}, "show": {"Case_763": (.03, .42)}, "cues": [(.40, "Case_Small")]},
        "load": {"slow": 1.8, "time": 2.0, "gives": 10, "gun": [(0., Z6), (.22, (1., -7., 10., 20., -22., -8.)), (.50, (1., -7., 8.6, 17., -22., -8.)), (1.18, (1., -7., 9.6, 19., -22., -8.)), (1.28, (1., -7., 11.4, 22., -22., -8.)), (1.50, (1., -5., 6., 12., -10., 10.)), (1.60, (0., -5., 6.6, 15., -10., 10.)), (2.0, Z6)],
            "parts": {"Broomhandle_Magazine": [(.24, Z6), (.40, (-.6, 0., -8., 0., 0., 0.)), (.62, (-10., -6., -30., -20., 0., 0.)), (.63, (-14., -10., -34., 0., 0., 0.)), (1.02, (-.6, 0., -8., 0., 0., 0.)), (1.18, (0., 0., -.8, 0., 0., 0.)), (1.24, Z6)],
                "Hand_L": [(0., palm(0., -14., -34., 40.)), (.24, palm(10.5, 0., -5.5, 58.)), (.40, palm(9.9, 0., -13.5, 58.)), (.62, palm(.5, -6., -35., 40.)), (1.02, palm(9.9, 0., -13.5, 58.)), (1.18, palm(10.5, 0., -6.3, 58.)), (1.24, palm(10.5, 0., -5.5, 58.)), (1.34, palm(6., -9., 0., 30.)), (1.50, palm(3.4, -1.2, 7., 12., 14., 20.)), (1.60, palm(.4, -1.2, 7.2, 14., 14., 20.)), (1.95, palm(-6., -22., -34., 20.))],
                "Broomhandle_Bolt": [(1.58, _BOLT), (1.64, (0., 0.))], "Broomhandle_Hammer": [(0., 56.), (1.60, 56.), (1.66, _HAMMER)]}, "show": {"Hand_L": (0., 1.95)}, "cues": [(.26, "Mag_Out"), (1.18, "Mag_In"), (1.18, "gives"), (1.60, "Bolt")]}})

# ================================================================ crank revolver: six shots a cylinder, eight cylinders on the wheel
_CZ = -2.5
_COCK = 35.


def _wheel(n):
    return Part("spin", (0., _CZ), base=45. * n, mesh="Crank_Cylinder", on="Crank_Wheel")


GUNS["Crank"] = gun("Crank", label="Crank revolver", calibre=".44, 8 x 6", holds=6, carry=42, shot="Shot_Heavy", stance=SHORT, sight=aimed(40., 10.25, (33.6, 10.18)), fov=62., muzzle=(35.8, 5.1), damage=55, reach=70., wheel=True,
    ballistics=dict(speed=290., drag=.0020, zero=25., keep=60.), spread=dict(aim=.22, hip=1.5, walk=.8, air=3.), kick=(4., 1.2, 14.), climb=1.6, smoke=.8, cock=.42,
    parts=dict([("Crank_Body", Part()), ("Crank_Wheel", Part("spin", (0., _CZ))), ("Crank_Arm", Part("spin", (0., _CZ))), ("Crank_Hammer", Part("turn", (2.0, 6.2), rest=_COCK)), ("Crank_Trigger", Part("turn", (1.2, 2.4)))] + [("Crank_Cylinder_%d" % n, _wheel(n)) for n in range(8)]
        + [("Hand_Pistol", Part("free", rest=(-4.2, 0., -.6, 6., 0., 0.))), ("Hand_L", Part("free", hidden=True))]), trigger=("Crank_Trigger", -12.),
    clips={"fire": {"time": .42, "gun": [(0., Z6), (.16, Z6), (.27, (-1., .4, -1., 5., -1., 3.)), (.42, Z6)], "parts": {"Crank_Hammer": [(0., 0.), (.16, 0.), (.30, _COCK)], "Hand_Pistol": [(.12, (-4.2, 0., -.6, 6., 0., 0.)), (.20, (-4.0, 0., .2, 3., 0., 0.)), (.30, (-4.4, 0., -.5, 9., 0., 0.)), (.40, (-4.2, 0., -.6, 6., 0., 0.))]}, "turns": (.18, .30), "cues": [(.26, "Cock")]},
        "load": {"slow": 1.8, "time": 1.55, "gives": 6, "gun": [(0., Z6), (.26, (0., -7., 9., 16., -14., -6.)), (.52, (0., -7., 8.4, 14., -14., -3.)), (.66, (0., -7., 9.2, 17., -14., -8.)), (.80, (0., -7., 8.6, 15., -14., -9.)), (.98, (0., -7., 9.4, 18., -14., -4.)), (1.15, (0., -6., 7., 14., -10., -4.)), (1.55, Z6)],
            "parts": {"Crank_Arm": [(.36, 0.), (.52, 90.), (.66, 180.), (.80, 270.), (.96, 360.)], "Crank_Wheel": [(.52, 0.), (.96, 45.)], "Crank_Hammer": [(0., 0.), (.96, 0.), (1.10, _COCK)],
                "Hand_L": [(0., palm(20., -20., -30.)), (.36, palm(26., 0., 4.6, 0., 0., 10.)), (.52, palm(26., 6.9, -2.5, 0., 0., 30.)), (.66, palm(26., 0., -9.2, 0., 0., 10.)), (.80, palm(26., -6.9, -2.5, 0., 0., -10.)), (.96, palm(26., 0., 4.6, 0., 0., 10.)), (1.35, palm(10., -24., -36.))]}, "show": {"Hand_L": (0., 1.35)},
            "cues": [(.36, "Crank"), (.90, "Clunk"), (.90, "gives"), (1.04, "Cock")]}})

# ================================================================ volley gun: seven barrels at once
_v = .083
_V = lambda x, y: ((x + 120) * _v, -y * _v)
_VR = (-3.6, 0., -3.7, 12., 0., 0.)
_VL = (9., 0., -3.6, 0., 0., 0.)
_EACH, _FIRST = 1.3, 1.3                                                # seconds for one barrel, and when the first one starts


def _volley_load():
    """Seven barrels, one after another: a ball in at the muzzle, then rammed home twice. The rod goes to a different barrel each time."""
    gun, rod, right = [(0., Z6), (.45, (14., -10., -22., 50., 0., 10.))], [(.55, Z6), (.95, (46., 0., 0., 0., 0., 0.)), (1.30, (52., 0., 2.8, 0., 0., 0.))], [(.20, _VR), (.55, (38., 1., -5., 10., 0., 0.)), (.95, (68., 1., -4., 10., 0., 0.)), (1.30, (72., 1., -1.5, 10., 0., 0.))]
    cues, up, down = [(.60, "Rod")], (14., -10., -21., 52., 0., 8.), (14., -10., -23., 50., 0., 10.)
    gun.append((_FIRST, up))
    for i in range(7):
        t = _FIRST + _EACH * i
        a = math.radians(60. * i)
        x, z = (1.5 * math.cos(a), 2.8 + 1.5 * math.sin(a)) if i else (0., 2.8)
        out = (52., 0., 2.8, 0., 0., 0.)
        gun += [(t + .55, up), (t + .72, down), (t + .90, up), (t + 1.06, down), (t + _EACH, up)]
        rod += [(t + .40, (52., x, z, 0., 0., 0.)), (t + .72, (9., x, z, 0., 0., 0.)), (t + .90, (36., x, z, 0., 0., 0.)), (t + 1.06, (5., x, z, 0., 0., 0.)), (t + _EACH, out)]
        right += [(t + .16, (58., 9., -14., 0., 0., 0.)), (t + .34, (70., x + 1., z - 4.3, 10., 0., 0.)), (t + .72, (54., x + 1., z - 4.3, 10., 0., 0.)), (t + .90, (70., x + 1., z - 4.3, 10., 0., 0.)), (t + 1.06, (52., x + 1., z - 4.3, 10., 0., 0.)), (t + _EACH, (72., 1., -1.5, 10., 0., 0.))]
        cues += [(t + .30, "Round_In"), (t + .72, "Ram"), (t + 1.06, "Ram"), (t + 1.06, "one")]
    e = _FIRST + _EACH * 7                                              # rod away, pan shut, cock back
    return {"time": e + 2.0, "each": (_FIRST, _EACH, e), "gun": gun + [(e + .35, up), (e + .8, (2., -4., 0., 6., -10., -16.)), (e + 1.55, (2., -4., .6, 7., -10., -14.)), (e + 2.0, Z6)],
            "parts": {"Volley_Ramrod": rod + [(e + .20, (48., 0., 0., 0., 0., 0.)), (e + .40, Z6)],
                      "Hand_R": right + [(e + .40, (38., 1., -5., 10., 0., 0.)), (e + .75, (0., 1., 3., 0., 0., 0.)), (e + .92, (0., 1.6, 3.2, 0., 0., 0.)), (e + 1.10, (-3., 1.6, 1.6, 16., 0., 0.)), (e + 1.40, _VR)],
                      "Volley_Frizzen": [(0., -62.), (e + .78, -62.), (e + .90, 0.)], "Volley_Cock": [(0., -24.), (e + .94, -24.), (e + 1.14, 34.)]},
            "cues": cues + [(e + .22, "Rod"), (e + .85, "Clunk"), (e + 1.10, "Cock")]}


GUNS["Volley"] = gun("Volley", label="Volley gun", calibre="7 BARRELS", holds=7, carry=84, shot="Shot_Volley", stance=dict(LONG, hip=(35., 13., -7.5, 1.5, -3., 0.)), sight=aimed(26., 3.9, (_V(602, 0)[0], 3.2)), fov=62., muzzle=(_V(612, 0)[0], 0.), damage=55, reach=26.,
    ballistics=dict(speed=250., drag=.0060, zero=15., keep=55.), spread=dict(aim=2.4, hip=3.2, walk=.8, air=3.), kick=(13., 2.2, 19.), climb=5.5, smoke=2.2,
    parts={"Volley_Body": Part(), "Volley_Cock": Part("turn", _V(-68, -2), rest=34.), "Volley_Frizzen": Part("turn", _V(30, -16)), "Volley_Trigger": Part("turn", _V(-92, 40)), "Volley_Ramrod": Part("free"), "Hand_L": Part("free", rest=_VL), "Hand_R": Part("free", rest=_VR)}, trigger=("Volley_Trigger", -12.),
    empty={"Volley_Cock": -24., "Volley_Frizzen": -62.},
    clips={"fire": {"time": .55, "gun": [(0., Z6), (.12, (-2., 0., 1., 4., 0., 0.)), (.30, (0., 0., -1.6, -3., 0., 0.)), (.55, Z6)], "parts": {"Volley_Cock": [(0., 34.), (.03, -24.)], "Volley_Frizzen": [(.01, 0.), (.05, -62.)]}, "cues": []},
        "load": _volley_load()}, together=True)

# ================================================================ coach gun: two barrels, one trigger pull each
_HINGE = (12.4, 3.0)
_SH = lambda s, x=11.3: (x, s * 1.15, 5.2, -90., 0., 0.)
GUNS["Shotgun"] = gun("Shotgun", label="Coach gun", calibre="12 BORE", holds=2, carry=20, shot="Shot_Shotgun", stance=LONG, sight=aimed(24., 7.55, (46.2, 7.25)), fov=62., muzzle=(47.4, 5.2), damage=16, pellets=9, reach=22.,
    ballistics=dict(speed=370., drag=.0120, zero=20., keep=70.), spread=dict(aim=1.7, hip=2.5, walk=.6, air=2.), kick=(9., 1.4, 13.), climb=3.2, smoke=1.2, wait=.28,
    parts={"Shotgun_Body": Part(), "Shotgun_Barrels": Part("turn", _HINGE), "Shotgun_Hammer_L": Part("turn", (5.4, 3.8), rest=34.), "Shotgun_Hammer_R": Part("turn", (5.4, 3.8), rest=34.), "Shotgun_Trigger": Part("turn", (5.4, 1.8)),
           "Round_12_0": Part("free", mesh="Round_12", on="Shotgun_Barrels", hidden=True), "Round_12_1": Part("free", mesh="Round_12", on="Shotgun_Barrels", hidden=True), "Case_12_0": Part("free", mesh="Case_12", hidden=True), "Case_12_1": Part("free", mesh="Case_12", hidden=True),
           "Hand_L": Part("free", rest=LEFT), "Hand_R": Part("free")}, trigger=("Shotgun_Trigger", -10.), cocks=["Shotgun_Hammer_R", "Shotgun_Hammer_L"],
    clips={"fire": {"time": .28, "gun": [(0., Z6), (.10, Z6), (.18, (0., 0., -1.2, -2., 0., 0.)), (.28, Z6)], "parts": {}, "cues": []},
        "load": {"slow": 1.55, "time": 2.45, "gives": 2, "gun": [(0., Z6), (.22, (0., -4., 1., 14., -12., -16.)), (.42, (0., -4., -1., 22., -12., -14.)), (.62, (0., -4., 1.4, 26., -12., -14.)), (1.45, (0., -4., 0., 24., -12., -14.)), (1.62, (0., -4., -2.4, 16., -12., -12.)), (1.78, (0., -4., 1.8, 12., -12., -12.)), (2.05, (0., -3., 0., 8., -8., -8.)), (2.45, Z6)],
            "parts": {"Shotgun_Barrels": [(.20, 0.), (.44, -34.), (.50, -31.), (1.58, -31.), (1.76, 0.)], "Hand_L": [(.20, LEFT), (.44, HL.about(12.4, 3.0, -31.)), (1.58, HL.about(12.4, 3.0, -31.)), (1.76, LEFT)],
                "Case_12_0": [(.44, (11.0, 1.15, 6.0, -120., 0., 0.)), (.62, (0., 6., 20., -260., 30., 0.)), (.95, (-16., 14., -24., -520., 60., 0.))], "Case_12_1": [(.46, (11.0, -1.15, 6.0, -120., 0., 0.)), (.64, (0., -1., 22., -240., -20., 0.)), (.98, (-14., -4., -24., -480., -50., 0.))],
                "Round_12_0": [(.90, (-6., 6., -2., -60., 0., 0.)), (1.20, (5.0, 1.15, 5.2, -90., 0., 0.)), (1.36, _SH(1))], "Round_12_1": [(.90, (-6., 3.6, -2., -60., 0., 0.)), (1.20, (5.0, -1.15, 5.2, -90., 0., 0.)), (1.36, _SH(-1))],
                "Hand_R": [(.14, Z6), (.22, (4., 0., 3., 0., 0., 0.)), (.36, (-4., 4., -8., 0., 0., 0.)), (.72, (-18., 10., -26., 10., 0., 0.)), (.92, (-13., 7., -9., 0., 0., 0.)), (1.20, (-4., 3., 5.5, -14., 0., 0.)), (1.36, (.5, 3., 6.2, -18., 0., 0.)), (1.55, (-6., 3., 2., 0., 0., 0.)), (1.80, Z6), (1.92, (0., 0., 1.6, -4., 0., 0.)), (2.04, (-1.5, 0., .6, 6., 0., 0.)), (2.16, Z6)],
                "Shotgun_Hammer_L": [(1.90, 0.), (2.04, 34.)], "Shotgun_Hammer_R": [(1.90, 0.), (2.04, 34.)]},
            "show": {"Case_12_0": (.44, .95), "Case_12_1": (.46, .98), "Round_12_0": (.90, 1.76), "Round_12_1": (.90, 1.76)}, "cues": [(.22, "Break"), (.95, "Case_Drop"), (1.28, "Shells"), (1.30, "gives"), (1.70, "Snap"), (1.98, "Cock")]}})

# ================================================================ break-open revolver: six, quick to empty and quick to fill
_RH = (8.8, 2.6)
GUNS["Revolver"] = gun("Revolver", label="Constable's revolver", calibre=".455", holds=6, carry=48, shot="Shot_Pistol", stance=SHORT, sight=aimed(42., 8.75, (22.6, 8.5)), fov=62., muzzle=(23.9, 6.25), damage=30, reach=50.,
    ballistics=dict(speed=230., drag=.0016, zero=20., keep=55.), spread=dict(aim=.30, hip=1.4, walk=.7, air=3.), kick=(3.6, 1., 13.), climb=1.2, smoke=.7, wait=.20,
    parts={"Revolver_Body": Part(), "Revolver_Barrel": Part("turn", _RH), "Revolver_Cylinder": Part("spin", (0., 5.0), on="Revolver_Barrel"), "Revolver_Shells": Part("free", on="Revolver_Barrel"), "Revolver_Hammer": Part("turn", (0., 5.2)), "Revolver_Trigger": Part("turn", (4.0, 2.0)),
           "Hand_Pistol": Part("free", rest=(-.4, 0., .2, 0., 0., 0.)), "Hand_L": Part("free", hidden=True)}, trigger=("Revolver_Trigger", -20.),
    clips={"fire": {"time": .20, "parts": {"Revolver_Hammer": [(0., 0.), (.10, 0.), (.16, 0.)]}, "turns": (.05, .16), "cues": []},
        "load": {"slow": 1.1, "time": 2.2, "gives": 6, "gun": [(0., Z6), (.20, (2., -7., 6., 20., -8., -14.)), (.38, (2., -7., 4., 26., -8., -14.)), (.54, (2., -7., 8., 40., -8., -10.)), (.80, (2., -7., 5., 20., -8., -16.)), (1.30, (2., -7., 5.4, 18., -8., -16.)), (1.42, (2., -7., 4.4, 16., -8., -16.)), (1.62, (1., -6., 7., 12., -4., 6.)), (2.2, Z6)],
            "parts": {"Revolver_Barrel": [(.18, 0.), (.38, -64.), (.46, -58.), (1.46, -58.), (1.62, 0.)],
                "Revolver_Shells": [(.36, Z6), (.46, (-1.8, 0., 0., 0., 0., 0.)), (.60, (-9., 1.5, 5., 40., 0., 60.)), (.86, (-22., 5., -26., 130., 0., 160.)), (.88, (4., -9., -29., 0., 0., 60.)), (1.18, (-6., 0., 0., 0., 0., 30.)), (1.34, Z6)],
                "Hand_L": [(0., palm(10., -18., -34.)), (.18, palm(18., -.5, 7.2, 0., 0., 16.)), (.38, palm(15., -1., -3.5, -50., 0., 16.)), (.60, palm(4., -12., -14., -20.)), (.86, palm(-18., -9., -11., -10., 0., 30.)), (1.18, palm(3.6, -.6, 13.6, -46., 0., 30.)), (1.34, palm(7., -.6, 8.9, -46., 0., 30.)), (1.46, palm(15., -1., -3.5, -50., 0., 16.)), (1.62, palm(18., -.5, 6.6, 0., 0., 16.)), (2.0, palm(4., -22., -36.))]}, "show": {"Hand_L": (0., 2.0)},
            "cues": [(.20, "Break"), (.70, "Shells"), (1.32, "Shells"), (1.32, "gives"), (1.60, "Snap")]}})

# ================================================================ harpoon gun: slow, silent enough, and it stays where it lands
GUNS["Harpoon"] = gun("Harpoon", label="Pressure harpoon", calibre="BARBED", holds=1, carry=7, shot="Shot_Harpoon", stance=LONG, sight=aimed(21., 9.35, (52.2, 9.25)), fov=58., muzzle=(66., 5.0), damage=170, reach=40., spear=True, quiet=True,
    ballistics=dict(speed=78., drag=.0010, zero=18., keep=20.), spread=dict(aim=.12, hip=1.0, walk=.8, air=2.), kick=(5., .5, 4.), climb=.8, smoke=.5,
    parts={"Harpoon_Body": Part(), "Harpoon_Spear": Part("free"), "Harpoon_Pump": Part("slide"), "Harpoon_Trigger": Part("turn", (5.2, 1.8)), "Hand_L": Part("free", rest=LEFT), "Hand_R": Part("free")}, trigger=("Harpoon_Trigger", -9.), gone=["Harpoon_Spear"],
    clips={"fire": {"time": .5, "gun": [(0., Z6), (.18, (0., 0., -1., -2., 0., 0.)), (.5, Z6)], "parts": {}, "cues": [(.12, "Hiss")]},
        "load": {"slow": 1.35, "time": 3.4, "gives": 1, "gun": [(0., Z6), (.40, (-6., -7., -7., 20., 16., 4.)), (1.35, (-6., -7., -7., 18., 16., 4.)), (1.55, (-9., -7., -7., 17., 16., 4.)), (1.80, (-4., -5., -3., 12., 6., 0.)), (2.10, (-6., -5., -2.6, 12., 4., 0.)), (2.35, (-4., -5., -3., 12., 4., 0.)), (2.60, (-6., -5., -2.6, 12., 4., 0.)), (2.90, (-3., -4., -2., 9., 2., 0.)), (3.4, Z6)],
            "parts": {"Harpoon_Spear": [(.55, (52., -14., -26., 30., 0., 0.)), (1.00, (50., 0., 0., 0., 0., 0.)), (1.50, Z6)], "Hand_L": [(.25, LEFT), (.55, (38., -14., -24., 20., 0., 0.)), (1.00, (56., 0., 1., 0., 0., 0.)), (1.50, (26., 0., 1., 0., 0., 0.)), (1.78, (13., 0., -1.6, 0., 0., 0.)), (2.05, (2., 0., -1.6, 0., 0., 0.)), (2.30, (13., 0., -1.6, 0., 0., 0.)), (2.56, (2., 0., -1.6, 0., 0., 0.)), (2.80, (13., 0., -1.6, 0., 0., 0.)), (3.05, LEFT)],
                "Harpoon_Pump": [(1.80, (0., 0.)), (2.05, (-10.5, 0.)), (2.30, (0., 0.)), (2.56, (-10.5, 0.)), (2.80, (0., 0.))]}, "show": {"Harpoon_Spear": (.55, 99.)},
            "cues": [(1.02, "Rod"), (1.46, "Clunk"), (1.50, "gives"), (1.84, "Pump"), (2.34, "Pump"), (2.82, "Hiss_Small")]}})

# ================================================================ turret rifle: nine charges in a drum on edge
_t = .0575
_T = lambda x, y: ((1614 - x) * _t, (335 - y) * _t)
_TL = (4., 0., 1.0, 0., 0., 0.)
_TC = 38.
GUNS["Turret"] = gun("Turret", label="Turret rifle", calibre=".44, DRUM", holds=9, carry=27, shot="Shot_Rifle2", stance=LONG, sight=aimed(20., 10.75, (_T(112, 0)[0], _T(0, 150)[1])), fov=54., muzzle=(_T(42, 0)[0], _T(0, 255)[1]), damage=75, reach=95.,
    ballistics=dict(speed=340., drag=.0018, zero=40., keep=60.), spread=dict(aim=.10, hip=1.3, walk=.9, air=3.), kick=(5.5, .7, 7.), climb=1.4, smoke=.9,
    parts={"Turret_Body": Part(), "Turret_Drum": Part("turn", _T(1393, 250)), "Turret_Lever": Part("turn", _T(1462, 292)), "Turret_Ram": Part("turn", _T(1246, 208)), "Turret_Cock": Part("turn", _T(1500, 226), rest=_TC), "Turret_Trigger": Part("turn", _T(1500, 298)),
           "Hand_L": Part("free", rest=_TL), "Hand_R": Part("free", rest=(0., 0., .4, 6., 0., 0.))}, trigger=("Turret_Trigger", -9.), drum=("Turret_Drum", 40.),
    clips={"fire": {"time": .85, "gun": [(0., Z6), (.20, Z6), (.38, (0., -.6, -1.2, 5., -2., -7.)), (.60, (0., -.6, .2, 6., -2., -6.)), (.85, Z6)], "parts": {"Turret_Lever": [(.18, 0.), (.40, 46.), (.46, 46.), (.68, 0.)], "Turret_Cock": [(0., 0.), (.26, 0.), (.40, _TC)],
                "Hand_R": [(.14, (0., 0., .4, 6., 0., 0.)), (.40, (3.6, .4, -8.6, 26., 0., 0.)), (.46, (3.6, .4, -8.6, 26., 0., 0.)), (.68, (0., 0., .4, 6., 0., 0.)), (.80, (0., 0., .4, 6., 0., 0.))]}, "turns": (.24, .44), "cues": [(.20, "Lever_Open"), (.62, "Lever_Shut")]},
        "load": {"slow": 2.2, "time": 3.6, "gives": 9, "gun": [(0., Z6), (.35, (3., -6., -3., 10., -16., -26.)), (.95, (3., -6., -2.4, 11., -16., -26.)), (1.20, (3., -6., -3.4, 9., -16., -26.)), (1.55, (3., -6., -2.4, 11., -16., -26.)), (1.80, (3., -6., -3.4, 9., -16., -26.)), (2.15, (3., -6., -2.4, 11., -16., -26.)), (2.40, (3., -6., -3.4, 9., -16., -26.)), (2.80, (2., -4., -1., 8., -8., -14.)), (3.0, (2., -4., -2., 12., -8., -14.)), (3.6, Z6)],
            "parts": {"Turret_Ram": [(.42, 0.), (.70, 112.), (1.08, 112.), (1.22, 80.), (1.34, 112.), (1.66, 112.), (1.80, 80.), (1.94, 112.), (2.26, 112.), (2.40, 80.), (2.50, 112.), (2.76, 0.)], "Turret_Drum": [(1.30, 0.), (1.50, 120.), (1.90, 120.), (2.10, 240.), (2.50, 240.), (2.70, 360.)],
                "Hand_L": [(.12, _TL), (.42, palm(34., 0., 8.6)), (.70, palm(15.5, 0., 19., 64.)), (.88, palm(10., -14., -6., 10.)), (1.08, palm(15.5, 0., 19., 64.)), (1.22, palm(23.4, 0., 20.5, 40.)), (1.34, palm(15.5, 0., 19., 64.)), (1.48, palm(10., -14., -6., 10.)), (1.66, palm(15.5, 0., 19., 64.)), (1.80, palm(23.4, 0., 20.5, 40.)), (1.94, palm(15.5, 0., 19., 64.)), (2.08, palm(10., -14., -6., 10.)), (2.26, palm(15.5, 0., 19., 64.)), (2.40, palm(23.4, 0., 20.5, 40.)), (2.50, palm(15.5, 0., 19., 64.)), (2.76, palm(34., 0., 8.6)), (3.0, _TL)],
                "Turret_Lever": [(2.80, 0.), (2.98, 46.), (3.18, 0.)], "Turret_Cock": [(0., 0.), (2.84, 0.), (2.98, _TC)], "Hand_R": [(2.74, (0., 0., .4, 6., 0., 0.)), (2.98, (3.6, .4, -8.6, 26., 0., 0.)), (3.18, (0., 0., .4, 6., 0., 0.))]},
            "cues": [(.42, "Clunk"), (1.18, "Ram"), (1.78, "Ram"), (2.38, "Ram"), (2.40, "gives"), (2.70, "Clunk"), (2.82, "Lever_Open"), (3.12, "Lever_Shut")]}})

# ================================================================ harmonica pistol: nine in a block that slides through the frame
_h = .023
_H = lambda x, y: ((1370 - x) * _h, (450 - y) * _h)
_step = lambda n: (0., 1.06 * n, 0., 0., 0., 0.)                       # the block moves across, left to right, a chamber at a time
_end = lambda n: palm(9.4, 1.06 * n - 6.2, 3.0, 0., 62., 0.)           # the left hand on its left end
_HP = dict(rest=(1.4, 0., -1.2, 13., 0., 0.))
_hs = aimed(40., 5.98, (_H(108, 0)[0], 5.90))
GUNS["Harmonica"] = gun("Harmonica", label="Harmonica pistol", calibre=".36, BLOCK", holds=9, carry=36, shot="Shot_Crack", stance=dict(SHORT, hip=(35., 11.5, -7., 2., -2., 0.)), sight=_hs, fov=62., muzzle=(_H(40, 0)[0], _H(0, 319)[1]), damage=26, reach=55., block="Harmonica_Block",
    ballistics=dict(speed=240., drag=.0022, zero=25., keep=60.), spread=dict(aim=.30, hip=1.5, walk=.8, air=3.), kick=(3.6, .9, 11.), climb=1.1, smoke=.8,
    parts={"Harmonica_Body": Part(), "Harmonica_Block": Part("free"), "Harmonica_Latch": Part("turn", _H(820, 228)), "Harmonica_Hammer": Part("turn", _H(1010, 214), rest=26.), "Harmonica_Trigger": Part("turn", _H(1068, 424)), "Hand_Pistol": Part("free", **_HP), "Hand_L": Part("free", hidden=True)}, trigger=("Harmonica_Trigger", -14.),
    clips={"fire": {"time": .46, "gun": [(0., Z6), (.14, Z6), (.26, (-.6, .3, .6, 4., -1., 4.)), (.46, Z6)], "parts": {"Harmonica_Hammer": [(0., 0.), (.16, 0.), (.32, 26.)], "Harmonica_Latch": [(.10, 0.), (.17, 9.), (.30, 9.), (.38, 0.)], "Hand_Pistol": [(.14, (1.4, 0., -1.2, 13., 0., 0.)), (.22, (1.6, 0., -.5, 10., 0., 0.)), (.32, (1.2, 0., -1.2, 16., 0., 0.)), (.42, (1.4, 0., -1.2, 13., 0., 0.))]}, "turns": (.17, .30), "cues": [(.18, "Ratchet"), (.30, "Cock")]},
        "load": {"slow": 0.95, "time": 2.3, "gives": 9, "gun": [(0., Z6), (.25, (2., -3., 7., 12., -6., -14.)), (.38, (2., -3.6, 7., 12., -6., -16.)), (.64, (2., -2., 6.6, 11., -6., -12.)), (1.30, (2., -3., 7., 12., -6., -14.)), (1.44, (2., -1.6, 6.6, 11., -5., -11.)), (1.70, (1., -2., 5., 11., -4., 4.)), (2.3, Z6)],
            "parts": {"Harmonica_Latch": [(.22, 0.), (.34, 30.), (1.44, 30.), (1.56, 0.)], "Harmonica_Block": [(.38, _step(4)), (.64, _step(-13)), (.80, (-6., -26., -18., -20., 0., 30.)), (.81, (-6., -26., -18., -20., 0., 30.)), (1.12, _step(-14)), (1.42, _step(-4))],
                "Hand_L": [(0., palm(2., -22., -26., 20., 40.)), (.26, _end(3)), (.38, _end(4)), (.64, _end(-13)), (.80, palm(3.4, -32., -15., 0., 50.)), (1.12, _end(-14)), (1.42, _end(-4)), (1.52, _end(-5.4)), (1.90, palm(0., -30., -26., 10., 40.))], "Harmonica_Hammer": [(0., 0.), (1.60, 0.), (1.74, 26.)]}, "show": {"Hand_L": (0., 1.90)},
            "cues": [(.26, "Clunk"), (.42, "Mag_Out"), (1.36, "Mag_In"), (1.36, "gives"), (1.50, "Snap"), (1.68, "Cock")]}})

# ================================================================ steam rifle: a telescope, five quiet shots, and a pair of cylinders of them underneath (Art/steam_rifle.py)
_S = lambda y, z: ((y + .99) * 22. + 5.5, z * 22. + .54)                 # places in the original model to cm from the grip
_SL = (20., 0., 2.6, 0., 0., 0.)
_SM = (2., 0., -2.6, 0., 0., 0.)                                        # the left hand under its pair of cylinders
GUNS["Steam"] = gun("Steam", label="Steam rifle", calibre=".40, STEAM", holds=5, carry=25, shot="Shot_Harpoon", stance=dict(LONG, hip=(35., 12.5, -11.5, 1.5, -3., 0.)), sight=aimed(12., _S(0, .5)[1], _S(1.9, .5)), fov=16., glass=True, muzzle=_S(2.5, .23), damage=95, reach=170., quiet=True,
    ballistics=dict(speed=330., drag=.0011, zero=60., keep=60.), spread=dict(aim=.03, hip=1.6, walk=1.1, air=3.5), kick=(4., .4, 3.), climb=.7, smoke=1.4, calm=.25,
    parts={"Steam_Body": Part(), "Steam_Trigger": Part("turn", (5.5, .54)), "Steam_Mag": Part("free"), "Hand_L": Part("free", rest=_SL), "Hand_R": Part("free")}, trigger=("Steam_Trigger", 9.),
    clips={"fire": {"time": 1.15, "gun": [(0., Z6), (.30, (0., 0., -.6, -1.2, 0., 0.)), (.7, (0., 0., -.3, -.6, 0., 0.)), (1.15, Z6)], "parts": {}, "cues": [(.10, "Hiss"), (.80, "Hiss_Small"), (1.02, "Clunk")]},
        "load": {"slow": 1.3, "time": 3.0, "gives": 5, "gun": [(0., Z6), (.35, (0., -6., 5., 16., 8., 24.)), (1.0, (0., -6., 4.4, 15., 9., 26.)), (1.78, (0., -6., 5.6, 17., 8., 24.)), (2.05, (0., -4., 3., 10., 6., 14.)), (2.35, (0., -3., 1.5, 7., 5., 10.)), (3.0, Z6)],
            "parts": {"Steam_Mag": [(.62, Z6), (.78, (0., -1., -4.5, 0., 0., 0.)), (.94, (-1., -10., -6., -8., 0., -12.)), (1.12, (-8., -16., -34., -20., 0., -15.)), (1.14, (2., -16., -34., 10., 0., -15.)), (1.38, (0., -10., -6., 6., 0., -10.)), (1.60, (0., -.6, -4.8, 0., 0., 0.)), (1.78, Z6)],
                "Hand_L": [(.22, _SL), (.60, _SM)] + [(t, tuple(a + b for a, b in zip(_SM, q))) for t, q in ((.78, (0., -1., -4.5, 0., 0., 0.)), (.94, (-1., -10., -6., -8., 0., -12.)), (1.12, (-8., -16., -34., -20., 0., -15.)), (1.14, (2., -16., -34., 10., 0., -15.)), (1.38, (0., -10., -6., 6., 0., -10.)), (1.60, (0., -.6, -4.8, 0., 0., 0.)), (1.78, Z6), (2.0, Z6))] + [(2.4, _SL)]},
            "cues": [(.62, "Hiss_Small"), (.70, "Clunk"), (1.78, "Clunk"), (1.82, "gives"), (2.15, "Hiss")]}})

# ================================================================ derringer: two shots out of a pocket, one barrel over the other (this and the musket are only ever found: finds.py; models in Art/weapons_found.py)
_DB = (2.5, 6.5)
_DR = dict(rest=(-.9, 0., .1, -4., 0., 0.))
GUNS["Derringer"] = gun("Derringer", label="Derringer", calibre=".41, TWO", holds=2, carry=12, shot="Shot_Pistol", stance=SHORT, sight=aimed(42., 7.3, (9.2, 6.85)), fov=66., muzzle=(9.9, 4.6), damage=42, reach=25.,
    ballistics=dict(speed=170., drag=.0040, zero=10., keep=50.), spread=dict(aim=.9, hip=2.0, walk=.6, air=3.), kick=(4.2, 1.4, 19.), climb=2.2, smoke=.8, wait=.40,
    parts={"Derringer_Body": Part(), "Derringer_Barrels": Part("turn", _DB), "Derringer_Rounds": Part("free", on="Derringer_Barrels"), "Derringer_Hammer": Part("turn", (.6, 4.6), rest=24.), "Derringer_Trigger": Part("turn", (3.8, 1.5)),
           "Hand_Pistol": Part("free", **_DR), "Hand_L": Part("free", hidden=True)}, trigger=("Derringer_Trigger", -14.),
    clips={"fire": {"time": .46, "gun": [(0., Z6), (.18, Z6), (.28, (-.6, .3, .4, 4., -1., 4.)), (.46, Z6)], "parts": {"Derringer_Hammer": [(0., -8.), (.18, -8.), (.34, 24.)]}, "cues": [(.32, "Cock")]},
        "load": {"slow": 1.15, "time": 2.7, "gives": 2, "gun": [(0., Z6), (.25, (2., -6., 7., 14., -10., -14.)), (.45, (2., -6., 6.2, 10., -10., -14.)), (.70, (2., -6., 8., 26., -10., -10.)), (.95, (2., -6., 7., 12., -10., -14.)), (1.80, (2., -6., 7., 12., -10., -14.)), (1.98, (2., -6., 5.8, 8., -10., -14.)), (2.20, (1., -4., 4., 12., -4., 4.)), (2.7, Z6)],
            "parts": {"Derringer_Barrels": [(.24, 0.), (.48, 108.), (1.78, 108.), (1.98, 0.)],
                "Derringer_Rounds": [(.55, Z6), (.68, (-2.4, 0., 0., 0., 0., 0.)), (.90, (-9., 0., -3., 30., 0., 0.)), (1.06, (-20., -7., 4., 0., 0., 0.)), (1.08, (-12., 4., 12., 0., 0., 0.)), (1.40, (-4., 0., 0., 0., 0., 0.)), (1.62, Z6)],
                "Hand_L": [(0., palm(4., -20., -30.)), (.24, palm(9., -.6, 4.6, 0., 0., 16.)), (.48, palm(1.6, -1., 13., 50., 0., 16.)), (.68, palm(-2., -9., 0., 10.)), (1.06, palm(-8., -12., -14., 0., 0., 20.)), (1.40, palm(4.6, -1., -1.2, 40., 0., 20.)), (1.62, palm(4.6, -1., 2., 40., 0., 20.)), (1.78, palm(1.6, -1., 13., 50., 0., 16.)), (1.98, palm(9., -.6, 4.6, 0., 0., 16.)), (2.40, palm(2., -24., -32.))],
                "Derringer_Hammer": [(0., -8.), (2.08, -8.), (2.24, 24.)]}, "show": {"Hand_L": (0., 2.4)},
            "cues": [(.24, "Break"), (.90, "Case_Small"), (1.50, "Shells"), (1.62, "gives"), (1.94, "Snap"), (2.16, "Cock")]}})

# ================================================================ musket: one ball, and then all of this again
_M = lambda x, y: ((x + 128) * .08, 4.8 - y * .08)                      # places on its lock, which is drawn like the volley gun's


def _musket_load():
    """Bite the cartridge, powder and ball in at the muzzle, the rod out, down in three pushes, home twice, back where it lives, then the pan, the steel and the cock."""
    up, on = (-25., 5., -107., 62., -4., 8.), 2.45                       # how it stands on its butt; how far the bore is above where the rod lives
    down = up[:2] + (up[2] - 1.6,) + up[3:]
    rod, hand, gun, cues = [(3.30, Z6)], [(.20, Z6), (.75, (80., 6., -16., -30., 0., 0.)), (1.30, (86., 14., -16., -40., 0., 0.)), (1.75, (100., 12., 4., -40., 0., 0.)), (2.15, (106., 3., 6.5, -40., 0., 0.)), (2.80, (107., 2., 6., -20., 0., 0.)), (3.15, (94., 1., .8, -44., -22., 0.)), (3.30, (94., 1., .8, -44., -22., 0.))], [(0., Z6), (.70, up), (3.30, up)], [(.70, "Clunk"), (2.45, "Round_In")]
    def go(t, off, z, at, y=0.):
        rod.append((t, (off, y, z, 0., 0., 0.)))
        hand.append((t, (at, y + 1., 2.35 + z - 1.5, -44., -22., 0.)))
    go(3.65, 34., 0., 122.); hand.append((3.85, (102., 1., .8, -44., -22., 0.))); rod.append((3.85, (34., 0., 0., 0., 0., 0.))); go(4.20, 70., 0., 124.); go(4.45, 97., 0., 126.); go(4.70, 97., on, 126.)
    cues += [(3.40, "Rod"), (3.95, "Rod")]
    t = 4.70
    for a, b in ((97., 64.), (64., 32.), (32., 5.)):                    # push, and take a new hold
        go(t + .30, b, on, 113.)
        cues.append((t + .22, "Ram"))
        rod.append((t + .52, (b, 0., on, 0., 0., 0.)))
        hand.append((t + .52, (113. if b == 5. else 127., 1., 2.35 + on - 1.5, -44., -22., 0.)))
        t += .52
    for _ in range(2):
        go(t + .20, 22., on, 124.); go(t + .36, 3., on, 111.)
        gun += [(t + .20, up), (t + .36, down), (t + .50, up)]
        cues.append((t + .36, "Ram")); t += .46
    go(t + .30, 40., on, 128.); hand.append((t + .48, (112., 1., 3.3, -44., -22., 0.))); rod.append((t + .48, (40., 0., on, 0., 0., 0.))); go(t + .80, 97., on, 128.); go(t + .98, 97., 0., 128.); go(t + 1.30, 40., 0., 113.); go(t + 1.55, 0., 0., 100.)
    cues += [(t + .1, "Rod"), (t + 1.25, "Rod")]
    e = t + 1.55
    return {"time": e + 2.3, "gives": 1, "gun": gun + [(e, up), (e + .55, (2., -5., .5, 8., -10., -18.)), (e + 1.85, (2., -5., 1., 9., -10., -16.)), (e + 2.3, Z6)],
            "parts": {"Musket_Ramrod": rod, "Hand_R": hand + [(e + .45, (22., 6., -6., 0., 0., 0.)), (e + .75, (6.5, 3.4, 5.4, 0., 0., 0.)), (e + 1.00, (6.5, 3.2, 5.8, 0., 0., 20.)), (e + 1.18, (7.5, 3., 7., 0., 0., 0.)), (e + 1.40, (-1.5, 1.8, 5., 14., 0., 0.)), (e + 1.60, (-2.5, 1.4, 2.6, 20., 0., 0.)), (e + 1.85, Z6)],
                      "Musket_Charge": [(.95, (88., 10., -20., 60., 0., 0.)), (1.30, (88., 12., -12., 80., 0., 0.)), (1.75, (104., 9., 8., 120., 0., 0.)), (2.15, (110.5, 0., 5.6, 170., 0., 0.)), (2.70, (108.5, 0., 4.8, 180., 0., 0.))],
                      "Musket_Frizzen": [(0., -62.), (e + 1.02, -62.), (e + 1.16, 0.)], "Musket_Cock": [(0., -24.), (e + 1.40, -24.), (e + 1.60, 34.)]},
            "show": {"Musket_Charge": (.95, 2.70)}, "cues": sorted(cues + [(e + .05, "Clunk"), (e + 1.12, "Clunk"), (e + 1.56, "Cock"), (e + 1.58, "gives")])}


GUNS["Musket"] = gun("Musket", label="Musket", calibre=".75 BALL", holds=1, carry=9, shot="Shot_Volley", stance=dict(LONG, hip=(35., 12.5, -11., 1.5, -3., 0.)), sight=aimed(21., 7.6, (105.9, 6.5)), fov=58., muzzle=(108.3, 4.8), damage=165, reach=60.,
    ballistics=dict(speed=300., drag=.0052, zero=30., keep=62.), spread=dict(aim=.42, hip=1.5, walk=.9, air=3.), kick=(11., 1.4, 12.), climb=3.6, smoke=2.4,
    parts={"Musket_Body": Part(), "Musket_Cock": Part("turn", _M(-68, -2), rest=34.), "Musket_Frizzen": Part("turn", _M(30, -16)), "Musket_Trigger": Part("turn", _M(-92, 40)), "Musket_Ramrod": Part("free"), "Musket_Charge": Part("free", hidden=True), "Hand_L": Part("free", rest=LEFT), "Hand_R": Part("free")}, trigger=("Musket_Trigger", -12.),
    empty={"Musket_Cock": -24., "Musket_Frizzen": -62.},
    clips={"fire": {"time": .55, "gun": [(0., Z6), (.14, (-2., 0., .6, 2., 0., 0.)), (.32, (0., 0., -1.2, -2., 0., 0.)), (.55, Z6)], "parts": {"Musket_Cock": [(0., 34.), (.03, -24.)], "Musket_Frizzen": [(.01, 0.), (.05, -62.)]}, "cues": []},
        "load": _musket_load()})


# ================================================================ a pistol in each hand
#        how you hold them, the right one first; the left one is the same the other way round (mirrored). near: brought in close to aim, because nobody can look along two pairs of sights
NEAR = (39., 8., -7.5, 2., None, 0.)
PAIRED = dict(hip=1.25, aim=.55, fov=76., gap=.11)                      # against one pistol: how much wider they go from the hip; how much of that is left when you aim; how far your view closes in; the least time between two shots
OTHER = "Hand_Pistol_Left"                                              # the right hand's model, mirrored (Art/held.py)


def finish(who):
    """What a Delver's flintlock is stocked in. who: which of the menu's three, or None for a Scrapper."""
    return FINISH[-1 if who is None else who % (len(FINISH) - 1)]


def pistol(name):
    """Can you fire it with one hand?"""
    return GUNS[name]["stance"]["wall"] == SHORT["wall"]


def mirrored(q):
    """A place on your right, on your left."""
    return (q[0], -q[1], q[2], q[3], -q[4], -q[5])


def near(g):
    """Where the right one is when you aim with two. It lines up with the dot at the same distance as from the hip."""
    x, y, z, _, yaw, roll = g["stance"]["hip"]
    return trued(NEAR[:4] + (-math.degrees(math.atan(NEAR[1] * math.tan(math.radians(-yaw)) / y)), NEAR[5]), g["muzzle"][1])


def wide(g, aim, paired=False):
    """How many degrees off it may go, standing still. aim: 0 to 1, already smoothed."""
    q = g["spread"]
    a, b = (q["hip"] * PAIRED["hip"], q["hip"] * PAIRED["hip"] * PAIRED["aim"]) if paired else (q["hip"], q["aim"])
    return a + (b - a) * aim


# ================================================================ flintlock pistol: one shot, with the rod out for the next one (this and the next two are models Flick sent: Art/flick_guns.py)
_FLASH = {"Cock": -48., "Frizzen": -55.}


def _flintlock_load():
    """Up on its butt, a cartridge in at the muzzle, the rod out, home twice, back, then the steel and the cock."""
    up, on = (-10., -7., -27., 50., -8., -8.), 2.45                         # how it is held; how far the bore is above where the rod lives
    down = up[:2] + (up[2] - 1.,) + up[3:]
    rod = [(1.62, Z6), (1.95, (28., 0., 0., 0., 0., 0.)), (2.15, (31., 0., on, 0., 0., 0.)), (2.55, (4., 0., on, 0., 0., 0.)), (2.75, (17., 0., on, 0., 0., 0.)), (2.92, (3., 0., on, 0., 0., 0.)), (3.08, (15., 0., on, 0., 0., 0.)), (3.24, (3., 0., on, 0., 0., 0.)),
           (3.62, (31., 0., on, 0., 0., 0.)), (3.80, (28., 0., 0., 0., 0., 0.)), (4.15, Z6)]
    held = [(t, palm(32. + q[0], 0., 2.4 + q[2], 0., 0., 10.)) for t, q in rod]
    return {"time": 6.0, "gives": 1, "gun": [(0., Z6), (.45, up), (2.46, up), (2.55, down), (2.70, up), (2.92, down), (3.06, up), (3.24, down), (3.40, up), (4.15, up), (4.60, (1., -7., 3., 14., -12., -14.)), (5.45, (1., -7., 3.6, 16., -12., -14.)), (6.0, Z6)],
            "parts": {"Flintlock_Ramrod": rod, "Flintlock_Charge": [(.45, (30., -16., -18., 60., 0., 0.)), (.85, (45., -1., 7., 160., 0., 0.)), (1.00, (42., 0., 4.87, 180., 0., 0.)), (1.30, (31., 0., 4.87, 180., 0., 0.))],
                      "Hand_L": [(0., palm(10., -22., -34.)), (.45, palm(30., -16., -18., 20.)), (.85, palm(46., -1., 7., 0., 0., 10.)), (1.00, palm(43., -.5, 5., 0., 0., 10.)), (1.30, palm(38.5, -.5, 4.6, 0., 0., 10.)), (1.44, palm(41., -3., 3.4, 0., 0., 10.))] + held + [(4.45, palm(20., -9., -3., 10.)), (4.78, palm(9., -1.6, 11., -10., 0., 20.)), (4.95, palm(8., -1.6, 9.6, -10., 0., 20.)), (5.20, palm(3., -4., 11., 0., 0., 20.)), (5.65, palm(0., -24., -34.))],
                      "Flintlock_Frizzen": [(0., _FLASH["Frizzen"]), (4.78, _FLASH["Frizzen"]), (4.95, 0.)], "Flintlock_Cock": [(0., _FLASH["Cock"]), (5.16, _FLASH["Cock"]), (5.36, 0.)]},
            "show": {"Hand_L": (0., 5.65), "Flintlock_Charge": (.45, 1.30)},
            "cues": [(1.05, "Round_In"), (1.70, "Rod"), (2.52, "Ram"), (2.90, "Ram"), (3.22, "Ram"), (3.85, "Rod"), (4.93, "Clunk"), (5.32, "Cock"), (5.34, "gives")]}


GUNS["Flintlock"] = gun("Flintlock", label="Flintlock pistol", calibre=".60 BALL", holds=1, carry=12, shot="Shot_Pistol", stance=SHORT, sight=aimed(40., 8.3, (36.6, 6.12)), fov=62., muzzle=(36.9, 4.87), damage=85, reach=35.,
    ballistics=dict(speed=230., drag=.0044, zero=18., keep=55.), spread=dict(aim=.50, hip=1.6, walk=.8, air=3.), kick=(5.5, 1.5, 17.), climb=2.6, smoke=1.6,
    parts={"Flintlock_Body": Part(), "Flintlock_Cock": Part("turn", (4.27, 4.2)), "Flintlock_Frizzen": Part("turn", (10.98, 5.5)), "Flintlock_Trigger": Part("turn", (4.05, 2.1)), "Flintlock_Ramrod": Part("free"), "Flintlock_Charge": Part("free", mesh="Musket_Charge", hidden=True),
           "Hand_Pistol": Part("free"), "Hand_L": Part("free", hidden=True)}, trigger=("Flintlock_Trigger", -12.),
    empty={"Flintlock_Cock": _FLASH["Cock"], "Flintlock_Frizzen": _FLASH["Frizzen"]},
    clips={"fire": {"time": .40, "gun": [(0., Z6), (.12, (-1., 0., .4, 2., 0., 0.)), (.40, Z6)], "parts": {"Flintlock_Cock": [(0., 0.), (.03, _FLASH["Cock"])], "Flintlock_Frizzen": [(.01, 0.), (.05, _FLASH["Frizzen"])]}, "cues": []},
        "load": _flintlock_load()})
FINISH = ("Flintlock", "FlintlockB", "FlintlockC", "FlintlockD")       # its stock: what each Delver's is made of, in the order of the menu, and last a Scrapper's
FINISHED = ("Flintlock_Body", 1)                                       # which part is wood, and which of its surfaces

# ================================================================ three-barrelled pistol: a shot from each, turned round by hand
_TC, _TB = 14., 5.46                                                    # how far back its cock stands; how high the top barrel is


def _triple_load():
    """A cartridge down each barrel, turning them round in between."""
    up = (1., -8., -5., 40., -10., -10.)
    gun, charge, hand, turn, cues = [(0., Z6), (.40, up)], [], [(0., palm(10., -22., -34.))], [(0., 0.)], []
    for i in range(3):
        t = .40 + 1.75 * i
        charge += [(t, (20., -18., -20., 60., 0., 0.)), (t + .45, (34., -1., _TB + 2., 160., 0., 0.)), (t + .60, (31., 0., _TB, 180., 0., 0.)), (t + .85, (19.5, 0., _TB, 180., 0., 0.)), (t + 1.05, (19.5, 0., _TB, 180., 0., 0.))]
        hand += [(t, palm(20., -18., -20., 20.)), (t + .45, palm(35., -1., _TB + 2., 0., 0., 10.)), (t + .60, palm(32., -.5, _TB, 0., 0., 10.)), (t + .85, palm(27., -.5, _TB - .3, 0., 0., 10.)), (t + 1.05, palm(20., -2.6, 4.2, 0., 0., 10.)), (t + 1.30, palm(20., -1., 7., 0., 0., 50.))]
        turn += [(t + 1.05, 120. * i), (t + 1.35, 120. * (i + 1))]
        gun += [(t + .75, up), (t + .87, up[:2] + (up[2] - .9,) + up[3:]), (t + 1.05, up)]
        cues += [(t + .62, "Round_In"), (t + 1.30, "Ratchet")]
    e = .40 + 1.75 * 3
    return {"time": e + 1.1, "gives": 3, "gun": gun + [(e, up), (e + .45, (1., -4., 2., 14., -6., 4.)), (e + 1.1, Z6)],
            "parts": {"Triple_Barrels": turn, "Triple_Charge": charge, "Hand_L": hand + [(e + .30, palm(4., -24., -34.))], "Triple_Cock": [(0., _TC), (.10, 0.), (e + .30, 0.), (e + .50, _TC)]},
            "show": {"Hand_L": (0., e + .30), "Triple_Charge": (.40, e - .72)}, "cues": cues + [(e + .10, "gives"), (e + .44, "Cock")]}


GUNS["Triple"] = gun("Triple", label="Three-barrelled pistol", calibre=".45 x 3", holds=3, carry=18, shot="Shot_Pistol", stance=SHORT, sight=aimed(42., 7.5, (24.9, 6.85)), fov=62., muzzle=(25.3, _TB), damage=60, reach=30.,
    ballistics=dict(speed=210., drag=.0040, zero=15., keep=55.), spread=dict(aim=.55, hip=1.7, walk=.8, air=3.), kick=(4.6, 1.3, 15.), climb=2., smoke=1.2, drum=("Triple_Barrels", 120.),
    parts={"Triple_Body": Part(), "Triple_Barrels": Part("spin", (0., 4.38)), "Triple_Cock": Part("turn", (5.7, 4.15), rest=_TC), "Triple_Frizzen": Part("turn", (11.13, 5.98)), "Triple_Trigger": Part("turn", (4.2, 2.0)), "Triple_Charge": Part("free", mesh="Musket_Charge", hidden=True),
           "Hand_Pistol": Part("free"), "Hand_L": Part("free", hidden=True)}, trigger=("Triple_Trigger", -12.),
    clips={"fire": {"time": .90, "gun": [(0., Z6), (.26, Z6), (.46, (-.6, .4, .4, 5., -1., 7.)), (.90, Z6)], "parts": {"Triple_Cock": [(0., _TC), (.03, -16.), (.34, -16.), (.52, _TC)], "Triple_Frizzen": [(.01, 0.), (.05, -50.), (.52, -50.), (.66, 0.)]}, "turns": (.40, .64), "cues": [(.46, "Cock"), (.58, "Ratchet")]},
        "load": _triple_load()})

# ================================================================ Krag-Petersson: eight in a tube under the barrel, and a thumb-lever where the hammer should be
_KL, _KB = 38., -13.                                                  # how far the lever comes down, and the block with it
_KO, _KH = (-1.2, .6, 4.6, 6., 0., 0.), (-2.4, .6, 1.6, 14., 0., 0.)   # your right hand on the lever, up and pressed down
_KE, _KF = .72, .50                                                    # seconds for one round, and when the first one starts


def _krag_load():
    """The lever down, then one round after another in over the block. You can stop whenever you have enough."""
    tip = (2., -5., 1., 11., -12., -20.)
    rnd, hand, gun, cues = [], [(0., Z6), (.18, _KO), (.36, _KH)], [(0., Z6), (.30, tip)], [(.30, "Lever_Open")]
    for i in range(8):
        t = _KF + _KE * i
        rnd += [(t, (-6., 9., -16., 20., 0., 0.)), (t + .34, (4., .8, 11.2, -12., 0., 0.)), (t + .46, (8.6, 0., 9.0, -12., 0., 0.)), (t + .60, (13., 0., 6.0, -10., 0., 0.)), (t + .61, (13., 0., 4.6, 0., 0., 0.)), (t + .70, (13., 0., 4.6, 0., 0., 0.))]
        hand += [(t, (-12., 10., -17., 10., 0., 0.)), (t + .34, (-2., 2.6, 10.2, -16., 0., 0.)), (t + .46, (2.4, 1.8, 8.0, -18., 0., 0.)), (t + .60, (5., 1.8, 5.8, -22., 0., 0.))]
        gun += [(t + .46, tip), (t + .60, tip[:2] + (tip[2] - .6, tip[3] - 1.) + tip[4:])]
        cues += [(t + .54, "Shells"), (t + .62, "one")]
    e = _KF + _KE * 8
    return {"time": e + .95, "each": (_KF, _KE, e), "gun": gun + [(e + .10, tip), (e + .95, Z6)],
            "parts": {"Krag_Hammer": [(.18, 0.), (.36, _KL), (e + .20, _KL), (e + .38, 0.)], "Krag_Block": [(.20, 0.), (.38, _KB), (e + .18, _KB), (e + .36, 0.)], "Krag_Round": rnd, "Hand_R": hand + [(e + .16, _KH), (e + .38, _KO), (e + .70, Z6)]},
            "show": {"Krag_Round": (_KF, e - .10)}, "cues": cues + [(e + .32, "Lever_Shut")]}


GUNS["Krag"] = gun("Krag", label="Krag-Petersson", calibre=".44, TUBE", holds=8, carry=32, shot="Shot_Rifle2", stance=LONG, sight=aimed(21., 11.0, (98.8, 8.87)), fov=54., muzzle=(100.8, 6.72), damage=80, reach=110.,
    ballistics=dict(speed=375., drag=.0017, zero=45., keep=60.), spread=dict(aim=.08, hip=1.3, walk=.9, air=3.), kick=(6., .7, 7.), climb=1.4, smoke=1.,
    parts={"Krag_Body": Part(), "Krag_Hammer": Part("turn", (5.6, 6.)), "Krag_Block": Part("turn", (6.4, 7.8)), "Krag_Trigger": Part("turn", (5.0, 1.8)), "Krag_Round": Part("free", hidden=True), "Krag_Case": Part("free", hidden=True), "Hand_L": Part("free", rest=LEFT), "Hand_R": Part("free")}, trigger=("Krag_Trigger", -9.),
    clips={"fire": {"time": 1.15, "gun": [(0., Z6), (.22, Z6), (.48, (0., -.6, -1.4, 5., -2., -7.)), (.80, (0., -.6, -.2, 6., -2., -6.)), (1.15, Z6)],
                    "parts": {"Krag_Hammer": [(.32, 0.), (.50, _KL), (.64, _KL), (.84, 0.)], "Krag_Block": [(.34, 0.), (.52, _KB), (.62, _KB), (.82, 0.)], "Hand_R": [(.12, Z6), (.32, _KO), (.50, _KH), (.64, _KH), (.84, _KO), (1.10, Z6)],
                              "Krag_Case": [(.50, (10., 0., 8.4, -4., 0., 0.)), (.66, (2., 5., 17., -140., 30., 0.)), (.95, (-14., 16., -20., -400., 60., 0.))]}, "show": {"Krag_Case": (.50, .95)}, "cues": [(.36, "Lever_Open"), (.78, "Lever_Shut"), (.98, "Case_Drop")]},
        "load": _krag_load()})


# ================================================================ clockwork shotgun: five shells in a tube, a wooden slide to pump, and the gears it drives on show (Art/clockwork_gun.py, made to fit a sheet of pictures Flick sent)
#        where the model and its moves have to agree: the barrel's line, the tube's, how far the slide goes, where it is, the bead, and the gears (forward, up, size, teeth), each turning the next
CLOCK = dict(bore=6.2, tube=2.5, stroke=8., pump=(29., 43.), bead=9.2, notch=10.05, gears=((17., 2.0, 1.7, 17), (13.25, 1.4, 2.1, 21), (9.95, 1.4, 1.2, 12)))
_CL = palm(36., 0., 2.3)                                                # your left hand on the slide
_CE, _CF = .74, .40                                                     # seconds for one shell, and when the first one starts


def _slid(keys):
    """Pumping: how far back the slide is at each time (0 to 1), and everything that goes with it."""
    a, b, c = CLOCK["gears"]
    d = math.degrees(CLOCK["stroke"] / a[2])
    out = {"Clockwork_Pump": [(t, (-CLOCK["stroke"] * k, 0.)) for t, k in keys], "Clockwork_Bolt": [(t, (-6.6 * k, 0.)) for t, k in keys]}
    for n, turn in (("A", d), ("B", -d * a[2] / b[2]), ("C", d * a[2] / c[2])):
        out["Clockwork_Gear" + n] = [(t, turn * k) for t, k in keys]
    return out, [(t, (_CL[0] - CLOCK["stroke"] * k,) + _CL[1:]) for t, k in keys]


def _clockwork_fire():
    parts, hand = _slid([(0., 0.), (.24, 0.), (.46, 1.), (.54, 1.), (.78, 0.)])
    parts.update({"Hand_L": hand, "Case_12_2": [(.42, (13., -.5, 6.6, -90., 0., 0.)), (.58, (9., 16., 15., -230., 40., 0.)), (.95, (-6., 34., -30., -560., 80., 0.))]})
    return {"time": .98, "gun": [(0., Z6), (.22, Z6), (.46, (-1.6, .2, -.8, 3.5, -1., -4.)), (.56, (-1.4, .2, -.6, 3., -1., -4.)), (.78, (.6, 0., -.4, -.6, 0., 0.)), (.98, Z6)], "parts": parts, "show": {"Case_12_2": (.42, .95)}, "cues": [(.28, "Pump"), (.56, "Ratchet"), (.74, "Bolt"), (.92, "Case_Drop")]}


def _clockwork_load():
    """Turned over, and one shell after another in from underneath. You can stop whenever you have enough. Then one stroke of the slide."""
    tip = (-1., -6., 4., 22., 10., 42.)
    gun, shell, hand, cues = [(0., Z6), (.34, tip)], [], [(0., _CL), (.14, _CL)], []
    for i in range(5):
        t = _CF + _CE * i
        shell += [(t, (2., 12., -26., -60., 0., 0.)), (t + .30, (8.4, 0., -3.6, -84., 0., 0.)), (t + .42, (9.6, 0., .2, -90., 0., 0.)), (t + .56, (15., 0., 2.3, -90., 0., 0.)), (t + .70, (15., 0., 2.3, -90., 0., 0.))]
        hand += [(t, palm(4., 12., -28., 10.)), (t + .30, palm(10., 0., -5.2)), (t + .42, palm(10.6, 0., -1.8)), (t + .56, palm(14., 0., -1.2))]
        gun += [(t + .40, tip), (t + .54, tip[:2] + (tip[2] + .5, tip[3] + .8) + tip[4:])]
        cues += [(t + .46, "Shells"), (t + .56, "one")]
    e = _CF + _CE * 5
    parts, pumped = _slid([(0., 0.), (e + .38, 0.), (e + .58, 1.), (e + .64, 1.), (e + .84, 0.)])
    parts.update({"Round_12_2": shell, "Hand_L": hand + pumped[1:]})
    return {"time": e + 1.2, "each": (_CF, _CE, e), "gun": gun + [(e + .08, tip), (e + .38, (0., -2., .4, 6., -4., -6.)), (e + .58, (-1.4, -2., -.4, 9., -4., -10.)), (e + .84, (.4, -1., -.2, 2., -2., -4.)), (e + 1.2, Z6)], "parts": parts,
            "show": {"Round_12_2": (_CF, e - .04)}, "cues": cues + [(e + .42, "Pump"), (e + .62, "Ratchet"), (e + .80, "Bolt")]}


GUNS["Clockwork"] = gun("Clockwork", label="Clockwork shotgun", calibre="12 BORE, TUBE", holds=5, carry=20, shot="Shot_Shotgun", stance=LONG, sight=aimed(22., 10.4, (78.3, CLOCK["bead"])), fov=62., muzzle=(80., CLOCK["bore"]), damage=14, pellets=9, reach=24.,
    ballistics=dict(speed=370., drag=.0120, zero=20., keep=70.), spread=dict(aim=1.5, hip=2.3, walk=.7, air=2.2), kick=(8., 1.2, 11.), climb=2.9, smoke=1.1,
    parts={"Clockwork_Body": Part(), "Clockwork_Pump": Part("slide"), "Clockwork_Bolt": Part("slide"), "Clockwork_Trigger": Part("turn", (5.3, .9)), **{"Clockwork_Gear" + n: Part("turn", q[:2]) for n, q in zip("ABC", CLOCK["gears"])},
           "Round_12_2": Part("free", mesh="Round_12", hidden=True), "Case_12_2": Part("free", mesh="Case_12", hidden=True), "Hand_L": Part("free", rest=_CL), "Hand_R": Part("free")}, trigger=("Clockwork_Trigger", -10.),
    clips={"fire": _clockwork_fire(), "load": _clockwork_load()})


def slowed(clip, k):
    """The same animation, k times as long."""
    late = lambda keys: [(t * k,) + tuple(rest) for t, *rest in keys]
    return dict(clip, time=clip["time"] * k, gun=late(clip["gun"]), parts={n: late(q) for n, q in clip["parts"].items()}, cues=late(clip["cues"]), show={n: (a * k, b * k) for n, (a, b) in clip.get("show", {}).items()})


# How long loading takes is what you pay for how hard a gun hits. The harmonica and the constable's revolver are quick, and weak.
for _g in GUNS.values():
    if _g["clips"]["load"].get("slow"):
        _g["clips"]["load"] = slowed(_g["clips"]["load"], _g["clips"]["load"]["slow"])

ORDER = ["Rifle", "Turret", "Shotgun", "Volley", "Harpoon", "Revolver", "Broomhandle", "Harmonica", "Crank", "Steam", "Derringer", "Musket", "Flintlock", "Triple", "Krag", "Clockwork"]
FOUND = ("Derringer", "Musket", "Triple", "Clockwork")                              # never sold: you come across them (finds.py)
DRAW, STOW = .42, .24                                                   # seconds to bring a gun up and to put it away
LOOK = {"time": 3.4, "gun": [(0., Z6), (.45, (2., -7., 4., 14., -34., -30.)), (1.35, (2., -7., 5., 16., -38., -38.)), (1.80, (4., -8., 5., 10., 30., 34.)), (2.85, (4., -8., 6., 12., 34., 42.)), (3.4, Z6)], "parts": {}, "cues": []}  # turning it over in your hands


def meshes():
    """(name of the thing in the level, model) for every part of every gun, each once. Hands are shared."""
    out = {}
    for g in GUNS.values():
        for n, p in g["parts"].items():
            out[n] = p.mesh or n
    out[OTHER] = OTHER
    return out


def pose(g, w, clip=None, t=0., trigger=0., loaded=1, turned=0., up=1., tall=HL.TALL, pair=0.):
    """w: how far into each stance (aim, run, wall). clip, t: the animation playing and how far in. turned: how many chambers the
    cylinder, wheel or drum has moved on. up: 1 in your hands, 0 out of sight. tall: the shape of the screen, as in hud_layout. pair: how far you have got
    from holding one pistol to holding two; this is the right one, and left() is the other. Returns the gun's place, the view and every part's place."""
    s = g["stance"]
    at = mix(s["hip"], s["run"], smooth(w["run"]))
    at = mix(at, mix(g["sight"], near(g), smooth(pair)) if pair else g["sight"], smooth(w["aim"]))
    fov = HL.FOV + (g["fov"] + (PAIRED["fov"] - g["fov"]) * smooth(pair) - HL.FOV) * smooth(w["aim"])
    low = HL.droop(HL.zoomed(tall, fov))
    at = lowered(*at, by=low)
    at = mix(at, s["wall"], smooth(w["wall"]))
    if clip is g["clips"]["load"] and g.get("block"):                   # pull the block out from wherever it had got to
        keys = clip["parts"][g["block"]]
        clip = dict(clip, parts=dict(clip["parts"], **{g["block"]: [(keys[0][0], _step(min(4., turned - 4.)))] + keys[1:]}))
        load = True
    else:
        load = clip is not None and clip is g["clips"]["load"]
    if clip and clip.get("gun"):
        at = add(at, tuple(v * (1. - .55 * smooth(w["aim"])) for v in ease(clip["gun"], t)))
    at = mix(lowered(*s["off"], by=low), at, smooth(up))
    loading = load
    tracks = clip["parts"] if clip else {}
    show = clip.get("show", {}) if clip else {}
    value, out = {}, {}
    for n, p in g["parts"].items():
        v = p.rest
        if not loaded and not loading and n in g.get("empty", {}):
            v = g["empty"][n]
        if n in g.get("cocks", []):                                     # the coach gun's hammers fall one at a time
            v = p.rest if loaded > g["cocks"].index(n) and not loading else 0.
        if n in tracks:
            keys = tracks[n]
            if not (p.how in ("turn", "slide") and t >= keys[-1][0] and clip is g["clips"]["fire"] and not loaded and n in g.get("empty", {})):
                v = ease(keys, t)
        if n == g["trigger"][0]:
            v = g["trigger"][1] * trigger
        value[n] = v
    step = turned
    if g.get("wheel"):
        pass                                                              # the cylinder at the top turns on its own line, below
    elif g.get("drum"):
        value[g["drum"][0]] += g["drum"][1] * step
    elif g.get("block") and not loading:                                 # starts out to the left and moves across
        value[g["block"]] = _step(min(4., turned - 4.))
    elif g["name"] == "Revolver":
        value["Revolver_Cylinder"] += 60. * step
        if n_shell_free(value["Revolver_Shells"]):
            value["Revolver_Shells"] = (0., -math.sin(math.radians(60. * step)) * 5., 5. * (1 - math.cos(math.radians(60. * step))), 0., 0., 60. * step)
    for n, p in g["parts"].items():
        a, b = show.get(n, (None, None))
        seen = (a <= t < b) if a is not None else not p.hidden
        if n in g.get("gone", []) and not loaded and not (loading and a is not None and t >= a):
            seen = False
        if not seen:
            out[n] = None
            continue
        v = value[n]
        if p.on and p.how == "spin":
            wheel = value.get(p.on, 0.) if g["parts"][p.on].how == "spin" else 0.
            q = p.place(v + wheel)
            if n == "Crank_Cylinder_0" and not loading:                   # six shots before the wheel brings the next one round
                a = math.radians(60. * step)
                q = (0., -math.sin(a) * 5.1, 5.1 * (1 - math.cos(a)), 0., 0., 60. * step)
            out[n] = q if g["parts"][p.on].how == "spin" else carried(g["parts"][p.on].place(value[p.on]), q)
        elif p.on:
            out[n] = carried(g["parts"][p.on].place(value[p.on]), p.place(v))
        else:
            out[n] = p.place(v)
    return {"gun": at, "fov": fov, "parts": out}


def left(*a, **k):
    """pose() for the one in your left hand. The gun itself is not mirrored, only where it is held and the hand round it."""
    q = pose(*a, pair=1., **k)
    parts = {OTHER if n == "Hand_Pistol" else n: p for n, p in q["parts"].items() if n != "Hand_L"}
    return dict(q, gun=mirrored(q["gun"]), parts=parts)


def through(g, aim):
    """Are you looking through its telescope? Then the gun itself is out of sight and hud_layout's Scope card is up."""
    return bool(g.get("glass")) and aim > .86


def n_shell_free(v):
    return not any(v)


def turning(clip, t):
    """How far through turning on to the next chamber, 0 to 1."""
    a, b = clip.get("turns", (0., 0.)) if clip else (0., 0.)
    return smooth((t - a) / (b - a)) if b > a else 0.

# What one full shot to the body does to another player, in hundredths of their health. Any shot to the head kills. The slower a gun is, the more it does.
# For multiplayer, which has its own copy of these. Against the Hollowed every gun is the same (hollowed.py), and "damage" above is only for the Verger.
PLAYER = {"Volley": 90, "Musket": 88, "Harpoon": 85, "Rifle": 80, "Flintlock": 77, "Shotgun": 72, "Clockwork": 68, "Steam": 65, "Krag": 61, "Turret": 58, "Triple": 54, "Crank": 50, "Broomhandle": 43, "Derringer": 41, "Revolver": 39, "Harmonica": 35}
for _n, _g in GUNS.items():
    _g["player"] = PLAYER[_n]
MOST = .5                                                              # a gun that fires several at once has done its full harm when this share of them land


def share(g):
    """What one bullet is of a full shot: all of it, or for the coach gun's pellets and the volley gun's barrels a part."""
    n = g["holds"] if g.get("together") else g["pellets"]
    return min(1., 1. / (n * MOST))


# what the gunsmith says about each
BLURBS = {"Rifle": "One round at a time. True at any range.", "Turret": "Nine rounds and a long wait. A lot of lead.", "Shotgun": "Both barrels, close up.",
          "Volley": "All seven at once, then load all seven.", "Harpoon": "Nearly silent, and it stops things dead.", "Revolver": "Six weak shots, quick to load.",
          "Broomhandle": "Ten quick ones, off a stripper clip.", "Harmonica": "Nine slow, light bullets. Quickest to load.", "Crank": "A new cylinder every time. Steady.", "Steam": "Quiet, and you can see for miles.",
          "Derringer": "Two shots from your pocket, close up.", "Musket": "One great ball, then a very long wait.",
          "Flintlock": "One heavy ball, then out with the rod.", "Triple": "Three barrels, turned by hand.", "Krag": "Eight rounds. Top it up when you like.", "Clockwork": "Five shells. Pump it and the gears turn."}
