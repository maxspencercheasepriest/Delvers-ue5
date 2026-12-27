"""Who is in the water, anywhere, and the rings, splashes and sounds they make. Whether it carries you off or drowns you is water.py's business.
Plain numbers in Unreal's directions (cm), except Surface at the bottom, which carries it out. The water itself is drawn by build_lantern_row.moving_water."""
import math, os
import water

HALF = {"Sewer_Water": (200., 92.), "Sewer_Pool": (240., 240.), "Ga_Pond": (605., 605.), "Wy_Water": (400., 137.)}  # half the size of each piece of water you can wade in
ROUND = ("Ga_Pond",)
RINGS = 12                                                             # rings that can be spreading at once
RUN, WAVE, LIFE = 95., 17., 2.6                                        # how fast a ring spreads (cm a second), from crest to crest (cm), and how long it lasts (seconds)
STEP = 58.                                                             # a new ring every this far (cm)
DEEP = 175.                                                            # further under than this and you are not in it but below it


def read(path, name):
    """Finds all the shallow water in a layout, and tells water.py, so that bullets splash in it."""
    got = []
    with open(path) as f:
        for q in (line.rstrip("\n").split("\t") for line in f):
            if q[0] == "mesh" and q[1] in HALF:
                x, y = HALF[q[1]]                                      # (1 cm over, so nobody is dry for a moment at a join)
                got.append(dict(at=(float(q[2]), float(q[3])), turn=float(q[5]), x=(-x - 1., x + 1.), y=(-y, y), top=float(q[4]), round=q[1] in ROUND))
    water.SHALLOW[name] = got
    return got


class Wader:
    """Everyone who might be in the water. tick gives back what they did to it: ("ring", x, y, top, how hard) and ("splash", x, y, top, how big)."""
    def __init__(self, all_):
        self.all, self.last = all_, {}

    def top(self, x, y, feet):
        """How high the water stands where these feet are, or None if they are dry."""
        for r in self.all:
            if r["top"] - DEEP < feet < r["top"] - 1. and water.covers(r, x, y) and (not r.get("round") or math.dist((x, y), r["at"]) < r["x"][1]):
                return r["top"]
        return None

    def tick(self, now, who):
        """now: seconds. who: {name: (x, y, feet)}."""
        did, before, self.last = [], self.last, {}
        for n, (x, y, feet) in who.items():
            top, was = self.top(x, y, feet), before.get(n)
            if top is None:
                self.last[n] = dict(wet=False, at=(x, y, feet), when=now, ring=(x, y), rung=now)
                if was and was["wet"]:
                    did.append(("ring", *was["at"][:2], was["top"], .6))
                continue
            dt = max(1e-3, now - was["when"]) if was else 1.
            fast = math.dist((x, y), was["at"][:2]) / dt if was else 0.
            fell = max(0., (was["at"][2] - feet) / dt) if was else 0.
            if fast > 1500.:                                           # put somewhere else, not walked there
                fast = 0.
            q = dict(wet=True, at=(x, y, feet), when=now, top=top, ring=was["ring"] if was else (x, y), rung=was["rung"] if was else now, fast=fast)
            if was and not was["wet"]:
                hard = min(1., .45 + fast / 900. + fell / 700.)
                did += [("ring", x, y, top, hard), ("splash", x, y, top, .25 + .5 * hard)]
                q.update(ring=(x, y), rung=now)
            elif math.dist((x, y), q["ring"]) > STEP:
                did.append(("ring", x, y, top, min(1., .30 + fast / 650.)))
                if fast > 420.:
                    did.append(("splash", x, y, top, .32))
                q.update(ring=(x, y), rung=now)
            elif now - q["rung"] > 2.4:                                # even standing still you are never quite still
                did.append(("ring", x, y, top, .14))
                q["rung"] = now
            self.last[n] = q
        return did

    def stir(self, n):
        """How much someone is churning up the water round their legs, 0 to 1, or None if they are dry."""
        q = self.last.get(n)
        return min(1., .10 + q["fast"] / 420.) if q and q["wet"] else None


class Surface:
    """Draws what Wader says on the real water. sound: plays a sound, given its name and how loud. splash: throws water up at a place."""
    def __init__(self, world, unreal, path, name, sound, splash):
        self.unreal, self.sound, self.splash, self.i, self.still = unreal, sound, splash, 0, False
        self.time = lambda: unreal.GameplayStatics.get_time_seconds(world)
        self.wader, self.ink = Wader(read(path, name) + water.RIVERS.get(name, [])), {}
        for a in unreal.GameplayStatics.get_all_actors_with_tag(world, "MovingWater"):
            c = a.static_mesh_component
            look = c.get_material(0)
            n = str(look.get_name()) if look else ""
            if n in self.ink:                                          # one surface for all water that looks the same, so a ring runs on from one piece to the next
                c.set_material(0, self.ink[n])
            elif look:
                self.ink[n] = c.create_dynamic_material_instance(0, look, "None")

    def tell(self, name, *v):
        for m in self.ink.values():
            m.set_vector_parameter_value(name, self.unreal.LinearColor(*v))

    def tick(self, who, you):
        """who: {name: (x, y, feet)}. you: which of them is you. Gives back whether you are standing in it."""
        now = self.time()
        for what, x, y, top, hard in self.wader.tick(now, who):
            if what == "splash":
                self.splash((x / 100., y / 100., top / 100.), hard)
                if math.dist((x, y), who[you][:2]) < 5. and hard > .4:
                    self.sound("Wade_In", hard)
            else:
                self.tell("Ring%d" % self.i, x, y, now, hard)
                self.i = (self.i + 1) % RINGS
        stir = self.wader.stir(you)
        if stir is not None or not self.still:
            self.tell("Legs", *who[you][:2], stir or 0., 0.)
            self.still = stir is None
        return stir is not None
