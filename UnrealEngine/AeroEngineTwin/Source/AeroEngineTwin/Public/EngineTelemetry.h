#pragma once

#include "CoreMinimal.h"
#include "EngineTelemetry.generated.h"

/**
 * Un ciclo de telemetría de un motor, tal como lo envía BackEnd/ws_server.py (build_message).
 *
 * Los nombres de las propiedades deben coincidir con las claves del JSON
 * ("unit", "cycle", "health", "sensors"): FJsonObjectConverter las relaciona por nombre.
 */
USTRUCT(BlueprintType)
struct FEngineTelemetry
{
	GENERATED_BODY()

	/** Número de motor en C-MAPSS. */
	UPROPERTY(BlueprintReadOnly, Category = "Telemetry")
	int32 Unit = 0;

	/** Ciclo de vuelo actual. */
	UPROPERTY(BlueprintReadOnly, Category = "Telemetry")
	int32 Cycle = 0;

	/** Salud normalizada: 1 = sano, 0 = falla. Es lo que recibe ATurboFanActor::SetHealth. */
	UPROPERTY(BlueprintReadOnly, Category = "Telemetry")
	float Health = 1.0f;

	/** Valores crudos de VIS_SENSORS, por nombre ("s15", "s2", ...). */
	UPROPERTY(BlueprintReadOnly, Category = "Telemetry")
	TMap<FString, float> Sensors;
};
