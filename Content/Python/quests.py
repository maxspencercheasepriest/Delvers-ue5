"""Who in the square wants something fetched, what it is, and where in the Delve it turned up missing. Plain words and numbers, no Unreal.
Each person asks for one thing at a time. The thing itself is put somewhere different on every trip until you bring it up; places are metres."""
import loot

#          who, where they stand, which mannequin. The first, fourth and fifth are in front of you when you arrive; the others wait outside the pub and the Assay Office
PEOPLE = [("Mrs Pell", (-1., 5., 0.), 1), ("Corrigan", (-26., -3.25, 0.), 0), ("Miss Thorne", (30., 20.5, 0.), 1), ("Father Abel", (9., -3., 0.), 0), ("Sergeant Voss", (4., -5.5, 0.), 0)]
MYSTIC = (29.9, 11.6, 0.)                                            # where Zerrin stands, who teaches perks (perks.py) and wants nothing fetched
NOT, ASKED, FOUND, DONE = range(4)                                     # not asked yet, still down there, brought up but not handed over, finished


class Quest:
    def __init__(self, who, thing, room, rattle, model, size, lift, where, place, pays, thanks, ask, wait, end, trail=(), many=1):
        self.trail, self.many = trail, many                            # trail: what somebody missing left behind, in order: (where, what it says, what the journal says then); many: how many are wanted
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
    Quest(3, "Bell ringer's key", .1, .1, "Corpse", 1., 0., loot.TUNNELS, "Lodgings in the houses on Lantern Row", 130, 8,
          "Tom Ansell rang our bell for thirty years. He went down after the gate was shut, and nobody has seen him. He had a room on Lantern Row. Find out what became of him.",
          "Start with his room on Lantern Row. If the worst has happened, bring me the key he wore. Then I can stop wondering.",
          "So that's where he was going. He'd have heard it from up here, you know. Thank you for looking. Nobody else would.",
          trail=((loot.HOMES, "A note: They said the bell was rung from The Works. I'm going to see.", "He went to The Works to find who rang the bell"),
                 (loot.WORKS, "Chalked on the floor: It's under us. The ringing is under us. T.A.", "He followed the ringing down, to the tunnels"))),
    Quest(4, "Hale's whistle", .1, .2, "Corpse", 1., 0., loot.GRAVEYARD, "Her beat, the shops on Lantern Row", 120, 6,
          "Constable Mary Hale was on the Lantern Row beat when the gate shut. I wrote her down as lost. I never looked, and I should have. Will you?",
          "Her beat was the shops. She wrote everything down, so look for pages. Bring her whistle back if she can't blow it.",
          "She got them as far as the Minster, then. All of them. I'll change what I wrote.",
          trail=((loot.SHOPS, "Her notebook: Eleven people with me. Making for the canal.", "She took eleven people to the canal"),
                 (loot.CANAL, "Her notebook: No boat. They can swim no better than I can. The Minster.", "No boat came, so she made for the Minster"))),
    Quest(2, "Ichor sample", .5, .4, "Ichor_Portable", 1., 0., loot.WORKS, "Any tank or stand of ichor", 140, 5,
          "I need three samples of ichor, each from a different place. Not a bottle somebody left lying about. Drawn fresh, by you. The tanks and stands will do. It takes a moment, and it hisses.",
          "Three, each from a different tank or stand. Stay close and hold on until it stops.",
          "Three samples, three places, and they are all moving the same way. Look at them. No, don't. Take your money.", many=3),
]
FIRST = len(loot.LOOT)                                                 # in your pack, quest things are numbered on from the loot
loot.also([(q.thing, 0, q.room, q.rattle, 0) for q in QUESTS])


FIRSTS = [0, 1, 12, 10, 11]                                           # what each of them asks for first


def next_for(who, kept):
    """What this person has to say to you: the number of a quest, or None when they have nothing more to ask."""
    mine = [i for i in FIRSTS + [i for i in range(len(QUESTS)) if i not in FIRSTS] if QUESTS[i].who == who and kept[i] != DONE]
    return next((i for i in mine if kept[i] != NOT), mine[0] if mine else None)   # what you have already taken on comes first


def level(m, n):
    """Flat floor with room round it, so nothing is left hanging over a stair."""
    x, y, z = m.at[n]
    for a, b in ((.7, 0.), (-.7, 0.), (0., .7), (0., -.7)):
        k = m.nearest((x + a, y + b, z), 1.)
        if k is None or abs(m.at[k][2] - z) > .05:
            return False
    return True


def hide(m, kept, r):
    """Where each thing you have been asked for is this time: {quest: place}, and {quest: every place on the trail} for people who are missing. A generator, so the level doesn't freeze."""
    homes = yield from loot.parts(m)
    yield
    out, trails = {}, {}
    for i, q in enumerate(QUESTS):
        if kept[i] != ASKED or q.many > 1:
            continue
        for where in [t[0] for t in q.trail] + [q.where]:
            able = homes.get(where) or m.main_list
            for _ in range(60):
                n = r.choice(able)
                if level(m, n) and all(sum((a - b) ** 2 for a, b in zip(m.at[n], p)) > 4. for p in list(out.values()) + sum(trails.values(), [])):
                    break
            if q.trail:
                trails.setdefault(i, []).append(m.at[n])
            else:
                out[i] = m.at[n]
            yield
    return out, trails
