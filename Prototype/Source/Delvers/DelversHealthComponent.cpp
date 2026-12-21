#include "DelversHealthComponent.h"
#include "GameFramework/Actor.h"
#include "Net/UnrealNetwork.h"
UDelversHealthComponent::UDelversHealthComponent(){SetIsReplicatedByDefault(true);}
void UDelversHealthComponent::BeginPlay(){
 Super::BeginPlay();
 if(GetOwner()->HasAuthority()){Health=FMath::Max(1.f,MaxHealth);GetOwner()->OnTakeAnyDamage.AddDynamic(this,&UDelversHealthComponent::ReceiveDamage);}
}
void UDelversHealthComponent::ReceiveDamage(AActor*,float Damage,const UDamageType*,AController*,AActor*){
 if(IsDead()||!FMath::IsFinite(Damage)||Damage<=0)return;
 Health=FMath::Max(0.f,Health-Damage);OnRep_Health();
}
void UDelversHealthComponent::OnRep_Health(){if(IsDead()&&!bDeathNotified){bDeathNotified=true;OnDeath.Broadcast();}}
void UDelversHealthComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& Out) const{Super::GetLifetimeReplicatedProps(Out);DOREPLIFETIME(UDelversHealthComponent,Health);}