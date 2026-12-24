#include "DelversPlayerState.h"

#include "Net/UnrealNetwork.h"

void ADelversPlayerState::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(ADelversPlayerState, Team);
}
