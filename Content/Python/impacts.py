"""What a bullet knocks out of whatever it hits, and the mark it leaves. Everything here is parked in the map by impact_things() in build_lantern_row.py and used again and again,
because Unreal's Python can't make new things during play. The specks of a burst fly by themselves: MOVE below runs on the graphics card, and Python only tells it how old the burst is.
To change how a surface answers, change its line in BURST or MARK. Places are in metres, except where a line says otherwise."""
import math
import random

import ground

MARKS, NEAR_OLD = 180, 40                                              # marks there are for one trip. After that one of this many of the oldest is moved: the one farthest from you
STACK, CLOUDS = 3, 3                                                   # marks on top of each other, and puffs of dust in one place, before the oldest there is used again or no more are made: both are dear stacked up
BURSTS, SPECKS = 14, 40                                                # bursts at once, and specks in the model
FAR = 45.                                                              # farther off than this the specks are too small to see, and only the dust shows
ROWS = ("Stone", "Brick", "Tile", "Wood", "Metal", "Earth", "Flesh", "Scrape")    # down the picture T_FxMarks. The last row is two scrapes, then two holes in cloth
BRICK = ("Brick", "BrickFlesh")
GLOWS = 11.                                                            # how bright sparks are

#          how many specks; how wide across, cm; how much longer than wide; how fast they start, cm/s; how wide they spread (1 is 45 degrees); how much the air slows them; how heavy; seconds;
#          are they streaks along the way they go; how much light of their own; their two colours
BURST = {"Stone": (32, 2.3, 1.3, 420., 1.0, 2.2, 1., .75, 0., .02, (.30, .275, .23), (.13, .115, .095)),
         "Brick": (34, 2.8, 1.3, 400., 1.0, 2.2, 1., .75, 0., .02, (.36, .13, .075), (.17, .07, .045)),
         "Tile": (30, 2.5, 1.5, 470., 1.1, 1.8, 1., .75, 0., .02, (.55, .52, .45), (.24, .22, .18)),
         "Wood": (30, 1.3, 6., 380., .8, 2.6, .8, .80, 0., .02, (.38, .235, .12), (.17, .095, .048)),
         "Metal": (34, .45, 13., 820., 1.1, 3.6, .9, .42, 1., GLOWS, (1., .56, .20), (1., .27, .06)),
         "Earth": (38, 3.2, 1.2, 330., .7, 1.6, 1., .85, 0., .01, (.050, .034, .022), (.022, .015, .010)),
         "Cloth": (14, 1.4, 2.5, 200., 1.0, 4.5, .35, .90, 0., .02, (.13, .11, .09), (.07, .055, .045)),
         "Flesh": (36, 1.5, 2.4, 360., .8, 2.0, 1., .65, 1., .01, (.075, .006, .007), (.030, .003, .004))}
#         the puff of dust with it: its colour, how big, how thick
DUST = {"Stone": ((.46, .43, .39), 1., .8), "Brick": ((.42, .25, .18), 1.1, .85), "Tile": ((.55, .53, .48), .8, .65), "Wood": ((.36, .26, .16), .7, .5), "Metal": ((.20, .19, .18), .45, .35),
        "Earth": ((.17, .12, .085), 1.25, .9), "Cloth": ((.34, .30, .26), .7, .45), "Flesh": ((.16, .018, .018), .75, .75)}
#        the mark: how wide the picture is laid, cm; how rough; how much like metal
MARK = {"Stone": (17., .92, 0.), "Brick": (18., .92, 0.), "Tile": (18., .55, 0.), "Wood": (15., .85, 0.), "Metal": (10., .38, .85), "Earth": (22., .97, 0.), "Flesh": (15., .22, 0.),
        "Scrape": (19., .85, 0.), "Cloth": (10., .95, 0.), "Blood": (75., .36, 0.), "Scorch": (330., .95, 0.)}
CELLS = {n: [("Marks", k / 4., row / 8., .25, .125) for k in range(4)] for row, n in enumerate(ROWS)}     # which picture, and where in it: left, top, wide, high
CELLS.update(Scrape=CELLS["Scrape"][:2], Cloth=CELLS["Scrape"][2:], Blood=[("Splats", 0., 0., .5, .5), ("Splats", .5, 0., .5, .5), ("Splats", 0., .5, .5, .5)], Scorch=[("Splats", .5, .5, .5, .5)])
NAMES = [(n, k) for n in CELLS for k in range(len(CELLS[n]))]          # each is a material, MI_Mark_Stone_0
DEEP = 6.                                                              # how far a small mark reaches into and out of the surface, cm; big ones reach BIG_DEEP
BIG_DEEP = 22.
BEHIND, BELOW = 2.2, 2.4                                               # how far behind somebody, and under them, their blood reaches
MOVE = """float i = floor(U.x); if (i < 0. || i >= Many) return float3(0., 0., 0.);
float2 c = float2(frac(U.x) > .5 ? .5 : -.5, frac(U.y) > .5 ? .5 : -.5);
float4 h = frac((i + 1.) * float4(.6180, .7549, .5698, .8192) + Seed * float4(1., 1.7, 2.3, 3.1));
float3 n = normalize(Face), a = normalize(abs(n.z) < .9 ? cross(n, float3(0., 0., 1.)) : cross(n, float3(1., 0., 0.))), b = cross(n, a);
float angle = 6.2832 * h.x, wide = Wide * sqrt(h.y), fast = Fast * (.25 + .75 * h.z);
float3 way = normalize(n + (a * cos(angle) + b * sin(angle)) * wide), v = way * fast * exp(-Drag * Age) - float3(0., 0., 981. * Heavy * Age);
float3 at = n * 1. + way * fast * (1. - exp(-Drag * Age)) / Drag - float3(0., 0., 490.5 * Heavy * Age * Age);
float s = Big * (.35 + 1.1 * h.w * h.w) * saturate((1. - Age / Life) * 4.);
float2 t = float2(6.2832 * h.w + (h.x - .5) * 34. * Age, 6.2832 * h.y + (h.z - .5) * 26. * Age);
float3 p = float3(cos(t.x) * cos(t.y), sin(t.x) * cos(t.y), sin(t.y)), q = normalize(cross(p, float3(sin(t.y), .3, cos(t.x))));
if (Streak > .5) { p = normalize(v); q = normalize(cross(p, ResolvedView.ViewForward) + float3(0., 0., .001)); }
c.y *= c.x > 0. ? .35 + .65 * h.y : 1.;
return at + (p * c.x * Long + q * c.y) * s;"""
TOLD = ("Age", "Seed", "Many", "Big", "Long", "Fast", "Wide", "Drag", "Heavy", "Life", "Streak", "Glow")


def look(material):
    """The kit's material (MI_Brick) to the line it has in BURST."""
    name = str(material).split("MI_")[-1].split(".")[0]
    return "Brick" if name in BRICK else ground.kind(name)


def told(kind, seed):
    """What MOVE needs to know for one burst."""
    many, big, long_, fast, wide, drag, heavy, life, streak, glow = BURST[kind][:10]
    return dict(Age=0., Seed=seed, Many=many, Big=big, Long=long_, Fast=fast, Wide=wide, Drag=drag, Heavy=heavy, Life=life, Streak=streak, Glow=glow)


def across(face, way=None):
    """Which way is up on a mark: at random, or along the way something went. It lies in the surface."""
    if way is None:
        way = tuple(random.gauss(0., 1.) for _ in range(3))
    k = sum(a * b for a, b in zip(way, face))
    up = tuple(a - b * k for a, b in zip(way, face))
    s = math.sqrt(sum(c * c for c in up))
    if s < 1e-3:
        return across(face)
    return tuple(c / s for c in up)


class Impacts:
    def __init__(self, held):
        import unreal
        self.u, self.held, self.flying, self.next, self.used = unreal, held, [], 0, []
        self.looks = {q: unreal.load_asset("/Game/Kit/Materials/MI_Mark_%s_%d" % q) for q in NAMES}
        self.holes = [n for n in ("Hole%d" % i for i in range(MARKS)) if n in held.parts]
        self.free, self.riding, self.inks, self.wide = list(reversed(self.holes)), set(), {}, {}
        for i in range(BURSTS):
            a = held.parts.get("Chips%d" % i)
            if a:
                m = a.static_mesh_component
                self.inks[i] = m.create_dynamic_material_instance(0, m.get_material(0), "None")

    # ---- marks
    def spare(self, at, wide):
        """A mark to use: the oldest here if they are piling up, else a new one while there are any, then the farthest away of the oldest. wide: how far the new one reaches from its middle, cm."""
        here = [k for k, (n, p) in enumerate(self.used) if math.dist(p, at) * 100. < (wide + self.wide[n]) * .7]
        if len(here) >= STACK:
            return self.used.pop(here[0])[0]
        if self.free:
            return self.free.pop()
        eye = self.held.camera()[0]
        me = (eye.x / 100., eye.y / 100., eye.z / 100.)
        i = max(range(min(NEAR_OLD, len(self.used))), key=lambda k: math.dist(self.used[k][1], me))
        return self.used.pop(i)[0]

    def mark(self, at, face, kind, thing=None, way=None, size=1.):
        """Leaves a mark for good. thing: what it is on; if that moves, the mark goes with it."""
        if not self.holes:
            return
        wide = MARK[kind][0] * size * random.uniform(.85, 1.2) / 2.
        u, held, name = self.u, self.held, self.spare(at, wide)
        self.used.append((name, at))
        self.wide[name], a = wide, held.parts[name]
        a.decal.set_decal_material(self.looks[kind, random.randrange(len(CELLS[kind]))])
        if name in self.riding:
            self.riding.discard(name)
            a.detach_from_actor(u.DetachmentRule.KEEP_WORLD, u.DetachmentRule.KEEP_WORLD, u.DetachmentRule.KEEP_WORLD)
        up = across(face, (-face[1], face[0], 0.) if kind == "Wood" and abs(face[2]) < .7 else way)    # (boards on the kit's walls run level)
        side = (face[1] * up[2] - face[2] * up[1], face[2] * up[0] - face[0] * up[2], face[0] * up[1] - face[1] * up[0])    # (a decal's own +Z runs across its picture and its +Y down it)
        a.set_actor_location_and_rotation(u.Vector(*[c * 100. for c in at]), u.MathLibrary.make_rot_from_xz(u.Vector(*[-c for c in face]), u.Vector(*side)), False, True)
        a.set_actor_scale3d(u.Vector((BIG_DEEP if kind in ("Blood", "Scorch") else DEEP) / 10., wide / 10., wide / 10.))     # (each is 10 cm from the middle to every side)
        if thing is not None and moves(u, thing):
            keep = u.AttachmentRule.KEEP_WORLD
            a.attach_to_component(thing, "None", keep, keep, keep, False)
            self.riding.add(name)
        held.show(name, True)

    # ---- bursts
    def burst(self, at, face, kind):
        """Dust, and chips or splinters or sparks. kind: a line in BURST."""
        if sum(math.dist(q[1], at) < .5 and q[3] < .3 for q in self.held.puffs) < CLOUDS:    # (nine pellets in one wall are not nine clouds)
            self.held.puff_at(at, face, DUST[kind])
        eye = self.held.camera()[0]
        i = self.next
        if i not in self.inks or math.dist(at, (eye.x / 100., eye.y / 100., eye.z / 100.)) > FAR:
            return
        self.next = (i + 1) % BURSTS
        self.flying = [q for q in self.flying if q[0] != i] + [[i, 0., BURST[kind][7]]]
        u, m = self.u, self.inks[i]
        for k, v in told(kind, random.random()).items():
            m.set_scalar_parameter_value(k, v)
        m.set_vector_parameter_value("Face", u.LinearColor(face[0], face[1], face[2], 0.))
        for k, c in (("Light", BURST[kind][10]), ("Dark", BURST[kind][11])):
            m.set_vector_parameter_value(k, u.LinearColor(c[0], c[1], c[2], 1.))
        self.held.parts["Chips%d" % i].set_actor_location(u.Vector(*[c * 100. for c in at]), False, True)
        self.held.show("Chips%d" % i, True)

    def tick(self, dt):
        left = []
        for q in self.flying:
            q[1] += dt
            if q[1] >= q[2]:
                self.held.show("Chips%d" % q[0], False)
            else:
                self.inks[q[0]].set_scalar_parameter_value("Age", q[1])
                left.append(q)
        self.flying = left

    # ---- what the guns call
    def hit(self, what, at, face, name, thing, way):
        """A bullet has met something hard. what: hit, through, out or glance; name: the material; way: the way it is going now."""
        kind = look(name)
        self.burst(at, face, kind)
        if what == "glance" and kind in ("Stone", "Brick", "Tile", "Metal"):
            self.mark(at, face, "Scrape", thing, way)
        else:
            self.mark(at, face, kind, thing, size=1.25 if what == "out" and kind == "Wood" else 1.)

    def wound(self, at, face, way, iron=False, splash=True):
        """A bullet or a blade has gone into somebody. What it throws out lands on the wall behind and the floor under them. iron: one of the gallery's figures."""
        self.burst(at, face, "Metal" if iron else "Flesh")
        if iron or not splash:
            return
        down = (at[0] + way[0] * .5, at[1] + way[1] * .5, at[2])
        for a, b, size in ((at, tuple(p + w * BEHIND for p, w in zip(at, way)), 1.), (down, (down[0], down[1], down[2] - BELOW), .7)):
            h = self.held.meets(a, b, False)
            if h and h[3] is not None and look(h[2]) != "Water" and h[2] not in ("MI_Pane", "MI_Window", "MI_Room", "MI_Glass"):
                d = tuple(q - p for p, q in zip(a, b))
                far = math.sqrt(sum(c * c for c in d))
                self.mark(tuple(p + c / far * h[0] for p, c in zip(a, d)), h[1], "Blood", h[3], size=size)

    def scorch(self, at):
        """Dynamite has gone off here."""
        h = self.held.meets((at[0], at[1], at[2] + .4), (at[0], at[1], at[2] - 1.), False)
        if h and h[3] is not None and look(h[2]) != "Water":
            self.mark((at[0], at[1], at[2] + .4 - h[0]), h[1], "Scorch", h[3])


def moves(u, thing):
    """Is it part of something that can move, such as a train or a lift?"""
    try:
        return thing.get_editor_property("mobility") == u.ComponentMobility.MOVABLE
    except Exception:
        return False                                                   # the river, say
