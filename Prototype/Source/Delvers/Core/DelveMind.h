#pragma once
// How a Hollowed thinks. It listens more than it looks, creeps when you move and stops when you stop, and no two have the same nerve.
#include "DelveSound.h"
#include <random>

namespace Delve
{
enum class EMood : uint8_t { Dormant, Wander, Listen, Investigate, Search, Stalk, Rush, Retreat };
inline const char* MoodName(EMood M) { static const char* N[] = {"Dormant", "Wander", "Listen", "Investigate", "Search", "Stalk", "Rush", "Retreat"}; return N[int(M)]; }
struct FNerve { float Curiosity, Patience, Boldness; }; // each 0..1, set once per creature
struct FSense
{
	FHeard Heard;                 // loudest thing since the last tick
	bool bSees = false;           // has a clear view of prey
	P3 Prey; float PreyDist = 99; // only meant when bSees
	bool bPreyMoving = false, bPreyFacingMe = false, bPreyLantern = false, bPreyAlone = true, bPreyHurt = false;
	bool bWasHurt = false; float LightOnMe = 0;
};
struct FIntent { P3 Goal; float Speed = 0; bool bAttack = false, bDouseLamp = false, bCallOut = false, bPickSpot = false; }; // bPickSpot: it is bored, set FMind::Clue to somewhere nearby. Metres a second

struct FMind
{
	EMood Mood = EMood::Dormant; FNerve Nerve; float Timer = 0, Interest = 0, StalkTime = 0; P3 Clue; bool bClueVague = false; int Looked = 0; std::minstd_rand Rng;
	explicit FMind(unsigned Seed) : Rng(Seed * 7919 + 13) { for (int i = 0; i < 9; ++i) Rng(); Nerve = {R(), R(), R()}; Timer = 4 + 20 * R(); if (R() < .5f) Mood = EMood::Wander; }
	float R() { return std::uniform_real_distribution<float>(0, 1)(Rng); }
	void Go(EMood M, float T) { Mood = M; Timer = T; if (M == EMood::Stalk) StalkTime = 0; if (M == EMood::Search) Looked = 0; }

	FIntent Think(P3 Me, const FSense& S, float Dt)
	{
		Timer -= Dt; Interest = std::max(0.f, Interest - Dt * .02f); FIntent I; I.Goal = Me;
		if (S.bWasHurt) { if (R() < Nerve.Boldness * .7f && S.bSees) Go(EMood::Rush, 6); else { Go(EMood::Retreat, 5 + 5 * R()); if (S.bSees) Clue = S.Prey; } }
		// A noise first makes it go still and listen. It never charges at a sound.
		if (S.Heard.bHeard && Mood != EMood::Rush && Mood != EMood::Retreat && !S.bSees)
		{
			Interest += .25f + S.Heard.Level; const bool bNewer = Mood != EMood::Investigate || S.Heard.Level > .25f;
			if (bNewer) { Clue = S.Heard.Seems; Clue.X += (R() * 2 - 1) * S.Heard.Doubt; Clue.Y += (R() * 2 - 1) * S.Heard.Doubt; bClueVague = S.Heard.bThroughWalls; }
			if (Mood == EMood::Dormant || Mood == EMood::Wander || Mood == EMood::Search) Go(EMood::Listen, 1.2f + 3.5f * R() * (.5f + Nerve.Patience));
		}
		if (S.bSees && Mood != EMood::Rush && Mood != EMood::Retreat && Mood != EMood::Stalk) { Interest += 1; Go(EMood::Stalk, 6 + 26 * Nerve.Patience * R() + 4); }
		if (S.bSees) Clue = S.Prey;
		switch (Mood)
		{
		case EMood::Dormant: if (Timer <= 0) { Go(EMood::Wander, 8 + 20 * R()); I.bPickSpot = true; } break;
		case EMood::Wander: I.Speed = .8f; I.Goal = Clue; if (Timer <= 0) Go(R() < .4f ? EMood::Dormant : EMood::Listen, 3 + 9 * R()); break;
		case EMood::Listen:
			if (Timer <= 0) { if (Interest > .35f + .5f * (1 - Nerve.Curiosity)) { Go(EMood::Investigate, 25); if (R() < .15f) I.bCallOut = true; } else if (R() < .5f) { Go(EMood::Wander, 8 + 16 * R()); I.bPickSpot = true; } else Go(EMood::Dormant, 6 + 12 * R()); } break;
		case EMood::Investigate: // goes quietly, and stops now and then to listen again
			I.Speed = .9f + .9f * Nerve.Boldness; I.Goal = Clue; if (R() < Dt * .12f * (1 + Nerve.Patience)) I.Speed = 0;
			if (DistFlat(Me, Clue) < 1.6f || Timer <= 0) Go(EMood::Search, 8 + 14 * R() * (.5f + Nerve.Patience)); break;
		case EMood::Search: I.Speed = .7f; I.Goal = Clue; if (Timer <= 0) { Interest *= .4f; Go(R() < .5f ? EMood::Listen : EMood::Wander, 4 + 8 * R()); } break;
		case EMood::Stalk: // keeps back, moves only under the sound of your own feet, freezes when you stop or turn round
		{
			StalkTime += Dt; if (!S.bSees) { if (Timer <= 0) Go(EMood::Investigate, 15); I.Goal = Clue; I.Speed = 1.2f; break; }
			const float Back = 6 + 7 * Nerve.Patience; I.Goal = S.Prey;
			const bool bHide = S.bPreyFacingMe && (S.bPreyLantern || S.LightOnMe > .35f);
			if (bHide) I.Speed = S.PreyDist < Back ? -1.6f : 0; else if (S.bPreyMoving) I.Speed = S.PreyDist > Back ? 2.2f : S.PreyDist < Back * .6f ? -.8f : .6f; else I.Speed = 0;
			if (S.bPreyFacingMe && S.bPreyMoving && S.PreyDist < Back * .8f) I.Speed = -3.4f; // you are walking at it: it slips off and lets you pass
			if (S.LightOnMe > .3f && !S.bPreyFacingMe && R() < Dt * .10f) I.bDouseLamp = true; // it would rather you had no lamp
			float Nudge = .002f + .013f * Nerve.Boldness; if (!S.bPreyFacingMe) Nudge *= 2.2f; if (S.bPreyHurt) Nudge *= 1.8f; if (!S.bPreyAlone) Nudge *= .35f; if (S.bPreyLantern && S.bPreyFacingMe) Nudge *= .2f; const bool bStartled = StalkTime < 3 && Nerve.Boldness < .75f; // bumped into you in the dark: most of them flinch first
			if (bStartled && S.PreyDist < Back * .6f) I.Speed = -3.8f;
			if (S.PreyDist < 2.5f && !bStartled) Nudge = S.bPreyFacingMe ? .5f + Nerve.Boldness : 1.5f; else if (StalkTime < 6) Nudge = 0; else if (S.PreyDist > 14) Nudge *= .2f;
			if (R() < Nudge * Dt) { Go(EMood::Rush, 4 + 4 * R()); I.bCallOut = R() < .4f; }
			else if (Timer <= 0) { if (R() < .45f) Go(EMood::Retreat, 5 + 6 * R()); else Timer = 6 + 12 * R(); } // thinks better of it, and may be back
		} break;
		case EMood::Rush: I.Goal = Clue; I.Speed = 5.4f; I.bAttack = S.bSees && S.PreyDist < 1.6f; if (Timer <= 0 || (!S.bSees && DistFlat(Me, Clue) < 1.5f)) Go(R() < .4f ? EMood::Retreat : EMood::Search, 5 + 6 * R()); break;
		case EMood::Retreat: I.Goal = Clue; I.Speed = -3.2f; if (Timer <= 0) { Interest = .8f; Go(EMood::Listen, 2 + 4 * R()); } break; // minus: away from the goal
		}
		return I;
	}
};
}
