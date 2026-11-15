#!/usr/bin/env python3
"""Face/tongue ARKit-52 mapping tables for Physique Lab. Private only.
Every bone/morph name below was copied from a parsed GLB JSON chunk or a
read-only headless-Blender dump of the source file named in each output.
No name was invented. Kinds: mapped = a control whose name denotes that
region/action; candidate = a control exists for the region but the exact
ARKit action is a shared/secondary use or its deformation is unverified
(no animation was applied in this job); unmapped = no counterpart found.
Mapping is by name + rig structure only; rotation axes, directions and
weights are NOT verified here and must be tested by the animation job.
"""
import json, os
OUT = os.path.expanduser("~/workspace/face-tongue-wiring/mappings")
ARKIT = ["jawOpen","jawForward","jawLeft","jawRight",
 "mouthClose","mouthFunnel","mouthPucker","mouthLeft","mouthRight",
 "mouthSmileLeft","mouthSmileRight","mouthFrownLeft","mouthFrownRight",
 "mouthDimpleLeft","mouthDimpleRight","mouthStretchLeft","mouthStretchRight",
 "mouthRollLower","mouthRollUpper","mouthShrugLower","mouthShrugUpper",
 "mouthPressLeft","mouthPressRight","mouthLowerDownLeft","mouthLowerDownRight",
 "mouthUpperUpLeft","mouthUpperUpRight",
 "browDownLeft","browDownRight","browInnerUp","browOuterUpLeft","browOuterUpRight",
 "cheekPuff","cheekSquintLeft","cheekSquintRight",
 "eyeBlinkLeft","eyeBlinkRight","eyeSquintLeft","eyeSquintRight",
 "eyeWideLeft","eyeWideRight","eyeLookDownLeft","eyeLookDownRight",
 "eyeLookInLeft","eyeLookInRight","eyeLookOutLeft","eyeLookOutRight",
 "eyeLookUpLeft","eyeLookUpRight",
 "noseSneerLeft","noseSneerRight","tongueOut"]
assert len(ARKIT) == 52, len(ARKIT)

def M(t, kind="mapped", note=""):
    return {"targets": t, "kind": kind, "note": note}
def U(note=""):
    return {"targets": [], "kind": "unmapped", "note": note}
def C(t, note=""):
    return {"targets": t, "kind": "candidate", "note": note}

# ---------------- QHALA (main rig qhala_rig, GLB) ----------------
def seg(p, sides=(".l",".r")):
    return [f"{p}{s}" for s in sides]
QH_U = [f"lip_upper_0{i}.l" for i in range(1,6)] + [f"lip_upper_0{i}.r" for i in range(1,6)]
QH_L = [f"lip_lower_0{i}.l" for i in range(1,6)] + [f"lip_lower_0{i}.r" for i in range(1,6)]
QH_U_L = [f"lip_upper_0{i}.l" for i in range(1,6)]
QH_U_R = [f"lip_upper_0{i}.r" for i in range(1,6)]
QH_L_L = [f"lip_lower_0{i}.l" for i in range(1,6)]
QH_L_R = [f"lip_lower_0{i}.r" for i in range(1,6)]
QH_TONGUE_MAIN = ["tongue00","tongue01","tongue02","tongue03","tongue04","tongue05","tongue06","tongue07","tongue08","tongue09","tongue10","tongue11","tongue12","tongue13","tongue14","tongue00-master","tongue.base","tongue00-start","tongue00-end-twist"]
QH_TONGUE_DEF = [f"DEF-tongue{i:02d}" for i in range(15)]
QH_TONGUE_ORG = ["ORG-tongue.base"] + [f"ORG-tongue{i:02d}" for i in range(15)]
QH_TONGUE_MCH = ["MCH-tongue00.ik","MCH-tongue01.ik","MCH-tongue02.ik","MCH-tongue03.ik","MCH-tongue04.ik","MCH-tongue05.ik","MCH-tongue06.ik","MCH-tongue07.ik","MCH-tongue08.ik","MCH-tongue09.ik","MCH-tongue10.ik","MCH-tongue11.ik","MCH-tongue12.ik","MCH-tongue13.ik","MCH-tongue14.ik"]
QH_TONGUE_MISC = ["tongue00-end01","tongue00-end02","tongue00-end03","tongue00-end","tongue00-mid01","tongue00-mid02","tongue00-mid03","tongue00-start01","tongue00-start02","tongue00-start03",
 "MCH-tongue00-end01.parent","MCH-tongue00-end02.parent","MCH-tongue00-end03.parent","MCH-tongue00-end.parent","MCH-tongue00-mid01.parent","MCH-tongue00-mid02.parent","MCH-tongue00-mid03.parent","MCH-tongue00-start01.parent","MCH-tongue00-start02.parent","MCH-tongue00-start03.parent",
 "MCH-tongue00-end-twist.stretch","MCH-tongue00-end.psocket","MCH-tongue00-end01.hook","MCH-tongue00-end02.hook","MCH-tongue00-end03.hook","MCH-tongue00-start.psocket","MCH-tongue00-start01.hook","MCH-tongue00-start02.hook","MCH-tongue00-start03.hook"]
QH_TONGUE_META = ["tongue.base"] + [f"tongue{i:02d}" for i in range(15)]
QH_TONGUE_ALL = sorted(set(QH_TONGUE_MAIN + QH_TONGUE_DEF + QH_TONGUE_ORG + QH_TONGUE_MCH + QH_TONGUE_MISC + QH_TONGUE_META))
# sanity: main-rig tongue joints = 94 (ranking unique count); second rig's
# 16 names (tongue.base + tongue00-14) are a subset of the main rig's names,
# so unique across rigs is also 94 and the per-skin sum is 94+16=110.
assert len(QH_TONGUE_ALL) == 94, len(QH_TONGUE_ALL)
assert set(QH_TONGUE_META) <= set(QH_TONGUE_ALL)
QH_LIDU_L = [f"eyelid_upper_0{i}.l" for i in range(1,6)]
QH_LIDU_R = [f"eyelid_upper_0{i}.r" for i in range(1,6)]
QH_LIDL_L = [f"eyelid_lower_0{i}.l" for i in range(1,6)]
QH_LIDL_R = [f"eyelid_lower_0{i}.r" for i in range(1,6)]
QH_CHEEK_L = ["cheek_master.l","cheek_01.l","cheek_02.l","cheek_03.l","cheek_04.l","cheek_05.l","cheek_bone_master.l","cheek_bone_01.l","cheek_bone_02.l","cheek_bone_03.l"]
QH_CHEEK_R = ["cheek_master.r","cheek_01.r","cheek_02.r","cheek_03.r","cheek_04.r","cheek_05.r","cheek_bone_master.r","cheek_bone_01.r","cheek_bone_02.r","cheek_bone_03.r"]
qhala_map = {
 "jawOpen": M(["jaw"], note="Control bone; DEF-jaw is the deforming bone."),
 "jawForward": C(["jaw"], note="No dedicated protrusion bone; jaw rotation only."),
 "jawLeft": C(["jaw"], note="No dedicated lateral jaw bone; jaw rotation only."),
 "jawRight": C(["jaw"], note="No dedicated lateral jaw bone; jaw rotation only."),
 "mouthClose": M(["lip_upper_master","lip_lower_master"] + QH_U + QH_L, note="Lip segments close toward each other; jaw also closes."),
 "mouthFunnel": M(["lip_upper_out","lip_lower_out","lip_corner_out.l","lip_corner_out.r"], note="Dedicated *_out lip bones exist in this rig."),
 "mouthPucker": M(["lip_corner.l","lip_corner.r"] + QH_U + QH_L, note="Corners inward + lip segments."),
 "mouthLeft": M(["lip_corner.l","lip_corner_out.l"] + QH_U_L + QH_L_L),
 "mouthRight": M(["lip_corner.r","lip_corner_out.r"] + QH_U_R + QH_L_R),
 "mouthSmileLeft": M(["lip_corner.l","lip_corner_out.l"]),
 "mouthSmileRight": M(["lip_corner.r","lip_corner_out.r"]),
 "mouthFrownLeft": M(["lip_corner.l"], note="Same corner bone as smile; direction is opposite and unverified here."),
 "mouthFrownRight": M(["lip_corner.r"], note="Same corner bone as smile; direction is opposite and unverified here."),
 "mouthDimpleLeft": M(["lip_corner_out.l"]),
 "mouthDimpleRight": M(["lip_corner_out.r"]),
 "mouthStretchLeft": M(["lip_corner_out.l"] + QH_U_L + QH_L_L),
 "mouthStretchRight": M(["lip_corner_out.r"] + QH_U_R + QH_L_R),
 "mouthRollLower": M(["lip_lower_master"] + QH_L, note="lip_lower_out also exists for the roll-out component."),
 "mouthRollUpper": M(["lip_upper_master"] + QH_U, note="lip_upper_out also exists for the roll-out component."),
 "mouthShrugLower": M(["lip_lower_master"] + QH_L),
 "mouthShrugUpper": M(["lip_upper_master"] + QH_U),
 "mouthPressLeft": M(["lip_corner.l"] + QH_U_L + QH_L_L),
 "mouthPressRight": M(["lip_corner.r"] + QH_U_R + QH_L_R),
 "mouthLowerDownLeft": M(QH_L_L), "mouthLowerDownRight": M(QH_L_R),
 "mouthUpperUpLeft": M(QH_U_L), "mouthUpperUpRight": M(QH_U_R),
 "browDownLeft": M(["eyebrow_lower.L","eyebrow_01.l"], note="eyebrow_lower + innermost segment."),
 "browDownRight": M(["eyebrow_lower.R","eyebrow_01.r"]),
 "browInnerUp": M(["eyebrow_01.l","eyebrow_01.r","eyebrow_lower.L","eyebrow_lower.R"], note="01 = innermost brow segment; inner/outer order by segment number, not separately verified."),
 "browOuterUpLeft": M(["eyebrow_outer.l","eyebrow_04.l"]),
 "browOuterUpRight": M(["eyebrow_outer.r","eyebrow_04.r"]),
 "cheekPuff": C(["cheek_forward_master.l","cheek_forward_master.r"], note="cheek_forward is the forward-moving cheek control; a true puff (inflation) control does not exist by name."),
 "cheekSquintLeft": M(QH_CHEEK_L), "cheekSquintRight": M(QH_CHEEK_R),
 "eyeBlinkLeft": M(["eyelid_upper_master.l","eyelid_lower_master.l"] + QH_LIDU_L + QH_LIDL_L),
 "eyeBlinkRight": M(["eyelid_upper_master.r","eyelid_lower_master.r"] + QH_LIDU_R + QH_LIDL_R),
 "eyeSquintLeft": M(QH_LIDL_L + ["cheek_01.l","cheek_02.l"]),
 "eyeSquintRight": M(QH_LIDL_R + ["cheek_01.r","cheek_02.r"]),
 "eyeWideLeft": M(["eyelid_upper_master.l"] + QH_LIDU_L, note="Same upper-lid bones as blink; direction is opposite and unverified here."),
 "eyeWideRight": M(["eyelid_upper_master.r"] + QH_LIDU_R, note="Same upper-lid bones as blink; direction is opposite and unverified here."),
 "eyeLookDownLeft": M(["eye.l"]), "eyeLookDownRight": M(["eye.r"]),
 "eyeLookInLeft": M(["eye.l"]), "eyeLookInRight": M(["eye.r"]),
 "eyeLookOutLeft": M(["eye.l"]), "eyeLookOutRight": M(["eye.r"]),
 "eyeLookUpLeft": M(["eye.l"]), "eyeLookUpRight": M(["eye.r"]),
 "noseSneerLeft": M(["nose_side.l","nose_tip.l"]), "noseSneerRight": M(["nose_side.r","nose_tip.r"]),
 "tongueOut": M(QH_TONGUE_MAIN, note="Control chain tongue00-14. Deforming chain is DEF-tongue00-14; IK chain is MCH-tongue00.ik-14.ik. Drive the control chain in Three.js; do not drive DEF/MCH/ORG directly unless the rig test says so."),
}
qhala = {"model":"Qhala","slug":"qhala","control_type":"bone (Rigify, two rigs in one GLB)",
 "source_file":"qhala-complete-100/qhala_phone_complete.glb (skins: qhala_rig 1463 joints; cobra_girl_metarig 774 joints)",
 "verification":"VERIFIED from file (GLB JSON-chunk parse)",
 "face_bones_main_rig":695,"mouth_bones_main_rig":241,"face_bones_unique":697,
 "tongue":{"count_main_rig":94,"count_second_rig":16,"count_unique_across_rigs":94,"count_sum_across_rigs":110,
   "control_chain":["tongue00","tongue01","tongue02","tongue03","tongue04","tongue05","tongue06","tongue07","tongue08","tongue09","tongue10","tongue11","tongue12","tongue13","tongue14"],
   "deforming_chain":QH_TONGUE_DEF,"ik_chain":QH_TONGUE_MCH,"org_chain":QH_TONGUE_ORG,
   "second_rig_chain":QH_TONGUE_META,"all_tongue_bone_names_main_rig":sorted(set(QH_TONGUE_MAIN+QH_TONGUE_DEF+QH_TONGUE_ORG+QH_TONGUE_MCH+QH_TONGUE_MISC)),
   "note":"No bone named chin or teeth was found in either Qhala skin; chin/teeth actions have no dedicated bone and are not mapped to one."},
 "mouth":{"upper_lip_segments_L":QH_U_L,"upper_lip_segments_R":QH_U_R,"lower_lip_segments_L":QH_L_L,"lower_lip_segments_R":QH_L_R,
   "upper_lip_master":["lip_upper_master","lip_upper_midpoint"],"lower_lip_master":["lip_lower_master","lip_lower_midpoint"],
   "upper_lip_out":["lip_upper_out"]+[f"lip_upper_out_0{i}.l" for i in range(1,6)]+[f"lip_upper_out_0{i}.r" for i in range(1,6)],
   "lower_lip_out":["lip_lower_out"]+[f"lip_lower_out_0{i}.l" for i in range(1,5)]+[f"lip_lower_out_0{i}.r" for i in range(1,5)],
   "corners":["lip_corner.l","lip_corner.r","lip_corner_out.l","lip_corner_out.r"],
   "jaw":["jaw"],"chin":[],"teeth":[],
   "deforming_mouth_bones":["DEF-jaw","DEF-lip_corner.l","DEF-lip_corner.r","DEF-lip_corner_out.l","DEF-lip_corner_out.r","DEF-lip_lower","DEF-lip_upper"]+[f"DEF-lip_lower_0{i}.l" for i in range(1,6)]+[f"DEF-lip_lower_0{i}.r" for i in range(1,6)]+[f"DEF-lip_upper_0{i}.l" for i in range(1,6)]+[f"DEF-lip_upper_0{i}.r" for i in range(1,6)],
   "note":"DEF-only face count in the main rig is 147 (ranking). Full MCH/ORG duplicates are in the GLB but are mechanism/original layers, not independent controls; they are not listed per ARKit row."},
 "brows":{"left":["eyebrow_master.l","eyebrow_01.l","eyebrow_02.l","eyebrow_03.l","eyebrow_04.l","eyebrow_lower.L","eyebrow_outer.l","eyebrow_upper.L"],
   "right":["eyebrow_master.r","eyebrow_01.r","eyebrow_02.r","eyebrow_03.r","eyebrow_04.r","eyebrow_lower.R","eyebrow_outer.r","eyebrow_upper.R"]},
 "eyes":{"eyeballs":["eye.l","eye.r"],"eyetargets":["eyetarget.l","eyetarget.r"],"eyelid_upper_L":QH_LIDU_L,"eyelid_upper_R":QH_LIDU_R,"eyelid_lower_L":QH_LIDL_L,"eyelid_lower_R":QH_LIDL_R},
 "cheeks":{"left":QH_CHEEK_L,"right":QH_CHEEK_R,"forward":["cheek_forward_master.l","cheek_forward_01.l","cheek_forward_02.l","cheek_forward_master.r","cheek_forward_01.r","cheek_forward_02.r"]},
 "nose":{"left":["nose_side.l","nose_side_upper.l","nose_tip.l"],"right":["nose_side.r","nose_side_upper.r","nose_tip.r"],"master":["nose_master","nose_base","nose_bone","nose_bone.L","nose_bone.R","nose_tip"]},
 "morphs":{"count_in_glb_max_per_primitive":36,"note":"Morphs are secondary on Qhala (body 34, head 36 per primitive); face is bone-led. Morph target names were not enumerated because the phone rig is bone-driven and this job maps bones first."},
 "mapping":qhala_map}

# ---------------- Genesis helper (Adri / Kiriko Genesis) ----------------
def genesis_map(style):
    # style 'adri' uses .L suffix names; 'kiriko' uses l/r prefixes on Genesis rig
    if style == "adri":
        def L(n): return n + ".L"
        def R(n): return n + ".R"
        jaw, chin = ["lowerJaw"], ["chin"]
        cornerL, cornerR = ["lipCorner.L","nasolabialMouthCorner.L"], ["lipCorner.R","nasolabialMouthCorner.R"]
        uL = ["lipUpperInner.L","lipUpperOuter.L"]; uR = ["lipUpperInner.R","lipUpperOuter.R"]
        lL = ["lipLowerInner.L","lipLowerOuter.L"]; lR = ["lipLowerInner.R","lipLowerOuter.R"]
        uMid, lMid = ["lipUpperMiddle"], ["lipLowerMiddle"]
        browIL, browIR = ["browInner.L"], ["browInner.R"]
        browML, browMR = ["browMid.L"], ["browMid.R"]
        browOL, browOR = ["browOuter.L"], ["browOuter.R"]
        lidUL, lidUR = ["eyelidUpper.L","eyelidUpperInner.L","eyelidUpperOuter.L"], ["eyelidUpper.R","eyelidUpperInner.R","eyelidUpperOuter.R"]
        lidLL, lidLR = ["eyelidLower.L","eyelidLowerInner.L","eyelidLowerOuter.L"], ["eyelidLower.R","eyelidLowerInner.R","eyelidLowerOuter.R"]
        cheekL, cheekR = ["cheekUpper.L","cheekLower.L"], ["cheekUpper.R","cheekLower.R"]
        noseL, noseR = ["nostril.L","lipBelowNose.L"], ["nostril.R","lipBelowNose.R"]
        eyeL, eyeR = ["eye.L"], ["eye.R"]
        tongue = ["tongue01","tongue02","tongue03","tongue04","ik_tongue01","ik_tongue02","ik_tongue03","ik_tongue04","tongue_root"]
        tongue_all = ["ik_tongue01","ik_tongue02","ik_tongue03","tongue01","tongue02","tongue03","tongue04","tongue04(drv)","tongue03(drv)","tongue02(drv)","tongue01(drv)","tongue_parent","ik_tongue04","inv_tongue04","inv_tongue03","inv_tongue02","inv_tongue01","tongue_root"]
        teeth = ["lowerTeeth","upperTeeth"]
    else:
        jaw, chin = ["lowerJaw"], ["Chin"]
        cornerL, cornerR = ["lLipCorner","lNasolabialMouthCorner"], ["rLipCorner","rNasolabialMouthCorner"]
        uL = ["lLipUpperInner","lLipUpperOuter"]; uR = ["rLipUpperInner","rLipUpperOuter"]
        lL = ["lLipLowerInner","lLipLowerOuter"]; lR = ["rLipLowerInner","rLipLowerOuter"]
        uMid, lMid = ["LipUpperMiddle"], ["LipLowerMiddle"]
        browIL, browIR = ["lBrowInner"], ["rBrowInner"]
        browML, browMR = ["lBrowMid"], ["rBrowMid"]
        browOL, browOR = ["lBrowOuter"], ["rBrowOuter"]
        lidUL, lidUR = ["lEyelidUpper","lEyelidUpperInner","lEyelidUpperOuter"], ["rEyelidUpper","rEyelidUpperInner","rEyelidUpperOuter"]
        lidLL, lidLR = ["lEyelidLower","lEyelidLowerInner","lEyelidLowerOuter"], ["rEyelidLower","rEyelidLowerInner","rEyelidLowerOuter"]
        cheekL, cheekR = ["lCheekUpper","lCheekLower"], ["rCheekUpper","rCheekLower"]
        noseL, noseR = ["lNostril","lLipBelowNose"], ["rNostril","rLipBelowNose"]
        eyeL, eyeR = ["lEye"], ["rEye"]
        tongue = ["tongue01","tongue02","tongue03","tongue04"]
        tongue_all = ["tongue01","tongue02","tongue03","tongue04","tongue04(drv)","tongue03(drv)","tongue02(drv)","tongue01(drv)"]
        teeth = ["lowerTeeth","upperTeeth"]
    m = {
     "jawOpen": M(jaw), "jawForward": C(jaw, note="No dedicated protrusion bone; jaw rotation only."),
     "jawLeft": C(jaw, note="No dedicated lateral jaw bone; jaw rotation only."),
     "jawRight": C(jaw, note="No dedicated lateral jaw bone; jaw rotation only."),
     "mouthClose": M(uMid + lMid + jaw, note="Lip middles together + jaw closed."),
     "mouthFunnel": C(cornerL + cornerR + uMid + lMid, note="No *_out lip bones in the Genesis rig; funnel shares the pucker controls."),
     "mouthPucker": M(cornerL + cornerR + uMid + lMid),
     "mouthLeft": M(cornerL + uL + lL), "mouthRight": M(cornerR + uR + lR),
     "mouthSmileLeft": M(cornerL), "mouthSmileRight": M(cornerR),
     "mouthFrownLeft": M(cornerL, note="Same corner bones as smile; direction is opposite and unverified here."),
     "mouthFrownRight": M(cornerR, note="Same corner bones as smile; direction is opposite and unverified here."),
     "mouthDimpleLeft": M(["nasolabialMouthCorner.L"] if style=="adri" else ["lNasolabialMouthCorner"], note="Nasolabial corner is the closest named dimple-region control."),
     "mouthDimpleRight": M(["nasolabialMouthCorner.R"] if style=="adri" else ["rNasolabialMouthCorner"], note="Nasolabial corner is the closest named dimple-region control."),
     "mouthStretchLeft": M(cornerL + uL + lL), "mouthStretchRight": M(cornerR + uR + lR),
     "mouthRollLower": M(lL + lMid), "mouthRollUpper": M(uL + uMid),
     "mouthShrugLower": M(lMid + lL, note="Lower-lip controls; shrug direction unverified here."),
     "mouthShrugUpper": M(uMid + uL, note="Upper-lip controls; shrug direction unverified here."),
     "mouthPressLeft": M(cornerL + uL + lL), "mouthPressRight": M(cornerR + uR + lR),
     "mouthLowerDownLeft": M(lL), "mouthLowerDownRight": M(lR),
     "mouthUpperUpLeft": M(uL), "mouthUpperUpRight": M(uR),
     "browDownLeft": M(browIL + browML), "browDownRight": M(browIR + browMR),
     "browInnerUp": M(browIL + browIR + (["centerBrow"] if style=="adri" else ["CenterBrow"])),
     "browOuterUpLeft": M(browOL), "browOuterUpRight": M(browOR),
     "cheekPuff": U("Cheek bones exist (cheekUpper/cheekLower) but no forward/puff control by name; puff is not mapped to a squint control."),
     "cheekSquintLeft": M(cheekL), "cheekSquintRight": M(cheekR),
     "eyeBlinkLeft": M(lidUL + lidLL), "eyeBlinkRight": M(lidUR + lidLR),
     "eyeSquintLeft": M(lidLL + cheekL), "eyeSquintRight": M(lidLR + cheekR),
     "eyeWideLeft": M(lidUL, note="Same upper-lid bones as blink; direction is opposite and unverified here."),
     "eyeWideRight": M(lidUR, note="Same upper-lid bones as blink; direction is opposite and unverified here."),
     "eyeLookDownLeft": M(eyeL), "eyeLookDownRight": M(eyeR),
     "eyeLookInLeft": M(eyeL), "eyeLookInRight": M(eyeR),
     "eyeLookOutLeft": M(eyeL), "eyeLookOutRight": M(eyeR),
     "eyeLookUpLeft": M(eyeL), "eyeLookUpRight": M(eyeR),
     "noseSneerLeft": M(noseL), "noseSneerRight": M(noseR),
     "tongueOut": M(tongue, note="Segment chain; (drv) duplicates and inv/parent helpers are listed in the tongue section, not driven directly."),
    }
    groups = {"jaw":jaw,"chin":chin,"teeth":teeth,"cornerL":cornerL,"cornerR":cornerR,
      "upperL":uL,"upperR":uR,"lowerL":lL,"lowerR":lR,"upperMid":uMid,"lowerMid":lMid,
      "browIL":browIL,"browIR":browIR,"browML":browML,"browMR":browMR,"browOL":browOL,"browOR":browOR,
      "lidUL":lidUL,"lidUR":lidUR,"lidLL":lidLL,"lidLR":lidLR,"cheekL":cheekL,"cheekR":cheekR,
      "noseL":noseL,"noseR":noseR,"eyeL":eyeL,"eyeR":eyeR,"tongue_chain":tongue,"tongue_all":tongue_all}
    return m, groups

adri_map, adri_g = genesis_map("adri")
adri_facs = {"jawOpen":"facs_cbs_JawOpen_div2","jawForward":"facs_cbs_JawForward_div2","jawLeft":"facs_cbs_JawLeft_div2","jawRight":"facs_cbs_JawRight_div2",
 "mouthClose":"facs_bs_MouthClose_div2","mouthFunnel":"facs_bs_MouthFunnel_div2","mouthPucker":"facs_bs_MouthPucker_div2","mouthLeft":"facs_bs_MouthLeft_div2","mouthRight":"facs_bs_MouthRight_div2",
 "mouthSmileLeft":"facs_bs_MouthSmileLeft_div2","mouthSmileRight":"facs_bs_MouthSmileRight_div2","mouthFrownLeft":"facs_bs_MouthFrownLeft_div2","mouthFrownRight":"facs_bs_MouthFrownRight_div2",
 "mouthDimpleLeft":"facs_bs_MouthDimpleLeft_div2","mouthDimpleRight":"facs_bs_MouthDimpleRight_div2","mouthStretchLeft":"facs_bs_MouthStretchLeft_div2","mouthStretchRight":"facs_bs_MouthStretchRight_div2",
 "mouthRollLower":"facs_bs_MouthRollLower_div2","mouthRollUpper":"facs_bs_MouthRollUpper_div2","mouthShrugLower":"facs_bs_MouthShrugLower_div2","mouthShrugUpper":"facs_bs_MouthShrugUpper_div2",
 "mouthPressLeft":"facs_bs_MouthPressLeft_div2","mouthPressRight":"facs_bs_MouthPressRight_div2","mouthLowerDownLeft":"facs_bs_MouthLowerDownLeft_div2","mouthLowerDownRight":"facs_bs_MouthLowerDownRight_div2",
 "mouthUpperUpLeft":"facs_bs_MouthUpperUpLeft_div2","mouthUpperUpRight":"facs_bs_MouthUpperUpRight_div2",
 "browDownLeft":"facs_BrowDownLeft","browDownRight":"facs_BrowDownRight","browInnerUp":"facs_bs_BrowInnerUpLeft_div2 + facs_bs_BrowInnerUpRight_div2 (two keys, one per side)",
 "browOuterUpLeft":"facs_BrowOuterUpLeft","browOuterUpRight":"facs_BrowOuterUpRight",
 "cheekPuff":"facs_bs_CheekPuffLeft_div2 + facs_bs_CheekPuffRight_div2 (two keys; no per-side ARKit split in the key names beyond L/R)",
 "cheekSquintLeft":"facs_bs_CheekSquintLeft_div2","cheekSquintRight":"facs_bs_CheekSquintRight_div2",
 "eyeBlinkLeft":"facs_cbs_EyeBlinkLeft_div2","eyeBlinkRight":"facs_cbs_EyeBlinkRight_div2","eyeSquintLeft":"facs_bs_EyeSquintLeft_div2","eyeSquintRight":"facs_bs_EyeSquintRight_div2",
 "eyeWideLeft":"facs_cbs_EyesWideLeft_div2","eyeWideRight":"facs_cbs_EyesWideRight_div2","eyeLookDownLeft":"facs_cbs_EyeLookDownLeft_div2","eyeLookDownRight":"facs_cbs_EyeLookDownRight_div2",
 "eyeLookInLeft":"facs_bs_EyeLookInLeft_div2","eyeLookInRight":"facs_bs_EyeLookInRight_div2","eyeLookOutLeft":"facs_bs_EyeLookOutLeft_div2","eyeLookOutRight":"facs_bs_EyeLookOutRight_div2",
 "eyeLookUpLeft":"facs_cbs_EyeLookUpLeft_div2","eyeLookUpRight":"facs_cbs_EyeLookUpRight_div2",
 "noseSneerLeft":"facs_bs_NoseSneerLeft_div2","noseSneerRight":"facs_bs_NoseSneerRight_div2","tongueOut":"facs_bs_TongueOut"}
adri = {"model":"Adri","slug":"adri","control_type":"bone (Genesis/Daz-style) + original-only morphs (not in phone GLB)",
 "source_file":"hold-none-work/phone-glbs/adri_phone.glb (skin: Adri Rig, 727 joints) for bones; real-model-demo-v2/_adri/Adrii_v5.2.blend (rig 727 joints; Adri Mesh 557 shape keys) for morph alternatives",
 "verification":"VERIFIED from file (GLB JSON-chunk parse + read-only headless-Blender dump of the original blend)",
 "face_bones":137,"mouth_bones":47,
 "tongue":{"count":18,"control_chain":["tongue01","tongue02","tongue03","tongue04"],"ik_chain":["ik_tongue01","ik_tongue02","ik_tongue03","ik_tongue04"],
   "all_tongue_bone_names":adri_g["tongue_all"],
   "note":"tongue_parent and tongue_root are helpers in the same set; inv_tongue01-04 are inverse helpers. (drv) names are driver duplicates of tongue01-04."},
 "mouth":{"upper_lip":["lipUpperInner.L","lipUpperOuter.L","lipUpperInner.R","lipUpperOuter.R","lipUpperMiddle"],
   "lower_lip":["lipLowerInner.L","lipLowerOuter.L","lipLowerInner.R","lipLowerOuter.R","lipLowerMiddle"],
   "corners":["lipCorner.L","lipCorner.R","nasolabialMouthCorner.L","nasolabialMouthCorner.R"],
   "jaw":["lowerJaw","belowJaw","jawClench.L","jawClench.R"],"chin":["chin"],"teeth":["lowerTeeth","upperTeeth"],
   "extra":["lipBelow","lipBelowNose.L","lipBelowNose.R","lipNasolabialCrease.L","lipNasolabialCrease.R"]},
 "brows":{"left":["browInner.L","browMid.L","browOuter.L"],"right":["browInner.R","browMid.R","browOuter.R"],"center":["centerBrow"]},
 "eyes":{"eyeballs":["eye.L","eye.R"],"eyelid_upper_L":adri_g["lidUL"],"eyelid_upper_R":adri_g["lidUR"],"eyelid_lower_L":adri_g["lidLL"],"eyelid_lower_R":adri_g["lidLR"]},
 "cheeks":{"left":adri_g["cheekL"],"right":adri_g["cheekR"]},
 "nose":{"left":adri_g["noseL"],"right":adri_g["noseR"],"center":["nose","midNoseBridge"]},
 "morphs":{"count_in_phone_glb":0,"count_in_original_blend_mesh":557,"face_named_in_original":135,
   "note":"Phone GLB carries 0 morph targets, so morphs cannot drive the phone model as shipped. The original blend's Adri Mesh carries a near-complete ARKit-like facs_* set (see original_morph_mapping); that set is an alternative for a future re-export, NOT a claim about the phone GLB."},
 "original_morph_mapping":adri_facs,"mapping":adri_map}

# ---------------- KIRIKO ORIGINAL ----------------
kir_map, kir_g = genesis_map("kiriko")
# Rigify rig equivalents (Adri-style .L/.R names, from kiriko_work.blend Kiriko_RIGIFY 624 bones)
kir_rigify = {"jaw":["lowerJaw"],"chin":["chin"],"teeth":["lowerTeeth","upperTeeth"],
 "cornerL":["lipCorner.L","nasolabialMouthCorner.L"],"cornerR":["lipCorner.R","nasolabialMouthCorner.R"],
 "upperL":["lipUpperInner.L","lipUpperOuter.L"],"upperR":["lipUpperInner.R","lipUpperOuter.R"],
 "lowerL":["lipLowerInner.L","lipLowerOuter.L"],"lowerR":["lipLowerInner.R","lipLowerOuter.R"],
 "upperMid":["lipUpperMiddle"],"lowerMid":["lipLowerMiddle"],
 "browIL":["browInner.L"],"browIR":["browInner.R"],"browML":["browMid.L"],"browMR":["browMid.R"],"browOL":["browOuter.L"],"browOR":["browOuter.R"],
 "lidUL":["eyelidUpper.L","eyelidUpperInner.L","eyelidUpperOuter.L"],"lidUR":["eyelidUpper.R","eyelidUpperInner.R","eyelidUpperOuter.R"],
 "lidLL":["eyelidLower.L","eyelidLowerInner.L","eyelidLowerOuter.L"],"lidLR":["eyelidLower.R","eyelidLowerInner.R","eyelidLowerOuter.R"],
 "cheekL":["cheekUpper.L","cheekLower.L"],"cheekR":["cheekUpper.R","cheekLower.R"],
 "noseL":["nostril.L","lipBelowNose.L"],"noseR":["nostril.R","lipBelowNose.R"],
 "eyeL":["eye.L"],"eyeR":["eye.R"],
 "tongue_chain":["tongue01","tongue02","tongue03","tongue04"],"tongue_ik":["ik_tongue01","ik_tongue02","ik_tongue03","ik_tongue04"],
 "tongue_all":["tongue01(drv)","tongue01","tongue02(drv)","tongue02","tongue03(drv)","tongue03","tongue04(drv)","tongue04","tongue_parent","ik_tongue04","inv_tongue04","inv_tongue03","inv_tongue02","inv_tongue01","ik_tongue03","ik_tongue02","ik_tongue01","tongue","tongue_root"]}
kiriko = {"model":"Kiriko (original full rig)","slug":"kiriko-original","control_type":"bone (Genesis + Rigify, two rigs in the original)",
 "source_file":"all-models-fix/kiriko/kiriko_work.blend (armatures: Kiriko 246 bones = Genesis; Kiriko_RIGIFY 624 bones), read-only headless-Blender dump. Shipped GLB kiriko-phone-local/kiriko_phone_textured.glb carries Genesis only (246 joints, 123 face) — that is the known re-export fault, not the original.",
 "verification":"VERIFIED from file (read-only headless-Blender dump of the work/original blend + GLB JSON parse of the shipped Genesis-only GLB)",
 "face_bones_genesis":123,"face_bones_rigify_approx":134,"face_bones_original_total":253,"mouth_bones_per_rig":47,
 "tongue":{"count_genesis":8,"count_rigify":19,"count_sum_across_rigs":27,"count_unique_across_rigs":19,
   "genesis_chain":["tongue01","tongue02","tongue03","tongue04"],
   "rigify_chain":["tongue01","tongue02","tongue03","tongue04"],"rigify_ik":["ik_tongue01","ik_tongue02","ik_tongue03","ik_tongue04"],
   "rigify_all":kir_rigify["tongue_all"],
   "genesis_all":kir_g["tongue_all"],
   "note":"Genesis tongue01-04 names are shared by both rigs (plus (drv) duplicates). Rigify adds tongue, tongue_root, tongue_parent, ik_tongue01-04 and inv_tongue01-04. Unique tongue names across both rigs = 19."},
 "mouth":{"genesis_upper":["lLipUpperInner","lLipUpperOuter","rLipUpperInner","rLipUpperOuter","LipUpperMiddle"],
   "genesis_lower":["lLipLowerInner","lLipLowerOuter","rLipLowerInner","rLipLowerOuter","LipLowerMiddle"],
   "genesis_corners":["lLipCorner","rLipCorner","lNasolabialMouthCorner","rNasolabialMouthCorner"],
   "rigify_upper":["lipUpperInner.L","lipUpperOuter.L","lipUpperInner.R","lipUpperOuter.R","lipUpperMiddle"],
   "rigify_lower":["lipLowerInner.L","lipLowerOuter.L","lipLowerInner.R","lipLowerOuter.R","lipLowerMiddle"],
   "rigify_corners":["lipCorner.L","lipCorner.R","nasolabialMouthCorner.L","nasolabialMouthCorner.R"],
   "jaw":["lowerJaw","BelowJaw","lJawClench","rJawClench"],"chin":["Chin"],"teeth":["lowerTeeth","upperTeeth"]},
 "brows":{"genesis_left":["lBrowInner","lBrowMid","lBrowOuter"],"genesis_right":["rBrowInner","rBrowMid","rBrowOuter"],"genesis_center":["CenterBrow"],
   "rigify_left":["browInner.L","browMid.L","browOuter.L"],"rigify_right":["browInner.R","browMid.R","browOuter.R"],"rigify_center":["centerBrow"]},
 "eyes":{"genesis_eyeballs":["lEye","rEye"],"genesis_lid_upper_L":kir_g["lidUL"],"genesis_lid_upper_R":kir_g["lidUR"],"genesis_lid_lower_L":kir_g["lidLL"],"genesis_lid_lower_R":kir_g["lidLR"],
   "rigify_eyeballs":["eye.L","eye.R"],"rigify_lid_upper_L":kir_rigify["lidUL"],"rigify_lid_upper_R":kir_rigify["lidUR"],"rigify_lid_lower_L":kir_rigify["lidLL"],"rigify_lid_lower_R":kir_rigify["lidLR"]},
 "cheeks":{"genesis_left":kir_g["cheekL"],"genesis_right":kir_g["cheekR"],"rigify_left":kir_rigify["cheekL"],"rigify_right":kir_rigify["cheekR"]},
 "nose":{"genesis_left":kir_g["noseL"],"genesis_right":kir_g["noseR"],"rigify_left":kir_rigify["noseL"],"rigify_right":kir_rigify["noseR"],"center":["Nose","MidNoseBridge"]},
 "morphs":{"count_in_original_main_mesh":415,"face_named_in_original_main_mesh":9,
   "face_named_keys":["PHMBrowCompression_HD_div2","ePHMCheekCreaseL","ePHMCheekCreaseR","PHMCheeksDimpleCreaseL_HD_div2","PHMCheeksDimpleCreaseR_HD_div2","PHMNoseCompression_HD_div2","eJCMFrown_HD_div2","eJCMSmileFullFace_HD_div2","eJCMSmileOpenFullFace_HD_div2"],
   "note":"Kiriko's face is bone-driven; the 415 keys on Kiriko Mesh are mostly body morphs. Do not quote 415 as face morphs. Eyelash and eyebrow meshes each carry 5 of the same face keys."},
 "rigify_groups":kir_rigify,
 "mapping_note":"ARKit rows below use the Genesis rig names (the rig the shipped GLB actually carries). The Rigify rig uses the same control layout under Adri-style .L/.R names; its grouped bones are listed in rigify_groups, and its tongue chain is listed in the tongue section. A per-row Rigify column was not duplicated because the two rigs' controls are the same shapes under the two naming styles, and duplicating 52 rows would risk a transcription error.",
 "mapping":kir_map}

# ---------------- DALDRI ----------------
D_LID_T_L = ["lid.T.L","lid.T.L.001","lid.T.L.002","lid.T.L.003"]; D_LID_T_R = ["lid.T.R","lid.T.R.001","lid.T.R.002","lid.T.R.003"]
D_LID_B_L = ["lid.B.L","lid.B.L.001","lid.B.L.002","lid.B.L.003"]; D_LID_B_R = ["lid.B.R","lid.B.R.001","lid.B.R.002","lid.B.R.003"]
D_UT_L = ["lip.T.L.001"]; D_UT_R = ["lip.T.R.001"]; D_LB_L = ["lip.B.L.001"]; D_LB_R = ["lip.B.R.001"]
D_CHEEK_L = ["cheek.T.L.001","cheek.B.L.001"]; D_CHEEK_R = ["cheek.T.R.001","cheek.B.R.001"]
daldri_map = {
 "jawOpen": M(["jaw_master","jaw"]), "jawForward": C(["jaw_master"], note="No dedicated protrusion bone."),
 "jawLeft": C(["jaw_master","jaw.L"], note="jaw.L/jaw.R are the side jaw bones; lateral motion via jaw_master is unverified."),
 "jawRight": C(["jaw_master","jaw.R"], note="jaw.L/jaw.R are the side jaw bones; lateral motion via jaw_master is unverified."),
 "mouthClose": M(["lip.T","lip.B","jaw_master"]), "mouthFunnel": C(["lip.T","lip.B","lip_end.L.001","lip_end.R.001"], note="No *_out lip bones; funnel shares the pucker controls."),
 "mouthPucker": M(["lip.T","lip.B","lip_end.L.001","lip_end.R.001"]),
 "mouthLeft": M(["lip_end.L.001"] + D_UT_L + D_LB_L), "mouthRight": M(["lip_end.R.001"] + D_UT_R + D_LB_R),
 "mouthSmileLeft": M(["lip_end.L.001"]), "mouthSmileRight": M(["lip_end.R.001"]),
 "mouthFrownLeft": M(["lip_end.L.001"], note="Same lip_end bone as smile; direction is opposite and unverified here."),
 "mouthFrownRight": M(["lip_end.R.001"], note="Same lip_end bone as smile; direction is opposite and unverified here."),
 "mouthDimpleLeft": C(["lip_end.L.001","cheek.B.L.001"], note="lip_end is the lip-end/corner-position bone; dimple is approximate."),
 "mouthDimpleRight": C(["lip_end.R.001","cheek.B.R.001"], note="lip_end is the lip-end/corner-position bone; dimple is approximate."),
 "mouthStretchLeft": M(["lip_end.L.001"] + D_UT_L + D_LB_L), "mouthStretchRight": M(["lip_end.R.001"] + D_UT_R + D_LB_R),
 "mouthRollLower": M(["lip.B"] + D_LB_L + D_LB_R), "mouthRollUpper": M(["lip.T"] + D_UT_L + D_UT_R),
 "mouthShrugLower": M(["lip.B"] + D_LB_L + D_LB_R, note="Shrug direction unverified here."),
 "mouthShrugUpper": M(["lip.T"] + D_UT_L + D_UT_R, note="Shrug direction unverified here."),
 "mouthPressLeft": M(["lip_end.L.001"] + D_UT_L + D_LB_L), "mouthPressRight": M(["lip_end.R.001"] + D_UT_R + D_LB_R),
 "mouthLowerDownLeft": M(D_LB_L), "mouthLowerDownRight": M(D_LB_R),
 "mouthUpperUpLeft": M(D_UT_L), "mouthUpperUpRight": M(D_UT_R),
 "browDownLeft": M(["brow.B.L","brow.B.L.001"]), "browDownRight": M(["brow.B.R","brow.B.R.001"]),
 "browInnerUp": C(["brow.T.L","brow.T.R"], note="Brow segment order (inner vs outer) is unverified; T = top row."),
 "browOuterUpLeft": C(["brow.T.L.003"], note="Brow segment order is unverified; .003 is the farthest numbered T segment."),
 "browOuterUpRight": C(["brow.T.R.003"], note="Brow segment order is unverified; .003 is the farthest numbered T segment."),
 "cheekPuff": U("Cheek bones exist (cheek.T/B) but no forward/puff control by name."),
 "cheekSquintLeft": M(D_CHEEK_L), "cheekSquintRight": M(D_CHEEK_R),
 "eyeBlinkLeft": M(D_LID_T_L + D_LID_B_L), "eyeBlinkRight": M(D_LID_T_R + D_LID_B_R),
 "eyeSquintLeft": M(D_LID_B_L + ["cheek.T.L.001"]), "eyeSquintRight": M(D_LID_B_R + ["cheek.T.R.001"]),
 "eyeWideLeft": M(D_LID_T_L, note="Same top-lid bones as blink; direction is opposite and unverified here."),
 "eyeWideRight": M(D_LID_T_R, note="Same top-lid bones as blink; direction is opposite and unverified here."),
 "eyeLookDownLeft": M(["eye.L"]), "eyeLookDownRight": M(["eye.R"]),
 "eyeLookInLeft": M(["eye.L"]), "eyeLookInRight": M(["eye.R"]),
 "eyeLookOutLeft": M(["eye.L"]), "eyeLookOutRight": M(["eye.R"]),
 "eyeLookUpLeft": M(["eye.L"]), "eyeLookUpRight": M(["eye.R"]),
 "noseSneerLeft": M(["nose.L","nose_master"]), "noseSneerRight": M(["nose.R","nose_master"]),
 "tongueOut": M(["tongue"], note="Only plain tongue control in the shipped GLB. Segment deformation lives in DEF-tongue, DEF-tongue.001, DEF-tongue.002 and tweak_tongue, tweak_tongue.001, tweak_tongue.002, tweak_tongue.003; MCH-tongue.001/.002 are mechanism bones. No plain tongue.001/tongue.002 control bones exist in the main rig — those names occur only in the metarig (see tongue section)."),
}
daldri = {"model":"Daldri","slug":"daldri","control_type":"bone (Rigify, main rig + metarig)",
 "source_file":"daldri-work/daldri_phone_static.glb (skin: Daldri Rig, 1047 joints) for the shipped rig; daldri-work/daldri_work.blend (armatures: Daldri Rig 1046 bones; metarig 174 bones) for the metarig",
 "verification":"VERIFIED from file (GLB JSON-chunk parse + read-only headless-Blender dump of the work blend)",
 "face_bones_shipped_glb":412,"mouth_bones_shipped_glb":108,"face_bones_original_main_plus_metarig":"489 per ranking (402 main + 87 metarig by ranking count; this dump's loose face pattern gave 384 main + 81 metarig — pattern difference, not a bone difference; tongue counts agree exactly)",
 "tongue":{"count_main_rig":13,"count_metarig":3,
   "control_chain":["tongue"],
   "control_chain_note":"CORRECTION: no plain tongue.001/tongue.002 control bones exist in the shipped GLB main rig; segment controls are the DEF and tweak bones listed below. The metarig (second armature, not in the shipped GLB) does have tongue, tongue.001, tongue.002.",
   "deforming_chain":["DEF-tongue","DEF-tongue.001","DEF-tongue.002"],
   "all_tongue_bone_names_main_rig":["DEF-tongue","DEF-tongue.001","DEF-tongue.002","MCH-tongue.001","tweak_tongue.001","MCH-tongue.002","tweak_tongue.002","ORG-tongue","ORG-tongue.001","ORG-tongue.002","tongue","tweak_tongue","tweak_tongue.003"],
   "metarig_chain":["tongue","tongue.001","tongue.002"],
   "note":"Metarig tongue names duplicate the main-rig control names; they belong to the second armature, not the shipped GLB skin."},
 "mouth":{"upper_lip":["lip.T","lip.T.L.001","lip.T.R.001"],"lower_lip":["lip.B","lip.B.L.001","lip.B.R.001"],
   "lip_ends_as_corners":["lip_end.L.001","lip_end.R.001"],
   "jaw":["jaw","jaw.L","jaw.R","jaw_master","jaw_master_mouth"],"chin":["chin","chin.L","chin.R","chin.001"],"teeth":["teeth.T","teeth.B"],
   "note":"No bone literally named lip_corner exists in Daldri; lip_end.L.001/lip_end.R.001 are the lip-end bones and are used as the corner controls, flagged as such in the notes."},
 "brows":{"top_L":["brow.T.L","brow.T.L.001","brow.T.L.003"],"top_R":["brow.T.R","brow.T.R.001","brow.T.R.003"],"bottom_L":["brow.B.L","brow.B.L.001"],"bottom_R":["brow.B.R","brow.B.R.001"]},
 "eyes":{"eyeballs":["eye.L","eye.R"],"masters":["eye_master.L","eye_master.R"],"lid_top_L":D_LID_T_L,"lid_top_R":D_LID_T_R,"lid_bottom_L":D_LID_B_L,"lid_bottom_R":D_LID_B_R,
   "note":"Eye shape keys on Eye L/R meshes are iris/pupil only (Cornea Bulge, Iris Grow/Shrink/Oval/Square, Pupil Size/Cat/Goat/Heart/Oval/Reptile/Square) — no blink morph. Blink is bone-driven via lid.T/B."},
 "cheeks":{"left":D_CHEEK_L,"right":D_CHEEK_R},
 "nose":{"left":["nose.L"],"right":["nose.R"],"center":["nose","nose_master","nose_end.004"]},
 "forehead":{"left":["forehead.L","forehead.L.001","forehead.L.002"],"right":["forehead.R","forehead.R.001","forehead.R.002"]},
 "morphs":{"face_named_on_body":4,"face_named_keys":["O Lipples O","M Smile M","M Lip bite M","New face"],
   "note":"Body shape keys are mostly non-face; the 4 face-named keys above are listed for completeness and are NOT used in the ARKit rows (their deformations are unverified and their names do not map 1:1 to ARKit shapes)."},
 "mapping":daldri_map}

# ---------------- KASUMI ----------------
K_UT_L = ["lip.T.L.001"]; K_UT_R = ["lip.T.R.001"]; K_LB_L = ["lip.B.L.001"]; K_LB_R = ["lip.B.R.001"]
K_CHEEK_L = ["cheek.T.L.001","cheek.B.L.001"]; K_CHEEK_R = ["cheek.T.R.001","cheek.B.R.001"]
kasumi_map = {
 "jawOpen": M(["jaw_master","jaw"]), "jawForward": C(["jaw_master"], note="No dedicated protrusion bone."),
 "jawLeft": C(["jaw_master","jaw.L"], note="jaw.L/jaw.R are the side jaw bones; lateral motion via jaw_master is unverified."),
 "jawRight": C(["jaw_master","jaw.R"], note="jaw.L/jaw.R are the side jaw bones; lateral motion via jaw_master is unverified."),
 "mouthClose": M(["lip.T","lip.B","jaw_master"]), "mouthFunnel": C(["lip.T","lip.B","lips.L","lips.R"], note="No *_out lip bones; funnel shares the pucker controls."),
 "mouthPucker": M(["lip.T","lip.B","lips.L","lips.R"]),
 "mouthLeft": M(["lips.L"] + K_UT_L + K_LB_L), "mouthRight": M(["lips.R"] + K_UT_R + K_LB_R),
 "mouthSmileLeft": M(["lips.L"]), "mouthSmileRight": M(["lips.R"]),
 "mouthFrownLeft": M(["lips.L"], note="Same corner bones as smile; direction is opposite and unverified here."),
 "mouthFrownRight": M(["lips.R"], note="Same corner bones as smile; direction is opposite and unverified here."),
 "mouthDimpleLeft": C(["lips.L","cheek.B.L.001"], note="Dimple is approximate; no dedicated dimple bone."),
 "mouthDimpleRight": C(["lips.R","cheek.B.R.001"], note="Dimple is approximate; no dedicated dimple bone."),
 "mouthStretchLeft": M(["lips.L"] + K_UT_L + K_LB_L), "mouthStretchRight": M(["lips.R"] + K_UT_R + K_LB_R),
 "mouthRollLower": M(["lip.B"] + K_LB_L + K_LB_R), "mouthRollUpper": M(["lip.T"] + K_UT_L + K_UT_R),
 "mouthShrugLower": M(["lip.B"] + K_LB_L + K_LB_R, note="Shrug direction unverified here."),
 "mouthShrugUpper": M(["lip.T"] + K_UT_L + K_UT_R, note="Shrug direction unverified here."),
 "mouthPressLeft": M(["lips.L"] + K_UT_L + K_LB_L), "mouthPressRight": M(["lips.R"] + K_UT_R + K_LB_R),
 "mouthLowerDownLeft": M(K_LB_L), "mouthLowerDownRight": M(K_LB_R),
 "mouthUpperUpLeft": M(K_UT_L), "mouthUpperUpRight": M(K_UT_R),
 "browDownLeft": M(["brow.B.L","brow.B.L.001"]), "browDownRight": M(["brow.B.R","brow.B.R.001"]),
 "browInnerUp": C(["brow.T.L","brow.T.R"], note="Brow segment order (inner vs outer) is unverified; T = top row."),
 "browOuterUpLeft": C(["brow.T.L.003"], note="Brow segment order is unverified; .003 is the farthest numbered T segment."),
 "browOuterUpRight": C(["brow.T.R.003"], note="Brow segment order is unverified; .003 is the farthest numbered T segment."),
 "cheekPuff": U("Cheek bones exist (cheek.T/B) but no forward/puff control by name."),
 "cheekSquintLeft": M(K_CHEEK_L), "cheekSquintRight": M(K_CHEEK_R),
 "eyeBlinkLeft": M(["head eyelid upper left","head eyelid lower left a","head eyelid lower left b"]),
 "eyeBlinkRight": M(["head eyelid upper right","head eyelid lower right a","head eyelid lower right b"]),
 "eyeSquintLeft": M(["head eyelid lower left a","head eyelid lower left b","cheek.T.L.001"]),
 "eyeSquintRight": M(["head eyelid lower right a","head eyelid lower right b","cheek.T.R.001"]),
 "eyeWideLeft": M(["head eyelid upper left"], note="Same upper-lid bone as blink; direction is opposite and unverified here."),
 "eyeWideRight": M(["head eyelid upper right"], note="Same upper-lid bone as blink; direction is opposite and unverified here."),
 "eyeLookDownLeft": M(["head eyeball left","eye.L"]), "eyeLookDownRight": M(["head eyeball right","eye.R"]),
 "eyeLookInLeft": M(["head eyeball left","eye.L"]), "eyeLookInRight": M(["head eyeball right","eye.R"]),
 "eyeLookOutLeft": M(["head eyeball left","eye.L"]), "eyeLookOutRight": M(["head eyeball right","eye.R"]),
 "eyeLookUpLeft": M(["head eyeball left","eye.L"]), "eyeLookUpRight": M(["head eyeball right","eye.R"]),
 "noseSneerLeft": M(["nose.L","head nose left a","head nose left b"]), "noseSneerRight": M(["nose.R","head nose right a","head nose right b"]),
 "tongueOut": M(["tongue","tongue.001","tongue.002","tongue.003","tongue_master"], note="Control chain plus tongue_master. Deforming chain is DEF-tongue, DEF-tongue.001, DEF-tongue.002; head tongue a/head tongue b are the second naming for the tongue in the same rig."),
}
kasumi = {"model":"Kasumi","slug":"kasumi","control_type":"bone (Rigify-style + head-* bones in a single rig)",
 "source_file":"failed-unverified-2026-11-03/exports/kasumi_phone.glb (skin: Kasumi_rig, 875 joints). Original 350 MB blend was NOT re-opened; this mapping is GLB-verified only.",
 "verification":"VERIFIED from file (GLB JSON-chunk parse). Original blend not re-opened (size) — see note.",
 "face_bones":275,"mouth_bones":72,
 "tongue":{"count":15,"control_chain":["tongue","tongue.001","tongue.002","tongue.003","tongue_master"],
   "deforming_chain":["DEF-tongue","DEF-tongue.001","DEF-tongue.002"],
   "all_tongue_bone_names":["MCH-tongue.001","tongue.001","DEF-tongue.001","head tongue a","ORG-tongue.001","MCH-tongue.002","tongue.002","DEF-tongue.002","ORG-tongue.002","tongue.003","tongue_master","tongue","DEF-tongue","head tongue b","ORG-tongue"],
   "note":"tongue.003 has no DEF/ORG/MCH counterpart in the joint list; it is listed exactly as found."},
 "mouth":{"upper_lip":["lip.T","lip.T.L.001","lip.T.R.001","head lip upper middle","head lip upper left","head lip upper right"],
   "lower_lip":["lip.B","lip.B.L.001","lip.B.R.001","head lip lower middle","head lip lower left","head lip lower right"],
   "corners":["lips.L","lips.R","head lip corner left","head lip corner right"],
   "jaw":["jaw","jaw.L","jaw.R","jaw_master","head jaw"],"chin":["chin","chin.L","chin.R","chin.001","chin.002"],"teeth":["teeth.T","teeth.B"]},
 "brows":{"top_L":["brow.T.L","brow.T.L.001","brow.T.L.002","brow.T.L.003"],"top_R":["brow.T.R","brow.T.R.001","brow.T.R.002","brow.T.R.003"],
   "bottom_L":["brow.B.L","brow.B.L.001","brow.B.L.002"],"bottom_R":["brow.B.R","brow.B.R.001","brow.B.R.002"],
   "head_names":["head eyebrow left a","head eyebrow left b","head eyebrow left c","head eyebrow right a","head eyebrow right b","head eyebrow right c","head eyebrow middle"]},
 "eyes":{"eyeballs":["head eyeball left","head eyeball right","eye.L","eye.R"],"masters":["master_eye.L","master_eye.R"],
   "eyelids":["head eyelid upper left","head eyelid upper right","head eyelid lower left a","head eyelid lower left b","head eyelid lower right a","head eyelid lower right b"]},
 "cheeks":{"left":K_CHEEK_L,"right":K_CHEEK_R,"head_names":["head cheek left a","head cheek left b","head cheek left c","head cheek right a","head cheek right b","head cheek right c"]},
 "nose":{"left":["nose.L","nose.L.001","head nose left a","head nose left b","head nose left c","head nose left d"],"right":["nose.R","nose.R.001","head nose right a","head nose right b","head nose right c","head nose right d"],"center":["nose","nose_master","head nose middle"]},
 "forehead":{"left":["head forehead left"],"right":["head forehead right"]},
 "morphs":{"count_in_glb":0,"note":"Kasumi GLB carries 0 morph targets; face is bone-driven."},
 "mapping":kasumi_map}

# ---------------- POND ----------------
P_U_L = ["Head_lip_upper1a.L","Head_lip_upper1b.L","Head_lip_upper1c.L"]; P_U_R = ["Head_lip_upper1a.R","Head_lip_upper1b.R","Head_lip_upper1c.R"]
P_L_L = ["Head_lip_lower1a.L","Head_lip_lower1b.L","Head_lip_lower1c.L"]; P_L_R = ["Head_lip_lower1a.R","Head_lip_lower1b.R","Head_lip_lower1c.R"]
P_LIDU_L = ["Head_eyelid_left_upper_1a","Head_eyelid_left_upper_1b","Head_eyelid_left_upper_1c","Head_eyelid_left_upper_1d"]
P_LIDU_R = ["Head_eyelid_right_upper_1a","Head_eyelid_right_upper_1b","Head_eyelid_right_upper_1c","Head_eyelid_right_upper_1d"]
P_LIDL_L = ["Head_eyelid_left_lower_1a","Head_eyelid_left_lower_1b","Head_eyelid_left_lower_1c","Head_eyelid_left_lower_1d"]
P_LIDL_R = ["Head_eyelid_right_lower_1a","Head_eyelid_right_lower_1b","Head_eyelid_right_lower_1c","Head_eyelid_right_lower_1d"]
P_CHEEK_L = ["Head_cheek_left_1a","Head_cheek_left_1b","Head_cheek_left_1c","Head_cheek_left_1d"]
P_CHEEK_R = ["Head_cheek_right_1a","Head_cheek_right_1b","Head_cheek_right_1c","Head_cheek_right_1d"]
pond_map = {
 "jawOpen": M(["Jaw"]), "jawForward": C(["Jaw"], note="No dedicated protrusion bone."),
 "jawLeft": C(["Jaw"], note="No dedicated lateral jaw bone."),
 "jawRight": C(["Jaw"], note="No dedicated lateral jaw bone."),
 "mouthClose": M(["toplip","bottomlip","Jaw"]), "mouthFunnel": C(["Head_lip_corner_left","Head_lip_corner_right","Head_lip_upper_middle","Head_lip_lower_middle"], note="No *_out lip bones; funnel shares the pucker controls."),
 "mouthPucker": M(["Head_lip_corner_left","Head_lip_corner_right","Head_lip_upper_middle","Head_lip_lower_middle"]),
 "mouthLeft": M(["Head_lip_corner_left","cornermouth.L"] + P_U_L + P_L_L),
 "mouthRight": M(["Head_lip_corner_right","cornermouth.R"] + P_U_R + P_L_R),
 "mouthSmileLeft": M(["Head_lip_corner_left","cornermouth.L"]), "mouthSmileRight": M(["Head_lip_corner_right","cornermouth.R"]),
 "mouthFrownLeft": M(["Head_lip_corner_left","cornermouth.L"], note="Same corner bones as smile; direction is opposite and unverified here."),
 "mouthFrownRight": M(["Head_lip_corner_right","cornermouth.R"], note="Same corner bones as smile; direction is opposite and unverified here."),
 "mouthDimpleLeft": C(["Head_lip_corner_left"] + P_CHEEK_L, note="Dimple is approximate; no dedicated dimple bone."),
 "mouthDimpleRight": C(["Head_lip_corner_right"] + P_CHEEK_R, note="Dimple is approximate; no dedicated dimple bone."),
 "mouthStretchLeft": M(["Head_lip_corner_left"] + P_U_L + P_L_L), "mouthStretchRight": M(["Head_lip_corner_right"] + P_U_R + P_L_R),
 "mouthRollLower": M(P_L_L + ["Head_lip_lower_middle"]), "mouthRollUpper": M(P_U_L + ["Head_lip_upper_middle"]),
 "mouthShrugLower": M(["Head_lip_lower_middle"] + P_L_L, note="Shrug direction unverified here."),
 "mouthShrugUpper": M(["Head_lip_upper_middle"] + P_U_L, note="Shrug direction unverified here."),
 "mouthPressLeft": M(["Head_lip_corner_left"] + P_U_L + P_L_L), "mouthPressRight": M(["Head_lip_corner_right"] + P_U_R + P_L_R),
 "mouthLowerDownLeft": M(P_L_L), "mouthLowerDownRight": M(P_L_R),
 "mouthUpperUpLeft": M(P_U_L), "mouthUpperUpRight": M(P_U_R),
 "browDownLeft": M(["browinner.L","browmid.L"]), "browDownRight": M(["browinner.R","browmid.R"]),
 "browInnerUp": M(["browinner.L","browinner.R"]),
 "browOuterUpLeft": M(["browouter.L"]), "browOuterUpRight": M(["browouter.R"]),
 "cheekPuff": U("Cheek segment bones exist (Head_cheek_*_1a-1d) but no forward/puff control by name."),
 "cheekSquintLeft": M(P_CHEEK_L), "cheekSquintRight": M(P_CHEEK_R),
 "eyeBlinkLeft": M(P_LIDU_L + P_LIDL_L + ["Head_eyelid_left_inner","Head_eyelid_left_outer"]),
 "eyeBlinkRight": M(P_LIDU_R + P_LIDL_R + ["Head_eyelid_right_inner","Head_eyelid_right_outer"]),
 "eyeSquintLeft": M(P_LIDL_L + P_CHEEK_L), "eyeSquintRight": M(P_LIDL_R + P_CHEEK_R),
 "eyeWideLeft": M(P_LIDU_L, note="Same upper-lid bones as blink; direction is opposite and unverified here."),
 "eyeWideRight": M(P_LIDU_R, note="Same upper-lid bones as blink; direction is opposite and unverified here."),
 "eyeLookDownLeft": M(["Eye_L"]), "eyeLookDownRight": M(["Eye_R"]),
 "eyeLookInLeft": M(["Eye_L"]), "eyeLookInRight": M(["Eye_R"]),
 "eyeLookOutLeft": M(["Eye_L"]), "eyeLookOutRight": M(["Eye_R"]),
 "eyeLookUpLeft": M(["Eye_L"]), "eyeLookUpRight": M(["Eye_R"]),
 "noseSneerLeft": C(["Head_nose"], note="Only one nose bone exists; there is no per-side nostril bone."),
 "noseSneerRight": C(["Head_nose"], note="Only one nose bone exists; there is no per-side nostril bone."),
 "tongueOut": M(["Tongue1","Tongue1B","Tongue2","Tongue2B","Tongue3"], note="Main chain. A second tongue system, Tuyutongue_A-L, is also in the rig (see tongue section); test which chain deforms the tongue mesh before driving both."),
}
pond = {"model":"Pond","slug":"pond","control_type":"bone (224-bone original rig, rebuilt boots file)",
 "source_file":"pond-boots-work/pond_boots.glb (skin: tsuyu rig, 224 joints). NOT the shipped hold-none-work/src/Pond.glb, which carries only the 52-bone Western Heart skeleton with 0 face bones.",
 "verification":"VERIFIED from file (GLB JSON-chunk parse of pond_boots.glb)",
 "face_bones":101,"mouth_bones":24,
 "tongue":{"count":17,"main_chain":["Tongue1","Tongue1B","Tongue2","Tongue2B","Tongue3"],
   "second_chain":["Tuyutongue_A","Tuyutongue_B","Tuyutongue_C","Tuyutongue_D","Tuyutongue_E","Tuyutongue_F","Tuyutongue_G","Tuyutongue_H","Tuyutongue_I","Tuyutongue_J","Tuyutongue_K","Tuyutongue_L"],
   "all_tongue_bone_names":["Tongue1","Tongue1B","Tongue2","Tongue2B","Tongue3","Tuyutongue_A","Tuyutongue_B","Tuyutongue_C","Tuyutongue_D","Tuyutongue_E","Tuyutongue_F","Tuyutongue_G","Tuyutongue_H","Tuyutongue_I","Tuyutongue_J","Tuyutongue_K","Tuyutongue_L"],
   "note":"Two tongue systems coexist in one rig; the mapping drives the Tongue1 chain first and lists Tuyutongue_A-L as the second system to test, not as a merged chain."},
 "mouth":{"upper_lip":P_U_L + P_U_R + ["Head_lip_upper_middle","toplip"],
   "lower_lip":P_L_L + P_L_R + ["Head_lip_lower_middle","bottomlip"],
   "corners":["Head_lip_corner_left","Head_lip_corner_right","cornermouth.L","cornermouth.R"],
   "jaw":["Jaw"],"chin":[],"teeth":["Head_teeth_upper","Head_teeth_lower"],
   "extra":["mouth_template"],
   "note":"toplip/bottomlip and mouth_template are alternate/older lip names in the same rig; Head_lip_* is the primary set."},
 "brows":{"inner":["browinner.L","browinner.R"],"mid":["browmid.L","browmid.R"],"outer":["browouter.L","browouter.R"],
   "segments_L":["Head_eyebrow_left_1a","Head_eyebrow_left_1b","Head_eyebrow_left_1c","Head_eyebrow_left_1d","Head_eyebrow_left_1e"],
   "segments_R":["Head_eyebrow_right_1a","Head_eyebrow_right_1b","Head_eyebrow_right_1c","Head_eyebrow_right_1d","Head_eyebrow_right_1e"],
   "adjust_L":["Head_eyebrow_left_adj_1a","Head_eyebrow_left_adj_1b","Head_eyebrow_left_adj_1c","Head_eyebrow_left_adj_1d","Head_eyebrow_left_adj_1e"],
   "adjust_R":["Head_eyebrow_right_adj_1a","Head_eyebrow_right_adj_1b","Head_eyebrow_right_adj_1c","Head_eyebrow_right_adj_1d","Head_eyebrow_right_adj_1e"]},
 "eyes":{"eyeballs":["Eye_L","Eye_R"],"control":["Eye-ctrl"],"eyelid_upper_L":P_LIDU_L,"eyelid_upper_R":P_LIDU_R,"eyelid_lower_L":P_LIDL_L,"eyelid_lower_R":P_LIDL_R},
 "cheeks":{"left":P_CHEEK_L,"right":P_CHEEK_R},
 "nose":{"single":["Head_nose"]},
 "forehead":{"single":["Head_forehead"]},
 "morphs":{"count_in_glb_body":66,"note":"Body morphs (66 on Tsuyu, 9 on the suit per the audit) are body morphs; face mapping here is bone-driven and does not use them."},
 "mapping":pond_map}

# ---------------- JESSY (morph + eye bones) ----------------
J_FACE_KEYS = ["Blinks","Open Eyes","Angry Eyes","Happy Eyes","Doubt Eye.L","Doubt Eye.R","Mouth Open A","Mouth Open B","Mouth Sad","Mouth Sad Open","Mouth Happy","Mouth Happy Open","FF","E","U","Oh","Scare Open","Gein","Gein Open","Frown","Smile",":3","Longue","Longue :3","Maw","Throat contract","Esophagus contract 1","Esophagus contract 2"]
jessy_map = {
 "jawOpen": M(["Mouth Open A","Mouth Open B"], note="Morphs on Esfera.004 (body mesh). A vs B deformation difference is unverified; both are listed, A first."),
 "jawForward": U("No forward-jaw morph and no jaw bone."),
 "jawLeft": U("No lateral-jaw morph and no jaw bone."),
 "jawRight": U("No lateral-jaw morph and no jaw bone."),
 "mouthClose": C([], note="No dedicated close key; closed is the rest pose (all mouth keys at 0). Listed as candidate, not as a key."),
 "mouthFunnel": C(["Oh"], note="Oh is the rounded-mouth key; funnel deformation is unverified."),
 "mouthPucker": M(["U"], note="U is the puckered vowel key; name-based mapping."),
 "mouthLeft": U("No per-side mouth key."), "mouthRight": U("No per-side mouth key."),
 "mouthSmileLeft": C(["Smile"], note="Smile is bilateral; there is no per-side smile key."),
 "mouthSmileRight": C(["Smile"], note="Smile is bilateral; there is no per-side smile key."),
 "mouthFrownLeft": C(["Frown"], note="Frown is bilateral; there is no per-side frown key."),
 "mouthFrownRight": C(["Frown"], note="Frown is bilateral; there is no per-side frown key."),
 "mouthDimpleLeft": U("No dimple key."), "mouthDimpleRight": U("No dimple key."),
 "mouthStretchLeft": C(["Scare Open"], note="Scare Open is the wide-open key; stretch deformation is approximate."),
 "mouthStretchRight": C(["Scare Open"], note="Scare Open is the wide-open key; stretch deformation is approximate."),
 "mouthRollLower": U("No lip-roll key."), "mouthRollUpper": U("No lip-roll key."),
 "mouthShrugLower": U("No lip-shrug key."), "mouthShrugUpper": U("No lip-shrug key."),
 "mouthPressLeft": U("No lip-press key."), "mouthPressRight": U("No lip-press key."),
 "mouthLowerDownLeft": C(["Mouth Sad Open"], note="Sad-open is the closest lower-lip-down shape; approximate."),
 "mouthLowerDownRight": C(["Mouth Sad Open"], note="Sad-open is the closest lower-lip-down shape; approximate."),
 "mouthUpperUpLeft": U("No upper-lip-up key."), "mouthUpperUpRight": U("No upper-lip-up key."),
 "browDownLeft": C(["Angry Eyes"], note="Angry Eyes is bilateral; there is no per-side brow-down key."),
 "browDownRight": C(["Angry Eyes"], note="Angry Eyes is bilateral; there is no per-side brow-down key."),
 "browInnerUp": U("No brow-inner-up key and no brow bones."),
 "browOuterUpLeft": C(["Doubt Eye.L"], note="Doubt Eye.L is the per-side doubtful/raised-brow key; exact brow motion is unverified."),
 "browOuterUpRight": C(["Doubt Eye.R"], note="Doubt Eye.R is the per-side doubtful/raised-brow key; exact brow motion is unverified."),
 "cheekPuff": U("No cheek key and no cheek bones."),
 "cheekSquintLeft": U("No cheek key and no cheek bones."), "cheekSquintRight": U("No cheek key and no cheek bones."),
 "eyeBlinkLeft": C(["Blinks"], note="Blinks is bilateral; there is no per-side blink key."),
 "eyeBlinkRight": C(["Blinks"], note="Blinks is bilateral; there is no per-side blink key."),
 "eyeSquintLeft": C(["Happy Eyes"], note="Happy Eyes is the closed happy-eye shape; bilateral."),
 "eyeSquintRight": C(["Happy Eyes"], note="Happy Eyes is the closed happy-eye shape; bilateral."),
 "eyeWideLeft": C(["Open Eyes"], note="Open Eyes is bilateral; there is no per-side wide key."),
 "eyeWideRight": C(["Open Eyes"], note="Open Eyes is bilateral; there is no per-side wide key."),
 "eyeLookDownLeft": M(["Eye.L"], note="Bone, not morph: Jessy's only face bones are the eye bones."),
 "eyeLookDownRight": M(["Eye.R"], note="Bone, not morph."),
 "eyeLookInLeft": M(["Eye.L"], note="Bone, not morph."), "eyeLookInRight": M(["Eye.R"], note="Bone, not morph."),
 "eyeLookOutLeft": M(["Eye.L"], note="Bone, not morph."), "eyeLookOutRight": M(["Eye.R"], note="Bone, not morph."),
 "eyeLookUpLeft": M(["Eye.L"], note="Bone, not morph."), "eyeLookUpRight": M(["Eye.R"], note="Bone, not morph."),
 "noseSneerLeft": U("No nose key and no nose bones."), "noseSneerRight": U("No nose key and no nose bones."),
 "tongueOut": C(["Longue","Longue :3"], note="TONGUE BONES: ZERO (verified). Longue (tongue) keys exist on the body mesh and are the only tongue-related controls found, but their deformation was NOT verified in this mapping-only job. If Longue does not protrude the tongue, the fallback is to author a dedicated tongue-out shape key later, or leave the tongue still. NEVER present a tongue bone chain for Jessy — none exists."),
}
jessy = {"model":"Jessy","slug":"jessy","control_type":"morph (face) + eye bones only (gaze)",
 "source_file":"all-models-work/phone-glbs/jessy_phone.glb (body mesh Esfera.004, 45 morph targets) and all-models-fix/jessy/jessy_work.blend = Jessy_v2.blend (Jessy.Body 46 shape keys incl. New Base; Jessy.Bra 29 keys)",
 "verification":"VERIFIED from file (GLB JSON-chunk parse with targetNames + read-only headless-Blender dump of the work/original blend)",
 "face_bones":6,"mouth_bones":0,"tongue_bones":0,
 "tongue":{"count":0,"bone_names":[],"morph_candidates":["Longue","Longue :3"],
   "note":"TONGUE BONE COUNT IS ZERO in both the GLB (Rig.BloodySussy + Rig.Base.BloodySussy) and the original blend (metarig.001 + rig.001). tongueOut has no bone target. Morph candidates Longue / Longue :3 are unverified deformations; fallback = author a tongue-out shape key later, or leave the tongue still."},
 "mouth":{"morph_keys":["Mouth Open A","Mouth Open B","Mouth Sad","Mouth Sad Open","Mouth Happy","Mouth Happy Open","FF","E","U","Oh","Scare Open","Gein","Gein Open","Frown","Smile",":3","Maw"],
   "jaw":[],"chin":[],"teeth":[],"note":"No jaw, lip, corner, chin or teeth bones exist; all mouth shapes are morphs."},
 "brows":{"morph_keys":["Angry Eyes","Doubt Eye.L","Doubt Eye.R"],"bones":[]},
 "eyes":{"bones":["Eye.L","Eye.R"],"morph_keys":["Blinks","Open Eyes","Angry Eyes","Happy Eyes","Doubt Eye.L","Doubt Eye.R"]},
 "cheeks":{"morph_keys":[],"bones":[]},
 "nose":{"morph_keys":[],"bones":[]},
 "morphs":{"total_targets_on_body_mesh":45,"face_related_on_body_mesh":28,"face_related_keys":J_FACE_KEYS,
   "bra_face_keys":["Blinks","Open Eyes","Angry Eyes","Happy Eyes","Doubt Eye.L","Doubt Eye.R","Mouth Open A","Mouth Open B","Mouth Sad","Mouth Sad Open","Mouth Happy","Mouth Happy Open"],
   "non_face_body_targets_note":"Remaining body targets are body/genital/breast/belly shapes (Fat_Pussy, Open_Pussy, Belly, Fat, Hyper_Ass, etc.) plus Key 45; they are not face controls.",
   "count_correction":"CORRECTION TO TASK PREMISE: the task brief said 14 face keys. Measured: 28 face-related keys on the body mesh (6 eye + 6 mouth-open/sad/happy + 4 vowel + 6 scare/gein/frown/smile/:3 + 3 tongue/maw + 3 throat/esophagus). The 14 figure was not reproduced from either the GLB or the original blend and is NOT used here."},
 "mapping":jessy_map}

# ---------------- RAHKASA (bone face, body-only morphs) ----------------
R_UM_L = ["uppermouth01.L","uppermouth02.L"]; R_UM_R = ["uppermouth01.R","uppermouth02.R"]
R_LM_L = ["lowermouth01.L","lowermouth02.L","lowermouth03.L"]; R_LM_R = ["lowermouth01.R","lowermouth02.R","lowermouth03.R"]
R_UE_L = ["uppereye01.L","uppereye02.L","uppereye03.L"]; R_UE_R = ["uppereye01.R","uppereye02.R","uppereye03.R"]
R_LE_L = ["lowereye01.L","lowereye02.L","lowereye03.L"]; R_LE_R = ["lowereye01.R","lowereye02.R","lowereye03.R"]
rahkasa_map = {
 "jawOpen": C(["lowermouthMid","lowermouth01.L","lowermouth02.L","lowermouth03.L","lowermouth01.R","lowermouth02.R","lowermouth03.R"], note="No jaw bone exists; jawOpen is approximated by lowering the lower-lip bones."),
 "jawForward": U("No jaw bone and no jaw morph."), "jawLeft": U("No jaw bone and no jaw morph."), "jawRight": U("No jaw bone and no jaw morph."),
 "mouthClose": C(["uppermouthMid","lowermouthMid"], note="Lip mids together; no jaw bone to close."),
 "mouthFunnel": C(["uppermouthMid","lowermouthMid"] + R_UM_L + R_UM_R + R_LM_L + R_LM_R, note="No corner bones and no *_out bones; funnel is approximate."),
 "mouthPucker": C(["uppermouthMid","lowermouthMid"] + R_UM_L + R_UM_R + R_LM_L + R_LM_R, note="No corner bones; pucker is approximate."),
 "mouthLeft": C(R_UM_L + R_LM_L, note="Same-side segments only; no corner bone."),
 "mouthRight": C(R_UM_R + R_LM_R, note="Same-side segments only; no corner bone."),
 "mouthSmileLeft": C(R_UM_L + R_LM_L, note="No corner bone; smile is approximate."),
 "mouthSmileRight": C(R_UM_R + R_LM_R, note="No corner bone; smile is approximate."),
 "mouthFrownLeft": C(R_UM_L + R_LM_L, note="Same segments as smile; direction is opposite and unverified here."),
 "mouthFrownRight": C(R_UM_R + R_LM_R, note="Same segments as smile; direction is opposite and unverified here."),
 "mouthDimpleLeft": C(["cheek.L"], note="Dimple is approximate; no dedicated dimple bone."),
 "mouthDimpleRight": C(["cheek.R"], note="Dimple is approximate; no dedicated dimple bone."),
 "mouthStretchLeft": C(R_UM_L + R_LM_L), "mouthStretchRight": C(R_UM_R + R_LM_R),
 "mouthRollLower": C(R_LM_L + R_LM_R + ["lowermouthMid"]), "mouthRollUpper": C(R_UM_L + R_UM_R + ["uppermouthMid"]),
 "mouthShrugLower": C(["lowermouthMid"] + R_LM_L + R_LM_R, note="Shrug direction unverified here."),
 "mouthShrugUpper": C(["uppermouthMid"] + R_UM_L + R_UM_R, note="Shrug direction unverified here."),
 "mouthPressLeft": C(R_UM_L + R_LM_L), "mouthPressRight": C(R_UM_R + R_LM_R),
 "mouthLowerDownLeft": C(R_LM_L), "mouthLowerDownRight": C(R_LM_R),
 "mouthUpperUpLeft": C(R_UM_L), "mouthUpperUpRight": C(R_UM_R),
 "browDownLeft": U("No brow bones and no brow morphs."), "browDownRight": U("No brow bones and no brow morphs."),
 "browInnerUp": U("No brow bones and no brow morphs."),
 "browOuterUpLeft": U("No brow bones and no brow morphs."), "browOuterUpRight": U("No brow bones and no brow morphs."),
 "cheekPuff": U("Cheek bones exist (cheek.L/R) but no forward/puff control by name."),
 "cheekSquintLeft": M(["cheek.L"]), "cheekSquintRight": M(["cheek.R"]),
 "eyeBlinkLeft": M(R_UE_L + R_LE_L + ["eyelash01.L","eyelash02.L","eyelash03.L","eyelash04.L","eyelash05.L","eyelash06.L"]),
 "eyeBlinkRight": M(R_UE_R + R_LE_R + ["eyelash01.R","eyelash02.R","eyelash03.R","eyelash04.R","eyelash05.R","eyelash06.R"]),
 "eyeSquintLeft": C(R_LE_L + ["cheek.L"]), "eyeSquintRight": C(R_LE_R + ["cheek.R"]),
 "eyeWideLeft": C(R_UE_L, note="Same upper-eye bones as blink; direction is opposite and unverified here."),
 "eyeWideRight": C(R_UE_R, note="Same upper-eye bones as blink; direction is opposite and unverified here."),
 "eyeLookDownLeft": M(["eyeball.L"]), "eyeLookDownRight": M(["eyeball.R"]),
 "eyeLookInLeft": M(["eyeball.L"]), "eyeLookInRight": M(["eyeball.R"]),
 "eyeLookOutLeft": M(["eyeball.L"]), "eyeLookOutRight": M(["eyeball.R"]),
 "eyeLookUpLeft": M(["eyeball.L"]), "eyeLookUpRight": M(["eyeball.R"]),
 "noseSneerLeft": U("No nose bones and no nose morphs."), "noseSneerRight": U("No nose bones and no nose morphs."),
 "tongueOut": U("TONGUE BONES: ZERO and tongue morphs: ZERO. No tongue target exists; fallback = author a tongue later, or leave the tongue still. No chain is faked here."),
}
RAH_MORPHS = ["Local Adjust Shapes","Torso Shapes","PelvisWidth","WaistWidth","ChestWidth","ShoulderWidth","BackCurve","RibcageDefine","WaistBoneDefine","Legs Shapes","HipsThiccness","HipsSlim","AnklesThiccness","ThighGap","FeetCurve","Arms Shapes","ArmsThiccness","ArmsSlim","ForearmsDefined","NailsLonger","Breasts Shapes","BreastsLarge","BreastsSmall","BreastsUpwards","BreastsRounded","BreastsGrab","BreastsPaizuri","BreastsBalloons","BreastsApart","BreastsTogether","BreastsCleavage","BreastsRaise","BreastsLonger","BreastsDefine","BreastsSpread","BreastsWider","BreastsSmoosh","Nipple Shapes","No Nipples","BreastsNipplePerky","BreastsNippleSize","BreastsNippleOutwards","BreastsNippleRound","BreastsNippleInvertedTriangle","BreastsNippleInvertedLine","BreastsNippleCannon","BreastsAreolaBigger","Belly Shapes","BellyPregnant","BellyDefine","BellyChubby","BellyUndefined","BulgeGroin1","BulgeGroin2","Inflation Shapes","BellyStuffed","BellyBalloon","BellyBulgeStruggle1","BellyBulgeStruggle2","BellyBulgeStruggle3","BellyBulgeStruggle4","BellyBulgeStruggle5","BellyBulgeStruggle6","Ass Shapes","AssThiccness","AssUndefined","AssLowered","Fitness Shapes","Genitals Shapes","Vagina Shapes","VagOpen","VagOpen2","VagOpen3","VagPuffy","VagLipsPuffy","VagClitBigger","AnusOpen","Fullbody Shapes","BodyPositive","BodyPetite","BodyDefine","BodyshapeMale","NONFUNCTIONAL (RIG CHANGE REQUIRED)","BodyshapeShortstack","FOR SHAPEKEY TRANSFERS","ShapeV5Old","ShapeV4","ShapeV3","ShapeV4.1","Corrective Shapes","KneeBendCorrect.L","KneeBendCorrect.R","FootBendCorrect.L","FootBendCorrect.R","ToesBendCorrect.L","ToesBendCorrect.R","ArmBendCorrect.L","ArmBendCorrect.R"]
rahkasa = {"model":"Rahkasa","slug":"rahkasa","control_type":"bone (mouth/eyes/cheeks) — morphs are body-only, NOT face morphs",
 "source_file":"all-models-work/phone-glbs/rahkasa_phone.glb (skins: RahkasaRIG 975 joints; RahkasaRIG_Deform 134 joints; body mesh 98 morph targets with targetNames) and browser-download original Rahkasa.blend (rig 975 bones; rig_deform 133 bones; RahkasaBody 99 shape keys incl. Basis)",
 "verification":"VERIFIED from file (GLB JSON-chunk parse with targetNames + read-only headless-Blender dump of the original blend)",
 "face_bones":40,"mouth_bones":12,"tongue_bones":0,
 "tongue":{"count":0,"bone_names":[],"note":"Zero tongue bones in both rigs and zero tongue morphs. tongueOut is UNMAPPED."},
 "mouth":{"upper_lip":["uppermouthMid","uppermouth01.L","uppermouth02.L","uppermouth01.R","uppermouth02.R"],
   "lower_lip":["lowermouthMid","lowermouth01.L","lowermouth02.L","lowermouth03.L","lowermouth01.R","lowermouth02.R","lowermouth03.R"],
   "corners":[],"jaw":[],"chin":[],"teeth":[],
   "note":"No corner, jaw, chin or teeth bones exist. Mouth shapes use upper/lower segments only."},
 "brows":{"bones":[],"note":"No brow bones exist."},
 "eyes":{"eyeballs":["eyeball.L","eyeball.R"],"upper_L":R_UE_L,"upper_R":R_UE_R,"lower_L":R_LE_L,"lower_R":R_LE_R,
   "eyelashes_L":["eyelash01.L","eyelash02.L","eyelash03.L","eyelash04.L","eyelash05.L","eyelash06.L"],
   "eyelashes_R":["eyelash01.R","eyelash02.R","eyelash03.R","eyelash04.R","eyelash05.R","eyelash06.R"]},
 "cheeks":{"left":["cheek.L"],"right":["cheek.R"]},
 "nose":{"bones":[],"note":"No nose bones exist."},
 "morphs":{"total_targets":98,"total_shape_keys_in_original_incl_basis":99,"face_related":0,"all_morph_target_names":RAH_MORPHS,
   "count_correction":"CORRECTION TO TASK PREMISE: the task brief called Rahkasa's 98 morphs face morphs. Measured: all 98 are body/breast/belly/genital/corrective shapes; ZERO are face expressions. Rahkasa's face is bone-driven (mouth/eye/cheek bones above), not morph-driven. The 98 names are listed in full in this JSON for audit."},
 "mapping":rahkasa_map}

# ---------------- MADELYN (GLB Control Rig only) ----------------
MA_TONGUE = [f"tongue{i:02d}" for i in range(20)]
madelyn_map = {
 "jawOpen": C(["Mouth"], note="Single Mouth bone only; no jaw bone exists. Whether Mouth opens the jaw is unverified."),
 "jawForward": U("No jaw bone."), "jawLeft": U("No jaw bone."), "jawRight": U("No jaw bone."),
 "mouthClose": C(["Mouth"], note="Single shared Mouth bone; close direction unverified."),
 "mouthFunnel": U("No lip/corner segmentation."), "mouthPucker": U("No lip/corner segmentation."),
 "mouthLeft": U("No per-side lip bones."), "mouthRight": U("No per-side lip bones."),
 "mouthSmileLeft": C(["Mouth"], note="Single shared Mouth bone; smile is approximate at best."),
 "mouthSmileRight": C(["Mouth"], note="Single shared Mouth bone; smile is approximate at best."),
 "mouthFrownLeft": C(["Mouth"], note="Single shared Mouth bone; frown is approximate at best."),
 "mouthFrownRight": C(["Mouth"], note="Single shared Mouth bone; frown is approximate at best."),
 "mouthDimpleLeft": U("No cheek/dimple bones."), "mouthDimpleRight": U("No cheek/dimple bones."),
 "mouthStretchLeft": U("No lip segmentation."), "mouthStretchRight": U("No lip segmentation."),
 "mouthRollLower": U("No lip bones."), "mouthRollUpper": U("No lip bones."),
 "mouthShrugLower": U("No lip bones."), "mouthShrugUpper": U("No lip bones."),
 "mouthPressLeft": U("No lip bones."), "mouthPressRight": U("No lip bones."),
 "mouthLowerDownLeft": U("No lip bones."), "mouthLowerDownRight": U("No lip bones."),
 "mouthUpperUpLeft": U("No lip bones."), "mouthUpperUpRight": U("No lip bones."),
 "browDownLeft": C(["eyebrow_control"], note="Single bilateral eyebrow control; no per-side brow bones."),
 "browDownRight": C(["eyebrow_control"], note="Single bilateral eyebrow control; no per-side brow bones."),
 "browInnerUp": C(["eyebrow_control"], note="Single bilateral control; inner/outer split does not exist."),
 "browOuterUpLeft": C(["eyebrow_control"], note="Single bilateral control; no per-side split."),
 "browOuterUpRight": C(["eyebrow_control"], note="Single bilateral control; no per-side split."),
 "cheekPuff": U("No cheek bones and no morphs in the measured GLB."),
 "cheekSquintLeft": U("No cheek bones and no morphs in the measured GLB."),
 "cheekSquintRight": U("No cheek bones and no morphs in the measured GLB."),
 "eyeBlinkLeft": U("No eyelid bones in the measured GLB (eye controls are eye_master/eyeL_ctrl/eyeR_ctrl/J_Adj_FaceEye only)."),
 "eyeBlinkRight": U("No eyelid bones in the measured GLB."),
 "eyeSquintLeft": U("No eyelid/cheek bones."), "eyeSquintRight": U("No eyelid/cheek bones."),
 "eyeWideLeft": U("No eyelid bones."), "eyeWideRight": U("No eyelid bones."),
 "eyeLookDownLeft": M(["eyeL_ctrl"]), "eyeLookDownRight": M(["eyeR_ctrl"]),
 "eyeLookInLeft": M(["eyeL_ctrl"]), "eyeLookInRight": M(["eyeR_ctrl"]),
 "eyeLookOutLeft": M(["eyeL_ctrl"]), "eyeLookOutRight": M(["eyeR_ctrl"]),
 "eyeLookUpLeft": M(["eyeL_ctrl"]), "eyeLookUpRight": M(["eyeR_ctrl"]),
 "noseSneerLeft": U("No nose bones and no morphs in the measured GLB."),
 "noseSneerRight": U("No nose bones and no morphs in the measured GLB."),
 "tongueOut": M(MA_TONGUE, note="Full 20-bone chain tongue00-19. This is Madelyn's strongest face system; lips/jaw are the weak side, not the tongue."),
}
madelyn = {"model":"Madelyn","slug":"madelyn","control_type":"bone (tongue + eyes + single Mouth/eyebrow controls) — NO morphs found in the measured file",
 "source_file":"hold-none-work/src/Madelyn.glb and hold-none-work/phone-glbs/madelyn_phone.glb (both: skin Control Rig, 522 joints; 0 morph targets). No Madelyn original blend was found on disk.",
 "verification":"PARTIALLY VERIFIED — bones from GLB JSON-chunk parse (both GLB copies agree: 522 joints, tongue00-19). Morph claim UNVERIFIED: no original blend on disk and the measured GLBs carry 0 morph targets.",
 "face_bones_measured_glb":28,"mouth_bones_measured_glb":1,
 "tongue":{"count":20,"chain":MA_TONGUE,"all_tongue_bone_names":MA_TONGUE,
   "note":"CORRECTION TO TASK PREMISE: the task brief said tongue 16 (tongue00, tongue05-19) and 92 morphs. Measured GLB chain is 20 consecutive bones, tongue00 through tongue19. The 16-count and the 92-morph figure were NOT reproduced from any file on disk and are NOT used here."},
 "mouth":{"single_bone":["Mouth"],"upper_lip":[],"lower_lip":[],"corners":[],"jaw":[],"chin":[],"teeth":[],
   "note":"Lips and jaw have NO bones at all except the single Mouth bone. Do not map lip segments for Madelyn — they do not exist in the measured file."},
 "brows":{"single":["eyebrow_control"]},
 "eyes":{"controls":["eye_master","eyeL_ctrl","eyeR_ctrl"],"adjust":["J_Adj_L_FaceEye","J_Adj_R_FaceEye"],"facebase":["facebase"]},
 "cheeks":{"bones":[]},
 "nose":{"bones":[]},
 "morphs":{"count_in_measured_glb":0,
   "note":"UNVERIFIED CLAIM: the ranking/task premise of 92 morphs could not be reproduced — no Madelyn blend was found on disk and both GLB copies carry 0 morph targets. If a 92-morph Madelyn file exists elsewhere, it was not measured here and its keys are not listed."},
 "mapping":madelyn_map}

MODELS = [qhala, adri, kiriko, daldri, kasumi, pond, jessy, rahkasa, madelyn]

def counts(m):
    mp = m["mapping"]
    return {"mapped": sum(1 for v in mp.values() if v["kind"]=="mapped"),
            "candidate": sum(1 for v in mp.values() if v["kind"]=="candidate"),
            "unmapped": sum(1 for v in mp.values() if v["kind"]=="unmapped")}

def md_for(m):
    mp = m["mapping"]; c = counts(m)
    lines = []
    lines.append(f"# {m['model']} — ARKit 52 face/tongue mapping")
    lines.append("")
    lines.append("Private only. Nothing pushed. Mapping tables only — no animation was applied to any model in this job.")
    lines.append("")
    lines.append(f"- **Control type:** {m['control_type']}")
    lines.append(f"- **Source measured:** {m['source_file']}")
    lines.append(f"- **Verification:** {m['verification']}")
    lines.append(f"- **Coverage:** {c['mapped']} mapped / {c['candidate']} candidate (shared or unverified deformation) / {c['unmapped']} unmapped, out of 52 ARKit shapes.")
    lines.append("")
    lines.append("Kinds: **mapped** = a control whose name denotes that region/action. **candidate** = a control exists for the region but the exact ARKit action is a shared/secondary use, or (for morphs) its deformation was not verified in this mapping-only job. **unmapped** = no counterpart found — nothing was invented for these rows. Rotation axes, directions and weights are NOT verified here; the animation job must test them.")
    lines.append("")
    lines.append("## ARKit 52 mapping")
    lines.append("")
    lines.append("| ARKit shape | Kind | Target control(s) — exact names | Note |")
    lines.append("|---|---|---|---|")
    for a in ARKIT:
        v = mp[a]
        tgt = ", ".join(f"`{t}`" for t in v["targets"]) if v["targets"] else "—"
        lines.append(f"| {a} | {v['kind']} | {tgt} | {v['note']} |")
    lines.append("")
    if "mapping_note" in m:
        lines.append(f"> {m['mapping_note']}")
        lines.append("")
    # grouped sections, excluding mapping + a few meta keys
    skip = {"model","slug","control_type","source_file","verification","mapping","mapping_note"}
    for k, v in m.items():
        if k in skip: continue
        lines.append(f"## {k}")
        lines.append("")
        lines.append("```json")
        lines.append(json.dumps(v, indent=1, ensure_ascii=False))
        lines.append("```")
        lines.append("")
    if "original_morph_mapping" in m:
        pass  # already rendered via loop (it is a key not in skip) — keep
    return "\n".join(lines)

for m in MODELS:
    for a in ARKIT:
        assert a in m["mapping"], (m["model"], a)
    m["counts"] = counts(m)
    m["unmapped"] = [a for a in ARKIT if m["mapping"][a]["kind"]=="unmapped"]
    m["candidates"] = [a for a in ARKIT if m["mapping"][a]["kind"]=="candidate"]
    with open(os.path.join(OUT, m["slug"] + ".json"), "w") as f:
        json.dump(m, f, indent=1, ensure_ascii=False)
    with open(os.path.join(OUT, m["slug"] + ".md"), "w") as f:
        f.write(md_for(m))
    print(m["slug"], m["counts"], "unmapped:", m["unmapped"])

# summary
sl = ["# Face/tongue mapping — summary", "",
 "Private only. Nothing pushed. Mapping tables only — no animation was applied in this job.",
 "",
 "How to read: **mapped** = a control whose name denotes that region/action. **candidate** = region control exists but the ARKit action is a shared/secondary use or its deformation is unverified. **unmapped** = no counterpart found. Counts are out of the 52 ARKit shapes. Bone/morph names are exact copies from the parsed files; nothing was invented.",
 "",
 "| Model | Control type | Tongue chain | Mouth control | Mapped / Candidate / Unmapped | Verification |",
 "|---|---|---|---|---|---|"]
for m in MODELS:
    c = m["counts"]
    if m["slug"] == "qhala": tongue = "94 unique (main rig 94 + 2nd rig 16, 2nd-rig names subset of main); control chain tongue00-14"
    elif m["slug"] == "adri": tongue = "18: tongue01-04 + ik_tongue01-04 + inv + root/parent"
    elif m["slug"] == "kiriko-original": tongue = "Genesis 8 + Rigify 19 (unique 19 across rigs)"
    elif m["slug"] == "daldri": tongue = "13 main (control: tongue; segments DEF/tweak) + 3 metarig (tongue, tongue.001, tongue.002)"
    elif m["slug"] == "kasumi": tongue = "15: tongue, tongue.001-003, tongue_master + layers"
    elif m["slug"] == "pond": tongue = "17: Tongue1/1B/2/2B/3 + Tuyutongue_A-L"
    elif m["slug"] == "jessy": tongue = "ZERO bones; morph candidates Longue, Longue :3 (unverified)"
    elif m["slug"] == "rahkasa": tongue = "ZERO bones, ZERO tongue morphs"
    elif m["slug"] == "madelyn": tongue = "20: tongue00-19 (measured GLB)"
    if m["slug"] == "qhala": mouth = "Lip segments 01-05 per side + masters + *_out; jaw; NO chin/teeth bones found"
    elif m["slug"] in ("adri","kiriko-original"): mouth = "Genesis lip inner/outer/middle + corners; lowerJaw; chin; teeth"
    elif m["slug"] == "daldri": mouth = "lip.T/B + side segments; lip_end as corners; jaw_master; chin; teeth.T/B"
    elif m["slug"] == "kasumi": mouth = "lip.T/B + side segments; lips.L/R corners; jaw_master; chin; teeth.T/B"
    elif m["slug"] == "pond": mouth = "Head_lip_upper/lower 1a-c + middles; corners; Jaw; teeth"
    elif m["slug"] == "jessy": mouth = "28 face morphs (Mouth Open A/B, Sad, Happy, FF/E/U/Oh, etc.); NO mouth bones"
    elif m["slug"] == "rahkasa": mouth = "uppermouth01/02 + lowermouth01-03 + mids; NO corner/jaw/chin/teeth bones"
    elif m["slug"] == "madelyn": mouth = "Single Mouth bone only; NO lip/jaw/chin/teeth bones"
    sl.append(f"| {m['model']} | {m['control_type']} | {tongue} | {mouth} | {c['mapped']} / {c['candidate']} / {c['unmapped']} | {m['verification']} |")
sl.append("")
sl.append("## Corrections to the task brief / ranking premises (measured, not assumed)")
sl.append("")
sl.append("- **Jessy face keys: 28, not 14.** Measured on Esfera.004 in the phone GLB and on Jessy.Body in the original blend (46 keys incl. New Base). The 14 figure was not reproduced from either file.")
sl.append("- **Rahkasa morphs are body-only, not face morphs.** All 98 targets are torso/breast/belly/genital/corrective shapes; 0 are face expressions. Rahkasa's face is bone-driven (mouth/eye/cheek bones, 0 tongue bones, 0 brow bones, 0 nose bones).")
sl.append("- **Madelyn: 20 tongue bones and 0 morphs in the measured files, not 16 tongue / 92 morphs.** Both GLB copies (src + phone) carry the 522-bone Control Rig with tongue00-19 and 0 morph targets. No Madelyn original blend was found on disk, so the 92-morph claim is UNVERIFIED, not repeated as fact.")
sl.append("- **Qhala: no chin or teeth bones found** in either GLB skin by name, despite the ranking's mouth description mentioning chin/teeth. Chin/teeth actions are therefore not mapped to a bone for Qhala.")
sl.append("- **Daldri face-count note:** the work-blend dump's loose face pattern gave 384 main + 81 metarig vs the ranking's 402 + 87; tongue counts (13 + 3) agree exactly, so the difference is pattern scope, not missing bones.")
sl.append("- **Kiriko:** the shipped GLB is Genesis-only (the known re-export fault). The mapping in kiriko-original uses the original blend's Genesis + Rigify rigs; the shipped GLB alone would understate her face system.")
sl.append("- **Pond:** the shipped src GLB (52-bone Western Heart skeleton, 0 face bones) is NOT the mapping source. The mapping uses pond_boots.glb (224-bone original rig).")
sl.append("")
sl.append("## Unmapped highlights (per model)")
sl.append("")
for m in MODELS:
    sl.append(f"- **{m['model']}** ({len(m['unmapped'])} unmapped): {', '.join(m['unmapped']) if m['unmapped'] else 'none — every ARKit shape has at least a candidate control.'}")
    if m["candidates"]:
        sl.append(f"  - Candidates ({len(m['candidates'])}): {', '.join(m['candidates'])}")
sl.append("")
sl.append("## Files in this folder")
sl.append("")
for m in MODELS:
    sl.append(f"- `{m['slug']}.json` + `{m['slug']}.md` — {m['model']}")
sl.append("- `SUMMARY.md` — this file")
sl.append("")
sl.append("## What was NOT done (by design)")
sl.append("")
sl.append("- No animation was applied to any model. No bone was rotated, no morph weight was set, no file was written back into a model file. The running 143-expression test job's files were not touched.")
sl.append("- Directions, rotation axes and morph weights are not verified by these tables; they are the animation job's test step.")
with open(os.path.join(OUT, "SUMMARY.md"), "w") as f:
    f.write("\n".join(sl) + "\n")
print("SUMMARY written")
