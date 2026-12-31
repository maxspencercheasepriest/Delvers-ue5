"""The parasite on the real streets, as the game drives it: from the street up a wall and across a ceiling.
  python3 Art/parasite_preview.py OUT_FOLDER [--from 0 --n 1 --step 1 --fps 12 --w 640 --spp 16 --ev 2.0 --watch 1]      --watch 1 stands in the street and looks at it, otherwise you see what the player sees
  python3 Art/parasite_preview.py find        looks for a route to film: where it starts, which way, and what it is steered by (it goes in parasite_route.txt)"""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "Content", "Python"), os.path.join(os.path.dirname(HERE), "Scripts")]
import numpy as np, parasite as P, rays
BIG = ("Te_", "Do_", "Ga_", "Go_", "In_", "Th_", "St_", "Ex_")            # whole rows of houses, which start a long way from where they show
ROUTE = os.path.join(HERE, "parasite_route.txt")


def feel(M):
    def real(a, b):
        o, d = np.array((a[0], -a[1], a[2])), np.array((b[0] - a[0], a[1] - b[1], b[2] - a[2])); L = np.linalg.norm(d)
        if L < 1e-9: return None
        h = M.hit(o, d / L, L); return h and (tuple(p + (q - p) * h[0] / L for p, q in zip(a, b)), (h[2][0], -h[2][1], h[2][2]), True)
    return real


def walk(M, at, way, turns, seconds, every=30):
    """[(where, on, up, normal, pace, eye)] thirty to the second."""
    hit, c, out = feel(M), P.Crawler(at, way), []
    for k in range(int(seconds * 30)):
        c.look(turns[min(len(turns) - 1, k // every)], 0.); c.tick(1 / 30., hit, 1., 0., True); out.append((c.seen_at, c.on, c.up, c.n, c.pace, c.eye(hit), c.close > .7))
    return out


def find():
    import kit
    M = rays.Map("lantern_row"); L = [l[:3] for l in kit.district("lantern_row").L]; r = random.Random(kit.opt("--seed", 3)); best = (-9.,); spots = [s for s in M.stand if -10 < s[0] < 50 and abs(s[1]) < 12]
    import time; t0 = time.time()
    while time.time() - t0 < 50:
        x, y, z = r.choice(spots); a = r.uniform(0, 6.28); go = ((float(x), -float(y), float(z) + .1), (math.cos(a), math.sin(a), 0.), [r.choice((0., 0., 0., r.uniform(-2, 2))) for _ in range(8)]); w = walk(M, *go, 8.)
        near = [min(math.dist((q[0][0], -q[0][1], q[0][2]), l) for l in L) for q in w[::10]]; kinds = [0 if q[3][2] > .7 else 2 if q[3][2] < -.7 else 1 for q in w]; first = next((i for i, k in enumerate(kinds) if k), 999)
        turns = sum(math.dist(p[3], q[3]) > .3 for p, q in zip(w, w[1:])); score = -.12 * max(0, turns - 2) + min(kinds.count(1), 110) / 110 + 1.5 * min(kinds.count(2), 45) / 45 + (30 < first < 90) - sum(min(6, n) for n in near) / len(near) * .35 - sum(math.dist(p[0], q[0]) < .03 for p, q in zip(w, w[1:])) / 120
        if score > best[0]: best = (score, go, [kinds.count(i) for i in range(3)], sum(near) / len(near)); print(best[0], best[2:], flush=True)
    print(repr(best[1]))


def stand(hit, at, on, up, x):
    """Somewhere near it with nothing in between, a little above and ahead."""
    best = None
    for side in (1., -1.):
        for ahead in (.5, 0., -.5):
            for high in (.35, .7):
                a, d = at + up * .15, (x * side * .9 + on * ahead + up * high) * 1.1; h = hit((a.x, -a.y, a.z), (a.x + d.x, -a.y - d.y, a.z + d.z)); k = min(1., (math.dist((a.x, -a.y, a.z), h[0]) - .1) / d.length) if h else 1.
                if best is None or k > best[0] + .05: best = (k, a + d * k)
    return best[1]


def main(out):
    import bpy, kit, item_art as IA, stir_preview as SP
    from kit import V, Matrix, opt
    os.makedirs(out, exist_ok=True); IA.models(); M = rays.Map("lantern_row"); w = walk(M, *eval(open(ROUTE).read()), opt("--s", 8.)); seen = feel(M); flip = lambda q: V((q[0], -q[1], q[2])); near = lambda x, y, k=1: min(math.hypot(x - q[0][0], y + q[0][1]) for q in w[::15]) < k * opt("--near", 12.); sc = kit.scene(); wide = opt("--w", 640); kit.setup(sc, wide, wide * 9 // 16, opt("--spp", 16)); sc.render.use_persistent_data = True
    kit._preview.append(1); kit._eye[:] = (flip(w[0][0]), flip(w[-1][0])); kit.HAZE = (.0085, .0052, .0045); lamps = []
    for q in (r.rstrip("\n").split("\t") for r in open(HERE + "/lantern_row.tsv") if r.strip()):
        if q[0] not in ("mesh", "light") or q[1].startswith(("Cave_", "Ooze_City", "Fx_", "Block")): continue
        x, y, z = float(q[2]) / 100, -float(q[3]) / 100, float(q[4]) / 100
        if q[0] == "light": near(x, y) and lamps.append((x, y, z, tuple(map(float, q[5:8])), float(q[8]), float(q[9]) / 100, q[1]))
        elif near(x, y, 3 if q[1].startswith(BIG) else 1): SP.ready(q[1]); kit.place(q[1], x, y, z, -float(q[5]), float(q[6]), sc.collection)
    for x, y, z, c, pw, r, kind in lamps: d = bpy.data.lights.new("l", "POINT"); d.color = c; d.energy = pw * 1.5; d.shadow_soft_size = r; o = bpy.data.objects.new("l", d); o.location = (x, y, z); sc.collection.objects.link(o)
    new = IA.standing(); arm = next(o for o in new if o.type == "ARMATURE"); had = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=HERE + "/Models/A_Parasite_Run.fbx"); extra = [o for o in bpy.data.objects if o not in had]; act = next(o for o in extra if o.animation_data and o.animation_data.action).animation_data.action
    arm.animation_data_create(); arm.animation_data.action = act; arm.animation_data.action_slot = act.slots[0]; [bpy.data.objects.remove(o) for o in extra]; a0, a1 = act.frame_range; grown = arm.matrix_world.copy(); hold = bpy.data.objects.new("hold", None); sc.collection.objects.link(hold); arm.parent = hold
    g = bpy.data.lights.new("its", "POINT"); g.color = (1, .62, .36); g.energy = 7.; g.shadow_soft_size = .1; g.use_shadow = False; lit = bpy.data.objects.new("its", g); sc.collection.objects.link(lit); foot = 0.; feet = []
    for q in w: feet.append(foot); foot += q[4] / 30. / P.RUN * P.move(P.RUN, False)[1]
    for i in range(opt("--from", 0), opt("--n", 1), opt("--step", 1)):
        k = min(len(w) - 1, int(i * 30 / opt("--fps", 12))); at, on, up, n, pace, (eye, way, top), gone = w[k]; at, on, up = flip(at), flip(on), flip(up); y = -on; x = y.cross(up); m = Matrix((x, y, up)).transposed().to_4x4(); m.translation = at; hold.matrix_world = m
        for o in new: o.hide_render = gone and not opt("--watch", 0)
        t = a0 + (feet[k] * sc.render.fps) % (a1 - a0); sc.frame_set(int(t), subframe=t % 1); lit.location = at + up * .8 - on * .15
        if opt("--watch", 0): e = kit.opt("--eye", ""); eye_ = V(tuple(map(float, e.split(",")))) if e else stand(seen, at, on, up, x); cam = kit.camera(sc, eye_, at + up * .1, opt("--lens", 28.))
        else:
            cam = kit.camera(sc, V((0, 0, 0)), V((1, 0, 0)), 18); f, u = flip(way), flip(top); r = f.cross(u).normalized(); c = Matrix((r, r.cross(f), -f)).transposed().to_4x4(); c.translation = flip(eye); cam.matrix_world = c; cam.data.angle_x = math.radians(90)
        cam.data.clip_start = .02; bpy.context.view_layer.update(); sc.render.filepath = "/tmp/pp%d.exr" % os.getpid(); bpy.ops.render.render(write_still=True); kit.grade(sc.render.filepath, f"{out}/{i:04d}.jpg", cam, lamps, exposure=opt("--ev", 2.0)); print("did", i, flush=True)


if __name__ == "__main__": find() if sys.argv[1] == "find" else main(sys.argv[1])
