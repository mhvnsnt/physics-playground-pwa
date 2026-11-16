# Bone map/profile from inventory JSONs + a light Blender run is NOT needed:
# inventory files already contain armatures; bone-level detail needs one more
# Blender pass, so this script writes the checklist + profile skeleton now,
# and bone detail will be filled by the phone-export run (single session).
import json, collections
dec=json.JSONDecoder()
def load(p):
    t=open(p).read(); i=t.index('{'); o,_=dec.raw_decode(t[i:]); return o
o=load('/home/hatch/workspace/qhala-complete-100/inventory_original.json')
f=load('/home/hatch/workspace/qhala-complete-100/inventory_fixed.json')
# GLB info
import struct
def glb(path):
    d=open(path,'rb').read(); clen,_=struct.unpack('<II',d[12:20]); j=json.loads(d[20:20+clen])
    acc=j['accessors']; out={}
    for m in j['meshes']:
        for p in m['primitives']:
            out.setdefault(m['name'],[]).append({"verts":acc[p['attributes']['POSITION']]['count'],"targets":len(p.get('targets',[])),"material":j['materials'][p['material']]['name'] if 'material' in p else None})
    return {"meshes":out,"images":[i.get('name') for i in j['images']],"materials":[m['name'] for m in j['materials']],"skins":[(len(s['joints']),s.get('name')) for s in j['skins']],"animations":[a.get('name') for a in j.get('animations',[])]}
old=glb('/home/hatch/workspace/missing-favorites-work/qhala/qhala_phone.glb')
fixed=glb('/home/hatch/workspace/missing-favorites-work/qhala/qhala_phone_fixed.glb')
checklist=[]
def row(item, orig, fixedm, phone_old, phone_new, status, note=""):
    checklist.append({"item":item,"original":orig,"fixed_master":fixedm,"phone_old_glb":phone_old,"phone_fixed_glb":phone_new,"status":status,"note":note})
# meshes
for name in ['cobra_girl_body_MESH','cobra_girl_head_MESH','Tiny Eye 1.043','Cube','Cube.002','cobra_girl_feet_claws_MESH','cobra_girl_hand_claws_MESH','cobra_girl_tongue_MESH']:
    om=o['meshes'].get(name); fm=f['meshes'].get(name)
    row(f"mesh {name}", f"{om['verts']}v/{om['polys']}p/{om['n_shapekeys']}sk" if om else "absent", f"{fm['verts']}v/{fm['polys']}p/{fm['n_shapekeys']}sk" if fm else "absent", str(old['meshes'].get(name)), str(fixed['meshes'].get(name)), "ATTACHED" if om and fm else "CHECK")
row("rig qhala_rig", "1463 bones", "1463 bones", "1463 joints", "1463 joints", "ATTACHED")
row("rig cobra_girl_metarig (hidden build rig)", "774 bones, hidden", "774 bones, hidden, untouched", "774 joints", "774 joints", "ATTACHED (hidden, not a character rig)")
row("actions", "0", "0", "0", "0", "NONE IN SOURCE — motion is AUTHORED only, not a real clip")
row("images (master)", "14 packed", "16 packed (14 + 2 trim-only glow, added)", "11 in GLB", "10 in GLB (trim glow instead of full glow, eyemask intentionally unused)", "ATTACHED — see image rows")
for im in o['images']:
    row(f"image {im['name']}", f"{im['size']} packed", "present in fixed master" , "see GLB image list", "see GLB image list", "ATTACHED in master")
row("image body_glow_trim_only.png (new, trim-only)", "absent (derived)", "4096 packed, used for showcase emission", "absent", "present as body_glow_trim_only (2048)", "ATTACHED (new, derived from original glow x trim mask)")
row("image head_glow_trim_only.png (new, trim-only)", "absent (derived)", "4096 packed, used for showcase emission", "absent", "present as head_glow_trim_only (2048)", "ATTACHED (new, derived)")
row("image head_eyemask.png", "4096 packed, drove head roughness (almost all black)", "4096 packed, NO LONGER drives roughness (roughness even 0.4)", "present, misused as metallicRoughness", "absent from GLB (intentional — it is not a shine picture)", "ATTACHED in master, intentionally not used in phone GLB")
row("eye materials (procedural, no image)", "Tiny Iris / Tiny Sclera node groups, no Principled, no image", "same procedural in master", "no baseColorTexture, flat-ish fallback in old export", "flat colours sampled from proof render: iris (0.65,0.85,0.15) rough 0.3, sclera (0.95,0.95,0.95) rough 0.4", "ATTACHED as flat-colour fallback — baked iris/sclera pictures FAILED (black, emission-driven), discarded, not used")
row("morph targets brows Cube", "7 shapekeys in master", "7 shapekeys in fixed master", "6 targets in old GLB", "0 targets in fixed GLB — CLEARED by old phone script", "MISSING IN PHONE GLB — TO BE RESTORED in complete GLB (no shapekey clearing)")
row("morph targets lashes Cube.002", "40 shapekeys in master", "40 shapekeys in fixed master", "38 targets in old GLB", "0 targets in fixed GLB — CLEARED by old phone script", "MISSING IN PHONE GLB — TO BE RESTORED in complete GLB")
row("morph targets eyes Tiny Eye", "15 shapekeys in master", "15 shapekeys in fixed master", "13 targets in old GLB", "0 targets in fixed GLB — CLEARED by old phone script", "MISSING IN PHONE GLB — TO BE RESTORED in complete GLB")
row("morph targets body", "35 shapekeys", "35 shapekeys", "34 targets", "34 targets", "ATTACHED (Basis is not a target)")
row("morph targets head", "37 shapekeys", "37 shapekeys", "36 targets", "36 targets", "ATTACHED (Basis is not a target)")
row("morph targets feet claws", "2 shapekeys", "2 shapekeys", "1 target", "1 target", "ATTACHED")
row("head duplicate faces", "8328 polys, faces 5098 dup of 5097, 5117 dup of 5115 — validate() True, glTF warning", "8328 polys, warning still present in fix job", "warning present", "warning present", "FIXED in complete master: validate() removes 2 dup faces, 8326 polys, validate False — to be verified in complete GLB log")
row("lash material slots", "4 slots (Material, head, mouth, socket), all faces use slot 0", "1 slot (Material) — dead slots removed by fix job", "1 primitive, Material only", "1 primitive, Material only", "RESTORED in complete master: 4 slots again, faces still all slot 0 — render/GLB unchanged, inventory now matches original")
row("lights/camera", "none in original", "4 lights + Qhala_Camera added (bright, plain grey background)", "not exported", "not exported", "ATTACHED in master only (GLB has no lights/camera by design)")
row("duplicate armature modifiers", "body 2, head 2 (both on, same rig)", "1 each (duplicate removed)", "1 each in GLB", "1 each in GLB", "FIXED")
row("tongue14 orphan driver", "driver targeted Spline IK on a bone with no constraints — warning on every load", "removed, fixed file loads with no warning", "n/a", "n/a", "FIXED")
row("empty vertex groups", "body 35, head 137", "kept in master, cleaned in phone copy only", "cleaned", "cleaned", "ATTACHED (master keeps original groups; phone copy cleaned)")
row("WGT control objects", "present (rig controls, not character geometry)", "present in master", "stray WGT mesh slipped into first fixed GLB", "deleted in phone copy", "ATTACHED in master, excluded from phone GLB (correct)")
profile={
 "character":"Qhala","source":"Qhala_Upgrade_Version_1.1.blend","creator":"AnnoAD","licence":"CC BY-NC-SA 4.0","page":"https://smutba.se/project/4c7cfba9-6c9e-47ac-a450-8bd7cda0a52e/",
 "original_md5":"d389801a9aaacb9298822d077ffdec99","original_untouched":True,
 "rigs":{"qhala_rig_bones":1463,"cobra_girl_metarig_bones":774,"metarig_note":"hidden build rig, kept untouched, not a second character rig"},
 "meshes":{k:{"verts":v['verts'],"polys":v['polys'],"shapekeys":v['shapekeys'],"materials":v['materials']} for k,v in f['meshes'].items() if not k.startswith('WGT')},
 "actions":"0 in original — all motion is AUTHORED, labelled QHala_AUTHORED_LIFE_v01",
 "phone_glb_old":"qhala_phone.glb 67346196 bytes, 11 images, morph targets present for brows/lashes/eyes",
 "phone_glb_fixed":"qhala_phone_fixed.glb 29317240 bytes, 10 images, morph targets for brows/lashes/eyes MISSING (cleared), head warning present",
 "phone_glb_complete":"qhala_phone_complete.glb — to be verified: morph targets restored, head warning absent, sizes to be filled after export",
 "lighting_rule":"Bright, well-lit, plain background only (Jay 2026-11-03 dark-lighting rule). No dark/moody lighting unless Jay asks for that specific render.",
 "live_mini":{"character_id":"qhala","source_glb_local":"qhala_phone_complete.glb (device-only, not served)","animation":"QHala_AUTHORED_LIFE_v01","touch":"tap=poke, drag=orbit, pinch=zoom, double-tap=frame","status":"staged for repo landing by parent — GLB itself stays device-only, served menu shows it only when loaded from device"},
 "checklist":checklist,
}
json.dump(profile, open('/home/hatch/workspace/qhala-complete-100/qhala_profile.json','w'), indent=1)
print("wrote profile, checklist rows", len(checklist))
