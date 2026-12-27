"""What is in the thing you opened (or on the ground at your feet) on the left, your pack in the middle, and the guns and tools you brought on the right, with a pointer
to click things across or drag them. Let go of something off the edge of the panel and it is on the ground. The rules are in haul.py and the cards in loop_layout.py;
this is the pointer, the lists and which line is lit. No Unreal. The world does not stop while it is open."""
import math

import guns as G
import haul
import hud_layout as HL
import loop_layout as LL

SPEED = 14. / 900.            # how far the pointer goes for a given push of the mouse, as in the menu
SCROLL = .14                  # s a line, with the pointer on the first or last line of a list too long to show
DRAG = .016                   # how far you pull a thing before it is a drag and not a click
FIXED = "fixed"               # the knife, the lantern, the journal and your guns: they stay with you
LEFT, MIDDLE, RIGHT, OUT = 0, 1, 2, "out"


class Screen:
    def __init__(self, box, trip, ground=None, up=False):
        """box: what you opened. ground: where things you drop go; the same as box if all you opened is your pack. up: you are above ground, so you can look but there is nothing to move."""
        self.box, self.trip, self.ground, self.up = box, trip, ground, up
        self.x, self.y = LL.HAUL_X[1 if ground is box else 0], LL.haul_y(0)
        self.first, self.wait = [0, 0], 0.                             # the line each list starts from
        self.want = None                                               # what you clicked and have no room for yet
        self.grab, self.held, self.guns = None, False, []              # grab: (where it came from, thing, x, y) while the button is down; guns: [(name, loaded, spare)], from loop.py
        self.taken = getattr(trip, "taken", [False] * 4)
        self.lists()
        self.says = self.usual

    only = property(lambda self: self.ground is self.box)              # just your pack, and the ground
    usual = property(lambda self: "Up" if self.up else "Ground" if self.only else "Click")
    dragging = property(lambda self: self.grab is not None and self.grab[0] != FIXED and math.dist(self.grab[2:], (self.x, self.y)) > DRAG)

    def lists(self):
        t = self.trip
        self.rows = [haul.theirs(self.box), [] if self.up else haul.mine(t)]
        self.tools = haul.worn(t.kept["bandages"], t.kept["belt"]) if self.up else haul.worn(t.bandages, t.belt)
        if self.want is not None and self.want not in self.box.inside:   # you have it, or somebody else does
            self.want = None
        for k in (0, 1):
            self.first[k] = max(0, min(self.first[k], len(self.rows[k]) - LL.HAUL))

    def seen(self, k, i):
        """What line i of list k shows, or None."""
        i += self.first[k]
        return self.rows[k][i] if i < len(self.rows[k]) else None

    def over(self):
        """(which list, which line) the pointer is on, or None."""
        k = next((k for k in (0, 1) if abs(self.x - LL.HAUL_X[k]) < LL.HAUL_WIDE), None)
        i = int(round((LL.haul_y(0) - self.y) / LL.HAUL_STEP))
        return (k, i) if k is not None and 0 <= i < LL.HAUL and self.seen(k, i) else None

    def tool(self):
        """Which of your tools the pointer is on, or None."""
        return next((i for i in range(len(LL.TOOLS)) if max(abs(a - b) for a, b in zip(LL.tool_at(i), (self.x, self.y))) < LL.TOOL_SIZE / 2.), None)

    def zone(self):
        """Which part of the panel the pointer is in: LEFT, MIDDLE, RIGHT, or OUT past its edge."""
        side, low, high = LL.HAUL_EDGE
        if abs(self.x) > side or not low < self.y < high:
            return OUT
        half = LL.HAUL_X[2] / 2.
        return LEFT if self.x < -half else RIGHT if self.x > half else MIDDLE

    def pick(self):
        """What is under the pointer to take hold of: (where it is, thing), or None. Where is None for the box."""
        on = self.over()
        if on:
            i, _, where = self.seen(*on)
            return where, i
        k = self.tool()
        if k is not None and self.tools[k][2]:
            i = self.tools[k][0]
            return (FIXED, None) if i is None else (haul.POCKET, i)
        return (FIXED, None) if any(self.gun(k) for k in range(2)) else None

    def gun(self, k):
        return k < len(self.guns) and abs(self.x - LL.HAUL_X[2]) < LL.HAUL_WIDE and abs(self.y - LL.gun_y(k)) < .036

    def take(self, i):
        did = haul.take(self.box, self.trip, i)
        self.want = i if did == haul.FULL else None
        self.says = {haul.TOOK: self.usual, haul.FULL: "Room" if self.only else "Swap", haul.GONE: "Gone"}[did]
        return {haul.TOOK: "took", haul.FULL: "full"}.get(did)

    def put(self, i, where):
        if haul.put(self.box, self.trip, i, where) != haul.TOOK:
            return None
        self.says = self.usual
        if self.want is not None and self.want != i:                   # room for what you were after?
            if haul.take(self.box, self.trip, self.want) != haul.TOOK:
                self.says = "Swap"
                return "put"
            self.want = None
            return "took"
        self.want = None
        return "dropped" if self.only else "put"

    def let_go(self, where, i, dragged):
        """You have let go of the button. Where the pointer is now says where it goes; without a drag, it goes across."""
        to = self.zone() if dragged else MIDDLE if where is None else LEFT
        if where is None:
            if to == OUT:
                return "dropped" if haul.drop(self.box, self.trip, i, None, self.ground) == haul.TOOK else None
            return None if to == LEFT else self.take(i)
        if to == LEFT:
            return self.put(i, where)
        if to == OUT:
            return "dropped" if haul.drop(self.box, self.trip, i, where, self.ground) == haul.TOOK else None
        if to != (MIDDLE if where == haul.PACK else RIGHT):
            did = haul.shift(self.trip, i, where)
            self.says = "Room" if did == haul.FULL else self.usual
            return {haul.TOOK: "put", haul.FULL: "full"}.get(did)
        return None

    def tick(self, dt, mouse, held=False, number=None, everything=False):
        """held: is the button down? number: 0 for the first numbered line, of what you opened or, if that is only your pack, of your pack. Returns "took", "put", "dropped", "full" or None."""
        self.x = max(-.76, min(.76, self.x + mouse[0] * SPEED))
        self.y = max(-.47, min(.47, self.y + mouse[1] * SPEED))
        self.lists()
        out, press, free = None, held and not self.held, self.held and not held
        self.held = held
        self.wait = max(0., self.wait - dt)
        on = self.over()
        if on and not self.wait and on[1] in (0, LL.HAUL - 1) and (self.grab is None or self.dragging):
            self.first[on[0]] += 1 if on[1] else -1
            self.wait = SCROLL
            self.lists()                                               # no further than its ends
        if press and not self.up:
            q = self.pick()
            self.grab = q and (*q, self.x, self.y)
        elif free and self.grab:
            (where, i, *_), dragged = self.grab, self.dragging
            self.grab = None
            if where == FIXED:
                self.says = "Keep"
            else:
                self.says = self.usual
                out = self.let_go(where, i, dragged)
        elif self.up or self.grab:                                     # one thing at a time
            pass
        elif everything:
            got = haul.take_all(self.box, self.trip)
            self.says = "Full" if self.box.inside else self.usual
            out = "took" if got else "full" if self.box.inside else None
        elif number is not None:
            q = self.seen(1 if self.only else 0, number)
            if q:
                out = self.put(q[0], q[2]) if self.only else self.take(q[0])
        self.lists()
        return out

    def after(self):
        """How full the pack would be with the thing you point at, hold or are after, as well."""
        on = self.over()
        i = self.grab[1] if self.grab and self.grab[0] is None else self.seen(*on)[0] if on and on[0] == 0 else self.want
        used = self.trip.pack.used
        return used + (LL.loot.ROOM[i] if i is not None and haul.place(self.trip, i) != haul.POCKET else 0.)

    def card(self, n):
        """As loop.Loop.plain_card: (whether it shows, slice of its picture, size or None, shift)."""
        cell, size, shift, on = (0., 0., 1., 1.), None, (0., 0.), True
        what = n.rstrip("0123456789")
        i = int(n[len(what):] or 0)
        side = 1 if what.endswith("R") else 0
        if what[:-1] in ("HaulRow", "HaulCount", "HaulKey"):
            q = self.seen(side, i)
            on = bool(q) and (not what.startswith("HaulCount") or q[1] > 1) and (not what.startswith("HaulKey") or side == self.only and not self.up)
            if on:
                cell = LL.row(q[0], len(LL.ITEMS)) if "Row" in what else HL.digit(min(9, q[1]) if "Count" in what else i + 1)
        elif what == "HaulLit":
            q, k = self.over(), self.tool()
            on = not self.dragging and (q is not None or k is not None and self.tools[k][2] > 0)
            if q:
                shift = (LL.HAUL_X[q[0]], LL.haul_y(q[1]))
            elif on:
                size, shift = (LL.TOOL_SIZE, LL.TOOL_SIZE), LL.tool_at(k)
        elif what == "HaulWant":
            i = next((i for i in range(LL.HAUL) if self.want is not None and (self.seen(0, i) or (None,))[0] == self.want), None)
            on = i is not None
            if on:
                shift = (LL.HAUL_X[0], LL.haul_y(i))
        elif what.startswith("HaulHead"):
            cell = LL.row(LL.HEADS.index({"L": LL.GROUND if self.only else self.box.kind, "R": LL.PACK, "K": LL.KIT}[what[-1]]), len(LL.HEADS))
        elif what == "HaulSays":
            cell = LL.row(list(LL.HAUL_SAYS).index("Drop" if self.dragging and self.zone() == OUT else self.says), len(LL.HAUL_SAYS))
        elif what in ("HaulRoom", "HaulMore", "HaulOver"):
            room, used = (self.trip.kept["room"], 0.) if self.up else (self.trip.pack.room, self.trip.pack.used)
            then = used if self.up else self.after()
            k = used if what == "HaulRoom" else then
            on = what == "HaulRoom" or then > used and (then > room + .001) == (what == "HaulOver")
            k = max(.001, min(1., k / room))
            size, shift = (.400 * k, .010), (-.200 * (1. - k), 0.)
        elif what == "HaulWorth":
            on, cell = not self.up, LL.row(3, len(LL.SUBS))
        elif what == "HaulSum":
            k = None if self.up else LL.digits("", self.trip.pack.worth)[str(i)]
            on, cell = k is not None, HL.digit(k or 0)
        elif what == "HaulDoes":
            on, cell = i == 1 or not self.up and bool(self.box.inside), LL.row(i, 2)
        elif what in ("HaulGun", "HaulName", "HaulShot"):              # (loop.py puts the right gun in the picture)
            on = i < len(self.guns)
            if on and what == "HaulName":
                cell = LL.row(G.ORDER.index(self.guns[i][0]), len(G.ORDER))
        elif what.startswith("HaulIn"):
            on = i < len(self.guns)
            if on:
                k = min(99, self.guns[i][1 if what[-1] == "A" else 2])
                on, cell = "Ones" in what or k > 9, HL.digit(k if "Ones" in what else k // 10)
        elif what in ("HaulTool", "HaulMany"):
            thing, name, many = self.tools[i]
            on = many > 0 and (what == "HaulTool" or thing is not None and i > 0)
            cell = LL.icon(name) if what == "HaulTool" else HL.digit(min(9, many))
        elif what == "HaulAsk":
            item, many = LL.loot.REQUESTS[i][:2]
            on = bool(self.taken[i])
            cell = LL.row(2 * i + (not self.up and self.trip.pack.items.count(item) >= many), 2 * len(LL.WANTS))
        elif what == "HaulDrag":
            on = self.dragging
            if on:
                cell, shift = LL.icon(LL.loot.NAMES[self.grab[1]]), (self.x, self.y)
        elif what == "HaulPointer":
            shift = (self.x, self.y)
        return on, cell, size, shift
