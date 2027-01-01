"""Where everything in your hands and on the screen goes. Plain numbers, no Unreal, so the previews and the tests use exactly the same ones.
Screen places are (anchor x, anchor y) from -1 to 1, then an offset and a size measured in screen heights.
Rifle places are (forward, right, up, pitch, yaw, roll) from your eye, in cm and degrees."""
import math

import loop_layout


def smooth(t):
    t = max(0., min(1., t))
    return t * t * (3 - 2 * t)


K = 125. / 2092                                                        # rifle drawing pixels to cm (Art/weapons.py)
W = lambda x, y: ((x - 600) * K, (245 - y) * K)
FOV = 90.
AIM_FOV = 52.
EYE = (-21., 9.15)                                                     # where your eye sits behind the rifle when aiming
TIP = (W(2091, 0)[0], 9.15)                                                     # top of the front sight
MUZZLE = (W(2145, 0)[0], 0., W(0, 151)[1])
LAMP = (8., -48., -38.)                                                 # lantern on your left hip, from the eye

_a = math.degrees(math.atan2(EYE[1] - TIP[1], TIP[0] - EYE[0]))        # tips the rifle up so the sight sits dead centre
_c, _s = math.cos(math.radians(_a)), math.sin(math.radians(_a))
AIM = (-(EYE[0] * _c - EYE[1] * _s), 0., -(EYE[0] * _s + EYE[1] * _c), _a, 0., 0.)
DROP = 1 / 6.                                                          # how far below the middle you aim, in screen heights: 1/6 is the line of the lower third, from the hip and down the sights alike
TALL = 9 / 16.                                                         # half the screen height over its distance, at 90 degrees on a 16:9 screen


def droop(tall=TALL):
    """Degrees between the middle of the screen and where you aim. tall = half the screen's height over its distance, as you are zoomed now."""
    return math.degrees(math.atan(2 * DROP * tall))


def zoomed(tall, fov):
    """What tall comes to at this field of view, given what it is at 90 degrees."""
    return tall * math.tan(math.radians(fov / 2))


def lowered(x, y, z, pitch, yaw, roll, by=None):
    """A stance swung down about your eye by this many degrees, so the gun points at the place you aim."""
    a = math.radians(droop() if by is None else by)
    return (x * math.cos(a) + z * math.sin(a), y, z * math.cos(a) - x * math.sin(a), pitch - math.degrees(a), yaw, roll)


HIP = lowered(36., 12.5, -10.5, 1.5, -3., 0.)
RUN = lowered(32., 9., -17., 2., -52., -14.)
WALL = (18., 13., -26., 44., -6., 0.)                                  # muzzle up, when there is something right in front of you
LOAD = lowered(37., 9., -11., 10., -14., -20.)                        # turned so you can see into the breech
LOAD_TIME = 2.3


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def track(keys, t):
    """keys = [(time, (values))]: eased from each to the next."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t < b:
            return mix(p, q, smooth((t - a) / (b - a)))
    return keys[-1][1]


def about(px, pz, pitch):
    """A part that turns about a pin at px, pz (cm), as a place and turn from the rifle's origin."""
    c, s = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    return (px - (px * c - pz * s), 0., pz - (px * s + pz * c), pitch, 0., 0.)


#          time: seconds since you started loading
LEVER = [(.20, (0.,)), (.48, (38.,)), (1.62, (38.,)), (1.90, (0.,))]
SEAT = (W(772, 0)[0] - 5.5, W(0, 118)[1] + .2)                         # a round lying in the open breech
ROUND = [(.95, (SEAT[0] - 9., 8., SEAT[1] - 9., -40., 0., 0.)), (1.25, (SEAT[0] - 1.5, 0., SEAT[1] + 1.2, -84., 0., 0.)), (1.45, (SEAT[0] + 5.6, 0., SEAT[1] - 2.0, -88., 0., 0.))]
CASE = [(.44, (SEAT[0], 0., SEAT[1] - .8, -84., 0., 0.)), (.62, (SEAT[0] - 9., 7., SEAT[1] + 6., -150., 30., 0.)), (.85, (SEAT[0] - 17., 16., SEAT[1] - 22., -330., 60., 0.))]
#          the right hand: works the lever, fetches a round, thumbs it in, closes the lever
HAND = [(.12, (0., 0., 0., 0., 0., 0.)), (.22, (-2., 1., -2., 0., 0., 0.)), (.48, (4., 1., -11., 18., 0., 0.)), (.72, (-14., 10., -24., 10., 0., 0.)), (.95, (-6., 8., -9., 0., 0., 0.)), (1.25, (4., 2.5, 4.5, -8., 0., 0.)),
        (1.45, (10., 2.5, 3.5, -10., 0., 0.)), (1.62, (4., 1., -11., 18., 0., 0.)), (1.90, (-2., 1., -2., 0., 0., 0.)), (2.05, (0., 0., 0., 0., 0., 0.))]
CUES = [(.22, "lever_open"), (.62, "case_drop"), (1.30, "round_in"), (1.70, "lever_shut")]


def pose(w, load=None, trigger=0.):
    """w = how far into each stance you are (aim, run, wall), 0 to 1. load = seconds into loading, or None."""
    gun = mix(HIP, RUN, smooth(w["run"]))
    gun = mix(gun, lowered(*AIM, by=droop(zoomed(TALL, AIM_FOV))), smooth(w["aim"]))
    gun = mix(gun, WALL, smooth(w["wall"]))
    lever, hand, case, rnd = 0., (0.,) * 6, None, None
    if load is not None:
        gun = mix(gun, LOAD, smooth(load / .25) * smooth((LOAD_TIME - load) / .35))
        lever, hand = track(LEVER, load)[0], track(HAND, load)
        if CASE[0][0] <= load < CASE[-1][0]:
            case = track(CASE, load)
        if ROUND[0][0] <= load < 1.62:
            rnd = track(ROUND, load)
    still = (0.,) * 6
    px, pz = W(660, 243)
    bx, bz = W(676, 140)
    return {"gun": gun, "fov": FOV + (AIM_FOV - FOV) * smooth(w["aim"]),
            "parts": {"Rifle_Body": still, "Rifle_Vial": still, "Rifle_Cloth": still, "Rifle_Trigger": about(*W(692, 236), pitch=8. * trigger), "Rifle_Lever": about(px, pz, lever), "Rifle_Block": about(bx, bz, -13. * lever / 38.),
                      "Hand_L": still, "Hand_R": hand, "Case_577": case, "Round_577": rnd}}


# ---- screen -------------------------------------------------------------------------------------------------------------
GLYPHS = "0123456789"
SPAN = 130.                                                            # degrees of the compass you see at once
PLACES = ["The Delve, above ground", "Lantern Row", "The Works", "The Minster", "The Tunnels", "Lowgate Station", "The Exchange", "The Bank"] + [q[0] for q in loop_layout.loot.RING.values()]
#        name            picture     anchor       offset          size          draw order
STRIP = .720                                                           # how wide the compass is
MARKS_Y = -.062                                                        # the marks on it are in the line of the letters
CARDS = [("Scope",       "Scope",    (0, 0),   (0., -DROP),  (2.800, 1.400), -5),  # what you see round the edge of a telescope: its middle is where you aim, and it hangs over every side of the screen
         ("Vitals",      "Vitals",   (0, -1),  (0., loop_layout.HEALTH_Y), (loop_layout.HEALTH[0] + .016, loop_layout.HEALTH[1] + .016), 0),   # your health, in the middle at the bottom
         ("Blood",       "Blood",    (0, -1),  (0., loop_layout.HEALTH_Y), loop_layout.HEALTH, 1),
         ("Air",         "Bone",     (0, -1),  (0., loop_layout.AIR_Y), loop_layout.AIR, 1),   # breath, only when it is running out
         ("Ammo",        "AmmoPanel", (1, -1), (-.130, .077), (.160, .054), 0),   # what is in the gun you are holding, and what you have left for it
         ("Loaded1",     "Digits",   (1, -1),  (-.154, .077), (.0246, .040), 2),
         ("Loaded",      "Digits",   (1, -1),  (-.133, .077), (.0246, .040), 2),
         ("Spare1",      "Digits",   (1, -1),  (-.088, .077), (.0185, .030), 2),
         ("Spare0",      "Digits",   (1, -1),  (-.072, .077), (.0185, .030), 2),
         ("Plate",       "PlateHeld", (1, -1), (-.195, .254), (.290, .062), 0),   # its name and its picture
         ("GunName",     "GunNames", (1, -1),  (-.255, .254), (.150, .050), 1),
         ("Gun",         "Gun_Rifle", (1, -1), (-.116, .254), (.118, .0369), 1),
         ("Other",       "PlateOther", (1, -1), (-.195, .180), (.290, .062), 0),   # the gun you aren't holding: its key, its cartridges, its picture
         ("OtherKey",    "Numbers",  (1, -1),  (-.312, .180), (.034, .034), 1),
         ("OtherN1",     "Digits",   (1, -1),  (-.235, .180), (.0185, .030), 2),
         ("OtherN0",     "Digits",   (1, -1),  (-.219, .180), (.0185, .030), 2),
         ("OtherGun",    "Gun_Rifle", (1, -1), (-.116, .180), (.118, .0369), 1),
         ("Compass",     "Compass",  (0, 1),   (0., -.070),  (STRIP, .050), 0),
         ("Needle",      "Needle",   (0, 1),   (0., -.100),  (.018, .012), 1),    # straight ahead
         ("Exit",        "Diamond",  (0, 1),   (0., MARKS_Y), (.024, .024), 1),
         ("Place",       "Places",   (1, 1),   (-.230, -.056), (.360, .045), 0),
         ("Dot",         "Dot",      (0, 0),   (0., -DROP),  (.022, .022), 0),
         ("Struck",      "Struck",   (0, 0),   (0., -DROP),  (.060, .060), 3),   # you hurt something: the top half of its picture, or killed it: the bottom
         ("Slots",       "Slots",    (0, -1),  loop_layout.LAMP,  (.084, .084), 0),   # your lantern, beside your health
         ("LampLit",     "LampLit",  (0, -1),  loop_layout.LAMP, (.084, .084), 1),
         ("Hint",        "Hint",     (0, 0),   (0., -.33),   (.300, .034), 0)]
PANEL = ("Ammo", "Loaded1", "Loaded", "Spare1", "Spare0", "Plate", "GunName", "Gun")
PLATES, LOWER = ("Plate", "GunName", "Gun"), -.074                     # with a pistol in each hand: the second one's name goes where the other gun's was, and its cartridges stay at the right
BESIDE = -loop_layout.SECOND                                           # how far to the left the first one's cartridges are
CARDS += [("Also" + n, pic, at, (x + (0. if n in PLATES else BESIDE), y), size, order) for n, pic, at, (x, y), size, order in CARDS if n in PANEL]
BASE = CARDS
CARDS = BASE + loop_layout.CARDS                                       # the pack, prompts and what you found


GUN_NAMES = 16                                                         # rows in the picture of gun names, in guns.ORDER


HIT, KILL = .22, .55                                                   # how long the mark for each stays, seconds


def struck(age, kill):
    """How big the mark is this long after, as a share of its size, or None once it has gone. It starts wide and snaps in; a kill is bigger."""
    if age >= (KILL if kill else HIT):
        return None
    return (1.3 if kill else 1.) * (1. + .45 * (1. - smooth(age / .09)))


def digit(n):
    """Which slice of the Digits picture shows n, as left, top, width, height."""
    return (n % 10 / 10., 0., .1, 1.)


def compass(yaw):
    """The slice of the strip to show. North is Unreal's -Y, so facing +X (yaw 0) is east."""
    return (((yaw + 90. - SPAN / 2) % 360.) / 360., 0., SPAN / 360., 1.)


def exit_mark(yaw, dx, dy):
    """How far left or right of centre the way out is on the compass, in screen heights; stops at the ends of the strip."""
    off = (math.degrees(math.atan2(dy, dx)) - yaw + 180.) % 360. - 180.
    return max(-.48 * STRIP, min(.48 * STRIP, off / SPAN * STRIP))


def place(level, x, y=0., z=0.):
    if level == "Surface":
        return 0
    part = loop_layout.loot.place(x / 100., y / 100., z / 100.)
    named = (loop_layout.loot.TUNNELS, loop_layout.loot.STATION, loop_layout.loot.EXCHANGE, loop_layout.loot.VAULT) + tuple(loop_layout.loot.PART.values())
    if part in named:
        return 4 + named.index(part)
    return 2 if x < -900. else 3 if x > 6100. else 1


SMALL = .70                                                            # how big everything you see while playing is drawn, against the sizes in CARDS. The panels, the dot and the telescope stay as they are
LINES = {"Prompt", "PromptKey", "Bar", "BarBack", "Hint", "HintKey"}   # these are near the middle: they shrink where they stand


def on_screen(card, size=None, shift=(0., 0.), aspect=16 / 9.):
    """Centre and size of a card in screen heights from the middle, x right, y up."""
    name, _, (ax, ay), (ox, oy), s, _ = card
    w, h = size or s
    k = SMALL if ax or ay or name in LINES else 1.
    return ax * aspect / 2 + (ox + shift[0]) * k, ay / 2 + (oy + shift[1]) * (k if ax or ay else 1.), w * k, h * k
