"""The price on the big ones: who it is on, taking the proof, being smelt with it, and being paid. Real game code against the stand-in for Unreal in test_play.py.
  python3 Scripts/test_bounty.py"""
import math, os, random, sys, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_play import *
import test_play as TP, bounty as BT, boss as BO, words as WO
LOOP.BO.choose = TP.choose                                             # the game's own choice, not the Verger every time
LL = LOOP.LL
f = os.path.join(HOME, "Saved", "Bounty.json"); os.makedirs(os.path.dirname(f), exist_ok=True)
t = T.Trip(f)
ok("there is a price on one of them from the start", t.kept["wanted"] in BT.KINDS)
seen = set()
for k in range(60):
    was = t.kept["wanted"]; t.begin([False] * 4); t.end("dead"); seen.add(t.kept["wanted"])
ok("a different one, or the same, each trip: all three come up", seen == set(BT.KINDS))
ok("and it is kept, so starting the game again doesn't change it", all(T.Trip(f).kept["wanted"] == t.kept["wanted"] for _ in range(5)))
for kind in BT.KINDS:
    ok("the one with the price on it is the one down there: " + kind, all(BO.choose(random.Random(s), L.BIG, kind).kind == kind for s in range(9)))
    left = BO.remains((0., 0., 0.), random.Random(1), BO.KINDS[kind]); i = BT.proof(kind)
    ok("its proof is on its body", left.inside.count(i) == 1 and L.NAMES[i] == BT.ALL[kind][0])
    t = T.Trip(f + kind); t.begin([False] * 4); ok("and fits the smallest pack", t.pack.add(i)); had, rep = t.kept["money"], t.kept["renown"]; r = t.end("out")
    ok("bring it up and you are paid", t.kept["money"] == had + BT.price(kind) == had + r["paid"] and r["bounty"] == 1 and t.kept["renown"] == rep + BT.THANKS and not t.kept["stash"], str(t.kept))
    t.begin([False] * 4); t.pack.add(i); had = t.kept["money"]; r = t.end("dead"); ok("die with it and you are not", t.kept["money"] == had and not r["bounty"] and not r["paid"])
    t.begin([False] * 4, "scrapper"); t.pack.add(i); t.end("out"); ok("a Scrapper can earn it for you too", t.kept["money"] == had + BT.price(kind))

# ---- in the game
level("Surface"); W.asked = True; run(1); q = W.loop; k = W.trip.kept; k["wanted"] = "Turnkey"; put(-8, -2, 0.); q.said, q.told = 0., False; run(.3)
ok("up top you hear who it is on", q.line == BO.Turnkey.word and "400s" in q.line and q.line in LL.PROMPTS, str(q.line))
put(Q.PEOPLE[0][1][0] - 1.4, Q.PEOPLE[0][1][1], 0.); run(.3); ok("which gives way to whoever is in front of you", q.line == "E   Talk to Mrs Pell", str(q.line))
q.notes = q.jotted(); ok("it is first in your journal", LL.NOTES[q.notes[0]] == ("The Turnkey", "Worth 400s dead, in the Gaol tonight"), str(LL.NOTES[q.notes[0]]))
q = down(); ok("the Turnkey is the one down there", q and q.boss and q.boss.kind == "Turnkey" and not broke(), errors())
q.hunt.look = lambda *a: None; q.trip.health = 100.; z = q.boss; m = q.hunt.map
put(z.at[0] - 3., z.at[1], z.at[2]); ok("nothing to fetch while he is alive", not q.unclaimed()); z.health = 1.; z.foe = (z.at[0] - 9., z.at[1], z.at[2]); q.bullet(types.SimpleNamespace(name="Rifle"), z, (z.at[0], z.at[1], z.at[2] + 1.2), 5.); q.hunt.hurt(z, 9999.) and q.felled(z); clear(q); run(.7)
ok("he dies, and you are told what to take", not z.alive and q.line == BO.Turnkey.killed and "manacles" in q.line, str(q.line)); ok("the compass marks it", q.mark() is not None and math.dist(q.mark(), z.at) < 1. and q.card("Mark")[0]); ok("the journal says so", LL.NOTES[q.jotted()[0]][1].startswith("Dead"))
i = BT.proof("Turnkey"); s = next(s for s in q.spots if i in s.inside); q.trip.pack.items = []; put(s.at[0] - 1., s.at[1], s.at[2], 0.); q.said = 0.; run(.3); run(s.seconds + .4, "E"); run(.1); run(.1, "E"); run(.1)
ok("you take it off him", i in q.trip.pack.items, str(q.trip.pack.items)); run(.8); ok("and the mark goes", not q.unclaimed()); ok("the journal says to get it out", LL.NOTES[q.jotted()[0]] == ("Turnkey's manacles", "In your pack. Get it out for 400s"))
q.trip.health = 100.
near = sorted((n for n in m.main_list if 20. < math.dist(m.at[n], q.feet()) < 40.), key=lambda n: n)[0]; h = next(h for h in q.hunt.all if not h.boss); far_ = next(o for o in q.hunt.all if not o.boss and o is not h)
def quiet():
    h.at, far_.at = m.at[near], max((m.at[n] for n in m.main_list), key=lambda p: math.dist(p, q.feet())); [o.mind.go(H.WANDER, 0.) for o in (h, far_)]
quiet(); q.scent.left = .05; run(.1)
ok("they smell it on you, and come", q.line == WO.SMELL and h.mind.mood == H.INVESTIGATE and math.dist(h.mind.clue, q.feet()) < 2., str((q.line, h.mind.mood))); ok("but not from the other end of the city", far_.mind.mood != H.INVESTIGATE); ok("and again before long", BT.EVERY[0] - 1. < q.scent.left <= BT.EVERY[1], str(q.scent.left))
q.trip.pack.items = []; quiet(); q.scent.left = .05; run(1.); ok("without it they don't", h.mind.mood != H.INVESTIGATE and q.scent.left == .05)
q.trip.pack.items = [i]; q.hush = set(); run(.1); run(.1, "Tab"); run(.2); ok("your pack opens", q.haul and q.haul.only); run(.1, "One"); ok("you can put it down, and are told what that means", not q.trip.pack.items and q.line == WO.LEFT, str(q.line)); run(.8); ok("and the compass shows where it is", q.unclaimed()); run(.1, "Tab"); run(.1)
q.trip.pack.items = [i]; had = k["money"]; q.trip.end("out"); level("Surface"); run(1); q = W.loop
ok("back up top you are paid", k["money"] == had + 400 and W.trip.result["bounty"] == 1); ok("and the screen says what for", q.plain_card("Sub")[1] == LL.row(LL.PAID, len(LL.SUBS)) and q.rows == [(i, 1)] and q.total == 400, str(q.rows)); ok("nothing fell over", not broke(), errors())
print(n[0], "checks,", n[1], "failed"); shutil.rmtree(HOME, ignore_errors=True); sys.exit(bool(n[1]))
