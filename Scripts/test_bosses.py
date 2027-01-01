"""Fights the big ones on the real map, without Unreal: python3 Scripts/test_bosses.py"""
import collections, math, os, random, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "Content", "Python"))
import boss as BO, guns as G, hollowed as H, loot as L, sound_map as SM, water
bad = count = 0


def ok(what, good, more=""):
    global bad, count
    count += 1
    bad += not good
    print(("ok    " if good else "FAIL  ") + what + ("   " + more if more and not good else ""))


m = SM.SoundMap()
for _ in m.load(os.path.join(ROOT, "Content", "Data", "underground_sound.tsv")):
    pass


class World:
    """Clear lines everywhere, and floors where the map has them."""
    def sees(self, a, b):
        return True

    def floor(self, x, y, z):
        n = m.nearest((x, y, z), 1.5)
        return m.at[n][2] if n is not None else None


def fight(which, at, seconds, seed=1, hurt=None, swims=False, still=True, asleep=False):
    """You at a place; hurt(boss, seconds) gives what your bullets do. Returns (the boss, everything that happened with when, where it went)."""
    h = H.Hunt(m, World(), seed)
    b = BO.wake_up(h, which)
    p = H.Prey()
    p.at, p.light, p.lantern, said, trail = at, .6, True, [], []
    p.swims = p.gone = swims
    if not asleep:
        b.mind.interest = 9.
    for k in range(int(seconds * 30)):
        t = k / 30.
        if not still:
            p.at = still_(b, p.at)
        if hurt:
            much = hurt(b, t)
            if much and h.hurt(b, much):
                said.append(("dead", b.at, t))
                break
        if k % 18 == 0 and not asleep and not swims:
            h.noise(p.at, SM.step_carry(SM.WALK, m.under[m.nearest(p.at)]))
        said += [(what, where, t) for what, where, _ in h.tick(1 / 30., p, 1.)]
        trail.append((b.act, b.at, b.mind.mood))
    return b, said, trail


still_ = lambda b, at: at
what = lambda said: collections.Counter(q[0] for q in said)

# ---- which of them
r = random.Random(2)
every = collections.Counter(BO.choose(r, range(L.BODIES + 3)).kind for _ in range(3000))
ok("each of the four comes about as often", len(every) == 4 and min(every.values()) > 660, str(every))
ok("if a body is missing it is one of the others", {BO.choose(r, [6, 3]).kind for _ in range(20)} == {"Verger"} and BO.choose(r, [1, 2]) is None)
spots = L.spots(os.path.join(ROOT, "Art", "lantern_row.tsv"), m)
for b in BO.ALL:
    L.fill(spots, [False] * 4, r)
    BO.hoard(spots, r, b)
    s = min((s for s in spots if s.kind == b.hoard[0]), key=lambda s: math.dist(s.at, b.lair))
    left = BO.remains(b.lair, r, b)
    ok(b.name + " keeps the best things", sum(L.WORTH[i] for i in s.inside) >= 220 and not s.locked and sum(L.WORTH[i] for i in left.inside if i < len(L.WORTH)) >= 85, str((s.at, [L.NAMES[i] for i in s.inside])))
    ok("in its own part of the city", s.where & sum(b.parts) or L.place(*s.at) in b.parts, str(s.at))
    print("      %s: %s at %s" % (b.name, s.kind, tuple(round(c, 1) for c in s.at)))

# ---- the Lighterman
LI = BO.Lighterman
b = BO.wake_up(H.Hunt(m, World(), 1), LI)
ok("it can get out all round the basin", len(b.shore) > 25, str(len(b.shore)))
ok("and hears from the edge", m.nearest(b.ear()) is not None)
quay = min((m.at[n] for n in m.main if L.place(*m.at[n]) in LI.parts and abs(m.at[n][2] + 8) < .2), key=lambda p: abs(math.dist(p[:2], b.swim(p, 0.)[:2]) - 4.5) + .01 * math.dist(p, (400., 370., -8.)))
b, said, trail = fight(LI, quay, 20., asleep=True)
ok("asleep, it stays on the bottom", True if b.awake else trail[-1][1][2] < -11., str(trail[-1]))
b, said, trail = fight(LI, quay, 90.)
n = what(said)
ok("it swims to you, stands up, and leaps", n["swim"] > 3 and n["surface"] and n["ram"], str(n))
ok("it is after you within a quarter of a minute", next((t for w, _, t in said if w == "surface"), 99) < 15.)
ok("then goes back in, and does it again", n["splash"] and n["surface"] >= 2, str(n))
wet = [q[1] for q in trail if q[0] == "under"]
ok("under the water it can't be seen", all(p[2] < b.top - 1. for p in wet))
u = [b.local(p) for p in wet]
ok("and never swims into the quay", all(b.basin["x"][0] < a * 100 < b.basin["x"][1] and b.basin["y"][0] < c * 100 < b.basin["y"][1] for a, c in u))
dry = [q[1] for q in trail if q[0] in (None, "dazed")]
ok("on land it stands on the ground", dry and all(abs(p[2] - m.at[m.nearest(p)][2]) < .3 for p in dry))
ok("it never jumps from one place to another", all(math.dist(p[1], q[1]) < .8 for p, q in zip(trail, trail[1:])), str(max(math.dist(p[1], q[1]) for p, q in zip(trail, trail[1:]))))
a = LI((0, 0, 0), 1)
ok("a bullet can't reach it under there", a.met((0, -5, 1), (0, 5, 1)) is None)
def dodge(b, at):
    if b.act == "leap" and b.left > b.whole * .9:
        dodge.to = min((m.at[n] for n in m.main if 3.5 < math.dist(m.at[n], at) < 6. and abs(m.at[n][2] - at[2]) < .2), key=lambda p: -math.dist(p, b.start))
    return getattr(dodge, "to", at) if b.act == "leap" and b.left < b.whole * .4 else at
still_ = dodge
b, said, trail = fight(LI, quay, 40., still=False)
ok("step aside and it misses, and is winded", "dazed" in {q[0] for q in trail}, str(what(said)))
still_ = lambda b, at: at
b, said, trail = fight(LI, b.world(0, -5, -10.6), 20., swims=True)
ok("swim there and it has you", what(said)["strike"] >= 3, str(what(said)))
far_ = max((m.at[n] for n in m.main if L.place(*m.at[n]) in LI.parts), key=lambda p: math.dist(p[:2], b.swim(p, 0.)[:2]))
b, said, trail = fight(LI, far_, 40.)
ok("far from the water you are safe from it", not what(said)["ram"] and not what(said)["strike"], str(what(said)))
b, said, trail = fight(LI, quay, 200., hurt=lambda b, t: 95. if b.act not in ("under", None) and int(t * 30) % 60 == 0 else 60. if b.act is None and int(t * 30) % 75 == 0 else 0.)
ok("it can be killed", not b.alive, "%.0f left" % b.health)
ok("where you can get at it", m.nearest(b.at, 1.) is not None and abs(m.at[m.nearest(b.at)][2] - b.at[2]) < 1., str(b.at))
h = H.Hunt(m, World(), 1); b = BO.wake_up(h, LI); b.act = "rise"; h.hurt(b, 5000.)
ok("even if it dies in the water", m.nearest(b.at, 1.) is not None and not b.alive)

class Jetty(World):
    """With planks over the water where you stand."""
    def sees(self, a, b):
        return not (a[:2] == b[:2] and abs(b[2] - a[2] - 3.3) < .01 and abs(LI((0, 0, 0), 1).local(a)[0] - LI((0, 0, 0), 1).local(quay)[0]) < 1.5)


World, plain = Jetty, World
b, said, trail = fight(LI, quay, 40.)
up = [q[1] for q in trail if q[0] == "rise"]
ok("it doesn't come up through a jetty", up and all(abs(b.local(p)[0] - b.local(quay)[0]) >= 1.5 for p in up), str(what(said)))
World = plain

# ---- the Turnkey
TU = BO.Turnkey
cells = min((m.at[n] for n in m.main if L.place(*m.at[n]) in TU.parts), key=lambda p: abs(math.dist(p, TU.lair) - 12.) + 3 * abs(p[2] + 8))
b, said, trail = fight(TU, cells, 40.)
n = what(said)
ok("he comes, and hits", n["roar"] and n["strike"] + n["ram"] >= 2, str(n))
ok("and brings his arms down on the floor", n["tell"] and n["crash"], str(n))
ok("slower than you walk", max(math.dist(p[1], q[1]) * 30 for p, q in zip(trail, trail[1:])) < 3.4)
b.act, b.yaw, b.at = None, 0., (0., 0., 0.)
front, back = [setattr(b, "foe", f) or b.takes(100.) for f in ((5., 0., 0.), (-5., 0., 0.))]
ok("iron in front, soft behind", front <= 45. and back >= 160.)
p = H.Prey(); p.at = (-1.5, 0., 0.)
ok("he can't hit what is behind him", not b.reaches(p)); p.at = (1.5, 0., 0.); ok("but can what is in front", b.reaches(p))
rifle = G.GUNS["Rifle"]

# ---- the Surgeon
SU = BO.Surgeon
b = BO.wake_up(H.Hunt(m, World(), 1), SU)
ok("it stands at its table", math.dist(b.at[:2], (422.8, 230.7)) < 2.8 and abs(b.at[2] + 7.8) < .3, str(b.at))
ward = min((m.at[n] for n in m.main if L.place(*m.at[n]) in SU.parts), key=lambda p: abs(math.dist(p, SU.lair) - 14.) + 3 * abs(p[2] + 7.8))
b, said, trail = fight(SU, ward, 45.)
n = what(said)
ok("it comes, and cuts", n["roar"] and n["strike"] + n["ram"] >= 3, str(n))
ok("with the long cut too, and is stuck after it", n["tell"] and {"tell", "reap", "dazed"} <= {q[0] for q in trail}, str(n))
ok("it never goes through anything", all(m.nearest(q[1], 1.6) is not None for q in trail) and all(math.dist(p[1], q[1]) < .5 for p, q in zip(trail, trail[1:])))
b = BO.wake_up(H.Hunt(m, World(), 1), SU); b.act, b.yaw, b.at = None, 0., (0., 0., 0.); b.mind.go(H.INVESTIGATE, 0.)
shots = lambda foe, z: (setattr(b, "foe", foe), b.shot(rifle, 8., z))[1]
hole, chest, head, behind, leg = shots((5., 0., 0.), .95), shots((5., 0., 0.), 1.5), shots((5., 0., 0.), 2.06), shots((-5., 0., 0.), .95), shots((5., 0., 0.), .4)
ok("the hole in its belly is the place, and only from in front", hole > 2. * chest and behind <= chest and leg < chest, str((hole, chest, behind, leg)))
ok("its head is no better than its body", head == chest)
class Hall:
    """Just enough of a hunt for one blow."""
    round_, blow = H.Hunt.round_, H.Hunt.blow
    def __init__(self): self.said, self.world, self.map = [], World(), m
def cut(way, off):
    h = Hall(); b = BO.wake_up(H.Hunt(m, World(), 1), SU); b.mind.go(H.INVESTIGATE, 0.); b.yaw = 2.77 + math.pi; p = H.Prey(); a = b.yaw + way; p.at = (b.at[0] + off * math.cos(a), b.at[1] + off * math.sin(a), b.at[2]); b.go(h, p)
    for _ in range(20): b.act == "reap" and b.special(h, 1 / 30., p)
    return "ram" in what(h.said)
ok("the long cut reaches in front of it", cut(0., 3.) and cut(1., 2.6)); ok("but not behind it, nor to where you can run", not cut(math.pi, 1.5) and not cut(0., 8.))
def burst(off):
    h = Hall(); b = BO.wake_up(H.Hunt(m, World(), 1), SU); b.mind.go(H.INVESTIGATE, 0.); p = H.Prey(); p.at = (b.at[0] + off, b.at[1], b.at[2]); b.health = b.full * .74; b.mind.rest = 99.; first = None
    for k in range(60):
        b.special(h, 1 / 30., p); first = first or (("burst" in what(h.said)) and k / 30.)
    return first, what(h.said)
near_, away_ = burst(2.), burst(6.)
ok("a quarter down it swells, and then bursts", near_[1]["swell"] == near_[1]["burst"] == 1 and .8 < near_[0] < 1.1, str(near_)); ok("which hurts near it, and not farther off", near_[1]["ram"] == 1 and not away_[1]["ram"], str((near_, away_)))
b, said, trail = fight(SU, ward, 240., hurt=lambda b, t: 60. if int(t * 30) % 60 == 0 else 0.)
ok("it can be killed, and bursts three times on the way", not b.alive and what(said)["burst"] == 3, str((b.health, what(said))))
for b in BO.ALL:
    s = H.SHAPES[b.form]; one = H.damage(rifle, 8., s[1] * .7, s)
    print("      rifle shots to the body for %-15s %.0f" % (b.name + ":", b.most / one / {"Turnkey": TU.BACK}.get(b.kind, 1.)))
print(count, "checks,", bad, "failed")
sys.exit(bool(bad))
