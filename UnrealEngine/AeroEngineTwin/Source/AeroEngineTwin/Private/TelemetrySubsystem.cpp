#include "TelemetrySubsystem.h"
#include "IWebSocket.h"
#include "JsonObjectConverter.h"
#include "WebSocketsModule.h"

void UTelemetrySubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Socket = FWebSocketsModule::Get().CreateWebSocket(ServerUrl);
	Socket->OnConnected().AddUObject(this, &UTelemetrySubsystem::HandleConnected);
	Socket->OnConnectionError().AddUObject(this, &UTelemetrySubsystem::HandleConnectionError);
	Socket->OnClosed().AddUObject(this, &UTelemetrySubsystem::HandleClosed);
	Socket->OnMessage().AddUObject(this, &UTelemetrySubsystem::HandleMessage);
	Socket->Connect();
}

void UTelemetrySubsystem::Deinitialize()
{
	if (Socket.IsValid())
	{
		// Quitar los bindings antes de cerrar: este objeto está por destruirse y el socket
		// podría disparar OnClosed después, llamando a un objeto que ya no existe.
		Socket->OnConnected().RemoveAll(this);
		Socket->OnConnectionError().RemoveAll(this);
		Socket->OnClosed().RemoveAll(this);
		Socket->OnMessage().RemoveAll(this);
		Socket->Close();
		Socket.Reset();
	}

	Super::Deinitialize();
}

void UTelemetrySubsystem::HandleConnected()
{
	UE_LOG(LogTemp, Log, TEXT("Telemetría: conectado a %s"), *ServerUrl);
}

void UTelemetrySubsystem::HandleConnectionError(const FString& Error)
{
	UE_LOG(LogTemp, Warning, TEXT("Telemetría: no se pudo conectar a %s (%s)"), *ServerUrl, *Error);
}

void UTelemetrySubsystem::HandleClosed(int32 StatusCode, const FString& Reason, bool bWasClean)
{
	UE_LOG(LogTemp, Log, TEXT("Telemetría: conexión cerrada (código %d, limpio: %s) %s"),
		StatusCode, bWasClean ? TEXT("sí") : TEXT("no"), *Reason);
}

void UTelemetrySubsystem::HandleMessage(const FString& Message)
{
	FEngineTelemetry Telemetry;
	if (!FJsonObjectConverter::JsonObjectStringToUStruct(Message, &Telemetry,0,0,true))
	{
		UE_LOG(LogTemp, Warning, TEXT("Telemetría: mensaje inválido, se descarta: %s"), *Message);
		return;
	}
	UE_LOG(LogTemp, Log, TEXT("Telemetría: motor %d, ciclo %d, salud %.3f"),
		Telemetry.Unit, Telemetry.Cycle, Telemetry.Health); 

	OnTelemetryReceived.Broadcast(Telemetry);
}
