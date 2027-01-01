"""Another player as the game poses them (Content/Python/doll.py), on the real models with their guns, without Unreal.
  python3 Art/mates_preview.py OUT.jpg     standing, walking, running, creeping, aiming, swimming
  python3 Art/mates_preview.py places                   where the middle of each gun is from its grip: LYING in doll.py"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "Content", "Python")]
import kit, bpy, cv2, numpy as np, body_preview as BP, gun_preview as GP, held as H, guns as G, net as N, doll as D, stride as ST
from kit import V, pi
def places():
    import weapons_found as F
    kit.scene()
    for g in G.ORDER:
        o = F.whole(g); o.data.transform(kit.Matrix.Rotation(-pi / 2, 4, "X")); q = [v.co for v in o.data.vertices]; lo, hi = [[f(v[i] for v in q) for i in range(3)] for f in (min, max)]; x, z, y = 50 * (lo[0] + hi[0]), 50 * (lo[1] + hi[1]), 100 * lo[2]
        bpy.data.objects.remove(o); print(g, tuple(round(v, 2) for v in (x, y, z)), "" if max(abs(a - b) for a, b in zip((x, y, z), D.LYING[g])) < .02 else "<- doll.py says otherwise")
def play(body, seconds=1.3, speed=0., flags=0, gun="Rifle", yaw=0., pitch=0., eye=162., at=(0., 0., 0.), dt=1 / 60.):
    d = D.Doll(body[0]); t = -seconds
    while t < 1e-6:
        a = math.radians(yaw); v = speed * math.cos(a), speed * math.sin(a), 0.; d.tick(dt, N.State(1, 0, flags, G.ORDER.index(gun), (at[0] + v[0] * t, at[1] + v[1] * t, at[2]), yaw, pitch, v, eye, t), lambda x, y, p, q: (0., (0., 0., 1.))); t += dt
    return d
def put(sc, body, who, d):
    """What mates.py does in the level."""
    BP.stand(sc, body, who, d.legs, d.pose, True)
    if not d.gun: return
    g = G.GUNS[G.ORDER[d.s.gun]]; base = H.ue(*d.gun[0], *D.turn(d.gun[1]))                                                              # (the game has one model of the whole gun; its parts have their colours here)
    for n, p in G.pose(g, dict(aim=0., run=0., wall=0.), None, 0., 0., g["holds"])["parts"].items():
        if p is not None and not n.startswith("Hand"): o = bpy.data.objects.new(n, GP.mesh(g["parts"][n].mesh or n)); sc.collection.objects.link(o); o.matrix_world = base @ H.ue(*p)
def main(out):
    sc = kit.scene(); kit.setup(sc, 480, 560, kit.opt("--spp", 16)); ims = []; bodies = {w: BP.load(w) for w in ("Baker", "Marine", "Explorer")}
    for i, (name, who, k) in enumerate([("standing", "Baker", {}), ("walking", "Marine", dict(speed=3.4, gun="Shotgun")), ("running", "Explorer", dict(speed=6., flags=N.RUN, gun="Krag")), ("creeping", "Baker", dict(speed=1.7, flags=N.CROUCH, eye=72.)), ("aiming up", "Marine", dict(flags=N.AIM, pitch=20., gun="Turret")), ("a pistol", "Explorer", dict(gun="Revolver")), ("aiming a pistol", "Explorer", dict(gun="Broomhandle", flags=N.AIM)), ("gun away", "Baker", dict(flags=N.AWAY))]):
        BP.clear(sc); d = play(bodies[who], yaw=0., **k); put(sc, bodies[who], who, d); BP.slabs(sc, -3, 4); kit.camera(sc, (2.3, -2.1, 1.5), (.05, 0, .95), 34); BP.lamp(sc, (1.6, -2.2, 2.6), 130, size=.1); BP.lamp(sc, (-1.5, 1.5, 2.6), 60, (.6, .75, 1.), .3)
        ims.append(BP.shoot(sc, name, 480, 560, kit.opt("--spp", 16)))
    cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)]), [cv2.IMWRITE_JPEG_QUALITY, 90])
if __name__ == "__main__": places() if sys.argv[1] == "places" else main(sys.argv[1])
