"""Physique Lab intake machine, step 1-3 in code.
Usage: python3 intake_check.py <file.glb|file.blend-exported.glb>
Checks: GLB magic/version, JSON chunk parses, mesh/primitive counts,
accessor counts, embedded image count, node/armature (skin) count.
Output: JSON report. Does NOT claim bare base, rig quality, licence,
or a moving test — those are later checklist steps, marked in the report.
Phone budget check: total triangles estimated from accessor counts is
NOT reliable from JSON alone, so tri count is reported only when the
Blender inspect.json (with real tri counts) is supplied via --blender.
"""
import sys, json, struct, argparse
p=argparse.ArgumentParser(); p.add_argument('glb'); p.add_argument('--blender', default=None); p.add_argument('--source', default='')
a=p.parse_args()
import os
data=open(a.glb,'rb').read()
magic, ver, length = struct.unpack('<III', data[:12])
assert magic==0x46546C67, 'not a GLB file'
off=12; chunks={}
while off < len(data):
    clen, ctype = struct.unpack('<II', data[off:off+8]); off+=8
    chunks[ctype]=data[off:off+clen]; off+=clen
j=json.loads(chunks[0x4E4F534A])
meshes=j.get('meshes',[]); prims=sum(len(m.get('primitives',[])) for m in meshes)
report={"source":a.source or a.glb,"glb_bytes":len(data),"version":ver,
 "meshes":len(meshes),"primitives":prims,"nodes":len(j.get('nodes',[])),
 "skins":len(j.get('skins',[])),"animations":len(j.get('animations',[])),
 "images_embedded_or_uri":len(j.get('images',[])),
 "phone_budget_tris":50000,"checks":{"glb_valid":True,"has_skin":len(j.get('skins',[]))>0,
 "has_animation":len(j.get('animations',[]))>0},
 "NOT_CHECKED_YET":["bare base form (needs human review of the mesh)","rig quality / weight paint","licence","moving scene test","user preview confirmation"]}
if a.blender:
    b=json.load(open(a.blender)); report["blender_inspect"]=b
    report["checks"]["phone_tris_over_budget"]=b.get("total_mesh_tris",0)>50000
print(json.dumps(report,indent=2))
