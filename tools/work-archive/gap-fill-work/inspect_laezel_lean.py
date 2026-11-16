# LEAN inspect: objects + actions ONLY. No material node traversal, no image
# size queries — the full inspect was OOM-killed (exit 137) after load, while
# iterating materials/images. Object names are all the keep-set decision needs.
import bpy, json
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/gap-fill-work/work/laezel/Lae'zel.blend")
objs = [{"name": o.name, "type": o.type, "parent": o.parent.name if o.parent else None}
        for o in bpy.data.objects]
acts = [a.name for a in bpy.data.actions]
print("LAEZEL_LEAN_JSON " + json.dumps({"objects": objs, "actions": acts}))
with open("/home/hatch/workspace/gap-fill-work/work/laezel_lean.json", "w") as f:
    json.dump({"objects": objs, "actions": acts}, f, indent=1)
print("LEAN_DONE", flush=True)
