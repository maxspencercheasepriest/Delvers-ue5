// The sound, darkness and Hollowed rules, run on the real underground map. No Unreal.
//   Sim/out/stalk            runs the checks         Sim/out/stalk map x y z carry file.csv   where one noise can be heard
#include "../Prototype/Source/Delvers/Core/DelveMind.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
using namespace Delve;
static int Fails = 0, Count = 0;
#define EXPECT(C, ...) do { ++Count; if (!(C)) { ++Fails; std::printf("FAIL line %d: %s  ", __LINE__, #C); std::printf(__VA_ARGS__); std::puts(""); } } while (0)
static bool Load(FSoundMap& M, const char* File)
{
	FILE* F = std::fopen(File, "r"); if (!F) return false; char B[256]; 
	while (std::fgets(B, sizeof B, F))
	{
		float x, y, z, e, l; int a, b;
		if (B[0] == 'n' && std::sscanf(B + 1, "%f%f%f%d%f", &x, &y, &z, &a, &e) == 5) M.Nodes.push_back({{x, y, z}, ESurface(a), e, {}});
		else if (B[0] == 'l' && std::sscanf(B + 1, "%d%d%f", &a, &b, &l) == 3) { M.Nodes[a].Links.push_back({b, l}); M.Nodes[b].Links.push_back({a, l}); }
		else if (B[0] == 'm' && std::sscanf(B + 1, "%f%f%f%f%f", &x, &y, &z, &e, &l) == 5) M.Machines.push_back({{x, y, z}, e, l});
		else if (B[0] == 'a' && std::sscanf(B + 1, "%f%f%f%f%d", &x, &y, &z, &e, &a) == 5) M.Lamps.push_back({{x, y, z}, e, a != 0});
	}
	std::fclose(F); return !M.Nodes.empty();
}
static FHeard Step(const FSoundMap& M, P3 From, P3 Ear, EGait G, FSoundMap::FSpread* Keep = nullptr) { const int A = M.Nearest(From); auto S = M.Spread(A, 90); auto H = M.Hear(A, S, M.Nearest(Ear), StepCarry(G, M.Nodes[A].Under)); if (Keep) *Keep = S; return H; }
static void Say(const char* What, FHeard H) { std::printf("  %-66s %s\n", What, !H.bHeard ? "silence" : H.bThroughWalls ? "dull, could be above or below" : "clear"); }

struct FRun { bool bAttacked = false, bChargedAtSound = false; float First = 0; int Moods = 0, Doused = 0, Stalks = 0, Retreats = 0; };
static FRun Hunt(const FSoundMap& Map, unsigned Seed, EGait Gait, bool bLantern, bool bStops, FILE* Out = nullptr)
{
	FSoundMap M = Map; FMind Mind(Seed); FRun R; std::map<int, FSoundMap::FSpread> Memo; auto Sp = [&](int n) -> const FSoundMap::FSpread& { auto It = Memo.find(n); return It != Memo.end() ? It->second : Memo.emplace(n, M.Spread(n, 70)).first->second; };
	static std::map<long, int> Seen; auto Near = [&](P3 P) { const long K = (long(std::lround(P.X * 2)) + 500) * 4000000L + (long(std::lround(P.Y * 2)) + 500) * 2000L + std::lround(P.Z * 2) + 500; auto It = Seen.find(K); return It != Seen.end() ? It->second : Seen[K] = M.Nearest(P); };
	int Prey = M.Nearest({87, 5, 5.06f}); const int End = M.Nearest({121, 8, 5.06f}); const P3 Starts[] = {{126, -5, 5.06f}, {118, 15, 5.06f}, {110, 15.4f, 11.96f}, {100, -5, 5.06f}}; int Me = M.Nearest(Starts[Seed % 4]); Mind.Clue = M.Nodes[Me].At;
	float PreyLeft = 0, MeLeft = 0, StepIn = 0, Pause = 0; unsigned Mask = 0; bool bBack = false; const float Pace = Gait == EGait::Crouch ? 1.7f : Gait == EGait::Walk ? 3.4f : 6.f; std::minstd_rand Q(Seed + 5);
	for (float T = 0; T < 240; T += .1f)
	{
		if (bStops && Pause <= 0 && Q() % 90 == 0) Pause = 3 + Q() % 5; Pause -= .1f; const bool bMoving = Pause <= 0; const int Goal = bBack ? Near({87, 5, 5.06f}) : End;
		if (bMoving) { PreyLeft += Pace * .1f; const auto& S = Sp(Goal); while (Prey != Goal && S.From[Prey] >= 0) { const float L = S.Len[Prey] - S.Len[S.From[Prey]]; if (PreyLeft < L) break; PreyLeft -= L; Prey = S.From[Prey]; } if (Prey == Goal) bBack = !bBack; }
		FSense In; const P3 A = M.Nodes[Me].At, B = M.Nodes[Prey].At; const auto& S = Sp(Prey); const float D = Dist(A, B); StepIn -= .1f;
		if (bMoving && StepIn <= 0) { StepIn = Gait == EGait::Sprint ? .35f : .55f; In.Heard = M.Hear(Prey, S, Me, StepCarry(Gait, M.Nodes[Prey].Under)); }
		const int Next = Sp(Goal).From[Prey]; const P3 F = Next >= 0 ? M.Nodes[Next].At : B; const float Dot = ((F.X - B.X) * (A.X - B.X) + (F.Y - B.Y) * (A.Y - B.Y)) / (std::max(.1f, DistFlat(F, B)) * std::max(.1f, DistFlat(A, B)));
		In.bSees = S.Len[Me] < D * 1.06f + .3f && D < SeenFrom(M.Light(B), bMoving ? Gait : EGait::Still, bLantern); In.Prey = B; In.PreyDist = D; In.bPreyMoving = bMoving; In.bPreyFacingMe = Dot > .5f; In.bPreyLantern = bLantern; In.LightOnMe = M.Light(A);
		const EMood Was = Mind.Mood; const FIntent I = Mind.Think(A, In, .1f);
		if (I.bPickSpot) for (int k = 0; k < 40; ++k) { const P3& W = M.Nodes[Q() % M.Nodes.size()].At; if (Dist(W, A) < 25) { Mind.Clue = W; break; } }
		if (Mind.Mood == EMood::Rush && Was != EMood::Rush && !In.bSees && Was != EMood::Stalk) R.bChargedAtSound = true;
		if (Mind.Mood != Was) { R.Stalks += Mind.Mood == EMood::Stalk; R.Retreats += Mind.Mood == EMood::Retreat; } Mask |= 1u << int(Mind.Mood);
		if (I.bDouseLamp) { int Best = -1; float E = 9; for (int i = 0; i < int(M.Lamps.size()); ++i) if (M.Lamps[i].bLit && M.Lamps[i].bCanDouse && Dist(M.Lamps[i].At, A) < E) { E = Dist(M.Lamps[i].At, A); Best = i; } if (Best >= 0) { M.Lamps[Best].bLit = false; ++R.Doused; } }
		if (Out && int(T * 10) % 5 == 0) std::fprintf(Out, "%.1f,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%s\n", T, B.X, B.Y, B.Z, A.X, A.Y, A.Z, MoodName(Mind.Mood));
		if (I.bAttack) { R.bAttacked = true; R.First = T; break; }
		MeLeft += std::fabs(I.Speed) * .1f; const int G = Near(I.Goal); const auto& W = Sp(G); if (I.Speed == 0) MeLeft = 0;
		for (int k = 0; k < 8 && I.Speed != 0; ++k)
		{
			int To = -1; float L = 0;
			if (I.Speed > 0) { To = W.From[Me]; if (To >= 0) L = W.Len[Me] - W.Len[To]; }
			else { float Far = W.Len[Me]; for (auto& K : M.Nodes[Me].Links) if (K.Len < 1.8f && W.Len[K.To] < 1e8f && W.Len[K.To] > Far) { Far = W.Len[K.To]; To = K.To; L = K.Len; } }
			if (To < 0 || MeLeft < L) break; if (std::fabs(M.Nodes[To].At.Z - M.Nodes[Me].At.Z) > 1.2f && L > 1.8f && M.Nodes[To].At.Z > M.Nodes[Me].At.Z) { break; } MeLeft -= L; Me = To;
		}
	}
	for (; Mask; Mask &= Mask - 1) ++R.Moods; return R;
}
int main(int N, char** V)
{
	FSoundMap M; if (!Load(M, "Content/Data/underground_sound.tsv")) { std::puts("no map: run Art/export_sound.py"); return 1; }
	if (N > 6 && !std::strcmp(V[1], "map"))
	{
		const int A = M.Nearest({float(std::atof(V[2])), float(std::atof(V[3])), float(std::atof(V[4]))}); const float C = std::atof(V[5]); auto S = M.Spread(A, C * 2.2f); FILE* F = std::fopen(V[6], "w");
		for (int i = 0; i < int(M.Nodes.size()); ++i) { auto H = M.Hear(A, S, i, C); std::fprintf(F, "%.2f,%.2f,%.2f,%.3f,%d\n", M.Nodes[i].At.X, M.Nodes[i].At.Y, M.Nodes[i].At.Z, H.bHeard ? H.Level : 0, int(H.bThroughWalls)); } std::fclose(F); return 0;
	}
	if (N > 3 && !std::strcmp(V[1], "hunt")) { FILE* F = std::fopen(V[3], "w"); Hunt(M, std::atoi(V[2]), EGait::Walk, false, true, F); std::fclose(F); return 0; }
	std::printf("%d places, %d machines, %d lamps\n", int(M.Nodes.size()), int(M.Machines.size()), int(M.Lamps.size()));
	constexpr int Goes = 100; const P3 Gallery{122, 15.4f, 11.96f}, Under{122, 15.4f, 5.06f}, Nave{112, 5, 5.06f}, Mezz{-44, -10, 4}, Shop{-44, -9.4f, 0}, Deck{-61.5f, -6, 0}, PitFloor{-70, -9, -8};
	auto Sprint = Step(M, Gallery, Under, EGait::Sprint), Walk = Step(M, Gallery, Under, EGait::Walk), Creep = Step(M, Gallery, Under, EGait::Crouch);
	std::puts("Cathedral, listener in the aisle right under the gallery:"); Say("someone sprints along the gallery overhead", Sprint); Say("someone walks along it", Walk); Say("someone creeps along it", Creep);
	EXPECT(Sprint.bHeard, "sprint overhead must be heard"); EXPECT(Sprint.bThroughWalls && std::fabs(Sprint.Seems.Z - 5) < 1.5f, "and must not give the storey away"); EXPECT(!Creep.bHeard, "creeping is safe");
	auto Across = Step(M, Gallery, Nave, EGait::Sprint); Say("same sprint, listener out in the nave", Across); EXPECT(Across.bHeard && !Across.bThroughWalls && Across.Seems.Z > 9, "from the nave you can tell it is above, z %.1f", Across.Seems.Z);
	std::puts("The Works, workshops with a wooden floor above:"); auto Boards = Step(M, Mezz, Shop, EGait::Walk); Say("someone walks on the boards above", Boards); EXPECT(Boards.bHeard && Boards.bThroughWalls, "boards creak through");
	{ // machinery
		const P3 By{-50, 2, 0}, Off{-40, 0, 0}; auto Loud = Step(M, Off, By, EGait::Walk); for (auto& K : M.Machines) K.bRunning = false; auto Quiet = Step(M, Off, By, EGait::Walk); for (auto& K : M.Machines) K.bRunning = true;
		std::puts("Engine hall, someone walks 10 m from you while you stand by the flywheel:"); Say("engine running", Loud); Say("engine stopped", Quiet); EXPECT(!Loud.bHeard && Quiet.bHeard, "machinery masks movement (masking %.2f)", M.Masking(By));
	}
	{ auto Metal = StepCarry(EGait::Walk, ESurface::Iron), Stone = StepCarry(EGait::Walk, ESurface::Stone); EXPECT(Metal > Stone * 1.5f, "iron rings"); auto P = Step(M, Deck, PitFloor, EGait::Walk); std::puts("The pit:"); Say("someone walks at the edge, listener on the pit floor", P); Say("someone sprints at the edge", Step(M, Deck, PitFloor, EGait::Sprint)); }
	{ // darkness
		float Lit = 0; int Dark = 0; for (auto& Q : M.Nodes) { const float L = M.Light(Q.At); Lit = std::max(Lit, L); Dark += L < .08f; } std::printf("Darkness: %d%% of the map is dark enough to hide in\n", Dark * 100 / int(M.Nodes.size()));
		EXPECT(Dark > int(M.Nodes.size()) / 5 && Lit > .6f, "needs both"); const int U = M.Nearest({52.6f, 1.2f, 0}); const float Was = M.Light(M.Nodes[U].At); for (auto& L : M.Lamps) if (Dist(L.At, M.Nodes[U].At) < 6) L.bLit = false; EXPECT(M.Light(M.Nodes[U].At) < Was * .4f, "dousing a lamp makes dark: %.2f to %.2f", Was, M.Light(M.Nodes[U].At)); for (auto& L : M.Lamps) L.bLit = true;
		EXPECT(SeenFrom(0, EGait::Crouch, false) < 2.5f && SeenFrom(1, EGait::Walk, false) > 25 && SeenFrom(0, EGait::Walk, true) > 20, "seen");
	}
	struct FCase { const char* Name; EGait G; bool Lantern, Stops; } Cases[] = {{"walking, no lantern", EGait::Walk, false, true}, {"walking with a lantern", EGait::Walk, true, true}, {"creeping in the dark", EGait::Crouch, false, true}, {"sprinting", EGait::Sprint, false, false}};
	std::printf("One Hollowed, one delver crossing the nave and back for four minutes, %d goes each:\n", Goes); float Rate[4], Soon[4]; int c = 0;
	for (auto& K : Cases)
	{
		int A = 0, Ch = 0, St = 0, Re = 0, Do = 0, Quick = 0, Late = 0; float Mo = 0; for (unsigned s = 1; s <= Goes; ++s) { auto R = Hunt(M, s, K.G, K.Lantern, K.Stops); A += R.bAttacked; Ch += R.bChargedAtSound; St += R.Stalks > 0; Re += R.Retreats > 0; Do += R.Doused; Mo += R.Moods; if (R.bAttacked) { Quick += R.First < 45; Late += R.First > 120; } }
		std::printf("  %-24s stalked %3d%%   attacked %3d%% (%d%% inside 45 s, %d%% after two minutes)   backed off %d%%   lamps put out %d   moods %.1f\n", K.Name, St * 100 / Goes, A * 100 / Goes, Quick * 100 / Goes, Late * 100 / Goes, Re * 100 / Goes, Do, Mo / Goes); EXPECT(Ch == 0, "charged at a sound %d times", Ch); Soon[c] = float(Quick) / Goes; Rate[c++] = float(A) / Goes;
	}
	EXPECT(Rate[2] < Rate[0] - .15f, "creeping must be safer than walking"); EXPECT(Rate[0] > .3f && Soon[0] < .45f, "walking should be risky but not instant death: %.2f", Soon[0]); EXPECT(Soon[3] > Soon[0] + .15f, "sprinting must be worse"); EXPECT(Rate[1] < 1, "lantern");
	std::printf("%d checks, %d failed\n", Count, Fails); return Fails != 0;
}
