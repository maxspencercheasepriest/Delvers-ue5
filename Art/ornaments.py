"""Dresses the plain fronts of the city (ornament_kit.py has the pieces). Nothing is placed by hand: the fronts that stand side by side are cut up into houses of two to four bays, and each house gets a
style of its own: what is over its windows, what runs under its cornice, what stands on it, and what marks the line between it and next door. The same place always gets the same style.
What would run into something else, or can't be seen, is left out: Art/ornaments_fit.py finds those and keeps the list in ornaments_off.txt. Run it after moving anything near a front."""
import math, os, random
HERE = os.path.dirname(os.path.abspath(__file__)); OFF = {"lantern_row": HERE + "/ornaments_off_lantern_row.txt", "surface": HERE + "/ornaments_off_surface.txt"}; CORNERS = {m: f"{HERE}/ornaments_corners_{m}.txt" for m in OFF}
SASH, ARCH, SHOP, DOOR = ("Wall_Sash",), ("Wall_Arch",), ("Shopfront", "Shopdoor"), ("Door_",)
ROOFS = ("Roof_Mansard", "Roof_Dormer", "Roof_Lean")
WALLS = SASH + ARCH + SHOP + DOOR + ("Wall_Plain", "Wall_Overgrown", "Wall_Doorway", "Ground_Arch", "Wy_SmokeDoor")
#          over the windows of the first floor and the ones above, under the cornice, on the cornice, along the ridge, between houses, over the middle bay
STYLES = [dict(sash=("Or_Sash_Pediment", "Or_Sash_Segment"), arch="Or_Arch_Hood", under="Cornice_Frieze", top="Roof_Parapet_Balusters", crest=False, line="Or_Quoins", gable="Roof_Gable_Pediment"),
          dict(sash=("Or_Sash_Banded", "Or_Sash_Banded"), arch="Or_Arch_Banded", under="Cornice_Corbels", top=None, crest=True, line="Downpipe", gable="Roof_Gable_Flemish"),
          dict(sash=("Or_Sash_Balconette", "Or_Sash_Segment"), arch="Or_Arch_Hood", under="Cornice_Frieze", top="Roof_Parapet_Pierced", crest=True, line="Or_Pilaster", gable=None),
          dict(sash=("Or_Sash_Segment", "Or_Sash_Banded"), arch="Or_Arch_Banded", under="Cornice_Corbels", top="Roof_Parapet_Balusters", crest=False, line="Downpipe", gable="Roof_Gable_Flemish"),
          dict(sash=("Or_Sash_Pediment", "Or_Sash_Pediment"), arch="Or_Arch_Hood", under="Cornice_Dentils", top=None, crest=True, line="Or_Quoins", gable="Roof_Gable_Pediment")]


def key(n, x, y, z, yaw): return "%s %.1f %.1f %.1f" % (n, x + 0., y + 0., z + 0.)
def left_out(layout):
    try: return {l.rstrip("\n") for l in open(OFF[layout])}
    except OSError: return set()


def rows(P):
    """The fronts, sorted into runs that stand side by side: [[(x, y, yaw, {height: piece}), ...], ...], each from left to right as you face it."""
    cols = {}
    for n, x, y, z, a, s in P:
        if n.startswith(WALLS) and s == 1: cols.setdefault((round(x, 1), round(y, 1), round(a, 1) % 360), {}).setdefault(round(z, 1), n)
    left, out = dict(cols), []
    def beside(q, e): c, s = math.cos(math.radians(q[2])), math.sin(math.radians(q[2])); return next((r for r in ((round(q[0] + e * 4 * c + i * .1, 1), round(q[1] + e * 4 * s + j * .1, 1), q[2]) for i in (0, -1, 1) for j in (0, -1, 1)) if r in left), None)
    for q in sorted(cols):
        if q not in left: continue
        while beside(q, -1): q = beside(q, -1)
        run = []
        while q: nxt = beside(q, 1); run.append((*q, cols[q])); del left[q]; q = nxt if nxt in left else None
        out.append(run)
    return out


def trim(P, layout):
    """Everything the fronts of a layout could wear, before anything is left out."""
    out = []; near = lambda x, y, z, names, d, dz=1.: any(math.hypot(q[1] - x, q[2] - y) < d and abs(q[3] - z) < dz for q in names)
    roofs = {(round(x, 1), round(y, 1)): (n, z) for n, x, y, z, a, s in P if n in ROOFS and s == 1}; tops = {}
    for n, x, y, z, a, s in P:
        if n == "Cornice" and s == 1: tops.setdefault((round(x, 1), round(y, 1)), []).append(z)
    stacks = [q for q in P if q[0] == "Chimney"]; lines = [q for q in P if q[0] in ("Pilaster", "Downpipe", "Downpipe_Shoe")]; decks = [q for q in P if q[0] in ("Platform", "Viaduct", "Gantry")]; rooms = [q for q in P if q[0] == "Int_Back"]; ways = [q for q in P if q[0] in ("Wall_Doorway", "Balcony")]; last = None
    look = lambda d, q: next((v for k, v in d.items() if abs(k[0] - q[0]) < .15 and abs(k[1] - q[1]) < .15), None)
    for run in rows(P):
        r = random.Random("%s %.0f %.0f" % (layout, run[0][0], run[0][1])); i = 0
        while i < len(run):
            left = len(run) - i; m = left if left <= 3 else 2 if left == 4 else r.choice((2, 3, 3, 4)) if left > 5 else 3; house = run[i:i + m]; first, i = i, i + m
            st = r.choice([s for s in STYLES if s is not last]); last = st; a = house[0][2]; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); inner = {f: any(near(x, y, f, decks, 3.2, 1.5) for x, y, _, _ in house) for f in (0., 4., 8., 12.)}
            def put(n, q, z, dx=0., dy=0., yaw=0.): out.append((n, q[0] + dx * c - dy * s, q[1] + dx * s + dy * c, z, a + yaw, 1))
            high = {(q[0], q[1]): max(q[3]) for q in house}; arched = any(q[3][high[q[0], q[1]]].startswith(ARCH + ("Wall_Doorway",)) for q in house); under = "Cornice_Dentils" if arched and st["under"] == "Cornice_Frieze" else st["under"]
            # which bays get an iron stair, a balcony or a bay window: at most one of the first, and bay windows only where nobody can stand behind the wall
            shut = [not any(near(q[0], q[1], f, rooms, .5) for f in q[3]) for q in house]; escape = next((j for j, q in enumerate(house) if shut[j] and len(q[3]) >= 3 and min(q[3]) < .5 and q[3][min(q[3])].startswith(("Wall_", "Door_")) and all(w.startswith(SASH + ARCH) for f, w in q[3].items() if f > min(q[3]))), None)
            if escape is not None and r.random() > (.55 if layout == "lantern_row" else .30): escape = None
            bow = next((j for j, q in enumerate(house) if j != escape and shut[j] and sum(w.startswith(ARCH) for f, w in q[3].items() if 0 < f < high[q[0], q[1]])), None); mid = next((j for j in sorted(range(m), key=lambda j: abs(j - m // 2)) if (look(roofs, house[j]) or ("Roof_Dormer",))[0] != "Roof_Dormer"), None) if m > 2 else None
            iron = next((j for j in range(m) if j not in (escape, bow)), None) if r.random() < .5 else None
            for j, q in enumerate(house):
                roof, floors = look(roofs, q), sorted(q[3]); base = floors[0]; H = high[q[0], q[1]]
                for f in floors:
                    w = q[3][f]; low, top = f == base and f % 4 < 3.9 and f < .5, f == H and look(tops, q) is not None; tight = inner.get(f, False)
                    if w.startswith(SHOP): put("Or_ShopDoorCrest" if "door" in w else "Or_ShopCrest", q, f); continue
                    if w.startswith(DOOR): put("Or_Doorcase" if r.random() < .6 and not tight else "Or_DoorHood", q, f); continue
                    if w.startswith("Wall_Overgrown") or not w.startswith(SASH + ARCH + ("Wall_Plain",)): continue
                    if low: put("Or_Plinth", q, f)
                    if w.startswith("Wall_Plain"): put("Or_Blind", q, f) if (first + j) % 2 == 0 or len(house) < 3 else None; continue
                    if j == escape and not low:
                        put("Or_EscapeTop" if f == H else "Or_Escape", q, f); put("Or_EscapeFoot", q, f) if f == floors[1] else None; continue
                    if j == bow and not low and not top and w.startswith(ARCH):
                        put("Or_OrielLit" if w.startswith("Wall_ArchWindow") else "Or_Oriel", q, f); put("Or_OrielRoof", q, f + 4) if not (f + 4 in q[3] and f + 4 < H and q[3][f + 4].startswith(ARCH)) else None; continue
                    if w.startswith(ARCH): put("Or_Arch_Banded" if low or tight else st["arch"], q, f)
                    else: put("Or_Sash_Banded" if low or tight else "Or_Sash_Plain" if top and under != "Cornice_Dentils" else st["sash"][min(1, (floors.index(f) - 1) % 2)] if not top else "Or_Sash_Plain", q, f)
                    if j == iron and not low and not tight and f == floors[min(1, len(floors) - 1)] and not near(q[0], q[1], f, ways, 4.5, 2.): put("Or_Balcony", q, f)
                for z in look(tops, q) or (): put(under, q, z)
                if roof:
                    if j == mid and st["gable"]: put(st["gable"], q, roof[1])
                    elif st["top"]: put(st["top"], q, roof[1])
                    if st["crest"]: put("Roof_Crest", q, roof[1])
            # the line between this house and the one before it
            q = house[0]; e = house[-1]; H = high[q[0], q[1]]; base = min(q[3])
            for edge, at, on in ((-2., q, True), (2., e, i >= len(run))):
                if not on: continue
                kind = st["line"]; ex, ey = at[0] + edge * c, at[1] + edge * s; fs = sorted(at[3]); lo, hi = fs[0], fs[-1]
                if near(ex, ey, lo, lines, .8, 5.): continue
                if any(w.startswith("Wall_Overgrown") for w in at[3].values()): continue
                if lo < .5 and at[3][lo].startswith(SHOP): fs = fs[1:]   # a shop has posts of its own
                if not fs: continue
                if kind == "Downpipe":
                    for f in sorted(at[3]): put("Downpipe_Shoe" if f == lo and lo < .5 else "Downpipe_Hopper" if f == hi and hi > lo else "Downpipe", at, f, edge * .97, -.17 if f == lo else -.06)
                elif kind == "Or_Quoins": [put(kind, at, f, edge) for f in fs]
                else: [put(kind, at, f, edge) for f in fs]; put("Or_PilasterFoot", at, fs[0], edge); put("Or_PilasterHead", at, fs[-1], edge)
                roof = look(roofs, at)
                if roof and not near(ex, ey, roof[1], stacks, 5., 4.):
                    thin = roof[0] == "Roof_Lean"; put("Chimney_Small" if thin else r.choice(("Chimney_Stack", "Chimney_Tall")), at, roof[1] + (.9 if thin else 1.8), edge * (.97 if not thin else 1), .95 if thin else 2.7)
                    if st["crest"]: put("Roof_Finial", at, roof[1], edge * .98)
    # bare side walls: something on every second storey-high piece, turned to face outwards
    for n, x, y, z, a, s in P:
        if n == "House_Side" and s == 1:
            r = random.Random("%.0f %.0f" % (x, y)); kind = ("Or_Flank", "Or_FlankWindow")[r.random() < .5]; c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
            for e in (-1, 1): out.append((kind, x + e * .15 * c - 3.45 * d, y + e * .15 * d + 3.45 * c, z, a + 90 * e, 1))
    import ornament_halls; out += ornament_halls.lay(P)
    seen, once = set(), []
    for q in out:
        k = key(*q[:5]) + " %d" % (round(q[4]) % 360)
        if k not in seen: seen.add(k); once.append(q)
    return once


LAID = {}   # layout: what dress() put up, for ornaments_fit.py
def round_corners(Q, layout):
    """Where a house ends (ornaments_fit.py finds out where), stones go round the corner instead of running on into the air, and pilasters stand back on to the wall."""
    try: ends = dict(l.rstrip("\n").rsplit(" ", 1) for l in open(CORNERS[layout]))
    except OSError: ends = {}
    out, been = [], []
    for n, x, y, z, a, s in Q:
        e = ends.get(key(n, x, y, z, a) + " %d" % (round(a) % 360)) if n.startswith(("Or_Quoins", "Or_Pilaster")) else None
        if e:
            if any(b[0] == n and math.dist(b[1:], (x, y, z)) < .3 for b in been): continue   # two fronts that meet: one set of stones is enough
            been.append((n, x, y, z))
            if n == "Or_Quoins": n += e
            else: d = -.2 if e == "R" else .2; x += d * math.cos(math.radians(a)); y += d * math.sin(math.radians(a))
        out.append((n, x, y, z, a, s))
    return out
def dress(P, layout):
    off = left_out(layout); LAID[layout] = [q for q in round_corners(trim(P, layout), layout) if key(*q[:5]) not in off]; return LAID[layout]
