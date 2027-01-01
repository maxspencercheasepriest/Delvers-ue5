"""Where your own things are kept between games: your money, your stash, your settings. No Unreal.
A second copy of the game on the same computer (DELVERS_COPY=2, from "Two players on this PC.bat") has a folder of its own, or the two would write over each other.
It starts with a copy of yours."""
import os
import shutil

COPY = "".join(c for c in os.environ.get("DELVERS_COPY", "") if c.isdigit())[:2]
MINE = ("Settings.json", "Menu.json", "Delver.json")


def file(root, name):
    first = os.path.join(root, "Saved", name)
    if not COPY:
        return first
    own = os.path.join(root, "Saved", "Copy" + COPY)
    if not os.path.isdir(own):
        try:
            os.makedirs(own)
            for n in MINE:
                if os.path.isfile(os.path.join(root, "Saved", n)):
                    shutil.copy(os.path.join(root, "Saved", n), os.path.join(own, n))
        except OSError:
            pass
    return os.path.join(own, name)
