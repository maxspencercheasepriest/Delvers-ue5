#include "DelverCharacter.h"
#include "Camera/CameraComponent.h"
#include "Components/InputComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Net/UnrealNetwork.h"
ADelverCharacter::ADelverCharacter(){
 PrimaryActorTick.bCanEverTick=true; bReplicates=true;
 Camera=CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
 Camera->SetupAttachment(GetRootComponent()); Camera->SetRelativeLocation(FVector(0,0,64)); Camera->bUsePawnControlRotation=true;
 bUseControllerRotationYaw=true;
 GetCharacterMovement()->MaxWalkSpeed=340; GetCharacterMovement()->MaxWalkSpeedCrouched=170; GetCharacterMovement()->JumpZVelocity=420; GetCharacterMovement()->GravityScale=1400.f/980.f; GetCharacterMovement()->GetNavAgentPropertiesRef().bCanCrouch=true;
}
void ADelverCharacter::SetupPlayerInputComponent(UInputComponent* I){
 Super::SetupPlayerInputComponent(I);
 I->BindAxis("Forward",this,&ADelverCharacter::Forward); I->BindAxis("Right",this,&ADelverCharacter::Right);
 I->BindAxis("Turn",this,&APawn::AddControllerYawInput); I->BindAxis("Look",this,&APawn::AddControllerPitchInput);
 I->BindAction("Jump",IE_Pressed,this,&ACharacter::Jump); I->BindAction("Jump",IE_Released,this,&ACharacter::StopJumping);
 I->BindAction("Sprint",IE_Pressed,this,&ADelverCharacter::StartSprint); I->BindAction("Sprint",IE_Released,this,&ADelverCharacter::StopSprint);
 I->BindAction("Crouch",IE_Pressed,this,&ADelverCharacter::StartCrouch); I->BindAction("Crouch",IE_Released,this,&ADelverCharacter::StopCrouch);
}
void ADelverCharacter::Forward(float V){AddMovementInput(GetActorForwardVector(),V);}
void ADelverCharacter::Right(float V){AddMovementInput(GetActorRightVector(),V);}
void ADelverCharacter::StartSprint(){ServerSprint(true);}
void ADelverCharacter::StopSprint(){ServerSprint(false);}
void ADelverCharacter::StartCrouch(){StopSprint(); Crouch();}
void ADelverCharacter::StopCrouch(){UnCrouch();}
void ADelverCharacter::ServerSprint_Implementation(bool bEnable){bSprinting=bEnable && Stamina>10 && !bIsCrouched; OnRep_Sprint();}
void ADelverCharacter::OnRep_Sprint(){GetCharacterMovement()->MaxWalkSpeed=bSprinting?600:340;}
void ADelverCharacter::Tick(float Dt){
 Super::Tick(Dt); if(!HasAuthority())return;
 if(bSprinting && bIsCrouched){bSprinting=false; OnRep_Sprint();}
 Stamina=FMath::Clamp(Stamina+(bSprinting && GetVelocity().SizeSquared2D()>100.f?-18.f:12.f)*Dt,0.f,100.f);
 if(bSprinting && Stamina<=0){bSprinting=false; OnRep_Sprint();}
}
void ADelverCharacter::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& Out) const {
 Super::GetLifetimeReplicatedProps(Out); DOREPLIFETIME(ADelverCharacter,Stamina); DOREPLIFETIME(ADelverCharacter,bSprinting);
}