"""Where the menu's camera, people and lights go. Plain numbers, no Unreal, shared with the previews and the tests. Places in cm, turns in degrees."""
import math

SEE, FAR, TALL = 51., 395., 2 * 395. * math.tan(math.radians(51. / 2)) * 9 / 16   # field of view, how far off people stand, how much height you see there
#              camera x, y, z          pitch, yaw
VIEW = {"Surface": ((-750., -60., 104.), (3.5, 3.5)), "LanternRow": ((-340., 40., 104.), (3.5, 1.5))}
STAND = {"main": [-.178], "delvers": [-.067], "choose": [-.52, 0., .52], "requests": []}   # across the screen, in screen heights from the middle
WHO = ("baker", "marine", "explorer")
KEY, RIM = 3.6, 9.                                                     # candela


def across(level, side, near=0.):
    """A spot on the ground: side = screen heights from the middle, near = cm towards the camera."""
    (x, y, _), (_, yaw) = VIEW[level]
    a, d, s = math.radians(yaw), FAR - near, side * TALL * (FAR - near) / FAR
    return x + math.cos(a) * d - math.sin(a) * s, y + math.sin(a) * d + math.cos(a) * s


def key(level, side, near=0.):
    """The warm light on somebody: up, towards the camera and to its left."""
    x, y = across(level, side - .42, near + 150.)
    return x, y, 235.


def rim(level, side):
    """The cold one behind them, which cuts them out from the background."""
    x, y = across(level, side + .30, -140.)
    return x, y, 250.


def on_screen(x, y, w, h, aspect):
    """A box from the 1600 x 900 designs, as centre and size in screen heights. On narrower screens it all shrinks to fit."""
    k = min(1., aspect / (16 / 9.)) / 900.
    return (x + w / 2. - 800.) * k, (450. - y - h / 2.) * k, w * k, h * k


def state(screen, who, own, taken, sel):
    """Which entry of Menu.json to show."""
    bits = "".join("1" if t else "0" for t in taken)
    return screen + "/" + {"main": who + ":" + bits, "choose": who, "delvers": own + ":" + who, "requests": "%d:%s" % (sel, bits)}[screen]
