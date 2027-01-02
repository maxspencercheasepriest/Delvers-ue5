"""Where the menu's camera, people and lights go. Plain numbers, no Unreal, shared with the previews and the tests. Places in cm, turns in degrees."""
import math

import belt
import bounty
import factions as FA
import loot
import perks as P
import tuning as settings
import trip
import versus

SEE, FAR, TALL = 51., 395., 2 * 395. * math.tan(math.radians(51. / 2)) * 9 / 16   # field of view, how far off people stand, how much height you see there
#              camera x, y, z          pitch, yaw
VIEW = {"Surface": ((-750., -60., 104.), (3.5, 3.5)), "LanternRow": ((-340., 40., 104.), (3.5, 1.5))}
STAND = {"main": [-.178], "delvers": [-.067], "choose": [-.52, 0., .52], "requests": [], "loadout": [], "stash": [], "traders": [], "settings": [], "graphics": [], "perks": [], "factions": [], "together": [], "pause": [], "leave_trip": [], "leave_game": []}   # across the screen, in screen heights from the middle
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


def state(screen, who, taken, sel):
    """Which entry of Menu.json to show."""
    bits = "".join("1" if t else "0" for t in taken)
    who = "scrapper" if who.startswith("scrapper") else who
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
    if screen in ("main", "delvers", "perks", "requests", "loadout", "stash", "traders", "settings", "graphics", "factions", "together"):
        cards += figure(screens, min(99999, kept["money"]), 1510., 24.)
    if screen == "main":
        cards += figure(screens, kept["renown"], 350., 777., True)
        for i, n in enumerate(["Rifle"] if who.startswith("scrapper") else kept["kit"]):
            k = order.index(n)
            c = screens["bits/all"]["cards"][10 + k]
            cards.append([c[0], c[1] - 20. - 200. * (k % 5) + 1150. + 146. * i, c[2] - 100. - 200. * (k // 5) + 599., c[3], c[4]])
    if screen in ("main", "requests"):                                 # who there is a price on: the pieces are in bounty.html, the narrow ones first
        c = screens["bounty/all"]["cards"][bounty.KINDS.index(kept["wanted"]) + (len(bounty.ALL) if screen == "requests" else 0)]
        x, y = (872., 150.) if screen == "main" else (1040., 624.)
        cards.append([c[0], c[1] - 100. + x, c[2] - 100. + y, c[3], c[4]])
    return {"cards": cards, "spots": shown["spots"]}


# ---- who you have, and what they have learnt. The rows and names are pictures of their own (people.html), moved to where they are wanted
ROW = [(n, q, on) for n in WHO for q in ("main", "yours", "hire") for on in (0, 1)] + [(n, "", on) for n in ("scrapper", "new") for on in (0, 1)]
BIG_NAMES = ["The Baker", "The Marine", "The Explorer"] + P.NAMES


def piece(screens, i, x, y):
    c = screens["people/all"]["cards"][i]
    return [c[0], c[1] - 100. + x, c[2] - 100. + y, c[3], c[4]]


def big(screens, who, x, y, middle=False):
    """Somebody's name, large. middle: in capitals, in the middle of 420."""
    i = 3 + int(who[8:]) if who.startswith("scrapper") else WHO.index(who)
    return piece(screens, len(ROW) + len(P.NAMES) + (len(BIG_NAMES) if middle else 0) + i, x, y)


def bar(screens, x, y, wide, much):
    """How far along something is, wide being all of it."""
    c = screens["more/all"]["cards"][BAR]
    return [c[0], x, y, max(.5, wide * min(1., much)), 8.]


def delvers(screens, t, who, main, above):
    """t: a trip.Trip. who: the one you are looking at, or "new". main: your main Delver."""
    k = t.kept
    q = t.person(who)
    known = "scrapper" if who.startswith("scrapper") else who
    how = "main" if known not in WHO or who == main else "yours" if who in k["delvers"] else "rich" if k["money"] >= trip.HIRE[who] else "poor"
    shown = screens["delvers/%s:%s" % (known, how)]
    cards, spots = list(shown["cards"]), [s for s in shown["spots"] if above or s[0].partition(":")[0] not in ("send", "main", "hire", "recruit", "sack")]
    rows = [main] + ["scrapper%d" % o["id"] for o in k["scrappers"]] + (["new"] if len(k["scrappers"]) < P.SCRAPPERS else [])
    rows += sorted((n for n in WHO if n != main), key=lambda n: n not in k["delvers"])
    for i, n in enumerate(rows):
        x, y = 64., 236. + 69. * i
        hand = n.startswith("scrapper")
        cards.append(piece(screens, ROW.index(("scrapper" if hand else n, "" if hand or n == "new" else "main" if n == main else "yours" if n in k["delvers"] else "hire", int(n == who))), x, y))
        spots.append(["pick:" + n, x, y, 372., 66.])
        if hand:
            cards.append(piece(screens, len(ROW) + int(n[8:]), x + 72., y + 6.))
        if hand or n in k["delvers"] or n == main:
            cards += figure(screens, P.level(t.person(n)["xp"])[0], x + 362., y + 36., True)
    if how in ("main", "yours") and q:
        if who.startswith("scrapper"):
            cards.append(big(screens, who, 1074., 156.))
        for i, n in enumerate([P.level(q["xp"])[0], P.points(q)] + list(k["delvers"].get(who, [0, 0]) if who in WHO else q["been"])):
            cards += figure(screens, n, 1526., 122. + 2. + 138. + 38. * i, True)
    return {"cards": cards, "spots": spots}


#        what each perk's tile shows: lines on a 48 x 48 square
ICONS = {"wind": "M6 18h24a6 6 0 1 0-6-6M6 26h32a6 6 0 1 1-6 6M6 34h16a5 5 0 1 1-5 5", "hands": "M12 26V14a3 3 0 0 1 6 0v10V9a3 3 0 0 1 6 0v15V11a3 3 0 0 1 6 0v14V16a3 3 0 0 1 6 0v14c0 8-5 12-12 12s-9-4-14-13c-1-3 2-5 4-3zM40 8l4-4M42 14h4", "quiet": "M8 20v8h7l10 8V12L15 20zM33 19l10 10M43 19L33 29",
         "swim": "M4 32q5-5 10 0t10 0t10 0t10 0M4 40q5-5 10 0t10 0t10 0t10 0M12 25l10-9l10 8M22 16l-7-4M36 12a4 4 0 1 0 .1 0", "binder": "M8 30L30 8l10 10L18 40zM17 21l10 10M22 16l10 10M20 26h.1M24 22h.1M24 28h.1", "steady": "M24 6v10M24 32v10M6 24h10M32 24h10M24 12a12 12 0 1 0 .1 0M24 23h.1",
         "mule": "M14 16h20a4 4 0 0 1 4 4v20H10V20a4 4 0 0 1 4-4zM18 16v-4a6 6 0 0 1 12 0v4M10 27h28M20 27v5h8v-5", "healer": "M10 38L36 12M36 12a4 4 0 1 1 4-4l-4 4zM8 22c6-8 10 4 16-4M20 40c4-8 12 0 18-8", "picks": "M14 22V15a8 8 0 0 1 16 0v7M10 22h24v18H10zM22 29v5M38 8l4 4L36 18", "thick": "M24 6l15 5v11c0 10-6 16-15 20C15 38 9 32 9 22V11zM18 23l5 5l8-10",
         "mends": "M24 40C8 30 6 20 10 14c4-5 11-4 14 2c3-6 10-7 14-2c4 6 2 16-14 26zM24 20v12M18 26h12", "notyet": "M14 34v-5c-5-3-6-8-6-11C8 10 15 6 24 6s16 4 16 12c0 3-1 8-6 11v5zM18 19h.1M30 19h.1M20 34v7M24 34v7M28 34v7",
         "soles": "M12 8h10v16c6 4 16 4 18 10v4H12zM12 32h28M6 44h34", "coat": "M18 8l6 5l6-5l8 6l-4 26H14L10 14zM24 13v27M19 22h.1M19 30h.1", "rag": "M6 20h26v8H6zM32 18l6 6l-6 6M12 14c6-6 12 4 18-2M12 34c6 6 12-4 18 2",
         "pouches": "M10 18h12v18H10zM26 18h12v18H26zM10 24h12M26 24h12M13 18v-6M19 18v-6M29 18v-6M35 18v-6", "drill": "M24 8a16 16 0 1 1-14 8M10 8v8h8M24 16v9l6 4", "hot": "M24 6c2 8 12 12 12 22a12 12 0 0 1-24 0c0-6 4-8 5-13c4 2 5 5 5 8c3-4 4-10 2-17z",
         "lungs": "M24 8v16M24 20c-4 0-6 2-6 6M24 20c4 0 6 2 6 6M18 16C10 18 8 30 8 38c6 3 10 0 10-4zM30 16c8 2 10 14 10 22c-6 3-10 0-10-4z", "feet": "M20 8h9v14c5 3 12 3 13 9v5H20zM6 14h9M4 22h11M8 30h7", "knife": "M8 40l10-10M14 26l8 8M20 28C26 18 34 10 42 6c-2 10-9 18-18 26z"}
SIDES = list(FA.ALL)                                                  # the last three columns of the mystic's tiles, a faction to each
LESSONS = [dict(id=p[0], name=p[1], what=p[2], cost=p[3], need="Your level %d" % p[4], c=i % 4, r=i // 4, icon=ICONS[p[0]], colour="") for i, p in enumerate(P.ALL)] \
    + [dict(id=u[0], name=u[1], what=u[2], cost=P.SIDE_COST[r], need="Standing %d" % FA.NEEDS[r], c=4 + c, r=r, icon=ICONS.get(u[0], ICONS["steady"]), colour="#%02x%02x%02x" % FA.ALL[n].colour) for c, n in enumerate(SIDES) for r, u in enumerate(FA.ALL[n].unlocks)]
SAYS = ("locked", "dear", "teach", "has", "fresh")                     # the ways a tile can look: trip.offer's words


def lessons(screens, t, who, above):
    """The mystic's screen, for whoever you are looking at."""
    where, k, q = "a" if above else "b", t.kept, t.person(who)
    say = [SAYS.index(t.offer(who, p["id"])) for p in LESSONS]
    base = screens["perks/0" + where]
    rest = len(base["cards"]) - len(LESSONS)                           # the tiles are the last ones
    cards = base["cards"][:rest] + [screens["perks/%d%s" % (v, where)]["cards"][rest + i] for i, v in enumerate(say)]
    spots = [s for s in base["spots"] if s[0][:5] != "perk:" or above and say[[p["id"] for p in LESSONS].index(s[0][5:])] in (2, 4)]
    (n, far, more_), (m, on, left) = P.level(q["xp"]), P.level(k["yours"], True)
    cards.append(big(screens, who, 66., 204.))
    for y, v in ((260., n), (314., more_), (344., P.points(q)), (420., m), (474., left), *((600. + 30. * i, v) for i, v in enumerate(k["came"]))):
        cards += figure(screens, v, 334., y, True)
    return {"cards": cards + [bar(screens, 67., 297., 270., far), bar(screens, 67., 457., 270., on)], "spots": spots}


# ---- the stash, the traders and the settings. Rows, key names and so on are pictures of their own (more.html), moved to where they are wanted
STUFF = loot.NAMES[:len(loot.LOOT)] + [t[0] for t in belt.THINGS]      # what a stash can hold
CHOICES = list(dict.fromkeys(c for p in settings.PICKS for c in p[2]))
MORE = [("item", n, "%ds" % loot.WORTH[loot.NAMES.index(n)]) for n in STUFF] + [("key", settings.LABELS[k], "") for k in settings.ORDER] + [("quality", q, "") for q in CHOICES] \
    + [("bar", "", ""), ("key", "Press a key", ""), ("word", "Nothing in it yet", ""), ("word", "More, on the next page", "")]
LEFT = len(settings.PICKS) - 9                                         # the last nine go down the right
GRID = lambda i: (30., 82. + 62. * i) if i < LEFT else (770., 82. + 62. * (i - LEFT))   # where each graphics setting is on its panel
BAR, PRESS, EMPTY, NEXT = (len(MORE) - 4 + i for i in range(4))
ON_BELT = [("Bandages", "Clean_bandage", -1), ("Dynamite", "Dynamite", belt.DYNAMITE), ("Medkits", "Medkit", belt.MEDKIT), ("Tonics", "Tonic", belt.TONIC), ("Keys", "Key", belt.KEY), ("Bear traps", "Bear_trap", belt.TRAP), ("Parasites", "Parasite", belt.PARASITE), ("Weapon", "Cavalry_sabre", "blade")]   # beside your stash: name, picture, which of belt.THINGS
BELT_STEP = 33.
KEYS_DOWN = -(-len(settings.ACTIONS) // 2)                             # how many keys to a column on the settings screen, and how far apart
KEY_STEP = 520 // KEYS_DOWN
ROWS, COLUMNS = 10, 2                                                  # of the stash that fit on a page
_pack = lambda room, cost: {"name": "%s pack" % ("Bigger" if room == 16 else "Biggest"), "what": "Room for %d" % room, "price": cost, "img": "Items/%s_pack" % ("Bigger" if room == 16 else "Biggest")}
TILES = [dict(id="bandage", c=0, r=0, img="Items/Clean_bandage", name="Bandage", what="Stops the worst of it", price=trip.BANDAGE_COST), dict(id="medkit", c=0, r=1, img="Items/Medkit", name="Medkit", what="Good as new, if you can stay still for it", price=belt.PRICE[belt.MEDKIT]),
         dict(id="tonic", c=0, r=2, img="Items/Tonic", name="Tonic", what="Run for half a minute and never tire", price=belt.PRICE[belt.TONIC]),
         dict(id="pack", c=1, r=0, img="Items/Bigger_pack", kinds=[_pack(*trip.PACKS[0]), _pack(*trip.PACKS[1]), {"name": "Pack", "what": "Nothing bigger is made", "price": 0, "img": "Items/Biggest_pack"}]), dict(id="key", c=1, r=1, img="Items/Key", name="Key", what="Opens one lock. The best things are behind locks", price=belt.PRICE[belt.KEY]),
         dict(id="dynamite", c=1, r=2, img="Items/Dynamite", name="Dynamite", what="Not sold by post, nor are traps and blades. Ask the outfitter in the square", price=0, only=1), dict(id="guns", c=2, r=0, img="Rifle", name="Guns", what="Across the square from the apothecary. Press E at the counter to see what they have", price=0, only=1)]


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
    for i, (_, _, k) in enumerate(ON_BELT):
        n = kept["bandages"] if k == -1 else sum(kept["belt"][b] for b in belt.MELEE) if k == "blade" else kept["belt"][k]
        cards += figure(screens, n, 318., 190. + 2. + 124. + BELT_STEP * i + 3., True)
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


def setting(screens, s, waiting, paused=False):
    """s: a settings.Settings. waiting: the action whose new key it is waiting for, or None. paused: from the Esc menu, so without the rest of the menu along the top."""
    base = screens["settings/paused" if paused else "settings/all"]
    cards = list(base["cards"])
    for i, (n, (least, most, _)) in enumerate(settings.SLIDES.items()):
        cards.append(more(screens, BAR, 40. + 2. + 264., 190. + 2. + 82. + 82. * i + 14., (getattr(s, n) - least) / float(most - least)))
    for i, (a, _, _) in enumerate(settings.ACTIONS):
        x, y = 690. + 2. + 30. + 414. * (i // KEYS_DOWN), 122. + 2. + 110. + KEY_STEP * (i % KEYS_DOWN)
        cards.append(more(screens, PRESS if a == waiting else len(STUFF) + settings.ORDER.index(s.keys[a]), x + 216., y + (KEY_STEP - 30) // 2))
    return {"cards": cards, "spots": base["spots"]}


def graphics(screens, s, paused=False, rate=0):
    """rate: frames a second, as it is now."""
    base = screens["graphics/paused" if paused else "graphics/all"]
    cards = list(base["cards"])
    for i, (n, _, can, _) in enumerate(settings.PICKS):
        x, y = GRID(i)
        cards.append(more(screens, len(STUFF) + len(settings.ORDER) + CHOICES.index(can[s.picks[n]]), 42. + x + 282., 124. + y + 8.))
    cards += figure(screens, min(999, rate), 1106., 152.) if rate else []
    return {"cards": cards, "spots": base["spots"]}


# ---- playing with others. What is typed, who is there and what went wrong are pictures of their own (together/bits), moved to where they are wanted
TEAM_COLOURS = ("#a8392c", "#4f7ea8", "#6d8f4a", "#d6a24a")
NOTES = {"tail": "This is your Tailscale address. Nothing else has to be set up.", "home": "Tailscale isn't running on this computer, so only computers in the same house can join.", "none": "This computer isn't on any network.",
         "typing": "", "asking": "Asking the host to let you in.", "slow": "No answer yet. Check that the host has pressed Host a match, that the address is right, and that Tailscale is on.",
         "wrong": "That isn't a whole address. One looks like 100.101.102.103", "full": "That match is full.", "version": "You and the host have different versions of the game. You both need the same one.",
         "stopped": "The host has stopped.", "lost": "The host can't be reached any more.", "taken": "Another copy of the game on this computer is already hosting.", "broken": "This computer wouldn't open a connection. Send Claude Saved/LanternRow-error.txt", "in": "The host is at this address."}
TOGETHER = [("digit", c) for c in "0123456789."] + [("digit", "|")] + [("note", t) for t in NOTES.values()] + [(k, "The host" if not i else "Player %d" % (i + 1)) for k in ("name", "you") for i in range(versus.TEAMS * versus.SIZE)] \
    + [("where", "In the square"), ("where", "In the Delve"), ("where", "Killed"), ("where", "You"), ("where", "Waiting to go down")]
_digits, _notes = 12, 12 + len(NOTES)


def together(screens, q):
    """q: what together.Session.shown() says."""
    base, bits, most = screens["together/" + q["mode"]], screens["together/bits"]["cards"], versus.TEAMS * versus.SIZE
    cards, spots = list(base["cards"]), [s for s in base["spots"] if s[0]]
    def bit(i, x, y):
        c = bits[i]
        cards.append([c[0], c[1] - 100. + x, c[2] - 100. + y, c[3], c[4]])
    x = 40. + 30. + 16.
    for c in q["address"].partition(":")[0] + ("|" if q["mode"] == "off" else ""):
        bit("0123456789.|".index(c), x - (7. if c == "." else 0.), 190. + 2. + (252. if q["mode"] == "off" else 112.) + 6.)
        x += 12. if c == "." else 24.
    if NOTES.get(q["note"]):
        bit(_digits + list(NOTES).index(q["note"]), 72., 192. + (416. if q["mode"] == "off" else 192.))
    row = [0] * versus.TEAMS
    for who, team in sorted(q["who"].items()):
        x, y = 690. + 2. + 30. + 205. * team + 14., 122. + 2. + 104. + 60. + 90. * row[team]
        row[team] += 1
        bit(_notes + who + (most if who == q["me"] else 0), x, y)
        bit(_notes + 2 * most + q["where"].get(who, 0), x, y + 28.)
    if q.get("queue"):                                                 # some wait to go down together
        many, need, left, me = q["queue"]
        line = screens["together/line"]
        cards += line["cards"][:2 if me else 1] + figure(screens, many, 690. + 274., 789., True) + figure(screens, need, 690. + 306., 789.) + figure(screens, left, 690. + 274., 819., True)
        spots = [s for s in spots if s[0] != "deploy"] + line["spots"] if me else spots
    return {"cards": cards, "spots": spots}
