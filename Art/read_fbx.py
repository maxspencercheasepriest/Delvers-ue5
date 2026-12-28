"""Reads the models in Art/Meshes straight out of their .fbx files, without Blender: a second for all of them that matter. Metres, Blender's directions, as kit.py made them.
  model("Crate")   {"v": corners, "t": triangles (corners), "uv", "col", "n": for each triangle's three corners, "m": which material each triangle has, "names": what they are called}"""
import functools, os, struct, zlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SIZE = dict(Y=2, C=1, B=1, I=4, F=4, D=8, L=8)
WANT = {"Vertices", "PolygonVertexIndex", "Normals", "NormalsIndex", "Colors", "ColorIndex", "UV", "UVIndex", "Materials"}


def nodes(d):
    """The arrays in WANT, and the materials' names in order."""
    big = struct.unpack_from("<I", d, 23)[0] >= 7500; head = "<QQQ" if big else "<III"; size = struct.calcsize(head) + 1; got, names = {}, []
    def walk(at, end):
        while at < end:
            stop, many, _ = struct.unpack_from(head, d, at)
            if not stop: return
            q = at + size + d[at + size - 1]; name = d[at + size:q].decode("latin1")
            for i in range(many):
                t = chr(d[q])
                if t in SIZE: q += 1 + SIZE[t]
                elif t in "SR":
                    n = struct.unpack_from("<I", d, q + 1)[0]
                    if name == "Material" and i == 1: names.append(d[q + 5:q + 5 + n].split(b"\0")[0].decode())
                    q += 5 + n
                else:
                    n, packed, size_ = struct.unpack_from("<III", d, q + 1)
                    if name in WANT and name not in got: raw = d[q + 13:q + 13 + size_]; got[name] = np.frombuffer(zlib.decompress(raw) if packed else raw, {"d": "<f8", "f": "<f4", "i": "<i4", "l": "<i8"}[t], n)
                    q += 13 + size_
            walk(q, stop); at = stop
    walk(27, len(d)); return got, names


@functools.lru_cache(None)
def model(name, folder=HERE + "/Meshes"):
    with open(f"{folder}/SM_{name}.fbx", "rb") as f: g, names = nodes(f.read())
    v, ix = g["Vertices"].reshape(-1, 3).astype(np.float32), g["PolygonVertexIndex"]; ends = np.flatnonzero(ix < 0); starts = np.r_[0, ends[:-1] + 1]; many = ends - starts + 1; ix = np.where(ix < 0, ~ix, ix)
    # every many-sided face as a fan of triangles
    p = np.repeat(np.arange(len(many)), many - 2); k = np.arange(len(p)) - np.repeat(np.cumsum(many - 2) - (many - 2), many - 2); c = np.stack([starts[p], starts[p] + k + 1, starts[p] + k + 2], 1)
    def per(values, index, w): q = g[values].reshape(-1, w).astype(np.float32); q = q[g[index]] if index in g else q; return (q if len(q) == len(ix) else q[ix] if len(q) == len(v) else np.repeat(q, many, 0))[c]   # one for each corner, for each point or for each face
    m = g["Materials"]; m = m[p] if len(m) > 1 else np.full(len(p), m[0] if len(m) else 0)
    return {"v": v, "t": ix[c], "uv": per("UV", "UVIndex", 2) if "UV" in g else np.zeros((len(c), 3, 2), np.float32), "col": per("Colors", "ColorIndex", 4) if "Colors" in g else np.ones((len(c), 3, 4), np.float32), "n": per("Normals", "NormalsIndex", 3), "m": m, "names": [n[2:] if n.startswith("M_") else n for n in names]}
