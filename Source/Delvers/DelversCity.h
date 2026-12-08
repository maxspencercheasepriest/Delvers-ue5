#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DelversCity.generated.h"
class USceneComponent;
UCLASS()
class DELVERS_API ADelversCity : public AActor {
 GENERATED_BODY()
public:
 ADelversCity();
 virtual void OnConstruction(const FTransform& Transform) override;
 UPROPERTY(EditAnywhere,Category="City") int32 Seed=1831;
 UPROPERTY(EditAnywhere,Category="City",meta=(ClampMin="1",ClampMax="5")) int32 DistrictBlocks=5;
private:
 UPROPERTY() TObjectPtr<USceneComponent> CityRoot;
 void AddDistrict(FVector Location,float Yaw,int32 Index);
 void AddLandmark(FVector Location,float Yaw,uint8 Kind);
};