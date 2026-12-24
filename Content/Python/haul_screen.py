"""What is in the thing you opened on the left, what you carry on the right, and a pointer to move things across. The rules are in haul.py and the
cards in loop_layout.py; this is the pointer, the lists and which line is lit. No Unreal. The world does not stop while it is open."""
import haul
import hud_layout as HL
import loop_layout as LL

SPEED = 14. / 900.            # how far the pointer goes for a given push of the mouse, as in the menu
SCROLL = .14                  # s a line, with the pointer on the first or last line of a list too long to show


class Screen:
    def __init__(self, box, trip):
        self.box, self.trip = box, trip
        self.x, self.y = LL.HAUL_X[0], LL.haul_y(0)
        self.first, self.wait = [0, 0], 0.                             # the line each list starts from
        self.want, self.says = None, "Click"                          # want: what you clicked and have no room for yet
        self.lists()

    def lists(self):
        self.rows = [haul.theirs(self.box), haul.mine(self.trip)]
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
        k = next((k for k in (0, 1) if abs(self.x - LL.HAUL_X[k]) < .207), None)
        i = int(round((LL.haul_y(0) - self.y) / LL.HAUL_STEP))
        return (k, i) if k is not None and 0 <= i < LL.HAUL and self.seen(k, i) else None

    def tick(self, dt, mouse, click=False, number=None, everything=False):
        """number: 0 for the first line of what you opened. Returns "took", "put", "full" or None."""
        self.x = max(-.44, min(.44, self.x + mouse[0] * SPEED))
        self.y = max(-.35, min(.39, self.y + mouse[1] * SPEED))
        self.lists()
        on, out = self.over(), None
        self.wait = max(0., self.wait - dt)
        if on and not self.wait and on[1] in (0, LL.HAUL - 1):
            self.first[on[0]] += 1 if on[1] else -1
            self.wait = SCROLL
            self.lists()                                               # no further than its ends
            on = self.over()
        if everything:
            got = haul.take_all(self.box, self.trip)
            self.says = "Full" if self.box.inside else "Click"
            out = "took" if got else "full" if self.box.inside else None
        elif click and on and on[0] == 1:
            i, _, where = self.seen(*on)
            if haul.put(self.box, self.trip, i, where) == haul.TOOK:
                out, self.says = "put", "Click"
                if self.want is not None and self.want != i:          # room for what you were after?
                    if haul.take(self.box, self.trip, self.want) == haul.TOOK:
                        out, self.want = "took", None
                    else:
                        self.says = "Swap"
                else:
                    self.want = None
        elif number is not None or click and on:
            q = self.seen(0, number if number is not None else on[1])
            if q:
                did = haul.take(self.box, self.trip, q[0])
                self.want = q[0] if did == haul.FULL else None
                self.says = {haul.TOOK: "Click", haul.FULL: "Swap", haul.GONE: "Gone"}[did]
                out = {haul.TOOK: "took", haul.FULL: "full"}.get(did)
        self.lists()
        return out

    def after(self):
        """How full the pack would be with the thing you point at, or are after, as well."""
        on = self.over()
        i = self.seen(*on)[0] if on and on[0] == 0 else self.want
        used = self.trip.pack.used
        return used + (LL.loot.ROOM[i] if i is not None and haul.place(self.trip, i) != haul.POCKET else 0.)

    def card(self, n):
        """As loop.Loop.plain_card: (whether it shows, slice of its picture, size or None, shift)."""
        cell, size, shift, on = (0., 0., 1., 1.), None, (0., 0.), True
        what = n.rstrip("0123456789")
        i = int(n[len(what):] or 0)
        side = 1 if what.endswith("R") else 0
        if what in ("HaulRowL", "HaulRowR", "HaulCountL", "HaulCountR", "HaulKey"):
            q = self.seen(side, i)
            on = bool(q) and (not what.startswith("HaulCount") or q[1] > 1)
            if on:
                cell = LL.row(q[0], len(LL.ITEMS)) if "Row" in what else HL.digit(min(9, q[1]) if "Count" in what else i + 1)
        elif what == "HaulLit":
            q = self.over()
            on = q is not None
            if on:
                shift = (LL.HAUL_X[q[0]], LL.haul_y(q[1]))
        elif what == "HaulWant":
            i = next((i for i in range(LL.HAUL) if self.want is not None and (self.seen(0, i) or (None,))[0] == self.want), None)
            on = i is not None
            if on:
                shift = (LL.HAUL_X[0], LL.haul_y(i))
        elif what == "HaulHeadL":
            cell = LL.row(LL.HEADS.index(self.box.kind), len(LL.HEADS))
        elif what == "HaulHeadR":
            cell = LL.row(LL.HEADS.index(LL.PACK), len(LL.HEADS))
        elif what == "HaulSays":
            cell = LL.row(list(LL.HAUL_SAYS).index(self.says), len(LL.HAUL_SAYS))
        elif what in ("HaulRoom", "HaulMore", "HaulOver"):
            room, used, then = self.trip.pack.room, self.trip.pack.used, self.after()
            k = used if what == "HaulRoom" else then
            on = what == "HaulRoom" or then > used and (then > room + .001) == (what == "HaulOver")
            k = max(.001, min(1., k / room))
            size, shift = (.400 * k, .010), (-.200 * (1. - k), 0.)
        elif what == "HaulDoes":
            cell = LL.row(i, 2)
        elif what == "HaulPointer":
            shift = (self.x, self.y)
        return on, cell, size, shift
