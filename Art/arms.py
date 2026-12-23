"""Flick's bare arm (Art/Source/Arm.npz: a right hand, flat, palm down, fingers +Y, with its bones) closed round whatever held.py says its fingers go round.
hand(name, fingers, thumb, wrist, elbow, left) takes the same lists of points as the gloves did; the skin is the painted sheet Art/Source/Hand_Skin.jpg, back and palm."""
import os, math, bpy, numpy as np
import kit
from kit import P, V
HERE = os.path.dirname(os.path.abspath(__file__)); A = np.load(HERE + "/Source/Arm.npz"); REST, FACES, W, HEADS, BONES = A["verts"].astype(float), A["faces"], A["weights"].astype(float), A["heads"].astype(float), list(A["bones"])
CHAINS = [["BoneIndexBase", "BoneIndexMid", "BoneIndexEnd"], ["BoneMiddleBase", "BoneMiddleMid", "BoneMiddleBaseEnd"], ["BoneRingBase", "BoneRingMiddle", "BoneRingEnd"], ["BonePinkyBase", "BonePinkyMid", "BonePinkyEnd"], ["Bone003", "Bone004", "Bone005"]]
#        on the painted sheet, 1/700 of its width: knuckle, middle joint, tip of each finger and the thumb, then the wrist, thumb side first
BACK = [[(500, 488), (494, 410), (491, 330)], [(556, 480), (554, 398), (561, 317)], [(607, 487), (610, 412), (620, 330)], [(640, 508), (661, 441), (676, 369)], [(455, 548), (424, 497), (396, 452)], [(490, 665), (640, 665)]]
PALM = [[(190, 165), (205, 78), (216, 6)], [(145, 160), (149, 75), (153, 3)], [(105, 165), (100, 80), (95, 7)], [(72, 180), (50, 102), (36, 38)], [(240, 205), (282, 160), (324, 130)], [(212, 285), (62, 285)]]
def head(n): return HEADS[BONES.index(n)]
def tip(c):
    """The far end of a finger: its last bone's skin, furthest along."""
    a, b = head(c[1]), head(c[2]); d = (b - a) / np.linalg.norm(b - a); v = REST[W[:, BONES.index(c[2])] > .5]; k = v[(v - b) @ d > ((v - b) @ d).max() - .002].mean(0); return k
THUMB = 1.5                                                             # how much the thumb has to say in where the palm goes
TIPS = [tip(c) for c in CHAINS]
def warp(sheet):
    """Flat hand -> painted sheet, as a smooth bend through the joints and both sides of them."""
    a, b = [], []
    for c, t, q in zip(CHAINS, TIPS, sheet):
        j = [head(c[0]), head(c[1]), t] if c[0] != "Bone003" else [head(c[1]), head(c[2]), t]
        for i in range(3):
            d = (j[min(2, i + 1)] - j[max(0, i - 1)])[:2]; d /= np.linalg.norm(d); e = np.subtract(q[min(2, i + 1)], q[max(0, i - 1)]).astype(float); e /= np.linalg.norm(e); a.append(j[i][:2]); b.append(q[i])
            if i and i < 2:
                for s in (-1, 1): a.append(j[i][:2] + s * .0092 * np.array([-d[1], d[0]])); b.append(np.array(q[i]) + s * (17.5 if sheet is BACK else -17.5) * np.array([e[1], -e[0]]))
    side = lambda y, s: s * max(s * v[0] for v in REST if abs(v[1] - y) < .006) * .97                                                                         # the outline, at the wrist and halfway down the little finger's edge
    for s, q in zip((-1, 1), sheet[5]): a.append((side(-.026, s), -.026)); b.append(q)
    a.append((side(.022, 1), .022)); b.append((657, 590) if sheet is BACK else (53, 235))
    a, b = np.array(a), np.array(b, float); n = len(a); U = lambda r: r * r * np.log(r + 1e-9); D = np.linalg.norm(a[:, None] - a[None], axis=2); Q = np.hstack([np.ones((n, 1)), a]); M = np.block([[U(D) + np.eye(n) * 1e-7, Q], [Q.T, np.zeros((3, 3))]]); k = np.linalg.solve(M, np.vstack([b, np.zeros((3, 2))]))
    return lambda p: np.hstack([U(np.linalg.norm(p[:, None] - a[None], axis=2)), np.ones((len(p), 1)), p]) @ k
def turn(a, b):
    """The shortest turn that takes one direction to another."""
    return np.array(V(tuple(a)).rotation_difference(V(tuple(b))).to_matrix())
def bent(r, bone, to, most):
    """Turns a bone towards something, but no further than a joint goes."""
    q = V(tuple(r @ bone)).rotation_difference(V(tuple(to))); ax, an = q.to_axis_angle(); return np.array(kit.Matrix.Rotation(min(an, math.radians(most)), 3, ax)) @ r
def hand(name, fingers, thumb, wrist, elbow, left=False, scale=1.):
    flip = np.array([-1., 1, 1]) if left else np.ones(3); rest, heads, tips = REST * flip * scale, HEADS * flip * scale, [t * flip * scale for t in TIPS]; at = lambda n: heads[BONES.index(n)]
    wr, el = np.array(wrist, float), np.array(elbow, float); paths = [np.array(f, float) for f in fingers] + [np.array(thumb, float)]
    src = np.array([at("BoneHand")] + [at(c[0]) for c in CHAINS[:4]] + [at("Bone004")]); dst = np.array([wr] + [p[0] for p in paths]); w = np.array([1., 2, 2, 2, 2, THUMB]); w /= w.sum()               # the palm goes where the knuckles and the wrist are
    s0, d0 = w @ src, w @ dst; u, _, vt = np.linalg.svd((src - s0).T @ np.diag(w) @ (dst - d0)); R = vt.T @ np.diag([1, 1, np.sign(np.linalg.det(vt.T @ u.T))]) @ u.T; palm = lambda p: (p - s0) @ R.T + d0
    move = {"BoneHand": (R, at("BoneHand"), palm(at("BoneHand")))}
    for c, t, path in zip(CHAINS, tips, paths):
        joints = [at(n) for n in c] + [t]; here = palm(joints[0]); r = R; fine = np.vstack([np.linspace(a, b, 24, endpoint=False) for a, b in zip(path, path[1:])] + [path[-1] + (path[-1] - path[-2]) / np.linalg.norm(path[-1] - path[-2]) * np.linspace(0, .06, 40)[:, None]]); done = 0
        for i, n in enumerate(c):
            bone = joints[i + 1] - joints[i]; L = np.linalg.norm(bone); far = np.linalg.norm(fine[done:] - here, axis=1); k = done + (int(np.argmin(np.where(far >= L, 0, 1))) if (far >= L).any() else len(far) - 1)                    # where the path is one bone away
            if c[0] == "Bone003" and i == 0: k = 0
            to = fine[k] - here; r = bent(r, bone, to, ((32, 55, 65) if c[0] == "Bone003" else (95, 110, 80))[i]); move[n] = (r, joints[i], here); here = here + r @ bone; done = k
    a = at("BoneHand"); w0 = palm(a); d = (el - wr) / np.linalg.norm(el - wr); f = turn(R @ (at("BoneArm") - a), d) @ R
    move["BoneWristRoll"] = (f, a, w0); move["BoneArm"] = (f, a, w0); out = np.zeros_like(rest)
    for n, (r, o, p) in move.items(): out += W[:, [BONES.index(n)]] * ((rest - o) @ r.T + p)
    keep = REST[:, 1] > -.12; used = np.flatnonzero(keep); new = -np.ones(len(rest), int); new[used] = range(len(used)); polys, loops = [], []; back, front = warp(BACK), warp(PALM); uvs = [back(REST[:, :2]), front(REST[:, :2])]
    for u, (x0, x1, y1, y2) in zip(uvs, ((492, 638, 660, 694), (210, 64, 280, 311))):                                                                        # past the wrist: straight on, slowing down so as not to run off the painting
        far = np.clip((-.022 - REST[:, 1]) / .012, 0, 1); wide = np.abs(REST[(REST[:, 1] < -.02) & (REST[:, 1] > -.05), 0] - .004).max(); on = np.stack([(x0 + x1) / 2 + (x1 - x0) / 2 * np.clip((REST[:, 0] - .004) / wide, -1, 1) * .95, y1 + (y2 - y1) * (1 - np.exp((REST[:, 1] + .024) / .035))], 1); u += (on - u) * far[:, None]; u /= 700
    for q in FACES:
        q = [int(i) for i in q if i >= 0]
        if not all(keep[i] for i in q): continue
        n = np.cross(REST[q[1]] - REST[q[0]], REST[q[2]] - REST[q[0]]); side = 0 if n[2] > 0 else 1; q = q[::-1] if left else q; polys.append([new[i] for i in q]); loops += [uvs[side][i] for i in q]
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in out[used]], [], polys); uv = me.uv_layers.new(name="UVMap").data
    for l, c in zip(uv, loops): l.uv = (c[0], 1 - c[1])
    c = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER"); [setattr(x, "color", (1, 1, 1, 1)) for x in c.data]; me.materials.append(kit.material("Skin")); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = 1; m.boundary_smooth = "PRESERVE_CORNERS"; bpy.context.view_layer.update(); fine = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); fine.polygons.foreach_set("use_smooth", [True] * len(fine.polygons)); return fine, w0
