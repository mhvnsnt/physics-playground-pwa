## Canonical bone map, Godot side.
## Same 21 standard jobs as Physique Lab's universal skeleton:
## VRM 1.0 / Mixamo / Unreal Manny-Quinn names resolve to ONE job name,
## so one controller works for every model regardless of source rig.
## Extra chains (tail, ears, hair, breast, butt, thigh, belly) are
## hand-mapped per character type — they are NOT Manny/Quinn bones.
extends RefCounted
class_name PhysiqueBoneMap

const JOBS: Dictionary = {
	"hips": ["Hips", "mixamorig:Hips", "pelvis", "hips", "ORG-hips", "DEF-hips"],
	"spine": ["Spine", "mixamorig:Spine", "spine_01", "spine", "spine_fk", "ORG-spine", "DEF-spine", "spine_fk.001"],
	"chest": ["Chest", "mixamorig:Spine2", "spine_03", "chest", "ORG-chest", "DEF-chest", "spine_fk.002", "spine_fk.003"],
	"neck": ["Neck", "mixamorig:Neck", "neck_01", "neck", "ORG-neck", "DEF-neck"],
	"head": ["Head", "mixamorig:Head", "head", "ORG-head", "DEF-head"],
	"left_upper_arm": ["LeftUpperArm", "mixamorig:LeftArm", "upperarm_l", "upper_arm_fk.L", "ORG-upper_arm.L", "DEF-upper_arm.L"],
	"right_upper_arm": ["RightUpperArm", "mixamorig:RightArm", "upperarm_r", "upper_arm_fk.R", "ORG-upper_arm.R", "DEF-upper_arm.R"],
	"left_forearm": ["LeftLowerArm", "mixamorig:LeftForeArm", "lowerarm_l", "forearm_fk.L", "ORG-forearm.L", "DEF-forearm.L"],
	"right_forearm": ["RightLowerArm", "mixamorig:RightForeArm", "lowerarm_r", "forearm_fk.R", "ORG-forearm.R", "DEF-forearm.R"],
	"left_hand": ["LeftHand", "mixamorig:LeftHand", "hand_l", "hand_fk.L", "ORG-hand.L", "DEF-hand.L"],
	"right_hand": ["RightHand", "mixamorig:RightHand", "hand_r", "hand_fk.R", "ORG-hand.R", "DEF-hand.R"],
	"left_thigh": ["LeftUpperLeg", "mixamorig:LeftUpLeg", "thigh_l", "thigh_fk.L", "ORG-thigh.L", "DEF-thigh.L"],
	"right_thigh": ["RightUpperLeg", "mixamorig:RightUpLeg", "thigh_r", "thigh_fk.R", "ORG-thigh.R", "DEF-thigh.R"],
	"left_shin": ["LeftLowerLeg", "mixamorig:LeftLeg", "calf_l", "shin_fk.L", "ORG-shin.L", "DEF-shin.L"],
	"right_shin": ["RightLowerLeg", "mixamorig:RightLeg", "calf_r", "shin_fk.R", "ORG-shin.R", "DEF-shin.R"],
	"left_foot": ["LeftFoot", "mixamorig:LeftFoot", "foot_l", "foot_fk.L", "ORG-foot.L", "DEF-foot.L"],
	"right_foot": ["RightFoot", "mixamorig:RightFoot", "foot_r", "foot_fk.R", "ORG-foot.R", "DEF-foot.R"],
	"left_toes": ["LeftToes", "mixamorig:LeftToeBase", "ball_l", "toe.L", "ORG-toe.L", "DEF-toe.L"],
	"right_toes": ["RightToes", "mixamorig:RightToeBase", "ball_r", "toe.R", "ORG-toe.R", "DEF-toe.R"],
	"left_shoulder": ["LeftShoulder", "mixamorig:LeftShoulder", "clavicle_l", "shoulder.L", "ORG-shoulder.L", "DEF-shoulder.L"],
	"right_shoulder": ["RightShoulder", "mixamorig:RightShoulder", "clavicle_r", "shoulder.R", "ORG-shoulder.R", "DEF-shoulder.R"],
	"right_eye": ["RightEye", "mixamorig:RightEye", "eye_r", "eye.R", "ORG-eye.R", "DEF-eye.R"],
	"left_eye": ["LeftEye", "mixamorig:LeftEye", "eye_l", "eye.L", "ORG-eye.L", "DEF-eye.L"],
}

static func job_for_bone(bone_name: String) -> String:
	for job in JOBS.keys():
		if bone_name in JOBS[job]:
			return job
	return ""
