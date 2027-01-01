"""Letting the parasite go, steering it and bursting it, while you play. The rules are in parasite.py; build_lantern_row.py puts its body, its own faint
light and the one in your hand in the level, hidden and tagged Bug. If any of it fails, loop.py carries on without it.
While you steer, your body stays where it stood, anything can still find it, and being hurt brings you back to it."""
import math

import unreal

import belt as B
import parasite as P
import trip as T

S, V, R, ML = unreal.GameplayStatics, unreal.Vector, unreal.Rotator, unreal.MathLibrary
SHOWN = {"Prompt", "PromptKey", "Bar", "BarBack", "Vitals", "Blood", "Hurt", "Struck"}   # all of the display there is while you steer
HELP, LEAVE = "Left mouse bursts it. Right mouse looks through its eyes", "Press its key again to come back to yourself"
LINGER = .8                                                            # how long you go on seeing where it burst, seconds
TAKE = 1.3                                                             # how near you have to be to pick it up again, m


class Handler:
    def __init__(self, loop):
        self.loop, self.held, self.trip = loop, loop.held, loop.trip
        self.parts = {str(a.get_editor_property("tags")[1]): a for a in S.get_all_actors_with_tag(loop.world, "Bug")}
        self.menu = {str(a.get_editor_property("tags")[1]): a for a in S.get_all_actors_with_tag(loop.world, "Menu")}
        self.cam = self.menu.get("Camera")
        self.ok = "Body" in self.parts and bool(self.cam)
        self.it, self.steering, self.own, self.doing, self.wait, self.foot, self.gone, self.well = None, False, 0., None, 0., 0., 0., 0.   # it: the one that is out; own: how far you are into its eyes; gone: how long its body still lies there
        self.linger, self.helped = 0., 0.
        self.stood = None                                              # what stands where you are while you are away: a body and a lamp
        self.moves = {}
        for n, a in self.parts.items():
            a.set_actor_enable_collision(False)
            a.set_actor_hidden_in_game(True)
        if self.ok:
            self.moves = {q.split("=")[0]: unreal.load_asset(q.split("=")[1]) for q in (str(t) for t in self.parts["Body"].get_editor_property("tags")) if "=/" in q}

    out = property(lambda self: self.it is not None and self.it.alive)

    def show(self, name, on):
        if name in self.parts:
            self.parts[name].set_actor_hidden_in_game(not on)

    def hit(self, a, b):
        """What it would touch: broken windows let it through, water bears it, and it can't hold on to the Hollowed or to the unseen edge of the map."""
        if math.dist(a, b) < 1e-6:
            return None
        h = self.held.trace(a, b)
        if not h:
            return None
        k = h[0] / math.dist(a, b)
        return tuple(p + (q - p) * k for p, q in zip(a, b)), h[1], h[3] is not None and h[2] != "MI_Flesh"

    # ---- every frame
    def tick(self, dt, down, mouse, yaw):
        """Before anything else looks at the keys. Returns True while you are steering, and then nothing else may have them."""
        l = self.loop
        if not self.ok:
            return False
        key, gone = l.pressed("parasite", down("Parasite")), self.gone
        self.wait = max(0., self.wait - dt)
        if gone > 0.:
            self.gone = gone - dt
            if self.gone <= 0. and not self.out:
                self.show("Body", False)
        able = l.dying <= 0. and not l.swimming and not l.haul and not l.open and l.page is None and not any(getattr(w, "riding", False) for w in l.ways)
        if self.steering and (not able or l.trip.health < self.well - .01):
            self.back()
            if able:
                l.say("Something has hold of you", 2.5)
        elif self.steering and key:
            if self.out:
                l.say("It waits where you left it", 3.)
            self.back()
        elif key and able and not l.binding:
            self.start(yaw)
        if self.steering:
            self.steer(dt, down, mouse)
        elif self.out:
            self.run(dt, 0., 0., False, False)
        self.well = l.trip.health
        return self.steering

    def start(self, yaw):
        """You pressed its key: back into the one that is out, or a new one leaves your hand."""
        l, bag = self.loop, self.loop.bag
        if self.out:
            self.take_hold()
        elif not l.under:
            l.say("Not up here")
        elif not self.trip.belt[B.PARASITE]:
            l.say("You have no parasite")
        elif bag and not bag.doing and self.wait <= 0. and l.hunt:
            self.trip.belt[B.PARASITE] -= 1
            bag.begin("Parasite")
            l.play("Hollow_Breath", .5, 1.7)

    def let_go(self):
        """kitbag.py: it has left your hand."""
        at, f, s, _ = self.held.camera()
        at = at + f * 45. + s * 8.
        me = self.loop.pawn.get_actor_location()
        a, b = (me.x / 100., me.y / 100., at.z / 100.), (at.x / 100., at.y / 100., at.z / 100.)
        h = self.loop.line_to(a, b)                                    # never through the wall you are standing against
        if h:
            k = max(0., h[3] / 100. - .08) / max(.01, math.dist(a, b))
            b = tuple(p + (q - p) * k for p, q in zip(a, b))
        self.it, self.gone, self.foot, self.playing = P.Crawler(b, (f.x, f.y, 0.), (f.x * P.TOSS, f.y * P.TOSS, f.z * P.TOSS + 1.)), 0., 0., None
        self.show("Body", True)
        self.show("Light", True)
        if self.loop.bag:
            self.loop.bag.show("Hand", False)
        self.take_hold()

    def take_hold(self):
        """You see what it sees. Your own body is left standing where you were."""
        l = self.loop
        self.steering, self.own, self.well = True, 0., l.trip.health
        self.held.stow()
        self.held.only = SHOWN
        who = self.held.who or 0
        self.stood = [a for a in (self.menu.get("Man%d" % who), self.menu.get("Key%d" % who) if self.held.lit else None) if a]
        at, look = l.feet(), self.loop.pc.get_control_rotation().yaw
        for a, up in zip(self.stood, (0., 170.)):
            f = 0. if not up else 45.
            a.set_actor_location_and_rotation(V(at[0] * 100. + f * math.cos(math.radians(look)), at[1] * 100. + f * math.sin(math.radians(look)), at[2] * 100. + up), R(roll=0., pitch=0., yaw=look - 90.), False, True)
            a.set_actor_hidden_in_game(False)
        c = self.cam.camera_component
        self.saw = c.get_editor_property("field_of_view")
        c.set_editor_property("field_of_view", self.held.fov)          # the same as your own, so the display still fits the screen
        self.film()
        l.pc.set_view_target_with_blend(self.cam, 0.)
        l.say(HELP, 5.)
        self.helped = 0.

    def back(self):
        """Into your own eyes again. It stays where it is, if it is still alive."""
        if not self.steering:
            return
        l = self.loop
        self.steering, self.held.only = False, None
        for a in self.stood or ():
            a.set_actor_hidden_in_game(True)
        self.stood = None
        self.cam.camera_component.set_editor_property("field_of_view", self.saw)
        l.pc.set_view_target_with_blend(l.pawn, 0.)
        self.held.draw()
        self.show("Body", self.out or self.gone > 0.)
        l.hush |= {"LeftMouseButton", "RightMouseButton", "SpaceBar", "E", "Tab"}   # none of these do anything else until you let go of them
        if l.line in (HELP, LEAVE):
            l.say("", 0.)

    def steer(self, dt, down, mouse):
        l, it = self.loop, self.it
        if not it.alive:                                               # it has burst, and you see what that did
            self.linger -= dt
            if self.linger <= 0.:
                self.back()
            return
        self.helped += dt
        if self.helped - dt < 5. <= self.helped and l.open_to_say():
            l.say(LEAVE, 4.)
        if it.v is None and l.pressed("burst", down("LeftMouseButton")):
            self.burst()
            return
        import tuning as settings
        turn = 2.5 * settings.now.turn
        it.look(mouse[0] * turn, mouse[1] * turn)
        look = down("RightMouseButton")
        self.own = max(0., min(1., self.own + (dt if look else -dt) / .22))
        self.run(dt, down("W", "Up") - down("S", "Down"), down("D", "Right") - down("A", "Left"), down("LeftShift"), l.pressed("spring", down("SpaceBar")))
        if self.steering:
            l.bar = 1. - it.spent
            self.film()

    def run(self, dt, ahead, side, fast, leap):
        l, it = self.loop, self.it
        said = it.tick(dt, self.hit, ahead, side, fast, leap, l.feet())
        if said == "far":
            l.say("It won't go any farther from you", 1.)
        elif said in ("land", "leap"):
            l.play_at("Pad_%d" % l.r.randrange(3), it.at, .6, 1.6)
        elif said in ("dead", "lost"):
            self.finish(3. if said == "dead" else 0.)
            l.say("It has died" if said == "dead" else "You have lost it", 3.)
            return
        self.foot -= dt * (1. if it.pace > .1 else 0.)
        if self.foot <= 0. and it.pace > .1:                           # they hear it, and go and look
            self.foot = P.PACE
            quick = it.pace > P.WALK * 1.2
            l.play_at("Pad_%d" % l.r.randrange(3), it.at, .5 if quick else .25, l.r.uniform(1.7, 2.))
            if l.hunt:
                l.hunt.noise(it.at, P.SKITTER if quick else P.SOFT)
        self.place()

    def place(self):
        """Puts its body where it is, feet to whatever it is on, and has it walk."""
        it, a = self.it, self.parts["Body"]
        a.set_actor_location_and_rotation(V(*[c * 100. for c in it.seen_at]), ML.make_rot_from_yz(V(*it.on), V(*it.up)), False, True)   # (the model faces its own +Y)
        a.set_actor_hidden_in_game(self.steering and max(self.own, self.it.close) > .7)
        if "Light" in self.parts:
            self.parts["Light"].set_actor_location(V(*[c * 100. for c in P.add(P.add(it.seen_at, it.up, .8), it.on, -.15)]), False, True)
        name, rate = P.move(it.pace, it.v is not None)
        self.animate(name, rate)

    def animate(self, name, rate, loop=True):
        c = self.parts["Body"].skeletal_mesh_component
        if self.moves.get(name) and self.playing != name:
            self.playing = name
            c.play_animation(self.moves[name], loop)
        c.set_play_rate(float(rate))

    def film(self):
        at, way, up = self.it.eye(self.hit, self.own)
        self.cam.set_actor_location_and_rotation(V(*[c * 100. for c in at]), ML.make_rot_from_xz(V(*way), V(*up)), False, True)

    def burst(self):
        it, l = self.it, self.loop
        it.alive, self.linger, self.wait = False, LINGER, .4
        self.show("Body", False)
        self.show("Light", False)
        l.play_at("Hit_Soft", it.at, 1.4, .6)
        if l.bag:
            l.bag.bang(it.at, P.add(it.at, it.n, .35), P.HARM, P.REACH, P.LOUD, "Parasite")
        l.trip.tally.fired += 1                                        # (no quieter than a gun)

    def finish(self, lies):
        """There is no more of it. lies: how long its body stays, seconds."""
        self.it.alive, self.gone = False, lies
        self.back()
        self.show("Body", lies > 0.)
        self.show("Light", False)
        if lies:
            self.animate("Die", 1., False)
        self.wait = .4

    def pick_up(self, tap):
        """E beside one that you have let go of. Returns True if that is what you are looking at."""
        l = self.loop
        if not self.out or self.steering or self.it.v is not None or l.swimming or math.dist(self.it.at, P.add(l.feet(), (0., 0., 1.))) > TAKE + .4:
            return False
        if not tap:
            if l.open_to_say():
                l.say("E   Pick it up again", .05)
        elif B.room_for(self.trip.belt, B.PARASITE):
            self.trip.belt[B.PARASITE] += 1
            self.it.alive, self.wait = False, .4
            self.show("Body", False)
            self.show("Light", False)
            l.play("Take", .7)
        else:
            l.say("You can't carry any more of those")
        return True
