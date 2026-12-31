"""What you set in the menu: mouse, volume, brightness, graphics and keys. Kept in Saved/Settings.json. Plain numbers, no Unreal: init_unreal.py and menu.py
do as it says."""
import json
import os

#          what, least, most, to begin with
SLIDES = {"mouse": (1, 20, 10), "volume": (0, 10, 10), "bright": (0, 10, 5), "wide": (14, 22, 18)}   # wide: how much you see, in fives of degrees
QUALITY = ["As Unreal is set", "Low", "Medium", "High", "Epic"]        # the first leaves Unreal's own settings alone
SHOWN = ("ViewDistance", "AntiAliasing", "Shadow", "GlobalIllumination", "Reflection", "PostProcess", "Texture", "Effects", "Foliage", "Shading")
LINES = [0, 0, 720, 900, 1080, 1440, 2160]                             # what the sizes under Resolution draw, top to bottom
SCALES = [50, 60, 70, 80, 90, 100, 125, 150]
UPSCALES = [("Auto", 0.), ("Off", 1.), ("Quality, 67%", .67), ("Balanced, 59%", .59), ("Performance, 50%", .5)]   # how much of each line is drawn; Unreal fills in the rest
PLENTY, ENOUGH = 1440, 1300                                             # Auto: with more lines than this to draw, it draws about this many
#          who fills it in: what you read, a number of theirs that is only there (and never 0) once their plugin is, and what turns them on
FILLERS = [("Unreal's own", None, None), ("AMD FSR", "r.FidelityFX.FSR.QualityMode", "r.FidelityFX.FSR.Enabled"), ("Intel XeSS", "r.XeSS.Quality", "r.XeSS.Enabled"), ("NVIDIA DLSS", "r.NGX.DLSS.Enable", "r.NGX.DLSS.Enable")]
FSR, XESS = {1.: 0, .67: 1, .59: 2, .5: 3}, {1.: 6, .67: 4, .59: 3, .5: 2}   # their own names for how much is drawn. DLSS goes by r.ScreenPercentage
#          fog that lamps glow in, from Low to Epic: how many dots wide each box of air is, and how many boxes deep. Even Low has it, so that nobody sees farther by turning it off
FOG = [(32, 32), (16, 48), (16, 64), (16, 96)]
LIMITS = [0, 30, 60, 90, 120, 144, 240]
_own = ["Same as overall"] + QUALITY[1:]
#          what, what you read, the choices, which to begin with. The ones named after something in SHOWN go their own way from the overall one
PICKS = [("quality", "Overall quality", QUALITY, 0), ("size", "Resolution", ["As Unreal is set", "Same as the window", "1280 x 720", "1600 x 900", "1920 x 1080", "2560 x 1440", "3840 x 2160"], 0),
         ("scale", "Resolution scale", ["%d%%" % s for s in SCALES], SCALES.index(100)), ("upscale", "Upscaling", [u[0] for u in UPSCALES], 0), ("filler", "Upscaler", [f[0] for f in FILLERS], 0), ("limit", "Frame rate limit", ["As Unreal is set"] + ["%d" % n for n in LIMITS[1:]], 0), ("sync", "VSync", ["As Unreal is set", "Off", "On"], 0)] \
    + [(n, t, _own, 0) for n, t in (("ViewDistance", "View distance"), ("Shadow", "Shadows"), ("GlobalIllumination", "Bounced light"), ("Reflection", "Reflections"), ("Fog", "Fog"), ("Texture", "Textures"), ("Effects", "Smoke and effects"), ("AntiAliasing", "Smooth edges"), ("PostProcess", "Blur and glow"))]
#          what the game calls it, what you read, the key it starts on
ACTIONS = [("W", "Forward", "W"), ("S", "Back", "S"), ("A", "Left", "A"), ("D", "Right", "D"), ("LeftShift", "Run", "LeftShift"), ("LeftControl", "Creep", "LeftControl"), ("SpaceBar", "Jump", "SpaceBar"), ("E", "Use and search", "E"), ("Tab", "Your pack", "Tab"),
           ("R", "Reload", "R"), ("Q", "Swap guns", "Q"), ("Both", "Both pistols", "B"), ("X", "Look the gun over", "X"), ("F", "Lantern", "F"), ("V", "Knife, or what you carry", "V"), ("H", "Bandage", "H"), ("Throw", "Dynamite", "Three"), ("Mend", "Medkit", "Four"), ("Drink", "Tonic", "Five"), ("Trap", "Set a bear trap", "Six"), ("Parasite", "Parasite", "Seven"), ("G", "Throw your spear", "G"), ("J", "Journal", "J")]
#          every key you may choose, and what is painted on it. One and Two are your guns, M is the menu, Esc pauses (and P, until you put something on it), U gets you unstuck, T shows what shots did
LABELS = {**{c: c for c in "ABCDEFGHIJKLNOPQRSVWXYZ"}, "Three": "3", "Four": "4", "Five": "5", "Six": "6", "Seven": "7", "Eight": "8", "Nine": "9", "LeftShift": "Shift", "LeftControl": "Ctrl", "LeftAlt": "Alt", "Tab": "Tab", "CapsLock": "Caps", "SpaceBar": "Space",
          "MiddleMouseButton": "Mouse 3", "ThumbMouseButton": "Mouse 4", "ThumbMouseButton2": "Mouse 5"}
ORDER = list(LABELS)


class Settings:
    def __init__(self, path=None):
        self.path, self.picks, self.keys, self.changed = path, {p[0]: p[3] for p in PICKS}, {}, 0   # changed goes up with every change, so whoever cares can look again
        self.fitted, self.eased = {0}, 1.                              # which upscalers this copy has; and how much of each line Auto has come down to, if it ran slowly (ease.py)
        for k, (_, _, v) in SLIDES.items():
            setattr(self, k, v)
        self.clear_keys()
        try:
            with open(path) as f:
                old = json.load(f)
            for k, (least, most, v) in SLIDES.items():
                setattr(self, k, max(least, min(most, int(old.get(k, v)))))
            for k, _, can, v in PICKS:
                self.picks[k] = max(0, min(len(can) - 1, int(old.get("picks", {}).get(k, old.get(k, v)))))
            mine = {a: k for a, k in old.get("keys", {}).items() if a in self.keys and k in LABELS}
            for a in self.keys:                                        # one that is newer than your settings, on a key you had already given to something
                if a not in mine and self.keys[a] in mine.values():
                    mine[a] = next(k for k in ORDER if k not in {**self.keys, **mine}.values())
            if len(set({**self.keys, **mine}.values())) == len(self.keys):
                self.keys.update(mine)
        except Exception:
            pass                                                       # nothing kept yet, or not readable

    def clear_keys(self):
        self.keys = {a: k for a, _, k in ACTIONS}

    def keep(self):
        self.changed += 1
        if self.path:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            with open(self.path, "w") as f:
                json.dump({**{k: getattr(self, k) for k in SLIDES}, "picks": self.picks, "keys": self.keys}, f)

    def nudge(self, what, by):
        if what in self.picks:
            many = next(len(p[2]) for p in PICKS if p[0] == what)
            self.eased, to = 1., max(0, min(many - 1, self.picks[what] + by))
            while what == "filler" and to not in self.fitted:          # past the ones that aren't here
                to += 1 if by > 0 else -1
                if to >= many:
                    to = self.picks[what]
                    break
            self.picks[what] = to
            if what == "quality":                                      # the overall one takes the others with it
                self.picks.update({n: 0 for n in SHOWN + ("Fog",) if n in self.picks})
        else:
            least, most, _ = SLIDES[what]
            setattr(self, what, max(least, min(most, getattr(self, what) + by)))
        self.keep()

    def fit(self, read):
        """Finds out which upscalers are here. read: gives one of Unreal's numbers, or 0 if there is no such thing."""
        self.fitted = {0} | {i for i, (_, sign, _) in enumerate(FILLERS) if sign and read(sign)}
        if self.picks["filler"] not in self.fitted:
            self.picks["filler"] = 0

    easy = property(lambda self: not self.picks["upscale"] and SCALES[self.picks["scale"]] == 100)   # whether Auto may draw fewer dots

    def bind(self, action, key):
        """Whatever was on that key gets the old one, so nothing is ever left without."""
        if key not in LABELS or action not in self.keys:
            return
        other = next((a for a, k in self.keys.items() if k == key), None)
        if other:
            self.keys[other] = self.keys[action]
        self.keys[action] = key
        self.keep()

    def back(self):
        for k, (_, _, v) in SLIDES.items():
            setattr(self, k, v)
        self.picks = {p[0]: p[3] for p in PICKS}
        self.clear_keys()
        self.keep()

    def real(self, name):
        """The key to look at when the game asks about one: its own names are the keys things start on."""
        if name in self.keys:
            return self.keys[name]
        return None if name == "C" and "C" in self.keys.values() else name   # C also creeps, until you want it for something else

    loud = property(lambda self: (self.volume / 10.) ** 1.6)
    turn = property(lambda self: self.mouse / 10.)
    exposure = property(lambda self: -1. + (self.bright - 5) * .3)

    fov = property(lambda self: self.wide * 5.)

    def commands(self, high):
        """What to tell Unreal about graphics: {its name for it: the number, or None to have it as it was}. high: how tall the picture on the screen is, in dots.
        While you play inside the editor the window is the editor's, so Resolution is how many dots are drawn before they are stretched to fill it."""
        p, out = self.picks, {}
        for n in SHOWN:
            q = p.get(n) or p["quality"]
            out["sg.%sQuality" % n] = q - 1 if q else None
        fine = (p["AntiAliasing"] or p["quality"]) == 4 and 0 < (high or 0) <= 1440
        out["r.TSR.History.ScreenPercentage"] = 200 if fine else None  # what it remembers of the last pictures is kept finer, so less smears as you move. Too dear at 4K
        lines, scale = LINES[p["size"]], SCALES[p["scale"]]
        drawn = min(lines, high) if lines and high else high           # before it is scaled at all
        more = UPSCALES[p["upscale"]][1] or (ENOUGH / float(drawn) if drawn > PLENTY and scale == 100 else 1.)
        if self.easy:
            more = min(more, self.eased)
        own = p["size"] > 0 or scale != 100 or more != 1.
        out["r.Editor.Viewport.OverridePIEScreenPercentage"] = 0 if own else None   # or the editor's own idea of it wins
        out["r.ScreenPercentage"] = max(25, min(200, round((100. * lines / high if lines and high else 100.) * scale / 100. * more))) if own else None
        near = min(FSR, key=lambda k: abs(k - more))
        for i, (_, sign, turn) in enumerate(FILLERS):
            if turn and i in self.fitted:
                out[turn] = int(p["filler"] == i)
                if i == p["filler"] and turn != sign:
                    out[sign] = (FSR if i == 1 else XESS)[near]
        fog = p["Fog"] or p["quality"]
        out["r.VolumetricFog.GridPixelSize"], out["r.VolumetricFog.GridSizeZ"] = FOG[fog - 1] if fog else (None, None)
        out["t.MaxFPS"] = LIMITS[p["limit"]] or None
        out["r.VSync"] = out["r.VSyncEditor"] = p["sync"] - 1 if p["sync"] else None
        return out


now = Settings()                                                       # init_unreal.py puts the real one here


def pausing(down):
    """Is a key down that stops the game for a moment? P is there in case Unreal's editor keeps Esc to itself."""
    return down("Escape") or "P" not in now.keys.values() and down("P")


def key(name):
    """The key an action is on, by the key it starts on or its own name."""
    return now.real(name)
