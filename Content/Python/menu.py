"""The menu: Unreal's own mannequins standing in the real street, with the panels from Art/Menu drawn over them. It opens when you press Play
and whenever you press M. Esc opens a small one over whatever you were looking at, with the game stopped behind it: carry on, settings, graphics, leave. build_lantern_row.py puts the camera, people, lights and cards in each map, hidden and tagged Menu.
What you choose is kept in Saved/Menu.json. All of this moves to C++ with the rest of the game."""
import json
import math
import os

import unreal

import ambience
import belt
import factions
import guns as G
import kept as KEPT
import menu_layout as ML
import perks as P
import tuning as settings
from trip import HIRE

S, V, R = unreal.GameplayStatics, unreal.Vector, unreal.Rotator
ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SAVE = KEPT.file(ROOT, "Menu.json")
SCREEN, CARDS = 14., ML.CARDS  # cm in front of the camera that the panels are drawn, and how many there can be
SPEED = 14.                   # how far the pointer goes for a given push of the mouse
DOWN_THERE = "/Game/Maps/LanternRow"


class Menu:
    def __init__(self, world, pc, pawn, name, trip, paused=False, together=None):
        self.trip, self.paused, self.together, self.was_there = trip, paused, together, None   # together: together.Together; was_there: what its screen last showed
        self.world, self.pc, self.pawn, self.name = world, pc, pawn, name
        self.parts = {str(a.get_editor_property("tags")[1]): a for a in S.get_all_actors_with_tag(world, "Menu")}
        for a in self.parts.values():
            a.set_actor_enable_collision(False)
        self.ok = "Camera" in self.parts and name in ML.VIEW
        if not self.ok:
            return
        with open(os.path.join(ROOT, "Art", "Menu", "Menu.json")) as f:
            self.screens = json.load(f)
        self.kept = {"own": "", "who": "baker", "taken": [False] * 4}
        try:
            with open(SAVE) as f:
                old = json.load(f)
            if old["own"] in ML.WHO and len(old["taken"]) == 4:
                self.kept = dict(old, who=str(old["who"]))
        except Exception:
            pass                                                       # nothing kept yet, or not readable: start again
        self.sel = 0
        if self.kept["own"]:
            trip.kept["delvers"].setdefault(self.kept["own"], [0, 0])
        if self.kept.get("main") not in self.own():                    # your one main Delver: whoever that was last, or your first
            self.kept["main"] = self.kept["who"] if self.kept["who"] in self.own() else self.kept["own"] or "baker"
        if self.kept["who"] != self.kept["main"] and not (self.kept["who"].startswith("scrapper") and trip.person(self.kept["who"])):
            self.kept["who"] = self.kept["main"]                       # that Scrapper died, or was in an older save
        self.screen, self.look = "main" if self.kept["own"] else "choose", self.kept["who"]
        if self.kept["own"]:
            self.keep()
        if paused:
            self.screen = "pause"
        self.page, self.binding, self.held = 0, None, None             # of the stash; the action waiting for a new key; keys that were down when it began to wait
        self.x, self.y, self.over, self.key_on, self.was, self.shown, self.clock, self.step = 0., 0., -1, False, True, {}, 0., [0.] * 3
        self.rate, self.frames, self.since = 0, 0, 0.
        self.above = name == "Surface"                                 # what you carry is settled before you go down
        self.view, self.settle, self.dirty, self.textures, self.placed = None, 0, True, {}, {}
        cam = S.get_player_camera_manager(world, 0)
        snap, keep = unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.KEEP_WORLD
        self.cam, self.ink = cam, {}
        for n, a in self.parts.items():
            if n.startswith("Card"):
                a.attach_to_actor(cam, "None", snap, snap, keep, False)
                m = a.static_mesh_component
                self.ink[n] = m.create_dynamic_material_instance(0, m.get_material(0), "None")
        self.size = self.parts["Card0"].get_actor_scale3d().x
        if not paused:
            pc.set_view_target_with_blend(self.parts["Camera"], 0.)
        self.song = None
        tune = unreal.load_asset("/Game/Kit/Sounds/Menu_Music") if os.path.exists(os.path.join(ROOT, "Art", "Sounds", "Menu_Music.wav")) else None
        if tune and not paused:
            self.song = S.spawn_sound2d(world, tune, .7 * max(.001, settings.now.loud))
        self.click, self.coins = unreal.load_asset("/Game/Kit/Sounds/Dry"), unreal.load_asset("/Game/Kit/Sounds/Coins")
        self.chime = unreal.load_asset("/Game/Kit/Sounds/Take")

    def show(self, name, on):
        if self.shown.get(name) != on and name in self.parts:
            self.shown[name] = on
            self.parts[name].set_actor_hidden_in_game(not on)

    def picture(self, name):
        if name not in self.textures:
            self.textures[name] = unreal.load_asset("/Game/Kit/Menu/" + name)
            if not self.textures[name]:                                # it is left out below, so say so
                unreal.log_error("The menu has no picture " + name)
        return self.textures[name]

    def keep(self):
        os.makedirs(os.path.dirname(SAVE), exist_ok=True)
        with open(SAVE, "w") as f:
            json.dump(self.kept, f)

    def now(self):
        k = self.kept
        mine = self.trip.kept
        if self.screen == "stash":
            shown = ML.stash(self.screens, mine, self.trip.stashed(), self.page, self.above)
        elif self.screen == "traders":
            shown = ML.traders(self.screens, mine, self.above)
        elif self.screen == "factions":
            shown = ML.faction(self.screens, mine, self.above)
        elif self.screen == "settings":
            shown = ML.setting(self.screens, settings.now, self.binding, self.paused)
        elif self.screen == "graphics":
            shown = ML.graphics(self.screens, settings.now, self.paused, self.rate)
        elif self.screen == "pause":
            shown = self.screens["pause/" + ("a" if self.above else "b")]
        elif self.screen in ("leave_trip", "leave_game"):
            shown = self.screens[self.screen.replace("_", "/")]
        elif self.screen == "loadout":
            shown = ML.loadout(self.screens, G.ORDER, mine["guns"], mine["kit"], self.above)
        elif self.screen == "delvers":
            shown = ML.delvers(self.screens, self.trip, self.look, k["main"], self.above)   # (nobody changes places half way through a trip)
        elif self.screen == "together":
            shown = ML.together(self.screens, self.was_there or self.together.shown())
        elif self.screen == "perks":
            shown = ML.lessons(self.screens, self.trip, self.look, self.above)
        else:
            shown = self.screens[ML.state(self.screen, self.look if self.screen == "choose" else k["who"], k["taken"], self.sel)]
        if self.paused:
            return shown
        shown = ML.yours(self.screens, self.screen, shown, G.ORDER, mine, k["who"])
        if self.screen == "main":
            q, cards = self.trip.person(k["who"]), shown["cards"]
            cards += ML.figure(self.screens, P.level(q["xp"])[0], 530., 832.) + ML.figure(self.screens, P.points(q), 785., 832.)
            if k["who"] not in ML.WHO:
                cards.append(ML.big(self.screens, k["who"], 432., 752., True))
        return shown

    def show_first(self, screen):
        """Opened by somebody in the square, on their business."""
        self.do("go:" + screen)
        self.dirty = True

    def own(self):
        """The Delvers that are yours: your first, and any you have hired."""
        return {self.kept["own"] or "baker"} | set(self.trip.kept["delvers"])

    # ---- every frame
    def tick(self, dt, down, dx, dy):
        """Returns "stay", "close" (carry on where you are), "deploy", "menu" (the whole menu), "home" (back to the square, the trip forgotten) or "exit"."""
        self.frames, self.since = self.frames + 1, self.since + dt
        if self.since >= .5:                                           # how fast it is going, twice a second, for the graphics screen
            self.rate, self.frames, self.since = round(self.frames / self.since), 0, 0.
            self.dirty = self.dirty or self.screen == "graphics"
        dt = min(dt, .1)
        self.clock += dt
        self.measure()
        if not self.view:
            return "stay"
        if self.binding:
            self.listen(down)
            self.draw([])
            return "stay"
        if self.screen == "together":                                  # others come and go, and an address is being typed
            self.together.type(down)
            there = self.together.shown()
            if there != self.was_there:
                self.was_there, self.dirty = there, True
        wide = self.view[0] / 2.
        if dx or dy:
            self.key_on = False
        self.x, self.y = max(-wide, min(wide, self.x + dx * SPEED / 900.)), max(-.5, min(.5, self.y + dy * SPEED / 900.))
        now = self.now()
        spots = now["spots"]
        boxes = [ML.on_screen(*s[1:], self.view[0]) for s in spots]
        press = {n: down(*k) for n, k in (("click", ("LeftMouseButton",)), ("next", ("Down", "Right", "S", "D")), ("back", ("Up", "Left", "W", "A")), ("go", ("Enter", "SpaceBar")), ("shut", ("M",)))}
        press["esc"] = settings.pausing(down)
        hit = {n: v and not (self.was is True or self.was.get(n)) for n, v in press.items()}
        self.was = press                                               # (nothing counts until it has been let go of once: the click that starts Play isn't yours)
        if hit["next"] or hit["back"]:
            self.over = (self.over + (1 if hit["next"] else -1)) % len(spots) if self.key_on or self.over >= 0 else 0
            self.key_on = True
            self.x, self.y = boxes[self.over][0], boxes[self.over][1]
        elif not self.key_on:
            inside = [i for i, (x, y, w, h) in enumerate(boxes) if abs(self.x - x) < w / 2. and abs(self.y - y) < h / 2.]
            self.over = inside[-1] if inside else -1
        if hit["shut"] and (self.kept["own"] or self.paused):
            return "close"
        if hit["esc"]:
            if self.screen == ("pause" if self.paused else "main"):
                return "close"
            if self.kept["own"] or self.paused:                        # (the first time, you have to choose somebody)
                self.do("go:settings" if self.screen == "graphics" and not self.paused else "go:main")
                self.over, self.dirty = -1, True
                now = self.now()
                spots = now["spots"]
                boxes = [ML.on_screen(*s[1:], self.view[0]) for s in spots]
        if self.screen == "together" and self.together.mode == "off" and hit["go"] and not 0 <= self.over < len(spots):   # Enter, once you have typed it
            self.do("net:join")
        elif (hit["click"] or hit["go"]) and 0 <= self.over < len(spots):
            if self.click:
                S.play_sound2d(self.world, self.click, .5 * settings.now.loud, 1.2)
            out = self.do(spots[self.over][0])
            if out != "stay":
                return out
            self.over, self.dirty = -1, True
        self.draw(boxes)
        self.people(dt)
        return "stay"

    def do(self, act):
        what, _, which = act.partition(":")
        k = self.kept
        if what == "go":
            if {which, self.screen} != {"perks", "delvers"} or self.look != "new" and not self.trip.person(self.look):
                self.look = k["who"]                                   # (between those two you go on looking at the same one)
            self.screen, self.page = "pause" if self.paused and which == "main" else which, 0
            if which == "together":
                if not self.together:
                    self.screen = "main"
                else:
                    self.together.held, self.was_there = None, None
        elif what == "net":
            self.together.press(which)
            self.was_there = None
            return "stay"
        elif what == "pick":
            self.look = which
        elif what == "choose":
            k["own"] = k["who"] = k["main"] = self.look
            self.trip.kept["delvers"].setdefault(self.look, [0, 0])
            self.screen = "main"
        elif what == "hire":
            if self.above and self.trip.hire(self.look) and self.coins:
                S.play_sound2d(self.world, self.coins, .7 * settings.now.loud, 1.)
            return "stay"
        elif what == "send":
            if not self.above:
                return "stay"
            if self.look in ML.WHO:
                k["main"] = self.look
            k["who"], self.screen = self.look, "main"
        elif what == "main":
            if not self.above or self.look not in self.own():
                return "stay"
            k["main"] = k["who"] = self.look
        elif what == "recruit":
            who = self.above and self.trip.take_on()
            self.look = who or self.look
            return "stay"
        elif what == "sack":
            if self.above and self.trip.let_go(self.look):
                self.look = k["main"]
                k["who"] = k["who"] if self.trip.person(k["who"]) else k["main"]
        elif what == "perk":
            if self.above and self.trip.learn(self.look, which) and self.chime:
                S.play_sound2d(self.world, self.chime, .5 * settings.now.loud, 1.4)
            return "stay"
        elif what == "note":
            self.sel = int(which)
        elif what == "take":
            k["taken"][self.sel] = not k["taken"][self.sel]
        elif what == "gun":
            if self.above:
                self.trip.pick(which)
            return "stay"
        elif what in ("lift", "away", "sellall", "buy"):
            if self.above:
                self.trade(what, which)
            return "stay"
        elif what == "wear":
            if self.above:
                self.trip.wear(which)
            return "stay"
        elif what == "give":
            side, _, k = which.partition(":")
            if self.above and self.trip.give(side, factions.ALL[side].wants[int(k)][0]) and self.coins:
                S.play_sound2d(self.world, self.coins, .4 * settings.now.loud, 1.3)
            return "stay"
        elif what == "page":
            self.page = int(which)
            return "stay"
        elif what == "set":
            n, _, by = which.partition(":")
            settings.now.nudge(n, int(by))
            if self.song:
                ambience.turn(self.song, max(.001, settings.now.loud))
            return "stay"
        elif what == "bind":
            self.binding, self.held = which, None
            return "stay"
        elif what == "reset":
            settings.now.back()
            return "stay"
        elif what == "deploy" and self.above and self.together and self.together.on:   # with others you go down when the host says so
            self.do("go:together")
            self.together.press("wait")
            return "stay"
        elif what in ("deploy", "exit", "close", "menu", "home"):
            return what
        if k["own"]:
            self.keep()
        return "stay"

    def trade(self, what, which):
        t = self.trip
        if what == "lift":                                             # what can go on your belt does; anything else is sold
            mine = [q[0] for q in belt.THINGS] + ["Clean bandage"]
            sold = False if which in mine and t.take_out(which) else t.sell(which)
        elif what == "sellall":
            sold = t.sell_all(self.kept["taken"])
        elif what == "away":
            i = next((i for i in belt.MELEE if t.kept["belt"][i]), None) if which == "blade" else int(which)   # (the menu doesn't know which of them you have)
            sold = i is not None and t.put_away(i) and False
        else:
            sold = (t.buy(which) if which in ("bandage", "pack") else t.buy_belt({"medkit": belt.MEDKIT, "tonic": belt.TONIC, "key": belt.KEY}[which])) == "bought"
        if sold and self.coins:
            S.play_sound2d(self.world, self.coins, .7 * settings.now.loud, 1.)

    def listen(self, down):
        """Waits for the key you want. Esc, Enter, or the left mouse button, leaves it as it was."""
        now = {k for k in settings.ORDER if down(k)}
        out = down("Escape") or down("Enter") or down("LeftMouseButton")
        if self.held is None:
            self.held, self.let = now, not out
            return
        new = now - self.held
        self.held &= now
        self.let = self.let or not out
        if new or out and self.let:
            if new:
                settings.now.bind(self.binding, sorted(new)[0])
            self.binding, self.dirty, self.was = None, True, True

    def measure(self):
        w, h = self.pc.get_viewport_size()
        if w < 8 or h < 8 or (self.view and self.view[2] == (w, h)):
            return
        self.settle += 1
        if self.settle < 4:                                            # let the camera arrive first
            return
        tall, p = math.tan(math.radians(ML.SEE / 2.)) * h / w, self.pc.deproject_screen_position_to_world(w / 2., 0.)
        if p:
            r = self.cam.get_camera_rotation()
            lift, on = p[1].dot(unreal.MathLibrary.get_up_vector(r)), p[1].dot(unreal.MathLibrary.get_forward_vector(r))
            if on > .01 and .05 < lift / on < 2.:
                tall = lift / on
        self.view, self.settle, self.dirty, self.placed = (float(w) / h, tall, (w, h)), 0, True, {}

    def card(self, name, box):
        high = 2. * SCREEN * self.view[1]
        place = tuple(round(v * high, 4) for v in box)
        if self.placed.get(name) != place:
            self.placed[name] = place
            a = self.parts[name]
            a.set_actor_relative_location(V(SCREEN, place[0], place[1]), False, True)
            a.set_actor_scale3d(V(1., place[2] / 100. * self.size, place[3] / 100. * self.size))
        self.show(name, True)

    def draw(self, boxes):
        if self.dirty:
            self.dirty, cards = False, self.now()["cards"]
            for i in range(CARDS):
                n = "Card%d" % i
                if i >= len(cards) or not self.picture(cards[i][0]):
                    self.show(n, False)
                    continue
                self.ink[n].set_texture_parameter_value("Picture", self.picture(cards[i][0]))
                self.card(n, ML.on_screen(*cards[i][1:], self.view[0]))
        if 0 <= self.over < len(boxes):
            self.card("CardGlow", boxes[self.over])
        else:
            self.show("CardGlow", False)
        s = .042
        self.card("CardPointer", (self.x + s * .42, self.y - s * .44, s, s))

    def people(self, dt):
        """Who is standing there, which way they face, and who is lit. The one you point at steps forward."""
        spots = ML.STAND[self.screen]
        who = list(ML.WHO) if self.screen == "choose" else [self.look if self.screen == "delvers" else self.kept["who"]]
        for i, body in enumerate(ML.WHO):
            for n in ("Man%d" % i, "Key%d" % i):
                self.show(n, False) if not spots else None
        yaw = ML.VIEW[self.name][1][1]
        seen = {}
        for side, w in zip(spots, who):
            i = ML.WHO.index(w) if w in ML.WHO else 0
            seen[i] = True
            near = self.screen == "choose" and w == self.look
            self.step[i] += ((38. if near else 0.) - self.step[i]) * min(1., dt * 5.)
            x, y = ML.across(self.name, side, self.step[i])
            # the mannequin faces its own +Y, so it is turned a quarter less to face the camera; each stands a little differently
            self.parts["Man%d" % i].set_actor_location_and_rotation(V(x, y, 0.), R(roll=0., pitch=0., yaw=yaw + 180. - 90. + (-16., 0., 14.)[i]), False, True)
            self.show("Man%d" % i, True)
            lit = w in ML.WHO and (self.screen != "choose" or near)
            self.parts["Key%d" % i].set_actor_location(V(*ML.key(self.name, side, self.step[i])), False, True)
            self.show("Key%d" % i, lit)
            if len(spots) == 1 or near:
                self.parts["Rim"].set_actor_location(V(*ML.rim(self.name, side)), False, True)
        for i in range(3):
            if i not in seen:
                self.show("Man%d" % i, False)
                self.show("Key%d" % i, False)
        self.show("Rim", bool(spots))

    def close(self):
        for n in self.parts:
            self.shown.pop(n, None)
            self.show(n, False)
        if self.song:
            ambience.turn(self.song, 0., 1.5)
        if not self.paused:
            self.pc.set_view_target_with_blend(self.pawn, 0.)
