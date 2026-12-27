"""Shows the depth in brick, cobbles and rock without Unreal. It runs the very lines the graphics card gets, from Content/Python/relief.py, on a wall and a floor by lamplight.
  python3 Art/relief_preview.py out.jpg Brick Cobble            flat on the left, with depth on the right. Any two names from relief.py; CaveRock is laid on as in the mine"""
import glob, os, re, subprocess, sys, tempfile
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../Content/Python")
import relief
W, H, SS = 960, 600, 2
CPP = r"""
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <string>
#include <algorithm>
using std::max; using std::min;
struct float2 { float x, y; }; struct float3 { float x, y, z; float2 xy() const { return {x, y}; } float2 xz() const { return {x, z}; } float2 yz() const { return {y, z}; } };
#define OP2(o) float2 operator o(float2 a, float2 b) { return {a.x o b.x, a.y o b.y}; } float2 operator o(float2 a, float b) { return {a.x o b, a.y o b}; }
#define OP3(o) float3 operator o(float3 a, float3 b) { return {a.x o b.x, a.y o b.y, a.z o b.z}; } float3 operator o(float3 a, float b) { return {a.x o b, a.y o b, a.z o b}; }
OP2(+) OP2(-) OP2(*) OP2(/) OP3(+) OP3(-) OP3(*) OP3(/)
float2 operator-(float2 a) { return {-a.x, -a.y}; } float3 operator-(float3 a) { return {-a.x, -a.y, -a.z}; }
template <class T> void operator+=(T &a, T b) { a = a + b; } float3 &operator/=(float3 &a, float b) { a = a / b; return a; }
float dot(float3 a, float3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; } float dot(float3 a, float b) { return (a.x + a.y + a.z) * b; } float3 normalize(float3 a) { return a / sqrtf(dot(a, a)); }
float saturate(float a) { return min(1.f, max(0.f, a)); } float lerp(float a, float b, float t) { return a + (b - a) * t; } float3 vabs(float3 a) { return {fabsf(a.x), fabsf(a.y), fabsf(a.z)}; } float3 vpow(float3 a, float n) { return {powf(a.x, n), powf(a.y, n), powf(a.z, n)}; }
struct Pic { std::vector<std::vector<float>> m; int n;
    void load(const char *f, int size) { n = size; FILE *q = fopen(f, "rb"); m.emplace_back(3 * n * n); if (fread(m[0].data(), 4, 3 * n * n, q) == 0) exit(1); fclose(q);
        for (int s = n / 2; s; s /= 2) { auto &a = m.back(); std::vector<float> b(3 * s * s); for (int y = 0; y < s; y++) for (int x = 0; x < s; x++) for (int c = 0; c < 3; c++) b[3 * (y * s + x) + c] = .25f * (a[3 * (4 * y * s + 2 * x) + c] + a[3 * (4 * y * s + 2 * x + 1) + c] + a[3 * ((2 * y + 1) * 2 * s + 2 * x) + c] + a[3 * ((2 * y + 1) * 2 * s + 2 * x + 1) + c]); m.push_back(b); } }
    float3 bi(int l, float2 u) const { int s = n >> l; float x = u.x * s - .5f, y = u.y * s - .5f; int X = floorf(x), Y = floorf(y); x -= X; y -= Y; auto g = [&](int a, int b) { const float *p = &m[l][3 * (((Y + b) & (s - 1)) * s + ((X + a) & (s - 1)))]; return float3{p[0], p[1], p[2]}; }; return (g(0, 0) * (1 - x) + g(1, 0) * x) * (1 - y) + (g(0, 1) * (1 - x) + g(1, 1) * x) * y; }
    float3 at(float2 u, float l) const { l = min(max(l, 0.f), (float)m.size() - 1); int a = l; int b = min(a + 1, (int)m.size() - 1); return bi(a, u) * (1 - l + a) + bi(b, u) * (l - a); } };
struct Red { float r; }; int HSampler; Red Texture2DSampleLevel(const Pic &p, int, float2 u, float l) { return {p.at(u, l).x}; }
float2 march(float2 U, float3 V, const Pic &H, float Far, float Wide, float Deep) { MARCH }
float3 rock(float3 P, float3 V, float3 N, float G, const Pic &H, float Far, float Wide, float Deep) { ROCK }
int main(int c, char **v) {
    int W = atoi(v[1]), HH = atoi(v[2]); std::string dir = v[3]; Pic p[2][4]; float wide[2], deep[2]; bool mine[2];
    for (int s = 0; s < 2; s++) { wide[s] = atof(v[4 + 3 * s]); deep[s] = atof(v[5 + 3 * s]); mine[s] = atoi(v[6 + 3 * s]); for (int k = 0; k < 4; k++) p[s][k].load((dir + "/" + std::to_string(s) + "BNRH"[k]).c_str(), 2048); }
    std::vector<float> out(3 * W * HH); float3 eye{0, 0, 165}, look = normalize(float3{1.f, .30f, -.34f}), side = normalize(float3{look.y, -look.x, 0}), up{side.y * look.z, -side.x * look.z, side.x * look.y - side.y * look.x};
    float3 lamps[2] = {{190, 40, 205}, {520, 30, 180}};
    for (int y = 0; y < HH; y++) for (int x = 0; x < W; x++) { float k = 1.55f / W; float3 d = normalize(look + side * ((x - W * .5f) * k) + up * ((HH * .5f - y) * k));
        // the wall is the plane y = 95, facing -y; the floor is z = 0
        float tw = d.y > 0 ? 95 / d.y : 1e9, tf = d.z < 0 ? -165 / d.z : 1e9; int s = tw < tf ? 0 : 1; float t = min(tw, tf); float3 col{.003f, .004f, .005f};
        if (t < 4000) { float3 P = eye + d * t, N, T, B; if (s == 0) { N = {0, -1, 0}; T = {1, 0, 0}; B = {0, 0, -1}; } else { N = {0, 0, 1}; T = {1, 0, 0}; B = {0, -1, 0}; }
            float3 V = -d, vt{dot(V, T), dot(V, B), dot(V, N)}; float far = t * dot(d, look), w = wide[s]; float2 u{dot(P, T) / w, dot(P, B) / w};
            if (mine[s]) { float3 Q{P.x - floorf(P.x / w) * w, P.y - floorf(P.y / w) * w, P.z - floorf(P.z / w) * w}; float3 o = rock(Q, V, N, 0, p[s][3], far, w, deep[s]); Q = P + o; u = {dot(Q, T) / w, dot(Q, B) / w}; }
            else u = march(u, vt, p[s][3], far, w, deep[s]);
            float mip = log2f(max(1.f, t * k * 2048 / w / sqrtf(max(vt.z, .1f)))); float3 a = p[s][0].at(u, mip), n = p[s][1].at(u, mip), r = p[s][2].at(u, mip); n = n * 2 - float3{1, 1, 1}; n = normalize(T * n.x + B * n.y + N * n.z); a = float3{powf(a.x, 2.2f), powf(a.y, 2.2f), powf(a.z, 2.2f)}; float ro = max(r.x, .2f); col = a * .03f;
            for (auto &l : lamps) { float3 L = l - P; float q = dot(L, L); L = L / sqrtf(q); float nl = saturate(dot(n, L)); float3 h = normalize(L + V); float a2 = ro * ro * ro * ro, nh = saturate(dot(n, h)), D = a2 / (3.14f * powf(nh * nh * (a2 - 1) + 1, 2)); col = col + (a + float3{1, 1, 1} * (.04f * D * .25f)) * float3{1, .72f, .45f} * (nl * 52000 / (q + 2500)); } }
        for (int j = 0; j < 3; j++) { float f = j == 0 ? col.x : j == 1 ? col.y : col.z; f = f * (2.51f * f + .03f) / (f * (2.43f * f + .59f) + .14f); out[3 * (y * W + x) + j] = powf(saturate(f), 1 / 2.2f); } }
    fwrite(out.data(), 4, out.size(), stdout); }
"""


def as_cpp(code):
    code = re.sub(r"\.(xy|xz|yz)\b", r".\1()", code).replace("[loop] ", "").replace("[branch] ", "").replace("pow(abs(", "vpow(vabs("); code = re.sub(r"float3\(0\., 0\., 0\.\)", "float3{0,0,0}", code); code = re.sub(r"(\d+\.\d*|\.\d+)", r"\1f", code)
    return code.replace("log2(", "log2f(").replace("max(v.z", "max<float>(v.z").replace("max(up", "max<float>(up").replace("max(1.", "max<float>(1.").replace("max(last", "max<float>(last")


def shot(names, deep):
    with tempfile.TemporaryDirectory() as d:
        with open(d + "/a.cpp", "w") as f: f.write(CPP.replace("MARCH }", as_cpp(relief.code(relief.MARCH)) + " }").replace("ROCK }", as_cpp(relief.code(relief.MARCH_ROCK)) + " }"))
        subprocess.run(["c++", "-O3", "-ffast-math", "-w", "-o", d + "/a", d + "/a.cpp"], check=True); arg = []
        for s, n in enumerate(names):
            for k in "BNRH": cv2.resize(cv2.imread(glob.glob(f"{HERE}/Textures/{relief.picture(n, k)}.*g")[0]), (2048, 2048), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32).__truediv__(255).astype(np.float32).tofile(f"{d}/{s}{k}")
            arg += [str(relief.DEEP[n][0] * 100), str(relief.DEEP[n][1] * deep), str(int(n == "CaveRock"))]
        a = np.frombuffer(subprocess.run([d + "/a", str(W * SS), str(H * SS), d, *arg], capture_output=True, check=True).stdout, np.float32).reshape(H * SS, W * SS, 3)
    return cv2.resize((np.clip(a, 0, 1)[..., ::-1] * 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_AREA)


if __name__ == "__main__":
    two = [shot(sys.argv[2:4], k) for k in (0, 1)]
    for a, t in zip(two, ("before", "with depth")): cv2.putText(a, t, (18, 40), cv2.FONT_HERSHEY_DUPLEX, 1, (235, 235, 235), 1, cv2.LINE_AA)
    cv2.imwrite(sys.argv[1], np.hstack(two), [cv2.IMWRITE_JPEG_QUALITY, 92]); print("average change", round(float(np.abs(two[0].astype(int) - two[1]).mean()), 2))
