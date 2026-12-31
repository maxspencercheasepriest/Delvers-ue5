"""Checks what moves by itself: that the graphics card's own sums keep things where they belong, and that everything is put down somewhere sensible.  python3 Scripts/test_stir.py"""
import collections, math, os, shutil, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [ROOT + "/Content/Python", ROOT + "/Scripts"]
import districts, stir, water, wading
bad = [0]
def ok(name, good, note=""): bad[0] += not good; print(("ok    " if good else "FAIL  ") + name, note)
rows = {m: [l.rstrip("\n") for l in open(f"{ROOT}/Art/{m}.tsv") if l.strip()] for m in ("lantern_row", "surface")}; traced = stir.read(ROOT + "/Art/stir.tsv")
under, top = stir.spots(rows["lantern_row"], traced), stir.spots(rows["surface"]); many = collections.Counter(q[0] for q in under)
ok("there are moths, spores, leaks and split pipes in the city", all(many[n] >= m for n, m in (("Fx_Moths", 60), ("Fx_Spores", 30), ("Leak_Puddle", 40), ("Leak_Pipe", 12))), dict(many))
ok("every leak has its puddle and every split pipe its steam", many["Fx_Leak"] == many["Leak_Puddle"] and many["Fx_Jet"] == many["Leak_Pipe"])
ok("the square has only moths", {q[0] for q in top} == {"Fx_Moths"} and len(top) > 5, len(top))
where = collections.Counter(districts.of(*(v / 100 for v in q[1:4])) for q in under if q[0] in ("Leak_Puddle", "Leak_Pipe", "Fx_Moths")); ok("every hall has something", all(where[h] >= 5 for h in [districts.OLD, *districts.HALLS]), dict(where))
wading.read(ROOT + "/Art/lantern_row.tsv", "LanternRow"); ok("no puddle lies in the water", not any(water.covers(r, x, y) and abs(r["top"] - z) < 60 for n, x, y, z, *_ in under if n == "Leak_Puddle" for r in (*water.RIVERS["LanternRow"], *water.SHALLOW["LanternRow"])))
ok("a drop can fall from every roof in time", all(math.sqrt(2 * h / 981) < stir.DROPS["LAND"] for k, *_, h in traced if k == "leak") and math.sqrt(2 * stir.ROOF / 981) < stir.DROPS["LAND"])
ok("the same place always moves the same", stir.spots(rows["surface"]) == top); ok("no name of a number is left in the sums", not [n for n in stir.SUMS for k, v in stir.SUMS[n].items() if not isinstance(v, tuple) and k in stir.sums(n)])
if not shutil.which("clang++"): print("      (the sums themselves need clang++, which isn't here)"); sys.exit(bad[0] > 0)
import stir_sums; S = stir_sums.Sums(); T = np.arange(0, 120, .05, np.float32); t_ = T[:, None]
corners = lambda i: [(i + a, b) for a, b in ((.1, .1), (.9, .1), (.9, .9), (.1, .9))]
# cloth and chains
for name in ("Te_Washing_A", "Banner", "Th_Curtain", "Chain_Long"):
    _, high, long, far, flap, wall = stir.swayed(name); z = high - long; go = lambda z, x=30.: S("SWAY_MOVE", L=(x, 0., z), T=t_, HOW=stir.how(.3, flap, wall), TOP=high, LONG=long, FAR=far); foot, head = go(z), go(high); open_ = wall < 0
    ok(f"{name}: its top stays put, its foot moves a hand's breadth or two, gently", np.abs(head).max() < 1e-3 and far * .5 < np.abs(foot[:, :2]).max() < far * (2.2 if open_ else 1.6) and np.abs(np.diff(foot, axis=0)).max() / .05 < (130 if open_ else 90), "%.1f cm, %.0f cm a second" % (np.abs(foot).max(), np.abs(np.diff(foot, axis=0)).max() / .05))
    if wall > 0: ok(f"{name}: never goes into the wall", foot[:, 1].min() > -.01)
_, high, long, far, *_ = stir.swayed("Te_Washing_A"); blown = lambda x, yaw: S("SWAY_MOVE", L=(30., 0., -110.), T=t_, **dict(zip(("HOW", "TOP", "LONG", "FAR"), stir.hangs("Te_Washing_A", x * stir.DRAUGHT["WINDX"], x * stir.DRAUGHT["WINDY"], 0., yaw))))[:, 1]
near, on = blown(0., 0.), blown(stir.GUSTS["APART"] / 3, 0.); n_ = int(stir.GUSTS["EVERY"] / .05); soft = lambda v: np.convolve(np.abs(v), np.ones(40) / 40, "same"); each = lambda v: np.mean([soft(v)[i * n_:(i + 1) * n_] for i in range(1, 7)], 0); late = ((np.argmax(each(on)) - np.argmax(each(near))) % n_) * .05
ok("washing hangs nearly still between gusts and swings when one comes", each(near).min() < .3 * each(near).max(), "%.0f and %.0f cm" % (each(near).min(), each(near).max())); ok("a gust goes down the street, from one line to the next", abs(late - stir.GUSTS["EVERY"] / 3) < 2.5, "%.1f s later" % late)
ok("and blows them all the same way, whichever way they are turned", near.mean() > 2 and blown(0., 180.).mean() < -2)
ok("a model that isn't told how it hangs doesn't move", not S("SWAY_MOVE", L=(9., 0., -90.), T=t_, HOW=0., TOP=0., LONG=0., FAR=0.).any())
import weather
ok("how a thing hangs and how it has aged are kept in different places", weather.FLOATS <= stir.SWAY_AT and stir.SWAY_AT + 4 <= 36 and all(q[4:6] in stir.KINDS for q in stir.SWAY.values()))
# drops
for F, H in ((.1, 250.), (.5, 600.), (.93, 890.)):
    every = stir.DROPS["EVERY"] + stir.DROPS["MORE"] * F; t = np.arange(0, every, 1 / 240, np.float32); mid = np.mean([S("DROP_MOVE", U=u, T=t[:, None], F=F, HIGH=H) for u in corners(0)], 0); wide = np.ptp([S("DROP_MOVE", U=u, T=t[:, None], F=F, HIGH=H) for u in corners(0)], 0)[:, 1]
    now = (t / every + F) % 1 * every; seen = wide > .1; z = mid[:, 2]; lands = now[seen].max(); fall = math.sqrt(2 * H / 981)
    beads = np.max([np.ptp([S("DROP_MOVE", U=u, T=t[:, None], F=F, HIGH=H) for u in corners(i)], 0)[:, 1] for i in range(1, 8)], 0) > .05; lean = S("RING_LEAN", P=(6., 0.), T=t[:, None], F=F); first = now[(np.abs(lean[:, 0]) > .1) & (now > stir.DROPS["LAND"] - .3)].min()
    ok(f"a drop from {H / 100:.1f} m falls as things fall, and the splash and the ring start when it lands", abs(lands - 1.5) < .02 and z[seen & (now < 1.5 - fall)].min() > H - 1 and abs(now[beads].min() - 1.5) < .03 and 0 <= first - 1.5 < .3 and z[seen].min() > -1, "lands %.2f, ring at 6 cm %.2f" % (lands, first))
away = np.abs(S("RING_LEAN", P=(52., 0.), T=t_, F=.4)[:, 0]).max(); near = np.abs(S("RING_LEAN", P=(8., 0.), T=t_, F=.4)[:, 0]).max(); ok("rings die away before the puddle's edge", away < near * .25, "%.2f against %.2f" % (away, near))
g = np.stack(np.meshgrid(np.linspace(0, 15.99, 400), np.linspace(0, 15.99, 400)), -1).reshape(-1, 2); still = np.mean([(np.abs(S("RAIN_LEAN", P=g, T=float(t))[:, :2]).max(1) > .015).mean() for t in range(0, 40, 4)]); edge = np.abs(S("RAIN_LEAN", P=np.stack([np.full(3000, .001), np.linspace(0, 16, 3000)], 1), T=11.)[:, :2]).max(); ok("the street puddles have rings here and there, and no seams", 0.02 < still < .5 and edge < .06, "%.0f%% of it moving, %.3f at a seam" % (still * 100, edge))
# moths, spores, dust, steam
p = np.stack([np.mean([S("MOTH_MOVE", U=u, T=t_, F=.4) for u in corners(2 * i)], 0) for i in range(stir.MOTHS["MANY"])]); r = np.linalg.norm(p[..., :2], axis=-1); v = np.linalg.norm(np.diff(p, axis=1), axis=-1) / .05
ok("moths keep round the lantern, outside its glass", 9 < r.min() and r.max() < 85 and np.abs(p[..., 2]).max() < 25, "%.0f to %.0f cm off" % (r.min(), r.max())); ok("and fly at a moth's pace", 25 < np.median(v) < 160 and v.max() < 480, "%.0f cm a second, %.0f at most" % (np.median(v), v.max()))
i = np.arange(stir.MOTES["MANY"]); U = np.stack([i % stir.ROW + .1, i // stir.ROW + .1], 1); box = stir.MOTES["BOX"]
def dust(cam, t): return np.asarray(cam) + S("MOTE_MOVE", U=U, T=t, C=[(c / box) % 1 for c in cam])
a, b = dust((41000., 12000., -700.), 50.), dust((41020., 12010., -700.), 50.); same = np.linalg.norm(a - b, axis=1); ok("dust stays where it is when you walk through it", (same < 1.).mean() > .93, "%.0f%% of it" % (100 * (same < 1.).mean()))
q = dust((41000., 12000., -700.), 51.); d = np.linalg.norm(q - a, axis=1); ok("and only drifts", .5 < np.median(d) < 25, "%.1f cm in a second" % np.median(d)); ok("and is always round you", np.abs(a - (41000., 12000., -700.)).max() < box * .55)
# Unreal keeps where a corner is on its picture in 16 bits, and turns the picture upside down: a speck whose corners no longer agree on its number is drawn as a line from one place to another
sys.path.insert(0, ROOT + "/Art"); import read_fbx
torn = {}
for n in ("Motes", "Moths", "Spores", "Leak", "Jet", "Vent", "Fall", "Plume", "Steam", "Mist", "Ash", "Ember", "Burst", "Drip40"):
    u = np.array(read_fbx.model("Fx_" + n)["uv"], float).reshape(-1, 3, 2)
    for v in (u, u * (1, -1) + (0, 1)): k = np.floor(v.astype(np.float16)); torn[n] = torn.get(n, 0) + int((k != np.floor(v)).any((1, 2)).sum() + (k != k[:, :1]).any((1, 2)).sum())
ok("every corner of a speck still knows which speck it is in Unreal's rough numbers", not any(torn.values()), {n: q for n, q in torn.items() if q})
u = np.array(read_fbx.model("Fx_Motes")["uv"], float).reshape(-1, 3, 2); u = u[u[:, 0, 0] > 0]
for v in (u, u * (1, -1) + (0, 1)):
    q = S("MOTE_MOVE", U=v.astype(np.float16).astype(float).reshape(-1, 2), T=50., C=(.3, .6, .1)).reshape(-1, 3, 3); long = np.linalg.norm(q - q[:, :1], axis=-1).max()
    ok("no speck of dust is longer than a crumb", long < 2.5 and len(np.unique(np.round(q.mean(1)[::2], 2), axis=0)) == stir.MOTES["MANY"], "%.1f cm at most" % long)
s = np.stack([S("SPORE_MOVE", U=(i + .5, .5), T=t_, F=.2) for i in range(stir.SPORES["MANY"])]); ok("spores rise from the growth and stay near it", s[..., 2].min() > 0 and s[..., 2].max() < stir.SPORES["RISE"] + 90 and np.linalg.norm(s[..., :2], axis=-1).max() < stir.SPORES["AROUND"] + 1.5 * stir.SPORES["SWAY"])
j = np.stack([S("JET_MOVE", U=(i + .5, .5), T=t_, F=.2, D=(1., 0., 0.)) for i in range(stir.JET["MANY"])]); k = np.stack([S("JET_THICK", U=(i + .5, .5), T=t_, F=.2, K=(.8, .8, .8)) for i in range(stir.JET["MANY"])])
ok("steam starts at the split and is blown along the wall", j[..., 0].min() > -1 and stir.JET["FAR"] * .8 < j[..., 0].max() <= stir.JET["FAR"] + 1); ok("it comes in gusts, and no puff pops in or out", k.max() < 1 and np.ptp(k.sum(0)) > .4 * k.sum(0).max() and k[(j[..., 0] < 1.)].max() < .05, "%.2f at its thickest" % k.max())
v = np.stack([S("VENT_MOVE", U=(i + .5, .5), T=t_, F=.2) for i in range(stir.VENT["MANY"])]); k = np.stack([S("VENT_THICK", U=(i + .5, .5), T=t_, F=.2, K=(.8, .8, .8)) for i in range(stir.VENT["MANY"])])[..., 0]
low = v[..., 2] < 20; ok("steam comes up out of the grate, and thins out as it rises", np.abs(v[low][:, :2]).max() < 62 and v[..., 2].min() > 0 and v[..., 2].max() < stir.VENT["RISE"] + 10 and k.max() < .8 and k[v[..., 2] > .93 * stir.VENT["RISE"]].max() < .1 and k[v[..., 2] < 9].max() < .05, "%.2f at its thickest" % k.max())
each_ = stir.FALL["BEADS"] + 1
for H in (1400., 2600.):
    f = np.stack([S("FALL_MOVE", U=(j * each_ + .5, .5), T=t_, F=.3, HIGH=H) for j in range(stir.FALL["MANY"])]); wide = np.stack([np.ptp([S("FALL_MOVE", U=u, T=t_, F=.3, HIGH=H) for u in corners(j * each_)], 0)[:, 1] for j in range(stir.FALL["MANY"])]) > .1
    fast = np.diff(f[..., 2], axis=1)[wide[:, 1:] & wide[:, :-1]] / .05; land = [T[1:][wide[j, :-1] & ~wide[j, 1:]] for j in range(len(f))]; ring = max(float(np.abs(S("POOL_LEAN", P=f[0, wide[0]][0, :2] + (7., 0.), T=float(land[0][3] + d), F=.3)[0, 0])) for d in np.arange(0, .6, .03))
    ok(f"drops from {H / 100:.0f} m up fall as things fall, into the pool, which rings where they land", -math.sqrt(2 * 981 * H) * 1.05 < fast.min() < -.9 * math.sqrt(2 * 981 * H) and np.linalg.norm(f[..., :2], axis=-1).max() < stir.FALL["POOL"] and ring > .1 and all(len(q) > 15 for q in land), "%.0f m a second, one every %.1f s" % (-fast.min() / 100, 120 / sum(map(len, land))))
ok("no steam, pool or grate lies in the water", not any(water.covers(r, x, y) and abs(r["top"] - z) < 60 for n, x, y, z, *_ in under if n in ("Fall_Pool", "Street_Grate") for r in (*water.RIVERS["LanternRow"], *water.SHALLOW["LanternRow"])))
ok("every hall has grates, falling drops and more washing where people lived", all(sum(q[0] == k and districts.of(*(c / 100 for c in q[1:4])) == h for q in traced) >= m for h in [districts.OLD, *districts.HALLS] for k, m in (("grate", 4), ("fall", 3))) and sum(q[0] in stir.LINES for q in traced) > 20, dict(collections.Counter(q[0] for q in traced)))
sys.exit(bad[0] > 0)

