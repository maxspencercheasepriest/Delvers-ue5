#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "DelversWeaponCatalog.generated.h"
USTRUCT(BlueprintType)
struct FDelversWeaponDefinition {
 GENERATED_BODY()
 UPROPERTY(BlueprintReadOnly) FName Id;
 UPROPERTY(BlueprintReadOnly) FString DisplayName;
 UPROPERTY(BlueprintReadOnly) FName Ammo;
 UPROPERTY(BlueprintReadOnly) int32 Capacity=0;
 UPROPERTY(BlueprintReadOnly) float FireDelay=0;
 UPROPERTY(BlueprintReadOnly) float ReloadSeconds=0;
 UPROPERTY(BlueprintReadOnly) float ShellReloadSeconds=0;
 UPROPERTY(BlueprintReadOnly) bool bAutomatic=false;
};
UCLASS()
class DELVERS_API UDelversWeaponCatalog : public UBlueprintFunctionLibrary {
 GENERATED_BODY()
public:
 UFUNCTION(BlueprintPure, Category="Delvers|Weapons") static TArray<FDelversWeaponDefinition> Definitions();
 UFUNCTION(BlueprintPure, Category="Delvers|Weapons") static int32 ReserveCapacity(FName Ammo);
};