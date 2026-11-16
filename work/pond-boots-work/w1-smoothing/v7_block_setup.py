    # ---- v7: limb aim-solve setup (rest-local rotations, hinge signs) ----
    # rest_local[bone] = parent rest world rot^-1 @ bone rest world rot
    # (the rotation the pose must be composed with). hinge_sign[job] =
    # the sign of the bone's swing-axis (lax) rest world direction along
    # the camera axis Y — the aim solve pins the swing axis to that
    # world direction, so the limb bends in the image plane. Feet: the
    # foot's local X is (1,0,0) at rest (dot with Y ~ 0), so the sign
    # is forced +1 — that puts the sole (local +Z) facing DOWN when the
    # foot points forward (+X, flat on the floor); -1 would put the sole
    # facing UP.
    _rest_local = {}
    _rest_local_inv = {}
    _bone_parent = {}
    for _b in arm.data.bones:
        _bone_parent[_b.name] = _b.parent.name if _b.parent else None
        _Rb = _b.matrix_local.to_3x3()
        if _b.parent is not None:
            _Rp = _b.parent.matrix_local.to_3x3()
            _rest_local[_b.name] = _Rp.inverted() @ _Rb
        else:
            _rest_local[_b.name] = _Rb
        _rest_local_inv[_b.name] = _rest_local[_b.name].inverted()
    _hinge_sign = {}
    for _job in _LIMB_JOBS:
        _bn = mp[_job]
        _Rb = arm.data.bones[_bn].matrix_local.to_3x3()
        _ax = Vector((1.0, 0.0, 0.0)) if lax[_job] == 0 else (
            Vector((0.0, 1.0, 0.0)) if lax[_job] == 1 else
            Vector((0.0, 0.0, 1.0)))
        _d = _Rb @ _ax
        _hinge_sign[_job] = 1 if _d[1] >= 0 else -1
        if _job.startswith("foot"):
            _hinge_sign[_job] = 1
    print("HINGE_SIGN: %s" % json.dumps(_hinge_sign))
    _last_pose = {}

    def _posed_world_rot(_name, _pose_rot, _posed_cache):
        # Posed world rotation of a bone: recurse up the parent chain.
        # _pose_rot holds this frame's local pose rotations (Root, spine,
        # chest, and limb bones as they are solved); unkeyed bones are
        # identity. Memoised per frame.
        if _name is None:
            return Matrix.Identity(3)
        if _name in _posed_cache:
            return _posed_cache[_name]
        _R = (_posed_world_rot(_bone_parent[_name], _pose_rot, _posed_cache)
              @ _rest_local[_name]
              @ _pose_rot.get(_name, Matrix.Identity(3)))
        _posed_cache[_name] = _R
        return _R

    def _aim_rot(_job, _ang, _pose_rot, _posed_cache):
        # Local (pose) rotation that aims the bone's long axis (local Y)
        # at the source segment direction in the image plane, with the
        # bone's swing axis (lax) pinned to the camera axis (world Y).
        # _ang = absolute image-plane angle (radians); world direction
        # is (sin, 0, -cos): image x -> world X, image y (down) -> -Z.
        _dt = Vector((math.sin(_ang), 0.0, -math.cos(_ang)))
        _bn = mp[_job]
        _Rp = _posed_world_rot(_bone_parent[_bn], _pose_rot, _posed_cache)
        _Yw = Vector((0.0, 1.0, 0.0))
        _s = _hinge_sign[_job]
        if lax[_job] == 2:      # swing axis is local Z
            _zcol = _s * _Yw
            _xcol = _dt.cross(_zcol)
            _xcol.normalize()
            _zcol = _xcol.cross(_dt)
            _zcol.normalize()
            _ycol = _dt
        elif lax[_job] == 0:    # swing axis is local X
            _xcol = _s * _Yw
            _zcol = _xcol.cross(_dt)
            _zcol.normalize()
            _xcol = _dt.cross(_zcol)
            _xcol.normalize()
            _ycol = _dt
        else:
            raise SystemExit("v7: lax==1 unsupported for %s" % _job)
        _Rb = Matrix((_xcol, _ycol, _zcol)).transposed()
        return _rest_local_inv[_bn] @ _Rp.inverted() @ _Rb
