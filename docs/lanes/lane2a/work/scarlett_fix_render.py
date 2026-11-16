import bpy, json, math, os
OUT="/home/hatch/workspace/lane2a-work/work"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/home/hatch/workspace/hold-none-work/src/Scarlett.glb")
body=None
for o in bpy.data.objects:
    if o.type=='MESH' and o.name.strip()=='Scarlett': body=o
sk=body.data.shape_keys
# per-vertex thigh metric: track basis thigh verts
basis=sk.key_blocks[0]
thigh_idx=[i for i,v in enumerate(body.data.vertices) if 0.75<=basis.data[i].co.z<=0.90 and 0.08<=abs(basis.data[i].co.x)<=0.30]
print("THIGH_TRACK_VERTS", len(thigh_idx))
def mean_absx():
    dg=bpy.context.evaluated_depsgraph_get()
    eo=body.evaluated_get(dg)
    vals=[abs(eo.data.vertices[i].co.x) for i in thigh_idx]
    return sum(vals)/len(vals)
def setfix(jeans, flare):
    for kb in sk.key_blocks:
        if kb.name=='JeansFix': kb.value=jeans
        if kb.name=='FlarePantsFix': kb.value=flare
    bpy.context.view_layer.update()
# scene setup
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=32
scene.cycles.device='CPU'
scene.render.resolution_x=480; scene.render.resolution_y=640
scene.render.film_transparent=False
world=bpy.data.worlds.new("World"); bpy.context.scene.world=world; world.use_nodes=True
bg=world.node_tree.nodes['Background']; bg.inputs[0].default_value=(0.9,0.9,0.92,1); bg.inputs[1].default_value=1.0
sun=bpy.data.lights.new("Sun","SUN"); sun.energy=3.0
so=bpy.data.objects.new("Sun",sun); bpy.context.collection.objects.link(so); so.rotation_euler=(0.6,0.1,0.3)
area=bpy.data.lights.new("Fill","AREA"); area.energy=800; area.size=3.0
ao=bpy.data.objects.new("Fill",area); bpy.context.collection.objects.link(ao); ao.location=(-2.0,-3.0,1.5); ao.rotation_euler=(math.radians(90),0,math.radians(-35))
camdata=bpy.data.cameras.new("Cam"); camdata.lens=50
cam=bpy.data.objects.new("Cam",camdata); bpy.context.collection.objects.link(cam)
cam.location=(0.0,-3.6,0.92); cam.rotation_euler=(math.pi/2,0,0)
scene.camera=cam
# frame: body bbox z -0.06..1.81, centre ~0.88; camera target z 0.92 fine
def render(tag):
    scene.render.filepath=os.path.join(OUT,tag)
    bpy.ops.render.render(write_still=True)
    print("RENDERED",tag, os.path.getsize(os.path.join(OUT,tag)))
setfix(1.0,1.0); print("MEAN_ABSX import_default", round(mean_absx(),4)); render("scarlett_default.png")
setfix(0.0,0.0); print("MEAN_ABSX fixes_off", round(mean_absx(),4)); render("scarlett_fixed.png")
# save working copy with fixes off, others as imported
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"scarlett_fixed.blend"))
print("SAVED scarlett_fixed.blend", os.path.getsize(os.path.join(OUT,"scarlett_fixed.blend")))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,"scarlett_fixed.glb"), export_format='GLB')
print("EXPORTED scarlett_fixed.glb", os.path.getsize(os.path.join(OUT,"scarlett_fixed.glb")))
