"""What can be found lying about, over many trips: how often, where, and that it is never the same.  python3 Scripts/test_finds.py"""
import collections, math, os, random, sys, types
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(ROOT, "Content", "Python"), os.path.join(ROOT, "Scripts")]
import test_play as P, finds as F, belt as B, loot as L, guns as G, trip as T, haul as HA
from test_loop import load, now
BO, n = P.LOOP.BO, [0, 0]
def ok(name, good, note=""): n[0] += 1; n[1] += not good; print(("ok    " if good else "FAIL  ") + name, "" if good else note)
m = load(); now(L.parts(m)); places = L.spots(os.path.join(ROOT, "Art", "lantern_row.tsv"), m); TOPS = [s for s in places if s.kind in F.ON]
class World:
    things = None
    """Tables are a metre and a half long and 80 cm high; everything else is flat floor."""
    def line_to(self, a, b):
        on = next((s for s in near if math.hypot(s.at[0] - a[0], s.at[1] - a[1]) < .8 and abs(s.at[2] - b[2]) < 1.), None); z = on.at[2] + .8 if on else self.z
        return [0] * 5 + [P.V(a[0] * 100, a[1] * 100, z * 100), 0, P.V(0, 0, 1)] if b[2] <= z <= a[2] else None
    def stand_at(self, a, at, yaw): a.at = at
lying, blades, inside, where, high, crates, near = collections.Counter(), collections.Counter(), collections.Counter(), set(), 0, [0, 0], []
TRIPS = 300
for k in range(TRIPS):
    r = random.Random(k); which = r.choice(BO.ALL); L.fill(places, [True] * 4, r); B.scatter(places, r); hoard = BO.hoard(places, r, which); w = World(); f = F.Finds(w, {q: [types.SimpleNamespace(set_actor_hidden_in_game=lambda v: None) for _ in range(c)] for q, c in F.MODELS})
    flat = f.flat
    def placed(at, half, r, up=1.5, least=0.):
        near[:] = [s for s in TOPS if math.dist(s.at, at) < 3.] if least else []; w.z = at[2]; return flat(at, half, r, up, least)
    f.flat = placed; now(f.place(m, places, r, hoard)); guns = [x for x in f.all if x.gun]; mel = [x for x in f.all if not x.gun]; lying[len(guns)] += 1; high += any(x.at[2] > 25 for x in guns)
    where |= {(x.what, round(x.at[0]), round(x.at[1])) for x in guns}; blades[len(mel)] += 1; inside[sum(i - B.FIRST in B.MELEE for s in places for i in s.inside)] += 1
    assert hoard and all(1.4 < math.dist(x.at, hoard) < 6.5 for x in mel), (which.kind, hoard, [x.at for x in mel]); assert len({x.what for x in guns}) == len(guns) or any(x.at[2] > 25 for x in guns)
    c = [s for s in places if s.kind == "crate" and not s.locked]; crates[0] += len(c); crates[1] += sum(any(i in B.IN_CRATES for i in s.inside) for s in c)
print("      guns lying about on a trip:", dict(sorted(lying.items())), "  up in the belfry: %d of %d" % (high, TRIPS), "\n      by the big one:", dict(blades), "  in something to search:", dict(inside), "\n      crates with dynamite or healing in: %d%% of about %d" % (100 * crates[1] / crates[0], crates[0] / TRIPS))
mean = sum(a * b for a, b in lying.items()) / TRIPS
ok("a gun or so each trip, and often none", .7 < mean < 1.4 and lying[0] > .15 * TRIPS and max(lying) <= 3, str(mean)); ok("somewhere different", len(where) > 60, str(len(where))); ok("sometimes one in the belfry", .15 < high / TRIPS < .35, str(high)); ok("a melee weapon by the big one more often than not", .5 < blades[1] / TRIPS < .7, str(blades)); ok("and now and then one elsewhere", .25 < inside[1] / TRIPS < .45 and max(inside) == 1, str(inside))
ok("a fair few crates have dynamite or healing in", .2 < crates[1] / crates[0] < .45, str(crates)); ok("nobody sells them", not any(g in T.SOLD or g in T.ISSUE for g in G.FOUND) and not {B.SABRE, B.SLEDGE, B.AXE, B.KATANA} & set(B.SHOP))
t = T.Trip("/nowhere/x.json"); t.begin([False] * 4); t.belt[B.AXE] = 1; box = types.SimpleNamespace(inside=[B.FIRST + B.SABRE]); ok("a second one goes in your pack", HA.place(t, B.FIRST + B.SABRE) == HA.PACK and HA.take(box, t, B.FIRST + B.SABRE) == HA.TOOK and t.belt[B.SABRE] == 0)
for i, b in B.MELEE.items(): ok(b.name + " has all it needs", b.name in B.GRIP and b.name in B.MOVES and "tips" in B.MOVES[b.name] and all(len(x) == 2 and all(math.isfinite(v) for v in x[1]) for x in B.MOVES[b.name]["tips"]) and B.MOVES[b.name]["hits"] < B.MOVES[b.name]["time"] and any(math.ceil(130 / b.harm) == c for c in (1, 2)))
missing = [q for q, _ in F.MODELS if not os.path.exists(os.path.join(ROOT, "Art", "Held", "SM_Find_%s.fbx" % q))] + [q for q in G.meshes().values() if not any(os.path.exists(os.path.join(ROOT, "Art", d, "SM_%s.fbx" % q)) for d in ("Weapons", "Held"))]; ok("every model is there", not missing, str(missing))
print(n[0], "checks,", n[1], "failed"); sys.exit(bool(n[1]))
