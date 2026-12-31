"""The three factions: standing, colours, what each unlock does, the twelve jobs, and the menu's screen for them, played on test_play.py's stand-in for Unreal.
  python3 Scripts/test_factions.py"""
import json, math, os, random, sys, tempfile, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_play as P
from test_play import ok, run, put, down, level, g, clear, T, Q, L, B, G, H, ML, LOOP, HOME
import factions as FA, sound_map as SM
W = P.W; LL = LOOP.LL
def trip(): return T.Trip(os.path.join(tempfile.mkdtemp(), "Saved", "Delver.json"))
KEYS = [u[0] for f in FA.ALL.values() for u in f.unlocks]
def taught(t, who="baker"):
    """As if the mystic had taught them everything the factions have."""
    t.who = t.who or who
    for n in T.HIRE: t.person(n)["perks"] = list(KEYS)
    return t
jobs = {s: [i for i, q in enumerate(Q.QUESTS) if q.side == s] for s in FA.IDS}
if __name__ == "__main__":
    ok("four jobs each, and all of them open everything", all(len(j) == 4 and sum(Q.QUESTS[i].thanks for i in j) >= FA.NEEDS[-1] for j in jobs.values())); ok("the first job opens the first thing", all(Q.QUESTS[j[0]].thanks >= FA.NEEDS[0] for j in jobs.values()))
    ok("they want different things, and all of them can be found", len({n for f in FA.ALL.values() for n, _ in f.wants}) == 9 and all(L.WHERE[L.NAMES.index(n)] for f in FA.ALL.values() for n, _ in f.wants)); ok("no unlock is in two", len({u[0] for f in FA.ALL.values() for u in f.unlocks}) == 9)
    ok("the older jobs are where old saves expect them", [q.thing for q in Q.QUESTS[:13]][::12] == ["Brown suitcase", "Ichor sample"] and all(not q.side for q in Q.QUESTS[:13]) and len(Q.QUESTS) == 25)
    # standing and colours
    t = taught(trip()); k = t.kept; ok("you start as nobody's", t.perks == set() and k["colours"] == ""); t.please("snuffers", 26); ok("standing does nothing without the colours", t.perks == set()); t.wear("snuffers"); ok("with them on it does", t.perks == {"soles", "coat"}); t.wear("battery"); t.wear("snuffers"); t.person("baker")["perks"] = ["coat"]; ok("only what the mystic has taught them", t.perks == {"coat"}); taught(t); t.wear("battery"); ok("one faction's at a time", t.perks == set() and k["colours"] == "battery")
    t.wear("battery"); ok("and they come off again", k["colours"] == ""); k["stash"]["Lathe tool"] = 1; had = k["money"]; ok("they take what they want", t.give("battery", "Lathe tool") and k["standing"]["battery"] == 2 and "Lathe tool" not in k["stash"] and k["money"] == had); ok("not what they don't, nor what you haven't got", not t.give("battery", "Relic") and not t.give("battery", "Lathe tool"))
    t.please("snuffers", 500); again = T.Trip(t.path).kept; t.wear("terriers"); again = T.Trip(t.path).kept; ok("all of it is kept", again == k and k["standing"]["snuffers"] == FA.MOST, str(again)); old = json.load(open(t.path)); [old.pop(q) for q in ("standing", "colours")]; old["quests"] = [3] * 13; json.dump(old, open(t.path, "w")); new = T.Trip(t.path).kept
    ok("a save from before the factions still works", new["standing"] == {} and new["colours"] == "" and new["quests"] == [3] * 13 + [0] * 12 and new["money"] == k["money"]); i = jobs["battery"][0]; r = k["renown"]; t.hand_over(i); ok("a faction's job pays money and standing, not reputation", k["standing"]["battery"] == 12 and k["renown"] == r and k["money"] == had + Q.QUESTS[i].pays)
    # what counts as done
    def did(i, worth=0, how="out", **what):
        t = trip(); t.agree(i); t.begin([False] * 4); [setattr(t.tally, a, b) for a, b in what.items()]; t.pack.items = [L.NAMES.index("Uncut diamond")] * worth; t.end(how); return t.kept["quests"][i] == Q.FOUND
    lamps, silent = jobs["snuffers"][1:3]; shot, big = jobs["battery"][1], jobs["battery"][3]; knifed, fast = jobs["terriers"][1:3]
    ok("six lamps, not five", did(lamps, lamps=set(range(6))) and not did(lamps, lamps=set(range(5)))); ok("and you have to get out", not did(lamps, how="dead", lamps=set(range(6)))); ok("silent means silent, and worth something", did(silent, 1) and not did(silent, 1, fired=1) and not did(silent, 0))
    ok("four shot, one big one, two knifed", did(shot, shot=4) and not did(shot, shot=3) and did(big, big=1) and not did(big) and did(knifed, stabbed=2) and not did(knifed, stabbed=1)); ok("eight minutes is eight minutes", did(fast, 1, clock=479.) and not did(fast, 1, clock=481.) and not did(fast, 0, clock=60.))
    # up in the square
    level("Surface"); W.asked = True; run(1); q = W.loop; k = W.trip.kept; ok("all eight are there", len(q.people) == 8 and not P.broke(), P.errors()); n = [list(map(float, l.split()[1:4])) for l in open(os.path.join(HOME, "Art", "surface_floor.tsv")) if l.split()[0] == "n"]
    ok("each faction's can be walked up to from every side", all(sum(math.hypot(a - f.at[0], -b - f.at[1]) < 1.7 and abs(c) < .3 for a, b, c in n) >= 8 for f in FA.ALL.values()), str([sum(math.hypot(a - f.at[0], -b - f.at[1]) < 1.7 for a, b, c in n) for f in FA.ALL.values()]))
    for s, f in FA.ALL.items():
        i = Q.FACTIONS + FA.IDS.index(s); put(f.at[0] - 1.4, f.at[1], 0.); run(.3); said = q.line; run(.1, "E"); run(.1); title = q.card("Title")[1][1]; run(.1, "E"); run(.1)
        ok("%s has a job for you" % f.who, said == "E   Talk to " + f.who and abs(title - LL.TITLES.index(f.who) / len(LL.TITLES)) < 1e-9 and k["quests"][jobs[s][0]] == Q.ASKED, str(said))
    # the menu
    k["stash"].update({"Bundle of letters": 2}); run(.1, "M"); run(.3); m = W.menu; m.do("choose"); m.do("go:factions"); m.dirty = True; run(.2); spots = lambda: {s[0] for s in m.now()["spots"]}
    ok("the screen opens", m.screen == "factions" and {"wear:" + s for s in FA.IDS} <= spots() and not P.broke(), P.errors()); ok("only what you have can be handed over", {s for s in spots() if s[:4] == "give"} == {"give:snuffers:0"}); m.do("give:snuffers:0"); ok("and it counts", k["standing"] == {"snuffers": 1} and k["stash"]["Bundle of letters"] == 1)
    m.do("wear:snuffers"); m.dirty = True; run(.1); ok("and you can put the colours on", k["colours"] == "snuffers"); full = dict(k, money=99999, standing={s: 99 for s in FA.IDS}, stash={n: 99 for f in FA.ALL.values() for n, _ in f.wants})
    ok("it all fits", len(ML.yours(m.screens, "factions", ML.faction(m.screens, full, True), G.ORDER, full)["cards"]) <= ML.CARDS and not [s for s in ML.faction(m.screens, full, True)["spots"] if s[0][:4] == "give"]); ok("every screen's bar leads there", all(any(s[0] == "go:factions" for s in v["spots"]) for n_, v in m.screens.items() if any(s[0] == "go:traders" for s in v["spots"])))
    ok("a picture for each", all(os.path.exists(os.path.join(HOME, "Art", "Menu", c[0] + ".png")) for n_, v in m.screens.items() for c in v["cards"])); run(.1, "M"); run(.3); ok("the shield shows whose you are", q.card("Colours")[0] and q.card("Colours")[1][1] == 0.)
    # down there, with everything the Snuffers have
    k["standing"], k["colours"] = {s: 60 for s in FA.IDS}, "snuffers"; k["quests"][:] = [0] * len(Q.QUESTS); taught(W.trip)
    for i in (*(j[0] for j in jobs.values()), lamps, shot, knifed, big): k["quests"][i] = Q.ASKED
    q = down(); quiet = lambda: [setattr(h.mind, "think", lambda *a, h=h: H.Intent(h.at)) for h in q.hunt.all]; quiet(); q.hunt.look = lambda *a: None
    ok("what was asked for is in the right districts, and nothing is laid out for the rest", set(q.goods) == {j[0] for j in jobs.values()} and [L.place(*q.goods[j[0]]) for j in jobs.values()] == [Q.QUESTS[j[0]].where for j in jobs.values()], str(q.goods)); ok("the menu won't change your colours down here", not {s for s in (run(.1, "M"), run(.2), W.menu.do("go:factions"), [x[0] for x in W.menu.now()["spots"]])[-1] if s[:4] in ("wear", "give")})
    W.menu.do("wear:battery"); ok("whatever you press", k["colours"] == "snuffers"); run(.1, "M"); run(.2); heard = []; real = q.hunt.noise; q.hunt.noise = lambda at, carry, by=None: heard.append(carry); W.held.bangs.append("Rifle"); put(20, 0, 0); clear(q); run(.05); ok("the rag hushes your guns, which still count as fired", max(heard) == LOOP.LOUD["Rifle"] * FA.RAG and q.trip.tally.fired == 1, str(heard))
    def steps(*keys): put(-3, .4, 0.); heard.clear(); run(3, "W", *keys); return max(heard)
    q.trip.pack.items = []; q.wind.left = 100.; soft, loud = steps(), steps("LeftShift"); k["colours"] = ""; plain, same = steps(), steps("LeftShift"); ok("felt soles, but not when you run", abs(soft / plain - FA.SOLES) < .02 and abs(loud - same) < 3.1, str((soft, plain, loud, same))); q.hunt.noise = real
    h = q.hunt.all[0]; h.at, h.yaw = (28., 0., 0.), math.pi; p = H.Prey(); p.at, p.gait, p.light = (20., 0., 0.), SM.WALK, .25; look = lambda: H.Hunt.look(q.hunt, h, p); a = look(); p.shade = FA.COAT; b = look(); ok("the coat hides you where you would have been seen", a and b is None, str((a, b))); k["colours"] = "snuffers"; run(.05); ok("and it is on you", q.prey.shade == FA.COAT)
    for n_, i in enumerate([i for i, l in enumerate(q.hunt.map.lamps) if l[2]][:6]):
        q.said = 0.; at = q.hunt.map.lamps[i][0]; q.dark.beside = lambda i=i: i; was = q.trip.tally.lamps.copy(); q.beside = lambda: None; put(20, 0, 0); q.hunt.map.lit[i] = True; run(.05); run(.05, "E"); run(.05); run(.05, "E"); run(.05); run(.05, "E"); run(.05)
        if n_ == 4: ok("the same lamp twice is one lamp", len(q.trip.tally.lamps) == 5 and lamps not in q.trip.deeds(), str(q.trip.tally.lamps))
    ok("six put out is the job done, and you are told", len(q.trip.tally.lamps) == 6 and q.trip.deeds() == [lamps] and q.line == LL.DEED and q.said > 0., str((q.trip.tally.lamps, q.line))); run(.1, "J"); run(.1); ok("the journal says so", ("Six lamps out", "Done. Get out alive") in [LL.NOTES[i] for i in q.notes], str([LL.NOTES[i] for i in q.notes])); run(.1, "J"); run(.1); del q.dark.beside, q.beside
    # the Battery's
    e = W.held; k["colours"] = "battery"; gun = types.SimpleNamespace(name="Rifle"); one = h; boss = q.boss; boss.at = (28., 0., 0.); took = lambda: (setattr(boss, "health", 500.), q.bullet(gun, boss, (28., 0., 1.2), 8.), 500. - boss.health)[-1]; hot = took(); k["colours"] = ""; ok("hot loads tell on the big ones", abs(hot / took() - FA.HOT) < .01, str(hot))
    for h in [h for h in q.hunt.all if not h.boss][:4]: h.at, h.health = (28., 0., 0.), 1.; q.bullet(gun, h, (28., 0., 1.1), 8.)
    ok("four shot dead", shot in q.trip.deeds() and q.trip.tally.shot == 4 and big not in q.trip.deeds()); boss.health = 1.; q.bullet(gun, boss, (28., 0., 1.2), 8.); ok("and a big one", big in q.trip.deeds())
    def loads(): e.name = e.want = "Rifle"; e.up = 1.; e.guns["Rifle"].update(loaded=0, spare=20); e.clip = None; run(.1, "R"); n = 0; return next((k_ for k_ in range(200) if (run(1 / 30.), e.loaded)[1]), 999)
    put(20, 0, 0); k["colours"] = ""; slow = loads(); k["colours"] = "battery"; quick = loads(); ok("the drill loads faster", abs(slow / quick - FA.DRILL) < .12, str((slow, quick)))
    # the Terriers'
    k["colours"] = "terriers"; e.order = ["Rifle", "Revolver"]; q.wind.left, q.wind.blown, e.clip = 100., False, None; put(-3, .4, 0.); run(.1, "W", "LeftShift"); quick = g.pawn.props["max_walk_speed"]; ok("quick feet", abs(quick - P.I.SPRINT * FA.FEET) < .1, str(quick)); W2 = lambda: (setattr(q.wind, "left", 100.), setattr(q.wind, "blown", False), [q.wind.tick(.1, True, True) for _ in range(50)], q.wind.left)[-1]; a = W2(); k["colours"] = ""; run(.05); b = W2(); ok("good lungs", abs((100. - b) / (100. - a) - FA.LUNGS) < .02, str((a, b)))
    some = [h for h in q.hunt.all if not h.boss and h.alive][:2]; q.hunt.look = lambda *a: 1.2; k["colours"] = "terriers"
    def stab(h, sees): h.at, h.health, h.sees = (21.2, 0., 0.), 130., 1.2 if sees else None; g.look = P.Rot(); put(20, 0, 0); q.wind.left = 5.; q.hunt.look = (lambda *a: 1.2) if sees else (lambda *a: None); run(.1); run(.1, "V"); left = q.wind.left; run(1.2); return 130. - h.health, left
    q.trip.belt[B.SPEAR] = 0; a = stab(some[0], True); ok("the ratter's knife cuts deeper, tired or not", abs(a[0] - B.STAB_HARM * FA.KNIFE) < .1 and a[1] >= 5., str(a)); some[0].at = (0., 0., -50.); [stab(h, False) for h in some]; ok("two knifed", q.trip.tally.stabbed == 2 and knifed in q.trip.deeds() and not P.broke(), str(q.trip.tally.stabbed) + P.errors())
    # and home with it
    q.hunt.look = lambda *a: None; quiet(); q.trip.health = 100.; first = [j[0] for j in jobs.values()]; q.trip.pack.items = [Q.FIRST + i for i in first]; ok("the clock runs", 20. < q.trip.tally.clock < 400., f"{q.trip.tally.clock:.0f}"); w = q.ways[0]; w.call(); w.left = .1; put(*w.at); run(21.); run(1.5); q = W.loop; ok("carried out and done", all(k["quests"][i] == Q.FOUND for i in (*first, lamps, shot, big, knifed)), str(k["quests"])); run(.1, "E"); run(.1)
    k["standing"].clear(); f = FA.ALL["terriers"]; had = k["money"]; put(f.at[0] - 1.4, f.at[1], 0.); run(.3); run(.1, "E"); run(.1); run(.1, "E"); run(.1); ok("Nan Tully pays, and stands you higher", k["standing"] == {"terriers": 10} and k["money"] == had + Q.QUESTS[jobs["terriers"][0]].pays and q.trip.perks == {"lungs"}, str((k["standing"], k["money"] - had)))
    taught(W.trip); k["colours"] = "battery"; k["standing"]["battery"] = 10; q = down(); ok("deep pouches", W.held.guns["Rifle"]["spare"] == int(G.GUNS["Rifle"]["carry"] * FA.POUCHES) - 1 and all(v["spare"] <= 99 for v in W.held.guns.values()), str(W.held.guns["Rifle"])); ok("nothing fell over", not P.broke(), P.errors())
    print(P.n[0], "checks,", P.n[1], "failed"); sys.exit(bool(P.n[1]))
