#pragma once

#include "CoreMinimal.h"
#include "EngineTelemetry.h"
#include "GameFramework/Actor.h"
#include "TurboFanActor.generated.h"

class UStaticMeshComponent;
class UMaterialInstanceDynamic;

UCLASS()
class AEROENGINETWIN_API ATurboFanActor : public AActor
{
	GENERATED_BODY()

public:
	ATurboFanActor();

	/**
	 * Actualiza el color del motor según su salud.
	 * @param Health  1 = sano (HealthyColor), 0 = falla (CriticalColor). Se limita a [0, 1].
	 */
	UFUNCTION(BlueprintCallable, Category = "Turbofan")
	void SetHealth(float Health);

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	/** Motor de C-MAPSS que representa este actor: ignora la telemetría de otros motores. */
	UPROPERTY(EditAnywhere, Category = "Turbofan", meta = (ClampMin = "1"))
	int32 UnitId = 1;

	UPROPERTY(VisibleAnywhere,BlueprintReadOnly, Category = "EngineMesh")
	TObjectPtr<UStaticMeshComponent>JetEngineMesh;

	/** Nombre del Vector Parameter en M_TurbofanHealth. Debe coincidir exactamente con el material. */
	UPROPERTY(EditDefaultsOnly, Category = "Turbofan")
	FName ColorParameterName = TEXT("HealthColor");

	UPROPERTY(EditAnywhere, Category = "Turbofan")
	FLinearColor HealthyColor = FLinearColor::Green;

	UPROPERTY(EditAnywhere, Category = "Turbofan")
	FLinearColor CriticalColor = FLinearColor::Red;

	/** Salud aplicada en BeginPlay. Sirve para probar colores en PIE antes de tener el WebSocket. */
	UPROPERTY(EditAnywhere, Category = "Turbofan", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float InitialHealth = 1.0f;

private:
	/** Callback de UTelemetrySubsystem::OnTelemetryReceived. UFUNCTION: obligatorio para AddDynamic. */
	UFUNCTION()
	void HandleTelemetry(const FEngineTelemetry& Telemetry);

	/** Instancia dinámica propia de este motor. Transient: se crea en runtime y no se guarda en el mapa. */
	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> HealthMaterial;
};
