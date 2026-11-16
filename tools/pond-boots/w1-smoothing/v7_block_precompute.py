    # v7 FIX 2026-11-07 (471 W1: the v6 roll broke the legs/arms).
    # The v5/v6 limb keying is a SINGLE-AXIS euler swing about the bone's
    # local swing axis (lax). That works only while the swing axis points
    # along the camera axis (world Y) — true in the un-rolled rest pose.
    # The v6 Root roll (+90 deg about the body's long axis) rotates the
    # parent, so the thigh's local Z (the swing axis) now points into the
    # image plane instead of along the camera axis, and the same swing
    # value throws the thigh OUT of the image plane (away from the
    # camera, down — v6 f1985 thigh.L (0.421, 0.867, -0.267) vs source
    # (0.87, 0, 0.49)). No single-axis swing about a parent-fixed axis
    # can fix this: the target direction in parent space sits nearly
    # ALONG the hinge axis, so no swing about it can ever reach it (the
    # axis-swap idea fails too — the thigh's local X after the roll is
    # (0.45, 0.74, -0.50), not the camera axis).
    # v7 keys each limb bone as a QUATERNION built from its ABSOLUTE
    # target direction in the image plane: the bone's long axis (local Y)
    # is aimed at the source segment direction, and its swing axis (lax)
    # is pinned to the camera axis (world Y, same sign as at rest), so
    # the limb bends in the image plane whatever the parent's roll is.
    # At roll=0 this reduces EXACTLY to the v5 swing (same long-axis
    # target, same hinge axis — the rest-local chain telescopes to the
    # bone's rest world rotation, and the Root tip about Y preserves Y),
    # so standing clips (stand=1) are unchanged. The feet are keyed too
    # (v6 never keyed them — they dangled at rest): ankle->foot_index.
    # The absolute segment-angle series is unwrapped + median-3 filtered
    # (0.15 rad, same threshold as the v5 SWING_FILTER) because a
    # single-frame tracker spike in a joint position would spike the
    # bone direction. The old _unwrapped_dev/_bend/_pelvis_img machinery
    # is deleted — the aim solve uses absolute directions, not
    # torso-relative deviations or relative bends.
    _LIMB_JOBS = ("upperArm_L", "upperArm_R", "lowerArm_L", "lowerArm_R",
                  "upperLeg_L", "upperLeg_R", "lowerLeg_L", "lowerLeg_R",
                  "foot_L", "foot_R")
    _limb_seg = {"upperArm_L": ("l_shoulder", "l_elbow"),
                 "upperArm_R": ("r_shoulder", "r_elbow"),
                 "lowerArm_L": ("l_elbow", "l_wrist"),
                 "lowerArm_R": ("r_elbow", "r_wrist"),
                 "upperLeg_L": ("l_hip", "l_knee"),
                 "upperLeg_R": ("r_hip", "r_knee"),
                 "lowerLeg_L": ("l_knee", "l_ankle"),
                 "lowerLeg_R": ("r_knee", "r_ankle"),
                 "foot_L": ("l_ankle", "l_foot"),
                 "foot_R": ("r_ankle", "r_foot")}
    _limb_ang = {}
    for _job, (_x, _y) in _limb_seg.items():
        _vals = []
        _frames = []
        for _r in rows:
            try:
                if float(_r[_x + "_v"]) < 0.5 or float(_r[_y + "_v"]) < 0.5:
                    continue
                _vals.append(seg_angle((float(_r[_x + "_x"]), float(_r[_x + "_y"])),
                                       (float(_r[_y + "_x"]), float(_r[_y + "_y"]))))
                _frames.append(int(float(_r["frame"])) + 1)
            except (TypeError, ValueError):
                continue
        if _vals:
            _uw = _unwrap(_vals)
            _filt = list(_uw)
            _nfix = 0
            for _i in range(1, len(_uw) - 1):
                _m = sorted((_uw[_i - 1], _uw[_i], _uw[_i + 1]))[1]
                if abs(_wrap_pi(_uw[_i] - _m)) > 0.15:
                    _filt[_i] = _m
                    _nfix += 1
            if _nfix:
                print("LIMB_ANGLE_FILTER %s: %d/%d frames median-filtered"
                      % (_job, _nfix, len(_uw)))
            _limb_ang[_job] = {f: v for f, v in zip(_frames, _filt)}
