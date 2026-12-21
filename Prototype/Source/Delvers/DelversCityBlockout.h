#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DelversCityBlockout.generated.h"
class UInstancedStaticMeshComponent;
UCLASS()
class DELVERS_API ADelversCityBlockout : public AActor {
 GENERATED_BODY()
public:
 ADelversCityBlockout();
 virtual void OnConstruction(const FTransform& Transform) override;
 UPROPERTY(EditAnywhere, Category="City") bool bUpperLevels=false;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UInstancedStaticMeshComponent> Floors;
};