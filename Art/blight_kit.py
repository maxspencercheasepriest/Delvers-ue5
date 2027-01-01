"""The corruption eating the city. kit.py adds the pieces to its own; lay() puts them in the layout, as litter_kit.py does.
Nothing is placed by hand. Every growth in the map is a wound the rest spreads from, and so are places along the railway. From each one the real walls and floor are
felt out (so export these again when the map changes), and four stages are laid on what is found, the worst nearest the wound:
  1 threads   veins no thicker than a wire, some with light running along them
  2 hold      tendrils that come out of the joints and round the window frames, a skin of flesh, the first slime
  3 bulge     the wall itself pushed out in broken slabs, with flesh in the cracks; roots under the floor, lifting it
  4 eaten     the whole front under flesh, with skin grown across its windows and islands of the old wall still showing
All of it is one height over the wall or the floor: where the flesh is thinner than nothing, the wall is what you see. So it has no seams and no edges in the air.
Nothing here can be bumped into, casts a shadow or changes where anyone can walk. It never stands more than PROUD out from a wall.
The colour of every corner is the tint of the flesh, and its alpha is how far it moves (flesh, skin), how much it hangs (slime) or how brightly it is lit (veins).
Needs pip install embreex."""
import math, random, zlib
import numpy as np, cv2
from mathutils import Matrix, Vector as V
STANDS = {"In_Growth_Isolation": (26.5, 26.5, 0), "Th_Growth_House": (0, 28, 1.5), "Go_Growth_Front": (-2, 9, 0)}  # pieces that belong to a whole hall: where in it their growth is
PROUD = .30                                        # metres
APART = 9.                                         # growths closer together than this are one wound
EVERY = 6                                          # one length of railway tunnel in so many has something in it
SKIP = ("Fx_", "Ooze_", "Litter_", "Trace_", "Set_", "Blight_", "Papers", "Cobble_Back", "Sky_Dome", "Cave_Veins", "Cave_Sacs", "Cave_Webs", "Railing", "IchorLamp", "Blackout", "Water", "Sewer_Water", "Sewer_Pool", "Canal_Ichor", "Works_Water", "Do_Water", "Wy_Water", "Bl_", "Ga_Pond", "Ga_Lily", "Te_Washing")
AIRBORNE = ("Do_Growth_Ribs", "In_Growth_Theatre", "Growth_Span", "Growth_Shaft", "Ga_Growth", "Do_Growth_Stern")  # hang, or stand in water, where there is nothing to spread over
#        tints: they multiply the pictures. Most of it is dark: bruise, liver and tar, with raw red only where it is freshest
RAW, LIVER, BRUISE, TAR, SINEW = (.80, .50, .44), (.34, .19, .17), (.30, .22, .34), (.06, .045, .062), (.86, .76, .64)
#        light in the veins: ichor's own amber, a bruised violet, and none
AMBER, COLD, DEAD = (1., .36, .10), (.62, .26, .74), (.055, .022, .05)
ORGANS = {}                                        # name: where
WOUNDS = {}                                        # name: (where, which way it faces, how bad, what it is)
STONY = {"Brick", "Stone", "Ashlar", "MossStone", "GreatStone", "TileWhite", "TileGreen", "TileFloor", "Slate", "Cobble", "Panel", "Planks", "BrickFlesh", "Earth", "Plate"}


def smooth(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def lay(P):
    """Adds a wound for every growth, and along the railway, and bends the railings nearest to them."""
    seeds, lines = [], [q for q in P if q[0] == "St_Tunnel"]
    for n, x, y, z, a, s in P:
        if "Growth" not in n or n.startswith(AIRBORNE): continue
        if n in STANDS: u, v, w = STANDS[n]; c, e = math.cos(math.radians(a)), math.sin(math.radians(a)); x, y, z = x + c * u - e * v, y + e * u + c * v, z + w
        if all(math.dist((x, y, z), q[0]) > APART for q in seeds): seeds.append(((x, y, z), a, n))
    for i, (n, x, y, z, a, s) in enumerate(lines):
        if i % EVERY == 3 and all(math.dist((x, y, z), q[0]) > APART * 1.6 for q in seeds): seeds.append(((x, y, z), a, n))
    lined = 0
    for at, a, n in seeds:
        name = f"Blight_{round(at[0])}_{round(at[1])}_{round(at[2])}".replace("-", "m"); r = random.Random(name)
        if n == "St_Tunnel": bad = (1, 2, 4, 3, 2, 4)[lined % 6]; lined += 1
        else: bad = 4 if n.startswith(("Growth_Minster", "St_", "In_", "Do_", "Go_", "Th_")) else r.choice((2, 3, 3, 4, 4))
        WOUNDS[name] = (at, a, bad, n); P.append((name, *at, 0, 1))
        near = sorted((math.dist(q[1:4], at), i) for i, q in enumerate(P) if q[0] == "Railing")[:2]
        for d, i in near:
            if d < 7.: P[i] = ("Railing_Bent_" + r.choice("AB"), *P[i][1:])
#        what the growths' own light looks like in each district. Never white, blue or teal: those belong to the lamps
HUES = {"Infirmary": (.66, .44, .80), "Gaol": (.62, .42, .74), "Docks": (.86, .74, .36), "Terraces": (1, .30, .20), "Exchange": (1, .32, .20), "Theatre": (.86, .46, .50), "Gardens": (.80, .62, .40), "Lowgate": (.95, .50, .36)}
MIXED = ((1, .34, .22), (.74, .46, .58), (.95, .60, .34), (.66, .62, .38))
def hues(L, P):
    """The growths' own lights, no longer all the same red: every district has its colour, and the old town and the tunnels change from stretch to stretch.
    The highest big light at each of the great growths gets an organ hung round it, and becomes an "Organ" light: the shapes in it move over the walls."""
    import districts
    for i, (x, y, z, c, w, r, kind) in enumerate(L):
        if kind != "Growth" or c[1] > .4: continue      # (what is amber already is ichor)
        L[i] = (x, y, z, HUES.get(districts.of(x, -y, z)) or random.Random(repr((round(x / 26), round(y / 26)))).choice(MIXED), w, r, kind)
    for n, x, y, z, a, s in list(P):
        if n not in ("St_Growth", "Growth_Minster"): continue
        near = [(q[2], i) for i, q in enumerate(L) if q[6] == "Growth" and q[4] >= 240 and math.dist(q[:2], (x, y)) < 7. and q[2] > z + 3.5]
        if near: i = max(near)[1]; at = L[i][:3]; L[i] = (*L[i][:6], "Organ"); name = "Blight_Organ_%d_%d_%d" % tuple(round(q) for q in at); name = name.replace("-", "m"); ORGANS[name] = at; P.append((name, *at, 0, 1))


# ---------------------------------------------------------------- feeling out what is there
_tris = {}
def tris(k, n):
    if n not in _tris:
        me = k.get(n); me.calc_loop_triangles(); m = len(me.loop_triangles); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); t = np.empty(m * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); f = np.empty(m, np.int32); me.loop_triangles.foreach_get("material_index", f)
        v = v.reshape(-1, 3); _tris[n] = v, t.reshape(-1, 3), f, [q.name[2:] for q in me.materials], (v.min(0), v.max(0)) if len(v) else None
    return _tris[n]
class Around:
    """Everything solid within so many metres of a place."""
    def __init__(s, k, at, far):
        import lantern_row as LR; from embreex import rtcore_scene as S; from embreex.mesh_construction import TriangleMesh
        at = np.array(at, np.float32); s.at = at; tri, what, s.names = [], [], []
        for n, x, y, z, a, size in LR.P:
            if n.startswith(SKIP) or "Growth" in n or "Sacs" in n: continue
            if math.dist((x, y), at[:2]) > 160: continue
            v, t, f, names, box = tris(k, n)
            if box is None or max(box[1] - box[0]) * size < 1.6: continue
            c, e = math.cos(math.radians(a)), math.sin(math.radians(a)); M = np.array([[c, -e, 0], [e, c, 0], [0, 0, 1]], np.float32) * size; o = np.array((x, y, z), np.float32) - at
            q = np.array([[box[i][0], box[j][1], box[l][2]] for i in (0, 1) for j in (0, 1) for l in (0, 1)]) @ M.T + o
            if (q.min(0) > far).any() or (q.max(0) < -far).any(): continue
            w = (v @ M.T + o)[t]; keep = ((w.min(1) < far) & (w.max(1) > -far)).all(1)
            if keep.any(): tri.append(w[keep]); what.append(f[keep] + len(s.names)); s.names += names
        s.tri = np.concatenate(tri); s.what = np.concatenate(what); s.scene = S.EmbreeScene(); TriangleMesh(s.scene, s.tri.astype(np.float32))
    def look(s, o, d, far=99.):
        """How far each ray goes, and the number of the face it meets (-1 for none)."""
        o = np.ascontiguousarray(np.broadcast_to(o, np.broadcast_shapes(np.shape(o), np.shape(d))), np.float32).reshape(-1, 3); d = np.ascontiguousarray(np.broadcast_to(d, o.shape), np.float32)
        q = s.scene.run(o, d, output=1, dists=np.full(len(o), far, np.float32)); hit = q["primID"]; return np.where(hit >= 0, q["tfar"], np.inf), hit
    def normal(s, i): a, b, c = s.tri[i]; n = np.cross(b - a, c - a); return n / max(1e-9, np.linalg.norm(n))


class Heap:
    """Collects the faces of one model, all at once rather than one by one."""
    def __init__(s): s.v, s.f, s.m, s.c, s.uv, s.smooth, s.n = [], [], [], [], [], [], 0
    def add(s, v, f, mat, col, uv, soft=True):
        """v: corners. f: faces, all with the same number of corners. col, uv: one for each corner."""
        if len(f): s.v.append(np.asarray(v, np.float32)); s.f.append(np.asarray(f) + s.n); s.m.append(mat); s.c.append(np.asarray(col, np.float32)); s.uv.append(np.asarray(uv, np.float32)); s.smooth.append(soft); s.n += len(v)
    def mesh(s, k, name):
        import bpy
        me = bpy.data.meshes.new("SM_" + name); names = list(dict.fromkeys(s.m)); [me.materials.append(k.material(n)) for n in names]; v = np.concatenate(s.v); c = np.clip(np.concatenate(s.c), 0, 1); uv = np.concatenate(s.uv)
        loops = np.concatenate([f.ravel() for f in s.f]); size = np.concatenate([np.full(len(f), f.shape[1]) for f in s.f]); me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel()); me.loops.add(len(loops)); me.loops.foreach_set("vertex_index", loops.astype(np.int32)); me.polygons.add(len(size)); me.polygons.foreach_set("loop_start", (np.cumsum(size) - size).astype(np.int32))
        me.polygons.foreach_set("material_index", np.concatenate([np.full(len(f), names.index(m)) for f, m in zip(s.f, s.m)]).astype(np.int32)); me.polygons.foreach_set("use_smooth", np.concatenate([np.full(len(f), q) for f, q in zip(s.f, s.smooth)]))
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv[loops].ravel()); me.color_attributes.new("Col", "BYTE_COLOR", "CORNER").data.foreach_set("color", c[loops].ravel()); me.update(calc_edges=True); me.validate(); return me
    def tube(s, pts, rad, mat, col, alpha, sides=5, start=0., wide=.5):
        """A cord. alpha: one for each point. The picture's length runs along it, in metres from start."""
        p = np.asarray(pts, np.float64); n = len(p)
        if n < 3: return
        rad, alpha = np.asarray(rad, np.float64), np.broadcast_to(np.asarray(alpha, np.float64), n); keep = {0, n - 1}; todo = [(0, n - 1)]  # they keep only the points where they really turn, which is most of the size of these models
        while todo:
            i, j = todo.pop()
            if j - i < 2: continue
            f = np.linspace(0, 1, j - i + 1)[1:-1, None]; off = np.linalg.norm(p[i + 1:j] - p[i] * (1 - f) - p[j] * f, axis=1) + np.abs(rad[i + 1:j] - rad[i] * (1 - f[:, 0]) - rad[j] * f[:, 0]) - rad[i + 1:j] * .3; m = int(off.argmax())
            if off[m] > .0022: m += i + 1; keep.add(m); todo += [(i, m), (m, j)]
        keep = sorted(keep); keep = keep if len(keep) > 2 else [0, n // 2, n - 1]; p, rad, alpha, n = p[keep], rad[keep], alpha[keep], len(keep)
        t = np.gradient(p, axis=0); t /= np.maximum(1e-9, np.linalg.norm(t, axis=1))[:, None]; ref = np.array((0, 0, 1.)) if abs(t[0][2]) < .8 else np.array((1., 0, 0)); U = np.empty_like(p)
        for i in range(n): u = ref - t[i] * ref.dot(t[i]); u /= max(1e-9, np.linalg.norm(u)); U[i] = u; ref = u
        W = np.cross(t, U); a = np.arange(sides + 1) * 2 * math.pi / sides; r = np.asarray(rad, np.float64)[:, None, None]; v = p[:, None] + (U[:, None] * np.cos(a)[None, :, None] + W[:, None] * np.sin(a)[None, :, None]) * r
        run = start + np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); uv = np.stack(np.broadcast_arrays(np.arange(sides + 1)[None] / sides * wide, run[:, None]), -1); c = np.concatenate([np.broadcast_to(np.asarray(col, np.float64).reshape(-1, 1, 3), (n, sides + 1, 3)), np.broadcast_to(np.asarray(alpha, np.float64).reshape(-1, 1, 1), (n, sides + 1, 1))], -1)
        i, j = np.meshgrid(np.arange(n - 1), np.arange(sides), indexing="ij"); q = (i * (sides + 1) + j).ravel(); s.add(v.reshape(-1, 3), np.stack([q, q + 1, q + sides + 2, q + sides + 1], 1), mat, c.reshape(-1, 4), uv.reshape(-1, 2)); return run[-1]


def cloud(g, shape, cells):
    """Soft noise from -1 to 1, with about so many lumps across."""
    h, w = shape; q = sum(cv2.resize(g.uniform(-1, 1, (max(2, round(cells * h / w * f)) + 1, max(2, round(cells * f)) + 1)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * a for f, a in ((1, 1.), (2.1, .5), (4.3, .25))); return np.clip(q / 1.1, -1, 1)
class Face:
    """A patch of wall or floor: a grid of heights felt out along -n. u runs along a, v along b."""
    def __init__(s, A, h, n, a, b, U, Vv, off, step, deep=1.3):
        s.A, s.h, s.n, s.a, s.b, s.off, s.step, s.U, s.V = A, np.array(h, float), np.array(n, float), np.array(a, float), np.array(b, float), off, step, U, Vv
        s.u, s.v = np.arange(U[0], U[1] + step / 2, step), np.arange(Vv[0], Vv[1] + step / 2, step); s.shape = len(s.v), len(s.u); s.gu, s.gv = np.meshgrid(s.u, s.v)
        o = s.h + s.n * off + s.gu[..., None] * s.a + s.gv[..., None] * s.b; d, hit = A.look(o.reshape(-1, 3), -s.n); mid = s.h + s.n * off; way = o.reshape(-1, 3) - mid; L = np.maximum(1e-6, np.linalg.norm(way, axis=1)); seen = A.look(np.broadcast_to(mid, way.shape), way / L[:, None])[0] > L - .02
        s.D = d.reshape(s.shape).astype(np.float32); s.hit = hit.reshape(s.shape); s.no = ~((s.D < off + deep) & (s.D > .04) & seen.reshape(s.shape)); s.D[s.no] = off + deep; s.t = np.full(s.shape, -.06, np.float32); s.S = s.D.copy(); s.tint = np.zeros((*s.shape, 3), np.float32); s.gap = np.zeros(s.shape, np.float32)
        s.move = np.zeros(s.shape, np.float32); s.edge = cv2.distanceTransform((~np.pad(s.no, 1, constant_values=True)).astype(np.uint8), cv2.DIST_L2, 5)[1:-1, 1:-1] * step
    def cell(s, u, v): return (u - s.U[0]) / s.step, (v - s.V[0]) / s.step
    def read(s, F, u, v):
        x, y = s.cell(u, v); i, j = int(np.clip(x, 0, s.shape[1] - 1.001)), int(np.clip(y, 0, s.shape[0] - 1.001)); x, y = min(max(x - i, 0), 1), min(max(y - j, 0), 1); return (F[j, i] * (1 - x) + F[j, i + 1] * x) * (1 - y) + (F[j + 1, i] * (1 - x) + F[j + 1, i + 1] * x) * y
    def ok(s, u, v): x, y = s.cell(u, v); return 0 <= x < s.shape[1] - 1 and 0 <= y < s.shape[0] - 1 and not s.no[int(round(y)), int(round(x))]
    def place(s, u, v, d): return s.h + s.a * u + s.b * v + s.n * (s.off - d)
    def rope(s, pts, wide, high):
        """Raises a cord under the skin: pts in u and v, wide and high for each."""
        for (u, v), w, h in zip(pts, wide, high):
            x, y = s.cell(u, v); R = int(w / s.step) + 1; x0, x1, y0, y1 = max(0, int(x) - R), min(s.shape[1], int(x) + R + 2), max(0, int(y) - R), min(s.shape[0], int(y) + R + 2)
            if x0 >= x1 or y0 >= y1: continue
            d = ((np.arange(x0, x1)[None] - x) ** 2 + (np.arange(y0, y1)[:, None] - y) ** 2) * s.step ** 2 / (w * w); s.r[y0:y1, x0:x1] = np.maximum(s.r[y0:y1, x0:x1], np.where(d < 1, h * np.sqrt(np.maximum(0, 1 - d)), -.06))
def wander(r, at, way, long, step=.05, wild=.5, pull=None):
    """A path that never quite goes straight. pull: a direction it keeps coming back to."""
    u, v = at; q = [(u, v)]; ph = r.uniform(0, 99); bend = 0.
    for i in range(int(long / step)):
        bend = bend * .86 + r.gauss(0, wild) * .30; way += bend * step * 8
        if pull is not None: way += math.sin(pull - way) * .11
        u += math.cos(way) * step; v += math.sin(way) * step; q.append((u, v))
    return q


def slabs(H, F, k, r, at, R, high, size, along, foot=False):
    """The wall (or floor) itself, broken and pushed out. high(u, v): how far. Straight-sided pieces, each still wearing the picture it had."""
    sites = []
    for _ in range(int(16 * (R / size) ** 2) + 60):
        q = at[0] + r.uniform(-R, R) * 1.25, at[1] + r.uniform(-R, R) * 1.25
        if all(math.dist(q, c) > size * r.uniform(.72, 1.) for c in sites): sites.append(q)
    for i, c in enumerate(sites):
        up = high(*c)
        if up < .014 or not F.ok(*c) or F.read(F.edge, *c) < size * .8 or r.random() < .07: continue
        mat = F.A.names[F.A.what[F.hit[int(round(F.cell(*c)[1])), int(round(F.cell(*c)[0]))]]]
        if mat not in STONY or foot and mat in ('Earth', 'Planks', 'IchorRock'): continue
        poly = [(c[0] + size * 1.3 * math.cos(t), c[1] + size * 1.3 * math.sin(t)) for t in (i * math.pi / 4 + .3 for i in range(8))]
        for o in sites:
            if o is c or math.dist(o, c) > size * 3: continue
            m = ((o[0] + c[0]) / 2, (o[1] + c[1]) / 2); d = (o[0] - c[0], o[1] - c[1]); L = math.hypot(*d); d = d[0] / L, d[1] / L; g = .006 + min(.028, up * .11); side = lambda q: (q[0] - m[0]) * d[0] + (q[1] - m[1]) * d[1] + g; new = []
            for a, b in zip(poly, poly[1:] + poly[:1]):
                x, y = side(a), side(b)
                if x <= 0: new.append(a)
                if (x < 0) != (y < 0): t = x / (x - y); new.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            poly = new
            if len(poly) < 3: break
        if len(poly) < 3: continue
        e = .06; gu, gv = (high(c[0] + e, c[1]) - up) / e, (high(c[0], c[1] + e) - up) / e; m = .24 if foot else .5; gu, gv = (max(-m, min(m, q * .9 + r.gauss(0, .04))) for q in (gu, gv)); base = F.read(F.D, *c); up += r.uniform(-.004, .008 if foot else .02); thick = min(.11, up + .03)
        T = k.MATS[mat][0] or 1; top = np.array([F.place(u, v, base - up - gu * (u - c[0]) - gv * (v - c[1])) for u, v in poly]); low = top - F.n * thick; n = len(poly); way = 0. if foot else 1.; sh = r.uniform(.34, .56); uv = [(q[0] / T, q[1] / T) if foot else ((along + p[0]) / T, q[2] / T) for q, p in zip(top, poly)]
        turn = np.cross(top[1] - top[0], top[2] - top[0]).dot(F.n) < 0; f = list(range(n))[::-1] if turn else list(range(n)); mid = top.mean(0); chip = mid + (top - mid) * .955; H.add(np.concatenate([chip]), [f], mat, [(sh, sh, sh, way)] * n, uv, False)
        for i in range(n):  # a worn edge, then the broken side
            j = (i + 1) % n; w = [i, j] if not turn else [j, i]
            for A_, B_, dark in ((chip, top - F.n * .012, 1.25), (top - F.n * .012, low, .55)): q = [A_[w[0]], B_[w[0]], B_[w[1]], A_[w[1]]]; H.add(q, [[0, 1, 2, 3]], mat, [(min(1, sh * dark),) * 3 + (1.,)] * 4, [((i * .2 + x) / T, y / T) for x, y in ((0, 0), (0, thick), (.2, thick), (.2, 0))], False)


def veins(H, F, r, at, count, longest, stout, lit):
    """Thin ones, creeping out over bare wall and forking as they go. Some carry light."""
    def grow(p, way, L, w, deep, run, glow, col):
        q = wander(r, p, way, L, .045, .42, way); out, rad, last = [], [], None
        for i, (u, v) in enumerate(q):
            if not F.ok(u, v): break
            d = min(F.read(F.D, u, v), F.read(F.S, u, v))
            if last is not None and abs(d - last) > .14: break
            last = d; x = w * (1 - .72 * i / len(q)); out.append(F.place(u, v, d - x * .35 + .006 * F.read(F.move, u, v))); rad.append(max(.0011, x))
        if len(out) < 5: return
        rad[-1] = .0005; f = np.linspace(1, .55, len(out)) * glow; H.tube(out, rad, "BlightVein", col, f, 5 if w > .006 else 4 if w > .003 else 3, run, .1)
        if deep:
            for _ in range(r.choice((1, 2, 2, 3))): i = r.randrange(2, len(out) - 1); grow(q[i], way + r.choice((-1, 1)) * r.uniform(.4, 1.1), L * r.uniform(.35, .7), rad[i] * .75, deep - 1, run + i * .045, glow * .85, col)
    for _ in range(count):
        a = r.uniform(0, 2 * math.pi); d = r.uniform(0, .5); glow, col = 0., DEAD
        if r.random() < lit: glow, col = r.uniform(.35, 1.), AMBER if r.random() < .72 else COLD
        grow((at[0] + d * math.cos(a) * 2, at[1] + d * math.sin(a)), a, longest * r.uniform(.45, 1.), stout * r.uniform(.5, 1.), 3, r.uniform(0, 9), glow, col)


def flesh(F, g, r, at, bad, reach):
    """How thick it is over every part of the wall, where it has grown across a hollow, and what colour it is."""
    N1, N2, N3 = cloud(g, F.shape, 4), cloud(g, F.shape, 9), cloud(g, F.shape, 26); d = np.hypot((F.gu - at[0]) / reach[0], (F.gv - at[1]) / reach[1]) + .30 * N1 + .10 * N2; cover = 1 - d; F.r = np.full(F.shape, -.06, np.float32)
    if bad == 4: t = -.05 + .14 * smooth(cover * 2.2) + .035 * N2 * smooth(cover * 3) - .17 * smooth((N1 * .5 + N2 * .8 - .30) / .22) * smooth((d - .22) * 3)   # the islands where the old wall shows
    elif bad == 3: t = -.05 + .09 * smooth(cover * 1.8) + .03 * N2 - .06 * smooth((N2 - .1) / .3)
    else: t = -.055 + .085 * smooth((cover - .25) * 2) + .03 * N2
    long = max(reach) * (1.5 if bad == 4 else 1.25)
    for i in range((0, 0, 7, 11, 22)[bad]):  # cords, from the wound out
        a = r.uniform(-.35, math.pi + .35) if r.random() < .8 else r.uniform(0, 2 * math.pi); w = r.uniform(.05, .10) * (1.25 if bad == 4 else .8); q = wander(r, (at[0] + r.gauss(0, .5), at[1] + r.gauss(0, .3)), a, long * r.uniform(.5, 1.), .04, .55, a)
        def lie(q, w, deep): m = len(q); F.rope(q, [max(.03, w * (1 - .75 * i / m) * (1 + .3 * math.sin(i * .21 + w * 90))) for i in range(m)], [w * .95 * (1 - .8 * i / m) for i in range(m)]); [lie(wander(r, q[i], a + r.choice((-1, 1)) * r.uniform(.3, 1.), (m - i) * .04 * r.uniform(.4, .8), .04, .6), w * .62, deep - 1) for i in (r.randrange(3, m - 3) for _ in range(2 if deep and m > 12 else 0))]
        lie(q, w, 2)
    return t, cover, (N1, N2, N3)
def settle(F, t, cover, N, bad, fresh=.35):
    """Puts the flesh on: F.S is how far in its skin is, F.gap how much hollow is behind it."""
    N1, N2, N3 = N; rope = cv2.GaussianBlur(F.r, (0, 0), .8); t = np.maximum(t, rope) + .35 * np.minimum(np.maximum(t, 0), np.maximum(rope, 0)) + .008 * N3; k = smooth(F.edge / .35); t = t * k - .06 * (1 - k); F.t = t
    R = max(1, round((.62 if bad == 4 else .12) / F.step)); far = cv2.GaussianBlur(cv2.morphologyEx(F.D, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * R + 1,) * 2)), (0, 0), 1.6); far = np.minimum(far, F.D); over = smooth((t + .005) / .05) * smooth((F.edge - .1) / .3)
    F.gap = over * (F.D - far); F.S = np.maximum(F.D - F.gap - np.minimum(t, PROUD), .10); F.S = np.where(F.D - F.gap - F.S > PROUD, F.D - F.gap - PROUD, F.S)
    ridge = smooth(rope / .06)[..., None]; dark = smooth((N1 * .9 + N2 * .6 + .52 - fresh * smooth(cover * 1.6)) / .6)[..., None]; rim = smooth(1 - t / .05)[..., None]; col = np.array(LIVER) * (1 - dark) + np.array(TAR) * dark; raw = smooth((cover - .45 + .3 * N2) * 3)[..., None] * fresh * 1.3 * (1 - dark); col = col * (1 - raw) + np.array(RAW) * raw
    b = smooth((N2 - N1) * 1.4)[..., None] * .7; col = col * (1 - b) + np.array(BRUISE) * b * (.35 + .65 * (1 - dark)) + col * b * .2; col = col * (1 - .45 * ridge) + (np.array(SINEW) * (.55 - .4 * dark)) * .45 * ridge; col = col * (1 - .75 * rim) + np.array(TAR) * .75 * rim; F.tint = np.clip(col * (1 + .25 * N3[..., None]), 0, 1); F.move = np.clip(smooth((t - .02) / .09) * smooth(F.edge / .5) * smooth(np.abs(F.gap - .12) / .06), 0, 1)  # (still where flesh and skin meet, so they never come apart)
def skin(H, F):
    """The faces of it, and thinner skin where there is nothing close behind."""
    under = F.S > F.D + .003; a = np.arange(F.shape[0] * F.shape[1]).reshape(F.shape); c = lambda M: (M[:-1, :-1], M[:-1, 1:], M[1:, 1:], M[1:, :-1]); seen = ~np.logical_and.reduce(c(under)) & ~np.logical_or.reduce(c(F.no)); thin = np.minimum.reduce(c(F.gap)) > .12
    P = F.h + F.gu[..., None] * F.a + F.gv[..., None] * F.b + (F.off - F.S)[..., None] * F.n; q = np.stack(c(a), -1); flip = np.cross(F.a, F.b).dot(F.n) < 0; uv = np.stack([F.gu, F.gv], -1).reshape(-1, 2); wob = np.stack([F.t, F.t * .7], -1).reshape(-1, 2) * 1.5
    for m, mat, T in ((seen & ~thin, "BlightFlesh", 1.7), (seen & thin, "BlightSkin", 1.9)):
        f = q[m]
        if not len(f): continue
        use, inv = np.unique(f, return_inverse=True); f = inv.reshape(f.shape); f = f[:, ::-1] if flip else f; col = np.concatenate([F.tint.reshape(-1, 3), F.move.reshape(-1, 1)], 1)[use]
        if mat == "BlightSkin": col[:, :3] = np.clip(col[:, :3] * .6 + np.array((.30, .22, .21)), 0, 1)
        H.add(P.reshape(-1, 3)[use], f, mat, col, uv[use] / T + wob[use])


def tendrils(H, F, r, at, count, stout):
    """Thicker ones. They come out of the joints of the wall, or from inside a window over its frame, lie along it, and go back in."""
    plain = float(np.median(F.D[~F.no])) if (~F.no).any() else F.off; hollow = np.argwhere((F.D > plain + .16) & (F.D < plain + 1.) & ~F.no & (F.edge > .05)); near = cv2.GaussianBlur(cv2.erode(F.D, np.ones((5, 5), np.uint8)), (0, 0), 1.6)
    for i in range(count):
        frame = len(hollow) > 12 and r.random() < .6
        if frame: y, x = hollow[r.randrange(len(hollow))]; p = F.u[x], F.v[y]; back = np.array((p[0] - at[0], p[1] - at[1])); way = r.uniform(0, 2 * math.pi)
        else: a = r.uniform(0, 2 * math.pi); d = r.uniform(.3, 2.2); p = at[0] + d * math.cos(a), at[1] + d * abs(math.sin(a)); way = a + r.gauss(0, .5)
        q = wander(r, p, way, r.uniform(1., 2.8), .05, .6, way); m = len(q); out, rad = [], []; w = stout * r.uniform(.45, 1.); hop = r.uniform(.5, 1.3); ph = r.uniform(0, 6); tint = np.array(r.choice((TAR, TAR, LIVER, BRUISE, SINEW))) * r.uniform(.7, 1.)
        for j, (u, v) in enumerate(q):
            if not F.ok(u, v): break
            e = min(1, j / 5, (m - 1 - j) / 7); d = min(F.read(near if frame else F.D, u, v), F.read(F.S, u, v)); x = w * (.35 + .65 * e) * (1 + .22 * math.sin(j * .5 + ph)) * (1 - .5 * j / m)
            if out and abs(F.read(F.D, u, v) - F.read(F.D, *q[j - 1])) > .5 and not frame: break
            out.append(F.place(u, v, d + (.07 if not frame else .30) * (1 - e) ** 2 - x * .6 - max(0, math.sin(j * .11 / hop + ph)) ** 2 * .05 * e)); rad.append(x)
        if len(out) < 8: continue
        rad[-1] = .001; H.tube(out, rad, "BlightFlesh", tint, [.7 * min(1, j / 6, (len(out) - 1 - j) / 6) for j in range(len(out))], 9, r.uniform(0, 3), 1.)
        if not frame:  # the joint it came out of
            for _ in range(r.randint(2, 4)): s = r.uniform(.05, .11); c = p[0] + r.gauss(0, .09), p[1] + r.gauss(0, .07); chip(H, F, r, c, s)
def chip(H, F, r, c, s, mat=None):
    """A corner of brick knocked loose where something came through."""
    if not F.ok(*c): return
    d = F.read(F.D, *c); a = r.uniform(-.4, .4); q = [(s * x, s * .5 * y) for x, y in ((-1, -1), (1, -.8), (.8, 1), (-.9, .9))]; q = [(c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a)) for x, y in q]; lean = [r.uniform(.006, .035) for _ in q]; top = [F.place(u, v, d - z) for (u, v), z in zip(q, lean)]; low = [F.place(u, v, d + .01) for u, v in q]; sh = r.uniform(.4, .7); mat = mat or F.A.names[F.A.what[F.hit[int(round(F.cell(*c)[1])), int(round(F.cell(*c)[0]))]]]
    if mat not in STONY: return
    v = np.array(top + low); flip = np.cross(v[1] - v[0], v[2] - v[0]).dot(F.n) < 0
    for f in ((0, 1, 2, 3), (4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3)): f = f[::-1] if flip else f; H.add(v[list(f)], [[0, 1, 2, 3]], mat, [(sh, sh, sh, 1.)] * 4, [(.1, .1), (.2, .1), (.2, .16), (.1, .16)], False)


def slime(H, r, top, L, w, sway=1.):
    """A strand hanging from top, with a drop gathering at its end."""
    n = max(6, int(L / .05)); lean = r.gauss(0, .03), r.gauss(0, .03); p = [np.array(top) + (lean[0] * i / n * L, lean[1] * i / n * L, .012 - L * i / n) for i in range(n + 1)]; rad = [w * max(.28, (1 - i / n * 3)) for i in range(n + 1)]; b = w * r.uniform(1.0, 1.9)
    for i, f in ((-4, .5), (-3, 1.), (-2, 1.05), (-1, .1)): rad[i] = max(b * f, rad[-1] if i < -1 else 0)
    p[-1] = p[-2] - (0, 0, b * 1.1); p[-3] = p[-2] + (0, 0, b * 1.0); p[-4] = p[-3] + (0, 0, b * 1.6); H.tube(p, rad, "BlightMucus", (.62, .56, .40), [sway * i / n for i in range(n + 1)], 6, 0, .2)
def drool(H, F, r, count, longest):
    """Slime off whatever stands out from the wall, and strung from one swelling to the next."""
    y, x = np.nonzero((F.t > .045) & (F.edge > .3)); spots = []
    if not len(y): return
    for _ in range(count):
        i = r.randrange(len(y)); u, v = F.u[x[i]], F.v[y[i]]; p = F.place(u, v, F.S[y[i], x[i]] + .010 * F.move[y[i], x[i]]); slime(H, r, p, min(longest, max(.08, v - F.V[0] - .1)) * r.uniform(.15, 1.) ** 1.6, r.uniform(.0025, .0075)); spots.append(p)
    for a, b in zip(spots, spots[1:]):
        L = np.linalg.norm(a - b)
        if .25 < L < 1.5: s = L * r.uniform(.10, .35); H.tube([a + (b - a) * t - (0, 0, s * math.sin(math.pi * t)) + F.n * .05 * math.sin(math.pi * t) for t in np.linspace(0, 1, 14)], [.0022 + .004 * abs(t - .5) ** 2 * 4 for t in np.linspace(0, 1, 14)], "BlightMucus", (.62, .56, .40), [.5 * math.sin(math.pi * t) for t in np.linspace(0, 1, 14)], 5, 0, .2)
def overhead(H, A, r, eye, count, longest):
    """Strands from a low roof, in clutches."""
    middle = [eye + np.array((r.uniform(-3, 3), r.uniform(-3, 3), 0)) for _ in range(5)]
    for _ in range(count):
        q = r.choice(middle) + np.array((r.gauss(0, .5), r.gauss(0, .5), 0)); w = q - eye; L = float(np.linalg.norm(w))
        if L > .05 and A.look(eye, w / L)[0][0] < L: continue
        d, i = A.look(q, np.array((0, 0, 1.)), 4.5)
        if i[0] < 0 or abs(A.normal(i[0])[2]) < .35: continue
        slime(H, r, q + (0, 0, float(d[0])), min(longest, max(.05, float(d[0]) - .75)) * r.uniform(.1, 1.) ** 1.7, r.uniform(.003, .009))


def wound(k, name):
    """Everything that has spread from one place, as one model."""
    at, yaw, bad, what = WOUNDS[name]; r = random.Random(name); g = np.random.default_rng(zlib.crc32(name.encode())); A = Around(k, at, 17.); H = Heap(); line = what == "St_Tunnel"; Z = np.array((0, 0, 1.))
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); eye = np.array((s * 2., -c * 2., 1.7)) if what.startswith("Growth_") else np.array((0, 0, 1.7 + (1. if line else 0)))
    down = A.look(eye, -Z)[0][0]
    if down < 6: eye = eye - Z * (down - 1.7)
    first = math.atan2(c, -s) if what.startswith("Growth_") else math.radians(yaw) + math.pi / 2 * r.choice((-1, 1)); found = []
    turns = [first + q for q in [0] + [e * i * math.pi / 24 for i in range(1, 25) for e in (1, -1)]]; D, hits = A.look(eye, np.array([(math.cos(t), math.sin(t), 0) for t in turns]))
    for t, d, i in zip(turns, D, hits):
        if i < 0 or d > (6 if line else 11) or d < .5: continue
        n = A.normal(i); w = np.array((math.cos(t), math.sin(t), 0)); n = -n if n.dot(w) > 0 else n
        if abs(n[2]) > .55 or -n.dot(w) < .5: continue
        n = n * (1, 1, 0); n /= np.linalg.norm(n); h = eye + w * d
        if A.names[A.what[i]] in ("Window", "Room", "Pane", "Dark", "Glass"): h = h  # a window is as good as a wall
        if all(np.linalg.norm(h - q[0]) > 5.2 for q in found): found.append((h, n))
    found = found[:1] + sorted(found[1:], key=lambda q: np.linalg.norm(q[0] - eye))[:2]; stages = {4: (4, 3, 2), 3: (3, 2, 1), 2: (2, 1, 1), 1: (1, 1)}[bad]
    for (h, n), stage in zip(found, stages):
        clear = min(A.look(h + n * .05, n)[0][0], 9.); off = min(1.5, clear * .45)
        if off < .35: continue
        fall = A.look(h + n * min(.45, off), -Z)[0][0]; z0 = h[2] - fall if fall < 5 else h[2] - 1.7; a = np.cross(Z, n); wide, high = {1: (3.4, 4.), 2: (3.8, 4.6), 3: (4.2, 5.), 4: (5.4, 7.)}[stage]; base = h * (1, 1, 0) + Z * z0
        F = Face(A, base + Z * 1.2, n, a, Z, (-wide, wide), (-1.26, high - 1.2), off, .06 if stage == 4 else .05)
        if (~F.no).mean() < .12: continue
        src = (r.uniform(-.4, .4), r.uniform(-.7, .3)); t, cover, N = flesh(F, g, r, src, stage, {1: (.9, .9), 2: (1.6, 1.7), 3: (2.4, 2.4), 4: (4.0, 4.6)}[stage]); along = float(a.dot(base)); dome = None
        if stage >= 3:  # the flattest place near the wound gives way
            best = None
            for _ in range(60):
                q = (src[0] + r.choice((-1, 1)) * r.uniform(1.5, 3.0), r.uniform(-.1, 1.6))
                if not F.ok(*q) or F.read(F.edge, *q) < 1.: continue
                x, y = (int(e) for e in F.cell(*q)); R = int(.9 / F.step); w = F.D[max(0, y - R):y + R, max(0, x - R):x + R]; gy, gx = np.mgrid[:w.shape[0], :w.shape[1]].reshape(2, -1) / 10.; M = np.stack([gx * 0 + 1, gx, gy, gx * gy, gx * gx, gy * gy], 1); w = w.ravel() - M @ np.linalg.lstsq(M, w.ravel(), rcond=None)[0]; f = float(np.percentile(w, 92) - np.percentile(w, 8))
                if best is None or f < best[0]: best = f, q
            if best and best[0] < .10:
                q = best[1]; R, top, tall = r.uniform(.95, 1.3), r.uniform(.17, .24), r.uniform(1., 1.35); dome = lambda u, v: top * max(0., 1 - ((u - q[0]) / R) ** 2 - ((v - q[1]) / R / tall) ** 2) ** 1.3; m = np.maximum(0, 1 - ((F.gu - q[0]) / R) ** 2 - ((F.gv - q[1]) / R / tall) ** 2); t = np.where(m > .02, np.minimum(np.maximum(t, 0), .0) + top * m ** 1.3 - .032, t); F.r = np.where(m > .02, -.06, F.r)
        settle(F, t, cover, N, stage)
        if stage >= 2: skin(H, F)
        if dome: slabs(H, F, k, r, best[1], 1.5, dome, .27, along)
        veins(H, F, r, src, (0, 14, 20, 24, 30)[stage], (0, 2.2, 2.8, 3.2, 5.2)[stage], (0, .006, .009, .011, .013)[stage], .24)
        if stage >= 2: tendrils(H, F, r, src, (0, 0, 8, 11, 15)[stage], (0, 0, .032, .042, .05)[stage]); drool(H, F, r, (0, 0, 7, 16, 46)[stage], (0, 0, .25, .5, 1.1)[stage])
        if stage >= 3 and fall < 5: floor(H, A, k, g, r, base, n, a, stage)
    if not found:  # it stands in the open, with no wall in reach: roots run out from it both ways
        n = np.array((math.cos(first), math.sin(first), 0)); fall = A.look(eye, -Z)[0][0]
        for e in (1, -1): floor(H, A, k, g, r, eye - Z * fall, n * e, np.cross(Z, n * e), bad)
    if bad >= 2: overhead(H, A, r, eye, (0, 0, 12, 24, 54)[bad], (0, 0, .4, .7, 1.2)[bad])
    return H.mesh(k, name) if H.v else None
def floor(H, A, k, g, r, base, n, a, stage):
    """Roots running out from the foot of a wall, under the floor and up through it."""
    F = Face(A, base + n * 1.7, np.array((0, 0, 1.)), a, n, (-2.8, 2.8), (-1.75, 1.9), 1.1, .045, .16); F.no |= abs(F.D - 1.1) > .14; F.edge = cv2.distanceTransform((~np.pad(F.no, 1, constant_values=True)).astype(np.uint8), cv2.DIST_L2, 5)[1:-1, 1:-1] * F.step
    if F.no.mean() > .7: return
    F.r = np.full(F.shape, -.06, np.float32); N = cloud(g, F.shape, 4), cloud(g, F.shape, 9), cloud(g, F.shape, 26); runs = []
    for i in range(5 if stage == 3 else 8):
        way = math.pi / 2 + r.gauss(0, .45); q = wander(r, (r.uniform(-2.5, 2.5), -1.75), way, r.uniform(1.6, 3.6), .035, .6, way); w = r.uniform(.05, .10); m = len(q); F.rope(q, [w * (1 - .7 * j / m) for j in range(m)], [w * .8 * (1 - .75 * j / m) * (.75 + .45 * math.sin(j * .09 + i)) for j in range(m)]); runs.append(q)
        for _ in range(2): j = r.randrange(4, m - 4); e = wander(r, q[j], way + r.choice((-1, 1)) * r.uniform(.4, .9), r.uniform(.5, 1.4), .035, .6); F.rope(e, [w * .5 * (1 - .7 * i / len(e)) for i in range(len(e))], [w * .4 * (1 - .8 * i / len(e)) for i in range(len(e))])
    t = -.05 + .07 * smooth(1 - (F.gv + 1.75) / 1.0 + .4 * N[0]); settle(F, t, 1 - (F.gv + 1.75) / 3, N, 2, .1); F.move *= .5; skin(H, F); lift = cv2.GaussianBlur(np.maximum(F.r, 0), (0, 0), 2.6) * 1.5 * smooth((F.gv + 1.7) / .5)
    slabs(H, F, k, r, (0., .0), 2.4, lambda u, v: min(.075, float(F.read(lift, u, v))) if F.ok(u, v) else 0., .40, 0., True); veins(H, F, r, (0., -1.5), 7, 2.4, .008, .2)


def organ(k, name):
    """A bladder as tall as a person, thin enough to see the dark things in it, slung from whatever is above. The light it hangs round shows them, moving, on the walls."""
    at = ORGANS[name]; r = random.Random(name); g = np.random.default_rng(zlib.crc32(name.encode())); A = Around(k, at, 17.); H = Heap(); big = r.uniform(1., 1.25)
    def lump(mid, size, mat, tint, move, rough, m=64, n=48, knots=()):
        """A closed lump, pulled up to a neck at the top. Its picture goes round a whole number of times."""
        N = cloud(g, (n + 1, m + 1), 5); N[:, -1] = N[:, 0]; w = np.linspace(0, 1, m + 1)[None]; N = N * (1 - w) + N[:, :1] * w; a = np.linspace(0, 2 * math.pi, m + 1)[None]; t = np.linspace(0, math.pi, n + 1)[:, None]
        R = (1 + rough * N) * np.sin(t) ** .8 * (1 - .30 * np.cos(t)); R = R * (1 + .07 * np.sin(a * 5 + np.sin(t * 3) * 1.4) * np.sin(t)); q = np.stack([R * np.cos(a) * size[0], R * np.sin(a) * size[1], np.broadcast_to(np.cos(t) * size[2] * (1 + .10 * np.cos(t)), R.shape)], -1) + mid
        c = np.concatenate([np.clip(np.array(tint) * (1 + .5 * N[..., None]), 0, 1), np.full((*N.shape, 1), move) * np.broadcast_to(np.sin(t), N.shape)[..., None]], -1); i, j = np.meshgrid(np.arange(n), np.arange(m), indexing="ij"); e = (i * (m + 1) + j).ravel()
        H.add(q.reshape(-1, 3), np.stack([e, e + m + 1, e + m + 2, e + 1], 1), mat, c.reshape(-1, 4), np.stack(np.broadcast_arrays(a / math.pi, 1 - t / math.pi * 1.6), -1).reshape(-1, 2)); return q
    size = np.array((.66, .60, 1.15)) * big; out = lump(np.zeros(3), size, "BlightSkin", (.46, .22, .19), 1., .16)
    for _ in range(5):  # what is in it
        t, h = r.uniform(0, 2 * math.pi), r.uniform(-.55, .35); d = r.uniform(.22, .34) * big; lump(np.array((d * math.cos(t), d * math.sin(t), h * big)), np.array((r.uniform(.13, .22), r.uniform(.12, .2), r.uniform(.2, .36))) * big, "BlightFlesh", r.choice((TAR, BRUISE, LIVER)), 1., .22, 28, 20)
    for i in range(11):  # veins down its sides
        j = r.randrange(64); path = []; w = r.uniform(.009, .019)
        for q in range(3, r.randrange(26, 46)): j += r.choice((-1, 0, 0, 0, 1)); path.append(out[q, j % 64] * 1.004)
        path = np.array(path); path = np.stack([np.convolve(np.pad(path[:, e], 2, mode="edge"), np.ones(5) / 5, "valid") for e in range(3)], 1); lit = r.random() < .6; H.tube(path, [w * (1.2 - q / len(path)) for q in range(len(path))], "BlightVein", AMBER if lit and r.random() < .6 else COLD if lit else DEAD, [(.9 if lit else 0.)] * len(path), 6, r.uniform(0, 9), .1)
    top = np.array((0, 0, size[2] * 1.02)); n = 0
    for _ in range(80):  # what it hangs by
        way = np.array((r.gauss(0, .55), r.gauss(0, .55), 1.)); way /= np.linalg.norm(way); d, i = A.look(top + (0, 0, .15), way, 16.)
        if i[0] < 0 or n >= 6: continue
        end = top + (0, 0, .15) + way * float(d[0] + .05); L = np.linalg.norm(end - top); m = int(L / .16) + 6; bow = np.array((r.gauss(0, .05), r.gauss(0, .05), -.05)) * L; ph = r.uniform(0, 6); w = r.uniform(.03, .065)
        H.tube([top * (1 - t) + end * t + bow * 4 * t * (1 - t) * .5 + .03 * np.array((math.sin(t * L * 2 + ph), math.cos(t * L * 1.7 + ph), 0)) * math.sin(math.pi * t) - (0, 0, .22 * (1 - t) ** 8) for t in np.linspace(0, 1, m)], [w * (1 + 1.6 * (1 - t) ** 6 + 1.8 * t ** 9) * (1 + .15 * math.sin(t * L * 5 + ph)) for t in np.linspace(0, 1, m)], "BlightFlesh", np.array(r.choice((TAR, LIVER, SINEW))) * .9, [.4 * math.sin(math.pi * t) for t in np.linspace(0, 1, m)], 10, 0, 1.); n += 1
    for _ in range(16): t = r.uniform(0, 2 * math.pi); d = r.uniform(0, .35) * big; slime(H, r, np.array((d * math.cos(t), d * math.sin(t), -size[2] * (.93 - .5 * (d / big) ** 2))), r.uniform(.2, 1.7), r.uniform(.004, .010))
    return H.mesh(k, name)


def add(k):
    piece = k.piece
    def bent(p, way):
        """Railing, pushed out of line by a root that has come up under it and taken hold. The same length and very nearly the same height."""
        r = p.rnd; out = lambda x, z: way * .17 * math.exp(-((x - .1 * way) / .42) ** 2) * (z / 1.04) ** .7; dip = lambda x, z: -.05 * math.exp(-((x + .3 * way) / .3) ** 2) * z; at = lambda x, z: V((x + .05 * way * z * math.exp(-(x / .5) ** 2), out(x, z), z + dip(x, z)))
        for x in (-1, 0): p.tube([at(x, z) for z in (0, .1, .14, .3, .5, .54, .58, .8, .95, 1.0, 1.1)], [.075, .075, .04, .036, .035, .06, .035, .035, .035, .065, .06], "Iron", 10, .7)
        for z, w in ((1.04, .035), (.55, .022), (.14, .022)): p.tube([at(-1 + i / 14, z) for i in range(29)], w, "Iron", 8, .75)
        for i in range(1, 12):
            x = -1 + i / 6
            if i == 6: continue
            loose = i in ((7, 8) if way > 0 else (4,)); p.tube([at(x, z) + V((0, way * .13 * (z - .14) if loose else 0, 0)) for z in (.14, .35, .6, .82) + (() if loose else (1.02,))], .011, "Iron", 5, .8)
        for j in range(3 if way > 0 else 4):  # and what did it
            ph = r.uniform(0, 6); w = r.uniform(.028, .055); q = [at(-.55 + 1.2 * t + .07 * math.sin(t * 9 + ph), max(0, .02 + (.62 + .3 * j / 3) * math.sin(math.pi * min(1, t * 1.15)) ** .8)) + V((0, .06 * math.cos(t * 13 + ph), 0)) for t in (i / 26 for i in range(27))]; p.tube(q, [w * (1.35 - .9 * i / 26) for i in range(27)], "Growth", 9, r.uniform(.16, .5))
        p.tube([V((.1 * way + .5 * (t - .5), -way * .12 * math.sin(t * 5), .06 * math.sin(math.pi * t) - .02)) for t in (i / 12 for i in range(13))], [.03 + .07 * math.sin(math.pi * i / 12) for i in range(13)], "Growth", 10, .3)
    @piece
    def Railing_Bent_A(p): bent(p, 1)
    @piece
    def Railing_Bent_B(p): bent(p, -1)
