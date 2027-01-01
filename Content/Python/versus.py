"""Playing with others: up to four teams of up to four, each trying to get out of the same Delve alive. Plain numbers, no Unreal, checked by Scripts/test_net.py.
net.py carries what is said; mates.py draws the others and lets you shoot them.

Every computer runs its own Delve. What the host settles for everybody: who is in which team, where each team starts, and what a shot does. Your own health is
kept by your own game, which is told when somebody has hurt you and says so when it has killed you.
Not shared yet: the Hollowed, what there is to find, and doors, glass and lamps. Each of you has your own."""
import collections
import math
import random

import arrivals
import guns as G
import net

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


class Match:
    """end: a net.Host or a net.Join. tick() gives back what there is to do about it, a list of words:
      came, left {who, name, team}; shot {by, gun, at}; hurt {by, harm, head, gun, way}: you have been; mark {to, head, way}: somebody else was hurt; died {who, by, gun}; over {why}"""
    def __init__(self, end, name="", near=False, r=None):
        self.end, self.name, self.r = end, clean(name), r or random.Random()
        self.hosting = isinstance(end, net.Host)
        self.roster, self.starts, self.near = {}, [], near             # roster: {who: (team, name)}
        self.tracks, self.felt, self.idle, self.todo, self.ended = {}, {}, {}, [], False   # felt: {(who shot, whom): (cartridge, what it has done)}; idle: how long each team that has been down has been up
        if self.hosting:
            self.roster[0] = (0, self.name or "The host")
            self.starts = starts(self.r, near=near)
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

    def shot(self, gun, at):
        self.say({"is": "shot", "gun": GUNS.index(gun), "at": [round(v, 1) for v in at]})

    def hit(self, who, gun, head, power, cart, way):
        """A bullet of yours has gone into somebody. cart: a number, the same for everything out of one cartridge."""
        self.say({"is": "hit", "to": who, "gun": GUNS.index(gun), "head": bool(head), "power": round(power, 3), "cart": cart, "way": [round(v, 2) for v in way]})

    def died(self, by, gun):
        self.say({"is": "died", "by": by, "gun": gun})

    def say(self, w):
        if self.hosting:
            self.todo += self.settle(0, w)
        else:
            self.end.tell(w)

    def leave(self):
        self.end.leave()

    # ---- the host's part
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
            had = self.roster.pop(by, None)
            self.tracks.pop(by, None)
            self.spread()
            return [{"is": "left", "who": by, "team": had[0], "name": had[1]}] if had else []
        if what == "came":
            team = self.room()
            hello = w.get("hello") or {}
            self.roster[by] = (0 if team is None else team, clean(hello.get("name")) or "Player %d" % (by + 1))
            self.spread()
            return [{"is": "came", "who": by, "team": self.roster[by][0], "name": self.roster[by][1]}]
        if by not in self.roster:
            return []
        if what == "team":
            self.move(by, whole(w["to"]))
        elif what == "shot":
            new = {"is": "shot", "by": by, "gun": whole(w["gun"]), "at": place(w["at"])}
            GUNS[new["gun"]]
            self.end.tell(new, but=by)
            return [new] if by else []
        elif what == "hit":
            to, gun, cart = whole(w["to"]), GUNS[whole(w["gun"])], whole(w["cart"])
            if to not in self.roster or to == by or self.roster[to][0] == self.roster[by][0] or not self.down(to) or not self.down(by):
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
        elif what == "died":
            killer = w["by"] if w["by"] in self.roster and w["by"] != by else None
            new = {"is": "died", "who": by, "by": killer, "gun": str(w["gun"])[:20]}
            self.end.tell(new)
            return [new]
        return []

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
        for n, s in self.end.states.items():
            if n != self.me:
                self.tracks.setdefault(n, Track()).hear(s, now)
        if self.hosting:
            self.reseat(dt)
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
        if what == "shot":
            GUNS[whole(w["gun"])], place(w["at"])
            return [w] if w["by"] != self.me else []
        if what == "hurt":
            number(w["harm"]), place(w["way"]), G.GUNS[w["gun"]]
            return [self.felt_by(w)]
        return [w] if what == "died" else []


def clean(name):
    """A name as it may be shown: plain letters, and not too many."""
    return "".join(c for c in str(name or "") if c.isascii() and c.isprintable())[:20].strip()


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
