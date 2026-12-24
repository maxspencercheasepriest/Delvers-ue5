#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "DelversPlayerController.generated.h"

/** Your keyboard and mouse. It only ever runs on the machine you are sitting at. */
UCLASS()
class DELVERS_API ADelversPlayerController : public APlayerController
{
	GENERATED_BODY()

public:
	virtual void BeginPlay() override;
	virtual void PlayerTick(float DeltaTime) override;

private:
	bool bJumpWasDown = false;
};
