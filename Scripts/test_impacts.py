"""What bullets knock out of things and the marks they leave: the numbers, the pictures and the lines that throw the specks about.  python3 Scripts/test_impacts.py"""
import math, os, struct, sys, types
from unittest.mock import MagicMock
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(ROOT, "Content", "Python"), os.path.join(ROOT, "Scripts")]
import impacts as I, ground, ballistics as B, shader
n = [0, 0]
def ok(name, good, note=""): n[0] += 1; n[1] += not good; print(("ok    " if good else "FAIL  ") + name, note)
kinds = {I.look("MI_" + m) for m in list(ground.IS) + list(B.KIND) + ["Brick", "Ashlar", "Whatever", ""]} - {"Water"}
ok("every surface has a burst, dust and a mark", all(k in I.BURST and k in I.DUST and k in I.MARK and k in I.CELLS for k in kinds), str(sorted(kinds)))
ok("brick, stone, wood, iron and mud differ", [I.look("MI_" + m) for m in ("Brick", "Ashlar", "Planks", "Plate", "Earth", "TileWhite", "Cloth", "CaveFlesh")] == ["Brick", "Stone", "Wood", "Metal", "Earth", "Tile", "Cloth", "Flesh"])
ok("no burst wants more specks than there are", all(b[0] <= I.SPECKS for b in I.BURST.values()))
def size(name):
    with open(os.path.join(ROOT, "Art", "Textures", name + ".png"), "rb") as f: return struct.unpack(">II", f.read(24)[16:])
ok("the pictures are there", size("T_FxMarks_B") == size("T_FxMarks_N") == (1024, 2048) and size("T_FxSplats_B") == size("T_FxSplats_N") == (1024, 1024) and os.path.exists(os.path.join(ROOT, "Art", "Meshes", "SM_Fx_Burst.fbx")))
ok("every mark is inside its picture", all(l + w <= 1 and t + h <= 1 for c in I.CELLS.values() for _, l, t, w, h in c))
for k in sorted(I.BURST):
    life = I.BURST[k][7]; mid = lambda s: [sum(p[i] for p in s) / 4 for i in range(3)]
    a, late, end, stay = (shader.specks(k, t)[1:] for t in (.05, life * .75, life, .05)); seen = [s for s in a if math.dist(s[0], s[2]) > .02]; m, q = [mid(s) for s in seen], [mid(s) for s in late[:I.BURST[k][0]]]
    ok(k + ": thrown out of the wall, then falls, then is gone", len(seen) == I.BURST[k][0] and all(p[0] < 0 for p in m) and max(math.dist(p, (0, 0, 0)) for p in m) > 6 and sum(p[2] for p in q) / len(q) < sum(p[2] for p in m) / len(m) - 15 and max(math.dist(s[0], s[2]) for s in end) < .01, "%.0f cm out, falls %.0f cm" % (-min(p[0] for p in q), sum(p[2] for p in m) / len(m) - sum(p[2] for p in q) / len(q)))
    ok(k + ": stays inside the room the model takes up", max(abs(c) for t in (.1, .3, life) for s in shader.specks(k, t) for p in s for c in p[:2]) < 220 and min(p[2] for s in late for p in s) > -250)
ok("it works on floors and ceilings", all(sum(p[2] * z for s in shader.specks("Stone", .04, face=(0., 0., z))[1:27] for p in s) > 0 for z in (1., -1.)))

# the pool of marks, with a stand-in for Unreal
class V:
    def __init__(s, x=0., y=0., z=0.): s.x, s.y, s.z = x, y, z
class Mark:
    def __init__(s): s.decal, s.at, s.on, s.moved, s.scale = MagicMock(), None, None, 0, None
    def set_actor_location_and_rotation(s, at, r, *a): s.at = (at.x / 100, at.y / 100, at.z / 100); s.moved += 1; s.r = r
    def set_actor_location(s, at, *a): s.at = (at.x / 100, at.y / 100, at.z / 100)
    def set_actor_scale3d(s, v): s.scale = v
    def attach_to_component(s, to, *a): s.on = to
    def detach_from_actor(s, *a): s.on = None
class Wall:
    def __init__(s, moves): s.moves = moves
    def get_editor_property(s, k): assert k == "mobility"; return 2 if s.moves else 0
U = types.ModuleType("unreal"); U.Vector, U.LinearColor, U.load_asset, U.MathLibrary, U.ComponentMobility, U.AttachmentRule, U.DetachmentRule = V, lambda *a: a, lambda p: p, types.SimpleNamespace(make_rot_from_xz=lambda x, z: (x, z)), types.SimpleNamespace(MOVABLE=2), MagicMock(), MagicMock(); sys.modules["unreal"] = U
class Held:
    parts = {**{"Hole%d" % i: Mark() for i in range(I.MARKS)}, **{"Chips%d" % i: MagicMock() for i in range(I.BURSTS)}}; eye = V(); shown = {}; puffs = []; there = None
    def camera(s): return s.eye, None, None, None
    def show(s, k, on): s.shown[k] = on
    def puff_at(s, at, face, dust): s.puffs.append([0, at, face, 0., dust[1], dust[2]])
    def meets(s, a, b, bodies): return s.there(a, b) if s.there else None
h = Held(); q = I.Impacts(h); wall, car = Wall(False), Wall(True)
ALONG = .3   # far enough apart not to pile up
holes = lambda: [k for k, on in h.shown.items() if on and k.startswith("Hole")]
for i in range(I.MARKS): q.hit("hit", (i * ALONG, 0., 1.), (0., 1., 0.), "MI_Brick", wall, (0., -400., 0.))
ok("every mark stays, as long as there are any left", len(holes()) == I.MARKS and all(h.parts[k].moved == 1 for k in holes()))
ok("the bursts take turns", sum(on for k, on in h.shown.items() if k.startswith("Chips")) == I.BURSTS); [q.tick(.1) for _ in range(12)]; ok("and are put away", not any(on for k, on in h.shown.items() if k.startswith("Chips")) and not q.flying)
q.hit("hit", (0., 0., 2.), (0., 1., 0.), "MI_Planks", wall, (0., -400., 0.)); far = [k for k in h.parts if k.startswith("Hole") and h.parts[k].moved == 2]
ok("then an old one goes, and not one beside you", len(far) == 1 and far[0] == q.used[-1][0] and not any(abs(at[0] - (I.NEAR_OLD - 1) * ALONG) < .01 and at[2] == 1. for _, at in q.used))
q.hit("hit", (0., 1., 2.), (0., 1., 0.), "MI_CarriageWood", car, (0., -400., 0.)); m = h.parts[q.used[-1][0]]; ok("a mark on a train goes with it", m.on is car and q.riding == {q.used[-1][0]}); q.used = [q.used[-1]]; q.free = []; q.hit("hit", (0., 1., 2.), (0., 1., 0.), "MI_Stone", wall, (0., -4., 0.)); ok("until it is used again", m.on is None and not q.riding)
q = I.Impacts(h); q.hit("glance", (0., 0., 0.), (0., 0., 1.), "MI_Cobble", wall, (300., 0., 40.)); m = h.parts[q.used[-1][0]]; x, side = m.r; ok("a glancing shot leaves a scrape along its way", "Scrape" in m.decal.set_decal_material.call_args[0][0] and abs(side.x) < 1e-6 and abs(abs(side.y) - 1) < 1e-6 and x.z == -1.)
q = I.Impacts(h); h.there = lambda a, b: (1., (-1., 0., 0.), "MI_Brick", wall) if b[0] > a[0] else (1.2, (0., 0., 1.), "MI_Cobble", wall)
q.wound((0., 0., 1.2), (-1., 0., 0.), (1., 0., 0.)); got = sorted(at for _, at in q.used); ok("blood lands on the wall behind and the floor below", len(got) == 2 and math.dist(got[1], (1., 0., 1.2)) < .01 and math.dist(got[0], (.5, 0., 0.)) < .01, str(got)); q.wound((0., 0., 1.2), (-1., 0., 0.), (1., 0., 0.), True); q.wound((0., 0., 1.2), (-1., 0., 0.), (1., 0., 0.), False, False); ok("not from iron, and once for a shot of many pellets", len(q.used) == 2)
h.there = lambda a, b: (.4, (0., 0., 1.), "MI_Cobble", wall); q.scorch((5., 0., 0.)); ok("dynamite scorches the ground", len(q.used) == 3 and math.dist(q.used[-1][1], (5., 0., 0.)) < .01); h.there = lambda a, b: (.4, (0., 0., 1.), "MI_Water", "river"); q.scorch((5., 0., 0.)); ok("not the river", len(q.used) == 3)
q = I.Impacts(h); h.puffs.clear(); [q.hit("hit", (9. + .01 * i, 0., 1.), (0., 1., 0.), "MI_Brick", wall, (0., -400., 0.)) for i in range(12)]; ok("twelve in one place pile up no more than three deep", len(q.used) == I.STACK and [round(at[0], 2) for _, at in q.used] == [9.09, 9.1, 9.11] and len(q.free) == I.MARKS - I.STACK, str(q.used)); ok("nor do their clouds", len(h.puffs) == I.CLOUDS)
b = B.Bullet((0., 0., 1.6), (1., 0., 0.)); met = []
def through(a, c): return ((2. - a[0]), (-1., 0., 0.), "MI_Planks", "x") if a[0] < 2. <= c[0] else ((c[0] < 2.04 <= a[0]) and (a[0] - 2.04, (1., 0., 0.), "MI_Planks", "x")) or (((3. - a[0]), (-1., 0., 0.), "MI_Brick", "y") if a[0] < 3. <= c[0] else None)
while b.alive: met += b.fly(1 / 60., through)
ok("a bullet says what each thing was made of", [m[0] for m in met] == ["through", "out", "hit"] and b.skins == ["MI_Planks", "MI_Planks", "MI_Brick"], str(b.skins))
print("%d checks, %d failed" % tuple(n)); sys.exit(n[1] > 0)
