"""F7 writes down how fast the game runs where you are standing, and what the graphics card spends its time on, in Saved/FrameRate.txt.
It watches for three seconds, asks Unreal to time one frame on the card, and copies what Unreal then writes in its log."""
import glob
import os

import districts
import lamps

WATCH, WAIT = 3., 2.5                                                  # seconds: counting frames, and giving Unreal time to write
ASKED = ("r.FidelityFX.FSR.Enabled", "r.XeSS.Enabled", "r.NGX.DLSS.Enable", "r.ScreenPercentage", "sg.ShadowQuality", "sg.GlobalIlluminationQuality", "sg.ReflectionQuality", "sg.AntiAliasingQuality", "sg.EffectsQuality", "sg.PostProcessQuality", "sg.ShadingQuality",
         "r.VolumetricFog.GridPixelSize", "r.Shadow.Virtual.SMRT.RayCountLocal", "r.Shadow.Virtual.ResolutionLodBiasLocalMoving", "r.TSR.History.ScreenPercentage", "r.TSR.ShadingRejection.Flickering", "r.Lumen.TraceMeshSDFs", "t.MaxFPS", "r.VSync")


def sums(frames):
    """(frames a second, frames a second at the slowest one in twenty) from how long each took."""
    slow = sorted(frames)[-max(1, len(frames) // 20):]
    return len(frames) / sum(frames), len(slow) / sum(slow)


class Speed:
    def __init__(self, world, unreal, root, version):
        self.world, self.unreal, self.saved, self.version = world, unreal, os.path.join(root, "Saved"), version
        self.held, self.frames, self.left, self.from_ = False, None, 0., (None, 0)

    def log(self):
        """The log Unreal is writing now, and how long it is."""
        all_ = glob.glob(os.path.join(self.saved, "Logs", "*.log"))
        f = max(all_, key=os.path.getmtime) if all_ else None
        return f, os.path.getsize(f) if f else 0

    def tick(self, dt, key, name, at, size, pc):
        """Returns something to say on the screen, or None."""
        pressed, self.held = key and not self.held, key
        if self.left > 0.:                                             # waiting for Unreal to have written
            self.left -= dt
            return self.copy() if self.left <= 0. else None
        if self.frames is None:
            if pressed:
                self.frames = []
                return "Counting frames. Stand still for a few seconds"
            return None
        self.frames.append(max(dt, 1e-4))
        if sum(self.frames) < WATCH:
            return None
        rate, slow = sums(self.frames)
        self.frames = None
        S = self.unreal.SystemLibrary
        where = districts.of(*at) if name == "LanternRow" else name
        drawn = ", ".join(sorted(districts.seen(*at))) if name == "LanternRow" else name
        os.makedirs(self.saved, exist_ok=True)
        with open(os.path.join(self.saved, "FrameRate.txt"), "a") as f:
            f.write("\nVersion %d, %s at %.0f %.0f %.0f. Drawn: %s\n%.0f frames a second, %.0f at the slowest. Window %d x %d\n" % (self.version, where, *at, drawn, rate, slow, *size[:2]))
            f.write("Lamps by district (lamps.py): %s\n" % ("on" if lamps.ON else "off"))
            f.write(", ".join("%s %g" % (n, S.get_console_variable_float_value(n)) for n in ASKED) + "\n")
        self.from_, self.left = self.log(), WAIT
        S.execute_console_command(self.world, "r.ProfileGPU.ShowUI 0", pc)
        S.execute_console_command(self.world, "ProfileGPU", pc)
        return "%.0f frames a second here, %.0f at the slowest" % (rate, slow)

    def copy(self):
        """Adds what Unreal wrote about the graphics card."""
        f, start = self.from_
        said = ""
        if f:
            with open(f, "rb") as g:
                g.seek(start)
                said = g.read(200000).decode("utf-8", "replace").replace("\r", "")
        with open(os.path.join(self.saved, "FrameRate.txt"), "a") as g:
            g.write(said or "Unreal wrote nothing about the graphics card.\n")
        return "Written down in Saved/FrameRate.txt"
