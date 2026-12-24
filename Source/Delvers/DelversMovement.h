#pragma once

#include "CoreMinimal.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "DelversMovement.generated.h"

/** Unreal's walking, plus running. Whether you want to run is sent to the server with every step, so both work out the same speed. */
UCLASS()
class DELVERS_API UDelversMovement : public UCharacterMovementComponent
{
	GENERATED_BODY()

public:
	UDelversMovement();

	/** Shift is down and you are going forward. Your stamina has the last word. */
	bool bWantsSprint = false;

	bool IsSprinting() const;

	virtual float GetMaxSpeed() const override;
	virtual void UpdateFromCompressedFlags(uint8 Flags) override;
	virtual FNetworkPredictionData_Client* GetPredictionData_Client() const override;
};
