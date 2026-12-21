#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DelversDistrict.generated.h"
class UInstancedStaticMeshComponent;
UCLASS()
class DELVERS_API ADelversDistrict : public AActor {
 GENERATED_BODY()
public:
 ADelversDistrict();
 virtual void OnConstruction(const FTransform& Transform) override;
 UPROPERTY(EditAnywhere, Category="District") int32 Seed=1831;
 UPROPERTY(EditAnywhere, Category="District",meta=(ClampMin="1",ClampMax="12")) int32 BlocksPerSide=5;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UInstancedStaticMeshComponent> Masonry;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UInstancedStaticMeshComponent> Timber;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UInstancedStaticMeshComponent> Iron;
private:
 void Box(UInstancedStaticMeshComponent* Mesh,FVector Center,FVector Dimensions);
 void House(FVector Origin,FRandomStream& Random);
};