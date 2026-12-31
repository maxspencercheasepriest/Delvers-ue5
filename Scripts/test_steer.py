"""Throws the parasite, steers it up a wall and bursts it, on the stand-in for Unreal that test_play.py uses.  python3 Scripts/test_steer.py"""
import math, os, sys, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_play as TP
from test_play import Actor, Rot, V, W, WORLD, broke, clear, down, errors, g, put, run
import belt as B, hollowed as H, loop_layout as LL, parasite as P, parasite_play as PP
n = [0, 0]
def ok(name, good, note=""): n[0] += 1; n[1] += not good; print(("ok    " if good else "FAIL  ") + name, note)
class Lens:
    k = {"field_of_view": 51.}
    def get_editor_property(s, k): return s.k[k]
    def set_editor_property(s, k, v): s.k[k] = v
Actor.camera_component = Lens()
class Bug(Actor):
    def __init__(s, *t): super().__init__(["KitBuilt", *t])
plain = TP.level
def level(name):
    plain(name); g.actors += [Bug("Body", "Bug", "Idle=/a/Idle", "Walk=/a/Walk", "Run=/a/Run", "Die=/a/Die"), Bug("Light", "Bug"), Bug("Parasite", "Bag")]
TP.level = level; real = TP.SystemLibrary.line_trace_single; WALL = [None]
def trace(w, a, b, *q):
    """The floor, and one wall facing west at WALL metres."""
    h = real(w, a, b, *q); x = WALL[0] and WALL[0] * 100.
    if x and a.x < x <= b.x and (h is None or (x - a.x) / (b.x - a.x) * (b - a).length() < h.t[3]):
        k = (x - a.x) / (b.x - a.x); h = TP.Hit(k * (b - a).length(), a + (b - a) * k, V(-1, 0, 0))
    return h
TP.SystemLibrary.line_trace_single = staticmethod(trace); views = []; TP.PC.set_view_target_with_blend = staticmethod(lambda a, *t: views.append(a))
W.asked = True; mouse = [0., 0.]; TP.PC.get_input_mouse_delta = staticmethod(lambda: tuple(mouse))
q = down(); b, t = q.bug, q.trip; part = lambda n, k: next(a for a in g.actors if a.tags[1:3] == [n, k])
ok("it is there to be used", b and b.ok and t.belt[B.PARASITE] == B.START[B.PARASITE], errors()); body, man, cam = part("Body", "Bug"), part("Man0", "Menu"), part("Camera", "Menu")
def still(): clear(q); [setattr(h.mind, "think", lambda *a, h=h: H.Intent(h.at)) for h in q.hunt.all]; q.hunt.look = lambda *a: None
still(); put(20., 0., 0., 0.); run(.5); WALL[0] = 26.; run(.1, "Seven"); ok("its key takes one off your belt", t.belt[B.PARASITE] == B.START[B.PARASITE] - 1 and q.bag.doing == "Parasite" and not b.steering); run(.8)
ok("and then you see from it", b.steering and views[-1] is cam and not body.hidden and not man.hidden and W.held.only and q.bag.parts["Hand"].hidden and not broke(), errors()); ok("told how", q.line == PP.HELP and PP.HELP in LL.PROMPTS and PP.LEAVE in LL.PROMPTS); shown = [a.tags[1][4:] for a in g.actors if a.tags[1:2] and a.tags[1].startswith("Hud_") and not a.hidden]; ok("the display is nearly empty", set(shown) <= PP.SHOWN and "Vitals" in shown, str(shown))
me, look, shots = q.feet(), g.look.yaw, W.held.loaded; heard = []; noise = q.hunt.noise; q.hunt.noise = lambda at, carry, by=None: (heard.append(carry), noise(at, carry, by)); run(1.4, "W", "LeftShift"); ok("it runs, and you don't", b.it.at[0] > 23. and q.feet() == me and b.playing == "Run", str(b.it.at)); ok("it is heard", P.SKITTER in heard)
run(2., "W"); ok("up the wall", P.dot(b.it.n, (-1, 0, 0)) > .99 and b.it.at[2] > 1. and body.at.z > 100., str((b.it.at, b.it.n))); mouse[0] = 2.; run(.3); mouse[0] = 0.; ok("the mouse turns it and not your head", g.look.yaw == look and abs(b.it.f[2]) < .999); run(.5, "RightMouseButton"); ok("through its eyes", b.own == 1. and body.hidden); run(.5); ok("and back", not body.hidden)
run(.1, "Seven"); ok("the same key brings you back, and it stays", not b.steering and b.out and views[-1] is g.pawn and man.hidden and not body.hidden and W.held.only is None and q.line == "It waits where you left it"); at = b.it.at; run(.5, "W"); ok("you can walk again", q.feet()[0] > me[0] + .5 and math.dist(b.it.at, at) < .01); run(.1, "Seven"); ok("and once more into it, without using another", b.steering and t.belt[B.PARASITE] == B.START[B.PARASITE] - 1)
t.health -= 10.; run(.1); ok("being hurt brings you back", not b.steering and b.out and q.line == "Something has hold of you"); t.health = 100.; run(.1); run(.1, "Seven")
h = q.hunt.all[0]; h.health, h.at = H.HEALTH, (25., b.it.at[1], 0.); b.it.at = b.it.seen_at = (26., h.at[1], 1.2); heard.clear(); run(.1, "LeftMouseButton"); ok("it bursts and kills what is beside it", not h.alive and P.LOUD in heard and not b.out and body.hidden, f"{h.health:.0f}"); ok("you watch it for a moment", b.steering); ok("it does you no harm from there", t.health > 90., f"{t.health:.0f}"); run(1., "LeftMouseButton"); ok("then you are yourself, and your gun hasn't gone off", not b.steering and W.held.loaded == shots and not broke(), errors())
run(.6); q.said = 0.; t.belt[B.PARASITE] = 0; run(.1, "Seven"); ok("with none left you are told", q.line == "You have no parasite"); t.belt[B.PARASITE] = 1; WALL[0] = None; run(.2); g.look = Rot(0., -60., 0.); run(.1, "Seven"); run(1.); run(.1, "Seven"); q.said = 0.; run(.2); ok("one beside you can be picked up", q.line == "E   Pick it up again", str((q.line, b.it.at, q.feet()))); run(.1, "E"); ok("and is", t.belt[B.PARASITE] == 1 and not b.out and body.hidden)
run(.6); run(.1, "Seven"); run(1.); b.it.left = .2; run(.4); ok("its time runs out", not b.steering and not b.out and q.line == "It has died" and not body.hidden); run(3.5); ok("and it is gone", body.hidden)
t.belt[B.PARASITE] = 1; run(.1, "Seven"); run(1.); run(.1, "M"); run(.1); ok("the menu gives you your own eyes first", W.menu and not b.steering, errors()); run(.1, "M"); run(.5); run(.1, "Seven"); run(.1); ok("it is still there afterwards", b.steering, str(b.out)); t.health = 0.; run(.2); ok("dying ends it", not b.steering and q.dying > 0. and not broke(), errors())
print("%d of %d checks passed" % (n[0] - n[1], n[0])); sys.exit(bool(n[1]))
