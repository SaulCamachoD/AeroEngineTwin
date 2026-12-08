#include "TurboFanActor.h"
#include "Components/StaticMeshComponent.h"

ATurboFanActor::ATurboFanActor()
{
	PrimaryActorTick.bCanEverTick = false;
	JetEngineMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("EngineMesh"));
	SetRootComponent(JetEngineMesh);

}

void ATurboFanActor::BeginPlay()
{
	Super::BeginPlay();
	
}


