"""One trip down: your health, your pack, the ways out, and what you have to your name up top. Plain numbers, no Unreal.
Kept in Saved/Delver.json. Nothing is written until a trip is over, so stopping in the middle of one costs you nothing."""
import json
import math
import os
import random

import belt
import bounty
import factions
import guns
import lifts
import loot
import perks
import quests

HEAL, HEAL_TIME = 45., 2.6
CARRY = 4                                                              # bandages you can have on you
#         what the shops sell: (which shop, cost, what it does)
PACKS = [(12., 0), (16., 40), (20., 110)]                              # room, and what the next size up costs
BANDAGE_COST = 8
#         what the gunsmith in the square asks for each. The two at 0 are the Company's: you always have them, and you can't lose them for good
GUN_COSTS = {"Rifle": 0, "Revolver": 0, "Flintlock": 25, "Harmonica": 35, "Crank": 60, "Shotgun": 90, "Broomhandle": 120, "Harpoon": 140, "Turret": 190, "Krag": 230, "Volley": 260, "Steam": 320}
SOLD = [n for n in guns.ORDER if GUN_COSTS.get(n)]                     # what is on the gunsmith's list: not the Company's two, which you have already
CARRIED = 2                                                            # guns you can take down with you
ISSUE = [n for n in guns.ORDER if GUN_COSTS.get(n) == 0]                # (the ones with no price at all are only ever found)
HIRE = {"baker": 300, "marine": 400, "explorer": 400}                  # shillings, once, and they are yours for good
SCRAP_ROUNDS = 8                                                       # what a Scrapper has for the worn rifle that comes with them
for _side in factions.ALL.values():
    perks.also([u[0] for u in _side.unlocks])                          # what each faction has the mystic teach
START = {"money": 0, "renown": 0, "room": 12., "bandages": 2, "trips": 0, "out": 0, "lost": 0, "guns": ISSUE, "kit": ISSUE[:CARRIED], "belt": belt.START, "stash": {}, "clues": {}, "delvers": {}, "grown": {}, "scrappers": [], "yours": 0, "last": ISSUE[:CARRIED], "worn": [], "came": [], "quests": [0] * len(quests.QUESTS), "standing": {}, "colours": "", "wanted": ""}   # wanted: which of the big ones there is a price on


def read(path):
    kept = {k: list(v) if isinstance(v, list) else dict(v) if isinstance(v, dict) else v for k, v in START.items()}
    try:
        with open(path) as f:
            old = json.load(f)
        for k in START:
            if not isinstance(START[k], (list, dict)) and isinstance(old.get(k), (int, float)) and old[k] >= 0:
                kept[k] = type(START[k])(old[k])
        if isinstance(old.get("guns"), list):
            kept["guns"] = [n for n in guns.ORDER if n in old["guns"] or n in ISSUE]
        if isinstance(old.get("kit"), list):
            kept["kit"] = [n for n in dict.fromkeys(old["kit"]) if n in kept["guns"]][:CARRIED] or ISSUE[:CARRIED]
        for i, v in enumerate((old.get("belt") or [])[:len(belt.THINGS)]):
            kept["belt"][i] = max(0, min(belt.MOST[i], int(v)))
        for n, v in (old.get("stash") or {}).items():
            if n in loot.NAMES and int(v) > 0:
                kept["stash"][n] = int(v)
        for i in [i for i in belt.MELEE if kept["belt"][i]][1:]:       # a save from before there were spears may have something on the belt already
            kept["belt"][i] = 0
            kept["stash"][belt.THINGS[i][0]] = kept["stash"].get(belt.THINGS[i][0], 0) + 1
        for n, v in (old.get("delvers") or {}).items():
            if n in HIRE:
                kept["delvers"][n] = [max(0, int(q)) for q in v][:2]
        for n, q in (old.get("grown") or {}).items():
            if n in HIRE:
                kept["grown"][n] = perks.tidy(q)
        for q in (old.get("scrappers") or [])[:perks.SCRAPPERS]:
            if 0 <= int(q["id"]) < len(perks.NAMES) and all(q["id"] != o["id"] for o in kept["scrappers"]):
                kept["scrappers"].append(dict(perks.tidy(q), id=int(q["id"]), gift=max(0, int(q["gift"])), been=[max(0, int(v)) for v in q["been"]][:2]))
        kept["last"] = [n for n in dict.fromkeys(old.get("last") or kept["kit"]) if n in guns.ORDER][:CARRIED] or ISSUE[:CARRIED]
        kept["worn"] = [max(0, int(v)) for v in old.get("worn") or []][:1 + len(belt.THINGS)]
        kept["came"] = [max(0, int(v)) for v in old.get("came") or []][:4]
        for i, v in (old.get("clues") or {}).items():
            if int(i) < len(quests.QUESTS) and quests.QUESTS[int(i)].trail:
                kept["clues"][i] = max(0, min(len(quests.QUESTS[int(i)].trail), int(v)))
        for n, v in (old.get("standing") or {}).items():
            if n in factions.ALL:
                kept["standing"][n] = max(0, min(factions.MOST, int(v)))
        kept["wanted"] = old.get("wanted") if old.get("wanted") in bounty.KINDS else ""
        kept["colours"] = old.get("colours") if old.get("colours") in factions.ALL else ""
        for i, v in enumerate((old.get("quests") or [])[:len(quests.QUESTS)]):
            kept["quests"][i] = v if v in (0, 1, 2, 3) else 0
    except Exception:
        pass                                                           # nothing kept yet, or not readable: start again
    kept["wanted"] = kept["wanted"] or bounty.after(random)            # nobody has gone down yet, or the save is older than the bounties
    return kept


def write(path, what):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".new", "w") as f:
        json.dump(what, f)
    os.replace(path + ".new", path)                                    # so stopping Unreal half way through can't spoil it


class Wind:
    """Your stamina: running and jumping spend it, standing still brings it back fastest. Run right out and you have to get some back first."""
    RUNS, JUMP, WAIT, REST, MOVING, AGAIN = 9., 14., .8, 7., 11., 30.   # seconds of running; a jump's cost; seconds before it starts coming back; seconds to full, still and walking; how much before you can run again

    def __init__(self, left=100., rest=1.):
        """rest: how long it takes to come back, against the usual (perks.py)."""
        self.left, self.idle, self.blown, self.fresh, self.rest = left, 0., False, 0., rest

    can = property(lambda self: self.left > 0. and not self.blown)

    def brace(self, seconds):
        """A tonic: full, and nothing tires you for a while."""
        self.left, self.blown, self.fresh = 100., False, seconds

    def tick(self, dt, running, moving):
        if self.fresh > 0.:
            self.fresh, self.left, self.blown = self.fresh - dt, 100., False
            return
        self.idle = 0. if running else self.idle + dt
        if running:
            self.left = max(0., self.left - 100. / self.RUNS * dt)
        elif self.idle > self.WAIT * self.rest:
            self.left = min(100., self.left + 100. / (self.MOVING if moving else self.REST) / self.rest * dt)
        self.blown = self.left <= 0. or self.blown and self.left < self.AGAIN

    def jump(self):
        if self.left < self.JUMP or self.blown:
            return False
        self.left, self.idle = self.left - self.JUMP, 0.
        return True


class WayOut:
    """Call it, survive the wait, get in. at: where it is (m). near, high: how close counts as being there, across and up. loud: how far off they hear it coming."""
    def __init__(self, name, at, near, high, board, comes=25., waits=40., loud=60.):
        self.COMES, self.WAITS, self.loud = comes, waits, loud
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


class Lift(WayOut):
    """One that carries you up its shaft. It comes down when you ring; get in and it counts down, and if you are still in it at the end, up it goes. Nobody gets in, and it goes without them.
    lifts.py moves the cage by state and left. riding: you are in it and on your way."""
    COUNT = 5.                                                         # how long you have to stand in it
    count_out = 8.                                                     # how long after its time it still waits for another player who is in it

    def __init__(self, name, at, near, yaw, comes, waits, loud, ride):
        super().__init__(name, at, near, 2.2, self.COUNT, comes, waits, loud)
        self.yaw, self.RIDE, self.LEAVES, self.riding = yaw, ride, ride + 1., False
        self.go = False                                                # somebody else's count is up, so it leaves now (things.py)

    count = property(lambda self: max(1, math.ceil(self.board - self.aboard)))

    def inside(self, p):
        return lifts.within(self.name, self.at, self.yaw, p)

    def tick(self, dt, p, others=()):
        """Returns "here" when it is down, "leaving" when it starts up, "gone" if that was without you, "out" when you are away, or None. others: where the other players are: it waits for them as it does for you, and their own games say when it goes."""
        if self.state == "idle":
            return None
        self.left -= dt
        if self.state == "coming":
            if self.left <= 0.:
                self.state, self.left, self.aboard = "open", self.WAITS, 0.
                return "here"
        elif self.state == "open":
            self.aboard = self.aboard + dt if self.inside(p) else 0.
            if self.go or self.aboard >= self.board or self.left <= 0. and not self.aboard and (self.left < -self.count_out or not any(self.inside(q) for q in others)):
                self.state, self.left, self.riding, self.go = "leaving", self.LEAVES, self.aboard > 0., False
                return "leaving" if self.riding else "gone"
        elif self.riding and self.left <= self.LEAVES - self.RIDE:
            return "out"
        elif self.left <= 0.:
            self.state, self.left = "idle", 0.
        return None


class Train(WayOut):
    """The carriage, when the map has a signal box to call it from. It keeps to its own time: it leaves when it leaves, and what matters is whether you are in it.
    signal: where the lever is (m), and how near you must be. aboard is how long you have been in it. train.py moves the thing itself by state and left."""
    LEAVES, RIDE = 12., 5.                                             # how long until it is out of sight, and how much of that you see from inside
    #        while it is, with this long left, this is heard, and this far off by them
    TIMES = [("coming", 36., "answer", 140.), ("coming", 14., "whistle", 140.), ("coming", 5., "brakes", 140.), ("open", 24.9, "steam", 70.), ("open", 18., "steam", 70.), ("open", 12., "steam", 70.),
             ("open", 6., "warning", 140.), ("leaving", 11.9, "steam", 90.)]
    LEVER = 45.

    def __init__(self, at, near, signal, reach):
        super().__init__("carriage", at, near, 2.2, 3., 40., 25., 140.)
        self.signal, self.reach, self.riding = signal, reach, False
        self.inside = self.by                                          # train.py knows better, if it says

    mark = property(lambda self: self.signal if self.state == "idle" else self.at)   # what the compass points to

    def can_call(self, p):
        return self.state == "idle" and math.dist(p[:2], self.signal[:2]) < self.reach and abs(p[2] - self.signal[2]) < self.high

    def tick(self, dt, p):
        """Returns what there is to say, "here", "leaving", "gone" or "out", and everything there is to hear: [(what, how far off)]. Those are all that anybody else down there would need to be told."""
        if self.state == "idle":
            return None, []
        before, was = self.left, self.state
        self.left -= dt
        heard = [(what, far) for state, left, what, far in self.TIMES if state == was and self.left <= left < before]
        if was != "leaving":
            self.aboard = self.aboard + dt if was == "open" and self.inside(p) else 0.
        if was == "leaving" and self.riding and self.left <= self.LEAVES - self.RIDE:
            return "out", heard
        if self.left > 0.:
            return None, heard
        if was == "coming":
            self.state, self.left = "open", self.WAITS
            return "here", heard
        if was == "open":
            self.state, self.left, self.riding = "leaving", self.LEAVES, self.aboard > 0.
            return "leaving", heard
        self.state, self.left = "idle", 0.
        return None, heard


class Grate:
    """The service tunnel: nothing to call and nobody to wait for, but there is a grate over the ladder. A key opens it quietly. Without one you force it."""
    name, KEY, FORCE, CLIMB, QUIET, LOUD = "tunnel", 1.5, 14., 4., 5., 45.   # seconds with a key, without, and up the ladder; how far each is heard

    def __init__(self, at, near):
        self.at, self.near, self.open, self.done = at, near, False, 0.

    def by(self, p, extra=0.):
        return math.hypot(p[0] - self.at[0], p[1] - self.at[1]) < self.near + extra and abs(p[2] - self.at[2]) < 2.2

    def work(self, dt, held, key):
        """held: are you holding E beside it? Forcing it keeps what you have done; a key and the ladder start again. Returns "open", "out" or None."""
        takes = self.CLIMB if self.open else self.KEY if key else self.FORCE
        if not held:
            self.done = self.done if not (self.open or key) else 0.
            return None
        self.done += dt
        if self.done < takes:
            return None
        self.done = 0.
        if self.open:
            return "out"
        self.open = True
        return "open"


#        the ones exits.tsv can name that you call and wait for: how high they are, how long you stand in one, how long it takes to come, how long it waits, how far off that is heard
CALLED = {"carriage": (2.2, 3., 35., 30., 90.)}
#        the ones that carry you up a shaft: how long each takes to come, how long it waits, how far off that is heard, and how long the ride is. The trap is quickest, because it is only a platform
LIFTS = {"lift": (25., 40., 60., 15.), "hoist": (30., 35., 80., 13.), "trap": (20., 25., 60., 14.), "room": (35., 40., 70., 15.)}
EXITS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Data", "exits.tsv")


def ways(path=EXITS):
    """The lift and the barge, and whichever of the others the map has: exits.tsv says where, in the layouts' metres (y the other way round from here).
    A line for the signal turns the carriage into a train that comes and goes. A lift's line ends with which way it faces."""
    signal = None
    out = [Lift("lift", (-82., 8., -8.), 3.15, -90., *LIFTS["lift"]), WayOut("barge", (60., 16.5, 0.), 5.6, 2.2, 3.5)]
    if os.path.isfile(path):
        with open(path) as f:
            for line in f:
                q = line.split("#")[0].split()
                if len(q) == 6 and q[0] in LIFTS:
                    x, y, z, near, yaw = map(float, q[1:])
                    out.append(Lift(q[0], (x, -y, z), near, -yaw, *LIFTS[q[0]]))
                if len(q) == 5 and q[0] in ("tunnel", "signal", *CALLED):
                    x, y, z, near = map(float, q[1:])
                    if q[0] == "signal":
                        signal = (x, -y, z), near
                        continue
                    out.append(Grate((x, -y, z), near) if q[0] == "tunnel" else WayOut(q[0], (x, -y, z), near, *CALLED[q[0]]))
    return [Train(w.at, w.near, *signal) if signal and w.name == "carriage" else w for w in out]


class Trip:
    """Lives as long as you are playing, across maps."""
    def __init__(self, path):
        self.path, self.kept, self.who = path, read(path), ""
        self.belt = list(self.kept["belt"])
        self.tally = factions.Tally()
        self.down, self.result, self.health, self.bandages, self.pack = False, None, 100., 0, loot.Pack()
        self.count, self.spared = [0, 0, 0], False                     # Hollowed, big ones and things gone through this trip; has Not Yet been used
        self.carrying = list(self.kit)                                 # the guns you have on you down there, which changes as you find others

    scrap = property(lambda self: self.who.startswith("scrapper"))
    perks = property(lambda self: factions.perks(self.kept["colours"], self.kept["standing"]) & set((self.person(self.who) or {}).get("perks") or ()))   # what a faction's perks do for whoever went last: learnt from the mystic, and you wear the colours
    kit = property(lambda self: ["Rifle"] if self.scrap else self.kept["kit"])

    def hire(self, name):
        """Returns True if you could pay. delvers: {name: [times they have been down, times they came back]}."""
        k = self.kept
        if name in k["delvers"] or k["money"] < HIRE[name]:
            return False
        k["money"] -= HIRE[name]
        k["delvers"][name] = [0, 0]
        write(self.path, k)
        return True

    # ---- levels and perks (perks.py). who: a Delver's name, or "scrapper" and the number of theirs
    def person(self, who):
        """Their experience and perks: {xp, perks, new}, or None if you have nobody like that."""
        if who.startswith("scrapper"):
            return next((q for q in self.kept["scrappers"] if "scrapper%d" % q["id"] == who), None)
        return self.kept["grown"].setdefault(who, perks.fresh()) if who in HIRE else None

    def can(self, key):
        """Has whoever is down there now got this perk?"""
        return self.down and key in ((self.person(self.who) or {}).get("perks") or ())

    def rank(self):
        """Your own level, which nobody's death takes away."""
        return perks.level(self.kept["yours"], True)[0]

    def unspent(self, who):
        """Is there a perk this one could learn now?"""
        return bool(self.person(who)) and any(self.offer(who, k) == "teach" for k in perks.COST)

    def offer(self, who, key):
        """What the mystic says to somebody about a perk: "has", "fresh" (learnt since they last went down, so it can be taken back), "teach", "dear" (not enough points) or "locked"."""
        q = self.person(who)
        if not q:
            return "locked"
        if key in q["perks"]:
            return "fresh" if key in q["new"] else "has"
        side = next((n for n, f in factions.ALL.items() if key in [u[0] for u in f.unlocks]), None)
        if side and [u[0] for u in factions.ALL[side].unlocks].index(key) >= factions.unlocked(self.kept["standing"].get(side, 0)) or self.rank() < perks.RANK[key]:
            return "locked"
        return "teach" if perks.points(q) >= perks.COST[key] else "dear"

    def learn(self, who, key):
        """Learns it, or takes it back if they haven't been down since. Returns True if anything changed."""
        said, q = self.offer(who, key), self.person(who)
        if said == "teach":
            q["perks"].append(key)
            q["new"].append(key)
        elif said == "fresh":
            q["perks"].remove(key)
            q["new"].remove(key)
        else:
            return False
        write(self.path, self.kept)
        return True

    def take_on(self, r=random):
        """Another Scrapper, free. Returns what they are called here, or None if you have as many as you can."""
        if len(self.kept["scrappers"]) >= perks.SCRAPPERS:
            return None
        q = perks.scrapper(self.kept["scrappers"], r)
        self.kept["scrappers"].append(q)
        write(self.path, self.kept)
        return "scrapper%d" % q["id"]

    def let_go(self, who):
        q = self.person(who) if who.startswith("scrapper") else None
        if q:
            self.kept["scrappers"].remove(q)
            write(self.path, self.kept)
        return bool(q)

    def grow(self, how):
        """What a trip teaches: whoever went, if they came back, and you either way."""
        k, q = self.kept, self.person(self.who)
        fetched = sum(quests.FIRST <= i < belt.FIRST for i in set(self.pack.items))
        k["came"] = perks.earned(*self.count, how == "out", self.pack.worth, fetched)
        k["yours"] += sum(k["came"])
        if q and how == "out":
            q["xp"], q["new"] = q["xp"] + sum(k["came"]), []
        elif self.scrap:
            self.kept["scrappers"] = [o for o in k["scrappers"] if o is not q]
        elif q:
            k["grown"][self.who] = perks.fresh()

    def refill(self):
        """Puts back what they went down with, as far as the stash has it."""
        k = self.kept
        for i, much in enumerate(k["worn"]):
            name = belt.THINGS[i - 1][0] if i else loot.NAMES[loot.BANDAGE]
            have = lambda: k["belt"][i - 1] if i else k["bandages"]
            while have() < min(much, CARRY if not i else belt.MOST[i - 1]) and (not i or belt.room_for(k["belt"], i - 1)) and self.lift(name):
                if i:
                    k["belt"][i - 1] += 1
                else:
                    k["bandages"] += 1

    def begin(self, taken, who=""):
        """A Scrapper goes down with their own few things and nothing of yours, so there is nothing of yours to lose."""
        self.who, self.tally = who, factions.Tally()
        self.down, self.result, self.taken, self.health = True, None, list(taken), 100.
        self.belt, self.carrying = list(self.kept["belt"]), list(self.kit)
        self.count, self.spared = [0, 0, 0], False
        more = perks.MULE if self.can("mule") else 0.
        if self.scrap:
            self.belt, self.pack, self.bandages = [0] * len(belt.THINGS), loot.Pack(START["room"] + more), 1
            return
        now, was = [self.kept["bandages"]] + self.belt, self.kept["worn"]
        self.kept["worn"] = [max(v, was[i] if i < len(was) else 0) for i, v in enumerate(now)]   # what you like to have on you, even if you couldn't this time
        self.pack, self.bandages = loot.Pack(self.kept["room"] + more), max(1, min(CARRY, int(self.kept["bandages"])))   # somebody always presses one on you at the lift

    laden = property(lambda self: len(self.carrying) >= CARRIED)

    def take_gun(self, name, held):
        """Picks up one you have found. held: the one in your hands, which is what you put down if you have two already. Returns that, or None."""
        left = (held if held in self.carrying else self.carrying[0]) if self.laden else None
        self.carrying = [name if n == left else n for n in self.carrying] + ([] if left else [name])
        return left

    def end(self, how):
        """how: out, dead or drowned. Works out what it was worth and writes it down."""
        if not self.down:
            return self.result
        self.down, k = False, self.kept
        k["trips"] += 1
        been = (self.person(self.who) or {}).get("been") if self.scrap else None
        if been:
            been[0], been[1] = been[0] + 1, been[1] + (how == "out")
        self.grow(how)
        if self.who in HIRE:
            been = k["delvers"].setdefault(self.who, [0, 0])
            been[0], been[1] = been[0] + 1, been[1] + (how == "out")
        if how == "out":
            got = bounty.proofs(self.pack.items)                       # paid on the spot, not put in the stash
            things = [i for i in self.pack.items if not quests.FIRST <= i < belt.FIRST and i not in got]
            wanted = {r[0] for r, on in zip(loot.REQUESTS, self.taken) if on}
            paid, renown, met, left = loot.settle(things + [loot.NAMES.index(n) for n, v in k["stash"].items() if loot.NAMES.index(n) in wanted for _ in range(v)], self.taken)
            paid, renown = paid + sum(loot.WORTH[i] for i in got), renown + bounty.THANKS * len(got)
            for i in wanted:                                           # (what was in the stash already is counted again below)
                k["stash"].pop(loot.NAMES[i], None)
            for i in left:
                k["stash"][loot.NAMES[i]] = k["stash"].get(loot.NAMES[i], 0) + 1
            for i in self.pack.items:
                if quests.FIRST <= i < belt.FIRST and self.pack.items.count(i) >= quests.QUESTS[i - quests.FIRST].many:
                    k["quests"][i - quests.FIRST] = quests.FOUND
            for i in self.deeds():
                k["quests"][i] = quests.FOUND
            k["money"], k["renown"], k["out"] = k["money"] + paid, k["renown"] + renown, k["out"] + 1
            if self.scrap:                                             # what they found for a belt they haven't got goes in your stash
                for n, v in [(t[0], v) for t, v in zip(belt.THINGS, self.belt)] + [(loot.NAMES[loot.BANDAGE], self.bandages - 1)]:
                    if v > 0:
                        k["stash"][n] = k["stash"].get(n, 0) + v
            else:
                k["bandages"], k["belt"] = self.bandages, list(self.belt)
                k["guns"] = [n for n in k["guns"] if n in ISSUE or n not in k["kit"]]   # what you took down and put down is still down there
                k["kit"] = list(self.carrying)
            k["guns"] = [n for n in guns.ORDER if n in k["guns"] or n in self.carrying]   # what you found is yours
        else:                                                          # everything you carried stays down there, the pack itself too
            paid = 0
            met = got = []
            k["lost"] += 1
            if not self.scrap:
                k["guns"] = [n for n in k["guns"] if n in ISSUE or n not in k["kit"]]
                k["kit"] = ([n for n in k["kit"] if n in ISSUE] + [n for n in ISSUE if n not in k["kit"]])[:CARRIED]   # (the Company always has another)
                k["room"], k["bandages"], k["belt"] = START["room"], 0, [0] * len(belt.THINGS)
        if not self.scrap:
            self.refill()
        self.result = {"how": how, "paid": paid, "met": met, "rows": self.pack.rows(), "items": list(self.pack.items), "taken": self.taken, "bounty": len(got)}
        k["wanted"] = bounty.after(random)
        write(self.path, k)
        return self.result

    def heal(self):
        self.bandages -= 1
        self.health = min(100., self.health + (perks.HEALER if self.can("healer") else HEAL))

    def mend(self):
        """The medkit: good as new."""
        self.belt[belt.MEDKIT] -= 1
        self.health = 100.

    # ---- the stash: what you brought up and haven't sold. Nothing in it can be lost
    def stashed(self):
        """[(name, how many)], dearest first."""
        return sorted(self.kept["stash"].items(), key=lambda q: (-loot.WORTH[loot.NAMES.index(q[0])], q[0]))

    def lift(self, name):
        """Takes one out. False if there is none."""
        s = self.kept["stash"]
        if s.get(name, 0) < 1:
            return False
        s[name] -= 1
        if not s[name]:
            del s[name]
        return True

    def sell(self, name):
        if self.lift(name):
            self.kept["money"] += loot.WORTH[loot.NAMES.index(name)]
            write(self.path, self.kept)
            return True
        return False

    def sell_all(self, taken):
        """Everything but what goes on your belt and what somebody has asked you for."""
        keep = {loot.NAMES[r[0]] for r, on in zip(loot.REQUESTS, taken) if on} | {t[0] for t in belt.THINGS} | {loot.NAMES[loot.BANDAGE]}
        got = 0
        for n, v in list(self.kept["stash"].items()):
            if n not in keep:
                got += v * loot.WORTH[loot.NAMES.index(n)]
                del self.kept["stash"][n]
        self.kept["money"] += got
        write(self.path, self.kept)
        return got

    def put_away(self, i):
        """From your belt into the stash: one of belt.THINGS, or -1 for a bandage."""
        k = self.kept
        name = loot.NAMES[loot.BANDAGE] if i < 0 else belt.THINGS[i][0]
        if (k["bandages"] if i < 0 else k["belt"][i]) < 1:
            return False
        if i < 0:
            k["bandages"] -= 1
        else:
            k["belt"][i] -= 1
        k["stash"][name] = k["stash"].get(name, 0) + 1
        if len(k["worn"]) > i + 1:                                     # you meant to leave it behind, so it isn't put back
            k["worn"][i + 1] = k["bandages"] if i < 0 else k["belt"][i]
        write(self.path, k)
        return True

    def swap(self, i):
        """Only one thing to hit them with hangs on your belt at a time, so whatever is there makes way for this one and goes in the stash. Returns True if something did."""
        had = next((k for k in belt.MELEE if self.kept["belt"][k]), None) if i in belt.MELEE else None
        return had not in (None, i) and self.put_away(had)

    def take_out(self, name):
        """Out of the stash and onto your belt, if it is that sort of thing and there is room."""
        k = self.kept
        i = next((i for i, t in enumerate(belt.THINGS) if t[0] == name), None)
        if k["stash"].get(name):
            self.swap(i)
        if name == loot.NAMES[loot.BANDAGE]:
            if k["bandages"] >= CARRY or not self.lift(name):
                return False
            k["bandages"] += 1
        elif i is None or not belt.room_for(k["belt"], i) or not self.lift(name):
            return False
        else:
            k["belt"][i] += 1
        write(self.path, k)
        return True

    def buy_belt(self, i):
        """Returns bought, traded (what you had to hit them with is in your stash), poor or full."""
        k = self.kept
        if not belt.PRICE[i] or k["belt"][i] >= belt.MOST[i]:
            return "full"
        if k["money"] < belt.PRICE[i]:
            return "poor"
        k["money"] -= belt.PRICE[i]
        had = self.swap(i)
        k["belt"][i] += 1
        write(self.path, k)
        return "traded" if had else "bought"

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

    def buy_gun(self, name):
        """Returns bought, poor or full (you have one)."""
        k = self.kept
        if name in k["guns"]:
            return "full"
        if k["money"] < GUN_COSTS[name]:
            return "poor"
        k["money"] -= GUN_COSTS[name]
        k["guns"] = [n for n in guns.ORDER if n in k["guns"] or n == name]
        if name in k["last"]:                                          # one you used to carry goes straight back in your hands
            k["kit"] = ([n for n in k["last"] if n in k["guns"]] + [n for n in k["kit"] if n not in k["last"]])[:CARRIED]
        elif len(k["kit"]) < CARRIED:
            k["kit"] = k["kit"] + [name]
            k["last"] = list(k["kit"])
        write(self.path, k)
        return "bought"

    def pick(self, name):
        """The loadout: takes a gun you own, or leaves it behind. With both hands full it swaps for the one you chose longest ago."""
        k = self.kept
        if name not in k["guns"]:
            return False
        if name in k["kit"]:
            if len(k["kit"]) < 2:                                      # you don't go down with nothing
                return False
            k["kit"] = [n for n in k["kit"] if n != name]
        else:
            k["kit"] = (k["kit"] + [name])[-CARRIED:]
        k["last"] = list(k["kit"])
        write(self.path, k)
        return True

    def agree(self, i):
        self.kept["quests"][i] = quests.ASKED
        write(self.path, self.kept)

    def deeds(self):
        """The jobs you have on that are something done, and that this trip has done as things stand."""
        return [i for i, q in enumerate(quests.QUESTS) if q.deed and self.kept["quests"][i] == quests.ASKED and self.tally.met(q.deed, self.pack.worth)]

    # ---- the factions
    def please(self, side, much):
        s = self.kept["standing"]
        s[side] = min(factions.MOST, s.get(side, 0) + much)

    def wear(self, side):
        """Puts a faction's colours on, or takes them off if you have them on."""
        self.kept["colours"] = "" if self.kept["colours"] == side else side
        write(self.path, self.kept)

    def give(self, side, name):
        """Hands a faction one of the things it wants out of your stash. No money in it, only standing."""
        much = dict(factions.ALL[side].wants).get(name)
        if not much or self.kept["standing"].get(side, 0) >= factions.MOST or not self.lift(name):
            return False
        self.please(side, much)
        write(self.path, self.kept)
        return True

    def hand_over(self, i):
        k, q = self.kept, quests.QUESTS[i]
        k["quests"][i], k["money"] = quests.DONE, k["money"] + q.pays
        if q.side:
            self.please(q.side, q.thanks)
        else:
            k["renown"] += q.thanks
        write(self.path, k)
