"""Unreal runs this whenever the project opens. It builds Lantern Row if it isn't there yet, and lets you walk it:
while you are playing in the editor it turns the keyboard and mouse into movement. This stands in for the C++ player,
so it only works in the editor, not in a packaged game."""
import hashlib
import os
import traceback

import unreal

MAP = "/Game/Maps/Surface"  # opened first; the lift at the foot of The Delve goes down to LanternRow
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


KEYS = {n: key(n) for n in ("W", "A", "S", "D", "Up", "Down", "Left", "Right", "LeftShift", "LeftControl", "C", "SpaceBar", "R", "F", "T", "LeftMouseButton", "RightMouseButton", "M", "Enter", "Q", "X", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine")}


def fingerprint():
    h = hashlib.md5()
    for f in (os.path.join(ROOT, "Art", "lantern_row.tsv"), os.path.join(ROOT, "Art", "surface.tsv"), os.path.join(ROOT, "Content", "Python", "build_lantern_row.py"), os.path.join(ROOT, "Content", "Python", "hud_layout.py"), os.path.join(ROOT, "Content", "Python", "menu_layout.py"), os.path.join(ROOT, "Content", "Python", "guns.py")):
        with open(f, "rb") as g:
            h.update(g.read())
    for d in ("Meshes", "Textures", "Weapons", "Held", "Hud", "Sounds", "Menu"):
        for f in sorted(os.listdir(os.path.join(ROOT, "Art", d))):
            if not os.path.isfile(os.path.join(ROOT, "Art", d, f)):
                continue
            with open(os.path.join(ROOT, "Art", d, f), "rb") as g:  # contents, not size: a flipped face doesn't change the size
                h.update(f.encode() + hashlib.md5(g.read()).digest())
    return h.hexdigest()


def tell(text):
    unreal.EditorDialog.show_message("Delvers", text, unreal.AppMsgType.OK)


def first_open():
    exists, now = unreal.EditorAssetLibrary.does_asset_exist(MAP), fingerprint()
    old = open(STAMP).read() if os.path.exists(STAMP) else ""
    build = not exists
    if exists and old != now:
        build = unreal.EditorDialog.show_message("Delvers", "The map has been updated. Rebuild it now?\n\nAnything you have added yourself is left alone.", unreal.AppMsgType.YES_NO) == unreal.AppReturnType.YES
    if not build:
        if exists:
            unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
        return
    try:
        import build_lantern_row
        build_lantern_row.build()
        os.makedirs(os.path.dirname(STAMP), exist_ok=True)
        with open(STAMP, "w") as f:
            f.write(now)
        tell("Delvers is ready.\n\nPress Play and you get the menu: choose a Delver, then Deploy takes you to Lantern Row. Press M at any time to open or close the menu; close it on the surface to walk round the square and take the lift down yourself. The Works is through the iron gate behind you there, and the cathedral is through the gate at the far end. The lift at the bottom of the pit brings you back up.\n\nClick in the view once if the pointer doesn't move.\n\nMouse to look, WASD to walk, Shift to run, Ctrl or C to crouch, Space to jump, Esc to stop.\n\nLeft mouse to fire, right mouse to aim, R to load, 1 to 9 to change gun, Q for the one you had before, X to look it over, F for your lantern, T to show what each shot did.\n\nIt will look dull or flicker for a few minutes while Unreal prepares its shaders.")
    except Exception:
        text = traceback.format_exc()
        os.makedirs(os.path.dirname(ERRORS), exist_ok=True)
        with open(ERRORS, "w") as f:
            f.write(text)
        unreal.log_error(text)
        tell("The street didn't finish building. Send Claude this:\n\n" + text[-900:] + "\n\nIt is also saved in Saved/LanternRow-error.txt.")


class Walker:
    def __init__(self):
        self.pawn, self.jumping, self.crouching, self.held = None, False, False, None
        self.menu, self.asked = None, False  # asked: the menu has had its turn since you pressed Play

    def setup(self, pawn):
        move = pawn.get_editor_property("character_movement")
        props = move.get_editor_property("nav_agent_props")
        props.set_editor_property("can_crouch", True)
        move.set_editor_property("nav_agent_props", props)
        move.set_editor_property("max_walk_speed_crouched", CROUCH)
        move.set_editor_property("jump_z_velocity", 420.)
        move.set_editor_property("gravity_scale", 1.4)
        move.set_editor_property("air_control", .25)
        pawn.set_editor_property("base_eye_height", 74.)
        self.pawn, self.jumping, self.crouching = pawn, False, False
        self.start, self.riding = pawn.get_actor_location(), 0
        self.held = None
        self.menu_key = True

    def open_menu(self, world, pc, pawn, name):
        """If anything about the menu fails you go straight to walking."""
        self.asked = True
        try:
            import menu
            m = menu.Menu(world, pc, pawn, name)
            self.menu = m if m.ok else None
            if not m.ok:
                unreal.log_warning("No menu in this map yet: rebuild it to get one.")
            elif self.held:
                self.held.stow()
        except Exception:
            self.menu_failed()

    def menu_failed(self):
        unreal.log_error("The menu stopped working. Send Claude this:\n" + traceback.format_exc())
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
                unreal.log_warning("No guns in this map yet: rebuild it to get one.")
        except Exception:
            self.drop()

    def drop(self):
        self.held = False
        unreal.log_error("The guns and the display stopped working. Send Claude this:\n" + traceback.format_exc())

    def tick(self, world, dt):
        pc = unreal.GameplayStatics.get_player_controller(world, 0)
        pawn = pc.get_controlled_pawn() if pc else None
        if not isinstance(pawn, unreal.Character):
            return
        if pawn != self.pawn:
            self.setup(pawn)
            self.menu = None
        if pawn.get_actor_location().z < -1650.:  # fell through something: back to the start
            pawn.set_actor_location(self.start, False, True)
        name = str(unreal.GameplayStatics.get_current_level_name(world, True))
        down = lambda *names: any(pc.is_input_key_down(KEYS[n]) for n in names)
        m = down("M")
        if not self.asked or (m and not self.menu_key and not self.menu):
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
                self.menu_failed()
            return
        self.menu_key = m
        if name in LIFTS:
            (x, y, z), there = LIFTS[name]
            at = pawn.get_actor_location()
            inside = abs(at.x - x) < 115. and abs(at.y - y) < 115. and abs(at.z - z) < 220.
            self.riding = self.riding + 1 if inside else 0
            if self.riding == 40:  # stand in the cage for a moment and it takes you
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
                self.drop()
        look = unreal.Rotator(roll=0., pitch=max(-85., min(85., pitch + dy * 2.5 * slow + tilt)), yaw=look.yaw + dx * 2.5 * slow)
        pc.set_control_rotation(look)
        flat = unreal.Rotator(roll=0., pitch=0., yaw=look.yaw)
        if ahead:
            pawn.add_movement_input(unreal.MathLibrary.get_forward_vector(flat), float(ahead))
        if side:
            pawn.add_movement_input(unreal.MathLibrary.get_right_vector(flat), float(side))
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
        unreal.log_error("Walking stopped working. Send Claude this:\n" + traceback.format_exc())


if unreal.is_editor() and "-run=" not in unreal.SystemLibrary.get_command_line().lower():
    unreal.register_slate_post_tick_callback(tick)
