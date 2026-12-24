#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerState.h"
#include "DelversPlayerState.generated.h"

/** What everybody may know about a player: for now, which team they are in. */
UCLASS()
class DELVERS_API ADelversPlayerState : public APlayerState
{
	GENERATED_BODY()

public:
	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

	/** Counted from 0. INDEX_NONE until the server has put you in one. */
	UPROPERTY(Replicated)
	int32 Team = INDEX_NONE;
};
