using UnrealBuildTool;
public class DelversTarget : TargetRules {
 public DelversTarget(TargetInfo Target) : base(Target) {
 Type = TargetType.Game; DefaultBuildSettings = BuildSettingsVersion.V5; ExtraModuleNames.Add("Delvers");
 }
}