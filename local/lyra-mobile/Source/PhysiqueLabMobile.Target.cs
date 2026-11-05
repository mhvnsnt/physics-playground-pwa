using UnrealBuildTool;
public class PhysiqueLabMobileTarget : TargetRules
{
	public PhysiqueLabMobileTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("PhysiqueLabMobile");
	}
}
