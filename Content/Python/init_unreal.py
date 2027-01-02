"""Unreal runs this whenever the project opens. It builds Lantern Row if it isn't there yet, and lets you walk it:
while you are playing in the editor it turns the keyboard and mouse into movement. This stands in for the C++ player,
so it only works in the editor, not in a packaged game."""
import math
import os
import random
import traceback

import unreal

import ambience
import arrivals
import cave_life
import lamps
import wading
import crowd
import districts
import ease
import speed
import guns as G
import hud_layout as HL
import kept
import mates
import together
import tuning as settings

MAP = "/Game/Maps/Surface"  # opened first; the lift at the foot of The Delve goes down to LanternRow
MENU_FIRST = ("Surface",)  # maps where the menu opens by itself when you press Play. M opens it anywhere
CAGE = {"Surface": -544., "LanternRow": -784.}  # how high the lift's floor is in each map
#       in this map, standing here (cm), takes you there
LIFTS = {"Surface": ((3220., 400., -560.), "/Game/Maps/LanternRow"), "LanternRow": ((-8200., 800., -800.), "/Game/Maps/Surface")}
ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
MADE = os.path.join(ROOT, "Content", "Data", "made.txt")  # which version the pictures, models and maps on this computer were made by. It goes into the .exe, and Scripts/get_ready.bat reads it too
STAMP = os.path.join(ROOT, "Saved", "LanternRow.built")
ERRORS = os.path.join(ROOT, "Saved", "LanternRow-error.txt")
MORE = os.path.join(ROOT, "Saved", "More.txt")  # there while the models are only partly in, and Unreal has to be started again
VERSION = 134  # goes up with every download, and is shown when you press Play, so we both know which one you have
WALK, SPRINT, CROUCH = 340., 600., 170.  # cm per second


def key(name):
    k = unreal.Key()
    k.import_text(name)
    return k


FITTED = []  # whether the upscalers have been looked for
FOUND, SENT = {}, {}  # how Unreal had each graphics setting before you changed it here, and what it was last told
settings.now = settings.Settings(kept.file(ROOT, "Settings.json"))
KEYS = {n: key(n) for n in ("W", "A", "S", "D", "Up", "Down", "Left", "Right", "LeftShift", "LeftControl", "C", "SpaceBar", "R", "F", "T", "LeftMouseButton", "RightMouseButton", "M", "Escape", "P", "U", "Enter", "Q", "X", "E", "H", "V", "J", "F7", "Tab", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Zero", "B", "G", "I", "K", "L", "N", "O", "P", "Y", "Z", "LeftAlt", "CapsLock", "MiddleMouseButton", "ThumbMouseButton", "ThumbMouseButton2", together.RUB, *together.TYPED)}


def fingerprint():
    """What this version would build, in a few letters. build_lantern_row.py works it out."""
    import build_lantern_row
    return build_lantern_row.fingerprint()


def go_on():
    """Memory ran low while the models were coming in. Started by Scripts/get_ready.bat it closes Unreal, and that opens it again."""
    with open(MORE, "w") as f:
        f.write("more\n")
    if os.environ.get("DELVERS_BAT"):
        unreal.SystemLibrary.quit_editor()
    else:
        tell("NOT FINISHED YET, but nothing is wrong. Unreal is running low on memory, so it is time to start it afresh.\n\nPress OK, close Unreal and open Delvers.uproject again. It carries on where it stopped. This can happen a few times.")


def tell(text):
    unreal.EditorDialog.show_message("Delvers", text, unreal.AppMsgType.OK)


def report(*what):
    """Adds to the file you can send me."""
    text = "\n\n".join(what)
    os.makedirs(os.path.dirname(ERRORS), exist_ok=True)
    with open(ERRORS, "a") as f:
        f.write("Delvers version %d, Unreal " % VERSION + unreal.SystemLibrary.get_engine_version() + "\n" + text + "\n\n")
    unreal.log_error(text)
    return text


def made(how=None):
    """Writes down that everything was made by this version (how: "" or "unfinished"), or with nothing given reads what it says: (version, or 0 for never, whether all of it came out)."""
    if how is not None:
        os.makedirs(os.path.dirname(MADE), exist_ok=True)
        with open(MADE, "w") as f:
            f.write(("%d %s" % (VERSION, how)).strip() + "\n")
    try:
        with open(MADE) as f:
            q = f.read().split()
        return int(q[0]), len(q) == 1
    except (OSError, ValueError, IndexError):
        return 0, False


def stale():
    """What to say if the pictures and maps are not this version's, or None. New code with old pictures runs, but with bits missing and the wrong words on the prompts."""
    n, whole = made()
    if n != VERSION:
        return "the game is version %d but its pictures and maps are %s, so things will be missing or wrong. Close this, open Delvers.uproject, wait for \"Delvers is ready\", close Unreal and start again (for the .exe, make it again)" % (VERSION, "version %d" % n if n else "older")
    return None if whole else "some of the pictures or models could not be made on this computer. Send Claude Saved/LanternRow-error.txt from the project folder"


def on_screen(world, text):
    """Says it in the game itself, where you will see it."""
    unreal.SystemLibrary.print_string(world, "DELVERS: " + text, True, True, unreal.LinearColor(1, .45, .2, 1), 25.)


def newer_inside():
    """A download copied in whole, so it sits in a folder inside this one and nothing was replaced: (folder, its version), or None."""
    for d in sorted(os.listdir(ROOT)):
        f = os.path.join(ROOT, d, "Content", "Python", "init_unreal.py")
        if os.path.isfile(os.path.join(ROOT, d, "Delvers.uproject")) and os.path.isfile(f):
            with open(f, encoding="utf-8") as g:
                n = [int(l.split("=")[1].split("#")[0]) for l in g if l.startswith("VERSION =")]
            if n and n[0] > VERSION:
                return d, n[0]
    return None


def behind():
    """If this folder comes from GitHub Desktop: what stops you having the newest version, in words, or None. It only reads what Desktop has already written down."""
    git = os.path.join(ROOT, ".git")
    def ref(name):
        f = os.path.join(git, *name.split("/"))
        if os.path.isfile(f):
            with open(f) as g:
                return g.read().strip()
        f = os.path.join(git, "packed-refs")
        if os.path.isfile(f):
            with open(f) as g:
                for line in g:
                    if line.strip().endswith(" " + name):
                        return line.split()[0]
        return None
    try:
        on = ref("HEAD")
        if not on:
            return None
        if on != "ref: refs/heads/cpp":
            return "GitHub Desktop is on another branch, so you won't get new versions. Close Unreal, set Current branch at the top to cpp, then press Fetch origin and Pull origin."
        mine, theirs = ref("refs/heads/cpp"), ref("refs/remotes/origin/cpp")
        if mine and theirs and mine != theirs:
            return "GitHub Desktop has found a newer version but hasn't brought it in. Close Unreal, press Pull origin at the top of GitHub Desktop, then open Delvers again."
    except Exception:
        pass
    return None


def first_open():
    late = behind()
    if late:
        tell("This is version %d.\n\n%s" % (VERSION, late))
    inside = newer_inside()
    if inside:
        tell("This is version %d, but version %d is sitting in a folder inside it:\n\n%s\n\nClose Unreal, open that folder, select everything in it and copy it into the folder above, replacing what is there. Then open Delvers again." % (VERSION, inside[1], inside[0]))
    exists, now = all(unreal.EditorAssetLibrary.does_asset_exist(m) for m in (MAP, "/Game/Maps/LanternRow")), fingerprint()
    old = open(STAMP).read() if os.path.exists(STAMP) else ""
    build = not exists
    if exists and old != now:                                          # no message box here: it used to sit waiting for OK before it began
        build = True
    if not build:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
        if made() != (VERSION, True):                                  # the bat files wait for this version's number
            made("")
            tell("Delvers is ready.\n\nVersion %d needed no new pictures or maps." % VERSION)
        return
    for f in (MADE, MORE):
        if os.path.exists(f):
            os.remove(f)                                               # until it is done, it isn't
    import build_lantern_row                                           # (fingerprint() has already)
    try:
        build_lantern_row.build(afresh=not old)   # delete Saved/LanternRow.built to have everything put down again
        os.makedirs(os.path.dirname(STAMP), exist_ok=True)
        wrong = build_lantern_row.WRONG
        if wrong:  # stamped unfinished, so it tries what failed again next time, and only that
            text = report("The build finished, but these parts failed.", *wrong)
            tell("You can press Play and walk round, but part of the game is missing:\n\n" + "\n".join("- " + w.split("\n")[0] for w in wrong) + "\n\nSend Claude this file from the project folder:\nSaved/LanternRow-error.txt\n\n" + text[-600:])
            unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
            with open(STAMP, "w") as f:
                f.write("unfinished")
            made("unfinished")
            return
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
        with open(STAMP, "w") as f:
            f.write(now)
        made("")
        if os.path.exists(ERRORS):
            os.remove(ERRORS)
        tell("Delvers is ready.\n\nPress Play and the menu opens in the square: choose a Delver, then Deploy takes you straight underground. Loadout is where you pick your two guns. Or press M to close it and walk: people in the square have things they want fetched, the gunsmith's is across from the apothecary, and to go down on foot take the stone stair in the middle of the square to the lift at the bottom and stand in it. It brings you out at the bottom of the pit.\n\nSomething down there hunts by sound: creep, keep to the dark, or shoot it. Hold E to search, hold Tab to see your pack, H to bandage. V is your knife, and it kills anything that hasn't noticed you. 3 throws dynamite, 4 is the medkit, 5 the tonic, J your journal. Keys open what is locked. To get out, press E by the lift or by the barge near the Minster, then stay alive until it comes. Die and you lose what you are carrying.\n\nClick in the view once if the pointer doesn't move.\n\nMouse to look, WASD to walk, Shift to run, Ctrl or C to crouch, Space to jump, Esc for the menu, where you change settings or leave. Shift+F10 also stops Play. The river by the Minster is deep and it runs: WASD swims, get to the steps before your coat pulls you under.\n\nLeft mouse to fire, right mouse to aim, R to load, 1 and 2 for the guns you brought, X to look it over, F for your lantern, U if you get stuck, T to show what each shot did.\n\nIt will look dull or flicker for a few minutes while Unreal prepares its shaders.")
    except build_lantern_row.Pause:
        go_on()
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


class River:
    """Water you can drown in. water.py works out what happens; this carries it out. If it fails you walk on the bottom."""
    SAY = {"tiring": "Your coat is dragging you down. Get out.", "sinking": "You can't keep your head up.", "drowned": "YOU DROWNED"}

    def __init__(self, world, pawn, name):
        import water
        self.world, self.swim = world, water.Swimmer(name)
        self.eyes, self.shade = water.EYES, 0.
        load = lambda n: unreal.load_asset("/Game/Kit/Sounds/" + n) if os.path.exists(os.path.join(ROOT, "Art", "Sounds", n + ".wav")) else None
        self.sounds = {"splash": load("Splash"), "out": load("Splash"), "gasp": load("Gasp")}
        river = load("River") if self.swim.river else None
        self.hum = unreal.GameplayStatics.spawn_sound2d(world, river, .001) if river else None
        self.heard = None

    def floor(self, pawn, x, y, high, low):
        """How high the first solid thing between two heights is, or None."""
        hit = unreal.SystemLibrary.line_trace_single(self.world, unreal.Vector(x, y, high), unreal.Vector(x, y, low), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [pawn], unreal.DrawDebugTrace.NONE, True)
        h = hit.to_tuple() if hit else None
        return h[5].z if h and h[0] else None

    def tick(self, dt, pawn, held, look, ahead, side, dive, start):
        """Returns "swim" while you are in deep water, "back" on the moment you are put back at the start, or None."""
        s, move = self.swim, pawn.get_editor_property("character_movement")
        if not s.river:
            return None
        dt, at = min(dt, .1), pawn.get_actor_location()
        half = pawn.capsule_component.get_scaled_capsule_half_height()
        feet = at.z - half
        loud = .8 * s.loud(at.x, at.y, at.z) * settings.now.loud       # (nobody else may set it, or you hear the river wherever you are)
        if self.hum and loud != self.heard and (self.heard is None or not loud or abs(loud - self.heard) > .008):
            self.heard = loud
            if not ambience.turn(self.hum, max(.001, loud)):
                self.hum = None
        want, ground, step = (0., 0.), None, None
        if s.over(at.x, at.y):
            yaw = math.radians(look.yaw)
            x, y = ahead * math.cos(yaw) - side * math.sin(yaw), ahead * math.sin(yaw) + side * math.cos(yaw)
            far = max(1., math.hypot(x, y))
            want = (x / far, y / far)
            ground = self.floor(pawn, at.x, at.y, feet + 60., feet - 60.)
            if ahead or side:
                step = self.floor(pawn, at.x + want[0] * 48., at.y + want[1] * 48., feet + 70., feet - 60.)
        v, was = pawn.get_velocity(), s.swimming
        go, said = s.tick(dt, at.x, at.y, feet, (v.x, v.y, v.z), ground, step, want, dive)
        for what in said:
            if self.sounds.get(what):
                unreal.GameplayStatics.play_sound2d(self.world, self.sounds[what], (.35 if what == "out" else .8) * settings.now.loud, 1.)
            if what in self.SAY:
                unreal.SystemLibrary.print_string(self.world, self.SAY[what], True, False, unreal.LinearColor(.75, .85, 1., 1.), 4.)
        if held:
            held.wet, held.lungs, held.health = s.swimming, s.air / 14., s.health
            if s.under and held.lit:
                held.lit = False
                held.show("Lamp", False)
        shade = min(1., (2.6 - s.dead) / 1.2) if s.dead > 0. else .62 if s.under else 0.
        shade = self.shade + max(-dt * 2.5, min(dt * 5., shade - self.shade))
        if shade != self.shade:
            self.shade = shade
            unreal.GameplayStatics.get_player_camera_manager(self.world, 0).set_manual_camera_fade(shade, unreal.LinearColor(*((.045, .001, .001) if s.river and s.river.get("slow") else (.004, .010, .012)), 1.), False)
        if "back" in said:
            pawn.set_actor_location(start, False, True)
        if go:
            if not was or move.get_editor_property("movement_mode") != unreal.MovementMode.MOVE_FLYING:
                move.set_movement_mode(unreal.MovementMode.MOVE_FLYING)
            move.set_editor_property("velocity", unreal.Vector(*go))
            return "swim"
        if was:
            move.set_editor_property("velocity", unreal.Vector(0., 0., 0.))
            move.set_movement_mode(unreal.MovementMode.MOVE_FALLING)  # Unreal finds the ground from there
        return "back" if "back" in said else None


class Walker:
    def __init__(self):
        self.city = None                                               # which districts are drawn
        self.crowd = None                                              # who casts a shadow
        self.ease = ease.Ease()                                        # draws fewer dots if it runs slowly, on the main menu too: the whole square is behind it
        self.speed = None                                              # writes down how fast it runs, when you press F7
        self.lit = None                                                # the lights that swell with the ichor
        self.beat = None                                               # the great heart, heard through the tunnels
        self.air = None                                                # what the place sounds like
        self.shallows = None                                           # all the water, and who is in it
        self.pawn, self.jumping, self.crouching, self.held = None, False, False, None
        self.sent, self.begun = False, None                            # sent: you pressed Deploy; begun: where that put you last time
        self.wrong_body, self.rode, self.wait = 0, False, False  # rode: you left the last map in the lift; wait: step out before it will take you again
        self.loop, self.trip = None, None  # the hunt, the loot and the ways out; and what you have to your name, which lasts from map to map
        self.adjusted = None                        # what the Settings screen has been obeyed on
        self.esc = True                                                # it was down a moment ago
        self.together, self.mates = None, None                         # the match you are in, if any (together.py); the others' bodies in this map (mates.py)
        self.lined, self.caged = None, False                           # what you were last told about those who wait to go down; you wait because you stand in the lift
        self.menu, self.asked = None, False  # asked: the menu has had its turn since you pressed Play

    def tidy(self, world, pawn):
        """Unreal's flying camera is a big grey ball to everyone but whoever is flying it, so once you are a person it has to go."""
        for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.DefaultPawn):
            if a != pawn:
                a.set_actor_hidden_in_game(True)
                a.set_actor_enable_collision(False)
                a.destroy_actor()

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
        self.trail, self.u, self.river = Trail(), False, None
        self.pawn, self.jumping, self.crouching = pawn, False, False
        self.start, self.riding = pawn.get_actor_location(), 0
        name = str(unreal.GameplayStatics.get_current_level_name(pawn, True))
        self.wait = False
        if self.rode and name in LIFTS:  # come out where the lift does, facing the way out
            (x, y, _), _ = LIFTS[name]
            pawn.set_actor_location(unreal.Vector(x, y, CAGE[name] + 96.), False, True)
            pc.set_control_rotation(unreal.Rotator(roll=0., pitch=0., yaw=180.))
            self.wait = True
        elif self.sent and name == "LanternRow":                       # Deploy puts you at one of several places
            try:
                self.begun, (x, y, z), yaw = self.with_others(pawn) or arrivals.choose(random, self.begun)
                pawn.set_actor_location(unreal.Vector(x * 100., y * 100., z * 100. + 96.), False, True)
                pc.set_control_rotation(unreal.Rotator(roll=0., pitch=0., yaw=yaw))
                self.start = pawn.get_actor_location()
            except Exception:
                report("You started in the usual place, because the others couldn't be read.", traceback.format_exc())
        self.rode = self.sent = False
        self.held = self.loop = self.mates = None
        self.menu_key = self.esc = True
        for tag in ("Held", "Menu"):  # your gun, the display and the menu's people are never solid
            for a in unreal.GameplayStatics.get_all_actors_with_tag(pawn, tag):
                a.set_actor_enable_collision(False)

    def adjust(self, world, pc):
        """Does as the Settings screen says, whenever that changes and in every new map."""
        level = unreal.GameplayStatics.get_current_level_name(world, True)
        high = pc.get_viewport_size()[1]
        if self.adjusted == (str(level), settings.now.changed, high):
            return
        first, self.adjusted = self.adjusted is None or self.adjusted[0] != str(level), (str(level), settings.now.changed, high)
        try:
            for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.PostProcessVolume):
                s = a.get_editor_property("settings")
                s.set_editor_property("override_auto_exposure_bias", True)
                s.set_editor_property("auto_exposure_bias", settings.now.exposure)
                a.set_editor_property("settings", s)
            HL.FOV = settings.now.fov
            if not FITTED:                                             # once: afterwards some of them may have been set to 0
                FITTED.append(True)
                settings.now.fit(unreal.SystemLibrary.get_console_variable_float_value)
            for name, to in settings.now.commands(high).items():
                if to is None and name not in FOUND:                   # never touched
                    continue
                if name not in FOUND:
                    FOUND[name] = unreal.SystemLibrary.get_console_variable_float_value(name)
                to = FOUND[name] if to is None else to
                if SENT.get(name, FOUND[name]) != to:
                    SENT[name] = to
                    unreal.SystemLibrary.execute_console_command(world, "%s %g" % (name, to), pc)
        except Exception:
            if first:
                report("A setting could not be changed.", traceback.format_exc())

    def open_menu(self, world, pc, pawn, name, paused=False):
        """If anything about the menu fails you go straight to walking. paused: the small one, on Esc."""
        self.asked = True
        if self.loop:
            self.loop.let_be()
        try:
            import menu
            import trip
            self.trip = self.trip or trip.Trip(kept.file(ROOT, "Delver.json"))
            m = menu.Menu(world, pc, pawn, name, self.trip, paused, self.together)
            self.menu = m if m.ok else None
            if not m.ok:
                on_screen(world, "no menu in this map, because the build didn't finish. Send Claude Saved/LanternRow-error.txt")
            else:
                if self.held:
                    self.held.stow()
                if self.river and self.river.swim.swimming:            # or you would drift on while it is up
                    pawn.get_editor_property("character_movement").set_editor_property("velocity", unreal.Vector(0., 0., 0.))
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

    def pause(self, world, pc, pawn, name):
        """Esc: shuts whatever is open in front of you, and if nothing is, stops the game and asks what you want."""
        lp = self.loop
        if lp and lp.dying > 0. or self.river and self.river.swim.dead > 0.:
            return                                                     # too late for that
        if lp and (lp.haul or lp.page is not None):
            lp.close()
            lp.page = None
            return
        self.open_menu(world, pc, pawn, name, True)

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

    def play(self, world, pc, pawn, name):
        """Starts the hunt and the loot. If anything about it fails you can still walk and shoot, and the lift works as it did before."""
        try:
            import loop
            import trip
            self.trip = self.trip or trip.Trip(kept.file(ROOT, "Delver.json"))
            self.loop = loop.Loop(world, pc, pawn, self.held, name, self.trip, self.together.match if self.together and self.together.on else None)
            if name in LIFTS:
                gone = loop.missing(self.loop)
                unreal.SystemLibrary.print_string(world, "Delvers version %d. %s" % (VERSION, "Something hunts you here." if self.loop.under else "%d people in the square." % len(self.loop.people)), True, False, unreal.LinearColor(.8, .75, .65, 1.), 8.)
                if gone:
                    report("Version %d, %s: %s" % (VERSION, name, gone))
                    on_screen(world, gone + (". Close Unreal, delete the file Saved/LanternRow.built in the project folder and open it again" if "Content Drawer" not in gone else ""))
        except Exception:
            self.lost(world)

    def lost(self, world):
        if self.loop:
            self.loop.let_be()
        self.loop = False
        why = report("The hunt and the loot stopped working.", traceback.format_exc())
        if self.held:
            self.held.extra, self.held.hits, self.held.targets, self.held.sorting, self.held.looting, self.held.health = None, None, (), False, False, 100
        on_screen(world, "the hunt broke, but you can still walk, and the lift takes you straight up. Send Claude Saved/LanternRow-error.txt (" + why.strip().split("\n")[-1][:140] + ")")

    def with_others(self, pawn):
        """Where your team starts, and your own place among them, as arrivals.choose gives it. None if you are by yourself."""
        where = self.together.match.start() if self.together and self.together.on else None
        place = next((p for p in arrivals.places() if where and p[0] == where[0]), None)
        return place and (place[0], *mates.beside(pawn, place[1], place[2], *where[1:]))

    def line(self, world):
        """Those who wait in the square to go down together. Returns True if it's your turn, and you are on your way."""
        m = self.together.match
        if m.go:
            m.go, self.sent, self.caged, self.lined = False, True, False, None
            if self.menu:
                self.menu.close()
                self.menu, self.menu_key, self.esc = None, True, True
            unreal.GameplayStatics.open_level(world, LIFTS["Surface"][1])
            return True
        now = (len(m.queue), m.waiting, m.left <= 10.) if m.queue and m.need > 1 else None
        if self.menu and self.menu.screen == "together":               # which shows it itself
            self.lined = None
        elif now != self.lined:
            self.lined = now
            if now:
                unreal.SystemLibrary.print_string(world, "%s waiting to go down: %d of %d. %s %d seconds." % ("You are" if now[1] else "Others are", now[0], m.need, "You all go within" if now[1] else "Press M and Deploy to go with them. They go within", math.ceil(m.left)), True, False, unreal.LinearColor(1, .8, .5, 1), 6.)
        return False

    def others(self, world, pc, pawn, name, dt):
        """Everybody else in the match: what they did, where they are, and telling them where you are. If it fails you play on alone. Returns True if you are on your way to another level."""
        if self.together is False:
            return
        try:
            if self.together is None:
                self.together = together.Together(kept.file(ROOT, "Together.json"), VERSION, lambda text: report(text))
                self.together.begin(os.environ)
            news = self.together.tick(dt)
            if self.mates is None and self.together.match:
                self.mates = mates.Mates(world, name)
            if self.mates:
                if self.mates.tick(dt, self, pawn, pc, news) == "dead" and self.menu:   # somebody got you while you had the menu up
                    self.menu.close()
                    self.menu, self.menu_key, self.esc = None, True, True
                    if self.held:
                        self.held.draw()
            if self.together.on and self.trip and self.together.match.delve.boss:
                self.trip.kept["wanted"] = self.together.match.delve.boss   # everybody is after the same one
            if name == "Surface" and self.together.on and self.line(world):
                return True
            if self.menu and self.loop and self.loop.under:
                out = self.loop.behind(dt, pc.get_control_rotation().yaw)
                if out:                                                # the lift you were standing in has gone up with you
                    self.menu.close()
                    self.menu, self.menu_key, self.esc = None, True, True
                    self.go_up(world, out)
                    return True
        except Exception:
            why = report("Playing together stopped working.", traceback.format_exc())
            on_screen(world, "playing together broke, so you are on your own now. Send Claude Saved/LanternRow-error.txt (" + why.strip().split("\n")[-1][:140] + ")")
            for end in (self.mates and self.mates.close, self.together and self.together.leave):
                try:
                    end and end()
                except Exception:
                    pass
            self.together, self.mates = False, None

    def leaving(self, how):
        """The others have to know before the next map loads, because you can't say anything while it does."""
        try:
            if self.together and self.together.on and self.loop and self.loop.under:
                if how == "home":
                    self.loop.leave_all()
                self.together.match.went_up(how)
        except Exception:
            report("The others could not be told that you left.", traceback.format_exc())

    def go_up(self, world, how):
        """Back to the surface, however the trip ended."""
        self.leaving(how)
        self.rode = how == "lift"                                      # otherwise you come to in the square
        unreal.GameplayStatics.open_level(world, "/Game/Maps/Surface")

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
            self.tidy(world, pawn)
            self.setup(pawn, pc)
            if self.air and self.air.hum:
                ambience.turn(self.air.hum, .001)                      # after a change of map it is already gone
            self.menu, self.lit, self.lamps, self.beat, self.city, self.crowd, self.shallows, self.air = None, None, None, None, None, None, None, None
        if pawn.get_actor_location().z < -3400.:  # fell through something: back to the start. The bottom of the mine is at -2500
            pawn.set_actor_location(self.start, False, True)
        try:  # the ichor swells and dies
            if self.lit is None:
                self.lit = cave_life.Lights(world, unreal)
            if self.lit:
                self.lit.tick()
        except Exception:
            self.lit = False
            report("The cave lights stopped changing.", traceback.format_exc())
        try:  # lamps gutter, and each district has its own picture
            if self.lamps is None:
                self.lamps = lamps.Living(world, unreal)
            if self.lamps:
                at = pawn.get_actor_location()
                self.lamps.tick(unreal.GameplayStatics.get_time_seconds(world), (at.x / 100., at.y / 100., at.z / 100.))
        except Exception:
            self.lamps = False
            report("The lamps stopped flickering.", traceback.format_exc())
        try:  # the great heart beats, and you hear it before you find it
            if self.beat is None:
                sounds = {n: unreal.load_asset("/Game/Kit/Sounds/" + n) for n in ("Beat_Near", "Beat_Far")}
                self.beat = cave_life.Beat(lambda n, v: sounds[n] and unreal.GameplayStatics.play_sound2d(world, sounds[n], v * settings.now.loud, 1.))
            lp = self.loop
            if self.beat and lp and lp.under and lp.hunt and lp.dying <= 0.:
                way = lp.line_out
                busy = max(.7 if lp.trip.health < 40. else 0., .6 if way and way.state in ("coming", "leaving") else 0.)
                self.beat.tick(unreal.GameplayStatics.get_time_seconds(world), lp.feet(), lp.hunt.map, busy)
        except Exception:
            self.beat = False
            report("The heartbeat stopped.", traceback.format_exc())
        try:  # the air of the place, and small sounds a little way off
            if self.air is None:
                self.air = ambience.Air(world, unreal, str(unreal.GameplayStatics.get_current_level_name(world, True)), lambda: settings.now.loud)
            if self.air:
                lp = self.loop
                way = lp.line_out if lp and lp.under else None
                self.air.tick(dt, pawn.get_actor_location(), max(.8 if lp and lp.under and lp.trip.health < 40. else 0., .6 if way and way.state in ("coming", "leaving") else 0.))
        except Exception:
            self.air = False
            report("The air went quiet.", traceback.format_exc())
        try:  # only the districts you are near are drawn
            if self.city is None:
                self.city = districts.Switch(world, unreal)
            if self.city:
                at = pawn.get_actor_location()
                bug = self.loop.bug if self.loop else None
                self.city.tick(at.x / 100., at.y / 100., at.z / 100. - .9, bug.it.at if bug and bug.steering else None)
        except Exception:
            self.city = False
            report("Districts stopped switching on and off.", traceback.format_exc())
        try:  # only the people near you cast shadows
            if self.crowd is None:
                self.crowd = crowd.Crowd(world, unreal)
            if self.crowd:
                at = pawn.get_actor_location()
                self.crowd.tick(dt, (at.x / 100., at.y / 100., at.z / 100. - .9))
        except Exception:
            self.crowd = False
            report("The people's shadows stopped switching on and off.", traceback.format_exc())
        name = str(unreal.GameplayStatics.get_current_level_name(world, True))
        try:  # F7: how fast it runs here, and what the graphics card is busy with
            if self.speed is None:
                self.speed = speed.Speed(world, unreal, ROOT, VERSION)
            if self.speed:
                at = pawn.get_actor_location()
                said = self.speed.tick(dt, pc.is_input_key_down(KEYS["F7"]), name, (at.x / 100., at.y / 100., at.z / 100. - .9), pc.get_viewport_size(), pc)
                if said:
                    unreal.SystemLibrary.print_string(world, said, True, False, unreal.LinearColor(.8, .75, .65, 1.), 6.)
        except Exception:
            self.speed = False
            report("The frame rate could not be written down.", traceback.format_exc())
        raw = lambda *names: any(pc.is_input_key_down(KEYS[n]) for n in names)
        down = lambda *names: raw(*[k for k in map(settings.key, names) if k])   # wherever you have moved it to in Settings
        self.adjust(world, pc)
        try:
            if self.ease and self.ease.tick(dt, name, settings.now, pc.get_viewport_size()[1], bool(self.menu and self.menu.paused)) == "slow":
                unreal.SystemLibrary.print_string(world, "This is running slowly. Press Esc, then Graphics, and try a lower overall quality", True, False, unreal.LinearColor(.8, .75, .65, 1.), 10.)
        except Exception:
            self.ease = None
            report("Upscaling stopped looking after itself.", traceback.format_exc())
        if self.others(world, pc, pawn, name, dt):
            return
        m = down("M")
        if (not self.asked and name in MENU_FIRST) or (m and not self.menu_key and not self.menu and not (self.loop and self.loop.end)):
            self.menu_key = True
            self.open_menu(world, pc, pawn, name)
        esc = settings.pausing(raw)
        if esc and not self.esc and not self.menu:
            self.esc = True
            self.pause(world, pc, pawn, name)
        if self.menu:
            dx, dy = pc.get_input_mouse_delta()
            try:
                out = self.menu.tick(dt, raw, dx, dy)
                if out != "stay":
                    self.menu.close()
                    self.menu, self.menu_key, self.esc = None, True, True
                    if self.held:
                        self.held.draw()
                    if out == "exit":
                        if self.together:
                            self.together.leave()                      # so that they needn't wait for you
                        unreal.SystemLibrary.quit_game(world, pc, unreal.QuitPreference.QUIT, False)
                    elif out == "menu":
                        self.open_menu(world, pc, pawn, name)
                    elif out == "home":                                # as if you had never gone down: nothing of a trip is written until it is over
                        self.leaving("home")
                        self.trip, self.asked = None, False
                        unreal.GameplayStatics.open_level(world, MAP)
                    elif out == "deploy" and name == "Surface":
                        self.sent = True
                        unreal.GameplayStatics.open_level(world, LIFTS["Surface"][1])
            except Exception:
                self.menu_failed(world)
            return
        self.menu_key, self.esc = m, esc
        if name in LIFTS and not (self.loop and self.loop.under):      # below, loop.py decides when the lift comes
            (x, y, z), there = LIFTS[name]
            at = pawn.get_actor_location()
            inside = abs(at.x - x) < 115. and abs(at.y - y) < 115. and abs(at.z - z) < 220.
            self.wait = self.wait and inside
            self.riding = self.riding + dt if inside and not self.wait else 0.
            if inside and not self.wait and self.riding == dt:
                unreal.SystemLibrary.print_string(world, "The lift is going " + ("down" if name == "Surface" else "up") + ". Step out to stay.", True, False, unreal.LinearColor(1, .8, .5, 1), 2.)
            queue = self.together.match if name == "Surface" and self.together and self.together.on and self.together.match.need > 1 else None
            if queue and (self.riding > 1.6) != self.caged:            # with others the lift goes when enough of you want to
                self.caged = not self.caged
                if self.caged != queue.waiting:
                    queue.line_up(self.caged)
            if self.riding > 1.6 and not queue:  # stand in the cage for a moment and it takes you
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
        if self.held and self.loop is None:
            self.play(world, pc, pawn, name)
        if self.loop:
            try:
                self.loop.swimming = bool(self.river) and self.river.swim.swimming
                self.loop.tired = self.river.swim.tired / 25. if self.river else 0.
                self.loop.mouse = (dx, dy)
                self.loop.company = self.together.match if self.together and self.together.on else None
                if self.river:
                    self.river.swim.strong = 2. if self.loop.trip.can("swim") else 1.
                out = self.loop.tick(dt, down, look.yaw, down("LeftShift") and ahead > 0 and not crouch, crouch)
                if out == "still":                                     # you are dying
                    if not self.loop.end:
                        self.held.screen(pc)
                    return
                if out:
                    self.go_up(world, out)
                    return
                if self.loop.wants:                                    # somebody you spoke to does their business in the menu
                    screen, self.loop.wants = self.loop.wants, None
                    self.open_menu(world, pc, pawn, name)
                    if self.menu:
                        self.menu.show_first(screen)
                    return
            except Exception:
                self.lost(world)
        if self.loop and self.loop.haul:                               # the mouse is moving its pointer
            dx = dy = 0.
        away = bool(self.loop) and self.loop.steering                  # you are steering something small: your own body stands still
        if away:
            dx = dy = 0.
            ahead = side = 0
            crouch, down = self.crouching, lambda *k: False
        aiming = bool(self.held) and self.held.aim > .5
        sprint = down("LeftShift") and ahead > 0 and not crouch and not (self.held and (aiming or self.held.load is not None))
        if self.loop:
            sprint = sprint and self.loop.wind.can
        if self.held:
            slow = 1. - (.8 if G.GUNS[self.held.name].get("glass") else .5) * self.held.aim
            try:
                tilt = self.held.elsewhere(pc, dt) or 0. if away else self.held.tick(pc, dt, down, dx, dy, bool(ahead or side), sprint, crouch)
            except Exception:
                self.drop(world)
        look = unreal.Rotator(roll=0., pitch=max(-85., min(85., pitch + dy * 2.5 * slow * settings.now.turn + tilt)), yaw=look.yaw + dx * 2.5 * slow * settings.now.turn)
        pc.set_control_rotation(look)
        flat = unreal.Rotator(roll=0., pitch=0., yaw=look.yaw)
        afloat = bool(self.river) and self.river.swim.swimming
        if ahead and not afloat:
            pawn.add_movement_input(unreal.MathLibrary.get_forward_vector(flat), float(ahead))
        if side and not afloat:
            pawn.add_movement_input(unreal.MathLibrary.get_right_vector(flat), float(side))
        p, u = pawn.get_actor_location(), down("U")
        wet = None
        if self.river is not False:
            try:
                self.river = self.river or River(world, pawn, name)
                if self.loop and not self.river.swim.dead > 0.:
                    self.river.swim.health = self.loop.trip.health
                wet = self.river.tick(dt, pawn, self.held, look, ahead, side, crouch, self.start)
            except Exception:
                if self.river and self.river.hum:
                    ambience.turn(self.river.hum, .001)
                self.river = False
                pawn.get_editor_property("character_movement").set_movement_mode(unreal.MovementMode.MOVE_FALLING)
                on_screen(world, "the river broke, but you can still walk. Send Claude Saved/LanternRow-error.txt (" + report("The river stopped working.", traceback.format_exc()).strip().split("\n")[-1][:140] + ")")
        if self.loop and self.loop.under and self.river and self.river.swim.river:
            if wet == "back":                                          # the river had you
                self.loop.drowned()
                self.go_up(world, "drowned")
                return
            self.loop.trip.health = max(.001, self.river.swim.health)  # (the river says for itself when you have drowned)
        self.wade(world, pawn, name)
        if wet:
            self.trail, self.u = Trail(), u
            if self.crouching:
                pawn.un_crouch()
            if self.jumping:
                pawn.stop_jumping()
            self.crouching = self.jumping = False
            return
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
        mire = self.river.swim.mire(p.x, p.y, p.z - pawn.capsule_component.get_scaled_capsule_half_height()) if self.river else 1.   # the Bloodmere drags at your legs
        pawn.get_editor_property("character_movement").set_editor_property("max_walk_speed", (SPRINT * (self.loop.fast if self.loop else 1.) if sprint else WALK * (.55 if aiming else 1.)) * mire)
        jump = down("SpaceBar")
        if jump != self.jumping:
            if not jump:
                pawn.stop_jumping()
            elif not self.loop or pawn.get_editor_property("character_movement").is_falling() or self.loop.wind.jump():
                pawn.jump()
            self.jumping = jump


    def wade(self, world, pawn, name):
        """Water moves round whoever is in it. If it fails the water just lies there."""
        if self.shallows is False or name != "LanternRow" or not self.held:
            return
        try:
            if self.shallows is None:
                held = self.held
                self.shallows = wading.Surface(world, unreal, os.path.join(ROOT, "Art", "lantern_row.tsv"), name, held.play, lambda at, big: held.splash_at(at, (0., 0., 1.), big))
            at = pawn.get_actor_location()
            who = {"you": (at.x, at.y, at.z - pawn.capsule_component.get_scaled_capsule_half_height())}
            for h in self.loop.hunt.all if self.loop and self.loop.hunt else ():
                who[h.i] = tuple(100. * v for v in h.at)
            self.held.wading = self.shallows.tick(who, "you") and not self.held.wet
        except Exception:
            self.shallows, self.held.wading = False, False
            report("The water stopped moving.", traceback.format_exc())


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
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    if not world:
        walker.pawn, walker.menu = None, None
        state["away"] = state.get("away", 0) + 1
        if state["away"] > 20:  # really stopped, not just between two maps
            walker.asked = False
            if walker.together:
                walker.together.leave()
            walker.together = walker.mates = None
            state["broken"] = state["told"] = False  # pressing Play again is a fresh try
            walker.trip = None  # stopping in the middle of a trip costs you nothing
        return
    state["away"] = 0
    if not state.get("told"):  # before anything that could go wrong, and before the menu
        state["told"] = True
        unreal.SystemLibrary.print_string(world, "Delvers version %d" % VERSION, True, False, unreal.LinearColor(.8, .75, .65, 1.), 15.)
        old = stale()
        if old:
            report(old)
            on_screen(world, old)
    if state["broken"]:
        return
    try:
        walker.tick(world, dt)
    except Exception:
        state["broken"] = True  # say it once, not sixty times a second
        why = report("Walking stopped working.", traceback.format_exc())
        on_screen(world, "walking broke. Send Claude Saved/LanternRow-error.txt (" + why.strip().split("\n")[-1][:140] + ")")


if unreal.is_editor() and "-run=" not in unreal.SystemLibrary.get_command_line().lower():
    unreal.register_slate_post_tick_callback(tick)
