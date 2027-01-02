"""Keeps a Delve (versus.Delve) in a file, so that it is still there when the server has been stopped and started again. No Unreal.
Time goes on meanwhile: what was due to come back while the server was off has come back by the time somebody goes down."""
import json
import os
import time

import bounty
import things
import versus

KIND = 1                                                               # which way of writing it this is


def dump(match, version, wall=None):
    """All of it as plain things. How long ago each was changed is written, not when, because the clock begins again with every start."""
    d, now = match.delve, match.now
    ago = lambda when: None if when is None else round(now - when, 1)
    return {"kind": KIND, "version": version, "saved": time.time() if wall is None else wall, "seed": d.seed, "first": d.first, "boss": d.boss, "starts": match.starts,
            "dead": [[i, at, ago(d.fell.get(i, now))] for i, at in d.dead.items()], "spots": [[k, *v, ago(d.when.get(k))] for k, v in d.spots.items()],
            "things": [[k, v, ago(when)] for k, (v, when, _) in d.things.items() if k[:3] != "way"]}   # (a lift that was on its way isn't any more)


def load(match, q, version, wall=None):
    """Puts one back. Raises ValueError or the like if it isn't one, or is of another version, whose crates may stand somewhere else."""
    if q["kind"] != KIND or q["version"] != version:
        raise ValueError("it is from version %s" % q["version"])
    off = max(0., (time.time() if wall is None else wall) - things.number(q["saved"]))
    when = lambda ago: None if ago is None else match.now - things.number(ago) - off
    if q["first"] not in bounty.KINDS or q["boss"] not in bounty.KINDS:
        raise ValueError("no such boss")
    d = versus.Delve(1, versus.whole(q["seed"]), q["boss"], q["first"])
    for i, at, ago in q["dead"]:
        d.dead[versus.whole(i)], d.fell[i] = things.place(at), when(ago)
    for k, kind, at, inside, locked, ago in q["spots"]:
        k, spot = versus.a_spot({"k": k, "kind": kind, "at": at, "in": inside, "locked": locked})
        d.spots[k], d.when[k] = spot, when(ago)
    for k, v, ago in q["things"]:
        d.things[k] = things.checked(k, v), when(ago), 0
    match.delve = d
    if len(q["starts"]) == versus.TEAMS and all(isinstance(s, str) for s in q["starts"]):
        match.starts = q["starts"]


def write(path, q):
    """The old one stays until the new one is whole, in case the power goes."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".new", "w") as f:
        json.dump(q, f)
        f.flush()
        os.fsync(f.fileno())
    os.replace(path + ".new", path)


def read(path):
    """What is in the file, or None if there isn't one."""
    if not os.path.exists(path):
        return None
    with open(path) as f:
        return json.load(f)


def put_by(path):
    """Keeps one that can't be used under another name, and never deletes it. Gives back the name."""
    to = "%s.%s.old" % (path, time.strftime("%Y%m%d-%H%M%S"))
    os.replace(path, to)
    return to
