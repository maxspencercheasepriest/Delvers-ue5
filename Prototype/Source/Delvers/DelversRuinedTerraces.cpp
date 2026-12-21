#include "DelversRuinedTerraces.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SceneComponent.h"
#include "Engine/StaticMesh.h"
#include "UObject/ConstructorHelpers.h"
ADelversRuinedTerraces::ADelversRuinedTerraces(){
 SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
 Stone=CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Stone"));
 Iron=CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Iron"));
 Water=CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Water"));
 static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
 for(auto* M:{Stone.Get(),Iron.Get(),Water.Get()}){
 M->SetupAttachment(GetRootComponent());if(Cube.Succeeded())M->SetStaticMesh(Cube.Object);
 M->SetCollisionProfileName(TEXT("BlockAll"));
 }
 Water->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}
void ADelversRuinedTerraces::Box(UInstancedStaticMeshComponent* M,FVector P,FVector D,FRotator R){M->AddInstance(FTransform(R,P,D/100.f));}
void ADelversRuinedTerraces::Ramp(FVector A,FVector B,float W){
 FVector D=B-A; FRotator R=D.Rotation();
 Box(Iron,(A+B)*.5f-R.RotateVector(FVector(0,0,15)),FVector(D.Size()+20,W,30),R);
}
void ADelversRuinedTerraces::OnConstruction(const FTransform& T){
 Super::OnConstruction(T);Stone->ClearInstances();Iron->ClearInstances();Water->ClearInstances();
 FRandomStream R(Seed);
 const float Z[]={-2700,-1700,-700,0,600,1400,2200};
 // Local vertical slice, 160 m across. Offset terraces leave a central void.
 for(int32 L=0;L<7;++L){
 float Inner=1800+L*250;
 for(int32 S=0;S<4;++S){
 float A=S*90.f;FRotator Rot(0,A,0);
 auto P=[&](float X,float Y,float H){return Rot.RotateVector(FVector(X,Y,H));};
 for(int32 I=-3;I<=3;++I){
 bool Gap=(I!=0&&R.FRand()<.18f);
 if(Gap)continue;
 float X=Inner+1800,Y=I*1800;
 Box(Stone,P(X,Y,Z[L]-30),FVector(3600,1800,60),Rot);
 if(I!=0){
 Box(Stone,P(X+1400,Y,Z[L]+160),FVector(40,1500,320),Rot);
 for(int32 J=0;J<3;++J)Box(Stone,P(X+R.FRandRange(-900,900),Y+R.FRandRange(-650,650),Z[L]+35),FVector(R.FRandRange(80,220),R.FRandRange(80,200),70),FRotator(R.FRandRange(-15,15),R.FRandRange(0,360),0));
 }
 if(L==2&&I%2==0)Box(Water,P(X,Y,Z[L]+8),FVector(3500,1750,2),Rot);
 }
 if(L<6){
 float Run=FMath::Max(1800.f,(Z[L+1]-Z[L])*2.5f);
 Ramp(P(Inner+2200,-Run*.5f,Z[L]),P(Inner+2200,Run*.5f,Z[L+1]),240);
 }
 }
 }
}