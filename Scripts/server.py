"""The world, kept going with nobody playing on this computer. "Start the server.bat" runs it with the Python that comes with the game: it needs neither Unreal nor a good computer.
It is the host of a match that it isn't in itself (Content/Python/versus.py). Players join it by its address from the menu's "Play together". The world is in Saved/World.json.
Stop it with Ctrl+C.  python Scripts/server.py
For a folder to carry to another computer ("Make the server.bat"):  python Scripts/server.py --pack FOLDER"""
import os
import re
import shutil
import signal
import sys
import time
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "Content", "Python"))
sys.dont_write_bytecode = True

import net                                                             # noqa: E402
import versus                                                          # noqa: E402
import world                                                           # noqa: E402

SAVED = os.path.join(ROOT, "Saved")
WORLD, LOG = os.path.join(SAVED, "World.json"), os.path.join(SAVED, "Server.txt")
OFTEN = 30.                                                            # seconds between savings while anybody is in
LONGEST = 1 << 20                                                      # bytes the log may have before it begins again
TAKEN, BROKEN = 3, 1                                                   # how it ends: another one is running already; something is wrong


def version():
    """The game's, out of init_unreal.py, which only Unreal can run."""
    with open(os.path.join(ROOT, "Content", "Python", "init_unreal.py"), encoding="utf-8") as f:
        return int(re.search(r"^VERSION = (\d+)", f.read(), re.M).group(1))


def say(text, aside=False):
    """On the screen, and in Saved/Server.txt. aside: only there."""
    line = time.strftime("%H:%M  ") + text
    if not aside:
        print(line, flush=True)
    try:
        os.makedirs(SAVED, exist_ok=True)
        new = os.path.exists(LOG) and os.path.getsize(LOG) > LONGEST
        with open(LOG, "w" if new else "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d ") + line + "\n")
    except OSError:
        pass


def stay_awake():
    """Asks Windows not to go to sleep by itself while this runs. The screen may still go dark."""
    try:
        import ctypes
        return bool(ctypes.windll.kernel32.SetThreadExecutionState(0x80000001))
    except Exception:                                                  # not Windows
        return False


def no_freezing():
    """A click in a Windows console starts marking text, and everything stands still until a key is pressed. Not here."""
    try:
        import ctypes
        k, mode = ctypes.windll.kernel32, ctypes.c_uint32()
        k.GetStdHandle.restype = ctypes.c_void_p
        h = ctypes.c_void_p(k.GetStdHandle(-10))
        return bool(k.GetConsoleMode(h, ctypes.byref(mode)) and k.SetConsoleMode(h, mode.value & ~0x40 | 0x80))
    except Exception:
        return False


def pack(to):
    """Puts all the server needs in a folder of its own, for a computer without Unreal. A world that is already in there stays."""
    names = ["Scripts/server.py", "Start the server.bat", "Content/Data/starts.tsv", "Content/Data/words.json"]
    names += ["Content/Python/" + n for n in sorted(os.listdir(os.path.join(ROOT, "Content", "Python"))) if n.endswith(".py")]
    python = os.path.join(ROOT, "ThirdParty", "Python", "Win64")
    names += ["ThirdParty/Python/Win64/" + n for n in sorted(os.listdir(python))] if os.path.isdir(python) else []
    names = [n for n in names if os.path.exists(os.path.join(ROOT, *n.split("/")))]   # (the .bat and the Python are only in the version that makes an .exe)
    for n in names:
        at = os.path.join(to, *n.split("/"))
        os.makedirs(os.path.dirname(at), exist_ok=True)
        shutil.copyfile(os.path.join(ROOT, *n.split("/")), at)
    return names


class Server:
    def __init__(self, number, port=net.PORT, clock=time.monotonic, path=WORLD, near=False, say=say, group=None):
        self.number, self.path, self.say = number, path, say
        self.match = versus.Match(net.Host(number, port=port, clock=clock), near=near, server=True, group=group or versus.groups({}))
        self.saved, self.dirty = clock(), False
        try:
            old = world.read(path)
            if old:
                world.load(self.match, old, number)
                self.say("The world is as it was left.")
            else:
                self.say("This is a new world.")
        except Exception as why:
            self.say("The saved world can't be used (%s), so this is a new one. The old one is kept as %s" % (why, os.path.basename(world.put_by(path))))

    def save(self):
        self.saved, self.dirty = self.match.now, False
        try:
            world.write(self.path, world.dump(self.match, self.number))
        except OSError as why:
            self.say("The world could not be saved: %s" % why)

    def tick(self, dt):
        m = self.match
        for w in m.tick(dt):
            name = m.called(w["who"]) if "who" in w else ""
            if w["is"] in ("came", "left"):
                self.say("%s %s. Playing now: %d" % (w["name"], "came in" if w["is"] == "came" else "left", len(m.roster)))
                self.dirty = True
            elif w["is"] == "died":
                self.say("%s was killed%s" % (name, " by " + m.called(w["by"]) if w["by"] is not None else ""))
            elif w["is"] == "paid":
                self.say("%s got out with the bounty" % name)
            elif w["is"] == "down":
                self.say("Going down: " + ", ".join(m.called(n) for n in w["all"]))
            elif w["is"] == "boss":
                self.say("A new boss: the %s" % w["boss"])
        for q in (m.tidings, m.marks, m.changed, m.herds):             # (nobody plays here who would look at them)
            q.clear()
        self.dirty = self.dirty or bool(m.roster)
        if self.dirty and m.now - self.saved > OFTEN:
            self.save()

    def stop(self):
        """Tells everybody, and keeps the world."""
        for n in list(self.match.end.guests):                          # (whoever has the boss's proof leaves it where they stand)
            self.match.end.put_out(n, "The host has stopped")
        self.match.tick(0.)
        self.save()
        self.match.leave()


def run():
    number = version()
    say("Delvers server, version %d" % number)
    try:
        s = Server(number, int(os.environ.get("DELVERS_PORT") or net.PORT), near=os.environ.get("DELVERS_NEAR") == "1", group=versus.groups(os.environ))
    except OSError as why:
        if getattr(why, "errno", 0) in (98, 10048, 10013):
            say("A server or a hosting game is already running here. Close that first.")
            return TAKEN
        raise
    at, on = net.mine(), [True]
    for n in ("SIGINT", "SIGTERM", "SIGBREAK"):                        # Ctrl+C, and on Windows closing the window
        if hasattr(signal, n):
            signal.signal(getattr(signal, n), lambda *a: on.clear())
    no_freezing()
    if stay_awake():
        say("This computer won't go to sleep by itself while the server runs.", True)
    print("\n      Join with this address:  %s\n" % (at or "this computer isn't on any network"), flush=True)
    say("That is its Tailscale address." if at and net.tailscale(at) else "Tailscale isn't running, so only the same house can join.")
    m = s.match
    say("Players go down in groups of %d, or after %d seconds." % (m.need, m.wait) if m.need > 1 else "Players go down whenever they like.")
    say("Press Ctrl+C to stop the server. That saves the world.")
    was = time.monotonic()
    try:
        while on:
            now = time.monotonic()
            s.tick(min(1., now - was))
            was = now
            time.sleep(.01 if s.match.end.guests else .05)
    finally:
        s.stop()
    say("The world is saved and the server has stopped.")
    return 0


if __name__ == "__main__":
    if sys.argv[1:2] == ["--pack"]:
        pack(sys.argv[2])
        sys.exit(0)
    try:
        sys.exit(run())
    except Exception:
        say("The server broke. Send Claude Saved\\Server.txt\n" + traceback.format_exc())
        sys.exit(BROKEN)
