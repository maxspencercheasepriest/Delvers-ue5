"""Weapons lying about down there: now and then a gun on a desk or a bar, or up in the belfry, and something heavy near whatever keeps the best things.
Uncommon, and somewhere else every trip. build_lantern_row.py parks the models out of sight; this puts them about, and picks them up. Metres.
What you can carry is in trip.py (carrying) and belt.py (one thing to hit them with at a time)."""
import math

import belt as B
import guns as G
import loot as L
import words as said

#         how likely each is when there is a gun to find
GUNS = {"Derringer": 5, "Musket": 4, "Revolver": 2, "Rifle": 3, "Harmonica": 2, "Shotgun": 2, "Flintlock": 4, "Triple": 2, "Clockwork": 2}
HIGH = {"Musket": 4, "Rifle": 4, "Krag": 2, "Clockwork": 2, "Steam": 1}                         # the same, up in the belfry
MANY = ((0, .35), (1, .45), (2, .20))                                  # how many lie about on desks and bars, and how often
BELFRY = .25                                                           # how often there is one up there
BY_BOSS, ELSEWHERE = .60, .35                                          # how often there is something to swing near the big one; and in something you can search, somewhere else
ON = ("desk", "broker's desk", "table", "bar", "counter", "workbench", "potting bench", "dressing table")   # what they are left on
SPARE = 2                                                              # how many times over you can load one with what is lying beside it
KEPT = {"Sabre": B.SABRE, "Sledge": B.SLEDGE, "Axe": B.AXE, "Spear": B.SPEAR, "Cane": B.CANE, "Rapier": B.RAPIER, "Machete": B.MACHETE, "Katana": B.KATANA}   # model -> which of belt.THINGS
#         half as long as it is, m (Art/weapons_found.py prints them)
HALF = {"Rifle": .63, "Turret": .62, "Shotgun": .42, "Volley": .49, "Harpoon": .55, "Revolver": .14, "Broomhandle": .16, "Harmonica": .19, "Crank": .22, "Steam": .55, "Derringer": .07, "Musket": .72, "Flintlock": .23, "Triple": .16, "Krag": .66, "Clockwork": .57, "Sabre": .48, "Sledge": .43, "Axe": .42, "Spear": .98, "Cane": .47, "Rapier": .55, "Machete": .30, "Katana": .54}
MODELS = [(n, 5) for n in G.ORDER + list(KEPT)]                        # several of each, because you can put one down where there is another, and the dead leave theirs
NEAR, HIGHER = 1.9, 1.7                                                # how close you have to be to one, across and up
LIES = [(0., 0.), (.95, 0.), (-.95, 0.)] + [(.19 * i, y) for i in range(-4, 5) for y in (-.06, .06)]   # where it is felt for: along it, as a share of half its length, and across, m
GUARD = (1.5, 6.)                                                      # how far from what the big one keeps


class Find:
    """One thing lying somewhere. rounds: what held.py keeps for a gun, {loaded, spare, turned}."""
    def __init__(self, what, at, yaw, rounds=None):
        self.what, self.at, self.yaw, self.rounds, self.actor = what, at, yaw, rounds, None

    gun = property(lambda self: self.what in G.GUNS)


def fresh(name):
    """What a gun has in it and with it when you find it."""
    g = G.GUNS[name]
    return {"loaded": g["holds"], "spare": min(g["carry"], g["holds"] * SPARE), "turned": 0}


def some(r, table):
    return r.choices(list(table), list(table.values()))[0]


class Finds:
    def __init__(self, loop, actors):
        """actors: {"Musket": [actors], ...}, hidden to begin with."""
        self.loop, self.actors, self.all = loop, actors, []
        self.want = None                                               # the one you have asked the host for, and since when

    # ---- putting them about
    def flat(self, at, half, r, up=1.5, least=0.):
        """Somewhere it would lie flat round here: (place, yaw), or None. up: how far above to start looking down from; least: how high it must be."""
        for k in range(24):
            yaw, off = r.uniform(0., 180.), .02 * k                    # the middle first, then farther and farther off it
            c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            mx, my, z = at[0] + r.uniform(-off, off), at[1] + r.uniform(-off, off), []
            for x, y in LIES:
                a = (mx + c * half * x - s * y, my + s * half * x + c * y)
                h = self.loop.line_to((*a, at[2] + up), (*a, at[2] - .6))
                if not h:
                    break
                z.append(h[5].z / 100.)
                if abs(z[-1] - z[0]) > .025:
                    break
            else:
                if z[0] - at[2] >= least:
                    return (mx, my, max(z)), yaw
        return None

    def lay(self, what, spot, rounds=None, yours=True):
        """Puts one there, if there is a model of it to spare. yours: it is you who does it, so the others have to know."""
        a = next((a for a in self.actors.get(what, []) if all(f.actor is not a for f in self.all)), None)
        if not a or not spot:
            return None
        f = Find(what, spot[0], spot[1], rounds if rounds or what in KEPT else fresh(what))
        f.actor = a
        self.loop.stand_at(a, f.at, f.yaw)
        a.set_actor_hidden_in_game(False)
        self.all.append(f)
        if yours and self.loop.things:
            self.loop.things.laid(f)
        return f

    def drop_all(self, at):
        """You are dead: your guns lie round you."""
        l = self.loop
        for k, n in enumerate(l.trip.carrying):
            a = math.tau * (k / 3.) + .6
            by = at[0] + .6 * math.cos(a), at[1] + .6 * math.sin(a), at[2]
            self.lay(n, self.flat(by, HALF[n], l.r, up=1.) or (at, 60. * k), dict(l.held.guns[n]))

    def place(self, m, spots, r, hoard=None):
        """A generator, like the rest of what is done as a trip begins. hoard: where the big one keeps its things."""
        tops = [s for s in spots if s.kind in ON]
        r.shuffle(tops)
        many = r.choices([n for n, _ in MANY], [k for _, k in MANY])[0]
        parts = set()
        for s in tops[:60]:
            if len(parts) >= many:
                break
            if s.where in parts:                                       # never two in one part
                continue
            left = {n: k for n, k in GUNS.items() if all(f.what != n for f in self.all)}
            for what in dict.fromkeys(some(r, left) for _ in range(4)):   # a musket needs more room than most desks have
                if self.lay(what, self.flat(s.at, HALF[what], r, least=.45)):
                    parts.add(s.where)
                    break
            yield
        if r.random() < BELFRY:
            top = [m.at[n] for n in m.main_list if m.at[n][2] > 25. and L.place(*m.at[n]) == L.CATHEDRAL]
            what = some(r, HIGH)
            for at in r.sample(top, min(12, len(top))):
                if self.lay(what, self.flat(at, HALF[what], r, up=.8)):
                    break
                yield
        yield
        blades = list(KEPT)
        r.shuffle(blades)
        if hoard and r.random() < BY_BOSS:
            by = [m.at[n] for n in m.main_list if GUARD[0] < math.dist(m.at[n], hoard) < GUARD[1] and abs(m.at[n][2] - hoard[2]) < 1.2]
            for at in r.sample(by, min(24, len(by))):
                if self.lay(blades[0], self.flat(at, HALF[blades[0]], r, up=.8)):
                    break
                yield
        if r.random() < ELSEWHERE:
            able = [s for s in spots if not s.locked and (not hoard or math.dist(s.at, hoard) > 40.)]
            if able:
                r.choice(able).inside.append(B.FIRST + KEPT[blades[1]])

    # ---- picking them up
    def facing(self, me, eye, ahead):
        """The one you are standing by and looking at."""
        best = None
        for f in self.all:
            if math.hypot(f.at[0] - me[0], f.at[1] - me[1]) > NEAR or not -.6 < f.at[2] - me[2] < HIGHER:
                continue
            d = tuple(a - b for a, b in zip(f.at, eye))
            k = sum(a * b for a, b in zip(d, ahead)) / max(.001, math.hypot(*d))
            if k > .90 and (best is None or k > best[0]):
                best = (k, f)
        return best and best[1]

    def line(self, f):
        """What the screen says about it."""
        t = self.loop.trip
        if f.gun:
            return said.ROUNDS if f.what in t.carrying else (said.SWAP if t.laden else said.PICK) % said.ARMS[f.what]
        have = t.belt[KEPT[f.what]]
        return said.SAME if have else (said.SWAP if any(t.belt[k] for k in B.MELEE) else said.PICK) % said.ARMS[f.what]

    def tick(self, tap):
        """Returns True if there is one in front of you."""
        l = self.loop
        self.wanted()
        if not self.all or l.swimming or l.open or l.haul or l.page is not None:
            return False
        p, ahead, _, _ = l.held.camera()
        f = self.facing(l.feet(), (p.x / 100., p.y / 100., p.z / 100.), (ahead.x, ahead.y, ahead.z))
        if not f:
            return False
        l.spot = None
        if tap:
            self.get(f)
        elif l.open_to_say():
            l.say(self.line(f), .05)
        return True

    def gone(self, f, yours=True):
        self.all.remove(f)
        f.actor.set_actor_hidden_in_game(True)
        if yours and self.loop.things:
            self.loop.things.gone(f)

    def get(self, f):
        """You want it. With others about only one of you can have it, and the host says who."""
        s = self.loop.share
        if not s or not getattr(f, "key", None):
            self.take(f)
        elif s.busy(f):
            self.loop.say(said.BUSY)
        elif not self.want:
            self.want = f, self.loop.clock
            self.wanted()

    def wanted(self):
        if not self.want:
            return
        (f, since), s = self.want, self.loop.share
        if f not in self.all or s.busy(f) or self.loop.clock - since > 2.:   # somebody was quicker
            self.want = None
            s.free(f)
        elif s.mine(f):
            self.want = None
            self.take(f)
            s.free(f)

    def take(self, f):
        l, t, left, old = self.loop, self.loop.trip, None, None        # left: what you put down for it, and what was in that
        l.held.touch(f.at)
        if f.gun:
            if f.what in t.carrying:                                   # you have one: what is in it will do
                mine = l.held.guns[f.what]
                more = min(G.GUNS[f.what]["carry"] - mine["spare"], f.rounds["loaded"] + f.rounds["spare"])
                if more <= 0:
                    l.say(said.ENOUGH)
                    return
                mine["spare"] += more
            else:
                left = t.take_gun(f.what, l.held.name)
                old = left and dict(l.held.guns[left])
                l.held.guns[f.what] = dict(f.rounds)
                l.held.take(f.what, t.carrying)
        else:
            i = KEPT[f.what]
            if t.belt[i]:
                return
            left = next((n for n, k in KEPT.items() if t.belt[k]), None)
            if left:
                t.belt[KEPT[left]] = 0
            t.belt[i] = 1
        spot = getattr(f, "under", f.at), f.yaw                         # (a spear you threw may be standing in a wall: then the floor below it)
        self.gone(f)
        if left:
            self.lay(left, spot, old)                                  # what you had lies where this was
        l.play("Take", .9, .85)
        if l.hunt:
            l.hunt.noise(l.feet(), 5.)
