"""Playing with others: up to four teams of up to four, each trying to get out of the same Delve alive. Plain numbers, no Unreal, checked by Scripts/test_net.py.
net.py carries what is said; mates.py draws the others and lets you shoot them.

What the host settles for everybody: who is in which team, where each team starts, what a shot does, and what has become of the Delve (class Delve): which of the big ones it is,
who is dead, what is left in everything that has been opened, and the lamps, glass, traps and ways out (things.py). Your own health is kept by your own game, which is told when somebody has hurt you and says so when it has killed you.
The Hollowed are run by one of those who are down there, the keeper, whom the host picks (flock.py). It can't always be the host, who may be in the square or dead.
Not shared: crows, loose chains and what you knock over. Each of you has your own."""
import collections
import math
import random

import arrivals
import belt as B
import boss as BO
import bounty
import flock
import guns as G
import net
import things

TEAMS, SIZE = 4, 4                                                     # teams in a match, players in a team
NAMES = ("Red", "Blue", "Green", "Gold")                               # what the teams are called
APART = 150.                                                           # m there should be between two teams' starts, if there is any such place left
AFTER = 3.                                                             # seconds a whole team has to be back up before it is given somewhere else to start
BEHIND = .12                                                           # seconds late the others are drawn, so that there is always a next place to move towards
AHEAD = .2                                                             # how long somebody is carried on the way they were going when nothing more comes
OLD = 8.                                                               # seconds without news until somebody is no longer drawn: loading a map, or gone
JUMP = 6.                                                              # m between two states that is not walking: they were put somewhere else
GUNS = G.ORDER
HEALTH = 100.
GROUP, WAIT = 4, 60.                                                   # players go down together once this many want to, or when the first of them has waited this many seconds. The host can turn it off
CLOSE = 90.                                                            # m from the other teams at which somebody may still follow their own team to where it started
COMING = 90.                                                           # seconds a place is kept clear for somebody whose map is still loading
LAPSE = 2.5                                                            # seconds without news of the keeper until somebody else who is down there runs the Hollowed
TO_KEEPER = ("noise", "bite", "daze", "summon")                        # what the others tell the keeper
FROM_KEEPER = ("struck", "heard", "fell")
BACK = ("refill", "forget", "rise", "boss")                           # what the keeper has brought back or cleared away
MANY = 2000                                                            # things there can be that have changed (things.py)
BOSS = "boss"                                                          # what the big one's body is called among the things to search


def harm(gun, head, power, had=0.):
    """What one bullet does to a player. had: what the rest from the same pull of the trigger has done already, which altogether is never more than one full shot."""
    g = G.GUNS[gun]
    return HEALTH * 1.01 if head else max(0., min(g["player"] - had, g["player"] * G.share(g) * max(0., min(1., power))))


def starts(r, was=(), keep=None, near=False, all_=None):
    """Which of the places in starts.tsv each team begins at, by name. was: the last ones. keep: {team: name} of those that stay. near: all at one place, to try things out."""
    all_ = arrivals.places() if all_ is None else all_
    at = {n: p for n, p, _ in all_}
    out = dict(keep or {})
    if near:
        one = next(iter(out.values()), None) or r.choice([n for n in at if n not in was] or list(at))
        return [one] * TEAMS
    for t in [t for t in range(TEAMS) if t not in out]:
        free = [n for n in at if n not in out.values()] or list(at)
        gap = {n: min([math.dist(at[n], at[q]) for q in out.values()] or [1e9]) for n in free}
        far = [n for n in free if gap[n] >= APART] or sorted(free, key=lambda n: -gap[n])[:2]
        last = was[t] if t < len(was) else None
        out[t] = r.choice([n for n in far if n != last] or far)
    return [out[t] for t in range(TEAMS)]


def groups(environ):
    """(how many go down together, how long the first waits at most), as a .bat file may say: DELVERS_GROUP, where 1 or less lets everybody go when they like, and DELVERS_WAIT."""
    def one(name, usual, low, high):
        try:
            return max(low, min(high, int(environ.get(name) or usual)))
        except ValueError:
            return usual
    return one("DELVERS_GROUP", GROUP, 1, TEAMS * SIZE), float(one("DELVERS_WAIT", int(WAIT), 1, 600))


def seat(r, team, was, foes, mates, used):
    """Which place a team starts at now. was: the one it was to have. foes: where the other teams are. mates: is any of its own down there already? used: {the places others start at}"""
    at = {n: p for n, p, _ in arrivals.places()}
    gap = {n: min([math.dist(p, q) for q in foes] or [1e9]) for n, p in at.items() if n not in used}
    if gap.get(was, -1.) >= (CLOSE if mates else APART):
        return was
    far = [n for n in gap if gap[n] >= APART] or sorted(gap, key=lambda n: -gap[n])[:2]
    return r.choice([n for n in far if n != was] or far)


class Track:
    """Somebody else's way through the world, out of the states that come in now and then."""
    def __init__(self):
        self.all, self.late, self.came = collections.deque(maxlen=12), None, -1e9   # late: how far their clock is behind ours, by the quickest packet; came: when there was last news

    def hear(self, s, now):
        if self.all and s.when == self.all[-1].when:
            return
        if self.all and (s.when < self.all[-1].when or math.dist(s.at, self.all[-1].at) > JUMP or (s.flags ^ self.all[-1].flags) & net.DOWN):
            if s.when < self.all[-1].when:
                self.late = None
            self.all.clear()
        gap = now - s.when
        self.late = gap if self.late is None or gap < self.late else self.late + min(gap - self.late, .002)
        self.came = now
        self.all.append(s)

    def fresh(self, now):
        return bool(self.all) and now - self.came < OLD

    def now(self, now):
        """A State for this moment, or None."""
        if not self.fresh(now):
            return None
        t, q = now - self.late - BEHIND, self.all
        if t <= q[0].when:
            return q[0]
        for a, b in zip(q, list(q)[1:]):
            if t < b.when:
                k = (t - a.when) / (b.when - a.when)
                mix = lambda u, v: u + (v - u) * k
                turn = (b.yaw - a.yaw + 180.) % 360. - 180.
                return b._replace(at=tuple(map(mix, a.at, b.at)), yaw=a.yaw + turn * k, pitch=mix(a.pitch, b.pitch), v=tuple(map(mix, a.v, b.v)), eye=mix(a.eye, b.eye), when=t)
        s = q[-1]
        on = min(AHEAD, t - s.when)
        return s._replace(at=tuple(p + v * on for p, v in zip(s.at, s.v)), v=s.v if t - s.when < AHEAD else (0., 0., 0.), when=t)


class Delve:
    """What everybody has to agree on about the one that is being searched. It goes on for as long as somebody hosts it, and fills itself again bit by bit (refill.py)."""
    def __init__(self, n=0, seed=0, boss="", first=""):
        self.n, self.seed, self.boss, self.keeper = n, seed, boss, None   # boss: one of bounty.KINDS
        self.first = first or boss                                     # the one it began with, which the seed puts things round
        self.when, self.fell = {}, {}                                  # {one of spots: when it was last touched, or None if it has been filled since}; {one of dead: when it died}
        self.things = {}                                               # {name: (value, when it was last changed, by whom)}, as things.py has them
        self.dead, self.spots, self.held = {}, {}, {}                  # dead: {which of the Hollowed: where}; spots: {which: (what it is, where if it wasn't there from the start, what is in it, locked)}; held: {which: who has it open}


    def put(self, k, v, when, by):
        """One of things. What somebody made and is gone again needn't be remembered."""
        if k[:4] == "lamp" and v in (0, 1) and self.things.get(k, (0,))[0] == 2:
            return                                                     # a broken one stays broken until it is mended
        if v is None and "." in k:
            self.things.pop(k, None)
        else:
            self.things[k] = v, when, by

    def risen(self, i):
        self.dead.pop(i, None)
        self.fell.pop(i, None)

    def told(self, w, now):
        """What the keeper has brought back. Gives back whether it makes sense."""
        what = w["is"]
        if what == "refill":
            k, spot = a_spot(w)
            self.spots[k], self.when[k] = spot, None
        elif what == "forget":
            self.spots.pop(w["k"], None)
            self.when.pop(w["k"], None)
        elif what == "rise":
            self.risen(whole(w["i"]))
        elif what == "boss":
            for kind in {self.boss, w["boss"]}:
                self.risen(BO.KINDS[kind].body)
            self.boss = w["boss"]
            self.spots.pop(BOSS, None)
            self.when.pop(BOSS, None)


class Match:
    """end: a net.Host or a net.Join. tick() gives back what there is to do about it, a list of words:
      came, left {who, name, team}; shot {by, gun, at}; hurt {by, harm, head, gun, way}: you have been; mark {to, head, way}: somebody else was hurt; died {who, by, gun}; over {why}"""
    def __init__(self, end, name="", near=False, r=None, server=False, group=(GROUP, WAIT)):
        """server: nobody plays here, it only keeps the world for the others (Scripts/server.py). group: as groups() has it."""
        self.end, self.name, self.r = end, clean(name), r or random.Random()
        self.hosting = isinstance(end, net.Host)
        self.roster, self.starts, self.near = {}, [], near             # roster: {who: (team, name)}
        self.delve, self.tidings, self.changed, self.empty = Delve(), collections.deque(maxlen=600), set(), -1.   # tidings: words for flock.py; changed: spots share.py hasn't looked at; empty: how long nobody has been down there, or -1 if nobody has yet
        self.marks = collections.deque(maxlen=2000)                    # (name, value, who) that things.py hasn't looked at
        self.herd = None                                               # the last bytes that told where all of the Hollowed are
        self.herds = collections.deque(maxlen=8)
        self.tracks, self.felt, self.idle, self.todo, self.ended = {}, {}, {}, [], False   # felt: {(who shot, whom): (cartridge, what it has done)}; idle: how long each team that has been down has been up
        self.queue, self.until, self.need, self.go, self.given = [], None, 1, False, None   # queue: who waits to go down; until: when they go at the latest; need: how many it takes; go: you are to go now; given: where that puts you, as start() has it
        if self.hosting:
            self.size, self.wait = group
            self.need = self.usual = self.size
            self.since, self.coming = {}, {}                           # {who waits: since when}; {who is on the way down: (team, where to, since when)}
            if not server:
                self.roster[0] = (0, self.name or "The host")
            self.starts = starts(self.r, near=near)
            self.delve = Delve(1, self.r.randrange(1 << 30), bounty.after(self.r))
            end.accept = lambda n, q: None if self.room() is not None else "The match is full"

    me = property(lambda self: self.end.me)
    team = property(lambda self: self.roster[self.me][0] if self.me in self.roster else None)
    ready = property(lambda self: self.end.ready and self.me in self.roster)
    now = property(lambda self: self.end.clock())

    def count(self, team):
        return sum(t == team for t, _ in self.roster.values())

    def room(self):
        """The team with the fewest in it, or None if all are full."""
        t = min(range(TEAMS), key=self.count)
        return t if self.count(t) < SIZE else None

    def friend(self, who):
        return who in self.roster and self.roster[who][0] == self.team

    def called(self, who):
        return self.roster[who][1] if who in self.roster else "Somebody"

    def start(self):
        """(where your team starts, which of its places is yours: counted through all teams when they start together), or None."""
        if self.given:
            return self.given
        if not self.ready or not self.starts:
            return None
        mates = sorted(n for n, (t, _) in self.roster.items() if t == self.team)
        return self.starts[self.team], mates.index(self.me), self.team if self.near else 0

    def others(self):
        """{who: their State for this moment} of everybody there is news of."""
        now, out = self.now, {}
        for n, t in self.tracks.items():
            s = t.now(now) if n in self.roster else None
            if s:
                out[n] = s
        return out

    def down(self, who):
        """Is somebody in the Delve, and alive?"""
        s = self.end.mine if who == self.me else self.end.states.get(who)
        old = who != self.me and not (who in self.tracks and self.tracks[who].fresh(self.now))
        return bool(s) and not old and bool(s.flags & net.DOWN) and not s.flags & net.DEAD

    # ---- what you do
    def here(self, **state):
        """Where you are now."""
        self.end.mine = net.State(who=self.me or 0, when=self.now % 4096., **state)

    def choose(self, team):
        if self.hosting:
            self.move(0, team)
        else:
            self.end.tell({"is": "team", "to": team})

    def together(self, near):
        """The host: do all teams start at one place?"""
        if self.hosting and near != self.near:
            self.near = near
            self.starts = starts(self.r, self.starts, near=near)
            self.spread()

    def line_up(self, on=True):
        """You want to go down, or not after all. go says when."""
        self.say({"is": "wait", "on": bool(on)})

    def grouped(self, on):
        """The host: do players go down in groups, or whenever they like?"""
        if self.hosting:
            self.need = max(2, self.usual if self.usual > 1 else GROUP) if on else 1
            self.line()

    waiting = property(lambda self: self.me in self.queue)
    left = property(lambda self: 0. if self.until is None else max(0., self.until - self.now))

    def shot(self, gun, at):
        self.say({"is": "shot", "gun": GUNS.index(gun), "at": [round(v, 1) for v in at]})

    def hit(self, who, gun, head, power, cart, way):
        """A bullet of yours has gone into somebody. cart: a number, the same for everything out of one cartridge."""
        self.say({"is": "hit", "to": who, "gun": GUNS.index(gun), "head": bool(head), "power": round(power, 3), "cart": cart, "way": [round(v, 2) for v in way]})

    def stab(self, who, what, way, head=False):
        """You have got somebody with something that isn't a gun. what: one of belt.PLAYER."""
        self.say({"is": "stab", "to": who, "what": what, "way": [round(v, 2) for v in way], "head": bool(head)})

    def died(self, by, gun):
        self.say({"is": "died", "by": by, "gun": gun})

    def say(self, w):
        if self.hosting:
            self.todo += self.settle(0, w)
        else:
            self.end.tell(w)

    def leave(self):
        self.ended = True
        self.end.leave()

    # ---- the Delve you share
    keeping = property(lambda self: self.ready and self.delve.keeper == self.me)

    def went_up(self, how):
        """You are about to leave the Delve. Said at once, because nothing can be said while the next map loads. how: out, dead, drowned or home."""
        if not self.ready or self.ended:
            return
        self.given = None
        mine = self.end.mine
        proof = bool(mine and mine.flags & net.PROOF)
        if mine:
            self.end.mine = mine._replace(flags=mine.flags & ~(net.DOWN | net.PROOF | net.READY), when=self.now % 4096.)
        self.say({"is": "up", "how": how, "proof": proof and how == "out"})
        if self.hosting:
            self.keep()
        self.end.hurry()

    def ask(self, k):
        """May you open something? You may once delve.held says so."""
        self.say({"is": "ask", "k": k})

    def free(self, k):
        self.say({"is": "free", "k": k})

    def leaves(self, k, kind, at, inside, locked=False):
        """What is in something now. at: where, if it wasn't there when the Delve was made."""
        at = at and [round(v, 2) for v in at]
        self.delve.spots[k] = kind, at, list(inside), bool(locked)
        self.delve.when[k] = self.now
        self.say({"is": "spot", "k": k, "kind": kind, "at": at, "in": list(inside), "locked": bool(locked)})

    def thing(self, k, v):
        """Something of what things.py has is now like this."""
        self.delve.put(k, v, self.now, self.me)
        self.say({"is": "thing", "k": k, "v": v})

    # the keeper: what has come back (refill.py)
    def back(self, **w):
        self.delve.told(w, self.now)
        self.changed |= {w["k"]} if "k" in w else {BOSS} if w["is"] == "boss" else set()
        self.say(w)

    def refill(self, k, kind, inside, locked):
        self.back(**{"is": "refill", "k": k, "kind": kind, "at": None, "in": list(inside), "locked": bool(locked)})

    def forget(self, k):
        self.back(**{"is": "forget", "k": k})

    def rise(self, i):
        self.back(**{"is": "rise", "i": i})

    def another(self, kind):
        self.back(**{"is": "boss", "boss": kind})
        if not self.hosting:
            self.todo.append({"is": "boss", "boss": kind})

    def drive(self, d, whole):
        """The keeper: where the Hollowed are, as bytes."""
        if whole:
            self.herd = d
        if self.hosting:
            self.hand_on(0, d, whole)
        else:
            self.end.cast(d)

    # ---- the host's part
    def line(self, to=None):
        """Who waits to go down, for everybody."""
        self.queue = list(self.since)
        self.until = min(self.since.values()) + self.wait if self.since else None
        self.end.tell({"is": "queue", "who": self.queue, "need": self.need, "left": round(self.left, 1)}, to=to)

    def send(self):
        """Lets those who wait go down, once there are enough of them or the first has waited long enough. Each team gets a place of its own, away from the others."""
        now = self.now
        self.coming = {n: q for n, q in self.coming.items() if n in self.roster and now - q[2] < COMING and not self.below(n)}
        gone = [n for n in self.since if n not in self.roster or self.below(n)]
        for n in gone:
            del self.since[n]
        if gone:
            self.line()
        if not self.since or len(self.since) < self.need and now < self.until:
            return []
        who = sorted(self.since)
        there = [(self.roster[n][0], tuple(self.state(n).at)) for n in self.roster if self.below(n)] + [q[:2] for q in self.coming.values()]
        at, used = {n: p for n, p, _ in arrivals.places()}, {}
        for t in sorted({self.roster[n][0] for n in who}):
            if not self.near:
                self.starts[t] = seat(self.r, t, self.starts[t], [p for q, p in there if q != t] + [at[n] for n in used.values()], any(q == t for q, _ in there), used.values())
            used[t] = self.starts[t]
            self.idle.pop(t, None)
        self.spread()
        for n in who:
            t = self.roster[n][0]
            mine = [self.starts[t], sorted(k for k, (q, _) in self.roster.items() if q == t).index(n), t if self.near else 0]
            self.coming[n] = t, at[self.starts[t]], now
            if n == self.me:
                self.given, self.go = tuple(mine), True
            else:
                self.end.tell({"is": "go", "to": mine}, to=n)
        self.since.clear()
        self.line()
        return [{"is": "down", "all": who}]

    def post(self, to, w):
        """A word for one of them, or for the host's own game."""
        if to == 0:
            self.tidings.append(w)
        elif to in self.roster:
            self.end.tell(w, to=to)

    def hand_on(self, by, d, whole):
        """Where the Hollowed are, to whoever is down there and near enough to care."""
        for n in self.roster:
            if n in (0, by) or not self.below(n):
                continue
            part = d if whole else flock.near(d, self.end.states[n].at)
            if part:
                self.end.cast(part, n)

    def below(self, n):
        """Is somebody down there, as far as anybody knows? One whose game has stopped for a while still is."""
        s = self.end.mine if n == self.me else self.end.states.get(n)
        return bool(s) and bool(s.flags & net.DOWN) and not s.flags & net.DEAD

    def keep(self):
        """Who runs the Hollowed. Whoever does goes on doing it for as long as they can."""
        d, now = self.delve, self.now
        able = [n for n in self.roster if self.below(n) and (n == 0 or n in self.tracks and now - self.tracks[n].came < LAPSE)]
        ready = [n for n in able if (self.end.mine if n == 0 else self.end.states[n]).flags & net.READY]
        new = d.keeper if d.keeper in ready else ready[0] if ready else None
        if new is None and d.keeper is not None and d.keeper in self.roster and self.below(d.keeper):
            new = d.keeper                                             # nobody better
        if new != d.keeper:
            d.keeper = new
            if new and self.herd:
                self.end.cast(self.herd, new)
            self.tell_delve()

    def tell_delve(self, to=None):
        d = self.delve
        self.end.tell({"is": "delve", "n": d.n, "seed": d.seed, "boss": d.boss, "first": d.first, "keeper": d.keeper}, to=to)

    def explain(self, to):
        """Everything that has happened to this Delve, for somebody new."""
        d = self.delve
        self.tell_delve(to)
        dead = [[i, *at, round(self.now - d.fell.get(i, self.now), 1)] for i, at in d.dead.items()]
        for k in range(0, len(dead), 20):
            self.end.tell({"is": "dead", "all": dead[k:k + 20]}, to=to)
        for k, (kind, at, inside, locked) in d.spots.items():
            self.end.tell({"is": "spot", "k": k, "kind": kind, "at": at, "in": inside, "locked": locked, "ago": None if d.when.get(k) is None else round(self.now - d.when[k], 1)}, to=to)
        for k, who in d.held.items():
            self.end.tell({"is": "held", "k": k, "by": who}, to=to)
        now, all_ = self.now, list(d.things.items())
        for k in range(0, len(all_), 5):
            self.end.tell({"is": "things", "all": [[n, things.later(n, v, now - when), by, 0. if n[:3] == "way" else round(now - when, 1)] for n, (v, when, by) in all_[k:k + 5]]}, to=to)

    def renew(self, dt):
        """When everybody has been up for a while the Hollowed wander off, so that nobody is met by those who got the last of you. Everything else stays as it is."""
        if any(self.below(n) for n in self.roster):
            self.empty = 0.
        elif self.empty >= 0.:
            self.empty += dt
            if self.empty > AFTER:
                self.empty, self.herd = -1., None
                self.end.tell({"is": "calm"})
        for k, who in list(self.delve.held.items()):
            if not self.below(who):
                self.hold(k, None)

    def hold(self, k, who):
        if who is None:
            self.delve.held.pop(k, None)
        else:
            self.delve.held[k] = who
        self.end.tell({"is": "held", "k": k, "by": who})

    def about(self, by, what, w):
        """Something about the Delve, from one of them. Gives back what there is to say about it."""
        d = self.delve
        if what in TO_KEEPER:
            if d.keeper is not None and d.keeper != by:
                self.post(d.keeper, dict(checked(w), by=by))
        elif what in FROM_KEEPER:
            if by != d.keeper:
                return []
            w = checked(w)
            if what == "struck":
                self.post(w["to"], w)
                return []
            if what == "fell":
                d.dead[w["i"]], d.fell[w["i"]] = w["at"], self.now
            self.end.tell(w, but=by)
            if by:
                self.tidings.append(w)
            return [w] if what == "fell" else []
        elif what == "ask":
            k = str(w["k"])[:24]
            if k not in d.held and self.below(by):
                self.hold(k, by)
        elif what == "free":
            k = str(w["k"])[:24]
            if d.held.get(k) == by:
                self.hold(k, None)
        elif what == "spot":
            k, spot = a_spot(w)
            if d.held.get(k, by) == by:
                d.spots[k], d.when[k] = spot, self.now
                self.end.tell(dict(w, ago=0.), but=by)
                if by:
                    self.changed.add(k)
        elif what in BACK:
            if by != d.keeper:
                return []
            if by:
                d.told(w, self.now)
                self.changed |= {w["k"]} if "k" in w else {BOSS} if w["is"] == "boss" else set()
                if what in ("rise", "boss"):
                    self.tidings.append(w)
            self.end.tell(w, but=by)
            return [w] if what == "boss" else []
        elif what in ("thing", "fling"):
            k, v = a_thing(w)
            if k not in d.things and len(d.things) >= MANY:
                return []
            w = dict(w, by=by)
            self.end.tell(w, but=by)
            if what == "thing":
                d.put(k, v, self.now, by)
            if by:
                self.marks.append((k, v, by))
        elif what == "up":
            s = self.end.states.get(by)
            if s and by:
                self.end.states[by] = s._replace(flags=s.flags & ~(net.DOWN | net.PROOF | net.READY))
                self.tracks.pop(by, None)
            self.keep()
            if w.get("proof") is True:
                new = {"is": "paid", "who": by}
                self.end.tell(new)
                return [new]
        return []

    def spread(self):
        self.end.tell({"is": "roster", "who": [[n, t, name] for n, (t, name) in self.roster.items()], "starts": self.starts, "near": self.near})

    def move(self, who, team):
        """Changes teams, but not half way through a trip."""
        if team in range(TEAMS) and self.roster[who][0] != team and self.count(team) < SIZE and not self.down(who):
            self.roster[who] = (team, self.roster[who][1])
            self.spread()

    def settle(self, by, w):
        """What one of them says, as the host sees it. Gives back what the host itself has to do about it, and tells the others."""
        what = w["is"]
        if what == "gone":
            s = self.end.last.pop(by, None)
            if s and s.flags & net.PROOF and s.flags & net.DOWN:       # what the whole match is about doesn't go with them
                k, spot = "gone%d.%d" % (by, self.r.randrange(10 ** 6)), ("body", list(s.at), [bounty.proof(self.delve.boss)], False)
                self.delve.spots[k], self.delve.when[k] = spot, self.now
                self.changed.add(k)
                self.end.tell({"is": "spot", "k": k, "kind": spot[0], "at": spot[1], "in": spot[2], "locked": False, "ago": 0.})
            had = self.roster.pop(by, None)
            self.tracks.pop(by, None)
            self.spread()
            if self.since.pop(by, None) is not None:
                self.line()
            return [{"is": "left", "who": by, "team": had[0], "name": had[1]}] if had else []
        if what == "came":
            team = self.room()
            hello = w.get("hello") or {}
            self.roster[by] = (0 if team is None else team, clean(hello.get("name")) or "Player %d" % (by + 1))
            self.spread()
            self.explain(by)
            self.line(by)
            return [{"is": "came", "who": by, "team": self.roster[by][0], "name": self.roster[by][1]}]
        if by not in self.roster:
            return []
        if what == "team":
            self.move(by, whole(w["to"]))
        elif what == "wait":
            if w["on"] is not True:
                self.since.pop(by, None)
            elif not self.below(by):
                self.since.setdefault(by, self.now)
            self.line()
        elif what == "shot":
            new = {"is": "shot", "by": by, "gun": whole(w["gun"]), "at": place(w["at"])}
            GUNS[new["gun"]]
            self.end.tell(new, but=by)
            return [new] if by else []
        elif what == "hit":
            to, gun, cart = whole(w["to"]), GUNS[whole(w["gun"])], whole(w["cart"])
            if not self.may(by, to):
                return []
            had = self.felt.get((by, to), (None, 0.))
            had = had[1] if had[0] == cart else 0.
            much = harm(gun, w["head"] is True, number(w["power"]), had)
            self.felt[by, to] = cart, had + much
            if much <= 0.:
                return []
            new = {"is": "hurt", "to": to, "by": by, "harm": round(much, 2), "head": w["head"] is True, "gun": gun, "way": place(w["way"])}
            self.end.tell(new, but=by)                                 # (whoever fired has seen for themselves)
            return [self.felt_by(new)] if by else []
        elif what == "stab":
            to, arm = whole(w["to"]), w["what"]
            if not self.may(by, to) or arm != "Hurl" and math.dist(self.state(by).at, self.state(to).at) > B.ARM:
                return []
            head = arm == "Hurl" and w["head"] is True
            new = {"is": "hurt", "to": to, "by": by, "harm": HEALTH * 1.01 if head else B.PLAYER[arm], "head": head, "gun": arm, "way": place(w["way"])}
            self.end.tell(new, but=by)
            return [self.felt_by(new)] if by else []
        elif what == "died":
            killer = w["by"] if w["by"] in self.roster and w["by"] != by else None
            new = {"is": "died", "who": by, "by": killer, "gun": str(w["gun"])[:20]}
            self.end.tell(new)
            return [new]
        else:
            return self.about(by, what, w)
        return []

    def state(self, n):
        return self.end.mine if n == self.me else self.end.states[n]

    def may(self, by, to):
        """Can one of them hurt the other? Not if they are of one team, and nobody who is already on the way out."""
        return to in self.roster and to != by and self.roster[to][0] != self.roster[by][0] and self.down(to) and self.down(by) and not self.state(to).flags & net.SAFE

    def felt_by(self, w):
        return w if w["to"] == self.me else {"is": "mark", "to": w["to"], "head": w["head"], "way": w["way"]}

    def reseat(self, dt):
        """A team that is all back up starts somewhere else next time."""
        below = {self.roster[n][0] for n in self.roster if self.down(n)}
        if self.near:
            below = set(range(TEAMS)) if below else set()
        for t in range(TEAMS):
            if t in below:
                self.idle[t] = 0.
            elif t in self.idle:
                self.idle[t] += dt
        again = [t for t, up in self.idle.items() if up > AFTER]
        if again:
            keep = {t: n for t, n in enumerate(self.starts) if t not in again}
            self.starts = starts(self.r, self.starts, keep, self.near)
            self.idle = {t: up for t, up in self.idle.items() if t not in again}
            self.spread()

    # ---- every frame
    def tick(self, dt):
        if self.ended:
            return []
        self.end.tick()
        out, self.todo = self.todo, []
        got, self.end.got = self.end.got, []
        for by, w in got:
            try:
                out += self.settle(by, w) if self.hosting else self.told(w)
            except (KeyError, ValueError, TypeError, IndexError, AttributeError, OverflowError):
                continue                                               # nonsense, or a version we don't know
        now = self.now
        for by, d in self.end.herds:
            whole = flock.whole(d)
            if whole is None or self.hosting and by != self.delve.keeper or flock.which(d) != self.delve.n & 255:
                continue
            if whole:
                self.herd = d
            self.herds.append(d)
            if self.hosting:
                self.hand_on(by, d, whole)
        self.end.herds = []
        for n, s in self.end.states.items():
            if n != self.me:
                self.tracks.setdefault(n, Track()).hear(s, now)
        if self.hosting:
            self.reseat(dt)
            self.keep()
            self.renew(dt)
            out += self.send()
        elif self.end.wrong:
            self.ended = True
            out.append({"is": "over", "why": self.end.wrong})
        return out

    def told(self, w):
        """What the host says, to somebody who joined."""
        what = w["is"]
        if what == "roster":
            was, new = self.roster, {whole(n): (whole(t), clean(name)) for n, t, name in w["who"]}
            self.roster, self.starts, self.near = new, [str(s) for s in w["starts"]], w["near"] is True
            for n in [n for n in self.tracks if n not in new]:
                del self.tracks[n]
                self.end.states.pop(n, None)
            return [{"is": k, "who": n, "team": q[n][0], "name": q[n][1]} for k, q, p in (("came", new, was), ("left", was, new)) for n in q if n not in p and n != self.me and was]
        if what == "queue":
            self.queue, self.need, self.until = [whole(n) for n in w["who"]], whole(w["need"]), self.now + number(w["left"]) if w["who"] else None
            return []
        if what == "go":
            name, mine, team = w["to"]
            self.given, self.go = (str(name), whole(mine), whole(team)), True
            return []
        if what == "shot":
            GUNS[whole(w["gun"])], place(w["at"])
            return [w] if w["by"] != self.me else []
        if what == "hurt":
            number(w["harm"]), place(w["way"]), w["gun"] in B.PLAYER or G.GUNS[w["gun"]]
            return [self.felt_by(w)]
        d = self.delve
        if what == "delve":
            n, seed, boss = whole(w["n"]), whole(w["seed"]), w["boss"]
            if n != d.n:
                self.delve, self.herd = Delve(n, seed, boss if boss in bounty.KINDS else bounty.KINDS[0]), None
                self.changed.clear()
                self.marks.clear()
            self.delve.keeper = w["keeper"]
            if w["first"] in bounty.KINDS:
                self.delve.first = w["first"]
        elif what == "dead":
            for i, x, y, z, ago in w["all"]:
                d.dead[whole(i)], d.fell[i] = place((x, y, z)), self.now - number(ago)
        elif what == "spot":
            k, spot = a_spot(w)
            d.spots[k], d.when[k] = spot, None if w["ago"] is None else self.now - number(w["ago"])
            self.changed.add(k)
        elif what == "calm":
            self.herd = None
        elif what in BACK:
            d.told(w, self.now)
            self.changed |= {w["k"]} if "k" in w else {BOSS} if w["is"] == "boss" else set()
            if what in ("rise", "boss"):
                self.tidings.append(w)
            return [w] if what == "boss" else []
        elif what in ("thing", "fling"):
            k, v = a_thing(w)
            if what == "thing":
                d.put(k, v, self.now, whole(w["by"]))
            self.marks.append((k, v, whole(w["by"])))
        elif what == "things":
            for k, v, by, ago in w["all"]:
                d.things[k] = things.checked(k, v), self.now - number(ago), whole(by)
        elif what == "held":
            if w["by"] is None:
                d.held.pop(w["k"], None)
            else:
                d.held[w["k"]] = whole(w["by"])
        elif what in TO_KEEPER + FROM_KEEPER:
            w = checked(w)
            self.tidings.append(w)
            if what == "fell":
                d.dead[w["i"]], d.fell[w["i"]] = w["at"], self.now
                return [w]
        return [w] if what in ("died", "paid") else []


def clean(name):
    """A name as it may be shown: plain letters, and not too many."""
    return "".join(c for c in str(name or "") if c.isascii() and c.isprintable())[:20].strip()


def checked(w):
    """A word about the Hollowed, if it makes sense."""
    what, out = w["is"], dict(w)
    for k in ("i", "to"):
        if k in w:
            whole(w[k])
    for k in ("carry", "much", "s", "harm", "reach"):
        if k in w:
            out[k] = number(w[k])
    for k in ("at", "way"):
        if w.get(k) is not None:
            out[k] = place(w[k])
    need = {"noise": ("at", "carry"), "bite": ("i", "much"), "daze": ("i", "how", "s"), "summon": ("at", "reach"), "struck": ("to", "i", "what", "harm"), "fell": ("i", "at", "by"), "heard": ("all",)}[what]
    if any(k not in w for k in need):
        raise ValueError(w)
    if what == "heard":
        out["all"] = [[str(q[0]), whole(q[1]), place(q[2]), q[3] if q[3] is None else whole(q[3])] for q in w["all"]]
    return out


def a_thing(w):
    if w["is"] == "fling":
        if w["what"] not in ("Stick", "Spear"):
            raise ValueError(w)
        return "fling", [w["what"], place(w["at"]), place(w["way"])]
    return w["k"], things.checked(w["k"], w["v"])


def a_spot(w):
    return str(w["k"])[:24], (str(w["kind"])[:30], w["at"] and place(w["at"]), [whole(i) for i in w["in"]], w["locked"] is True)


def whole(v):
    if type(v) is not int or v < 0:
        raise ValueError(v)
    return v


def number(v):
    if type(v) not in (int, float) or not math.isfinite(v):
        raise ValueError(v)
    return float(v)


def place(v):
    x, y, z = v
    return [number(x), number(y), number(z)]
