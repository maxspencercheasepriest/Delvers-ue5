using UnrealBuildTool;

public class DelversEditorTarget : TargetRules
{
	public DelversEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.Latest;      // whatever the installed Unreal itself was built with
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("Delvers");
	}
}
