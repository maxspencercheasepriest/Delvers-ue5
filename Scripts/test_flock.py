"""One lot of Hollowed for several players, without Unreal: three games on real sockets, the real map, and a line that loses things.  python3 Scripts/test_flock.py   (half a minute)"""
import types
from test_loop import *   # noqa
import boss as BO, bounty as BT, flock as F, net as N, versus as VS, share as SH
n[:] = [0, 0]
class Clock:
    t = 100.
    def __call__(s): return s.t
clock = Clock(); M = load(); M.lit = [True] * len(M.lamps); Wo = World(M)
class Bad:
    """A line that loses a tenth of everything."""
    def __init__(s, real): s.real, s.r = real, random.Random(2)
    def sendto(s, d, to): s.r.random() < .1 or s.real.sendto(d, to)
    def __getattr__(s, k): return getattr(s.real, k)
class Game:
    def __init__(s, host=None, name=""):
        s.m = VS.Match(N.Host(7, port=0, clock=clock) if not host else N.Join(("127.0.0.1", host.m.end.port), 7, {"name": name}, clock=clock), name, True, random.Random(4)); s.m.end.socket = Bad(s.m.end.socket)
        s.hunt, s.prey, s.at, s.flags, s.events, s.news, s.stuck, s.born = None, H.Prey(), (0., 0., 0.), 0, [], [], False, []
    def down(s, at): s.at = at; s.flags = N.DOWN | N.READY; s.hunt = F.Shared(M, Wo, 5, s.m, s.born.append)
    def up(s, how="out"): s.m.went_up(how); s.hunt, s.flags = None, 0
    def tick(s, dt):
        if s.stuck: return
        s.news += s.m.tick(dt)
        if s.hunt:
            p = s.prey; p.at, p.gait, p.light = s.at, SM.STILL, 0.
            if s.hunt.bare: s.hunt.release(START); 6 not in s.m.delve.dead and BO.wake_up(s.hunt, BO.KINDS["Verger"])
            s.events += s.hunt.tick(dt, p)
        s.m.here(look=0, flags=s.flags, gun=0, at=s.at, yaw=0., pitch=0., v=(0., 0., 0.), eye=162.)
START = {0: (126, 5, 5.06), 1: (118, -15, 5.06), 2: (100, 5, 5.06), 3: (20., 0., 0.), 4: (40., 0., 0.)}
def run(seconds, *gs, dt=1 / 30., until=None, each=None):
    for _ in range(round(seconds / dt)):
        clock.t += dt; each and each()
        for g in gs: g.tick(dt)
        if until and until(): return True
    return False
find = lambda g, i: next((h for h in g.hunt.all if h.i == i), None)
def apart(a, b): return max((math.dist(h.at, find(b, h.i).at) for h in a.hunt.all if h.alive and find(b, h.i)), default=99.)
# ---- how they are written down
h = H.Hollowed(9, (-512.3, 401.7, -24.9), 1); h.yaw, h.pace, h.sees = -2.9, 3.4, 5.; d = F.pack(12., 300, True, [F.write(h, 3)] * 66); q = F.records(d)[5]
ok("one of them comes out of a packet as it went in", q[0] == 9 and math.dist([v * F.STEP for v in q[1:4]], h.at) < .04 and abs(q[4] / 127. * math.pi + 2.9) < .02 and abs(q[9] / 20. - 3.4) < .03 and q[7] >> 3 == 3 and q[8] & F.SEES)
ok("all of them fit in one", len(d) + N.HEAD.size < N.FULL and len(M.at) and L.BODIES + 3 < 77 and max(abs(v) for p in M.at for v in p) < 32767 * F.STEP); ok("bytes that make no sense are nothing", F.whole(b"") is None and F.whole(d[:-1]) is None and F.whole(d) is True and F.near(d, (0., 0., 0.)) is None and F.records(F.near(d, h.at)) == F.records(d))
# ---- the host is in the square, and two are down there
host = Game(); a = Game(host, "Sam"); b = Game(host, "Alex"); gs = host, a, b; run(1., *gs); ok("all three agree on the Delve", len({(g.m.delve.n, g.m.delve.seed, g.m.delve.boss) for g in gs}) == 1 and host.m.delve.boss in BT.KINDS)
host.m.delve.boss = a.m.delve.boss = b.m.delve.boss = "Verger"; still = [setattr(H.Mind, "think", H.Mind.think)]
a.down((30., 0., 0.)); run(2.5, *gs); ok("whoever goes down first runs them", host.m.delve.keeper == a.m.me and a.hunt.keeping and len(a.hunt.all) == 6, (host.m.delve.keeper, len(a.hunt.all)))
b.down((34., 0., 0.)); run(3., *gs); ok("the next finds the same ones in the same places", not b.hunt.runs and {h.i for h in b.hunt.all} == {h.i for h in a.hunt.all} and apart(a, b) < .6, (apart(a, b), len(b.hunt.all))); ok("the big one among them", find(b, 6).kind == "Verger" and find(b, 6).health == find(a, 6).health)
# a noise of yours, whoever runs them
find(a, 4).at = (48., 0., 0.); before = find(a, 4).mind.interest; heard = []; real = H.Hunt.noise; H.Hunt.noise = lambda s, at, carry, by=None: (heard.append((s, at, carry)), real(s, at, carry, by))[1]; b.hunt.noise((34., 0., 0.), 70.); run(.5, *gs); ok("what you shoot at is heard by them all the same", any(s is a.hunt and c == 70. for s, _, c in heard) and not any(s is b.hunt for s, _, c in heard), str(heard)[:200]); H.Hunt.noise = real
# one goes for whoever it sees
for g in gs: g.events.clear()
v = find(a, 3); v.at = (36., 0., 0.); v.mind.go(H.RUSH, 20.); v.mind.boldness = 1.; a.at, b.at = (20., 0., 0.), (38., 0., 0.); b.flags |= N.LIT; hurt = run(12., *gs, until=lambda: any(w == "strike" for w, *_ in b.events), each=lambda: v.mind.mood in (H.RETREAT,) and v.mind.go(H.RUSH, 9.)); ok("one that somebody else runs can hurt you", hurt and v.prey.who == b.m.me and not any(w == "strike" for w, *_ in a.events), (v.at, v.prey.who, v.sees, [e[0] for e in b.events])); b.flags &= ~N.LIT; ok("and you see it there", math.dist(find(b, 3).at, v.at) < 1.2, (find(b, 3).at, v.at))
# you kill one
for g in gs: g.events.clear()
mine = find(b, 3); dead = [b.hunt.hurt(mine, mine.shot(G.GUNS["Rifle"], 5., 1., 1., k)) for k in (1, 2)]; ok("two in the body, and it falls at once on your own screen", dead == [False, True] and not mine.alive, dead); run(1., *gs)
ok("and a moment later on everybody's", not find(a, 3).alive and [w for w, *_ in a.events].count("die") == 1 and [w for w, *_ in b.events].count("die") == 1 and 3 in host.m.delve.dead, ([e[0] for e in a.events], [e[0] for e in b.events])); ok("it counts as yours and nobody else's", b.hunt.mine(mine) and not a.hunt.mine(find(a, 3)))
k = find(a, 4); a.hunt.hurt(k, 999.); run(1., *gs); ok("the same when it is the one who runs them", not find(b, 4).alive and not b.hunt.mine(find(b, 4)))
# the big one
for g in gs: g.events.clear(); g.news.clear()
big = find(b, 6); b.hunt.hurt(big, 400.); run(1., *gs); ok("the big one is hurt for everybody", abs(find(a, 6).health - 900.) < 30. and abs(big.health - find(a, 6).health) < 1. and big.awake, (big.health, find(a, 6).health)); ok("and goes for whoever hurt it", find(a, 6).prey.who == b.m.me)
ok("what you do to it never kills it on your word alone", b.hunt.hurt(big, 2000.) is False and big.alive); run(1., *gs); ok("it dies for everybody, once, and was yours", not find(a, 6).alive and not big.alive and b.hunt.late == {6} and not a.hunt.mine(find(a, 6)) and [w["by"] for g in gs for w in g.news if w["is"] == "fell" and w["i"] == 6] == [b.m.me] * 3, [g.news for g in gs])
# whoever runs them dies
i2 = find(b, 2); a.flags |= N.DEAD; run(.5, *gs); ok("when whoever runs them dies, somebody else does", host.m.delve.keeper == b.m.me and b.hunt.keeping and sorted(h.i for h in b.hunt.all if h.alive) == [0, 1, 2], (host.m.delve.keeper, [h.i for h in b.hunt.all if h.alive]))
a.up("dead"); run(1., *gs); a.down((20., 0., 0.)); run(3., *gs); ok("coming down again, the dead are still dead", sorted(h.i for h in a.hunt.all) == [0, 1, 2] and apart(b, a) < .6, sorted(h.i for h in a.hunt.all))
# the host goes quiet
host.stuck = True; run(3., *gs); ok("when the host is loading, everybody runs their own", a.hunt.alone and b.hunt.alone and not a.hunt.over); host.stuck = False; run(3., *gs); ok("and afterwards they are the same again", not a.hunt.alone and not a.hunt.runs and apart(b, a) < .6, apart(b, a))
host.down((60., -5., 0.)); run(2.5, *gs); ok("the host can come down too, and the same one goes on with it", host.m.delve.keeper == b.m.me and len(host.hunt.all) == 5 - 2, (host.m.delve.keeper, len(host.hunt.all)))
b.up(); ok("somebody going up is replaced before their map has loaded", run(.6, host, a, until=lambda: host.m.delve.keeper in (0, a.m.me))); run(.5, *gs)
# ---- what there is to find
def spots(g): g.spots = [L.Spot("crate", (5. * i, 0., 0.), 1, 2., 5., [i, i + 1]) for i in range(4)]; g.haul = None; g.share = SH.Share(g, g.m); g.share.number(g.spots)
b.down((34., 0., 0.)); run(1., *gs); [spots(g) for g in gs]; tick = lambda: [g.share.tick() for g in gs]; go = lambda s: run(s, *gs, each=tick)
a.share.mine(a.spots[1]); b.share.mine(b.spots[1]); go(.6); who = host.m.delve.held.get("s1"); first, second = (a, b) if who == a.m.me else (b, a); ok("two reach for one crate and one of them gets it", who in (1, 2) and first.share.mine(first.spots[1]) and second.share.busy(second.spots[1]) and host.share.busy(host.spots[1]), who)
first.haul = types.SimpleNamespace(box=first.spots[1], ground=None); first.spots[1].inside.remove(2); first.share.tell(first.spots[1]); first.haul = None; first.share.free(); go(.6); ok("what was taken is gone for the others", second.spots[1].inside == host.spots[1].inside == [1] and not second.share.busy(second.spots[1]) and not host.m.delve.held, (second.spots[1].inside, host.m.delve.held))
s = L.Spot("body", (30., 1., 0.), 1, 1.8, 4., [BT.proof("Verger")]); a.spots.append(s); a.share.new(s); go(.5); ok("somebody who dies leaves what they had", any(BT.proofs(q.inside) and q.at == (30., 1., 0.) for q in b.spots) and len(host.spots) == 5)
c = Game(host, "Late"); gs = *gs, c; run(1.5, *gs); c.down((20., 0., 0.)); spots(c); go(1.); ok("somebody who joins later finds all of that as it is", c.spots[1].inside == [1] and len(c.spots) == 5 and set(c.m.delve.dead) == {3, 4, 6}, (c.spots[1].inside, len(c.spots), c.m.delve.dead))
a.flags |= N.PROOF; go(.5); a.m.leave(); gs = host, b, c; go(1.); ok("the proof stays when somebody with it leaves the match", any(k.startswith("gone") and BT.proofs(q[2]) for k, q in c.m.delve.spots.items()), list(c.m.delve.spots))
c.flags |= N.PROOF; go(.3); [g.news.clear() for g in gs]; c.up("out"); go(.5); ok("everybody hears who got out with it", [w["who"] for g in gs for w in g.news if w["is"] == "paid"] == [c.m.me] * 3, [g.news for g in gs])
b.up(); host.up(); old = host.m.delve.seed, dict(host.m.delve.dead); run(VS.AFTER + 2., *gs); ok("when all are up the world stays as it was", host.m.delve.seed == old[0] and c.m.delve.seed == b.m.delve.seed == old[0] and c.m.delve.dead.keys() == old[1].keys() and "s1" in c.m.delve.spots, c.m.delve.dead); ok("but the Hollowed wander off", not host.m.herd and not b.m.herd)
# what comes back, when the one who runs them is somebody who joined
c.down((30., 0., 0.)); spots(c); run(1.5, *gs); b.down((34., 0., 0.)); spots(b); go(1.5); ok("the dead are still dead, the rest are there", c.hunt.keeping and sorted(h.i for h in c.hunt.all) == [0, 1, 2] and sorted(h.i for h in b.hunt.all if h.alive) == [0, 1, 2], [h.i for h in c.hunt.all])
old = BO.KINDS[host.m.delve.boss]; c.m.rise(3); c.hunt.risen(3); c.hunt.release({3: (60., 0., 0.)}); go(1.5); ok("one comes back, for everybody", 3 not in host.m.delve.dead and find(b, 3) and find(b, 3).alive and find(c, 3).alive, (host.m.delve.dead, [h.i for h in b.hunt.all]))
c.m.refill("s1", "crate", [7, 8], False); go(.5); ok("a crate is filled, for everybody", all(g.spots[1].inside == [7, 8] for g in (b, c)) and host.m.delve.spots["s1"][2] == [7, 8] and host.m.delve.when["s1"] is None, [g.spots[1].inside for g in gs]); k = next(k for k in c.m.delve.spots if k[0] == "p"); c.m.forget(k); go(.5); ok("and a body is gone", all(k not in g.m.delve.spots and all(s.key != k for s in g.spots) for g in (b, c)) and k not in host.m.delve.spots)
[g.news.clear() for g in gs]; c.m.another("Turnkey"); c.hunt.risen(6); go(.5); ok("everybody hears of another big one", [w["boss"] for g in gs for w in g.news if w["is"] == "boss"] == ["Turnkey"] * 3 and {g.m.delve.boss for g in gs} == {"Turnkey"} and host.m.delve.first != "", [g.news for g in gs]); b.m.rise(1); go(.3); ok("only the one who runs them can say so", host.m.end.ready and True)
d_ = Game(host, "Later"); gs = *gs, d_; run(1.5, *gs); ok("and whoever comes later knows all of it", d_.m.delve.boss == "Turnkey" and d_.m.delve.first == host.m.delve.first and d_.m.delve.spots["s1"][2] == [7, 8] and d_.m.delve.when["s1"] is None and 4 in d_.m.delve.dead and abs((d_.m.now - d_.m.delve.fell[4]) - (host.m.now - host.m.delve.fell[4])) < .3, (vars(d_.m.delve)))
b.up(); host.m.leave(); run(2., c); ok("if the host leaves for good you go on by yourself", c.hunt.over and c.hunt.runs and all(h.alive for h in c.hunt.all)); x = find(c, 2); ok("and can still kill them", c.hunt.hurt(x, 999.) and not x.alive)
print("\n%d checks, %d failed" % tuple(n)); sys.exit(n[1] > 0)
