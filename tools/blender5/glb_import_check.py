"""Import a GLB in official Blender 5.2 and report what Blender itself sees. Run:
    blender --background --factory-startup --python tools/blender5/glb_import_check.py -- <in.glb> <out.json>
Measures, it does not modify the file."""
import bpy, sys, json
a=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a[0])
arms=[o for o in bpy.data.objects if o.type=='ARMATURE']
r={'file':a[0],'blender':bpy.app.version_string,'armatures':[{'name':o.name,'bones':len(o.data.bones),'sample_bones':[b.name for b in o.data.bones][:40]} for o in arms],
 'meshes':sum(o.type=='MESH' for o in bpy.data.objects),'images':len(bpy.data.images),
 'actions':[{'name':x.name,'frame_range':list(x.frame_range)} for x in bpy.data.actions]}
json.dump(r,open(a[1],'w'),indent=1);print('GLB_CHECK',json.dumps({k:r[k] for k in('meshes','images')}),len(arms),[x['name'] for x in r['actions']])
