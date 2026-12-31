"""What moves in the city besides the smoke: washing, banners, curtains and chains that sway, drops that land in puddles, steam out of split pipes
and street grates, drops from the cavern's ceiling, moths round the lanterns, dust in the air and spores by the growths. Every bit of it is worked out by the graphics card, so nothing here runs while you play.
The numbers are at the top; the sums (in the graphics card's own language) are under them, and Scripts/test_stir.py runs those very sums.
Lengths are cm in Unreal's directions, times are seconds. Plain numbers, no Unreal: build_lantern_row.py draws it."""
import math
import os

#        what hangs     (which of its materials move, how high its top is, how long it hangs, how far its foot goes, cloth 1 or chain 0, 1 against a wall or -1 out in the draughts)
#                       (no length: as long as the model is, and how far it goes is then a share of that)
SWAY = {"Te_Washing": (("Canvas", "Cloth"), 0., 160., 30., 1., -1.),
        "Banner_": (("Cloth", "Gilt"), 0., 520., 15., 1., 1.),
        "Banner": (("Cloth", "Gilt"), 0., 320., 13., 1., 1.),
        "Mast_": (("Cloth", "Gilt"), 675., 350., 26., 1., -1.),
        "Th_Curtain": (("Cloth", "Gilt"), 830., 720., 15., 1., 0.),
        "Th_Clothes": (("Cloth", "Canvas"), 170., 135., 4., 1., 0.),
        "Chain_Long": (("Iron",), 0., 1110., 24., 0., 0.),
        "Trace_Chain": (("Iron",), 0., None, .045, 0., 0.),
        "Trace_Cable": (("Notices",), 0., None, .05, .2, 0.),
        "Trace_Curtain": (("Canvas",), 0., None, .05, 1., 0.)}
#        the draught that blows through the streets: which way, how far from one gust to the next (cm), and how long until the next one comes (seconds)
DRAUGHT = dict(WINDX=.8, WINDY=.6)
GUSTS = dict(APART=7000., EVERY=15.)
SWAY_FAR = 4500.                                                       # nothing further off than this sways: you couldn't see it, and it costs
SWAYING = ("Canvas", "Cloth", "Iron", "Notices")                                 # pictures there is a swaying copy of (Gilt has a plain one of its own)

#        dust in the air, always round you and nowhere else: how big a box of it (cm), how many, how wide each is, how fast it drifts (cm a second)
MOTES = dict(BOX=900., MANY=420, WIDE=.16, DRIFT=(3.1, 1.9, -1.1))
ROW = 50                                                               # how many specks are numbered along the picture before the next row starts (stir_kit.py)
#        spores: how far from the growth they start, how far up they go, seconds for the whole way, how far they wander, how wide each is, how brightly they glow
SPORES = dict(MANY=34, AROUND=420., RISE=230., LIFE=17., SWAY=46., WIDE=.75, GLOW=.9)
#        moths: how many to a lantern, how close and how wide they circle, how wide a wing is
MOTHS = dict(MANY=5, NEAR=15., WIDE=30., WING=2.6)
#        a drop: seconds from one to the next (and up to how much more), when in that time it lands
DROPS = dict(EVERY=2.8, MORE=2.4, LAND=1.5, BEADS=7)
ROOF = 900.                                                            # the highest roof a drop can fall from and still land on time
RINGS = dict(RUN=34., WAVE=5.2)                                        # how fast the rings in a puddle run (cm a second), and from crest to crest (cm)
#        steam: how many puffs, seconds each lives, how far it is thrown, how far it spreads and rises, how big it starts and ends
JET = dict(MANY=12, LIFE=1.15, FAR=135., WIDE=46., RISE=62., SIZE0=14., SIZE1=78., STRONG=.80)
#        steam out of a grate in the street: the same, and how far the draught carries it before it is gone
VENT = dict(MANY=13, LIFE=5.2, RISE=340., WIDE=62., LEAN=130., SIZE0=50., SIZE1=165., STRONG=.50)
#        drops from the cavern's ceiling, which is too high to see: they are first seen HIGHEST up at most, at MANY places round one pool as wide as POOL, and each throws up BEADS
FALL = dict(MANY=5, HIGHEST=2600., EVERY=3.1, MORE=1.9, LAND=2.4, BEADS=8, POOL=78.)
HISS = (.16, 900.)                                                     # how loud a jet is, and from how far off you hear it (cm)
FAR = {"Fx_Moths": 3200., "Fx_Spores": 3500., "Fx_Leak": 3000., "Fx_Jet": 6000., "Leak_Puddle": 5000., "Leak_Pipe": 7000., "Fx_Vent": 7000., "Street_Grate": 5000., "Fx_Fall": 5000., "Fall_Pool": 6000., "Te_Washing_A": 9000., "Te_Washing_B": 9000.}  # how far off each is drawn

#        where the flame of each lantern is from its model's origin
LANTERNS = {"IchorLamp_Wall": (0., 78., 8.), "IchorLamp_Post": (0., 92., 282.)}
LAMP_EVERY, SPORE_EVERY = 1100., 1500.                                 # no two lots of moths, or of spores, closer than this
GROWN = ("Growth", "Heart_Great", "Ooze_Pool", "St_Growth", "In_Growth", "Ga_Growth", "Do_Growth", "Go_Growth", "Th_Growth")
WHOLE = ("Growth_Minster", "Do_Growth_Ribs", "Go_Growth_Front", "Th_Growth_House")   # as big as a building: where their origin is says nothing

# ---- the graphics card's sums. T: seconds. F: a number from 0 to 1, different for each thing that is put down. U: which corner of which speck
# how far a bit of cloth or chain has moved, in its model's own directions. L: where it is on the model
# HOW: what kind it is and where in its swing it starts, in one number (how() below), as there is only room for four beside weather.py's
SWAY_MOVE = """if (abs(FAR) < .01) return float3(0., 0., 0.);
float F = frac(HOW), kind = HOW - F, FLAP = kind < .5 ? 0. : kind < 1.5 ? .2 : 1., WALL = kind > 2.5 && kind < 3.5 ? 1. : 0.;
float d = saturate((TOP - L.z) / max(LONG, 1.)), w = sqrt(981. / max(LONG, 1.)), p = F * 6.2831853 + L.x * .012 * FLAP;
float gust = .6 + .4 * sin(T * .31 + F * 6.2831853) * sin(T * .19 + F * 10.7);
float s = sin(T * w + p) * .7 + sin(T * w * .53 + p * 2.3) * .3, bend = lerp(d, d * d, FLAP);
float r = sin(T * w * 1.7 - d * 4. + L.x * .045 + p);
if (kind > 3.5) {
    float blow = pow(.5 + .5 * sin(T * 6.2831853 / EVERY - F * 6.2831853), 3.) * (.8 + .2 * sin(T * .23));
    gust = .3 + .75 * blow; float y = FAR * (gust * bend * s + 1.1 * blow * bend + .30 * (.4 + blow) * d * r), x = .1 * FAR * d * sin(T * w * .8 + p);
    return float3(x, y, (x * x + y * y) / (2. * max(LONG * d, 1.)));
}
float y = WALL > .5 ? FAR * gust * bend * (.5 + .5 * s) + FLAP * FAR * .11 * d * (1. + r) : FAR * gust * bend * s + FLAP * FAR * .22 * d * r;
float x = FAR * d * (.5 * (1. - FLAP) * gust * cos(T * w * .97 + p) + .08 * FLAP * sin(T * w * .8 + p));
return float3(x, y, (x * x + y * y) / (2. * max(LONG * d, 1.)));"""
# dust. C: where you are, in boxes, less the whole ones. Gives back where the corner is from your eyes
# (their numbers go in rows of ROW: Unreal keeps a place on a picture so roughly that past 256 the corners of one speck fell to the next, and each was drawn as a line across the street.
# abs: Unreal turns pictures upside down as they come in, and with them the way the rows count)
MOTE_MOVE = """float i = floor(U.x); if (i < 0.) return float3(0., 0., -30000.);
i += ROW * abs(floor(U.y));
float2 c = (frac(U) - .5) / .8;
float3 h = frac(i * float3(.7549, .5698, .3247) + .137), p = frac(h - C + T * float3(DRIFTX, DRIFTY, DRIFTZ) / BOX + sin(T * float3(.21, .17, .26) + h.yzx * 40.) * .014) - .5;
float far = length(p) * BOX, edge = saturate((.5 - max(max(abs(p.x), abs(p.y)), abs(p.z))) * 9.) * saturate((far - 28.) / 40.);
float s = max(WIDE * (.6 + .9 * h.x), far * .0011) * edge;
return p * BOX + (ResolvedView.ViewRight * c.x + ResolvedView.ViewUp * c.y) * s;"""
SPORE_MOVE = """float i = floor(U.x); if (i < 0.) return float3(0., 0., 0.);
float2 c = (frac(U) - .5) / .8;
float3 h = frac(i * float3(.7549, .5698, .3247) + F);
float t = frac(T / LIFE * (.8 + .4 * h.z) + h.y), a = 6.2831853 * frac(h.x + h.y * 7.);
float3 p = float3(cos(a), sin(a), 0.) * sqrt(h.x) * AROUND + float3(sin(T * .43 + h.y * 40.), cos(T * .37 + h.x * 40.), 0.) * SWAY;
p.z = 15. + h.z * 60. + RISE * t + sin(T * .6 + h.x * 30.) * 9.;
float s = WIDE * (.6 + .8 * h.z) * smoothstep(0., .15, t) * smoothstep(1., .75, t);
return p + (ResolvedView.ViewRight * c.x + ResolvedView.ViewUp * c.y) * s;"""
# moths: two wings each. First where it is now and a moment later, which is the way it is flying
MOTH_MOVE = """float n = floor(U.x); if (n < 0.) return float3(0., 0., 0.);
float i = floor(n * .5), side = frac(n * .5) > .25 ? 1. : -1.; float2 c = (frac(U) - .1) / .8;
float3 h = frac(float3(.618, .7549, .5698) * (i + 1.) + F), p[2];
for (int k = 0; k < 2; k++) {
    float t = T + k * .03 + h.x * 90., way = h.y > .5 ? 1. : -1.;
    float a = way * t * (2.1 + 1.5 * h.x) + 1.3 * sin(t * 1.9 + h.z * 6.) + .3 * sin(t * 5.3);
    float r = NEAR + WIDE * h.z * (.55 + .45 * sin(t * 1.27 + h.x * 9.)) + 24. * pow(.5 + .5 * sin(t * .47 + h.y * 6.), 8.);
    p[k] = float3(cos(a) * r, sin(a) * r, 11. * sin(t * 1.6 + h.x * 6.) + 6. * sin(t * 4.1 + h.z * 6.));
}
float3 f = normalize(p[1] - p[0] + float3(.001, 0., 0.)), s = normalize(cross(f, float3(0., 0., 1.)) + float3(0., .001, 0.)), u = cross(s, f);
float b = .35 + 1.05 * sin(T * (47. + 9. * h.y) + h.x * 6.), w = WING * (.75 + .5 * h.x);
return p[0] + (s * side * cos(b) + u * sin(b)) * c.x * w + f * (c.y - .5) * w * 1.1;"""
MOTH_SHAPE = """float2 c = (frac(U) - .1) / .8; float2 q = float2(c.x - .42, (c.y - .5) * (1.55 - .5 * c.x)); return 1. - smoothstep(.40, .47, length(q));"""
# a drop: it swells at the roof, lets go, falls as things fall, and throws up a few beads where it lands. HIGH: how far down the floor is
DROP_MOVE = """float n = floor(U.x); if (n < 0.) return float3(0., 0., 0.);
float2 c = (frac(U) - .5) / .8;
float every = EVERY + MORE * F, now = frac(T / every + F) * every, fall = sqrt(2. * HIGH / 981.), t = now - (LAND - fall), b = now - LAND;
float3 at = float3(0., 0., 0.); float w = 0., tall = 0.;
if (n < .5) {
    if (t < 0.) { w = .8 * saturate(now / max(LAND - fall, .05)); tall = w * 1.3; at.z = HIGH; }
    else if (b < 0.) { w = .8; tall = 1.1 + 981. * t * .011; at.z = HIGH - 490.5 * t * t; }
} else {
    float h = frac(n * .618 + F), last = .22 + .13 * h, a = n * 6.2831853 / BEADS + h, k = b / last;
    if (k > 0. && k < 1.) { w = tall = .75 * (1. - .6 * k); at = float3(cos(a), sin(a), 0.) * (18. + 34. * h) * b; at.z = 490.5 * last * b - 490.5 * b * b; }
}
return at + ResolvedView.ViewRight * c.x * w + float3(0., 0., 1.) * c.y * tall;"""
# which way a puddle leans where its drop landed. P: cm from the middle
RING_LEAN = """float every = EVERY + MORE * F, age = frac(T / every + F) * every - LAND, far = length(P) + .3;
if (age < 0.) age += every;
float past = far - RUN * age, wide = 3.5 + 7. * age;
float tall = exp(-past * past / (wide * wide)) * exp(-1.7 * age) * saturate(1.5 - far / 45.);
return normalize(float3(P / far * cos(past * 6.2831853 / WAVE) * tall * .75 + .012 * float2(sin(P.y * .21 + T * 1.1), cos(P.x * .19 - T * .9)), 1.));"""
# the same all over the puddles in the streets, under a roof too high to see: one drop to each square of 70 cm. P: how many squares along
RAIN_LEAN = """float2 q = floor(P), f = frac(P) - .5; float h = frac(sin(dot(q, float2(12.71, 31.17))) * 437.585), g = frac(h * 57.31 + .17);
float every = 1.8 + 2.8 * h, age = frac(T / every + g) * every; float2 d = (f - (float2(h, g) - .5) * .3) * 70.;
float far = length(d) + .3, past = far - RUN * age, wide = 3.5 + 7. * age;
float tall = exp(-past * past / (wide * wide)) * exp(-1.9 * age) * saturate(1.6 - far / 15.);
return normalize(float3(d / far * cos(past * 6.2831853 / WAVE) * tall * .6, 1.));"""
# steam. D: which way it is blown. It comes in gusts, and each puff is as thick as the gust it left in
JET_MOVE = """float i = floor(U.x); if (i < 0.) return float3(0., 0., 0.);
float2 c = (frac(U) - .5) / .8; float3 h = frac(i * float3(.6180, .7549, .5698) + F);
float t = frac(T / LIFE + i / MANY), s = lerp(SIZE0, SIZE1, t) * (.75 + .5 * h.y), a = 6.2831853 * h.z + (h.x - .5) * 3. * t, go = 1. - pow(1. - t, 2.2);
float2 q = float2(c.x * cos(a) - c.y * sin(a), c.x * sin(a) + c.y * cos(a)) * s;
float3 side = float3(-D.y, D.x, 0.), at = D * FAR * go + side * (h.x - .5) * WIDE * t + float3(0., 0., (h.z - .5) * WIDE * t + RISE * t * t);
return at + ResolvedView.ViewRight * q.x + ResolvedView.ViewUp * q.y;"""
JET_THICK = """float i = floor(U.x); if (i < 0.) return 0.;
float t = frac(T / LIFE + i / MANY), w = fmod(i, 3.), m = w < .5 ? K.r : w < 1.5 ? K.g : K.b, left = T - t * LIFE;
float gust = .30 + .70 * smoothstep(-.4, .6, sin(left * .9 + F * 6.28) + .5 * sin(left * 2.3 + F * 17.));
return saturate(m - .30 * t) * 1.5 * STRONG * gust * smoothstep(0., .05, t) * pow(1. - t, 1.4);"""
# steam out of a grate: it comes up over the whole of it, and the higher it is, the more the draught has it
VENT_MOVE = """float i = floor(U.x); if (i < 0.) return float3(0., 0., 0.);
float2 c = (frac(U) - .5) / .8; float3 h = frac(i * float3(.6180, .7549, .5698) + F);
float t = frac(T / LIFE + i / MANY), s = lerp(SIZE0, SIZE1, pow(t, .7)) * (.75 + .5 * h.y), a = 6.2831853 * h.z + (h.x - .5) * 2. * t;
float2 q = float2(c.x * cos(a) - c.y * sin(a), c.x * sin(a) + c.y * cos(a)) * s;
float blow = LEAN * t * t * (.7 + .3 * sin(T * .42 + F * 6.2831853));
float3 at = float3((h.x - .5) * WIDE * (1. + t) + sin(T * .6 + h.y * 9.) * 14. * t + WINDX * blow, (h.z - .5) * WIDE * (.6 + t) + cos(T * .5 + h.x * 9.) * 14. * t + WINDY * blow, 8. + RISE * t * (1.25 - .25 * t));
return at + ResolvedView.ViewRight * q.x + ResolvedView.ViewUp * q.y;"""
VENT_THICK = """float i = floor(U.x); if (i < 0.) return 0.;
float t = frac(T / LIFE + i / MANY), w = fmod(i, 3.), m = w < .5 ? K.r : w < 1.5 ? K.g : K.b, left = T - t * LIFE;
float gust = .55 + .45 * smoothstep(-.6, .6, sin(left * .5 + F * 6.28) + .5 * sin(left * 1.3 + F * 17.));
return saturate(m - .30 * t) * 1.5 * STRONG * gust * smoothstep(0., .10, t) * pow(1. - t, 1.1);"""
# where each of the drops round a pool lands, and when: shared by the drops and by the pool's rings. j: which one
FALLS_AT = """float g = frac(j * .618 + F), a = j * 2.4 + F * 6.2831853, every = EVERY + MORE * g, now = frac(T / every + frac(j * .3819 + F * 3.)) * every;
float2 spot = float2(cos(a), sin(a)) * POOL * (.15 + .6 * g);"""
FALL_MOVE = """float n = floor(U.x); if (n < 0.) return float3(0., 0., 0.);
float2 c = (frac(U) - .5) / .8; float j = floor(n / (BEADS + 1.)), k = n - j * (BEADS + 1.);
""" + FALLS_AT + """
float t = now - (LAND - sqrt(2. * HIGH / 981.)), b = now - LAND, w = 0., tall = 0.; float3 at = float3(spot, 0.);
if (k < .5) {
    if (t > 0. && b < 0.) { w = 1.1; tall = 2. + 981. * t * .022; at.z = HIGH - 490.5 * t * t + tall * .5; }
} else {
    float h = frac(k * .618 + g), last = .26 + .20 * h, e = k * 6.2831853 / BEADS + h, u = b / last;
    if (u > 0. && u < 1.) { w = tall = 1.15 * (1. - .6 * u); at = at + float3(cos(e), sin(e), 0.) * (26. + 50. * h) * b; at.z = 490.5 * last * b - 490.5 * b * b; }
}
return at + ResolvedView.ViewRight * c.x * w + float3(0., 0., 1.) * c.y * tall;"""
POOL_LEAN = """float2 lean = .012 * float2(sin(P.y * .21 + T * 1.1), cos(P.x * .19 - T * .9));
for (int i = 0; i < int(MANY); i++) {
    float j = i;
    """ + FALLS_AT.replace("\n", "\n    ") + """
    float age = now - LAND; if (age < 0.) age += every;
    float2 v = P - spot; float far = length(v) + .3, past = far - RUN * 1.25 * age, wide = 4.5 + 8. * age;
    lean = lean + v / far * cos(past * 6.2831853 / (WAVE * 1.3)) * exp(-past * past / (wide * wide)) * exp(-1.4 * age) * saturate(1.6 - far / 55.) * .8;
}
return normalize(float3(lean, 1.));"""
SUMS = {"SWAY_MOVE": dict(EVERY=GUSTS["EVERY"]), "VENT_MOVE": dict(VENT, **DRAUGHT), "VENT_THICK": VENT, "FALL_MOVE": FALL, "POOL_LEAN": dict(FALL, **RINGS), "MOTE_MOVE": dict(MOTES, ROW=ROW, DRIFTX=MOTES["DRIFT"][0], DRIFTY=MOTES["DRIFT"][1], DRIFTZ=MOTES["DRIFT"][2]), "SPORE_MOVE": SPORES, "MOTH_MOVE": MOTHS, "MOTH_SHAPE": {},
        "DROP_MOVE": DROPS, "RING_LEAN": dict(DROPS, **RINGS), "RAIN_LEAN": RINGS, "JET_MOVE": JET, "JET_THICK": JET}


def sums(name):
    """One of the lots of sums above, with its numbers written in."""
    code = globals()[name]
    for k, v in sorted(SUMS[name].items(), key=lambda q: -len(q[0])):  # the long names first: WIDE is not part of another, but DRIFTX starts with DRIFT
        if not isinstance(v, tuple):
            code = code.replace(k, "%.5f" % v)
    return code


def swayed(name):
    """What hangs and how, for a model, or None."""
    return next((q for k, q in SWAY.items() if name.startswith(k)), None)


KINDS = ((0., 0.), (.2, 0.), (1., 0.), (1., 1.), (1., -1.))             # cloth or chain, and against a wall: chain, cable, cloth, banner, washing
SWAY_AT = 32                                                           # which of a placed thing's own 36 numbers are ours: weather.py has all those before


def how(phase, flap, wall):
    return KINDS.index((flap, wall)) + min(phase, .999)


def hangs(name, x, y, z, yaw, long=0.):
    """What a thing that hangs is told where it is put down: how it hangs, its top, its length and how far it goes. long: how long its model is, for those that have no length here.
    A gust gets to one washing line after another, down the street; each is blown the way the draught goes, whichever way it is turned."""
    _, top, is_long, far, flap, wall = swayed(name)
    if is_long is None:
        is_long = max(50., long)
        far *= is_long
    f = chance(x, y, z)
    if wall < 0:
        f = ((x * DRAUGHT["WINDX"] + y * DRAUGHT["WINDY"]) / GUSTS["APART"] + .06 * f) % 1.
        a, b = turned(0., 1., yaw)                                     # the way its cloth faces
        far = far if a * DRAUGHT["WINDX"] + b * DRAUGHT["WINDY"] >= 0 else -far
    return how(f, flap, wall), top, is_long, far


def chance(x, y, z=0.):
    """A number from 0 to 1 that is always the same for the same place."""
    return (math.sin(x * .1271 + y * .3117 + z * .0747) * 43758.5453) % 1.


def turned(x, y, yaw):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return x * c - y * s, x * s + y * c


def read(path):
    """What Art/stir_places.py found when it traced the map: [(kind, x, y, z, turn, height)]."""
    if not os.path.exists(path):
        return []
    with open(path) as f:
        return [(q[0], *map(float, q[1:])) for q in (l.rstrip("\n").split("\t") for l in f) if len(q) > 1]


def spots(rows, traced=()):
    """Everything to put down: [(model, x, y, z, turn, (phase, more))]. rows: a map's lines. Lanterns and growths are found by name, so new ones get theirs by themselves."""
    out, lamps, grown = [], [], []
    clear = lambda all_, at, d: all(math.dist(q, at) > d for q in all_)
    for q in (r.split("\t") for r in rows):
        if q[0] != "mesh":
            continue
        name, x, y, z, yaw, size = q[1], *map(float, q[2:7])
        if name in LANTERNS:
            a, b, c = LANTERNS[name]
            a, b = turned(a * size, b * size, yaw)
            at = (x + a, y + b, z + c * size)
            if clear(lamps, at, LAMP_EVERY):
                lamps.append(at)
        elif name.startswith(GROWN) and not name.startswith(WHOLE) and clear(grown, (x, y, z), SPORE_EVERY):
            grown.append((x, y, z))
    out += [("Fx_Moths", *at, 0., (chance(*at), 0.)) for at in lamps] + [("Fx_Spores", *at, 0., (chance(*at), 0.)) for at in grown]
    for kind, x, y, z, yaw, high in traced:
        f = chance(x, y, z)
        if kind == "leak":
            out += [("Leak_Puddle", x, y, z, 0., (f, high)), ("Fx_Leak", x, y, z, 0., (f, high))]
        elif kind == "pipe":
            a, b = turned(*SPLIT[:2], yaw)
            out += [("Leak_Pipe", x, y, z, yaw, (f, 0.)), ("Fx_Jet", x + a, y + b, z + SPLIT[2], yaw + SPLIT[3], (f, 0.))]
        elif kind == "grate":                                          # high: 1 if the steam is ours, 0 if there was steam there already
            out += [("Street_Grate", x, y, z, yaw, (f, 0.))] + ([("Fx_Vent", x, y, z, 0., (f, 0.))] if high else [])
        elif kind == "fall":
            out += [("Fall_Pool", x, y, z, 0., (f, 0.)), ("Fx_Fall", x, y, z, 0., (f, high))]
        elif kind in LINES:                                            # high: how much longer or shorter than the model
            out.append((LINES[kind], x, y, z, yaw, (f, high)))
    return [(n, round(x, 1), round(y, 1), round(z, 1), round(a % 360., 2), (round(f, 4), round(h, 3))) for n, x, y, z, a, (f, h) in out]


LINES = {"line6": "Te_Washing_A", "line9": "Te_Washing_B"}              # washing lines hung from wall to wall by Art/stir_places.py, besides those in the map
SPLIT = (9., 13., 142., 28.)                                           # where Leak_Pipe is split, and which way it blows: along the wall and a little out from it
