"""How each surface answers light: how dull or glossy it is, how strong its bumps are, whether water lies on it or soaks in, and where bare metal shows through rust.
One line for each surface, so that no two of them share a sheen by accident. The pictures (T_*_R) only say where a surface is duller or glossier than the rest of itself; the numbers
here say how dull and how glossy that is. Changing one needs no new picture: open the project and it is there.
  What a new picture's line in IS should be:  python3 Content/Python/sheen.py      Checks: Scripts/test_sheen.py"""

#          surface         glossiest and dullest (0 is a mirror, 1 is chalk), glint (.5 is what most things have; less for what is porous or fibrous), bumps (1 is as the picture has them), film (0 water soaks in, 1 it lies on top and shines)
SHEEN = {"Brick": (.80, .97, .28, .85, .35), "Stone": (.70, .90, .36, .70, .85), "Ashlar": (.72, .93, .36, .85, .85), "MossStone": (.74, .96, .34, .80, .85), "GreatStone": (.70, .90, .36, .85, .85),
         "Cobble": (.52, .82, .42, .75, .95), "Slate": (.46, .70, .45, .75, .95), "Earth": (.84, .98, .22, .70, .45), "IchorRock": (.60, .86, .40, .80, .90),        # dry stone is dull, and wet stone shines
         "Planks": (.74, .93, .24, .80, .12), "Panel": (.48, .70, .38, .75, .30), "CarriageWood": (.40, .66, .42, .75, .40), "Walnut": (.34, .50, .45, .40, .4), "GunWood": (.33, .48, .45, .8, .4),      # bare boards, waxed panels, varnish, oiled stocks
         "TileWhite": (.14, .92, .55, .80, 1.), "TileGreen": (.14, .92, .55, .80, 1.), "TileFloor": (.26, .92, .50, .85, 1.), "Enamel": (.12, .66, .55, 1., 1.),       # glaze, with dull joints and chips
         "Iron": (.44, .92, .40, .85, .30), "Plate": (.40, .86, .42, .85, .40), "Corrugated": (.42, .92, .40, .80, .35),                                             # rust is dull and is no metal any more; the glossiest spots are bare
         "Cloth": (.86, .98, .18, .75, .05), "Canvas": (.88, .97, .18, .90, .10), "Wool": (.92, 1., .15, .65, .05), "Leather": (.44, .66, .42, .75, .30), "Strap": (.46, .70, .40, .60, .30),
         "Posters": (.84, .97, .22, .80, .05), "Scraps": (.84, .97, .20, .75, .05), "Flesh": (.16, .48, .52, .80, 1.), "Growth": (.15, .55, .52, .70, 1.), "CaveVein": (.15, .50, .52, .70, 1.), "HeartFlesh": (.13, .46, .52, .75, 1.), "Gut": (.14, .44, .52, .65, 1.), "CaveFlesh": (.18, .54, .52, .65, 1.),      # wet, with drier patches of skin
         "BrickFlesh": (.34, .86, .44, .80, .90), "BoneWeb": (.50, .78, .42, .75, .60), "CaveBone": (.48, .74, .44, .60, .60)}                                                   # bone is smooth but dry
#      surface: how dull its picture's glossiest twentieth and its dullest twentieth are
IS = {"Scraps": (0.87, 0.93), "Brick": (0.48, 0.93), "Stone": (0.44, 0.72), "Ashlar": (0.69, 0.95), "MossStone": (0.62, 0.94), "GreatStone": (0.66, 0.84), "Cobble": (0.24, 0.6), "Slate": (0.36, 0.64), "Earth": (0.43, 0.71), "IchorRock": (0.58, 0.76), "Planks": (0.49, 0.73), "Panel": (0.43, 0.63), "CarriageWood": (0.63, 0.8), "Walnut": (0.35, 0.48), "GunWood": (0.31, 0.41), "TileWhite": (0.24, 0.91), "TileGreen": (0.24, 0.91), "TileFloor": (0.37, 0.9), "Enamel": (0.2, 0.62), "Iron": (0.46, 0.69), "Plate": (0.45, 0.67), "Corrugated": (0.41, 0.67), "Cloth": (0.65, 0.85), "Canvas": (0.78, 0.85), "Wool": (0.81, 0.86), "Leather": (0.54, 0.67), "Strap": (0.4, 0.56), "Posters": (0.75, 0.88), "Flesh": (0.26, 0.44), "Growth": (0.15, 0.59), "CaveFlesh": (0.48, 0.74), "BrickFlesh": (0.38, 0.62), "BoneWeb": (0.29, 0.51), "CaveBone": (0.4, 0.64)}
# metal: how much of a metal its bare spots are, and how dull a spot must be to count as rust
RUSTS = {"Iron": (.45, .56), "Plate": (.60, .54), "Corrugated": (.60, .56)}
HOLLOW = .75                # how much of the glint is lost down in a joint, where little light gets in
MINE = (.10, .62, .60)      # the mine's rock: how much duller than its picture, how strong its bumps are, and how strong its flesh's are

DULL = "return clamp(R * DullBy + DullTo, .04, 1.);"
# rust and moss are no metal. R: how dull, before any water
BARE = "return Metallic * (1. - Rusts * smoothstep(Bare - .07, Bare + .07, R)) * (1. - Rusts * Rust);"
# water evens it out. J: how hollow, W: how wet
GLINT = "return lerp(Glint * (1. - J * %r), .5, saturate(W * 1.35) * Film);" % HOLLOW
LEAN = "return float3(N.xy * Bumps, N.z);"


def looks(surface, picture=None):
    """What a surface's material is told. picture: whose pictures it borrows."""
    lo, hi, glint, bumps, film = SHEEN.get(surface, (0., 0., .5, 1., .6))
    a, b = IS.get(picture or surface, (0., 1.))
    by, to = ((hi - lo) / (b - a), lo - a * (hi - lo) / (b - a)) if surface in SHEEN else (1., 0.)
    return {"DullBy": by, "DullTo": to, "Glint": glint, "Bumps": bumps, "Film": film, "Rusts": float(surface in RUSTS), "Bare": RUSTS.get(surface, (0., 1.))[1]}


def measure(name):
    import os, cv2, numpy as np, relief
    at = os.path.dirname(os.path.abspath(__file__)) + "/../../Art/Textures/" + relief.picture(name, "R")
    r = cv2.imread(next(at + e for e in (".jpg", ".png") if os.path.exists(at + e)))[::3, ::3, 2] / 255.
    return tuple(round(float(q), 2) for q in np.percentile(r, (5, 95)))


if __name__ == "__main__":
    BORROWED = ("CaveVein", "HeartFlesh", "Gut")
    print("IS = {" + ", ".join(f'"{n}": {measure(n)}' for n in SHEEN if n not in BORROWED) + "}")
