#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "DelverCharacter.generated.h"
class UCameraComponent;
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
protected:
 void Forward(float V); void Right(float V); void StartSprint(); void StopSprint();
 void StartCrouch(); void StopCrouch();
 UFUNCTION(Server, Reliable) void ServerSprint(bool bEnable);
 UFUNCTION() void OnRep_Sprint();
};