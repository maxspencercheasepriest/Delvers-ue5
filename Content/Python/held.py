"""The rifle, your hands, the lantern and the screen display, while you play in the editor. build_lantern_row.py puts the pieces in each
level, hidden and tagged Held; this picks them up and hangs them on the camera. Unreal's Python can't make new actors during play, so
everything that will ever be needed (bullet marks, smoke) is already there and gets reused."""
import math
import random

import unreal

import ballistics as B
import hud_layout as HL

S, V, R = unreal.GameplayStatics, unreal.Vector, unreal.Rotator
SCREEN = 14.           # cm in front of your eye that the display is drawn
SOUNDS = ("Shot", "Lever_Open", "Lever_Shut", "Round_In", "Case_Drop", "Dry", "Step_0", "Step_1", "Step_2", "Step_3", "Hit_Stone", "Hit_Wood", "Hit_Metal", "Hit_Glass", "Hit_Soft", "Glance")
MARKS, PUFFS = 24, 4
RELOAD_ON_EMPTY = True  # pulling the trigger on an empty rifle starts loading


def turn(p, y, r):
    return R(roll=float(r), pitch=float(p), yaw=float(y))


class Held:
    def __init__(self, world, pc, pawn):
        self.world, self.pawn = world, pawn
        self.cam = S.get_player_camera_manager(world, 0)
        self.parts = {}
        for a in S.get_all_actors_with_tag(world, "Held"):
            self.parts[str(a.get_editor_property("tags")[1])] = a
        self.ok = "Rifle_Body" in self.parts and self.cam is not None
        if not self.ok:
            return
        self.sizes = self.parts["Rifle_Body"].get_actor_scale3d().x  # 1, unless the models came in at another size
        self.loaded, self.spare, self.health, self.lit = 1, 23, 100, False
        self.aim = self.run = self.wall = self.kick = self.trigger = self.bob = self.sway_x = self.sway_y = 0.
        self.load, self.cue, self.flash, self.smoke, self.stride, self.step, self.hole = None, 0, 0., 9., 0., 0, 0
        self.was = {}
        self.air, self.late, self.puffs, self.dust, self.readout = B.Air(), [], [], 0, False
        self.fov, self.view, self.shown, self.drawn = 0., None, {}, {}
        snap, keep = unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.KEEP_WORLD
        gun = self.parts["Rifle_Body"]
        for n, a in self.parts.items():
            if n.startswith(("Hole", "Dust")) or n == "Smoke":
                continue
            on_rifle = n != "Rifle_Body" and not n.startswith("Hud_") and n != "Lamp"
            a.attach_to_actor(gun if on_rifle else self.cam, "None", snap, snap, keep, False)
        # (the editor's own asset library refuses to load anything during play, so these are fetched the plain way)
        self.sounds = {n: unreal.load_asset("/Game/Kit/Sounds/" + n) for n in SOUNDS}
        self.on_rifle = [n for n in self.parts if n != "Rifle_Body" and not n.startswith(("Hud_", "Hole", "Dust")) and n not in ("Lamp", "Smoke")]
        self.put("Lamp", HL.LAMP + (0., 0., 0.))
        self.put("Flash", (HL.MUZZLE[0] + 10., 0., HL.MUZZLE[2], 0., 0., 0.))
        self.put("FlashLight", (HL.MUZZLE[0] + 25., 0., HL.MUZZLE[2] + 5., 0., 0., 0.))
        self.draw()
        self.ink = {}
        for c in HL.CARDS:
            a = self.parts.get("Hud_" + c[0])
            if a:
                m = a.static_mesh_component
                self.ink[c[0]] = m.create_dynamic_material_instance(0, m.get_material(0), "None")
        m = self.parts["Smoke"].static_mesh_component
        self.haze = m.create_dynamic_material_instance(0, m.get_material(0), "None")
        self.cloud = []
        for i in range(PUFFS):
            m = self.parts["Dust%d" % i].static_mesh_component
            self.cloud.append(m.create_dynamic_material_instance(0, m.get_material(0), "None"))

    def draw(self):
        for n in ("Rifle_Body", "Rifle_Vial", "Rifle_Cloth", "Rifle_Lever", "Rifle_Block", "Rifle_Trigger", "Hand_L", "Hand_R"):
            self.show(n, True)
        self.show("Lamp", self.lit)

    def stow(self):
        """Puts everything out of sight while the menu is up. Marks on the walls stay."""
        for n in self.parts:
            if not n.startswith("Hole"):
                self.show(n, False)

    # ---- small helpers
    def show(self, name, on):
        if self.shown.get(name) != on and name in self.parts:
            self.shown[name] = on
            self.parts[name].set_actor_hidden_in_game(not on)

    def put(self, name, q):
        a = self.parts[name]
        k = 1. / self.sizes if name in self.on_rifle else 1.
        a.set_actor_relative_location(V(*[float(v) * k for v in q[:3]]), False, True)
        a.set_actor_relative_rotation(turn(*q[3:]), False, True)

    def play(self, name, volume=1., spread=.04):
        s = self.sounds.get(name)
        if s:
            S.play_sound2d(self.world, s, volume, random.uniform(1 - spread, 1 + spread))

    def pressed(self, name, down):
        hit = down and not self.was.get(name, False)
        self.was[name] = down
        return hit

    def camera(self):
        r = self.cam.get_camera_rotation()
        f, s, u = unreal.MathLibrary.get_forward_vector(r), unreal.MathLibrary.get_right_vector(r), unreal.MathLibrary.get_up_vector(r)
        return self.cam.get_camera_location(), f, s, u

    def ahead(self, reach, right=0., up=0.):
        """What is straight ahead of the crosshair: (distance, place, which way the surface faces, actor), or None."""
        at, f, s, u = self.camera()
        d = f - u * math.tan(math.radians(self.droop()))
        d = d * (1. / max(.001, d.length()))
        a = at + s * right + u * up
        hit = unreal.SystemLibrary.line_trace_single(self.world, a, a + d * reach, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [self.pawn], unreal.DrawDebugTrace.NONE, True)
        if not hit:
            return None
        h = hit.to_tuple()
        return (h[3], h[5], h[7], h[9]) if h[0] else None

    def tall(self):
        """Half the screen's height over its distance, at the resting field of view."""
        return self.view[1] if self.view else HL.TALL

    def droop(self):
        return HL.droop(self.aim, self.tall() * math.tan(math.radians((self.fov or HL.FOV) / 2)))

    # ---- every frame
    def tick(self, pc, dt, down, look_x, look_y, moving, sprint, crouch):
        """Returns how many degrees to tilt your view, so that aiming keeps the same spot under the sights."""
        dt = min(dt, .1)
        before = self.droop()
        aiming = down("RightMouseButton") and self.load is None
        ease = lambda v, on, t: max(0., min(1., v + (dt if on else -dt) / t))
        fire, load = self.pressed("fire", down("LeftMouseButton")), self.pressed("load", down("R"))
        if self.pressed("lamp", down("F")):
            self.lit = not self.lit
            self.show("Lamp", self.lit)
            self.play("Dry", .4)
        if self.pressed("readout", down("T")):
            self.readout = not self.readout
            self.say("Shot readout " + ("on" if self.readout else "off"))
        near = self.ahead(105., 12., -8.) if not aiming else None
        self.wall = ease(self.wall, bool(near) and self.load is None, .22)
        self.aim = ease(self.aim, aiming, .24)
        self.run = ease(self.run, sprint and moving and not aiming and self.load is None, .25)
        self.kick = max(0., self.kick - dt * 3.2)
        self.trigger = ease(self.trigger, down("LeftMouseButton"), .06)
        if fire and self.load is None and self.wall < .5 and self.run < .5:
            if self.loaded:
                self.shoot(moving)
            else:
                self.play("Dry", .8)
                load = load or RELOAD_ON_EMPTY
        if load and self.load is None and not self.loaded and self.spare:
            self.load, self.cue = 0., 0
        if self.load is not None:
            self.load += dt
            while self.cue < len(HL.CUES) and self.load >= HL.CUES[self.cue][0]:
                self.play({"lever_open": "Lever_Open", "case_drop": "Case_Drop", "round_in": "Round_In", "lever_shut": "Lever_Shut"}[HL.CUES[self.cue][1]])
                if HL.CUES[self.cue][1] == "round_in":
                    self.loaded, self.spare = 1, self.spare - 1
                self.cue += 1
            if self.load >= HL.LOAD_TIME:
                self.load = None
        self.shots(dt)
        self.steps(dt, crouch)
        self.rifle(dt, look_x, look_y, moving)
        self.screen(pc)
        return self.droop() - before

    # ---- bullets (ballistics.py works in metres)
    def trace(self, a, b):
        hit = unreal.SystemLibrary.line_trace_single(self.world, V(*[c * 100. for c in a]), V(*[c * 100. for c in b]), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [self.pawn], unreal.DrawDebugTrace.NONE, True)
        h = hit.to_tuple() if hit else None
        if not h or not h[0]:
            return None
        name, thing = "", h[10]
        if thing:
            try:
                if not thing.get_editor_property("visible"):
                    thing = None                                       # the unseen edge of the map: swallow it quietly
                else:
                    m = thing.get_material_from_collision_face_index(h[15])
                    m = m[0] if isinstance(m, tuple) else m
                    m = m or thing.get_material(0)
                    name = m.get_name() if m else ""
            except Exception:
                name = ""                                              # not something with materials: treat it as solid
        return h[3] / 100., (h[7].x, h[7].y, h[7].z), name, thing

    def shots(self, dt):
        for b, (what, kind, at, face, speed, thing) in self.air.fly(dt, self.trace):
            if thing is None:
                continue
            far = B.size(B.add(at, b.start, -1.))
            if what == "clash":                                    # somebody shot a bullet out of the air
                self.puff_at(at, face)
                self.late.append([far / B.SOUND, "Glance", 1.])
                self.say("Bullet hit bullet, %.0f m away. That will never happen again." % far)
                continue
            self.mark(at, face, kind)
            if what != "out":
                self.late.append([far / B.SOUND, "Glance" if what == "glance" else "Hit_" + B.STUFF[kind][3], .9 / (1. + far / 14.)])
            if self.readout and what != "out":
                self.say("%s %s at %.0f m   %.2f s   %.0f m/s   %+.0f cm" % ({"hit": "Hit", "through": "Went through", "glance": "Glanced off"}[what], kind, far, b.time, speed, b.drop() * 100. if what != "glance" else 0.))
        for q in self.late:
            q[0] -= dt
            if q[0] <= 0.:
                self.play(q[1], q[2], .08)
        self.late = [q for q in self.late if q[0] > 0.]
        left = []
        for q in self.puffs:
            i, at, face, age = q
            q[3] = age = age + dt
            g = age / .9
            if g >= 1.:
                self.show("Dust%d" % i, False)
                continue
            left.append(q)
            wide = (7. + 38. * g ** .5) / 100. * self.sizes
            _, f, _, _ = self.camera()
            a = self.parts["Dust%d" % i]
            a.set_actor_location_and_rotation(V(*[(at[k] + face[k] * (.04 + .25 * g ** .5)) * 100. for k in range(3)]), unreal.MathLibrary.make_rot_from_x(f), False, True)
            a.set_actor_scale3d(V(1., wide, wide))
            self.cloud[i].set_scalar_parameter_value("Strength", .8 * (1. - g) ** 1.6)
        self.puffs = left

    def mark(self, at, face, kind):
        if kind == "water":
            return
        name = "Hole%d" % self.hole
        if name in self.parts:
            self.parts[name].set_actor_location_and_rotation(V(*[c * 100. for c in at]), unreal.MathLibrary.make_rot_from_x(V(*[-c for c in face])), False, True)
            self.show(name, True)
        self.hole = (self.hole + 1) % MARKS
        self.puff_at(at, face)

    def puff_at(self, at, face):
        self.puffs = [q for q in self.puffs if q[0] != self.dust] + [[self.dust, at, face, 0.]]
        self.show("Dust%d" % self.dust, True)
        self.dust = (self.dust + 1) % PUFFS

    def say(self, text):
        unreal.SystemLibrary.print_string(self.world, text, True, False, unreal.LinearColor(.85, .7, .4, 1.), 6., "None")

    def shoot(self, moving):
        self.loaded, self.kick, self.flash, self.smoke = 0, 1., .05, 0.
        self.play("Shot", 1., .02)
        self.show("Flash", True)
        self.show("FlashLight", True)
        a = self.parts["Smoke"]
        at, f, s, u = self.camera()
        low = math.tan(math.radians(self.droop()))
        side = 1. - HL.smooth(self.aim)
        self.puff = at + f * 105. + s * (8. * side) - u * (low * 105. + 5. * side)
        self.show("Smoke", True)
        d, q, k = f - u * low, B.SPREAD, HL.smooth(self.aim)
        air = self.pawn.get_editor_property("character_movement").is_falling()
        wide = q["hip"] + (q["aim"] - q["hip"]) * k + (q["walk"] * (1. - .6 * k) if moving else 0.) + (q["air"] if air else 0.)
        self.air.add(B.Bullet((at.x / 100., at.y / 100., at.z / 100.), (d.x, d.y, d.z), wide))

    def steps(self, dt, crouch):
        v = self.pawn.get_velocity()
        speed = math.hypot(v.x, v.y)
        if self.pawn.get_editor_property("character_movement").is_falling():
            self.stride = 100.
            return
        self.stride += speed * dt
        self.bob += speed * dt
        if speed > 20. and self.stride > (190. if speed > 420. else 150. if speed > 200. else 105.):
            self.stride, self.step = 0., (self.step + random.choice((1, 2, 3))) % 4
            self.play("Step_%d" % self.step, .12 if crouch else .8 if speed > 420. else .4, .08)

    def rifle(self, dt, look_x, look_y, moving):
        q = HL.pose({"aim": self.aim, "run": self.run, "wall": self.wall}, self.load, self.trigger)
        calm = 1. - .85 * HL.smooth(self.aim)
        t = self.bob / 150. * math.pi
        follow = min(1., dt * 9.)
        self.sway_x += (max(-4., min(4., -look_x * .5)) - self.sway_x) * follow
        self.sway_y += (max(-3., min(3., -look_y * .5)) - self.sway_y) * follow
        self.clock = getattr(self, "clock", 0.) + dt
        breath, wide, k = math.sin(self.clock * 1.5) * .18, 1. + self.run, self.kick * self.kick
        x, y, z, p, w, r = q["gun"]
        self.put("Rifle_Body", (x - 7. * k, y + math.sin(t) * .7 * wide * calm + self.sway_x * .3 * calm, z + (abs(math.cos(t)) * .7 - .35) * wide * calm + breath * calm + .6 * k, p + 7. * k + self.sway_y * calm, w + self.sway_x * calm, r + self.sway_x * .6 * calm))
        for n, at in q["parts"].items():
            if n == "Rifle_Body":
                continue
            self.show(n, at is not None)
            if at is not None and any(at) or n in ("Rifle_Lever", "Rifle_Block", "Rifle_Trigger", "Hand_R"):
                self.put(n, at)
        self.flash -= dt
        if self.flash <= 0.:
            self.show("Flash", False)
            self.show("FlashLight", False)
        self.smoke += dt
        if self.smoke < 1.6:
            a, g = self.parts["Smoke"], self.smoke / 1.6
            _, f, _, _ = self.camera()
            size = (18. + 95. * g ** .5) / 100. * self.sizes
            a.set_actor_location_and_rotation(self.puff + V(0, 0, 38. * g), unreal.MathLibrary.make_rot_from_x(f), False, True)
            a.set_actor_scale3d(V(1., size, size))
            self.haze.set_scalar_parameter_value("Strength", .55 * (1. - g) ** 1.5)
        else:
            self.show("Smoke", False)
        if abs(q["fov"] - self.fov) > .01:
            self.fov = q["fov"]
            self.cam.set_editor_property("default_fov", self.fov, unreal.PropertyAccessChangeNotifyMode.NEVER)

    def measure(self, pc):
        """Screen shape: height in pixels, and half-height over distance at 90 degrees, taken from Unreal itself."""
        w, h = pc.get_viewport_size()
        if w < 8 or h < 8 or (self.view and self.view[2] == (w, h)):
            return
        if abs(self.fov - HL.FOV) > .01:
            self.view = self.view and (w / h, self.view[1], self.view[2])
            return
        tall, p = float(h) / w, pc.deproject_screen_position_to_world(w / 2., 0.)
        if p:
            _, f, _, u = self.camera()
            d = p[1]
            lift, on = d.dot(u), d.dot(f)
            if on > .01 and .2 < lift / on < 2.:
                tall = lift / on
        self.settle = getattr(self, "settle", 0) + 1
        if self.settle > 5:  # the first frames can still have the old shape
            self.settle, self.drawn = 0, {}
            self.view = (float(w) / h, tall, (w, h))
        elif not self.view:
            self.view = (float(w) / h, float(h) / w, None)

    def screen(self, pc):
        self.measure(pc)
        if not self.view:
            return
        name = str(S.get_current_level_name(self.world, True))
        at, look = self.pawn.get_actor_location(), pc.get_control_rotation()
        aspect, tall, _ = self.view
        high = 2. * SCREEN * tall * math.tan(math.radians(self.fov / 2.))  # how tall the screen is, in cm, where the display is drawn
        for card in HL.CARDS:
            n = card[0]
            if n not in self.ink:
                continue
            cell, size, shift, on = (0., 0., 1., 1.), None, (0., 0.), True
            if n == "Blood":
                k = max(.001, self.health / 100.)
                cell, size, shift = (0., 0., k, 1.), (card[4][0] * k, card[4][1]), (-card[4][0] * (1 - k) / 2, 0.)
            elif n == "Loaded":
                cell = HL.digit(self.loaded)
            elif n == "Spare1":
                cell = HL.digit(self.spare // 10)
            elif n == "Spare0":
                cell = HL.digit(self.spare)
            elif n == "Compass":
                cell = HL.compass(look.yaw)
            elif n == "Exit":
                on = self.exit is not None
                if on:
                    shift = (HL.exit_mark(look.yaw, self.exit[0] - at.x, self.exit[1] - at.y), 0.)
            elif n == "Place":
                cell = (0., HL.place(name, at.x) / float(len(HL.PLACES)), 1., 1. / len(HL.PLACES))
            elif n == "Dot":
                on = self.aim < .5 and self.load is None and self.wall < .5 and self.run < .5
            elif n == "LampLit":
                on = self.lit
            elif n == "Hint":
                on = not self.loaded and self.load is None and self.spare > 0
            self.show("Hud_" + n, on)
            if not on:
                continue
            x, y, w, h = HL.on_screen(card, size, shift, aspect)
            place = (round(x * high, 4), round(y * high, 4), round(w * high, 4), round(h * high, 4))
            if self.drawn.get(n) != place:
                self.drawn[n] = place
                a = self.parts["Hud_" + n]
                a.set_actor_relative_location(V(SCREEN, place[0], place[1]), False, True)
                a.set_actor_scale3d(V(1., place[2] / 100. * self.sizes, place[3] / 100. * self.sizes))
            if self.drawn.get(n + "cell") != cell:
                self.drawn[n + "cell"] = cell
                for k, v in zip(("Left", "Top", "Wide", "High"), cell):
                    self.ink[n].set_scalar_parameter_value(k, float(v))

    exit = None
