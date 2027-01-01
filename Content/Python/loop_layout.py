"""Where the pack, the things you find and the prompts go on the screen, and every line of text they can show. Plain numbers and words, no Unreal.
Art/loop_art.py draws each list as one picture with a row for each line; the game shows the row it wants. The cards are in the style of hud_layout.py."""
import json
import os

import belt
import bounty
import factions
import loot
import quests
import words as said

ITEMS = ["%s|%s" % (name, "%ds" % worth if worth else "wanted") for name, worth in zip(loot.NAMES, loot.WORTH)]  # name on the left, worth on the right
PROMPTS = ["E   Search the " + k for k in loot.KINDS + [loot.LEFT]] + [
    "Search homes and crates, then get out alive", "Nothing in it", "Your pack is full. Open it and press a number to leave something", "You left it behind",
    "E   Ring for the lift", "The lift is coming. So is everything that heard it", "The lift is here. Get in", "The lift went up without you",
    "E   Signal the barge", "The barge is making ready. Everything heard that", "The barge is ready. Stand by it", "The barge went without you",
    "Bandaging", "You have no bandages", "H   Bandage yourself", "You are not hurt",
    "You can't afford that", "Bought", "You can't carry any more of those", "They have nothing bigger than your pack",
    "E   See what the apothecary has", "E   See what the outfitter has", "You have no dynamite", "Not up here", "You have no tonic", "Save it for the Delve", "You won't tire for half a minute", "You are too tired",
    "The river put it out", "You have no medkit", "Using the medkit", "It's locked, and you have no key", "Unlocking it",
    "E   Look at the guns", "Bought. Choose what you carry under Loadout in the menu, M", "You already have one", "Nothing more to ask of you just now", "People here have work for you. Follow the red mark",
    "E   Search the Verger", "Something is asleep in front of the altar", "The Verger is awake", "It has gone back to the altar", said.BIG["Verger"][3],
    "E   Put out the lamp", "E   Light the lamp", "E   Ask what they have heard"] \
    + ["E   Look at what they left", "E   Draw off some ichor", "That's all it will give you. Find another", "That's enough ichor. Get it out"] \
    + [t[1] for q in quests.QUESTS for t in q.trail] + ["E   Unlock the " + k for k in belt.LOCKED] + ["E   Talk to " + p[0] for p in quests.PEOPLE] + ["E   Take it: " + q.thing.lower().replace("nell", "Nell").replace("voss", "Voss").replace("francis", "Francis").replace("hale", "Hale") for q in quests.QUESTS]
AGAIN = "E   Look in it again"
RUMOURS = ["The Verger was only ever a big quiet man. He still keeps the candles.", "Put the lamps out behind you. They like to see where you've been.", "My cousin brought up a relic. Bought a house. Won't sleep in it.",
           "Never run in the Minster. Anywhere else, run.", "Hear one overhead? Stand still. It can't tell which floor you're on.", "They won't go in the river. Neither should you.",
           "Somebody rings that barge bell most nights. Nobody gets off it.", "Best things are behind locks. Buy a key before you go, not after.", "Make it charge a pillar, the last one told me. He was the last one."]
PROMPTS += RUMOURS + [AGAIN]
MORE = ["Bargemen won't tie up at the Docks now. Ask where the last three went.", "Water moving at the Docks, and no wind? Get back from the edge.",
        "The Turnkey never quit his post. He just stopped being let off it.", "Hear keys at the Gaol? Get behind him. He's iron in front.",
        "They still operate at the Infirmary. Nobody told the Surgeon to stop.", "Don't aim for the Surgeon's face. It hasn't got one. Aim for the hole in it."]
CALLS = {"lift": "E   Ring for the lift", "barge": "E   Signal the barge", "carriage": "E   Throw the signal for the carriage",
         "room": "E   Ring for the ascending room", "hoist": "E   Ring for the hoist", "trap": "E   Ring up to the flies"}   # the first of four lines for each
PROMPTS += [CALLS["carriage"], "The carriage is coming. The whole line can hear it", "The carriage is here. Get in", "The carriage went without you",
            "E   Unlock the grate", "E   Force the grate. A key would be quieter", "Forcing the grate", "The grate is open", "E   Climb out", "Climbing"]
TRAIN = ["E   Throw the lever to call the train", "The train is coming. Everything on the line can hear it", "The train is in. Get aboard before it leaves", "The train went without you",
         "It's about to leave. Get aboard", "You're aboard. Hold out until it leaves"]
PROMPTS += TRAIN
GOING = ["Going up in %d" % i for i in (5, 4, 3, 2, 1)]                 # in any of the lifts, once you are in it. GOING[-n] is n seconds
PROMPTS += [CALLS["room"], "It's coming down. The whole park can hear it", "The room is down. Get in", "It went up without you. Ring again",
            CALLS["hoist"], "They're taking up the rope. The whole gaol can hear it", "The hoist is ready. Get in the cage", "They gave up on you. Ring again",
            CALLS["trap"], "Somebody up there is hauling. The whole house can hear it", "The ropes are tight. Stand on the star", "They've let go of the ropes. Ring again"]
PROMPTS += [b[0] for b in said.BIG.values()] + [t for k, b in said.BIG.items() if k != "Verger" for t in (*b[1:], "E   Search the " + k)]   # the big ones
PROMPTS += MORE + GOING
SEER = "E   Talk to Zerrin, who teaches perks"
TAUGHT = "Zerrin has something to teach you, by the striped tent"
GREETINGS = ("People here have work for you. Follow the red mark", TAUGHT, *[b[0] for b in said.BIG.values()])     # give way to whatever is in front of you
PROMPTS += [SEER, TAUGHT, "E   Pick the lock", "Picking the lock", "Not yet"]
DEED = "That's the job done. Now get out alive"
PROMPTS += [DEED]
PROMPTS += said.FINDS + said.SETS + [said.SMELL, said.LEFT, said.PAIR, said.BUSY]
RUMOURS = RUMOURS + MORE
BUG = ["Left mouse bursts it. Right mouse looks through its eyes", "Press its key again to come back to yourself", "You have no parasite", "Something has hold of you", "It waits where you left it", "It won't go any farther from you", "It has died", "You have lost it", "E   Pick it up again"]   # parasite_play.py
PROMPTS += BUG
OPENERS = ("Search homes and crates, then get out alive", *[b[0] for b in said.BIG.values()])               # gives way to the first thing you can do
TALK = [p for p in PROMPTS if p.startswith("E   Talk to")]
TAKE = [p for p in PROMPTS if p.startswith("E   Take it")]
WELCOME = "People here have work for you. Follow the red mark"
TITLES = ["Your pack", "You got out alive", "You died down there", "You drowned", "Crowther & Vale"] + [p[0] for p in quests.PEOPLE] + ["The apothecary", "The outfitter", "Journal"] + ["The " + k for k in said.BIG]
SUBS = ["Press a number to leave one behind", "The rest is in your stash. Sell it from the menu, M", "Everything you were carrying is still down there", "Worth about", "Paid you", "Lost", "E   Carry on", "Gunsmiths. Press a number to buy", "E   Say you'll look for it", "E   Hand it over", "E   Leave", "Press a number to buy", "J   Put it away", "What you have been asked for", "The bounty is paid. The rest is in your stash"]
PAID = len(SUBS) - 1                                                   # the line for when you brought up the proof (bounty.py)
WANTS = loot.WANTS
row = lambda i, n: (0., i / float(n), 1., 1. / n)                      # the slice of a picture that shows line i of n
ROWS, FOUND = 9, 3
SHELVES = ROWS + 1                                                     # lines in a shop: the gunsmith has one more, which the 0 key buys
_y = lambda i: .205 - i * .043
ware_y = lambda i: .208 - i * .051                                     # in the shops, where the pictures are larger

#       what is always in view while you play, after Flick's picture of Hunger (2027-01-01): what you can use at the bottom left with the people you came with above it, health in the
#       middle at the bottom with stamina over it, guns at the bottom right, what you were asked for down the right, and a thin compass at the top.
#       These are measured before hud_layout.on_screen draws everything at the edges of the screen SMALL times this size.
HEALTH = (.507, .019)                                                  # how long and how high the red bar is
HEALTH_Y, AIR_Y, WIND_Y = .068, .091, .112                             # up from the bottom of the screen
WIND, AIR = (HEALTH[0], .0045), (HEALTH[0], .007)
LAMP = (-.312, .094)                                                   # the lantern, to the left of your health. How easily you can be seen is as far to the right
BOX, BOX_Y, CAP_Y = .066, .107, .062                                   # the boxes for what you can use, and their keys under them
BOX_X = lambda i: .050 + BOX / 2 + .080 * i                            # from the left side of the screen
SECOND = .172                                                          # a pistol in each hand: how far the blade moves to make room for the second one's cartridges
MATE_Y = lambda i: .232 + .096 * i                                     # the others in your team, from the bottom up
MATES, JOBS = 3, 5
JOB = (.520, .066)
JOB_Y = lambda i: -.182 - .072 * i
#        name            picture     anchor    offset          size          draw order: as hud_layout.CARDS
CARDS = [("Hurt",        "Hurt",     (0, 0),   (0., 0.),       (2.42, 1.02), -5),
         ("WindBack",    "WindBack", (0, -1),  (0., WIND_Y),   (WIND[0] + .008, .016), 1),   # stamina, a thin line over your health
         ("Wind",        "Gold",     (0, -1),  (0., WIND_Y),   WIND, 2),
         ("Prompt",      "Prompts",  (0, 0),   (0., -.245),    (.700, .038), 14),
         ("BarBack",     "BarBack",  (0, 0),   (0., -.278),    (.246, .014), 3),
         ("Bar",         "Gold",     (0, 0),   (0., -.278),    (.240, .008), 4),
         ("Exit2",       "Diamond",  (0, 1),   (0., -.062),    (.024, .024), 1),
         ("Bandages",    "Bandages", (-1, -1), (BOX_X(0), BOX_Y), (BOX, BOX), 0),
         ("BandagesN",   "Digits",   (-1, -1), (BOX_X(0) + .020, BOX_Y - .017), (.0172, .028), 2),
         ("Purse",       "Purse",    (1, 1),   (-.140, -.112), (.180, .052), 0)] \
    + [("Purse%d" % i,   "Digits",   (1, 1),   (-.088 - i * .018, -.112), (.0209, .034), 2) for i in range(4)] \
    + [("Found%d" % i,   "Items",    (1, 0),   (-.225, -.060 - i * .050), (.400, .048), 3) for i in range(FOUND)] \
    + [("Panel",         "Panel",    (0, 0),   (0., .020),     (.900, .760), 10),
       ("Title",         "Titles",   (0, 0),   (0., .335),     (.700, .062), 12),
       ("Sub",           "Subs",     (0, 0),   (0., .283),     (.640, .036), 12),
       ("RoomBack",      "BarBack",  (0, 0),   (-.190, -.196), (.406, .016), 12),
       ("Room",          "Gold",     (0, 0),   (-.190, -.196), (.400, .010), 13),
       ("SumWord",       "Subs",     (0, 0),   (-.130, -.250), (.640, .036), 12),
       ("Foot",          "Subs",     (0, 0),   (0., -.315),    (.640, .036), 12)] \
    + [("Sum%d" % i,     "Digits",   (0, 0),   (.085 - i * .022, -.250), (.024, .039), 13) for i in range(4)] \
    + [("Key%d" % i,     "Digits",   (0, 0),   (-.405, _y(i)), (.017, .0275), 13) for i in range(ROWS)] \
    + [("Row%d" % i,     "Items",    (0, 0),   (-.190, _y(i)), (.350, .042), 12) for i in range(ROWS)] \
    + [("Count%d" % i,   "Digits",   (0, 0),   (.030, _y(i)),  (.018, .029), 13) for i in range(ROWS)] \
    + [("Want%d" % i,    "Wants",    (0, 0),   (.240, .150 - i * .062), (.360, .036), 12) for i in range(4)]
CARDS += [("Exit%d" % i,   "Diamond",  (0, 1),   (0., -.062),    (.024, .024), 1) for i in (3,)]
CARDS += [("Mark",       "Mark",     (0, 1),   (0., -.062),    (.026, .026), 2),    # the nearest thing you were asked for, or somebody with something to say
          ("Plain",      "Plain",    (0, 0),   (0., .020),     (.900, .760), 10),   # somebody talking, or a shop
          ("Talk",       "Talk_0",   (0, 0),   (0., .020),     (.780, .420), 12)] \
    + [("Ware%d" % i,    "Wares",    (0, 0),   (.020, ware_y(i)),  (.780, .048), 12) for i in range(SHELVES)] \
    + [("Key%d" % ROWS,  "Digits",   (0, 0),   (-.405, _y(ROWS)), (.017, .0275), 13)]
CARDS += [("Eye",        "Eye",      (0, -1),  (-LAMP[0], LAMP[1]),  (.080, .0349), 1),    # how easily you can be seen
          ("Colours",    "Colours",  (0, -1),  (.388, LAMP[1]),  (.034, .0408), 1),    # whose you are wearing
          ("BossName",   "Titles",   (0, 1),   (0., -.128),    (.520, .046), 2),    # while the big one is after you
          ("BossBack",   "BarBack",  (0, 1),   (0., -.160),    (.486, .014), 1),
          ("BossBar",    "Blood",    (0, 1),   (0., -.160),    (.480, .009), 2)]
SHELF = ["Knife"]                                          # always yours
BELT = ["Dynamite", "Medkit", "Tonic", "Trap", "Parasite", "Key"]
WORN = [belt.DYNAMITE, belt.MEDKIT, belt.TONIC, belt.TRAP, belt.PARASITE, belt.KEY]   # which of belt.THINGS each of those counts
BLADE = -.254                                                          # your knife, or what you carry instead, is with your guns
CARDS += [(n, n, (-1, -1), (BOX_X(i + 1), BOX_Y), (BOX, BOX), 0) for i, n in enumerate(BELT)] + [("Knife", "Knife", (1, -1), (BLADE, BOX_Y), (BOX, BOX), 0)] \
    + [("BeltN%d" % i, "Digits", (-1, -1), (BOX_X(i + 1) + .020, BOX_Y - .017), (.0172, .028), 2) for i in range(len(BELT))] \
    + [("Note%d" % i, "Notes", (0, 0), (.0, _y(i)), (.820, .036), 12) for i in range(ROWS)]
#       the shelves up top, after the gunsmith's in the same picture: (name, what it does, price or None)
GOODS = [("Bandage", "Stops the worst of it", 8), ("Medkit", "Good as new, if you can sit still for it", belt.PRICE[belt.MEDKIT]), ("Tonic", "Run for half a minute and never tire", belt.PRICE[belt.TONIC]),
         ("Bigger pack", "Room for 16", 40), ("Biggest pack", "Room for 20", 110), ("Pack", "They have nothing bigger than yours", None), ("Dynamite", "Light it, throw it, get away from it", belt.PRICE[belt.DYNAMITE]), ("Key", "Opens one lock. Best things are behind locks", belt.PRICE[belt.KEY]),
         ("Spear", "Longer than their arms. You can throw it", belt.PRICE[belt.SPEAR]), ("Sword cane", "Quick and quiet, and hardly tires you", belt.PRICE[belt.CANE]), ("Bear trap", "Holds one by the leg while you see to it", belt.PRICE[belt.TRAP]),
         ("Machete", "Heavy enough to finish one in two", belt.PRICE[belt.MACHETE]), ("Rapier", "Long, quick and light", belt.PRICE[belt.RAPIER]),
         ("Parasite", "Let it go, steer it up a wall, and burst it", belt.PRICE[belt.PARASITE])]
#       the journal: three lines for each quest (looking, got it on you, got it home), two for each noticeboard request, and one for nothing
NOTES = [n for q in quests.QUESTS for n in ((q.thing, q.place), (q.thing, "In your pack. Get it out" if not q.deed else "Good so far. Get out now" if q.deed[0] in (factions.SILENT, factions.FAST) else "Done. Get out alive"), (q.thing, ("Tell " if q.deed else "Take it to ") + quests.PEOPLE[q.who][0]))] \
    + [n for w, p in zip(WANTS, ("Homes", "The canal, the pit, The Works", "Homes, pubs, shops", "The Works, the pit")) for n in ((w, p), (w, "In your pack. Get out with it"))] \
    + [(q.thing, t[2]) for q in quests.QUESTS for t in q.trail] \
    + [n for k, (proof, pays, where) in bounty.ALL.items() for n in (("The " + k, "Worth %ds dead, %s tonight" % (pays, where)), ("The " + k, "Dead. Take the proof off the body"), (proof, "In your pack. Get it out for %ds" % pays))] \
    + [("Nothing yet", "People in the square have work for you")]
BOUNTIES = len(NOTES) - 1 - 3 * len(bounty.ALL)                        # where the lines about the price on the big one start: alive, dead, got the proof
#       the keys, drawn apart because Settings can move them: on the lantern, the bandages and the belt, and in front of a line of words
CAP = (.084, .029)
CAPS = [("F", (0, -1), LAMP[0], .045), ("H", (-1, -1), BOX_X(0), CAP_Y)] + [(k, (-1, -1), BOX_X(i + 1), CAP_Y) for i, k in enumerate(("Throw", "Mend", "Drink", "Trap", "Parasite"))] + [("V", (1, -1), BLADE, CAP_Y), ("J", (1, 1), -.050 - CAP[0] / 2, 0.)]
CARDS += [("Cap%d" % i, "Caps", at, (x, y), CAP, 3) for i, (_, at, x, y) in enumerate(CAPS)] \
    + [("PromptKey", "KeyNames", (0, 0), (0., -.245), (.120, .038), 14), ("FootKey", "KeyNames", (0, 0), (0., -.315), (.120, .036), 12), ("HintKey", "KeyNames", (0, 0), (-.142, -.33), (.120, .034), 1)]
try:
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Data", "words.json")) as f:
        WORDS = json.load(f)                                           # how far across each line its words begin, after the key
except Exception:
    WORDS = {}


def words(picture, i, wide):
    """A line that starts with a key, without it: (slice of its picture, size, shift, where the key ends). None if it has no key."""
    x = (WORDS.get(picture) or [0] * (i + 1))[i]
    lines = PROMPTS if picture == "Prompts" else SUBS
    c = row(i, len(lines))
    return x and ((x, c[1], 1. - x, c[3]), (1. - x) * wide, x / 2. * wide, (x - .5) * wide)


#       what you opened, or the ground at your feet, what is in your pack, and what you brought with you (haul_screen.py): 0 is the left list, 1 the pack, 2 what you brought
HAUL, HAUL_STEP, HAUL_X = 9, .050, (-.425, 0., .425)
HAUL_WIDE, HAUL_EDGE = .207, (.650, -.360, .400)                       # half a list; how far the panel goes to either side, down and up. Let go of a thing past that and it is on the ground
haul_y = lambda i: .222 - i * HAUL_STEP
PACK, GROUND, KIT = "your pack", "on the ground", "with you"
HEADS = loot.KINDS + [loot.LEFT] + list(said.BIG) + [PACK, GROUND, KIT]
HAUL_SAYS = {"Click": "Drag a thing across, or click it. Drag it off the edge to drop it", "Full": "There's no room for the rest", "Swap": "No room for that. Put something back and it comes across", "Gone": "Somebody has had that",
             "Ground": "Drag a thing off the edge to drop it, or press its number", "Up": "What you're taking down. Change it under Loadout and Stash in the menu", "Room": "There's no room for that", "Drop": "Let go to drop it here", "Keep": "That stays with you"}
HAUL_DOES = [("E", "Take all that fits"), ("Tab", "Close")]
#       what hangs on you, five to a line: (what the picture is called, what it says under it). The first is the knife, or whatever you found to swing instead of it
TOOLS = [("Knife", "Blade"), ("Lantern", "Lantern"), ("Journal", "Journal"), ("Clean bandage", "Bandages"), ("Dynamite", "Dynamite"), ("Medkit", "Medkit"), ("Tonic", "Tonics"), ("Key", "Keys"), ("Bear trap", "Traps"), ("Parasite", "Parasites")]
TOOL_SIZE = .076
tool_at = lambda i: (HAUL_X[2] - .164 + .082 * (i % 5), .038 - .112 * (i // 5))
gun_y = lambda i: .214 - .078 * i
ICONS = list(dict.fromkeys(loot.NAMES + [t[0] for t in TOOLS]))        # one picture with all of them, ICON_WIDE to a line
ICON_WIDE = 10
ICON_HIGH = -(-len(ICONS) // ICON_WIDE)


def icon(name):
    """The slice of the Icons picture that shows this thing."""
    i = ICONS.index(name)
    return (i % ICON_WIDE) / float(ICON_WIDE), (i // ICON_WIDE) / float(ICON_HIGH), 1. / ICON_WIDE, 1. / ICON_HIGH


CARDS += [("Haul", "Haul", (0, 0), (0., .020), (1.300, .760), 15)] \
    + [("HaulHead" + s, "Heads", (0, 0), (x, .322), (.400, .054), 17) for s, x in zip("LRK", HAUL_X)] \
    + [("HaulLit", "Lit", (0, 0), (0., 0.), (.410, .049), 16), ("HaulWant", "Sought", (0, 0), (0., 0.), (.410, .049), 16)] \
    + [("HaulRow%s%d" % (s, i), "Items", (0, 0), (x + .024, haul_y(i)), (.400, .048), 17) for s, x in zip("LR", HAUL_X) for i in range(HAUL)] \
    + [("HaulCount%s%d" % (s, i), "Digits", (0, 0), (x + .190, haul_y(i)), (.018, .029), 18) for s, x in zip("LR", HAUL_X) for i in range(HAUL)] \
    + [("HaulKey%s%d" % (s, i), "Digits", (0, 0), (x - .192, haul_y(i)), (.015, .024), 18) for s, x in zip("LR", HAUL_X) for i in range(HAUL)] \
    + [("HaulRoomBack", "BarBack", (0, 0), (HAUL_X[1], -.212), (.406, .016), 17), ("HaulMore", "Bone", (0, 0), (HAUL_X[1], -.212), (.400, .010), 18), ("HaulOver", "Blood", (0, 0), (HAUL_X[1], -.212), (.400, .010), 18),
       ("HaulRoom", "Gold", (0, 0), (HAUL_X[1], -.212), (.400, .010), 19), ("HaulSays", "HaulSays", (0, 0), (-.210, -.272), (.800, .038), 17)] \
    + [("HaulCap%d" % i, "KeyNames", (0, 0), (x - .060 - .008, -.318), (.120, .036), 17) for i, x in enumerate((-.430, -.090))] \
    + [("HaulDoes%d" % i, "HaulDoes", (0, 0), (x + .110, -.318), (.220, .036), 17) for i, x in enumerate((-.430, -.090))] \
    + [("HaulGun%d" % i, "Gun_Rifle", (0, 0), (HAUL_X[2] - .098, gun_y(i)), (.200, .0625), 17) for i in range(2)] \
    + [("HaulName%d" % i, "Arms", (0, 0), (HAUL_X[2] + .108, gun_y(i) + .016), (.190, .030), 17) for i in range(2)] \
    + [("HaulShot%d" % i, "Shots", (0, 0), (HAUL_X[2] + .108, gun_y(i) - .016), (.190, .030), 17) for i in range(2)] \
    + [("HaulIn%s%d" % (s, i), "Digits", (0, 0), (HAUL_X[2] + .108 + x, gun_y(i) - .016), (.014, .0225), 18) for i in range(2) for s, x in (("TensA", -.084), ("OnesA", -.072), ("TensB", .008), ("OnesB", .020))] \
    + [("HaulTool%d" % i, "Icons", (0, 0), tool_at(i), (.060, .060), 17) for i in range(len(TOOLS))] + [("HaulMany%d" % i, "Digits", (0, 0), (tool_at(i)[0] + .027, tool_at(i)[1] - .024), (.018, .029), 18) for i in range(len(TOOLS))] \
    + [("HaulAsk%d" % i, "Wants", (0, 0), (HAUL_X[2] - .020, -.202 - i * .034), (.360, .036), 17) for i in range(4)] \
    + [("HaulWorth", "Subs", (0, 0), (-.030, -.238), (.640, .036), 17)] + [("HaulSum%d" % i, "Digits", (0, 0), (.084 - .015 * i, -.238), (.016, .026), 18) for i in range(4)] \
    + [("HaulDrag", "Icons", (0, 0), (0., 0.), (.090, .090), 20), ("HaulPointer", "Pointer", (0, 0), (.013, -.017), (.034, .034), 21)]
#       what you have been asked for, down the right: the lines of NOTES, each with a heading. J opens the journal, which has all of them
CARDS += [("Job%d" % i, "Jobs", (1, 1), (-.050 - JOB[0] / 2, JOB_Y(i)), JOB, 1) for i in range(JOBS)]
#       the people you came with: their face, what they are called, how they are, and how they're doing
FACES = ["Baker", "Marine", "Explorer"]                                # in the order of bodies.DELVERS
CALLED = ["Somebody", "The host"] + ["Player %d" % i for i in range(2, 17)]
INKS = MATES + 1                                                       # a colour for each, and grey for the dead
HOW = ["above", "below", "proof", "dead"]
CARDS += [("MateFace%d" % i, "Faces", (-1, -1), (.050 + .036, MATE_Y(i)), (.072, .072), 0) for i in range(MATES)] \
    + [("MateHow%d" % i, "MateHow", (-1, -1), (.050 + .036, MATE_Y(i) - .036), (.030, .030), 2) for i in range(MATES)] \
    + [("MateName%d" % i, "MateNames", (-1, -1), (.134 + .140, MATE_Y(i) + .008), (.280, .036), 1) for i in range(MATES)] \
    + [("MateBack%d" % i, "BarBack", (-1, -1), (.138 + .060, MATE_Y(i) - .020), (.124, .010), 1) for i in range(MATES)] \
    + [("MateLife%d" % i, "Blood", (-1, -1), (.138 + .060, MATE_Y(i) - .020), (.120, .006), 2) for i in range(MATES)]
NAMES = {c[0] for c in CARDS}


def called(name, who, ink):
    """Which line of the picture of names this one is. One that somebody typed isn't in it, so they go by their number."""
    i = CALLED.index(name) if name in CALLED else min(who + 1, len(CALLED) - 1) if who else 1
    return row(i * INKS + ink, len(CALLED) * INKS)


def digits(name, number, most=4):
    """What the cards name0 (units), name1 (tens)... show: {card: digit or None}."""
    number = max(0, min(10 ** most - 1, int(number)))
    return {"%s%d" % (name, i): (number // 10 ** i) % 10 if i == 0 or number >= 10 ** i else None for i in range(most)}
