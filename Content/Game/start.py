"""Starts the game when there is no editor. DelversBridge.cpp imports this once and calls tick(dt) every frame."""
import os
import traceback

import unreal

ERRORS = os.path.join(unreal.Paths.project_dir(), "Saved", "LanternRow-error.txt")

os.makedirs(os.path.dirname(ERRORS), exist_ok=True)                        # an .exe that has never run hasn't got one, and money and settings go there too


def report(text):
    unreal.log_error(text)
    try:
        os.makedirs(os.path.dirname(ERRORS), exist_ok=True)
        with open(ERRORS, "a", encoding="utf-8") as f:
            f.write("The game without the editor, " + text + "\n\n")
    except OSError:
        pass


try:
    wrong = unreal.check()
    if wrong:
        report("Unreal %s hasn't got what we expect:\n%s" % (unreal.SystemLibrary.get_engine_version(), "\n".join(wrong)))
    import init_unreal
    init_unreal.state["opened"] = True                                     # there is nothing to build: the maps came with the game
    unreal.log("Delvers version %d is running without the editor. %s" % (init_unreal.VERSION, "%d things to look at." % len(wrong) if wrong else "Everything it needs is here."))
except Exception:
    report("it didn't start.\n" + traceback.format_exc())
    raise


def tick(dt):
    try:
        init_unreal.tick(dt)
    except Exception:                                                      # (the game catches its own mistakes. This is for the ones it can't)
        if not told:
            told.append(True)
            report("one frame failed.\n" + traceback.format_exc())


told = []
