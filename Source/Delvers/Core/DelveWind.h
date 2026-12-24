#pragma once
// Stamina, the same rules as Wind in Content/Python/trip.py. Plain C++, so Scripts/test_cpp.py can hold the two against each other without Unreal.

namespace Delve
{
struct FWind
{
	static constexpr float Runs = 9.f;     // seconds of running
	static constexpr float Jump = 14.f;    // what a jump costs
	static constexpr float Wait = .8f;     // seconds before it starts coming back
	static constexpr float Rest = 7.f;     // seconds to full, standing still
	static constexpr float Moving = 11.f;  // and walking
	static constexpr float Again = 30.f;   // how much you need back before you can run again

	float Left = 100.f;
	float Idle = 0.f;
	bool bBlown = false;

	bool Can() const { return Left > 0.f && !bBlown; }
	bool CanJump() const { return Left >= Jump && !bBlown; }

	void Tick(float Dt, bool bRunning, bool bMoving)
	{
		Idle = bRunning ? 0.f : Idle + Dt;
		if (bRunning)
		{
			Left -= 100.f / Runs * Dt;
			Left = Left < 0.f ? 0.f : Left;
		}
		else if (Idle > Wait)
		{
			Left += 100.f / (bMoving ? Moving : Rest) * Dt;
			Left = Left > 100.f ? 100.f : Left;
		}
		bBlown = Left <= 0.f || (bBlown && Left < Again);
	}

	bool SpendJump()
	{
		if (!CanJump())
		{
			return false;
		}
		Left -= Jump;
		Idle = 0.f;
		return true;
	}
};
}
