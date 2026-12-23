"""Who in the square wants something fetched, what it is, and where in the Delve it turned up missing. Plain words and numbers, no Unreal.
Each person asks for one thing at a time. The thing itself is put somewhere different on every trip until you bring it up; places are metres."""
import loot

#          who, where they stand, which mannequin. The first, fourth and fifth are in front of you when you arrive; the others wait outside the pub and the Assay Office
PEOPLE = [("Mrs Pell", (-1., 5., 0.), 1), ("Corrigan", (-26., -3.25, 0.), 0), ("Miss Thorne", (30., 20.5, 0.), 1), ("Father Abel", (9., -3., 0.), 0), ("Sergeant Voss", (4., -5.5, 0.), 0)]
NOT, ASKED, FOUND, DONE = range(4)                                     # not asked yet, still down there, brought up but not handed over, finished


class Quest:
    def __init__(self, who, thing, room, rattle, model, size, lift, where, place, pays, thanks, ask, wait, end):
        self.who, self.thing, self.room, self.rattle, self.model, self.size, self.lift = who, thing, room, rattle, model, size, lift
        self.where, self.place, self.pays, self.thanks, self.says = where, place, pays, thanks, (ask, wait, end)


#               who, the thing, room, rattle, model, its size, how far off the floor (m), where it can be, what they call that, shillings, reputation, what they say: asking, waiting, thanking
QUESTS = [
    Quest(0, "Brown suitcase", 2., 0., "Suitcase_Open", .8, 0., loot.HOMES, "The houses on Lantern Row", 60, 4,
          "My sister packed a suitcase the night they shut the gate. She got up the stair. It didn't. Brown leather, brass corners. I don't mind what's left in it.",
          "Brown leather, brass corners. She would have set it down in one of the houses.",
          "That's hers. That's her writing on the label. Take this, and don't argue."),
    Quest(1, "Francis's pistol", 1., .2, "Gun_Broomhandle", 1., .1, loot.WORKS, "The Works", 90, 4,
          "My brother Francis kept a broomhandle under his coat on the late shift at The Works. He never came off that shift. Bring me the pistol and I'll know he used it.",
          "He was on the floor of The Works. Mind the noise down there, it covers more than your own feet.",
          "Empty. Good lad, Francis. The drinks are yours whenever you want them."),
    Quest(2, "Assay scales", 2., .9, "Scales", .5, 0., loot.WORKS, "The Works", 80, 3,
          "We left our good scales in The Works, and I have been weighing ichor on a grocer's set since. They rattle, so walk, don't run.",
          "The scales are in The Works still. Brass, with two pans. Do try not to drop them.",
          "Not even bent. You have no idea how much money this office has been losing."),
    Quest(3, "Burial book", 1., 0., "Papers", .22, .01, loot.CATHEDRAL, "The Minster", 75, 6,
          "The Minster's burial book is still inside. Four hundred names, and nobody up here remembers half of them. I would like to read them out properly.",
          "The book is in the Minster, if the damp has spared it. Go quietly in there.",
          "Every page. I will start tonight. You are welcome to come and listen."),
    Quest(4, "Voss's rifle", 2., .3, "Gun_Rifle", 1., .13, loot.GRAVEYARD, "The Minster graveyard", 85, 3,
          "I held the graveyard gate until the lamps went. Then I ran, and I left my rifle. It has my number on the stock. I'd rather it was up here with me.",
          "By the graves, behind the Minster. If something is standing very still in there, it isn't a statue.",
          "That's my number. Right. Nobody needs to hear how you came by it."),
    Quest(0, "Nell's letters", .25, 0., "Papers", .18, .01, loot.HOMES, "The houses on Lantern Row", 45, 5,
          "There were letters too. My sister Nell never said who they were from. She has stopped asking for them, which is how I know she wants them.",
          "Tied with string, she says. Somewhere in the houses.",
          "I haven't read them. Well. I read the one. Thank you."),
    Quest(1, "Cask of the good stuff", 3., .4, "Barrel", .4, 0., loot.PUB, "The old pub on Lantern Row", 50, 2,
          "The old house on Lantern Row had one small cask nobody was told about. I'm telling you about it. It's heavy, so leave room in your pack.",
          "It's in the old pub. If it's empty when I get it, I'll know.",
          "Still sealed! I take back what I said about delvers."),
    Quest(2, "Survey lamp", 1., .6, "Ichor_Portable", 1., 0., loot.PIT, "The pit", 110, 4,
          "One of our survey lamps is at the bottom of the pit, and it is still burning. After all this time. I need to know what is feeding it.",
          "The pit floor. You should see the glow. Don't open it.",
          "It's warm. It shouldn't be warm. Put it down there, please, and wash your hands."),
    Quest(3, "Sanctus bell", 1., 1.2, "Bell_Fallen", .1, .03, loot.CATHEDRAL, "The Minster", 120, 6,
          "There is a small bell by the altar in the Minster. It rings if you so much as breathe on it, and I am told they come when it rings. I ask you anyway.",
          "The small bell, in the Minster. Walk slowly with it.",
          "Hear that? Nobody has heard that in years. God keep you."),
    Quest(4, "Company pay chest", 4., .8, "Crate", .42, 0., loot.PIT, "The pit", 150, 4,
          "The last pay chest went down to the pit and never came up. It's heavy and there's a lot of men still owed. Bring it to me, not to the Company.",
          "The pit floor. You'll want a near empty pack for it.",
          "All there. I'll see it goes to the right doors. This is your share."),
]
FIRST = len(loot.LOOT)                                                 # in your pack, quest things are numbered on from the loot
loot.also([(q.thing, 0, q.room, q.rattle, 0) for q in QUESTS])


def next_for(who, kept):
    """What this person has to say to you: the number of a quest, or None when they have nothing more to ask."""
    return next((i for i, q in enumerate(QUESTS) if q.who == who and kept[i] != DONE), None)


def level(m, n):
    """Flat floor with room round it, so nothing is left hanging over a stair."""
    x, y, z = m.at[n]
    for a, b in ((.7, 0.), (-.7, 0.), (0., .7), (0., -.7)):
        k = m.nearest((x + a, y + b, z), 1.)
        if k is None or abs(m.at[k][2] - z) > .05:
            return False
    return True


def hide(m, kept, r):
    """Where each thing you have been asked for is this time: {quest: place}. A generator, so the level doesn't freeze."""
    homes = {}
    for n in m.main_list:
        homes.setdefault(loot.place(*m.at[n]), []).append(n)
    yield
    out = {}
    for i, q in enumerate(QUESTS):
        if kept[i] != ASKED:
            continue
        able = homes.get(q.where) or m.main_list
        for _ in range(60):
            n = r.choice(able)
            if level(m, n) and all(sum((a - b) ** 2 for a, b in zip(m.at[n], p)) > 4. for p in out.values()):
                break
        out[i] = m.at[n]
        yield
    return out
