"""Which footstep each floor makes: every material is known, and every sound is there.  python3 Scripts/test_ground.py"""
import os, re, sys, wave
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "Content", "Python"))
import ground as Q
n = [0, 0]
def ok(name, good, note=""): n[0] += 1; n[1] += not good; print(("ok    " if good else "FAIL  ") + name, "" if good else note)
kit = open(os.path.join(ROOT, "Art", "kit.py")).read(); kit = set(re.findall(r'"(\w+)": \(', kit[kit.index("MATS = {"):kit.index("def cull")])) | {"CaveVein", "HeartFlesh", "Gut", "SacCore"}
ok("every material named is one the kit has", set(Q.IS) <= kit, str(set(Q.IS) - kit))
ok("none is two kinds of ground", sum(map(len, Q.GROUND.values())) == len(Q.IS))
for m, g in (("MI_Planks", "Wood"), ("MI_Iron", "Metal"), ("MI_Earth", "Earth"), ("MI_TileFloor", "Tile"), ("MI_Growth", "Flesh"), ("MI_Cobble", "Stone"), ("", "Stone"), ("None", "Stone")): ok("%s is %s" % (m or "nothing", g), Q.kind(m) == g, Q.kind(m))
hit = lambda name: lambda a, b: (.3, (0., 0., 1.), name, None) if a[2] > b[2] else None
ok("it looks down, not up", Q.under(hit("MI_Planks"), (0., 0., 0.)) == "Wood"); ok("nothing there counts as stone", Q.under(lambda a, b: None, (0., 0., 0.)) == "Stone")
ok("stone and water keep the sounds they had", (Q.step("Stone", 2), Q.step("Water", 3), Q.step("Wood", 5)) == ("Step_2", "Wade_3", "Step_Wood_1"))
for g in list(Q.GROUND) + ["Stone"]:
    for k in range(Q.TAKES):
        f = [p for p in (os.path.join(ROOT, "Art", d, Q.step(g, k) + ".wav") for d in ("MySounds", "Sounds")) if os.path.exists(p)]; w = wave.open(f[0]) if f else None
        if not w or not .1 < w.getnframes() / w.getframerate() < 1.5: ok("a sound for %s, take %d" % (g, k), False, str(f))
ok("there is a sound for every kind of ground", not n[1])
print(n[0], "checks,", n[1], "failed"); sys.exit(bool(n[1]))
