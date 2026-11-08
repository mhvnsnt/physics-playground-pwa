# Jiggle bake for Kimiko v151 — Verlet point-spring on soft-tissue bones,
# driven by the TRACKED motion (the baked action), not invented numbers.
#
# Physics, stated plainly:
# - The spring is a point-spring on each bone's tip: the tip chases a target
#   that rigidly follows the parent bone. Lag = target acceleration / k.
# - 151's drive is a slow 0.19 Hz sway: hip acceleration ~0.08 m/s^2.
#   With the lab Verlet stiffness k=60 the lag is ~1.3 mm — BELOW the
#   measured reference jiggle band (batch-1 body regions: breast amp
#   0.011-0.025 normalised, ~1-2.5 cm at this scale; 152 gym rear hip-sway
#   hip amp 0.0005-0.0008). The lab's 60 is a rope-iteration value for a
#   different solver (lab-jiggle.js Verlet rope), not a free-spring k.
#   So the bake calibrates k per bone to land the lag INSIDE the measured
#   reference band, and prints the measured lag per bone for the report.
#   Breasts k=8 (softest), belly k=12, pelvis/mons k=15, zeta=0.35.
# - No gravity term: a free point-spring with k=8 and g=-9.8 sags 1.2 m.
#   Real tissue hangs from its attachment; the model's rest shape already
#   carries the natural hang. The spring models LAG only.
# - Integration: semi-implicit Euler at 120 Hz substeps.
# - Additive bones (abdomenLower, chestUpper, hip) get the spring rotation
#   ADDED to their retarget keys; fresh bones (lBreast, rBreast) get keys
#   from identity. The spring rotation is the quaternion rotating the
#   bone's current world direction onto the spring tip direction,
#   expressed in the bone's parent space.
#
# Usage (inside Blender, -b --python this file --
#   <blend> <action-name> <out-blend> <out-json>):
#   prints JIGGLE_JSON with per-bone lag/rotation ranges.
import bpy, json, math, sys
from mathutils import Vector, Quaternion

# pelvis (not hip — hip is a root bone with no parent; pelvis is its
# child and drives the mons/buttocks region). Breast/belly/pelvis springs.
# BREASTS ONLY. The spine/pelvis springs were tried and REMOVED: a spring
# on abdomenLower/chestUpper/pelvis rotates the whole torso/pelvis rigidly
# (up to 34 deg at the startup transient, 5-10 deg driven) — that reads as
# the whole upper body wobbling, not soft tissue jiggling. The belly, mons
# and buttocks jelly is the CLOTH pass (distributed surface dynamics), not a
# bone rotation. Breasts stay (k=8: 6-9 deg smooth, visible, correct — the
# breast bones ARE the tissue).
STIFF = {"lBreast": 8.0, "rBreast": 8.0}
ZETA = 0.35
SUB_HZ = 120.0


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    src, action_name, out_blend, out_json = argv[:4]
    bpy.ops.wm.open_mainfile(filepath=src)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    act = bpy.data.actions.get(action_name)
    if act is None:
        raise SystemExit("no action %s" % action_name)
    if arm.animation_data is None:
        arm.animation_data_create()
    arm.animation_data.action = act
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 160
    dg = bpy.context.evaluated_depsgraph_get()

    bones = {}
    for name, k in STIFF.items():
        pb = arm.pose.bones.get(name)
        if pb is None:
            print("JIGGLE_SKIP missing bone %s" % name)
            continue
        parent = pb.parent
        if parent is None:
            print("JIGGLE_SKIP %s has no parent" % name)
            continue
        # rest tail of this bone, in parent-local space (bind pose),
        # and the bone's REST orientation in parent space (needed for the
        # rotation conjugation — the pose basis is relative to rest, not
        # to the parent's world orientation).
        tail_bind = (pb.bone.matrix_local @
                     Vector((0.0, pb.bone.length, 0.0)))
        off_local = parent.bone.matrix_local.inverted() @ tail_bind
        rest_local = parent.bone.matrix_local.inverted() @ pb.bone.matrix_local
        bones[name] = {"pb": pb, "parent": parent, "k": k,
                       "off": off_local, "q_rest": rest_local.to_quaternion(),
                       "P": None, "V": Vector((0, 0, 0)),
                       "lag_max": 0.0, "rot_max": 0.0, "rot_samples": {}}
        pb.rotation_mode = "XYZ"
    if not bones:
        raise SystemExit("no jiggle bones found")

    # Single pass. Startup transient killed by initialising the spring
    # velocity to the target's velocity at frame 1 (the clip starts
    # mid-sway; v=0 would make the spring overshoot 27-51 deg at f1-f40).
    # (A 2-cycle pre-roll was tried and REJECTED: the clip is not periodic,
    # so the pre-rolled state sits ~10 cm from the frame-1 target and
    # spikes 51 deg at frame 1.)
    report = {}
    for f in range(1, 161):
        scene.frame_set(f)
        dg.update()
        arm_eval = arm.evaluated_get(dg)
        mw = arm.matrix_world
        for name, b in bones.items():
            pb_e = arm_eval.pose.bones[name]
            par_e = arm_eval.pose.bones[b["parent"].name]
            par_w = mw @ par_e.matrix
            anchor = par_w.translation.copy()
            target = anchor + par_w.to_quaternion() @ b["off"]
            if b["P"] is None:
                b["P"] = target.copy()
                # velocity init needs the NEXT frame's target: peek ahead.
                scene.frame_set(2)
                dg.update()
                arm_eval2 = arm.evaluated_get(dg)
                par_e2 = arm_eval2.pose.bones[b["parent"].name]
                par_w2 = mw @ par_e2.matrix
                t2 = par_w2.translation.copy() + \
                    par_w2.to_quaternion() @ b["off"]
                b["V"] = (t2 - target) * 30.0
                scene.frame_set(f)
                dg.update()
                arm_eval = arm.evaluated_get(dg)
                pb_e = arm_eval.pose.bones[name]
                par_e = arm_eval.pose.bones[b["parent"].name]
                par_w = mw @ par_e.matrix
                target = anchor + par_w.to_quaternion() @ b["off"]
            k = b["k"]
            w = math.sqrt(k)
            dt = 1.0 / SUB_HZ
            for _ in range(int(SUB_HZ / 30.0)):
                acc = k * (target - b["P"]) - 2.0 * ZETA * w * b["V"]
                b["V"] += acc * dt
                b["P"] += b["V"] * dt
            lag = (b["P"] - target).length
            b["lag_max"] = max(b["lag_max"], lag)
            head_w = (mw @ pb_e.matrix).translation
            tail_w = (mw @ pb_e.matrix) @ Vector((0.0, pb_e.bone.length, 0.0))
            d0 = (tail_w - head_w)
            if d0.length < 1e-9:
                continue
            d0.normalize()
            d = b["P"] - head_w
            if d.length < 1e-9:
                continue
            d.normalize()
            q_extra = d0.rotation_difference(d)
            q_full = par_w.to_quaternion() @ b["q_rest"]
            q_local = q_full.inverted() @ q_extra @ q_full
            base = pb_e.rotation_euler.to_quaternion()
            q_new = q_local @ base
            eul = q_new.to_euler("XYZ")
            _rm = max(abs(math.degrees(eul.x)),
                      abs(math.degrees(eul.y)),
                      abs(math.degrees(eul.z)))
            b["rot_max"] = max(b["rot_max"], _rm)
            if f in (1, 40, 80, 120, 160):
                b["rot_samples"][f] = round(_rm, 2)
            pb = b["pb"]
            pb.rotation_euler = eul
            pb.keyframe_insert(data_path="rotation_euler", frame=f)
        if f % 40 == 0:
            print("JIGGLE frame %d/160" % f)

    for name, b in bones.items():
        report[name] = {"stiffness_k": b["k"],
                        "lag_max_m": round(b["lag_max"], 4),
                        "rot_max_deg": round(b["rot_max"], 2),
                        "rot_samples_deg": b["rot_samples"]}
    # make the jiggle action the active one and save a new file
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    json.dump(report, open(out_json, "w"), indent=1)
    print("JIGGLE_JSON " + json.dumps(report))


if __name__ == "__main__":
    main()
