"""The three factions in the square: their colours, who speaks for each, what they will take off you, what they let you use, and the jobs that are
something done and not something fetched. Plain numbers and words, no Unreal. What they say is in quests.py, with everybody else's.
You can work for all three. What you have unlocked with one only counts while you wear their colours, and you wear one at a time."""

#          each unlock: its key in the code, what it is called, what it does. What it does in numbers is below
class Faction:
    def __init__(self, name, way, motto, colour, who, at, body, unlocks, wants):
        self.name, self.way, self.motto, self.colour, self.who, self.at, self.body, self.unlocks, self.wants = name, way, motto, colour, who, at, body, unlocks, wants


#    wants: what they take from your stash, and how much standing each is worth
ALL = {
    "snuffers": Faction("The Snuffers", "Stealth", "Put the light out and walk home.", (142, 120, 214), "Widow Lisle", (17.5, 11.5, 0.), 1,
                        [("soles", "Felt soles", "Your steps carry a third less, unless you run"),
                         ("coat", "Lampblack coat", "They have to be a quarter closer to see you"),
                         ("rag", "Oiled rag", "Your guns are heard from half as far")],
                        [("Bundle of letters", 1), ("Surveyor's map", 4), ("Engine drawings", 5)]),
    "battery": Faction("The Battery", "Firepower", "If it still moves, load again.", (226, 118, 40), "Gunner Oakes", (16.5, -10.5, 0.), 0,
                       [("pouches", "Deep pouches", "Half as many rounds again for every gun"),
                        ("drill", "Gun drill", "You load a quarter faster"),
                        ("hot", "Hot loads", "Your guns hurt the big ones a third more")],
                       [("Box of cartridges", 1), ("Lathe tool", 2), ("Red-veined ichor", 6)]),
    "terriers": Faction("The Terriers", "Fast and close", "In, bite, out.", (84, 178, 128), "Nan Tully", (-17.5, -1.5, 0.), 1,
                        [("lungs", "Good lungs", "You can run for a third longer"),
                         ("feet", "Quick feet", "You run a little faster"),
                         ("knife", "Ratter's knife", "Cuts deeper, and never tires you")],
                        [("Coil of good rope", 1), ("Dead delver's tag", 2), ("Cutting of the growth", 6)]),
}
IDS = list(ALL)
NEEDS = (10, 26, 45)                                                   # standing for the first, second and third unlock. A faction's four jobs come to 52
MOST = 99

SOLES, COAT, RAG = .67, .75, .5                                        # how far your steps carry, how far off you are seen, how far your guns are heard, against the usual
POUCHES, DRILL, HOT = 1.5, 1.25, 1.33                                  # rounds you go down with; how fast you load; harm to the big ones
LUNGS, FEET, KNIFE = 1.33, 1.08, 1.5                                   # seconds of running; how fast; what a stab does to one that has seen you


def unlocked(standing):
    """How many of its three things a faction lets you use."""
    return sum(standing >= n for n in NEEDS)


def perks(colours, standing):
    """The keys of everything you can use now. colours: whose you wear, or "". standing: {faction: how much}."""
    return {u[0] for u in ALL[colours].unlocks[:unlocked(standing.get(colours, 0))]} if colours in ALL else set()


#        jobs that are something done on one trip: how many or how much, and the most seconds it may take
LAMPS, SILENT, SHOT, BIG, STABBED, FAST = "lamps", "silent", "shot", "big", "stabbed", "fast"
HURRY = 480.


class Tally:
    """What you have done on this trip."""
    def __init__(self):
        self.lamps, self.fired, self.shot, self.stabbed, self.big, self.clock = set(), 0, 0, 0, 0, 0.

    def met(self, deed, worth):
        """deed: (what, how much). worth: what is in your pack, in shillings. The two that depend on how you leave can come undone again."""
        what, much = deed
        if what == SILENT:
            return self.fired == 0 and worth >= much
        if what == FAST:
            return self.clock <= HURRY and worth >= much
        return (len(self.lamps) if what == LAMPS else getattr(self, what)) >= much
