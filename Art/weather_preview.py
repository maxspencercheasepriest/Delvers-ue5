"""Pictures of the real maps without Unreal, with the very lines of Content/Python/weather.py and relief.py that the graphics card gets. Lamps, their shadows and a little haze; no bounced light.
  python3 Art/weather_preview.py out.jpg x y z tx ty tz [--map surface] [--w 1280] [--ev 1] [--torch 60] [--before]       eye and target in metres, Blender's directions as in the layouts
  python3 Art/weather_preview.py out_ --cams street,s_platform,i_corridor        the same, from the layouts' own places
The part that draws is C++, made with clang++. It shows what the sums do, not exactly what Unreal will show."""
import math, os, re, shutil, subprocess, sys, tempfile
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + "/../Content/Python"]
import cave_life as CL, read_fbx as R, relief, rooms, sheen, stains, weather as W, weather_map as M
f32 = np.float32
ACROSS = {"GreatStone": 1 / 1200., "Ashlar": 1 / 800., "MossStone": 1 / 800.}
METAL = {"Plate": .6, "Corrugated": .6, "Iron": .35, "Gilt": 1}
FLAT = {"Lamp": ((1, .36, .085), .5, 6), "Gilt": ((.50, .33, .12), .38, 0), "Water": ((.006, .007, .007), .035, 0), "Paper": ((.20, .165, .11), .85, 0), "Dark": ((.004, .004, .005), .9, 0), "SewerWater": ((.02, .016, .009), .05, 0), "DeepWater": ((.010, .015, .015), .05, 0), "OozeDark": ((.012, .008, .010), .08, 0), "OozeHot": ((.55, .07, .008), .08, .3), "Far": ((0, 0, 0), 1, -CL.FAR["bright"] * CL.FAR["all"])}
BORROWS = {"Room": "Window", "CaveVein": "Growth", "HeartFlesh": "Growth", "Gut": "CaveFlesh", "SacCore": "CaveSac", "MineRock": "CaveRock"}
SKIP = ("Fx_", "Sky_Dome")
CPP = r"""
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <string>
#include <thread>
#include <fcntl.h>
#include <unistd.h>
#include <sys/mman.h>
#include <functional>
#include <atomic>
#include <algorithm>
typedef float float2 __attribute__((ext_vector_type(2))); typedef float float3 __attribute__((ext_vector_type(3))); typedef float float4 __attribute__((ext_vector_type(4)));
typedef float3 f3; static inline float2 mk2(float a, float b) { float2 r; r.x = a; r.y = b; return r; }
static inline float3 mk3(float a, float b, float c) { float3 r; r.x = a; r.y = b; r.z = c; return r; }
static inline float4 mk4(float a, float b, float c, float d) { float4 r; r.x = a; r.y = b; r.z = c; r.w = d; return r; }
static inline float3 mk3(float2 a, float b) { return mk3(a.x, a.y, b); } static inline float clamp(float a, float b, float c) { return a < b ? b : a > c ? c : a; }
#define float2(...) mk2(__VA_ARGS__)
#define float3(...) mk3(__VA_ARGS__)
#define float4(...) mk4(__VA_ARGS__)
static inline float dot(float4 a, float4 b) { return a.x * b.x + a.y * b.y + a.z * b.z + a.w * b.w; } static inline float dot(float3 a, float3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; } static inline float dot(float2 a, float2 b) { return a.x * b.x + a.y * b.y; } static inline float length(float3 a) { return sqrtf(dot(a, a)); } static inline float length(float2 a) { return sqrtf(dot(a, a)); } static inline float3 normalize(float3 a) { return a / length(a); }
static inline float3 cross(float3 a, float3 b) { return mk3(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); }
static inline float max(float a, float b) { return a > b ? a : b; } static inline float min(float a, float b) { return a < b ? a : b; }
static inline float saturate(float a) { return min(1.f, max(0.f, a)); } static inline float4 saturate(float4 a) { return mk4(saturate(a.x), saturate(a.y), saturate(a.z), saturate(a.w)); }
static inline float frac(float a) { return a - floorf(a); } static inline float2 frac(float2 a) { return mk2(frac(a.x), frac(a.y)); } static inline float3 frac(float3 a) { return mk3(frac(a.x), frac(a.y), frac(a.z)); }
static inline float3 floor(float3 a) { return mk3(floorf(a.x), floorf(a.y), floorf(a.z)); } static inline float3 max(float3 a, float b) { return mk3(max(a.x, b), max(a.y, b), max(a.z, b)); } static inline float3 min(float3 a, float3 b) { return mk3(min(a.x, b.x), min(a.y, b.y), min(a.z, b.z)); } static inline float3 max(float3 a, float3 b) { return mk3(max(a.x, b.x), max(a.y, b.y), max(a.z, b.z)); } static inline float4 frac(float4 a) { return mk4(frac(a.x), frac(a.y), frac(a.z), frac(a.w)); } static inline float2 abs(float2 a) { return mk2(fabsf(a.x), fabsf(a.y)); }
static inline float atan2(float a, float b) { return atan2f(a, b); } static inline float sin(float a) { return sinf(a); }
static inline float abs(float a) { return fabsf(a); } static inline float3 abs(float3 a) { return mk3(fabsf(a.x), fabsf(a.y), fabsf(a.z)); }
static inline float lerp(float a, float b, float t) { return a + (b - a) * t; } static inline float3 lerp(float3 a, float3 b, float t) { return a + (b - a) * t; }
static inline float step(float e, float x) { return x >= e; } static inline float smoothstep(float a, float b, float x) { x = saturate((x - a) / (b - a)); return x * x * (3 - 2 * x); }
static inline float log2(float a) { return log2f(a); } static inline float exp(float a) { return expf(a); }
struct Pic { int n = 0, c = 0; std::vector<const unsigned char *> m;
  void load(const std::string &f, int n_, int c_) { n = n_; c = c_; int q = open(f.c_str(), O_RDONLY); size_t all = 0; for (int s = n; s; s /= 2) all += (size_t)s * s * c; const unsigned char *p = (const unsigned char *)mmap(0, all, PROT_READ, MAP_SHARED, q, 0); if (q < 0 || p == MAP_FAILED) { fprintf(stderr, "no %s\n", f.c_str()); exit(1); } close(q); for (int s = n; s; s /= 2) { m.push_back(p); p += (size_t)s * s * c; } }
  float4 bi(int l, float2 u) const { int s = n >> l; float x = frac(u.x) * s - .5f, y = frac(u.y) * s - .5f; int X = floorf(x), Y = floorf(y); x -= X; y -= Y; float4 o = mk4(0, 0, 0, 1); auto g = [&](int a, int b, int k) { return (float)m[l][((size_t)((Y + b) & (s - 1)) * s + ((X + a) & (s - 1))) * c + k]; }; for (int k = 0; k < c; k++) o[k] = ((g(0, 0, k) * (1 - x) + g(1, 0, k) * x) * (1 - y) + (g(0, 1, k) * (1 - x) + g(1, 1, k) * x) * y) / 255.f; return o; }
  float4 at(float2 u, float l) const { l = min(max(l, 0.f), (float)m.size() - 1); int a = l, b = std::min(a + 1, (int)m.size() - 1); return bi(a, u) * (1 - l + a) + bi(b, u) * (l - a); } };
static inline float4 Texture2DSampleLevel(const Pic *p, int, float2 u, float l) { return p->at(u, l); }
typedef const Pic *Tex; int TSampler, HSampler;
static float4 Look(Tex T, float3 W, float3 N, float Far, float K) { LOOK_ }
static float Meets(Tex T, float2 W, float4 A, float4 Q, float3 P, float Far) { MEETS_ }
static float4 Aged(float4 A, float4 D1, float4 D2, float4 S1, float4 S2, float4 S3, float4 S4, float3 P, float3 N, float4 L, float4 M, float G, float4 Takes) { AGED_ }
static float2 Broken(float4 A, float4 Q, float3 P, float3 N, float4 L, float4 M, float4 E, float Chips, float Lime) { BROKEN_ }
static float4 Wears(float4 A, float3 P, float3 N, float4 L, float4 M, float J, float4 E, float Kind, float Much) { WEARS_ }
static float3 Colour(float4 Takes, float4 A, float3 B, float J, float4 E, float2 C, float4 L, float4 M, float3 Raw, float3 Bleed, float U, float4 X, float3 Settled, float3 Under) { COLOUR_ }
static float Rough(float4 A, float R, float J, float4 E, float2 C, float U, float Film, float4 X, float4 M) { ROUGH_ }
static float Dull(float R, float DullBy, float DullTo) { DULL_ }
static float Bare_(float Metallic, float Rusts, float Bare, float R, float Rust) { BARE_ }
static float Glint_(float Glint, float J, float W, float Film) { GLINT_ }
static float3 Lean(float3 N, float Bumps) { LEAN_ }
static float3 Bumps(float4 A, float3 B, float J, float4 E, float2 C, float4 L, float U) { BUMPS_ }
static float2 March(float2 U, float3 V, Tex H, float Far, float Wide, float Deep) { MARCH_ }
static float3 Room(float2 U, float3 V, float3 S, float3 O, float Far, float Dirt) { ROOM_ }
struct Mat { int tex, big; float zoom, across, grime, wide, deep, metal, rough, glow; float col[3]; float takes[4], chips, raw[3], bleed[3], hollow, lime, dullby, dullto, glint, bumps, film, rusts, bare, microzoom, micromuch, kind, much, pale[3], under[3]; };
struct Tri { float3 a, e1, e2; int id; };
struct Node { float3 lo, hi; int l, r, a, n; };
std::vector<Tri> T; std::vector<Node> B; struct Vert { float n[3], uv[2], c[4]; }; std::vector<Vert> VV; std::vector<int> mat, inst; struct Inst { float at[3], c, s, k, v[FLOATS]; }; std::vector<Inst> I; std::vector<Mat> MM; Pic pics[96][4], weather, ground, grime; struct Lamp { float p[3], c[3], reach; int shadow; }; std::vector<Lamp> LL; struct Stain { float at[3], n[3], up[3], wide, high, cell[4], rough, glint; }; std::vector<Stain> SS; Pic stain;
int build(int a, int n) { int me = B.size(); B.push_back({}); float3 lo = mk3(1e9, 1e9, 1e9), hi = -lo, cl = lo, ch = hi; for (int i = a; i < a + n; i++) { float3 p[3] = {T[i].a, T[i].a + T[i].e1, T[i].a + T[i].e2}; float3 m = (p[0] + p[1] + p[2]) / 3; for (int k = 0; k < 3; k++) { for (auto &q : p) { lo[k] = min(lo[k], q[k]); hi[k] = max(hi[k], q[k]); } cl[k] = min(cl[k], m[k]); ch[k] = max(ch[k], m[k]); } }
  Node o{lo, hi, -1, -1, a, n}; if (n > 4) { float3 d = ch - cl; int k = d.x > d.y && d.x > d.z ? 0 : d.y > d.z ? 1 : 2; std::nth_element(T.begin() + a, T.begin() + a + n / 2, T.begin() + a + n, [k](const Tri &x, const Tri &y) { return 3 * x.a[k] + x.e1[k] + x.e2[k] < 3 * y.a[k] + y.e1[k] + y.e2[k]; }); o.l = build(a, n / 2); o.r = build(a + n / 2, n - n / 2); } B[me] = o; return me; }
bool hit(float3 o, float3 d, float &t, int &id, float &u, float &v, bool any, bool cull) { float3 q = mk3(1 / d.x, 1 / d.y, 1 / d.z); int st[96], n = 0; st[n++] = 0; bool got = false; while (n) { const Node &b = B[st[--n]]; float3 x = (b.lo - o) * q, y = (b.hi - o) * q; float a = max(max(min(x.x, y.x), min(x.y, y.y)), max(min(x.z, y.z), 0.f)), z = min(min(max(x.x, y.x), max(x.y, y.y)), min(max(x.z, y.z), t)); if (a > z) continue;
  if (b.l < 0) { for (int i = b.a; i < b.a + b.n; i++) { const Tri &r = T[i]; float3 h = cross(d, r.e2); float D = dot(r.e1, h); if (cull ? D < 1e-12f : fabsf(D) < 1e-12f) continue; float f = 1 / D; float3 s = o - r.a; float U = f * dot(s, h); if (U < 0 || U > 1) continue; float3 w = cross(s, r.e1); float V = f * dot(d, w); if (V < 0 || U + V > 1) continue; float k = f * dot(r.e2, w); if (k > 1e-4f && k < t) { t = k; id = r.id; u = U; v = V; got = true; if (any) return true; } } }
  else { st[n++] = b.l; st[n++] = b.r; } } return got; }
template <class X> std::vector<X> rd(const std::string &f) { std::vector<X> v; FILE *q = fopen(f.c_str(), "rb"); fseek(q, 0, 2); v.resize(ftell(q) / sizeof(X)); rewind(q); if (v.size() && !fread(v.data(), sizeof(X), v.size(), q)) exit(1); fclose(q); return v; }
int main(int c, char **v) { std::string d = v[1]; int WW = atoi(v[2]), HH = atoi(v[3]), npic = atoi(v[4]); float ev = atof(v[5]); int aged = atoi(v[6]); float3 eye0 = mk3(atof(v[7]), atof(v[8]), atof(v[9])), to = mk3(atof(v[10]), atof(v[11]), atof(v[12])); float haze = atof(v[13]), wide = 36 / atof(v[14]);
  auto pos = rd<float>(d + "/pos"); VV = rd<Vert>(d + "/vert"); mat = rd<int>(d + "/mat"); inst = rd<int>(d + "/inst"); I = rd<Inst>(d + "/insts"); MM = rd<Mat>(d + "/mats"); LL = rd<Lamp>(d + "/lamps"); SS = rd<Stain>(d + "/stains"); stain.load(d + "/stain", 2048, 4); int n = pos.size() / 9; T.resize(n); for (int i = 0; i < n; i++) { float *p = &pos[9 * i]; T[i] = {mk3(p[0], p[1], p[2]), mk3(p[3] - p[0], p[4] - p[1], p[5] - p[2]), mk3(p[6] - p[0], p[7] - p[1], p[8] - p[2]), i}; } B.reserve(n); build(0, n);
  std::vector<std::thread> th; for (int w = 0; w < 4; w++) th.emplace_back([&, w] { for (int i = w; i < npic; i += 4) for (int k = 0; k < 4; k++) pics[i][k].load(d + "/p" + std::to_string(i) + "BNRH"[k], 2048, 3); }); for (auto &t : th) t.join(); th.clear(); weather.load(d + "/weather", 2048, 4); ground.load(d + "/ground", 8192, 4); grime.load(d + "/grime", 1024, 1);
  float3 look = normalize(to - eye0), side = normalize(cross(look, mk3(0, 0, 1))), up = cross(side, look); std::vector<float> out(3 * (size_t)WW * HH); std::atomic<int> row{0};
  auto work = [&] { for (int y; (y = row++) < HH;) for (int x = 0; x < WW; x++) { float k = wide / WW; float3 D = normalize(look + side * ((x + .5f - WW * .5f) * k) + up * ((HH * .5f - y - .5f) * k)); std::function<f3(f3, f3, int)> shade = [&](f3 eye, f3 D, int turn) -> f3 { float t = 600; int id = -1; float u, V; float3 col = mk3(0, 0, 0); 
    if (hit(eye, D, t, id, u, V, false, true)) { const Mat &m = MM[mat[id]]; const Inst &J = I[inst[id]]; const Vert *q = &VV[3 * id]; float w0 = 1 - u - V; float3 N = mk3(0, 0, 0), vc = mk3(0, 0, 0); float2 uv = mk2(0, 0); for (int i = 0; i < 3; i++) { float b = i == 0 ? w0 : i == 1 ? u : V; N += mk3(q[i].n[0], q[i].n[1], q[i].n[2]) * b; vc += mk3(q[i].c[0], q[i].c[1], q[i].c[2]) * b; uv += mk2(q[i].uv[0], q[i].uv[1]) * b; } N = normalize(N); float3 P = eye + D * t, Vw = -D, face = N; float far = t * dot(D, look) * 100;
      float3 base = mk3(m.col[0], m.col[1], m.col[2]); float ro = m.rough; float3 n = N; float gl = .5f, me = m.metal; bool room = m.glow < -50; float3 inside = mk3(0, 0, 0);
      if (m.glow < 0 && !room) { float f = 1 - expf(-t * haze); return lerp(mk3(powf(vc.x, 2.2f), powf(vc.y, 2.2f), powf(vc.z, 2.2f)) * -m.glow, mk3(.010, .008, .007), f * .4f); } // the far city is painted, not lit
      if (m.tex >= 0) { // the way the picture runs across the triangle
        const float *p = &pos[9 * id]; float3 e1 = mk3(p[3] - p[0], p[4] - p[1], p[5] - p[2]), e2 = mk3(p[6] - p[0], p[7] - p[1], p[8] - p[2]); float du1 = q[1].uv[0] - q[0].uv[0], dv1 = q[1].uv[1] - q[0].uv[1], du2 = q[2].uv[0] - q[0].uv[0], dv2 = q[2].uv[1] - q[0].uv[1], r = du1 * dv2 - du2 * dv1; float3 tu = fabsf(r) > 1e-12f ? (e1 * dv2 - e2 * dv1) / r : cross(N, mk3(0, 0, 1)), tv = fabsf(r) > 1e-12f ? (e2 * du1 - e1 * du2) / r : mk3(0, 0, 1); float scale = max(length(tu), .01f); tu = normalize(tu - N * dot(tu, N)); tv = normalize(tv - N * dot(tv, N));
        if (room) { base = mk3(.02, .02, .02); ro = .12; float4 g4 = pics[m.tex][0].at(mk2(uv.x, 1 - uv.y) / GLASS, 2); inside = Room(uv, mk3(dot(Vw, tu), -dot(Vw, tv), dot(Vw, N)), vc, frac(mk3(J.at[0], -J.at[1], J.at[2]) / 37.3f), far, powf(g4.x, 2.2f)); } else {
        float3 X = mk3(J.c, J.s, 0), Y = mk3(-J.s, J.c, 0), O = mk3(J.at[0], J.at[1], J.at[2]); float a = q[0].c[3]; float2 sh = a > .75f ? mk2(dot(O, X) + .37f * dot(O, Y), O.z) : a > .25f ? mk2(dot(O, Y) - .37f * dot(O, X), O.z) : mk2(dot(O, X), dot(O, Y)); uv = uv * m.zoom + sh * m.across; uv.y = 1 - uv.y; // pictures count from the top
        float3 dl = P - O; float3 L_ = mk3(dot(dl, X), -dot(dl, Y), dl.z) * (100 / J.k), WP = mk3(P.x, -P.y, P.z) * 100, WN = mk3(N.x, -N.y, N.z); float4 A = mk4(J.v[0], J.v[1], J.v[2], J.v[3]), Q = mk4(J.v[28], J.v[29], 0, 0); auto four = [&](int i) { return mk4(J.v[i], J.v[i + 1], J.v[i + 2], J.v[i + 3]); }; if (!aged) A.x = 0;
        float3 W9 = frac(WP / 900.f); float4 L = Look(&weather, W9, WN, far, 1), M = Look(&weather, W9, WN, far, 4); float G = Meets(&ground, frac(mk2(WP.x, WP.y) / GSIZE), A, Q, L_, far); float4 E = Aged(A, four(4), four(8), four(12), four(16), four(20), four(24), L_, WN, L, M, G, mk4(m.takes[0], m.takes[1], m.takes[2], m.takes[3])); float2 C = Broken(A, Q, L_, WN, L, M, E, m.chips, m.lime);
        float3 vt = mk3(dot(Vw, tu), -dot(Vw, tv), dot(Vw, N)); if (m.deep > 0) uv = March(uv, vt, &pics[m.tex][3], far, m.wide, m.deep * (1 - C.y) * (1 + 1.1f * C.x));
        float mip = log2f(max(1.f, t * k * 2048 / (scale / m.zoom) / sqrtf(max(vt.z, .15f)))); float4 b4 = pics[m.tex][0].at(uv, mip), n4 = pics[m.tex][1].at(uv, mip), r4 = pics[m.tex][2].at(uv, mip); float3 b = mk3(powf(b4.x, 2.2f), powf(b4.y, 2.2f), powf(b4.z, 2.2f)), nt = mk3(n4.x, n4.y, n4.z) * 2.f - 1.f; if (m.grime > 0) b *= lerp(.58f, 1.34f, grime.at(mk2(WP.x * .00043f + WP.z * .00026f, WP.y * .00043f - WP.z * .00026f), 0).x);
        nt = Lean(nt, m.bumps); float hol = m.hollow > 0 ? HOLLOW : 0, U = saturate(WN.z); float4 own = Wears(A, L_, WN, L, M, hol, E, m.kind, m.much); base = Colour(mk4(m.takes[0], m.takes[1], m.takes[2], m.takes[3]), A, b, hol, E, C, L, M, mk3(m.raw[0], m.raw[1], m.raw[2]), mk3(m.bleed[0], m.bleed[1], m.bleed[2]), U, own, mk3(m.pale[0], m.pale[1], m.pale[2]), mk3(m.under[0], m.under[1], m.under[2])); float dl_ = Dull(r4.x, m.dullby, m.dullto); ro = Rough(A, dl_, hol, E, C, U, m.film, own, M); gl = Glint_(m.glint, hol, E.y, m.film); me = Bare_(m.metal, m.rusts, m.bare, dl_, max(E.z, own.z)); nt = Bumps(A, nt, hol, E, C, L, U); if (m.big >= 0 && m.micromuch > 0) { float4 g4 = pics[m.big][1].at(uv * m.microzoom, mip + log2f(max(1.f, m.microzoom))); nt.x += (g4.x * 2 - 1) * m.micromuch; nt.y += (g4.y * 2 - 1) * m.micromuch; } n = normalize(tu * nt.x - tv * nt.y + N * nt.z); base *= vc; } }
      if (aged) for (auto &s : SS) { float3 q = P - mk3(s.at[0], s.at[1], s.at[2]), sn = mk3(s.n[0], s.n[1], s.n[2]), su = mk3(s.up[0], s.up[1], s.up[2]); if (fabsf(dot(q, sn)) > STAINDEEP) continue; float a = dot(q, cross(su, sn)) / s.wide + .5f, b = .5f - dot(q, su) / s.high; if (a <= 0 || a >= 1 || b <= 0 || b >= 1) continue; float4 g = stain.at(mk2(s.cell[0] + a * s.cell[2], s.cell[1] + b * s.cell[3]), log2f(max(1.f, t * k * s.cell[2] * 2048 / s.wide))); base = lerp(base, mk3(powf(g.x, 2.2f), powf(g.y, 2.2f), powf(g.z, 2.2f)), g.w); ro = lerp(ro, s.rough, g.w); gl = lerp(gl, s.glint, g.w); me *= 1 - g.w; }
      ro = max(ro, .05f); float3 spec0 = lerp(mk3(.08f * gl, .08f * gl, .08f * gl), base, me), dif = base * (1 - me); col = (room ? inside : base * m.glow) + dif * mk3(.010, .012, .015) * (.6f + .4f * n.z); float3 So = P + face * .012f;
      for (auto &l : LL) { float3 Lv = mk3(l.p[0], l.p[1], l.p[2]) - P; float qd = dot(Lv, Lv); if (qd > l.reach * l.reach) continue; float ds = sqrtf(qd); Lv /= ds; float nl = saturate(dot(n, Lv)); if (nl <= 0 || dot(face, Lv) <= 0) continue; if (l.shadow) { float tt = ds - .45f; int i_; float u_, v_; if (tt > 0 && hit(So, Lv, tt, i_, u_, v_, true, false)) continue; }
        float wn = saturate(1 - powf(ds / l.reach, 4)); float E_ = wn * wn / (qd + .01f); float3 h = normalize(Lv + Vw); float a2 = ro * ro * ro * ro, nh = saturate(dot(n, h)), DD = a2 / (3.1416f * powf(nh * nh * (a2 - 1) + 1, 2)), g = .25f / max(.1f, lerp(nl * saturate(dot(n, Vw)), 1, ro * .5f)), fr = powf(1 - saturate(dot(h, Vw)), 5) * saturate(50 * spec0.y); float sp = l.shadow ? DD * g : 0; col += (dif / 3.1416f + (spec0 + (1.f - spec0) * fr) * sp) * mk3(l.c[0], l.c[1], l.c[2]) * (nl * E_); }
      if (!turn && ro < .3f) { float3 rd = D - n * (2 * dot(D, n)); if (dot(rd, face) > .02f) { float fr = powf(1 - saturate(dot(n, Vw)), 5); col += (spec0 + (1.f - spec0) * fr) * shade(So, normalize(rd), 1) * (1 - ro / .3f); } } }
    float fog = 1 - expf(-t * haze); return lerp(col, mk3(.010, .008, .007), fog); }; float3 col = shade(eye0, D, 0); for (int j = 0; j < 3; j++) { float f = col[j] * ev; f = f * (2.51f * f + .03f) / (f * (2.43f * f + .59f) + .14f); out[3 * ((size_t)y * WW + x) + j] = powf(saturate(f), 1 / 2.2f); } } };
  for (int i = 0; i < 4; i++) th.emplace_back(work); for (auto &t : th) t.join(); fwrite(out.data(), 4, out.size(), stdout); }
"""


def as_cpp(words):
    words = re.sub(r"(?<![\w.])(\d+\.\d*(?:e[-+]?\d+)?|\.\d+|\d+\.)(?![\w.])", r"\1f", words.replace("[loop] ", "").replace("[branch] ", "")); return words


def program(folder):
    s = CPP
    for k, v in dict(LOOK_=W.code(W.LOOK), MEETS_=W.code(W.MEETS), AGED_=W.code(W.AGED), WEARS_=W.code(W.WEARS), BROKEN_=W.code(W.BROKEN), COLOUR_=W.code(W.COLOUR), ROUGH_=W.code(W.ROUGH), DULL_=sheen.DULL, BARE_=sheen.BARE, GLINT_=sheen.GLINT, LEAN_=sheen.LEAN, BUMPS_=W.code(W.BUMPS), MARCH_=relief.code(relief.MARCH), ROOM_=rooms.code()).items(): s = s.replace("{ " + k + " }", "{ " + as_cpp(v) + " }")
    s = s.replace("FLOATS", str(W.FLOATS)).replace("GSIZE", f"{W.GROUND['size'][0]}f").replace("HOLLOW", "r4.y").replace("GLASS", f"{rooms.GLASS}f").replace("STAINDEEP", f"{stains.DEEP / 100}f")
    with open(folder + "/a.cpp", "w") as f: f.write(s)
    subprocess.run(["clang++", "-O3", "-march=native", "-ffast-math", "-w", "-ferror-limit=3", "-std=c++17", "-pthread", "-o", folder + "/a", folder + "/a.cpp"], check=True)


def picture_file(n, k):
    for e in ("jpg", "png"):
        f = f"{HERE}/Textures/{relief.picture(n, k)}.{e}"
        if os.path.exists(f): return f


def smaller(img, path):
    """A picture and all its half sizes, one after the other."""
    img = img.copy()
    with open(path, "wb") as f:
        while True:
            f.write(img.tobytes())
            if len(img) == 1: return
            img = cv2.resize(img, (len(img) // 2,) * 2, interpolation=cv2.INTER_AREA)


def laid_out(f, src, make):
    """A picture unpacked once and kept until it changes, so that a second shot is quick."""
    os.makedirs(CACHE, exist_ok=True); t = f"{CACHE}/{os.path.basename(src) if src else 'none'}_{int(os.path.getmtime(src)) if src else 0}"
    if not os.path.exists(t): smaller(make(), t + f".{os.getpid()}"); os.replace(t + f".{os.getpid()}", t)
    os.symlink(t, f)


CACHE = os.path.join(tempfile.gettempdir(), "weather_preview")


def shot(out, eye, to, m="lantern_row", w=1280, h=None, ev=1., aged=(1,), reach=75., keep=None, torch=0., lens=20.):
    """torch: a plain white light by your head, to see surfaces by."""
    """aged: 0 for the city as it was, 1 as it is; more than one are put side by side."""
    h = h or w * 9 // 16; eye, to = np.array(eye, float), np.array(to, float); told = W.read(f"{HERE}/weather_{m}.tsv"); pos, vert, mats, insts, info, names = [], [], [], [], [], {}
    d = keep or tempfile.mkdtemp()
    for row in M.rows(m):
        p = M.Piece(row)
        if p.name.startswith(SKIP) or not M.there(p.name) or p.off(eye) > reach: continue
        v = told.get(W.called(row)) or W.plain(row, m); g = R.model(p.name); q = g["v"]
        if v[1] and 1 in aged: i, j = (math.sin(math.radians(e)) for e in v[1][:2]); x, y, z = q.T; q = np.stack([x - z * i, y - z * j, z + x * i + y * j - v[1][2] / 100 / p.k], 1)   # how it leans
        q = p.out(q)[g["t"]]; n = g["n"]; n = np.stack([n[..., 0] * p.c - n[..., 1] * p.s, n[..., 0] * p.s + n[..., 1] * p.c, n[..., 2]], -1)
        see = [names.setdefault(k, len(names)) for k in g["names"]]; ok = np.array([k not in ("Pane", "SacSkin", "Glass") or k == "Glass" for k in g["names"]])[g["m"]]; pos.append(q[ok].astype(f32)); vert.append(np.concatenate([n, g["uv"], g["col"]], -1)[ok].astype(f32)); mats.append(np.array(see, np.int32)[g["m"]][ok]); insts.append(np.full(ok.sum(), len(info), np.int32)); info.append([*p.at, p.c, p.s, p.k, *v[0]])
    np.concatenate(pos).tofile(d + "/pos"); np.concatenate(vert).tofile(d + "/vert"); np.concatenate(mats).tofile(d + "/mat"); np.concatenate(insts).tofile(d + "/inst"); np.array(info, f32).tofile(d + "/insts")
    table = np.zeros(len(names), np.dtype([("i", "<i4", 2), ("f", "<f4", 11), ("t", "<f4", 30)])); pics = {}
    for n, i in names.items():
        t = table[i]; look = W.looks(n); b = BORROWS.get(n, n); laid = relief.laid(b, ACROSS.get(b, 0.) ); deep = relief.DEEP.get(n, (2., 0., 1.)); f = FLAT.get(n); have = not f and picture_file(b, "B")
        s, (grain, small) = sheen.looks(n, BORROWS.get(n)), relief.fine(n); t["i"] = [pics.setdefault(b, len(pics)) if have else -1, pics.setdefault(small[2:-2], len(pics)) if have and grain["MicroMuch"] else -1]; col, ro, glow = f or ((.1, .08, .06), .8, 0); t["f"] = [laid["Zoom"], laid["Across"] * 100, laid["Grime"], deep[0] * 100, deep[1], sheen.RUSTS[n][0] if n in sheen.RUSTS else METAL.get(n, 0), ro, glow or {"Window": 4, "CaveSac": 1.6, "Room": -100}.get(n, 0), *col]; t["t"] = [*look["Takes"], look["Chips"], *look["Raw"][:3], *look["Bleed"][:3], float(b in relief.WIDE), look["Lime"], *[s[k] for k in ("DullBy", "DullTo", "Glint", "Bumps", "Film", "Rusts", "Bare")], grain["MicroZoom"], grain["MicroMuch"], look["Kind"], look["Much"], *look["Settled"][:3], *look["Under"][:3]]
    table.tofile(d + "/mats"); lamps = []
    for l in open(f"{HERE}/{m}.tsv"):
        if l.startswith("light"):
            q = l.split("\t"); x, y, z, r, g, b, w_ = map(float, q[2:9]); soft = q[1] in ("Ambient", "Cave"); far = min(90., max(6., (w_ * (12. if soft else 4.)) ** .5)); at = [x / 100, -y / 100, z / 100]
            if np.linalg.norm(eye - at) < reach + far: i = w_ * .29 * (.45 * 1.15 if soft else 1); lamps.append([*at, r * i, g * i, b * i, far, 0 if soft or w_ < 60 else 1])
    if torch: lamps.append([*(eye + [0, 0, 1.2]), torch, torch, torch, 60., 1])
    a = np.zeros(len(lamps), np.dtype([("f", "<f4", 7), ("s", "<i4")])); a["f"] = [l[:7] for l in lamps]; a["s"] = [l[7] for l in lamps]; a.tofile(d + "/lamps")
    laid = [(q, n, up, a, b, look) for look, q, n, up, a, b in (stains.read(HERE + "/stains.tsv", m) if os.path.exists(HERE + "/stains.tsv") else ())]; turned = lambda v, k=1.: (v[0] * k, -v[1] * k, v[2] * k)
    np.array([[*turned(q, .01), *turned(n), *turned(up), a / 100, b / 100, *stains.LOOKS[look][0], stains.LOOKS[look][1], stains.LOOKS[look][3]] for q, n, up, a, b, look in laid if np.linalg.norm(eye - turned(q, .01)) < reach], f32).tofile(d + "/stains")
    for n, i in pics.items():
        for k in "BNRH":
            q = picture_file(n, k); im = lambda: cv2.imread(q) if q else np.full((8, 8, 3), 255, np.uint8); laid_out(f"{d}/p{i}{k}", q, lambda: cv2.resize(im(), (2048, 2048), interpolation=cv2.INTER_AREA)[..., ::-1])
    for f, n in (("weather", "Weather_R"), ("ground", "Ground_R"), ("stain", "Stains_B")): laid_out(f"{d}/{f}", f"{HERE}/Textures/T_{n}.png", lambda: cv2.imread(f"{HERE}/Textures/T_{n}.png", cv2.IMREAD_UNCHANGED)[..., [2, 1, 0, 3]])
    laid_out(d + "/grime", HERE + "/Textures/T_Grime_R.png", lambda: cv2.imread(HERE + "/Textures/T_Grime_R.png", 0)); program(d); done = []; said = f"{len(info)} pieces, {sum(map(len, mats))} triangles, {len(lamps)} lamps"; del pos, vert, mats, insts, info, g, q; R.model.cache_clear()
    for on in aged:
        a = np.frombuffer(subprocess.run([d + "/a", d, str(w), str(h), str(len(pics)), str(ev), str(on), *map(str, eye), *map(str, to), ".006", str(lens)], stdout=subprocess.PIPE, check=True).stdout, f32).reshape(h, w, 3); done.append((np.clip(a, 0, 1)[..., ::-1] * 255).astype(np.uint8))
    if not keep: shutil.rmtree(d)                                          # up to a gigabyte each time
    cv2.imwrite(out, np.hstack(done) if w * len(done) < 2600 else np.vstack(done), [cv2.IMWRITE_JPEG_QUALITY, 92]); print(out, said)


if __name__ == "__main__":
    o = lambda k, v: type(v)(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else v; m = o("--map", "lantern_row"); more = dict(m=m, w=o("--w", 1280), ev=o("--ev", 1.), aged=(0, 1) if "--before" in sys.argv else (1,), reach=o("--reach", 75.), torch=o("--torch", 0.))
    if "--cams" in sys.argv:                                            # the layouts' own places to look from: the first argument is then the start of the pictures' names
        import bpy, importlib; got = importlib.import_module(m).CAMS
        for c in o("--cams", "").split(","): shot(f"{sys.argv[1]}{c}.jpg", got[c][0], got[c][1], lens=got[c][2], **more)
    else: q = list(map(float, sys.argv[2:8])); shot(sys.argv[1], q[:3], q[3:], **more)
