"""Finds room for the solid pieces of places_kit.py in the middle of the open floors, and for chains and cables under the ceilings. Writes Art/sets.tsv, which places.py puts down.
  python3 Art/sets.py                the solid pieces
  python3 Art/sets.py hang Docks     what hangs in one district, printed as lines to add to sets.tsv without the first word (a minute or two each)
It reads where you can stand from Content/Data/underground_sound.tsv, so to lay everything out afresh: empty sets.tsv, run export_sound.py, run this, and run export_sound.py again.
A piece only goes where there are GAP metres of open floor all round it, so there is always a way past, for you and for whatever is behind you. Nothing goes near where a trip starts or
ends, near what can be searched, or on the line the train runs on."""
import collections, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + "/../Content/Python"]
import districts
GAP, APART = 2.1, 9.0                       # open floor round each piece, and the least from the middle of one to the next, m
#        how far each reaches from its middle, m; how tall, m; and the most there are of it in one district
KIND = {"Set_PropCart": (1.8, 1.6, 2), "Set_Stones": (1.7, 1.2, 2), "Set_Bunks": (1.3, 1.8, 2), "Set_Cargo": (1.4, 2.0, 3), "Set_Drum": (1.5, 1.5, 3), "Set_Planter": (1.5, 1.4, 3), "Set_Beds": (1.6, 1.2, 2), "Set_Linen": (1.2, 1.1, 2),
        "Set_Handcart": (1.9, 1.4, 2), "Set_Barricade": (1.8, 1.3, 2), "Set_Shoring": (1.9, 3.4, 1), "Set_PipeFrame": (2.8, 3.9, 1), "Set_Relay": (1.0, 1.6, 2), "Set_Sleepers": (2.0, .9, 2), "Set_PayBox": (1.4, 3.4, 1)}
STREET = ("Set_Handcart", "Set_Barricade", "Set_Shoring", "Set_PipeFrame", "Set_Drum")
WHO = {"OldTown": STREET, "Lowgate": ("Set_Sleepers", "Set_Relay", "Set_Handcart", "Set_Drum", "Set_Barricade"), "Exchange": STREET + ("Set_Cargo", "Set_PropCart"), "Terraces": ("Set_Handcart", "Set_Barricade", "Set_Shoring"),
       "Infirmary": ("Set_Beds", "Set_Linen", "Set_Barricade", "Set_Handcart", "Set_PipeFrame"), "Gardens": ("Set_Planter", "Set_Handcart", "Set_Planter", "Set_Barricade", "Set_PipeFrame"), "Docks": ("Set_Cargo", "Set_Drum", "Set_PipeFrame", "Set_Cargo", "Set_Barricade"),
       "Gaol": ("Set_Stones", "Set_Bunks", "Set_Barricade", "Set_PipeFrame", "Set_Handcart"), "Theatre": ("Set_PropCart", "Set_Barricade", "Set_Handcart", "Set_Shoring")}
LINE = ("Set_Sleepers", "Set_Relay", "Set_Barricade", "Set_Drum"); MOST, FEW = 11, 3     # in a district, and in a tunnel


def rows(name): return [l.rstrip("\n").split("\t") if "\t" in l else l.split() for l in open(f"{HERE}/../Content/Data/{name}.tsv") if l[0] != "#" and l.strip()]


def floors():
    """[(x, y, z)] of the places to stand, in the layouts' directions; and the places to keep clear of, with how far."""
    N, keep = [], []
    for l in open(f"{HERE}/../Content/Data/underground_sound.tsv"):
        q = l.split("\t")
        if q[0] == "n": N.append((float(q[1]), float(q[2]), float(q[3])))
        elif q[0] in "ma": keep.append((float(q[1]), float(q[2]), float(q[3]), 1.6))
    for q in rows("starts"): keep.append((float(q[1]), -float(q[2]), float(q[3]), 6.))
    for q in rows("exits"): keep.append((*map(float, q[1:4]), 6.))
    for q in rows("train"):
        if q[0] in ("rail", "stop"): keep.append((*map(float, q[1:4]), 3.2))
    import kit, lantern_row as LR
    rail = [k for k in keep if k[3] == 3.2]; keep += [((a[0] * (4 - t) + b[0] * t) / 4, (a[1] * (4 - t) + b[1] * t) / 4, a[2], 3.2) for a, b in zip(rail, rail[1:]) for t in (1, 2, 3)]
    # ladders, stairs, doors that swing and the lifts keep their room by themselves: you can't stand in them. What you do by hand is kept clear here
    keep += [(x, y, z, 3.4) for n, x, y, z, a, s in LR.P if n.startswith(("Wagon_", "Works_Stair", "Iron_Stair", "Ladder", "Lift", "Do_Gangway", "Te_Bridge", "St_Flight", "Pe_"))]
    return N, keep


def room(N, keep):
    """For each place to stand: how far the nearest edge of that floor is, m. An edge is where the next place along is missing, or is a step up or down."""
    by = {}; far = {}
    for i, (x, y, z) in enumerate(N): by.setdefault((math.floor(x), math.floor(y)), []).append(i)
    def on(c, z): return any(abs(N[j][2] - z) < .22 for j in by.get(c, ()))
    R = 7; ring = sorted((math.hypot(a, b), a, b) for a in range(-R, R + 1) for b in range(-R, R + 1) if a or b)
    for i, (x, y, z) in enumerate(N):
        c = (math.floor(x), math.floor(y)); far[i] = next((d - .5 for d, a, b in ring if not on((c[0] + a, c[1] + b), z)), R)
    for x, y, z, r in keep:
        for a in range(-8, 9):
            for b in range(-8, 9):
                for i in by.get((math.floor(x) + a, math.floor(y) + b), ()):
                    if abs(N[i][2] - z) < 2.5: far[i] = min(far[i], math.dist(N[i][:2], (x, y)) - r + GAP)
    return far


def choose():
    N, keep = floors(); far = room(N, keep); r = random.Random(17); groups = collections.defaultdict(list); out = []
    for i, (x, y, z) in enumerate(N): groups[districts.of(x, -y, z)].append(i)
    for d in sorted(groups):
        names = WHO.get(d, LINE if d.startswith("Line") else ()); left, used = dict((i, far[i]) for i in groups[d] if far[i] > GAP + 1), collections.Counter(); turn = 0
        for _ in range(MOST if d in WHO else FEW):
            if not names or not left: break
            i = max(left, key=lambda j: left[j] + r.random() * 1.2); got = None
            for k in range(len(names)):  # the next kind that fits here
                n = names[(turn + k) % len(names)]
                if used[n] < KIND[n][2] and left[i] >= KIND[n][0] + GAP: got = n; turn += k + 1; break
            if not got:
                if left[i] < 1.0 + GAP: break
                del left[i]; continue
            x, y, z = N[i]; used[got] += 1; out.append((got, x, y, z, r.uniform(0, 360), d)); left = {j: min(f, math.dist(N[j], N[i]) - KIND[got][0]) for j, f in left.items() if math.dist(N[j], N[i]) > APART}
    return out


HANGS = {"Trace_Chain_A": 1.55, "Trace_Chain_B": 2.8, "Trace_Chain_C": 3.35, "Trace_Cable_A": 1.6, "Trace_Cable_B": 2.2}   # how far down each reaches, m
HUNG, ALONE, CLEAR = 14, 5.0, 2.15        # the most in one district, the least between two, and how high over the floor they must end


def hang(d):
    """Chains and cables under the ceilings of one district, high enough to walk below."""
    import kit; from mathutils import Vector as V
    N, _ = floors(); r = random.Random("hang " + d); spots = [q for q in N if districts.of(q[0], -q[1], q[2]) == d]; r.shuffle(spots); T, own, mat, _ = kit.solid_near("lantern_row", spots, 2.); out = []; UP = V((0, 0, 1))
    for x, y, z in spots[:6000]:
        if len(out) >= (HUNG if d in WHO else 4): break
        if any(math.dist((x, y), q[1:3]) < ALONE for q in out): continue
        x, y = x + r.uniform(-.4, .4), y + r.uniform(-.4, .4); o = V((x, y, z + 1.0)); h, n, f, l = T.ray_cast(o, UP, 12)
        if h is None or abs(n.z) < .7 or own[f].startswith(("Cave_", "Growth", "St_Carriage", "Fx_", "Set_", "Trace_", "Ichor", "Tent", "Train", "Wagon")) or "Growth" in own[f] or "_Cave" in own[f]: continue
        fits = [q for q, L in HANGS.items() if l + 1. - L > CLEAR]
        if not fits: continue
        q = r.choice(fits); L = HANGS[q]
        if any(T.ray_cast(h - UP * t, V((math.cos(a), math.sin(a), 0)), .35)[0] for t in (.15, L * .5, L) for a in (0, 1.57, 3.14, 4.71)): continue
        out.append((q, x, y, h.z - .01, r.uniform(0, 360), d))
    return out


if __name__ == "__main__":
    if len(sys.argv) > 1:  # python3 Art/sets.py hang Docks: only what hangs there, printed
        for q in hang(sys.argv[2]): print("HANG\t%s\t%.2f\t%.2f\t%.3f\t%.0f\t%s" % q)
        sys.exit()
    S = choose()
    with open(HERE + "/sets.tsv", "w") as f:
        f.write("# What stands in the open floors, and what hangs over them: piece, x, y, z (metres, the layouts' directions), which way it is turned, district. Written by sets.py; lines can be moved or deleted by hand.\n")
        for n, x, y, z, a, d in S: f.write(f"{n}\t{x:.2f}\t{y:.2f}\t{z:.2f}\t{a:.0f}\t{d}\n")
    print(len(S), collections.Counter(q[5] for q in S), collections.Counter(q[0] for q in S))
