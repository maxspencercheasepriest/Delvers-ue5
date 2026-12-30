"""Soot, rust and water that has run: pictures laid on walls and ceilings where something has caused them. The pictures are in T_Stains_B (Art/stains_art.py),
the places in Art/stains.tsv (Art/stains_map.py finds them on the finished map), and build_lantern_row.py puts them down.
Nothing here needs Unreal, so that the tools can read it too."""
#        look            corner and size in the picture, of 1        how rough, how strong at most, how much it glints
LOOKS = {"Soot_A": ((0., 0., .25, .5), .95, .92, .05), "Soot_B": ((.25, 0., .25, .5), .95, .92, .05),          # smoke going up a wall
         "Rust_A": ((.5, 0., .25, .5), .8, .85, .3), "Rust_B": ((.75, 0., .25, .5), .8, .85, .3),            # rust washed down one
         "Water_A": ((0., .5, .25, .5), .5, .8, .5), "Water_B": ((.25, .5, .25, .5), .5, .8, .5),            # water that keeps finding the same way down
         "SootRound": ((.5, .5, .25, .25), .95, .9, .05), "RustRound": ((.75, .5, .25, .25), .8, .8, .3),     # over a flame; round a bolt or a pipe
         "Ring_A": ((.5, .75, .25, .25), .7, .85, .4), "Ring_B": ((.75, .75, .25, .25), .7, .85, .4)}        # the tide marks of a leak through a ceiling
DEEP = 6.           # cm the picture reaches into the wall, and out of it
FADE = .012         # how small one is on the screen when it is let go


def read(path, layout):
    """[(look, (x, y, z) in cm, the way out of the wall, the way up the picture, how wide and how high in cm)]"""
    got = []
    with open(path) as f:
        for q in (l.rstrip("\n").split("\t") for l in f):
            if q[0] == layout:
                v = [float(x) for x in q[2:]]
                got.append((q[1], tuple(v[:3]), tuple(v[3:6]), tuple(v[6:9]), v[9], v[10]))
    return got
