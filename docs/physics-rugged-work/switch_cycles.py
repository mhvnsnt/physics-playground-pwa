import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/physics-rugged-work/kiriko_analhook_test.blend")
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=16
sc.cycles.use_denoising=True
# bright, plain background per dark-lighting rule (2026-11-03)
w=bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
sc.world=w
w.use_nodes=True
bg=w.node_tree.nodes.get("Background")
if bg: bg.inputs[0].default_value=(0.85,0.85,0.87,1.0); bg.inputs[1].default_value=1.0
bpy.ops.wm.save_mainfile()
print("cycles 16, bright world set")
