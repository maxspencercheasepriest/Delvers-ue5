#include "DelversGameMode.h"

#include "DelverCharacter.h"
#include "DelversHud.h"
#include "DelversPlayerController.h"
#include "DelversPlayerState.h"
#include "GameFramework/GameStateBase.h"

ADelversGameMode::ADelversGameMode()
{
	DefaultPawnClass = ADelverCharacter::StaticClass();
	PlayerControllerClass = ADelversPlayerController::StaticClass();
	PlayerStateClass = ADelversPlayerState::StaticClass();
	HUDClass = ADelversHud::StaticClass();
}

void ADelversGameMode::PreLogin(const FString& Options, const FString& Address, const FUniqueNetIdRepl& UniqueId, FString& ErrorMessage)
{
	Super::PreLogin(Options, Address, UniqueId, ErrorMessage);
	if (ErrorMessage.IsEmpty() && GetNumPlayers() >= PlayersPerTeam * TeamsPerMatch)
	{
		ErrorMessage = TEXT("The match is full.");
	}
}

void ADelversGameMode::PostLogin(APlayerController* NewPlayer)
{
	if (ADelversPlayerState* State = NewPlayer->GetPlayerState<ADelversPlayerState>())
	{
		State->Team = SmallestTeam(); // before Super, which gives them a body
	}
	Super::PostLogin(NewPlayer);
}

int32 ADelversGameMode::SmallestTeam() const
{
	TArray<int32> Sizes;
	Sizes.Init(0, FMath::Max(1, TeamsPerMatch));
	for (const APlayerState* Player : GameState->PlayerArray)
	{
		const ADelversPlayerState* Delver = Cast<ADelversPlayerState>(Player);
		if (Delver && Sizes.IsValidIndex(Delver->Team))
		{
			++Sizes[Delver->Team];
		}
	}
	int32 Best = 0;
	for (int32 i = 1; i < Sizes.Num(); ++i)
	{
		Best = Sizes[i] < Sizes[Best] ? i : Best;
	}
	return Best;
}
