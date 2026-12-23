"""The jobs that are more than fetching: finding out what became of somebody who is missing, and drawing ichor yourself. The people, the words and the pay are
in quests.py. Metres and seconds."""
import math

import loot
import quests as Q

SOURCES = ("Ichor_Tank", "Ichor_Stand", "Ichor_Portable")              # what ichor can be drawn from
DRAW, HISS, BURST = 3.6, 7., 20.                                       # how long it takes, how far it is heard while you do it, and when the seal goes at the end


def sources(layout, m):
    """Everything ichor can be drawn from that you can stand beside."""
    out = []
    with open(layout) as f:
        for line in f:
            q = line.split("\t")
            if q[0] != "mesh" or q[1] not in SOURCES:
                continue
            at = tuple(float(v) / 100. for v in q[2:5])
            n = m.nearest(at, 2.6, main=True)
            if n is not None and math.hypot(m.at[n][0] - at[0], m.at[n][1] - at[1]) < 1.7 and abs(m.at[n][2] - at[2]) < 1.3:
                out.append(at)
    return out


class Contracts:
    def __init__(self, loop, clues):
        """clues: {quest: the actor for what a missing person left behind}."""
        self.loop, self.clues = loop, clues
        self.path, self.left, self.drawing, self.what = {}, [], 0., None   # path: {quest: every place on the trail}; left: ichor not drawn from yet

    def place(self, m, path, layout):
        """Sets out the trail of everybody you are looking for. Returns {quest: where to look first}."""
        self.path = path
        wanted = [i for i, q in enumerate(Q.QUESTS) if q.many > 1 and self.loop.trip.kept["quests"][i] == Q.ASKED]
        self.what = wanted[0] if wanted else None
        self.left = sources(layout, m) if wanted else []
        return {i: p[min(self.stage(i), len(p) - 1)] for i, p in path.items()}

    def stage(self, i):
        """How many of the things somebody left behind you have seen."""
        return self.loop.trip.kept["clues"].get(str(i), 0)

    def clue(self, i):
        """Is the next thing on this trail something to read, and not the end of it?"""
        return i in self.path and self.stage(i) < len(Q.QUESTS[i].trail)

    def read(self, i):
        """You look at what they left. What you know now stays known, whatever happens to you."""
        k = self.stage(i)
        self.loop.trip.kept["clues"][str(i)] = k + 1
        self.loop.goods[i] = self.path[i][k + 1]
        self.loop.show(i)
        self.loop.say(Q.QUESTS[i].trail[k][1], 9.)
        self.loop.play("Take", .5, 1.3)

    # ---- drawing ichor
    def short(self):
        i = self.what
        return i is not None and self.loop.trip.pack.items.count(Q.FIRST + i) < Q.QUESTS[i].many

    def source(self):
        l = self.loop
        x, y, z = l.feet()
        yaw, best = math.radians(l.pc.get_control_rotation().yaw), None
        for at in self.left:
            dx, dy = at[0] - x, at[1] - y
            d = math.hypot(dx, dy)
            if d < 1.9 and abs(at[2] - z) < 1.4 and (d < .5 or (dx * math.cos(yaw) + dy * math.sin(yaw)) / d > .5) and (best is None or d < best[0]):
                best = (d, at)
        return best and best[1]

    def tick(self, dt, use):
        """Returns True while you are at something ichor can be drawn from, so that E isn't for anything else."""
        l = self.loop
        at = self.source() if self.short() and not (l.swimming or l.open or l.binding) else None
        if at is None:
            self.drawing = 0.
            return False
        l.spot = None
        if not use:
            self.drawing = 0.
            if l.open_to_say():
                l.say("E   Draw off some ichor", .05)
            return True
        if self.drawing < 0.:
            return True
        before, self.drawing = self.drawing, self.drawing + dt
        l.bar = min(1., self.drawing / DRAW)
        if int(before / 1.1) != int(self.drawing / 1.1) or not before:
            l.play("Drink", .5, l.r.uniform(.6, .7))
            l.hunt.noise(at, HISS)
        if self.drawing >= DRAW:
            self.drawing = -1.
            if not l.trip.pack.add(Q.FIRST + self.what):
                l.say("Your pack is full. Open it and press a number to leave something", 5.)
                return True
            self.left.remove(at)
            l.found = [[Q.FIRST + self.what, 4.5]] + l.found[:2]
            l.play("Fuse", .5, 1.3)
            l.hunt.noise(at, BURST)
            l.say("That's all it will give you. Find another" if self.short() else "That's enough ichor. Get it out", 4.)
        return True

    def notes(self):
        """What the journal says about somebody missing: {quest: words}."""
        return {i: Q.QUESTS[i].trail[self.stage(i) - 1][2] for i in range(len(Q.QUESTS)) if Q.QUESTS[i].trail and self.stage(i)}
