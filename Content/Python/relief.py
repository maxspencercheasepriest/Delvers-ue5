"""Depth for brick, cobbles, stone and rock: which surfaces have it, how deep, and the graphics card's side of it.
It follows your line of sight down into the surface's height picture (T_*_H, made by Art/height_art.py) until it meets the stone, and shows you what is there.
So bricks stand out from their joints and hide them as you walk past, but no model changes shape: nothing can crack open at a corner, the ground under your
feet and what a bullet hits stay as they were, and it costs nothing past REACH. (Unreal's own tessellation tears open along hard corners, and these models are full of them.)"""

#        surface        how wide its small picture is (m, as in MATS in Art/kit.py), and how wide the big one Art/wide_art.py makes of it (T_*Wide_*), so that nothing comes round again for that far
WIDE = {n: (w, 4 * w) for n, w in {"Brick": 4 / 3, "Cobble": 2., "Stone": 2., "Slate": 2., "Planks": 2., "Earth": 2., "IchorRock": 2., "BrickFlesh": 2., "BoneWeb": 2., "Corrugated": 2., "Iron": 1., "Plate": 2., "TileWhite": 2., "TileGreen": 2., "TileFloor": 2.}.items()}
BIG = {"Ashlar", "MossStone", "GreatStone"}      # stone that Art/great_wall.py draws big to begin with
#        surface        how wide the picture it is drawn with is (m), how deep the joints go (cm), and how flat its faces are (more than 1 leaves only the joints sunk; the big pictures see to that themselves)
DEEP = {"Brick": (16 / 3, 1.7, 1.), "Cobble": (8., 3., 1.), "Stone": (8., 2.4, 1.), "Slate": (8., 2.4, 1.), "Planks": (8., 1.2, 1.), "Ashlar": (8., 2.8, 1.2), "MossStone": (8., 3.2, 1.2), "GreatStone": (12., 3.8, 1.2),
        "Earth": (8., 2.6, 1.), "BrickFlesh": (8., 2.8, 1.), "IchorRock": (8., 3.6, 1.), "CaveRock": (3.5, 6., 1.),
        "TileWhite": (8., .9, 1.), "TileGreen": (8., .9, 1.), "TileFloor": (8., .8, 1.)}


STAINED = set(DEEP) - {"IchorRock"} | {"Panel", "Corrugated", "TileWhite", "TileGreen", "TileFloor", "Enamel"}   # what gets slow stains over the whole city (nothing that moves: the stains stay where they are)
STAIN = (.58, 1.34)                                                     # how dark and how light the stains go


def laid(name, across=0.):
    """How a surface's picture is laid: how much of it a metre covers, next to the small one, how far each piece moves it along (0 is not at all), whether it is stained, and whether the green of its R picture says how hollow each dot is."""
    small, wide = WIDE.get(name, (1., 1.))
    return {"Zoom": small / wide, "Across": .01 / wide if name in WIDE else across, "Grime": float(name in STAINED), "Hollow": float(name in WIDE or name in BIG)}


def picture(name, k):
    """What a surface's picture is called. k: B colour, N bumps, R roughness, H height."""
    return f"T_{name}{'Wide' if name in WIDE or name in BIG else ''}_{k}"


# The grain you only see close up (pictures from Art/micro_art.py), on top of a surface's own bumps. It costs one look-up, and melts away by itself a few metres off.
# Keep it faint: these pictures are steep (Grit leans 40 degrees on average), and much more than this makes everything look hammered.
#        surface          which picture, how wide one of it is (m), how much of it, and how wide the surface's own picture is (m)
MICRO = {**{n: ("Grit", .32, .13, w) for n, w in {"Brick": 16 / 3, "Cobble": 8., "Stone": 8., "Slate": 8., "Ashlar": 8., "MossStone": 8., "GreatStone": 12., "Earth": 8., "BrickFlesh": 8., "IchorRock": 8.}.items()},
         "Cobble": ("Grit", .32, .07, 8.),           # trodden smooth
         **{n: ("Glaze", .20, .06, w) for n, w in {"TileWhite": 8., "TileGreen": 8., "TileFloor": 8., "Enamel": 2.}.items()},
         **{n: ("Grain", .24, .16, w) for n, w in {"Planks": 8., "Panel": 2., "CarriageWood": 2., "CaveBone": 5., "BoneWeb": 8., "GunWood": .35, "Walnut": .35}.items()},
         **{n: ("Weave", .07, .18, w) for n, w in {"Cloth": 2., "Canvas": 2.}.items()},
         **{n: ("Brushed", .16, .13, w) for n, w in {"Iron": 4., "Plate": 8., "Corrugated": 8.}.items()},
         **{n: ("Brushed", .07, .12, w) for n, w in {"Blued": .25, "Bright": .25, "OldBrass": .25, "Gunmetal": .3, "Brass": .3}.items()}}
# Metal that has been drawn, rolled or filed one way, so that a light on it stretches out into a streak instead of a round spot: how much, 0 to 1.
# Unreal can only do the streak itself on models that are not Nanite, which is why the guns aren't; on the rest the scratches above have to do it.
BRUSHED = {"Blued": .55, "Bright": .7, "OldBrass": .5, "Gunmetal": .55, "Brass": .5, "Iron": .3, "Plate": .4, "Corrugated": .4}


def fine(name):
    """What the material needs to know for those two: numbers, and the name of the small picture."""
    kind, small, much, wide = MICRO.get(name, ("Grit", 1., 0., 1.))
    return {"MicroZoom": wide / small, "MicroMuch": much, "Brushed": BRUSHED.get(name, 0.)}, f"T_Micro{kind}_N"


STRENGTH = 1.               # turns the lot up or down. 0 is off
NEAR, REACH = 700., 1400.   # cm: all of it as far as NEAR, none past REACH
MOST, LEAST = 20, 8         # looks along your line of sight, on a wall seen from the side and one seen square on. Fewer is faster and rougher
DOTS = 2048                 # how many dots across the height pictures are

# U: where on the picture. V: which way you are, seen from the surface. H: the heights. Far: cm away. Wide, Deep: cm
MARCH = """float deep = Deep * STRENGTH * saturate((REACH - Far) / (REACH - NEAR)) / Wide;
float3 v = normalize(V);
if (deep <= 0. || v.z <= .02) return U;
int many = (int)lerp(MOST, LEAST, saturate(v.z));
float mip = log2(max(1., Far * .001 * DOTS / Wide)), rung = 1. / many, last = 0., now = 0.;
float2 go = -v.xy / max(v.z, .22) * deep * rung, at = U;
[loop] for (int i = 0; i <= many; i++) {
    now = 1. - Texture2DSampleLevel(H, HSampler, at, mip).r - i * rung;
    if (now <= 0.) break;
    last = now;
    at += go;
}
if (last <= 0.) return U;
return at - go * saturate(-now / max(last - now, .0001));"""
# The same for the mine's rock, whose picture is laid on from three sides. P: where, counted from the last whole picture. N: which way the rock faces. G: how much of it is flesh, which stays smooth. Gives back how far to move
MARCH_ROCK = """float deep = Deep * STRENGTH * saturate((REACH - Far) / (REACH - NEAR)) * saturate(1. - G * 2.);
float3 v = normalize(V), n = normalize(N); float up = dot(v, n);
if (deep <= 0. || up <= .02) return float3(0., 0., 0.);
float3 w = pow(abs(n), 4.); w /= dot(w, 1.);
int many = (int)lerp(MOST, LEAST, saturate(up));
float mip = log2(max(1., Far * .001 * DOTS / Wide)), rung = 1. / many, last = 0., now = 0.;
float3 go = -(v - n * up) / max(up, .22) * deep * rung, off = float3(0., 0., 0.);
[loop] for (int i = 0; i <= many; i++) {
    float3 q = (P + off) / Wide; float h = 0.;
    [branch] if (w.x > .05) h += w.x * Texture2DSampleLevel(H, HSampler, q.yz, mip).r;
    [branch] if (w.y > .05) h += w.y * Texture2DSampleLevel(H, HSampler, q.xz, mip).r;
    [branch] if (w.z > .05) h += w.z * Texture2DSampleLevel(H, HSampler, q.xy, mip).r;
    now = 1. - h - i * rung;
    if (now <= 0.) break;
    last = now;
    off += go;
}
if (last <= 0.) return float3(0., 0., 0.);
return off - go * saturate(-now / max(last - now, .0001));"""


def code(march):
    """The sums with the numbers above written into them."""
    for k, v in dict(STRENGTH=STRENGTH, REACH=REACH, NEAR=NEAR, MOST=float(MOST), LEAST=float(LEAST), DOTS=float(DOTS)).items():
        march = march.replace(k, repr(v))
    return march
