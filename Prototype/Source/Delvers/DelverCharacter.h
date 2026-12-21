#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "DelverCharacter.generated.h"
class UCameraComponent;
class UDelversHealthComponent;
class UDelversAmmoComponent;
UCLASS()
class DELVERS_API ADelverCharacter : public ACharacter {
 GENERATED_BODY()
public:
 ADelverCharacter();
 virtual void Tick(float DeltaSeconds) override;
 virtual void SetupPlayerInputComponent(UInputComponent* Input) override;
 virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& Out) const override;
 UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<UCameraComponent> Camera;
 UPROPERTY(Replicated, BlueprintReadOnly) float Stamina = 100.f;
 UPROPERTY(ReplicatedUsing=OnRep_Sprint) bool bSprinting = false;
 UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<UDelversAmmoComponent> Ammo;
 UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<UDelversHealthComponent> Health;
 virtual void BeginPlay() override;
protected:
 UFUNCTION() void Die();
 void Fire(); void Reload();
 UFUNCTION(Server, Reliable) void ServerFire();
 UFUNCTION(Server, Reliable) void ServerReload();
 UFUNCTION(NetMulticast, Unreliable) void MulticastShot(FVector End);
 UFUNCTION(BlueprintImplementableEvent, Category="Weapons") void OnShot(FVector End);
 void Forward(float V); void Right(float V); void StartSprint(); void StopSprint();
 void StartCrouch(); void StopCrouch();
 UFUNCTION(Server, Reliable) void ServerSprint(bool bEnable);
 UFUNCTION() void OnRep_Sprint();
};