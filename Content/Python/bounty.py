"""The price on the big ones (boss.py). The Company pays for one of them each trip: kill it, take the proof off its body, and get out alive with it.
The proof is heavy, and the Hollowed can smell what it came off: while it is in your pack, those round about keep coming to where you are. Put it down and they stop.
Die, and it stays down there with everything else. Plain numbers and words, no Unreal; metres and seconds."""
import belt                                                            # (first, so its things keep their numbers)
import loot

#        which         what proves it         shillings  where, as the poster puts it
ALL = {"Verger":     ("Verger's chain",       300, "in the Minster"),
       "Lighterman": ("Lighterman's hook",    350, "under the Docks"),
       "Turnkey":    ("Turnkey's manacles",   400, "in the Gaol"),
       "Surgeon":    ("Surgeon's bonesaw",    375, "in the Infirmary")}
KINDS = list(ALL)
ROOM, RATTLE, THANKS = 3., 2., 10                                      # room in the pack (the smallest holds 12); how much it clinks, as in loot.LOOT; reputation for bringing one up
EVERY, REACH = (20., 30.), 80.                                         # how often they catch the smell of it, and from how far off
CARRIED = 150.                                                         # the same for somebody of another team who has one on them
SEEN = 45.                                                             # how near the compass marks one that is lying about

FIRST = belt.FIRST + len(belt.THINGS)                                  # in the pack they are numbered on from the belt things
loot.also([(name, pays, ROOM, RATTLE, 0) for name, pays, _ in ALL.values()])

proof = lambda kind: FIRST + KINDS.index(kind)                         # the number of the thing that proves it
price = lambda kind: ALL[kind][1]
after = lambda r: r.choice(KINDS)                                      # which of them it will be next trip: any of the four
proofs = lambda items: [i for i in items if FIRST <= i < FIRST + len(KINDS)]


class Scent:
    """What carrying one does. tick() says when they have caught it again."""
    def __init__(self, r):
        self.r, self.left = r, 6.                                      # the first time comes soon, so that you learn what it means

    def tick(self, dt, items):
        if not proofs(items):
            self.left = min(self.left, 6.)
            return False
        self.left -= dt
        if self.left > 0.:
            return False
        self.left = self.r.uniform(*EVERY)
        return True
