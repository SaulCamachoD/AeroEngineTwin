#pragma once

#include "CoreMinimal.h"
#include "EngineTelemetry.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "TelemetrySubsystem.generated.h"

class IWebSocket;

/** Se emite por cada mensaje válido recibido del servidor. Dynamic: también se puede usar desde UMG/Blueprints. */
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnTelemetryReceived, const FEngineTelemetry&, Telemetry);

/**
 * Único dueño de la conexión WebSocket con el servidor de telemetría (BackEnd/ws_server.py).
 *
 * Vive lo mismo que la GameInstance: se crea al arrancar el juego y se destruye al cerrarlo,
 * así la conexión sobrevive a cambios de mapa. Los actores no tocan la red: escuchan a este subsystem.
 */
UCLASS(Config = Game)
class AEROENGINETWIN_API UTelemetrySubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	/** Los actores se suscriben aquí (AddDynamic) para recibir la telemetría ya parseada. */
	UPROPERTY(BlueprintAssignable, Category = "Telemetry")
	FOnTelemetryReceived OnTelemetryReceived;

private:
	// Callbacks de IWebSocket. Se ejecutan en el game thread.
	void HandleConnected();
	void HandleConnectionError(const FString& Error);
	void HandleClosed(int32 StatusCode, const FString& Reason, bool bWasClean);
	void HandleMessage(const FString& Message);

	/** URL del servidor. Config: se puede cambiar en DefaultGame.ini sin recompilar (útil para la nube). */
	UPROPERTY(Config)
	FString ServerUrl = TEXT("ws://localhost:8765");

	/** IWebSocket no es un UObject: se gestiona con TSharedPtr (conteo de referencias), no con el GC. */
	TSharedPtr<IWebSocket> Socket;
};
