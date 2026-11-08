import json, bpy
arm = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
for name in ["spine.002", "spine.005", "Elbow.L", "Elbow.R", "Knee.L", "Knee.R", "hand.L", "hand.R"]:
    b = arm.data.bones.get(name)
    print(name, "->", b.parent.name if b and b.parent else ("MISSING" if not b else "ROOT"))
