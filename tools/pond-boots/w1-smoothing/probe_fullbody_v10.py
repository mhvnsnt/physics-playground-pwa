#!/usr/bin/env python3
"""Pond W1 full-body life probe — READ-ONLY (never saves).
Answers the 4 questions the FULLBODY-DIAGNOSIS-2026-11-08.md left for the
Blender probe, plus the inventories the v10 build needs. Runs inside Blender:
  blender -b <v7-bake.blend> --python probe_fullbody_v10.py -- <out.json>
Also probes the ORIGINAL blend (rest pose) when --orig is passed, for the
eyes-look displacement + shape-key inventory.

1. ELBOW L/R: which arm's forearm is flipped in the v7 bake (armature-space
   elbow positions + lowerArm hinge signs + forearm quaternion at f1945/2056).
2. DRIVERS: do any finger / breast-jiggle / breathing / glute drivers exist
   in the v7 bake? (shape-key drivers, bone drivers, custom props on the
   "properties" bone, NLA strips, Wiggle/Cloth modifiers.)
3. SIT-UP: spine.001 / chest / Root rotation curves at the 5 bottoms
   (f1870/1925/1976/2027/2078) vs the 4 tops (f1895/1945/1998/2046) — is the
   spine track flat at the bottoms, or is the render camera hiding it?
4. PELVIS SAG: hip-bone (Root/spine) location Z curve at tops vs bottoms,
   vs the source hip_cy (tops rise ~92 px in the source).
Plus: finger bone names + parents + rest axes; chest/hair/belly/glute bone
names; eyes-look-* shape-key iris displacement (the owed measurement);
full shape-key list on tsuyu + which are driver-driven; BellyInflate key?
Wiggle/Cloth present?
"""
import bpy, json, math, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/home/hatch/workspace/pond-boots-work/w1-smoothing/probe_fullbody_v10.json"
ORIG = argv[1] if len(argv) > 1 else ""
MM = 1000.0
CLIP_START, CLIP_END = 1868, 2103
report = {"blend": bpy.data.filepath, "unit_note": "1 Blender unit assumed = 1 m"}
log = []
def note(s):
    log.append(s); print("PROBE:", s, flush=True)

arm = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
assert arm is not None, "no armature"
note("armature=%s bones=%d" % (arm.name, len(arm.data.bones)))
pb = arm.pose.bones
scene = bpy.context.scene

# ---- bone inventory: fingers, chest, hair, belly, glutes, pelvis, thigh
def hunt(substrs):
    out = []
    for b in arm.data.bones:
        n = b.name.lower()
        if any(s in n for s in substrs):
            out.append(b.name)
    return sorted(out)
inv = {
    "finger": hunt(["f_index", "f_middle", "f_ring", "f_pinky", "thumb", "finger"]),
    "chest_breast": hunt(["breast", "chest", "bust"]),
    "hair": hunt(["hair"]),
    "belly": hunt(["belly", "abdomen", "stomach"]),
    "glute": hunt(["glute", "butt", "hip"]),
    "pelvis": hunt(["pelvis", "root", "spine"]),
    "thigh": hunt(["thigh"]),
    "foot_toe": hunt(["foot", "toe"]),
    "face_bones": hunt(["face", "eye", "jaw", "brow", "mouth", "lip", "tongue"]),
}
report["bone_inventory"] = inv
for k, v in inv.items():
    note("%s bones (%d): %s" % (k, len(v), v[:20]))

# finger parents + rest long axis (local Y is the long axis per v9 notes)
finger_detail = {}
for bn in inv["finger"]:
    b = arm.data.bones[bn]
    finger_detail[bn] = {
        "parent": b.parent.name if b.parent else None,
        "head": [round(c, 4) for c in b.head_local],
        "tail": [round(c, 4) for c in b.tail_local],
        "length_mm": round((Vector(b.tail_local) - Vector(b.head_local)).length * MM, 1),
    }
report["finger_detail"] = finger_detail

# ---- shape keys on tsuyu + drivers + custom props
tsuyu = bpy.data.objects.get("tsuyu")
sk_report = {}
if tsuyu is not None:
    me = tsuyu.data
    sk_report["verts"] = len(me.vertices)
    if me.shape_keys:
        sk_report["keys"] = {kb.name: round(kb.value, 4)
                             for kb in me.shape_keys.key_blocks}
        drv = []
        if me.shape_keys.animation_data:
            for d in me.shape_keys.animation_data.drivers:
                drv.append({"data_path": d.data_path,
                            "expression": d.driver.expression})
        sk_report["drivers"] = drv
    sk_report["modifiers"] = [{"name": m.name, "type": m.type,
                               "vertex_group": getattr(m, "vertex_group", "")}
                              for m in tsuyu.modifiers]
    sk_report["vertex_groups"] = [g.name for g in tsuyu.vertex_groups
                                  if any(s in g.name.lower() for s in
                                         ("belly", "breast", "glute", "butt", "chest", "hair", "pelv", "thigh"))]
    note("tsuyu keys=%d drivers=%d modifiers=%s"
         % (len(sk_report.get("keys", {})), len(sk_report.get("drivers", [])),
            [m["type"] for m in sk_report["modifiers"]]))
    # BellyInflate present? (pelvic LIFE block drives it if it exists)
    sk_report["belly_inflate_present"] = "BellyInflate" in sk_report.get("keys", {})
    # eyes-look displacement probe (OWED since 2026-11-04): set each look key
    # to 1.0 in turn, measure iris-vert displacement vs Basis, restore 0.
    # Iris verts: use the eye-region verts that move most under the key.
    # CORRECT METHOD (a first version compared the POSED evaluated mesh
    # against the rest Basis — the pose contaminated it: 18,727 verts,
    # 4,361 mm): measure the DELTA between value 0 and value 1 at the SAME
    # frame with the armature in REST pose, muting the key's driver first
    # (the look keys are driver-driven from the Eye-ctrl bone — a plain
    # value set is silently overwritten on eval, Daldri-clothes lesson).
    basis = me.shape_keys.key_blocks[0]
    look_keys = ["eyes-look-down", "eyes-look-left", "eyes-look-right", "eyes-look-up"]
    look_disp = {}
    arm.data.pose_position = "REST"
    def _eval_pts():
        scene.frame_set(CLIP_START)
        bpy.context.view_layer.update()
        deps = bpy.context.evaluated_depsgraph_get()
        ev = tsuyu.evaluated_get(deps)
        mesh = ev.to_mesh()
        pts = [Vector(v.co) for v in mesh.vertices]
        ev.to_mesh_clear()
        return pts
    for kn in look_keys:
        kb = me.shape_keys.key_blocks.get(kn)
        if kb is None:
            look_disp[kn] = {"found": False}; continue
        mutes = []
        if me.shape_keys.animation_data:
            for d in me.shape_keys.animation_data.drivers:
                if d.data_path == 'key_blocks["%s"].value' % kn:
                    mutes.append(d)
                    d.mute = True
        kb.value = 0.0
        p0 = _eval_pts()
        kb.value = 1.0
        p1 = _eval_pts()
        kb.value = 0.0
        for d in mutes:
            d.mute = False
        moved = []
        for i in range(len(p0)):
            dd = (p1[i] - p0[i]).length
            if dd > 0.0005:
                moved.append((i, round(dd * MM, 1)))
        moved.sort(key=lambda t: -t[1])
        # Bulletproof check (no evaluation, no drivers): the key's STORED
        # deltas vs Basis. If these are all zero, the key is dead whatever
        # the driver does — this rules out a mute-not-applied false zero.
        stored = [(i, round((Vector(kb.data[i].co) - Vector(basis.data[i].co)).length * MM, 1))
                  for i in range(len(me.vertices))
                  if (Vector(kb.data[i].co) - Vector(basis.data[i].co)).length > 0.0005]
        stored.sort(key=lambda t: -t[1])
        look_disp[kn] = {"found": True, "n_moved_gt_0.5mm": len(moved),
                         "max_disp_mm": moved[0][1] if moved else 0.0,
                         "top_verts": moved[:5],
                         "driver_muted": len(mutes) > 0,
                         "stored_deltas_n": len(stored),
                         "stored_max_mm": stored[0][1] if stored else 0.0}
        note("look key %s: %d verts move, max %.1f mm (driver muted: %s); stored deltas: %d verts, max %.1f mm"
             % (kn, len(moved), moved[0][1] if moved else 0.0, len(mutes) > 0,
                len(stored), stored[0][1] if stored else 0.0))
    arm.data.pose_position = "POSE"
    bpy.context.view_layer.update()
    sk_report["eyes_look_displacement_mm"] = look_disp
report["tsuyu"] = sk_report

# ---- "properties" bone: custom props + which are keyframed in the action
props_bone = pb.get("properties")
props_report = {}
if props_bone is not None:
    props_report["custom_props"] = {k: props_bone[k] for k in props_bone.keys()
                                    if not k.startswith("_")}
    note("properties props: %s" % json.dumps(props_report["custom_props"]))
report["properties_bone"] = props_report

# Blender 5.2 layered actions: Action.fcurves was removed — fcurves live on
# each layer strip's channelbag. Helper with fallback for older files.
# Defensive: in 5.2 some of these attributes are bpy_func callables, so
# every step is tried as both property and call, and wrapped in try/except.
def _maybe_call(x):
    try:
        return x() if callable(x) else x
    except Exception:
        return None

def _action_fcurves(act):
    out = []
    try:
        fcs = _maybe_call(getattr(act, "fcurves", None))
        if fcs is not None:
            return list(fcs)
    except Exception:
        pass
    try:
        layers = _maybe_call(getattr(act, "layers", None)) or []
        for layer in layers:
            strips = _maybe_call(getattr(layer, "strips", None)) or []
            for strip in strips:
                cb = _maybe_call(getattr(strip, "channelbag", None))
                if cb is None:
                    continue
                fcs = _maybe_call(getattr(cb, "fcurves", None))
                if fcs is not None:
                    out.extend(list(fcs))
    except Exception as e:
        note("fcurve collection partial: %s" % e)
    return out

# ---- action inventory: fcurves per bone, NLA strips, drivers on bones
act = arm.animation_data.action if arm.animation_data else None
act_report = {"action": act.name if act else None}
if act is not None:
    _fcs = _action_fcurves(act)
    bones_keyed = sorted({fc.data_path.split('"')[1] for fc in _fcs
                          if 'pose.bones["' in fc.data_path})
    act_report["bones_keyed_count"] = len(bones_keyed)
    act_report["fcurve_count"] = len(_fcs)
    act_report["has_finger_curves"] = [b for b in bones_keyed
                                       if any(s in b.lower() for s in ("f_index", "f_middle", "f_ring", "f_pinky", "thumb"))]
    act_report["has_foot_curves"] = [b for b in bones_keyed if "foot" in b.lower()]
    act_report["has_breast_jiggle_curves"] = [b for b in bones_keyed
                                              if any(s in b.lower() for s in ("breast", "bust"))]
    try:
        act_report["frame_range"] = [act.frame_range[0], act.frame_range[1]]
    except Exception:
        act_report["frame_range"] = None
    # bone drivers (any driver on pose bones = breathing/jiggle drivers?)
    bdrv = []
    if arm.animation_data:
        for d in arm.animation_data.drivers:
            bdrv.append({"data_path": d.data_path, "expression": d.driver.expression})
    act_report["bone_drivers"] = bdrv
    # NLA strips
    act_report["nla_tracks"] = []
    if arm.animation_data:
        for t in arm.animation_data.nla_tracks:
            act_report["nla_tracks"].append({"name": t.name,
                "strips": [(s.name, s.action.name if s.action else None) for s in t.strips]})
    note("action %s: %d fcurves, %d bones keyed; finger curves=%s foot curves=%s"
         % (act.name, len(_fcs), len(bones_keyed),
            act_report["has_finger_curves"], act_report["has_foot_curves"]))
    note("bone drivers=%d nla_tracks=%s" % (len(bdrv), act_report["nla_tracks"]))
report["action"] = act_report

# ---- Wiggle / Cloth / SoftBody present anywhere?
addon_report = {"wiggle_enabled": False, "cloth_modifiers": [], "softbody_modifiers": []}
try:
    addon_report["wiggle_enabled"] = "wiggle_2" in bpy.context.preferences.addons
except Exception:
    pass
for o in bpy.data.objects:
    for m in getattr(o, "modifiers", []):
        if m.type == "CLOTH":
            addon_report["cloth_modifiers"].append((o.name, m.name))
        elif m.type == "SOFT_BODY":
            addon_report["softbody_modifiers"].append((o.name, m.name))
report["addons_physics"] = addon_report
note("wiggle enabled=%s cloth=%s softbody=%s" % (addon_report["wiggle_enabled"],
     addon_report["cloth_modifiers"], addon_report["softbody_modifiers"]))

# ---- Q1/Q3/Q4: elbow L/R + sit-up + pelvis curves at tops/bottoms
CLIP_START = 1868
TOPS = [1895, 1945, 1998, 2046]
BOTTOMS = [1870, 1925, 1976, 2027, 2078]
def bone_world_head_tail(bname, frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    b = pb[bname]
    return (Vector(arm.matrix_world @ b.head), Vector(arm.matrix_world @ b.tail))
def bone_euler(bname, frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    b = pb[bname]
    return [round(math.degrees(a), 2) for a in b.rotation_euler] if b.rotation_mode == "XYZ" else "QUAT"
def bone_loc(bname, frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    return [round(c, 4) for c in pb[bname].location]
curves = {"tops": TOPS, "bottoms": BOTTOMS}
for label, frames in (("tops", TOPS), ("bottoms", BOTTOMS)):
    curves[label] = {}
    for fr in frames:
        entry = {}
        for bn in ("forearm.L", "forearm.R", "upper_arm.L", "upper_arm.R",
                   "spine", "spine.001", "spine.003", "Root", "thigh.L", "thigh.R"):
            if bn not in pb:
                continue
            try:
                h, t = bone_world_head_tail(bn, fr)
                entry[bn] = {"head": [round(c, 4) for c in h],
                             "tail": [round(c, 4) for c in t],
                             "euler_deg": bone_euler(bn, fr),
                             "loc": bone_loc(bn, fr)}
            except Exception as e:
                entry[bn] = {"error": str(e)}
        curves[label][fr] = entry
report["pose_curves_tops_bottoms"] = curves
# summary numbers: Root loc Z + spine.001 euler at tops vs bottoms
def _locz(bn, fr):
    try: return bone_loc(bn, fr)[2]
    except Exception: return None
def _eul(bn, fr):
    e = bone_euler(bn, fr)
    return e if isinstance(e, list) else None
summary = {}
for bn in ("Root", "spine", "spine.001", "spine.003"):
    if bn not in pb: continue
    summary[bn] = {
        "loc_z_tops": [_locz(bn, f) for f in TOPS],
        "loc_z_bottoms": [_locz(bn, f) for f in BOTTOMS],
        "euler_tops": [_eul(bn, f) for f in TOPS],
        "euler_bottoms": [_eul(bn, f) for f in BOTTOMS],
    }
report["curve_summary"] = summary
for bn, s in summary.items():
    tz = [v for v in s["loc_z_tops"] if v is not None]
    bz = [v for v in s["loc_z_bottoms"] if v is not None]
    if tz and bz:
        note("%s loc_z: tops mean %.4f bottoms mean %.4f (tops-bottoms=%.4f m)"
             % (bn, sum(tz)/len(tz), sum(bz)/len(bz), sum(tz)/len(tz)-sum(bz)/len(bz)))
    note("%s euler tops=%s bottoms=%s" % (bn, s["euler_tops"], s["euler_bottoms"]))
# elbow direction at f1945/f2056: elbow offset from shoulder->wrist line
# (armature space, via bone heads/tails) — which side does each elbow sit?
for fr in (1945, 2056):
    for side in ("L", "R"):
        try:
            sh = Vector(pb["shoulder.%s" % side].head)
            el = Vector(pb["forearm.%s" % side].head)
            wr = Vector(pb["forearm.%s" % side].tail)
            axis = (wr - sh); axis.normalize()
            off = el - sh - axis * (el - sh).dot(axis)
            note("f%d elbow %s offset from shoulder->wrist line: %s len %.4f m"
                 % (fr, side, [round(c, 4) for c in off], off.length))
            report.setdefault("elbow_offsets", {})["f%d_%s" % (fr, side)] = {
                "offset": [round(c, 4) for c in off], "len_m": round(off.length, 4)}
        except Exception as e:
            note("f%d elbow %s offset FAILED: %s" % (fr, side, e))
# lowerArm hinge signs from the v7 json if present next to the blend
report["log"] = log
json.dump(report, open(OUT, "w"), indent=1)
print("PROBE_DONE", OUT)
