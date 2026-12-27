#pragma once

#include "CoreMinimal.h"

/** Runs the game's Python when there is no editor to do it: in the .exe, and when the project is started with -game. In the editor Unreal's own Python does this. */
namespace DelversBridge
{
	void Startup();
	void Shutdown();
}
