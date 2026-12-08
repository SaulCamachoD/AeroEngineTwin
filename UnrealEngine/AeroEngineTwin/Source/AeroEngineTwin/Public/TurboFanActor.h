#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TurboFanActor.generated.h"

class UStaticMeshComponent;

UCLASS()
class AEROENGINETWIN_API ATurboFanActor : public AActor
{
	GENERATED_BODY()
	
public:	
	ATurboFanActor();

protected:
	virtual void BeginPlay() override;
	
	UPROPERTY(VisibleAnywhere,BlueprintReadOnly, Category = "EngineMesh")
	TObjectPtr<UStaticMeshComponent>JetEngineMesh;

};
