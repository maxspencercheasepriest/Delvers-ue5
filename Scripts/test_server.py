"""The server that keeps the world with nobody playing on it: by itself, with a whole copy of the game joining it, and as the program that "Start the server.bat" starts.  python3 Scripts/test_server.py"""
from test_mates import *   # noqa
import signal, subprocess
import server as SV, world as WO_, net as N, bounty as BT_, refill as RF
class Clock:
    t = 50.
    def __call__(s): return s.t
clock, pals, said, FILE = Clock(), [], [], os.path.join(HOME, "World.json"); real = W.tick; srv = [None]
def tick(world, dt):
    clock.t += dt; srv[0] and srv[0].tick(dt)
    for p in pals: p.news += p.m.tick(dt); p.m.here(**p.s)
    real(world, dt)
W.tick = tick
def start(v=I.VERSION): said.clear(); srv[0] = SV.Server(v, 0, clock, FILE, True, lambda t, aside=False: said.append(t)); return srv[0]
class Pal:
    def __init__(s, v=I.VERSION): s.m = VS.Match(NE.Join(("127.0.0.1", srv[0].match.end.port), v, {}, clock=clock)); s.news = []; s.s = dict(look=1, flags=0, gun=0, at=(0., 0., 0.), yaw=0., pitch=0., v=(0., 0., 0.), eye=162.); pals.append(s)
TO.Together.__init__.__defaults__ = (TO.Together.__init__.__defaults__[0], clock)
level("Surface"); W.asked = True; run(1); s = start(); m = s.match; ok("an empty server is a new world with nobody in it", said == ["This is a new world."] and not m.roster and m.room() == 0 and m.delve.boss, said); run(5.); ok("and goes on like that", not broke() and not os.path.exists(FILE))
t = W.together; t.typed = "127.0.0.1:%d" % m.end.port; t.join(); run(1.); ok("a player joins, and is the only one there", t.mode == "joined" and t.shown()["who"] == {1: 0} and "Player 2 came in. Playing now: 1" in said, (t.shown(), said)); ok("the menu can show it", ML.together(W.menu.screens if W.menu else ML.load(), t.shown())["cards"] if hasattr(ML, "load") or W.menu else True)
# going down with the next group: a game on a server, and one friend
def menu(act): run(.1, "M") if not W.menu else None; run(.3); W.menu.do(act); return run(.3)
run(.1, "M"); run(.5); W.menu.do("choose") if W.menu.screen == "choose" else None; g.opened = None; menu("go:main"); menu("deploy"); cards_ = ML.together(W.menu.screens, t.shown()); ok("Deploy puts you in the line", g.opened is None and W.menu and W.menu.screen == "together" and t.match.waiting and t.shown()["queue"][:2] == (1, 4) and "net:unwait" in [x[0] for x in cards_["spots"]] and "deploy" not in [x[0] for x in cards_["spots"]] and not broke(), (t.shown(), errors())); menu("net:unwait"); ok("and you can step out", not m.queue and not t.match.waiting and "deploy" in [x[0] for x in W.menu.now()["spots"]])
menu("deploy"); run(.1, "M"); run(.3); ok("you can walk about meanwhile, and are told", not W.menu and t.match.waiting and any("You are waiting to go down: 1 of 4" in x for x in g.prints), g.prints[-3:]); run(40.); ok("you wait", g.opened is None); went_ = run(22.); ok("after a minute you go, company or not", went_ == "LanternRow" and W.sent and t.match.given and "Going down: Player 2" in said, (went_, said)); W.sent = False; t.match.given = None
g.opened = None; level("Surface"); run(1.); (x_, y_, _), _ = I.LIFTS["Surface"]; was_ = g.pawn.at; g.pawn.at = V(x_, y_, I.CAGE["Surface"] + 96.); run(2.); ok("the lift in the square waits for the others too", g.opened is None and t.match.waiting, (t.match.queue, errors())); g.pawn.at = was_; run(.5); ok("and stepping out of it is stepping out", not t.match.waiting and not broke(), errors())
m.need = 1; m.line(); run(.3); went_ = menu("deploy"); ok("with groups turned off you go at once", went_ == "LanternRow" and not W.menu, went_); m.need = 4; m.line(); m.coming.clear(); level("Surface"); W.sent = False; t.match.given = None
W.sent = True; q = down(); g.ground = lambda x, y, z: 0.; run(3.); ok("the first one down runs the Hollowed", m.delve.keeper == 1 and q.hunt.keeping and len(q.hunt.all) > 50 and q.boss and q.boss.kind == m.delve.boss and not broke(), errors()); ok("and the server knows where they are", m.herd and NE and len(m.herd) > 100)
p = Pal(); run(1.); ok("another one is in the other team", p.m.ready and m.roster[2][0] == 1 and p.m.delve.seed == m.delve.seed); clear(q); put(20., 0., 0.); p.s.update(flags=NE.DOWN, at=(26., 0., 0.)); run(1.); ok("they see each other", len(bodies()) == 1)
q.trip.health = 100.; p.m.hit(0, "Rifle", True, 1., 1, (1., 0., 0.)); run(.2); ok("nobody can shoot the server", not broke() and q.trip.health == 100.); p.m.hit(1, "Revolver", False, 1., 2, (-1., 0., 0.)); run(.3); ok("but they can shoot each other", abs(q.trip.health - 61.) < .01, q.trip.health); q.trip.health = 100.
# what they change
crate = next(x for x in q.spots if x.inside and x.key[0] == "s"); crate.inside.pop(); q.share.tell(crate); q.dark.shot(q.hunt.map.lamps[0][0]); q.bag and q.things.say("glass1.5", [[200., 0., 1.], [1., 0., 0.], [1., 0., 0.], 62.]); dh = next(x for x in q.hunt.all if x.alive and not x.boss); dh.at = (30., 0., 0.); q.hunt.hurt(dh, 9999.); q.finds.lay("Axe", ((20., 2., 0.), 10.), None); f = q.finds.all[-1]; run(.5)
p.s["flags"] |= NE.PROOF; run(32.); ok("it is saved every half minute", os.path.exists(FILE)); old = m.delve; saw = lambda d: (d.seed, d.first, d.boss, {k: list(map(repr, v)) for k, v in d.spots.items() if k[:4] != "gone"}, {k: repr(v[0]) for k, v in d.things.items()}, sorted(d.dead)); before, n_ = saw(old), len(old.spots); ok("with all of that in it", dh.i in old.dead and old.things["lamp0"][0] == 2 and f.key in old.things and crate.key in old.spots, saw(old))
# stopped, and started again
s.stop(); srv[0] = None; run(1.); ok("when it stops the players are told and play on", t.note == "stopped" and not broke() and any("on your own again" in x for x in g.prints), (t.note, errors())); pals.clear(); q_ = json.load(open(FILE)); q_["saved"] -= 120.; json.dump(q_, open(FILE, "w")); s = start(); m = s.match; ok("started again it is the same world", said == ["The world is as it was left."] and saw(m.delve) == before, (said, saw(m.delve), before)); ok("the proof lies where its carrier stood", any(BT_.proofs(v[2]) and math.dist(v[1], (26., 0., 0.)) < .1 for k, v in m.delve.spots.items() if k[:4] == "gone"), m.delve.spots); ok("and time went on meanwhile", 120. < m.now - m.delve.fell[dh.i] < 170., m.now - m.delve.fell[dh.i])
q.trip.health = 0.; run(7.); run(1.); t.typed = "127.0.0.1:%d" % m.end.port; t.join(); run(1.); W.sent = True; q = down(); g.ground = lambda x, y, z: 0.; run(3.); ok("you can go back into it, and find it as you left it", t.mode == "joined" and q.match.delve.seed == old.seed and next(x for x in q.spots if x.key == crate.key).inside == crate.inside and 0 in q.dark.broken and any(x.key == f.key for x in q.finds.all) and dh.i not in [x.i for x in q.hunt.all] and not broke(), errors())
# the same number for two things of yours would lose one of them
q.leave_all((20., 0., 0.)); run(.5); ok("what you leave the second time doesn't take the place of the first", len([k for k in m.delve.spots if k[0] in "pg"]) >= 2, list(m.delve.spots)); q.trip.health = 0.; run(7.); run(1.)
# a full house
for _ in range(15): Pal()
run(2.); ok("fifteen can play, in four teams", len(m.roster) == 15 and sorted(m.count(k) for k in range(4)) == [3, 4, 4, 4], m.roster); extra = pals[-1]; ok("the next one is told it is full", extra.m.ended or not extra.m.ready, vars(extra.m.end)); [p_.m.leave() for p_ in pals]; pals.clear(); run(1.); t.leave(); run(1.); ok("and all can leave", not m.roster, m.roster)
# files that are no good
s.stop(); start(I.VERSION + 1); ok("a world of another version is kept, and a new one begun", "new one" in said[0] and len([n_ for n_ in os.listdir(HOME) if n_.startswith("World.json.")]) == 1 and srv[0].match.delve.seed != old.seed, said); srv[0].stop(); open(FILE, "w").write('{"kind": 1, "ver'); start(); ok("so is half a file", "new one" in said[0], said); srv[0].stop(); srv[0] = None
ok("it takes the version from the game", SV.version() == I.VERSION)
# the program itself
env = dict(os.environ, DELVERS_PORT=str(7000 + os.getpid() % 900)); SAVE = os.path.join(SV.SAVED, "World.json"); had = os.path.exists(SAVE)
if not had:
    go = lambda: subprocess.Popen([sys.executable, os.path.join(ROOT, "Scripts", "server.py")], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); a = go(); time.sleep(2.); b = go(); out = b.communicate(timeout=20)[0]; ok("a second one on the same computer says why it won't", b.returncode == SV.TAKEN and "already running" in out, out); a.send_signal(signal.SIGINT); out = a.communicate(timeout=20)[0]; ok("Ctrl+C saves the world and stops it", a.returncode == 0 and "Join with this address" in out and "The world is saved" in out and os.path.exists(SAVE), out); os.remove(SAVE)
far = os.path.join(HOME, "Far"); SV.pack(far); env = dict(env, DELVERS_PORT=str(7000 + (os.getpid() + 1) % 900)); a = subprocess.Popen([sys.executable, "-I", os.path.join(far, "Scripts", "server.py")], env=env, cwd=HOME, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); time.sleep(2.); a.send_signal(signal.SIGINT); out = a.communicate(timeout=20)[0]; ok("the folder for another computer has all it needs", a.returncode == 0 and "The world is saved" in out and os.path.exists(os.path.join(far, "Saved", "World.json")), out)
print("\n%d checks, %d failed" % tuple(n)); shutil.rmtree(HOME, ignore_errors=True); sys.exit(n[1] > 0)
