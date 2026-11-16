## Canonical bone map, Godot side.
## Same 21 standard jobs as Physique Lab's universal skeleton:
## VRM 1.0 / Mixamo / Unreal Manny-Quinn names resolve to ONE job name,
## so one controller works for every model regardless of source rig.
## Extra chains (tail, ears, hair, breast, butt, thigh, belly) are
## hand-mapped per character type — they are NOT Manny/Quinn bones.
extends RefCounted
class_name PhysiqueBoneMap

const JOBS: Dictionary = {
	"hips": ["Hips", "mixamorig:Hips", "pelvis"],
	"spine": ["Spine", "mixamorig:Spine", "spine_01"],
	"chest": ["Chest", "mixamorig:Spine2", "spine_03"],
	"neck": ["Neck", "mixamorig:Neck", "neck_01"],
	"head": ["Head", "mixamorig:Head", "head"],
	"left_upper_arm": ["LeftUpperArm", "mixamorig:LeftArm", "upperarm_l"],
	"right_upper_arm": ["RightUpperArm", "mixamorig:RightArm", "upperarm_r"],
	"left_forearm": ["LeftLowerArm", "mixamorig:LeftForeArm", "lowerarm_l"],
	"right_forearm": ["RightLowerArm", "mixamorig:RightForeArm", "lowerarm_r"],
	"left_hand": ["LeftHand", "mixamorig:LeftHand", "hand_l"],
	"right_hand": ["RightHand", "mixamorig:RightHand", "hand_r"],
	"left_thigh": ["LeftUpperLeg", "mixamorig:LeftUpLeg", "thigh_l"],
	"right_thigh": ["RightUpperLeg", "mixamorig:RightUpLeg", "thigh_r"],
	"left_shin": ["LeftLowerLeg", "mixamorig:LeftLeg", "calf_l"],
	"right_shin": ["RightLowerLeg", "mixamorig:RightLeg", "calf_r"],
	"left_foot": ["LeftFoot", "mixamorig:LeftFoot", "foot_l"],
	"right_foot": ["RightFoot", "mixamorig:RightFoot", "foot_r"],
	"left_toes": ["LeftToes", "mixamorig:LeftToeBase", "ball_l"],
	"right_toes": ["RightToes", "mixamorig:RightToeBase", "ball_r"],
	"left_shoulder": ["LeftShoulder", "mixamorig:LeftShoulder", "clavicle_l"],
	"right_shoulder": ["RightShoulder", "mixamorig:RightShoulder", "clavicle_r"],
	"left_eye": ["LeftEye", "mixamorig:LeftEye", "eye_l"],
}

static func job_for_bone(bone_name: String) -> String:
	for job in JOBS.keys():
		if bone_name in JOBS[job]:
			return job
	return ""
