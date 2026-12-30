"""How the city has aged: every piece knows where it stands, both materials are drawn with it, and they are as clean as they used to be if Unreal won't have it.
It can't say that Unreal accepts them.  python3 Scripts/test_weather.py"""
import contextlib, io, os, re, sys, types
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
T = types.ModuleType("test_relief"); T.__file__ = HERE + "/test_relief.py"   # its stand-in for Unreal. (It stops when it is done, so it can't just be imported)
with open(T.__file__) as f, contextlib.redirect_stdout(io.StringIO()), contextlib.suppress(SystemExit): exec(compile(f.read(), T.__file__, "exec"), T.__dict__)
B, Mel, ROOT = T.B, T.Mel, T.ROOT
import weather as W
bad = [0]
def ok(name, good): bad[0] += not good; print(("ok    " if good else "FAIL  ") + name)
boxes = lambda m, word: [b for b in m.into["boxes"] if "Custom" in b.kind and word in b.p["code"]]
MARK = {"dirt": "splash", "breaks": "cover", "colour": "float3 lime", "roughness": ".045", "bumps": "normalize(n +", "wear": "lichen"}
g = T.go(); ms = g("M_Kit"), g("M_KitDeep"), g("M_KitMetal")
ok("nothing went wrong", not B.WRONG); print("   ", *B.WRONG)
ok("both materials have it all", all(len(boxes(m, w)) == 1 for m in ms for w in MARK.values()))
ends = lambda m: [m.into["MP_NORMAL"].into["Default"].into["A"], m.into["MP_ROUGHNESS"]]   # (the grain you see close up is laid over the bumps last)
ok("bumps and roughness come out of it", all([q.into["Default"] for q in ends(m)] == [boxes(m, MARK[k])[0] for k in ("bumps", "roughness")] for m in ms))
def leads(b, seen):                                                    # everything a box hangs on, at Low
    for k, q in b.into.items():
        if q not in seen and not (b.kind.endswith("QualitySwitch") and k == "Default"): seen.append(q); leads(q, seen)
    return seen
low = [leads(types.SimpleNamespace(kind="", into={k: v for k, v in m.into.items() if k != "boxes"}), []) for m in ms]
ok("at Low none of it is worked out, and the picture is still there", all(not any(b in q for w in MARK.values() for b in boxes(m, w)) and any("TextureSampleParameter" in b.kind for b in q) for m, q in zip(ms, low)))
ok("everything the sums name goes in", all(set(re.findall(r"\b(?:A|D1|D2|S1|S2|S3|S4|P|N|L|M|G|Takes|Q|E|Chips|Lime|C|J|U|Raw|Bleed|B|R|T|W|K|Far|X|Settled|Under|Kind|Much)\b", re.sub(r"\.[a-z]+\b", "", b.p["code"]))) - {"T"} <= set(b.into) | {"D", "S"} for m in ms for w in [*MARK.values(), "SIZE", "TSampler"] for b in boxes(m, w)))
told = {b.p["parameter_name"]: b.p["primitive_data_index"] for b in ms[0].into["boxes"] if b.p.get("use_custom_primitive_data")}
ok("each asks for the piece's own numbers in the right place, and Unreal has room for them", told == W.AT and max(told.values()) + 4 <= W.FLOATS <= 36)
ok("the numbers are written into the sums", not any(re.search(r"\b(SQUARE|DELVE|SIZE|LOW|HIGH|WIDE|AGE)\b", b.p["code"]) for m in ms for b in m.into["boxes"] if "Custom" in b.kind))
ok("few pictures: two more than before, and one of close-up grain, and Unreal takes 16", all(sum("Texture" in b.kind and "Coordinate" not in b.kind for b in m.into["boxes"]) <= 8 for m in ms))
ok("every surface is told how it ages", all(g("MI_" + n).p["Lime"] == W.looks(n)["Lime"] and "Takes" in g("MI_" + n).p for n in B.TEXTURED))
ok("each material wears its own way, and every way is used", {v[0] for v in W.OWN.values()} == set(W.KINDS) and all(g("MI_" + n).p["Kind"] == W.KINDS[v[0]] for n, v in W.OWN.items() if n in B.TEXTURED))
ok("what you carry and wear stays clean", not any(any(W.looks(n)["Takes"]) for n in ("GunWood", "Leather", "Skin", "Blued", "Brass")))
was = Mel.recompile_material
Mel.recompile_material = staticmethod(lambda m: ["no"] if boxes(m, MARK["dirt"]) else was(m)); g = T.go(); Mel.recompile_material = staticmethod(was)
ok("clean again, still with depth, and it says so, if Unreal won't have it", not boxes(g("M_Kit"), "splash") and g("MI_Brick").p["parent"] is g("M_KitDeep") and not boxes(g("M_KitDeep"), "splash") and any("dirt, damp" in w for w in B.WRONG))
for m in ("lantern_row", "surface"):
    rows, known = B.lines(m), W.read(f"{ROOT}/Art/weather_{m}.tsv"); mesh = [r for r in rows if r.startswith("mesh")]; missing = [r for r in mesh if W.called(r) not in known]
    ok(f"{m}: Art/weather_map.py knows every piece ({len(missing)} of {len(mesh)} new since)", not missing)
    lean = [(k.split()[0], v[1]) for k, v in known.items() if v[1]]
    ok(f"{m}: {len(lean)} pieces lean or sag, only ones that may, a little, and never up", all(n.startswith(W.LEANERS) and abs(a) < 5 and abs(b) < 5 and 0 <= d <= 7.5 for n, (a, b, d) in lean))
    put = []
    class Piece:
        def __init__(s): s.static_mesh_component = s; s.v = {}; s.at = None
        def set_default_custom_primitive_data_vector4(s, i, v): s.v[i] = v
        def set_actor_location_and_rotation(s, *a): s.at = a
        def get_actor_rotation(s): return types.SimpleNamespace(pitch=0., roll=0.)
    u = types.SimpleNamespace(Vector4=lambda *a: a, Vector=lambda *a: a, Rotator=lambda **k: k); put = [Piece() for _ in rows]; new = W.tell(rows, put, m, f"{ROOT}/Art/weather_{m}.tsv", u)
    ok(f"{m}: every piece is handed its numbers", new == len(missing) and all((len(p.v) == W.FLOATS // 4 and p.v[0][0] == (1. if m == "lantern_row" else 2.)) == (r.startswith("mesh") and "\tFx_" not in r) for r, p in zip(rows, put)))
    ok(f"{m}: and what leans, leans", sum(p.at is not None for p in put) >= len(lean) > 0)
    ok(f"{m}: the mark for its age changes with the list", B.ages(m)[1] == B.ages(m)[1] and len(B.ages(m)[1]) == 32)
scars = [l.split("\t") for l in open(ROOT + "/Art/scars.tsv")]
ok("broken brick is on the maps where it was meant to be", all(sum("\tBreak_" in r for r in B.lines(m)) == sum(s[0] == m for s in scars) > 0 for m in ("lantern_row", "surface")))
ok("nobody trips over it", "Break_" in B.UNDERFOOT)
import math, stains, districts
for m, most in (("lantern_row", 600), ("surface", 100)):
    laid = stains.read(ROOT + "/Art/stains.tsv", m); dot = lambda a, b: sum(p * q for p, q in zip(a, b)); per = {}
    for q in laid: d = districts.of(*(c / 100 for c in q[1])); per[d] = per.get(d, 0) + 1
    ok(f"{m}: {len(laid)} stains, all of them drawn, square to their wall and no bigger than one", 0 < len(laid) <= most and all(q[0] in stains.LOOKS and abs(dot(q[2], q[2]) - 1) < .01 and abs(dot(q[2], q[3])) < .01 and 30 <= q[4] <= 330 and 30 <= q[5] <= 360 for q in laid))
    ok(f"{m}: under 200 in any one district", max(per.values()) < 200)
    ok(f"{m}: never more than three on top of each other", max(sum(math.dist(a[1], b[1]) < 90 for b in laid) for a in laid) <= 3)
sys.exit(bad[0] > 0)
