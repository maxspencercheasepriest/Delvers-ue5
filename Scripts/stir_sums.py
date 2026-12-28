"""Runs the graphics card's own sums from Content/Python/stir.py, breath.py and lamps.py on an ordinary computer: clang reads float3 and .xy just as Unreal's compiler does, so nothing is written twice.
  import stir_sums; S = stir_sums.Sums(); S("DROP_MOVE", U=(3.1, .9), T=2., F=.5, HIGH=400.)
Any input can also be a numpy array of rows, for many corners at once."""
import ctypes, hashlib, os, subprocess, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Content", "Python"))
import breath
import lamps
import stir
TAKES = {"FILLED": (1, "P3 T"), "GROWTH_MOVE": (3, "P3 N3 T MORE ALIVE"), "ORGAN_MOVE": (3, "P3 A3 T ALIVE"),
         "SWAY_MOVE": (3, "L3 T HOW TOP LONG FAR"), "MOTE_MOVE": (3, "U2 T C3"), "SPORE_MOVE": (3, "U2 T F"), "MOTH_MOVE": (3, "U2 T F"), "MOTH_SHAPE": (1, "U2"), "DROP_MOVE": (3, "U2 T F HIGH"),
         "RING_LEAN": (3, "P2 T F"), "RAIN_LEAN": (3, "P2 T"), "JET_MOVE": (3, "U2 T F D3"), "JET_THICK": (1, "U2 T F K3"),
         "VENT_MOVE": (3, "U2 T F"), "VENT_THICK": (1, "U2 T F K3"), "FALL_MOVE": (3, "U2 T F HIGH"), "POOL_LEAN": (3, "P2 T F"),
         "BULB_BURN": (3, "S3 T")}                                    # (this one is in lamps.py)
HEAD = """#include <math.h>
typedef float float2 __attribute__((ext_vector_type(2))); typedef float float3 __attribute__((ext_vector_type(3)));
#define EACH(name, sum) static inline float name(float a) { return sum; } static inline float2 name(float2 v) { return {name(v.x), name(v.y)}; } static inline float3 name(float3 v) { return {name(v.x), name(v.y), name(v.z)}; }
EACH(sin_, __builtin_sinf(a)) EACH(cos_, __builtin_cosf(a)) EACH(frac, a - __builtin_floorf(a)) EACH(floor_, __builtin_floorf(a)) EACH(abs_, __builtin_fabsf(a))
static inline float pow_(float a, float b) { return __builtin_powf(a < 0.f ? 0.f : a, b); } static inline float exp_(float a) { return __builtin_expf(a); } static inline float sqrt_(float a) { return __builtin_sqrtf(a); } static inline float fmod_(float a, float b) { return __builtin_fmodf(a, b); }
static inline float max(float a, float b) { return a > b ? a : b; } static inline float saturate(float a) { return a < 0.f ? 0.f : a > 1.f ? 1.f : a; } static inline float lerp(float a, float b, float k) { return a + (b - a) * k; }
static inline float smoothstep(float a, float b, float x) { float t = saturate((x - a) / (b - a)); return t * t * (3.f - 2.f * t); }
static inline float dot(float2 a, float2 b) { return a.x * b.x + a.y * b.y; } static inline float dot(float3 a, float3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline float length(float2 a) { return sqrt_(dot(a, a)); } static inline float length(float3 a) { return sqrt_(dot(a, a)); } static inline float3 normalize(float3 a) { return a / length(a); }
static inline float3 cross(float3 a, float3 b) { return a.yzx * b.zxy - a.zxy * b.yzx; }
static inline float2 make2(float x, float y) { return {x, y}; } static inline float3 make3(float x, float y, float z) { return {x, y, z}; } static inline float3 make3(float2 a, float z) { return {a.x, a.y, z}; }
struct { float3 ViewRight, ViewUp; } ResolvedView;
#define sin sin_
#define cos cos_
#define floor floor_
#define abs abs_
#define pow pow_
#define exp exp_
#define sqrt sqrt_
#define fmod fmod_
extern "C" void look(const float *q) { ResolvedView.ViewRight = {q[0], q[1], q[2]}; ResolvedView.ViewUp = {q[3], q[4], q[5]}; }
"""


def c(name):
    back, takes = TAKES[name]
    kind, get, i = {1: "float", 2: "float2", 3: "float3"}, [], 0
    for q in takes.split():
        n = int(q[-1]) if q[-1] in "23" else 1
        get.append("%s %s = %s;" % (kind[n], q.rstrip("23"), "in_[%d]" % i if n == 1 else "{%s}" % ", ".join("in_[%d]" % (i + j) for j in range(n))))
        i += n
    code = (getattr(lamps, name) if hasattr(lamps, name) else (breath if name in breath.NUMBERS else stir).sums(name)).replace("float3(", "make3(").replace("float2(", "make2(")
    put = "*o = r;" if back == 1 else " ".join("o[%d] = r.%s;" % (j, "xyz"[j]) for j in range(back))
    return "static %s %s_(const float *in_) { %s\n%s }\nextern \"C\" void %s(const float *q, float *o, int n) { for (int i = 0; i < n; i++, q += %d, o += %d) { auto r = %s_(q); %s } }\n" % (kind[back], name, " ".join(get), code, name, i, back, name, put)


class Sums:
    def __init__(self):
        text = HEAD + "".join(c(n) for n in TAKES)
        so = os.path.join(tempfile.gettempdir(), "stir_%s.so" % hashlib.md5(text.encode()).hexdigest())
        if not os.path.exists(so):
            with open(so + ".cpp", "w") as f:
                f.write(text)
            subprocess.run(["clang++", "-std=c++17", "-O2", "-fPIC", "-shared", "-w", so + ".cpp", "-o", so], check=True)
        self.lib = ctypes.CDLL(so)
        self.look((0., 1., 0.), (0., 0., 1.))

    def look(self, right, up):
        """Which way the camera's right and up are."""
        self.lib.look((ctypes.c_float * 6)(*right, *up))

    def __call__(self, name, **k):
        back, takes = TAKES[name]
        cols = [np.atleast_2d(np.asarray(k[q.rstrip("23")], np.float32)) for q in takes.split()]
        cols = [v if v.shape[1] == (int(q[-1]) if q[-1] in "23" else 1) else v.T for v, q in zip(cols, takes.split())]
        n = max(len(v) for v in cols)
        q = np.ascontiguousarray(np.hstack([np.broadcast_to(v, (n, v.shape[1])) for v in cols]), np.float32)
        out = np.zeros((n, back), np.float32)
        P = ctypes.POINTER(ctypes.c_float)
        getattr(self.lib, name)(q.ctypes.data_as(P), out.ctypes.data_as(P), n)
        return out
