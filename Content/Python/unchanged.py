"""Works out what is the same as last time, so that opening a new version only redoes what is different. No Unreal in here: Scripts/keep_unchanged.py uses it too.
  Files.mark(path)   what is in a file, in a few letters. A model that was only exported again, and has nothing new but its date and its numbering, has the same mark
  key(functions)     everything some functions depend on, in a few letters: their own words, the functions they call and the numbers they look up, in any of our files"""
import dis
import hashlib
import inspect
import json
import os
import struct
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
PLAIN = {b"Y": 2, b"C": 1, b"B": 1, b"I": 4, b"F": 4, b"D": 8, b"L": 8}   # how long each kind of number is in an .fbx
DATED = ("/FBXHeaderExtension/CreationTimeStamp", "/CreationTime", "/FileId")


def raw(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def shape(d):
    """What is in an .fbx, whenever it was exported. Blender numbers everything afresh each time, so things are counted off in the order they come instead."""
    if d[:18] != b"Kaydara FBX Binary":
        raise ValueError("not a binary .fbx")
    head = "<QQQ" if struct.unpack_from("<I", d, 23)[0] >= 7500 else "<III"
    size, h, order = struct.calcsize(head) + 1, hashlib.md5(), {}
    def nodes(at, end, path):
        while at < end:
            stop, many, _ = struct.unpack_from(head, d, at)
            if not stop:
                return
            if not at < stop <= len(d):
                raise ValueError("a broken .fbx")
            q = at + size + d[at + size - 1]
            here = path + "/" + d[at + size:q].decode("latin1")
            if not here.startswith(DATED):
                h.update(b"(" + here.encode())
                numbered = here in ("/Connections/C", "/Documents/Document") or path == "/Objects"
                for _ in range(many):
                    s, kind = q, d[q:q + 1]
                    if kind in PLAIN:
                        q += 1 + PLAIN[kind]
                    elif kind in (b"S", b"R"):
                        q += 5 + struct.unpack_from("<I", d, q + 1)[0]
                    elif kind in (b"f", b"d", b"l", b"i", b"b", b"c"):
                        q += 13 + struct.unpack_from("<I", d, q + 9)[0]
                    else:
                        raise ValueError("a kind of number this doesn't know")
                    v = d[s:q]
                    if kind == b"L" and numbered and v != b"L" + bytes(8):   # 0 is the scene itself
                        v = b"#%d" % order.setdefault(v, len(order))
                    h.update(b"%d:" % len(v) + v)
                nodes(q, stop, here)
                h.update(b")")
            at = stop
    nodes(27, len(d), "")
    return h.hexdigest()


class Files:
    """Marks, remembered by each file's size and date, so that a gigabyte of models isn't read again every time."""
    def __init__(self, keep=None):
        self.keep, self.had, self.new = keep, {}, False
        try:
            with open(keep) as f:
                self.had = json.load(f)
        except Exception:
            pass

    def mark(self, path):
        s = os.stat(path)
        name, now = os.path.basename(os.path.dirname(path)) + "/" + os.path.basename(path), [s.st_size, s.st_mtime_ns]
        was = self.had.get(name)
        if was and was[:2] == now:
            return was[2]
        if path.lower().endswith(".fbx"):
            try:
                with open(path, "rb") as f:
                    m = "f" + shape(f.read())
            except Exception:
                m = raw(path)
        else:
            m = raw(path)
        self.had[name], self.new = now + [m], True
        return m

    def save(self):
        if self.new and self.keep:
            os.makedirs(os.path.dirname(self.keep), exist_ok=True)
            with open(self.keep, "w") as f:
                json.dump(self.had, f)
            self.new = False


def ours(v):
    """Whether a function or a kind of thing is written in one of our own files."""
    m = sys.modules.get(getattr(v, "__module__", None) or "")
    return bool(getattr(m, "__file__", None)) and os.path.dirname(os.path.abspath(m.__file__)) == HERE


def wants(code):
    """The outside names a function uses, each with whatever is taken from it straight after: [["CL", "SMOKE"], ["attempt"]]."""
    got, last = [], None
    for i in dis.get_instructions(code):
        if i.opname in ("LOAD_GLOBAL", "LOAD_NAME"):
            last = [i.argval]
            got.append(last)
        elif i.opname in ("LOAD_ATTR", "LOAD_METHOD") and last:
            last.append(i.argval)
        elif i.opname not in ("CACHE", "EXTENDED_ARG", "PRECALL"):
            last = None
    for c in code.co_consts:
        if isinstance(c, types.CodeType):
            got += wants(c)
    return got


def key(functions, skip=(), and_=()):
    """skip: names whose value doesn't count, because it changes while the work is done. and_: anything else that matters, plain."""
    return hashlib.md5("\n".join(parts(functions, skip) + [repr(and_)]).encode()).hexdigest()


def parts(functions, skip=()):
    said, seen = [], set()
    def value(v):
        if v is None or isinstance(v, (bool, int, float, str, bytes)):
            return repr(v)
        if isinstance(v, types.ModuleType):
            return "module " + v.__name__
        if isinstance(v, (list, tuple)):
            return "[" + ",".join(map(value, v)) + "]"
        if isinstance(v, (set, frozenset)):
            return "{" + ",".join(sorted(map(value, v))) + "}"
        if isinstance(v, dict):
            return "{" + ",".join(value(a) + ":" + value(b) for a, b in v.items()) + "}"
        if isinstance(v, (types.FunctionType, type)):
            if ours(v):
                written(v)
            return "%s.%s" % (v.__module__, v.__qualname__)
        if ours(type(v)):                                              # a thing of our own: its kind, and what it holds
            if id(v) in seen:
                return "itself"
            seen.add(id(v))
            written(type(v))
            return type(v).__qualname__ + value({**{k: getattr(v, k, None) for k in getattr(type(v), "__slots__", ())}, **getattr(v, "__dict__", {})})
        return "a " + type(v).__name__
    def written(f):
        if f in seen:
            return
        seen.add(f)
        said.append(inspect.getsource(f))
        room = vars(sys.modules[f.__module__])
        for g in [f] if isinstance(f, types.FunctionType) else [getattr(q, "fget", None) or getattr(q, "__func__", q) for q in vars(f).values()] + list(f.__bases__):
            if isinstance(g, type) and ours(g):
                written(g)
            if not isinstance(g, types.FunctionType):
                continue
            for name, *rest in wants(g.__code__):
                if name in skip or name not in room:
                    continue
                v, called = room[name], name
                while isinstance(v, types.ModuleType) and rest and str(getattr(v, "__file__", None) or "").startswith(HERE):
                    called += "." + rest[0]
                    v = getattr(v, rest.pop(0), None)
                if (g, called) not in seen:
                    seen.add((g, called))
                    said.append(called + " = " + value(v))
    for f in functions:
        written(f)
    return said
