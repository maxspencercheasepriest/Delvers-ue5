"""The Delve that goes on (versus.Delve): it is never begun again while somebody hosts it, so what has been taken, broken and killed comes back bit by bit, where nobody is there to see it.
Whoever runs the Hollowed (versus.Match.keeping) does this too, because their game has the whole map, and tells the others through the host. Everybody knows how long ago each thing was
changed, so anybody can take over, and whoever comes down first after a quiet hour finds it filled again. No Unreal."""
import math
import os
import random

import belt as B
import boss as BO
import bounty
import finds as F
import guns as G
import loose
import loot as L
import net
import versus

MINUTE = 60. / max(1., float(os.environ.get("DELVERS_QUICK") or 1.))   # (DELVERS_QUICK=20: twenty times as fast, to try it out)
CRATES, FINDS, LAMPS, GLASS, GRATE, HOLLOWED, BOSS = (k * MINUTE for k in (10., 15., 8., 15., 10., 8., 15.))   # how long after it was last touched each comes back
LEFT = 15. * MINUTE                                                    # how long what somebody left or put down lies there, the bodies of Delvers and of the big one too
AWAY = 60.                                                             # m from everybody that it has to be
EARLY = 12.                                                            # seconds after the first of you comes down in which it may also be close by: you have seen nothing yet
MANY = 6                                                               # things looked after in one go
OFTEN = .25                                                            # seconds between
OPEN = ~(L.TUNNELS | L.STATION | L.EXCHANGE | L.ALL_ROUND)             # where the noticeboard says to look


def inside(s, places, r):
    """What is in one of them now, as at the start of a trip (loot.fill, belt.scatter and loose.py): things that were asked for and keys are never missing for long."""
    row = next((q for q in loose.SEARCHED if q[2] == s.kind), None)
    if row:
        return [r.choice(row[8]) for _ in range(r.randint(*row[7]))]
    if getattr(s, "shut", False):
        good = [i for i in range(len(L.LOOT)) if L.WORTH[i] >= 40 and L.WHERE[i] & s.where] or [L.NAMES.index("Pocket watch")]
        return [r.choice(good) for _ in range(2)]
    most = getattr(s, "most", 2)
    out = [L.ALWAYS[s.kind]] * most if s.kind in L.ALWAYS else [L.pick(s.where, r, s.kind) for _ in range(most) if r.random() < L.CHANCE.get(s.where, .55)]
    able = B.IN_CRATES if s.kind == "crate" else [B.FIRST + i for i, t in enumerate(B.THINGS) if t[5] & s.where]
    if able and r.random() < (B.CRATE if s.kind == "crate" else .10):
        out.append(r.choice(able))
    for item, many, _, _ in L.REQUESTS:
        if s.where & L.WHERE[item] & OPEN and sum(o.inside.count(item) for o in places) < many + 1:
            out.append(item)
    if sum(o.inside.count(B.FIRST + B.KEY) for o in places if not o.locked) < 2:
        out.append(B.FIRST + B.KEY)
    return out


class Refill:
    def __init__(self, loop, match):
        self.loop, self.match, self.wait, self.r = loop, match, 0., random.Random()

    def people(self):
        return [tuple(self.loop.feet())] + [tuple(p) for p in self.loop.others()]

    def proof(self):
        """Is what the last big one's price is paid for still down here?"""
        m, kinds = self.match, bounty.proofs
        return bool(kinds(self.loop.trip.pack.items)) or any(s.flags & net.PROOF for s in m.others().values()) or any(kinds(s.inside) for s in self.loop.spots)

    def tick(self, dt):
        l, m = self.loop, self.match
        self.wait -= dt
        if self.wait > 0. or not m.keeping or not l.things.on or l.reading or not l.hunt or l.hunt.bare:
            return
        self.wait, d, now, self.near = OFTEN, m.delve, m.now, self.people()
        near = 0. if l.clock < EARLY and len(self.near) == 1 else AWAY
        far = lambda at: all(math.dist(at, p) >= near for p in self.near)
        if self.spots(d, now, far, MANY) + self.things(d, now, far, MANY) >= MANY:
            return
        self.hollowed(d, now)
        self.boss(d, now)

    # ---- things to search
    def spots(self, d, now, far, most):
        l, n, have = self.loop, 0, {getattr(s, "key", None): s for s in self.loop.spots}
        big = {versus.BOSS: d.fell.get(BO.KINDS[d.boss].body)} if versus.BOSS in have else {}   # its body counts from when it died, if nobody has looked at it
        for k, when in list({**big, **d.when}.items()):
            if n >= most:
                break
            if when is None or k in d.held or now - when < (CRATES if k[0] == "s" else LEFT):
                continue
            s = have.get(k)
            if s is None:
                if k[0] == "s":
                    d.when[k] = None                                   # not on this map
                else:
                    self.match.forget(k)
                continue
            if not far(s.at) or l.haul and s in (l.haul.box, l.haul.ground):
                continue
            n += 1
            if k[0] == "s":
                self.match.refill(k, s.kind, inside(s, l.spots, self.r), getattr(s, "shut", False))
                l.share.tick()
            elif k == versus.BOSS:                                     # (it is remembered as empty, or whoever comes next would find it full)
                if s.inside:
                    s.inside[:], s.done = [], True
                    self.match.leaves(k, s.kind, s.at, [])
            else:
                self.match.forget(k)
        return n

    # ---- what things.py has
    def things(self, d, now, far, most):
        l, n, t = self.loop, 0, self.loop.things
        for k, (v, when, by) in list(d.things.items()):
            if n >= most:
                break
            old, kind = now - when, k.rstrip("0123456789.")
            if kind == "lamp":
                i = int(k[4:])
                if v not in (0, 2) or old < LAMPS or i >= len(l.hunt.map.lamps) or not far(l.hunt.map.lamps[i][0]):
                    continue
                t.both(k, 3)
            elif kind in ("glass", "bang"):
                if old < GLASS or not far(v[0]):
                    continue
                t.both(k, None)
            elif kind == "grate":
                w = next((w for w in l.ways if w.name == "tunnel"), None)
                if not v or old < GRATE or not w or not far(w.at):
                    continue
                t.both(k, False)
            elif kind == "trap":
                if old < LEFT or not far(v[0]) or not v[2] and self.match.down(v[3]):
                    continue
                t.both(k, None)
            elif k[:4] == "find" and "." in k:                         # somebody put it down and nobody wanted it
                if old < LEFT or not far(v[1]):
                    continue
                t.both(k, None)
            elif k[:4] == "find" and v is None:
                if old < FINDS or k not in t.places or not far(t.places[k][1]):
                    continue
                t.both(k, self.weapon(*t.places[k]))
            else:
                continue
            n += 1
        return n

    def weapon(self, what, at, yaw):
        """Another one where one of them lay at the start, if it has room there."""
        if what in G.GUNS:
            new = F.some(self.r, {n: k for n, k in F.GUNS.items() if all(f.what != n for f in self.loop.finds.all)} or F.GUNS)
            spot = self.loop.finds.flat(at, F.HALF[new], self.r, up=.5) if F.HALF[new] > F.HALF[what] else (at, yaw)
            what, (at, yaw) = (new, spot) if spot else (what, (at, yaw))
        q = F.fresh(what) if what in G.GUNS else None
        return [what, [round(c, 3) for c in at], round(yaw, 1), q and [int(q[n]) for n in ("loaded", "spare", "turned")]]

    # ---- the Hollowed
    def hollowed(self, d, now):
        """One at a time, somewhere else from where it died."""
        l, big = self.loop, [b.body for b in BO.ALL]
        i = next((i for i, when in d.fell.items() if i in d.dead and i not in big and i in l.bodies and now - when > HOLLOWED * (1. + .05 * (i % 10))), None)
        if i is None:
            return
        at = self.somewhere(l.hunt.map)
        if at:
            self.match.rise(i)
            l.hunt.risen(i)
            l.hunt.release({i: at})

    def somewhere(self, m):
        parts = {"old": [n for k, some in (getattr(m, "parts", None) or {}).items() if k not in self.loop.not_old for n in some], **(getattr(m, "parts", None) or {})}
        can = {k: n for k, n in self.loop.usual.items() if parts.get(k)}
        for _ in range(20 if can else 0):
            at = m.at[self.r.choice(parts[self.r.choices(list(can), list(can.values()))[0]])]
            if all(math.dist(at, p) > AWAY for p in self.near):
                return at
        return None

    def boss(self, d, now):
        """Another of the big ones, once nobody is fighting over the last."""
        l = self.loop
        old = BO.KINDS[d.boss]
        if old.body not in d.dead or now - d.fell.get(old.body, now) < BOSS or self.proof():
            return
        able = [b for b in BO.ALL if b.body in l.bodies and all(math.dist(b.lair, p) > AWAY for p in self.near)]
        r = self.r
        for new in sorted(able, key=lambda b: (b is old, r.random())):  # not the same again, if it can be helped
            b = BO.wake_up(l.hunt, new)
            if not b:
                continue
            l.hunt.all.remove(b)                                       # (the others have to hear of it first)
            self.match.another(new.kind)
            l.hunt.risen(old.body)
            l.hunt.risen(new.body)
            l.hunt.all.append(b)
            l.another(new)
            l.born(b)
            key = {id(s): s for s in l.spots}
            was = {k: list(s.inside) for k, s in key.items()}
            BO.hoard([s for s in l.spots if getattr(s, "key", "x")[0] == "s" and s.key not in d.held], r, new)
            for k, s in key.items():
                if s.inside != was[k]:
                    self.match.refill(s.key, s.kind, s.inside, False)
            return
