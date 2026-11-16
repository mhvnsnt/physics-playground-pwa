"""Probe one .blend (or .glb) for head meshes. Run headless:
blender -b --factory-startup -noaudio --python probe_head.py -- <blend> <model> <outdir>
Writes <outdir>/<model>_probe.json and <outdir>/<model>_head.npz (if a head is found).
NEVER writes back to the source file.
"""
import sys, os, json, math
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, MODEL, OUTDIR = argv[0], argv[1], argv[2]
os.makedirs(OUTDIR, exist_ok=True)
# v2: cut 10 cm below the head-bone origin (was 3 cm) so the chin + jaw
# underside + a neck stub survive. The v1 margin cut the head off just
# below the lower lip (no chin geometry at all), which made the chin
# landmarks un-fittable. Env-overridable for experiments.
CUT_MARGIN = float(os.environ.get("CUT_MARGIN", "0.10"))
# v2 bone-axis branch: allow the cut to extend 1.5 bone-lengths below the
# head-bone origin (was 0.15) so a lying model's chin survives.
AXIS_BELOW = float(os.environ.get("AXIS_BELOW", "1.5"))
# v2 fallback branch (no head bone found): top 16% of body height
# (was 12%) + radius 0.12 (was 0.35) — see the fallback branch comment.
FALLBACK_FRAC = float(os.environ.get("FALLBACK_FRAC", "0.16"))
FALLBACK_RADIUS = float(os.environ.get("FALLBACK_RADIUS", "0.12"))

bpy.ops.wm.read_factory_settings(use_empty=True) if False else None
if SRC.lower().endswith(".glb"):
    bpy.ops.import_scene.gltf(filepath=SRC)
else:
    try:
        bpy.ops.wm.open_mainfile(filepath=SRC)
    except RuntimeError as e:
        # Corrupt shape-key pointers make open_mainfile raise; fall back to
        # library-append of the objects (tolerates the bad keys).
        print("open_mainfile failed (%s); falling back to library load" % e)
        with bpy.data.libraries.load(SRC, link=False) as (data_from, data_to):
            data_to.objects = data_from.objects
        for ob in data_to.objects:
            if ob is not None:
                bpy.context.scene.collection.objects.link(ob)

deps = bpy.context.evaluated_depsgraph_get()

def world_bbox(obj):
    import mathutils
    bb = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    mn = [min(v[i] for v in bb) for i in range(3)]
    mx = [max(v[i] for v in bb) for i in range(3)]
    return mn, mx

inv = {"model": MODEL, "source": SRC, "meshes": [], "armatures": []}
for ob in bpy.data.objects:
    if ob.type == 'ARMATURE':
        bones = []
        for pb in ob.pose.bones:
            bones.append({"name": pb.name,
                          "rot_deg": round(math.degrees(pb.rotation_quaternion.angle), 2) if pb.rotation_mode == 'QUATERNION' else None})
        inv["armatures"].append({"name": ob.name, "bones": len(bones),
                                 "max_pose_rot_deg": max([b["rot_deg"] or 0 for b in bones], default=0)})
    if ob.type != 'MESH':
        continue
    keys = []
    if ob.data.shape_keys:
        keys = [kb.name for kb in ob.data.shape_keys.key_blocks]
    mn, mx = world_bbox(ob)
    inv["meshes"].append({
        "name": ob.name, "verts": len(ob.data.vertices), "polys": len(ob.data.polygons),
        "bbox_min": [round(v, 4) for v in mn], "bbox_max": [round(v, 4) for v in mx],
        "shape_keys": keys, "parent": ob.parent.name if ob.parent else None,
        "modifiers": [m.type for m in ob.modifiers],
    })
inv["meshes"].sort(key=lambda m: -m["verts"])

HEAD_NAME_HINTS = ("head", "face", "skull", "cranium")
EXCLUDE_BODY = ("hair", "eyebrow", "lash", "mask", "panty", "glove", "boot",
                "suit", "shirt", "bra", "pants", "tongue", "teeth", "penis",
                "bulge", "wgt", "gear", "mouth_template", "dmx", "eye")
# dump bone names for diagnosis
inv["bone_names"] = {}
for ob in bpy.data.objects:
    if ob.type == 'ARMATURE':
        inv["bone_names"][ob.name] = [pb.name for pb in ob.pose.bones]
# 1) standalone head mesh?
head_obj = None
head_how = None
for ob in bpy.data.objects:
    if ob.type != 'MESH':
        continue
    low = ob.name.lower()
    skip = os.environ.get("SKIP_STANDALONE", "")
    if skip and skip.lower() in low:
        continue
    if any(h in low for h in HEAD_NAME_HINTS) and not any(x in low for x in ("hair", "gear", "wgt", "eye", "ear", "brow", "lash", "glass", "teeth", "tongue")):
        # must look like a head: taller than wide, decent vert count
        mn, mx = world_bbox(ob)
        h = mx[2] - mn[2]
        w = mx[0] - mn[0]
        if len(ob.data.vertices) >= 500 and h > 0.08 and h > w * 0.8:
            head_obj = ob
            head_how = "standalone mesh object named %r" % ob.name
            break

# 2) else cut the head out of the biggest body mesh via the head bone
head_verts = None
head_faces = None
BODY_CANDS = None
if head_obj is None:
    # body = most shape keys, then most verts, excluding clothing/hair/props
    cands = []
    for m in inv["meshes"]:
        low = m["name"].lower()
        if any(x in low for x in EXCLUDE_BODY):
            continue
        cands.append(m)
    cands.sort(key=lambda m: (-len(m["shape_keys"]), -m["verts"]))
    forced = os.environ.get("BODY_NAME")
    if forced:
        cands = [c for c in cands if c["name"] == forced] + [c for c in cands if c["name"] != forced]
    BODY_CANDS = [c["name"] for c in cands]
    body = bpy.data.objects.get(cands[0]["name"]) if cands else None
    if body is not None:
        arm = None
        for mod in body.modifiers:
            if mod.type == 'ARMATURE' and mod.object:
                arm = mod.object
                break
        if arm is None and inv["armatures"]:
            arm = bpy.data.objects.get(inv["armatures"][0]["name"])
        neck_z = None
        head_xy = None
        head_bone_name = None
        bone_len = None
        bone_origin = None
        bone_axis = None
        if arm is not None:
            bones = list(arm.pose.bones)
            def norm(n):
                n = n.lower()
                for p in ("def-", "mch-rot-", "mch-", "ctrl-", "rig_"):
                    if n.startswith(p):
                        n = n[len(p):]
                return n
            pick = None
            for pb in bones:
                if norm(pb.name) in ("head", "face"):
                    pick = pb
                    break
            if pick is None:
                for pb in bones:
                    if norm(pb.name).endswith("head") and "forehead" not in norm(pb.name):
                        pick = pb
                        break
            if pick is not None:
                mw = arm.matrix_world
                bhead = mw @ pick.head
                btail = mw @ pick.tail
                import mathutils
                axis = (btail - bhead)
                bone_len = axis.length
                bone_axis = axis.normalized()
                bone_origin = bhead
                neck_z = bhead.z
                head_xy = ((bhead.x + btail.x) / 2, (bhead.y + btail.y) / 2)
                head_bone_name = pick.name
        # evaluated mesh verts (posed)
        ev = body.evaluated_get(deps)
        me = ev.to_mesh()
        import numpy as np
        vs = np.empty(len(me.vertices) * 3, dtype=np.float64)
        me.vertices.foreach_get("co", vs)
        vs = vs.reshape(-1, 3)
        # to world
        mw = np.array(body.matrix_world, dtype=np.float64)
        vw = vs @ mw[:3, :3].T + mw[:3, 3]
        bb = vw.max(axis=0) - vw.min(axis=0)
        body_h = float(bb[2])
        horiz = float(max(bb[0], bb[1]))
        upright = body_h >= 0.5 * horiz
        if bone_origin is not None and not upright:
            # lying-down model: cut in the head bone's own frame
            o = np.array(bone_origin, dtype=np.float64)
            a = np.array(bone_axis, dtype=np.float64)
            rel = vw - o
            t = rel @ a
            rad = np.linalg.norm(rel - np.outer(t, a), axis=1)
            sel = (t >= -AXIS_BELOW * bone_len) & (t <= 1.35 * bone_len) & (rad < 1.1 * bone_len)
            head_how = ("bone-axis cut from body mesh %r, head bone %r (lying model, L=%.4f)"
                        % (body.name, head_bone_name, bone_len))
        elif neck_z is not None:
            # head = above (neck joint - 3cm, catches jaw/chin) and within 0.12*bodyheight of head axis
            import numpy as np
            dx = vw[:, 0] - head_xy[0]
            dy = vw[:, 1] - head_xy[1]
            r = np.sqrt(dx * dx + dy * dy)
            sel = (vw[:, 2] >= neck_z - CUT_MARGIN) & (r < 0.12 * body_h)
            head_how = ("cut from body mesh %r above neck bone %r (neck_z=%.4f, margin %.2f, radius %.3f)"
                        % (body.name, head_bone_name, neck_z, CUT_MARGIN, 0.12 * body_h))
        else:
            # fallback: top FALLBACK_FRAC of body height, horizontal radius
            # from top-centroid. v2: 16% (was 12%) so the head+neck stub is
            # ~0.27 m like the other v2 heads — at 12% Melanie's head would
            # be 0.20 m vs the 0.27 m template and get scaled up 33% in the
            # wrap, oversizing her whole face in the basis. Radius 0.12
            # (was 0.35) keeps the neck but excludes the shoulders, which
            # the deeper cut would otherwise catch.
            zmax = vw[:, 2].max()
            zmin = vw[:, 2].min()
            thr = zmax - FALLBACK_FRAC * (zmax - zmin)
            top = vw[vw[:, 2] >= thr]
            cx, cy = top[:, 0].mean(), top[:, 1].mean()
            r = np.sqrt((vw[:, 0] - cx) ** 2 + (vw[:, 1] - cy) ** 2)
            sel = (vw[:, 2] >= thr) & (r < FALLBACK_RADIUS)
            head_how = ("fallback cut from body mesh %r: top %.0f%% of height "
                        "(no head bone found)" % (body.name, FALLBACK_FRAC * 100))
        idx = np.where(sel)[0]
        remap = {int(old): i for i, old in enumerate(idx)}
        faces = []
        for p in me.polygons:
            vi = list(p.vertices)
            if all(v in remap for v in vi):
                faces.append([remap[v] for v in vi])
        head_verts = vw[idx]
        head_faces = faces
        ev.to_mesh_clear()
        inv["head_source"] = {"mesh": body.name, "method": head_how,
                              "verts": int(len(idx)), "faces": len(faces),
                              "neck_z": neck_z, "body_candidates": BODY_CANDS,
                              "upright": upright, "bone_len": bone_len}

if head_obj is not None:
    ev = head_obj.evaluated_get(deps)
    me = ev.to_mesh()
    import numpy as np
    vs = np.empty(len(me.vertices) * 3, dtype=np.float64)
    me.vertices.foreach_get("co", vs)
    vs = vs.reshape(-1, 3)
    mw = np.array(head_obj.matrix_world, dtype=np.float64)
    vw = vs @ mw[:3, :3].T + mw[:3, 3]
    faces = [list(p.vertices) for p in me.polygons]
    head_verts = vw
    head_faces = faces
    ev.to_mesh_clear()
    keys = [kb.name for kb in head_obj.data.shape_keys.key_blocks] if head_obj.data.shape_keys else []
    inv["head_source"] = {"mesh": head_obj.name, "method": head_how,
                          "verts": int(len(vw)), "faces": len(faces), "shape_keys": keys}

if head_verts is not None and len(head_verts):
    import numpy as np
    # triangulate faces for storage as triangles
    tris = []
    for f in head_faces:
        for i in range(1, len(f) - 1):
            tris.append([f[0], f[i], f[i + 1]])
    np.savez_compressed(os.path.join(OUTDIR, MODEL + "_head.npz"),
                        verts=head_verts.astype(np.float32),
                        faces=np.array(tris, dtype=np.int32))
    inv["head_source"]["tris"] = len(tris)
    bb_min = head_verts.min(axis=0)
    bb_max = head_verts.max(axis=0)
    inv["head_source"]["bbox_min"] = [round(float(v), 4) for v in bb_min]
    inv["head_source"]["bbox_max"] = [round(float(v), 4) for v in bb_max]
    inv["head_source"]["height_m"] = round(float(bb_max[2] - bb_min[2]), 4)
    inv["head_source"]["width_m"] = round(float(bb_max[0] - bb_min[0]), 4)
    inv["head_source"]["depth_m"] = round(float(bb_max[1] - bb_min[1]), 4)

with open(os.path.join(OUTDIR, MODEL + "_probe.json"), "w") as f:
    json.dump(inv, f, indent=1)
print("PROBE DONE", MODEL, json.dumps(inv.get("head_source", {})))
