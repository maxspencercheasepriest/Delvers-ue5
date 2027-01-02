"""What is left in everything that can be searched, when several of you are down there (versus.Delve). One of you at a time can have a thing open, so nothing is taken twice.
Every game makes the same Delve from the same seed, so a place to search is known by its number; what somebody put down, or had on them when they died, is known by whose it is.
No Unreal. loop.py asks before it opens something and says what it left there."""
import random

import loot


class Share:
    def __init__(self, loop, match):
        self.loop, self.match, self.n, self.many = loop, match, match.delve.n, random.randrange(10 ** 6)   # many: where the numbers of your own begin. Not from nothing each time you come down, or they would be taken for what you left last time
        self.freed = set()                                             # given back, but the host hasn't said so yet
        self.said = {}                                                 # {which: what the others were last told is in it}

    on = property(lambda self: not self.match.ended and self.match.delve.n == self.n)

    def number(self, spots):
        self.numbered = True
        for n, s in enumerate(spots):
            s.key, s.shut = "s%d" % n, s.locked                       # shut: is it one of those that are locked?
        self.match.changed = set(self.match.delve.spots)               # whatever has happened before you came

    def tick(self):
        """What the others have done to things."""
        if not self.on or not self.numbered:                           # (while your map is still being read there is nothing to change yet; number() catches up)
            return
        held = {k for k, who in self.match.delve.held.items() if who == self.match.me}
        h = self.loop.haul
        for k in held - self.freed - {self.asked} - ({getattr(h.box, "key", None), getattr(h.ground, "key", None)} if h else set()):
            self.match.free(k)                                         # you had let go of it before the host said yes
            self.freed.add(k)
        self.freed &= held
        if not self.match.changed:
            return
        spots = {s.key: s for s in self.loop.spots if getattr(s, "key", None)}
        for k in self.match.changed:
            if k not in self.match.delve.spots:                        # somebody's body, long after
                if k in spots and k[0] != "s":
                    self.loop.spots.remove(spots[k])
                continue
            kind, at, inside, locked = self.match.delve.spots[k]
            s = spots.get(k)
            if s is None:
                if not at:
                    continue                                           # the big one's body before you have been told that it is dead, or something this map hasn't got
                s = loot.Spot(kind, tuple(at), loot.place(*at), 1.8, 4., [])
                s.key = k
                self.loop.spots.append(s)
            s.inside[:] = inside
            s.locked, s.done = locked, not inside
            if self.match.delve.when.get(k, 0.) is None:               # filled again (refill.py), so nobody knows what is in it
                s.seen = False
            self.said[k] = list(inside), locked
        self.match.changed.clear()

    def busy(self, s):
        """Has somebody else got it open?"""
        k = getattr(s, "key", None)
        return bool(k) and self.on and self.match.delve.held.get(k, self.match.me) != self.match.me

    def mine(self, s):
        """May you open it? Asks, if nobody has."""
        k = getattr(s, "key", None)
        if not k or not self.on:
            return True
        who = self.match.delve.held.get(k)
        if who is None and self.asked != k:
            self.asked = k
            self.match.ask(k)
        return who == self.match.me and k not in self.freed

    asked, numbered = None, False

    def free(self, s=None):
        """You have done with it, or with everything."""
        self.asked = None
        if self.on:
            for k in [k for k, who in self.match.delve.held.items() if who == self.match.me and (s is None or k == getattr(s, "key", None))]:
                self.match.free(k)
                self.freed.add(k)

    def new(self, s, key=None):
        """Something to search that wasn't there before."""
        self.many += 1
        s.key = key or "p%d.%d.%d" % (self.match.me or 0, self.n, self.many)
        self.tell(s)

    def tell(self, s):
        """What is in it now, if that isn't what the others know."""
        k = getattr(s, "key", None)
        now = list(s.inside), bool(s.locked)
        if k and self.on and self.said.get(k) != now:
            self.said[k] = now
            self.match.leaves(k, s.kind, None if k[0] == "s" else s.at, *now)
