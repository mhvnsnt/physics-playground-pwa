using UnrealBuildTool;
public class PhysiqueLabMobileEditorTarget : TargetRules
{
	public PhysiqueLabMobileEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.AddRange(new string[] { "PhysiqueLabMobile", "PhysiqueLabMobileEditor" });
	}
}
