"""Walks somebody through the sewer water and checks what it does.  python3 Scripts/test_wading.py"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "Content", "Python"))
import wading as WD, water as W
n = [0, 0]
def ok(name, good, note=""): n[0] += 1; n[1] += not good; print(("ok    " if good else "FAIL  ") + name, note)
all_ = WD.read(os.path.join(ROOT, "Art", "lantern_row.tsv"), "LanternRow")
ok("the sewers have water in them", len(all_) > 20, len(all_))
def walk(speed, sec=3., x0=-5900., y=1000., feet=-850., dt=1 / 60.):
    """Along the first channel, in its bed."""
    q, did = WD.Wader(all_), []
    for i in range(int(sec / dt)): did += [(i * dt,) + d for d in q.tick(i * dt, {"you": (x0 + speed * i * dt, y, feet)})]
    return q, did
rings = lambda did: [d for d in did if d[1] == "ring"]
q, slow = walk(150.); q2, fast = walk(550., 1.8); q3, still = walk(0.)
ok("walking leaves a ring every step or so", 5 <= len(rings(slow)) <= 12, len(rings(slow)))
ok("running leaves more, and harder ones", len(rings(fast)) / 1.8 > len(rings(slow)) / 3. and max(d[5] for d in rings(fast)) > max(d[5] for d in rings(slow)))
ok("no ring is lost while it can still be seen, at a walk", len([d for d in rings(slow) if d[0] > 3. - WD.LIFE]) <= WD.RINGS)
ok("running kicks up splashes, walking does not", any(d[1] == "splash" for d in fast) and not any(d[1] == "splash" for d in slow))
ok("standing still barely moves it", 0 < len(rings(still)) <= 2 and max(d[5] for d in rings(still)) < .2)
ok("it knows you are in it", q.stir("you") is not None and q2.stir("you") > q.stir("you"))
q, dry = walk(300., 2., feet=-800.); ok("nothing on the ledge beside it", not dry and q.stir("you") is None)
q, did = WD.Wader(all_), []
for i in range(60): z = max(-850., -640. - 500. * (i / 60.)); did += q.tick(i / 60., {"you": (-5900., 1000., z)})
ok("jumping in makes a big splash", any(d[0] == "splash" and d[4] > .4 for d in did), did[:2])
did = q.tick(1.1, {"you": (-5900., 1150., -800.)}); ok("getting out leaves one last ring", [d[0] for d in did] == ["ring"])
k = W.struck("LanternRow", (-59., 10., -6.), (-59., 10., -9.)); ok("a bullet hits the water, not the bed", k is not None and abs(k - 2.12) < .01, k)
ok("a bullet beside it doesn't", W.struck("LanternRow", (-59., 11.5, -6.), (-59., 11.5, -9.)) is None)
ok("the river is still there", W.struck("LanternRow", (60., 0., 1.), (60., 0., -3.)) is not None)
q, did = WD.Wader(all_ + W.RIVERS["LanternRow"]), []
for i in range(180): did += q.tick(i / 60., {"you": (6000., i * 170. / 60., -115. - W.FLOAT)})
ok("swimming in the river leaves rings too", len(rings([(0,) + d for d in did])) > 5)
pond = next(r for r in all_ if r["round"]); ok("the pond is round", q.top(pond["at"][0] + 500., pond["at"][1], pond["top"] - 40.) and not q.top(pond["at"][0] + 560., pond["at"][1] + 560., pond["top"] - 40.))
print(n[0], "checks,", n[1], "failed"); sys.exit(bool(n[1]))
