import bpy, json
# Kiriko rear surface at pelvis height
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend")
mesh=bpy.data.objects["Kiriko Mesh"]
sel=[v.co for v in mesh.data.vertices if 0.95 < v.co.z < 1.10]
print("pelvis-band verts", len(sel), "y min/max", min(v.y for v in sel), max(v.y for v in sel), "x range", min(v.x for v in sel), max(v.x for v in sel))
# verts near centre x~0 in band, rear-most
centre=sorted(sel, key=lambda v: abs(v.x))[:200]
print("centre-band y range", min(v.y for v in centre), max(v.y for v in centre))
json.dump({"band_y_min":min(v.y for v in sel),"band_y_max":max(v.y for v in sel)}, open("/home/hatch/workspace/physics-rugged-work/pelvis_band.json","w"))
# Hook ends
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/browser_downloads/sess-1062573267/browser-download-20261103T175113.252892865Z-0-AnalHook_V1.0.0.blend")
hook=bpy.data.objects["Hook"]
verts=[v.co for v in hook.data.vertices]
print("hook verts", len(verts), "x", min(v.x for v in verts), max(v.x for v in verts), "y", min(v.y for v in verts), max(v.y for v in verts), "z", min(v.z for v in verts), max(v.z for v in verts))
arm=bpy.data.objects["AnalHook_Armature"]
for b in arm.data.bones:
    print("bone", b.name, "head", [round(x,3) for x in b.head_local], "tail", [round(x,3) for x in b.tail_local])
