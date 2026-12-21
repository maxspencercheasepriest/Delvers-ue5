#pragma once
#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "DelversHealthComponent.generated.h"
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FDelversDeath);
UCLASS(ClassGroup=(Delvers),meta=(BlueprintSpawnableComponent))
class DELVERS_API UDelversHealthComponent : public UActorComponent {
 GENERATED_BODY()
public:
 UDelversHealthComponent();
 virtual void BeginPlay() override;
 virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& Out) const override;
 UPROPERTY(EditDefaultsOnly, BlueprintReadOnly) float MaxHealth=100;
 UPROPERTY(ReplicatedUsing=OnRep_Health, BlueprintReadOnly) float Health=100;
 UPROPERTY(BlueprintAssignable) FDelversDeath OnDeath;
 UFUNCTION(BlueprintPure) bool IsDead() const {return Health<=0;}
private:
 UFUNCTION() void ReceiveDamage(AActor* DamagedActor,float Damage,const UDamageType* Type,AController* Instigator,AActor* Causer);
 UFUNCTION() void OnRep_Health();
 bool bDeathNotified=false;
};