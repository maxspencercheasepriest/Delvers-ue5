"""The Hollowed: how one thinks (Core/DelveMind.h's rules), how it gets about, and the hunt that ties them to you.
Plain numbers, no Unreal, checked on the real map by Scripts/test_loop.py. Metres and seconds in Unreal's directions."""
import math
import random

import guns as G
import sound_map as SM
import stairs
import water
from sound_map import far, flat

DORMANT, WANDER, LISTEN, INVESTIGATE, SEARCH, STALK, RUSH, RETREAT = range(8)
MOODS = ("Dormant", "Wander", "Listen", "Investigate", "Search", "Stalk", "Rush", "Retreat")
HEALTH = 130.                                                          # one shot to the head or BODY of them to the body, whatever the gun and however far off
BODY = 2
STRIKE, REACH, WINDUP, AGAIN = 26., 1.9, .35, 1.3                      # what a blow costs you, how near it must be, how long you have to step back, and the gap between blows
THINK = .1
EYES, WIDE = 1.62, .25
#         its size, for being shot at: the body from low to high, how thick, how far forward it leans at the top; the head's height, how far forward, how thick
SHAPES = {"Hollowed": (.25, 1.36, WIDE, 0., EYES, 0., .14), "Boss": (.35, 1.95, .42, 0., 2.35, 0., .22),
          "Gaunt": (.25, 1.42, WIDE, .06, 1.70, .27, .14),                                      # the ordinary one until version 115, and the Lighterman still, larger
          "Stooped": (.25, 1.33, WIDE, .12, 1.48, .29, .16),                                    # the ordinary ones since: bodies.HOLLOWED
          "Hunched": (.35, 2.0, .42, .45, 1.95, .86, .26)}                                    # the bought boss: chest out over its toes, head hanging in front
SHAPES["Swollen"] = (.35, 1.72, .44, .20, 2.06, .42, .19)                                    # the Surgeon: most of it is belly
SHAPES["Drowned"] = tuple(round(v * 1.36, 3) for v in SHAPES["Gaunt"])                   # the same two, larger: bodies.BIG says how much
SHAPES["Keeper"] = tuple(round(v * 1.14, 3) for v in SHAPES["Hunched"])


UNSEEN, REST = 130., 170.                                              # m from you: past the first its body is put away; past the second it waits where it is until something wakes it
NEAR = 45.                                                             # m from you: past this they don't trouble to feel for steps
HURRY = 2.5                                                            # m/s, when it is called by something like the train


def there(me, goal, near):
    """Has it got to a place, and not just to the floor above or below it?"""
    return flat(me, goal) < near and abs(me[2] - goal[2]) < 1.5


class Prey:
    """You, as it sees you."""
    def __init__(self):
        self.at, self.yaw, self.gait, self.moving = (0., 0., 0.), 0., SM.STILL, False
        self.lantern, self.hurt, self.gone, self.light = False, False, False, 0.    # gone: dead, or in the river where they won't follow
        self.shade = 1.                                                # how much of the usual distance you are seen from (the Snuffers' coat)
        self.swims = False                                             # in deep water, where one of them will


class Intent:
    def __init__(self, goal):
        self.goal, self.speed, self.attack, self.douse, self.call, self.pick = goal, 0., False, False, False, False


class Mind:
    def __init__(self, seed, at):
        self.r = random.Random(seed * 7919 + 13)
        self.curiosity, self.patience, self.boldness = (self.r.random() for _ in range(3))
        self.mood = WANDER if self.r.random() < .5 else DORMANT
        self.timer, self.interest, self.stalked, self.clue = 4. + 20. * self.r.random(), 0., 0., at
        self.called = 0.                                               # seconds it goes on hurrying to something it couldn't mistake

    def go(self, mood, seconds):
        self.mood, self.timer = mood, seconds
        if mood == STALK:
            self.stalked = 0.

    def think(self, me, prey, heard, sees, hurt, light, dt):
        """heard: the loudest thing since last time, or None. sees: how far off you are if it can see you, or None. light: on it."""
        R = self.r.random
        self.timer -= dt
        self.interest = max(0., self.interest - dt * .02)
        self.called = max(0., self.called - dt) if self.mood == INVESTIGATE else 0.
        out = Intent(me)
        if hurt:
            if R() < self.boldness * .7 and sees is not None:
                self.go(RUSH, 6.)
            else:
                self.go(RETREAT, 5. + 5. * R())
        if heard and self.mood not in (RUSH, RETREAT) and sees is None and not self.called:  # a noise first makes it go still and listen. It never charges at a sound
            self.interest += .25 + heard.level
            if self.mood != INVESTIGATE or heard.level > .25:
                x, y, z = heard.seems
                self.clue = (x + (R() * 2 - 1) * heard.doubt, y + (R() * 2 - 1) * heard.doubt, z)
            if self.mood in (DORMANT, WANDER, SEARCH):
                self.go(LISTEN, 1.2 + 3.5 * R() * (.5 + self.patience))
        if sees is not None:
            if self.mood not in (RUSH, RETREAT, STALK):
                self.interest += 1.
                self.go(STALK, 10. + 26. * self.patience * R())
            self.clue = prey.at
        m = self.mood
        if m == DORMANT:
            if self.timer <= 0.:
                self.go(WANDER, 8. + 20. * R())
                out.pick = True
        elif m == WANDER:
            out.speed, out.goal = .8, self.clue
            if self.timer <= 0.:
                self.go(DORMANT if R() < .4 else LISTEN, 3. + 9. * R())
        elif m == LISTEN:
            if self.timer <= 0.:
                if self.interest > .35 + .5 * (1. - self.curiosity):
                    self.go(INVESTIGATE, 25.)
                    out.call = R() < .15
                elif R() < .5:
                    self.go(WANDER, 8. + 16. * R())
                    out.pick = True
                else:
                    self.go(DORMANT, 6. + 12. * R())
        elif m == INVESTIGATE:                                         # goes quietly, and stops now and then to listen again
            out.speed, out.goal = .9 + .9 * self.boldness, self.clue
            if self.called:
                out.speed = HURRY + .5 * self.boldness
            elif R() < dt * .12 * (1. + self.patience):
                out.speed = 0.
            if there(me, self.clue, 1.6) or self.timer <= 0.:
                self.go(SEARCH, 8. + 14. * R() * (.5 + self.patience))
        elif m == SEARCH:
            out.speed, out.goal = .7, self.clue
            if there(me, self.clue, 1.2) and R() < dt * .35:           # pokes about where it thought you were
                out.pick = True
            if self.timer <= 0.:
                self.interest *= .4
                self.go(LISTEN if R() < .5 else WANDER, 4. + 8. * R())
        elif m == STALK:
            self.stalk(out, prey, sees, light, dt)
        elif m == RUSH:
            out.goal, out.speed = self.clue, 5.4
            out.attack = sees is not None and sees < 1.6
            if self.timer <= 0. or (sees is None and flat(me, self.clue) < 1.5):
                self.go(RETREAT if R() < .4 else SEARCH, 5. + 6. * R())
        elif m == RETREAT:
            out.goal, out.speed = self.clue, -3.2                      # minus: away from the goal
            if self.timer <= 0.:
                self.interest = .8
                self.go(LISTEN, 2. + 4. * R())
        return out

    def stalk(self, out, prey, sees, light, dt):
        """Keeps back, moves only under the sound of your own feet, freezes when you stop or turn round."""
        R = self.r.random
        self.stalked += dt
        out.goal = self.clue
        if sees is None:
            out.speed = 1.2
            if self.timer <= 0.:
                self.go(INVESTIGATE, 15.)
            return
        back, facing = 6. + 7. * self.patience, prey.facing
        if facing and (prey.lantern or light > .35):
            out.speed = -1.6 if sees < back else 0.
        elif prey.moving:
            out.speed = 2.2 if sees > back else -.8 if sees < back * .6 else .6
        if facing and prey.moving and sees < back * .8:                # you are walking at it: it slips off and lets you pass
            out.speed = -3.4
        out.douse = light > .3 and not facing and R() < dt * .10       # it would rather you had no lamp
        nudge = .002 + .013 * self.boldness
        nudge *= (1. if facing else 2.2) * (1.8 if prey.hurt else 1.) * (.2 if prey.lantern and facing else 1.)
        startled = self.stalked < 3. and self.boldness < .75           # bumped into you in the dark: most of them flinch first
        if startled and sees < back * .6:
            out.speed = -3.8
        if sees < 2.5 and not startled:
            nudge = .5 + self.boldness if facing else 1.5
        elif self.stalked < 6.:
            nudge = 0.
        elif sees > 14.:
            nudge *= .2
        if R() < nudge * dt:
            self.go(RUSH, 4. + 4. * R())
            out.call = R() < .4
        elif self.timer <= 0.:
            if R() < .45:                                              # thinks better of it, and may be back
                self.go(RETREAT, 5. + 6. * R())
            else:
                self.timer = 6. + 12. * R()


class Hollowed:
    boss, act, shape = False, None, SHAPES["Hollowed"]
    reach, windup, again, harm = REACH, WINDUP, AGAIN, STRIKE
    heavy, size = False, 1.
    film = {}                                                          # which move of its own shows what it is doing, if it has any: {what it is doing: the move}
    turn = 7.                                                          # how fast it can turn, radians a second

    def __init__(self, i, at, seed):
        self.i, self.at, self.yaw, self.health, self.mind = i, at, random.Random(seed).uniform(-math.pi, math.pi), HEALTH, Mind(seed, at)
        self.full, self.felt = HEALTH, (None, 0.)                      # felt: the last trigger pull that hit its body, and what that has done
        self.heard, self.stung, self.sees, self.dead = None, False, None, 0.   # dead: seconds since it fell
        self.clock, self.wind, self.cool, self.breath = .02 * i, 0., 0., 3. + 2. * i
        self.intent, self.path, self.goal, self.asking, self.since, self.pace, self.stuck = Intent(at), [], None, False, 9., 0., 0.
        self.feet, self.reeling, self.caught = stairs.Feet(self.heavy), 0., 0.   # reeling: how much longer it is no use for anything; caught: how much longer something has it by the leg

    alive = property(lambda self: self.health > 0.)

    def met(self, a, b):
        """Where a bullet going from a to b goes into it: (distance, facing, "MI_Flesh", self), or None. A head on a body."""
        if not self.alive:
            return None
        x, y, z = self.at
        best, L = None, far(a, b)
        if L < 1e-9:
            return None
        w = tuple((q - p) / L for p, q in zip(a, b))
        low_, high_, thick, lean, eyes, ahead, skull = self.shape
        fx, fy = math.cos(self.yaw), math.sin(self.yaw)
        for low, high, r in ((low_, high_, thick), (eyes, eyes, skull)):
            c = max(low, min(high, a[2] + w[2] * ((x - a[0]) * w[0] + (y - a[1]) * w[1]) - z))   # the height the line passes it at
            on = ahead if low == high else lean * (c - low) / (high - low)
            o = (a[0] - x - fx * on, a[1] - y - fy * on, a[2] - z - c)
            h = sum(p * q for p, q in zip(o, w))
            q = h * h - sum(p * p for p in o) + r * r
            if q <= 0. or sum(p * p for p in o) < r * r:               # missed, or started inside it
                continue
            d = -h - math.sqrt(q)
            if 0. <= d <= L and (best is None or d < best[0]):
                best = (d, tuple((p + v * d) / r for p, v in zip(o, w)), "MI_Flesh", self)
        return best

    def takes(self, much):
        return much

    def ear(self):
        return self.at

    def eye(self):
        return self.at[0], self.at[1], self.at[2] + self.shape[4]

    def reaches(self, prey):
        """Could it hit you from where it stands, the way it is facing?"""
        return True

    def fall(self, hunt):
        """It has just been killed."""

    def shot(self, gun, metres, height, power=1., cart=None):
        """What a bullet does to it. power: what it has left after any wood. cart: the same for everything fired by one pull of the trigger, which
        together does no more to the body than one shot does."""
        if part(self.shape, height) > 1.:
            return self.full * power * 1.001
        most = self.full / BODY * 1.001
        had = self.felt[1] if cart is not None and self.felt[0] is cart else 0.
        much = min(most - had, most * G.share(gun) * power)
        self.felt = (cart, had + much)
        return much

    def special(self, hunt, dt, prey):
        return False


class Hunt:
    """All of them, and you. world must have sees(a, b): is the line clear; and floor(x, y, z): height of the ground there, or None."""
    def __init__(self, sound, world, seed=0):
        self.map, self.world, self.r = sound, world, random.Random(seed)
        self.keen = lambda p: 1.                                       # how far they see somewhere, against the usual
        self.jobs, self.all, self.shut, self.said, self.shaken = SM.Jobs(), [], set(), [], 0.

    def release(self, spots):
        """spots: where they start, in order, or {which body: where}."""
        for i, p in spots.items() if isinstance(spots, dict) else enumerate(spots):
            n = self.map.nearest(p, main=True)
            if n is not None:
                self.all.append(Hollowed(i, self.map.at[n], self.r.randrange(1 << 30)))

    def noise(self, at, carry, by=None):
        """Something made a sound. Each one that could hear it works out where it seemed to come from."""
        source = self.map.nearest(at)
        if source is None:
            return
        if len(self.jobs.todo) > 24 and carry < 40.:                   # never fall behind for the sake of a footstep
            return
        for h in self.all:
            ear = self.map.nearest(h.ear()) if h.alive and h is not by and far(h.ear(), at) < carry * 1.5 else None
            if ear is not None:
                self.jobs.ask(self.map.hear(source, ear, carry), lambda what, h=h: self.catch(h, what))

    def summon(self, at, reach, spots):
        """Something so loud, and so well known, that everything within reach drops what it was doing and hurries there. spots: places to stand and wait for whoever comes."""
        for h in self.all:
            if h.alive and not h.boss and h.sees is None and far(h.at, at) < reach and flat(h.at, at) > 8. and h.mind.mood not in (RUSH, RETREAT, STALK):
                h.mind.clue = self.r.choice(spots or [at])
                h.mind.go(INVESTIGATE, 45.)
                h.mind.called = 45.

    def catch(self, h, what):
        if what and (h.heard is None or what.level > h.heard.level):
            h.heard = what

    def whom(self, h, prey):
        """Which of you it is after. There is more than one only in a match (flock.py)."""
        return prey

    def round_(self, h, prey):
        """Everybody a blow that reaches all round it could hit."""
        return [prey]

    def blow(self, what, h, prey):
        """It has hit somebody. what: strike or ram."""
        self.said.append((what, h.at, h))

    def hurt(self, h, much):
        """Returns True if that killed it."""
        if not h.alive:
            return False
        h.health -= h.takes(much)
        h.stung = True
        if not h.alive:
            h.fall(self)
        self.said.append(("hurt" if h.alive else "die", h.at, h))
        return not h.alive

    def reel(self, h, seconds):
        """Something heavy has knocked the sense out of it: it stops, and whatever blow it was about to land doesn't."""
        if h.alive and not h.boss:
            h.reeling, h.wind, h.cool = max(h.reeling, seconds), 0., max(h.cool, .4)

    def catch_leg(self, h, seconds):
        """Something has shut on its leg. It can turn, and reach for you, and that is all. A big one is only stopped for a moment. Returns False if there was no holding it."""
        if h.boss:
            return h.snared(self)
        h.caught, h.path, h.goal, h.pace = seconds, [], None, 0.
        return True

    def tick(self, dt, prey, seconds=.002):
        """Returns what happened: [(what, where, which)], what being call, breath, wind, strike, hurt, die or douse."""
        self.jobs.run(seconds)
        you = prey
        for h in self.all:
            if not h.alive:
                h.dead += dt
                continue
            prey = self.whom(h, you)
            if h.heard is None and not h.stung and h.mind.mood in (DORMANT, WANDER, LISTEN) and far(h.at, prey.at) > REST:
                continue
            if h.reeling > 0.:
                h.reeling, h.pace = h.reeling - dt, 0.
                continue
            h.clock -= dt
            h.cool -= dt
            h.breath -= dt
            if h.clock <= 0.:
                h.clock += THINK
                self.think(h, prey)
            if h.wind > 0.:
                h.wind -= dt
                if h.wind <= 0. and not prey.gone and far(h.at, prey.at) < h.reach and h.sees is not None and h.reaches(prey):
                    self.blow("strike", h, prey)
                    if not h.boss and h.mind.r.random() < .4:          # hits and runs
                        h.mind.go(RETREAT, 4. + 5. * h.mind.r.random())
            if h.breath <= 0.:
                h.breath = 5. + 9. * h.mind.r.random()
                if h.mind.mood not in (DORMANT, LISTEN):
                    self.said.append(("breath", h.at, h))
            h.caught = max(0., h.caught - dt)
            if not h.special(self, dt, prey):
                self.move(h, dt, prey)
        said, self.said = self.said, []
        return said

    def look(self, h, prey):
        """How far off you are if it can see you, or None."""
        if prey.gone:
            return None
        d = far(h.at, prey.at)
        reach = SM.seen_from(prey.light, prey.gait, prey.lantern) * self.keen(h.at) * prey.shade
        if h.mind.mood not in (STALK, RUSH) and d > 2.5:               # it hasn't noticed you yet, so which way it faces matters
            to = math.atan2(prey.at[1] - h.at[1], prey.at[0] - h.at[0])
            reach *= 1. if math.cos(to - h.yaw) > -.1 else .3
        if d > reach:
            return None
        eye = h.eye()
        tall = 1.0 if prey.gait == SM.CROUCH else 1.5
        x, y, z = prey.at
        return d if self.world.sees(eye, (x, y, z + tall)) or self.world.sees(eye, (x, y, z + .7)) else None

    def think(self, h, prey):
        h.sees = self.look(h, prey)
        dx, dy = h.at[0] - prey.at[0], h.at[1] - prey.at[1]
        prey.facing = dx * math.cos(prey.yaw) + dy * math.sin(prey.yaw) > .5 * max(.1, math.hypot(dx, dy))
        light = self.map.light(h.at)
        i = h.intent = h.mind.think(h.at, prey, h.heard, h.sees, h.stung, light, THINK)
        h.heard, h.stung = None, False
        if i.pick:
            for _ in range(8):                                         # somewhere round about, however big the map is
                a, d = self.r.uniform(-math.pi, math.pi), self.r.uniform(2., 7. if h.mind.mood == SEARCH else 25.)
                n = self.map.nearest((h.at[0] + d * math.cos(a), h.at[1] + d * math.sin(a), h.at[2]), 1.5, main=True)
                if n is not None:
                    h.mind.clue = self.map.at[n]
                    break
        if i.call:
            self.said.append(("roar" if h.boss else "call", h.at, h))
            if h.boss:
                h.begin("roar", h.bellow)
        if i.douse:
            lamps = [(far(at, h.at), k) for k, (at, _, can) in enumerate(self.map.lamps) if can and self.map.lit[k]]
            if lamps and min(lamps)[0] < 9.:
                k = min(lamps)[1]
                self.map.lit[k] = False
                self.said.append(("douse", self.map.lamps[k][0], k))
        if i.attack and not h.act and h.wind <= 0. and h.cool <= 0.:
            h.wind, h.cool = h.windup, h.windup + h.again
            self.said.append(("wind", h.at, h))
        h.since += THINK
        goal = self.away(h, i.goal) if i.speed < 0. else i.goal
        if i.speed and not h.asking and goal and (not h.path or h.since > (.5 if h.mind.mood == RUSH else 1.5)):
            n = self.map.nearest(goal, main=True)
            if n is not None and (n != h.goal or not h.path):
                a = self.map.nearest(h.at, main=True)
                if a is not None and a != n:
                    h.asking, h.since = True, 0.
                    self.jobs.ask(self.map.way(a, n, walk=True, shut=self.shut), lambda found, h=h, n=n: self.set_out(h, n, found))

    def away(self, h, of):
        """Somewhere to slip off to: the best of a few places nearby that are farther from you than it is now."""
        if h.path and h.goal is not None and far(self.map.at[h.goal], of) > far(h.at, of) + 1.:
            return self.map.at[h.goal]
        best = None
        me = far(h.at, of)
        for _ in range(16):
            a, d = self.r.uniform(-math.pi, math.pi), self.r.uniform(4., 21.)
            n = self.map.nearest((h.at[0] + d * math.cos(a), h.at[1] + d * math.sin(a), h.at[2]), 1.5, main=True)
            if n is None:
                continue
            p = self.map.at[n]
            if far(p, h.at) < 22. and far(p, of) > me + 2.:
                aside = (p[0] - h.at[0]) * (h.at[0] - of[0]) + (p[1] - h.at[1]) * (h.at[1] - of[1])
                score = aside / max(1., far(p, h.at)) / max(.1, me)
                if score > 0. and (best is None or score > best[0]):
                    best = (score, p)
        return best and best[1]

    def set_out(self, h, n, found):
        h.asking = False
        if found:
            h.path, h.goal = found[1][1:] if len(found[1]) > 1 else found[1], n
        else:
            h.path = []
            if self.shut:                                              # everything it found shut may have been a mistake: try them again
                self.shut.clear()

    def move(self, h, dt, prey):
        i = h.intent
        want = abs(i.speed) if h.wind <= 0. and h.caught <= 0. else 0.
        want = min(want, h.feet.limit()) * water.mire(h.at[0] * 100., h.at[1] * 100., h.at[2] * 100.)   # blood slows them as it slows you
        h.pace += (want - h.pace) * min(1., dt * (9. if want > h.pace else 14.))
        face, to, near = None, None, far(h.at, prey.at) < NEAR
        if not near:
            h.feet.forget()
        if h.sees is not None and (i.speed <= 0. and i.speed > -2. or h.mind.mood == RUSH):
            face = math.atan2(prey.at[1] - h.at[1], prey.at[0] - h.at[0])   # never takes its eyes off you
        if h.mind.mood == RUSH and h.sees is not None and h.sees < 6. and abs(prey.at[2] - h.at[2]) < .6:
            to, h.path = prey.at, []                                   # nothing in between: straight at you
            if h.sees < 1.1:
                h.pace = 0.
        elif h.path:
            to = self.map.at[h.path[0]]
        way = None
        if to and h.pace > .05:
            d, step = flat(h.at, to), h.pace * dt
            way = ((to[0] - h.at[0]) / max(d, 1e-6), (to[1] - h.at[1]) / max(d, 1e-6))
            k = min(1., step / max(d, 1e-6))
            z = h.at[2] + (to[2] - h.at[2]) * k
            x, y = h.at[0] + way[0] * min(step, d), h.at[1] + way[1] * min(step, d)
            ground = h.feet.feel(self.world.floor, (x, y, z), [to] + [self.map.at[n] for n in h.path[1:4]]) if near else self.world.floor(x, y, z)
            h.at = (x, y, z if ground is None else ground)
            if face is None:
                face = math.atan2(way[1], way[0])
            if h.path and d <= step + .12:
                was = h.path.pop(0)
                if h.path and not self.open(was, h.path[0]):           # a shut door or something new in the way: remember it and go round
                    self.shut |= {(was, h.path[0]), (h.path[0], was)}
                    h.path, h.goal = [], None
        if face is not None:
            turn = (face - h.yaw + math.pi) % (2 * math.pi) - math.pi
            h.yaw += max(-dt * h.turn, min(dt * h.turn, turn))
        ahead = math.cos(h.yaw) * way[0] + math.sin(h.yaw) * way[1] if way else 1.
        h.feet.tread(dt, h.pace, ahead)
        if h.pace <= .12 and h.feet.marks:                             # stopped on a stair: both feet on the one step
            h.at = (h.at[0], h.at[1], h.feet.height())

    def open(self, a, b):
        a, b = self.map.at[a], self.map.at[b]
        return self.world.sees((a[0], a[1], a[2] + 1.), (b[0], b[1], b[2] + 1.))


def part(shape, height):
    """How much worse than a body shot it is to be hit this far above its feet."""
    _, high, _, _, eyes, _, skull = shape
    return 2.5 if height > eyes - skull - .02 else 1. if height > high * .515 else .6


def damage(gun, metres, height, shape=SHAPES["Hollowed"]):
    """What a bullet does to the big one: gun is its entry in guns.py, height is how far above its feet it went in."""
    fade = max(0., min(1., (metres - gun["reach"] * .4) / (gun["reach"] * 1.2)))
    return gun["damage"] * (1. - .65 * fade) * part(shape, height)
