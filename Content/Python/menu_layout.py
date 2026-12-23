"""Where the menu's camera, people and lights go. Plain numbers, no Unreal, shared with the previews and the tests. Places in cm, turns in degrees."""
import math

SEE, FAR, TALL = 51., 395., 2 * 395. * math.tan(math.radians(51. / 2)) * 9 / 16   # field of view, how far off people stand, how much height you see there
#              camera x, y, z          pitch, yaw
VIEW = {"Surface": ((-750., -60., 104.), (3.5, 3.5)), "LanternRow": ((-340., 40., 104.), (3.5, 1.5))}
STAND = {"main": [-.178], "delvers": [-.067], "choose": [-.52, 0., .52], "requests": [], "loadout": []}   # across the screen, in screen heights from the middle
WHO = ("baker", "marine", "explorer")
CARDS = 24                                                             # pictures the menu can have up at once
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


def loadout(screens, order, owned, kit, above):
    """The loadout screen: each gun's tile in one of three pictures (not yours, yours, coming with you)."""
    where = "a" if above else "b"
    pick = [2 if n in kit else 1 if n in owned else 0 for n in order]
    base = screens["loadout/0" + where]
    rest = len(base["cards"]) - len(order)                             # the tiles are the last ones
    return {"cards": base["cards"][:rest] + [screens["loadout/%d%s" % (v, where)]["cards"][rest + i] for i, v in enumerate(pick)],
            "spots": [s for s in base["spots"] if s[0].partition(":")[0] != "gun" or above and s[0][4:] in owned]}


def figure(screens, number, x, y, right=False):
    """A number as pictures of its digits, starting at x, or ending there."""
    t = str(max(0, int(number)))
    x -= 11. * len(t) if right else 0.
    return [[c[0], c[1] - 100. * int(d) + x + 11. * i, c[2] + y, c[3], c[4]] for i, d in enumerate(t) for c in [screens["bits/all"]["cards"][int(d)]]]


def yours(screens, screen, shown, order, kept):
    """Adds what depends on you: your money, your reputation, and the guns you have picked."""
    cards = list(shown["cards"])
    if screen in ("main", "delvers", "requests", "loadout"):
        cards += figure(screens, min(99999, kept["money"]), 1510., 24.)
    if screen == "main":
        cards += figure(screens, kept["renown"], 350., 777., True)
        for i, n in enumerate(kept["kit"]):
            k = order.index(n)
            c = screens["bits/all"]["cards"][10 + k]
            cards.append([c[0], c[1] - 20. - 200. * (k % 5) + 1150. + 146. * i, c[2] - 100. - 200. * (k // 5) + 599., c[3], c[4]])
    return {"cards": cards, "spots": shown["spots"]}
