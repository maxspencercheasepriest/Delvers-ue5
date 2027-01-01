"""What colour the light is from one district to the next, how one lamp differs from its neighbour, how they gutter, where the mist lies, and how the picture
is graded. The layouts in Art only say "a warm lamp here": this decides what that means in the Infirmary or at the Docks, so new lamps fit in by themselves.
build_lantern_row.py puts it all down; init_unreal.py runs Living while you play. Metres, in the game's directions. Plain numbers, no Unreal, except Living.
Shadows and how far a lamp reaches are not decided here: those cost frames, and are build_lantern_row.py's."""
import math

import districts

ON = True                                                              # False: every lamp, the fog and the picture as they were in version 80. F7 writes down which

# ---- where you are: the districts, with the old town in its parts
def zone(x, y, z):
    d = districts.of(x, y, z)
    if d in districts.HALLS or d == "Bloodmere":
        return d
    if d != districts.OLD:
        return "Railway" if d.startswith("Line") else "Ways"
    if x > 62.:
        return "Minster"
    if -90. < x < -22. and -17. < y < 19. and (z > -2. or x < -60. and z > -8.5):
        return "Works"
    if z < -2.:
        return "Mine" if x < -60. else "Sewer"
    return districts.OLD


# ---- the lamps. Colours are light, not paint: 1 is as strong as the strongest part
WARM = (1., .47, .17)                                                  # the ichor lamp everything began as
PLAIN = {WARM, (.95, .74, .42), (1., .6, .26)}                         # the colours in the layouts that only mean "a lamp". Flames, growths and the rest keep their own
LOOKS = {"Amber": WARM, "Straw": (1., .68, .34), "Champagne": (1., .84, .60), "Candle": (1., .56, .24), "Furnace": (1., .38, .10), "Gold": (1., .64, .25),
         "Pale": (.80, 1., .86), "Steel": (.70, .88, 1.), "Leaf": (.88, .92, .46), "Mine": (1., .6, .26)}
#        district: (lamps out of doors, lamps inside, the odd ones here and there, the soft light that stands in for all that bounces about)
COLD = (.42, .58, .72)                                                 # what that soft light was everywhere
ZONES = {"OldTown": ("Amber", "Amber", "Straw", COLD), "Works": ("Furnace", "Amber", "Steel", (.52, .55, .62)), "Minster": ("Candle", "Candle", "Straw", (.45, .54, .74)),
         "Sewer": ("Leaf", "Leaf", "Amber", (.34, .60, .64)), "Mine": ("Mine", "Mine", "Straw", COLD), "Railway": ("Straw", "Straw", "Pale", COLD), "Ways": ("Mine", "Mine", "Pale", COLD),
         "Lowgate": ("Straw", "Champagne", "Amber", (.46, .57, .68)), "Exchange": ("Champagne", "Champagne", "Amber", (.47, .57, .68)), "Terraces": ("Amber", "Amber", "Candle", (.46, .54, .72)),
         "Infirmary": ("Pale", "Pale", "Amber", (.40, .61, .66)), "Gardens": ("Leaf", "Leaf", "Amber", (.42, .62, .56)), "Docks": ("Straw", "Amber", "Pale", (.24, .62, .74)),
         "Gaol": ("Steel", "Steel", "Amber", (.38, .57, .84)), "Theatre": ("Gold", "Gold", "Champagne", (.52, .53, .76)),
         "Bloodmere": ("Candle", "Candle", "Mine", (.72, .46, .42))}
VARY, LEAN = .22, .10                                                  # how much brighter or dimmer than its neighbours a lamp may be, and how much warmer or cooler
ODD = .80                                                              # above this a stretch of street has the odd lamps, as if on another main


def lum(c):
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]


def chance(x, y, z, k=0):
    """A number from 0 to 1 that is always the same for the same place."""
    h = (int(round(x * 10.)) * 73856093 ^ int(round(y * 10.)) * 19349663 ^ int(round(z * 10.)) * 83492791 ^ (k + 1) * 2654435761) & 0xffffffff
    h = (h ^ h >> 15) * 2246822519 & 0xffffffff
    h = (h ^ h >> 13) * 3266489917 & 0xffffffff
    return (h ^ h >> 16) / 4294967296.


def patch(x, y):
    """0 to 1, changing slowly from place to place, so that a lamp and its glass a metre away agree."""
    return .5 + .25 * (math.sin(x * .211 + 1.3 * math.sin(y * .093)) + math.sin(y * .187 + 1.7 * math.sin(x * .071) + 2.))


def name(x, y, z, inside):
    out, in_, odd, _ = ZONES[zone(x, y, z)]
    return odd if patch(x, y) > ODD else in_ if inside else out


def look(kind, x, y, z, colour, strong):
    """(colour, strength) a light from a layout really gets. A pale lamp is made as bright to the eye as the amber one it stands in for."""
    if not ON or kind in ("Growth", "Window", "Moon", "Fire", "Range"):
        return colour, strong
    was = lum(colour)
    if kind in ("Ambient", "Cave"):
        if colour != COLD:
            return colour, strong
        c = ZONES[zone(x, y, z)][3]
        return c, strong * was / lum(c)
    if colour not in PLAIN:
        return colour, strong
    c, lean = LOOKS[name(x, y, z, kind == "Inside")], (chance(x, y, z, 1) * 2. - 1.) * LEAN
    c = (c[0] * (1. + lean), c[1], c[2] * (1. - 1.6 * lean))
    c = tuple(v / max(c) for v in c)
    return c, strong * was / lum(c) * (1. + (chance(x, y, z, 2) * 2. - 1.) * VARY)


def glass(x, y, z, inside):
    """The look of a lamp's glass, or None to leave it amber."""
    n = name(x, y, z, inside) if ON else "Amber"
    return None if n == "Amber" else n


GLOW = 4.2                                                             # how brightly amber glass shines (it was 6). Less of it smears into a halo
def glows(n):
    return GLOW * lum(LOOKS["Amber"]) / lum(LOOKS[n])


# ---- how they gutter. Slow enough never to strobe
STEADY, FAILING = .68, .05                                             # how many lamps never waver, and how many are about to go out
RATE, NEAR, MOST = .06, 40., 14                                        # seconds between changes, how near a lamp must be to bother, m, and how many at once


def mood(kind, x, y, z):
    if not ON or kind not in ("Lamp", "Inside", "Fire"):
        return None
    if kind == "Fire":
        return "Flame"
    q = chance(x, y, z, 3)
    return None if q < STEADY else "Failing" if q > 1. - FAILING else "Gentle"


def drift(t, seed):
    """0 to 1, wandering, with about one turn a second."""
    i = math.floor(t)
    f = t - i
    a, b = chance(i, seed, 0, 7), chance(i + 1, seed, 0, 7)
    return a + (b - a) * f * f * (3. - 2. * f)


def gutter(how, t, seed):
    """How much of its light a lamp has at time t, 0 to 1."""
    if how == "Flame":
        return .72 + .28 * (.6 * drift(t * 3.1, seed) + .4 * drift(t * 5., seed + 50))
    if how == "Ripple":
        return .74 + .26 * drift(t * .8, seed)
    soft = 1. - .09 * drift(t * 2.3, seed)
    if how == "Failing":                                               # well for a while, then it sinks and struggles back
        low = max(0., min(1., (drift(t * .23, seed + 90) - .60) / .16))
        soft *= 1. - low * (.45 + .30 * drift(t * 2.6, seed + 30))
    return soft


# ---- the Theatre's bare bulbs. Each is only a bit of glowing glass, so the graphics card works out how it burns, and nothing here runs while you play
#        how many of them never waver, and how many are dead. Of the rest, a third are nearly gone and two thirds have a loose contact
BULB_STEADY, BULB_DEAD = .66, .13
BULB_KINDS = {"Steady": (1., 1.), "Loose": (1., 0.), "Failing": (0., 1.), "Dead": (0., 0.)}


def bulb(x, y, z):
    """What is painted on a bulb: two numbers for how it burns (all or nothing, so that no import can muddle them), and one that sets it apart from the rest."""
    q = chance(x, y, z, 32)
    how = "Steady" if q < BULB_STEADY else "Dead" if q > 1. - BULB_DEAD else "Failing" if q > 1. - BULB_DEAD - (1. - BULB_DEAD - BULB_STEADY) / 3. else "Loose"
    return (*BULB_KINDS[how], chance(x, y, z, 33))


# S: what bulb() says. T: seconds. Gives back how brightly it burns, in red, green and blue: a wire that is short of current is redder as well as dimmer.
# Everything here is slow enough never to strobe. A bulb is so much brighter than white that at a third of its strength it still looks white: to be seen to
# flicker it has to go nearly out. One in three of the steady ones has a poor contact too (S.z under .33), and slips now and then
BULB_BURN = """float n = floor(S.z * 255. + .5), on = 0.;
if (S.x > .5 && S.y > .5 && S.z > .33) on = .95 + .05 * sin(T * .7 + n);
else if (S.x > .5 || S.y > .5) {
float x = T * (S.x < .5 ? .7 : S.y > .5 ? 1.3 : 2.3) + n * 7.31, i = floor(x), f = x - i, h[2];
for (int k = 0; k < 2; k++) {
float2 p = frac(float2((i + k) * .1031, n * .113 + .37));
p = p + dot(p, p.yx + 33.33);
h[k] = frac((p.x + p.y) * p.x); }
float v = lerp(h[0], h[1], f * f * (3. - 2. * f));
if (S.x > .5) on = 1. - .98 * smoothstep(S.y > .5 ? .66 : .48, S.y > .5 ? .8 : .66, v);
else on = .01 + .99 * smoothstep(.55, .66, v) * (.88 + .12 * sin(T * 8. + n) * sin(T * 3.1 + n * 2.)); }
return on * float3(1., lerp(.5, 1., on), lerp(.2, 1., on));"""


# ---- the dark line where a thing meets the floor. What casts no shadow of its own (paper, bottles, broken brick) gets half of one here. Config/DefaultScalability.ini leaves it out on Low and Medium
CONTACT = dict(contact_shadow_length=10., contact_shadow_length_in_ws=True, contact_shadow_casting_intensity=1., contact_shadow_non_casting_intensity=.5)   # cm

# ---- buildings that are all one model, and from how many sides Lumen looks at each (Unreal has 12). See well_covered() in build_lantern_row.py
SIDES = 32
ONE_PIECE = ("Do_Customs", "Do_Shed", "Do_Ship", "Ex_Dome", "Ga_Boilers", "Ga_House", "Go_Block", "Go_Diggings", "Go_Front", "Go_Gate", "Go_Swallowed", "In_Baths", "In_Hall", "In_Isolation", "In_Mortuary",
             "In_Theatre", "In_Upper", "In_Ward_L", "In_Ward_R", "Minster_East", "Minster_Front", "St_Roof", "St_RoofBroken", "Te_Doss", "Th_Front", "Th_House", "Th_Stage")

# ---- cool light thrown back by water: no shadows, no glare, and gone from sight at 45 m
#        x, y, just over the water
SHIMMER = [(60., 22., .4), (60., 6., .4), (60., -10., .4), (60., -26., .4), (-50., 10., -6.9), (-30., 10., -6.9), (-5., 16., -6.9), (4., 1., -6.9),
           (424., 404., -7.8), (420., 383., -7.8), (433., 363., -7.8), (514.5, 310., -7.2), (393., 295., -12.8), (392., 459., -12.8)]
WATERY, WATER_CD, WATER_FAR = (.30, .80, 1.), 13., 11.                 # its colour, how strong (candelas), and how far it goes, m

# ---- mist that lies somewhere, instead of the same haze everywhere
#        x, y, z of its middle, how far it spreads, m, and how thick
MIST = [(60., 14., 0., 11., .50), (60., -14., 0., 11., .50), (-38., 10., -8., 9., .45), (0., 8., -8., 11., .45), (-74., 0., -7., 10., .45), (-98., 50., -24., 14., .40),
        (250., 10., -9., 13., .40), (306., 117., 0., 12., .35), (452., 122., -6., 13., .40), (412., 220., -11., 8., .40), (403., 240., -8., 8., .35),
        (518., 307., -8., 12., .45), (552., 303., -5., 10., .30), (423., 396., -9., 15., .55), (437., 367., -9., 12., .50), (489., 470., -8., 13., .40), (543., 494., -12., 8., .50),
        (375., 484., -10., 9., .40), (393., 295., -14., 8., .50), (392., 459., -14., 8., .50), (588., 398., -14., 9., .50), (493., 197., -11., 10., .45), (611., 312., -8., 9., .40)]
HAZE = .024                                                            # the haze everywhere else (it was .032)

# ---- the picture. Unreal's film curve is an ACES one; all of this happens before it, on the light itself, so bright things keep their detail.
#        what Unreal calls it: how much
LENS = dict(auto_exposure_min_brightness=0., auto_exposure_max_brightness=.6, auto_exposure_speed_up=1.5, auto_exposure_speed_down=.8,   # the eye: fixed in the dark, and it may only narrow, by up to .6 of a stop
            local_exposure_highlight_contrast_scale=.80, local_exposure_shadow_contrast_scale=.94, local_exposure_detail_strength=1.,
            bloom_intensity=.22, vignette_intensity=.28, film_grain_intensity=.12, scene_fringe_intensity=0., motion_blur_amount=0.)
#        district: (tint of the shadows, tint of the bright parts, how colourful, how much contrast)
HOUSE = ((.90, 1., 1.14), (1.06, 1., .90), .97, 1.02)
GRADES = {"Infirmary": ((.88, 1.04, 1.06), (.98, 1.02, .97), .84, 1.05), "Gaol": ((.88, .99, 1.17), (.99, 1., 1.02), .80, 1.07), "Docks": ((.84, 1.03, 1.14), (1.07, 1., .88), .96, 1.03),
          "Gardens": ((.90, 1.06, 1.00), (1.03, 1.02, .88), 1.04, 1.), "Exchange": ((.92, 1., 1.12), (1.03, 1., .95), .90, 1.04), "Theatre": ((.95, .98, 1.20), (1.06, 1., .86), .94, 1.),
          "Terraces": ((.94, .99, 1.10), (1.08, .99, .86), 1.00, 1.02), "Lowgate": ((.92, 1., 1.10), (1.04, 1., .92), .92, 1.03), "Works": ((.96, .98, 1.08), (1.10, .98, .82), 1.02, 1.06),
          "Minster": ((.88, .98, 1.22), (1.08, 1., .86), .98, 1.03), "Sewer": ((.88, 1.05, 1.04), (1., 1.02, .90), .88, 1.02),
          "Bloodmere": ((1.12, .95, .96), (1.06, 1., .90), 1.02, 1.04)}
FADE = 2.5                                                             # seconds from one district's picture to the next


def even(c):
    """A tint that changes the colour and not the brightness."""
    return tuple(v / lum(c) for v in c)


def grade(name):
    """{what Unreal calls it: four numbers, the last for all three colours at once}."""
    low, high, sat, con = GRADES.get(name, HOUSE)
    return {"color_gain_shadows": (*even(low), 1.), "color_gain_highlights": (*even(high), 1.), "color_saturation": (1., 1., 1., sat), "color_contrast": (1., 1., 1., con)}


class Living:
    """Lamps that gutter near you, and the picture that changes as you go from one district to the next."""
    def __init__(self, world, unreal):
        find = unreal.GameplayStatics.get_all_actors_with_tag
        self.lamps, self.near, self.then, self.look_again = [], [], 0., 0.
        for a in find(world, "Flicker"):
            p, c = a.get_actor_location(), a.point_light_component
            how = next((m for m in ("Failing", "Flame", "Ripple") if a.actor_has_tag(m)), "Gentle")
            self.lamps.append((c, (p.x / 100., p.y / 100., p.z / 100.), how, c.get_editor_property("intensity"), len(self.lamps) * 17))
        self.views = {n: v for n in GRADES for v in list(find(world, "Grade:" + n))[:1]}
        self.weight = {n: 0. for n in self.views}

    def tick(self, t, at):
        """t: the game's clock. at: where you are, m."""
        if t < self.then and self.then - t < 1.:
            return
        dt = min(.25, max(0., t - self.then + RATE))
        self.then = t + RATE
        if t >= self.look_again or self.look_again - t > 1.:
            self.look_again = t + .5
            close = sorted(((math.dist(l[1], at), i) for i, l in enumerate(self.lamps)))[:MOST]
            now = [i for d, i in close if d < NEAR]
            for i in self.near:
                if i not in now:
                    self.lamps[i][0].set_intensity(self.lamps[i][3])
            self.near = now
            self.here = zone(*at)
        for i in self.near:
            c, _, how, full, seed = self.lamps[i]
            c.set_intensity(full * gutter(how, t, seed))
        for n, v in self.views.items():
            want = 1. if n == self.here else 0.
            if self.weight[n] != want:
                step = dt / FADE
                self.weight[n] = min(want, self.weight[n] + step) if want else max(0., self.weight[n] - step)
                v.set_editor_property("blend_weight", self.weight[n])
