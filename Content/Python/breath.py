"""How the growths breathe, swallow and flush, how the hanging organs beat, and how far light sinks into flesh. Plain numbers and the graphics card's own sums; build_lantern_row.py
draws the materials with them, Scripts/test_breath.py runs them. The great heart keeps its own beat: cave_life.py."""
import math

import sheen

ALIVE_AT = 32                                                          # which of a placed thing's own numbers says that it breathes (0 to 31 are weather.py's, and nothing that sways breathes)

#        a growth  seconds a breath, how far it fills out (cm), how far its muscles slide under the skin (cm) and how big they are (radians a metre: 4.2 is lumps of about 75 cm)
#                  the gulps that travel up it: how thick each one is (cm), metres between them, seconds for one to take the next one's place
GROWTH = dict(EVERY=6.5, FILL=.9, SLIDE=2.4, LUMP=4.2, GULP=1.5, APART=2.6, TAKES=7.)
VEIN = 1.5                                                             # its veins fill this many times as much as the flesh, so that they never sink into it
#        flush     how pale it is when it is squeezed out, and how full of blood when it isn't: what each does to red, green and blue
FLUSH = ((.90, 1.02, 1.04), (1.22, .84, .80))
#        an organ  seconds from beat to beat, how soon the second thump follows, how much bigger it gets with a beat and with a breath, how far from its middle that has died away (cm, from and to)
ORGAN = dict(EVERY=3.4, SECOND=.42, BEAT=.075, FILL=.035, NEAR=150., GONE=330.)
DIM = .55                                                              # how much of an organ's light is left between beats
WALL = 1.3                                                             # how far the flesh on the walls fills out with each breath (cm), besides tightening: cave_life.CLENCH
SWELL = .30                                                            # how much a lit vein swells as the light passes (cm)

#        flesh     how far each colour of light gets inside it, against red; how far red gets (cm); what colour it is taken to be; how much of it shows, and how much of that is left where it has gone black
FLESH = dict(REACH=(1., .20, .11), FAR=2.0, LOOKS=(.46, .15, .11), SHOWS=.95, BLACK=.25)
#        skin      what a thickness of it takes out of the light behind, for red, green and blue; how much light would come through none of it; how thick its thinnest is, and how much thicker its veins are
SKIN = dict(TAKES=(1.1, 2.5, 3.1), LIGHT=.32, THIN=.30, VEINS=1.9)
#        wet       how dull each picture makes the growth: dullness = the picture * the first + the second. The flesh's own is in sheen.py
_wet = lambda n, picture=None: (lambda q: (q["DullBy"], q["DullTo"]))(sheen.looks(n, picture))
WET = dict(Growth=_wet("Growth"), HeartFlesh=_wet("HeartFlesh", "Growth"), SacSkin=(.30, .08))
GLINT, BUMPS = (sheen.looks("Growth")[k] for k in ("Glint", "Bumps"))  # how strongly it glints, and how much of the bumps picture shows

# where in its breath the growth at P is (cm, seconds): 0 is empty, 1 is full. In quicker than out, and now and then a deeper one. Things a few metres apart are out of step
FILLED = """float3 p = P * .01;
float own = 1.9 * sin(p.x * .13 + .7) + 2.3 * sin(p.y * .11) + 1.1 * sin(p.z * .10 + p.x * .05), b = T * 6.2831853 / EVERY + own;
return (.5 + .5 * sin(b + .45 * sin(b))) * (.72 + .28 * sin(T * .21 + own * 1.7));"""
# which way a corner of a growth moves (cm). It is the same for flesh and vein, but for how much each fills out, so they stay together
GROWTH_MOVE = """float3 p = P * .01, q = p * LUMP;
float own = 1.9 * sin(p.x * .13 + .7) + 2.3 * sin(p.y * .11) + 1.1 * sin(p.z * .10 + p.x * .05), b = T * 6.2831853 / EVERY + own;
float full = (.5 + .5 * sin(b + .45 * sin(b))) * (.72 + .28 * sin(T * .21 + own * 1.7));
float g = (frac(p.z / APART - T / TAKES + own * .16) - .5) / .11, gulp = exp(-g * g);
float3 slide = float3(sin(q.x + 1.3 * sin(q.z * .6)) * cos(q.z * .8), sin(q.y + 1.3 * sin(q.z * .7 + 2.)) * cos(q.z * .8 + 1.), .4 * sin(q.z + 1.1 * sin(q.x * .5)));
return (N * (FILL * full + GULP * gulp) * MORE + slide * SLIDE * (full - .45)) * ALIVE;"""
# an organ beats about its own middle, A, and everything on it goes with it: skin, veins, what is inside, the slime under it and the near ends of what it hangs by
ORGAN_MOVE = """float3 d = P - A; float far = sqrt(dot(d, d)), own = frac(A.x * .00137 + A.y * .00171), q = T / EVERY + own;
float one = pow(.5 + .5 * cos(6.2831853 * q), 8.), two = pow(.5 + .5 * cos(6.2831853 * (q - SECOND / EVERY)), 8.);
return d * (BEAT * saturate(one + .55 * two) + FILL * sin(T * .9 + own * 6.2831853)) * (1. - smoothstep(NEAR, GONE, far)) * ALIVE;"""
DULL = "return K.r * %s + %s;"
DENT = "return normalize(float3(N.xy * %s, N.z));" % BUMPS
FLUSHED = "return C * lerp(float3(%s, %s, %s), float3(%s, %s, %s), F);" % (*FLUSH[0], *FLUSH[1])   # paler as it empties, redder as it fills
SHOWS = "return %s * lerp(1., %s, D);" % (FLESH["SHOWS"], FLESH["BLACK"])                          # hardly any light gets into what has gone black
# the thicker skin is, the redder and dimmer what comes through: its veins stand dark against the light, as in an ear held up to a lamp
THROUGH_SKIN = "return %s * exp(-float3(%s, %s, %s) * (%s + %s * K.r)) * (.35 + .65 * C / max(.05, max(C.r, max(C.g, C.b))));" % (SKIN["LIGHT"], *SKIN["TAKES"], SKIN["THIN"], SKIN["VEINS"])
NUMBERS = {"FILLED": {"EVERY": GROWTH["EVERY"]}, "GROWTH_MOVE": GROWTH, "ORGAN_MOVE": ORGAN}


def sums(name):
    """One of the lots of sums above, with its numbers written in."""
    code = globals()[name]
    for k, v in NUMBERS[name].items():
        code = code.replace(k, "%.5f" % v)
    return code


def beat(x, y, t):
    """How full the organ hanging at x, y (cm) is at time t, 0 to 1: the same beat as in ORGAN_MOVE, for the light inside it."""
    q = t / ORGAN["EVERY"] + (x * .00137 + y * .00171) % 1.
    one = lambda v: (.5 + .5 * math.cos(2. * math.pi * v)) ** 8
    return min(1., one(q) + .55 * one(q - ORGAN["SECOND"] / ORGAN["EVERY"]))
