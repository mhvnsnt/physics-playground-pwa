import bpy, sys, json
src="/home/hatch/workspace/missing-favorites-work/qhala/qhala_FIXED.blend"
dst="/home/hatch/workspace/qhala-complete-100/qhala_COMPLETE.blend"
bpy.ops.wm.open_mainfile(filepath=src)
# 1) Fix head duplicate faces via validate
head_me=bpy.data.meshes['cobra_girl_head_MESH']
print("head polys before", len(head_me.polygons), "validate", head_me.validate(verbose=True))
print("head polys after", len(head_me.polygons), "validate again", head_me.validate(verbose=True))
# 2) Restore Cube.002 (eyelashes) material slots to original order
lash=bpy.data.objects['qhala_eyelashes']
print("lash slots before", [s.material.name if s.material else None for s in lash.material_slots])
for mname in ['qhala_head_B_tenth','qhala_mouth_B_tenth','socket_inner']:
    m=bpy.data.materials.get(mname)
    if m and m.name not in [s.material.name if s.material else None for s in lash.material_slots]:
        lash.data.materials.append(m)
print("lash slots after", [s.material.name if s.material else None for s in lash.material_slots])
from collections import Counter
print("lash face mats", Counter(p.material_index for p in lash.data.polygons))
# verify other meshes validate clean
for mn in ['cobra_girl_body_MESH','Tiny Eye 1.043','Cube','Cube.002','cobra_girl_feet_claws_MESH','cobra_girl_hand_claws_MESH','cobra_girl_tongue_MESH']:
    print("validate",mn, bpy.data.meshes[mn].validate(verbose=False))
bpy.ops.wm.save_mainfile(filepath=dst)
print("SAVED",dst)
