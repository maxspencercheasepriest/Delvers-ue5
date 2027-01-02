"""Light and dark, and what you can hear moving. Putting lamps out, lighting them again, shooting them, how easily you can be seen, and the
Hollowed's footsteps, which come to you round corners or dull through the walls and floors. The rules for all of it are sound_map.py's."""
import math

import unreal

import sound_map as SM

S = unreal.GameplayStatics
REACH, HIGH, BREAKS = 1.9, 2.95, .5                                    # how near a lamp must be, how high you can reach, and how near a bullet must pass its flame, m
HIDDEN, HALF = 6.5, 15.                                                # seen from no farther than this: hidden; than this: half hidden, m
STRIDE = {False: .8, True: 1.35}                                       # metres to a step, walking and running


class Dark:
    def __init__(self, loop):
        self.loop, self.off, self.broken, self.gone, self.eye = loop, {}, set(), {}, 2
        self.lights = None

    # ---- lamps
    def beside(self):
        """The lamp in front of you that you could reach, or None."""
        l = self.loop
        x, y, z = l.feet()
        yaw, best = math.radians(l.pc.get_control_rotation().yaw), None
        for k, (at, _, can) in enumerate(l.hunt.map.lamps):
            if not can or k in self.broken or not 0. < at[2] - z < HIGH:
                continue
            dx, dy = at[0] - x, at[1] - y
            d = math.hypot(dx, dy)
            if d < REACH and (d < .4 or (dx * math.cos(yaw) + dy * math.sin(yaw)) / d > .5) and (best is None or d < best[0]):
                best = (d, k)
        return best and best[1]

    def tick(self, tap):
        """Returns True if it used the press of E."""
        l = self.loop
        k = None if l.swimming or l.spot or l.open or l.page is not None else self.beside()
        if k is None:
            return False
        lit = l.hunt.map.lit[k]
        if tap:
            l.held.touch(l.hunt.map.lamps[k][0])
            self.put(k, not lit)
            self.tell(k)
            if lit:
                l.did(lambda t: t.lamps.add(k))
            l.play("Search_1", .4, 1.4 if lit else 1.1)
            l.hunt.noise(l.feet(), 3.)
            return True
        if not l.said:
            l.say("E   Put out the lamp" if lit else "E   Light the lamp", .05)
        return False

    def mend(self, k):
        """Whole and lit again, whatever became of it."""
        self.broken.discard(k)
        self.put(k, True)

    def tell(self, k):
        """The others see it go out, too."""
        if self.loop.things:
            self.loop.things.lamp(k)

    def put(self, k, on):
        """Puts a lamp out or lights it: the light, the glow of the glass, and what the Hollowed see by."""
        m = self.loop.hunt.map
        if m.lit[k] == on or on and k in self.broken:
            return
        m.lit[k] = on
        at = [c * 100. for c in m.lamps[k][0]]
        near = lambda a: math.dist((lambda p: (p.x, p.y, p.z))(a.get_actor_location()), at)
        if on:
            light, glass = self.off.pop(k, (None, []))
            if light:
                light.set_visibility(True)
            for c, i, was in glass:
                c.set_material(i, was)
            return
        world, light, glass = self.loop.world, None, []
        lamps = [(near(a), i, a) for i, a in enumerate(S.get_all_actors_of_class(world, unreal.PointLight)) if near(a) < 60. and not (a.actor_has_tag("Held") or a.actor_has_tag("Bag"))]
        if lamps:
            light = min(lamps)[2].point_light_component
            light.set_visibility(False)
        dark = unreal.load_asset("/Game/Kit/Materials/MI_Dark")
        for a in S.get_all_actors_of_class(world, unreal.StaticMeshActor):
            if near(a) < 330. and not a.actor_has_tag("Held"):
                c = a.static_mesh_component
                mesh = c.get_editor_property("static_mesh")
                if mesh and mesh.get_name().startswith("SM_Ichor"):
                    for i in range(c.get_num_materials()):
                        was = c.get_material(i)
                        if was and str(was.get_name()).startswith("MI_Lamp"):
                            glass.append((c, i, was))
                            c.set_material(i, dark)
        self.off[k] = (light, glass)

    def shot(self, at):
        """A bullet landed at a place. Lamps don't survive that."""
        l = self.loop
        if not l.hunt:
            return
        for k, (p, _, _) in enumerate(l.hunt.map.lamps):
            if k not in self.broken and math.dist(p, at) < BREAKS:
                self.put(k, False)
                self.broken.add(k)
                self.tell(k)
                l.play_at("Hit_Glass", p, .9)
                l.hunt.noise(p, 14.)

    # ---- being seen, and hearing
    def look(self, prey):
        """0 hidden, 1 half hidden, 2 plain to see."""
        d = SM.seen_from(prey.light, prey.gait, prey.lantern) * prey.shade
        self.eye = 0 if d < HIDDEN else 1 if d < HALF else 2

    def steps(self, dt):
        """Everything that walks makes a noise doing it."""
        l = self.loop
        m, me = l.hunt.map, l.feet()
        ear = m.nearest(me)
        for h in l.hunt.all:
            if not h.alive or h.pace < .3:
                continue
            fast = h.pace > 3.
            self.gone[h.i] = self.gone.get(h.i, 0.) + h.pace * dt / (1.5 if h.boss else 1.)
            if self.gone[h.i] < STRIDE[fast]:
                continue
            self.gone[h.i] = 0.
            a = m.nearest(h.at)
            if a is None or ear is None:
                continue
            carry = SM.step_carry(SM.SPRINT if fast else SM.WALK, m.under[a]) * (2.2 if h.boss else .6 if h.pace < 1. else 1.1)   # one that is creeping up on you is hard to hear
            if math.dist(h.at, me) < carry * 1.5 and len(l.hunt.jobs.todo) < 20:
                l.hunt.jobs.ask(m.hear(a, ear, carry), lambda what, h=h, at=h.at: self.heard(what, h, at))

    def heard(self, what, h, at):
        if not what:
            return
        l, big = self.loop, h.boss
        if what.dull:                                                  # through a wall or a floor: a thud, and not certainly which storey
            l.play_at("Thud_%d" % l.r.randrange(2), what.seems, (.9 if big else .55) * (.35 + .65 * what.level), (.75 if big else 1.) * l.r.uniform(.94, 1.06))
        else:
            where, loud = at if what.doubt < 1. else what.seems, (1.2 if big else .7) * (.35 + .65 * what.level)
            l.play_at("Pad_%d" % l.r.randrange(3), where, loud, (.6 if big else 1.) * l.r.uniform(.94, 1.06))
            if big and h.kind == "Turnkey":                            # his keys
                l.play_at("Turnkey_Keys" if l.sounds.get("Turnkey_Keys") else "Chain", where, loud * .5, l.r.uniform(.9, 1.1))
            on = l.held.standing_on(at)
            if on != "Stone":                                          # and what it is walking on: boards, iron, something soft
                n = l.held.footstep(on, l.r.randrange(4))
                l.sounds.setdefault(n, l.held.sounds[n][0])
                l.play_at(n, where, loud * .8, (.62 if big else .86) * l.r.uniform(.94, 1.06))
