#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "DelversRing.generated.h"

USTRUCT(BlueprintType)
struct FDelversRingCell {
 GENERATED_BODY()
 UPROPERTY(BlueprintReadOnly) int32 Id=0;
 UPROPERTY(BlueprintReadOnly) FVector2D RadiusCm=FVector2D::ZeroVector;
 UPROPERTY(BlueprintReadOnly) FVector2D AngleDegrees=FVector2D::ZeroVector;
};

UCLASS()
class DELVERS_API UDelversRing : public UBlueprintFunctionLibrary {
 GENERATED_BODY()
public:
 UFUNCTION(BlueprintPure, Category="Delvers|City") static TArray<FDelversRingCell> GeneratedCells();
 UFUNCTION(BlueprintPure, Category="Delvers|City") static FString WardAtAngle(float Degrees);
 UFUNCTION(BlueprintPure, Category="Delvers|City") static FVector PolarPosition(float RadiusCm,float Degrees,float HeightCm);
 UFUNCTION(BlueprintPure, Category="Delvers|City") static float DistanceToCell(FVector Position,const FDelversRingCell& Cell);
};