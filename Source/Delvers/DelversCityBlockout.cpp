#include "DelversCityBlockout.h"
#include "DelversRing.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "UObject/ConstructorHelpers.h"
ADelversCityBlockout::ADelversCityBlockout(){
 Floors=CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Floors"));
 SetRootComponent(Floors);
 static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
 if(Cube.Succeeded()) Floors->SetStaticMesh(Cube.Object);
 Floors->SetCollisionProfileName(TEXT("BlockAll"));
}
void ADelversCityBlockout::OnConstruction(const FTransform& Transform){
 Super::OnConstruction(Transform); Floors->ClearInstances();
 // Continuous square-grid approximation of the circular footprint.
 // Upper decks are optional until stairs and lifts exist.
 const float Heights[]={0,-2700,-1700,-700,600,1400,2200};
 const int32 Count=bUpperLevels?7:1;
 for(int32 L=0;L<Count;++L){
 for(int32 X=-56;X<=56;++X) for(int32 Y=-56;Y<=56;++Y){
 if(X*X+Y*Y>56*56)continue;
 Floors->AddInstance(FTransform(FRotator::ZeroRotator,FVector(X*1000,Y*1000,Heights[L]-25),FVector(10,10,0.5)));
 }}
}