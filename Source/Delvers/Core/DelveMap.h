#pragma once
// The Tilted Cathedral, as data. Plain C++ with no Unreal includes, so the same level can be
// tested, rendered (Sim/) and exported to an editable Unreal level (Content/Python/build_level.py).
// Units are centimetres, X is north, Z is up, rotations are Unreal's pitch/yaw/roll in degrees.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <queue>
#include <vector>

namespace Delve
{
constexpr float Pi = 3.14159265f;
struct V3
{
	float X = 0, Y = 0, Z = 0;
	V3 operator+(V3 B) const { return {X + B.X, Y + B.Y, Z + B.Z}; }
	V3 operator-(V3 B) const { return {X - B.X, Y - B.Y, Z - B.Z}; }
	V3 operator*(float S) const { return {X * S, Y * S, Z * S}; }
};
inline float Dot(V3 A, V3 B) { return A.X * B.X + A.Y * B.Y + A.Z * B.Z; }
inline float Len(V3 A) { return std::sqrt(Dot(A, A)); }
inline float Len2D(V3 A) { return std::sqrt(A.X * A.X + A.Y * A.Y); }

enum class EShape : uint8_t { Box, Cylinder, Sphere };
enum class EMat : uint8_t { Stone, DarkStone, Wood, Iron, Brass, Marble, Cloth, Wax, Flesh, FleshGlow, Flame, Glass, Water, Slot, Count };
struct FMatInfo { const char* Name; V3 Tint; float Rough, Metal, Glow; };
inline const FMatInfo& MatInfo(EMat M)
{
	static const FMatInfo T[] = {
		{"Stone", {.20f, .165f, .125f}, .42f, 0, 0}, {"DarkStone", {.085f, .075f, .065f}, .22f, 0, 0},
		{"Wood", {.10f, .055f, .028f}, .6f, 0, 0}, {"Iron", {.09f, .075f, .065f}, .4f, .8f, 0},
		{"Brass", {.42f, .24f, .09f}, .35f, .9f, 0}, {"Marble", {.34f, .33f, .30f}, .4f, 0, 0},
		{"Cloth", {.20f, .018f, .016f}, .9f, 0, 0}, {"Wax", {.70f, .60f, .42f}, .5f, 0, .15f},
		{"Flesh", {.17f, .028f, .032f}, .18f, 0, 0}, {"FleshGlow", {1.f, .10f, .07f}, .3f, 0, 2.2f},
		{"Flame", {1.f, .48f, .12f}, 1, 0, 14.f}, {"Glass", {.20f, .50f, 1.f}, .3f, 0, 2.4f},
		{"Water", {.012f, .014f, .016f}, .04f, 0, 0}, {"Slot", {.30f, .10f, .26f}, .8f, 0, 0}};
	return T[static_cast<int>(M)];
}
// Shell: walls, floors, stairs. Rebuilt every time. Structure: arches, columns, rails. Also rebuilt.
// Slot: a stand-in for the artist to replace. Created once, then never touched again.
enum class EGroup : uint8_t { Shell, Structure, Slot };
struct FProp { EShape Shape; EMat Mat; V3 At, Size, Rot; bool bSolid; EGroup Group; const char* Name; };  // Size is the full extent
struct FLight { V3 At, Colour; float Candela, Radius; bool bFlicker, bShadow; };
enum class EThing : uint8_t { Spawn, LiftUp, LiftSump, Sample, Coin, Ammo, Tonic, Hollowed, Gunner };
struct FThing { EThing Kind; V3 At; };

constexpr float Cell = 300.f, Step = 150.f; // grid square, and height of one level
enum class ETile : uint8_t { Wall, Floor, Stair };
struct FTile { ETile Kind = ETile::Wall; int Level = 0, Ceil = 0, DX = 0, DY = 0; bool bWater = false, bBlocked = false; };

struct FMap
{
	static constexpr int W = 42, H = 52;
	FTile T[W][H];
	std::vector<FProp> Props;
	std::vector<FLight> Lights;
	std::vector<FThing> Things;

	FMap() { Carve(); Shell(); Merge(); Dress(); Street(); Place(); }

	bool In(int X, int Y) const { return X >= 0 && Y >= 0 && X < W && Y < H; }
	bool Open(int X, int Y) const { return In(X, Y) && T[X][Y].Kind != ETile::Wall; }
	bool Walk(int X, int Y) const { return Open(X, Y) && !T[X][Y].bBlocked; }
	V3 Centre(int X, int Y) const
	{
		const FTile& C = T[X][Y];
		return {(X + .5f) * Cell, (Y + .5f) * Cell, (C.Level + (C.Kind == ETile::Stair ? .5f : 0.f)) * Step};
	}
	void ToTile(V3 P, int& X, int& Y) const
	{
		X = std::clamp(static_cast<int>(P.X / Cell), 0, W - 1); Y = std::clamp(static_cast<int>(P.Y / Cell), 0, H - 1);
	}
	// Height of the edge of a tile when leaving it towards (DX,DY); -99 if that side is not usable.
	int EdgeLevel(int X, int Y, int DX, int DY) const
	{
		const FTile& C = T[X][Y];
		if (C.Kind == ETile::Floor) { return C.Level; }
		if (DX == C.DX && DY == C.DY) { return C.Level + 1; }
		if (DX == -C.DX && DY == -C.DY) { return C.Level; }
		return -99;
	}
	bool Linked(int X, int Y, int DX, int DY) const
	{
		if (!Walk(X, Y) || !Walk(X + DX, Y + DY)) { return false; }
		const FTile &A = T[X][Y], &B = T[X + DX][Y + DY];
		if (A.Kind == ETile::Stair && B.Kind == ETile::Stair && A.Level == B.Level && A.DX == B.DX && A.DY == B.DY) { return true; }
		const int E = EdgeLevel(X, Y, DX, DY);
		return E != -99 && E == EdgeLevel(X + DX, Y + DY, -DX, -DY);
	}
	bool InWater(V3 P) const { int X, Y; ToTile(P, X, Y); return Open(X, Y) && T[X][Y].bWater && P.Z < T[X][Y].Level * Step + 200; }

	// Breadth-first over walkable tiles. Returns waypoints after the start; empty if unreachable.
	std::vector<V3> Path(V3 From, V3 To) const
	{
		int SX, SY, GX, GY; ToTile(From, SX, SY); ToTile(To, GX, GY);
		std::vector<V3> Out;
		if (!Walk(SX, SY) || !Walk(GX, GY)) { return Out; }
		std::vector<int> Prev(W * H, -1); std::queue<int> Q; const int Start = SX * H + SY, Goal = GX * H + GY;
		Prev[Start] = Start; Q.push(Start);
		static const int D[4][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
		while (!Q.empty() && Prev[Goal] < 0)
		{
			const int C = Q.front(); Q.pop();
			for (auto& S : D)
			{
				if (!Linked(C / H, C % H, S[0], S[1])) { continue; }
				const int N = (C / H + S[0]) * H + C % H + S[1];
				if (Prev[N] < 0) { Prev[N] = C; Q.push(N); }
			}
		}
		if (Prev[Goal] < 0) { return Out; }
		Out.push_back(To);
		for (int C = Prev[Goal]; C != Start && Goal != Start; C = Prev[C]) { Out.push_back(Centre(C / H, C % H)); }
		std::reverse(Out.begin(), Out.end());
		return Out;
	}

private:
	static uint32_t Hash(int A, int B) { uint32_t N = A * 374761393u + B * 668265263u; N = (N ^ (N >> 13)) * 1274126177u; return N ^ (N >> 16); }
	static float Rnd(int A, int B) { return (Hash(A, B) % 10000) / 10000.f; }
	void Room(int X0, int Y0, int X1, int Y1, int Level, int Ceil, bool bWater = false)
	{
		for (int X = X0; X <= X1; ++X) for (int Y = Y0; Y <= Y1; ++Y) { FTile& C = T[X][Y]; C = FTile(); C.Kind = ETile::Floor; C.Level = Level; C.Ceil = Ceil; C.bWater = bWater; }
	}
	void Stairs(int X0, int Y0, int X1, int Y1, int Level, int DX, int DY, int Ceil) // (DX,DY) points uphill
	{
		for (int X = X0; X <= X1; ++X) for (int Y = Y0; Y <= Y1; ++Y) { FTile& C = T[X][Y]; C = FTile(); C.Kind = ETile::Stair; C.Level = Level; C.DX = DX; C.DY = DY; C.Ceil = Ceil; }
	}
	void Carve()
	{
		const int High = 19;
		Room(3, 18, 5, 21, 6, 10);                      // delvers' lift
		Room(6, 18, 12, 21, 6, 9);                      // shrine passage
		Room(13, 15, 15, 24, 6, High);                  // west balcony
		Room(16, 15, 32, 24, 2, High);                  // nave
		for (int i = 0; i < 4; ++i) { Stairs(16 + i, 18, 16 + i, 21, 5 - i, -1, 0, High); }
		Room(16, 12, 32, 14, 2, 8);                     // north aisle
		Room(33, 16, 36, 22, 4, High);                  // dais under the rose window
		Room(33, 15, 36, 15, 4, High);
		Stairs(31, 17, 31, 21, 2, 1, 0, High); Stairs(32, 17, 32, 21, 3, 1, 0, High);
		Stairs(34, 23, 35, 23, 4, 0, 1, High); Stairs(34, 24, 35, 24, 5, 0, 1, High);
		Room(13, 25, 36, 27, 6, High);                  // south gallery, 6 m above the nave
		Room(29, 28, 30, 28, 6, 9); Room(26, 29, 33, 32, 6, 10); // sacristy
		Stairs(23, 11, 25, 11, 1, 0, 1, 8); Stairs(23, 10, 25, 10, 0, 0, 1, 8);
		Room(18, 2, 34, 9, 0, 9, true);                 // lower choir, flooded
		Room(10, 4, 17, 6, 0, 3, true);                 // sump tunnel
		Room(6, 3, 9, 7, 0, 7);                         // sump lift
		Room(9, 22, 10, 35, 6, 9);                      // back lane
		Room(5, 36, 32, 43, 6, 19);                     // Lantern Row
		Room(30, 33, 32, 35, 6, 9);                     // alley to the sacristy
		Room(10, 45, 16, 48, 6, 9); Room(11, 44, 11, 44, 6, 8); Room(15, 44, 15, 44, 6, 8); // Crow and Lantern
		Room(20, 44, 28, 47, 9, 16);                    // terrace over the street
		for (int i = 0; i < 3; ++i) { Stairs(17 + i, 45, 17 + i, 46, 6 + i, 1, 0, 16); } Room(16, 45, 16, 46, 6, 9);
		for (int X = 26; X <= 28; ++X) for (int Y = 15; Y <= 16; ++Y) { T[X][Y].bBlocked = true; } // the saint
		for (int X = 29; X <= 31; ++X) for (int Y = 3; Y <= 5; ++Y) { T[X][Y].bBlocked = true; }   // the growth
	}

	EGroup Group = EGroup::Shell; const char* Name = "Tile";
	void Add(EShape S, EMat M, V3 At, V3 Size, V3 Rot = {}, bool bSolid = false) { Props.push_back({S, M, At, Size, Rot, bSolid, Group, Name}); }
	void Slot(const char* N, EShape S, V3 Foot, V3 Size, V3 Rot = {}, bool bSolid = true) { Props.push_back({S, EMat::Slot, Foot + V3{0, 0, Size.Z / 2}, Size, Rot, bSolid, EGroup::Slot, N}); }
	void SlotBeam(const char* N, V3 A, V3 B, float Thick) { const V3 D = B - A; Props.push_back({EShape::Cylinder, EMat::Slot, (A + B) * .5f, {Thick, Thick, Len(D)}, {std::atan2(D.Z, Len2D(D)) * 180 / Pi - 90, std::atan2(D.Y, D.X) * 180 / Pi, 0}, false, EGroup::Slot, N}); }
	// Joins neighbouring shell tiles of the same height into long pieces, so there are far fewer to handle in the editor.
	void Merge()
	{
		auto Same = [](float A, float B) { return std::fabs(A - B) < .5f; };
		for (int Axis = 0; Axis < 2; ++Axis)
		{
			auto A0 = [&](V3 V) { return Axis ? V.Y : V.X; }; auto A1 = [&](V3 V) { return Axis ? V.X : V.Y; };
			std::stable_sort(Props.begin(), Props.end(), [&](const FProp& P, const FProp& Q) {
				const float K[][2] = {{(float)P.Mat, (float)Q.Mat}, {P.At.Z, Q.At.Z}, {P.Size.Z, Q.Size.Z}, {A1(P.At), A1(Q.At)}, {A0(P.At), A0(Q.At)}};
				for (auto& k : K) { if (k[0] != k[1]) { return k[0] < k[1]; } } return false; });
			std::vector<FProp> Out;
			for (const FProp& P : Props)
			{
				if (!Out.empty())
				{
					FProp& L = Out.back();
					if (L.Mat == P.Mat && Len(L.Rot) + Len(P.Rot) == 0 && Same(L.At.Z, P.At.Z) && Same(L.Size.Z, P.Size.Z) && Same(A1(L.At), A1(P.At)) && Same(A1(L.Size), A1(P.Size)) && L.bSolid == P.bSolid && Same(A0(L.At) + A0(L.Size) / 2, A0(P.At) - A0(P.Size) / 2))
					{
						const float Lo = A0(L.At) - A0(L.Size) / 2, Hi = A0(P.At) + A0(P.Size) / 2;
						if (Axis) { L.At.Y = (Lo + Hi) / 2; L.Size.Y = Hi - Lo; } else { L.At.X = (Lo + Hi) / 2; L.Size.X = Hi - Lo; }
						continue;
					}
				}
				Out.push_back(P);
			}
			Props.swap(Out);
		}
		for (FProp& P : Props) { P.Name = P.Mat == EMat::Water ? "Water" : P.Mat == EMat::Iron ? "Rail" : P.Mat == EMat::DarkStone ? "Floor" : "Wall"; }
		Group = EGroup::Structure; Name = "Stone";
	}
	void Box(EMat M, V3 At, V3 Size, V3 Rot = {}, bool bSolid = false) { Add(EShape::Box, M, At, Size, Rot, bSolid); }
	void Beam(EMat M, V3 A, V3 B, float Thick, EShape S = EShape::Box)
	{
		const V3 D = B - A;
		Add(S, M, (A + B) * .5f, {Thick, Thick, Len(D)}, {std::atan2(D.Z, Len2D(D)) * 180 / Pi - 90, std::atan2(D.Y, D.X) * 180 / Pi, 0});
	}
	void Light(V3 At, V3 Colour, float Cd, float Radius, bool bFlicker, bool bShadow) { Lights.push_back({At, Colour, Cd, Radius, bFlicker, bShadow}); }

	void Shell()
	{
		static const int D[4][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
		for (int X = 0; X < W; ++X) for (int Y = 0; Y < H; ++Y)
		{
			const FTile& C = T[X][Y]; const float CX = (X + .5f) * Cell, CY = (Y + .5f) * Cell;
			if (C.Kind == ETile::Wall)
			{
				int Lo = 99, Hi = -99;
				for (int I = -1; I <= 1; ++I) for (int J = -1; J <= 1; ++J) if (Open(X + I, Y + J)) { Lo = std::min(Lo, T[X + I][Y + J].Level); Hi = std::max(Hi, T[X + I][Y + J].Ceil); }
				if (Hi < 0) { continue; }
				const float B = Lo * Step - 80, Top = Hi * Step + 60;
				Box(EMat::Stone, {CX, CY, (B + Top) / 2}, {Cell, Cell, Top - B}, {}, true);
				continue;
			}
			int Low = C.Level, High = C.Ceil;
			for (auto& S : D) if (Open(X + S[0], Y + S[1])) { Low = std::min(Low, T[X + S[0]][Y + S[1]].Level); High = std::max(High, T[X + S[0]][Y + S[1]].Ceil); }
			const float Under = Low * Step - 80;
			if (C.Kind == ETile::Floor) { const float Top = C.Level * Step; Box(EMat::DarkStone, {CX, CY, (Top + Under) / 2}, {Cell, Cell, Top - Under}, {}, true); }
			else for (int i = 0; i < 5; ++i)
			{
				const float Top = C.Level * Step + (i + 1) * 30, Off = -120.f + i * 60;
				Box(EMat::DarkStone, {CX + C.DX * Off, CY + C.DY * Off, (Top + Under) / 2}, {C.DX ? 60.f : Cell, C.DY ? 60.f : Cell, Top - Under}, {}, true);
			}
			const float CB = C.Ceil * Step, CT = High * Step + 60;
			Box(EMat::Stone, {CX, CY, (CB + CT) / 2}, {Cell, Cell, CT - CB}, {}, true);
			if (C.bWater) { Box(EMat::Water, {CX, CY, C.Level * Step + 22}, {Cell, Cell, 2}); }
			// Railings where the drop is serious. One in six is broken: that is the shortcut down.
			for (auto& S : D)
			{
				const int NX = X + S[0], NY = Y + S[1];
				if (!Open(NX, NY) || Linked(X, Y, S[0], S[1]) || T[NX][NY].bBlocked || C.Kind != ETile::Floor || C.Level - T[NX][NY].Level < 2) { continue; }
				const float EX = CX + S[0] * 140.f, EY = CY + S[1] * 140.f, F = C.Level * Step; const bool bAlongX = S[1] != 0;
				if (Hash(X, Y + 7) % 6 == 0) { Box(EMat::Iron, {EX, EY, F + 40}, {9, 9, 80}, {14, 0, 9}); continue; }
				for (int i = -2; i <= 2; ++i) { Box(EMat::Iron, {EX + (bAlongX ? i * 60 : 0), EY + (bAlongX ? 0 : i * 60), F + 55}, {i ? 5.f : 10.f, i ? 5.f : 10.f, i ? 100.f : 125.f}); }
				Box(EMat::Iron, {EX, EY, F + 108}, {bAlongX ? Cell : 9, bAlongX ? 9 : Cell, 9}, {}, true);
				Box(EMat::Iron, {EX, EY, F + 55}, {bAlongX ? Cell : 5, bAlongX ? 5 : Cell, 5}, {}, true);
			}
		}
	}

	// Round arch in the vertical plane along X (or Y), springing from height Z.
	void Arch(V3 Mid, float Span, float Depth, float Thick, bool bAlongX, EMat M = EMat::Stone)
	{
		const int N = 11; const float R = Span / 2 + Thick / 2;
		for (int i = 0; i < N; ++i)
		{
			const float A = Pi * (i + .5f) / N, S = std::cos(A) * R, U = std::sin(A) * R, Pitch = 90 + A * 180 / Pi, L = Pi * (R + Thick / 2) / N + 3;
			Box(M, {Mid.X + (bAlongX ? S : 0), Mid.Y + (bAlongX ? 0 : S), Mid.Z + U}, {L, Depth * (i == N / 2 ? 1.18f : 1), Thick * (i == N / 2 ? 1.3f : (i % 2 ? 1.f : .9f))}, {Pitch, bAlongX ? 0.f : 90.f, 0});
		}
	}
	void Column(V3 Foot, float Tall, float Wide)
	{
		Box(EMat::Stone, Foot + V3{0, 0, 35}, {Wide * 1.55f, Wide * 1.55f, 70}, {}, true);
		Add(EShape::Cylinder, EMat::Stone, Foot + V3{0, 0, Tall / 2}, {Wide, Wide, Tall}, {}, true);
		for (int i = 0; i < 4; ++i) { const float A = Pi / 4 + i * Pi / 2; Add(EShape::Cylinder, EMat::Stone, Foot + V3{std::cos(A) * Wide * .45f, std::sin(A) * Wide * .45f, Tall / 2}, {Wide * .34f, Wide * .34f, Tall}); }
		Box(EMat::Stone, Foot + V3{0, 0, Tall - 25}, {Wide * 1.5f, Wide * 1.5f, 50});
	}
	void Torch(V3 At, float DX, float DY) // At is on the wall, (DX,DY) points into the room
	{
		const V3 Head = At + V3{DX, DY, 0} * 45;
		Slot("Torch", EShape::Cylinder, Head + V3{0, 0, -30}, {22, 22, 90}, {}, false);
		Light(Head + V3{DX, DY, 0} * 25 + V3{0, 0, 85}, {1.f, .50f, .18f}, 75, 1700, true, true);
	}
	void Candles(V3 At, float Cd = 9) { Slot("Candles", EShape::Box, At, {30, 70, 25}, {}, false); Light(At + V3{0, 0, 60}, {1.f, .55f, .22f}, Cd, 650, true, false); }
	void Lamp(V3 Foot, float DX, float DY) // gas lamp post with an arm over the street
	{
		Slot("GasLamp", EShape::Cylinder, Foot, {16, 16, 420}); const V3 Head = Foot + V3{DX * 110, DY * 110, 330};
		Slot("GasLampHead", EShape::Box, Head, {45, 45, 70}, {}, false); Light(Head + V3{0, 0, 35}, {1.f, .62f, .28f}, 190, 2400, false, true);
	}
	void Banner(V3 Top, float Wide, float Tall, bool bOnXWall) { Slot("Banner", EShape::Box, Top - V3{0, 0, Tall}, {bOnXWall ? 6 : Wide, bOnXWall ? Wide : 6, Tall}, {}, false); }
	void Pipe(V3 A, V3 B, float Thick) { Name = "Pipe"; Beam(EMat::Iron, A, B, Thick, EShape::Cylinder); Name = "Stone"; }
	void Growth(std::vector<V3> P, float Thick) { for (size_t i = 1; i < P.size(); ++i) { SlotBeam("Growth", P[i - 1], P[i], Thick * (1.f - .12f * i)); } }

	void Dress()
	{
		const float Nave = 2 * Step, Gal = 6 * Step, Dais = 4 * Step, Roof = 19 * Step;
		const float NY = 15 * Cell, SY = 25 * Cell;
		// Arcades. North: open arches into the aisle. South: blind arches under the gallery, open arcade above.
		Name = "Arcade";
		for (int X = 16; X <= 31; X += 3)
		{
			const float PX = X * Cell;
			Column({PX, NY, Nave}, 560, 95); Column({PX, SY - 20, Nave}, 480, 70); Column({PX, SY + 10, Gal}, 820, 62);
			if (X < 31)
			{
				const float M = PX + 1.5f * Cell;
				Arch({M, NY, Nave + 560}, 800, 110, 80, true); Arch({M, SY - 12, Nave + 330}, 740, 60, 55, true); Arch({M, SY + 10, Gal + 820}, 830, 80, 60, true);
			}
			Beam(EMat::Stone, {PX, NY, Roof - 900}, {PX, (NY + SY) / 2, Roof - 60}, 85); Beam(EMat::Stone, {PX, SY, Roof - 900}, {PX, (NY + SY) / 2, Roof - 60}, 85);
			Box(EMat::Stone, {PX, NY - 10, Nave + 1400}, {110, 90, 1500});
		}
		// Shrine passage
		Name = "PassageRib"; for (int X = 6; X <= 13; X += 2) { Arch({X * Cell, 20 * Cell, Gal + 60}, 1120, 70, 70, false); }
		Slot("Shrine", EShape::Box, {9 * Cell, 18 * Cell + 45, Gal}, {260, 90, 330}); Candles({8.6f * Cell, 18 * Cell + 110, Gal}, 14); Candles({9.4f * Cell, 18 * Cell + 110, Gal}, 14);
		Banner({7.4f * Cell, 18 * Cell + 8, Gal + 380}, 110, 270, false);
		Torch({10.6f * Cell, 18 * Cell, Gal + 190}, 0, 1); Torch({6.8f * Cell, 22 * Cell, Gal + 190}, 0, -1);
		Torch({13 * Cell, 17 * Cell, Gal + 200}, 1, 0); Torch({13 * Cell, 23 * Cell, Gal + 200}, 1, 0);
		for (int X : {20, 26}) { Torch({(X + .5f) * Cell, SY - 5, Nave + 220}, 0, -1); }
		for (int X : {17, 21, 29}) { Torch({X * Cell, 12 * Cell, Nave + 210}, 0, 1); }
		for (int X : {18, 24}) { Torch({X * Cell, 28 * Cell, Gal + 200}, 0, -1); } Torch({28.2f * Cell, 28 * Cell, Gal + 200}, 0, -1);
		Torch({26 * Cell, 30.5f * Cell, Gal + 200}, 1, 0); Torch({34 * Cell, 30.5f * Cell, Gal + 200}, -1, 0);
		Torch({21 * Cell, 10 * Cell, 200}, 0, -1); Torch({14 * Cell, 4 * Cell, 190}, 0, 1); Torch({7.5f * Cell, 8 * Cell, 200}, 0, -1);

		// East wall: rose window and lancets as plain openings, lit cold from behind
		{
			const float WX = 37 * Cell; const V3 C{WX - 4, 19.5f * Cell, Dais + 1330};
			Props.push_back({EShape::Cylinder, EMat::Glass, C, {860, 860, 6}, {90, 0, 0}, false, EGroup::Slot, "RoseWindow"});
			for (int i = -2; i <= 2; ++i) { const float Tall = 640.f - 60 * std::abs(i); Props.push_back({EShape::Box, EMat::Glass, {WX - 4, C.Y + i * 175, Dais + 150 + Tall / 2}, {6, 120, Tall}, {}, false, EGroup::Slot, "Lancet"}); }
			Light({WX - 200, C.Y, C.Z - 50}, {.25f, .52f, 1.f}, 900, 5200, false, true); Light({WX - 160, C.Y, Dais + 420}, {.25f, .52f, 1.f}, 260, 2600, false, true);
			Slot("Altar", EShape::Box, {35 * Cell, C.Y, Dais}, {110, 330, 100}); Candles({35 * Cell, C.Y - 100, Dais + 100}); Candles({35 * Cell, C.Y + 100, Dais + 100});
		}
		Light({22 * Cell, 19 * Cell, Roof - 350}, {.28f, .45f, .72f}, 330, 4200, false, false);

		// The drowned saint: about 14 m of statue goes here, facing south into the nave
		Slot("SaintBody", EShape::Box, {27.5f * Cell, 16 * Cell, Nave}, {860, 560, 760}); Slot("SaintHead", EShape::Sphere, {27.5f * Cell, 16.1f * Cell, Nave + 780}, {380, 420, 560}, {0, 0, 10});
		Light({26 * Cell, 18.4f * Cell, Nave + 340}, {1.f, .52f, .22f}, 150, 1900, true, true); Light({28.6f * Cell, 17.9f * Cell, Nave + 1250}, {.45f, .60f, .85f}, 90, 1500, false, false);

		// The growth: guide lines for where the flesh runs
		Growth({{33 * Cell, 24.6f * Cell, Roof - 150}, {28 * Cell, 22 * Cell, Roof - 650}, {22 * Cell, 22 * Cell, Roof - 500}, {17 * Cell, 15.6f * Cell, Roof - 700}, {16.6f * Cell, 15.6f * Cell, Nave}}, 230);
		Growth({{30 * Cell, 15.4f * Cell, Roof - 200}, {29.4f * Cell, 17 * Cell, Nave + 1700}, {28 * Cell, 16 * Cell, Nave + 1250}}, 180); Growth({{32.4f * Cell, 15.4f * Cell, Nave + 1800}, {32.2f * Cell, 16 * Cell, Nave + 800}, {32.5f * Cell, 15.4f * Cell, Nave}}, 150);
		Light({28 * Cell, 17.5f * Cell, Roof - 750}, {1.f, .13f, .10f}, 170, 2300, false, false); Light({20 * Cell, 21 * Cell, Roof - 720}, {1.f, .13f, .10f}, 110, 1900, false, false);
		const V3 H{30.5f * Cell, 4.5f * Cell, 0};
		Slot("GrowthHeart", EShape::Sphere, H + V3{0, 0, -120}, {820, 820, 1000}); Growth({H + V3{0, 0, 500}, {25 * Cell, 5 * Cell, 1150}, {19 * Cell, 2.3f * Cell, 800}}, 200); Growth({H + V3{0, 0, 500}, {33 * Cell, 8 * Cell, 900}, {34.7f * Cell, 9.6f * Cell, 0}}, 180);
		Light(H + V3{-560, 260, 420}, {1.f, .14f, .09f}, 330, 2700, false, true); Light(H + V3{-100, 600, 700}, {1.f, .16f, .10f}, 150, 2100, false, false);
		Name = "ChoirColumn"; for (int X : {19, 26, 33}) { Column({X * Cell, 6 * Cell, 0}, 1350, 110); }
		Name = "ChoirDoor"; Arch({24.5f * Cell, 11.9f * Cell, Nave + 170}, 860, 90, 70, true); Candles({23.2f * Cell, 12.4f * Cell, Nave}); Candles({25.8f * Cell, 12.4f * Cell, Nave});
		Light({24.5f * Cell, 10.8f * Cell, Nave + 260}, {1.f, .2f, .12f}, 45, 1000, false, false);

		Banner({22 * Cell, SY - 6, Gal - 20}, 170, 420, false); Banner({28 * Cell, SY - 6, Gal - 20}, 170, 420, false); Banner({13 * Cell + 6, 20 * Cell, Gal + 1500}, 260, 700, true);
		for (V3 C : {V3{20 * Cell, 17.4f * Cell, Nave + 1000}, V3{23.5f * Cell, 22 * Cell, Nave + 1300}, V3{30 * Cell, 22 * Cell, Nave + 850}}) { Slot("HangingCage", EShape::Cylinder, C, {130, 130, 220}, {}, false); }
		for (int i = 0; i < 3; ++i) { const float Z = Gal + 480 + i * 60; Pipe({13 * Cell, 27.8f * Cell - i * 12, Z}, {37 * Cell, 27.8f * Cell - i * 12, Z}, 40.f - i * 9); }
		Slot("Scaffold", EShape::Box, {29.5f * Cell, 24 * Cell, Nave}, {700, 220, 1000});

		const float Cr[][4] = {{8.1f, 21.6f, 900, 100}, {11.4f, 18.4f, 900, 90}, {20.4f, 23.6f, 300, 110}, {21.5f, 16.4f, 300, 120}, {24.4f, 19.6f, 300, 130}, {18.3f, 12.5f, 300, 100}, {30.4f, 13.6f, 300, 120}, {19.4f, 27.4f, 900, 110}, {27, 30.4f, 900, 120}, {33.4f, 32.4f, 900, 110}, {21.4f, 2.6f, 0, 130}, {27.5f, 8.4f, 0, 120}, {8.8f, 3.5f, 0, 110}};
		for (auto& C : Cr) { Slot("Crate", EShape::Box, {C[0] * Cell, C[1] * Cell, C[2]}, {C[3], C[3], C[3]}, {0, C[3] * 7, 0}); }
		const float Ba[][3] = {{17.5f, 16.4f, 300}, {17.2f, 16.7f, 300}, {31.4f, 13.5f, 300}, {24.4f, 27.5f, 900}, {30.5f, 32.5f, 900}, {6.5f, 7.5f, 0}, {34.5f, 8.5f, 0}};
		for (auto& B : Ba) { Slot("Barrel", EShape::Cylinder, {B[0] * Cell, B[1] * Cell, B[2]}, {70, 70, 100}); }
		const float Pu[][4] = {{22, 18, 900, 500}, {24.5f, 21.5f, 700, 900}, {29, 19.4f, 800, 620}, {21, 13.5f, 900, 260}, {10, 20, 700, 330}};
		Name = "Puddle"; for (auto& P : Pu) { Add(EShape::Cylinder, EMat::Water, {P[0] * Cell, P[1] * Cell, (P[0] < 13 ? Gal : Nave) + .5f}, {P[2], P[3], 2}); }
		for (V3 L : {V3{4 * Cell, 20 * Cell, Gal}, V3{7 * Cell, 5.5f * Cell, 0}})
		{
			Name = "LiftFrame"; for (int i = 0; i < 4; ++i) { const V3 P = L + V3{i & 1 ? 190.f : -190.f, i & 2 ? 190.f : -190.f, 0}; Beam(EMat::Iron, P, P + V3{0, 0, 400}, 16); }
			Box(EMat::Iron, L + V3{0, 0, 2}, {390, 390, 6}); Box(EMat::Iron, L + V3{0, 0, 400}, {400, 400, 14}); Light(L + V3{0, 0, 340}, {1.f, .72f, .40f}, 28, 900, false, false);
		}
	}

	// Lantern Row: the gaslit market street that links the lift to the sacristy.
	void Street()
	{
		const float G = 6 * Step, N = 36 * Cell, S = 44 * Cell; // ground level, north and south frontages
		Name = "StreetArch"; Arch({9.5f * Cell, 35.8f * Cell, G + 190}, 800, 110, 70, true); Arch({31.5f * Cell, 35.8f * Cell, G + 190}, 800, 110, 70, true);
		// Stone bridge across the street, with a vault you walk under
		Name = "Bridge"; Box(EMat::Stone, {24.5f * Cell, 40 * Cell, G + 900}, {360, 8 * Cell, 80}, {}, true); Arch({24.5f * Cell, 40 * Cell, G}, 1500, 340, 90, false);
		for (float X : {24.5f * Cell - 170, 24.5f * Cell + 170}) { Box(EMat::Iron, {X, 40 * Cell, G + 1040}, {8, 8 * Cell, 8}); }
		Pipe({5 * Cell, 43.4f * Cell, G + 950}, {30 * Cell, 37 * Cell, G + 800}, 110); Pipe({5 * Cell, 36.3f * Cell, G + 640}, {33 * Cell, 36.3f * Cell, G + 640}, 60);
		// Frontages: pilasters every bay, lit windows between them
		Name = "Frontage";
		for (int X = 6; X <= 30; X += 4)
		{
			Box(EMat::Stone, {X * Cell - 50, N + 22, G + 700}, {70, 44, 1400}); if (X > 16 || X < 9) { Box(EMat::Stone, {X * Cell + 60, S - 22, G + 1000}, {70, 44, 900}); }
			if (X != 10 && X != 30) { Props.push_back({EShape::Box, EMat::Flame, {(X + 1.8f) * Cell, N + 3, G + 620}, {120, 6, 220}, {}, false, EGroup::Slot, "LitWindow"}); Light({(X + 1.8f) * Cell, N + 110, G + 700}, {1.f, .50f, .18f}, 55, 1300, false, false); }
		}
		Box(EMat::Stone, {18 * Cell, N + 30, G + 450}, {24 * Cell, 60, 40});
		// Crow and Lantern: a pub you can fight through, with two doors
		Slot("ShopSign", EShape::Box, {13 * Cell, S - 40, G + 330}, {700, 20, 90}, {}, false); Slot("Awning", EShape::Box, {13 * Cell, S - 130, G + 285}, {1500, 240, 14}, {0, 0, -14}, false);
		Slot("BarCounter", EShape::Box, {13.4f * Cell, 47.8f * Cell, G}, {620, 80, 110}); Slot("Table", EShape::Box, {11 * Cell, 46.3f * Cell, G}, {160, 100, 80}); Candles({11 * Cell, 46.3f * Cell, G + 80}, 16);
		Slot("HangingLamp", EShape::Cylinder, {13.5f * Cell, 46.4f * Cell, G + 290}, {70, 70, 40}, {}, false); Light({13.5f * Cell, 46.4f * Cell, G + 270}, {1.f, .62f, .30f}, 70, 1500, false, true);
		Lamp({8 * Cell, 43.6f * Cell, G}, 0, -1); Lamp({18.5f * Cell, 36.5f * Cell, G}, 0, 1); Lamp({28 * Cell, 43.6f * Cell, G}, 0, -1); Lamp({22 * Cell, 46.4f * Cell, 9 * Step}, 0, -1);
		// Cover for a gunfight down the length of it
		Slot("BrokenWall", EShape::Box, {11.6f * Cell, 41.2f * Cell, G}, {60, 420, 130}); Slot("BrokenWall", EShape::Box, {20.6f * Cell, 38.4f * Cell, G}, {60, 380, 120});
		Slot("Cart", EShape::Box, {16.2f * Cell, 39.4f * Cell, G}, {330, 160, 190}, {0, 24, 0}); Slot("Wagon", EShape::Box, {27.4f * Cell, 38 * Cell, G}, {420, 200, 290}, {0, -12, 0});
		const float Cr[][3] = {{14, 37.4f, 110}, {14.4f, 37.7f, 80}, {19.4f, 42.4f, 120}, {23.4f, 41.4f, 130}, {23.6f, 41.9f, 100}, {29.6f, 42.4f, 120}, {7.4f, 37.5f, 110}};
		for (auto& C : Cr) { Slot("Crate", EShape::Box, {C[0] * Cell, C[1] * Cell, G}, {C[2], C[2], C[2]}, {0, C[2] * 5, 0}); }
		for (V3 B : {V3{23, 40.8f, 0}, V3{23.2f, 40.4f, 0}, V3{17.6f, 43.5f, 0}, V3{30.6f, 37.4f, 0}}) { Slot("Barrel", EShape::Cylinder, {B.X * Cell, B.Y * Cell, G}, {70, 70, 100}); }
		Growth({{32.8f * Cell, 43.6f * Cell, G}, {32.4f * Cell, 43 * Cell, G + 700}, {31 * Cell, 41 * Cell, G + 1300}, {27 * Cell, 38 * Cell, G + 1700}}, 220); Slot("GrowthMass", EShape::Sphere, {32.7f * Cell, 43.5f * Cell, G - 80}, {500, 420, 420});
		Light({31.4f * Cell, 42 * Cell, G + 420}, {1.f, .13f, .09f}, 120, 1700, false, true); Light({17 * Cell, 40 * Cell, G + 1500}, {.42f, .47f, .55f}, 90, 3600, false, false); Light({20.5f * Cell, 47 * Cell, 9 * Step + 200}, {1.f, .6f, .3f}, 14, 700, false, false);
		Name = "Puddle"; for (V3 P : {V3{13, 39.5f, 700}, V3{19, 40.5f, 900}, V3{26, 40.6f, 600}}) { Add(EShape::Cylinder, EMat::Water, {P.X * Cell, P.Y * Cell, G + .5f}, {P.Z, P.Z * .6f, 2}); }
		Torch({9 * Cell, 27 * Cell, G + 200}, 1, 0); Torch({33 * Cell, 34.5f * Cell, G + 200}, -1, 0); Torch({9 * Cell, 32 * Cell, G + 200}, 1, 0);
	}

	void Put(EThing K, int X, int Y) { Things.push_back({K, Centre(X, Y)}); }
	void Place()
	{
		Put(EThing::Spawn, 6, 19); Put(EThing::Spawn, 6, 20); Things.push_back({EThing::LiftUp, {4 * Cell, 20 * Cell, 6 * Step}}); Things.push_back({EThing::LiftSump, {7 * Cell, 5.5f * Cell, 0}});
		Put(EThing::Sample, 28, 5);
		const int Co[][2] = {{14, 46}, {25, 46}, {31, 38}, {6, 42}, {12, 18}, {21, 24}, {17, 13}, {36, 17}, {36, 21}, {18, 26}, {33, 26}, {27, 32}, {33, 30}, {34, 3}, {19, 8}, {8, 3}}; for (auto& C : Co) { Put(EThing::Coin, C[0], C[1]); }
		const int Am[][2] = {{12, 46}, {21, 47}, {11, 21}, {30, 12}, {23, 26}, {29, 32}, {20, 3}}; for (auto& C : Am) { Put(EThing::Ammo, C[0], C[1]); }
		const int To[][2] = {{27, 47}, {32, 13}, {31, 30}, {33, 8}}; for (auto& C : To) { Put(EThing::Tonic, C[0], C[1]); }
		const int Ho[][2] = {{22, 18}, {28, 21}, {20, 13}, {30, 14}, {26, 26}, {29, 31}, {22, 6}, {25, 4}, {32, 8}, {13, 5}, {10, 30}, {30, 40}}; for (auto& C : Ho) { Put(EThing::Hollowed, C[0], C[1]); }
		const int Gu[][2] = {{21, 39}, {24, 42}, {25, 45}, {29, 37}, {35, 18}, {23, 26}}; for (auto& C : Gu) { Put(EThing::Gunner, C[0], C[1]); }
	}
};
}
