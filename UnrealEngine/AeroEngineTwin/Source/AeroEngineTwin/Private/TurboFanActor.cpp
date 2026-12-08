#include "TurboFanActor.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"

ATurboFanActor::ATurboFanActor()
{
	PrimaryActorTick.bCanEverTick = false;
	JetEngineMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("EngineMesh"));
	SetRootComponent(JetEngineMesh);

}

void ATurboFanActor::BeginPlay()
{
	Super::BeginPlay();

	// Copia del material del slot 0 propia de este actor: cambiar su color no afecta
	// a otros motores que usen el mismo asset. Devuelve nullptr si el slot no tiene material.
	HealthMaterial = JetEngineMesh->CreateDynamicMaterialInstance(0);
	SetHealth(InitialHealth);
}

void ATurboFanActor::SetHealth(float Health)
{
	if (!HealthMaterial)
	{
		UE_LOG(LogTemp, Warning, TEXT("%s: no hay material seleccionado"), *GetName());
		return;
	}
	const float ClampedHealth = FMath::Clamp(Health, 0.0f, 1.0f);
	const FLinearColor Color = FLinearColor::LerpUsingHSV(CriticalColor, HealthyColor, ClampedHealth);
	HealthMaterial->SetVectorParameterValue(ColorParameterName, Color);
}
