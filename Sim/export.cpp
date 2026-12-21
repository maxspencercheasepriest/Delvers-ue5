// Writes the level as tab-separated text for Content/Python/build_level.py.
#include "../Prototype/Source/Delvers/Core/DelveMap.h"
#include <cstdio>
#include <memory>
using namespace Delve;
int main()
{
	auto M = std::make_unique<FMap>(); static const char* S[] = {"Cube", "Cylinder", "Sphere"}; static const char* G[] = {"Shell", "Structure", "Slot"};
	for (int i = 0; i < int(EMat::Count); ++i) { auto& I = MatInfo(EMat(i)); std::printf("mat\t%s\t%g\t%g\t%g\t%g\t%g\t%g\n", I.Name, I.Tint.X, I.Tint.Y, I.Tint.Z, I.Rough, I.Metal, I.Glow); }
	for (auto& P : M->Props) std::printf("prop\t%s\t%s\t%s\t%s\t%d\t%.1f\t%.1f\t%.1f\t%.1f\t%.1f\t%.1f\t%.2f\t%.2f\t%.2f\n", G[int(P.Group)], P.Name, S[int(P.Shape)], MatInfo(P.Mat).Name, P.bSolid, P.At.X, P.At.Y, P.At.Z, P.Size.X, P.Size.Y, P.Size.Z, P.Rot.X, P.Rot.Y, P.Rot.Z);
	for (auto& L : M->Lights) std::printf("light\t%.1f\t%.1f\t%.1f\t%g\t%g\t%g\t%g\t%g\t%d\t%d\n", L.At.X, L.At.Y, L.At.Z, L.Colour.X, L.Colour.Y, L.Colour.Z, L.Candela, L.Radius, L.bFlicker, L.bShadow);
	static const char* K[] = {"SPAWN", "LIFT_UP", "LIFT_SUMP", "SAMPLE", "COIN", "AMMO", "TONIC", "HOLLOWED", "GUNNER"};
	for (auto& T : M->Things) std::printf("thing\t%s\t%.1f\t%.1f\t%.1f\n", K[int(T.Kind)], T.At.X, T.At.Y, T.At.Z);
}
