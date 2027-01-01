"""Playing with others in the real game code, against the stand-in in test_play.py: the menu, hosting, seeing somebody walk, shooting them, being shot, dying, and carrying on alone if it breaks.
It can't say how any of it looks (Art/mates_preview.py does).  python3 Scripts/test_mates.py        "two" plays two copies of the game against each other, as two programs."""
from test_yourself import *   # noqa
import hashlib, time
import doll as DO, mates as MA, net as NE, stride_bones as TB, together as TO, versus as VS
class Mate(StaticMeshActor):
    def __init__(s, name): super().__init__(["KitBuilt", name, "Mate"]); s.bones = PoseableMeshComponent() if name.startswith("Body") else None
    def get_component_by_class(s, c): return s.bones
had = sys.modules["test_play"].level
def level(name): had(name); g.actors += [Mate(n) for n in ["Gun%d" % i for i in range(15)] + ["Mark%d" % i for i in range(3)] + ["Lamp%d" % i for i in range(4)] + ["Flash0", "Flash1"] + ["%s%d_%d" % (k, a, b) for k, n in (("Body", 5), ("Dead", 2)) for a in range(3) for b in range(n)]]
sys.modules["test_play"].level = level
part = lambda n: next(a for a in g.actors if n in a.tags and "Mate" in a.tags); bodies = lambda: [a for a in g.actors if "Mate" in a.tags and a.tags[1].startswith("Body") and not a.hidden]
I.ERRORS = os.path.join(HOME, "Saved", "LanternRow-error.txt"); class_ = sys.modules["loop"].Loop; heard = []
for n_ in ("shot_heard", "delver_hit", "delver_dies"): setattr(class_, n_, lambda s, *q, n_=n_: heard.append((n_, *q)))
limps = []
class Limp:
    failed = rest = False
    def __init__(s, a, at, going=(0, 0, 0), hit=None, heavy=False): s.a, s.at, s.was = a, at, at; limps.append(s)
    def tick(s, dt): return False
    def stop(s): s.failed = True
    def where(s): return s.at
MA.limp.Limp = Limp
if __name__ == "__main__" and sys.argv[1:2] != ["two"]:
    class Clock:
        t = 50.
        def __call__(s): return s.t
    clock, pals = Clock(), []; real = W.tick
    def tick(world, dt):
        clock.t += dt
        for p in pals: p.news += p.m.tick(dt); p.m.here(**p.s)
        real(world, dt)
    W.tick = tick; keep = os.path.join(HOME, "Saved", "Together.json"); NE.PORT = 0
    class Pal:
        def __init__(s, host): s.m = VS.Match(NE.Join(("127.0.0.1", host.end.port), I.VERSION, {}, clock=clock)); s.news = []; s.s = dict(look=1, flags=0, gun=0, at=(0., 0., 0.), yaw=0., pitch=0., v=(0., 0., 0.), eye=162.); pals.append(s)
    TO.Together.__init__.__defaults__ = (TO.Together.__init__.__defaults__[0], clock); host_ = NE.Host.__init__.__defaults__; NE.Host.__init__.__defaults__ = (host_[0], 0, host_[2])
    # the menu
    level("Surface"); W.asked = True; run(1); ok("alone, nothing is different", not broke() and W.together and W.mates is None and not W.together.match, errors())
    run(.1, "M"); run(.5); m = W.menu; m.do("choose") if m.screen == "choose" else None; run(.1); ok("the main menu has it", any(s[0] == "go:together" for s in m.now()["spots"])); m.do("go:together"); run(.2); m.x, m.y = -.7, -.48
    def press(*keys): [(run(.07, k), run(.07)) for k in keys]
    press("One", "Period", "Two", "NumPadThree", "BackSpace"); ok("you can type an address", W.together.typed == "1.2", W.together.typed); press("Enter"); ok("half of one won't do", W.together.note == "wrong" and W.together.mode == "off")
    W.together.typed = ""; press("One", "Two", "Seven", "Period", "Zero", "Period", "Zero", "Decimal", "One"); press("Enter"); ok("Enter joins", W.together.mode == "asking" and W.together.match.end.to == ("127.0.0.1", 0), str(W.together.shown())); run(7); ok("nobody there: it says what to look at", W.together.note == "slow"); ok("and it is drawn", m.screen == "together" and not broke(), errors())
    m.do("net:leave"); run(.2); m.do("net:host"); run(.2); h = W.together.match; ok("you can host", W.together.mode == "host" and h.ready and "net:team2" in [s[0] for s in m.now()["spots"]], str(W.together.shown())); ok("your address is there to read out", len(m.now()["cards"]) < ML.CARDS and W.together.note in ("tail", "home", "none"))
    p = Pal(h); run(1); ok("somebody joins", p.m.ready and W.together.shown()["who"] == {0: 0, 1: 1} and any("joined the Blue team" in t for t in g.prints), str(g.prints[-3:])); m.do("net:near"); run(.3); ok("side by side", h.near and W.together.shown()["mode"] == "host:near" and m.now()["cards"]); m.do("net:far"); run(.1, "M"); run(.3); ok("the menu shuts", not W.menu and not broke(), errors())
    # the square
    p.s.update(at=(W.pawn.at.x / 100. + 4., W.pawn.at.y / 100., 0.)); run(.5); b = bodies(); ok("you see them in the square", len(b) == 1 and b[0].tags[1].startswith("Body1") and abs(b[0].at.x - 100. * p.s["at"][0]) < 1. and not part("Gun0").hidden, str([a.tags for a in b])); ok("but can't shoot them there", W.mates.all[1].met((p.s["at"][0] - 3., p.s["at"][1], 1.3), (p.s["at"][0] + 3., p.s["at"][1], 1.3)) is None)
    # down
    where = h.start()[0]; W.sent = True; q = down(); ok("Deploy puts you where your team starts", W.begun == where and not broke(), (W.begun, where)); ok("they are in the square, so you don't see them", not bodies())
    clear(q); put(20., 0., 0.); p.s.update(flags=NE.DOWN | NE.LIT, at=(28., 0., 0.), yaw=180.); run(.5); b = bodies(); ok("and when they come down you do", len(b) == 1 and abs(b[0].at.x - 2800.) < 1. and abs((b[0].rot.yaw - 90. + 180.) % 360. - 180.) < .5, str([vars(a.at) for a in b])); ok("with their lantern", not part("Lamp0").hidden and 2700 < part("Lamp0").at.x < 2850)
    feet = set(); x = [28.]
    def walk(): x[0] += 3.4 / 30.; p.s.update(at=(x[0], 0., 0.), v=(3.4, 0., 0.), yaw=0.); feet.add(round(b[0].bones.bones["foot_l"][0][1])); return False
    g.sounds.clear(); run(2., until=walk); ok("they walk, and you hear their steps", max(feet) - min(feet) > 40 and abs(b[0].at.x / 100. - x[0]) < 1. and any("Step" in str(s) for s in g.sounds), (sorted(feet), x[0], g.sounds[:5]))
    # shooting them
    p.s.update(at=(28., 0., 0.), v=(0., 0., 0.), yaw=180.); run(1.); e = W.held; e.want = e.name = "Rifle"; e.up = 1.; e.loaded = 1; c = W.mates.all[1]
    def aim(z, *keys): run(.5, "RightMouseButton"); eye = g.pawn.at.z / 100. + .74; g.look = Rot(0., math.degrees(math.atan2(z - eye, c.doll.bones["pelvis"][0] - 20.)) + e.droop(), 0.); run(.1, "RightMouseButton"); eye = e.camera(); run(.05, "RightMouseButton", "LeftMouseButton"); run(.5, "RightMouseButton")
    p.news.clear(); aim(1.25); w = sorted((w for w in p.news if w["is"] in ("shot", "hurt")), key=lambda w_: w_["is"], reverse=True); ok("a shot in the body takes what it should, and is heard", [q_["is"] for q_ in w] == ["shot", "hurt"] and abs(w[1]["harm"] - G.PLAYER["Rifle"]) < .01 and w[1]["by"] == 0, str(w) + str(c.doll.bones)); ok("you see that you hit, and hear it", e.mark_[0] < 1. and not e.mark_[1] and heard and heard[-1][0] == "delver_hit")
    e.clip, e.loaded = None, 1; p.news.clear(); aim(c.doll.crown[2]); w = [w for w in p.news if w["is"] == "hurt"]; ok("one in the head kills", w and w[0]["head"] and w[0]["harm"] > 100., str(w)); p.m.died(0, "Rifle"); p.s["flags"] |= NE.DEAD; run(.3)
    ok("they go down, and you are told", not bodies() and limps and not part("Dead1_0").hidden and any("You killed Player 2" in t for t in g.prints) and ("delver_dies", c.at) in heard and e.mark_[1], (g.prints[-2:], heard[-2:], limps)); ok("your bullets don't meet the dead", len(e.targets) == len(q.hunt.all) and not W.mates.all)
    p.s.update(flags=0, at=(0., 0., 0.)); run(1.); p.s.update(flags=NE.DOWN, at=(26., 0., 0.)); run(3.); ok("they can come down again", len(bodies()) == 1)
    # your own team
    p.s.update(flags=0); run(.5); p.m.choose(0); run(.5); p.s.update(flags=NE.DOWN); run(1.); ok("one of your own has a light over them", h.friend(1) and not part("Mark0").hidden and part("Mark0").at.z > 180.); ok("and shots go past", W.mates.all[1].met((20., 0., 1.3), (30., 0., 1.3)) is None); p.s.update(flags=0); run(.3); p.m.choose(3); run(.3); p.s.update(flags=NE.DOWN); run(1.)
    # being shot
    q.trip.health = 100.; clear(q); heard.clear(); p.m.shot("Revolver", (26., 0., 1.5)); p.m.hit(0, "Revolver", False, 1., 1, (-1., 0., 0.)); run(.3); ok("being shot hurts", abs(q.trip.health - 61.) < .01 and q.hurt > 0. and ("shot_heard", "Revolver", (26., 0., 1.5)) in heard, (q.trip.health, heard))
    run(.1, "Escape"); run(.3); ok("the game goes on behind the menu", W.menu and not broke()); p.news.clear(); p.m.hit(0, "Rifle", True, 1., 2, (-1., 0., 0.)); run(.4); ok("so you can be killed there, and it shuts", not W.menu and q.dying > 0., q.trip.health); ok("they hear of it", [(w["who"], w["by"]) for w in p.news if w["is"] == "died"] == [(0, 1)], str(p.news)); ok("and you are told who it was", any("Player 2 killed you with the Martini rifle" in t for t in g.prints), g.prints[-2:])
    run(6.); run(.5); ok("and you come to in the square", g.level == "Surface" and W.trip.result["how"] == "dead" and not broke(), (g.level, errors()))
    p.m.leave(); pals.clear(); run(.5); ok("they leave", any("has left" in t for t in g.prints) and not bodies())
    # as one who joins, by a .bat file
    W.together.leave(); host = VS.Match(NE.Host(I.VERSION, port=0, clock=clock)); pals.append(types.SimpleNamespace(m=host, news=[], s=dict(look=2, flags=0, gun=5, at=(1., 1., 0.), yaw=0., pitch=0., v=(0., 0., 0.), eye=162.))); t = W.together; t.begin({"DELVERS_NET": "join:127.0.0.1"}); t.leave(); t.typed = "127.0.0.1:%d" % host.end.port; t.join(); run(1.)
    ok("joining by the address", t.mode == "joined" and len(bodies()) == 1 and t.shown()["who"] == {0: 0, 1: 1}, str(t.shown())); host.leave(); pals.clear(); run(.5); ok("the host stops, and you play on", not t.match and t.note == "stopped" and not bodies() and any("on your own again" in x_ for x_ in g.prints) and not broke(), errors())
    t.host(); run(.3); real_, W.mates.tick = W.mates.tick, lambda *a: 1 / 0; g.prints.clear(); run(.3); ok("if it breaks you are alone, and told", W.together is False and W.mates is None and any("playing together broke" in x_ for x_ in g.prints) and "ZeroDivisionError" in errors()); put(20, 0, 0); run(1., "W"); ok("and can walk on", W.loop and W.held)
    # starting beside each other: everybody somewhere else, and nobody in a wall
    wall = SystemLibrary.line_trace_single; SystemLibrary.line_trace_single = staticmethod(lambda w, a, b, *z: Hit(1., a, V(1)) if a.z == b.z and max(a.y, b.y) > 150. else wall(w, a, b, *z)); spots = [MA.beside(W.pawn, (0., 0., 0.), 0., i, t_)[0] for t_ in range(4) for i in range(4)]; SystemLibrary.line_trace_single = staticmethod(wall)
    ok("sixteen start side by side, none inside a wall", min(math.dist(a, b) for i, a in enumerate(spots) for b in spots[:i]) > .8 and max(s[1] for s in spots) <= 1.3, spots)
    # a bullet and a body: the head, the chest, past the ear, between the legs
    d = DO.Doll(TB.REST); d.tick(.03, NE.State(1, 0, 0, 0, (5., 0., 0.), 180., 0., (0., 0., 0.), 162., 0.), lambda *a: (0., (0., 0., 1.))); hit = lambda y, z: d.met((0., y, z), (9., y, z)); top = d.crown[2]
    ok("a bullet in the head, the chest, past the ear and over the hat", hit(d.crown[1], top)[2] is True and hit(0., 1.2)[2] is False and hit(.3, top) is None and hit(0., top + .2) is None and abs(hit(0., 1.2)[0] - 5.) < .45, (hit(0., 1.2), d.crown))
    print("\n%d checks, %d failed" % tuple(n)); shutil.rmtree(HOME); sys.exit(n[1] > 0)
if __name__ == "__main__":
    # two whole copies of the game, each with a stand-in Unreal of its own, in real time
    TO.Together.begin.__code__; port = 7000 + os.getpid() % 900; role = sys.argv[2] if len(sys.argv) > 2 else None
    if not role:
        import subprocess; go = lambda *a: subprocess.Popen([sys.executable, os.path.abspath(__file__), "two", *a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); two = [go("host", str(port)), go("join", str(port))]; said = [p.communicate(timeout=170)[0] for p in two]
        [print("--", r, "\n" + s) for r, s in zip(("the host", "the one who joins"), said)]; same = [[l for l in q_.splitlines() if l.startswith("SAME")] for q_ in said]; print("\nboth have the same Delve" if same[0] == same[1] else "FAIL  their Delves differ: %s" % [q_ for q_ in zip(*same) if q_[0] != q_[1]]); sys.exit(any(p.returncode for p in two) or same[0] != same[1])
    port = int(sys.argv[3]); NE.PORT = port; NE.Host.__init__.__defaults__ = (None, port, time.monotonic); mine = role == "host"; os.environ.update(DELVERS_NET="host" if mine else "join:127.0.0.1", DELVERS_NEAR="1")
    def live(seconds, *keys, until=None):
        end, k = time.monotonic() + seconds, time.monotonic()
        while time.monotonic() < end and not (until and until()): run(.033, *keys); k += .033; time.sleep(max(0., k - time.monotonic()))
    level("Surface"); W.asked = True; put(-2. if mine else 2., 0., 0.); live(40., until=lambda: W.together and W.together.on and len(W.together.match.roster) == 2); ok("they find each other", W.together.on and not broke(), errors()); live(2.); ok("and see each other in the square", len(bodies()) == 1, len(bodies()))
    S_ = {p[0]: p[1] for p in LOOP.arrivals.places()} if hasattr(LOOP, "arrivals") else {p[0]: p[1] for p in I.arrivals.places()}; z_ = S_[W.together.match.start()[0]][2]; flat = lambda x, y, z: z_; began = []
    had_ = MA.beside; MA.beside = lambda *a: (setattr(g, "ground", flat), had_(*a))[1]      # the stand-in has no floor until the trip has begun
    W.sent = True; q = down(); live(60., until=lambda: len(bodies()) == 1); live(.5); b = bodies(); ok("they go down together", len(b) == 1 and not broke(), errors()); a = b[0].at if b else V(); far = math.hypot(a.x - g.pawn.at.x, a.y - g.pawn.at.y) / 100.; ok("side by side, as the .bat file asks", 3. < far < 12., far); live(6.); clear(q)
    look = lambda: hashlib.md5(repr([(s.key, s.kind, [round(v, 1) for v in s.at], s.inside, s.locked) for s in q.spots]).encode()).hexdigest()[:8]; print("SAME spots", len(q.spots), look()); print("SAME Hollowed", len(q.hunt.all), sorted(h.i for h in q.hunt.all)); print("SAME boss", q.boss and q.boss.kind, W.trip.kept["wanted"]); ok("one of the two runs the Hollowed", isinstance(q.hunt, LOOP.flock.Shared) and q.hunt.keeping == (q.match.delve.keeper == q.match.me) and q.hunt.runs == q.hunt.keeping and len(q.hunt.all) > 50, (q.hunt.keeping, len(q.hunt.all)))
    crate = next(s for s in q.spots if len(s.inside) > 1 and not s.locked and s.at[2] < 1.); had_i = list(crate.inside)
    if not mine: put(crate.at[0] - 1., crate.at[1], crate.at[2]); q.feet = lambda: (crate.at[0] - 1., crate.at[1], crate.at[2]); g.look = Rot(0., 0., 0.); live(12., "E", until=lambda: q.haul); ok("you can search a crate", bool(q.haul) and q.match.delve.held.get(crate.key) == q.match.me, (q.line, q.bar)); live(.2); live(.1, "One"); live(.2); live(.1, "Tab"); live(.3); del q.feet; ok("and take something", len(crate.inside) == len(had_i) - 1 and not q.haul and not q.match.delve.held, (crate.inside, had_i, q.match.delve.held))
    else: live(20., until=lambda: crate.inside != had_i); live(1.5); ok("what somebody took is gone for you", len(crate.inside) == len(had_i) - 1 and not q.match.delve.held, (crate.inside, had_i, q.match.delve.held))
    print("SAME spots after", look()); proof = LOOP.BT.proof(q.match.delve.boss)
    if not mine: q.trip.pack.items.append(proof)
    clear(q); put(20. if mine else 26., 0., 0.); live(4.); e = W.held;
    if mine: ok("you are told who has the proof, and the compass shows where", any("Player 2 has the " in t for t in g.prints) and q.mark() and math.dist(q.mark(), (26., 0., 0.)) < .5, (q.mark(), g.prints[-3:]))
    c = W.mates.all[1 if mine else 0]; ok("each sees the other where they are", abs(c.at[0] - (26. if mine else 20.)) < .05, c.at)
    if mine:
        e.want = e.name = "Revolver"; e.up, e.loaded = 1., 6; shots = 0
        while shots < 6 and W.mates.all.get(1) and not c.dead: live(.5, "RightMouseButton"); eye = g.pawn.at.z / 100. + .74; g.look = Rot(0., math.degrees(math.atan2(1.25 - eye, 6.)) + e.droop(), 0.); live(.1, "RightMouseButton"); live(.07, "RightMouseButton", "LeftMouseButton"); live(.9, "RightMouseButton"); shots += 1
        ok("three in the body from the constable's revolver kill", shots == 3 and any("You killed" in t for t in g.prints), (shots, g.prints[-3:])); live(1.); ok("what they carried is on their body, the proof with it", any(proof in s.inside and math.dist(s.at, (26., 0., 0.)) < 1. for s in q.spots), [s.at for s in q.spots if proof in s.inside]); live(7.); ok("whoever is left runs the Hollowed", q.hunt.keeping)
    else: live(30., until=lambda: q.dying > 0.); live(.3); ok("and is killed", q.dying > 0. and any("The host killed you with the constable's revolver" in t for t in g.prints), (q.trip.health, q.dying, g.level, g.prints)); live(7.); ok("and is back in the square", g.level == "Surface")
    ok("nothing broke", not broke(), errors()); W.together.leave(); print("\n%d checks, %d failed" % tuple(n)); shutil.rmtree(HOME); sys.exit(n[1] > 0)
