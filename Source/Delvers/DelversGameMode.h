#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "DelversGameMode.generated.h"

/** The rules of a match. It exists only on the server. Both numbers are set in Config/DefaultGame.ini. */
UCLASS(Config = Game)
class DELVERS_API ADelversGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	ADelversGameMode();

	virtual void PreLogin(const FString& Options, const FString& Address, const FUniqueNetIdRepl& UniqueId, FString& ErrorMessage) override;
	virtual void PostLogin(APlayerController* NewPlayer) override;

	UPROPERTY(Config)
	int32 PlayersPerTeam = 4;

	UPROPERTY(Config)
	int32 TeamsPerMatch = 2;

private:
	/** The team with the fewest players in it. */
	int32 SmallestTeam() const;
};
