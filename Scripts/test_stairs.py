"""Does a Hollowed take a stair smoothly, with its feet on the steps?  python3 Scripts/test_stairs.py   No Unreal: the stair is made of numbers."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Content", "Python"))
import stairs as ST
bad = 0
def ok(what, right, more=""):
    global bad; bad += not right; print("ok  " if right else "BAD ", what, more)
def stair(rise, deep, n=20, start=4.):
    def height(x): return rise * max(0, min(n, math.floor((x - start) / deep) + 1))
    def floor(x, y, z):
        g = height(x); return g if z - .9 <= g <= z + .8 else None
    return height, floor
def go(rise, deep, speed, big=False, back=False, down=False, fps=60, face=1.):
    """Along the flat, over the stair, along the flat. Returns what happened, frame by frame."""
    n = 20; height, floor = stair(rise, deep, n); end = 4. + n * deep + 4.
    feet = ST.Feet(big); xs = [i + .5 for i in range(int(end) + 1)]; x, pace, out = .5, 0., []
    if down: xs = xs[::-1]; x = xs[0]
    path = [(q, 0., height(q)) for q in xs]; z = height(x)
    for _ in range(4000):
        while path and abs(path[0][0] - x) < .12: path.pop(0)
        if not path: break
        pace += (min(speed, feet.limit()) - pace) * min(1., 9. / fps); s = 1 if path[0][0] > x else -1
        x += s * min(pace / fps, abs(path[0][0] - x)); z = feet.feel(floor, (x, 0., z), path); feet.tread(1. / fps, pace, face); out.append((x, z, pace, feet.climb, feet.phase, feet.fast, feet.steps))
    return out, height
def lands(out, height, rise, deep, big, down, face):
    """How far from the middle of a step each foot is as it comes down, and how far above or below one (cm)."""
    worst = high = 0.
    d = (-1 if down else 1) * face
    for a, b in zip(out, out[1:]):
        if a[3] is None or b[3] is None or a[3] != b[3] or not (4.9 < b[0] < 4 + 20 * deep - .9): continue
        for foot in (0., .5):
            p, q = (a[4] + foot) % 1., (b[4] + foot) % 1.
            if (p > .9 and q < .1) if face > 0 else (p < .1 and q > .9):
                name = ST.NAMES[b[3]]; n = ST.STEPS[big][b[5]]; c = (ST.DOWN if "Down" in name else ST.UP) * n
                k = ((1. - p) / (1. - p + q)) if face > 0 else p / (p + 1. - q); x = a[0] + (b[0] - a[0]) * k; z = a[1] + (b[1] - a[1]) * k; at = x + d * c * deep; step = (at - 4.) / deep - .5; worst = max(worst, abs(step - round(step)) * deep)
                high = max(high, abs(z + c * rise * (-1 if "Down" in name else 1) - height(4. + (round(step) + .5) * deep)))
    return worst * 100, high * 100
for rise, deep in ((.2, .193), (.2, .26), (.2, .32), (.2, .36), (.1786, .357), (.183, .34)):
    for big, speeds in ((False, (.7, 1.2, 2.2, 5.4)), (True, (1.7, 5.))):
        for down in (False, True):
            for speed in speeds:
                for fps in (60, 25):
                    out, height = go(rise, deep, speed, big, down=down, fps=fps); on = [o for o in out if o[3] is not None]
                    jump = max(abs(b[1] - a[1]) / max(abs(b[0] - a[0]), 1e-6) for a, b in zip(out, out[1:]))  # how steeply it ever goes up
                    far, high = lands(out, height, rise, deep, big, down, 1.); names = {ST.NAMES[o[3]] for o in on}; right = str(min(range(3), key=lambda k: abs(ST.RUNS[k] - deep)))
                    good = jump < rise / deep * 1.15 and names and all(k.startswith("Down" if down else "Up") and k.endswith(right) for k in names) and far < 3.5 and high < 2.
                    if not good or (fps == 60 and speed == speeds[-1]): ok("%s%s, steps %.0f by %.0f cm, %.1f m/s, %d a second" % ("the big one " if big else "", "down" if down else "up", rise * 100, deep * 100, speed, fps), good, "steepest %.2f of %.2f, feet off by %.1f cm along %.1f up, %s, at most %.1f m/s" % (jump, rise / deep, far, high, sorted(names), max(o[2] for o in on) if on else 0))
out, height = go(.2, .26, 1.6, face=-1.); ok("backing up a stair is coming down it played backwards", {ST.NAMES[o[3]][:4] for o in out if o[3] is not None} == {"Down"}); far, high = lands(out, height, .2, .26, False, False, -1.); ok("and its feet still find the steps", far < 3.5 and high < 2., "%.1f %.1f" % (far, high))
f = ST.Feet(); z = 0.; n = 0
for i in range(300): z = f.feel(lambda x, y, z: .15 if x > 2. else 0., (i * .02, 0., z), [(9., 0., .15)]); f.tread(1 / 60, 1.2); n += f.climb is not None
ok("one kerb is not a stair", n == 0 and abs(z - .15) < .001)
out, height = go(.2, .26, 1.2); x = 4 + 26 * .1; f = ST.Feet(); z = height(x); h, floor = stair(.2, .26)
for i in range(120): x += .01; z = f.feel(floor, (x, 0., z), [(30., 0., 4.)]); f.tread(1 / 60, .6)
was = z; steps = []
for i in range(60): f.tread(1 / 60, 0.); steps.append(f.height())
ok("stopping on a stair, it settles on to one step", abs(steps[-1] - height(x)) < 1e-6 and max(abs(b - a) for a, b in zip([was] + steps, steps)) < .02, "%.3f to %.3f" % (was, steps[-1]))
ok("nothing to feel, nothing done", ST.Feet().feel(lambda *_: None, (0., 0., 0.), [(1., 0., 0.)]) is None)
print("%d wrong" % bad); sys.exit(bad > 0)
