using UnrealBuildTool;
public class PhysiqueLabMobile : ModuleRules
{
	public PhysiqueLabMobile(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "DeveloperSettings", "ModularGameplay", "GameFeatures", "EnhancedInput" });
	}
}
