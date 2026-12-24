#pragma once

#include "CoreMinimal.h"
#include "Core/DelveWind.h"
#include "GameFramework/Character.h"
#include "DelverCharacter.generated.h"

class UDelversMovement;
class UPointLightComponent;
class UStaticMeshComponent;

/** You, and everybody else who is playing. The server decides; your own machine guesses ahead so that it feels immediate. */
UCLASS()
class DELVERS_API ADelverCharacter : public ACharacter
{
	GENERATED_BODY()

public:
	ADelverCharacter(const FObjectInitializer& ObjectInitializer);

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

	UDelversMovement* Movement() const;

	/** Called on your own machine when you press F. */
	void ToggleLantern();
	bool IsLanternLit() const { return bLantern; }

	Delve::FWind Wind;

protected:
	virtual bool CanJumpInternal_Implementation() const override;
	virtual void OnJumped_Implementation() override;

private:
	UFUNCTION(Server, Reliable)
	void ServerSetLantern(bool bLit);

	UFUNCTION()
	void OnRep_Lantern();

	UFUNCTION()
	void OnRep_Stamina();

	UPROPERTY(VisibleAnywhere)
	TObjectPtr<UPointLightComponent> Lantern;

	/** What the others see until the real bodies are brought across. */
	UPROPERTY(VisibleAnywhere)
	TObjectPtr<UStaticMeshComponent> StandIn;

	UPROPERTY(ReplicatedUsing = OnRep_Lantern)
	bool bLantern = true;

	/** The server's idea of your stamina. */
	UPROPERTY(ReplicatedUsing = OnRep_Stamina)
	float Stamina = 100.f;

	FVector Start = FVector::ZeroVector;
};
