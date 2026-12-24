#include "DelversPlayerController.h"

#include "DelverCharacter.h"
#include "DelversMovement.h"
#include "InputCoreTypes.h"

void ADelversPlayerController::BeginPlay()
{
	Super::BeginPlay();
	if (IsLocalController())
	{
		SetInputMode(FInputModeGameOnly());
		bShowMouseCursor = false;
	}
}

void ADelversPlayerController::PlayerTick(float DeltaTime)
{
	Super::PlayerTick(DeltaTime);
	ADelverCharacter* Delver = Cast<ADelverCharacter>(GetPawn());
	if (!Delver)
	{
		return;
	}

	float MouseX = 0.f, MouseY = 0.f;
	GetInputMouseDelta(MouseX, MouseY);
	FRotator Look = GetControlRotation();
	Look.Yaw += MouseX * 2.5f;
	Look.Pitch = FMath::Clamp(FRotator::NormalizeAxis(Look.Pitch) + MouseY * 2.5f, -85.f, 85.f);
	Look.Roll = 0.f;
	SetControlRotation(Look);

	const float Ahead = (IsInputKeyDown(EKeys::W) ? 1.f : 0.f) - (IsInputKeyDown(EKeys::S) ? 1.f : 0.f);
	const float Side = (IsInputKeyDown(EKeys::D) ? 1.f : 0.f) - (IsInputKeyDown(EKeys::A) ? 1.f : 0.f);
	const FRotator Flat(0.f, Look.Yaw, 0.f);
	Delver->AddMovementInput(Flat.Vector(), Ahead);
	Delver->AddMovementInput(Flat.RotateVector(FVector::RightVector), Side);

	const bool bCrouch = IsInputKeyDown(EKeys::LeftControl) || IsInputKeyDown(EKeys::C);
	if (bCrouch)
	{
		Delver->Crouch();
	}
	else
	{
		Delver->UnCrouch();
	}
	if (UDelversMovement* Move = Delver->Movement())
	{
		Move->bWantsSprint = IsInputKeyDown(EKeys::LeftShift) && Ahead > 0.f && !bCrouch;
	}

	const bool bJump = IsInputKeyDown(EKeys::SpaceBar);
	if (bJump != bJumpWasDown)
	{
		bJumpWasDown = bJump;
		if (bJump)
		{
			Delver->Jump();
		}
		else
		{
			Delver->StopJumping();
		}
	}
	if (WasInputKeyJustPressed(EKeys::F))
	{
		Delver->ToggleLantern();
	}
}
