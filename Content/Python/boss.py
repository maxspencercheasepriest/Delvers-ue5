"""The big ones. There are four, and on any trip only one of them is down there, with the best things in the city beside it.
  The Verger keeps the Minster. It charges: get it to charge a pillar, and shoot it while it reels.
  The Lighterman lives in the dock basin. It swims to the water nearest you, where a bullet can't reach it, stands up, and leaps out at where you are. Move, and shoot it while it
gets its breath. On dry land it walks after you for a while and then goes back in. Never swim there.
  The Turnkey walks the Gaol. He is slow and never stops, and what grew over him is iron: shoot him from behind. When he lifts his arms, get away from the floor in front of him.
  The Surgeon stands at the table in the Infirmary's operating theatre. Its right arm is a blade as long as you are. When it winds that back, get out of the way or round behind it, because it cuts
everything in front of it, and is stuck for a while after. Its face has grown shut and bullets do little there: shoot the hole in its belly. Every quarter of its health its sacs swell and burst, so don't stand near.
All of them sleep until there is noise, or they are hurt, or you come too close, and follow you out of their own district only after you have hurt them.
Plain numbers, no Unreal, like hollowed.py. Metres and seconds. Scripts/test_loop.py and test_bosses.py fight them."""
import math

import belt
import bounty
import hollowed as H
import loot
import sound_map as SM
import water
import words
from sound_map import far, flat

NAME = "The Verger"
BODY = 6                                                               # which of build_lantern_row.py's bodies is its
LAIR = (121.5, -5., 5.06)                                              # where it sleeps
HEALTH = 1300.                                                         # against 130 for an ordinary one. One stick of dynamite does about 300
REACH, WINDUP, AGAIN, HARM = 2.6, .6, 1.5, 38.                         # its blow, as in hollowed.py
WALK, ANGRY = 3.1, 4.                                                  # how fast it comes, and once it is down to half. You walk at about 3.4 and run at 6
NEAR, LOUD_ENOUGH = 5., .5                                             # how close it lets you come in its sleep, and how much noise it takes
ROAR = 1.7                                                             # seconds it stands and bellows on waking. Your start
TELL, CHARGE, FASTEST, RAM = .85, 2.4, 9., 48.                         # a charge: seconds it gathers itself, seconds it lasts, m/s, what being hit by it costs
BETWEEN = (6., 11.)                                                    # seconds between charges
DAZED, SOFT = 2.6, 1.6                                                 # after running into something: seconds it reels, and how much more a bullet does meanwhile
GIVES_UP, MENDS = 22., 12.                                             # seconds without a sign of you before it goes back; health a second it gets back once home

GRUDGE = 25.                                                           # seconds after you hurt it that it will follow you out of the church, anywhere on foot


class Mind(H.Mind):
    walk, fierce, drawn = WALK, ANGRY, REACH - .3                      # how fast it comes, how fast when it is angry, and how near before it strikes

    def __init__(self, seed, at, parts):
        super().__init__(seed, at)
        self.parts = parts
        self.lair, self.lost, self.angry, self.rest, self.grudge = at, 0., False, 4., 0.
        self.go(H.DORMANT, 0.)

    def wake(self, out):
        self.lost, self.interest, out.call = 0., 0., True
        self.go(H.INVESTIGATE, 0.)

    def follows(self, p):
        return self.grudge > 0. or loot.place(*p) in self.parts

    def think(self, me, prey, heard, sees, hurt, light, dt):
        out = H.Intent(me)
        self.grudge = GRUDGE if hurt else max(0., self.grudge - dt)
        there = not prey.gone and self.follows(prey.at)
        if self.mood == H.DORMANT:
            self.interest = max(0., self.interest - dt * .03) + (heard.level if heard else 0.)
            if hurt or self.interest > LOUD_ENOUGH or sees is not None and sees < NEAR:
                self.clue = prey.at if there and (hurt or sees is not None) else heard.seems if heard else me
                self.wake(out)
            return out
        self.rest -= dt
        if there and (sees is not None or hurt):                       # it knows where a bullet came from
            self.clue, self.lost = prey.at, 0.
        elif heard and self.follows(heard.seems):
            self.clue, self.lost = heard.seems, min(self.lost, GIVES_UP * .5)
        else:
            self.lost += dt
        if self.lost > GIVES_UP:
            self.mood, out.goal, out.speed = H.WANDER, self.lair, 1.7
            if flat(me, self.lair) < 1.5:
                self.go(H.DORMANT, 0.)
            return out
        out.goal, out.speed = self.clue, self.fierce if self.angry else self.walk
        close = there and sees is not None and sees < 6. and abs(prey.at[2] - me[2]) < .6
        self.mood = H.RUSH if close else H.INVESTIGATE
        out.attack = there and sees is not None and sees < self.drawn
        if self.lost > 2. and flat(me, self.clue) < 1.8:               # not here: looks about nearby
            self.mood, out.speed = H.SEARCH, 1.8
            out.pick = self.r.random() < dt * .5
        return out


class Boss(H.Hollowed):
    """The Verger, and what the others have in common with it."""
    boss, name, kind, bellow = True, NAME, "Verger", ROAR              # kind: what its sounds and its remains are called
    body, lair, looks, most, form, thinks = BODY, LAIR, math.pi, HEALTH, "Boss", Mind   # looks: which way it faces, asleep: down the nave
    parts = (loot.CATHEDRAL, loot.GRAVEYARD)                           # what it keeps to
    reach, windup, again, harm = REACH, WINDUP, AGAIN, HARM
    tell, lasts, fastest, ram, between, daze = TELL, CHARGE, FASTEST, RAM, BETWEEN, DAZED
    range = 4.5, 16.                                                   # how far off you are when it charges
    wary = 24.                                                         # how near you are when you are warned of it, m
    heavy, size = True, 1.                                             # built like the big one, or like the others; and how much larger than the model
    word, near, awoke, killed = words.BIG["Verger"]
    hoard = "altar", ("Relic", "Silver chalice"), ("Relic", "Cutting of the growth", "Red-veined ichor", "Silver chalice")   # where its best things are, what is always there, and one of these
    leaves = ("Red-veined ichor", "Cutting of the growth"), ("String of pearls", "Gold sovereign", "Pocket watch")   # the same for its body

    def __init__(self, at, seed):
        super().__init__(self.body, at, seed)
        self.health = self.full = self.most
        self.mind = self.thinks(seed, at, self.parts)
        self.shape = H.SHAPES[self.form]
        self.yaw = self.looks
        self.act, self.left, self.way = None, 0., (1., 0.)             # roar, tell, charge or dazed; seconds left of it; which way it is charging

    awake = property(lambda self: self.alive and self.mind.mood != H.DORMANT)

    def takes(self, much):
        return much * (SOFT if self.act == "dazed" else 1.)

    def shot(self, gun, metres, height, power=1., cart=None):
        return H.damage(gun, metres, height, self.shape) * power       # it keeps its own health, and guns differ against it

    def special(self, hunt, dt, prey):
        """The things only it does. Returns True while one of them has hold of it."""
        m = self.mind
        if not self.awake:
            self.health = min(self.full, self.health + MENDS * dt)
            m.angry = m.angry and self.health < self.full * .5
            return False
        if self.act is None:
            if not m.angry and self.health < self.full * .5:           # half dead, and worse for it
                m.angry, m.rest = True, 1.
                self.begin("roar", self.bellow * .7)
                hunt.said.append(("roar", self.at, self))
            elif self.sees is not None and self.wind <= 0. and m.rest <= 0. and self.range[0] < self.sees < self.range[1] and abs(prey.at[2] - self.at[2]) < .5 and m.follows(prey.at) and m.mood in (H.RUSH, H.INVESTIGATE):
                self.begin("tell", self.tell)
                hunt.said.append(("tell", self.at, self))
            else:
                return False
        self.left -= dt
        self.path, self.wind = [], 0.
        if self.act == "charge":
            self.charge(hunt, dt, prey)
        else:
            self.pace = 0.
            if self.act in ("roar", "tell") and self.sees is not None:
                self.face(math.atan2(prey.at[1] - self.at[1], prey.at[0] - self.at[0]), dt * (2.5 if self.act == "tell" else 4.))
            if self.left <= 0.:
                if self.act == "tell":
                    self.go(hunt, prey)
                else:
                    self.act = None
        return True

    def go(self, hunt, prey):
        """What it was gathering itself for."""
        self.way = (math.cos(self.yaw), math.sin(self.yaw))            # where you were when it went, not where you are going
        self.begin("charge", self.lasts)

    def snared(self, hunt):
        """A bear trap: it reels as if it had run into a pillar, and then it tears free."""
        if not self.awake or self.act in ("under", "rise", "dive", "leap", "dazed"):
            return False
        self.stop(hunt, "dazed")
        return True

    def begin(self, act, seconds):
        self.act, self.left = act, seconds

    def face(self, to, most):
        turn = (to - self.yaw + math.pi) % (2 * math.pi) - math.pi
        self.yaw += max(-most, min(most, turn))

    def ahead(self, hunt, step):
        """Where it is after going that much farther the way it is going, or None if there is something there, or nothing to stand on."""
        x, y, z = self.at
        to = (x + self.way[0] * step, y + self.way[1] * step, z)
        n = hunt.map.nearest(to, 1.6)
        if n is None or flat(hunt.map.at[n], to) > 1.1 or abs(hunt.map.at[n][2] - z) > .7 or not hunt.world.sees((x, y, z + 1.), (x + self.way[0] * (step + .9), y + self.way[1] * (step + .9), z + 1.)):
            return None
        ground = hunt.world.floor(*to)
        return to if ground is None else (to[0], to[1], ground)

    def charge(self, hunt, dt, prey):
        self.pace = min(self.fastest, self.pace + 22. * dt)
        to = self.ahead(hunt, self.pace * dt)
        if to is None:
            self.stop(hunt, "dazed")                                   # a pillar, a wall, or the edge of something
            return
        if not self.mind.follows(to):
            self.stop(hunt, None)
            return
        self.at = to
        if not prey.gone and far(self.at, prey.at) < 1.5:
            hunt.blow("ram", self, prey)
            self.stop(hunt, None)
        elif self.left <= 0.:
            self.stop(hunt, None)

    def stop(self, hunt, act):
        self.act, self.pace, self.cool = act, 0., 1.
        self.mind.rest = self.mind.r.uniform(*self.between) * (.6 if self.mind.angry else 1.)
        if act:
            self.left = self.daze
            hunt.said.append(("crash", self.at, self))


UNDER = ("under", "rise", "dive")                                       # what it is doing when it is in the water, or on its way in


class Drowned(Mind):
    walk, fierce, drawn = 3.2, 3.9, 2.2
    wet, away = True, None                                             # wet: it is in the water. away: where it means to get back in, once it has had enough of dry land

    def think(self, me, prey, heard, sees, hurt, light, dt):
        out = super().think(me, prey, heard, sees, hurt, light, dt)
        if self.wet:                                                   # Lighterman.special moves it: there is nothing down there to walk on
            out.speed, out.attack, out.pick = 0., False, False
            if self.mood in (H.RUSH, H.SEARCH):
                self.mood = H.INVESTIGATE
        elif self.away:
            out.goal, out.speed, out.pick = self.away, 4.6, False
            if self.mood in (H.RUSH, H.SEARCH):
                self.mood = H.INVESTIGATE
        return out


class Lighterman(Boss):
    name, kind, bellow = "The Lighterman", "Lighterman", 1.4
    body, lair, looks, most, form, thinks = loot.BIG[1], (429.8, 386.9, -11.2), .2, 1050., "Drowned", Drowned   # on the bottom, in the middle of the basin
    parts = (loot.PART["Docks"],)
    reach, windup, again, harm = 2.5, .5, 1.3, 30.
    tell, ram, between, daze = .95, 40., (3., 6.), 1.3
    word, near, awoke, killed = words.BIG["Lighterman"]
    hoard = "sea chest", ("Sealed strongbox", "Relic"), ("Gold sovereign", "Uncut diamond", "String of pearls")   # on the steamer
    leaves = ("Red-veined ichor", "Gold sovereign"), ("Pocket watch", "Wedding ring", "String of pearls")
    heavy, size, wary = False, 1.36, 32.
    SWIMS, FLOATS, STANDS = 7.5, 1.5, 1.15                             # m/s in the water; how far under it swims, and how deep its feet are when it stands up in it, m
    LEAPS, DRY, ENOUGH = 9., (11., 17.), .22                           # how far it leaps out, m; seconds it stays out; how much of its health it will lose before it goes back in
    INSET, HULL = 2., (24.5, 5.8, 11.8)                                # how far it keeps from the quay; half the steamer's length and width, and how far she lies from the middle of the basin

    def __init__(self, at, seed):
        super().__init__(at, seed)
        self.basin = min(water.RIVERS["LanternRow"], key=lambda r: math.dist((r["at"][0] / 100., r["at"][1] / 100.), self.lair[:2]))
        self.top = self.basin["top"] / 100.
        self.act, self.shore, self.start, self.end, self.dry, self.had, self.sign, self.tries, self.aside = "under", [], at, at, 0., self.full, 0., 0., 0.   # aside: how far along it goes to get clear of a jetty, m

    # ---- the water
    def local(self, p):
        return tuple(c / 100. for c in water.within(self.basin, p[0] * 100., p[1] * 100.))

    def world(self, u, v, z):
        a = math.radians(self.basin["turn"])
        c, s = math.cos(a), math.sin(a)
        return self.basin["at"][0] / 100. + u * c - v * s, self.basin["at"][1] / 100. + u * s + v * c, z

    def beside(self, p):
        return self.world(self.local(p)[0] + self.aside, self.local(p)[1], p[2]) if self.aside else p

    def swim(self, p, z):
        """The place in the water nearest somewhere, clear of the quay and of the ship."""
        i, r = self.INSET, self.basin
        u, v = self.local(p)
        long, wide, off = self.HULL
        u, v = max(r["x"][0] / 100. + i, min(r["x"][1] / 100. - i, u)), max(r["y"][0] / 100. + i, min(r["y"][1] / 100. - i, v))
        if abs(u) < long and abs(v - off) < wide:                      # beside her, on whichever side is nearer
            v = off - wide if v < off or off + wide > r["y"][1] / 100. - i else off + wide
        return self.world(u, v, z)

    def clear(self, world, p):
        """Is there open air over this bit of water, and not a jetty?"""
        return world.sees((*p[:2], self.top + .1), (*p[:2], self.top + 3.4))

    def landings(self, m, world):
        """Where it can get back in from: places on the quay, close to the edge."""
        r, got = self.basin, {}
        x0, x1, y0, y1 = (c / 100. for c in r["x"] + r["y"])
        for k in range(48):
            q = k / 12. % 1.
            u, v = [(x0 + (x1 - x0) * q, y0 - 1.), (x1 + 1., y0 + (y1 - y0) * q), (x1 - (x1 - x0) * q, y1 + 1.), (x0 - 1., y1 - (y1 - y0) * q)][k // 12]
            n = m.nearest(self.world(u, v, self.top + 1.15), 1., main=True)
            if n is not None and flat(self.swim(m.at[n], 0.), m.at[n]) < 5. and abs(m.at[n][2] - self.top - 1.15) < .4 and self.clear(world, self.swim(m.at[n], 0.)):
                got[n] = m.at[n]
        self.shore = list(got.values())
        self.edge = min(self.shore, key=lambda p: flat(p, self.at)) if self.shore else self.at

    # ---- what the rest of the game asks of it
    def ear(self):
        """Where it hears from. The water carries every step on the quay to it, so in there it hears as well as if it were at the edge nearest you."""
        return self.edge if self.act in UNDER else self.at

    def eye(self):
        return (*self.at[:2], self.top + 1.8) if self.act in UNDER else super().eye()

    def met(self, a, b):
        return None if self.act == "under" else super().met(a, b)      # the water stops a bullet

    def takes(self, much):
        return much * (SOFT if self.act == "dazed" else .3 if self.act == "under" else 1.)

    def fall(self, hunt):
        """Killed in the water or in the air it is washed up on the quay, where you can get at it."""
        if self.act in UNDER + ("leap",) and self.shore:
            self.at = min(self.shore, key=lambda p: flat(p, self.at))

    def begin(self, act, seconds):
        if act != "roar" or self.act not in UNDER + ("leap",):          # it can roar in the water without stopping for it
            super().begin(act, seconds)

    # ---- what it does
    def special(self, hunt, dt, prey):
        m = self.mind
        m.wet = self.act in UNDER + ("leap",)
        self.path = [] if m.wet else self.path
        if self.act == "under":
            self.under(hunt, dt, prey)
            return True
        if self.act in ("rise", "leap", "dive"):
            self.left -= dt
            self.wind = self.pace = 0.
            if self.act == "rise":
                self.at = (*self.at[:2], self.at[2] + (self.top - self.STANDS - self.at[2]) * min(1., dt * 7.))
                self.face(math.atan2(prey.at[1] - self.at[1], prey.at[0] - self.at[0]), dt * 5.)
                if self.left <= 0.:
                    self.out(hunt, prey)
            else:
                self.fly(hunt, prey)
            return True
        if self.act is None:
            self.dry -= dt
            tired = self.dry <= 0. or self.health < self.had - self.full * self.ENOUGH or m.lost > 6. or flat(self.at, self.swim(self.at, 0.)) > 26.
            if tired and not m.away and self.shore:
                able = sorted(self.shore, key=lambda p: flat(p, self.at))
                m.away, self.tries, self.path, self.goal = able[min(len(able) - 1, m.r.randrange(3))], 0., [], None
            if m.away:
                self.tries += dt
                if self.tries > 14.:                                   # something is in the way: somewhere else, then
                    m.away, self.tries = m.r.choice(self.shore), 0.
                if self.wind <= 0. and flat(self.at, m.away) < 1.3:
                    self.jump("dive", self.at, self.swim(self.at, self.top - self.FLOATS))
                    m.away = None
                    return True
        return super().special(hunt, dt, prey)

    def under(self, hunt, dt, prey):
        m = self.mind
        self.pace = self.wind = 0.
        self.edge = min(self.shore, key=lambda p: flat(p, prey.at))
        if not self.awake and prey.swims and flat(self.at, prey.at) < 30.:
            m.interest = 9.                                            # you have woken it
        if not self.awake:
            self.health = min(self.full, self.health + MENDS * dt)
            m.angry = m.angry and self.health < self.full * .5
            deep = self.lair[2]
            goal, fast = self.lair, 1.
        else:
            deep, home_ = self.top - self.FLOATS, m.mood == H.WANDER   # home_: it has lost you
            goal, fast = self.lair if home_ else self.swim(self.beside(m.clue), deep), 2.5 if home_ else self.SWIMS
        wet = prey.swims and self.awake and loot.place(*prey.at) in self.parts
        if wet:                                                        # you are in there with it
            goal, m.lost, m.clue = (*prey.at[:2], deep), 0., prey.at
        d, step = flat(self.at, goal), fast * dt
        k = min(1., step / max(d, 1e-6))
        z = self.at[2] + max(-2. * dt, min(2. * dt, deep - self.at[2]))
        if d > .3:
            self.face(math.atan2(goal[1] - self.at[1], goal[0] - self.at[0]), dt * 4.)
        self.at = (self.at[0] + (goal[0] - self.at[0]) * k, self.at[1] + (goal[1] - self.at[1]) * k, z)
        self.sign -= dt
        if self.awake and d > .5 and self.sign <= 0.:
            self.sign = .55
            hunt.said.append(("swim", (*self.at[:2], self.top), self))
        if wet:
            if d < 1.7 and self.cool <= 0.:
                self.cool = 1.5
                hunt.blow("strike", self, prey)
        elif self.awake and self.cool <= 0. and m.rest <= 0. and self.sees is not None and d < 1.5 and not prey.gone and m.follows(prey.at) and flat(self.at, prey.at) < self.LEAPS and self.lands(hunt, prey):
            if not self.clear(hunt.world, self.at):
                self.aside, m.rest = -3. if self.aside > 0. else 3., .4
                return
            self.aside = 0.
            self.begin("rise", self.tell * (.75 if m.angry else 1.))
            hunt.said.append(("surface", (*self.at[:2], self.top), self))

    def lands(self, hunt, prey):
        """Where it would come down if it leapt at you now, or None."""
        n = hunt.map.nearest(prey.at, 1.2, main=True)
        if n is None:
            return None
        p, up = hunt.map.at[n], max(prey.at[2], self.top + 1.15) + 1.6
        if not -.6 < p[2] - self.top - 1.15 < 3.6 or not hunt.world.sees((*self.at[:2], up), (*p[:2], up)) or not hunt.world.sees((*p[:2], up), (*p[:2], p[2] + .5)):
            return None
        return p

    def out(self, hunt, prey):
        to = self.lands(hunt, prey) if not prey.gone and flat(self.at, prey.at) < self.LEAPS + 3. else None
        if to is None:                                                 # you have got behind something: back under
            self.act, self.mind.rest = "under", 1.5
            return
        self.jump("leap", self.at, to)
        hunt.said.append(("tell", self.at, self))

    def jump(self, act, a, b):
        self.start, self.end = a, b
        self.whole = max(.5, min(.95, flat(a, b) / 10.5))
        self.begin(act, self.whole)
        self.yaw = math.atan2(b[1] - a[1], b[0] - a[0])

    def fly(self, hunt, prey):
        k = max(0., min(1., 1. - self.left / self.whole))
        a, b = self.start, self.end
        self.at = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k + 4. * k * (1. - k) * (1.3 + max(0., b[2] - a[2]) * .25))
        if self.left > 0.:
            return
        if self.act == "dive":
            self.act, self.mind.wet, self.mind.rest, self.cool = "under", True, self.mind.r.uniform(*self.between) * (.6 if self.mind.angry else 1.), 1.
            hunt.said.append(("splash", (*b[:2], self.top), self))
            return
        self.at, self.dry, self.had, self.mind.away, self.mind.rest, self.goal = b, self.mind.r.uniform(*self.DRY), self.health, None, 99., None
        self.mind.wet = False
        hunt.said.append(("crash", b, self))
        if not prey.gone and far(b, prey.at) < 1.7:
            hunt.blow("ram", self, prey)
            self.act, self.cool = None, .8
        else:
            self.begin("dazed", self.daze)                             # it missed


class Gaoler(Mind):
    walk, fierce, drawn = 2.5, 3.1, 2.9


class Turnkey(Boss):
    name, kind, bellow = "The Turnkey", "Turnkey", 2.
    body, lair, looks, most, form, thinks = loot.BIG[2], (523., 485.3, -8.), -2.74, 1350., "Keeper", Gaoler   # by his table at the end of the cells, facing the door
    parts = (loot.PART["Gaol"],)
    reach, windup, again, harm = 3.2, .8, 1.8, 44.
    tell, daze, between, turn = 1.15, 1.9, (4.5, 7.5), 1.5
    ram, range = 52., (1.5, 5.5)
    word, near, awoke, killed = words.BIG["Turnkey"]
    hoard = "table", ("Relic", "Sealed strongbox"), ("Gold sovereign", "Uncut diamond", "Bearer bonds")
    leaves = ("Red-veined ichor", "Gold sovereign"), ("Pocket watch", "Wedding ring", "Gold sovereign")
    size = 1.14
    FRONT, BACK, SLAM = .4, 1.7, 4.6                                   # what a bullet does from in front and from behind; how far across the floor his blow is felt, m

    def __init__(self, at, seed):
        super().__init__(at, seed)
        self.foe = None                                                # where you are

    def takes(self, much):
        if self.act == "dazed":                                        # bent over, with nothing between you and what is under the iron
            return much * self.BACK
        if self.foe is None:
            return much * self.FRONT
        a = math.atan2(self.foe[1] - self.at[1], self.foe[0] - self.at[0]) - self.yaw
        return much * (self.BACK if math.cos(a) < -.2 else self.FRONT if math.cos(a) > .35 else 1.)

    def reaches(self, prey):
        return math.cos(math.atan2(prey.at[1] - self.at[1], prey.at[0] - self.at[0]) - self.yaw) > .2   # get round him and he hits nothing

    def special(self, hunt, dt, prey):
        self.foe = prey.at
        return super().special(hunt, dt, prey)

    def go(self, hunt, prey):
        """Both arms into the floor. It reaches everything round him that is standing on it."""
        for p in hunt.round_(self, prey):
            if not p.gone and flat(self.at, p.at) < self.SLAM and abs(p.at[2] - self.at[2]) < .7 and hunt.world.sees((*self.at[:2], self.at[2] + 1.), (*p.at[:2], p.at[2] + 1.)):
                hunt.blow("ram", self, p)
        self.stop(hunt, "dazed")


class Cutter(Mind):
    walk, fierce, drawn = 2.6, 3.6, 2.5


class Surgeon(Boss):
    name, kind, bellow = "The Surgeon", "Surgeon", 2.2
    body, lair, looks, most, form, thinks = loot.BIG[3], (424.7, 230., -7.8), 2.77, 1250., "Swollen", Cutter   # bent over its table, with its back to the door
    parts = (loot.PART["Infirmary"],)
    reach, windup, again, harm = 3., .7, 1.4, 34.
    tell, daze, between = 1.05, 2., (4., 7.)
    range = 2.2, 5.5
    word, near, awoke, killed = words.BIG["Surgeon"]
    hoard = "instrument trolley", ("Relic", "Surgeon's case"), ("Gold sovereign", "Uncut diamond", "String of pearls")   # the one beside the table
    leaves = ("Red-veined ichor", "Cutting of the growth"), ("Pocket watch", "Wedding ring", "Gold sovereign")
    heavy = False                                                      # short legs: it takes stairs as the ordinary ones do
    film = {"tell": "Reap", "reap": "Reap", "dazed": "Reap"}           # one long move for all of it (surgeon.py: it winds up for tell seconds)
    LUNGE, FAST, SWEEP, WIDE, CUT = .27, 7., 3.9, .15, 50.             # the cut: seconds it lasts, m/s it comes forward meanwhile, m it reaches, how far round to the sides (the cosine), what it costs you
    HOLE, SOFT = (.58, 1.32), 2.2                                      # how high up the hole in its belly is, and what a bullet does there, from in front
    BURSTS, SWELLS, SPRAY, BURNS = (.75, .5, .25), .9, 4.2, 26.        # at how much of its health its sacs go; seconds of warning, m it reaches, what it costs you

    def __init__(self, at, seed):
        super().__init__(at, seed)
        self.foe, self.gone = None, 0                                  # where you are; how many times it has burst

    def shot(self, gun, metres, height, power=1., cart=None):
        front = self.foe is not None and math.cos(math.atan2(self.foe[1] - self.at[1], self.foe[0] - self.at[0]) - self.yaw) > .3
        if front and self.HOLE[0] < height < self.HOLE[1]:
            return H.damage(gun, metres, self.shape[1] * .7, self.shape) * power * self.SOFT
        return H.damage(gun, metres, min(height, self.shape[1]), self.shape) * power   # the head is no worse than the body: there is no face left

    def takes(self, much):
        return much

    def reaches(self, prey, of=None):
        x, y = (of or self.at)[:2]
        return math.cos(math.atan2(prey.at[1] - y, prey.at[0] - x) - self.yaw) > self.WIDE

    def special(self, hunt, dt, prey):
        self.foe = prey.at
        if not self.awake and self.health >= self.full:
            self.gone = 0                                              # they have grown back
        if self.awake and self.act is None and self.gone < len(self.BURSTS) and self.health < self.full * self.BURSTS[self.gone]:
            self.gone += 1
            self.mind.angry = self.mind.angry or self.gone > 1
            self.begin("swell", self.SWELLS)
            hunt.said.append(("swell", self.at, self))
        if self.act not in ("swell", "reap"):
            return super().special(hunt, dt, prey)
        self.left -= dt
        self.path, self.wind = [], 0.
        if self.act == "swell":
            self.pace = 0.
            if self.left <= 0.:
                self.burst(hunt, prey)
            return True
        self.pace = self.FAST
        x, y, z = self.at
        to = self.ahead(hunt, self.FAST * dt)
        if to and (prey.gone or flat(to, prey.at) > 1.3):
            self.at = to
        if self.left <= 0.:
            self.ram = self.CUT
            for p in hunt.round_(self, prey):
                if self.hits(hunt, p, self.SWEEP) and self.reaches(p, self.start):   # (it comes forward past what was beside it)
                    hunt.blow("ram", self, p)
            self.stop(hunt, "dazed")
        return True

    def hits(self, hunt, prey, far_):
        return not prey.gone and flat(self.at, prey.at) < far_ and abs(prey.at[2] - self.at[2]) < 1.2 and hunt.world.sees((*self.at[:2], self.at[2] + 1.), (*prey.at[:2], prey.at[2] + 1.))

    def go(self, hunt, prey):
        self.way, self.start = (math.cos(self.yaw), math.sin(self.yaw)), self.at
        self.begin("reap", self.LUNGE)

    def burst(self, hunt, prey):
        hunt.said.append(("burst", self.at, self))
        self.ram = self.BURNS
        for p in hunt.round_(self, prey):
            if self.hits(hunt, p, self.SPRAY):
                hunt.blow("ram", self, p)
        self.act, self.cool = None, .8
        self.mind.rest = max(self.mind.rest, 1.5)


ALL = (Boss, Lighterman, Turnkey, Surgeon)
KINDS = {b.kind: b for b in ALL}


def choose(r, able, wanted=""):
    """Which of them it is this time: the one there is a price on, or any other if this map hasn't got it. able: the bodies this map has."""
    can = [b for b in ALL if b.body in able]
    if KINDS.get(wanted) in can:
        return KINDS[wanted]
    return r.choice(can) if can else None


def wake_up(hunt, which=Boss):
    """Puts it in its lair. Returns it, or None if this map has no such place."""
    if which is Lighterman:
        b = which(which.lair, hunt.r.randrange(1 << 30))
        b.landings(hunt.map, hunt.world)
        if not b.shore:
            return None
    else:
        n = hunt.map.nearest(which.lair, 4., main=True)
        if n is None or loot.place(*hunt.map.at[n]) not in which.parts:
            return None
        b = which(hunt.map.at[n], hunt.r.randrange(1 << 30))
    hunt.all.append(b)
    return b


def full(what, r):
    I = loot.NAMES.index
    return [I(n) for n in what[0]] + [I(r.choice(what[1]))]


def hoard(places, r, which=Boss):
    """What it keeps: whatever of that kind is nearest its lair is full of the best things there are, and never locked. Returns where that is."""
    kind, *what = which.hoard
    near = [s for s in places if s.kind == kind and s.where in which.parts or s.kind == kind == "altar" and s.where & loot.CATHEDRAL]
    if near:
        s = min(near, key=lambda s: math.dist(s.at, which.lair))
        s.locked, s.done, s.inside = False, False, full(what, r) + [i for i in s.inside if i in {q[0] for q in loot.REQUESTS}]
        return s.at


def remains(at, r, which=Boss):
    """Its body, to search. What it swallowed is on it, and what the Company pays for."""
    return loot.Spot(which.kind, at, which.parts[0], 3., 6., [bounty.proof(which.kind)] + full(which.leaves, r) + ([belt.FIRST + belt.KEY] * 2 if which is Turnkey else []))
