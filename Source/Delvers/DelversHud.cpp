#include "DelversHud.h"

#include "DelverCharacter.h"
#include "DelversPlayerState.h"
#include "Engine/Canvas.h"
#include "Engine/World.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/PlayerController.h"

namespace
{
constexpr int32 CppVersion = 1; // goes up with every push to the cpp branch, so we both know which one you have
}

void ADelversHud::DrawHUD()
{
	Super::DrawHUD();
	const APlayerController* Player = GetOwningPlayerController();
	if (!Canvas || !Player)
	{
		return;
	}
	const FLinearColor Bone(.8f, .75f, .65f);
	const AGameStateBase* Game = GetWorld()->GetGameState();
	const ADelversPlayerState* State = Player->GetPlayerState<ADelversPlayerState>();
	DrawText(FString::Printf(TEXT("DELVERS C++ version %d"), CppVersion), Bone, 40.f, 40.f, nullptr, 1.5f);
	DrawText(FString::Printf(TEXT("Team %d    Players %d"), State ? State->Team + 1 : 0, Game ? Game->PlayerArray.Num() : 0), Bone, 40.f, 70.f, nullptr, 1.5f);

	if (const ADelverCharacter* Delver = Cast<ADelverCharacter>(Player->GetPawn()))
	{
		const float X = 40.f, Y = Canvas->SizeY - 60.f;
		DrawRect(FLinearColor(0.f, 0.f, 0.f, .5f), X, Y, 300.f, 10.f);
		DrawRect(Delver->Wind.Can() ? FLinearColor(.8f, .55f, .15f) : FLinearColor(.5f, .1f, .05f), X, Y, 3.f * Delver->Wind.Left, 10.f);
	}
}
