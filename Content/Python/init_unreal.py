"""Unreal runs this whenever the project opens. It builds Lantern Row if it isn't there yet, and lets you walk it:
while you are playing in the editor it turns the keyboard and mouse into movement. This stands in for the C++ player,
so it only works in the editor, not in a packaged game."""
import hashlib
import math
import os
import traceback

import unreal

MAP = "/Game/Maps/Surface"  # opened first; the lift at the foot of The Delve goes down to LanternRow
MENU_FIRST = ("Surface",)  # maps where the menu opens by itself when you press Play. M opens it anywhere
CAGE = {"Surface": -544., "LanternRow": -784.}  # how high the lift's floor is in each map
#       in this map, standing here (cm), takes you there
LIFTS = {"Surface": ((3220., 400., -560.), "/Game/Maps/LanternRow"), "LanternRow": ((-8200., 800., -800.), "/Game/Maps/Surface")}
ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
STAMP = os.path.join(ROOT, "Saved", "LanternRow.built")
ERRORS = os.path.join(ROOT, "Saved", "LanternRow-error.txt")
WALK, SPRINT, CROUCH = 340., 600., 170.  # cm per second


def key(name):
    k = unreal.Key()
    k.import_text(name)
    return k


KEYS = {n: key(n) for n in ("W", "A", "S", "D", "Up", "Down", "Left", "Right", "LeftShift", "LeftControl", "C", "SpaceBar", "R", "F", "T", "LeftMouseButton", "RightMouseButton", "M", "U", "Enter", "Q", "X", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine")}


def fingerprint():
    h = hashlib.md5()
    for f in (os.path.join(ROOT, "Art", "lantern_row.tsv"), os.path.join(ROOT, "Art", "surface.tsv"), os.path.join(ROOT, "Content", "Python", "build_lantern_row.py"), os.path.join(ROOT, "Content", "Python", "hud_layout.py"), os.path.join(ROOT, "Content", "Python", "menu_layout.py"), os.path.join(ROOT, "Content", "Python", "guns.py")):
        with open(f, "rb") as g:
            h.update(g.read())
    for d in ("Meshes", "Textures", "Weapons", "Held", "Hud", "Sounds", "Menu", "MySounds"):
        if not os.path.isdir(os.path.join(ROOT, "Art", d)):
            continue
        for f in sorted(os.listdir(os.path.join(ROOT, "Art", d))):
            if not os.path.isfile(os.path.join(ROOT, "Art", d, f)):
                continue
            with open(os.path.join(ROOT, "Art", d, f), "rb") as g:  # contents, not size: a flipped face doesn't change the size
                h.update(f.encode() + hashlib.md5(g.read()).digest())
    return h.hexdigest()


def tell(text):
    unreal.EditorDialog.show_message("Delvers", text, unreal.AppMsgType.OK)


def report(*what):
    """Adds to the file you can send me."""
    text = "\n\n".join(what)
    os.makedirs(os.path.dirname(ERRORS), exist_ok=True)
    with open(ERRORS, "a") as f:
        f.write("Unreal " + unreal.SystemLibrary.get_engine_version() + "\n" + text + "\n\n")
    unreal.log_error(text)
    return text


def on_screen(world, text):
    """Says it in the game itself, where you will see it."""
    unreal.SystemLibrary.print_string(world, "DELVERS: " + text, True, True, unreal.LinearColor(1, .45, .2, 1), 25.)


def first_open():
    exists, now = all(unreal.EditorAssetLibrary.does_asset_exist(m) for m in (MAP, "/Game/Maps/LanternRow")), fingerprint()
    old = open(STAMP).read() if os.path.exists(STAMP) else ""
    build = not exists
    if exists and old != now:
        tell("The map has been updated, so it will rebuild now. Only what changed is brought in again.\n\nAnything you have added yourself is left alone.")
        build = True
    if not build:
        if exists:
            unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
        return
    try:
        import build_lantern_row
        build_lantern_row.build()
        os.makedirs(os.path.dirname(STAMP), exist_ok=True)
        wrong = build_lantern_row.WRONG
        if wrong:  # no stamp, so it tries again next time
            text = report("The build finished, but these parts failed.", *wrong)
            tell("You can press Play and walk round, but part of the game is missing:\n\n" + "\n".join("- " + w.split("\n")[0] for w in wrong) + "\n\nSend Claude this file from the project folder:\nSaved/LanternRow-error.txt\n\n" + text[-600:])
            unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
            return
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
        with open(STAMP, "w") as f:
            f.write(now)
        if os.path.exists(ERRORS):
            os.remove(ERRORS)
        tell("Delvers is ready.\n\nPress Play and the menu opens in the square: choose a Delver, then Deploy takes you straight underground. Or press M to close it and walk: go down the stone stair in the middle of the square to the lift at the bottom, and stand in it. It brings you out at the bottom of the pit. Stand in it again to come back up.\n\nClick in the view once if the pointer doesn't move.\n\nMouse to look, WASD to walk, Shift to run, Ctrl or C to crouch, Space to jump, Esc to stop.\n\nLeft mouse to fire, right mouse to aim, R to load, 1 to 9 to change gun, Q for the one you had before, X to look it over, F for your lantern, U if you get stuck, T to show what each shot did.\n\nIt will look dull or flicker for a few minutes while Unreal prepares its shaders.")
    except Exception:
        text = report("The build stopped.", traceback.format_exc())
        tell("NOT FINISHED. The street didn't finish building. Send Claude this:\n\n" + text[-900:] + "\n\nIt is also saved in Saved/LanternRow-error.txt.")


class Trail:
    """Remembers where you have just been, so that if you get wedged you can be put back there."""
    def __init__(self):
        self.spots, self.at, self.tries, self.hung = [], None, {}, 0.

    def tick(self, dt, at, way, falling):
        """at: where you are (cm). way: which way you are trying to go (degrees), or None. Returns somewhere to put you if you are stuck."""
        far = lambda a, b: math.dist(a, b)
        if self.at is None or far(at, self.at) > 22.:
            self.at, self.tries, self.hung = at, {}, 0.
            if not falling and (not self.spots or far(at, self.spots[-1]) > 70.):
                self.spots = (self.spots + [at])[-12:]
            return None
        if way is not None:
            q = int(((way % 360.) + 45.) // 90.) % 4
            self.tries[q] = self.tries.get(q, 0.) + dt
        self.hung = self.hung + dt if falling else 0.
        # Walking into a wall is only one way. Stuck is trying three different ways and going nowhere, or hanging in the air.
        if sum(t > .3 for t in self.tries.values()) >= 3 or self.hung > 1.:
            return self.back()
        return None

    def back(self):
        while self.spots:
            s = self.spots.pop()
            if self.at is None or math.dist(s, self.at) > 60.:
                self.at, self.tries, self.hung = None, {}, 0.
                return s
        return None


class Walker:
    def __init__(self):
        self.pawn, self.jumping, self.crouching, self.held = None, False, False, None
        self.wrong_body, self.rode, self.wait = 0, False, False  # rode: you left the last map in the lift; wait: step out before it will take you again
        self.menu, self.asked = None, False  # asked: the menu has had its turn since you pressed Play

    def setup(self, pawn, pc):
        move = pawn.get_editor_property("character_movement")
        props = move.get_editor_property("nav_agent_props")
        props.set_editor_property("can_crouch", True)
        move.set_editor_property("nav_agent_props", props)
        move.set_editor_property("max_walk_speed_crouched", CROUCH)
        move.set_editor_property("jump_z_velocity", 420.)
        move.set_editor_property("gravity_scale", 1.4)
        move.set_editor_property("air_control", .25)
        move.set_editor_property("max_step_height", 52.)               # kerbs, stairs, and into the lift
        move.set_walkable_floor_angle(52.)
        pawn.set_editor_property("base_eye_height", 74.)
        pawn.capsule_component.set_capsule_size(29., 88.)              # Unreal's is 34 across the shoulders, which catches in doorways
        self.trail, self.u = Trail(), False
        self.pawn, self.jumping, self.crouching = pawn, False, False
        self.start, self.riding = pawn.get_actor_location(), 0
        name = str(unreal.GameplayStatics.get_current_level_name(pawn, True))
        self.wait = False
        if self.rode and name in LIFTS:  # come out where the lift does, facing the way out
            (x, y, _), _ = LIFTS[name]
            pawn.set_actor_location(unreal.Vector(x, y, CAGE[name] + 96.), False, True)
            pc.set_control_rotation(unreal.Rotator(roll=0., pitch=0., yaw=180.))
            self.wait = True
        self.rode = False
        self.held = None
        self.menu_key = True
        for tag in ("Held", "Menu"):  # your gun, the display and the menu's people are never solid
            for a in unreal.GameplayStatics.get_all_actors_with_tag(pawn, tag):
                a.set_actor_enable_collision(False)

    def open_menu(self, world, pc, pawn, name):
        """If anything about the menu fails you go straight to walking."""
        self.asked = True
        try:
            import menu
            m = menu.Menu(world, pc, pawn, name)
            self.menu = m if m.ok else None
            if not m.ok:
                on_screen(world, "no menu in this map, because the build didn't finish. Send Claude Saved/LanternRow-error.txt")
            elif self.held:
                self.held.stow()
        except Exception:
            self.menu_failed(world)

    def menu_failed(self, world):
        why = report("The menu stopped working.", traceback.format_exc())
        on_screen(world, "the menu broke, so you are straight into the game. Send Claude Saved/LanternRow-error.txt (" + why.strip().split("\n")[-1][:140] + ")")
        try:
            self.menu.close()
        except Exception:
            pass
        self.menu = None

    def hold(self, world, pc, pawn, name):
        """Picks up your guns. If anything about it fails you can still walk."""
        try:
            import held
            h = held.Held(world, pc, pawn)
            if name in LIFTS:
                h.exit = LIFTS[name][0]
            self.held = h if h.ok else False
            if not h.ok:
                on_screen(world, "no guns in this map, because the build didn't finish. Send Claude Saved/LanternRow-error.txt")
        except Exception:
            self.drop(world)

    def drop(self, world):
        self.held = False
        why = report("The guns and the display stopped working.", traceback.format_exc())
        on_screen(world, "the guns broke, but you can still walk. Send Claude Saved/LanternRow-error.txt (" + why.strip().split("\n")[-1][:140] + ")")

    def tick(self, world, dt):
        pc = unreal.GameplayStatics.get_player_controller(world, 0)
        pawn = pc.get_controlled_pawn() if pc else None
        if not isinstance(pawn, unreal.Character):
            self.wrong_body += 1
            if pawn and self.wrong_body == 30:  # half a second in and still not a person: the map's player was never set
                other = unreal.GameplayStatics.get_all_actors_with_tag(world, "Spare")
                if other:
                    other[0].set_actor_location(pawn.get_actor_location(), False, True)
                    pc.possess(other[0])
                else:
                    on_screen(world, "this map wasn't finished, so you can only fly. Stop, close Unreal and open the project again. If it still happens send Claude Saved/LanternRow-error.txt")
            return
        self.wrong_body = 0
        if pawn != self.pawn:
            self.setup(pawn, pc)
            self.menu = None
        if pawn.get_actor_location().z < -1650.:  # fell through something: back to the start
            pawn.set_actor_location(self.start, False, True)
        name = str(unreal.GameplayStatics.get_current_level_name(world, True))
        down = lambda *names: any(pc.is_input_key_down(KEYS[n]) for n in names)
        m = down("M")
        if (not self.asked and name in MENU_FIRST) or (m and not self.menu_key and not self.menu):
            self.menu_key = True
            self.open_menu(world, pc, pawn, name)
        if self.menu:
            dx, dy = pc.get_input_mouse_delta()
            try:
                out = self.menu.tick(dt, down, dx, dy)
                if out != "stay":
                    self.menu.close()
                    self.menu, self.menu_key = None, True
                    if self.held:
                        self.held.draw()
                    if out == "exit":
                        unreal.SystemLibrary.quit_game(world, pc, unreal.QuitPreference.QUIT, False)
                    elif out == "deploy" and name == "Surface":
                        unreal.GameplayStatics.open_level(world, LIFTS["Surface"][1])
            except Exception:
                self.menu_failed(world)
            return
        self.menu_key = m
        if name in LIFTS:
            (x, y, z), there = LIFTS[name]
            at = pawn.get_actor_location()
            inside = abs(at.x - x) < 115. and abs(at.y - y) < 115. and abs(at.z - z) < 220.
            self.wait = self.wait and inside
            self.riding = self.riding + dt if inside and not self.wait else 0.
            if inside and not self.wait and self.riding == dt:
                unreal.SystemLibrary.print_string(world, "The lift is going " + ("down" if name == "Surface" else "up") + ". Step out to stay.", True, False, unreal.LinearColor(1, .8, .5, 1), 2.)
            if self.riding > 1.6:  # stand in the cage for a moment and it takes you
                self.rode, self.riding = True, 0.
                unreal.GameplayStatics.open_level(world, there)
                return
        dx, dy = pc.get_input_mouse_delta()
        look = pc.get_control_rotation()
        pitch = (look.pitch + 180.) % 360. - 180.
        slow, tilt = 1., 0.
        ahead, side = down("W", "Up") - down("S", "Down"), down("D", "Right") - down("A", "Left")
        crouch = down("LeftControl", "C")
        if self.held is None:
            self.hold(world, pc, pawn, name)
        aiming = bool(self.held) and self.held.aim > .5
        sprint = down("LeftShift") and ahead > 0 and not crouch and not (self.held and (aiming or self.held.load is not None))
        if self.held:
            slow = 1. - .5 * self.held.aim
            try:
                tilt = self.held.tick(pc, dt, down, dx, dy, bool(ahead or side), sprint, crouch)
            except Exception:
                self.drop(world)
        look = unreal.Rotator(roll=0., pitch=max(-85., min(85., pitch + dy * 2.5 * slow + tilt)), yaw=look.yaw + dx * 2.5 * slow)
        pc.set_control_rotation(look)
        flat = unreal.Rotator(roll=0., pitch=0., yaw=look.yaw)
        if ahead:
            pawn.add_movement_input(unreal.MathLibrary.get_forward_vector(flat), float(ahead))
        if side:
            pawn.add_movement_input(unreal.MathLibrary.get_right_vector(flat), float(side))
        p, u = pawn.get_actor_location(), down("U")
        way = look.yaw + math.degrees(math.atan2(side, ahead)) if ahead or side else None
        to = self.trail.tick(dt, (p.x, p.y, p.z), way, pawn.get_editor_property("character_movement").is_falling())
        if u and not self.u:
            to = self.trail.back() or (self.start.x, self.start.y, self.start.z)
        self.u = u
        if to:
            pawn.set_actor_location(unreal.Vector(to[0], to[1], to[2] + 4.), False, True)
        if crouch != self.crouching:
            pawn.crouch() if crouch else pawn.un_crouch()
            self.crouching = crouch
        pawn.get_editor_property("character_movement").set_editor_property("max_walk_speed", SPRINT if sprint else WALK * (.55 if aiming else 1.))
        jump = down("SpaceBar")
        if jump != self.jumping:
            pawn.jump() if jump else pawn.stop_jumping()
            self.jumping = jump


walker, state = Walker(), {"opened": False, "busy": False, "broken": False}


def tick(dt):
    if state["busy"]:
        return  # a progress bar or message box is up
    if not state["opened"]:
        if unreal.AssetRegistryHelpers.get_asset_registry().is_loading_assets():
            return
        state["opened"] = state["busy"] = True
        try:
            first_open()
        finally:
            state["busy"] = False
        return
    if state["broken"]:
        return
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    if not world:
        walker.pawn, walker.menu = None, None
        state["away"] = state.get("away", 0) + 1
        if state["away"] > 20:  # really stopped, not just between two maps
            walker.asked = False
        return
    state["away"] = 0
    try:
        walker.tick(world, dt)
    except Exception:
        state["broken"] = True  # say it once, not sixty times a second
        why = report("Walking stopped working.", traceback.format_exc())
        on_screen(world, "walking broke. Send Claude Saved/LanternRow-error.txt (" + why.strip().split("\n")[-1][:140] + ")")


if unreal.is_editor() and "-run=" not in unreal.SystemLibrary.get_command_line().lower():
    unreal.register_slate_post_tick_callback(tick)
