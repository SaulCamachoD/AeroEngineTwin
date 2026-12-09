#include "TurboFanActor.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "TelemetrySubsystem.h"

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

	// Escuchar la telemetría: el subsystem es el único dueño de la conexión.
	if (UTelemetrySubsystem* TelemetrySubsystem = GetGameInstance()->GetSubsystem<UTelemetrySubsystem>())
	{
		TelemetrySubsystem->OnTelemetryReceived.AddDynamic(this, &ATurboFanActor::HandleTelemetry);
	}
}

void ATurboFanActor::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	// Mismo principio que Deinitialize en el subsystem: dejar de escuchar antes de desaparecer.
	if (const UGameInstance* GameInstance = GetGameInstance())
	{
		if (UTelemetrySubsystem* Telemetry = GameInstance->GetSubsystem<UTelemetrySubsystem>())
		{
			Telemetry->OnTelemetryReceived.RemoveDynamic(this, &ATurboFanActor::HandleTelemetry);
		}
	}

	Super::EndPlay(EndPlayReason);
}

void ATurboFanActor::HandleTelemetry(const FEngineTelemetry& Telemetry)
{	
	if (Telemetry.Unit != UnitId)
	{
		return;
	}

	SetHealth(Telemetry.Health);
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
