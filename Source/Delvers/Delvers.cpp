#include "DelversBridge.h"
#include "Modules/ModuleManager.h"

class FDelversModule : public FDefaultGameModuleImpl
{
public:
	virtual void StartupModule() override
	{
		DelversBridge::Startup();
	}

	virtual void ShutdownModule() override
	{
		DelversBridge::Shutdown();
	}
};

IMPLEMENT_PRIMARY_GAME_MODULE(FDelversModule, Delvers, "Delvers");
