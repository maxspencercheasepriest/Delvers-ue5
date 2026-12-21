#include "DelversCity.h"
#include "DelversRoads.h"
#include "DelversDistrict.h"
#include "DelversLandmark.h"
#include "DelversCityBlockout.h"
#include "Components/ChildActorComponent.h"
#include "Components/SceneComponent.h"
ADelversCity::ADelversCity(){CityRoot=CreateDefaultSubobject<USceneComponent>(TEXT("CityRoot"));SetRootComponent(CityRoot);}
void ADelversCity::AddDistrict(FVector P,float Yaw,int32 Index){
 auto* C=NewObject<UChildActorComponent>(this);
 C->CreationMethod=EComponentCreationMethod::UserConstructionScript;
 C->SetupAttachment(CityRoot);C->SetRelativeLocation(P);C->SetRelativeRotation(FRotator(0,Yaw,0));
 C->SetChildActorClass(ADelversDistrict::StaticClass());C->RegisterComponent();
 if(auto* D=Cast<ADelversDistrict>(C->GetChildActor())){D->Seed=Seed+Index*7919;D->BlocksPerSide=DistrictBlocks;D->OnConstruction(D->GetActorTransform());}
}
void ADelversCity::AddLandmark(FVector P,float Yaw,uint8 Kind){
 auto* C=NewObject<UChildActorComponent>(this);
 C->CreationMethod=EComponentCreationMethod::UserConstructionScript;
 C->SetupAttachment(CityRoot);C->SetRelativeLocation(P);C->SetRelativeRotation(FRotator(0,Yaw,0));
 C->SetChildActorClass(ADelversLandmark::StaticClass());C->RegisterComponent();
 if(auto* L=Cast<ADelversLandmark>(C->GetChildActor())){L->Kind=static_cast<EDelversLandmark>(Kind);L->OnConstruction(L->GetActorTransform());}
}
void ADelversCity::OnConstruction(const FTransform& T){
 Super::OnConstruction(T);
 TArray<UChildActorComponent*> Old;GetComponents<UChildActorComponent>(Old);
 for(auto* C:Old)if(C->CreationMethod==EComponentCreationMethod::UserConstructionScript)C->DestroyComponent();
 auto* Floor=NewObject<UChildActorComponent>(this);Floor->CreationMethod=EComponentCreationMethod::UserConstructionScript;
 Floor->SetupAttachment(CityRoot);Floor->SetChildActorClass(ADelversCityBlockout::StaticClass());Floor->RegisterComponent();
 auto* Roads=NewObject<UChildActorComponent>(this);
 Roads->CreationMethod=EComponentCreationMethod::UserConstructionScript;
 Roads->SetupAttachment(CityRoot);Roads->SetChildActorClass(ADelversRoads::StaticClass());Roads->RegisterComponent();
 auto Polar=[](float Radius,float Angle){float A=FMath::DegreesToRadians(Angle);return FVector(Radius*FMath::Cos(A),Radius*FMath::Sin(A),0);};
 for(int32 I=0;I<6;++I){
 float A=I*60.f;
 AddDistrict(Polar(33000,A),A,I);
 if(I<4)AddLandmark(Polar(21000,A),A,static_cast<uint8>(I+1));
 AddLandmark(Polar(47000,A+30.f),A+30.f,static_cast<uint8>(EDelversLandmark::Lift));
 }
 AddLandmark(FVector::ZeroVector,0,static_cast<uint8>(EDelversLandmark::AssayHouse));
}