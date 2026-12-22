#pragma once
// What people left behind, and who on the surface wants it back. Plain C++, tested by Sim/tests.cpp.
#include <random>
#include <string>
#include <vector>

namespace Delve
{
enum class EPlace : unsigned char { Homes, Pub, Shops, Works, Pit, Cathedral, Graveyard, Canal, Count };
enum class EWho : unsigned char { LastLight, Apothecary, Assay, Outfitter, Gunsmith, Company, Families, Church, Count };
inline const char* WhoName(EWho W) { static const char* N[] = {"The Last Light", "The apothecary", "The Assay Office", "Rope & Lantern", "Crowther & Vale", "The Company", "A family on Station Road", "The parish"}; return N[int(W)]; }
constexpr unsigned At(EPlace P) { return 1u << int(P); }
struct FLoot { const char *Name, *Many; int Worth; float Weight, Rattle; unsigned Where; EWho Wants; int Renown; const char* Why; }; // Worth in shillings, Weight in pack spaces, Rattle adds metres to your footsteps
constexpr int NumLoot = 34;
inline const FLoot& Loot(int i)
{
	constexpr unsigned Home = At(EPlace::Homes), Pub = At(EPlace::Pub), Shop = At(EPlace::Shops), Works = At(EPlace::Works), Pit = At(EPlace::Pit), Cath = At(EPlace::Cathedral), Grave = At(EPlace::Graveyard), Canal = At(EPlace::Canal);
	static const FLoot T[NumLoot] = {
		// food and drink: light on money, always wanted
		{"tin of beef", "tins of beef", 4, .5f, .4f, Home | Pub | Shop, EWho::LastLight, 0, "the kitchen is down to turnips"},
		{"bottle of brandy", "bottles of brandy", 12, .5f, .9f, Home | Pub, EWho::LastLight, 0, "nobody up here makes it like they did"},
		{"tin of tea", "tins of tea", 9, .25f, .2f, Home | Shop, EWho::LastLight, 0, "sealed before the city was"},
		{"sack of flour", "sacks of flour", 7, 2, 0, Shop | Pub, EWho::LastLight, 0, "there is a baker with no bread"},
		{"jar of honey", "jars of honey", 10, .5f, .5f, Home | Shop, EWho::Apothecary, 0, "it never spoils and it heals"},
		{"bag of salt", "bags of salt", 6, 1, 0, Home | Pub | Shop, EWho::LastLight, 0, "for the winter meat"},
		// medicine
		{"bottle of laudanum", "bottles of laudanum", 14, .25f, .5f, Home | Shop, EWho::Apothecary, 0, "there are people who cannot sleep"},
		{"roll of clean bandage", "rolls of clean bandage", 5, .25f, 0, Home | Shop | Cath, EWho::Apothecary, 0, "the last team came back in pieces"},
		{"surgeon's case", "surgeon's cases", 45, 1.5f, .8f, Shop | Cath, EWho::Apothecary, 1, "the instruments are better than ours"},
		// valuables
		{"wedding ring", "wedding rings", 20, .1f, 0, Home | Grave, EWho::Families, 0, "it was her mother's"},
		{"pocket watch", "pocket watches", 24, .1f, .3f, Home | Pub | Works, EWho::Families, 0, "his name is inside the lid"},
		{"string of pearls", "strings of pearls", 60, .1f, .1f, Home | Cath, EWho::Families, 1, "she had to leave them on the dresser"},
		{"silver spoon", "silver spoons", 8, .1f, .5f, Home | Pub, EWho::Assay, 0, "melts as well as any"},
		{"gold sovereign", "gold sovereigns", 25, .1f, .3f, Home | Pub | Canal, EWho::Assay, 0, "good anywhere"},
		{"mourning brooch", "mourning brooches", 30, .1f, 0, Home | Grave, EWho::Families, 1, "there is a lock of hair in it"},
		// memories: worth little to anyone else
		{"family photograph", "family photographs", 2, .1f, 0, Home, EWho::Families, 0, "it is the only one of all five of them"},
		{"bundle of letters", "bundles of letters", 2, .1f, 0, Home | Pub, EWho::Families, 0, "she never got to read the last one"},
		{"child's toy", "children's toys", 3, .25f, .3f, Home, EWho::Families, 0, "he still asks for it"},
		{"parish register", "parish registers", 35, 1, 0, Cath, EWho::Church, 1, "so that the dead can be counted"},
		// the church
		{"silver chalice", "silver chalices", 70, .5f, .6f, Cath, EWho::Church, 1, "before somebody melts it"},
		{"altar candlestick", "altar candlesticks", 28, 1, .5f, Cath, EWho::Church, 0, "a pair would be better"},
		{"relic", "relics", 160, 1, 0, Cath | Grave, EWho::Church, 2, "do not open the box"},
		// tools and trade
		{"coil of good rope", "coils of good rope", 6, 1, 0, Works | Pit | Canal, EWho::Outfitter, 0, "ours is mostly knots"},
		{"lantern glass", "lantern glasses", 7, .25f, .7f, Works | Shop | Home, EWho::Outfitter, 0, "there is no glassworks now"},
		{"box of cartridges", "boxes of cartridges", 11, .5f, .5f, Shop | Works | Pit, EWho::Gunsmith, 0, "any calibre, dry"},
		{"lathe tool", "lathe tools", 16, .5f, .6f, Works, EWho::Gunsmith, 0, "you cannot buy steel like it"},
		{"pressure gauge", "pressure gauges", 18, .5f, .3f, Works | Pit, EWho::Company, 0, "the winding house needs one that works"},
		{"set of engine drawings", "sets of engine drawings", 55, .25f, 0, Works, EWho::Company, 1, "nobody alive remembers how it was built"},
		{"surveyor's map", "surveyor's maps", 40, .1f, 0, Works | Pit | Shop, EWho::Company, 1, "some of the streets have moved"},
		{"dead delver's tag", "dead delvers' tags", 15, .1f, .1f, Pit | Works | Canal | Grave, EWho::Company, 0, "somebody has to write to the family"},
		// ichor
		{"flask of ichor", "flasks of ichor", 30, .5f, .5f, Canal | Pit | Works, EWho::Assay, 0, "weighed and paid on the spot"},
		{"clot of red-veined ichor", "clots of red-veined ichor", 85, 1, 0, Pit | Cath, EWho::Assay, 1, "keep it cold and do not hold it long"},
		{"cutting of the growth", "cuttings of the growth", 95, 1, 0, Cath | Pit | Home, EWho::Apothecary, 2, "alive, if you can"},
		{"sealed strongbox", "sealed strongboxes", 140, 4, 1.5f, Shop | Works, EWho::Company, 2, "the Company would rather you did not ask"}};
	return T[i < 0 || i >= NumLoot ? 0 : i];
}
inline bool FoundIn(const FLoot& L, EPlace P) { return (L.Where & At(P)) != 0; }
// Dear things are rarer.
template <class TRng> int PickLoot(EPlace P, TRng& Q)
{
	float Sum = 0; for (int i = 0; i < NumLoot; ++i) if (FoundIn(Loot(i), P)) Sum += 1.f / (6 + Loot(i).Worth);
	float K = std::uniform_real_distribution<float>(0, Sum)(Q); int Last = -1; for (int i = 0; i < NumLoot; ++i) if (FoundIn(Loot(i), P)) { Last = i; K -= 1.f / (6 + Loot(i).Worth); if (K <= 0) return i; }
	return Last;
}
struct FPack // what you carry slows nothing, but it does make noise
{
	static constexpr float Room = 12; float Used = 0, Noise = 0; std::vector<int> Items;
	bool Add(int i, int N) { if (Used + Loot(i).Weight * N > Room + .001f) return false; for (int k = 0; k < N; ++k) Items.push_back(i); Used += Loot(i).Weight * N; Noise += Loot(i).Rattle * N; return true; }
	float Rattle() const { return std::min(Noise * .25f, 5.f); } // extra metres on every step
};
struct FRequest { EWho Who; int Item, HowMany, Pay, Renown; };
// Four on the board each week. Renown opens harder and better-paid ones: 0 to 100.
inline std::vector<FRequest> Requests(unsigned Week, int Renown)
{
	std::minstd_rand Q(Week * 6151 + 17); for (int i = 0; i < 7; ++i) Q(); std::vector<FRequest> R; bool Used[NumLoot] = {}, Asked[int(EWho::Count)] = {}; const int Top = Renown >= 60 ? 2 : Renown >= 20 ? 1 : 0;
	for (int Try = 0; R.size() < 4 && Try < 4000; ++Try)
	{
		const int i = int(Q() % NumLoot); const FLoot& L = Loot(i); if (Used[i] || L.Renown > Top || (Asked[int(L.Wants)] && Try < 2000)) continue; Used[i] = Asked[int(L.Wants)] = true;
		int Most = L.Worth <= 3 ? 1 : L.Worth < 10 ? 5 : L.Worth < 20 ? 3 : L.Worth < 40 ? 2 : 1; while (Most > 1 && Most * L.Weight > 6) --Most; const int N = 1 + int(Q() % Most);
		const float Kind = L.Worth <= 3 ? 9.f : 1.35f + .4f * (Q() % 100) / 100.f; R.push_back({L.Wants, i, N, int(L.Worth * N * Kind) + 1, L.Worth <= 3 ? 6 : 2 + 2 * L.Renown}); // people pay for memories in what they have, and in thanks
	}
	return R;
}
inline std::string Text(const FRequest& R)
{
	static const char* Num[] = {"no", "a", "two", "three", "four", "five"}; const FLoot& L = Loot(R.Item);
	const bool bVowel = std::string("aeiou").find(L.Name[0]) != std::string::npos;
	return std::string(WhoName(R.Who)) + " wants " + (R.HowMany == 1 && bVowel ? "an" : Num[R.HowMany]) + " " + (R.HowMany > 1 ? L.Many : L.Name) + ": " + L.Why + ". Pays " + std::to_string(R.Pay) + "s.";
}
}
