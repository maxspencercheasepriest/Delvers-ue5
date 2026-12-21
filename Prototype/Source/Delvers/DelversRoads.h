#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DelversRoads.generated.h"
class UInstancedStaticMeshComponent;
UCLASS()
class DELVERS_API ADelversRoads : public AActor {
 GENERATED_BODY()
public:
 ADelversRoads();
 virtual void OnConstruction(const FTransform& Transform) override;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UInstancedStaticMeshComponent> Roads;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UInstancedStaticMeshComponent> Infrastructure;
private:
 void Segment(FVector A,FVector B,float Width);
 void Ring(float Radius,float Width);
};