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
level("Surface"); run(1.); ok("a square built before there was a gallery still works", not broke() and W.loop.gallery.all == [], errors())
print(n[0], "checks,", n[1], "failed"); sys.exit(bool(n[1]))
