import bpy, json, os
CONF = {
    "jessy": {"blend": "/home/hatch/workspace/bare-base-work/jessy/jessy_bare.blend",
              "body": "Jessy.Body", "rig": "Rig.BloodySussy",
              "clothes": ["Jessy.shirt", "Jessy.Bra", "Jessy.Pants", "Jessy.Tennis"],
              "keep": ["Jeesy.Hair", "Jessy.Eye.L", "Jessy.Eye.R"]},
    "kiriko": {"blend": "/home/hatch/workspace/bare-base-work/kiriko/kiriko_bare.blend",
               "body": "Kiriko Mesh", "rig": "Kiriko_RIGIFY",
               "clothes": ["PS Panty Mesh", "Mask"],
               "keep": ["Kiriko Hair Mesh", "Kiriko Eyebrowns Mesh", "Genesis 8 Female Eyelashes Mesh"]},
    "qhala": {"blend": "/home/hatch/workspace/bare-base-work/qhala/qhala_bare.blend",
              "body": "qhala_body", "rig": "qhala_rig",
              "clothes": [],
              "keep": ["qhala_eyebrows", "qhala_eyelashes", "qhala_TinyEye"]},
}
out = {}
for char, c in CONF.items():
    bpy.ops.wm.open_mainfile(filepath=c["blend"])
    body = bpy.data.objects.get(c["body"])
    rig = bpy.data.objects.get(c["rig"])
    rec = {"blend": c["blend"], "blend_bytes": os.path.getsize(c["blend"]),
           "body_found": body is not None,
           "rig_found": rig is not None,
           "rig_bones": len(rig.data.bones) if rig and rig.type == 'ARMATURE' else 0,
           "armature_modifiers": [],
           "body_verts": 0, "weighted_verts": 0, "unweighted_verts": 0,
           "body_materials": [], "images_total": 0, "images_missing": [],
           "clothes_state": {}, "keep_state": {}, "visible_meshes": 0}
    if body:
        rec["body_verts"] = len(body.data.vertices)
        rec["armature_modifiers"] = [m.name for m in body.modifiers if m.type == 'ARMATURE']
        groups = {g.index: g.name for g in body.vertex_groups}
        w = 0
        for v in body.data.vertices:
            if v.groups:
                w += 1
        rec["weighted_verts"] = w
        rec["unweighted_verts"] = rec["body_verts"] - w
        rec["body_materials"] = [m.name if m else None for m in body.data.materials]
    for img in bpy.data.images:
        rec["images_total"] += 1
        if img.source == 'FILE' and not img.packed_file:
            p = bpy.path.abspath(img.filepath)
            if p and not os.path.exists(p):
                rec["images_missing"].append(img.name)
    for n in c["clothes"]:
        o = bpy.data.objects.get(n)
        rec["clothes_state"][n] = None if o is None else {"hide_render": o.hide_render, "hide_viewport": o.hide_viewport}
    for n in c["keep"]:
        o = bpy.data.objects.get(n)
        rec["keep_state"][n] = None if o is None else {"hide_render": o.hide_render}
    rec["visible_meshes"] = sum(1 for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and not o.name.startswith("WGT") and not o.name.startswith("GZM_"))
    out[char] = rec
    print("VERIFY", char, json.dumps(rec), flush=True)
json.dump(out, open("/home/hatch/workspace/bare-base-work/verify_variants.json", "w"), indent=1)
print("VERIFY_DONE")
