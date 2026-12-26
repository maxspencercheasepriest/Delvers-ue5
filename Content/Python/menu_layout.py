"""Where the menu's camera, people and lights go. Plain numbers, no Unreal, shared with the previews and the tests. Places in cm, turns in degrees."""
import math

import belt
import factions as FA
import loot
import tuning as settings
import trip

SEE, FAR, TALL = 51., 395., 2 * 395. * math.tan(math.radians(51. / 2)) * 9 / 16   # field of view, how far off people stand, how much height you see there
#              camera x, y, z          pitch, yaw
VIEW = {"Surface": ((-750., -60., 104.), (3.5, 3.5)), "LanternRow": ((-340., 40., 104.), (3.5, 1.5))}
STAND = {"main": [-.178], "delvers": [-.067], "choose": [-.52, 0., .52], "requests": [], "loadout": [], "stash": [], "traders": [], "settings": [], "graphics": [], "factions": []}   # across the screen, in screen heights from the middle
WHO = ("baker", "marine", "explorer")
CARDS = 84                                                             # pictures the menu can have up at once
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


def state(screen, who, own, taken, sel, rich=False):
    """Which entry of Menu.json to show. own: the Delvers that are yours. rich: could you pay for this one?"""
    bits = "".join("1" if t else "0" for t in taken)
    if screen == "delvers":
        return "delvers/%s:%s:%d" % ("".join("1" if n in own else "0" for n in WHO), who, rich)
    return screen + "/" + {"main": who + ":" + bits, "choose": who, "requests": "%d:%s" % (sel, bits)}[screen]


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


def yours(screens, screen, shown, order, kept, who=""):
    """Adds what depends on you: your money, your reputation, how often somebody has been down, and the guns you have picked."""
    cards = list(shown["cards"])
    if screen in ("main", "delvers", "requests", "loadout", "stash", "traders", "settings", "graphics", "factions"):
        cards += figure(screens, min(99999, kept["money"]), 1510., 24.)
    if screen == "delvers" and who in WHO and who in kept["delvers"]:
        for i, n in enumerate(kept["delvers"][who]):
            cards += figure(screens, n, 1526., 122. + 2. + 138. + 38. * i, True)
    if screen == "main":
        cards += figure(screens, kept["renown"], 350., 777., True)
        for i, n in enumerate(["Rifle"] if who == "scrapper" else kept["kit"]):
            k = order.index(n)
            c = screens["bits/all"]["cards"][10 + k]
            cards.append([c[0], c[1] - 20. - 200. * (k % 5) + 1150. + 146. * i, c[2] - 100. - 200. * (k // 5) + 599., c[3], c[4]])
    return {"cards": cards, "spots": shown["spots"]}


# ---- the stash, the traders and the settings. Rows, key names and so on are pictures of their own (more.html), moved to where they are wanted
STUFF = loot.NAMES[:len(loot.LOOT)] + [t[0] for t in belt.THINGS]      # what a stash can hold
CHOICES = list(dict.fromkeys(c for p in settings.PICKS for c in p[2]))
MORE = [("item", n, "%ds" % loot.WORTH[loot.NAMES.index(n)]) for n in STUFF] + [("key", settings.LABELS[k], "") for k in settings.ORDER] + [("quality", q, "") for q in CHOICES] \
    + [("bar", "", ""), ("key", "Press a key", ""), ("word", "Nothing in it yet", ""), ("word", "More, on the next page", "")]
GRID = lambda i: (30., 82. + 66. * i) if i < 5 else (770., 82. + 66. * (i - 5))   # where each graphics setting is on its panel
BAR, PRESS, EMPTY, NEXT = (len(MORE) - 4 + i for i in range(4))
ROWS, COLUMNS = 10, 2                                                  # of the stash that fit on a page
_pack = lambda room, cost: {"name": "%s pack" % ("Bigger" if room == 16 else "Biggest"), "what": "Room for %d" % room, "price": cost, "img": "Items/%s_pack" % ("Bigger" if room == 16 else "Biggest")}
TILES = [dict(id="bandage", c=0, r=0, img="Items/Clean_bandage", name="Bandage", what="Stops the worst of it", price=trip.BANDAGE_COST), dict(id="medkit", c=0, r=1, img="Items/Medkit", name="Medkit", what="Good as new, if you can stay still for it", price=belt.PRICE[belt.MEDKIT]),
         dict(id="tonic", c=0, r=2, img="Items/Tonic", name="Tonic", what="Run for half a minute and never tire", price=belt.PRICE[belt.TONIC]),
         dict(id="pack", c=1, r=0, img="Items/Bigger_pack", kinds=[_pack(*trip.PACKS[0]), _pack(*trip.PACKS[1]), {"name": "Pack", "what": "Nothing bigger is made", "price": 0, "img": "Items/Biggest_pack"}]), dict(id="key", c=1, r=1, img="Items/Key", name="Key", what="Opens one lock. The best things are behind locks", price=belt.PRICE[belt.KEY]),
         dict(id="dynamite", c=1, r=2, img="Items/Dynamite", name="Dynamite", what="Not a thing to sell by post", price=0, only=1), dict(id="guns", c=2, r=0, img="Rifle", name="Guns", what="Across the square from the apothecary. Press E at the counter to see what they have", price=0, only=1)]


def more(screens, i, x, y, wide=None):
    """One of the MORE pictures with its corner at x, y. wide squeezes it: how much of its width to show."""
    c = screens["more/all"]["cards"][i]
    return [c[0], c[1] - 100. + x, c[2] - 100. + y, c[3] if wide is None else max(.5, c[3] * wide), c[4]]


def stash(screens, kept, rows, page, above):
    """rows: [(name, how many)]."""
    base = screens["stash/" + ("a" if above else "b")]
    cards, spots = list(base["cards"]), list(base["spots"])
    each = ROWS * COLUMNS
    pages = max(1, -(-len(rows) // each))
    page %= pages
    for j, (name, many) in enumerate(rows[page * each:(page + 1) * each]):
        x, y = 420. + 558. * (j // ROWS), 212. + 52. * (j % ROWS)
        cards.append(more(screens, STUFF.index(name), x, y))
        cards += figure(screens, min(99, many), x + 412., y + 11.)
        if above:
            spots.append(["lift:" + name, x, y, 530., 50.])
    if not rows:
        cards.append(more(screens, EMPTY, 420., 220.))
    if pages > 1:
        cards.append(more(screens, NEXT, 420., 747.))
        spots.append(["page:%d" % ((page + 1) % pages), 412., 734., 240., 42.])
    for i, n in enumerate([kept["bandages"]] + kept["belt"]):
        cards += figure(screens, n, 318., 190. + 2. + 124. + 52. * i + 11., True)
    return {"cards": cards, "spots": spots}


def traders(screens, kept, above):
    """Each tile as it is for you: for sale, too dear, or no room for another."""
    room = [r for r, _ in trip.PACKS]
    p = sum(kept["room"] >= r for r in room)
    where = "a" if above else "b"
    have = {"bandage": (kept["bandages"], trip.CARRY), "medkit": (kept["belt"][belt.MEDKIT], belt.MOST[belt.MEDKIT]), "tonic": (kept["belt"][belt.TONIC], belt.MOST[belt.TONIC]), "key": (kept["belt"][belt.KEY], belt.MOST[belt.KEY])}
    base = screens["traders/0%d%s" % (p, where)]
    rest = len(base["cards"]) - len(TILES)
    cards, spots = base["cards"][:rest], [s for s in base["spots"] if not s[0].startswith("buy:")]
    for i, g in enumerate(TILES):
        price = g["kinds"][p]["price"] if "kinds" in g else g["price"]
        v = 2 if g["id"] in have and have[g["id"]][0] >= have[g["id"]][1] else 1 if price > kept["money"] else 0
        this = screens["traders/%d%d%s" % (v, p, where)]
        cards.append(this["cards"][rest + i])
        spots += [s for s in this["spots"] if s[0] == "buy:" + g["id"]]
        if g["id"] in have:
            cards += figure(screens, have[g["id"]][0], 390. + 398. * g["c"] + 18. + 324., 218. + 178. * g["r"] + 14., True)
    return {"cards": cards, "spots": spots}


def faction(screens, kept, above):
    """The three factions: a bar for how you stand, what is unlocked, what you have that they want, and whose colours you wear. The tiles are the last cards: three unlocks, a button and a bar for each."""
    where = "a" if above else "b"
    base = screens["factions/0" + where]
    each = len(FA.NEEDS) + 2
    rest = len(base["cards"]) - each * len(FA.ALL)
    cards, spots = base["cards"][:rest], list(base["spots"])
    for i, (side, f) in enumerate(FA.ALL.items()):
        have, x = kept["standing"].get(side, 0), 390. + 398. * i
        at = rest + each * i
        for k, need in enumerate(FA.NEEDS):
            cards.append(screens["factions/%d%s" % (have >= need, where)]["cards"][at + k])
        cards.append(screens["factions/%d%s" % (2 if kept["colours"] == side else 0, where)]["cards"][at + each - 2])
        if have:
            c = base["cards"][at + each - 1]
            cards.append([c[0], c[1], c[2], c[3] * min(1., have / float(FA.NEEDS[-1])), c[4]])
        cards += figure(screens, have, x + 348., 122. + 122., True)
        for k, (name, _) in enumerate(f.wants):
            y, many = 122. + 476. + 36. * k, kept["stash"].get(name, 0)
            cards += figure(screens, min(99, many), x + 348., y + 5., True)
            if above and many and have < FA.MOST:
                spots.append(["give:%s:%d" % (side, k), x + 14., y - 1., 346., 36.])
    return {"cards": cards, "spots": spots}


def setting(screens, s, waiting):
    """s: a settings.Settings. waiting: the action whose new key it is waiting for, or None."""
    base = screens["settings/all"]
    cards = list(base["cards"])
    for i, (n, (least, most, _)) in enumerate(settings.SLIDES.items()):
        cards.append(more(screens, BAR, 40. + 2. + 264., 190. + 2. + 82. + 82. * i + 14., (getattr(s, n) - least) / float(most - least)))
    for i, (a, _, _) in enumerate(settings.ACTIONS):
        x, y = 690. + 2. + 30. + 414. * (i // 10), 122. + 2. + 110. + 52. * (i % 10)
        cards.append(more(screens, PRESS if a == waiting else len(STUFF) + settings.ORDER.index(s.keys[a]), x + 216., y + 11.))
    return {"cards": cards, "spots": base["spots"]}


def graphics(screens, s):
    base = screens["graphics/all"]
    cards = list(base["cards"])
    for i, (n, _, can, _) in enumerate(settings.PICKS):
        x, y = GRID(i)
        cards.append(more(screens, len(STUFF) + len(settings.ORDER) + CHOICES.index(can[s.picks[n]]), 42. + x + 282., 124. + y + 8.))
    return {"cards": cards, "spots": base["spots"]}
