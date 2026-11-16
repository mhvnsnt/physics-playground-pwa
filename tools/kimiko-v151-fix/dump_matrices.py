"""Dump the full 4x4 matrices for the pelvis bone world, rim mpi, rim
matrix_world, rim local, and their product, to diagnose the -0.1744 Z
shift in the rings'/rim's matrix_world."""
import bpy, json
rig = bpy.data.objects['Kiriko']
scene = bpy.context.scene
scene.frame_set(1)
bpy.context.view_layer.update()
pb = rig.pose.bones['pelvis']
bw = rig.matrix_world @ pb.matrix
rim = bpy.data.objects['ANUS_RimTorus']
def m4(m):
    return [[round(v, 4) for v in row] for row in m]
out = {
    'bone_world': m4(bw),
    'rim_mpi': m4(rim.matrix_parent_inverse),
    'rim_matrix_world': m4(rim.matrix_world),
    'rim_local': m4(rim.matrix_local),
    'prod_bw_mpi_local': m4(bw @ rim.matrix_parent_inverse @ rim.matrix_local),
    'bone_length': round(pb.bone.length, 4),
    'pb_matrix_loc': [round(v, 4) for v in pb.matrix.translation],
    'pb_bone_matrix_local_loc': [round(v, 4) for v in pb.bone.matrix_local.translation],
    'rim_loc': [round(v, 4) for v in rim.location],
    'rim_rot': [round(v, 4) for v in rim.rotation_euler],
}
with open('/home/hatch/workspace/kimiko-v151-fix/matrix_dump.json', 'w') as f:
    json.dump(out, f, indent=1)
print('DUMPED')
