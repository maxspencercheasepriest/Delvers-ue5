"""The finished map as something to throw rays at: what is there, how far, made of what. For tools that set things on walls, floors and ceilings (damage_kit.py, stains.py).
Metres, with Blender's directions as in the layouts."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE] if HERE not in sys.path else []
import read_fbx as R, weather_map as WM
LOOSE = ("Fx_", "Sky_", "Litter_", "Blight_", "Cave_", "Ooze_")           # not counted as surfaces


class Map:
    def __init__(s, m, leave=()):
        import bpy                                      # (mathutils comes with it)
        from scipy.spatial import cKDTree
        s.P = [p for p in map(WM.Piece, WM.rows(m)) if WM.there(p.name) and not p.name.startswith(LOOSE + tuple(leave))]
        s.centre = np.array([p.out((p.lo + p.hi) / 2) for p in s.P]); s.reach = np.array([np.linalg.norm(p.hi - p.lo) / 2 * p.k for p in s.P]); s.trees = {}
        s.stand = np.array([l.split()[1:4] for l in open(WM.MAPS[m]) if l[0] == "n"], float); s.walk = cKDTree(s.stand[:, :2])

    def tree(s, n):
        from mathutils.bvhtree import BVHTree
        if n not in s.trees: g = R.model(n); s.trees[n] = BVHTree.FromPolygons(g["v"].tolist(), g["t"].tolist()), [g["names"][i] for i in g["m"]]
        return s.trees[n]

    def near(s, q, r): return np.flatnonzero(np.linalg.norm(s.centre - q, axis=1) < s.reach + r)

    def hit(s, o, d, far, among=None):
        """The first thing a ray meets: (how far, its material, which way that face looks, the piece), or None. d is one metre long."""
        from mathutils import Vector as V
        o, d = np.asarray(o, float), np.asarray(d, float); best = None
        for i in s.near(o, far) if among is None else among:
            p = s.P[i]; a, b = p.into(np.array([o, o + d])); at, n, face, t = s.tree(p.name)[0].ray_cast(V(a), V(b - a).normalized(), far / p.k)
            if at is not None and (best is None or t * p.k < best[0]): best = t * p.k, s.tree(p.name)[1][face], p.out(np.array(n)) - p.at, p
        if best is None: return None
        n = best[2] / np.linalg.norm(best[2]); return best[0], best[1], n if n @ d < 0 else -n, best[3]

    def flat(s, q, n, right, up, box, of, slack=.008, stand=.6, steps=5, share=1.):
        """Is there nothing but level surface of the materials in `of` all over a patch, and nothing standing in front of it? box: from and to, along right and along up."""
        c, ok, all_ = s.near(q, stand + 3), 0, steps * steps
        for i, a in enumerate(np.linspace(*box[:2], steps)):
            for b in np.linspace(*box[2:], steps):
                h = s.hit(q + right * a + up * b + n * stand, -n, stand + .3, c); good = h and h[1] in of and not h[3].name.startswith("Fit_") and abs(h[0] - stand) < slack and h[2] @ n > .985; ok += bool(good); all_ -= not good
                if all_ < share * steps * steps: return False
        return True

    def floor(s, q, r=.8):
        """The height of the floor people walk on by a place, or None."""
        near = s.stand[s.walk.query_ball_point(q[:2], r)]; near = near[(near[:, 2] < q[2] + .1) & (near[:, 2] > q[2] - 7)] if len(near) else near; return (near[:, 2].max(), np.ptp(near[near[:, 2] > near[:, 2].max() - 1.5][:, 2])) if len(near) else None

    def patches(s, of, way, least=.08, skip=(), fittings=False):
        """Every triangle of some materials that looks one way (0 sideways, 1 up, -1 down): (corners, which way it looks), and their areas added up."""
        T, N, A = [np.zeros((0, 3, 3))], [np.zeros((0, 3))], [np.zeros(0)]
        for p in s.P:
            g = R.model(p.name); see = [i for i, n in enumerate(g["names"]) if n in of]
            if not see or p.name.startswith("Fit_") != fittings or p.name.startswith(tuple(skip)): continue
            t = p.out(g["v"][g["t"][np.isin(g["m"], see)]]); x = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); L = np.linalg.norm(x, axis=1); z = x[:, 2] / np.maximum(L, 1e-9); ok = (L > least) & (abs(z - way) < .02); T.append(t[ok]); N.append(x[ok] / L[ok, None]); A.append(L[ok] / 2)
        return np.concatenate(T), np.concatenate(N), np.cumsum(np.concatenate(A))
