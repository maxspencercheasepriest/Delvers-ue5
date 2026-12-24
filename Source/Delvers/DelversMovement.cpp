#include "DelversMovement.h"

#include "DelverCharacter.h"
#include "GameFramework/Character.h"

namespace
{
constexpr float Walk = 340.f, Sprint = 600.f, Creep = 170.f; // cm per second

/** One step, kept until the server has agreed to it. */
class FDelversMove : public FSavedMove_Character
{
public:
	using Super = FSavedMove_Character;

	bool bSprint = false;

	virtual void Clear() override
	{
		Super::Clear();
		bSprint = false;
	}

	virtual void SetMoveFor(ACharacter* C, float InDeltaTime, FVector const& NewAccel, FNetworkPredictionData_Client_Character& ClientData) override
	{
		Super::SetMoveFor(C, InDeltaTime, NewAccel, ClientData);
		if (const UDelversMovement* Move = Cast<UDelversMovement>(C->GetCharacterMovement()))
		{
			bSprint = Move->bWantsSprint;
		}
	}

	virtual uint8 GetCompressedFlags() const override
	{
		uint8 Flags = Super::GetCompressedFlags();
		if (bSprint)
		{
			Flags |= FLAG_Custom_0;
		}
		return Flags;
	}
};

class FDelversPrediction : public FNetworkPredictionData_Client_Character
{
public:
	using Super = FNetworkPredictionData_Client_Character;

	explicit FDelversPrediction(const UCharacterMovementComponent& Movement) : Super(Movement) {}

	virtual FSavedMovePtr AllocateNewMove() override
	{
		return MakeShared<FDelversMove>();
	}
};
}

UDelversMovement::UDelversMovement()
{
	MaxWalkSpeed = Walk;
	MaxWalkSpeedCrouched = Creep;
	JumpZVelocity = 420.f;
	GravityScale = 1.4f;
	AirControl = .25f;
	MaxStepHeight = 52.f; // kerbs, stairs, and into the lift
	SetWalkableFloorAngle(52.f);
	GetNavAgentPropertiesRef().bCanCrouch = true;
}

bool UDelversMovement::IsSprinting() const
{
	const ADelverCharacter* Delver = Cast<ADelverCharacter>(CharacterOwner);
	return bWantsSprint && !IsCrouching() && Delver && Delver->Wind.Can();
}

float UDelversMovement::GetMaxSpeed() const
{
	return (MovementMode == MOVE_Walking || MovementMode == MOVE_Falling) && IsSprinting() ? Sprint : Super::GetMaxSpeed();
}

void UDelversMovement::UpdateFromCompressedFlags(uint8 Flags)
{
	Super::UpdateFromCompressedFlags(Flags);
	bWantsSprint = (Flags & FSavedMove_Character::FLAG_Custom_0) != 0;
}

FNetworkPredictionData_Client* UDelversMovement::GetPredictionData_Client() const
{
	if (!ClientPredictionData)
	{
		UDelversMovement* Self = const_cast<UDelversMovement*>(this);
		Self->ClientPredictionData = new FDelversPrediction(*this);
	}
	return ClientPredictionData;
}
