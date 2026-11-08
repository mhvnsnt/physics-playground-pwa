# Flat-colour fallback for phone eyes (workspace copy of the /tmp script lost
# in the 2026-11-03 VM reboot). Run on the PHONE WORK copy only, before export.
# The eye materials in the original have NO Principled node at all: a single
# procedural group node feeds the Surface output, and a diffuse bake of it
# came out black (the group is emission-driven). So for the phone copy the
# material is rebuilt as a plain Principled node with a flat colour sampled
# from the proof render: iris yellow-green, sclera off-white. Pupil shape is
# geometry/shapekey-driven in Blender and the iris mesh is a ring, so the
# black socket behind it still reads as a pupil in the phone file.
# This is a fallback, honestly labelled, not a baked iris/sclera picture.
import bpy

FLAT = {
    'Tiny Iris 1.3 (Cat Default Constrict)': ((0.65, 0.85, 0.15, 1.0), 0.3),
    'Tiny Sclera 1.3 (Cat Default Constrict)': ((0.95, 0.95, 0.95, 1.0), 0.4),
}
for mname, (col, rough) in FLAT.items():
    m = bpy.data.materials.get(mname)
    if not m:
        print("FLAT missing", mname); continue
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    p.location = (0, 0)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    out.location = (300, 0)
    nt.links.new(p.outputs['BSDF'], out.inputs['Surface'])
    p.inputs['Base Color'].default_value = col
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = 0.0
    print("FLAT", mname, col)
bpy.ops.wm.save_mainfile()
print("FLAT EYES SAVED")
