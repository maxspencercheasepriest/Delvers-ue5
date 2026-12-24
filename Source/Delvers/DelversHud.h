#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "DelversHud.generated.h"

/** Plain words and a stamina bar, until the real display is brought across. */
UCLASS()
class DELVERS_API ADelversHud : public AHUD
{
	GENERATED_BODY()

public:
	virtual void DrawHUD() override;
};
