"""Your guns, your hands, the lantern and the screen display, while you play in the editor. build_lantern_row.py puts the pieces in each
level, hidden and tagged Held; this picks them up and hangs them on the camera. Unreal's Python can't make new actors during play, so
everything that will ever be needed (bullet marks, smoke) is already there and gets reused."""
import math
import os
import random
import traceback

import unreal

import ballistics as B
import ground
import guns as G
import hud_layout as HL
import impacts
import loop_layout
import panes
import perks as P
import stride
import tuning as settings
import water
import weight
import yourself

S, V, R = unreal.GameplayStatics, unreal.Vector, unreal.Rotator
MINE = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Art", "MySounds")
TAKES = (MINE, os.path.join(os.path.dirname(MINE), "Sounds"))            # where other takes of a sound may be
SCREEN = 14.           # cm in front of your eye that the display is drawn
SOUNDS = tuple(sorted({"Dry", "Step_0", "Step_1", "Step_2", "Step_3", "Hit_Stone", "Hit_Wood", "Hit_Metal", "Hit_Glass", "Hit_Soft", "Hit_Water", "Wade_0", "Wade_1", "Wade_2", "Wade_3", "Wade_In", "Glance", "Clunk", "Rod", "Glass_0", "Glass_1"} | set(ground.SOUNDS) | {g["shot"] for g in G.GUNS.values()}
                      | {c[1] for g in G.GUNS.values() for clip in g["clips"].values() for c in clip["cues"] if c[1] not in ("gives", "one")}))
PUFFS, STUCK, SPLASHES, HAZE = 10, 6, 12, 6                                        # puffs of dust, spears left standing in things, puffs of gunsmoke
HANGS = 1.15                                                           # seconds before gunsmoke is gone
NUMBERS = ("One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine")  # the keys, in guns.ORDER
EXTRA = loop_layout.NAMES                                              # cards that loop.py looks after
RELOAD_ON_EMPTY = True  # pulling the trigger on an empty gun starts loading


class Left:
    """The pistol in your left hand, when you hold two. What is in it is with the others, in Held.guns."""
    def __init__(self):
        self.name, self.up = None, 0.                                  # None: you hold one gun; up: as for the right one
        self.clip, self.t, self.kick, self.trigger, self.placed = None, 0., 0., 0., (0.,) * 6

    gun = property(lambda self: G.GUNS[self.name])
    busy = property(lambda self: self.clip is not None and self.t < self.gun.get("wait", self.clip["time"]))


def turn(p, y, r):
    return R(roll=float(r), pitch=float(p), yaw=float(y))


class Held:
    def __init__(self, world, pc, pawn):
        self.world, self.pawn = world, pawn
        self.cam = S.get_player_camera_manager(world, 0)
        self.parts = {}
        for a in S.get_all_actors_with_tag(world, "Held"):
            self.parts[str(a.get_editor_property("tags")[1])] = a
            a.set_actor_enable_collision(False)                        # or your own gun gets in your way
        self.ok = "Rifle_Body" in self.parts and self.cam is not None
        if not self.ok:
            return
        self.sizes = self.parts["Rifle_Body"].get_actor_scale3d().x  # 1, unless the models came in at another size
        self.health, self.lit = 100, False
        self.mark_ = [9., False]                                       # how long ago you last hurt something, and whether that killed it
        self.drill = 1.                                                # how fast you load, against the usual (the Battery's)
        self.wading = False                                            # standing in the sewer water
        self.lungs, self.wet = 1., False                               # breath left, 0 to 1; wet: swimming, so the gun is put away
        self.guns = {n: {"loaded": g["holds"], "spare": g["carry"] - g["holds"], "turned": 0} for n, g in G.GUNS.items()}
        self.name, self.want, self.last, self.up = "Rifle", "Rifle", "Revolver", 1.  # in your hands, being fetched, the one before; up: 1 raised, 0 put away
        self.order = list(G.ORDER)                                     # what you brought with you, in the order of the number keys
        self.left, self.both, self.paired = Left(), False, 0.          # both: you want a pistol in each hand; paired: how far you have got from one to two, for aiming
        self.fill, self.lefty, self.since = [], False, 9.              # with two: which still have to be loaded, whether the left one fired last, and how long since either did
        self.steady = False                                            # a perk (perks.py)
        self.aim = self.run = self.wall = self.kick = self.trigger = 0.
        self.clip, self.t, self.cue, self.flash, self.smoke, self.stride, self.step = None, 0., 0, 0., 9., 0., 0
        self.push = self.back = 0.                                     # how far the last shot is still throwing your view up, and how far it has to come back
        self.at, self.spears, self.stuck = {}, {}, 0
        self.was = {}
        self.air, self.late, self.puffs, self.dust, self.readout = B.Air(), [], [], 0, False
        self.paces, self.falling, self.going, self.weight, self.placed = 0, False, 0., weight.Weight(), (0.,) * 6   # paces: footfalls so far; placed: where the gun is, from your eye
        self.hung_on = {}                                              # parts that aren't on the gun in your right hand, and what they are on
        self.panes, self.impacts = panes.Panes(self), impacts.Impacts(self)
        self.fov, self.view, self.shown, self.drawn = 0., None, {}, {}
        snap, keep = unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.KEEP_WORLD
        gun = self.parts["Rifle_Body"]
        for n, a in self.parts.items():
            if n.startswith(("Hole", "Dust", "Stuck", "Spout", "Ripple", "Shard", "Haze", "Chips")):
                continue
            on_rifle = n != "Rifle_Body" and not n.startswith("Hud_") and n != "Lamp"  # every gun hangs on this one point, whichever is showing
            a.attach_to_actor(gun if on_rifle else self.cam, "None", snap, snap, keep, False)
        # (the editor's own asset library refuses to load anything during play, so these are fetched the plain way)
        self.sounds = {n: [unreal.load_asset("/Game/Kit/Sounds/" + n)] for n in SOUNDS}
        for n in SOUNDS:                                               # other takes of the same sound, if you have added any: Shot_b, Shot_c...
            for x in "bcdef":
                if any(os.path.exists(os.path.join(d, n + "_" + x + ".wav")) for d in TAKES if d == MINE or not os.path.exists(os.path.join(MINE, n + ".wav"))):  # (a stand-in is never mixed with your recording)
                    self.sounds[n].append(unreal.load_asset("/Game/Kit/Sounds/" + n + "_" + x))
        self.on_rifle = [n for n in self.parts if n != "Rifle_Body" and not n.startswith(("Hud_", "Hole", "Dust", "Stuck", "Spout", "Ripple", "Shard", "Haze", "Chips")) and n != "Lamp"]
        self.put("Lamp", HL.LAMP + (0., 0., 0.))
        try:
            self.you = yourself.You(self)
        except Exception:
            self.unmade()
        self.draw()
        self.ink, self.pictures, self.thick, self.standing = {}, {}, 1., {}
        for c in HL.CARDS:
            a = self.parts.get("Hud_" + c[0])
            if a:
                m = a.static_mesh_component
                self.ink[c[0]] = m.create_dynamic_material_instance(0, m.get_material(0), "None")
        self.haze, self.hanging, self.hung = {}, [], 0                 # gunsmoke: what it is drawn with, what is in the air now, and which is used next
        for i in range(HAZE):
            if "Haze%d" % i in self.parts:
                m = self.parts["Haze%d" % i].static_mesh_component
                self.haze[i] = m.create_dynamic_material_instance(0, m.get_material(0), "None")
        self.cloud = []
        self.spray, self.splashes, self.splash = {}, [], 0
        for n, a in self.parts.items():
            if n.startswith(("Spout", "Ripple")):
                m = a.static_mesh_component
                self.spray[n] = m.create_dynamic_material_instance(0, m.get_material(0), "None")
        self.level = str(S.get_current_level_name(world, True))
        for i in range(PUFFS):
            m = self.parts["Dust%d" % i].static_mesh_component
            self.cloud.append(m.create_dynamic_material_instance(0, m.get_material(0), "None"))

    # ---- the gun in your hands
    gun = property(lambda self: G.GUNS[self.name])
    load = property(lambda self: self.t if self.clip is self.gun["clips"]["load"] else None)  # seconds into loading, or None
    busy = property(lambda self: self.clip is not None and not (self.clip is self.gun["clips"]["fire"] and self.t >= self.gun.get("wait", self.clip["time"])))

    def _count(what):
        return property(lambda self: self.guns[self.name][what], lambda self, v: self.guns[self.name].__setitem__(what, v))
    loaded, spare, turned = _count("loaded"), _count("spare"), _count("turned")
    del _count

    def draw(self):
        self.at = {}
        self.flash_at("Rifle_Body", self.gun)
        self.show("Lamp", self.lit)
        self.hands()

    def flash_at(self, on, gun):
        """The flash goes to the end of this gun's barrel. on: the part it hangs on."""
        x, z = gun["muzzle"]
        self.hang(("Flash", "FlashLight"), on)
        self.put("Flash", (x + 10., 0., z, 0., 0., 0.))
        self.put("FlashLight", (x + 25., 0., z + 5., 0., 0., 0.))

    def hang(self, names, on):
        """Moves parts from the gun in one hand to the one in the other. on: what they hang on now, or None for the camera."""
        snap = unreal.AttachmentRule.SNAP_TO_TARGET
        for n in names:
            if n in self.parts and n != on and self.hung_on.get(n, "Rifle_Body") != on:
                self.hung_on[n] = on
                self.at.pop(n, None)
                self.parts[n].attach_to_actor(self.parts[on] if on else self.cam, "None", snap, snap, unreal.AttachmentRule.KEEP_WORLD, False)

    def in_left(self, name):
        """Puts a pistol in your left hand, or with None takes away the one that is there."""
        old, l = self.left.name, self.left
        if old == name:
            return
        self.show("Flash", False)
        self.show("FlashLight", False)
        self.flash_at("Rifle_Body", self.gun)
        if old:
            body = old + "_Body"
            self.hang([body] + [n for n in G.GUNS[old]["parts"] if n in self.on_rifle and not n.startswith("Hand")], "Rifle_Body")
        l.name, l.up, l.clip, l.kick, l.trigger = name, 0., None, 0., 0.
        if name:
            body = name + "_Body"
            self.hang([body], None)
            self.hang([n for n in G.GUNS[name]["parts"] if not n.startswith("Hand")] + [G.OTHER], body)

    def partner(self):
        """The pistol that would go in your left hand, or None."""
        if not G.pistol(self.name):
            return None
        return next((n for n in [self.last] + self.order if n != self.name and n in self.order and G.pistol(n) and n + "_Body" in self.parts), None)

    def single(self):
        """Back to one gun, at once."""
        self.both, self.fill, self.lefty = False, [], False
        self.in_left(None)

    def short(self, name):
        """Is there room in it, and something to put there?"""
        q = self.guns[name]
        return q["loaded"] < G.GUNS[name]["holds"] and q["spare"] > 0

    dry = property(lambda self: not any(self.guns[n]["loaded"] for n in (self.name, self.left.name) if n) and any(self.guns[n]["spare"] for n in (self.name, self.left.name) if n) and self.load is None)   # nothing left in your hands, but something to load

    def hands(self):
        """Shows and places every part of the gun you are holding, and hides the rest."""
        turned = self.turned + (G.turning(self.clip, self.t) - 1. if self.clip is self.gun["clips"]["fire"] and "turns" in self.clip else 0.)
        q = G.pose(self.gun, {"aim": self.aim, "run": self.run, "wall": self.wall}, self.clip, self.t, self.trigger, self.loaded, turned, self.up, self.tall(), pair=self.paired)
        other = self.lefts() if self.left.name else {}
        for n in self.guns_parts():
            at = other.get(n) if n in other else q["parts"].get(n) if self.up > 0. and not self.through() else None
            self.show(n, at is not None and not (n == "Hand_L" and self.you and self.you.off))
            if at is not None and n != "Rifle_Body" and not (self.left.name and n == self.left.name + "_Body") and self.at.get(n) != at:
                self.at[n] = at
                self.put(n, at)
        return q

    def lefts(self):
        """Every part of the pistol in your left hand, and where it is."""
        l, own = self.left, self.guns[self.left.name]
        turned = own["turned"] + (G.turning(l.clip, l.t) - 1. if l.clip and "turns" in l.clip else 0.)
        q = G.left(l.gun, {"aim": self.aim, "run": self.run, "wall": self.wall}, l.clip, l.t, l.trigger, own["loaded"], turned, l.up, self.tall())
        l.place = q["gun"]
        return {n: at if l.up > 0. else None for n, at in q["parts"].items()}

    def through(self):
        """Is your eye at its telescope?"""
        return self.up >= 1. and G.through(self.gun, self.aim)

    def guns_parts(self):
        if not hasattr(self, "every"):
            self.every = [n for n in G.meshes() if n in self.parts]
        return self.every

    def play_clip(self, clip):
        self.clip, self.t, self.cue = clip, 0., 0
        if clip is self.gun["clips"]["fire"]:                          # you can fire again before the last of these has sounded
            self.late += [[t, n, .7] for t, n in clip["cues"]]

    def skip(self):
        """Passes over the sounds of whatever part of the animation has been jumped."""
        cues = self.clip["cues"]
        self.cue = next((i for i, c in enumerate(cues) if c[0] >= self.t), len(cues))

    def finish(self, each):
        """Straight to the end of loading one at a time."""
        self.t = max(self.t, each[2])
        self.skip()

    def carry(self, names):
        """Only these, from now on."""
        if self.left.name and not {self.name, self.left.name} <= set(names):
            self.single()
        self.order = [n for n in names if n in self.guns] or list(G.ORDER)
        if self.name not in self.order:
            self.name = self.want = self.order[0]
            self.clip = None
            self.draw()
        self.want = self.want if self.want in self.order else self.name
        self.last = next((n for n in self.order if n != self.name), self.name)

    def take(self, name, names):
        """You have just picked this one up, and these are what you carry now."""
        self.single()
        self.order = list(names)
        self.name = self.want = name
        self.last = next((n for n in self.order if n != name), name)
        self.clip, self.up, self.kick, self.trigger = None, 0., 0., 0.
        self.draw()
        self.play("Clunk", .6)

    def switch(self, down):
        """Number keys fetch a gun, Q the one you had before. Either way you are back to one."""
        for key, n in zip(NUMBERS, self.order):
            if self.pressed(key, down(key)) and not self.sorting:      # with your pack open the numbers are for that
                self.want, self.both, self.fill = n, False, []
        if self.pressed("swap", down("Q")) and (self.want == self.name or self.both):
            self.want, self.both, self.fill = self.last, False, []
        return self.want != self.name

    def unmade(self):
        """Something about your own body went wrong. You still have your hands."""
        why, self.you = traceback.format_exc(), None
        unreal.log_error("Your own body could not be shown: " + why)
        try:
            for a in S.get_all_actors_with_tag(self.world, "Self"):
                a.set_actor_hidden_in_game(True)
        except Exception:
            pass
        self.note("Your own body could not be shown, so you only have hands.\n" + why)

    def note(self, text):
        """For Claude to read, in the file you are asked for when something is wrong."""
        try:
            with open(os.path.join(os.path.dirname(os.path.dirname(MINE)), "Saved", "LanternRow-error.txt"), "a") as f:
                f.write("\n" + text + "\n")
        except OSError:
            pass

    def touch(self, at, work=False):
        """Your left hand goes out to a place (metres). work: for as long as this keeps being called."""
        if self.you and self.up > .5 and self.aim < .3 and self.load is None and self.clip is not G.LOOK:
            self.you.touch(at, work)
            if self.left.up > 0.:
                self.you.stay += G.STOW                                # it has a pistol to put down first

    def stow(self):
        """Puts everything out of sight while the menu is up. Marks on the walls stay."""
        if self.you:
            try:
                self.you.stow()
            except Exception:
                self.unmade()
        for n in self.parts:
            if not n.startswith(("Hole", "Shard")):
                self.show(n, False)

    # ---- small helpers
    def show(self, name, on):
        if self.shown.get(name) != on and name in self.parts:
            self.shown[name] = on
            self.parts[name].set_actor_hidden_in_game(not on)

    def dress(self, look):
        """Each Delver's flintlock is stocked in its own way: look is one of guns.FINISH."""
        name, slot = G.FINISHED
        if look != self.look and name in self.parts:
            m = unreal.load_asset("/Game/Kit/Materials/MI_" + look)
            if m:
                self.parts[name].static_mesh_component.set_material(slot, m)
            self.look = look

    def put(self, name, q, k=None):
        a = self.parts[name]
        k = k or (1. / self.sizes if name in self.on_rifle else 1.)
        a.set_actor_relative_location(V(*[float(v) * k for v in q[:3]]), False, True)
        a.set_actor_relative_rotation(turn(*q[3:]), False, True)

    def play(self, name, volume=1., spread=.04):
        s = random.choice(self.sounds.get(name) or [None])
        if s:
            S.play_sound2d(self.world, s, volume * settings.now.loud, random.uniform(1 - spread, 1 + spread))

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
        return HL.droop(HL.zoomed(self.tall(), self.fov or HL.FOV))

    # ---- every frame
    def tick(self, pc, dt, down, look_x, look_y, moving, sprint, crouch):
        """Returns how many degrees to tilt your view, so that aiming keeps the same spot under the sights."""
        dt = min(dt, .1)
        before = self.droop()
        if self.looting:                                               # your hands are in a crate
            down = lambda *k: False
        aiming = down("RightMouseButton") and self.load is None and self.up > .5 and self.want == self.name
        ease = lambda v, on, t: max(0., min(1., v + (dt if on else -dt) / t))
        away = self.switch(down) or self.wet or self.full
        if away:
            self.clip = None                                           # leaves off loading; what was already in stays in
            if self.wet or self.full:
                self.want = self.left.name and self.both and self.name or self.want   # (half way through changing hands to load the other)
                self.fill = []
            self.up = max(0., self.up - dt / G.STOW)
            if self.up <= 0. and self.want != self.name and self.left.up <= 0.:
                had = self.left.name if self.both else None
                self.in_left(None)
                self.last, self.name = self.name, self.want
                if had:                                                # they change hands
                    self.in_left(self.last)
                self.kick = self.trigger = 0.
                self.draw()
                self.play("Cock" if self.gun["stance"]["wall"] == G.SHORT["wall"] else "Clunk", .5)
        else:
            self.up = min(1., self.up + dt / G.DRAW)
        ready, g = not away and self.up > .85, self.gun
        fire, load = self.pressed("fire", down("LeftMouseButton")), self.pressed("load", down("R"))
        if self.pressed("lamp", down("F")):
            self.lit = not self.lit
            self.show("Lamp", self.lit)
            self.play("Dry", .4)
        if self.pressed("readout", down("T")):
            self.readout = not self.readout
            self.say("Shot readout " + ("on" if self.readout else "off"))
        if self.pressed("both", down("Both")) and not self.sorting:
            self.pair()
        l = self.left
        reaching = bool(self.you and (self.you.stay > 0. or self.you.out > 0.))
        if l.name:
            raised = self.both and not away and self.want == self.name and not self.fill and self.load is None and self.clip is not G.LOOK and not reaching
            l.up = max(0., min(1., l.up + (dt / G.DRAW if raised else -dt / G.STOW)))
            if not self.both and l.up <= 0.:
                self.single()
        self.paired = ease(self.paired, bool(l.name and self.both), .25)
        self.since += dt
        near = self.ahead(14. + self.gun["muzzle"][0], 12., -8.) if not aiming else None
        self.wall = ease(self.wall, bool(near) and self.load is None, .22)
        self.aim = ease(self.aim, aiming, .24)
        self.run = ease(self.run, sprint and moving and not aiming and self.load is None, .25)
        self.kick = max(0., self.kick - dt * 3.2)
        self.trigger = ease(self.trigger, down("LeftMouseButton") and not self.lefty, .06)
        l.trigger, l.kick = ease(l.trigger, down("LeftMouseButton") and self.lefty, .06), max(0., l.kick - dt * 3.2)
        if self.clip is G.LOOK and (fire or load or aiming or self.run > .1):
            self.clip = None
        if self.pressed("look", down("X")) and ready and self.clip is None and self.aim < .1:
            self.play_clip(G.LOOK)
        each = self.clip.get("each") if self.load is not None else None
        if fire and each and self.loaded and self.t < each[2]:         # enough barrels: put the rod away and be ready with what you have
            self.finish(each)
            fire = False
        if fire and self.fill and (self.loaded or self.guns[l.name]["loaded"]):   # that will do: put up what you have
            self.fill, self.want = [], self.name
            fire = False
        if l.name and self.both:
            if fire and ready and self.load is None and not self.fill and self.wall < .5 and self.run < .5:
                self.shoot_either(moving)
                load = load or RELOAD_ON_EMPTY and self.dry
            if load and ready and not self.busy and not l.busy and not self.fill:
                self.fill = [n for n in (self.name, l.name) if self.short(n)]
            if self.fill and ready and not self.busy and l.up <= 0.:   # the left one is put down, and your right hand does one after the other
                if self.fill[0] != self.name:
                    self.want = self.fill[0]
                else:
                    self.fill.pop(0)
                    if self.short(self.name):
                        self.play_clip(g["clips"]["load"])
            fire = load = False
        if fire and ready and not self.busy and self.wall < .5 and self.run < .5:
            if self.loaded:
                self.shoot(moving)
            else:
                self.play("Dry", .8)
                load = load or RELOAD_ON_EMPTY
        if load and ready and not self.busy and self.loaded < g["holds"] and self.spare:
            self.play_clip(g["clips"]["load"])
        if self.clip is not None:
            was = self.t
            self.t += dt * (self.drill if self.clip is g["clips"]["load"] else 1.)
            if each and was < each[0] <= self.t and self.loaded:       # start at the first empty barrel
                self.t += each[1] * self.loaded
                self.skip()
            loading = self.clip is g["clips"]["load"]
            while loading and self.cue < len(self.clip["cues"]) and self.t >= self.clip["cues"][self.cue][0]:
                what = self.clip["cues"][self.cue][1]
                if what == "gives":
                    n = min(g["holds"] - self.loaded, self.spare)
                    self.loaded, self.spare = self.loaded + n, self.spare - n
                elif what == "one":
                    self.loaded, self.spare = self.loaded + 1, self.spare - 1
                    if self.loaded >= g["holds"] or not self.spare:
                        self.finish(each)
                        break
                else:
                    self.play(what)
                self.cue += 1
            if self.t >= self.clip["time"]:
                self.clip = None
                if loading and g.get("block"):
                    self.turned = g["holds"] - self.loaded             # a part-filled block starts further along
        if l.clip is not None:
            l.t += dt
            if l.t >= l.clip["time"]:
                l.clip = None
        self.mark_[0] += dt
        self.shots(dt)
        self.steps(dt, crouch)
        if self.you:
            try:                                                       # is your left hand wanted elsewhere?
                self.you.reach(dt, ready and l.up <= 0. and self.load is None and self.aim < .3 and self.clip is not G.LOOK)
            except Exception:
                self.unmade()
        self.rifle(dt, moving)
        if self.you:
            try:
                self.you.tick(dt)
                self.you.check(dt)
            except Exception:
                self.unmade()
        self.screen(pc)
        up = self.push * min(1., dt * 20.)
        self.push, self.back = self.push - up, self.back + up * .6
        fall = self.back * min(1., dt * 4.) if self.push < .1 else 0.
        self.back -= fall
        return self.droop() - before + up - fall

    def elsewhere(self, pc, dt):
        """Instead of tick, while you are seeing through something else's eyes: whatever you left in the air goes on without you."""
        self.mark_[0] += dt
        self.shots(min(dt, .1))
        self.screen(pc)

    # ---- bullets (ballistics.py works in metres)
    def trace(self, a, b):
        """What is in the way from a to b. Where the glass has gone from a window there is nothing in the way."""
        way, gone = B.unit(B.add(b, a, -1.)), 0.
        for _ in range(12):
            h = self.meets(a, b)
            if not h or h[3] is None or h[2][3:] not in panes.GLASS + (panes.BARS,):
                break
            p = B.add(a, way, h[0])
            if not self.panes.open(h[3], p, h[2]):
                bar = self.panes.glazing(h, p, way) if h[2][3:] == panes.BARS else None
                if bar is None:
                    break
                if bar != "gone":                                      # a bar in front of the glass goes with it
                    if not self.panes.open(h[3], B.add(p, way, bar[0]), bar[2]):
                        h = (h[0] + bar[0],) + bar[1:]
                        break
            on = h[0] + .002
            a, gone = B.add(a, way, on), gone + on
            if B.dot(B.add(b, a, -1.), way) <= 0.:
                return None
        return h and (h[0] + gone,) + tuple(h[1:])

    def meets(self, a, b, bodies=True):
        hit = unreal.SystemLibrary.line_trace_single(self.world, V(*[c * 100. for c in a]), V(*[c * 100. for c in b]), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [self.pawn], unreal.DrawDebugTrace.NONE, True)
        h = hit.to_tuple() if hit else None
        wet = water.struck(self.level, a, b)
        if wet is not None and (not h or not h[0] or wet < h[3] / 100.):
            h = None                                                   # the river comes before whatever is on the bottom of it
        else:
            wet = None
        met = [m for m in (t.met(a, b) for t in self.targets) if m] if bodies else []    # one of the Hollowed, if it is nearer than the wall behind it
        if met and (not h or not h[0] or min(m[0] for m in met) < h[3] / 100.):
            return min(met, key=lambda m: m[0])
        if wet is not None:
            return wet, (0., 0., 1.), "MI_Water", "river"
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
                    name = panes.plain(str(m.get_name())) if m else ""
            except Exception:
                name = ""                                              # not something with materials: treat it as solid
        return h[3] / 100., (h[7].x, h[7].y, h[7].z), name, thing

    def shots(self, dt):
        for b, (what, kind, at, face, speed, thing) in self.air.fly(dt, self.trace):
            skin = b.skins.pop(0) if what != "clash" and b.skins else ""
            if thing in self.targets:
                self.flesh(b, what, at, face, thing)
                continue
            if b in self.spears and what in ("hit", "clash"):
                i = self.spears.pop(b)
                if what == "clash" or thing is None or kind == "water":
                    self.show("Stuck%d" % i, False)
                else:
                    self.stand(i, B.add(at, B.unit(b.v), .07), b.v)
                    self.standing[i] = at
            if thing is None:
                continue
            far = B.size(B.add(at, b.start, -1.))
            if what == "clash":                                    # somebody shot a bullet out of the air
                self.puff_at(at, face)
                self.late.append([far / B.SOUND, "Glance", 1.])
                self.say("Bullet hit bullet, %.0f m away. That will never happen again." % far)
                continue
            if self.landed:
                self.landed(at)
            if kind != "pane":
                self.mark(what, at, face, kind, skin, thing, b.v)
            elif what != "out":
                if self.panes.smash(thing, at, face, b.line) and self.broke:
                    self.broke(at)
            if what != "out":
                sound, when = "Glance" if what == "glance" else "Hit_" + B.STUFF[kind][3], far / B.SOUND
                if not any(q[1] == sound and abs(q[0] - when) < .03 for q in self.late):  # nine pellets in one wall are one noise
                    self.late.append([when, sound, .9 / (1. + far / 14.)])
            if self.readout and what != "out" and getattr(b, "first", True):
                self.say("%s %s at %.0f m   %.2f s   %.0f m/s   %+.0f cm" % ({"hit": "Hit", "through": "Went through", "glance": "Glanced off"}[what], kind, far, b.time, speed, b.drop() * 100. if what != "glance" else 0.))
        for b, i in list(self.spears.items()):
            if b.alive:
                self.stand(i, b.at, b.v)
            else:
                del self.spears[b]                                     # flew off into the dark
                self.show("Stuck%d" % i, False)
        here = self.pawn.get_actor_location() if self.standing else None
        for i, at in list(self.standing.items()):                      # walk up to a spear to have it back
            if math.hypot(here.x / 100. - at[0], here.y / 100. - at[1]) < 1.1 and abs(here.z / 100. - at[2]) < 1.8:
                del self.standing[i]
                self.show("Stuck%d" % i, False)
                self.guns["Harpoon"]["spare"] += 1
                self.play("Rod", .8)
        for q in self.late:
            q[0] -= dt
            if q[0] <= 0.:
                self.play(q[1], q[2], .08)
        self.late = [q for q in self.late if q[0] > 0.]
        self.splashing(dt)
        self.panes.tick(dt)
        self.impacts.tick(dt)
        left = []
        for q in self.puffs:
            i, at, face, age, big, thick = q
            q[3] = age = age + dt
            g = age / .9
            if g >= 1.:
                self.show("Dust%d" % i, False)
                continue
            left.append(q)
            wide = (7. + 38. * g ** .5) * big / 100. * self.sizes
            _, f, _, _ = self.camera()
            a = self.parts["Dust%d" % i]
            a.set_actor_location_and_rotation(V(*[(at[k] + face[k] * (.04 + .25 * g ** .5)) * 100. for k in range(3)]), unreal.MathLibrary.make_rot_from_x(f), False, True)
            a.set_actor_scale3d(V(1., wide, wide))
            self.cloud[i].set_scalar_parameter_value("Strength", thick * (1. - g) ** 1.6)
        self.puffs = left

    def flesh(self, b, what, at, face, body):
        """A bullet has gone into one of the Hollowed. A spear drops out of it, so you can have it back."""
        if b in self.spears and what == "hit":
            i = self.spears.pop(b)
            self.stand(i, body.at, (.1, 0., -1.))
            self.standing[i] = body.at
        if what in ("out", "glance"):
            return
        far = B.size(B.add(at, b.start, -1.))
        self.impacts.wound(at, face, B.unit(b.v), getattr(body, "sound", "") == "Hit_Metal", getattr(b, "first", True))
        self.late.append([far / B.SOUND, getattr(body, "sound", "Hit_Soft"), 1. / (1. + far / 25.)])
        if self.readout and getattr(b, "first", True):
            self.say("Hit it at %.0f m" % far)
        if self.hits:
            self.hits(b, body, at, far)

    def stand(self, i, at, way):
        """Puts spear i with its point at a place (metres), pointing the way it is going."""
        n = "Stuck%d" % i
        if n not in self.parts:
            return
        r = unreal.MathLibrary.make_rot_from_x(V(*way))
        f, u = unreal.MathLibrary.get_forward_vector(r), unreal.MathLibrary.get_up_vector(r)
        x, z = G.GUNS["Harpoon"]["muzzle"]                              # where its point is in the model
        self.parts[n].set_actor_location_and_rotation(V(*[c * 100. for c in at]) - f * float(x) - u * float(z), r, False, True)
        self.show(n, True)

    def mark(self, what, at, face, kind, skin, thing, way):
        if kind == "water":
            self.splash_at(at, face)
            return
        self.impacts.hit(what, at, face, skin, thing, way)

    def splash_at(self, at, face, big=1.):
        """Something has hit water: a spout goes up and a ring spreads. big: 1 for a bullet."""
        if face[2] < .7:
            return
        self.splashes = [q for q in self.splashes if q[0] != self.splash] + [[self.splash, at, 0., big * random.uniform(.8, 1.25)]]
        self.show("Spout%d" % self.splash, True)
        self.show("Ripple%d" % self.splash, True)
        self.splash = (self.splash + 1) % SPLASHES

    def splashing(self, dt):
        left = []
        for q in self.splashes:
            i, at, age, big = q
            q[2] = age = age + dt
            spout, ring = "Spout%d" % i, "Ripple%d" % i
            if age >= 1.5 or spout not in self.spray or ring not in self.spray:
                self.show(spout, False)
                self.show(ring, False)
                continue
            left.append(q)
            up = max(0., 1. - (age / .30 - 1.) ** 2) if age < .60 else 0.   # up and back down in six tenths of a second
            self.show(spout, up > .02)
            if up > .02:
                tall, wide = 95. * big * up, 26. * big * (.6 + age)
                eye = self.camera()[0]
                a = self.parts[spout]
                a.set_actor_location_and_rotation(V(at[0] * 100., at[1] * 100., at[2] * 100. + tall / 2.), unreal.MathLibrary.make_rot_from_xz(V(at[0] * 100. - eye.x, at[1] * 100. - eye.y, 0.), V(0., 0., 1.)), False, True)
                a.set_actor_scale3d(V(1., wide / 100. * self.sizes, tall / 100. * self.sizes))
                self.spray[spout].set_scalar_parameter_value("Strength", .85 * min(1., (.62 - age) * 4.))
            a, k = self.parts[ring], (14. + 95. * age ** .7) * big / 100. * self.sizes
            a.set_actor_location_and_rotation(V(at[0] * 100., at[1] * 100., at[2] * 100. + 1.5), unreal.MathLibrary.make_rot_from_x(V(0., 0., -1.)), False, True)
            a.set_actor_scale3d(V(1., k, k))
            self.spray[ring].set_scalar_parameter_value("Strength", .7 * (1. - age / 1.5) ** 1.5)
        self.splashes = left

    def gunsmoke(self, at, f, s, aim):
        """A slight puff at the muzzle, more from the bigger guns. It leaves with the shot, then drifts up and aside, and goes sooner when you aim, so it never hides what you shot at."""
        for k in range(3 if self.thick > 1. else 2):
            i, self.hung = self.hung, (self.hung + 1) % HAZE
            self.hanging = [q for q in self.hanging if q[0] != i]
            if i in self.haze:
                go = f * (random.uniform(24., 44.) * (.6 + .9 * k)) + s * (random.uniform(5., 16.) + 12. * aim) + V(0., 0., random.uniform(12., 22.))
                self.hanging.append([i, at, go, 0., self.thick ** .5 * random.uniform(.8, 1.15), aim])
                self.haze[i].set_scalar_parameter_value("Turn", random.uniform(0., 6.28))
                self.show("Haze%d" % i, True)

    def drifting(self, dt):
        left = []
        for q in self.hanging:
            i, at, go, age, big, aim = q
            q[3] = age = age + dt
            g = age / (HANGS * (1. - .3 * aim))
            if g >= 1.:
                self.show("Haze%d" % i, False)
                continue
            left.append(q)
            size = (12. + 38. * g ** .5) * big / 100. * self.sizes
            a = self.parts["Haze%d" % i]
            a.set_actor_location_and_rotation(at + go * (1. - math.exp(-3.2 * g)), unreal.MathLibrary.make_rot_from_x(self.camera()[1]), False, True)
            a.set_actor_scale3d(V(1., size, size))
            self.haze[i].set_scalar_parameter_value("Strength", (.62 - .27 * aim) * min(1., .75 * big) * (1. - g) ** 1.6)
        self.hanging = left

    def puff_at(self, at, face, dust=impacts.DUST["Stone"]):
        """dust: its colour, how big and how thick."""
        self.puffs = [q for q in self.puffs if q[0] != self.dust] + [[self.dust, at, face, 0., dust[1], dust[2]]]
        self.cloud[self.dust].set_vector_parameter_value("Colour", unreal.LinearColor(*dust[0], 1.))
        self.show("Dust%d" % self.dust, True)
        self.dust = (self.dust + 1) % PUFFS

    def struck(self, kill=False):
        """The mark where you aim, for a moment. Call it whenever something of yours hurts something; kill=True if that finished it."""
        fresh = HL.struck(*self.mark_) is not None
        if fresh and self.mark_[1] and not kill:                       # the rest of the same blast doesn't wipe out a kill
            return
        self.mark_ = [0., bool(kill)]

    def say(self, text):
        unreal.SystemLibrary.print_string(self.world, text, True, False, unreal.LinearColor(.85, .7, .4, 1.), 6., "None")

    def pair(self):
        """The key for a pistol in each hand."""
        if self.both:
            self.both, self.fill = False, []
            self.want = self.name
        elif self.want == self.name and self.load is None and not self.wet and not self.full:
            other = self.left.name or self.partner()                   # (the left one may still be on its way down)
            if other:
                self.in_left(other)
                self.both, self.lefty, self.last = True, True, other   # (so the right one goes first)
                self.play("Cock", .5)
            elif self.tell:
                self.tell()

    def shoot_either(self, moving):
        """One and then the other, whichever has something in it and is ready."""
        if self.since < G.PAIRED["gap"]:
            return
        l = self.left
        can = {False: self.loaded and not self.busy, True: self.guns[l.name]["loaded"] and l.up > .85 and not l.busy}
        for which in (not self.lefty, self.lefty):
            if can[which]:
                self.shoot(moving, which)
                self.lefty, self.since = which, 0.
                return
        if not self.loaded and not self.guns[l.name]["loaded"]:
            self.play("Dry", .8)

    def shoot(self, moving, left=False):
        name = self.left.name if left else self.name
        g, own, paired = G.GUNS[name], self.guns[name], bool(self.left.name and self.both)
        shots = own["loaded"] if g.get("together") else g["pellets"]   # the volley gun fires every barrel that is loaded
        own["loaded"], own["turned"] = 0 if g.get("together") else own["loaded"] - 1, own["turned"] + 1
        (self.left if left else self).kick = 1.
        self.weight.fired(name, random)
        self.push += g["climb"] * (P.KICK if self.steady else 1.) * (1. - .25 * HL.smooth(self.aim))
        self.play(g["shot"], 1., .02)
        if left:
            self.left.clip, self.left.t = g["clips"]["fire"], 0.
            self.late += [[t, n, .7] for t, n in g["clips"]["fire"]["cues"]]
        else:
            self.play_clip(g["clips"]["fire"])
        if paired:
            self.flash_at(name + "_Body" if left else "Rifle_Body", g)
        at, f, s, u = self.camera()
        low = math.tan(math.radians(self.droop()))
        side = 1. - HL.smooth(self.aim) * (.4 if paired else 1.)
        across = -side if left else side
        if not g.get("quiet"):
            self.flash = .05
            self.show("Flash", True)
            self.show("FlashLight", True)
        self.smoke, self.thick, on = 0., g["smoke"], 35. + g["muzzle"][0]
        self.gunsmoke(at + f * on + s * (8. * across) - u * (low * on + 5. * side), f, s, 1. - side)
        d, q, k = f - u * low, g["spread"], HL.smooth(self.aim)
        stray = P.STEADY if self.steady else 1.
        air = self.pawn.get_editor_property("character_movement").is_falling()
        wide = G.wide(g, k, paired) + (q["walk"] * (1. - .6 * k) if moving else 0.) + (q["air"] if air else 0.)
        wide *= stray
        shot = object()
        self.bangs.append(name)
        for i in range(shots):
            b = B.Bullet((at.x / 100., at.y / 100., at.z / 100.), (d.x, d.y, d.z), wide, gun=g["ballistics"])
            b.first, b.shot, b.name = i == 0, shot, name
            self.air.add(b)
        if g.get("spear"):
            i, self.stuck = self.stuck, (self.stuck + 1) % STUCK
            self.standing = {k: v for k, v in self.standing.items() if k != i}
            self.spears = {k: v for k, v in self.spears.items() if v != i}
            self.spears[b] = i

    def steps(self, dt, crouch):
        """Counts your steps. The sound of each, the feet of the body you look down at (stride.py) and the sway of the gun (weight.py) all go by this."""
        v = self.pawn.get_velocity()
        self.going = speed = math.hypot(v.x, v.y)
        self.falling = bool(self.pawn.get_editor_property("character_movement").is_falling())
        if self.falling:
            self.stride = 100.
            return
        self.stride += speed * dt
        if speed > 20. and self.stride > stride.STEP[stride.gait(speed)]:
            self.stride, self.step, self.paces = 0., (self.step + random.choice((1, 2, 3))) % 4, self.paces + 1
            self.play(self.footstep("Water" if self.wading else self.standing_on(self.feet()), self.step), .12 if crouch else .8 if speed > 420. else .4, .08)

    def feet(self):
        """Where your feet are, in metres."""
        p = self.pawn.get_actor_location()
        return p.x / 100., p.y / 100., (p.z - self.pawn.capsule_component.get_scaled_capsule_half_height()) / 100.

    def standing_on(self, feet):
        """What kind of ground is under someone's feet: Stone, Wood, Metal..."""
        try:
            return ground.under(lambda a, b: self.meets(a, b, False), feet)
        except Exception:                                              # better the wrong footstep than none
            return "Stone"

    def footstep(self, kind, take):
        """The sound of a foot on that ground, or on stone if there is no such sound yet."""
        n = ground.step(kind, take)
        return n if any(self.sounds.get(n) or ()) else ground.step("Stone", take)

    def rifle(self, dt, moving):
        q = self.hands()
        g, k = self.gun, self.kick * self.kick
        back, lift, nose = g["kick"]
        look, v = self.cam.get_camera_rotation(), self.pawn.get_velocity()
        a, kind = math.radians(look.yaw), stride.gait(self.going)
        ahead, right = v.x * math.cos(a) + v.y * math.sin(a), v.y * math.cos(a) - v.x * math.sin(a)
        self.weight.tick(dt, self.name, look.yaw, (look.pitch + 180.) % 360. - 180., (ahead / 100., right / 100., v.z / 100.), kind,
                         min(1., self.stride / stride.STEP[kind]), self.paces, 0. if self.falling else min(1., self.going / 120.), self.run)
        hip = g["stance"]["hip"]
        x, y, z, p, w, r = self.weight.held(q["gun"], self.aim * (1. - HL.smooth(self.paired)), hip[1] / math.tan(math.radians(-hip[4])), HL.droop(HL.zoomed(self.tall(), q["fov"])))
        free = HL.smooth(self.you.out) if self.you else 0.               # in one hand it sinks
        self.placed = (x - back * k - 2. * free, y + 1.5 * free, z + lift * k - 5. * free, p + nose * k - 7. * free, w - 5. * free, r + 9. * free)
        self.put("Rifle_Body", self.placed)
        o = self.left
        if o.name and o.up > 0.:
            hip, k, (back, lift, nose) = o.gun["stance"]["hip"], o.kick * o.kick, o.gun["kick"]
            x, y, z, p, w, r = self.weight.held(o.place, 0., hip[1] / math.tan(math.radians(-hip[4])), HL.droop(HL.zoomed(self.tall(), q["fov"])))
            o.placed = x - back * k, y, z + lift * k, p + nose * k, w, r
            self.put(o.name + "_Body", o.placed, 1.)
        self.flash -= dt
        if self.flash <= 0.:
            self.show("Flash", False)
            self.show("FlashLight", False)
        self.smoke += dt
        self.drifting(dt)
        if abs(q["fov"] - self.fov) > .01:
            self.fov = q["fov"]
            self.cam.set_editor_property("default_fov", self.fov, unreal.PropertyAccessChangeNotifyMode.NEVER)

    def picture(self, name):
        if name not in self.pictures:
            self.pictures[name] = unreal.load_asset("/Game/Kit/Hud/T_Hud_Gun_" + name)
        return self.pictures[name]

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
        panels = sorted((n for n in (self.name, self.left.name) if n), key=lambda n: self.order.index(n) if n in self.order else 9)   # always the same one on top, whichever hand it is in
        spare = next((n for n in [self.last] + self.order if n in self.order and n not in (self.name, self.left.name)), None)   # the gun that isn't in your hands
        high = 2. * SCREEN * tall * math.tan(math.radians(self.fov / 2.))  # how tall the screen is, in cm, where the display is drawn
        for card in HL.CARDS:
            n = card[0]
            if n not in self.ink:
                continue
            cell, size, shift, on = (0., 0., 1., 1.), None, (0., 0.), True
            if n in EXTRA:
                on, cell, size, shift = self.extra(n) if self.extra else (False, cell, size, shift)
            elif n == "Blood":
                k = max(.001, self.health / 100.)
                cell, size, shift = (0., 0., k, 1.), (card[4][0] * k, card[4][1]), (-card[4][0] * (1 - k) / 2, 0.)
            elif n == "Air":
                k, on = max(.001, self.lungs), self.lungs < .995
                size, shift = (card[4][0] * k, card[4][1]), (-card[4][0] * (1 - k) / 2, 0.)
            elif n.startswith("Other"):
                on = spare is not None and len(panels) < 2
                if on:
                    k = min(99, self.guns[spare]["loaded"] + self.guns[spare]["spare"])
                    i = self.order.index(spare)
                    if n == "OtherKey":
                        on, cell = i < len(NUMBERS), (0., i / 9., 1., 1 / 9.)
                    elif n == "OtherN1":
                        on, cell = k > 9, HL.digit(k // 10)
                    elif n == "OtherN0":
                        cell = HL.digit(k)
                    elif n == "OtherGun" and self.drawn.get(n + "pic") != spare:
                        self.drawn[n + "pic"] = spare
                        self.ink[n].set_texture_parameter_value("Picture", self.picture(spare))
            elif n in HL.PANEL or n.startswith("Also"):
                also = n.startswith("Also")
                gun, what = panels[0] if also else panels[-1], n[4:] if also else n
                on, own = not also or len(panels) > 1, self.guns[gun]
                if what in HL.PLATES and not also and len(panels) > 1:
                    shift = (0., HL.LOWER)
                if what == "Gun":
                    if on and self.drawn.get(n + "pic") != gun:
                        self.drawn[n + "pic"] = gun
                        self.ink[n].set_texture_parameter_value("Picture", self.picture(gun))
                elif what == "GunName":
                    cell = (0., G.ORDER.index(gun) / float(HL.GUN_NAMES), 1., 1. / HL.GUN_NAMES)
                elif what == "Loaded1":
                    on, cell = on and own["loaded"] > 9, HL.digit(own["loaded"] // 10)
                elif what == "Loaded":
                    cell = HL.digit(own["loaded"])
                elif what == "Spare1":
                    on, cell = on and own["spare"] > 9, HL.digit(own["spare"] // 10)
                elif what == "Spare0":
                    cell = HL.digit(own["spare"])
            elif n == "Compass":
                cell = HL.compass(look.yaw)
            elif n == "Exit":
                on = self.exit is not None
                if on:
                    shift = (HL.exit_mark(look.yaw, self.exit[0] - at.x, self.exit[1] - at.y), 0.)
            elif n == "Place":
                cell = (0., HL.place(name, at.x, at.y, at.z) / float(len(HL.PLACES)), 1., 1. / len(HL.PLACES))
            elif n == "Scope":
                on = self.through()
            elif n == "Struck":
                k = HL.struck(*self.mark_)
                on = k is not None
                if on:
                    cell, size = (0., .5 * self.mark_[1], 1., .5), (card[4][0] * k, card[4][1] * k)
            elif n == "Dot":
                on = (self.aim < .5 or self.both and bool(self.left.name)) and self.load is None and self.clip is not G.LOOK and self.up > .5 and self.wall < .5 and self.run < .5
            elif n == "LampLit":
                on = self.lit
            elif n == "Hint":
                on = self.dry
            on = on and (not self.only or n in self.only)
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

    only = None                                                        # the only cards to show, while you are steering something (parasite_play.py)
    tool = {}                                                          # where your hands are while they are on something from your belt: kitbag.py says
    look = None                                                        # which finish your flintlock has
    you, who = None, None                                              # your own body (yourself.py), and which of the menu's three you are: loop.py says
    exit, extra, hits, targets, bangs, sorting, looting, full, landed, broke, tell = None, None, None, (), [], False, False, False, None, None, None   # extra and hits belong to loop.py: what its cards show, and who to tell when a bullet goes into something
