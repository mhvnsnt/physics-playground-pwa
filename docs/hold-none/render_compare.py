import bpy, os, mathutils

def clear():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for coll in (bpy.data.meshes, bpy.data.armatures, bpy.data.actions,
                 bpy.data.images, bpy.data.materials):
        for x in list(coll):
            try:
                coll.remove(x)
            except Exception:
                pass

RENDER = "/home/hatch/workspace/hold-none-work/renders2"
os.makedirs(RENDER, exist_ok=True)

def fit_camera(scene, meshes):
    # world bbox across meshes
    mins = [1e9, 1e9, 1e9]; maxs = [-1e9, -1e9, -1e9]
    for o in meshes:
        mw = o.matrix_world
        for c in o.bound_box:
            w = mw @ mathutils.Vector(c)
            for i in range(3):
                mins[i] = min(mins[i], w[i]); maxs[i] = max(maxs[i], w[i])
    center = [(mins[i] + maxs[i]) / 2 for i in range(3)]
    size = max(maxs[i] - mins[i] for i in range(3))
    print("BBOX center", [round(c, 3) for c in center], "size", round(size, 3))
    cam_data = bpy.data.cameras.new("fit_cam")
    cam = bpy.data.objects.new("fit_cam", cam_data)
    bpy.context.collection.objects.link(cam)
    dist = size * 1.6 + 0.1
    cam.location = (center[0], center[1] - dist, center[2] + size * 0.25)
    empty = bpy.data.objects.new("fit_target", None)
    bpy.context.collection.objects.link(empty)
    empty.location = center
    track = cam.constraints.new('TRACK_TO')
    track.target = empty
    track.track_axis = 'TRACK_NEGATIVE_Z'
    track.up_axis = 'UP_Y'
    scene.camera = cam
    light_data = bpy.data.lights.new("fit_light", 'SUN')
    light = bpy.data.objects.new("fit_light", light_data)
    bpy.context.collection.objects.link(light)
    light.location = (center[0] + size, center[1] - size, center[2] + size * 2)
    return center, size

def render_set(label, path, action_name, frames):
    clear()
    bpy.ops.import_scene.gltf(filepath=path)
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.render.resolution_x = 320
    scene.render.resolution_y = 320
    scene.render.film_transparent = False
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
    print(label, "meshes", [(o.name, len(o.data.vertices)) for o in meshes],
          "arm_obj_loc", [tuple(round(v, 3) for v in o.location) for o in arms])
    if action_name and arms:
        ad = arms[0].animation_data
        act = bpy.data.actions.get(action_name)
        if ad and act:
            ad.action = act
    scene.frame_set(1)
    bpy.context.view_layer.update()
    fit_camera(scene, meshes)
    for fr in frames:
        scene.frame_set(fr)
        bpy.context.view_layer.update()
        scene.render.filepath = os.path.join(RENDER, f"{label}_f{fr}.png")
        bpy.ops.render.render(write_still=True)
        print("RENDERED", label, fr)

render_set("tobi", "/home/hatch/workspace/hold-none-work/src/Tobi_plain.glb", "CMU135_04_boxing", (1, 36, 72))
render_set("scarlett2", "/home/hatch/workspace/hold-none-work/phone-glbs-raw/scarlett_phone_decoded.glb", "Action.001", (1, 36, 72))
render_set("madelyn2", "/home/hatch/workspace/hold-none-work/phone-glbs-raw/madelyn_phone_decoded.glb", "Action.001", (1, 36, 72))
print("RENDER2_DONE")
