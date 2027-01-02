"""The other players, in Unreal: their bodies, guns, lanterns, steps and shots, and what happens when you shoot one or one shoots you.
How a body stands is worked out in doll.py, who is where and what a shot does in versus.py. build_lantern_row.py calls put_down, because nothing new can be made
while you play; init_unreal.py runs Mates. Places are in metres unless a line says otherwise."""
import math
import random

import unreal

import bounty
import doll
import flock
import guns as G
import limp
import net
import stride as ST
import tuning as settings
import belt as B
import boss as BO
import versus
import words

S, V, R = unreal.GameplayStatics, unreal.Vector, unreal.Rotator
LOOKS = 3                                                              # as many as the menu has, in the order of bodies.DELVERS
EACH, FALLEN = 5, 2                                                    # bodies of each look there can be at once, and dead ones
OTHERS = versus.TEAMS * versus.SIZE - 1
LAMPS, FLASHES, MARKS = 4, 2, versus.SIZE - 1
LAMP, FLASH = (5., (255, 168, 92), 1300.), (150., (255, 176, 104), 1800.)   # candela, colour, how far it reaches in cm. No shadows: a light that moves and casts them has every one drawn again each frame
AT_HIP = (10., -26., -62.)                                             # the lantern, from their eyes: ahead, right, up, cm
SEEN = 260.                                                            # farther off than this nobody is drawn
NEAR, MID = 40., 110.                                                  # moved every frame nearer than the first, every other one nearer than the second, and every fourth beyond
STEPS = 28.                                                            # their feet are heard this far off
BLINK, LIMP = .05, .05                                                 # seconds a muzzle lights up, and until physics may take hold of a body that has just been drawn
JUST = 1.5                                                             # seconds after a wound that kills in which it is what killed you
SMOKE = (.50, .48, .45), 1.6, .55


def put_down(spawn, bodies, kit, crowd):
    """All of it, parked out of sight. kit is build_lantern_row itself."""
    import yourself
    away, E = unreal.Vector(0, 0, -3000), unreal
    def park(cls, name):
        a = spawn(cls, away, None, "Mate_" + name, "Others")
        a.set_editor_property("tags", ["KitBuilt", name, "Mate"])
        a.set_editor_property("hidden", True)
        return a
    def model(name, mesh, size=1.):
        a = park(E.StaticMeshActor, name)
        c = a.static_mesh_component
        c.set_mobility(E.ComponentMobility.MOVABLE)
        c.set_static_mesh(mesh)
        kit.ghost(c)
        a.set_actor_scale3d(E.Vector(size, size, size))
        return c
    def light(name, candela, colour, reach):
        c = park(E.PointLight, name).point_light_component
        c.set_mobility(E.ComponentMobility.MOVABLE)
        for k, v in dict(intensity_units=E.LightUnits.CANDELAS, intensity=candela, light_color=E.Color(r=colour[0], g=colour[1], b=colour[2], a=255), attenuation_radius=reach, source_radius=5., cast_shadows=False).items():
            c.set_editor_property(k, v)
    load = E.EditorAssetLibrary.load_asset
    for i in range(OTHERS):
        model("Gun%d" % i, load(kit.KIT + "/Meshes/SM_Find_Rifle"), kit.SCALE)
    for i in range(MARKS):                                             # a small light over the heads of your own team. Unreal's ball is 100 cm across
        c = model("Mark%d" % i, load("/Engine/BasicShapes/Sphere"), .05)
        c.set_material(0, load(kit.KIT + "/Materials/MI_Lamp"))
        c.set_editor_property("cast_shadow", False)
    for i in range(LAMPS):
        light("Lamp%d" % i, *LAMP)
    for i in range(FLASHES):
        light("Flash%d" % i, *FLASH)
    for look, name in enumerate(bodies.DELVERS[:LOOKS]):
        who = bodies.body(name)
        if not who:
            continue
        for i in range(EACH):
            a = park(E.StaticMeshActor, "Body%d_%d" % (look, i))
            a.static_mesh_component.set_mobility(E.ComponentMobility.MOVABLE)
            kit.ghost(a.static_mesh_component)
            c = yourself.poseable(a)
            c.set_mobility(E.ComponentMobility.MOVABLE)
            c.set_skinned_asset_and_update(who[0])
            for k in range(c.get_num_materials() if who[1] else 0):
                c.set_material(k, who[1])
            kit.ghost(c)
            c.set_editor_property("bounds_scale", 1.6)                 # it was measured standing up straight
        for i in range(FALLEN):
            c = park(E.SkeletalMeshActor, "Dead%d_%d" % (look, i)).skeletal_mesh_component
            c.set_mobility(E.ComponentMobility.MOVABLE)
            kit.ghost(c)
            crowd.thrifty(c, E)
            bodies.dress(c, who)


def beside(pawn, at, yaw, mine, team):
    """Where you stand of those who start at one place: (place, which way you face). mine: your number in your team. team: 0, or a number for each team if all of them start here.
    Every computer works it out for itself from the same map, so nobody gets the same spot."""
    def line(a, b):
        h = unreal.SystemLibrary.line_trace_single(pawn, V(*[c * 100. for c in a]), V(*[c * 100. for c in b]), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [pawn], unreal.DrawDebugTrace.NONE, True)
        h = h.to_tuple() if h else None
        return h if h and h[0] else None
    def spots(c, rings, turn):
        """Places round c that you could walk to from it, the nearest first."""
        for far in rings:
            for k in range(8):
                a = math.radians(turn + 45. * k)
                dx, dy = math.cos(a), math.sin(a)
                p = c[0] + dx * far, c[1] + dy * far
                if any(line((c[0], c[1], c[2] + up), (c[0] + dx * (far + .5), c[1] + dy * (far + .5), c[2] + up)) for up in (.6, 1.5)):
                    continue
                h = line((*p, c[2] + .9), (*p, c[2] - .7))
                if h and abs(h[5].z / 100. - c[2]) < .4:
                    yield p[0], p[1], h[5].z / 100.
    at = tuple(at)
    if team:                                                           # a little way off, where the others can be seen
        found = []
        for p in spots(at, (9., 7., 5.), yaw):
            if all(math.dist(p, q) > 4. for q in found):
                found.append(p)
            if len(found) >= team:
                break
        if found:
            p = found[min(team, len(found)) - 1]
            at, yaw = p, math.degrees(math.atan2(at[1] - p[1], at[0] - p[0]))
    if mine:
        near = [p for _, p in zip(range(mine), spots(at, (1.3, 2.3), yaw + 90.))]
        at = near[-1] if near else at
    return at, yaw


class Mate:
    """One of the others, as held.py wants anything that can be shot."""
    alive, boss, sound, sees, health = True, False, "Hit_Soft", 0., versus.HEALTH

    def __init__(self, all_, who, slot):
        """slot: (look, its actor, its bones, how each was made, their sizes)"""
        self.all, self.who, self.slot = all_, who, slot
        self.look, self.actor, self.c, rest, self.sizes = slot
        self.doll, self.at, self.off, self.wait, self.lit = doll.Doll(rest), (0., 0., 0.), 0., 0., False
        self.hand = next(i for i in range(OTHERS + 1) if i not in {m.hand for m in all_.all.values()})   # which of the parked guns is in theirs
        self.gun, self.dead, self.way, self.cart, self.casts = None, False, None, (None, 0), True   # gun: which its model is now; way: which way the last shot that hit them was going; cart: the last cartridge of yours that did

    @property
    def open(self):
        """Can you hurt them? Nobody is hurt in the square, nor by their own team."""
        m = self.all.match
        return not self.dead and self.all.under and bool(m) and not m.friend(self.who) and bool(self.doll.bones)

    def stabbed(self, what, way, at=None):
        """kitbag.py says you have got them with one of belt.PLAYER. at: where, if it was thrown."""
        self.way = way
        self.all.match.stab(self.who, what, way, at is not None and math.dist(at, self.doll.crown) < doll.HEAD + .06)
        self.all.held.struck(False)
        self.all.sound("delver_hit", self.at)

    def met(self, a, b):
        """Shots go past your own team."""
        if not self.open:
            return None
        h = self.doll.met(a, b)
        return h and (h[0], h[1], "MI_Flesh", self)

    def shot_by(self, b, at, metres):
        """loop.py says a bullet of yours went into them. The host works out what it did."""
        head = math.dist(at, self.doll.crown) < doll.HEAD + .02
        if self.cart[0] is not b.shot:
            self.all.carts += 1
            self.cart = b.shot, self.all.carts
        self.way = tuple(getattr(b, "v", None) or (0., 0., 0.))
        self.all.match.hit(self.who, b.name, head, getattr(b, "power", 1.), self.cart[1], ST.unit(self.way))
        self.all.held.struck(False)
        self.all.sound("delver_hit", self.at)

    def put(self, s, dt, near):
        """Moves the body and the gun. near: is it worth its steps and its shadow?"""
        d, c, space = self.doll, self.c, unreal.BoneSpaces.COMPONENT_SPACE
        step = d.tick(dt, s, self.all.ground)
        self.at = s.at
        x, y, z = (100. * q for q in s.at)
        self.actor.set_actor_location_and_rotation(V(x, y, z), R(roll=0., pitch=0., yaw=s.yaw - 90.), False, True)
        for n in ST.NEEDS:                                             # each after what it hangs from
            (p, q), t = d.pose[n], unreal.Transform()
            t.translation, t.rotation, t.scale3d = V(*p), unreal.Quat(*q), V(*self.sizes[n])
            c.set_bone_transform_by_name(n, t, space)
        self.all.show(self.actor, True)
        a = self.all.parts.get("Gun%d" % self.hand)
        if a:
            if d.gun:
                name = G.ORDER[s.gun % len(G.ORDER)]
                if name != self.gun:
                    self.gun = name
                    m = unreal.load_asset("/Game/Kit/Meshes/SM_Find_" + name)
                    if m:
                        a.static_mesh_component.set_static_mesh(m)
                at, (pitch, yaw, roll) = d.lying()
                a.set_actor_location_and_rotation(V(*at), R(roll=roll, pitch=pitch, yaw=yaw), False, True)
            self.all.show(a, bool(d.gun))
        if near != self.casts:
            self.casts = near
            c.set_cast_shadow(near)
        return step

    def hide(self):
        self.all.show(self.actor, False)
        a = self.all.parts.get("Gun%d" % self.hand)
        if a:
            self.all.show(a, False)


class Mates:
    def __init__(self, world, name):
        self.world, self.under, self.match, self.held, self.loop = world, name == "LanternRow", None, None, None
        self.parts = {str(a.get_editor_property("tags")[1]): a for a in S.get_all_actors_with_tag(world, "Mate")}
        self.shown, self.all, self.slots, self.limp, self.flash, self.rng = {}, {}, {}, [], [0.] * FLASHES, random.Random()
        self.mine, self.base, self.bangs, self.told, self.carts, self.last, self.dying, self.frame = None, (), None, 0, 0, None, False, 0
        self.proof = set()                                             # who has the proof on them
        self.fell = {}                                                 # {who: when they died, until they are up again}
        for n, a in self.parts.items():
            a.set_actor_enable_collision(False)
        self.near = unreal.load_asset("/Game/Kit/Sounds/ATT_Near")
        self.clock = 0.

    # ---- small helpers
    def show(self, a, on):
        if self.shown.get(a, False) != on:
            self.shown[a] = on
            a.set_actor_hidden_in_game(not on)

    def ground(self, x, y, top, low):
        hit = unreal.SystemLibrary.line_trace_single(self.world, V(x, y, top), V(x, y, low), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
        h = hit.to_tuple() if hit else None
        return (h[5].z, (h[7].x, h[7].y, h[7].z)) if h and h[0] else None

    def say(self, text, seconds=6.):
        unreal.SystemLibrary.print_string(self.world, text, True, False, unreal.LinearColor(.9, .78, .5, 1.), seconds)

    def sound(self, what, *q):
        """loop.py knows how far off each of these is heard: shot_heard(gun, at), delver_hit(at), delver_dies(at)."""
        if self.loop:
            getattr(self.loop, what, lambda *q: None)(*q)

    def slot(self, look):
        """A body nobody has: of that look if there is one."""
        used = {m.actor for m in self.all.values()}
        for k in range(LOOKS):
            for i in range(EACH):
                n = "Body%d_%d" % ((look + k) % LOOKS, i)
                a = self.parts.get(n)
                if not a or a in used:
                    continue
                if n not in self.slots:
                    self.slots[n] = self.measure((look + k) % LOOKS, a)
                if self.slots[n]:
                    return self.slots[n]
        return None

    def measure(self, look, a):
        c, rest, sizes = a.get_component_by_class(unreal.PoseableMeshComponent), {}, {}
        for n in ST.NEEDS if c else ():
            if c.does_socket_exist(n):                                 # (a bone is as good as a socket)
                t = c.get_bone_transform_by_name(n, unreal.BoneSpaces.COMPONENT_SPACE)
                p, q, k = t.translation, t.rotation, t.scale3d
                rest[n], sizes[n] = ((p.x, p.y, p.z), (q.x, q.y, q.z, q.w)), (k.x, k.y, k.z)
        wrong = ST.sound(rest) if c else "it has no bones to pose"
        if wrong:
            unreal.log_error("Another player's body (%d) can't be shown: %s" % (look, wrong))
            return None
        return look, a, c, rest, sizes

    # ---- every frame
    def tick(self, dt, walker, pawn, pc, news):
        """news: what together.py's tick gave. Returns "dead" if somebody has just killed you."""
        self.clock += dt
        self.frame += 1
        self.held, self.loop = walker.held or None, walker.loop or None
        new = walker.together.match if walker.together else None
        if new is not self.match:
            self.clear()
            self.match = new
        for w in news:
            self.happened(w)
        out = None
        if self.match and self.match.ready:
            self.me(walker, pawn, pc)
            out = "dead" if self.loop and self.under and self.loop.dying <= 0. and self.loop.trip.health <= 0. else None
            self.others(dt, pawn)
        self.aimed_at()
        self.lights(dt)
        self.lie(dt)
        return out

    def me(self, walker, pawn, pc):
        """Tells the others where you are, what you fired and when you died."""
        held, loop, river = self.held, self.loop, walker.river if walker.river else None
        p, v, look = pawn.get_actor_location(), pawn.get_velocity(), pc.get_control_rotation()
        half = pawn.capsule_component.get_scaled_capsule_half_height()
        feet = p.x / 100., p.y / 100., (p.z - half) / 100.
        wet = bool(river) and river.swim.swimming
        dead = bool(loop) and loop.dying > 0. or bool(river) and river.swim.dead > 0.
        away = bool(walker.menu) or wet or not held or held.up < .5
        flags = (net.DOWN * self.under | net.CROUCH * bool(walker.crouching) | net.LIT * bool(held and held.lit and not walker.menu) | net.DEAD * dead
                 | net.FALLING * (wet or bool(pawn.get_editor_property("character_movement").is_falling())) | net.AWAY * away | net.AIM * bool(held and held.aim > .5) | net.RUN * bool(held and held.run > .5)
                 | net.SWIM * wet | self.ways(loop))
        self.match.here(look=(held.who or 0) % LOOKS if held else 0, flags=flags, gun=versus.GUNS.index(held.name) if held else 0, at=feet, yaw=look.yaw, pitch=(look.pitch + 180.) % 360. - 180.,
                        v=(v.x / 100., v.y / 100., 0.), eye=half + 74. if half > 60. else half + 32., health=loop.trip.health if loop and self.under else 100.)
        if held:
            if held.bangs is not self.bangs:                           # (loop.py empties it once the Hollowed have heard)
                self.bangs, self.told = held.bangs, 0
            for gun in held.bangs[self.told:]:
                self.match.shot(gun, (feet[0], feet[1], feet[2] + 1.5))
            self.told = len(held.bangs)
        if loop and loop.blame:
            self.last, loop.blame = (*loop.blame, self.clock), None
        dying = self.under and bool(loop) and loop.dying > 0.
        if dying and not self.dying:
            by, gun, when = self.last or (None, "", -9.)
            by = by if self.clock - when < JUST else None
            self.match.died(by, gun if by is not None else "")
            if by is not None:
                self.say("%s killed you with %s" % (self.match.called(by), words.WITH[gun]))
        self.dying = dying

    def ways(self, loop):
        """What the Hollowed and the host want to know about you."""
        if not loop or not loop.under:
            return 0
        t, h = loop.trip, loop.hunt
        return (net.HURT * (t.health < 40.) | net.COAT * (loop.prey.shade < 1.) | net.PROOF * bool(bounty.proofs(t.pack.items)) | net.READY * (isinstance(h, flock.Shared) and not h.over)
                | net.SAFE * any(getattr(w, "riding", False) for w in loop.ways))

    def others(self, dt, pawn):
        p, there = pawn.get_actor_location(), self.match.others()
        here = p.x / 100., p.y / 100., p.z / 100.
        for who in self.match.roster:                                  # who has what the match is about
            s = self.match.end.states.get(who)
            has = bool(s and s.flags & net.PROOF)
            if has and who not in self.proof:
                self.say("%s has the %s" % (self.match.called(who), bounty.ALL[self.match.delve.boss][0]), 8.)
            (self.proof.add if has else self.proof.discard)(who)
        for who in [w for w in self.all if w not in there]:
            self.drop(who)
        for who, s in there.items():
            m = self.all.get(who)
            if bool(s.flags & net.DOWN) != self.under:
                self.fell.pop(who, None)
                if m:
                    self.drop(who)
                continue
            if s.flags & net.DEAD:
                self.fall(who, s)
                continue
            if who in self.fell:
                if self.clock - self.fell[who] < 2.:                   # (word of it can come before the last of where they were)
                    continue
                del self.fell[who]
            if m and m.look != s.look % LOOKS and not self.under:      # somebody else goes in their place
                self.drop(who)
                m = None
            if not m:
                slot = self.slot(s.look % LOOKS)
                if not slot:
                    continue
                m = self.all[who] = Mate(self, who, slot)
            m.off, m.at = math.dist(here, s.at), s.at
            m.lit = bool(s.flags & net.LIT)
            if m.off > SEEN:
                m.hide()
                m.wait = 0.
                continue
            m.wait += dt
            every = 1 if m.off < NEAR else 2 if m.off < MID else 4
            if (self.frame + who) % every == 0:
                step = m.put(s, m.wait, m.off < 30.)
                m.wait = 0.
                if step and m.off < STEPS:
                    self.step(s)

    def step(self, s):
        h = self.held
        if not h:
            return
        kinds = h.sounds.get(h.footstep(h.standing_on(s.at), self.rng.randrange(4))) or [None]
        sound, speed = self.rng.choice(kinds), math.hypot(*s.v[:2])
        if sound:
            S.play_sound_at_location(self.world, sound, V(s.at[0] * 100., s.at[1] * 100., s.at[2] * 100. + 10.), R(), (.15 if s.flags & net.CROUCH else .9 if speed > 4.2 else .5) * settings.now.loud, self.rng.uniform(.92, 1.08), 0., self.near)

    def drop(self, who):
        m = self.all.pop(who, None)
        if m:
            m.hide()

    def aimed_at(self):
        """Puts the others among what your bullets can meet, after whatever loop.py has there."""
        h = self.held
        if not h:
            return
        if h.targets is not self.mine:
            self.base = h.targets
        if not self.all and h.targets is not self.mine:
            return
        self.mine = [*self.base, *self.all.values()]
        h.targets = self.mine

    def lights(self, dt):
        lit = sorted((m for m in self.all.values() if m.lit and m.off < SEEN / 2.), key=lambda m: m.off)[:LAMPS]
        for i in range(LAMPS):
            a = self.parts.get("Lamp%d" % i)
            if a and i < len(lit):
                m = lit[i]
                s, c = math.sin(math.radians(m.doll.legs.yaw)), math.cos(math.radians(m.doll.legs.yaw))
                x, y, z = AT_HIP
                e = m.doll.s.eye if m.doll.s else 162.
                a.set_actor_location(V(m.at[0] * 100. + c * x - s * y, m.at[1] * 100. + s * x + c * y, m.at[2] * 100. + max(25., e + z)), False, True)
            if a:
                self.show(a, i < len(lit))
        friends = [m for m in self.all.values() if self.match and self.match.friend(m.who) and m.doll.bones and m.off < SEEN]
        for i in range(MARKS):
            a = self.parts.get("Mark%d" % i)
            if a and i < len(friends):
                x, y, z = friends[i].doll.crown
                a.set_actor_location(V(x * 100., y * 100., z * 100. + 34.), False, True)
            if a:
                self.show(a, i < len(friends))
        for i, left in enumerate(self.flash):
            if left > 0.:
                self.flash[i] = left - dt
                if left <= dt:
                    self.show(self.parts["Flash%d" % i], False)

    # ---- what has happened
    def happened(self, w):
        what, m = w["is"], self.match
        if what in ("came", "left"):
            self.say("%s %s" % (w["name"], "joined the %s team" % versus.NAMES[w["team"] % versus.TEAMS] if what == "came" else "has left"))
        elif what == "over":
            self.say("You are on your own again: " + w["why"][:1].lower() + w["why"][1:], 10.)
        elif what == "fell" and m:
            big = next((b for b in BO.ALL if b.body == w["i"]), None)
            if big:
                self.say("%s killed %s%s" % ("You" if w["by"] == m.me else m.called(w["by"]), big.name[:1].lower() + big.name[1:], "" if w["by"] == m.me else ", of the %s team" % versus.NAMES[m.roster[w["by"]][0]] if w["by"] in m.roster else ""), 8.)
        elif what == "boss" and m:
            name = next(b for b in BO.ALL if b.kind == w["boss"]).name
            self.say("There is a new bounty: %s, %s" % (name[:1].lower() + name[1:], bounty.ALL[w["boss"]][2]), 10.)
        elif what == "paid" and m:
            self.say("%s got out with the %s. The bounty is %s" % ("You" if w["who"] == m.me else m.called(w["who"]), bounty.ALL[m.delve.boss][0], "yours" if w["who"] == m.me else "theirs"), 10.)
        elif what == "shot":
            self.fired(w)
        elif what == "hurt":
            self.hurt(w)
        elif what == "mark":
            q = self.all.get(w["to"])
            if q:
                q.way = w["way"]
                self.sound("delver_hit", q.at)
        elif what == "died" and m and w["who"] != m.me:
            q = self.all.get(w["who"])
            if w["by"] == m.me:
                if self.held:
                    self.held.struck(True)
                self.say("You killed %s" % m.called(w["who"]))
            elif m.friend(w["who"]):
                self.say("%s, of your team, is dead" % m.called(w["who"]))
            if q and q.doll.s:
                self.sound("delver_dies", q.at)
                self.fall(w["who"], q.doll.s)
            self.fell[w["who"]] = self.clock

    def fired(self, w):
        gun, m = versus.GUNS[w["gun"]], self.all.get(w["by"])
        s = self.match.end.states.get(w["by"]) if self.match else None
        if not s or bool(s.flags & net.DOWN) != self.under:
            return
        self.sound("shot_heard", gun, tuple(w["at"]))
        if self.loop and self.loop.hunt and not isinstance(self.loop.hunt, flock.Shared):   # yours come to see what it was, too
            import loop
            self.loop.hunt.noise(tuple(w["at"]), loop.LOUD.get(gun, 75.))
        if not m or m.off > SEEN:
            return
        m.doll.fired()
        end = m.doll.muzzle()
        if not end or G.GUNS[gun].get("quiet"):
            return
        at, way = end
        if self.held:
            self.held.puff_at(tuple(p + .2 * q for p, q in zip(at, way)), way, SMOKE)
        i = min(range(FLASHES), key=lambda i: self.flash[i])
        a = self.parts.get("Flash%d" % i)
        if a:
            self.flash[i] = BLINK
            a.set_actor_location(V(*[100. * p + 25. * q for p, q in zip(at, way)]), False, True)
            self.show(a, True)

    def hurt(self, w):
        """Somebody's bullet went into you, and the host has worked out what it did."""
        lp, h = self.loop, self.held
        if not lp or not self.under or lp.dying > 0. or lp.trip.result or lp.trip.health <= 0.:
            return
        if any(getattr(q, "riding", False) for q in lp.ways):
            return
        lp.trip.health = max(0., lp.trip.health - w["harm"])
        lp.hurt, lp.binding = 1., 0.
        lp.blow = limp.shot(w["way"], G.share(G.GUNS[w["gun"]]) if w["gun"] in G.GUNS else .8, w["head"])
        if h:
            h.push -= 5.
        self.last = w["by"], w["gun"], self.clock

    def fall(self, who, s):
        """Their body goes limp where they stood. Once for each death."""
        m = self.all.get(who)
        new = who not in self.fell
        self.fell.setdefault(who, self.clock)
        if not m:
            return
        look, way, at, seen = m.look, m.way, s.at, m.off < SEEN and m.doll.s
        m.dead = True
        self.drop(who)
        names = ["Dead%d_%d" % (look, i) for i in range(FALLEN)]
        names = [n for n in names if n in self.parts]
        if not new or not seen or not names:
            return
        used = {q[0]: i for i, q in enumerate(self.limp)}
        n = min(names, key=lambda n: used.get(n, -1))                  # one that is free, or the one that has lain there longest
        for q in [q for q in self.limp if q[0] == n]:
            self.limp.remove(q)
            if q[1] and not q[1].failed:
                q[1].stop()
        a = self.parts[n]
        a.set_actor_location_and_rotation(V(at[0] * 100., at[1] * 100., at[2] * 100. + 4.), R(roll=0., pitch=0., yaw=s.yaw - 90.), False, True)
        self.show(a, True)
        back = -math.cos(math.radians(s.yaw)), -math.sin(math.radians(s.yaw)), 0.
        self.limp.append([n, None, 0., at, s.v, limp.shot(way, .5, False) if way else limp.blow(back, **limp.SLUMP)])

    def lie(self, dt):
        for q in self.limp:
            n, body, t, at, v, hit = q
            q[2] = t + dt
            try:
                if body is None and q[2] > LIMP:
                    q[1] = limp.Limp(self.parts[n], at, v, hit)
                elif body and not body.failed:
                    body.tick(dt)
                    if body.failed:                                    # there is no physics in it. Better nobody than somebody standing there
                        self.show(self.parts[n], False)
            except Exception as why:
                unreal.log_error("Another player's body could not go limp: %s" % why)
                self.show(self.parts[n], False)
                q[1] = q[1] or NoBody

    def clear(self):
        """Nobody else is here any more."""
        for who in list(self.all):
            self.drop(who)
        self.fell = {}

    def close(self):
        for a in self.parts.values():
            self.show(a, False)
        if self.held and self.held.targets is self.mine:
            self.held.targets = self.base
        self.all, self.limp = {}, []


class NoBody:
    """In place of a limp body that couldn't be had."""
    failed = True
