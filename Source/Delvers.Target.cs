using UnrealBuildTool;

public class DelversTarget : TargetRules
{
	public DelversTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.Latest;      // whatever the installed Unreal itself was built with
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("Delvers");
	}
}
