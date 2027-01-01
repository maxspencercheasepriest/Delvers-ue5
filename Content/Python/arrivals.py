"""Where a trip starts: where Deploy puts you, and where the Hollowed are. No Unreal. Metres, in the game's directions (y the other way round from the layouts in Art).
You start at one of the places in Content/Data/starts.tsv, never the same one twice running. The Hollowed start anywhere they can walk to: each trip some districts are
busier than usual and others quieter, some of them keep together, and none is ever close to you."""
import math
import os

STARTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Data", "starts.tsv")
CLEAR = 38.                   # m from you to the nearest of them as you arrive
APART = 9.                    # m between them, but for those that keep together
FEWEST, MOST = .25, 2.        # how a district's share changes from trip to trip
PACK = .3                     # how likely the next one is to be with the last


def places(path=STARTS):
    """[(name, (x, y, floor z), which way you face in degrees)]"""
    out = []
    with open(path) as f:
        for line in f:
            q = line.split("#")[0].rstrip().split("\t")
            if len(q) == 5:
                x, y, z, yaw = map(float, q[1:])
                out.append((q[0], (x, y, z), yaw))
    return out


def choose(r, last=None, all_=None):
    """One of them, not the one you had last time. last: its name."""
    all_ = places() if all_ is None else all_
    return r.choice([p for p in all_ if p[0] != last] or all_)


def spread(bodies, usual, parts, at, me, r, least=None):
    """me: where you are, or a list of places to keep clear of. {which body: where}. bodies: which there are to place. usual: {part of the map: how many are there on an ordinary trip}. parts: {part: [places]}, at: where each place is.
    least: {part: how many are there on every trip}.
    A generator, so that the level doesn't stop while it works."""
    clear = [me] if isinstance(me[0], (int, float)) else list(me)
    share = {k: n * r.uniform(FEWEST, MOST) for k, n in usual.items() if parts.get(k)}
    most = {k: 2 * usual[k] + 1 for k in share}
    out, count, last = {}, dict.fromkeys(share, 0), None
    bodies = list(bodies)
    r.shuffle(bodies)
    sure = [k for k, n in (least or {}).items() if parts.get(k) for _ in range(n)]
    for k in sure:
        most[k] = max(most[k], least[k])
        share[k] = max(.5, usual[k] - least[k])                        # (what those already there don't account for)
    for i in bodies:
        yield
        for go in range(60):
            together = last and not sure and go < 12 and r.random() < PACK
            open_ = [k for k in share if count[k] < most[k]]
            if not open_:
                break
            part = sure[0] if sure else last[0] if together and count[last[0]] < most[last[0]] else r.choices(open_, [share[k] for k in open_])[0]
            p = at[r.choice(parts[part])]
            if any(math.dist(p, q) < CLEAR for q in clear):
                continue
            if together:
                if not 1.5 < math.dist(p, out[last[1]]) < 12.:
                    near = [at[n] for n in parts[part] if 1.5 < math.dist(at[n], out[last[1]]) < 7. and all(math.dist(at[n], q) >= CLEAR for q in clear)]
                    if not near:
                        continue
                    p = r.choice(near)
            elif any(math.dist(p, q) < APART for q in out.values()):
                continue
            out[i], last = p, (part, i)
            count[part] += 1
            if sure:
                sure.pop(0)
            break
    return dict(sorted(out.items()))
