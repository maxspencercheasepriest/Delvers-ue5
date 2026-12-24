#include "DelverCharacter.h"

#include "Components/CapsuleComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "DelversMovement.h"
#include "Engine/CollisionProfile.h"
#include "Engine/StaticMesh.h"
#include "Net/UnrealNetwork.h"
#include "UObject/ConstructorHelpers.h"

ADelverCharacter::ADelverCharacter(const FObjectInitializer& ObjectInitializer)
	: Super(ObjectInitializer.SetDefaultSubobjectClass<UDelversMovement>(ACharacter::CharacterMovementComponentName))
{
	PrimaryActorTick.bCanEverTick = true;
	bReplicates = true;
	bUseControllerRotationYaw = true;
	SpawnCollisionHandlingMethod = ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn; // a whole team shares one starting place
	BaseEyeHeight = 74.f;
	GetCapsuleComponent()->InitCapsuleSize(29.f, 88.f); // Unreal's own is 34 across the shoulders, which catches in doorways

	Lantern = CreateDefaultSubobject<UPointLightComponent>(TEXT("Lantern"));
	Lantern->SetupAttachment(GetCapsuleComponent());
	Lantern->SetRelativeLocation(FVector(8.f, -48.f, 36.f)); // on your left hip
	Lantern->SetIntensityUnits(ELightUnits::Candelas);
	Lantern->SetIntensity(7.f);
	Lantern->SetLightColor(FLinearColor(FColor(255, 168, 92)));
	Lantern->SetAttenuationRadius(1700.f);
	Lantern->SetSourceRadius(5.f);

	StandIn = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("StandIn"));
	StandIn->SetupAttachment(GetCapsuleComponent());
	StandIn->SetCollisionProfileName(UCollisionProfile::NoCollision_ProfileName);
	StandIn->SetOwnerNoSee(true);
	StandIn->SetCastShadow(false); // your own lantern hangs beside it
	StandIn->SetRelativeScale3D(FVector(.5f, .5f, 1.76f));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cylinder(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	if (Cylinder.Succeeded())
	{
		StandIn->SetStaticMesh(Cylinder.Object);
	}
}

void ADelverCharacter::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(ADelverCharacter, bLantern);
	DOREPLIFETIME_CONDITION(ADelverCharacter, Stamina, COND_OwnerOnly);
}

UDelversMovement* ADelverCharacter::Movement() const
{
	return Cast<UDelversMovement>(GetCharacterMovement());
}

void ADelverCharacter::BeginPlay()
{
	Super::BeginPlay();
	Start = GetActorLocation();
	OnRep_Lantern();
}

void ADelverCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (HasAuthority() || IsLocallyControlled())
	{
		const float Speed = GetVelocity().Size2D();
		const UDelversMovement* Move = Movement();
		Wind.Tick(FMath::Min(DeltaSeconds, .1f), Move && Move->IsSprinting() && Speed > 380.f, Speed > 20.f);
	}
	if (HasAuthority())
	{
		Stamina = Wind.Left;
		if (GetActorLocation().Z < -3400.f) // fell through something. The bottom of the mine is at -2500
		{
			GetCharacterMovement()->StopMovementImmediately();
			TeleportTo(Start, GetActorRotation());
		}
	}
}

bool ADelverCharacter::CanJumpInternal_Implementation() const
{
	return Super::CanJumpInternal_Implementation() && (bClientUpdating || Wind.CanJump()); // a step being gone over again was paid for the first time
}

void ADelverCharacter::OnJumped_Implementation()
{
	Super::OnJumped_Implementation();
	if (!bClientUpdating)
	{
		Wind.SpendJump();
	}
}

void ADelverCharacter::OnRep_Stamina()
{
	if (FMath::Abs(Stamina - Wind.Left) > 12.f) // small differences are only the time a message takes
	{
		Wind.Left = Stamina;
	}
}

void ADelverCharacter::ToggleLantern()
{
	const bool bLit = !bLantern;
	bLantern = bLit;
	OnRep_Lantern();
	if (!HasAuthority())
	{
		ServerSetLantern(bLit);
	}
}

void ADelverCharacter::ServerSetLantern_Implementation(bool bLit)
{
	bLantern = bLit;
	OnRep_Lantern();
}

void ADelverCharacter::OnRep_Lantern()
{
	Lantern->SetVisibility(bLantern);
}
