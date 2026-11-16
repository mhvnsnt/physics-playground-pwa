extends SceneTree
func _init() -> void:
	var packed := load("res://.godot/imported/astra.glb-e23b680e37d4db1c300abe73a7d7e4e9.scn") as PackedScene
	var inst := packed.instantiate()
	var stack: Array = [inst]
	while stack.size() > 0:
		var n: Node = stack.pop_back()
		if n is Skeleton3D:
			var sk: Skeleton3D = n
			for i in range(sk.get_bone_count()):
				print("BONE " + str(i) + " " + sk.get_bone_name(i))
		for c in n.get_children():
			stack.append(c)
	quit(0)
