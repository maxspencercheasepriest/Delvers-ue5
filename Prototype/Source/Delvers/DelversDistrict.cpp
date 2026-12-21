#include "DelversDistrict.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SceneComponent.h"
#include "Engine/StaticMesh.h"
#include "UObject/ConstructorHelpers.h"
ADelversDistrict::ADelversDistrict(){
 SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
 Masonry=CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Masonry"));
 Timber=CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Timber"));
 Iron=CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Iron"));
 static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
 for(auto* M:{Masonry.Get(),Timber.Get(),Iron.Get()}){
 M->SetupAttachment(GetRootComponent());if(Cube.Succeeded())M->SetStaticMesh(Cube.Object);
 M->SetCollisionProfileName(TEXT("BlockAll"));
 }
}
void ADelversDistrict::Box(UInstancedStaticMeshComponent* M,FVector P,FVector D){
 M->AddInstance(FTransform(FRotator::ZeroRotator,P,D/100.f));
}
void ADelversDistrict::House(FVector O,FRandomStream& R){
 // 8 x 10 m shell with a 1.4 m entrance, rear exit and accessible ground floor.
 Box(Masonry,O+FVector(-390,0,160),FVector(20,1000,320));
 Box(Masonry,O+FVector(390,0,160),FVector(20,1000,320));
 for(float Y:{-490.f,490.f}){
 for(float X:{-235.f,235.f})Box(Masonry,O+FVector(X,Y,160),FVector(330,20,320));
 Box(Masonry,O+FVector(0,Y,280),FVector(140,20,80));
 }
 // Interior partition with a central passage.
 for(float X:{-235.f,235.f})Box(Masonry,O+FVector(X,80,140),FVector(330,20,280));
 Box(Timber,O+FVector(0,0,330),FVector(800,1000,20));
 // Some buildings have a second-storey silhouette, not yet accessible.
 if(R.FRand()<.65f){
 for(float X:{-390.f,390.f})Box(Masonry,O+FVector(X,0,480),FVector(20,1000,300));
 for(float Y:{-490.f,490.f})Box(Masonry,O+FVector(0,Y,480),FVector(800,20,300));
 Box(Timber,O+FVector(0,0,640),FVector(840,1040,20));
 }
}
void ADelversDistrict::OnConstruction(const FTransform& T){
 Super::OnConstruction(T);Masonry->ClearInstances();Timber->ClearInstances();Iron->ClearInstances();
 FRandomStream R(Seed);const int32 N=FMath::Clamp(BlocksPerSide,1,12);
 for(int32 X=0;X<N;++X)for(int32 Y=0;Y<N;++Y){
 const FVector C((X-(N-1)*.5f)*3000,(Y-(N-1)*.5f)*3000,0);
 Box(Masonry,C+FVector(0,0,-20),FVector(3000,3000,40));
 // Four houses per block, separated by alleys; central block is a plaza.
 if(X==N/2&&Y==N/2){Box(Iron,C+FVector(0,0,100),FVector(300,300,200));continue;}
 for(float DX:{-650.f,650.f})for(float DY:{-650.f,650.f}){
 if(R.FRand()<.15f){Box(Masonry,C+FVector(DX,DY,35),FVector(500,350,70));continue;}
 House(C+FVector(DX,DY,0),R);
 }
 // Low cover along street edges, leaving pedestrian gaps.
 if(R.FRand()<.5f)Box(Iron,C+FVector(1150,0,45),FVector(100,400,90));
 }
}