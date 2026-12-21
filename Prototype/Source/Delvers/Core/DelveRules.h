#pragma once
// Guns, noise, senses and the contract, as plain C++. Tested by Sim/tests.cpp without the engine.
#include <algorithm>
#include <cmath>

namespace Delve
{
enum class EAmmo : unsigned char { Shells, Pistol, Rifle, Bolts, Count };
struct FWeapon
{
	const char *Id, *Name; EAmmo Ammo;
	int Capacity; float FireDelay, Reload, ShellReload; bool bAutomatic; // ShellReload > 0 means one round at a time
	float Damage; int Pellets; float SpreadDeg, FullRange, MaxRange, NoiseRadius; // metres
};
constexpr int NumWeapons = 12;
inline const FWeapon& Weapon(int i)
{
	static const FWeapon T[NumWeapons] = {
		{"pump", "Trench Gun", EAmmo::Shells, 5, .85f, 0, .55f, false, 14, 9, 4.2f, 9, 28, 55},
		{"sawnoff", "Sawn-off Coach Gun", EAmmo::Shells, 2, .3f, 1.9f, 0, false, 14, 10, 7.5f, 6, 18, 55},
		{"revolver", "Service Revolver", EAmmo::Pistol, 6, .4f, 2.6f, 0, false, 48, 1, 1.0f, 18, 70, 42},
		{"rifle", "Short Magazine Rifle", EAmmo::Rifle, 5, 1.3f, 3, 0, false, 112, 1, .15f, 60, 200, 70},
		{"clockwork_revolver", "Self-loading Pistol (trials pattern)", EAmmo::Pistol, 8, .28f, 2.2f, 0, false, 38, 1, 1.2f, 16, 65, 40},
		{"gatling_pistol", "Trench Sweeper (prototype)", EAmmo::Pistol, 18, .1f, 3.2f, 0, true, 24, 1, 3.0f, 12, 50, 45},
		{"hand_cannon", "Signal Mortar Pistol", EAmmo::Shells, 1, .5f, 2.4f, 0, false, 22, 8, 5.0f, 8, 25, 60},
		{"steam_rifle", "Gas-operated Rifle (prototype)", EAmmo::Rifle, 6, .55f, 3.4f, 0, false, 82, 1, .4f, 45, 160, 65},
		{"mosin", "Three-line Rifle (captured)", EAmmo::Rifle, 5, 1.3f, 3, 0, false, 118, 1, .15f, 60, 200, 72},
		{"nambu", "Officer's Automatic (foreign)", EAmmo::Pistol, 8, .3f, 2.2f, 0, false, 36, 1, 1.1f, 16, 65, 38},
		{"lewis", "Lewis Gun", EAmmo::Rifle, 47, .11f, 5, 0, true, 46, 1, 2.2f, 35, 140, 75},
		{"crossbow", "Raiding Crossbow", EAmmo::Bolts, 3, .9f, 3, 0, false, 125, 1, .3f, 30, 80, 6}};
	return T[i < 0 || i >= NumWeapons ? 0 : i];
}
inline int ReserveCap(EAmmo A) { return A == EAmmo::Shells ? 30 : A == EAmmo::Pistol ? 36 : A == EAmmo::Rifle ? 20 : 12; }
constexpr float HeadMultiplier = 2.5f;
inline float DamageAt(const FWeapon& W, float Metres, bool bHead)
{
	if (Metres > W.MaxRange) { return 0; }
	const float Far = std::clamp((Metres - W.FullRange) / std::max(1.f, W.MaxRange - W.FullRange), 0.f, 1.f);
	return W.Damage * (1 - .65f * Far) * (bHead ? HeadMultiplier : 1);
}

// How far away footsteps carry, in metres.
inline float StepNoise(bool bCrouch, bool bSprint, bool bWater) { return (bCrouch ? 1.5f : bSprint ? 15.f : 6.f) * (bWater ? 1.7f : 1.f); }
// Hard outer limit on sight, in metres. The lantern gives you away; crouching in the dark hides you.
inline float SightRange(bool bCrouch, bool bLantern) { return 24.f * (bCrouch ? .5f : 1.f) * (bLantern ? 1.35f : .8f); }
inline bool CanSee(float Metres, float CosAngle, bool bCrouch, bool bLantern, bool bAlert)
{
	if (Metres < 1.8f) { return true; } // close enough to smell
	return Metres < SightRange(bCrouch, bLantern) * (bAlert ? 1.6f : 1.f) && CosAngle > (bAlert ? -.2f : .5f);
}

// Extraction lift: call it, survive the wait, stand in it.
struct FLift
{
	enum class EState : unsigned char { Idle, Coming, Open } State = EState::Idle;
	float Left = 0;
	static constexpr float ComeTime = 25, OpenTime = 40, BoardTime = 4;
	bool Call() { if (State != EState::Idle) { return false; } State = EState::Coming; Left = ComeTime; return true; }
	void Tick(float Dt)
	{
		if (State == EState::Idle) { return; }
		Left -= Dt;
		if (Left <= 0) { if (State == EState::Coming) { State = EState::Open; Left = OpenTime; } else { State = EState::Idle; Left = 0; } }
	}
};

constexpr float DelveSeconds = 25 * 60;
enum class EOutcome : unsigned char { Running, Fulfilled, Escaped, Lost };
// Per team. Running until nobody is still below.
inline EOutcome Judge(int StillBelow, int Extracted, bool bSampleOut) { return StillBelow > 0 ? EOutcome::Running : Extracted == 0 ? EOutcome::Lost : bSampleOut ? EOutcome::Fulfilled : EOutcome::Escaped; }
}
