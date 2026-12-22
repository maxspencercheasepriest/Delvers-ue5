#pragma once
// Sound and darkness as rules. Plain C++, no Unreal: tested on the real map by Sim/stalk.cpp. Metres and seconds.
//
// A noise reaches you two ways. Through open air it goes round corners, down stairwells and through holes, and tells you truly where it
// came from. Through floors and walls it is dull: you know roughly where it is on the plan, but NOT which storey. That doubt is the game.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <queue>
#include <vector>

namespace Delve
{
struct P3 { float X = 0, Y = 0, Z = 0; };
inline float Dist(P3 A, P3 B) { return std::sqrt((A.X - B.X) * (A.X - B.X) + (A.Y - B.Y) * (A.Y - B.Y) + (A.Z - B.Z) * (A.Z - B.Z)); }
inline float DistFlat(P3 A, P3 B) { return std::sqrt((A.X - B.X) * (A.X - B.X) + (A.Y - B.Y) * (A.Y - B.Y)); }

enum class ESurface : uint8_t { Stone, Wood, Iron, Ichor, Rubble };
enum class EGait : uint8_t { Still, Crouch, Walk, Sprint };
// How far a footstep carries across open ground, in metres.
inline float StepCarry(EGait G, ESurface S)
{
	static const float Gait[] = {0, 2.f, 11.f, 24.f}, Under[] = {1.f, 1.25f, 1.7f, 1.8f, 1.4f};
	return Gait[int(G)] * Under[int(S)];
}

struct FNode { P3 At; ESurface Under; float Echo; struct FLink { int To; float Len; }; std::vector<FLink> Links; };
struct FMachine { P3 At; float Strength, Radius; bool bRunning = true; };
struct FLamp { P3 At; float Power; bool bCanDouse; bool bLit = true; };
struct FHeard
{
	bool bHeard = false;
	float Level = 0;       // 0 barely, 1 on top of you
	bool bThroughWalls = false; // dull: storey unknown
	P3 Seems;              // where it seems to come from: the last corner it turned, for a clear sound
	float Doubt = 0;       // metres either way
};

struct FSoundMap
{
	std::vector<FNode> Nodes; std::vector<FMachine> Machines; std::vector<FLamp> Lamps;
	static constexpr float FloorLoss = 4.5f; // metres of carry lost for each floor or wall

	int Nearest(P3 P) const
	{
		int Best = -1; float D = 1e9f;
		for (int i = 0; i < int(Nodes.size()); ++i) { const P3& Q = Nodes[i].At; const float E = DistFlat(Q, P) + 3 * std::fabs(Q.Z - P.Z); if (E < D) { D = E; Best = i; } }
		return Best;
	}
	// Machinery near the listener drowns things out. 0 nothing, up to .85.
	float Masking(P3 Ear) const
	{
		float M = 0; for (auto& K : Machines) if (K.bRunning) M = std::max(M, K.Strength * std::clamp(1.4f * (1 - Dist(K.At, Ear) / K.Radius), 0.f, 1.f));
		return std::min(M, .85f);
	}
	struct FSpread { std::vector<float> Len; std::vector<int> From; };
	// Open-air distance from one node to everywhere within reach.
	FSpread Spread(int Start, float Limit) const
	{
		FSpread S{std::vector<float>(Nodes.size(), 1e9f), std::vector<int>(Nodes.size(), -1)};
		using E = std::pair<float, int>; std::priority_queue<E, std::vector<E>, std::greater<E>> Q; S.Len[Start] = 0; Q.push({0, Start});
		while (!Q.empty()) { auto [D, N] = Q.top(); Q.pop(); if (D > S.Len[N] || D > Limit) continue; for (auto& L : Nodes[N].Links) { const float W = D + L.Len; if (W < S.Len[L.To]) { S.Len[L.To] = W; S.From[L.To] = N; Q.push({W, L.To}); } } }
		return S;
	}
	// Carry: how far the noise goes in the open. S is Spread(Source, ...). Barriers is how many floors and walls lie on the straight line
	// (the game traces it; -1 guesses it from the map).
	FHeard Hear(int Source, const FSpread& S, int Ear, float Carry, int Barriers = -1) const
	{
		const P3 A = Nodes[Source].At, B = Nodes[Ear].At; const float Straight = Dist(A, B), Open = S.Len[Ear];
		Carry *= Nodes[Source].Echo * (1 - Masking(B));
		if (Barriers < 0) { Barriers = Open <= Straight * 1.12f + .5f ? 0 : std::max(1, int(std::lround(std::fabs(A.Z - B.Z) / 4))); }
		const float Through = Straight + Barriers * FloorLoss, Clear = Open;
		FHeard H; const float Way = std::min(Through, Clear); if (Carry <= 0 || Way >= Carry) return H;
		H.bHeard = true; H.Level = 1 - Way / Carry; H.bThroughWalls = Barriers > 0 && Through < Clear;
		if (H.bThroughWalls) { H.Seems = {A.X, A.Y, B.Z}; H.Doubt = 2.5f + .25f * Straight; } // right on the plan, storey unknown
		else
		{
			int N = Ear, Last = Ear; // walk back towards the noise until it is out of sight round a corner
			while (N != Source && S.From[N] >= 0) { N = S.From[N]; if (S.Len[Ear] - S.Len[N] > Dist(Nodes[N].At, B) * 1.15f + 1.8f) { if (std::fabs(Nodes[N].At.Z - Nodes[Last].At.Z) > 1.8f) Last = N; break; } Last = N; } // through a hole or over a balcony, it comes from the opening
			H.Seems = Nodes[Last].At; H.Doubt = .5f + .08f * Open * Nodes[Source].Echo;
		}
		return H;
	}
	// 0 pitch dark, 1 under a lamp.
	float Light(P3 P) const
	{
		float T = 0; for (auto& L : Lamps) if (L.bLit) { const float D = Dist(L.At, P); if (D < 16 && std::fabs(L.At.Z - P.Z) < 5) T += L.Power / 200 * std::max(0.f, 1 - D / 16) / (1 + D * D / 14); }
		return std::min(1.f, T);
	}
};
// How far off you can be seen, in metres. Standing in the dark hides you; your own lantern does the opposite.
inline float SeenFrom(float Light, EGait G, bool bLantern)
{
	const float L = std::max(Light, bLantern ? .9f : 0.f);
	return (3.f + 27.f * L) * (G == EGait::Crouch ? .6f : G == EGait::Still ? .75f : G == EGait::Sprint ? 1.2f : 1.f);
}
}
