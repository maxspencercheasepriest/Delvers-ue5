"""How the city has aged: where dirt, damp, moss, ichor, puddles, broken brick and fallen plaster go, how strong they are, and the graphics card's side of it.
Nothing is painted by hand and nothing is painted into the models. Each piece in a map is told a few things about where it stands: how far down its floor is, which water
is beside it, which growths are near, which pipe drips on it. Art/weather_map.py works those out from the map and writes Art/weather_*.tsv; tell() hands them over.
The material does the rest, for every dot: damp climbs a wall from its foot and stops at a ragged line, dirt lies in corners and joints, moss grows where it is damp.
  After moving things in a map:  python3 Art/weather_map.py      Pictures without Unreal: Art/weather_preview.py      Checks: Scripts/test_weather.py"""
import math

AGE = 1.                    # turns the lot up or down. 0 is as good as new
WIDE = 900.                 # cm: how far T_Weather goes before it comes round again
#            surface       dirt, damp, moss (rust on metal), ichor;  how readily it chips;  what is under its skin
TAKES = {"Brick": ((1., 1., .8, 1.), 1., (.27, .105, .055)), "Stone": ((.9, 1., 1., 1.), .45, (.30, .27, .21)), "Ashlar": ((.9, 1., 1., 1.), .3, (.30, .27, .21)), "MossStone": ((.8, 1., 1., 1.), .15, (.26, .24, .19)),
         "GreatStone": ((.9, 1., .9, 1.), .2, (.32, .29, .23)), "Cobble": ((1., 1., 1., 1.), 0., (0, 0, 0)), "Slate": ((.8, .9, .9, 1.), 0., (0, 0, 0)), "Planks": ((.8, .9, .35, 1.), 0., (0, 0, 0)), "Panel": ((.8, .8, .15, 1.), 0., (0, 0, 0)),
         "Earth": ((.5, 1., .8, 1.), 0., (0, 0, 0)), "TileWhite": ((1.25, .9, .3, 1.), 0., (0, 0, 0)), "TileGreen": ((1.25, .9, .3, 1.), 0., (0, 0, 0)), "TileFloor": ((1., .8, .2, 1.), 0., (0, 0, 0)), "Enamel": ((.9, .6, .1, 1.), 0., (0, 0, 0)),
         "Iron": ((.7, .7, 1., .8), 0., (0, 0, 0)), "Plate": ((.7, .7, 1., .8), 0., (0, 0, 0)), "Corrugated": ((.7, .7, 1., .8), 0., (0, 0, 0)), "BrickFlesh": ((1., 1., .5, 1.), .4, (.22, .06, .05)), "Posters": ((.7, .9, 0., .8), 0., (0, 0, 0)),
         "CarriageWood": ((.7, .6, .1, .8), 0., (0, 0, 0)), "Walnut": ((.6, .5, 0., .7), 0., (0, 0, 0)), "Cloth": ((.6, .6, .1, .8), 0., (0, 0, 0)), "Canvas": ((.7, .7, .15, .8), 0., (0, 0, 0))}
# How each kind of stuff wears, besides the dirt and damp they all get:  brick sweats salt above the damp line; stone blackens where rain doesn't reach and grows lichen; bare wood goes
# silver and rots from the foot; paint and varnish peel off; iron breaks out in rust that runs; glazed tile gets limescale and black mould in its joints; cloth is spotted with mildew
# and ringed where it dried; what is walked on is polished, with mud in the joints
#        surface          which of those, how much of it, what settles on it (salt, lichen, limescale, fading), what comes out from under it (bare wood, rust, old glaze, mud)
OWN = {"Brick": ("salt", 1., (.34, .32, .28), (.20, .09, .05)), "BrickFlesh": ("salt", .6, (.30, .27, .24), (.20, .07, .05)),
       "Stone": ("soot", .8, (.23, .24, .15), (.30, .27, .21)), "Ashlar": ("soot", 1., (.25, .25, .17), (.33, .30, .23)), "MossStone": ("soot", .7, (.17, .20, .11), (.25, .24, .18)), "GreatStone": ("soot", 1., (.24, .23, .15), (.34, .31, .24)),
       "Planks": ("rot", 1., (.0, .0, .0), (.135, .118, .098)), "Panel": ("peel", 1., (.0, .0, .0), (.15, .10, .06)), "Enamel": ("peel", .7, (.0, .0, .0), (.10, .035, .012)), "CarriageWood": ("peel", .55, (.0, .0, .0), (.12, .075, .04)),
       "Walnut": ("peel", .4, (.0, .0, .0), (.11, .065, .035)), "Iron": ("rust", 1., (.0, .0, .0), (.17, .055, .016)), "Plate": ("rust", 1., (.0, .0, .0), (.16, .052, .015)), "Corrugated": ("rust", 1., (.0, .0, .0), (.18, .06, .018)),
       "TileWhite": ("scale", 1., (.36, .35, .31), (.26, .19, .09)), "TileGreen": ("scale", 1., (.30, .32, .27), (.09, .10, .04)), "TileFloor": ("tread", 1., (.0, .0, .0), (.11, .085, .055)),
       "Cobble": ("tread", 1., (.0, .0, .0), (.085, .062, .040)), "Slate": ("tread", .7, (.0, .0, .0), (.09, .075, .055)), "Earth": ("tread", .3, (.0, .0, .0), (.08, .06, .04)),
       "Cloth": ("mildew", 1., (.22, .20, .17), (.10, .085, .05)), "Canvas": ("mildew", 1., (.26, .24, .19), (.12, .10, .06)), "Posters": ("mildew", .7, (.24, .21, .15), (.14, .10, .05))}
KINDS = {"salt": 1., "soot": 2., "rot": 3., "peel": 4., "rust": 5., "scale": 6., "tread": 7., "mildew": 8.}
MOSS, RUST = (.040, .052, .018), (.115, .036, .010)
LIMED = {"Brick": 1., "Ashlar": .55, "Stone": .3}                       # what was ever plastered or limewashed, and how much of it still is
METAL = ("Iron", "Plate", "Corrugated")
NONE = ((0., 0., 0., 0.), 0., (0., 0., 0.))

# what a piece is told, and where among its own numbers (Unreal's custom primitive data). Lengths are cm, from the piece's own origin and the way it faces. A piece that was
# told nothing (guns, people, trains) has noughts, and stays clean
AT = {"Stands": 0, "Drip1": 4, "Drip2": 8, "Sick1": 12, "Sick2": 16, "Sick3": 20, "Sick4": 24, "More": 28}
#   Stands: which map (1 the Delve, 2 the square; 0 is nowhere), how high its floor is, how high the water beside it is, how much that water counts
#   Drip: where a pipe drips from, and how wide.  Sick: the middle of a growth, and how far it soaks.  More: how much plaster it still wears, how high it stands on the map
FLOATS = 32
LEANERS = ("Roof_", "House_Roof", "House_Gable", "Chimney", "IchorLamp_PostDead", "Gravestone", "Tomb", "Ga_Urn", "St_Semaphore")   # what may lean or sink: Art/weather_map.py says how much
NOWHERE = -1e5              # no floor under it

# the picture of every place where something meets the ground: how much of the map it covers (cm), where the Delve and the square lie on it, and what black and white mean as heights
GROUND = {"size": (81920., 81920.), "Delve": (0., 0.), "Square": (0., 0.), "low": -3000., "high": 8000.}
try:
    import ground_marks
    GROUND.update(ground_marks.GROUND)
except ImportError:
    pass

LOOK = """float3 n = abs(N);
float2 u = n.z > .7 ? W.xy : float2(n.x > n.y ? W.y : W.x, 1. - W.z);
return Texture2DSampleLevel(T, TSampler, u * K, log2(max(1., Far * .001 * 2048. / WIDE * K)));"""
# how close the nearest thing standing on the ground is: 1 touching, 0 well away. Two floors can lie one above the other: the heights in the picture only say which is meant,
# as Unreal squeezes them to within a metre or so. How far this dot is off the floor comes from the piece
MEETS = """if (A.x < .5) return 0.;
float h = P.z - A.y;
if (abs(h) > 90.) return 0.;
float2 u = frac(W.xy + (A.x > 1.5 ? float2(SQUARE) : float2(DELVE)));
float4 k = Texture2DSampleLevel(T, TSampler, u, log2(max(1., Far * .001 * 8192. / SIZE)));
float z = Q.y + P.z, a = LOW + k.g * (HIGH - LOW), b = LOW + k.a * (HIGH - LOW), da = z - a, db = z - b;
float s = abs(da) < abs(db) ? k.r : k.b, d = min(abs(da), abs(db));
return s * saturate(2. - d / 150.) * (1. - smoothstep(25., 85., abs(h))) * AGE;"""
# dirt, water, moss and ichor
AGED = """if (A.x < .5) return float4(0., 0., 0., 0.);
float h = P.z - A.y, up = saturate(N.z), wall = saturate(1.3 - abs(N.z) * 1.7), has = step(-90000., A.y);
float rise = 40. + 130. * L.r;
float foot = has * wall * step(-60., h) * (1. - smoothstep(rise * .6, rise, h + (M.r - .5) * 40.));
float splash = has * wall * step(-60., h) * exp(-max(h, 0.) / 55.) * (.35 + .65 * M.r);
float t = P.z - A.z + (L.r - .5) * 70.;
float edge = A.w * (1. - smoothstep(45., 125., t)), slime = A.w * (1. - smoothstep(10., 60., t));
float drip = 0.; float4 D = D1;
for (int i = 0; i < 2; i++) {
    float down = D.z - P.z, far = length(P.xy - D.xy) + (L.g - .5) * D.w * .8;
    drip = max(drip, step(.1, D.w) * step(0., down) * (1. - smoothstep(D.w * .35, D.w * (1. + up * .8), far)) * (.5 + .5 * L.g) * exp(-down * .0014));
    D = D2;
}
float sick = 0.; float4 S = S1;
for (int j = 0; j < 4; j++) {
    sick = max(sick, step(.1, S.w) * (1. - smoothstep(.45, 1.05, length(P - S.xyz) / max(S.w, .1) + (L.r - .5) * .55 + (M.g - .5) * .18)));
    S = j == 0 ? S2 : j == 1 ? S3 : S4;
}
float ground = has * up * (1. - smoothstep(15., 40., abs(h)));
float pool = ground * smoothstep(.60, .84, L.r * .92 + (M.r - .5) * .10 + drip * .45 + edge * .15);
float damp = max(max(foot, edge), max(drip * .9, sick * .5));
float wet = max(damp * .62, pool);
float high = has * step(250., h) * up;
float moss = smoothstep(.50, .80, L.a * .55 + M.a * .45 + damp * .30 + slime * .30 + high * .12 - pool * .5) * saturate(damp * 1.5 + slime + high * .7);
float runs = wall * smoothstep(.45, .95, L.g) * .65, soot = saturate(-N.z) * .35;
float dirt = 1. - (1. - G * .80) * (1. - runs) * (1. - foot * .35) * (1. - splash * .75) * (1. - soot) * (1. - .40 * smoothstep(.50, .85, L.b)) * (1. - ground * .30 * M.r);
return saturate(float4(dirt, wet, moss, sick) * Takes) * AGE;"""
# how far the brick has chipped, and how much plaster is still on it
BROKEN = """if (A.x < .5) return float2(0., 0.);
float wall = step(abs(N.z), .5), h = P.z - A.y, low = 1. - smoothstep(40., 190., h);
float f = L.b + (M.b - .5) * .16;
float cover = Q.x * Lime, on = step(.1, cover) * wall * (1. - smoothstep(.60, .63, f + low * .16 + (1. - cover) * .30 + E.w * .20));
float chip = step(.1, Chips) * wall * smoothstep(0., .05, f + low * .07 - .97 + .22 * Chips) * (1. - on);
return float2(chip, on) * AGE;"""
# the wear that only this kind of stuff has (OWN above): what has settled on it, how much it has darkened, how much of what is underneath shows, and how much duller (or, under 0, smoother) it is
WEARS = """if (A.x < .5 || Kind < .5) return float4(0., 0., 0., 0.);
float h = P.z - A.y, up = saturate(N.z), wall = saturate(1.3 - abs(N.z) * 1.7), has = step(-90000., A.y), low = has * exp(-max(h, 0.) / 70.);
float4 x = float4(0., 0., 0., 0.);
[branch] if (Kind < 1.5) {
    float rise = 40. + 130. * L.r, band = (h - rise * 1.12) / 30.;
    float salt = has * wall * exp(-band * band) * smoothstep(.40, .72, M.b * .55 + L.a * .45);
    x = float4(salt * .75, 0., 0., salt * .1);
} else [branch] if (Kind < 2.5) {
    float crust = smoothstep(.52, .74, L.r * .55 + M.r * .30 + L.b * .15 + saturate(-N.z) * .35) * (1. - .6 * up);
    float lichen = smoothstep(.77, .83, M.b * .8 + L.a * .2) * smoothstep(.35, .6, L.a) * (.45 + .55 * up);
    float washed = wall * smoothstep(.60, .95, 1. - L.g) * smoothstep(.5, .8, L.b) * .35;
    x = float4(lichen * .7, crust * .62, washed * (1. - crust), crust * .15 + lichen * .1);
} else [branch] if (Kind < 3.5) {
    float rot = low * wall * smoothstep(.35, .75, M.r * .6 + L.r * .4 + E.y * .3), silver = smoothstep(.30, .75, L.r * .6 + L.b * .4) * (1. - saturate(E.y * 1.6)) * (1. - rot);
    x = float4(0., rot * .7, silver * .42, silver * .12 + rot * .15);
} else [branch] if (Kind < 4.5) {
    float f = L.b * .72 + M.b * .28 + low * .14 + E.y * .10, off = smoothstep(.70, .725, f), lip = smoothstep(.66, .70, f) * (1. - off);
    x = float4(0., lip * .45, off * .85, off * .30);
} else [branch] if (Kind < 5.5) {
    float f = M.b * .40 + L.r * .38 + M.r * .22 + E.y * .18 + low * .08, core = smoothstep(.56, .66, f), halo = smoothstep(.42, .58, f) * .35, run = wall * smoothstep(.55, .92, L.g) * smoothstep(.35, .6, L.r) * .5;
    x = float4(0., core * M.a * .5, max(core * .85, max(halo, run)), core * .35 + halo * .2);
} else [branch] if (Kind < 6.5) {
    float lime = wall * smoothstep(.62, .92, M.g * .5 + L.g * .5) * smoothstep(.45, .7, L.a) * .45, mould = J * smoothstep(.38, .66, L.r * .6 + M.a * .25 + E.y * .5), old = smoothstep(.35, .8, L.b) * .30;
    x = float4(lime * (1. - J), mould * .85, old, lime * .35 + old * .12);
} else [branch] if (Kind < 7.5) {
    float trod = up * (1. - J) * smoothstep(.38, .66, L.r * .7 + L.a * .3), mud = J * up * (.5 + .5 * M.r);
    x = float4(0., 0., mud * .7, mud * .25 - trod * .16);
} else {
    float spots = smoothstep(.70, .80, M.a * .8 + M.b * .2) * smoothstep(.35, .65, L.r), ring = saturate(1. - abs(L.r - .58) * 28.) + .6 * saturate(1. - abs(L.r - .72) * 34.), pale = smoothstep(.4, .9, L.a) * .35;
    x = float4(pale, spots * .65, saturate(ring) * .55, 0.);
}
return x * Much * AGE;"""
# J: how hollow the dot is (joints are 1)
COLOUR = """if (A.x < .5) return B;
float lum = dot(B, float3(.3, .6, .1));
float3 c = lerp(B * (dot(Takes, float4(1., 1., 1., 1.)) > 0. ? 1.34 : 1.), Raw * (.12 + .3 * M.r + 5. * lum) * (1. - J * .8), C.x * .7);
float3 lime = float3(.235, .195, .140) * (.45 + .85 * L.r) * (.88 + .24 * M.g) * (1. - .5 * smoothstep(.80, .84, M.b));
c = lerp(c, lime, C.y) * (1. - saturate(C.y * (1. - C.y) * 4.) * .6);
c = lerp(c, Under * (.35 + 4.5 * lum + .25 * M.r), X.z * (1. - C.y));
c = lerp(c, Settled * (.55 + 3. * lum + .3 * M.r), X.x * (1. - C.y));
c *= 1. - X.y * (1. - C.y);
float yellow = C.y * smoothstep(.30, .85, L.r), crack = C.y * saturate(1. - abs(M.b - .62) * 70.) * smoothstep(.4, .7, L.a);
c *= lerp(float3(1., 1., 1.), float3(.86, .70, .46), yellow * .7) * (1. - crack * .6);
c *= 1. - J * (.25 + .50 * E.x);
c *= lerp(float3(1., 1., 1.), float3(.36, .30, .24), E.x);
c = lerp(c, Bleed * (.45 + 1.1 * M.a), saturate(E.z * (.75 + J * .6)));
float deep = saturate((E.y + J * .22 - .70) * 4.5) * step(.3, U);
c = lerp(c, float3(.26, .25, .22) * (.4 + 1.6 * lum + .5 * M.g), .45 * saturate(1. - abs(E.y - .16) * 9.) * (1. - U) * step(.05, E.y) * smoothstep(.45, .8, M.b));
c *= lerp(1., .56, saturate(E.y * 1.35));
float silt = step(.3, U) * smoothstep(.10, .30, E.y) * (1. - smoothstep(.34, .60, E.y));
c = lerp(c, float3(.085, .066, .042) * (.6 + .8 * M.r), silt * .45);
float murk = deep * smoothstep(.78, 1., E.y);
c = lerp(c * lerp(1., .62, deep), lerp(float3(.012, .012, .008), float3(.020, .004, .008), saturate(E.w * 1.4)), murk * .78);
return lerp(c, lum * float3(.26, .08, .17) + float3(.007, .0015, .005), E.w * .88);"""
# a puddle is a mirror only where no scum lies on it. Film: whether water lies on it and shines, or soaks in and only darkens it (sheen.py)
ROUGH = """if (A.x < .5) return R;
float r = saturate(lerp(R, .93, max(C.x, C.y)) + X.w * (1. - C.y));
r = lerp(r, max(r, .88), max(E.x * .7, E.z));
r = lerp(r, lerp(r * .93, .17, Film), saturate(E.y * 1.6) * .85 * (1. - E.z * .6));
r = lerp(r, .30, E.w * .7);
return lerp(r, .045 + .11 * smoothstep(.55, .85, M.a * .7 + M.r * .3), saturate((E.y + J * .22 - .70) * 4.5) * step(.3, U));"""
# U: how far it faces up
BUMPS = """if (A.x < .5) return B;
float deep = saturate((E.y + J * .22 - .70) * 4.5) * step(.3, U);
float3 n = lerp(B, float3(0., 0., 1.), max(deep * .97, C.y * .75));
return normalize(n + float3(L.r - .5, L.a - .5, 0.) * .13 * AGE * (1. - deep));"""


def code(words):
    g = GROUND
    for k, v in (("SQUARE", "%r, %r" % g["Square"]), ("DELVE", "%r, %r" % g["Delve"]), ("SIZE", repr(g["size"][0])), ("LOW", repr(g["low"])), ("HIGH", repr(g["high"])), ("WIDE", repr(WIDE)), ("AGE", repr(AGE))):
        words = words.replace(k, v)
    return words


def looks(surface):
    """What a surface's material is told: name: a number or a colour."""
    takes, chips, raw = TAKES.get(surface, NONE)
    kind, much, pale, bare = OWN.get(surface, (None, 0., (0., 0., 0.), (0., 0., 0.)))
    return {"Kind": KINDS.get(kind, 0.), "Much": much, "Settled": pale + (1.,), "Under": bare + (1.,), "Takes": takes, "Chips": chips, "Lime": LIMED.get(surface, 0.), "Raw": raw + (1.,), "Bleed": (RUST if surface in METAL else MOSS) + (1.,)}


def read(path):
    """{line of the map: (its numbers, how far it leans (degrees, about its length and across it), how far it has sunk (cm))}"""
    got = {}
    with open(path) as f:
        for l in f:
            name, numbers, lean = l.rstrip("\n").split("\t")
            v = [0.] * FLOATS
            for q in numbers.split():
                i, n = q.split(":")
                v[int(i)] = float(n)
            got[name] = (v, tuple(map(float, lean.split())) or None)
    return got


def called(row):
    """What a line of a map goes by in the list: the model and where it stands."""
    return " ".join(row.split("\t")[1:6])


def plain(row, layout):
    """For something put in the map since Art/weather_map.py was last run: dirt and wear, but nothing that needs to know where its floor is."""
    v = [0.] * FLOATS
    v[0], v[1], v[2], v[29] = 1. if layout == "lantern_row" else 2., NOWHERE, NOWHERE, float(row.split("\t")[4])
    return v, None


def tell(rows, actors, layout, path, unreal):
    """Hands every piece its numbers, and leans what leans. rows, actors: the map's lines and what they put down. It may be done again and again: the lean is from the map's line."""
    known, new = read(path), 0
    for row, a in zip(rows, actors):
        q = row.split("\t")
        if q[0] != "mesh" or a is None or q[1].startswith("Fx_"):      # (smoke keeps numbers of its own there)
            continue
        v, lean = known.get(called(row)) or plain(row, layout)
        new += called(row) not in known
        c = a.static_mesh_component
        for i in range(0, FLOATS, 4):
            c.set_default_custom_primitive_data_vector4(i, unreal.Vector4(*v[i:i + 4]))
        if lean:
            pitch, roll, down = lean
            a.set_actor_location_and_rotation(unreal.Vector(float(q[2]), float(q[3]), float(q[4]) - down), unreal.Rotator(roll=roll, pitch=pitch, yaw=float(q[5])), False, True)
        elif q[1].startswith(LEANERS) and abs(a.get_actor_rotation().pitch) + abs(a.get_actor_rotation().roll) > .001:   # it leant before, and doesn't now
            a.set_actor_location_and_rotation(unreal.Vector(float(q[2]), float(q[3]), float(q[4])), unreal.Rotator(yaw=float(q[5])), False, True)
    return new
