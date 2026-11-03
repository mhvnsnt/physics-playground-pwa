# blender_make_starter_props.py
# STATUS: NOT YET RUN. NOT TESTED. DO NOT PRESENT AS DONE.
# Blender is NOT installed on the VM this was written on (checked 2026-11-02),
# so this script has never been executed. Run it inside Blender
# (Scripting workspace -> Open -> Run Script) and check the result in the
# viewport before calling any shape a finished prop.
#
# What it is meant to do, in plain words:
# - Clear the scene, then build three simple practice shapes from basic
#   Blender shapes: a rounded hand-held shape, a bat shape, and a wand shape.
# - Round the edges with a bevel, smooth the shading, and name each object.
# - It does NOT add a rig, does NOT add physics, and does NOT export anything.
#   Those are separate steps in MAKE-OWN-GUIDE.md, to be done and tested
#   by hand after the shapes look right.
import bpy

def clear():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()

def finish(obj, name):
    obj.name = name
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    # Bevel + smooth shading, small values so the shape stays simple.
    bpy.ops.object.modifier_add(type='BEVEL')
    obj.modifiers["Bevel"].width = 0.05
    bpy.ops.object.shade_smooth()

def rounded_handle():
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.35, location=(0, 0, 0))
    obj = bpy.context.active_object
    obj.scale = (1.0, 1.0, 2.8)
    bpy.ops.object.transform_apply(scale=True)
    finish(obj, "Starter_RoundedHandle")

def bat_shape():
    bpy.ops.mesh.primitive_cylinder_add(radius=0.30, depth=2.0, location=(0, 0, 0.3))
    obj = bpy.context.active_object
    obj.scale = (1.0, 1.0, 1.0)
    finish(obj, "Starter_BatShape")

def wand_shape():
    bpy.ops.mesh.primitive_cylinder_add(radius=0.08, depth=1.6, location=(0, 0, -0.2))
    handle = bpy.context.active_object
    finish(handle, "Starter_WandHandle")
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.26, location=(0, 0, 0.75))
    head = bpy.context.active_object
    finish(head, "Starter_WandHead")

clear()
rounded_handle()
# NOTE: the three shapes are built in separate runs in practice —
# delete or hide the first shape before building the next, or move each
# to its own collection, so they do not overlap in one scene.
print("Blender starter script finished (shapes only, no rig, no physics, no export).")
