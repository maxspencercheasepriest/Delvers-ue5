using UnrealBuildTool;
public class DelversEditorTarget : TargetRules {
 public DelversEditorTarget(TargetInfo Target) : base(Target) {
 Type = TargetType.Editor; DefaultBuildSettings = BuildSettingsVersion.V5; ExtraModuleNames.Add("Delvers");
 }
}