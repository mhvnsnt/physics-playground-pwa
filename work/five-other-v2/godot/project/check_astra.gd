extends SceneTree

# Headless check: load the imported Astra scene, count nodes/bones,
# and resolve bones through PhysiqueBoneMap. Run with:
#   godot --headless --path . -s check_astra.gd
func _init() -> void:
	var path := "res://.godot/imported/astra.glb-e23b680e37d4db1c300abe73a7d7e4e9.scn"
	var packed := load(path) as PackedScene
	if packed == null:
		print("ASTRA_CHECK FAILED: could not load imported scene")
		quit(1)
		return
	var inst := packed.instantiate()
	var nodes := 0
	var bones := 0
	var meshes := 0
	var skins := 0
	var mapped := 0
	var mapped_jobs: Array = []
	var stack: Array = [inst]
	while stack.size() > 0:
		var n: Node = stack.pop_back()
		nodes += 1
		if n is MeshInstance3D:
			meshes += 1
		if n is Skeleton3D:
			var sk: Skeleton3D = n
			bones += sk.get_bone_count()
			skins += 1
			for i in range(sk.get_bone_count()):
				var job := PhysiqueBoneMap.job_for_bone(sk.get_bone_name(i))
				if job != "" and job not in mapped_jobs:
					mapped_jobs.append(job)
					mapped += 1
		for c in n.get_children():
			stack.append(c)
	print("ASTRA_CHECK nodes=" + str(nodes) + " meshes=" + str(meshes) + " skeletons=" + str(skins) + " bones=" + str(bones) + " mapped_jobs=" + str(mapped) + " jobs=" + str(mapped_jobs))
	quit(0)
