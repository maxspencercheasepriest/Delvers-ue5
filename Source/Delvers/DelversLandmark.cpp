#include "DelversLandmark.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "UObject/ConstructorHelpers.h"
ADelversLandmark::ADelversLandmark(){
 Geometry=CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Geometry"));SetRootComponent(Geometry);
 static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
 if(Cube.Succeeded())Geometry->SetStaticMesh(Cube.Object);
 Geometry->SetCollisionProfileName(TEXT("BlockAll"));
}
void ADelversLandmark::Box(FVector P,FVector D){Geometry->AddInstance(FTransform(FRotator::ZeroRotator,P,D/100.f));}
void ADelversLandmark::Hall(float W,float L,float H,bool Roof){
 Box(FVector(0,0,-20),FVector(W,L,40));
 for(float S:{-1.f,1.f}){
 Box(FVector(S*(W/2-15),0,H/2),FVector(30,L,H));
 for(float X:{-1.f,1.f})Box(FVector(X*(W+240)/4,S*(L/2-15),H/2),FVector((W-240)/2,30,H));
 Box(FVector(0,S*(L/2-15),(H+240)/2),FVector(240,30,H-240));
 }
 if(Roof)Box(FVector(0,0,H+15),FVector(W,L,30));
}
void ADelversLandmark::OnConstruction(const FTransform& T){
 Super::OnConstruction(T);Geometry->ClearInstances();
 switch(Kind){
 case EDelversLandmark::AssayHouse:
 Hall(1800,2200,650,true);
 for(float X:{-550.f,550.f}){Box(FVector(X,0,150),FVector(30,1000,300));Box(FVector(X,400,50),FVector(300,180,100));}break;
 case EDelversLandmark::Foundry:
 Hall(2400,3000,900,true);
 for(float X:{-750.f,750.f})for(float Y:{-900.f,0.f,900.f})Box(FVector(X,Y,180),FVector(350,350,360));break;
 case EDelversLandmark::Market:
 Box(FVector(0,0,-20),FVector(2400,2800,40));
 for(float X:{-900.f,900.f})for(float Y:{-1000.f,-500.f,0.f,500.f,1000.f}){Box(FVector(X,Y,220),FVector(40,40,440));Box(FVector(X*.65f,Y,50),FVector(300,220,100));}
 Box(FVector(0,0,460),FVector(2200,2600,40));break;
 case EDelversLandmark::Chapel:
 Hall(1400,2600,700,false);
 for(float Y:{-700.f,-350.f,0.f,350.f})for(float X:{-350.f,350.f})Box(FVector(X,Y,45),FVector(400,90,90));
 Box(FVector(0,950,60),FVector(500,250,120));break;
 case EDelversLandmark::Station:
 Hall(2200,4200,800,true);
 for(float X:{-750.f,750.f})Box(FVector(X,0,40),FVector(500,3800,80));
 for(float X:{-90.f,90.f})Box(FVector(X,0,5),FVector(12,3900,10));break;
 case EDelversLandmark::Lift:
 Hall(1000,1200,450,true);Box(FVector(0,0,10),FVector(600,600,20));
 for(float X:{-320.f,320.f})for(float Y:{-320.f,320.f})Box(FVector(X,Y,210),FVector(35,35,420));break;
 }
}