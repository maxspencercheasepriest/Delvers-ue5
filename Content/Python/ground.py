"""What is underfoot, and which footstep it makes. No Unreal, so it can be tested on its own (Scripts/test_ground.py).
Each kind of ground has four sounds, Step_Wood_0 to Step_Wood_3 and so on; stone, which is most of the map, has plain Step_0 to Step_3.
A recording in Art/MySounds with one of those names takes the place of the stand-in in Art/Sounds, as it does for every other sound."""
TAKES = 4
#        kind of ground: the kit's materials that are it. Anything not named here is stone
GROUND = {"Wood": ("Planks", "Panel", "Walnut", "CarriageWood", "GunWood"),
          "Metal": ("Iron", "Plate", "Corrugated", "Gunmetal", "Brass", "OldBrass", "Blued", "Bright", "Gilt"),
          "Earth": ("Earth", "MineRock", "IchorRock"),
          "Tile": ("TileWhite", "TileGreen", "TileFloor", "Enamel"),
          "Cloth": ("Cloth", "Canvas", "Paper", "Posters", "Notices", "Scraps"),
          "Flesh": ("Flesh", "Growth", "BlightFlesh", "BlightVein", "BoneWeb", "CaveFlesh", "CaveSac", "CaveVein", "SacSkin", "SacCore", "HeartFlesh", "HeartVein", "BadVein", "Gut", "Pus", "Slime", "OozeDark", "OozeHot"),
          "Water": ("Water", "SewerWater", "DeepWater", "RiverWater", "BloodWater", "IchorFluid")}
IS = {m: g for g, all_ in GROUND.items() for m in all_}
SOUND = {"Stone": "Step_%d", "Water": "Wade_%d"}                       # the ones that aren't Step_<ground>_%d
SOUNDS = tuple("Step_%s_%d" % (g, k) for g in GROUND if g not in SOUND for k in range(TAKES))


def kind(material):
    """The kit's material name (MI_Planks) to the kind of ground it is."""
    return IS.get(str(material).split("MI_")[-1].split(".")[0], "Stone")


def step(ground, take):
    """The name of the footstep: which kind of ground, and which of its four takes."""
    return SOUND.get(ground, "Step_" + ground + "_%d") % (take % TAKES)


def under(meets, feet):
    """What someone standing at feet (metres) is standing on. meets(a, b): the first thing between two places, as held.py gives it."""
    x, y, z = feet
    h = meets((x, y, z + .3), (x, y, z - .6))
    return kind(h[2]) if h else "Stone"
