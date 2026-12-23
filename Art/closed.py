"""Closes up the houses. The streets are laid out as fronts; this works out which 4 m columns of front stand side by side and gives
each a back wall, a side wall wherever a row ends, and the rest of its roof, so there is no angle that shows a front to be hollow.
A house gets its full depth where there is space for it and is kept thin where something else stands close behind."""
import math
FRONT = ("Wall_", "Shopfront", "Shopdoor", "Door_", "Ground_Arch", "Blackout")
NOT = ("Wall_Broken", "Wall_Stone")
ROOFS = ("Roof_Mansard", "Roof_Dormer")
THIN = 1.46  # how far back a thin house goes, as in kit.py
INNER = ("Int_", "Counter", "Shelf", "Bar", "Works_", "Hall_", "Depot", "Railing", "Bridge", "Platform", "Tunnel", "Pend", "Warehouse", "Viaduct")


def houses(P):
    """The extra pieces for a layout, as the same (piece, x, y, z, yaw, scale)."""
    rooms = {(round(x, 1), round(y, 1), round(z)) for n, x, y, z, a, s in P if n == "Int_Back"}
    backs = [(x, y, round(z), round(a) % 360) for n, x, y, z, a, s in P if n == "Int_Back"]
    cols = {}
    for n, x, y, z, a, s in P:
        if n.startswith(FRONT) and not n.startswith(NOT) and s == 1 and a % 90 == 0:
            cols.setdefault((round(x, 2), round(y, 2), round(a) % 360), set()).add(round(z))
    roofs = {(round(x, 2), round(y, 2), round(a) % 360): i for i, (n, x, y, z, a, s) in enumerate(P) if n in ROOFS and s == 1}
    out = []
    def way(a):
        r = math.radians(a)
        return (round(math.cos(r)), round(math.sin(r))), (round(-math.sin(r)), round(math.cos(r)))  # along the front, and into the house
    def inside(q, p):
        """Is point p within the space a deep house at q would fill?"""
        (cx, cy), (dx, dy) = way(q[2])
        u, v = (p[0] - q[0]) * cx + (p[1] - q[1]) * cy, (p[0] - q[0]) * dx + (p[1] - q[1]) * dy
        return abs(u) < 2.4 and .8 < v < 7.4
    solid = []
    for n, x, y, z, a, s in P:
        if n.startswith(INNER) or n.startswith(FRONT) and n != "Blackout":
            (cx, cy), (dx, dy) = way(round(a / 90) * 90)
            half, depth = (4, 3) if n.startswith("Viaduct") else (2, 6) if n.startswith("Int_") else (1.8, .3)
            solid += [(x + cx * i * half / 2 + dx * j * depth / 2, y + cy * i * half / 2 + dy * j * depth / 2, z, n) for i in range(-2, 3) for j in range(3)]
    def room_behind(x, y, z, a):
        """Does somebody else's furnished room already fill the space behind this wall?"""
        (cx, cy), (dx, dy) = way(a)
        spots = [(x + dx * THIN + cx * e, y + dy * THIN + cy * e) for e in (-1.6, 0, 1.6)]
        for rx, ry, rz, ra in backs:
            (ux, uy), (vx, vy) = way(ra)
            if rz == z and any(abs((p - rx) * ux + (q - ry) * uy) < 2 and .3 < (p - rx) * vx + (q - ry) * vy < 6 for p, q in spots):
                return True
        return False
    # what a roof covers is one house; the depth is settled column by column
    deep = {}
    for q, floors in cols.items():
        own = any((round(q[0], 1), round(q[1], 1), z) in rooms for z in floors)
        top = max(floors) + 4
        deep[q] = own or not any(inside(q, p) and -1 < p[2] < top for p in solid if not p[3].startswith("Int_") or not own)
    for q, floors in cols.items():
        if q not in roofs:
            continue  # a bare wall, not a house
        x, y, a = q
        (cx, cy), _ = way(a)
        kind = "" if deep[q] else "Thin"
        next_to = {e: next((r for r in cols if r[2] == a and r in roofs and abs(r[0] - x - e * 4 * cx) < .3 and abs(r[1] - y - e * 4 * cy) < .3), None) for e in (-1, 1)}
        for z in sorted(floors):
            if kind and room_behind(x, y, z, a):
                for i, p in enumerate(P):  # and the dark behind its windows must not hang in that room
                    if p[0] == "Blackout" and abs(p[1] - x) + abs(p[2] - y) + abs(p[3] - z) < .1 and round(p[4]) % 360 == a: P[i] = ("Blackout_Flat", *p[1:])
                continue
            if (round(x, 1), round(y, 1), z) not in rooms:
                out.append(("House_Back" + kind, x, y, z, a, 1))
            for e, r in next_to.items():
                if r is None or z not in cols[r] or deep[r] != deep[q] and deep[q]:
                    out.append(("House_Side" + kind, x + 2 * e * cx, y + 2 * e * cy, z, a, 1))
        i = roofs[q]
        n, rx, ry, z, ra, s = P[i]
        if deep[q]:
            out.append(("House_RoofBack", x, y, z, a, 1))
        else:
            P[i] = ("Roof_Lean", rx, ry, z, ra, s)
        if z - max(floors) - 4 > .1:
            out.append(("House_Band" + kind, x, y, max(floors) + 4, a, 1))
        for e, r in next_to.items():
            if r is None or abs(P[roofs[r]][3] - z) > .1 or deep[r] != deep[q] and deep[q]:
                out.append(("House_Gable" + kind, x + 2 * e * cx, y + 2 * e * cy, z, a, 1))
    return out


UNBOARDED = {"Wall_ArchBoarded": "Wall_ArchDark", "Wall_SashBoarded": "Wall_SashDark", "Shopfront_Boarded": "Shopfront", "Shopfront_Dark": "Shopfront"}


def windows(P, pieces):
    """Wherever there is a room you can go into behind a front, its windows are clear glass, with no boards and no dark behind them."""
    cell = lambda x, y, z, a: (round(x, 1), round(y, 1), round(z), round(a) % 360)
    rooms = {cell(x, y, z, a) for n, x, y, z, a, s in P if n == "Int_Back"}
    out = []
    for n, x, y, z, a, s in P:
        if n.startswith(FRONT) and cell(x, y, z, a) in rooms:
            if n.startswith("Blackout"):
                continue
            plain = n.replace("_Clear", "")
            plain = UNBOARDED.get(plain, plain) + "_Clear"
            n = plain if plain in pieces else n
        out.append((n, x, y, z, a, s))
    P[:] = out
