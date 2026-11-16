import bpy, json, os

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

PHONE = "/home/hatch/workspace/hold-none-work/phone-glbs"
RENDER = "/home/hatch/workspace/hold-none-work/renders"
os.makedirs(RENDER, exist_ok=True)
results = {}
for label, path in (("scarlett", os.path.join(PHONE, "..", "phone-glbs-raw", "scarlett_phone_decoded.glb")),
                    ("madelyn", os.path.join(PHONE, "..", "phone-glbs-raw", "madelyn_phone_decoded.glb"))):
    clear()
    bpy.ops.import_scene.gltf(filepath=path)
    meshes, arms = [], []
    tv = tt = 0
    for o in bpy.data.objects:
        if o.type == 'MESH':
            me = o.data
            tris = sum(len(p.vertices) - 2 for p in me.polygons)
            tv += len(me.vertices); tt += tris
            meshes.append({"name": o.name, "verts": len(me.vertices), "tris": tris,
                           "materials": [m.name if m else None for m in me.materials]})
        elif o.type == 'ARMATURE':
            arms.append({"name": o.name, "bones": len(o.data.bones)})
    acts = []
    for a in bpy.data.actions:
        fr = a.frame_range
        acts.append({"name": a.name, "start": fr[0], "end": fr[1], "frames": fr[1] - fr[0]})
    imgs = [{"name": im.name, "size": [im.size[0], im.size[1]], "packed": im.packed_file is not None}
            for im in bpy.data.images]
    results[label] = {"bytes": os.path.getsize(path), "phone_bytes": os.path.getsize(os.path.join(PHONE, label + "_phone.glb")),
                      "meshes": meshes, "total_verts": tv,
                      "total_tris": tt, "armatures": arms,
                      "total_bones": sum(a["bones"] for a in arms),
                      "actions": acts, "images": imgs}
    print("PHONE_MEASURE", label, "bytes", os.path.getsize(path), "tris", tt,
          "bones", results[label]["total_bones"], "actions", acts, "images", len(imgs))
    # render check: workbench, 3 frames
    arm = None
    for o in bpy.data.objects:
        if o.type == 'ARMATURE':
            arm = o
            break
    if arm is not None and acts:
        ad = arm.animation_data
        # find the baked action (longest range)
        best = max(bpy.data.actions, key=lambda a: a.frame_range[1] - a.frame_range[0])
        if ad:
            ad.action = best
        scene = bpy.context.scene
        scene.render.engine = 'BLENDER_WORKBENCH'
        scene.render.resolution_x = 256
        scene.render.resolution_y = 256
        scene.render.film_transparent = False
        # camera: fit by character scale (scarlett ~meters, madelyn ~cm)
        import mathutils
        scale = 1.0 if label == "scarlett" else 100.0
        cam_data = bpy.data.cameras.new("check_cam")
        cam = bpy.data.objects.new("check_cam", cam_data)
        bpy.context.collection.objects.link(cam)
        cam.location = (0, -3.2 * scale, 1.3 * scale)
        track = cam.constraints.new('TRACK_TO')
        empty = bpy.data.objects.new("check_target", None)
        bpy.context.collection.objects.link(empty)
        empty.location = (0, 0, 0.95 * scale)
        track.target = empty
        track.track_axis = 'TRACK_NEGATIVE_Z'
        track.up_axis = 'UP_Y'
        scene.camera = cam
        # light
        light_data = bpy.data.lights.new("check_light", 'SUN')
        light = bpy.data.objects.new("check_light", light_data)
        bpy.context.collection.objects.link(light)
        light.location = (2 * scale, -2 * scale, 3 * scale)
        for fr in (1, 36, 72):
            scene.frame_set(fr)
            scene.render.filepath = os.path.join(RENDER, f"{label}_f{fr}.png")
            bpy.ops.render.render(write_still=True)
            print("RENDERED", label, fr, scene.render.filepath)
with open(os.path.join(PHONE, "verify.json"), "w") as f:
    json.dump(results, f, indent=2)
print("VERIFY_DONE")
