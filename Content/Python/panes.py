"""Windows that break. A shot knocks a ragged hole in the glass, about the size of a window, and what fell out lies on the floor.
Nothing is made during play: the pane is given a material that can have holes (broken_materials in build_lantern_row.py) and is told where
they are, and the pieces that fall are parked out of sight until they are wanted. Places are in metres, except where a piece says otherwise."""
import math
import random

import unreal

HOLES = 8                                                              # to one piece of building; after that the farthest away heals
WIDE, BLAST = 62., 105.                                                # how far a hole reaches from where the bullet went in, and from a blast, cm
RAGGED, CRACKS = 34., 30.                                              # how much shorter than that some splinters stop, and how far the cracks run on, cm
SHARDS, FALL = 42, 14                                                  # pieces there are, and pieces that fall from each hole
FAR = 60.                                                              # farther off than this you wouldn't see them fall
GLASS = ("Pane", "Window", "Room", "Glass")
BARS, NEAR = "Iron", 8.                                                # the glazing bars go with the glass, but only iron this close to it, cm
KEEPS = ("SM_Ichor", "SM_Locomotive", "SM_Boiler")                     # whose iron isn't glazing bars: lanterns, and round the gauges
NAME = "Broken_%s_%d"
made = [0]                                                             # so that no two of these materials ever have the same name


def plain(name):
    """The kit's name for a material, also when it is one of ours: Broken_Pane_7 is still MI_Pane."""
    q = name.split("_")
    return "MI_" + q[1] if q[0] == "Broken" and len(q) == 3 else name


class Panes:
    def __init__(self, held):
        self.held, self.broken, self.next, self.falling = held, {}, 0, []
        self.on = {}                                                   # which thing each of broken is
        self.tell, self.quiet = None, None                             # tell: whom a new hole is told to (things.py); quiet: one that isn't yours, "new" or "old"

    # ---- holes
    def inside(self, thing, at):
        """A place, as the piece of building itself measures it (cm), so that holes in the train go along with it."""
        q = thing.get_world_transform().inverse_transform_location(unreal.Vector(*[c * 100. for c in at]))
        return q.x, q.y, q.z

    def open(self, thing, at, name):
        """Has the glass here gone already, or the bar?"""
        if not self.broken:
            return False
        had = self.broken.get(thing.get_path_name())
        if not had:
            return False
        p = self.inside(thing, at)
        bar = name == "MI_" + BARS
        if bar and not had[2]:
            return False
        return any(math.dist(p, q) < r - RAGGED / 2. and (not bar or abs(sum((a - b) * c for a, b, c in zip(p, q, n))) < NEAR) for q, r, n in had[1])

    def glazing(self, h, p, way):
        """Is the iron at p a glazing bar? A bullet snaps those: this gives the glass it is in front of, as (metres further on, facing, name, thing),
        or "gone" if the bullet has just come through that glass, or None if it is any other iron."""
        for s, reach, said in ((1., .15, None), (-1., .12, "gone")):
            on = .002
            for _ in range(5):
                a, b = (tuple(c + w * s * d for c, w in zip(p, way)) for d in (on, reach))
                q = self.held.meets(a, b) if on < reach else None
                if not q or q[3] is None or q[3] != h[3]:
                    break
                if q[2][3:] in GLASS:
                    return said or (on + q[0],) + tuple(q[1:])
                on += q[0] + .002
        return None

    def smash(self, thing, at, face, way, wide=WIDE):
        """Knocks a hole in it. way: which way whatever hit it was going. False if it isn't glass that can break."""
        key = thing.get_path_name()
        if key not in self.broken:
            inks, mesh = [], thing.get_editor_property("static_mesh")
            bars = not (mesh and str(mesh.get_name()).startswith(KEEPS))
            for i in range(thing.get_num_materials()):
                m = thing.get_material(i)
                n = m.get_name()[3:] if m and m.get_name().startswith("MI_") else ""
                new = unreal.load_asset("/Game/Kit/Materials/MI_%s_Broken" % n) if n in GLASS or n == BARS and bars else None
                if new:
                    made[0] += 1
                    inks.append(thing.create_dynamic_material_instance(i, new, NAME % (n, made[0])))
            if not inks:
                return False
            self.broken[key] = (inks, [], bars)
            self.on[key] = thing
        inks, holes, _ = self.broken[key]
        p, n = self.inside(thing, at), thing.get_world_transform().inverse_transform_direction(unreal.Vector(*face))
        n = (n.x, n.y, n.z)
        r = wide * math.dist(p, self.inside(thing, (at[0], at[1], at[2] + .01)))   # (a centimetre, at whatever size the piece is)
        k = next((i for i, q in enumerate(holes) if not q[1]), len(holes))   # one that has been mended, if there is any
        if k < len(holes):
            holes[k] = (p, r, n)
        elif k < HOLES:
            holes.append((p, r, n))
        else:
            k = max(range(HOLES), key=lambda i: math.dist(holes[i][0], p))
            holes[k] = (p, r, n)
        for ink in inks:
            ink.set_vector_parameter_value("Break%d" % k, unreal.LinearColor(p[0], p[1], p[2], r))
            ink.set_vector_parameter_value("Face%d" % k, unreal.LinearColor(n[0], n[1], n[2], 0.))
        if self.quiet != "old":
            self.shower(at, face, way, wide / 100.)
        if self.tell and not self.quiet:
            self.tell(at, face, way, wide)
        return True

    def heal(self, at, reach=.15):
        """There is new glass in every hole that near."""
        for key, (inks, holes, _) in self.broken.items():
            thing = self.on[key]
            p = self.inside(thing, at)
            far = reach * 100. * math.dist(p, self.inside(thing, (at[0], at[1], at[2] + .01)))
            for k, (q, r, n) in enumerate(holes):
                if r and math.dist(p, q) < far:
                    holes[k] = (q, 0., n)
                    for ink in inks:
                        ink.set_vector_parameter_value("Break%d" % k, unreal.LinearColor(q[0], q[1], q[2], 0.))

    def copy(self, at, face, way, wide, live):
        """A hole that another player has made. live: just now."""
        for w in (way, face, tuple(-c for c in face)):
            a, b = (tuple(p + k * c for p, c in zip(at, w)) for k in (-.3, .3))
            h = self.held.trace(a, b)
            if h and h[3] is not None and h[2][3:] in GLASS:
                self.quiet = "new" if live else "old"
                try:
                    return self.smash(h[3], tuple(at), tuple(face), tuple(way), wide)
                finally:
                    self.quiet = None
        return False

    # ---- what falls out
    def shower(self, at, face, way, wide):
        h = self.held
        eye = h.camera()[0]
        far = math.dist(at, (eye.x / 100., eye.y / 100., eye.z / 100.))
        if far > FAR:
            return
        level = math.hypot(face[0], face[1])
        side = (-face[1] / level, face[0] / level, 0.) if level > .1 else (1., 0., 0.)
        up = (0., 0., 1.) if level > .1 else (0., 1., 0.)
        on = 1. if sum(a * b for a, b in zip(way, face)) > 0. else -1.  # which side of the glass the bullet came out on
        floors = {}
        for s in (on, -on):
            a = tuple(c + f * s * .3 for c, f in zip(at, face))
            d = h.trace(a, (a[0], a[1], a[2] - 14.))
            floors[s] = a[2] - d[0] if d else a[2] - 14.
        for i in range(FALL):
            s = on if i % 4 else -on                                   # most go with the bullet, a few drop back towards you
            a, r = random.uniform(0., 2. * math.pi), wide * .75 * math.sqrt(random.random())
            p = [c + side[j] * r * math.cos(a) + up[j] * r * math.sin(a) + face[j] * s * .03 for j, c in enumerate(at)]
            push, wild = random.uniform(.5, 2.6) if s == on else random.uniform(.2, .9), lambda: random.uniform(-.5, .5)
            v = [face[j] * s * push + side[j] * wild() + (random.uniform(-.4, .7) if j == 2 else 0.) for j in range(3)]
            n = self.next
            self.next = (n + 1) % SHARDS
            self.falling = [q for q in self.falling if q[0] != n]
            self.falling.append([n, p, v, [90., math.degrees(math.atan2(face[1], face[0])), 0.], [random.uniform(-500., 500.) for _ in range(3)], floors[s]])
            h.show("Shard%d" % n, True)
        drop = math.sqrt(2. * max(.2, at[2] - floors[on]) / 9.81)
        h.late.append([drop + far / 343., "Glass_%d" % random.randrange(2), .7 / (1. + far / 10.)])

    def tick(self, dt):
        left = []
        for q in self.falling:
            n, p, v, turn, spin, floor = q
            v[2] -= 9.81 * dt
            for j in range(3):
                p[j] += v[j] * dt
                turn[j] += spin[j] * dt
            down = p[2] <= floor + .01
            if down:                                                   # it stays where it lands, flat
                p[2], turn[0], turn[2] = floor + .006 + .0004 * (n % 10), 0., 0.
            else:
                left.append(q)
            a = self.held.parts.get("Shard%d" % n)
            if a:
                a.set_actor_location_and_rotation(unreal.Vector(*[c * 100. for c in p]), unreal.Rotator(roll=turn[2], pitch=turn[0], yaw=turn[1]), False, True)
        self.falling = left

    def blast(self, at, reach=6.):
        """Every window within reach that a blast can get at."""
        n = 48
        for i in range(n):
            z = 1. - 2. * (i + .5) / n
            a, r = i * 2.39996, math.sqrt(1. - z * z)
            way = (r * math.cos(a), r * math.sin(a), z)
            h = self.held.trace(at, tuple(c + w * reach for c, w in zip(at, way)))
            if h and h[3] is not None and h[2] in ("MI_Pane", "MI_Window", "MI_Room", "MI_Glass"):
                self.smash(h[3], tuple(c + w * h[0] for c, w in zip(at, way)), h[1], way, BLAST)
