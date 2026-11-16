import bpy, sys, math
from mathutils import Vector

def fmt(v):
    return "(%.4f, %.4f, %.4f)" % (v[0], v[1], v[2])

def wbbox(o):
    try:
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    except Exception as e:
        return "bbox-error %s" % e
    mn = [min(p[i] for p in pts) for i in range(3)]
    mx = [max(p[i] for p in pts) for i in range(3)]
    cen = [(mn[i]+mx[i])/2 for i in range(3)]
    return "bboxMin=(%.4f, %.4f, %.4f) bboxMax=(%.4f, %.4f, %.4f) bboxCenter=(%.4f, %.4f, %.4f) size=(%.4f, %.4f, %.4f)" % (mn[0],mn[1],mn[2],mx[0],mx[1],mx[2],cen[0],cen[1],cen[2],mx[0]-mn[0],mx[1]-mn[1],mx[2]-mn[2])

print("FILE: " + bpy.data.filepath)
print("BLENDER: " + bpy.app.version_string)
print("OBJECTS: %d  MESHES: %d  ARMATURES: %d  EMPTIES: %d  CURVES: %d  ACTIONS: %d  IMAGES: %d  MATERIALS: %d" % (
    len(bpy.data.objects), len(bpy.data.meshes), len(bpy.data.armatures), sum(1 for o in bpy.data.objects if o.type=='EMPTY'),
    len(bpy.data.curves), len(bpy.data.actions), len(bpy.data.images), len(bpy.data.materials)))
print("--- socket-name scan (name match ONLY, not a socket claim) ---")
keys = ['socket','attach','grip','handle','hand','pelvis','mouth','hip','chest','head']
for o in bpy.data.objects:
    low = o.name.lower()
    hits = [k for k in keys if k in low]
    if hits:
        print("  OBJ name-match %r type=%s hits=%s origin=%s" % (o.name, o.type, hits, fmt(o.matrix_world.translation)))
for a in bpy.data.armatures:
    for b in a.bones:
        low = b.name.lower()
        hits = [k for k in keys if k in low]
        if hits:
            print("  BONE name-match %r armature=%s hits=%s head_local=%s tail_local=%s" % (b.name, a.name, hits, fmt(b.head_local), fmt(b.tail_local)))
print("--- empties (all) ---")
for o in bpy.data.objects:
    if o.type == 'EMPTY':
        print("  EMPTY %r parent=%r origin=%s" % (o.name, o.parent.name if o.parent else None, fmt(o.matrix_world.translation)))
print("--- armatures / bones ---")
for o in bpy.data.objects:
    if o.type == 'ARMATURE':
        arm = o.data
        print("  ARMATURE-OBJ %r rig=%r bones=%d origin=%s" % (o.name, arm.name, len(arm.bones), fmt(o.matrix_world.translation)))
        for b in arm.bones:
            # world head/tail via armature matrix
            wh = o.matrix_world @ b.head_local
            wt = o.matrix_world @ b.tail_local
            print("    BONE %r parent=%r head_world=%s tail_world=%s len=%.4f" % (b.name, b.parent.name if b.parent else None, fmt(wh), fmt(wt), (b.tail_local-b.head_local).length))
print("--- meshes (objects) ---")
for o in bpy.data.objects:
    if o.type == 'MESH':
        mods = [(m.type, m.object.name if getattr(m, 'object', None) else None) for m in o.modifiers]
        vg = list(o.vertex_groups.keys())[:8]
        sk = 0
        try:
            if o.data.shape_keys: sk = len(o.data.shape_keys.key_blocks)
        except Exception:
            pass
        print("  MESH %r parent=%r origin=%s verts=%d mats=%d shapekeys=%d modifiers=%s vgroups=%s %s" % (
            o.name, o.parent.name if o.parent else None, fmt(o.matrix_world.translation),
            len(o.data.vertices), len(o.data.materials), sk, mods, vg, wbbox(o)))
print("--- non-mesh objects ---")
for o in bpy.data.objects:
    if o.type != 'MESH':
        print("  %s %r parent=%r origin=%s dims=%s" % (o.type, o.name, o.parent.name if o.parent else None, fmt(o.matrix_world.translation), fmt(o.dimensions) if hasattr(o, 'dimensions') else 'n/a'))
print("--- images ---")
for im in bpy.data.images:
    print("  IMAGE %r size=%dx%d packed=%s filepath=%r" % (im.name, im.size[0], im.size[1], bool(im.packed_file), im.filepath))
print("--- actions ---")
for a in bpy.data.actions:
    print("  ACTION %r" % a.name)
print("--- shapekey errors / drivers note ---")
print("  (any Blender load errors appear on stderr above; file was NOT saved)")
