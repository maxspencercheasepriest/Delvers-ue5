"""Runs the lines that throw the specks of a burst about (MOVE in Content/Python/impacts.py) without a graphics card, by building them as C++. For test_impacts.py and Art/impact_preview.py."""
import os, re, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "Content", "Python"))
import impacts as I
CPP = r"""
#include <cmath>
#include <cstdio>
#include <cstdlib>
struct float2 { float x, y; float2(float a, float b) : x(a), y(b) {} };
struct float3 { float x, y, z; float3(float a, float b, float c) : x(a), y(b), z(c) {} };
struct float4 { float x, y, z, w; float4(float a, float b, float c, float d) : x(a), y(b), z(c), w(d) {} };
#define EACH(o) float3 operator o(float3 a, float3 b) { return {a.x o b.x, a.y o b.y, a.z o b.z}; } float3 operator o(float3 a, float b) { return {a.x o b, a.y o b, a.z o b}; }
EACH(+) EACH(-) EACH(*) EACH(/)
float3 operator*(float b, float3 a) { return a * b; } float4 operator*(float b, float4 a) { return {a.x * b, a.y * b, a.z * b, a.w * b}; } float4 operator+(float4 a, float4 b) { return {a.x + b.x, a.y + b.y, a.z + b.z, a.w + b.w}; }
float3 abs(float3 a) { return {fabsf(a.x), fabsf(a.y), fabsf(a.z)}; } float dot(float3 a, float3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; } float3 normalize(float3 a) { return a / sqrtf(dot(a, a)); }
float3 cross(float3 a, float3 b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
float frac(float a) { return a - floorf(a); } float4 frac(float4 a) { return {frac(a.x), frac(a.y), frac(a.z), frac(a.w)}; } float saturate(float a) { return a < 0 ? 0 : a > 1 ? 1 : a; }
struct { float3 ViewForward{0, 0, 0}; } ResolvedView;
float3 move(float2 U, float3 Face, INPUTS) { MOVE }
int main(int n, char **v) { auto f = [&](int i) { return (float)atof(v[i]); }; ResolvedView.ViewForward = {f(4), f(5), f(6)};
    for (int i = -1; i < SPECKS; i++) for (int c = 0; c < 4; c++) { float3 p = move({i + (c == 0 || c == 3 ? .3f : .7f), c < 2 ? .3f : .7f}, {f(1), f(2), f(3)}, GIVEN); printf("%.5f %.5f %.5f\n", p.x, p.y, p.z); } }
"""
BUILT = {}


def specks(kind, age, seed=.3, face=(-1., 0., 0.), look=(1., 0., 0.)):
    """[four corners, cm from where it was hit] of every speck, the one that only takes up room first."""
    names = [n for n in I.TOLD if n != "Glow"]
    if not BUILT:
        d = BUILT["in"] = tempfile.mkdtemp()
        given = ", ".join("f(%d)" % (7 + i) for i in range(len(names)))
        code = re.sub(r"(?<![\w.])(\d+\.\d*|\.\d+)", r"\1f", I.MOVE)
        with open(d + "/a.cpp", "w") as f: f.write(CPP.replace("INPUTS", ", ".join("float " + n for n in names)).replace("MOVE }", code + " }").replace("SPECKS", str(I.SPECKS)).replace("GIVEN", given))
        subprocess.run([os.environ.get("CXX", "c++"), "-std=c++17", "-O1", "-w", "-o", d + "/a", d + "/a.cpp"], check=True)
    told = dict(I.told(kind, seed), Age=age)
    q = subprocess.run([BUILT["in"] + "/a", *map(str, face), *map(str, look), *(str(told[n]) for n in names)], capture_output=True, text=True, check=True).stdout.split()
    p = [tuple(map(float, q[i:i + 3])) for i in range(0, len(q), 3)]
    return [p[i:i + 4] for i in range(0, len(p), 4)]
