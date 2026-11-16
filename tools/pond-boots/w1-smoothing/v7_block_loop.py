        # v7: spine/chest keep their v5/v6 euler rotations, but set as FULL
        # eulers so the analytic chain below matches the posed bones
        # exactly (set_rot only touched one component and left the others
        # at their evaluated values).
        _spine_e = (bend, 0.0, -_stand_now * _total_tip)
        _chest_e = (bend, 0.0, 0.0)
        _sb = pb[mp["spine"]]
        _sb.rotation_mode = "XYZ"
        _sb.rotation_euler = _spine_e
        _cb = pb[mp["chest"]]
        _cb.rotation_mode = "XYZ"
        _cb.rotation_euler = _chest_e
        # ---- v7: analytic posed-world-rotation chain + limb aim solve ----
        # _pose_rot holds this frame's local pose rotations; the aim solve
        # reads the PARENT's posed world rotation from it (parents are
        # solved before children: upperArm before forearm, thigh before
        # shin before foot).
        _pose_rot = {}
        _pose_rot[mp["hips_loc"]] = Euler((0.0, _tip, _roll), "ZYX").to_matrix()
        _pose_rot[mp["spine"]] = Euler(_spine_e, "XYZ").to_matrix()
        _pose_rot[mp["chest"]] = Euler(_chest_e, "XYZ").to_matrix()
        _posed_cache = {}
        for _job in _LIMB_JOBS:
            _ang = _limb_ang.get(_job, {}).get(frame)
            _bn = mp[_job]
            _b = pb[_bn]
            if _ang is None:
                # Gated this frame (an endpoint unseen): hold the last
                # computed pose — never key a guessed/interpolated pose
                # as if it were seen. (W1 has zero gated limb frames.)
                _Rm = _last_pose.get(_job, Matrix.Identity(3))
            else:
                _Rm = _aim_rot(_job, _ang, _pose_rot, _posed_cache)
                _last_pose[_job] = _Rm
            _pose_rot[_bn] = _Rm
            _b.rotation_mode = "QUATERNION"
            _b.rotation_quaternion = _Rm.to_quaternion()
