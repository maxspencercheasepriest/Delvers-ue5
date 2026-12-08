#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "DelversHollowed.generated.h"
class UDelversHealthComponent;
UCLASS()
class DELVERS_API ADelversHollowed : public ACharacter {
 GENERATED_BODY()
public:
 ADelversHollowed();
 virtual void Tick(float Dt) override;
 UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<UDelversHealthComponent> Health;
 UPROPERTY(EditAnywhere) float DetectionRadius=1200;
 UPROPERTY(EditAnywhere) float AttackRange=150;
 UPROPERTY(EditAnywhere) float AttackDamage=15;
 UPROPERTY(EditAnywhere) float AttackInterval=1.5;
private:
 double NextAttack=0;
 float ThinkRemaining=0;
 UFUNCTION() void Die();
 virtual void BeginPlay() override;
};