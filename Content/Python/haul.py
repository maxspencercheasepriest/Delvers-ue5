"""Moving things between something you have opened and what you carry. Rules only: no screen, no Unreal.
box: anything with a list called inside (loot.Spot). trip: whoever is carrying (trip.Trip: pack, bandages, belt).
Each move looks at the box again as it is made, so several people can have the same one open: the first to take a thing gets it and the next is told GONE."""
import belt as B
import loot as L
import trip as T

TOOK, FULL, GONE = "took", "full", "gone"
PACK, POCKET = "pack", "pocket"


def place(trip, i):
    """Where one of these would go: your pocket or belt if it's something you use and there is room there, else your pack, else None."""
    if i == L.BANDAGE and trip.bandages < T.CARRY:
        return POCKET
    if 0 <= i - B.FIRST < len(B.MOST) and trip.belt[i - B.FIRST] < B.MOST[i - B.FIRST]:
        return POCKET
    return PACK if trip.pack.used + L.ROOM[i] <= trip.pack.room + .001 else None


def take(box, trip, i):
    """One thing out of the box."""
    if i not in box.inside:
        return GONE
    where = place(trip, i)
    if not where:
        return FULL
    box.inside.remove(i)
    if where == PACK:
        trip.pack.add(i)
    elif i == L.BANDAGE:
        trip.bandages += 1
    else:
        trip.belt[i - B.FIRST] += 1
    return TOOK


def put(box, trip, i, where=PACK):
    """One thing back into the box."""
    if where == PACK:
        if i not in trip.pack.items:
            return GONE
        trip.pack.items.remove(i)
    elif i == L.BANDAGE:
        if trip.bandages < 1:
            return GONE
        trip.bandages -= 1
    else:
        if trip.belt[i - B.FIRST] < 1:
            return GONE
        trip.belt[i - B.FIRST] -= 1
    box.inside.append(i)
    return TOOK


def drop(box, trip, i, where, ground):
    """One thing onto the ground: out of the box if where is None, else from wherever you had it."""
    if where is not None:
        return put(ground, trip, i, where)
    if ground is box or i not in box.inside:
        return GONE
    box.inside.remove(i)
    ground.inside.append(i)
    return TOOK


def shift(trip, i, where):
    """From your pack to your belt or pocket, or the other way."""
    if where == PACK:
        if i not in trip.pack.items:
            return GONE
        trip.pack.items.remove(i)                                      # (so that a full pack doesn't stop it, and place() looks at the belt first)
        if place(trip, i) != POCKET:
            trip.pack.items.append(i)
            return FULL
        if i == L.BANDAGE:
            trip.bandages += 1
        else:
            trip.belt[i - B.FIRST] += 1
        return TOOK
    if (trip.bandages if i == L.BANDAGE else trip.belt[i - B.FIRST]) < 1:
        return GONE
    if not trip.pack.add(i):
        return FULL
    if i == L.BANDAGE:
        trip.bandages -= 1
    else:
        trip.belt[i - B.FIRST] -= 1
    return TOOK


def take_all(box, trip):
    """Everything there is room for, dearest first. Returns what came across."""
    return [i for i in sorted(box.inside, key=lambda i: -L.WORTH[i]) if take(box, trip, i) == TOOK]


def theirs(box):
    """[(thing, how many, None)], dearest first."""
    return [(i, box.inside.count(i), None) for i in sorted(set(box.inside), key=lambda i: (-L.WORTH[i], i))]


def mine(trip):
    """[(thing, how many, PACK)]: your pack, bulkiest first."""
    return [(i, n, PACK) for i, n in trip.pack.rows(True)]


def worn(bandages, belt):
    """What each of loop_layout.TOOLS shows: (thing or None if it never leaves you, its name, how many). The first is what you swing: the knife, unless you found something better."""
    big = next((k for k in range(B.KEY + 1, len(B.THINGS)) if belt[k]), None)
    first = (None, "Knife", 1) if big is None else (B.FIRST + big, B.THINGS[big][0], belt[big])
    return [first, (None, "Lantern", 1), (None, "Journal", 1), (L.BANDAGE, L.NAMES[L.BANDAGE], bandages)] + [(B.FIRST + k, B.THINGS[k][0], belt[k]) for k in (B.DYNAMITE, B.MEDKIT, B.TONIC, B.KEY)]
