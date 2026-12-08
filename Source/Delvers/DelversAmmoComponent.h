#pragma once
#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "DelversWeaponCatalog.h"
#include "DelversAmmoComponent.generated.h"
UCLASS(ClassGroup=(Delvers),meta=(BlueprintSpawnableComponent))
class DELVERS_API UDelversAmmoComponent : public UActorComponent {
 GENERATED_BODY()
public:
 UDelversAmmoComponent();
 virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& Out) const override;
 UPROPERTY(Replicated, BlueprintReadOnly) int32 Loaded=5;
 UPROPERTY(Replicated, BlueprintReadOnly) int32 Shells=15;
 UPROPERTY(Replicated, BlueprintReadOnly) int32 Pistol=18;
 UPROPERTY(Replicated, BlueprintReadOnly) int32 Rifle=0;
 UPROPERTY(Replicated, BlueprintReadOnly) int32 Bolts=0;
 UPROPERTY(Replicated, BlueprintReadOnly) bool bReloading=false;
 UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly) bool ConsumeRound();
 UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly) bool BeginReload();
protected:
 FTimerHandle ReloadTimer;
 double NextShot=0;
 void FinishShell();
};