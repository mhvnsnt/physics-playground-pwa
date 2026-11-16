import bpy, json, os
from mathutils import Vector
OUT = "/home/hatch/workspace/lane2a-work/work"
SRC = os.path.join(OUT, "wolf-womens", "source", "the_wolf__rig_blender_womens_version.glb")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module="rigify")
bpy.ops.import_scene.gltf(filepath=SRC)
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
print("IMPORTED", len(meshes), flush=True)
# apply transforms so all verts are in world space (meshes kept separate, NOT joined, NOT decimated)
for o in meshes:
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
body = None
for o in meshes:
    mats = [m.name if m else None for m in o.data.materials]
    if 'Wolf' in mats and len(o.data.vertices) > 10000:
        body = o
print("BODY_MESH", body.name if body else None, len(body.data.vertices) if body else 0, flush=True)
vs = [v.co for v in body.data.vertices]
xs = [v.x for v in vs]; ys = [v.y for v in vs]; zs = [v.z for v in vs]
print("BODY_BBOX x", round(min(xs), 3), round(max(xs), 3), "y", round(min(ys), 3), round(max(ys), 3), "z", round(min(zs), 3), round(max(zs), 3), flush=True)
allvs = []
for o in meshes:
    allvs += [v.co for v in o.data.vertices]
axs = [v.x for v in allvs]; ays = [v.y for v in allvs]; azs = [v.z for v in allvs]
print("ALL_BBOX x", round(min(axs), 3), round(max(axs), 3), "y", round(min(ays), 3), round(max(ays), 3), "z", round(min(azs), 3), round(max(azs), 3), flush=True)
torso = [v for v in vs if 1.0 < v.z < 1.45]
x_mid = sum(v.x for v in torso) / len(torso); y_mid = sum(v.y for v in torso) / len(torso)
print("TORSO_CENTRE", round(x_mid, 3), round(y_mid, 3), flush=True)
# fitted metarig (same measured heights as the prior werewolf fit: feet ~0, hips 0.96, head top ~1.88)
bpy.ops.object.armature_human_metarig_add()
meta = bpy.context.active_object
meta.location = (x_mid, y_mid, 0.0)
bpy.context.view_layer.objects.active = meta
bpy.ops.object.mode_set(mode='EDIT')
eb = meta.data.edit_bones
def setb(name, head, tail):
    if name in eb:
        eb[name].head = Vector(head); eb[name].tail = Vector(tail)
    else:
        print("NO_BONE", name, flush=True)
setb('spine', (0, 0, 0.96), (0, 0, 1.10))
setb('spine.001', (0, 0, 1.10), (0, 0, 1.24))
setb('spine.002', (0, 0, 1.24), (0, 0, 1.38))
setb('spine.003', (0, 0, 1.38), (0, 0, 1.50))
setb('spine.004', (0, 0, 1.50), (0, 0, 1.60))
setb('spine.005', (0, 0, 1.60), (0, 0, 1.70))
setb('spine.006', (0, 0, 1.70), (0, 0, 1.88))
for s, sgn in [('L', -1), ('R', 1)]:
    setb(f'shoulder.{s}', (sgn * 0.05, 0, 1.50), (sgn * 0.20, 0, 1.50))
    setb(f'upper_arm.{s}', (sgn * 0.20, 0, 1.50), (sgn * 0.50, 0, 1.48))
    setb(f'forearm.{s}', (sgn * 0.50, 0, 1.48), (sgn * 0.78, 0, 1.46))
    setb(f'hand.{s}', (sgn * 0.78, 0, 1.46), (sgn * 0.90, 0, 1.46))
    setb(f'thigh.{s}', (sgn * 0.11, 0, 0.94), (sgn * 0.13, 0, 0.50))
    setb(f'shin.{s}', (sgn * 0.13, 0, 0.50), (sgn * 0.13, 0, 0.10))
    setb(f'foot.{s}', (sgn * 0.13, 0, 0.10), (sgn * 0.13, 0.16, 0.06))
    setb(f'toe.{s}', (sgn * 0.13, 0.16, 0.06), (sgn * 0.13, 0.24, 0.06))
bpy.ops.object.mode_set(mode='OBJECT')
try:
    bpy.ops.pose.rigify_generate()
    rig = bpy.context.active_object
    print("RIG_GENERATED", rig.name if rig else None, len(rig.data.bones) if rig and rig.data else 0, flush=True)
    rig.location = meta.location
    print("RIG_MOVED_TO", tuple(round(v, 3) for v in rig.location), flush=True)
except Exception as e:
    print("RIGIFY_FAIL", type(e).__name__, e, flush=True); rig = None
def coverage():
    cov = {}
    for o in meshes:
        tot = len(o.data.vertices)
        used = set()
        covv = 0
        for v in o.data.vertices:
            if any(g.weight > 0 for g in v.groups):
                covv += 1
                for g in v.groups:
                    if g.weight > 0: used.add(g.group)
        cov[o.name] = {"verts": tot, "covered": covv, "pct": round(100.0 * covv / tot, 2) if tot else 0,
                       "groups_used": len(used),
                       "arm_mod": [md.object.name if getattr(md, 'object', None) else None for md in o.modifiers if md.type == 'ARMATURE']}
    return cov
if rig:
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes: o.select_set(True)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    print("PARENT_AUTO_START", flush=True)
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    print("PARENT_AUTO_DONE", flush=True)
    cov1 = coverage()
    print("COVERAGE_AUTO", json.dumps(cov1), flush=True)
    # weight cleanup: meshes still under 95% get weights transferred from the body mesh (nearest vertex, by group name)
    for o in meshes:
        if cov1[o.name]["pct"] >= 95.0: continue
        print("DATATRANSFER", o.name, "from", body.name, flush=True)
        bpy.ops.object.select_all(action='DESELECT')
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        for vg in body.vertex_groups:
            if vg.name not in o.vertex_groups:
                o.vertex_groups.new(name=vg.name)
        dt = o.modifiers.new(name="WT_FromBody", type='DATA_TRANSFER')
        dt.object = body
        dt.use_vert_data = True
        dt.layers_vgroup_select_src = 'ALL'
        dt.layers_vgroup_select_dst = 'NAME'
        dt.vert_mapping = 'NEAREST'
        dt.mix_mode = 'REPLACE'
        dt.mix_factor = 1.0
        try:
            bpy.ops.object.modifier_apply(modifier="WT_FromBody")
            print("DATATRANSFER_APPLIED", o.name, flush=True)
        except Exception as e:
            print("DATATRANSFER_FAIL", o.name, type(e).__name__, e, flush=True)
    cov2 = coverage()
    print("COVERAGE_FINAL", json.dumps(cov2), flush=True)
    tot_v = sum(c["verts"] for c in cov2.values()); tot_c = sum(c["covered"] for c in cov2.values())
    print("COVERAGE_OVERALL", tot_c, "/", tot_v, round(100.0 * tot_c / tot_v, 2), flush=True)
    with open(os.path.join(OUT, "wolf_womens_fit_coverage.json"), "w") as f:
        json.dump({"auto": cov1, "final": cov2, "overall_pct": round(100.0 * tot_c / tot_v, 2)}, f, indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "wolf_womens_fitted.blend"))
    print("SAVED wolf_womens_fitted.blend", os.path.getsize(os.path.join(OUT, "wolf_womens_fitted.blend")), flush=True)
    # bright rest-pose Pass 1 still (rig at bind pose; no pose applied)
    import math
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 32
    scene.cycles.device = 'CPU'
    scene.render.resolution_x = 480; scene.render.resolution_y = 640
    scene.render.film_transparent = False
    world = bpy.data.worlds.new("WorldBright"); scene.world = world; world.use_nodes = True
    bgw = world.node_tree.nodes['Background']; bgw.inputs[0].default_value = (0.96, 0.96, 0.97, 1); bgw.inputs[1].default_value = 1.0
    sun = bpy.data.lights.new("SunB", "SUN"); sun.energy = 4.0
    so = bpy.data.objects.new("SunB", sun); bpy.context.collection.objects.link(so); so.rotation_euler = (0.6, 0.1, 0.3)
    area = bpy.data.lights.new("FillB", "AREA"); area.energy = 1200; area.size = 3.0
    ao = bpy.data.objects.new("FillB", area); bpy.context.collection.objects.link(ao); ao.location = (-2.0, -3.0, 1.5); ao.rotation_euler = (math.radians(90), 0, math.radians(-35))
    area2 = bpy.data.lights.new("Fill2B", "AREA"); area2.energy = 800; area2.size = 3.0
    ao2 = bpy.data.objects.new("Fill2B", area2); bpy.context.collection.objects.link(ao2); ao2.location = (2.0, -3.0, 1.5); ao2.rotation_euler = (math.radians(90), 0, math.radians(35))
    camdata = bpy.data.cameras.new("CamW"); camdata.lens = 50
    cam = bpy.data.objects.new("CamW", camdata); bpy.context.collection.objects.link(cam)
    cz = (min(azs) + max(azs)) / 2.0
    cam.location = (0.0, -4.5, cz); cam.rotation_euler = (math.pi / 2, 0, 0)
    scene.camera = cam
    scene.render.filepath = os.path.join(OUT, "wolf_womens_pass1_bright.png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED wolf_womens_pass1_bright.png", os.path.getsize(scene.render.filepath), flush=True)
print("FIT_JOB_DONE", flush=True)
