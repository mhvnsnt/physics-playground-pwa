import bpy, re
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/lane2b-work/laezel_working.blend")
rig = bpy.data.objects["BG3 Female Rig"]
pb_names = [pb.name for pb in rig.pose.bones]
print("POSE_BONES_TOTAL", len(pb_names), flush=True)
print("POSE_HAS_lShldrBend", 'lShldrBend' in pb_names, "POSE_HAS_ShldrBend.L", 'ShldrBend.L' in pb_names, flush=True)
print("POSE_Shldr_like", [n for n in pb_names if 'Shldr' in n], flush=True)
print("POSE_Hand_like", [n for n in pb_names if 'Hand' in n], flush=True)
mesh = bpy.data.objects["BG3 Female"]
vg = [g.name for g in mesh.vertex_groups]
print("VG_TOTAL", len(vg), flush=True)
print("VG_Shldr_like", [n for n in vg if 'Shldr' in n], flush=True)
print("VG_Hand_like", [n for n in vg if 'Hand' in n][:20], flush=True)
act = bpy.data.actions["BG3 Female Rig.001|Scene"]
bones = set()
for layer in act.layers:
    for strip in layer.strips:
        for cb in strip.channelbags:
            for fc in cb.fcurves:
                m = re.search(r'pose\.bones\["([^"]+)"\]', fc.data_path)
                if m: bones.add(m.group(1))
print("ACTION_BONES_TOTAL", len(bones), flush=True)
print("ACTION_Shldr_like", sorted([n for n in bones if 'Shldr' in n]), flush=True)
print("ACTION_Hand_like", sorted([n for n in bones if 'Hand' in n]), flush=True)
print("ACTION_BONES_IN_POSE", len([b for b in bones if b in pb_names]), "of", len(bones), flush=True)
print("ACTION_BONES_NOT_IN_POSE_SAMPLE", sorted([b for b in bones if b not in pb_names])[:30], flush=True)
print("NAMES_DONE", flush=True)
