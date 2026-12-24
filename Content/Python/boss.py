"""The Verger: the big one that keeps the church. It sleeps in front of the altar with the best things in the Delve behind it, and wakes to noise,
to being hurt, or to you coming too close. Once awake it never hides and never runs off: it comes for you, and it charges. Get it to charge a pillar.
Plain numbers, no Unreal, like hollowed.py. Metres and seconds. Scripts/test_loop.py fights it."""
import math

import hollowed as H
import loot
import sound_map as SM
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

home = lambda p: loot.place(*p) in (loot.CATHEDRAL, loot.GRAVEYARD)    # otherwise it keeps to the church and its yard


class Mind(H.Mind):
    def __init__(self, seed, at):
        super().__init__(seed, at)
        self.lair, self.lost, self.angry, self.rest, self.grudge = at, 0., False, 4., 0.
        self.go(H.DORMANT, 0.)

    def wake(self, out):
        self.lost, self.interest, out.call = 0., 0., True
        self.go(H.INVESTIGATE, 0.)

    def follows(self, p):
        return self.grudge > 0. or home(p)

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
        out.goal, out.speed = self.clue, ANGRY if self.angry else WALK
        close = there and sees is not None and sees < 6. and abs(prey.at[2] - me[2]) < .6
        self.mood = H.RUSH if close else H.INVESTIGATE
        out.attack = there and sees is not None and sees < REACH - .3
        if self.lost > 2. and flat(me, self.clue) < 1.8:               # not here: looks about nearby
            self.mood, out.speed = H.SEARCH, 1.8
            out.pick = self.r.random() < dt * .5
        return out


class Boss(H.Hollowed):
    boss, name, bellow = True, NAME, ROAR
    reach, windup, again, harm = REACH, WINDUP, AGAIN, HARM

    def __init__(self, at, seed):
        super().__init__(BODY, at, seed)
        self.health = self.full = HEALTH
        self.mind = Mind(seed, at)
        self.shape = H.SHAPES["Boss"]
        self.yaw = math.pi                                             # looking down the nave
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
                self.begin("roar", ROAR * .7)
                hunt.said.append(("roar", self.at, self))
            elif self.sees is not None and self.wind <= 0. and m.rest <= 0. and 4.5 < self.sees < 16. and abs(prey.at[2] - self.at[2]) < .5 and m.follows(prey.at) and m.mood in (H.RUSH, H.INVESTIGATE):
                self.begin("tell", TELL)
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
                if self.act == "tell":                                 # where you were when it went, not where you are going
                    self.way = (math.cos(self.yaw), math.sin(self.yaw))
                    self.begin("charge", CHARGE)
                else:
                    self.act = None
        return True

    def begin(self, act, seconds):
        self.act, self.left = act, seconds

    def face(self, to, most):
        turn = (to - self.yaw + math.pi) % (2 * math.pi) - math.pi
        self.yaw += max(-most, min(most, turn))

    def charge(self, hunt, dt, prey):
        self.pace = min(FASTEST, self.pace + 22. * dt)
        x, y, z = self.at
        step = self.pace * dt
        to = (x + self.way[0] * step, y + self.way[1] * step, z)
        ahead = (x + self.way[0] * (step + .9), y + self.way[1] * (step + .9), z + 1.)
        ground = hunt.world.floor(*to)
        n = hunt.map.nearest(to, 1.6)
        if n is None or flat(hunt.map.at[n], to) > 1.1 or abs(hunt.map.at[n][2] - z) > .7 or not hunt.world.sees((x, y, z + 1.), ahead):
            self.stop(hunt, "dazed")                                   # a pillar, a wall, or the edge of something
            return
        if not self.mind.follows(to):
            self.stop(hunt, None)
            return
        self.at = to if ground is None else (to[0], to[1], ground)
        if not prey.gone and far(self.at, prey.at) < 1.5:
            hunt.said.append(("ram", self.at, self))
            self.stop(hunt, None)
        elif self.left <= 0.:
            self.stop(hunt, None)

    def stop(self, hunt, act):
        self.act, self.pace, self.cool = act, 0., 1.
        self.mind.rest = self.mind.r.uniform(*BETWEEN) * (.6 if self.mind.angry else 1.)
        if act:
            self.left = DAZED
            hunt.said.append(("crash", self.at, self))


def wake_up(hunt):
    """Puts it in front of the altar. Returns it, or None if this map has no such place."""
    n = hunt.map.nearest(LAIR, 4., main=True)
    if n is None or not home(hunt.map.at[n]):
        return None
    b = Boss(hunt.map.at[n], hunt.r.randrange(1 << 30))
    hunt.all.append(b)
    return b


def hoard(places, r):
    """What it keeps: the altar is full of the best things there are, and never locked. What it swallowed is on it when it dies."""
    I = loot.NAMES.index
    for s in places:
        if s.kind == "altar" and s.where & loot.CATHEDRAL:
            s.locked, s.done, s.inside = False, False, [I("Relic"), I("Silver chalice"), I(r.choice(("Relic", "Cutting of the growth", "Red-veined ichor", "Silver chalice")))] + [i for i in s.inside if i in {q[0] for q in loot.REQUESTS}]


def remains(at, r):
    """Its body, to search."""
    I = loot.NAMES.index
    return loot.Spot("Verger", at, loot.CATHEDRAL, 3., 6., [I("Red-veined ichor"), I("Cutting of the growth"), I(r.choice(("String of pearls", "Gold sovereign", "Pocket watch")))])
