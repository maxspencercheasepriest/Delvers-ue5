#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DelversRuinedTerraces.generated.h"
class UInstancedStaticMeshComponent;
UCLASS()
class DELVERS_API ADelversRuinedTerraces : public AActor {
 GENERATED_BODY()
public:
 ADelversRuinedTerraces();
 virtual void OnConstruction(const FTransform& Transform) override;
 UPROPERTY(EditAnywhere, Category="Ruins") int32 Seed=1831;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UInstancedStaticMeshComponent> Stone;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UInstancedStaticMeshComponent> Iron;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UInstancedStaticMeshComponent> Water;
private:
 void Box(UInstancedStaticMeshComponent* M,FVector P,FVector D,FRotator R=FRotator::ZeroRotator);
 void Ramp(FVector A,FVector B,float Width);
};