#include "../Prototype/Source/Delvers/Core/DelveMap.h"
#include "../Prototype/Source/Delvers/Core/DelveRules.h"
#include "../Prototype/Source/Delvers/Core/DelveLoot.h"
#include <cstdio>
#include <memory>
#include <string>
using namespace Delve;
static int Fails = 0, Count = 0;
#define EXPECT(C, ...) do { ++Count; if (!(C)) { ++Fails; std::printf("FAIL line %d: %s ", __LINE__, #C); std::printf(__VA_ARGS__); std::puts(""); } } while (0)
int main()
{
	auto Map = std::make_unique<FMap>(); const FMap& M = *Map;
	V3 Spawn; for (auto& T : M.Things) if (T.Kind == EThing::Spawn) Spawn = T.At;
	int N[9] = {};
	for (auto& T : M.Things)
	{
		int X, Y; M.ToTile(T.At, X, Y); ++N[int(T.Kind)];
		EXPECT(M.Walk(X, Y), "thing %d in a wall at %d,%d", int(T.Kind), X, Y);
		EXPECT(T.Kind == EThing::Spawn || !M.Path(Spawn, T.At).empty(), "thing %d unreachable at %d,%d", int(T.Kind), X, Y);
		for (auto& P : M.Props) if (P.bSolid && P.Group == EGroup::Slot && T.Kind != EThing::Sample) { V3 D = P.At - T.At; EXPECT(!(std::fabs(D.X) < P.Size.X / 2 + 25 && std::fabs(D.Y) < P.Size.Y / 2 + 25 && std::fabs(D.Z) < P.Size.Z / 2 + 60), "thing %d inside %s at %d,%d", int(T.Kind), P.Name, X, Y); }
	}
	EXPECT(N[0] >= 2 && N[1] == 1 && N[2] == 1 && N[3] == 1, "counts");
	// Every open tile joins up, so nobody can fall into a pit with no way out.
	for (int X = 0; X < M.W; ++X) for (int Y = 0; Y < M.H; ++Y) if (M.Walk(X, Y)) EXPECT(!M.Path(Spawn, M.Centre(X, Y)).empty() || Len2D(Spawn - M.Centre(X, Y)) < 1, "tile %d,%d cut off", X, Y);
	// Nothing solid may stand on the line enemies walk along between tile centres.
	static const int D[2][2] = {{1, 0}, {0, 1}};
	for (int X = 0; X < M.W; ++X) for (int Y = 0; Y < M.H; ++Y) for (auto& S : D) if (M.Linked(X, Y, S[0], S[1]))
	{
		const V3 A = M.Centre(X, Y), B = M.Centre(X + S[0], Y + S[1]);
		for (int k = 0; k <= 4; ++k) { V3 P = A + (B - A) * (k / 4.f) + V3{0, 0, 110}; for (auto& Q : M.Props) if (Q.bSolid && Q.Group != EGroup::Slot && Len(Q.Rot) == 0) { V3 E = P - Q.At; if (std::fabs(E.X) < Q.Size.X / 2 && std::fabs(E.Y) < Q.Size.Y / 2 && std::fabs(E.Z) < Q.Size.Z / 2) { EXPECT(false, "%s blocks %d,%d", Q.Name, X, Y); k = 9; break; } } }
	}
	{ auto P = M.Path(Spawn, M.Things[4].At); V3 L = Spawn; float W = 0; for (V3 Q : P) { W += Len(Q - L); L = Q; } (void)W; }
	const FWeapon &Pump = Weapon(0), &Rifle = Weapon(3);
	EXPECT(DamageAt(Pump, 3, false) * Pump.Pellets > 100, "point blank pump should drop a man"); EXPECT(DamageAt(Pump, 25, false) * Pump.Pellets < 80, "but not at 25 m");
	EXPECT(DamageAt(Pump, 40, true) == 0, "range"); EXPECT(DamageAt(Rifle, 50, false) > 100, "rifle"); EXPECT(Weapon(-1).Capacity == 5 && Weapon(99).Capacity == 5, "bounds");
	EXPECT(StepNoise(true, false, false) < 2 && StepNoise(false, true, true) > 20, "noise");
	EXPECT(!CanSee(15, 1, true, false, false) && CanSee(15, 1, false, true, false) && !CanSee(15, -1, false, true, false) && CanSee(1, -1, true, false, false), "sight");
	{ FLift L; EXPECT(L.Call() && !L.Call(), "one call"); L.Tick(26); EXPECT(L.State == FLift::EState::Open, "opens"); L.Tick(41); EXPECT(L.State == FLift::EState::Idle && L.Call(), "leaves, can be called again"); }
	EXPECT(Judge(1, 1, true) == EOutcome::Running && Judge(0, 0, false) == EOutcome::Lost && Judge(0, 1, false) == EOutcome::Escaped && Judge(0, 1, true) == EOutcome::Fulfilled, "outcome");
	{ // loot and requests: always possible, never the same week twice, and paying better than the open market
		int Seen[NumLoot] = {}; float Pay = 0, Market = 0; std::minstd_rand Q(1);
		for (int i = 0; i < 4000; ++i) { const int Place = i % int(EPlace::Count); const int K = PickLoot(EPlace(Place), Q); EXPECT(K >= 0 && FoundIn(Loot(K), EPlace(Place)), "loot %d in %d", K, Place); ++Seen[K]; }
		for (int i = 0; i < NumLoot; ++i) EXPECT(Seen[i] > 5, "never found: %s", Loot(i).Name);
		for (unsigned Week = 1; Week < 200; ++Week)
		{
			auto A = Requests(Week, 0), B = Requests(Week, 100); EXPECT(A.size() == 4 && B.size() == 4, "four on the board"); EXPECT(Text(A[0]) != Text(Requests(Week + 1, 0)[0]) || Text(A[1]) != Text(Requests(Week + 1, 0)[1]), "week %u repeats", Week);
			for (auto& R : A) { EXPECT(R.HowMany >= 1 && R.HowMany * Loot(R.Item).Weight <= 12, "too heavy to carry: %s", Text(R).c_str()); EXPECT(R.Pay > R.HowMany * Loot(R.Item).Worth, "should beat the market"); EXPECT(Loot(R.Item).Renown == 0, "strangers get simple jobs: %s", Text(R).c_str()); Pay += R.Pay; Market += R.HowMany * Loot(R.Item).Worth; }
			for (size_t i = 0; i < 4; ++i) for (size_t j = 0; j < i; ++j) EXPECT(A[i].Item != A[j].Item, "same thing twice");
		}
		FPack P; EXPECT(P.Add(0, 3) && !P.Add(0, 99), "pack has a limit"); FPack H; while (H.Add(1, 1)) {} EXPECT(H.Rattle() > P.Rattle(), "a full pack makes more noise");
		if (N[0]) for (auto& R : Requests(3, 40)) std::printf("  e.g. %s\n", Text(R).c_str()); std::printf("  requests pay %.0f%% of market price\n", Pay / Market * 100);
	}
	std::printf("%d checks, %d failed\n", Count, Fails); return Fails != 0;
}
