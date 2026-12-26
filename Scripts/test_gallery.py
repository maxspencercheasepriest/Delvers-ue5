"""Shoots at the figures in the gallery behind the gunsmith, on the stand-in for Unreal that test_play.py uses.  python3 Scripts/test_gallery.py"""
import math, os, sys, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_play as TP
from test_play import Actor, Rot, V, W, broke, errors, g, level, put, run
import gallery as GA, guns as G, hollowed as H, held as HE
n = [0, 0]
def ok(name, good, note=""): n[0] += 1; n[1] += not good; print(("ok    " if good else "FAIL  ") + name, note)
class Lamp(Actor): pass
def arrive(level=TP.level):
    level("Surface"); g.actors += [Actor(["KitBuilt", "Target%d" % i, "Targets"]) for i in range(3)] + [Actor(["KitBuilt", "RangeLamp", "Lamps"])]; g.ground = lambda x, y, z: .14 if GA.Gallery.inside((x, y, .14)) else 0.; run(1.); return W.loop.gallery
def aim(f, z):
    """Where to look from your eye to put the sights on it, z above its foot."""
    e = g.pawn.at + V(0, 0, 74); x, y, h = (c * 100. for c in (f.at[0], f.at[1], f.at[2] + z)); return Rot(0, math.degrees(math.atan2(h - e.z, math.hypot(x - e.x, y - e.y))) + W.held.droop(), math.degrees(math.atan2(y - e.y, x - e.x)))
def shoot(f, z, gun="Rifle"):
    """One shot fired by the game itself, dead on, while the figure's own movement is held."""
    h = W.held; h.name = h.want = gun; h.draw(); h.clip = None; h.loaded = G.GUNS[gun]["holds"]; h.up, h.aim, h.push, h.back = 1., 1., 0., 0.; h.mark_ = [9., False]; g.prints.clear(); f.runs = 0.; g.look = aim(f, z); h.shoot(False); h.clip = None; run(.4 if gun == "Harpoon" else .13)
W.asked = True; q = arrive(); h = W.held; body, head = 1.0, H.EYES
ok("the gallery opens with the square", q and len(q.all) == 3 and h.targets is q.all and not broke(), errors())
lamp = next(a for a in g.actors if "RangeLamp" in a.tags); put(-60, 0, 0); run(.2); out = lamp.hidden; still = [f.at for f in q.all]; run(1.); same = still == [f.at for f in q.all]; put(2, -9, .14); run(.2); ok("its lamps are out while you are far off, and lit before you see in", out and not lamp.hidden)
ok("nothing moves until you are there", same); put(-3.8, -18.8, .14, 180.); run(.1); a = q.all[1].at[1]; ys = []; [(run(.1), ys.append(q.all[1].at[1])) for _ in range(60)]; ok("the middle one goes to and fro", max(ys) - min(ys) > 2. and all(abs(y - q.all[1].mid) <= q.all[1].runs + .01 for y in ys), f"{min(ys):.1f} {max(ys):.1f}"); q.all[1].at = (q.all[1].at[0], q.all[1].mid, .14)
for i, f in enumerate(q.all):
    shoot(f, head); ok("a shot to the head knocks down the one at %d m" % f.far, f.since is not None and h.mark_[1] and h.mark_[0] < .2, f"{f.health:.0f} {g.prints}")
run(.3); ok("and it lies flat, with its face up", all(f.tip > 60. for f in q.all) and q.all[2].actor.rot.roll < -60. and q.all[2].actor.rot.yaw == -90.); f = q.all[0]
s = (f.at[0] + 5., f.at[1], f.at[2] + 1.), (f.at[0] - 5., f.at[1], f.at[2] + 1.); ok("there is nothing to hit while it is down", f.met(*s) is None); run(5.); ok("then it gets up as good as new", f.tip == 0. and f.health == f.full and f.met(*s)[0] == 5.)
shoot(f, body); one = f.since is None and f.health < f.full and not h.mark_[1] and h.mark_[0] < .2; ok("one to the body only rocks it", one and f.tip > 0., f"{f.health:.0f} {f.tip:.1f}"); run(.2); ok("and says so", any("50% of its health left" in t and "Body, 10 m." in t for t in g.prints), str(g.prints)); shoot(f, body); ok("two do it", f.since is not None and h.mark_[1]); run(.3); ok("which it also says", any("kills one of the Hollowed" in t for t in g.prints), str(g.prints)); run(5.)
shoot(f, body); run(GA.HEAL + .5); ok("left alone, one hit is forgotten", f.health == f.full)
for gun in G.ORDER:
    run(5.); shoot(f, body, gun); ok("the %s tells on it at 10 m" % gun, f.health < f.full, f"{f.health:.0f}")
run(5.); half = GA.wide; ok("past its side is a miss", f.met((s[0][0], s[0][1] + .3, s[0][2]), (s[1][0], s[1][1] + .3, s[1][2])) is None and half(1.) < .3 and half(1.62) == .14)
h.spare = 3; run(.1); ok("what you fire goes back in your pocket", h.spare == G.GUNS[h.name]["carry"] - G.GUNS[h.name]["holds"]); put(-8, 2, 0); h.spare = 3; run(.1); ok("but only in there", h.spare == 3); ok("nothing fell over", not broke(), errors())
# the Delver who runs about at the back
class Body:
    """As much of a skeleton as he needs: his bones go with him, his head bobs, and what he is told to play is written down."""
    def __init__(s, a): s.a, s.played, s.rate, s.bones = a, [], 1., True
    def does_socket_exist(s, n): return s.bones
    def get_socket_location(s, n): on, side, up = GA.STANDING[n]; a = math.radians(s.a.rot.yaw + 90.); return s.a.at + V(100 * (math.cos(a) * on - math.sin(a) * side), 100 * (math.sin(a) * on + math.cos(a) * side), 100 * up - (8. if n == "head" else 0.))
    def play_animation(s, m, again): s.played.append((m, again))
    def set_play_rate(s, k): s.rate = k
def him(*moves, bones=True):
    old = TP.level
    def level_(name):
        old(name); a = Actor(["KitBuilt", "Delver", "RangeDelver", *moves]); a.skeletal_mesh_component = Body(a); a.skeletal_mesh_component.bones = bones; g.actors += [a, Actor(["KitBuilt", "DelverGun", "RangeDelverGun"])]
    q = arrive(level_); put(-3.8, -18.8, .14, 180.); run(.1); return q, q.delver
FULL = ("left=/a/Left", "right=/a/Right", "fwd=/a/Fwd", "die=/a/Die", "armed"); q, d = him(*FULL); h = W.held; c = d.actor.skeletal_mesh_component
ys = []; [(run(.05), ys.append((d.at[1], d.v))) for _ in range(160)]; ok("a Delver runs from side to side at the back", max(y for y, _ in ys) - min(y for y, _ in ys) > 4.5 and max(abs(v) for _, v in ys) > 4. and GA.BOX[2] + .6 < min(ys)[0] and max(ys)[0] < GA.BOX[3] - .6 and not broke(), f"{min(ys)[0]:.1f} {max(ys)[0]:.1f} {errors()}")
ok("side on, with his front to you", {m for m, _ in c.played} == {"/a/Left", "/a/Right"} and all(again for _, again in c.played) and d.actor.rot.yaw == -90.); r = d.rifle; ok("his rifle is up and points at you", abs(r.rot.yaw) < 25. and abs(r.rot.pitch) < 10. and r.at.z > 130. and abs(r.at.y / 100. - d.at[1]) < .4, f"{r.rot.yaw:.0f} {r.at.z:.0f}")
def fire(part, gun="Rifle"):
    """Aims at him where he is, and the bullet is flown at once, with him standing still for it."""
    h.name = h.want = gun; h.draw(); h.clip = None; h.loaded = G.GUNS[gun]["holds"]; h.mark_ = [9., False]; g.prints.clear(); to = d.crown if part == "head" else tuple((u + v) / 2 for u, v in zip(d.bones["pelvis"], d.bones["neck_01"]))
    a = (-3.8, -18.8, 1.76); w = tuple(v - u for u, v in zip(a, to)); m = d.met(a, tuple(u + v * 1.1 for u, v in zip(a, w))); s = object(); n = G.GUNS[gun]["holds"] if G.GUNS[gun].get("together") else G.GUNS[gun]["pellets"]
    at = tuple(u + v * m[0] / math.dist(a, to) for u, v in zip(a, w)); [q.hit(types.SimpleNamespace(name=gun, shot=s, power=1.), d, at, math.dist(a, at)) for _ in range(n)]; left = d.health; mark = list(h.mark_); run(.2); return left, mark
for gun in G.ORDER:
    d.health = GA.HEALTH; left, mark = fire("body", gun); ok("the %s does to him what it does to a player" % gun, abs(100. - left - G.PLAYER[gun]) < .01 and not mark[1] and any("%d damage" % G.PLAYER[gun] in t for t in g.prints), f"{left} {g.prints}")
d.health = GA.HEALTH; left, mark = fire("head", "Harmonica"); ok("any gun kills him with one to the head", left <= 0. and mark[1] and c.played[-1] == ("/a/Die", False) and any("Head" in t and "kills a Delver" in t for t in g.prints), str(g.prints)); y = d.at[1]; run(1.); ok("he drops, and so does his rifle", d.at[1] == y and r.at.z < 25. and d.met((-3.8, y, 1.2), (-36., y, 1.2)) is None, f"{r.at.z:.0f}"); run(GA.LIES); ok("then he is up again", d.since is None and d.health == 100. and c.played[-1][0] in ("/a/Left", "/a/Right") and r.at.z > 130.)
left, _ = fire("body"); run(9.); ok("a wound lasts while you load", d.health == left < 100.); left, mark = fire("body"); ok("so two from the rifle kill him", left <= 0. and mark[1]); run(4.)
fire("body"); run(GA.MENDS + 1.); ok("and is forgotten in the end", d.health == 100.)
e = (-3.8, -18.8, 1.76); past = lambda y, z: d.met(e, (e[0] + (d.at[0] - e[0]) * 1.05, e[1] + (d.at[1] + y - e[1]) * 1.05, e[2] + (.14 + z - e[2]) * 1.05)); ok("he is as big as he looks", past(0., 1.2) and past(.12, .7) and not past(0., .6) and not past(.35, 1.2) and not past(0., 1.95), str([bool(past(*k)) for k in ((0., 1.2), (.12, .7), (0., .6), (.35, 1.2), (0., 1.95))]))
f_ = d; hits = 0
for _ in range(12):                                                    # the real thing: aim ahead of him, fire, and let it fly
    run(.37); d.health = 100.; h.name = h.want = "Rifle"; h.draw(); h.clip = None; h.loaded = 1; h.up, h.aim, h.push, h.back = 1., 1., 0., 0.; t = 28. / 400.; g.look = aim(types.SimpleNamespace(at=(d.at[0], d.at[1] + d.v * t, d.at[2])), 1.2); h.shoot(False); h.clip = None; run(.2); hits += d.health < 100.; run(0. if d.since is None else 4.)
ok("lead him a little and you hit him", hits >= 8 and not broke(), f"{hits} of 12 {errors()}")
q, d = him("fwd=/a/Run", bones=False); run(3.); ok("without rifle moves he still runs, turned the way he goes", abs(abs((d.yaw + 180.) % 360. - 180.) - 90.) < 60. and d.actor.skeletal_mesh_component.played[-1] == ("/a/Run", True) and not broke(), f"{d.yaw:.0f} {errors()}"); d.health = 1.; h = W.held; fire("body"); run(.6); ok("and goes over when he dies", d.actor.rot.roll < -60. and not broke(), errors())
level("Surface"); run(1.); ok("a square built before there was a gallery still works", not broke() and W.loop.gallery.all == [], errors())
print(n[0], "checks,", n[1], "failed"); sys.exit(bool(n[1]))
