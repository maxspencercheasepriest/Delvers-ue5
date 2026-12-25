"""Where a trip starts, tried many times: the places Deploy puts you, and where the Hollowed are.  python3 Scripts/test_arrivals.py [MAP.png draws them]"""
import collections, math, os, random, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(ROOT, "Content", "Python"), os.path.join(ROOT, "Scripts")]
import arrivals as A, districts as D, loot as L, trip as T, test_play as P
from test_loop import load, now
LOOP, n = P.LOOP, [0, 0]
def ok(name, good, note=""): n[0] += 1; n[1] += not good; print(("ok    " if good else "FAIL  ") + name, "" if good else note)
m = load(); now(L.parts(m)); S = A.places(); main = m.main; ways = [w for w in T.ways()]
parts = {LOOP.OLD: [q for k, some in m.parts.items() if k not in LOOP.NOT_OLD for q in some], **m.parts}
def steps(a, goal):
    """How far it is on foot, in m."""
    import heapq
    best, todo = {a: 0.}, [(0., a)]
    while todo:
        d, i = heapq.heappop(todo)
        if i in goal: return d
        if d > best[i]: continue
        for j, w in m.walk[i]:
            if d + w < best.get(j, 1e9): best[j] = d + w; heapq.heappush(todo, (d + w, j))
ok("there are enough places to start", len(S) >= 10 and len({s[0] for s in S}) == len(S), str(len(S)))
exits = {i for w in ways for i in (m.nearest(w.at, main=True),) if i is not None}; far = {}
for name, at, yaw in S:
    i = m.nearest(at, main=True); ok(name + ": there is floor there, and it joins the rest", i is not None and math.dist(m.at[i], at) < .9, str((at, i and m.at[i])))
    ok(name + ": it isn't in the river or the ichor", all(m.under[j] != P.H.SM.ICHOR for j in (i,)))
    round_ = [j for j in main if math.dist(m.at[j], at) < 1.6]; ok(name + ": there is room to stand", len(round_) >= 6, str(len(round_)))
    far[name] = steps(i, exits); ok(name + ": a way out is a walk, but not a trek", 35 < far[name] < 420, str(far[name]))
ok("no two are close together", min(math.dist(a[1], b[1]) for a in S for b in S if a is not b) > 40, str(min((math.dist(a[1], b[1]), a[0], b[0]) for a in S for b in S if a is not b)))
r, last, had = random.Random(1), None, []
for _ in range(600): last = A.choose(r, last)[0]; had.append(last)
c = collections.Counter(had); ok("they all come up, about as often as each other", len(c) == len(S) and max(c.values()) < 2.2 * min(c.values()), str(c)); ok("never the same one twice running", all(a != b for a, b in zip(had, had[1:])))
ok("with only one it is always that", A.choose(r, "a", [("a", 0, 0)])[0] == "a")
bodies, trips = [i for i in range(L.BODIES) if i != P.LOOP.BO.BODY], []
for t in range(200):
    me = S[t % len(S)][1]; trips.append((me, now(A.spread(bodies, LOOP.USUAL, parts, m.at, me, random.Random(t), LOOP.ALWAYS))))
ok("all of them are somewhere", all(len(s) == len(bodies) for _, s in trips), str(min(len(s) for _, s in trips))); ok("as many as an ordinary trip has", sum(LOOP.USUAL.values()) == len(bodies), str((sum(LOOP.USUAL.values()), len(bodies))))
ok("never close to you", min(math.dist(p, me) for me, s in trips for p in s.values()) >= A.CLEAR); ok("somewhere different every trip", len({tuple(sorted(s.items())) for _, s in trips}) == len(trips))
group = lambda p: LOOP.OLD if L.place(*p) not in LOOP.NOT_OLD else L.place(*p); counts = {k: [sum(group(p) == k for p in s.values()) for _, s in trips] for k in LOOP.USUAL}
ok("some trips a district is busy and some it is nearly empty", all(min(v) <= max(1, q // 3, LOOP.ALWAYS.get(k, 0)) and max(v) > q for (k, v), q in zip(counts.items(), LOOP.USUAL.values()) if q > 1 and k not in LOOP.ALWAYS), str({k: (min(v), max(v)) for k, v in counts.items()}))
ok("and on the whole each has its share", all(.55 * q < sum(v) / len(v) < 1.6 * q for (k, v), q in zip(counts.items(), LOOP.USUAL.values())), str({k: (round(sum(v) / len(v), 1), LOOP.USUAL[k]) for k, v in counts.items()}))
pairs = [any(math.dist(p, q) < 8 for j, q in s.items() if j != i) for _, s in trips for i, p in s.items()]; ok("some keep together, most don't", .1 < sum(pairs) / len(pairs) < .6, str(sum(pairs) / len(pairs)))
ok("the back way into the strongroom is never empty", all(sum(group(p) == k for p in s.values()) >= v for _, s in trips for k, v in LOOP.ALWAYS.items()))
print("walk to the nearest way out:", {k: round(v) for k, v in far.items()}); print(n[0], "checks,", n[1], "failed")
if len(sys.argv) > 1:
    from PIL import Image, ImageDraw, ImageFont
    K = 3; F = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", s); X, Y = -150, -80; W, H = 780 * K, 640 * K; im = Image.new("RGB", (W, H), (14, 13, 12)); d = ImageDraw.Draw(im); at = lambda p: ((p[0] - X) * K, (p[1] - Y) * K)
    for i in main: x, y = at(m.at[i]); d.rectangle((x - 2, y - 2, x + 1, y + 1), fill=(66, 58, 48))
    for t, c in ((0, (214, 60, 44)), (1, (90, 140, 200))):
        for p in trips[t][1].values(): x, y = at(p); d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=c, outline=(10, 8, 8))
    for w in ways: x, y = at(w.at); d.rectangle((x - 9, y - 9, x + 9, y + 9), fill=(230, 226, 214), outline=(10, 8, 8), width=2)
    for name, p, yaw in S: x, y = at(p); d.polygon([(x, y - 15), (x + 15, y), (x, y + 15), (x - 15, y)], fill=(232, 178, 74), outline=(10, 8, 8)); d.text((x + 20, y - 12), name, font=F(22), fill=(240, 205, 130), stroke_width=4, stroke_fill=(14, 13, 12))
    for k, (c, s) in enumerate((((232, 178, 74), "Where you can start"), ((230, 226, 214), "Ways out"), ((214, 60, 44), "The Hollowed on one trip"), ((90, 140, 200), "The Hollowed on another"))): d.ellipse((60, H - 220 + 46 * k, 82, H - 198 + 46 * k), fill=c); d.text((100, H - 224 + 46 * k), s, font=F(26), fill=(220, 210, 190))
    im.save(sys.argv[1], quality=92)
sys.exit(bool(n[1]))
