"""Playing with others, without Unreal: real sockets on this computer, a line that loses and doubles and shuffles what is sent, and the rules the host keeps.  python3 Scripts/test_net.py"""
import json, math, os, random, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "Content", "Python"))
import arrivals, guns as G, net as N, versus as VS
n = [0, 0]
def ok(name, good, note=""): n[0] += 1; n[1] += not good; print(("ok    " if good else "FAIL  ") + name, "" if good else note)
class Clock:
    t = 100.
    def __call__(s): return s.t
clock = Clock()
class Bad:
    """A line that loses a fifth of everything, doubles some of it and lets some overtake."""
    def __init__(s, real, r): s.real, s.r, s.held = real, r, []
    def sendto(s, d, to):
        if s.r.random() < .2: return
        s.held.append((d, to)); s.r.shuffle(s.held)
        while len(s.held) > s.r.randrange(3): s.real.sendto(*s.held[-1]); s.r.random() < .1 or s.held.pop()
    def __getattr__(s, k): return getattr(s.real, k)
def host(near=False, bad=None): m = VS.Match(N.Host(7, port=0, clock=clock), "Flick", near, random.Random(1)); m.end.socket = Bad(m.end.socket, bad) if bad else m.end.socket; return m
def join(h, name, version=7, bad=None): m = VS.Match(N.Join(("127.0.0.1", h.end.port), version, {"name": name}, clock=clock)); m.end.socket = Bad(m.end.socket, bad) if bad else m.end.socket; return m
def run(seconds, *ms, each=None, dt=1 / 30.):
    got = {id(m): [] for m in ms}
    for _ in range(round(seconds / dt)):
        clock.t += dt
        if each: each()
        for m in ms: got[id(m)] += m.tick(dt)
    return [got[id(m)] for m in ms]
def put(m, x=0., y=0., down=True, dead=False, **k): m.here(**{**dict(look=1, flags=N.DOWN * down | N.DEAD * dead, gun=0, at=(x, y, 0.), yaw=0., pitch=0., v=(0., 0., 0.), eye=162.), **k})

# ---- what is sent
r = random.Random(3); worst = 0.
for _ in range(2000):
    s = N.State(r.randrange(16), r.randrange(3), r.randrange(256), r.randrange(16), tuple(r.uniform(-900, 900) for _ in range(3)), r.uniform(-180, 180), r.uniform(-85, 85), (r.uniform(-7, 7), r.uniform(-7, 7), 0.), r.randrange(60, 170), r.uniform(0, 4096)); q = N.unpack(N.pack(s))
    worst = max(worst, math.dist(s.at, q.at), math.dist(s.v, q.v), abs(s.yaw - q.yaw), abs(s.pitch - q.pitch), abs(s.when - q.when)); assert q[:4] == s[:4] and q.eye == s.eye
ok("somebody comes out of a packet as they went in", worst < .02, worst); ok("sixteen of them and some words fit in one", N.HEAD.size + N.ACK.size + N.MOST * N.STATE.size < 700)
ok("nonsense is nobody", N.unpack(N.STATE.pack(1, 1, 1, 1, math.nan, 0, 0, 0, 0, 0, 0, 0, 0, 0)) is None and N.unpack(N.STATE.pack(1, 1, 1, 1, 1e9, 0, 0, 0, 0, 0, 0, 0, 0, 0)) is None)
ok("addresses", N.address("100.64.0.9") == ("100.64.0.9", N.PORT) and N.address(" 192.168.001.7:99 ") == ("192.168.1.7", 99) and not any(map(N.address, ("", "100.64.0", "1.2.3.256", "1.2.3.4:", "a.b.c.d", "1.2.3.4:99999")[:3] + ("a.b.c.d", "1.2.3.4:99999"))))
ok("which of them are Tailscale's", N.tailscale("100.64.0.1") and N.tailscale("100.127.9.9") and not N.tailscale("100.128.0.1") and not N.tailscale("192.168.1.1"))

# ---- two of you
h = host(); a = join(h, "Sam"); hg, ag = run(1., h, a)
ok("somebody joins by the address", h.ready and a.ready and a.me == 1 and h.roster == a.roster == {0: (0, "Flick"), 1: (1, "Sam")}, (h.roster, a.roster)); ok("and the host is told", [w["is"] for w in hg] == ["came"], hg)
ok("the two are in different teams, far apart", a.starts == h.starts and math.dist(*[{k: p for k, p, _ in arrivals.places()}[m.start()[0]] for m in (h, a)]) >= VS.APART)
def walk(): t = clock.t - 100.; put(h, 2., 0.); put(a, 3.4 * t, 5., v=(3.4, 0., 0.), yaw=170. + 20. * t)
run(1., h, a, each=walk); seen = []
def watch(): walk(); q = h.others().get(1); seen.append((q.at[0], q.yaw, 3.4 * (clock.t - 100.)))
run(2., h, a, each=watch); steps = [b[0] - c[0] for c, b in zip(seen, seen[1:])]
ok("the host sees them walk, smoothly", max(steps) < .17 and min(steps) > .06, (min(steps), max(steps))); ok("a moment late and no more", all(.2 < q[2] - q[0] < .9 for q in seen), seen[-1]); ok("and they see the host", math.dist(a.others()[0].at, (2., 0., 0.)) < .01)
ok("turning past south doesn't spin them round", max(abs((b[1] - c[1] + 180.) % 360. - 180.) for c, b in zip(seen, seen[1:])) < 2.)
stay = lambda: (put(h), put(a, 30.))
run(.5, h, a, each=stay); a.shot("Rifle", (30., 0., 1.5)); a.hit(0, "Rifle", False, 1., 1, (-1., 0., 0.)); hg, ag = run(.5, h, a, each=stay)
ok("a shot is heard and hurts", [w["is"] for w in hg] == ["shot", "hurt"] and hg[1]["harm"] == G.PLAYER["Rifle"] and hg[1]["by"] == 1 and not ag, (hg, ag))
h.died(1, "Rifle"); hg, ag = run(.5, h, a, each=stay); ok("whoever shot hears that it killed", [(w["is"], w["who"], w["by"]) for w in ag] == [("died", 0, 1)], ag)
h.hit(1, "Revolver", True, 1., 5, (1., 0., 0.)); hg, ag = run(.5, h, a, each=stay); ok("a shot in the head always kills, the other way too", ag and ag[0]["harm"] > 100. and ag[0]["head"] and not hg, ag)
for i in range(9): h.hit(1, "Shotgun", False, 1., 6, (1., 0., 0.))
ag = run(.5, h, a, each=stay)[1]; ok("nine pellets do no more than one full shot", abs(sum(w["harm"] for w in ag) - G.PLAYER["Shotgun"]) < .1, sum(w["harm"] for w in ag))
up = lambda: (put(h), put(a, 30., down=False)); run(.5, h, a, each=up); h.hit(1, "Rifle", False, 1., 7, (1., 0., 0.)); ok("nobody is hurt in the square", not run(.5, h, a, each=up)[1])
was = list(h.starts); run(VS.AFTER + 1., h, a, each=up); ok("a team that came back up starts somewhere else", h.starts[1] != was[1] and h.starts[0] == was[0] and a.starts == h.starts, (was, h.starts))
a.choose(0); run(.5, h, a, each=up); ok("you can change teams in the square", a.team == 0 and h.friend(1) and a.start()[:2] == (h.starts[0], 1), a.roster); run(.5, h, a, each=stay)
h.hit(1, "Rifle", True, 1., 8, (1., 0., 0.)); ok("your own team can't be hurt", not run(.5, h, a, each=stay)[1]); a.choose(2); run(.5, h, a, each=stay); ok("nor do you change half way down", a.team == 0)
run(.5, h, a, each=up); h.together(True); run(.5, h, a, each=up); ok("the host can have all start together", a.near and len(set(a.starts)) == 1)
a.end.socket, sock = None, a.end.socket; clock.t += 1.; run(VS.OLD + 1., h, each=lambda: put(h)); ok("somebody who has gone quiet isn't drawn", 1 not in h.others() and 1 in h.roster)
a.end.socket = sock; run(1., h, a, each=stay); ok("and is when they are back", 1 in h.others() and not a.end.wrong)
a.leave(); hg = run(.5, h)[0]; ok("leaving is told", [w["is"] for w in hg] == ["left"] and hg[0]["name"] == "Sam" and list(h.roster) == [0], hg)
b = join(h, "Old", version=6); bg = run(1., h, b)[1]; ok("another version is turned away, and told why", bg and "version 7" in bg[-1]["why"] and "version 6" in bg[-1]["why"] and b.ended, bg)
c = join(h, "Jo"); run(.5, h, c); h.leave(); cg = run(.5, c)[0]; ok("the host stopping is told", cg and cg[-1]["is"] == "over" and "stopped" in cg[-1]["why"], cg)

# ---- a full house, on a bad line
r = random.Random(5); h = host(bad=random.Random(6)); all_ = [join(h, "P%d" % i, bad=random.Random(10 + i)) for i in range(15)]; run(8., h, *all_)
ok("sixteen, four to a team", all(m.ready for m in all_) and [h.count(t) for t in range(4)] == [4] * 4 and all(m.roster == h.roster for m in all_), [h.count(t) for t in range(4)])
late = join(h, "Late"); g_ = run(3., h, late)[1]; ok("a seventeenth is told it is full", g_ and "full" in g_[-1]["why"], g_)
everybody = lambda: [put(m, 3. * i) for i, m in enumerate([h] + all_)]; run(2., h, *all_, each=everybody); ok("everybody sees everybody", all(len(m.others()) == 15 for m in [h] + all_), [len(m.others()) for m in all_])
for k in range(60): all_[3].shot(VS.GUNS[k % 16], (k, 0., 0.))
q = run(12., h, *all_, each=everybody); heard = [[w["at"][0] for w in got if w["is"] == "shot"] for got in q]
ok("sixty shots: each heard once, in order, by all but who fired", heard[4] == [] and all(e == [float(k) for k in range(60)] for i, e in enumerate(heard) if i != 4), [len(e) for e in heard])
apart = lambda s: min(math.dist(p[x], p[y]) for i, x in enumerate(s) for y in s[:i]); p = {k: q for k, q, _ in arrivals.places()}; gaps = [apart(VS.starts(random.Random(i))) for i in range(300)]
ok("four teams never start close together", min(gaps) > 90., min(gaps)); print("      nearest two of four teams start: %.0f m apart at worst, %.0f m as a rule" % (min(gaps), sorted(gaps)[150]))

# ---- rubbish
s = N.sockets().socket(2, 2); g_ = all_[0].end.token
for k in range(3000):
    d = bytes(r.randrange(256) for _ in range(r.randrange(60)))
    if k % 2: d = N.HEAD.pack(N.MARK, r.randrange(7), g_ if k % 4 == 1 else r.randrange(1 << 32)) + d
    if k % 8 == 3: w = json.dumps(r.choice([[], {"is": "hit"}, {"is": "hit", "to": "x", "gun": -1}, {"is": "shot", "gun": 99, "at": 3}, {"is": "team", "to": 1e9}, {"is": "came"}, {"is": "died", "by": [], "gun": {}}, {"is": None}, {"is": "gone" * 3}])).encode(); d = N.HEAD.pack(N.MARK, N.DATA, g_) + N.ACK.pack(0, 0) + N.WORD.pack(all_[0].end.line.next + k // 8 + 1, len(w)) + w
    s.sendto(d, ("127.0.0.1", h.end.port))
    if k % 200 == 0: run(.1, h)
run(1., h, *all_[1:], each=everybody); ok("rubbish does no harm", len(h.roster) >= 15 and all(len(m.others()) >= 14 for m in all_[1:]), len(h.roster))
h.leave(); [m.leave() for m in all_]

# ---- two programs
CHILD = "import sys; sys.path.insert(0, %r); import net as N, versus as VS, time\nm = VS.Match(N.Join(('127.0.0.1', int(sys.argv[1])), 7, {'name': 'Child'})); end = time.time() + 20; got = []\nwhile time.time() < end and not m.ended:\n    m.tick(.02); m.here(look=0, flags=1, gun=3, at=(7., 8., 9.), yaw=0., pitch=0., v=(0., 0., 0.), eye=160.); got += [1] * bool(m.others()); time.sleep(.02)\nprint(m.ended, len(got) > 5)" % os.path.join(ROOT, "Content", "Python")
import time; h = VS.Match(N.Host(7, port=0), "Here"); c = subprocess.Popen([sys.executable, "-c", CHILD, str(h.end.port)], stdout=subprocess.PIPE, text=True); end = time.time() + 15; seen = 0
while time.time() < end and seen < 30: h.tick(.02); put(h); q = h.others().get(1); seen += bool(q) and math.dist(q.at, (7., 8., 9.)) < .01; time.sleep(.02)
h.leave(); ok("and between two programs", seen >= 30 and c.communicate(timeout=25)[0].split() == ["True", "True"], seen)
print("\n%d checks, %d failed" % tuple(n)); sys.exit(n[1] > 0)
