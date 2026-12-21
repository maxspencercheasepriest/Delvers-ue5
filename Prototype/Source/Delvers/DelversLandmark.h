#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DelversLandmark.generated.h"
class UInstancedStaticMeshComponent;
UENUM(BlueprintType)
enum class EDelversLandmark : uint8 { AssayHouse, Foundry, Market, Chapel, Station, Lift };
UCLASS()
class DELVERS_API ADelversLandmark : public AActor {
 GENERATED_BODY()
public:
 ADelversLandmark();
 virtual void OnConstruction(const FTransform& Transform) override;
 UPROPERTY(EditAnywhere, Category="Landmark") EDelversLandmark Kind=EDelversLandmark::AssayHouse;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UInstancedStaticMeshComponent> Geometry;
private:
 void Box(FVector P,FVector D);
 void Hall(float W,float L,float H,bool Roof);
};