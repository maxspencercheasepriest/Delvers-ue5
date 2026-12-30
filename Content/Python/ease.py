"""While Upscaling is on Auto: if the game runs slowly it draws fewer dots, a step at a time, and lets the upscaler fill in the rest. If a step makes no
difference, it is the processor that is busy and not the graphics card, so the step is taken back. It never creeps up again by itself, because going up and down is
worse to look at than either: a change in the Graphics settings starts it afresh. Plain numbers, no Unreal."""
import tuning

STEPS = [.77, .67, .59, .5]                                            # of each line
SLOW, GAIN, FEWEST = 50., 1.06, 700                                    # frames a second; how much a step must help; and it never draws fewer lines than this
LOOK, SETTLE, ARRIVE, STALL = 4., 2., 10., .25                         # seconds: how long it counts; waits after a step, and after a map opens; and a frame longer than this was loading


class Ease:
    def __init__(self):
        self.map, self.seen, self.said = None, None, False
        self.afresh(ARRIVE)

    def afresh(self, wait):
        self.wait, self.time, self.frames, self.before, self.done = wait, 0., 0, None, False

    def pause(self, wait):
        self.wait, self.time, self.frames = wait, 0., 0

    def tick(self, dt, name, s, high, busy):
        """s: a tuning.Settings, which it changes. busy: the game is paused. Returns "slow", once, if nothing it can do is enough."""
        if s.changed != self.seen:                                     # you changed something
            self.seen = s.changed
            self.afresh(SETTLE)
        if name != self.map:
            self.map = name
            self.pause(ARRIVE)
        if busy or not s.easy or not high:
            self.pause(SETTLE)
            return None
        if self.done or dt > STALL:
            return None
        if self.wait > 0.:
            self.wait -= dt
            return None
        self.time += dt
        self.frames += 1
        if self.time < LOOK:
            return None
        rate = self.frames / self.time
        self.pause(0.)
        limit = tuning.LIMITS[s.picks["limit"]]
        if self.before:
            was, old = self.before
            self.before = None
            if rate < was * GAIN:                                      # it didn't help
                self.done = True
                self.to(s, old)
                return None
        if rate >= min(SLOW, .85 * limit if limit else SLOW):
            return None
        lines = tuning.LINES[s.picks["size"]]
        drawn = min(lines, high) if lines else high
        now = min(s.eased, tuning.ENOUGH / float(drawn) if drawn > tuning.PLENTY else 1.)
        less = [q for q in STEPS if q < now - .02 and q * drawn >= FEWEST]
        if less:
            self.before = rate, s.eased
            self.to(s, less[0])
            return None
        self.done = True
        if not self.said:
            self.said = True
            return "slow"
        return None

    def to(self, s, much):
        s.eased = much
        s.changed += 1
        self.seen = s.changed
        self.pause(SETTLE)
