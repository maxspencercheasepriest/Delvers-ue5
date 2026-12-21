// Renders the level from the command line: preview out.ppm x y z yaw pitch [width]
#include "../Prototype/Source/Delvers/Core/DelveMap.h"
#include <atomic>
#include <cstdio>
#include <memory>
#include <thread>
using namespace Delve;
static V3 Norm(V3 A) { return A * (1 / std::max(1e-9f, Len(A))); }
static V3 Mul(V3 A, V3 B) { return {A.X * B.X, A.Y * B.Y, A.Z * B.Z}; }
struct Prim { V3 X, Y, Z, At, Half; EShape S; EMat M; bool NoShadow; V3 Lo, Hi; };
struct Node { V3 Lo, Hi; int L, R, First, N; };
static std::vector<Prim> P; static std::vector<Node> B;
static float Ax(V3 A, int i) { return i == 0 ? A.X : i == 1 ? A.Y : A.Z; }
static V3 Min(V3 A, V3 C) { return {std::min(A.X, C.X), std::min(A.Y, C.Y), std::min(A.Z, C.Z)}; }
static V3 Max(V3 A, V3 C) { return {std::max(A.X, C.X), std::max(A.Y, C.Y), std::max(A.Z, C.Z)}; }
static void Axes(V3 R, V3& X, V3& Y, V3& Z)
{
	const float D = Pi / 180, SP = std::sin(R.X * D), CP = std::cos(R.X * D), SY = std::sin(R.Y * D), CY = std::cos(R.Y * D), SR = std::sin(R.Z * D), CR = std::cos(R.Z * D);
	X = {CP * CY, CP * SY, SP}; Y = {SR * SP * CY - CR * SY, SR * SP * SY + CR * CY, -SR * CP}; Z = {-(CR * SP * CY + SR * SY), CY * SR - CR * SP * SY, CR * CP};
}
static int Build(int F, int N)
{
	Node O; O.Lo = {1e9f, 1e9f, 1e9f}; O.Hi = O.Lo * -1; for (int i = F; i < F + N; ++i) { O.Lo = Min(O.Lo, P[i].Lo); O.Hi = Max(O.Hi, P[i].Hi); }
	O.First = F; O.N = N; O.L = O.R = -1; const int Id = static_cast<int>(B.size()); B.push_back(O); if (N <= 3) return Id;
	V3 S = O.Hi - O.Lo; int A = S.X > S.Y ? (S.X > S.Z ? 0 : 2) : (S.Y > S.Z ? 1 : 2);
	std::nth_element(P.begin() + F, P.begin() + F + N / 2, P.begin() + F + N, [A](const Prim& a, const Prim& b) { return Ax(a.At, A) < Ax(b.At, A); });
	int L = Build(F, N / 2), R = Build(F + N / 2, N - N / 2); B[Id].L = L; B[Id].R = R; B[Id].N = 0; return Id;
}
static bool HitPrim(const Prim& Q, V3 O, V3 D, float& T, V3& N)
{
	V3 R = O - Q.At, o{Dot(R, Q.X) / Q.Half.X, Dot(R, Q.Y) / Q.Half.Y, Dot(R, Q.Z) / Q.Half.Z}, d{Dot(D, Q.X) / Q.Half.X, Dot(D, Q.Y) / Q.Half.Y, Dot(D, Q.Z) / Q.Half.Z}; V3 n; float t;
	if (Q.S == EShape::Box)
	{
		float t0 = -1e9f, t1 = 1e9f; int a = 0;
		for (int i = 0; i < 3; ++i) { float di = Ax(d, i), oi = Ax(o, i); if (std::fabs(di) < 1e-12f) { if (std::fabs(oi) > 1) return false; continue; } float x = (-1 - oi) / di, y = (1 - oi) / di; if (x > y) std::swap(x, y); if (x > t0) { t0 = x; a = i; } t1 = std::min(t1, y); }
		if (t0 > t1 || t0 < .05f) return false; t = t0; n = a == 0 ? V3{d.X > 0 ? -1.f : 1.f, 0, 0} : a == 1 ? V3{0, d.Y > 0 ? -1.f : 1.f, 0} : V3{0, 0, d.Z > 0 ? -1.f : 1.f};
	}
	else if (Q.S == EShape::Sphere) { float a = Dot(d, d), b = Dot(o, d), c = Dot(o, o) - 1, h = b * b - a * c; if (h < 0) return false; t = (-b - std::sqrt(h)) / a; if (t < .05f) return false; n = o + d * t; }
	else
	{
		t = 1e9f; float a = d.X * d.X + d.Y * d.Y, b = o.X * d.X + o.Y * d.Y, c = o.X * o.X + o.Y * o.Y - 1, h = b * b - a * c;
		if (a > 1e-12f && h > 0) { float x = (-b - std::sqrt(h)) / a; V3 q = o + d * x; if (x > .05f && std::fabs(q.Z) < 1) { t = x; n = {q.X, q.Y, 0}; } }
		if (std::fabs(d.Z) > 1e-12f) { float x = ((d.Z > 0 ? -1 : 1) - o.Z) / d.Z; V3 q = o + d * x; if (x > .05f && x < t && q.X * q.X + q.Y * q.Y < 1) { t = x; n = {0, 0, d.Z > 0 ? -1.f : 1.f}; } }
		if (t > 1e8f) return false;
	}
	if (t >= T) return false; T = t; N = Norm(Q.X * (n.X / Q.Half.X) + Q.Y * (n.Y / Q.Half.Y) + Q.Z * (n.Z / Q.Half.Z)); return true;
}
static int Trace(V3 O, V3 D, float& T, V3& N, bool Any)
{
	int Hit = -1, S[64], n = 0; S[n++] = 0; V3 I{1 / (D.X ? D.X : 1e-9f), 1 / (D.Y ? D.Y : 1e-9f), 1 / (D.Z ? D.Z : 1e-9f)};
	while (n)
	{
		const Node& K = B[S[--n]]; V3 a = Mul(K.Lo - O, I), b = Mul(K.Hi - O, I), l = Min(a, b), h = Max(a, b);
		if (std::max({l.X, l.Y, l.Z, 0.f}) > std::min({h.X, h.Y, h.Z, T})) continue;
		if (K.N) { for (int i = K.First; i < K.First + K.N; ++i) { if (Any && P[i].NoShadow) continue; if (HitPrim(P[i], O, D, T, N)) { Hit = i; if (Any) return i; } } }
		else { S[n++] = K.L; S[n++] = K.R; }
	}
	return Hit;
}
static float H3(int x, int y, int z) { uint32_t n = x * 73856093u ^ y * 19349663u ^ z * 83492791u; n = (n ^ (n >> 13)) * 1274126177u; return ((n ^ (n >> 16)) & 0xffff) / 65535.f; }
static float Noise(V3 p) { int x = std::floor(p.X), y = std::floor(p.Y), z = std::floor(p.Z); float u = p.X - x, v = p.Y - y, w = p.Z - z; u *= u * (3 - 2 * u); v *= v * (3 - 2 * v); w *= w * (3 - 2 * w); float r = 0; for (int i = 0; i < 8; ++i) r += H3(x + (i & 1), y + (i >> 1 & 1), z + (i >> 2)) * (i & 1 ? u : 1 - u) * (i & 2 ? v : 1 - v) * (i & 4 ? w : 1 - w); return r; }
static float Rock(V3 p) { return .5f * Noise(p * (1 / 60.f)) + .3f * Noise(p * (1 / 19.f)) + .2f * Noise(p * (1 / 6.f)); }
static const FMap* M;
static V3 Shade(V3 O, V3 D, int Depth)
{
	float T = 20000; V3 N; int h = Trace(O, D, T, N, false); V3 C{0, 0, 0};
	if (h >= 0)
	{
		const FMatInfo& I = MatInfo(P[h].M); V3 W = O + D * T, Al = I.Tint; float Ro = I.Rough;
		if (I.Glow > 0) C = I.Tint * I.Glow;
		if (P[h].M <= EMat::Marble || P[h].M == EMat::Flesh || P[h].M == EMat::Slot)
		{
			float r = Rock(W); const float e = 3, K = P[h].M <= EMat::DarkStone ? 1.1f : .5f; V3 g{Rock(W + V3{e, 0, 0}) - r, Rock(W + V3{0, e, 0}) - r, Rock(W + V3{0, 0, e}) - r}; N = Norm(N - (g - N * Dot(g, N)) * K * 3.f);
			Al = Al * (.45f + 1.1f * r); Ro = std::clamp(Ro + (r - .5f) * .7f, .06f, 1.f);
			if (P[h].M <= EMat::DarkStone) { bool Flat = std::fabs(N.Z) > .7f; float a = Flat ? W.X : W.Z, b = Flat ? W.Y : W.X + W.Y; const float RH = Flat ? 75 : 58; float row = std::floor(a / RH), c = b / 105 + .5f * std::fmod(std::fabs(row), 2.f); float fa = std::fabs(a / RH - row - .5f), fb = std::fabs(c - std::floor(c) - .5f); if (fa > .47f || fb > .475f) Al = Al * .35f; else Al = Al * (.8f + .4f * H3(row, std::floor(c), 7)); }
		}
		if (P[h].M == EMat::Water) { float a = Noise(W * .05f), b = Noise(W * .05f + V3{40, 9, 3}); N = Norm(N + V3{a - .5f, b - .5f, 0} * .05f); }
		C = C + Mul(Al, V3{.030f, .034f, .042f});
		for (const FLight& L : M->Lights)
		{
			V3 d = L.At - W; float r = Len(d); if (r > L.Radius) continue; d = d * (1 / r); float nl = Dot(N, d); if (nl <= 0) continue;
			float q = r / L.Radius, w = 1 - q * q * q * q; float E = L.Candela * w * w / (r * r * 1e-4f + .05f); if (E < .004f) continue;
			if (L.bShadow) { float t = r - 30; V3 n; if (Trace(W + N * 2, d, t, n, true) >= 0) continue; }
			V3 Hf = Norm(d - D); float a = Ro * Ro, a2 = a * a, nh = std::max(0.f, Dot(N, Hf)), k = nh * nh * (a2 - 1) + 1; float Sp = std::min(12.f, a2 / (Pi * k * k)) * .04f / .8f * .25f * 4 * (.25f);
			V3 F = I.Metal > .5f ? I.Tint * 14 : V3{1, 1, 1}; C = C + Mul(L.Colour, Al * (1 / Pi) * (1 - I.Metal) + F * Sp) * (E * nl);
		}
		if (Depth < 1 && Ro < .3f) { float F = .04f + .96f * std::pow(1 - std::max(0.f, -Dot(N, D)), 5.f); C = C + Shade(W + N * 2, D - N * (2 * Dot(D, N)), Depth + 1) * (F * (1 - Ro * 2.6f) + .02f); }
	}
	float Fg = std::exp(-T / 7000); C = C * Fg + V3{.010f, .017f, .024f} * (1 - Fg);
	for (const FLight& L : M->Lights) { V3 d = L.At - O; float t = std::clamp(Dot(d, D), 0.f, T); float m = Len(d - D * t); C = C + L.Colour * (L.Candela * .000035f / (m * m * 1e-4f + .08f) * std::min(1.f, t / 200)); }
	return C;
}
int main(int c, char** v)
{
	if (c < 7) { std::puts("preview out.ppm x y z yaw pitch [width]"); return 1; }
	auto Map = std::make_unique<FMap>(); M = Map.get();
	for (const FProp& p : M->Props) { Prim q; Axes(p.Rot, q.X, q.Y, q.Z); q.At = p.At; q.Half = p.Size * .5f; q.S = p.Shape; q.M = p.Mat; q.NoShadow = p.Mat == EMat::Water || (p.Group == EGroup::Slot && !p.bSolid); auto e = [&](int i) { return std::fabs(Ax(q.X, i)) * q.Half.X + std::fabs(Ax(q.Y, i)) * q.Half.Y + std::fabs(Ax(q.Z, i)) * q.Half.Z; }; V3 E{e(0), e(1), e(2)}; q.Lo = p.At - E; q.Hi = p.At + E; P.push_back(q); }
	Build(0, P.size()); V3 O{(float)atof(v[2]), (float)atof(v[3]), (float)atof(v[4])}, X, Y, Z; Axes({(float)atof(v[6]), (float)atof(v[5]), 0}, X, Y, Z);
	const int W = c > 7 ? atoi(v[7]) : 960, H = W * 9 / 16; std::vector<uint8_t> Px(W * H * 3); std::atomic<int> Row{0}; std::vector<std::thread> Th;
	for (unsigned i = 0; i < std::max(1u, std::thread::hardware_concurrency()); ++i) Th.emplace_back([&] { for (int y; (y = Row++) < H;) for (int x = 0; x < W; ++x) {
		V3 A; for (int s = 0; s < 2; ++s) { float u = ((x + .25f + .5f * s) / W * 2 - 1) * 1.0f, w = (1 - (y + .75f - .5f * s) / H * 2) * .5625f; A = A + Shade(O, Norm(X + Y * u + Z * w), 0) * .5f; }
		float ux = (float)x / W - .5f, uy = (float)y / H - .5f; A = A * (1.15f - 1.1f * (ux * ux + uy * uy)); float k[3] = {A.X, A.Y, A.Z}; for (int i = 0; i < 3; ++i) { float q = k[i] / 1.2f * 1.4f; q = q * (2.51f * q + .03f) / (q * (2.43f * q + .59f) + .14f); Px[(y * W + x) * 3 + i] = 255 * std::pow(std::clamp(q, 0.f, 1.f), 1 / 2.2f); } } });
	for (auto& t : Th) t.join(); FILE* f = std::fopen(v[1], "wb"); std::fprintf(f, "P6 %d %d 255\n", W, H); std::fwrite(Px.data(), 1, Px.size(), f); std::fclose(f);
	std::printf("%zu props, %zu lights\n", M->Props.size(), M->Lights.size());
}
