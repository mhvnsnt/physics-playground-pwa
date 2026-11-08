import bpy, os
exec(open("/home/hatch/workspace/real-model-demo-v2/render_laezel.py").read().split("bpy.ops.render.render")[0])
bpy.context.scene.frame_set(30)
bpy.context.scene.render.filepath = "/home/hatch/workspace/real-model-demo-v2/test_frame.png"
bpy.ops.render.render(write_still=True)
print("ONE_DONE", os.path.exists("/home/hatch/workspace/real-model-demo-v2/test_frame.png"))
