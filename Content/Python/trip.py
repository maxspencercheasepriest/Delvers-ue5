"""One trip down: your health, your pack, the ways out, and what you have to your name up top. Plain numbers, no Unreal.
Kept in Saved/Delver.json. Nothing is written until a trip is over, so stopping in the middle of one costs you nothing."""
import json
import math
import os

import loot

HEAL, HEAL_TIME = 45., 2.6
CARRY = 4                                                              # bandages you can have on you
#         what the shops sell: (which shop, cost, what it does)
PACKS = [(12., 0), (16., 40), (20., 110)]                              # room, and what the next size up costs
BANDAGE_COST = 8
START = {"money": 0, "renown": 0, "room": 12., "bandages": 2, "trips": 0, "out": 0, "lost": 0}


def read(path):
    kept = dict(START)
    try:
        with open(path) as f:
            old = json.load(f)
        for k in START:
            if isinstance(old.get(k), (int, float)) and old[k] >= 0:
                kept[k] = type(START[k])(old[k])
    except Exception:
        pass                                                           # nothing kept yet, or not readable: start again
    return kept


def write(path, what):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".new", "w") as f:
        json.dump(what, f)
    os.replace(path + ".new", path)                                    # so stopping Unreal half way through can't spoil it


class Wind:
    """Your stamina: running and jumping spend it, standing still brings it back fastest. Run right out and you have to get some back first."""
    RUNS, JUMP, WAIT, REST, MOVING, AGAIN = 9., 14., .8, 7., 11., 30.   # seconds of running; a jump's cost; seconds before it starts coming back; seconds to full, still and walking; how much before you can run again

    def __init__(self, left=100.):
        self.left, self.idle, self.blown = left, 0., False

    can = property(lambda self: self.left > 0. and not self.blown)

    def tick(self, dt, running, moving):
        self.idle = 0. if running else self.idle + dt
        if running:
            self.left = max(0., self.left - 100. / self.RUNS * dt)
        elif self.idle > self.WAIT:
            self.left = min(100., self.left + 100. / (self.MOVING if moving else self.REST) * dt)
        self.blown = self.left <= 0. or self.blown and self.left < self.AGAIN

    def jump(self):
        if self.left < self.JUMP or self.blown:
            return False
        self.left, self.idle = self.left - self.JUMP, 0.
        return True


class WayOut:
    """Call it, survive the wait, get in. at: where it is (m). near, high: how close counts as being there, across and up."""
    COMES, WAITS = 25., 40.

    def __init__(self, name, at, near, high, board):
        self.name, self.at, self.near, self.high, self.board = name, at, near, high, board
        self.state, self.left, self.aboard = "idle", 0., 0.

    def by(self, p, extra=0.):
        return math.hypot(p[0] - self.at[0], p[1] - self.at[1]) < self.near + extra and abs(p[2] - self.at[2]) < self.high

    def call(self):
        if self.state != "idle":
            return False
        self.state, self.left = "coming", self.COMES
        return True

    def tick(self, dt, p):
        """Returns "here" when it arrives, "gone" when it leaves without you, "out" when you are away, or None."""
        if self.state == "idle":
            return None
        self.left -= dt
        if self.state == "coming":
            if self.left <= 0.:
                self.state, self.left = "open", self.WAITS
                return "here"
            return None
        self.aboard = self.aboard + dt if self.by(p) else 0.
        if self.aboard >= self.board:
            return "out"
        if self.left <= 0. and not self.aboard:
            self.state = "idle"
            return "gone"
        return None


def ways():
    return [WayOut("lift", (-82., 8., -8.), 1.15, 2.2, 2.), WayOut("barge", (60., 16.5, 0.), 5.6, 2.2, 3.5)]


class Trip:
    """Lives as long as you are playing, across maps."""
    def __init__(self, path):
        self.path, self.kept = path, read(path)
        self.down, self.result, self.health, self.bandages, self.pack = False, None, 100., 0, loot.Pack()

    def begin(self, taken):
        self.down, self.result, self.taken, self.health = True, None, list(taken), 100.
        self.pack, self.bandages = loot.Pack(self.kept["room"]), max(1, min(CARRY, int(self.kept["bandages"])))   # somebody always presses one on you at the lift

    def end(self, how):
        """how: out, dead or drowned. Works out what it was worth and writes it down."""
        if not self.down:
            return self.result
        self.down, k = False, self.kept
        k["trips"] += 1
        if how == "out":
            paid, sold, renown, met = loot.settle(self.pack.items, self.taken)
            k["money"], k["renown"], k["bandages"], k["out"] = k["money"] + paid + sold, k["renown"] + renown, self.bandages, k["out"] + 1
        else:                                                          # everything you carried stays down there, the pack itself too
            paid = sold = 0
            met = []
            k["room"], k["bandages"], k["lost"] = START["room"], 0, k["lost"] + 1
        self.result = {"how": how, "paid": paid, "sold": sold, "met": met, "rows": self.pack.rows(), "items": list(self.pack.items), "taken": self.taken}
        write(self.path, k)
        return self.result

    def heal(self):
        self.bandages -= 1
        self.health = min(100., self.health + HEAL)

    def bigger(self):
        """The next size of pack: (room, cost), or None."""
        return next(((r, c) for r, c in PACKS if r > self.kept["room"]), None)

    def buy(self, what):
        """Returns bought, poor or full."""
        k = self.kept
        if what == "bandage":
            if k["bandages"] >= CARRY:
                return "full"
            cost = BANDAGE_COST
        else:
            if not self.bigger():
                return "full"
            room, cost = self.bigger()
        if k["money"] < cost:
            return "poor"
        k["money"] -= cost
        if what == "bandage":
            k["bandages"] += 1
        else:
            k["room"] = room
        write(self.path, k)
        return "bought"
