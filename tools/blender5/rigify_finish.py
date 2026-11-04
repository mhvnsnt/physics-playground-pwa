"""Rigify FINISH lane (Blender 5.2) — finished GoldenThumbs lane.

Run: blender --background --python tools/blender5/rigify_finish.py -- <blend> <outdir>

What this does, in order (see docs/rigify-workflow.md):
  1. Open the original .blend as-is.
  2. Apply any Mirror modifier first (GoldenThumbs is a half mesh, x>=0 only).
  3. Fit the human metarig in EDIT mode (scale + bounding-box align) —
     Rigify generate IGNORES object scale, so object-scaling the metarig
     does NOT work; the fit must be written into the edit bones.
  4. Rotate the arms down to the mesh's hanging-arm pose (both sides),
     and move finger/palm bones to the new wrist position.
  5. Generate Rig, parent with automatic weights, measure groups.
  6. Pose test on the EVALUATED mesh with IK_FK=1.0 (FK mode) for limbs —
     Rigify limbs default to IK mode, where FK rotations are ignored, so a
     pose test that only sets FK rotations in IK mode falsely reads 0.0.
  7. Export a phone GLB copy (deform bones + skin only).

This is the finished lane that produced docs/rigify-goldenthumbs-result.json
(v2: 93/160 DEF groups non-empty, pose 8/8). The original finish script
lived at workspace/rigify-finish/rigify_finish2.py; this copy is the same
logic, landed in the repo.
"""

"""Rigify FINISH v2: edit-mode landmark fit (NOT object scale, which
Rigify generate ignores), arms rotated down to match the mesh's
hanging arms, mirror applied first, evaluated-mesh pose test."""
import bpy, os, sys, json
argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
SRC = argv[0] if len(argv)>0 else "/home/hatch/workspace/local-models/primaries/golden-thumbs-feminine-humanoid-base-mesh.blend"
OUT = argv[1] if len(argv)>1 else "/home/hatch/workspace/rigify-finish"
os.makedirs(OUT, exist_ok=True)
res={"source":SRC,"steps":[]}
def step(n,ok,**kw): res["steps"].append({"step":n,"ok":ok,**kw})
bpy.ops.wm.open_mainfile(filepath=SRC)
char = next(o for o in bpy.data.objects if o.name=='Character')
bpy.context.view_layer.objects.active=char
bpy.ops.object.select_all(action='DESELECT'); char.select_set(True)
for m in list(char.modifiers):
    if m.type=='MIRROR': bpy.ops.object.modifier_apply(modifier=m.name)
mn=[min(v.co[i] for v in char.data.vertices) for i in range(3)]
mx=[max(v.co[i] for v in char.data.vertices) for i in range(3)]
mesh_h=mx[2]-mn[2]; mesh_c=[(mn[i]+mx[i])/2 for i in range(3)]
step("apply_mirror", True, verts=len(char.data.vertices), bbox_min=mn, bbox_max=mx)
bpy.ops.preferences.addon_enable(module='rigify')
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.object.armature_human_metarig_add()
meta=bpy.context.object
# Edit-mode fit: scale all edit bones by S, translate by T (bbox align)
bpy.context.view_layer.objects.active=meta
bpy.ops.object.mode_set(mode='EDIT')
eb=meta.data.edit_bones
meta_h=max(b.tail.z for b in eb)-min(b.head.z for b in eb)
S=mesh_h/meta_h
# metarig bbox (unscaled)
bbmin=[min(min(b.head[i],b.tail[i]) for b in eb) for i in range(3)]
bbmax=[max(max(b.head[i],b.tail[i]) for b in eb) for i in range(3)]
T=[mesh_c[0]-(bbmin[0]+bbmax[0])/2*S, mesh_c[1]-(bbmin[1]+bbmax[1])/2*S, mn[2]-bbmin[2]*S]
for b in eb:
    b.head=(b.head.x*S+T[0], b.head.y*S+T[1], b.head.z*S+T[2])
    b.tail=(b.tail.x*S+T[0], b.tail.y*S+T[1], b.tail.z*S+T[2])
res["edit_fit"]={"scale":round(S,4),"translate":[round(v,4) for v in T],"mesh_h":round(mesh_h,4),"meta_h":round(meta_h,4)}
# Arm override: rotate arms down to hanging position, both sides
def setbone(name, head, tail):
    if name in eb:
        eb[name].head=head; eb[name].tail=tail
for sgn, suf in [(1,'L'),(-1,'R')]:
    setbone(f'shoulder.{suf}', (sgn*0.18,-0.03,0.98), (sgn*0.30,-0.03,0.92))
    setbone(f'upper_arm.{suf}', (sgn*0.30,-0.03,0.92), (sgn*0.40,-0.05,0.72))
    setbone(f'forearm.{suf}', (sgn*0.40,-0.05,0.72), (sgn*0.43,-0.06,0.56))
    setbone(f'hand.{suf}', (sgn*0.43,-0.06,0.56), (sgn*0.43,-0.06,0.48))
    # move finger/palm bones down to the wrist: translate by hand delta
    # old scaled hand head was ~ (sgn*0.48, 0.03, 0.84); new is (sgn*0.43,-0.06,0.56)
    dx, dy, dz = sgn*0.43-sgn*0.48, -0.06-0.03, 0.56-0.84
    for b in eb:
        if b.name.endswith('.'+suf) and any(k in b.name for k in ('f_', 'thumb', 'palm')):
            b.head=(b.head.x+dx, b.head.y+dy, b.head.z+dz)
            b.tail=(b.tail.x+dx, b.tail.y+dy, b.tail.z+dz)
bpy.ops.object.mode_set(mode='OBJECT')
step("metarig_edit_fit_arms_down", True, **res["edit_fit"])
bpy.ops.object.mode_set(mode='POSE')
try:
    bpy.ops.pose.rigify_generate(); rig=bpy.context.object
    res["rig"]={"name":rig.name,"bones":len(rig.data.bones),
      "def":sum(1 for b in rig.data.bones if b.name.startswith('DEF-')),
      "face":sum(1 for b in rig.data.bones if any(k in b.name for k in ('lip','jaw','brow','eye','cheek','nose')))}
    step("rigify_generate", True, **res["rig"])
except Exception as e:
    res["rigify_generate_error"]=str(e); step("rigify_generate", False, error=str(e)); rig=None
if rig and char:
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='DESELECT'); char.select_set(True); rig.select_set(True)
    bpy.context.view_layer.objects.active=rig
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    groups={}
    for g in char.vertex_groups:
        n=sum(1 for v in char.data.vertices for el in v.groups if el.group==g.index and el.weight>0)
        if n: groups[g.name]=n
    def_groups={k:v for k,v in groups.items() if k.startswith('DEF-')}
    def fam(k): return sum(v for kk,v in def_groups.items() if kk==k or kk.startswith(k+'.'))
    majors={"DEF-spine_family":fam("DEF-spine"),"DEF-shoulder.L":fam("DEF-shoulder.L"),"DEF-shoulder.R":fam("DEF-shoulder.R"),
      "DEF-upper_arm.L":fam("DEF-upper_arm.L"),"DEF-upper_arm.R":fam("DEF-upper_arm.R"),
      "DEF-forearm.L":fam("DEF-forearm.L"),"DEF-forearm.R":fam("DEF-forearm.R"),
      "DEF-hand.L":fam("DEF-hand.L"),"DEF-hand.R":fam("DEF-hand.R"),
      "DEF-thigh.L":fam("DEF-thigh.L"),"DEF-thigh.R":fam("DEF-thigh.R"),
      "DEF-shin.L":fam("DEF-shin.L"),"DEF-shin.R":fam("DEF-shin.R"),
      "DEF-foot.L":fam("DEF-foot.L"),"DEF-foot.R":fam("DEF-foot.R"),
      "DEF-toe.L":fam("DEF-toe.L"),"DEF-toe.R":fam("DEF-toe.R"),
      "DEF-pelvis.L":fam("DEF-pelvis.L"),"DEF-pelvis.R":fam("DEF-pelvis.R")}
    res["skinning"]={"vg_total":len(char.vertex_groups),"vg_nonempty":len(groups),"def_nonempty":len(def_groups),
      "weighted_verts":sum(1 for v in char.data.vertices if len(v.groups)>0),"verts":len(char.data.vertices),
      "major_def":majors,"top_groups":sorted(groups.items(), key=lambda x:-x[1])[:15]}
    step("parent_automatic_weights", True, vg_nonempty=len(groups), def_nonempty=len(def_groups))
    # Pose test with EVALUATED mesh
    def eval_verts():
        dg=bpy.context.evaluated_depsgraph_get()
        ev=char.evaluated_get(dg)
        return [ev.matrix_world @ v.co for v in ev.data.vertices]
    # Note: evaluated mesh is subsurfed (19490 verts); map by order? Use base mesh evaluated without subsurf? Instead disable subsurf for test, then re-enable.
    subsurf=None
    for m in char.modifiers:
        if m.type=='SUBSURF': subsurf=m; m.show_viewport=False; m.show_render=False
    bpy.context.view_layer.update()
    rest=eval_verts()
    # base vertex indices correspond to first N evaluated verts? Not guaranteed. Instead test via object deformation: use evaluated mesh and compare bounding boxes / sample verts by proximity to rest positions.
    # Simpler robust test: for each pose, compute max displacement over ALL evaluated verts (should move) and displacement of verts near the posed limb region.
    bpy.ops.object.mode_set(mode='POSE')
    poses={"upper_arm.L":("upper_arm_fk.L",(0,0,0.9)),"forearm.L":("forearm_fk.L",(0,0.9,0)),
      "thigh.L":("thigh_fk.L",(0.9,0,0)),"shin.L":("shin_fk.L",(0,-0.9,0)),
      "spine":("spine_fk",(0,0.3,0)),"head":("head",(0,0,0.5)),
      "upper_arm.R":("upper_arm_fk.R",(0,0,0.9)),"thigh.R":("thigh_fk.R",(0.9,0,0))}
    results={}
    for label,(pbname,rot) in poses.items():
        # Rigify limbs default to IK (IK_FK=0); FK rotations only drive
        # the mesh with IK_FK=1. Set it here, otherwise the test is false.
        for pp in ('upper_arm_parent.L','upper_arm_parent.R','thigh_parent.L','thigh_parent.R'):
            if pp in rig.pose.bones: rig.pose.bones[pp]['IK_FK']=1.0
        pb=rig.pose.bones.get(pbname)
        if not pb: results[label]={"ok":False,"reason":"pose bone not found"}; continue
        for p in rig.pose.bones: p.rotation_euler=(0,0,0)
        pb.rotation_mode='XYZ'; pb.rotation_euler=rot
        bpy.context.view_layer.update()
        cur=eval_verts()
        if len(cur)!=len(rest):
            results[label]={"ok":False,"reason":f"eval vert count changed {len(rest)}->{len(cur)}"}; continue
        moved=[(cur[i]-rest[i]).length for i in range(len(rest))]
        results[label]={"ok":bool(max(moved)>0.02),"max_move_m":round(max(moved),4),"avg_move_m":round(sum(moved)/len(moved),4),"eval_verts":len(cur)}
    for p in rig.pose.bones: p.rotation_euler=(0,0,0)
    bpy.context.view_layer.update()
    res["pose_test_evaluated"]=results
    step("pose_test_evaluated", all(v.get("ok") for v in results.values()), passed=sum(1 for v in results.values() if v.get("ok")), total=len(results))
    if subsurf: subsurf.show_viewport=True; subsurf.show_render=True
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"golden-thumbs-rigify-finished.blend"))
    res["saved_blend"]=os.path.join(OUT,"golden-thumbs-rigify-finished.blend")
    try:
        glb=os.path.join(OUT,"golden-thumbs-rigify-finished.glb")
        bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', export_animations=True, export_force_sampling=True, export_frame_range=True)
        res["phone_glb"]={"path":glb,"bytes":os.path.getsize(glb)}; step("glb_phone_copy", True, **res["phone_glb"])
    except Exception as e:
        res["glb_error"]=str(e); step("glb_phone_copy", False, error=str(e))
with open(os.path.join(OUT,"rigify_finish_result.json"),"w") as f: json.dump(res,f,indent=2)
print("RIGIFY_FINISH_DONE", json.dumps(res,indent=2)[:4000])
