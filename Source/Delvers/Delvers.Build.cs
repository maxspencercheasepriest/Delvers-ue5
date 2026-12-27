using UnrealBuildTool;

public class Delvers : ModuleRules
{
	public Delvers(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "InputCore" });
		PublicIncludePaths.Add(ModuleDirectory);

		// what the game reads from beside itself while it runs, so that it is copied along with the .exe
		RuntimeDependencies.Add("$(ProjectDir)/ThirdParty/Python/Win64/...", StagedFileType.NonUFS);
		RuntimeDependencies.Add("$(ProjectDir)/Art/lantern_row.tsv", StagedFileType.NonUFS);
		RuntimeDependencies.Add("$(ProjectDir)/Art/Menu/Menu.json", StagedFileType.NonUFS);
		RuntimeDependencies.Add("$(ProjectDir)/Art/Sounds/...", StagedFileType.NonUFS);
		RuntimeDependencies.Add("$(ProjectDir)/Art/MySounds/...", StagedFileType.NonUFS);
	}
}
