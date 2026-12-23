"""What you set in the menu: mouse, volume, brightness, graphics and keys. Kept in Saved/Settings.json. Plain numbers, no Unreal: init_unreal.py and menu.py
do as it says."""
import json
import os

#          what, least, most, to begin with
SLIDES = {"mouse": (1, 20, 10), "volume": (0, 10, 10), "bright": (0, 10, 5)}
QUALITY = ["As Unreal is set", "Low", "Medium", "High", "Epic"]        # the first leaves Unreal's own settings alone
SHOWN = ("ViewDistance", "AntiAliasing", "Shadow", "GlobalIllumination", "Reflection", "PostProcess", "Texture", "Effects", "Foliage", "Shading")
#          what the game calls it, what you read, the key it starts on
ACTIONS = [("W", "Forward", "W"), ("S", "Back", "S"), ("A", "Left", "A"), ("D", "Right", "D"), ("LeftShift", "Run", "LeftShift"), ("LeftControl", "Creep", "LeftControl"), ("SpaceBar", "Jump", "SpaceBar"), ("E", "Use and search", "E"), ("Tab", "Your pack", "Tab"),
           ("R", "Reload", "R"), ("Q", "Swap guns", "Q"), ("X", "Look the gun over", "X"), ("F", "Lantern", "F"), ("V", "Knife", "V"), ("H", "Bandage", "H"), ("Throw", "Dynamite", "Three"), ("Mend", "Medkit", "Four"), ("Drink", "Tonic", "Five"), ("J", "Journal", "J")]
#          every key you may choose, and what is painted on it. One and Two are your guns, M is the menu, U gets you unstuck, T shows what shots did
LABELS = {**{c: c for c in "ABCDEFGHIJKLNOPQRSVWXYZ"}, "Three": "3", "Four": "4", "Five": "5", "Six": "6", "Seven": "7", "Eight": "8", "Nine": "9", "LeftShift": "Shift", "LeftControl": "Ctrl", "LeftAlt": "Alt", "Tab": "Tab", "CapsLock": "Caps", "SpaceBar": "Space",
          "MiddleMouseButton": "Mouse 3", "ThumbMouseButton": "Mouse 4", "ThumbMouseButton2": "Mouse 5"}
ORDER = list(LABELS)


class Settings:
    def __init__(self, path=None):
        self.path, self.quality, self.keys, self.changed = path, 0, {}, 0   # changed goes up with every change, so whoever cares can look again
        for k, (_, _, v) in SLIDES.items():
            setattr(self, k, v)
        self.clear_keys()
        try:
            with open(path) as f:
                old = json.load(f)
            for k, (least, most, v) in SLIDES.items():
                setattr(self, k, max(least, min(most, int(old.get(k, v)))))
            self.quality = max(0, min(len(QUALITY) - 1, int(old.get("quality", 0))))
            mine = {a: k for a, k in old.get("keys", {}).items() if a in self.keys and k in LABELS}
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
                json.dump({**{k: getattr(self, k) for k in SLIDES}, "quality": self.quality, "keys": self.keys}, f)

    def nudge(self, what, by):
        if what == "quality":
            self.quality = max(0, min(len(QUALITY) - 1, self.quality + by))
        else:
            least, most, _ = SLIDES[what]
            setattr(self, what, max(least, min(most, getattr(self, what) + by)))
        self.keep()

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
        self.quality = 0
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

    def commands(self):
        """What to tell Unreal about graphics."""
        return ["sg.%sQuality %d" % (n, self.quality - 1) for n in SHOWN] if self.quality else []


now = Settings()                                                       # init_unreal.py puts the real one here


def key(name):
    """The key an action is on, by the key it starts on or its own name."""
    return now.real(name)
