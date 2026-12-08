#include "DelversRoads.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SceneComponent.h"
#include "Engine/StaticMesh.h"
#include "UObject/ConstructorHelpers.h"
ADelversRoads::ADelversRoads(){
 SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
 Roads=CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Roads"));
 Infrastructure=CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Infrastructure"));
 static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
 for(auto* M:{Roads.Get(),Infrastructure.Get()}){M->SetupAttachment(GetRootComponent());if(Cube.Succeeded())M->SetStaticMesh(Cube.Object);}
 Roads->SetCollisionEnabled(ECollisionEnabled::NoCollision);
 Infrastructure->SetCollisionProfileName(TEXT("BlockAll"));
}
void ADelversRoads::Segment(FVector A,FVector B,float Width){
 const FVector D=B-A; Roads->AddInstance(FTransform(D.Rotation(),(A+B)*.5f+FVector(0,0,2),FVector((D.Size()+Width*.15f)/100,Width/100,0.02f)));
}
void ADelversRoads::Ring(float Radius,float Width){
 for(int32 I=0;I<120;++I){
 float A=I*PI/60.f,B=(I+1)*PI/60.f;
 Segment(FVector(Radius*FMath::Cos(A),Radius*FMath::Sin(A),0),FVector(Radius*FMath::Cos(B),Radius*FMath::Sin(B),0),Width);
 }
}
void ADelversRoads::OnConstruction(const FTransform& T){
 Super::OnConstruction(T);Roads->ClearInstances();Infrastructure->ClearInstances();
 auto P=[](float R,float D){float A=FMath::DegreesToRadians(D);return FVector(R*FMath::Cos(A),R*FMath::Sin(A),0);};
 Ring(12000,900);Ring(24000,1000);Ring(44000,1000);
 for(int32 I=0;I<6;++I){
 float A=I*60.f;
 // Approach each district along its radial axis, stopping at its boundary.
 Segment(P(1200,A),P(18500,A),800);
 Segment(P(22500,A),P(25500,A),800);
 Segment(P(40500,A),P(44000,A),800);
 Segment(P(24000,A+30),P(46400,A+30),900);
 // Street furniture outside district footprints and away from lift entrances.
 for(float R:{14500.f,16500.f,42000.f}){
 FVector Q=P(R,A+30)+P(650,A+120);
 Infrastructure->AddInstance(FTransform(FRotator::ZeroRotator,Q+FVector(0,0,180),FVector(.35,.35,3.6)));
 Infrastructure->AddInstance(FTransform(FRotator::ZeroRotator,Q+FVector(0,0,365),FVector(.65,.65,.35)));
 }
 }
}