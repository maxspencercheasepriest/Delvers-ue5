"""The spear you throw, the sword cane, the other blades and bear traps, against the same stand-in for Unreal as test_play.py.  python3 Scripts/test_melee.py"""
import json, math, os, sys, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_play as P
from test_play import B, G, H, LOOP, T, TU, Rot, V, W, ok, run, put, down, clear, level, errors, broke, g
import haul as HA, loot as L, loop_layout as LL, words as said

# ---- the rules by themselves
ok("only one thing to swing hangs on your belt to begin with", sum(B.START[i] for i in B.MELEE) == 1 and all(v <= m for v, m in zip(B.START, B.MOST)) and len(B.START) == len(B.THINGS))
for b in list(B.MELEE.values()) + [B.KNIFE]:
    m = B.MOVES[b.name]; ok(b.name + " has all it needs", b.name in B.GRIP and 0 < m["hits"] < m["time"] and all(len(v) == 6 for _, v in m["keys"]) and all(x[0] < y[0] for x, y in zip(m["keys"], m["keys"][1:])) and all(len(v) == 2 for _, v in m.get("tips", [])))
need = {b.name: math.ceil(H.HEALTH / b.harm) for b in B.MELEE.values()}; ok("each of them takes two or fewer", all(v <= 2 for v in need.values()) and B.THROWN >= H.HEALTH, str(need))
far = []
for pitch in (0., 10., 30.):
    q = B.Flung((0., 0., 1.6), (math.cos(math.radians(pitch)), 0., math.sin(math.radians(pitch)))); t = 0.
    while q.at[2] > 0 and q.tick(1 / 60., lambda a, b: None) is None: t += 1 / 60.
    far.append(q.at[0])
ok("thrown level it goes a fair way, and farther if you aim up", 10. < far[0] < 20. < far[2] < 50. and far[0] < far[1] < far[2], str([round(v, 1) for v in far]))
s = B.Snare((0., 0., 0.), 0.); ok("a foot has to come down in a trap", s.treads((-1., .1, 0.), (1., .1, 0.)) and not s.treads((-1., .7, 0.), (1., .7, 0.)) and not s.treads((-1., 0., 3.), (1., 0., 3.)) and s.treads((0., 0., 0.), (0., 0., 0.)))
ok("it needs level ground", B.level_for(lambda x, y, z: 0., (0, 0, 0)) == (0, 0, 0.) and B.level_for(lambda x, y, z: x * .5, (0, 0, 0)) is None and B.level_for(lambda x, y, z: None, (0, 0, 0)) is None and B.level_for(lambda x, y, z: -1., (0, 0, 0)) is None)

# ---- what you own
tmp = os.path.join(P.HOME, "Saved", "old.json"); os.makedirs(os.path.dirname(tmp), exist_ok=True)
json.dump({"belt": [1, 0, 1, 2, 0, 0, 0]}, open(tmp, "w")); k = T.read(tmp); ok("an older save gets a spear, two traps and a parasite to try", k["belt"] == [1, 0, 1, 2, 0, 0, 0, 1, 0, 2, 0, 0, 0, 1], str(k["belt"]))
json.dump({"belt": [1, 0, 1, 2, 1, 0, 0]}, open(tmp, "w")); k = T.read(tmp); ok("or has the spear put by if there is a sabre on the belt", k["belt"][B.SABRE] == 1 and k["belt"][B.SPEAR] == 0 and k["stash"].get("Spear") == 1, str(k))
t = T.Trip(tmp); t.kept["money"] = 500; t.kept["belt"], t.kept["stash"] = list(B.START), {}
ok("buying a sword cane puts the spear in your stash", t.buy_belt(B.CANE) == "traded" and t.kept["belt"][B.CANE] == 1 and t.kept["belt"][B.SPEAR] == 0 and t.kept["stash"] == {"Spear": 1} and t.kept["money"] == 430, str(t.kept))
ok("and it comes back out the same way", (t.take_out("Spear"), t.kept["belt"][B.SPEAR], t.kept["belt"][B.CANE], t.kept["stash"].get("Sword cane"), t.kept["money"])[1:] == (1, 0, 1, 430), str(t.kept))
ok("one more trap, and then no more", t.buy_belt(B.TRAP) == "bought" and t.buy_belt(B.TRAP) == "full"); ok("nobody sells the bone katana", B.KATANA not in B.SHOP and t.buy_belt(B.KATANA) != "bought" and not t.kept["belt"][B.KATANA])
s = TU.Settings() if hasattr(TU, "Settings") else TU.now; ok("no two keys are the same", len(set(s.keys.values())) == len(TU.ACTIONS), str(s.keys))

# ---- in the Delve
level("Surface"); W.asked = True; run(1.); q = down(); clear(q); t, e, b = W.trip, W.held, q.bag; ok("you go down with it", b is not None and t.belt[B.SPEAR] == 1 and t.belt[B.TRAP] == 2, errors()); q.goods, q.spots = {}, []
for f in list(q.finds.all): q.finds.gone(f)
walls = []; g.ground = lambda x, y, z: 0.                               # level ground everywhere, whatever the map says
def trace(a, c):
    """Upright walls that face you, at an x: (x, what it is made of, the thing). Everything else is as it was."""
    for x, name, thing in walls:
        if a[0] < x <= c[0]: k = (x - a[0]) / (c[0] - a[0]); return math.dist(a, c) * k, (-1., 0., 0.), name, thing
    h = q.line_to(a, c); return h and (h[3] / 100., (0., 0., 1.), "MI_Stone", None if h is None else "floor")
e.trace = trace; e.meets = lambda a, c, *k: trace(a, c)
h, h2 = [x for x in q.hunt.all if not x.boss][:2]
for x in (h, h2): x.mind.think = lambda *a, x=x: H.Intent(x.at)
q.hunt.look = lambda x, *a: None
def fresh(x, at, health=130.): x.at, x.health, x.dead, x.caught, x.reeling = at, health, 0., 0., 0.
def me(x=20., y=0., pitch=None): put(x, y, 0.); g.look = Rot(0., e.droop() if pitch is None else pitch, 0.)   # with the dot level; q.wind.left = 100.; q.trip.health = 100.
me(); fresh(h, (22.6, 0., 0.)); q.hunt.look = lambda x, *a: 1.5 if x is h else None; run(.3); run(.1, "V"); ok("V thrusts the spear", b.doing == "Spear" and not b.parts["Spear"].hidden and not b.parts["Left"].hidden, str(b.doing) + errors()); run(.9); ok("from out of its reach, and it takes two", h.health == 130. - B.MELEE[B.SPEAR].harm and h.alive, str(h.health)); ok("it is put away again", b.parts["Spear"].hidden and b.parts["Left"].hidden and not b.doing)
fresh(h, (28., 0., 0.)); me(); q.said = 0.; run(.1, "G"); ok("G draws it back", b.doing == "Hurl", str(b.doing)); 
targets = e.targets; e.targets = [h]; walls[:] = [(28., "MI_Skin", h)]
run(.5); ok("and lets go", t.belt[B.SPEAR] == 0 and b.spears and not b.parts["Thrown0"].hidden, str(b.spears)); run(1.); ok("one kills an ordinary one", not h.alive, str(h.health) + errors()); walls.clear(); run(2.)
mine = [f for f in q.finds.all if getattr(f, "mine", False)]; ok("and falls to the ground there", len(mine) == 1 and abs(mine[0].at[2]) < .3 and 26. < mine[0].at[0] < 29., str([(f.at, f.under) for f in mine]) + errors())
run(.1, "G"); ok("you have only the one", q.line == said.NO_SPEAR, str(q.line)); me(mine[0].at[0] - .6); run(.3); ok("walk up to it and you have it back", t.belt[B.SPEAR] == 1 and not q.finds.all and b.parts["Thrown0"].hidden, str(t.belt))
clear(q); e.targets = targets; walls[:] = [(30., "MI_Planks", "planks")]; me(); run(.1, "G"); run(2.); mine = [f for f in q.finds.all if getattr(f, "mine", False)]; ok("it stands in a wall", len(mine) == 1 and .5 < mine[0].at[2] < 1.7 and mine[0].under[2] == 0., str([(f.at, f.under) for f in mine]) + errors()); me(29.); run(.3); ok("and pulls out", t.belt[B.SPEAR] == 1)
me(pitch=25.); run(.1, "G"); run(3.); mine = [f for f in q.finds.all if getattr(f, "mine", False)]; ok("too high to reach, it drops out", len(mine) == 1 and mine[0].at[2] < .4, str([f.at for f in mine])); me(mine[0].at[0] - .5); run(.3); ok("so you can always have it back", t.belt[B.SPEAR] == 1)
walls[:] = [(26., "MI_Water", "river")]; me(); q.said = 0.; run(.1, "G"); run(.9); ok("the river takes it", t.belt[B.SPEAR] == 0 and not q.finds.all and not b.spears and q.line == said.DROWNED, str((q.line, q.finds.all))); walls.clear()
t.belt[B.SPEAR] = 1; walls[:] = [(30., "MI_Stone", None)]; me(); run(.1, "G"); run(1.5); ok("nothing sticks in the unseen edge of the map", not b.spears and not broke(), errors()); walls.clear()

# every other blade
for i, w in B.MELEE.items():
    for j in B.MELEE: t.belt[j] = int(i == j)
    me(); clear(q); fresh(h, (20. + w.reach * .8, 0., 0.), 1000.); q.hunt.look = lambda x, *a: 1.5 if x is h else None; b.wait = 0.; run(.3); run(.1, "V"); on = not b.parts[w.name].hidden and b.parts["Knife"].hidden; run(B.MOVES[w.name]["time"] + .3); ok("the %s cuts" % said.ARMS[w.name], on and h.health == 1000. - w.harm and b.parts[w.name].hidden and b.parts["Sheath"].hidden, str(h.health))
q.hunt.look = lambda x, *a: None
for i in B.MELEE: t.belt[i] = int(i == B.SABRE)
f = q.finds.lay("Katana", ((21.2, 0., 0.), 30.)); me(pitch=-52.); q.said = 0.; run(.2); ok("a bone katana can be found", q.line and "bone katana" in q.line, str(q.line)); run(.1, "E"); run(.1); ok("and taken, leaving what you had", t.belt[B.KATANA] == 1 and sum(t.belt[i] for i in B.MELEE) == 1 and len(q.finds.all) == 1); [q.finds.gone(f) for f in list(q.finds.all)]

# bear traps
clear(q); me(); t.belt[B.TRAP] = 3; b.wait = 0.; run(.3); run(.1, "Six"); ok("6 sets a trap", b.doing == "Trap" and not b.parts["Trap"].hidden, str(b.doing) + str(q.line) + errors()); run(2.); ok("on the ground in front of you", t.belt[B.TRAP] == 2 and len(b.snares) == 1 and abs(b.snares[0][1].at[0] - 21.) < .05 and not b.parts["Open0"].hidden and b.parts["Shut0"].hidden, str([s.at for _, s in b.snares]))
me(20.2); run(.2); me(22.); run(.3); ok("your own never catches you", not b.snares[0][1].shut and t.health == 100.)
me(15.); fresh(h, (23., 0., 0.)); run(.1); was = len(g.sounds)
for i in range(25): h.at = (23. - .1 * i, 0., 0.) if h.caught <= 0. else h.at; run(1 / 30.)
s = b.snares[0][1]; ok("it catches one that walks over it", s.shut and h.caught > 6. and not b.parts["Shut0"].hidden and b.parts["Open0"].hidden, str((s.shut, h.caught))); ok("and takes half its health", h.health == 130. - B.BITE and h.alive, str(h.health))
h.mind.think = lambda *a: H.Intent((15., 0., 0.), run=True) if "run" in H.Intent.__init__.__code__.co_varnames else H.Intent((15., 0., 0.)); run(4.); ok("which can't come after you", math.dist(h.at, s.at) < .6 and h.caught > 0., str(h.at)); run(5.); ok("until it gets loose", h.caught <= 0. and s.who is None, str(h.caught)); h.mind.think = lambda *a: H.Intent(h.at)
clear(q); run(.2); me(20., pitch=-58.); b.wait = 0.; q.said = 0.; run(.2); ok("a sprung one can be picked up", q.line == said.LIFT, str(q.line)); run(.1, "E"); run(.1); ok("and used again", t.belt[B.TRAP] == 3 and not b.snares and b.parts["Shut0"].hidden, str(t.belt))
boss = next(x for x in q.hunt.all if x.boss); me(); b.wait = 0.; run(.1, "Six"); run(2.); me(10.); boss.at, had = (21., 0., 0.), boss.health; boss.act = None; run(.1); ok("a big one is hurt and stopped, not held", b.snares[0][1].shut and abs(boss.health - had + B.BITE_BIG) < 1. and boss.caught <= 0. and not broke(), str((boss.health, had, boss.act, boss.caught)) + errors()); boss.at = (0., 0., -50.); run(.1)
[b.jaws(i, s, True) for i, s in b.snares]; b.snares.clear(); t.belt[B.TRAP] = 3
for i in range(B.OUT + 1): t.belt[B.TRAP] = 2; me(20. + 2. * i); b.wait = 0.; q.said = 0.; run(.1, "Six"); line = q.line; run(2.)
ok("only so many at once", len(b.snares) == B.OUT and line == said.MANY_OUT, str((len(b.snares), line))); t.belt[B.TRAP] = 0; me(40.); q.said = 0.; run(.1, "Six"); ok("and none when you have none", q.line == said.NO_TRAP, str(q.line)); t.belt[B.TRAP] = 1
ok("your pack shows them", (B.FIRST + B.TRAP, "Bear trap", 1) in HA.worn(t.bandages, t.belt) and len(HA.worn(t.bandages, t.belt)) == len(LL.TOOLS), str(HA.worn(t.bandages, t.belt)))
g.ground = lambda x, y, z: x * .6; me(40.); g.pawn.at = V(4000, 0, 2488); q.said = 0.; b.wait = 0.; b.snares.clear(); run(.1); run(.1, "Six"); ok("not on a slope", q.line == said.NO_FLAT and not b.doing, str((q.line, b.doing)))
ok("nothing fell over", not broke(), errors()); print("%d checks, %d failed" % tuple(P.n)); sys.exit(bool(P.n[1]))
