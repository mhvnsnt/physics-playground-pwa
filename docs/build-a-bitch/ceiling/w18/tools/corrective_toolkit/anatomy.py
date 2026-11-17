"""Anatomy direction gate (v1.3.4) — the Mae knee fix.

Why this module exists (2026-11-17, owner-verified defect): Mae Okyra's
knee tools were built with bend sign Z/-1, which folds the shin FORWARD
— the foot ends up ~0.5 m in FRONT of the knee at 120 deg, anatomically
impossible.  Her elbow was built with Z/+1, which folds the forearm
BACKWARD, behind the back.  Both passed every numeric check because the
sign auto-detection measured only foot/wrist DISPLACEMENT (dy) along an
assumed forward, and the forward itself was 180 deg wrong:

  - The face-forward search ran on the BODY mesh only.  Mae's body mesh
    has no nose (the face is a separate mesh); its farthest midline vert
    is the BACK OF THE SKULL at +Y (0.138 m from the head joint), while
    the real nose sits on the face mesh at -Y (0.163 m).  Forward was
    picked as +Y; the true forward is -Y.
  - The +Y rotation that followed was sign-inverted (rotate by -ang
    instead of +ang), leaving a further 26 deg error.
  - The sign probe then picked the largest |dy| in the "backward"
    direction — which was the true FORWARD fold.  A 120 deg fold in the
    wrong direction still measures as a 120 deg fold.

The rule this module enforces (ANATOMY DIRECTION GATE, binding on every
joint on every model): knee = shin folds backward, heel toward the
buttocks; elbow = forearm folds forward, toward the chest.  Verified by
MEASUREMENT against the model's own anatomy, never by displacement
magnitude alone:

  - Forward is measured from the FEET (the toe is definitionally
    forward: the foot vert farthest from the ankle in the horizontal
    plane), cross-checked against the head/nose search over the body
    mesh AND any face meshes.  If the two disagree by > 90 deg, the
    feet win and the mismatch is logged loudly.
  - ``detect_bend_sign`` selects the sign whose full-bend pose passes
    the anatomy gate (knee: foot/end behind the joint centre along
    forward; elbow: wrist forward of the joint centre along forward).
    A sign that fails the gate is REJECTED even if it has the largest
    displacement.  If no sign passes, the build is BLOCKED — it never
    silently ships a backwards joint.
  - ``validate_bend_sign`` re-checks any preset sign the same way, so
    a wrong preset fails validation instead of sailing through (the old
    validators only checked that the sign was +/-1).

All positions are in mesh object space (the toolkit's working space);
``forward`` is a horizontal unit vector in that space.  The caller's
model must be in its bind pose with shape keys zeroed before calling
these functions (the W17 driver does both before the joint loop).
"""

import math

import bpy
from mathutils import Vector

from . import corrective_keys as ck

TOOL_NAME = "anatomy"
ADDON_LABEL = "W18 Anatomy Direction Gate (v1.3.4)"

# Floor (m) for a displacement to count as a real fold direction.
# Same floor the old dy probe used (0.03 m), kept so the trial tables
# stay comparable with the W17 run logs.
DIRECTION_FLOOR_M = 0.03
# Gate margin (m): the end must clear the joint centre by at least this
# much along forward at full bend.  Small on purpose — the fold moves
# the end by hundreds of mm; the margin only rejects noise.
GATE_MARGIN_M = 0.01


def _horizontal(v):
    return Vector((v.x, v.y, 0.0))


def measure_forward_from_foot(mesh_obj, arm_obj, end_bone, space="mesh"):
    """Measure the character's forward from the FOOT (toe direction).

    ``end_bone`` is the joint's end bone (e.g. ``c_leg_twist.l`` for the
    knee); its head is the ankle reference.  The toe is the mesh vert
    farthest from the ankle in the horizontal plane among verts at or
    below ankle height near the ankle — the toe is definitionally
    forward, and the ankle-to-toe distance (~a foot length) dwarfs the
    ankle-to-heel distance, so the farthest vert IS the toe, never the
    heel.  Uses depsgraph-evaluated positions (current pose).

    ``space`` is ``"mesh"`` (the toolkit's working space; rotation
    invariant — what :func:`detect_bend_sign` needs) or ``"world"``
    (what a driver needs before rotating the model so forward becomes
    +Y).  Returns ``(forward, report)``: forward is a horizontal unit
    Vector in the requested space; report carries the toe/ankle
    positions, distances and candidate count.  Raises ValueError if no
    foot is found.
    """
    if space == "mesh":
        ankle = ck.bone_mesh_head(mesh_obj, arm_obj, end_bone)
        pos = ck.evaluated_positions(mesh_obj)
    elif space == "world":
        ankle = ck.bone_world_head(arm_obj, end_bone)
        pos = [mesh_obj.matrix_world @ p
               for p in ck.evaluated_positions(mesh_obj)]
    else:
        raise ValueError("space must be 'mesh'/'world', got %r" % space)
    cands = []
    for p in pos:
        if p.z > ankle.z + 0.05:
            continue  # foot verts live at/below ankle height
        dh = math.hypot(p.x - ankle.x, p.y - ankle.y)
        if dh > 0.30:
            continue  # the other foot / far geometry
        cands.append((dh, p))
    if not cands:
        raise ValueError("measure_forward_from_foot: no foot verts near "
                         "ankle %r (bone %r)" % (tuple(ankle), end_bone))
    dh, toe = max(cands, key=lambda t: t[0])
    if dh < 0.03:
        raise ValueError("measure_forward_from_foot: toe-ankle distance "
                         "%.4f m is too small — no foot found" % dh)
    fwd = _horizontal(toe - ankle)
    fwd.normalize()
    report = {
        "source": "foot",
        "space": space,
        "ankle": [round(v, 4) for v in ankle],
        "toe": [round(v, 4) for v in toe],
        "toe_ankle_horizontal_m": round(dh, 4),
        "candidate_verts": len(cands),
        "forward": [round(v, 4) for v in fwd],
    }
    return fwd, report


def measure_forward_from_head(mesh_obj, arm_obj, face_meshes=(),
                              space="mesh"):
    """Measure forward from the HEAD (nose-tip search, cross-check only).

    The farthest midline vert from the head-bone head, within a head
    height band — the nose.  Searches the body mesh AND every face mesh
    given (Mae's nose lives on the face mesh, not the body mesh; the
    body-only search finds the back of the skull instead — the exact
    2026-11-17 failure).  ``space`` is ``"mesh"`` or ``"world"`` (see
    :func:`measure_forward_from_foot`).  Returns ``(forward, report)``;
    raises ValueError if no head bone / no midline verts are found.
    """
    head_bone = None
    for cand in ("Head", "head", "head.x", "c_head.x", "DEF-spine.006",
                 "DEF-head"):
        if cand in arm_obj.data.bones:
            head_bone = arm_obj.data.bones[cand]
            break
    if head_bone is None:
        raise ValueError("measure_forward_from_head: no head bone found")
    hb = arm_obj.matrix_world @ head_bone.head_local
    meshes = [mesh_obj] + list(face_meshes or ())
    best = None  # (dist, point_world, mesh_name)
    for m in meshes:
        mw = m.matrix_world
        for v in m.data.vertices:
            w = mw @ v.co
            if not (hb.z - 0.02 <= w.z <= hb.z + 0.20):
                continue
            if abs(w.x - hb.x) > 0.05:  # midline strip
                continue
            d = math.hypot(w.x - hb.x, w.y - hb.y)
            if best is None or d > best[0]:
                best = (d, Vector((w.x, w.y, 0.0)), m.name)
    if best is None:
        raise ValueError("measure_forward_from_head: no midline verts in "
                         "the head band")
    d, pt, mesh_name = best
    fwd_world = _horizontal(pt - Vector((hb.x, hb.y, 0.0)))
    if fwd_world.length < 1e-6:
        raise ValueError("measure_forward_from_head: degenerate nose "
                         "direction")
    fwd_world.normalize()
    if space == "world":
        fwd = fwd_world
    elif space == "mesh":
        fwd = (mesh_obj.matrix_world.inverted().to_3x3() @ fwd_world)
        fwd.z = 0.0
        fwd.normalize()
    else:
        raise ValueError("space must be 'mesh'/'world', got %r" % space)
    report = {
        "source": "head",
        "space": space,
        "head_bone": head_bone.name,
        "nose_mesh": mesh_name,
        "nose_world": [round(v, 4) for v in pt],
        "nose_distance_m": round(d, 4),
        "forward": [round(v, 4) for v in fwd],
    }
    return fwd, report


def measure_forward(mesh_obj, arm_obj, end_bone, face_meshes=(),
                    space="mesh"):
    """Measure forward from feet, cross-checked against the head.

    Returns ``(forward, report)`` in the requested ``space``.  The foot
    measurement is authoritative: if the head search disagrees with it
    by more than 90 deg, the feet win, ``report["forward_mismatch"]``
    is True and the disagreement is recorded — that mismatch is the
    2026-11-17 failure mode, and it must never pass silently again.
    """
    foot_fwd, foot_rep = measure_forward_from_foot(mesh_obj, arm_obj,
                                                   end_bone, space)
    report = {"foot": foot_rep, "forward_mismatch": False,
              "forward_source": "foot"}
    try:
        head_fwd, head_rep = measure_forward_from_head(mesh_obj, arm_obj,
                                                       face_meshes, space)
        report["head"] = head_rep
        agree_deg = math.degrees(foot_fwd.angle(head_fwd))
        report["head_foot_agreement_deg"] = round(agree_deg, 2)
        if agree_deg > 90.0:
            report["forward_mismatch"] = True
            report["forward_note"] = (
                "head search disagrees with feet by %.1f deg — trusting "
                "feet (nose is likely on a mesh the head search did not "
                "cover, or the body mesh has no nose)" % agree_deg)
    except ValueError as exc:
        report["head"] = {"error": str(exc)}
    report["forward"] = [round(v, 4) for v in foot_fwd]
    return foot_fwd, report


def anatomy_gate(mesh_obj, arm_obj, joint_bone, end_bone, axis, sign,
                 joint_kind, full_bend_deg, forward):
    """Gate one (axis, sign) at full bend against anatomy.

    Poses ``joint_bone`` to ``sign * full_bend_deg`` on ``axis`` and
    checks the end's position against the joint centre along
    ``forward`` (horizontal unit Vector, mesh space):

      knee  — the end must end up BEHIND the joint centre
              (``end_along < -GATE_MARGIN_M``) and must have moved
              backward from rest (``disp_along < -DIRECTION_FLOOR_M``).
      elbow — the end must end up FORWARD of the joint centre
              (``end_along > GATE_MARGIN_M``) and must have moved
              forward from rest (``disp_along > DIRECTION_FLOOR_M``).

    Returns ``(passed, report)`` with every measured number.  The pose
    is always restored.  Displacement is the primary test (it works
    from any rest pose); the end-vs-centre position is reported
    alongside it and must agree.
    """
    if joint_kind not in ("knee", "elbow"):
        raise ValueError("joint_kind must be 'knee'/'elbow', got %r"
                         % joint_kind)
    joint_c = ck.bone_mesh_head(mesh_obj, arm_obj, joint_bone)
    rest_end = ck.bone_mesh_head(mesh_obj, arm_obj, end_bone)
    saved = ck.pose_joint(arm_obj, joint_bone, axis, sign * full_bend_deg)
    try:
        bent_end = ck.bone_mesh_head(mesh_obj, arm_obj, end_bone)
    finally:
        ck._restore_pose(arm_obj, saved)
    disp = bent_end - rest_end
    disp_along = disp.dot(forward)
    end_along = (bent_end - joint_c).dot(forward)
    if joint_kind == "knee":
        # Shin folds backward: heel behind the knee, end moved backward.
        passed = (disp_along < -DIRECTION_FLOOR_M
                  and end_along < -GATE_MARGIN_M)
        want = "end behind joint centre (disp_along < -0.03, end_along < -0.01)"
    else:
        # Forearm folds forward: wrist toward the chest.
        passed = (disp_along > DIRECTION_FLOOR_M
                  and end_along > GATE_MARGIN_M)
        want = "end forward of joint centre (disp_along > 0.03, end_along > 0.01)"
    report = {
        "joint": joint_kind,
        "joint_bone": joint_bone,
        "end_bone": end_bone,
        "axis": axis,
        "sign": sign,
        "full_bend_deg": full_bend_deg,
        "disp_along_forward_m": round(disp_along, 4),
        "end_vs_centre_along_forward_m": round(end_along, 4),
        "want": want,
        "passed": bool(passed),
    }
    return bool(passed), report


def detect_bend_sign(mesh_obj, arm_obj, joint_bone, end_bone, joint_kind,
                     full_bend_deg, forward, axes=("X", "Y", "Z")):
    """Anatomy-gated bend-sign detection (replaces displacement-only).

    Poses the joint +/-90 deg on each candidate axis, measures the end
    displacement ALONG THE MEASURED FORWARD (never an assumed world
    axis), and picks the axis with the largest travel in the
    anatomically-correct direction (knee: backward; elbow: forward).
    The winner must then pass :func:`anatomy_gate` at full bend; if it
    fails, the opposite sign on the same axis is tried; if that fails
    too the detection is BLOCKED (ValueError) — a backwards joint is
    never silently selected, whatever the displacement table says.

    Returns ``(axis, sign, report)`` where report carries the full
    trial table (same ``"X+90"`` keys as the W17 run logs), the gate
    results, and ``sign_flipped_by_gate`` when the gate overruled the
    displacement winner.
    """
    if joint_kind not in ("knee", "elbow"):
        raise ValueError("joint_kind must be 'knee'/'elbow', got %r"
                         % joint_kind)
    want_backward = (joint_kind == "knee")
    base = ck.bone_mesh_head(mesh_obj, arm_obj, end_bone)
    saved = ck._snapshot_pose(arm_obj, [joint_bone])
    pb = arm_obj.pose.bones[joint_bone]
    pb.rotation_mode = "XYZ"
    best = (None, None, 0.0)
    trials = {}
    try:
        for axis in axes:
            for s in (-1, +1):
                rot = [0.0, 0.0, 0.0]
                rot["XYZ".index(axis)] = math.radians(s * 90.0)
                pb.rotation_euler = tuple(rot)
                ck._update()
                d = (ck.bone_mesh_head(mesh_obj, arm_obj, end_bone)
                     - base).dot(forward)
                trials["%s%+d" % (axis, s * 90)] = round(d, 4)
                ok_dir = (d < -DIRECTION_FLOOR_M if want_backward
                          else d > DIRECTION_FLOOR_M)
                if ok_dir and abs(d) > abs(best[2]):
                    best = (axis, s, round(d, 4))
    finally:
        ck._restore_pose(arm_obj, saved)
    if best[0] is None:
        raise ValueError(
            "detect_bend_sign: no +/-90 deg response in the anatomical "
            "direction for %s %s (end %s, need |disp along forward| "
            "> 0.03 m); trials=%s" % (joint_kind, joint_bone, end_bone,
                                      trials))
    axis, sign, disp = best
    passed, gate_rep = anatomy_gate(mesh_obj, arm_obj, joint_bone,
                                    end_bone, axis, sign, joint_kind,
                                    full_bend_deg, forward)
    flipped = False
    if not passed:
        # The displacement winner fails the anatomy gate — try the
        # opposite sign on the same axis before giving up.
        passed2, gate_rep2 = anatomy_gate(mesh_obj, arm_obj, joint_bone,
                                          end_bone, axis, -sign, joint_kind,
                                          full_bend_deg, forward)
        if passed2:
            sign = -sign
            gate_rep = gate_rep2
            passed = True
            flipped = True
    report = {
        "joint": joint_kind,
        "joint_bone": joint_bone,
        "end_bone": end_bone,
        "trials_disp_along_forward_m": trials,
        "axis": axis,
        "sign": sign,
        "sign_disp_along_forward_m": disp,
        "gate": gate_rep,
        "sign_flipped_by_gate": flipped,
        "passed": bool(passed),
    }
    if not passed:
        raise ValueError(
            "detect_bend_sign BLOCKED: neither sign on axis %s passes "
            "the anatomy gate for %s %s at %d deg; trials=%s gate=%s"
            % (axis, joint_kind, joint_bone, full_bend_deg, trials,
               gate_rep))
    return axis, sign, report


def validate_bend_sign(mesh_obj, arm_obj, joint_bone, end_bone, axis,
                       sign, joint_kind, full_bend_deg, forward):
    """Validate a preset (axis, sign) against anatomy.

    Runs :func:`anatomy_gate` at full bend.  Returns ``(passed,
    report)``.  A preset sign that folds the joint the wrong way FAILS
    here — the old validators only checked that the sign was +/-1, so
    Mae's backwards knee and elbow presets sailed through.  Use this
    before trusting any preset's bend sign.
    """
    if sign not in (1, -1, 1.0, -1.0):
        return False, {"error": "bend_sign must be +1/-1, got %r" % sign}
    passed, gate_rep = anatomy_gate(mesh_obj, arm_obj, joint_bone,
                                    end_bone, axis, int(sign), joint_kind,
                                    full_bend_deg, forward)
    report = {"joint": joint_kind, "joint_bone": joint_bone,
              "end_bone": end_bone, "axis": axis, "sign": int(sign),
              "gate": gate_rep, "passed": bool(passed)}
    return bool(passed), report
