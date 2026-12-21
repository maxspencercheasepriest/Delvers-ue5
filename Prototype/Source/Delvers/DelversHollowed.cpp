#include "DelversHollowed.h"
#include "DelversHealthComponent.h"
#include "DelverCharacter.h"
#include "AIController.h"
#include "EngineUtils.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
ADelversHollowed::ADelversHollowed(){
 bReplicates=true;PrimaryActorTick.bCanEverTick=true;
 AIControllerClass=AAIController::StaticClass();AutoPossessAI=EAutoPossessAI::PlacedInWorldOrSpawned;
 Health=CreateDefaultSubobject<UDelversHealthComponent>(TEXT("Health"));
 GetCharacterMovement()->MaxWalkSpeed=240;
}
void ADelversHollowed::BeginPlay(){Super::BeginPlay();Health->OnDeath.AddDynamic(this,&ADelversHollowed::Die);}
void ADelversHollowed::Die(){GetCharacterMovement()->DisableMovement();if(HasAuthority()){if(auto* AI=Cast<AAIController>(GetController()))AI->StopMovement();SetLifeSpan(10.f);}}
void ADelversHollowed::Tick(float Dt){
 Super::Tick(Dt);if(!HasAuthority()||Health->IsDead())return;
 ThinkRemaining-=Dt;if(ThinkRemaining>0)return;ThinkRemaining=.25f;
 auto* AI=Cast<AAIController>(GetController());if(!AI)return;
 ADelverCharacter* Target=nullptr;float Best=FMath::Square(DetectionRadius);
 for(TActorIterator<ADelverCharacter> It(GetWorld());It;++It){
 auto* H=It->FindComponentByClass<UDelversHealthComponent>();if(!H||H->IsDead())continue;
 float D=FVector::DistSquared(GetActorLocation(),It->GetActorLocation());
 if(D<Best&&AI->LineOfSightTo(*It)){Best=D;Target=*It;}
 }
 if(!Target){AI->StopMovement();return;}
 if(Best<=FMath::Square(AttackRange)){AI->StopMovement();if(GetWorld()->GetTimeSeconds()>=NextAttack){NextAttack=GetWorld()->GetTimeSeconds()+AttackInterval;UGameplayStatics::ApplyDamage(Target,AttackDamage,AI,this,nullptr);}}
 else AI->MoveToActor(Target,AttackRange*.65f);
}