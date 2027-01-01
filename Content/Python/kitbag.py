"""The knife and what you swing instead, the spear you throw, bear traps, dynamite, medkit, tonic, keys and journal while you play in the editor. The rules are in belt.py; build_lantern_row.py puts the
pieces in each level, hidden and tagged Bag. If any of it fails, loop.py carries on without it."""
import math

import unreal

import belt as B
import factions
import finds
import haul
import hollowed
import impacts
import limp
import panes
import water
import words as said

S, V, R, ML = unreal.GameplayStatics, unreal.Vector, unreal.Rotator, unreal.MathLibrary
GHOSTS = 2                                                             # of what somebody else has thrown, how many of each you can see in the air
SMOKE, THROWN, LASTS = 6, 3, 2.6                                       # puffs in a blast, how many sticks can be in the air, seconds the smoke hangs
SPEARS, TIP = 2, 1.32                                                  # how many you have thrown can be about at once; m from where you grip one to its point (Art/weapons_found.py)


class Bag:
    def __init__(self, loop):
        self.loop, self.held, self.trip = loop, loop.held, loop.trip
        self.parts = {str(a.get_editor_property("tags")[1]): a for a in S.get_all_actors_with_tag(loop.world, "Bag")}
        self.blade = B.KNIFE
        self.shown, self.doing, self.t, self.wait, self.did, self.sticks, self.boom, self.ink = {}, None, 0., 0., False, [], None, {}
        self.spears, self.next, self.snares, self.were, self.told = [], 0, [], {}, False   # spears: [which, belt.Flung]; snares: [which, belt.Snare]; were: where each of the Hollowed was last frame; told: whether you know the spear can be thrown
        self.ghosts, self.theirs = [], {}                              # ghosts: [model, what flies] that another player threw, which does nothing here; theirs: {name: [belt.Snare, which model]}, the others' traps
        cam, snap, keep = self.held.cam, unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.KEEP_WORLD
        for n, a in self.parts.items():
            a.set_actor_enable_collision(False)
            a.set_actor_hidden_in_game(True)
            if n == "Hand":
                a.attach_to_actor(cam, "None", snap, snap, keep, False)
            elif n == "Left":
                a.attach_to_actor(cam, "None", snap, snap, keep, False)
            elif n == "Sheath" and "Left" in self.parts:
                a.attach_to_actor(self.parts["Left"], "None", snap, snap, keep, False)
                self.put(n, B.SHEATH, 1. / self.held.sizes)
            elif n in B.GRIP:
                a.attach_to_actor(self.parts["Hand"], "None", snap, snap, keep, False)
                self.put(n, B.GRIP[n], 1. / self.held.sizes)
            elif n.startswith("Puff"):
                m = a.static_mesh_component
                self.ink[n] = m.create_dynamic_material_instance(0, m.get_material(0), "None")

    def show(self, name, on):
        if self.shown.get(name, False) != on and name in self.parts:
            self.shown[name] = on
            self.parts[name].set_actor_hidden_in_game(not on)

    def put(self, name, q, k=1.):
        a = self.parts[name]
        a.set_actor_relative_location(V(*[float(v) * k for v in q[:3]]), False, True)
        a.set_actor_relative_rotation(R(roll=float(q[5]), pitch=float(q[3]), yaw=float(q[4])), False, True)

    # ---- every frame
    def tick(self, dt, down, yaw):
        l = self.loop
        hit = lambda n, k: l.pressed(n, down(k))
        knife, sticks, tonic = hit("knife", "V"), hit("stick", "Throw"), hit("tonic", "Drink")
        snare, hurl = hit("snare", "Trap"), hit("hurl", "G")
        if len(self.held.order) > 2:                                   # more than two guns on the number keys (only when testing)
            sticks = tonic = snare = False
        self.wait = max(0., self.wait - dt)
        free = not self.doing and not l.swimming and not l.open and l.page is None and not l.binding and self.wait <= 0.
        if free and l.under and self.trip.belt[B.SPEAR] and not self.told and l.open_to_say():
            self.told = True
            l.say(said.HURL, 5.)
        if knife and free:
            b = B.blade(self.trip.belt if l.under else self.trip.kept["belt"])
            if b.name not in self.parts:                               # its model isn't in the level yet
                b = B.KNIFE
            tires = 0. if "knife" in self.trip.perks else b.wind
            if l.wind.left < tires:
                l.say("You are too tired")
            else:
                l.wind.left -= tires
                l.wind.idle = 0. if tires else l.wind.idle
                self.blade = b
                self.begin(b.name)
        elif sticks and free:
            if not l.under:
                l.say("Not up here")
            elif not self.trip.belt[B.DYNAMITE]:
                l.say("You have no dynamite")
            elif len(self.sticks) < THROWN:
                self.trip.belt[B.DYNAMITE] -= 1
                self.trip.tally.fired += 1                             # (no quieter than a gun)
                self.begin("Dynamite")
                l.play("Fuse", .6)
        elif hurl and free:
            tires = 0. if "knife" in self.trip.perks else B.THROW_WIND
            if not l.under:
                l.say("Not up here")
            elif not self.trip.belt[B.SPEAR] or "Spear" not in self.parts:
                l.say(said.NO_SPEAR)
            elif l.wind.left < tires:
                l.say("You are too tired")
            else:
                l.wind.left -= tires
                l.wind.idle = 0. if tires else l.wind.idle
                self.begin("Hurl")
        elif snare and free:
            if not l.under:
                l.say("Not up here")
            elif not self.trip.belt[B.TRAP]:
                l.say(said.NO_TRAP)
            elif len(self.snares) >= B.OUT:
                l.say(said.MANY_OUT)
            elif not self.spot(yaw):
                l.say(said.NO_FLAT)
            else:
                self.begin("Trap")
                l.play("Trap_Set", .7)
                if l.hunt:
                    l.hunt.noise(l.feet(), B.SET_LOUD)
        elif tonic and free:
            if not l.under:
                l.say("Save it for the Delve")
            elif not self.trip.belt[B.TONIC]:
                l.say("You have no tonic")
            else:
                self.trip.belt[B.TONIC] -= 1
                l.wind.brace(B.TONIC_TIME)
                l.play("Drink", .8)
                l.say("You won't tire for half a minute", 3.)
        if self.doing:
            self.hand(dt, yaw)
        self.held.full = bool(self.doing)
        if not self.doing:
            self.held.tool = {}
        self.fly(dt)
        self.soar(dt)
        self.haunt(dt)
        self.watch()
        self.smoke(dt)

    def begin(self, what):
        self.doing, self.t, self.did = what, 0., False
        self.show("Hand", True)
        self.show(B.MODEL.get(what, what), True)
        self.show("Left", what in B.HAFT or what in B.LEFTS)
        self.show("Sheath", what == "Cane")
        if what == "Cane":
            self.loop.play("Draw", .4)
        elif what == self.blade.name:
            self.loop.play(self.blade.sound, .6, self.blade.pitch)

    def hand(self, dt, yaw):
        l, name = self.loop, self.doing
        self.t += dt
        self.put("Hand", B.moved(name, self.t))
        self.held.tool = {"Hand_Pistol": B.moved(name, self.t)}
        if "tips" in B.MOVES[name]:
            self.put(B.MODEL.get(name, name), B.gripped(name, self.t), 1. / self.held.sizes)
        if (name in B.HAFT or name in B.LEFTS) and "Left" in self.parts:
            self.held.tool["Hand_L"] = B.other(name, self.t)
            self.put("Left", self.held.tool["Hand_L"])
        if not self.did and self.t >= B.MOVES[name]["hits"]:
            self.did = True
            if name == self.blade.name:
                if l.hunt:
                    rival = B.stab([m for m in self.held.targets if getattr(m, "open", False)], l.feet(), math.radians(yaw), self.blade)
                    got = B.stab(l.hunt.all, l.feet(), math.radians(yaw), self.blade, factions.KNIFE if "knife" in self.trip.perks else 1.)
                    l.hunt.noise(l.feet(), self.blade.loud if got or rival else min(3., self.blade.loud))
                    if rival and (not got or math.dist(rival[0].at, l.feet()) < math.dist(got[0].at, l.feet())):
                        me, (x, y, z) = l.feet(), rival[0].at          # another player, and the host works out what it did
                        far = max(.01, math.hypot(x - me[0], y - me[1]))
                        way = ((x - me[0]) / far, (y - me[1]) / far, 0.)
                        self.held.impacts.wound((x - way[0] * .2, y - way[1] * .2, z + 1.2), (-way[0], -way[1], 0.), way)
                        rival[0].stabbed(name, way)
                        l.play("Hit_Soft", .9, .5 + .5 * self.blade.pitch)
                    elif got:
                        got[0].blow = limp.blow([p - q for p, q in zip(got[0].at, l.feet())], **limp.STAB)
                        dead = l.hunt.hurt(*got)
                        self.held.struck(dead)
                        (x, y, z), me = got[0].at, l.feet()
                        far = max(.01, math.hypot(x - me[0], y - me[1]))
                        way = ((x - me[0]) / far, (y - me[1]) / far, 0.)
                        self.held.impacts.wound((x - way[0] * .2, y - way[1] * .2, z + 1.2), (-way[0], -way[1], 0.), way)
                        if dead:
                            l.did(lambda t: setattr(t, "stabbed", t.stabbed + 1))
                            l.felled(got[0])
                        elif self.blade.daze:
                            l.hunt.reel(got[0], self.blade.daze)
                        l.play("Hit_Soft", .9, .5 + .5 * self.blade.pitch)
            elif name == "Parasite":                                   # (parasite_play.py has it from here)
                self.show(name, False)
                l.bug.let_go()
            else:
                self.show(B.MODEL.get(name, name), False)
                self.hurl() if name == "Hurl" else self.lay(yaw) if name == "Trap" else self.throw()
        if self.t >= B.MOVES[name]["time"]:
            self.show("Hand", False)
            self.show(B.MODEL.get(name, name), False)
            self.show("Left", False)
            self.show("Sheath", False)
            self.doing, self.wait = None, self.blade.again if name == self.blade.name else .25

    def throw(self):
        at, f, s, u = self.held.camera()
        at = at + f * 45. + s * 12.
        used = {i for i, _ in self.sticks}
        i = next(i for i in range(THROWN) if i not in used)
        self.sticks.append((i, B.Stick((at.x / 100., at.y / 100., at.z / 100.), (f.x, f.y, f.z))))
        self.show("Stick%d" % i, True)
        if self.loop.things:
            self.loop.things.fling("Stick", *self.sticks[-1][1].way_out)

    # ---- the spear
    def hurl(self):
        """It goes where the dot is, a little high, because it drops."""
        l, t = self.loop, self.trip
        at, f, s, u = self.held.camera()
        d = f - u * math.tan(math.radians(self.held.droop()))
        k = d.length()
        t.belt[B.SPEAR] = 0
        i, self.next = self.next, (self.next + 1) % SPEARS
        self.spears = [q for q in self.spears if q[0] != i]
        for f_ in [f_ for f_ in l.finds.all if f_.actor is self.parts.get("Thrown%d" % i)]:   # the one you threw two throws ago, if you never went back for it
            l.finds.gone(f_)
        q = B.Flung((at.x / 100., at.y / 100., at.z / 100.), (d.x / k, d.y / k, d.z / k))
        self.spears.append([i, q])
        if l.things:
            l.things.fling("Spear", q.at, (d.x / k, d.y / k, d.z / k))
        self.stand(i, q.at, q.way)
        self.seen(i, True)
        l.play("Hurl", .7)
        if l.hunt:
            l.hunt.noise(l.feet(), 3.)

    def seen(self, i, on):
        if "Thrown%d" % i in self.parts:
            self.parts["Thrown%d" % i].set_actor_hidden_in_game(not on)

    def stand(self, i, point, way):
        """Puts one with its point there, pointing that way."""
        if "Thrown%d" % i in self.parts:
            self.parts["Thrown%d" % i].set_actor_location_and_rotation(V(*[(p - w * TIP) * 100. for p, w in zip(point, way)]), ML.make_rot_from_x(V(*way)), False, True)

    def soar(self, dt):
        l, left = self.loop, []
        for i, q in self.spears:
            way = q.way
            got = q.tick(dt, (lambda a, b: self.held.meets(a, b, False)) if q.spent else self.held.trace)
            if got is None:
                self.stand(i, q.at, way if q.spent else q.way)         # (once it only drops, it doesn't turn over)
                left.append([i, q])
                continue
            if got == "lost" or got[1][2] == "MI_Water" or got[1][3] is None:   # the river, or the unseen edge of the map
                self.seen(i, False)
                if got != "lost" and got[1][2] == "MI_Water":
                    self.held.splash_at(got[0], got[1][1], 2.)
                    l.play_at("Hit_Water", got[0], 1.)
                    l.say(said.DROWNED)
                continue
            at, (_, face, name, thing) = got
            if thing in self.held.targets:
                self.spear(q, at, way, face, thing)
                q.slip(face)
            elif name[3:] in panes.GLASS and self.held.panes.smash(thing, at, face, way):   # through the window
                if self.held.broke:
                    self.held.broke(at)
                l.play_at("Hit_Glass", at, .9)
                q.at, q.v = tuple(p + w * .05 for p, w in zip(at, way)), tuple(c * .7 for c in q.v)
            elif face[2] < .6 and (q.spent or impacts.moves(unreal, thing) or l.line_to(tuple(p + f * .2 for p, f in zip(at, face)), (at[0] + face[0] * .2, at[1] + face[1] * .2, at[2] - B.STICKS)) is None):
                if not q.spent:                                        # too high to reach, or on something that moves: it doesn't hold
                    l.play_at("Hit_Metal", at, .5, 1.2)
                q.slip(face)
            else:
                self.settle(i, q, at, way, face, name, thing)
                continue
            left.append([i, q])
        self.spears = left

    def spear(self, q, at, way, face, h):
        """It has gone into one of them."""
        l = self.loop
        if hasattr(h, "stabbed"):                                      # another player
            self.held.impacts.wound(at, face, way)
            h.stabbed("Hurl", way, at)
            l.play_at("Hit_Soft", at, 1., .8)
            return
        much = B.speared(h.boss, hollowed.part(h.shape, at[2] - h.at[2]))
        h.blow = limp.shot(way, 1., much > 999.)
        self.held.impacts.wound(at, face, way)
        dead = l.hunt.hurt(h, much)
        self.held.struck(dead)
        l.play_at("Hit_Soft", at, 1., .8)
        l.hunt.noise(at, 6.)
        if dead:
            l.did(lambda t: setattr(t, "stabbed", t.stabbed + 1))
            l.felled(h)

    def settle(self, i, q, at, way, face, name, thing):
        """Stuck in something, or lying where it fell. From here it is one more thing to find (finds.py)."""
        l, yaw = self.loop, math.degrees(math.atan2(way[1], way[0]))
        if q.spent:                                                    # flat on the ground
            a = math.radians(yaw)
            way, at = (math.cos(a), math.sin(a), 0.), (at[0], at[1], at[2] + .04)
            l.play_at("Search_1", at, .6, 1.2)
        else:
            at = tuple(p + w * .10 for p, w in zip(at, way))
            kind = impacts.look(name)
            self.held.impacts.hit("hit", tuple(p - w * .10 for p, w in zip(at, way)), face, name, thing, way)
            l.play_at("Hit_Wood" if kind == "Wood" else "Hit_Metal" if kind == "Metal" else "Hit_Stone", at, .9)
        self.stand(i, at, way)
        if l.hunt:
            l.hunt.noise(at, 14.)
        f = finds.Find("Spear", tuple(p - w * .6 for p, w in zip(at, way)), yaw)
        below = l.line_to(f.at, (f.at[0], f.at[1], f.at[2] - 3.))
        f.under = (f.at[0], f.at[1], below[5].z / 100.) if below else f.at
        f.actor, f.mine = self.parts.get("Thrown%d" % i), True
        if f.actor:
            l.finds.all.append(f)
            if l.things:
                l.things.laid(f)

    def fetch(self):
        """Walk up to one you threw to have it back, unless you have picked up something else to swing."""
        l, t = self.loop, self.trip
        if self.doing or l.swimming or not B.room_for(t.belt, B.SPEAR):
            return
        me = l.feet()
        f = next((f for f in l.finds.all if getattr(f, "mine", False) and math.hypot(f.at[0] - me[0], f.at[1] - me[1]) < 1.1 and -.6 < f.at[2] - me[2] < finds.HIGHER), None)
        if f:
            l.finds.get(f)

    # ---- bear traps
    def spot(self, yaw):
        """Where one would go if you put it down now, or None."""
        l, (x, y, z), a = self.loop, self.loop.feet(), math.radians(yaw)
        to = x + math.cos(a) * B.SET_AT, y + math.sin(a) * B.SET_AT, z
        if not l.sees((x, y, z + .6), (*to[:2], z + .6)) or water.struck(self.held.level, (*to[:2], z + .6), (*to[:2], z - .6)) is not None or any(math.dist(q.at, to) < .8 for _, q in self.snares):
            return None
        return B.level_for(l.floor, to)

    def lay(self, yaw):
        at = self.spot(yaw)
        if not at:                                                     # you turned round, or walked on
            self.loop.say(said.NO_FLAT)
            return
        used = {i for i, _ in self.snares}
        i = next(i for i in range(B.OUT) if i not in used)
        self.trip.belt[B.TRAP] -= 1
        q = B.Snare(at, yaw)
        self.snares.append((i, q))
        self.loop.play_at("Clunk", at, .5)
        self.jaws(i, q)
        if self.loop.things:
            self.loop.things.trap(q)

    def jaws(self, i, q, gone=False):
        for n, on in (("Open%d" % i, not q.shut), ("Shut%d" % i, q.shut)):
            if n in self.parts:
                self.loop.stand_at(self.parts[n], q.at, q.yaw)
            self.show(n, on and not gone)

    def watch(self):
        """Has anything put its foot in one? They don't look where they are going."""
        l = self.loop
        self.fetch()
        if not l.hunt:
            return
        m = l.match
        left = [(i, q) for q, i in self.theirs.values() if l.herd and not m.down(q.whose)]   # whoever put it there is gone, and it still bites
        for i, q in self.snares + left:
            if q.who:
                if q.who.caught > 0. and q.who.alive:                  # by the leg, so that is where it stands
                    x, y, z = q.who.at
                    q.who.at = x + (q.at[0] - x) * .25, y + (q.at[1] - y) * .25, z
                else:
                    q.who = None
            if q.shut:
                continue
            h = next((h for h in l.hunt.all if h.alive and h.caught <= 0. and q.treads(self.were.get(h.i, h.at), h.at)), None)
            if not h or h.act in ("under", "rise", "dive", "leap"):
                continue
            self.snap(i, q)
            held = l.hunt.catch_leg(h, B.HOLDS)
            q.who = h if held and not h.boss else None
            h.blow = limp.blow((math.cos(h.yaw), math.sin(h.yaw), 0.), **limp.SLUMP)
            dead = l.hunt.hurt(h, B.BITE_BIG if h.boss else B.BITE)
            self.held.impacts.wound((h.at[0], h.at[1], q.at[2] + .25), (0., 0., 1.), (0., 0., -1.))
            l.hunt.noise(q.at, B.SNAP)
            if math.dist(q.at, l.feet()) < 40.:
                self.held.struck(dead)
            if dead:
                l.felled(h)
        self.were = {h.i: h.at for h in l.hunt.all}
        me, was, self.stood = l.feet(), self.stood or l.feet(), l.feet()
        for q, i in self.theirs.values():                              # and you, if it isn't one of your own team's
            if not m.friend(q.whose) and l.trip.health > 0. and not l.swimming and math.dist(was, me) < 2. and q.treads(was, me):
                self.snap(i, q)
                l.trip.health = max(0., l.trip.health - B.PLAYER["Trap"])
                l.hurt, l.binding, l.stuck, l.blame = 1., 0., (q.at[:2], B.STUCK), (q.whose, "Trap")
                l.blow = limp.blow((0., 0., 1.), **limp.SLUMP)
                l.hunt.noise(q.at, B.SNAP)

    stood = None                                                       # where your feet were last frame

    def snap(self, i, q):
        q.shut = True
        self.jaws(i, q)
        self.loop.play_at("Trap_Snap", q.at, 1.3)
        if self.loop.things:
            self.loop.things.trap(q)

    # ---- what the other players do (things.py)
    def theirs_now(self, k, v, live):
        """A trap of theirs is there now, or has shut, or is gone. Or one of yours has shut on somebody."""
        mine = next(((i, q) for i, q in self.snares if getattr(q, "key", None) == k), None)
        if mine:
            i, q = mine
        elif k in self.theirs:
            q, i = self.theirs[k]
        elif v is None:
            return
        else:
            i = next((i for i in range(B.OUT, B.LAID) if i not in {i for _, i in self.theirs.values()}), None)
            if i is None:
                return                                                 # more of them than there are models: better none than one you can't see
            q = B.Snare(tuple(v[0]), v[1])
            q.key, q.whose = k, v[3]
            self.theirs[k] = [q, i]
        if v is None:
            self.jaws(i, q, True)
            self.theirs.pop(k, None)
            return
        if v[2] and not q.shut:
            q.shut = True
            if live:
                self.loop.play_at("Trap_Snap", q.at, 1.3)
                if mine:
                    self.held.struck(False)
        self.jaws(i, q)

    def ghost(self, what, at, way):
        """Something has left another player's hand."""
        first, most = (THROWN, GHOSTS) if what == "Stick" else (SPEARS, GHOSTS)
        name = "Stick%d" if what == "Stick" else "Thrown%d"
        n = next((name % i for i in range(first, first + most) if all(g[0] != name % i for g in self.ghosts)), None)
        if n in self.parts:
            self.ghosts.append([n, (B.Stick if what == "Stick" else B.Flung)(tuple(at), tuple(way))])
            self.show(n, True)

    def haunt(self, dt):
        l, left = self.loop, []
        def hit(a, b):
            h = l.line_to(a, b)
            return h and ((h[5].x / 100., h[5].y / 100., h[5].z / 100.), (h[7].x, h[7].y, h[7].z))
        for n, q in self.ghosts:
            if n.startswith("Stick"):
                said = q.tick(dt, hit, lambda a, b: water.struck(self.held.level, a, b) is not None)
                if said == "knock":
                    l.play_at("Search_1", q.at, .7, 1.3)
                elif said == "out":
                    self.held.splash_at(q.at, (0., 0., 1.))
                over = said in ("bang", "out")                         # (the one who threw it says when it goes off, and where)
                self.parts[n].set_actor_location_and_rotation(V(*[c * 100. for c in q.at]), R(roll=0., pitch=float(q.turn % 360.), yaw=40.), False, True)
            else:
                over = q.tick(dt, self.held.trace) is not None         # (if it sticks somewhere it is one more thing to find, and they say so)
                self.parts[n].set_actor_location_and_rotation(V(*[(p - w * TIP) * 100. for p, w in zip(q.at, q.way)]), ML.make_rot_from_x(V(*q.way)), False, True)
            if over:
                self.show(n, False)
            else:
                left.append([n, q])
        self.ghosts = left

    def lift(self, tap):
        """Taking one up again, set off or not, when you are looking at it and nothing is in it. Returns True if there is one in front of you."""
        l, t = self.loop, self.trip
        if not self.snares or self.doing or l.swimming or l.open or l.haul or l.page is not None:
            return False
        me, (eye, f, _, _) = l.feet(), self.held.camera()
        def seen(q):
            d = (q.at[0] - eye.x / 100., q.at[1] - eye.y / 100., q.at[2] - eye.z / 100.)
            return math.dist(q.at, me) < 1.7 and sum(a * b for a, b in zip(d, (f.x, f.y, f.z))) > .80 * math.hypot(*d)
        i, q = next(((i, q) for i, q in self.snares if not q.who and seen(q)), (None, None))
        if not q:
            return False
        l.spot = None
        if not tap:
            if l.open_to_say():
                l.say(said.LIFT, .05)
            return True
        thing = B.FIRST + B.TRAP
        where = haul.place(t, thing)
        if not where:
            l.say(said.FULL_PACK, 4.)
            return True
        if where == haul.PACK:
            t.pack.add(thing)
        else:
            t.belt[B.TRAP] += 1
        l.held.touch(q.at)
        self.jaws(i, q, True)
        self.snares.remove((i, q))
        if l.things:
            l.things.taken_up(q)
        l.play("Trap_Set", .4, 1.15)
        l.hunt and l.hunt.noise(me, 5.)
        return True

    # ---- dynamite
    def fly(self, dt):
        l, left = self.loop, []
        def hit(a, b):
            h = l.line_to(a, b)
            return h and ((h[5].x / 100., h[5].y / 100., h[5].z / 100.), (h[7].x, h[7].y, h[7].z))
        for i, q in self.sticks:
            n, was = "Stick%d" % i, q.at
            said = q.tick(dt, hit, lambda a, b: water.struck(self.held.level, a, b) is not None)
            if said in ("bang", "out"):
                self.show(n, False)
                if said == "bang":
                    self.bang(q.at)
                else:
                    self.held.splash_at(was, (0., 0., 1.))
                    l.play_at("Hit_Water", was, 1.)
                    l.say("The river put it out")
                continue
            left.append((i, q))
            if said == "knock":
                l.play_at("Search_1", q.at, .7, 1.3)
                if l.hunt:
                    l.hunt.noise(q.at, 12.)
            if n in self.parts:
                self.parts[n].set_actor_location_and_rotation(V(*[c * 100. for c in q.at]), R(roll=0., pitch=float(q.turn % 360.), yaw=float(40 * i)), False, True)
        self.sticks = left
        lit = [q for _, q in left] + [q for n, q in self.ghosts if n.startswith("Stick")]
        self.show("Spark", bool(lit))
        if lit and "Spark" in self.parts:                              # the fuse lights up what is round it
            x, y, z = lit[0].at
            self.parts["Spark"].set_actor_location(V(x * 100., y * 100., z * 100. + 14.), False, True)

    def bang(self, at, up=None, harm=B.HARM, reach=B.BLAST, loud=B.LOUD, what="Dynamite", by=None):
        """up: a place just clear of whatever it is lying on, or clinging to. by: the other player whose it was. Each game works out what it does to its own player, and whoever threw it what it does to the Hollowed."""
        l, up = self.loop, up or (at[0], at[1], at[2] + .35)
        if l.things and by is None:
            l.things.bang(at, up, what)
        me = l.feet()
        l.carried("Blast", at, 1.4, 1., "Blast_Far")
        middle = lambda p: (p[0], p[1], p[2] + 1.)
        if l.hunt and by is None:
            l.hunt.noise(at, loud)
            if any(B.blast(at, middle(m.at), l.sees(up, middle(m.at)), harm, reach) for m in self.held.targets if getattr(m, "open", False)):
                self.held.struck(False)
            for h in l.hunt.all:
                much = B.blast(at, middle(h.at), l.sees(up, middle(h.at)), harm, reach) if h.alive else 0.
                if much:
                    h.blow = limp.blow((h.at[0] - at[0], h.at[1] - at[1], 0.), **limp.BLAST)
                    dead = l.hunt.hurt(h, much)
                    self.held.struck(dead)
                    if dead:
                        l.felled(h)
        yours = B.YOURS * B.blast(at, middle(me), l.sees(up, middle(me)), harm, reach)
        if yours > 1. and (by is None or not l.match.friend(by)) and not any(getattr(w, "riding", False) for w in l.ways):
            l.blame = None if by is None else (by, what)
            l.trip.health = max(0., l.trip.health - yours)
            l.hurt, l.binding = 1., 0.
            l.blow = limp.blow((me[0] - at[0], me[1] - at[1], 0.), **limp.BLAST)
        self.held.push += max(0., 9. - math.dist(at, me) * .4)
        self.held.panes.quiet = "new"                                  # (the others break the same windows when they hear of the blast)
        self.held.panes.blast(up, 6. * reach / B.BLAST)
        self.held.panes.quiet = None
        self.held.impacts.scorch(at)
        self.boom = [at, 0.]
        for n in ["Puff%d" % i for i in range(SMOKE)] + ["Glare", "BlastLight"]:
            self.show(n, True)
        for n, high in (("Glare", 60.), ("BlastLight", 120.)):
            if n in self.parts:
                self.parts[n].set_actor_location(V(at[0] * 100., at[1] * 100., at[2] * 100. + high), False, True)

    def smoke(self, dt):
        if not self.boom:
            return
        self.boom[1] += dt
        (x, y, z), t = self.boom
        self.show("BlastLight", t < .12)
        self.show("Glare", t < .10)
        _, f, _, _ = self.held.camera()
        flat, size = ML.make_rot_from_x(f), self.held.sizes
        if t < .10 and "Glare" in self.parts:
            a = self.parts["Glare"]
            a.set_actor_location_and_rotation(V(x * 100., y * 100., z * 100. + 60.), flat, False, True)
            a.set_actor_scale3d(V(1., 4. * size, 4. * size))
        k = t / LASTS
        for i in range(SMOKE):
            n = "Puff%d" % i
            if k >= 1. or n not in self.ink:
                self.show(n, False)
                continue
            out, a = 1.9 * (1. - math.exp(-t * 5.)) * (.55 + .15 * (i % 3)), i * 2 * math.pi / SMOKE
            wide = (1.1 + 2.6 * (1. - math.exp(-t * 4.)) + .5 * k) * size
            self.parts[n].set_actor_location_and_rotation(V((x + out * math.cos(a)) * 100., (y + out * math.sin(a)) * 100., (z + .5 + .35 * (i % 2) + 1.4 * k) * 100.), flat, False, True)
            self.parts[n].set_actor_scale3d(V(1., wide, wide))
            self.ink[n].set_scalar_parameter_value("Strength", .75 * (1. - k) ** 1.5)
        if k >= 1.:
            self.boom = None
