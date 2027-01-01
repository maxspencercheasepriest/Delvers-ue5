"""Plays the game without Unreal: the Hollowed on the real map, being shot, loot, the pack, the ways out and the money.
  python3 Scripts/test_loop.py          (about half a minute)"""
import math, os, random, struct, sys, tempfile, types
from concurrent.futures import ProcessPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(ROOT, "Content", "Python"), os.path.join(ROOT, "Art")]
import boss as BO, guns as G, hollowed as H, loot as L, sound_map as SM, trip as T, tuning as TU
n = [0, 0]
def ok(name, good, note=""): n[0] += 1; n[1] += not good; print(("ok    " if good else "FAIL  ") + name, note)
def load():
    m = SM.SoundMap(); [0 for _ in m.load(os.path.join(ROOT, "Content", "Data", "underground_sound.tsv"))]; return m
def now(work):
    try:
        while True: next(work)
    except StopIteration as e: return e.value
class World:
    """Stands in for Unreal's line traces: you can see somewhere if sound goes there in a straight line."""
    def __init__(self, m): self.m, self.memo = m, {}
    def sees(self, a, b):
        a, b = self.m.nearest((a[0], a[1], a[2] - 1.6)), self.m.nearest((b[0], b[1], b[2] - 1.5)); k = (min(a, b), max(a, b))
        if k not in self.memo: d = math.dist(self.m.at[a], self.m.at[b]); self.memo[k] = a == b or now(self.m.way(a, b, d * 1.06 + .3)) is not None
        return self.memo[k]
    def floor(self, x, y, z): return None
M = None
def hunt(q):
    """One of them, and somebody crossing the nave and back for four minutes, as in Sim/stalk.cpp."""
    global M; M = M or load(); seed, gait, lantern, stops, fights = q; M.lit = [True] * len(M.lamps)
    h = H.Hunt(M, WORLD.setdefault(0, World(M)), seed); h.release([((126, 5, 5.06), (118, -15, 5.06), (110, -15.4, 11.96), (100, 5, 5.06))[seed % 4]]); c = h.all[0]
    r, ends = random.Random(seed + 5), [M.nearest((87, -5, 5.06), main=True), M.nearest((121, -8, 5.06), main=True)]; way = now(M.way(*ends, walk=True))[1]; p, i, wait, step, first, blows, far0, moods, dt = H.Prey(), 0, 0., 0., None, 0, 0., set(), .1
    p.at, p.gait, p.lantern, speed = M.at[way[0]], gait, lantern, (0, 1.7, 3.4, 6.)[gait]; most = 0.
    for k in range(2400):
        if stops and wait <= 0 and r.random() < 1 / 90.: wait = 3 + r.random() * 5
        wait -= dt; p.moving = wait <= 0; p.gait = gait if p.moving else SM.STILL
        if p.moving:
            go = speed * dt
            while go > 0:
                to = M.at[way[i]]; d = math.dist(p.at, to)
                if d > go: p.at = tuple(a + (b - a) * go / d for a, b in zip(p.at, to)); p.yaw = math.atan2(to[1] - p.at[1], to[0] - p.at[0]); break
                p.at, go, i = to, go - d, i + 1
                if i >= len(way): way, i = way[::-1], 1
        p.light = M.light(p.at); step -= dt
        if p.moving and step <= 0: step = .35 if gait == SM.SPRINT else .55; h.noise(p.at, SM.step_carry(gait, M.under[M.nearest(p.at)]))
        was = c.at
        for what, at, who in h.tick(dt, p, 1.):
            if what == "strike": blows += 1; first = first if first is not None else k * dt
        most = max(most, math.dist(was[:2], c.at[:2]) / dt); moods.add(c.mind.mood)
        if first is not None and not fights: break
    return first, blows, most, len(moods), H.STALK in moods
WORLD = {}
if __name__ == "__main__":
    m = load(); at = lambda *p: m.nearest(p, main=True); hear = lambda a, b, g: now(m.hear(a, b, SM.step_carry(g, m.under[a])))
    ok("one floor joins up", len(m.main) > .9 * len(m.at), f"{len(m.main)} of {len(m.at)}")
    up, under, nave = at(122, -15.4, 11.96), at(122, -15.4, 5.06), at(112, -5, 5.06); s = hear(up, under, SM.SPRINT)
    ok("somebody running overhead is dull, and doesn't give the storey away", s and s.dull and abs(s.seems[2] - 5) < 1.5); ok("creeping overhead is silent", hear(up, under, SM.CROUCH) is None); s = hear(up, nave, SM.SPRINT); ok("from the nave you can tell it is above", s and not s.dull and s.seems[2] > 9)
    ok("the engine drowns footsteps", hear(at(-40, 0, 0), at(-50, -2, 0), SM.WALK) is None)
    # being shot
    h = H.Hollowed(0, (10., 0., 0.), 1); b = h.met((0, 0, 1.), (20, 0, 1.)); ok("a bullet meets the body", b and abs(b[0] - 9.75) < .01 and b[1][0] < -.99); ok("and the head", abs(h.met((0, 0, 1.62), (20, 0, 1.62))[0] - 9.86) < .01)
    ok("past the ear is a miss", h.met((0, .3, 1.62), (20, .3, 1.62)) is None and h.met((0, 0, 1.9), (20, 0, 1.9)) is None); ok("nothing beyond where the bullet got to", h.met((0, 0, 1.), (9, 0, 1.)) is None)
    load_ = lambda g: g["holds"] if g.get("together") else g["pellets"]
    def pulls(g, height, metres=5., power=1., land=1., who=None):
        """How many pulls of the trigger it takes, with this share of the pellets landing."""
        h = who or H.Hollowed(0, (0., 0., 0.), 1); n = 0
        while h.alive and n < 99:
            n += 1; cart = object()
            for _ in range(math.ceil(load_(g) * land)): h.health -= h.takes(h.shot(g, metres, height, power, cart))
        return n
    for name in ("Hollowed", "Gaunt", "Stooped"):
        def one(): h = H.Hollowed(0, (0., 0., 0.), 1); h.shape = H.SHAPES[name]; return h
        ok("every gun: one to the head, two to the body, near and far, " + name, all((pulls(g, 1.65, m, who=one()), pulls(g, 1.1, m, who=one()), pulls(g, .5, m, who=one())) == (1, 2, 2) for g in G.GUNS.values() for m in (2., 40., 150.)))
    ok("half the pellets are enough", all(pulls(G.GUNS[k], 1.1, land=.5) == 2 for k in ("Shotgun", "Volley"))); ok("a few aren't", pulls(G.GUNS["Shotgun"], 1.1, land=.2) > 2 and pulls(G.GUNS["Volley"], 1.1, land=.14) > 2); ok("one pellet in the head is", pulls(G.GUNS["Shotgun"], 1.65, land=.1) == 1)
    ok("after wood it takes more", all(pulls(g, 1.65, power=.6) == 2 and pulls(g, 1.1, power=.6) > 2 for k, g in G.GUNS.items() if load_(g) == 1)); ok("two different shots both count", pulls(G.GUNS["Shotgun"], 1.1) == 2)
    p_ = {k: g["player"] for k, g in G.GUNS.items()}; ok("against players from 35 to 90", min(p_.values()) == 35 and max(p_.values()) == 90 and len(set(p_.values())) == len(p_), str(p_))
    slow = {k: g["clips"]["load"]["time"] for k, g in G.GUNS.items()}; print("      seconds to load:", {k: round(v, 1) for k, v in sorted(slow.items(), key=lambda q: q[1])}); quick = sorted(slow, key=slow.get)[:2]
    ok("the harmonica and the constable's revolver load quickest and hit softest", sorted(quick) == ["Harmonica", "Revolver"] and max(p_[k] for k in quick) < min(v for k, v in p_.items() if k not in quick)); ok("the volley gun is slowest to load and hits hardest", max(slow, key=slow.get) == max(p_, key=p_.get) == "Volley")
    ok("its barrels go in one at a time", [c[1] for c in G.GUNS["Volley"]["clips"]["load"]["cues"]].count("one") == 7)
    ok("animations stay in order", all(a[0] <= b[0] for g in G.GUNS.values() for c in g["clips"].values() for q in [c.get("gun", []), c["cues"], *c["parts"].values()] for a, b in zip(q, q[1:])))
    w = T.Wind(); k = 0
    while w.can and k < 9999: w.tick(1 / 60., True, True); k += 1
    ok("you can run for a while", 7 < k / 60 < 12, f"{k / 60:.1f} s"); k = 0
    while not w.can and k < 9999: w.tick(1 / 60., False, False); k += 1
    ok("and get your wind back", 1.5 < k / 60 < 5, f"{k / 60:.1f} s until you can run, blown"); ok("jumping costs some", T.Wind().jump() and not w.__class__(5.).jump())
    # the hunt
    cases = (("walking", SM.WALK, False, True), ("walking with a lantern", SM.WALK, True, True), ("creeping", SM.CROUCH, False, True), ("running", SM.SPRINT, False, False)); goes = 40; rate, soon = [], []
    with ProcessPoolExecutor(4) as pool: every = list(pool.map(hunt, [(s, g, l, st, False) for _, g, l, st in cases for s in range(1, goes + 1)], chunksize=5))
    for i, c in enumerate(cases):
        q = every[i * goes:(i + 1) * goes]; rate.append(sum(a[0] is not None for a in q) / goes); soon.append(sum(a[0] is not None and a[0] < 45 for a in q) / goes)
        print(f"      {c[0]:24s} stalked {100 * sum(a[4] for a in q) // goes:3d}%   struck in four minutes {100 * rate[-1]:.0f}%   in the first 45 s {100 * soon[-1]:.0f}%")
    ok("creeping is safer than walking", rate[2] < rate[0] - .15); ok("walking is risky but not instant death", rate[0] > .3 and soon[0] < .45); ok("running is worse", soon[3] > soon[0]); ok("they never move faster than you can run", max(a[2] for a in every) < 5.6, f"{max(a[2] for a in every):.1f} m/s")
    # the big one in the church
    M = m; w = World(m)
    def fight(at, gait=0, to=None, hurt=0., every=0., seconds=40.):
        """What it does about somebody standing somewhere, or walking from one place to another: (when it woke, what it did, it)."""
        h = H.Hunt(m, w, 3); b = BO.wake_up(h); p = H.Prey(); way = [m.nearest(at, main=True)]; way = now(m.way(way[0], m.nearest(to, main=True), walk=True))[1] if to else way; p.at, woke, did, dt, step = m.at[way[0]], None, [], 1 / 30., 0.
        for k in range(int(seconds / dt)):
            go = (0, 1.7, 3.4, 6.)[gait] * dt; p.moving = bool(gait and len(way) > 1); p.gait = gait if p.moving else 0
            while len(way) > 1 and go > 0.:
                d = math.dist(p.at, m.at[way[1]]); f = min(1., go / max(d, 1e-6)); p.at = tuple(x + (y - x) * f for x, y in zip(p.at, m.at[way[1]])); go -= d * f
                if f >= 1.: way.pop(0)
            p.light = m.light(p.at); step -= dt
            if p.moving and step <= 0.: step = .35 if gait == SM.SPRINT else .55; h.noise(p.at, SM.step_carry(gait, m.under[m.nearest(p.at)]))
            if hurt and (k == 30 or every and k % int(every / dt) == 30): h.hurt(b, hurt)
            did += [what for what, _, _ in h.tick(dt, p, 1.) if what in ("roar", "ram", "strike", "tell", "crash")]
            if b.awake and woke is None: woke = k * dt
            if not b.alive: break
        return woke, did, b
    aisle = dict(at=(87, -5, 5.06), to=(118, -13, 5.06)); ok("you can creep past what sleeps in the church", fight(gait=1, **aisle)[0] is None); a, b = fight(gait=2, **aisle), fight(gait=3, **aisle); ok("walking wakes it, running sooner", a[0] and b[0] is not None and b[0] < a[0], f"{a[0]} {b[0]}"); ok("then it comes for you", "strike" in a[1] and a[1][0] == "roar")
    for name, at in (("nave", (100, 5, 5.06)), ("gallery", (110, -15.4, 11.96)), ("terrace outside", (79, -5, 5.))): a = fight(at, hurt=66., every=6., seconds=60.); ok("shooting it from the " + name + " is not safe", bool({"strike", "ram"} & set(a[1])), str(a[1][:4]))
    a = fight((79, -5, 5.), hurt=100., seconds=1.5); a[2].mind.grudge = 0.; b = fight((20, 0, 0), hurt=100., seconds=150.); ok("it goes home when it loses you, and mends", not b[2].awake and b[2].health == b[2].full and math.dist(b[2].at, BO.LAIR) < 2.5, f"{b[2].health:.0f} {b[2].at}")
    big = {k: math.ceil(BO.HEALTH / (load_(g) * H.damage(g, 9., 1.2, H.SHAPES["Boss"]))) for k, g in G.GUNS.items()}; print("      body shots to drop the big one:", big); ok("it takes some killing, but not for ever", 9 <= big["Rifle"] <= 14)
    # loot
    spots = L.spots(os.path.join(ROOT, "Art", "lantern_row.tsv"), m); ok("plenty to search", len(spots) > 90, str(len(spots))); values = []
    for s in range(200):
        r = random.Random(s); L.fill(spots, [True] * 4, r); inside = [i for q in spots for i in q.inside]; values.append(sum(L.WORTH[i] for i in inside))
        if any(inside.count(i) < k for i, k, _, _ in L.REQUESTS): ok("what you were asked for is down there", False, str(s))
        if any(not L.WHERE[i] & q.where and i not in L.ONLY.get(q.kind, ()) for q in spots for i in q.inside): ok("things are where they belong", False, str(s))
    ok("a trip is worth making", 800 < min(values) and max(values) < 9000 + 1000 * len(L.RING), f"{min(values)} to {max(values)} shillings down there")
    p = L.Pack(); got = 0
    while p.add(L.NAMES.index("Bag of salt")): got += 1
    ok("a pack fills up", got == 12); p.items.pop(); ok("and takes more once you leave something", p.add(0)); paid, thanks, met, left = L.settle([15, 30, 30, 30, 0], [True, True, True, False]); ok("requests are paid and the rest is kept", (paid, sum(L.WORTH[i] for i in left), thanks, met) == (110, 34, 8, [0, 1]), str((paid, left, thanks, met)))
    # the settings
    f = os.path.join(tempfile.mkdtemp(), "Saved", "Settings.json"); c = TU.Settings(f); ok("settings start as they were", c.turn == 1. and c.loud == 1. and c.exposure == -1. and c.fov == 90. and not any(v is not None for v in c.commands(900).values())); c.nudge("volume", -99); c.nudge("quality", 2); c.bind("V", "H"); c = TU.Settings(f); ok("and are kept", c.loud == 0. and c.commands(900)["sg.ShadowQuality"] == 1 and c.commands(900)["t.MaxFPS"] is None and c.real("V") == "H"); ok("two things on one key swap over", c.real("H") == "V" and len(set(c.keys.values())) == len(c.keys)); c.bind("J", "C"); ok("C stops creeping once you want it for something else", c.real("C") is None and c.real("J") == "C"); c.bind("J", "Escape"); ok("no odd keys", c.real("J") == "C"); open(f, "w").write("[]"); ok("spoiled settings start again", TU.Settings(f).keys == {a: k for a, _, k in TU.ACTIONS})
    c = TU.Settings(); c.nudge("quality", 4); c.nudge("Shadow", 1); q = c.commands(900); ok("shadows can go their own way", q["sg.ShadowQuality"] == 0 and q["sg.TextureQuality"] == 3); c.nudge("quality", -1); ok("and follow the overall one when it moves", c.commands(900)["sg.ShadowQuality"] == 2)
    c = TU.Settings(); pc = lambda h: c.commands(h)["r.ScreenPercentage"]; ok("at 4K it draws fewer dots by itself", pc(2160) == 60 and c.commands(2160)["r.Editor.Viewport.OverridePIEScreenPercentage"] == 0 and pc(1440) is None and pc(1080) is None and pc(0) is None, str(pc(2160))); c.nudge("upscale", 1); ok("unless you say not to", pc(2160) is None); c.nudge("upscale", 2); ok("or how much", pc(2160) == 59 and pc(1080) == 59); c.nudge("size", 4); ok("on top of the resolution you chose", pc(2160) == 30 or pc(2160) == 29, str(pc(2160))); c.back(); c.nudge("scale", -1); ok("your own scale wins over Auto", pc(2160) == 90); c.back()
    c.nudge("size", 4); q = c.commands(1440); ok("a resolution is so many lines, whatever the window", q["r.ScreenPercentage"] == 75 and q["r.Editor.Viewport.OverridePIEScreenPercentage"] == 0, str(q)); c.nudge("scale", -9); ok("and never silly", c.commands(4000)["r.ScreenPercentage"] == 25); c.nudge("limit", 2); c.nudge("sync", 1); q = c.commands(900); ok("frame limit and vsync", q["t.MaxFPS"] == 60 and q["r.VSyncEditor"] == 0); c.back(); ok("and all of it goes back", not any(v is not None for v in c.commands(900).values()))
    # the trip
    f = os.path.join(tempfile.mkdtemp(), "Saved", "Delver.json"); t = T.Trip(f); t.begin([True] * 4); t.pack.items = [15, 21]; t.end("out"); ok("getting out pays for what was asked for", t.kept["money"] == 19 and t.stashed() == [("Relic", 1)] and T.Trip(f).kept == t.kept); t.kept["stash"].update({"Medkit": 1, "Flask of ichor": 2}); ok("selling the lot leaves your belt things and what is wanted", t.sell_all([False, True, False, False]) == 160 and t.kept["money"] == 179 and set(t.kept["stash"]) == {"Medkit", "Flask of ichor"}); t.kept["belt"][1] = 0; ok("things come out onto your belt, and go back", t.take_out("Medkit") and t.kept["belt"][1] == 1 and not t.take_out("Flask of ichor") and t.put_away(1) and t.kept["stash"]["Medkit"] == 1 and not t.put_away(1)); t.begin([False, True, False, False]); t.end("out"); ok("what was in the stash counts when somebody asks for it", t.kept["money"] == 179 + 91 and set(t.kept["stash"]) == {"Medkit"}); t.kept["money"] = 179; t.kept["trips"] = 1
    ok("the shops", t.buy("bandage") == "bought" and t.buy("pack") == "bought" and t.kept["room"] == 16 and t.kept["money"] == 131); t.begin([False] * 4); t.pack.items = [21]; was = t.kept["bandages"]; r = t.end("dead"); ok("dying loses what you carried, not your money", t.kept["money"] == 131 and t.kept["room"] == 12 and t.kept["bandages"] == 0 and r["rows"] == [(21, 1)]); ok("ending twice counts once", t.end("out") is r and t.kept["trips"] == 2)
    t.kept["money"] = 3; ok("no credit", t.buy("bandage") == "poor"); open(f, "w").write("{broken"); ok("a spoiled save starts again", dict(T.Trip(f).kept, wanted="") == T.START)
    a, sig = (10., 0., 0.), (30., 0., 4.); w = T.Train(a, 1.3, sig, 1.5); ok("the train is called from the lever, not the platform", w.can_call(sig) and not w.can_call(a) and w.mark == sig)
    def ride(w, where):
        """where(seconds): where you stand. What was said, with the time, and what was heard."""
        w.call(); said, heard = [], []
        for k in range(900):
            q, h = w.tick(.1, where(k * .1)); said += [(round(k * .1), q)] if q else []; heard += [x[0] for x in h]
            if q == "out" or w.state == "idle": break
        return said, heard
    said, heard = ride(w, lambda t: a); ok("it leaves when it leaves, with you in it", [q for _, q in said] == ["here", "leaving", "out"] and [abs(t - x) <= 1 for (t, _), x in zip(said, (40, 65, 70))] == [True] * 3, str(said)); ok("everybody hears it", heard == ["answer", "whistle", "brakes", "steam", "steam", "steam", "warning", "steam"], str(heard))
    w = T.Train(a, 1.3, sig, 1.5); said, heard = ride(w, lambda t: a if t < 60 else sig); ok("stepping off again loses it", [q for _, q in said] == ["here", "leaving"] and w.state == "idle" and w.call(), str(said))
    for w in T.ways():
        if isinstance(w, T.Train): ok("the carriage and its lever can be walked to", any(w.can_call(m.at[k]) for k in m.main) and any(math.dist(w.at, m.at[k]) < 3.5 for k in m.main)); continue
        if not hasattr(w, "call"): ok(w.name + " can be walked to", any(w.by(m.at[k]) for k in m.main)); continue   # a grate to open and a ladder to climb: nothing to call
        ok(w.name + " can be walked to", any(w.by(m.at[k]) for k in m.main)); said = []; w.call(); ok(w.name + " can only be called once", not w.call())
        for k in range(1000):
            q = w.tick(.1, w.at); said += [(round(k * .1), q)] if q else []
            if q == "out": break
        ok(w.name + " comes, and takes you", [q for _, q in said] == ["here", "out"] and abs(said[0][0] - w.COMES) < 2, str(said)) if not isinstance(w, T.Lift) else ok(w.name + " comes, counts five and carries you up", [q for _, q in said] == ["here", "leaving", "out"] and all(abs(x[0] - y) < 2 for x, y in zip(said, (w.COMES, w.COMES + 5, w.COMES + 5 + w.RIDE))), str(said)); w = [x for x in T.ways() if x.name == w.name][0]; w.call(); said = [w.tick(.1, (0, 0, 0)) for _ in range(1000)]; ok(w.name + " leaves without you, and can be called again", [q for q in said if q] == ["here", "gone"] and w.call())
    # looting: what goes where, and two people at the same crate
    import haul as HA, haul_screen as HS, loop_layout as LL, belt as B
    I = L.NAMES.index; who = lambda room=12.: types.SimpleNamespace(pack=L.Pack(room), bandages=0, belt=[0] * len(B.THINGS)); box = L.Spot("crate", (0, 0, 0), 0, 1., 1., [I("Sack of flour"), L.BANDAGE, B.FIRST + B.KEY, I("Gold sovereign")]); a, b = who(), who()
    ok("a bandage goes in your pocket and a key on your belt", HA.take(box, a, L.BANDAGE) == HA.take(box, a, B.FIRST + B.KEY) == HA.TOOK and a.bandages == 1 and a.belt[B.KEY] == 1 and not a.pack.items)
    floor = L.Spot(L.LEFT, (0, 0, 0), 0, 1., 1., []); one, two = HS.Screen(box, a, floor), HS.Screen(box, b, floor); ok("two people see the same things", one.rows[0] == two.rows[0] and len(one.rows[0]) == 2); HA.take(box, a, I("Gold sovereign")); ok("the first to take it has it, and the other is told", HA.take(box, b, I("Gold sovereign")) == HA.GONE and not b.pack.items); two.tick(.03, (0, 0)); ok("and sees it go", len(two.rows[0]) == 1)
    ok("your belt can be put in the box too", HA.put(box, a, B.FIRST + B.KEY, HA.POCKET) == HA.TOOK and a.belt[B.KEY] == 0 and HA.put(box, a, B.FIRST + B.KEY, HA.POCKET) == HA.GONE)
    r_ = random.Random(3); everything = lambda *q: sorted(sum((list(c.pack.items) + [L.BANDAGE] * c.bandages + [B.FIRST + k for k, n_ in enumerate(c.belt) for _ in range(n_)] for c in q), list(box.inside) + floor.inside)); box.inside += [r_.randrange(B.FIRST) for _ in range(40)]; had, fits = everything(a, b), True
    for _ in range(6000):
        w = r_.choice((one, two)); w.x, w.y = r_.choice(LL.HAUL_X + (-.7, .7)) + r_.uniform(-.18, .18), r_.choice((LL.haul_y(r_.randrange(LL.HAUL)), LL.tool_at(r_.randrange(8))[1], -.42)); w.tick(.2, (0, 0), r_.random() < .6, number=r_.choice((None,) * 9 + (0,)), everything=r_.random() < .02); fits = fits and w.trip.pack.used <= w.trip.pack.room + .001 and w.trip.bandages <= T.CARRY and all(n_ <= m_ for n_, m_ in zip(w.trip.belt, B.MOST))
        [w.card(c[0]) for c in LL.CARDS if c[0].startswith("Haul") and not c[0].startswith("HaulCap")]
    ok("nothing is lost, copied or squeezed in, however you click and drag", everything(a, b) == had and fits); ok("a long list can be reached to the end", (lambda w: ([(setattr(w, "x", LL.HAUL_X[0]), setattr(w, "y", LL.haul_y(LL.HAUL - 1)), w.tick(.2, (0, 0))) for _ in range(60)], w.first[0] == max(0, len(w.rows[0]) - LL.HAUL))[1])(HS.Screen(L.Spot("crate", (0, 0, 0), 0, 1., 1., list(range(B.FIRST))), who())))
    def pull(w, frm, to): (w.x, w.y) = frm; w.tick(.03, (0, 0), True); (w.x, w.y) = to; w.tick(.03, (0, 0), True); lifted = w.card("HaulDrag")[0]; did = w.tick(.03, (0, 0), False); return did, lifted
    row = lambda k, i=0: (LL.HAUL_X[k], LL.haul_y(i)); tile = lambda n_: LL.tool_at([t_[1] for t_ in LL.TOOLS].index(n_)); off = (.1, -.44)
    c = who(); box = L.Spot("crate", (0, 0, 0), 0, 1., 1., [I("Relic"), I("Tin of beef"), B.FIRST + B.TONIC]); floor = L.Spot(L.LEFT, (0, 0, 0), 0, 1., 1., []); w = HS.Screen(box, c, floor)
    ok("drag a thing into your pack and its picture comes with the pointer", pull(w, row(0), row(1, 5)) == ("took", True) and c.pack.items == [I("Relic")]); ok("and back again", pull(w, row(1), row(0, 5)) == ("put", True) and not c.pack.items and I("Relic") in box.inside)
    ok("let go where you took hold of it and nothing moves", pull(w, row(0), row(0, 4))[0] is None and len(box.inside) == 3); ok("drag it off the edge and it is on the ground, though it was never yours", pull(w, row(0), off) == ("dropped", True) and floor.inside == [I("Relic")] and I("Relic") not in box.inside)
    w.x, w.y = row(0, w.rows[0].index((B.FIRST + B.TONIC, 1, None))); w.tick(.03, (0, 0), True); w.tick(.03, (0, 0), False); ok("a click still moves a thing across, and a tonic goes on your belt", c.belt[B.TONIC] == 1 and w.tools[6][2] == 1)
    ok("drag it off your belt into your pack", pull(w, tile("Tonics"), row(1, 3))[0] == "put" and c.belt[B.TONIC] == 0 and c.pack.items == [B.FIRST + B.TONIC]); ok("and back", pull(w, row(1), tile("Keys"))[0] == "put" and c.belt[B.TONIC] == 1 and not c.pack.items); ok("your knife stays with you", pull(w, tile("Blade"), off) == (None, False) and w.says == "Keep")
    w = HS.Screen(floor, c, floor); c.pack.items = [I("Tin of beef")]; w.tick(.03, (0, 0)); ok("with only your pack open the ground is on the left, and a number drops a thing", w.only and w.rows[0] == [(I("Relic"), 1, None)] and w.tick(.03, (0, 0), number=0) == "dropped" and sorted(floor.inside) == sorted([I("Relic"), I("Tin of beef")])); c.pack.room = .2; ok("no room for it is said, not done", pull(w, row(0), row(1))[0] == "full" and len(floor.inside) == 2 and w.says == "Room")
    import item_art as IA; bare = [t_ for t_ in LL.ICONS if not os.path.exists(IA.path(t_)) and not any(getattr(q_, "deed", None) and q_.thing == t_ for q_ in LL.quests.QUESTS)]; ok("there is a picture of everything you can carry", not bare, str(bare))
    import hud_layout as HL                                             # the display: all of it on the screen, on any shape of screen, and the pieces along the bottom clear of one another
    cards = {c[0]: c for c in HL.CARDS}; ok("there is a picture for every card, and none that Unreal won't take", not (bad := [c[1] for c in HL.CARDS if not os.path.exists(f := os.path.join(ROOT, "Art", "Hud", "T_Hud_%s.png" % c[1])) or max(struct.unpack(">II", open(f, "rb").read(24)[16:])) > 16384]), str(bad))
    low = ["Colours", "Eye", "Slots", "Bandages", "Ammo", "AlsoAmmo", "Plate", "Other", "Blood", "WindBack", "Air"] + LL.BELT + LL.SHELF + ["MateFace%d" % i for i in range(LL.MATES)]; right = ["Place", "Purse"] + ["Job%d" % i for i in range(LL.JOBS)] + ["Found%d" % i for i in range(LL.FOUND)] + ["Plate"]
    for shape in (4 / 3., 16 / 9., 21 / 9.):
        box = {k: (x - w / 2, y - h / 2, x + w / 2, y + h / 2) for k in {*low, *right, "Vitals", "Compass", "MateName0"} | {c for c in cards if c.startswith("Cap") and c != "Cap8"} for x, y, w, h in [HL.on_screen(cards[k], shift=(-LL.SECOND, 0.) if k in ("Knife", "Cap7") else (0., 0.), aspect=shape)]}   # (the blade where it is with two pistols)
        out = [k for k, b in box.items() if b[0] < -shape / 2 or b[2] > shape / 2 or b[1] < -.5 or b[3] > .5]; ok("the display fits a %.2f screen" % shape, not out, str(out))
        over = [(a, b) for names in (low, right) for i, a in enumerate(names) for b in names[i + 1:] if min(box[a][2], box[b][2]) - max(box[a][0], box[b][0]) > .0005 and min(box[a][3], box[b][3]) - max(box[a][1], box[b][1]) > .0005]; ok("and nothing along the bottom or down the right covers anything else", not over, str(over))
        ok("your health is in the middle at the bottom, what you can use at the left and guns at the right", abs(sum(box["Blood"][::2])) < 1e-6 and box["Blood"][3] < -.4 and box["Key"][2] < box["Slots"][0] and box["Colours"][2] < box["Knife"][0])
    print(n[0], "checks,", n[1], "failed"); sys.exit(bool(n[1]))
