"""Plays the game without Unreal: the Hollowed on the real map, being shot, loot, the pack, the ways out and the money.
  python3 Scripts/test_loop.py          (about half a minute)"""
import math, os, random, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "Content", "Python"))
import guns as G, hollowed as H, loot as L, sound_map as SM, trip as T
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
    load_ = lambda g: g["holds"] if g.get("together") else g["pellets"]; need = {k: (math.ceil(H.HEALTH / (load_(g) * H.damage(g, 5., 1.1))), math.ceil(H.HEALTH / (load_(g) * H.damage(g, 5., 1.6)))) for k, g in G.GUNS.items()}; print("      shots to drop one at 5 m, (body, head):", need)
    ok("every gun can kill one with what it holds and one more load", all(a <= 2 * G.GUNS[k]["holds"] and b <= a for k, (a, b) in need.items()))
    slow = {k: g["clips"]["load"]["time"] for k, g in G.GUNS.items()}; print("      seconds to load:", {k: round(v, 1) for k, v in sorted(slow.items(), key=lambda q: q[1])}); quick = sorted(slow, key=slow.get)[:2]
    ok("the harmonica and the constable's revolver load quickest and hit softest", sorted(quick) == ["Harmonica", "Revolver"] and max(G.GUNS[k]["damage"] for k in quick) < min(g["damage"] for k, g in G.GUNS.items() if k not in quick and g["pellets"] == 1)); blast = {k: load_(g) * g["damage"] for k, g in G.GUNS.items()}; ok("the volley gun is slowest to load and hits hardest", max(slow, key=slow.get) == max(blast, key=blast.get) == "Volley")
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
    # loot
    spots = L.spots(os.path.join(ROOT, "Art", "lantern_row.tsv"), m); ok("plenty to search", len(spots) > 90, str(len(spots))); values = []
    for s in range(200):
        r = random.Random(s); L.fill(spots, [True] * 4, r); inside = [i for q in spots for i in q.inside]; values.append(sum(L.WORTH[i] for i in inside))
        if any(inside.count(i) < k for i, k, _, _ in L.REQUESTS): ok("what you were asked for is down there", False, str(s))
        if any(not L.WHERE[i] & q.where for q in spots for i in q.inside): ok("things are where they belong", False, str(s))
    ok("a trip is worth making", 800 < min(values) and max(values) < 5000, f"{min(values)} to {max(values)} shillings down there")
    p = L.Pack(); got = 0
    while p.add(L.NAMES.index("Bag of salt")): got += 1
    ok("a pack fills up", got == 12); p.items.pop(); ok("and takes more once you leave something", p.add(0)); paid, sold, thanks, met = L.settle([15, 30, 30, 30, 0], [True, True, True, False]); ok("requests are paid and the rest is sold", (paid, sold, thanks, met) == (110, 34, 8, [0, 1]), str((paid, sold, thanks, met)))
    # the trip
    f = os.path.join(tempfile.mkdtemp(), "Saved", "Delver.json"); t = T.Trip(f); t.begin([True] * 4); t.pack.items = [15, 21]; t.end("out"); ok("getting out pays", t.kept["money"] == 179 and T.Trip(f).kept["money"] == 179)
    ok("the shops", t.buy("bandage") == "bought" and t.buy("pack") == "bought" and t.kept["room"] == 16 and t.kept["money"] == 131); t.begin([False] * 4); t.pack.items = [21]; was = t.kept["bandages"]; r = t.end("dead"); ok("dying loses what you carried, not your money", t.kept["money"] == 131 and t.kept["room"] == 12 and t.kept["bandages"] == 0 and r["rows"] == [(21, 1)]); ok("ending twice counts once", t.end("out") is r and t.kept["trips"] == 2)
    t.kept["money"] = 3; ok("no credit", t.buy("bandage") == "poor"); open(f, "w").write("{broken"); ok("a spoiled save starts again", T.Trip(f).kept == T.START)
    for w in T.ways():
        ok(w.name + " can be walked to", any(w.by(m.at[k]) for k in m.main)); said = []; w.call(); ok(w.name + " can only be called once", not w.call())
        for k in range(1000):
            q = w.tick(.1, w.at); said += [(round(k * .1), q)] if q else []
            if q == "out": break
        ok(w.name + " comes, and takes you", [q for _, q in said] == ["here", "out"] and 24 < said[0][0] < 26, str(said)); w = [x for x in T.ways() if x.name == w.name][0]; w.call(); said = [w.tick(.1, (0, 0, 0)) for _ in range(700)]; ok(w.name + " leaves without you, and can be called again", [q for q in said if q] == ["here", "gone"] and w.call())
    print(n[0], "checks,", n[1], "failed"); sys.exit(bool(n[1]))
