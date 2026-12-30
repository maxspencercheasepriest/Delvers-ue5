"""The colours of the districts, the flicker, the mist and the picture (Content/Python/lamps.py), without Unreal.  python3 Scripts/test_lighting.py"""
import collections
import math
import os
import shutil
import sys
import types

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HOME, "Content", "Python"))
import districts
import lamps as LA

bad = 0


def ok(what, good, more=""):
    global bad
    bad += not good
    print(("ok    " if good else "WRONG ") + what + (": " + more if more else ""))


rows = [l.rstrip("\n").split("\t") for l in open(os.path.join(HOME, "Art", "lantern_row.tsv"))]
lights = [(q[1], *(float(v) / 100. for v in q[2:5]), tuple(float(v) for v in q[5:8]), float(q[8])) for q in rows if q[0] == "light"]
seen, was, now, moods, warm = collections.defaultdict(list), 0., 0., collections.Counter(), collections.Counter()
for kind, x, y, z, c, w in lights:
    c2, w2 = LA.look(kind, x, y, z, c, w)
    if kind in ("Growth", "Fire", "Window", "Moon") and (c2, w2) != (c, w):
        ok("growths and flames keep their own light", False, kind)
    moods[LA.mood(kind, x, y, z)] += 1
    if kind in ("Lamp", "Inside") and c in LA.PLAIN:
        seen[LA.zone(x, y, z)].append(c2)
        was, now = was + LA.lum(c) * w, now + LA.lum(c2) * w2
ok("every lamp's place has a look", set(seen) <= set(LA.ZONES), str(sorted(seen)))
ok("all in all the lamps are as bright as they were", abs(now / was - 1.) < .05, "%.3f" % (now / was))
ratio = {n: sum(c[2] / c[0] for c in q) / len(q) for n, q in seen.items()}
ok("the Infirmary and the Gaol are cold, the Terraces and the Works are not", min(ratio["Infirmary"], ratio["Gaol"]) > .7 and max(ratio["Terraces"], ratio["Works"]) < .4, str({k: round(v, 2) for k, v in ratio.items()}))
ok("no colour is stronger than Unreal can hold", all(0. <= v <= 1. for q in seen.values() for c in q for v in c))
odd = agree = many = 0
glass = [(q[1], *(float(v) / 100. for v in q[2:5])) for q in rows if q[0] == "mesh" and q[1] in ("IchorLamp_Wall", "IchorLamp_Post", "Ichor_Ceiling", "Mine_Lamp")]
for n, x, y, z in glass:
    d, l = min((math.dist((x, y, z + (3. if n.endswith("Post") else 0.)), q[1:4]), q) for q in lights if q[0] in ("Lamp", "Inside"))
    if d < 2. and l[4] in LA.PLAIN:
        many += 1
        agree += (LA.glass(x, y, z, n == "Ichor_Ceiling") or "Amber") == LA.name(*l[1:4], l[0] == "Inside")
ok("a lamp's glass is the colour of its light", agree / many > .93, "%d of %d" % (agree, many))
ok("some lamps waver, most don't", .2 < (moods["Gentle"] + moods["Failing"]) / sum(q[0] in ("Lamp", "Inside") for q in lights) < .45, str(dict(moods)))
for how in ("Gentle", "Failing", "Flame", "Ripple"):
    v = [LA.gutter(how, i * .01, 34) for i in range(12000)]
    turns = [i for i in range(1, len(v) - 1) if (v[i] - v[i - 1]) * (v[i + 1] - v[i]) < 0]
    big = sum(abs(v[a] - v[b]) > .2 for a, b in zip(turns, turns[1:])) / 120.                          # swings a second, each half a flash
    ok(how + " light stays in bounds and never strobes", 0. < min(v) and max(v) <= 1. and big / 2 < 3. and (how == "Failing" or min(v) > .65), "%.2f to %.2f, %.2f big flashes a second" % (min(v), max(v), big / 2))

import ballistics
ok("a bullet takes every colour of lamp for glass", {ballistics.kind("MI_Lamp_" + n) for n in LA.LOOKS} | {ballistics.kind("MI_Lamp"), ballistics.kind("MI_Bulb")} == {"glass"})

# the Theatre's bulbs
kinds = {v: k for k, v in LA.BULB_KINDS.items()}
bulbs = [LA.bulb(-8.3 + i * .55, j * 1.7, 7.9) for i in range(31) for j in range(40)]
many = collections.Counter(kinds[q[:2]] for q in bulbs)
ok("most bulbs burn steadily, some have a loose contact, a few are failing and a few are dead", many["Steady"] > .6 * len(bulbs) and many["Loose"] > many["Failing"] > .03 * len(bulbs) and .08 < many["Dead"] / len(bulbs) < .18, str(dict(many)))
if shutil.which("clang++"):
    sys.path.insert(0, os.path.join(HOME, "Scripts"))
    import numpy as np
    import stir_sums
    S, T = stir_sums.Sums(), np.arange(0., 600., .02, np.float32)[:, None]
    lows = {}
    for how, paint in [*LA.BULB_KINDS.items(), ("Slipping", (1., 1.))]:   # (steady ones with a poor contact)
        v = np.stack([S("BULB_BURN", S=(*paint, .34 + k / 14. if how == "Steady" else k / 30. if how == "Slipping" else k / 9.), T=T) for k in range(10)])
        red = v[..., 0]
        fastest = 0.
        for q in red:                                                  # pairs of opposite changes of a tenth or more, in the busiest second: that is what counts as a flash
            last, way, turns = q[0], 0, []
            for t, a in zip(T[:, 0], q):
                if abs(a - last) >= .1 and (a > last) != (way > 0) or way == 0 and abs(a - last) >= .1:
                    way = 1 if a > last else -1
                    turns.append(t)
                    last = a
                elif (a - last) * way > 0:
                    last = a
            fastest = max([fastest] + [sum(t <= u < t + 1. for u in turns) / 2. for t in turns])
        lows[how] = red.min(), red.max(), red.mean()
        ok(how + " bulbs stay in bounds and never strobe", 0. <= v.min() and v.max() <= 1.001 and fastest < 3., "%.2f to %.2f, %.2f on average, %.1f flashes in the busiest second" % (*lows[how], fastest))
    ok("dead ones are dark, steady ones steady, and the others go nearly out, so that it shows, and come back", lows["Dead"][1] == 0. and lows["Steady"][0] > .88 and max(lows["Loose"][0], lows["Slipping"][0]) < .05 and lows["Slipping"][2] > .6 and lows["Failing"][0] < .1 and lows["Failing"][1] > .8)
    a, b = (S("BULB_BURN", S=(1., 0., k), T=T)[:, 0] for k in (.3, .304))
    ok("no two flicker together", abs(np.corrcoef(a, b)[0, 1]) < .3, "%.2f" % np.corrcoef(a, b)[0, 1])

# mist and the light off the water
most = 0
for _, x, y, z, _, _ in lights:
    there = districts.seen(x, y, z)
    most = max(most, sum(districts.of(*m[:3]) in there for m in LA.MIST))
near = [(a[:2], b[:2]) for i, a in enumerate(LA.MIST) for b in LA.MIST[:i] if math.dist(a[:3], b[:3]) < (a[3] + b[3]) * .75]
ok("few mists are drawn at once, and they hardly overlap", most <= 8 and not near, "%d at most, %s" % (most, near))
wet = [tuple(float(v) / 100. for v in q[2:5]) for q in rows if q[0] == "mesh" and q[1] in ("Canal_Ichor", "Sewer_Water", "Sewer_Pool", "Ga_Pond", "Wy_Water")]
dry = [s for s in LA.SHIMMER if districts.of(*s) != "Docks" and min(math.dist(s, w) for w in wet) > 6.]
ok("the cool light is over water", not dry, str(dry))
ok("everything is in the part of the city it is drawn with", all(districts.of(*s) == districts.of(s[0], s[1], s[2] + .5) for s in LA.SHIMMER))

# Lumen
names = collections.Counter(q[1] for q in rows if q[0] == "mesh")
ok("the great buildings Lumen is told about are all in the city", all(names[n] and os.path.exists(os.path.join(HOME, "Art", "Meshes", "SM_%s.fbx" % n)) for n in LA.ONE_PIECE), str([n for n in LA.ONE_PIECE if not names[n]]))

# the picture
for n in [None] + list(LA.GRADES):
    g = LA.grade(n)
    ok("the picture in %s is as bright as elsewhere" % (n or "the rest"), all(abs(LA.lum(g[k]) - 1.) < 1e-6 for k in ("color_gain_shadows", "color_gain_highlights")) and .75 < g["color_saturation"][3] < 1.1 and g["color_contrast"][3] < 1.1)
ok("every graded place exists", set(LA.GRADES) <= set(LA.ZONES))


class Actor:
    def __init__(self, tags, at=(0., 0., 0.)):
        self.tags, self.at, self.full, self.told, self.weight = tags, types.SimpleNamespace(x=at[0] * 100., y=at[1] * 100., z=at[2] * 100.), 10., [], None
        self.point_light_component = self
    def actor_has_tag(self, t): return t in self.tags
    def get_actor_location(self): return self.at
    def get_editor_property(self, k): return self.full
    def set_editor_property(self, k, v): self.weight = v
    def set_intensity(self, v): self.told.append(v)


infirmary = next(q[1:4] for q in lights if q[0] == "Inside" and LA.zone(*q[1:4]) == "Infirmary")
street = (5., 0., 1.)
all_ = [Actor(["Flicker", "Gentle"], (infirmary[0] + i, infirmary[1], infirmary[2])) for i in range(30)] + [Actor(["Flicker", "Flame"], street)] + [Actor(["Grade:" + n]) for n in LA.GRADES]
U = types.SimpleNamespace(GameplayStatics=types.SimpleNamespace(get_all_actors_with_tag=lambda w, t: [a for a in all_ if t in a.tags]))
L = LA.Living(None, U)
for i in range(300):
    L.tick(i / 60., infirmary)
g = next(a for a in all_ if a.tags == ["Grade:Infirmary"])
ok("only the nearest lamps are touched", sum(bool(a.told) for a in all_[:31]) == LA.MOST and not all_[30].told)
ok("the Infirmary's picture comes up", g.weight == 1. and all(a.weight is None for a in all_[31:] if a is not g))
for i in range(300, 700):
    L.tick(i / 60., street)
ok("and goes again, and the lamps left behind burn as before", g.weight == 0. and all_[0].told[-1] == 10. and len(all_[30].told) > 20)
sys.exit(bool(bad))
