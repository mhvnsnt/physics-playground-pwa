"""Inspect a .blend: objects, meshes+shapekeys, materials+images, actions, armatures. Usage: blender -b --python inspect.py -- <blend>"""
import bpy, sys
src = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=src)
print("=== OBJECTS ===")
for o in bpy.data.objects:
    extra = ""
    if o.type == 'MESH':
        sk = o.data.shape_keys.key_blocks if o.data.shape_keys else []
        extra = f"data={o.data.name} verts={len(o.data.vertices)} shapekeys={len(sk)} {[k.name for k in sk][:8]} mods={[(m.type,m.name,m.show_render) for m in o.modifiers]}"
    if o.type == 'ARMATURE':
        extra = f"bones={len(o.data.bones)}"
    print(f"OBJ {o.type} {o.name} hide={o.hide_render} {extra}")
print("=== MATERIALS ===")
for m in bpy.data.materials:
    imgs = []
    if m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE' and n.image:
                links = [f"{l.from_node.name}->{l.to_node.name}.{l.to_socket.name}" for l in n.outputs[0].links] if n.outputs else []
                imgs.append(f"{n.name}={n.image.name} links={links}")
    print(f"MAT {m.name} {imgs}")
print("=== IMAGES ===")
for img in bpy.data.images:
    print(f"IMG {img.name} size={img.size[:]} packed={bool(img.packed_file)} path={img.filepath}")
print("=== ACTIONS ===")
for a in bpy.data.actions:
    print(f"ACTION {a.name} range={a.frame_range[:]}")
print("=== WORLDS/SCENES ===")
for s in bpy.context.scene.name, bpy.data.scenes:
    pass
print("SCENE", bpy.context.scene.name, "camera", bpy.context.scene.camera.name if bpy.context.scene.camera else None)
