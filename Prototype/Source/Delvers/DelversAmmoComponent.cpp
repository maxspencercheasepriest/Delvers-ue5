#include "DelversAmmoComponent.h"
#include "Net/UnrealNetwork.h"
#include "Engine/World.h"
#include "TimerManager.h"
#include "GameFramework/Actor.h"
UDelversAmmoComponent::UDelversAmmoComponent(){SetIsReplicatedByDefault(true);}
bool UDelversAmmoComponent::ConsumeRound(){
 if(!GetOwner()||!GetOwner()->HasAuthority()||!GetWorld()||Loaded<=0||GetWorld()->GetTimeSeconds()<NextShot)return false;
 GetWorld()->GetTimerManager().ClearTimer(ReloadTimer); bReloading=false;
 --Loaded; NextShot=GetWorld()->GetTimeSeconds()+.85; return true;
}
bool UDelversAmmoComponent::BeginReload(){
 if(!GetOwner()||!GetOwner()->HasAuthority()||!GetWorld()||bReloading||Loaded>=5||Shells<=0)return false;
 bReloading=true; GetWorld()->GetTimerManager().SetTimer(ReloadTimer,this,&UDelversAmmoComponent::FinishShell,.55f,true); return true;
}
void UDelversAmmoComponent::FinishShell(){
 if(Loaded<5&&Shells>0){++Loaded;--Shells;}
 if(Loaded>=5||Shells<=0){bReloading=false;GetWorld()->GetTimerManager().ClearTimer(ReloadTimer);}
}
void UDelversAmmoComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& Out) const{
 Super::GetLifetimeReplicatedProps(Out);
 DOREPLIFETIME(UDelversAmmoComponent,Loaded); DOREPLIFETIME(UDelversAmmoComponent,Shells);
 DOREPLIFETIME(UDelversAmmoComponent,Pistol); DOREPLIFETIME(UDelversAmmoComponent,Rifle);
 DOREPLIFETIME(UDelversAmmoComponent,Bolts); DOREPLIFETIME(UDelversAmmoComponent,bReloading);
}