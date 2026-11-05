using UnrealBuildTool;
public class PhysiqueLabMobileEditor : ModuleRules
{
	public PhysiqueLabMobileEditor(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PrivateDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "UnrealEd", "PhysiqueLabMobile" });
	}
}
