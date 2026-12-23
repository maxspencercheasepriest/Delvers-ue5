"""What people left behind, where it is, and who wants it back. The table is Core/DelveLoot.h's. Plain numbers, no Unreal; places are metres."""
import math
import random

import districts

HOMES, PUB, SHOPS, WORKS, PIT, CATHEDRAL, GRAVEYARD, CANAL, TUNNELS, STATION, EXCHANGE, VAULT, TERRACES, INFIRMARY, GARDENS = (1 << i for i in range(15))
#        name                      worth (shillings), room in the pack, rattle (metres on every step), where
LOOT = [("Tin of beef",             4,  .5,  .4, HOMES | PUB | SHOPS), ("Bottle of brandy",       12,  .5,  .9, HOMES | PUB), ("Tin of tea",               9, .25,  .2, HOMES | SHOPS),
        ("Sack of flour",           7,  2.,  0., SHOPS | PUB), ("Jar of honey",           10,  .5,  .5, HOMES | SHOPS), ("Bag of salt",              6,  1.,  0., HOMES | PUB | SHOPS),
        ("Bottle of laudanum",     14, .25,  .5, HOMES | SHOPS), ("Clean bandage",           5, .25,  0., HOMES | SHOPS | CATHEDRAL), ("Surgeon's case",          45, 1.5,  .8, SHOPS | CATHEDRAL),
        ("Wedding ring",           20,  .1,  0., HOMES | GRAVEYARD | TUNNELS), ("Pocket watch",           24,  .1,  .3, HOMES | PUB | WORKS), ("String of pearls",        60,  .1,  .1, HOMES | CATHEDRAL),
        ("Silver spoon",            8,  .1,  .5, HOMES | PUB), ("Gold sovereign",         25,  .1,  .3, HOMES | PUB | CANAL | TUNNELS), ("Mourning brooch",         30,  .1,  0., HOMES | GRAVEYARD),
        ("Family photograph",       2,  .1,  0., HOMES), ("Bundle of letters",       2,  .1,  0., HOMES | PUB), ("Child's toy",              3, .25,  .3, HOMES),
        ("Parish register",        35,  1.,  0., CATHEDRAL), ("Silver chalice",         70,  .5,  .6, CATHEDRAL), ("Altar candlestick",       28,  1.,  .5, CATHEDRAL),
        ("Relic",                 160,  1.,  0., CATHEDRAL | GRAVEYARD), ("Coil of good rope",       6,  1.,  0., WORKS | PIT | CANAL | TUNNELS), ("Lantern glass",            7, .25,  .7, WORKS | SHOPS | HOMES | TUNNELS),
        ("Box of cartridges",      11,  .5,  .5, SHOPS | WORKS | PIT | TUNNELS), ("Lathe tool",             16,  .5,  .6, WORKS), ("Pressure gauge",          18,  .5,  .3, WORKS | PIT),
        ("Engine drawings",        55, .25,  0., WORKS), ("Surveyor's map",         40,  .1,  0., WORKS | PIT | SHOPS | TUNNELS), ("Dead delver's tag",       15,  .1,  .1, PIT | WORKS | CANAL | GRAVEYARD | TUNNELS),
        ("Flask of ichor",         30,  .5,  .5, CANAL | PIT | WORKS | TUNNELS), ("Red-veined ichor",       85,  1.,  0., PIT | CATHEDRAL | TUNNELS), ("Cutting of the growth",   95,  1.,  0., CATHEDRAL | PIT | HOMES | TUNNELS),
        ("Sealed strongbox",      140,  4., 1.5, SHOPS | WORKS | TUNNELS),
        ("Bar of gold",           150,  4.,  .8, VAULT), ("Uncut diamond",         110,  .1,  0., VAULT | EXCHANGE), ("Bearer bonds",           75,  .1,  0., VAULT | EXCHANGE)]
LOOT = [l[:4] + (l[4] | (STATION if l[4] & (HOMES | SHOPS) and "growth" not in l[0] else 0),) for l in LOOT]   # at the station it is all luggage and what the tea room sold
LOOT = [l[:4] + (l[4] | (EXCHANGE if l[4] & (HOMES | PUB | SHOPS) and l[1] >= 9 and "growth" not in l[0] else 0) | (VAULT if l[0] in ("Relic", "String of pearls", "Gold sovereign", "Mourning brooch") else 0),) for l in LOOT]   # nobody at the Exchange kept anything cheap
LOOT = [l[:4] + (l[4] | (TERRACES if l[4] & (HOMES | PUB) and (l[1] <= 14 or l[0] in ("Wedding ring", "Mourning brooch")) else 0),) for l in LOOT]   # nobody in the Terraces had anything worth much, and not much of that
WARDS = ("Bottle of laudanum", "Clean bandage", "Surgeon's case", "Bottle of brandy", "Pocket watch", "Wedding ring", "Family photograph", "Bundle of letters", "Flask of ichor", "Red-veined ichor", "Cutting of the growth")
LOOT = [l[:4] + (l[4] | (INFIRMARY if l[0] in WARDS else 0),) for l in LOOT]   # medicines, what the patients had by them, and what the doctors were studying
BEDS = ("Flask of ichor", "Red-veined ichor", "Cutting of the growth", "Coil of good rope", "Lantern glass", "Jar of honey", "Bottle of brandy", "Silver spoon", "Child's toy", "Tin of tea", "Wedding ring", "Dead delver's tag")
LOOT = [l[:4] + (l[4] | (GARDENS if l[0] in BEDS else 0),) for l in LOOT]   # what grows there, what it was dug with, and what people dropped on a Sunday
NAMES = [l[0] for l in LOOT]
WORTH, ROOM, RATTLE, WHERE = ([l[k] for l in LOOT] for k in (1, 2, 3, 4))
BANDAGE = NAMES.index("Clean bandage")


def also(things):
    """Adds things that are never lying about by chance: quests.py's. They have no price, because nobody else wants them."""
    for name, worth, room, rattle, where in things:
        if name not in NAMES:
            for column, v in zip((NAMES, WORTH, ROOM, RATTLE, WHERE), (name, worth, room, rattle, where)):
                column.append(v)


#            what, how many, pays, reputation: the four on the noticeboard (Art/Menu/src/requests.html), in its order
REQUESTS = [(NAMES.index("Family photograph"), 1, 19, 6), (NAMES.index("Flask of ichor"), 2, 91, 2), (NAMES.index("Tin of beef"), 3, 19, 2), (NAMES.index("Pressure gauge"), 1, 29, 2)]
WANTS = ["A family photograph", "Two flasks of ichor", "Three tins of beef", "A pressure gauge"]
#            what you would call it, seconds to go through, how far the noise carries, how many things it can hold, where it counts as if not by where it stands
SEARCH = {"Wardrobe": ("wardrobe", 2.4, 7., 3, None), "Suitcase_Open": ("suitcase", 1.4, 3., 2, HOMES), "Bed_Iron": ("bed", 1.8, 4., 2, HOMES), "Table": ("table", 1.2, 3., 2, None), "Pram": ("pram", 1.4, 4., 1, HOMES),
          "Crate": ("crate", 2.8, 11., 2, None), "Barrel": ("barrel", 2.2, 9., 1, None), "Workbench": ("workbench", 2., 7., 2, None), "Tools_Dropped": ("tools", 1.4, 6., 1, None), "Coal_Bin": ("coal bin", 2.4, 9., 1, None),
          "Minecart": ("minecart", 2.4, 9., 2, None), "Tomb": ("tomb", 4., 14., 2, None), "Altar": ("altar", 2.6, 4., 3, None), "Bar": ("bar", 2.4, 6., 3, PUB), "Counter": ("counter", 2., 5., 3, SHOPS), "Machine_Lathe": ("lathe", 2., 7., 2, None),
          "Boiler": ("boiler", 3., 12., 2, WORKS), "Tank_Large": ("tank", 3., 12., 2, None), "Ichor_Tank": ("ichor tank", 2.4, 8., 2, None), "Sewer_Pump": ("pump", 2.6, 11., 2, None),
          "St_Trolley": ("luggage trolley", 2.4, 7., 3, None), "St_Luggage_A": ("luggage", 2.2, 6., 2, None), "St_Luggage_B": ("luggage", 2.2, 6., 2, None), "St_Luggage_C": ("luggage", 2.2, 6., 2, None),
          "In_Locker": ("bedside locker", 1.4, 4., 1, None), "In_Cabinet": ("medicine shelves", 2.2, 7., 3, None), "In_Trolley": ("instrument trolley", 1.8, 8., 2, None),
          "In_Specimens": ("specimen jars", 2.6, 9., 2, None), "In_Drawers": ("mortuary drawer", 3., 12., 2, None),
          "Ga_Case": ("plant case", 2.8, 9., 3, None), "Ga_Cupboard": ("tool cupboard", 2., 8., 2, None), "Ga_Bench": ("potting bench", 1.6, 5., 2, None),
          "Ex_Desk": ("broker's desk", 2., 5., 2, None), "Ex_Boxes": ("deposit box", 3.2, 12., 3, None), "Ex_Bullion": ("gold rack", 4., 16., 2, None)}
ALWAYS = {"gold rack": NAMES.index("Bar of gold")}                     # what is never empty, and what is in it
#         what holds only some of what there is around it
ONLY = {kind: [NAMES.index(n) for n in names] for kind, names in {"medicine shelves": ("Bottle of laudanum", "Clean bandage", "Surgeon's case"), "instrument trolley": ("Clean bandage", "Surgeon's case"),
        "specimen jars": ("Flask of ichor", "Red-veined ichor", "Cutting of the growth"), "plant case": ("Flask of ichor", "Red-veined ichor", "Cutting of the growth"),
        "tool cupboard": ("Coil of good rope", "Lantern glass"), "potting bench": ("Coil of good rope", "Lantern glass", "Jar of honey", "Flask of ichor"), "mortuary drawer": ("Wedding ring", "Pocket watch", "Dead delver's tag", "Family photograph")}.items()}
KINDS = sorted({s[0] for s in SEARCH.values()} | {"safe", "medicine cabinet", "steam pump", "body"})   # the last four are loose.py's
LEFT = "things you left"                                               # what you put down is a place to search too


STRONG = (323.8, 173.2, 5.8)                                           # the middle of the bank's vault, and how far its walls are from it


def place(x, y, z):
    """What part of the underground somewhere is."""
    if x > 200. or y > 110.:
        d = districts.of(x, y, z)
        if d == "Exchange":
            return VAULT if math.hypot(x - STRONG[0], y - STRONG[1]) < STRONG[2] else EXCHANGE
        return {"Lowgate": STATION, "Terraces": TERRACES, "Infirmary": INFIRMARY, "Gardens": GARDENS}.get(d, TUNNELS)
    if 54. < x < 66. and -7. < z < 3.:                                 # (right down to the river bed)
        return CANAL
    if z < -3.:                                                        # the pit is open to the sky of The Works; anything else that deep is sewer or mine
        return PIT if -90. < x < -60. and -12.6 < y < 16.6 and z > -9. else TUNNELS
    if x < -9.:
        return WORKS
    if x > 80.:
        return CATHEDRAL if x > 84. and -18.5 < y < 8.5 else GRAVEYARD
    if x < 12. and y < -5. and z < 3.:
        return PUB
    return HOMES if y < -5. or y > 5. or x > 66. else SHOPS            # crates in the road fell off somebody's cart


SPARSE = {TERRACES: .30, INFIRMARY: .35}                                               # how likely each thing is to be there at all, where it isn't the usual .55


def parts(m):
    """Every place to stand in the sound map, by what part of the underground it is in: {part: [places]}. A generator, because it takes a while; worked out once and kept with the map."""
    if getattr(m, "parts", None) is None:
        out = {}
        for i, n in enumerate(m.main_list):
            out.setdefault(place(*m.at[n]), []).append(n)
            if i % 100 == 0:
                yield
        m.parts = out
    return m.parts


def pick(where, r, kind=None):
    """Dear things are rarer."""
    can = ONLY.get(kind) or [i for i in range(len(LOOT)) if WHERE[i] & where]
    return r.choices(can, [1. / (6 + WORTH[i]) for i in can])[0]


class Spot:
    """Somewhere to search."""
    def __init__(self, kind, at, where, seconds, loud, inside):
        self.locked = False                                            # belt.py locks some
        self.kind, self.at, self.where, self.seconds, self.loud, self.inside, self.done = kind, at, where, seconds, loud, inside, False


def spots(layout, sound):
    """Everything in a layout file that can be searched and that you can stand beside."""
    out = []
    with open(layout) as f:
        for line in f:
            q = line.split("\t")
            if q[0] != "mesh" or q[1] not in SEARCH:
                continue
            kind, seconds, loud, _, where = SEARCH[q[1]]
            at = tuple(float(v) / 100. for v in q[2:5])
            n = sound.nearest(at, 2.6)
            if n is None or math.hypot(sound.at[n][0] - at[0], sound.at[n][1] - at[1]) > 2. or abs(sound.at[n][2] - at[2]) > 1.3:
                continue
            part = place(*at)
            here = Spot(kind, at, part if part in (TUNNELS, EXCHANGE, VAULT, TERRACES, INFIRMARY, GARDENS) else where or part, seconds, loud, [])
            if all(math.dist(here.at, o.at) > .9 for o in out):       # a stack of crates is one thing to search
                here.most = SEARCH[q[1]][3]
                out.append(here)
    return out


def fill(places, taken, r):
    """Puts things in them for one trip. Whatever you have been asked for is always down there somewhere, with one to spare."""
    for s in places:
        s.inside, s.done = [ALWAYS[s.kind]] * s.most if s.kind in ALWAYS else [pick(s.where, r, s.kind) for _ in range(s.most) if r.random() < SPARSE.get(s.where, .55)], False
    for (item, many, _, _), on in zip(REQUESTS, taken):
        if not on:
            continue
        able = [s for s in places if s.where & WHERE[item] & ~(TUNNELS | STATION | EXCHANGE | TERRACES | INFIRMARY | GARDENS)]   # where the noticeboard says to look
        short = many + 1 - sum(s.inside.count(item) for s in places)
        for s in r.sample(able, min(len(able), max(0, short))):
            s.inside.append(item)


class Pack:
    """What you carry slows nothing, but it does make noise."""
    def __init__(self, room=12.):
        self.room, self.items = room, []

    used = property(lambda self: sum(ROOM[i] for i in self.items))
    rattle = property(lambda self: min(5., .25 * sum(RATTLE[i] for i in self.items)))
    worth = property(lambda self: sum(WORTH[i] for i in self.items))

    def add(self, i):
        if self.used + ROOM[i] > self.room + .001:
            return False
        self.items.append(i)
        return True

    def rows(self, bulky=False):
        """[(thing, how many)], dearest first, or whatever takes up the most room first."""
        return sorted(((i, self.items.count(i)) for i in set(self.items)), key=lambda q: (-(ROOM if bulky else WORTH)[q[0]] * q[1], q[0]))


def settle(items, taken):
    """What a trip pays: (from requests, reputation, which requests were met, what is left over)."""
    left, paid, renown, met = list(items), 0, 0, []
    for k, ((item, many, pays, thanks), on) in enumerate(zip(REQUESTS, taken)):
        if on and left.count(item) >= many:
            for _ in range(many):
                left.remove(item)
            paid, renown = paid + pays, renown + thanks
            met.append(k)
    return paid, renown, met, left
