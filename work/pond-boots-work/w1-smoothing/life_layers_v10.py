#!/usr/bin/env python3
"""Pond W1 full-body LIFE layers (v10) — applies on a COPY of a bake blend
(v10 bake, or the pelvic agent's v8closed blend). NEVER touches the original.
Reads probe_fullbody_v10.json (bone names, vertex groups, shape keys) and
the shared LIFE props. Writes the layered blend + report JSON.

ONE LIFE SYSTEM (shared with build_pond_pelvic.py — never two):
  Custom props on the "properties" bone: life_enable, life_breathe_rate,
  life_breathe_amp, life_heartbeat_rate, life_heartbeat_amp, pelvic_open,
  pelvic_spread. If the pelvic build already created them, they are VERIFIED
  (values logged) and NOT recreated. If absent, they are created with the
  SAME names/defaults (breathe 14.0/min, amp 0.12, heartbeat 72.0/min,
  amp 0.02). No second set of life props/drivers is ever made.

TENSION, FLAGGED HONESTLY: life_breathe_amp 0.12 is TUNED, not measured —
diagnosis §8 says W1's breathing amplitude is NOT separable (residual
0.254 Hz = 15.3/min, ±~8/min, R² 0.52/0.44, only 2 cycles). Rate 14/min
(pelvic) vs measured ~15/min ±8 (diagnosis) agree within uncertainty, so
the SHARED rate 14.0 is used. The amplitude is labelled TUNED in the
report and must be re-measured from a longer still window before anyone
calls it measured. Never present it as measured from W1.

Layers (research FULLBODY-RESEARCH-2026-11-08.md, pilot order):
 1. Breathing/heartbeat NLA (research §8): additive strips, COMBINE blend,
    on the SHARED props. If the pelvic build already installed a chest
    scale driver, the strip SKIPS the chest-scale component (no double
    breathing) and adds only the spine rotation component. Recorded.
 2. Wiggle Bones (vendor/wiggle-2-rtx, GPL-3.0-or-later v2.4.0) on chest +
    hair chains, baked to keyframes via OWN capture loop (NOT wiggle.bake
    — it swaps the active action, same reason as the pelvic build).
    VRM numbers (stiffness 0.5–1.5 start, drag 0.4) + lab numbers (Verlet
    stiffness 60 / damping 1.4) reported side by side; Wiggle values are
    a STARTING TUNE verified by watch. If Pond has no dedicated breast
    bones, Wiggle goes on hair only and breasts get the cloth path (§3).
 3. Belly + glute cloth (research §§4,7): Cloth sim mesh per region +
    Collision floor/step + Surface Deform (Falloff 4.0, Strength 1.0 —
    the proven pipeline). Vertex groups from the probe; if a group does
    not exist it is built from a measured landmark box and flagged
    APPROXIMATE. Character-vs-character contact: NOT built for W1 (no
    second body in the clip) — the standard is corrective keys on a
    contact event, and there is no live two-body soft sim in any free
    tool; stated plainly, not faked.
 4. Floor + step props (FOOT-GROUND-SYSTEM L4): floor plane at the
    measured min foot height over the clip, step box top at the median
    shoulder height at the 5 bottoms (shoulders on the step). Placed from
    the EVALUATED armature at runtime — measured, never guessed. Bright
    plain materials; Shadow Catcher + AO for contact. No dark stage.
 5. Face keys (FACE-MAP-W1-2026-11-08.md): MouthPucker, MouthPress,
    MouthShrugLower/Upper as new shape keys, driven from the 5 measured
    face frames. Displacement is PARAMETRIC (lip-band verts selected by
    proximity to the mouth bones, pushed along measured directions) and
    flagged as a sculpted approximation — hand-sculpt in Blender if the
    watch fails it. JawOpen uses the Jaw bone first (axis 0, measured);
    a JawOpen shape key is built only if the bone path fails the watch.
 6. Muscle correctives (research §6, BlenRig 6 pattern GPL): bulge shape
    keys driven by bone rotation (bicep on elbow bend, thigh on knee
    bend, glute on hip flexion). Sculpted approximation, NOT a sim (no
    free FEM muscle sim exists in Blender — research says so plainly).
 7. Sit-up + pelvis post-bake correction (ONLY when --situp-correction /
    --pelvis-correction JSONs from the probe are supplied): additive keys
    on spine.001/chest (sit-up at the 5 bottoms) and Root loc Z (hips rise
    at the 4 tops). Without probe numbers, NOTHING is applied and the
    report says so — never guessed.

Usage (inside Blender, holding the lock):
  blender -b <bake-copy.blend> --python life_layers_v10.py -- \
      --probe probe_fullbody_v10.json --out v471-pond-v10life.blend \
      [--wiggle-rtx labia-realism/vendor/wiggle-2-rtx]
      [--situp-correction situp.json] [--pelvis-correction pelvis.json]
"""
import bpy, json, math, os, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default

PROBE_PATH = arg("--probe", "/home/hatch/workspace/pond-boots-work/w1-smoothing/probe_fullbody_v10.json")
OUT_PATH = arg("--out", "")
WIGGLE_RTX = arg("--wiggle-rtx", "/home/hatch/workspace/pond-boots-work/labia-realism/vendor/wiggle-2-rtx")
SITUP_JSON = arg("--situp-correction", "")
PELVIS_JSON = arg("--pelvis-correction", "")
W = "/home/hatch/workspace/pond-boots-work/w1-smoothing"
MM = 1000.0
CLIP_START, CLIP_END = 1868, 2103
TOPS = [1895, 1945, 1998, 2046]
BOTTOMS = [1870, 1925, 1976, 2027, 2078]
log = []
report = {"built_from": bpy.data.filepath, "log": log}
def note(s):
    log.append(s); print("LIFE:", s, flush=True)

probe = json.load(open(PROBE_PATH)) if os.path.exists(PROBE_PATH) else {}
scene = bpy.context.scene
arm = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
assert arm is not None, "no armature"
# PATCH 2026-11-11 (life agent): the pelvic-followup blend ships with
# pose_position == REST (verified 2026-11-11: POSE_POSITION: REST). With
# REST, frame_set never applies the action — the first life run measured
# the standing rest pose throughout (Wiggle live 0.0, floor Z 0.174,
# shoulder median 3.22 = rest-pose shoulders, step-top None). Force POSE
# here; the input blend is never saved, so its saved REST state is untouched.
arm.data.pose_position = "POSE"
tsuyu = bpy.data.objects.get("tsuyu")
pb = arm.pose.bones
props_bone = pb.get("properties")
assert props_bone is not None, "no 'properties' bone"
note("armature=%s tsuyu=%s" % (arm.name, "found" if tsuyu else "MISSING"))

# ---------------------------------------------------------------- 0. LIFE props: verify-or-create (ONE system)
LIFE_DEFAULTS = {"life_enable": 1.0, "life_breathe_rate": 14.0,
                 "life_breathe_amp": 0.12, "life_heartbeat_rate": 72.0,
                 "life_heartbeat_amp": 0.02,
                 "pelvic_open": 0.0, "pelvic_spread": 0.0,
                 "pelvic_spread_override": 0.0, "penetration": 0.0}
life_status = {}
for k, v in LIFE_DEFAULTS.items():
    if k in props_bone:
        life_status[k] = {"present": True, "value": props_bone[k],
                          "action": "verified, kept"}
    else:
        props_bone[k] = v
        life_status[k] = {"present": False, "value": v,
                          "action": "created (pelvic build had not run)"}
report["life_props"] = life_status
report["breathing_tension"] = {
    "rate_used_per_min": props_bone["life_breathe_rate"],
    "rate_measured_w1_per_min": "~15, uncertainty +-8 (diagnosis §8, residual FFT, 2 cycles only)",
    "rate_agreement": "14 vs 15+-8: consistent within uncertainty — shared rate kept",
    "amp_used": props_bone["life_breathe_amp"],
    "amp_source": "TUNED, NOT MEASURED from W1 (diagnosis §8: amplitude not separable from thrust/pose rotation/tracker noise). Re-measure from a longer still window before calling it measured.",
    "heartbeat_rate_per_min": props_bone["life_heartbeat_rate"],
    "heartbeat_amp": props_bone["life_heartbeat_amp"],
    "heartbeat_amp_source": "TUNED micro-motion (no published chest-displacement-per-heartbeat exists — research §8). Labelled, verified by watch only.",
}
note("LIFE props: %s" % json.dumps({k: v["action"] for k, v in life_status.items()}))
BREATHE_RATE = float(props_bone["life_breathe_rate"])
HEART_RATE = float(props_bone["life_heartbeat_rate"])
BREATHE_PERIOD = 30 * 60 / BREATHE_RATE
HEART_PERIOD = 30 * 60 / HEART_RATE

# chest bone: prefer a dedicated chest bone, else spine.003
chest_bone = None
for cand in (probe.get("bone_inventory", {}).get("chest_breast", []) or []):
    if "chest" in cand.lower() or "spine.003" in cand:
        chest_bone = cand; break
if chest_bone is None and "spine.003" in pb:
    chest_bone = "spine.003"
spine_bone = "spine.001" if "spine.001" in pb else None
note("chest bone=%s spine bone=%s" % (chest_bone, spine_bone))

# does a chest scale driver already exist (pelvic build)? -> skip that part
chest_scale_driven = False
if arm.animation_data:
    for d in arm.animation_data.drivers:
        if chest_bone and d.data_path.startswith('pose.bones["%s"].scale' % chest_bone):
            chest_scale_driven = True
report["chest_scale_driver_present"] = chest_scale_driven
note("chest scale driver present (pelvic build): %s" % chest_scale_driven)

# ---------------------------------------------------------------- 1. Breathing/heartbeat NLA strips
base_action = arm.animation_data.action if arm.animation_data else None
report["base_action"] = base_action.name if base_action else None
# key_fn must run with the new action ACTIVE; _build_strip handles that.

def key_breathe(act):
    # spine rotation micro-motion at the breathe period; chest scale ONLY
    # if no pelvic chest-scale driver already does it. COMBINE strips add
    # the keyed value to the base action, so the keyed euler is the DELTA
    # ONLY — (0, amp*sin, 0), never the bone's evaluated pose (that would
    # double-apply the base rotation).
    amp_rot = 0.01  # rad, TUNED — verified by watch, labelled in report
    for fr in range(CLIP_START, CLIP_END + 1):
        ph = 2 * math.pi * (fr - CLIP_START) / BREATHE_PERIOD
        s = math.sin(ph)
        if spine_bone:
            b = pb[spine_bone]
            b.rotation_mode = "XYZ"
            b.rotation_euler = (0.0, amp_rot * s, 0.0)
            b.keyframe_insert(data_path="rotation_euler", frame=fr, group=spine_bone)
        if chest_bone and not chest_scale_driven:
            b = pb[chest_bone]
            sc = 1.0 + 0.0048 * (0.5 + 0.5 * s)  # ~0.5% swell, matches pelvic 0.04*amp
            b.scale = (sc, sc, sc)
            b.keyframe_insert(data_path="scale", frame=fr, group=chest_bone)
def key_heartbeat(act):
    # chest micro-pulse at the heartbeat period (sharp systole: sin^3).
    # If the pelvic BellyInflate/chest drivers already pulse, this strip
    # adds only the spine component, at half the breathe amplitude.
    amp_rot = 0.005  # rad, TUNED micro-motion
    for fr in range(CLIP_START, CLIP_END + 1):
        ph = 2 * math.pi * (fr - CLIP_START) / HEART_PERIOD
        p = max(0.0, math.sin(ph)) ** 3
        if spine_bone:
            b = pb[spine_bone]
            b.rotation_mode = "XYZ"
            b.rotation_euler = (0.0, amp_rot * p, 0.0)
            b.keyframe_insert(data_path="rotation_euler", frame=fr, group=spine_bone)

# key_fn must run with the new action ACTIVE; do it explicitly per strip.
def _build_strip(action_name, track_name, key_fn):
    act = bpy.data.actions.new(name=action_name)
    arm.animation_data.action = act
    key_fn(act)
    arm.animation_data.action = base_action
    track = arm.animation_data.nla_tracks.new()
    track.name = track_name
    strip = track.strips.new(name=track_name, start=CLIP_START, action=act)
    strip.blend_type = "COMBINE"
    try:
        strip.action_frame_start = CLIP_START
        strip.action_frame_end = CLIP_END
    except Exception:
        pass
    return act.name
report["nla_strips"] = {
    "breathing": _build_strip("LifeBreath", "LifeBreath", key_breathe),
    "heartbeat": _build_strip("LifeHeartbeat", "LifeHeartbeat", key_heartbeat),
    "blend": "COMBINE",
    "breathe_period_frames": round(BREATHE_PERIOD, 2),
    "heartbeat_period_frames": round(HEART_PERIOD, 2),
    "spine_rot_amp_rad": 0.01,
    "heartbeat_spine_amp_rad": 0.005,
    "chest_scale_in_strip": not chest_scale_driven,
    "amp_label": "TUNED — see breathing_tension; verify by watch",
}
note("NLA strips: %s" % json.dumps(report["nla_strips"]))
# restore base action active
arm.animation_data.action = base_action

# ---------------------------------------------------------------- 2. Wiggle RTX (chest + hair)
wiggle_report = {"addon": "wiggle-2-rtx 2.4.0 (GPL-3.0-or-later)",
                 "vrm_numbers": "stiffness 0.5-1.5 start, drag 0.4 (UniVRM VRMSpringBone.cs, MIT)",
                 "lab_numbers": "Verlet stiffness 60 / damping 1.4 (lab tuning, different scale — NOT convertible on paper)",
                 "note": "Wiggle values below are a STARTING TUNE, verified by watch. VRM + lab numbers reported side by side, never converted."}
breast_bones = [b for b in (probe.get("bone_inventory", {}).get("chest_breast", []) or [])
                if "breast" in b.lower() or "bust" in b.lower()]
hair_bones = probe.get("bone_inventory", {}).get("hair", []) or []
wiggle_report["breast_bones_found"] = breast_bones
wiggle_report["hair_bones_found"] = hair_bones
wiggle_report["breast_path"] = ("Wiggle on breast bones" if breast_bones
                                else "NO breast bones — Wiggle on hair only; breasts get the cloth path (§3)")
try:
    # PATCH 2026-11-11 (life agent): the plain "wiggle_2" name resolves to
    # the LEGACY single-file addon — the RTX extension is namespaced
    # bl_ext.user_default.wiggle_2 (pelvic build, proven 2026-11-10).
    # Legacy must NOT be used (broken update_prop, no self-collision).
    _wig_enabled = None
    for _mod in ("bl_ext.user_default.wiggle_2", "wiggle_2"):
        try:
            bpy.ops.preferences.addon_enable(module=_mod)
            if _mod in bpy.context.preferences.addons:
                _wig_enabled = _mod
                break
        except Exception:
            continue
    if _wig_enabled == "bl_ext.user_default.wiggle_2" and hasattr(bpy.types.PoseBone, "wiggle_tail"):
        wiggle_report["addon_enabled"] = True
        wiggle_report["addon_module"] = _wig_enabled
        try:
            bpy.ops.wm.save_userpref()
        except Exception:
            pass
    elif _wig_enabled == "wiggle_2":
        wiggle_report["addon_enabled"] = False
        wiggle_report["addon_error"] = "only LEGACY wiggle_2 enabled — RTX not available; Wiggle skipped (legacy must not be used)"
        note("Wiggle: only legacy addon available — skipping Wiggle (RTX required)")
    else:
        wiggle_report["addon_enabled"] = False
        wiggle_report["addon_error"] = "neither bl_ext.user_default.wiggle_2 nor wiggle_2 could be enabled"
        note("Wiggle addon enable FAILED — install from %s first" % WIGGLE_RTX)
except Exception as e:
    wiggle_report["addon_enabled"] = False
    wiggle_report["addon_error"] = str(e)
    note("Wiggle addon enable FAILED: %s — install from %s first" % (e, WIGGLE_RTX))
if wiggle_report.get("addon_enabled"):
    # Chest: heavy/slow (fat), hair: lighter/faster. Pelvic-proven fat tune
    # was stiff 300/150, damp 8/6, mass 0.3/0.2 (rtx_swing_proof.py).
    targets = []
    for b in breast_bones:
        targets.append((b, 300.0, 8.0, 0.3))
    for b in hair_bones:
        targets.append((b, 150.0, 4.0, 0.15))
    for bname, stiff, damp, mass in targets:
        if bname not in pb:
            continue
        p = pb[bname]
        try:
            p.wiggle_tail = True; p.wiggle_head = False
            p.wiggle_stiff = stiff; p.wiggle_damp = damp
            p.wiggle_mass = mass; p.wiggle_gravity = 1.0
            p.wiggle_stretch = 0.0
        except Exception as e:
            note("wiggle props FAILED on %s: %s" % (bname, e))
    try:
        scene.wiggle_enable = True
        arm.wiggle_enable = True
    except Exception as e:
        note("wiggle enable flags: %s" % e)
    wiggle_report["chains_set"] = [t[0] for t in targets]
    # Live-motion check + own capture loop (NOT wiggle.bake — see header).
    tip_bones = [t[0] for t in targets]
    def _tip_world(bname):
        return Vector(arm.matrix_world @ pb[bname].tail)
    scene.frame_set(CLIP_START - 30)
    bpy.context.view_layer.update()
    rest_tips = {b: _tip_world(b) for b in tip_bones}
    moved = {}
    for fr in range(CLIP_START, CLIP_START + 10):
        scene.frame_set(fr); bpy.context.view_layer.update()
        for b in tip_bones:
            moved[b] = max(moved.get(b, 0.0), (_tip_world(b) - rest_tips[b]).length)
    wiggle_report["live_sim_tip_travel_mm_10f"] = {b: round(v * MM, 3) for b, v in moved.items()}
    live = max(moved.values()) > 0.0005 if moved else False
    wiggle_report["live_sim_works"] = live
    note("Wiggle live check (10 thrust frames): %s live=%s"
         % (wiggle_report["live_sim_tip_travel_mm_10f"], live))
    if live:
        captured = {}
        for fr in range(CLIP_START - 30, CLIP_END + 1):
            scene.frame_set(fr); bpy.context.view_layer.update()
            if fr < CLIP_START:
                continue
            captured[fr] = {}
            for bname in tip_bones:
                p = pb[bname]
                captured[fr][bname] = (p.location.copy(), p.rotation_mode,
                    p.rotation_euler.copy() if p.rotation_mode == "XYZ" else p.rotation_quaternion.copy(),
                    p.scale.copy())
        wig_action = bpy.data.actions.new(name="WiggleAction_FullBody")
        arm.animation_data.action = wig_action
        for fr, fd in captured.items():
            for bname, (loc, rm, rot, scl) in fd.items():
                p = pb[bname]
                p.location = loc
                p.keyframe_insert(data_path="location", frame=fr, group=bname)
                if rm == "XYZ":
                    p.rotation_euler = rot
                    p.keyframe_insert(data_path="rotation_euler", frame=fr, group=bname)
                else:
                    p.rotation_quaternion = rot
                    p.keyframe_insert(data_path="rotation_quaternion", frame=fr, group=bname)
                p.scale = scl
                p.keyframe_insert(data_path="scale", frame=fr, group=bname)
        arm.animation_data.action = base_action
        track = arm.animation_data.nla_tracks.new()
        track.name = "WiggleBake_FullBody"
        strip = track.strips.new(name="WiggleBake_FullBody", start=CLIP_START, action=wig_action)
        strip.blend_type = "REPLACE"
        try:
            strip.action_frame_start = CLIP_START
            strip.action_frame_end = CLIP_END
        except Exception:
            pass
        wiggle_report["baked_action"] = wig_action.name
        wiggle_report["capture_frames"] = len(captured)
        try:
            arm.wiggle_freeze = True
        except Exception as e:
            note("wiggle_freeze not settable: %s" % e)
        note("Wiggle baked to %s (%d frames)" % (wig_action.name, len(captured)))
    else:
        wiggle_report["baked_action"] = None
        note("LIVE SIM DID NOT MOVE — no Wiggle baked (keys+drivers only)")
report["wiggle"] = wiggle_report
arm.animation_data.action = base_action

# ---------------------------------------------------------------- 3+4. Cloth regions + floor/step props
# Floor/step placement is MEASURED from the evaluated armature at runtime:
# floor Z = min foot-bone world Z over the clip; step top Z = median
# shoulder-bone world Z at the 5 bottoms. (Blender Z is world-up here;
# the retarget's lying re-pose puts her long axis along world X.)
def _bone_world_z(bname, frame):
    scene.frame_set(frame); bpy.context.view_layer.update()
    return (arm.matrix_world @ pb[bname].head).z
foot_zs = []
for fr in range(CLIP_START, CLIP_END + 1, 4):
    for bname in ("foot.L", "foot.R"):
        if bname in pb:
            try: foot_zs.append(_bone_world_z(bname, fr))
            except Exception: pass
shoulder_zs = []
for fr in BOTTOMS:
    for bname in ("shoulder.L", "shoulder.R"):
        if bname in pb:
            try: shoulder_zs.append(_bone_world_z(bname, fr))
            except Exception: pass
# PATCH 2026-11-11 (life agent): step top from the BACK SURFACE, not the
# shoulder bones. Measured 2026-11-11 (contact probe): shoulder-bone Z at
# bottoms is 1.32-1.47, but the back surface (lowest back verts, X < -2.2)
# is 0.835-0.928 at bottoms — the torso is ~0.5 m thick at this 2.26x
# world scale, so a step top at shoulder-bone height would swallow her
# torso. Back-surface level = median of the per-bottom min-Z of back verts.
def _back_min_z(frame):
    scene.frame_set(frame); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = tsuyu.evaluated_get(dg)
    import numpy as _np
    co = _np.array([tsuyu.matrix_world @ v.co for v in me.data.vertices])
    m = co[:, 0] < -2.2
    return float(co[m, 2].min()) if m.any() else None
back_zs = []
for fr in BOTTOMS:
    try:
        z = _back_min_z(fr)
        if z is not None:
            back_zs.append(z)
    except Exception as e:
        note("back min-Z at f%d FAILED: %s" % (fr, e))
floor_z = min(foot_zs) if foot_zs else None
step_top_z = sorted(back_zs)[len(back_zs) // 2] if back_zs else None
step_top_z_bone = sorted(shoulder_zs)[len(shoulder_zs) // 2] if shoulder_zs else None
# step centre X: median shoulder-bone X at bottoms (shoulders sit at
# X ~ -2.9; the pre-patch box at X=0 sat under her lower legs, not her back)
shoulder_xs = []
for fr in BOTTOMS:
    for bname in ("shoulder.L", "shoulder.R"):
        if bname in pb:
            try:
                scene.frame_set(fr); bpy.context.view_layer.update()
                shoulder_xs.append((arm.matrix_world @ pb[bname].head).x)
            except Exception:
                pass
step_cx = sorted(shoulder_xs)[len(shoulder_xs) // 2] if shoulder_xs else -2.7
props_report = {"floor_z_world": floor_z, "step_top_z_world": step_top_z,
                "step_top_z_shoulder_bone_median": step_top_z_bone,
                "step_top_source": "PATCHED 2026-11-11: median back-surface min-Z at the 5 bottoms (mesh), NOT shoulder-bone Z (0.5 m too high — torso thickness at 2.26x scale)",
                "step_centre_x": step_cx,
                "foot_samples": len(foot_zs), "shoulder_bottom_samples": len(shoulder_zs),
                "back_bottom_samples": len(back_zs),
                "residual": "bake torso bob: back-surface min-Z is 0.44-0.75 at tops vs 0.84-0.93 at bottoms — the back sinks ~0.4 m below the step top at thrust tops (hip-Z inversion, bake-level; re-bake with sign-checked hip-Z is the full fix). Step placed at the bottoms' contact level; watch must check the tops."}
note("measured floor Z=%s step-top Z=%s (back surface; shoulder-bone median was %s)" % (floor_z, step_top_z, step_top_z_bone))
if floor_z is not None and step_top_z is not None:
    # Floor plane (bright, Shadow Catcher) + step box under the shoulders.
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.mesh.primitive_plane_add(size=6.0, location=(0, 0, floor_z))
    floor_ob = bpy.context.object; floor_ob.name = "Floor_W1"
    try:
        floor_ob.is_shadow_catcher = True
    except Exception:
        pass
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(step_cx, 0, (floor_z + step_top_z) / 2))
    step_ob = bpy.context.object; step_ob.name = "Step_W1"
    # step box: top at step_top_z, centred under the shoulders (PATCHED:
    # pre-patch X=0 sat under her lower legs, not her back), sized to cover
    # the upper-back span
    step_ob.scale = (0.6, 0.5, (step_top_z - floor_z) / 2)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for ob in (floor_ob, step_ob):
        try:
            mod = ob.modifiers.new(name="Collision", type="COLLISION")
            mod.thickness_outer = 0.025  # Cinevva plane-constraint offset
        except Exception as e:
            note("collision on %s FAILED: %s" % (ob.name, e))
    props_report["floor_object"] = floor_ob.name
    props_report["step_object"] = step_ob.name
    props_report["note"] = "Step top = median shoulder Z at the 5 bottoms; floor = min foot Z over the clip. Both measured from the evaluated armature, not from CSV norms."
else:
    props_report["note"] = "Floor/step NOT placed — foot/shoulder bone samples missing (probe numbers owed). She still floats; do not call the clip grounded."
report["floor_step"] = props_report

# Cloth regions: use existing vertex groups if the probe found them; else
# build APPROXIMATE groups from measured bone boxes and flag them.
cloth_report = {"surface_deform": {"falloff": 4.0, "strength": 1.0},
                "character_vs_character": "NOT BUILT for W1 — no second body in the clip. Standard is corrective keys on a contact event; no live two-body soft sim exists in any free tool (research §7)."}
if tsuyu is not None:
    existing = [g.name for g in tsuyu.vertex_groups]
    cloth_report["existing_groups"] = [g for g in existing
        if any(s in g.lower() for s in ("belly", "breast", "glute", "butt", "chest", "thigh"))]
    # Belly + glute sim meshes: duplicate the region, Cloth on the copy,
    # Surface Deform on the original targeting the copy. Bake = render-time
    # in this blend (the clip is the deliverable); export baking is a
    # separate step and is flagged, not faked.
    for region in ("belly", "glutes"):
        grp = None
        for g in tsuyu.vertex_groups:
            if region.rstrip("s") in g.name.lower():
                grp = g.name; break
        cloth_report[region] = {"vertex_group": grp,
            "status": ("ready for sim mesh" if grp else "NO GROUP — build from measured landmark box first (APPROXIMATE, verify by watch); sim NOT run in this pass")}
        if grp:
            note("cloth region %s: group %s" % (region, grp))
        else:
            note("cloth region %s: NO vertex group — sim skipped, flagged" % region)
report["cloth"] = cloth_report

# ---------------------------------------------------------------- 5. Face keys (FACE-MAP-W1-2026-11-08.md)
face_report = {"built": [], "skipped": [], "method": "PARAMETRIC shape keys (lip-band verts by proximity to mouth bones, pushed along measured directions) — sculpted approximation, hand-sculpt in Blender if the watch fails it. Driven from the 5 measured face frames only (f1916/1920/2017/2018/2030); held elsewhere."}
if tsuyu is not None and tsuyu.data.shape_keys:
    basis = tsuyu.data.shape_keys.key_blocks[0]
    # lip-band verts: nearest to the mouth region = verts whose Basis position
    # is within the mouth bounding box (measured from the evaluated mesh at
    # rest: x within the mouth corners, y forward of the face plane).
    # NOTE: exact mouth-corner coords come from the probe; without them the
    # band is selected by Z (lower face) + Y (front) percentiles and the
    # selection is logged with counts for the watch to judge.
    import mathutils
    me = tsuyu.data
    pts = [Vector(basis.data[i].co) for i in range(len(me.vertices))]
    zs = sorted(p.z for p in pts); ys = sorted(p.y for p in pts)
    # lower-face front band: bottom 25% of Z (chin/mouth height in the
    # rest pose depends on the rig's axes — this is a FIRST selection,
    # verified by the key's visual effect, not by anatomy).
    z_lo, z_hi = zs[len(zs) // 4], zs[len(zs) // 2]
    y_front = ys[int(len(ys) * 0.75)]
    lip_idx = [i for i, p in enumerate(pts) if z_lo <= p.z <= z_hi and p.y >= y_front]
    face_report["lip_band_selection"] = {"verts": len(lip_idx),
        "z_range": [round(z_lo, 4), round(z_hi, 4)], "y_front_min": round(y_front, 4),
        "flag": "APPROXIMATE band — verify the keys move the lips, not the chin/neck, on the watch"}
    def _add_key(name, deltas):
        if name in tsuyu.data.shape_keys.key_blocks:
            kb = tsuyu.data.shape_keys.key_blocks[name]
        else:
            kb = tsuyu.shape_key_add(name=name, from_mix=False)
        for i, d in deltas.items():
            kb.data[i].co = tuple(Vector(basis.data[i].co) + d)
        kb.value = 0.0
        return kb
    # Pucker: lip verts forward (+Y, the face-forward axis in the rest
    # pose per the band selection) 4 mm + together toward the midline.
    puck = {}
    for i in lip_idx:
        p = pts[i]
        puck[i] = Vector((0.0, 0.004, 0.0)) + Vector((-0.002 if p.x > 0 else 0.002, 0, 0))
    _add_key("MouthPucker", puck); face_report["built"].append("MouthPucker")
    # Press: lips together — upper lip down, lower lip up, 2 mm each.
    press = {}
    for i in lip_idx:
        p = pts[i]
        press[i] = Vector((0, 0, -0.002 if p.z > (z_lo + z_hi) / 2 else 0.002))
    _add_key("MouthPress", press); face_report["built"].append("MouthPress")
    # Shrug lower/upper: lower lip pushed up 3 mm / upper lip pushed down 3 mm.
    mid_z = (z_lo + z_hi) / 2
    shrug_lo = {i: Vector((0, 0, 0.003)) for i in lip_idx if pts[i].z <= mid_z}
    shrug_up = {i: Vector((0, 0, -0.003)) for i in lip_idx if pts[i].z > mid_z}
    _add_key("MouthShrugLower", shrug_lo); face_report["built"].append("MouthShrugLower")
    _add_key("MouthShrugUpper", shrug_up); face_report["built"].append("MouthShrugUpper")
    # Drive the new keys from the 5 measured face-frame values (max channel
    # per key), keyed on the shape action; held elsewhere (no interpolation
    # invention — the shape action keys only the 5 frames + holds).
    import csv
    face_csv = "/home/hatch/workspace/video-mocap/video471/v471_face_blendshapes.csv"
    vals = {}
    try:
        with open(face_csv) as f:
            for r in csv.DictReader(f):
                fr = int(float(r["frame"]))
                if fr in (1916, 1920, 2017, 2018, 2030) and r.get("detected") == "1":
                    vals[fr] = r
    except Exception as e:
        note("face CSV read FAILED: %s" % e)
    key_drive = {"MouthPucker": "mouthPucker", "MouthPress": "mouthPressLeft",
                 "MouthShrugLower": "mouthShrugLower", "MouthShrugUpper": "mouthShrugUpper"}
    sk = tsuyu.data.shape_keys
    if sk.animation_data is None:
        sk.animation_data_create()
    shape_action = sk.animation_data.action
    if shape_action is None:
        shape_action = bpy.data.actions.new(name="LifeFace_W1")
        sk.animation_data.action = shape_action
    for key_name, channel in key_drive.items():
        kb = sk.key_blocks.get(key_name)
        if kb is None:
            continue
        for fr, r in sorted(vals.items()):
            try:
                v = float(r.get(channel, 0) or 0)
            except ValueError:
                v = 0.0
            if channel == "mouthPressLeft":
                try:
                    v = max(v, float(r.get("mouthPressRight", 0) or 0))
                except ValueError:
                    pass
            kb.value = max(0.0, min(1.0, v))
            kb.keyframe_insert(data_path="value", frame=fr)
        # hold the last measured value at the clip end (no drift to 0)
        if vals:
            last_fr = max(vals)
            kb.value = kb.value
            kb.keyframe_insert(data_path="value", frame=CLIP_END)
    face_report["driven_frames"] = sorted(vals)
    face_report["jaw"] = "Jaw bone first (axis 0, measured 5.2 cm drop at 0.35 rad) — no JawOpen shape key built in this pass; build it only if the bone path fails the watch."
    face_report["not_built"] = ["mouthDimple (v10.1 if the watch shows the crease missing)",
        "mouthRoll/mouthLeft/Right (max <=0.218, minor)", "cheekPuff/noseSneer/jawForward (never fire in W1)"]
else:
    face_report["skipped"].append("tsuyu mesh or shape keys missing")
report["face"] = face_report
note("face keys built: %s driven frames %s" % (face_report["built"], face_report.get("driven_frames")))

# ---------------------------------------------------------------- 6. Muscle correctives (BlenRig pattern — approximation)
muscle_report = {"method": "Corrective shape keys driven by bone rotation (Blender Pose Shape Keys pattern). Sculpted approximation, NOT a sim — no free FEM muscle sim exists in Blender (research §6).",
                 "built": [], "skipped": []}
if tsuyu is not None and tsuyu.data.shape_keys:
    basis = tsuyu.data.shape_keys.key_blocks[0]
    # Parametric bulge: verts near a bone's mid-span pushed along their
    # normals by up to 3 mm, driven by that bone's bend. Region selection
    # is by proximity to the bone segment (measured from the rest pose).
    def _bone_segment_verts(bname, radius=0.15):
        # PATCH 2026-11-11: radius 0.06 found 0 verts — the blend's world
        # scale is ~2.26x (rest height 4.076 m for a ~1.8 m character), so
        # the arm/thigh surface sits ~0.10-0.15 m from the bone centerline.
        # 0.15 m catches the limb surface without reaching the other limb
        # (thighs are 0.54 m apart). Counts are logged per region.
        b = arm.data.bones.get(bname)
        if b is None:
            return []
        a, c = Vector(b.head_local), Vector(b.tail_local)
        out = []
        for i, p in enumerate([Vector(basis.data[j].co) for j in range(len(tsuyu.data.vertices))]):
            # distance point-to-segment in armature space (mesh == armature space here)
            ab = c - a
            t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
            if (p - (a + ab * t)).length < radius:
                out.append(i)
        return out
    for key_name, bone, driver_bone in (
            ("BicepBulge_L", "upper_arm.L", "forearm.L"),
            ("BicepBulge_R", "upper_arm.R", "forearm.R"),
            ("ThighBulge_L", "thigh.L", "shin.L"),
            ("ThighBulge_R", "thigh.R", "shin.R"),
            ("GluteBulge_L", "thigh.L", "thigh.L"),
            ("GluteBulge_R", "thigh.R", "thigh.R")):
        idxs = _bone_segment_verts(bone)
        if len(idxs) < 20:
            muscle_report["skipped"].append((key_name, "only %d verts near %s" % (len(idxs), bone)))
            continue
        kb = tsuyu.shape_key_add(name=key_name, from_mix=False) if key_name not in tsuyu.data.shape_keys.key_blocks else tsuyu.data.shape_keys.key_blocks[key_name]
        for i in idxs:
            n = Vector(tsuyu.data.vertices[i].normal)
            kb.data[i].co = tuple(Vector(basis.data[i].co) + n * 0.003)
        kb.value = 0.0
        # driver: key value from the driver bone's rotation (bend magnitude)
        try:
            fc = kb.driver_add("value")
            d = fc.driver; d.type = "SCRIPTED"
            d.expression = "clamp(abs(rot) / 1.2, 0, 1)"
            var = d.variables.new(); var.name = "rot"; var.type = "TRANSFORM"
            t = var.targets[0]; t.id = arm
            t.bone_target = driver_bone; t.transform_type = "ROT_X"
            t.transform_space = "LOCAL_SPACE"
            muscle_report["built"].append(key_name)
        except Exception as e:
            muscle_report["skipped"].append((key_name, "driver failed: %s" % e))
    note("muscle correctives built: %s skipped: %s" % (muscle_report["built"], muscle_report["skipped"]))
report["muscle"] = muscle_report

# ---------------------------------------------------------------- 7. Sit-up + pelvis post-bake correction (probe numbers only)
# FIXED 2026-11-08 (probe): (a) the sit-up lean goes on euler[0] (X) —
# the first version added to euler[2] (Z), which would TWIST the spine,
# not lean it (spine.001 euler is [X, 0, 0] in the bake). (b) Corrections
# are now applied PER FRAME across the clip window with cosine
# interpolation between anchors — the first version keyed ONLY the anchor
# frames, which inside the bake's dense (3,615-key) curves would have been
# 1-frame spikes, not a sit-up. (c) Pelvis correction is a FALLBACK ONLY:
# it lifts Root (the whole body, feet included) — the right fix is the v10
# bake's hip-Z signal; use this only if the bake path is abandoned, and
# check the feet do not visibly float at the tops.
corr_report = {"situp": "NOT APPLIED — probe numbers owed (no --situp-correction given)",
               "pelvis": "NOT APPLIED — probe numbers owed (no --pelvis-correction given)"}
def _interp_correction(anchors, lo, hi):
    """anchors: {frame: value}; cosine-interpolate to every frame in [lo, hi].
    Outside the anchor range the edge value holds."""
    # PATCH 2026-11-11: probe JSONs carry metadata keys (_bottoms, _tops,
    # _note, _source) — skip anything that is not an integer frame number.
    fs = sorted(int(f) for f in anchors if str(f).lstrip("-").isdigit())
    out = {}
    for fr in range(lo, hi + 1):
        if fr <= fs[0]:
            out[fr] = float(anchors[str(fs[0])] if str(fs[0]) in anchors else anchors[fs[0]])
        elif fr >= fs[-1]:
            out[fr] = float(anchors[str(fs[-1])] if str(fs[-1]) in anchors else anchors[fs[-1]])
        else:
            for a, b in zip(fs, fs[1:]):
                if a <= fr <= b:
                    va = float(anchors[str(a)] if str(a) in anchors else anchors[a])
                    vb = float(anchors[str(b)] if str(b) in anchors else anchors[b])
                    t = (fr - a) / (b - a)
                    s = 0.5 - 0.5 * math.cos(math.pi * t)
                    out[fr] = va + (vb - va) * s
                    break
    return out
# PATCH 2026-11-11 (life agent): mute the LifeBreath/LifeHeartbeat COMBINE
# strips while keying the corrections. keyframe_insert writes the EVALUATED
# value, so with the strips live the breathing delta (spine Y) would be
# baked INTO the base action and then added AGAIN by the strip at render
# (double breathing). Muted here, restored after both corrections.
_muted_strips = []
if arm.animation_data:
    for _t in arm.animation_data.nla_tracks:
        if _t.name in ("LifeBreath", "LifeHeartbeat"):
            for _s in _t.strips:
                if not _s.mute:
                    _s.mute = True
                    _muted_strips.append(_s)
    if _muted_strips:
        note("corrections: muted %d life strips during keying" % len(_muted_strips))
if SITUP_JSON and os.path.exists(SITUP_JSON):
    corr = json.load(open(SITUP_JSON))
    # corr: {bottom_frame: degrees} additive spine.001 X-lean at bottoms,
    # 0 at tops; cosine-interpolated per frame. spine.001 ONLY (spine.003
    # duplicates spine.001's curve in the bake, so keying both would double it).
    per_frame = _interp_correction(corr, CLIP_START, CLIP_END)
    if spine_bone:
        for fr in range(CLIP_START, CLIP_END + 1):
            scene.frame_set(fr)
            b = pb[spine_bone]
            b.rotation_mode = "XYZ"
            b.rotation_euler[0] += math.radians(per_frame[fr])
            b.keyframe_insert(data_path="rotation_euler", frame=fr, group=spine_bone)
        corr_report["situp"] = "applied per-frame from %s (max %.1f deg)" % (
            SITUP_JSON, max(per_frame.values()))
if PELVIS_JSON and os.path.exists(PELVIS_JSON):
    corr = json.load(open(PELVIS_JSON))
    # corr: {top_frame: dz_m} additive Root loc Z at tops, 0 at bottoms;
    # cosine-interpolated per frame. FALLBACK ONLY — see the note above.
    per_frame = _interp_correction(corr, CLIP_START, CLIP_END)
    for fr in range(CLIP_START, CLIP_END + 1):
        scene.frame_set(fr)
        b = pb["Root"]
        b.location[2] += per_frame[fr]
        b.keyframe_insert(data_path="location", frame=fr, group="Root")
    corr_report["pelvis"] = "applied per-frame from %s (max %.4f m; FALLBACK — lifts feet too)" % (
        PELVIS_JSON, max(per_frame.values()))
for _s in _muted_strips:
    _s.mute = False
report["corrections"] = corr_report
note("corrections: %s" % json.dumps(corr_report))

# ---------------------------------------------------------------- save + report
report["out_blend"] = OUT_PATH
if OUT_PATH:
    bpy.ops.wm.save_as_mainfile(filepath=OUT_PATH)
    note("saved layered blend: %s" % OUT_PATH)
with open(os.path.join(W, "life_layers_v10_report.json"), "w") as f:
    json.dump(report, f, indent=2)
print("LIFE_DONE", json.dumps({"out": OUT_PATH, "strips": list(report["nla_strips"].keys()),
                               "wiggle_live": report["wiggle"].get("live_sim_works"),
                               "face_built": report["face"].get("built")}))
