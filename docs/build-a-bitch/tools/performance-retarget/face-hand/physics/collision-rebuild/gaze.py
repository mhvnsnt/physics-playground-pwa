#!/usr/bin/env python3
"""gaze.py — per-eye gaze drive fix + gaze error metric (section 3).

Root cause (checkpoint-verified): eyeLook blendshapes WERE tracked and ARE
in the render channels, but the harness drivers cap each eyeLook component
at +/-0.30 rad and apply opposing components simultaneously (Up+Down,
In+Out co-activation), so the delivered gaze reads near-center.

Fix (performance data only; the harness/driver lineage is NOT modified):
  1. From the tracked bs, derive per-eye NET gaze components:
       pitch = eyeLookUp - eyeLookDown, yaw = eyeLookOut - eyeLookIn
  2. Zero the eyeLook* channels (they would double-drive) and add signed
     extension channels txEyeYawL/R, txEyePitchL/R solved per frame so the
     resulting per-eye rotation matches the intended PHYSICAL gaze angle:
       the rig's own pure response is 0.30 rad per unit blendshape, so the
       intended eye rotation = 0.30 * net_component (same convention the
       drivers use, minus the cancellation and the per-component cap).
     Extension-channel gains (defined in the driver specification below,
     and to be added to the harness with THESE EXACT semantics):
       txEyePitchL: RX(eyeL, -w)   (positive w = look up, matches Up sign)
       txEyePitchR: RX(eyeR, -w)
       txEyeYawL:   RY(eyeL, +w)   (positive w = look out, matches Out-L)
       txEyeYawR:   RY(eyeR, -w)   (positive w = look out, matches Out-R)
     With w_tx = 0.30 * net, the composed rotation equals the intended one.
  3. Iris-centroid validation: rigmodel-pose the frame, skin prim 13
     (Irises), measure each iris centroid in HEAD frame; compare the gaze
     DIRECTION (eye joint -> iris centroid, unit) before/after vs the
     intended direction (rest direction rotated by the intended per-eye
     pitch/yaw). Metric = angular error in degrees, per eye, per frame.

Pupils: tracked.json flm carries NO iris landmarks (keys are eye corners,
lids, mouth, chin — no 468-477), so no dilation signal exists in the
tracking. Re-tracking reel.mp4 with iris points would give iris CENTROIDS
(gaze) but pupil DIAMETER from a 720p selfie reel is not a reliable
measurement — dilation is therefore DROPPED with reason (see audit), never
invented.
"""
import json, sys
import numpy as np

W = '/home/hatch/workspace/_mouth-tongue-physics-20261109/work'
sys.path.insert(0, W + '/src2')
import rigmodel, colliders
import pass5  # skin_mats + posed_prim machinery (validated evaluator)

EYE_KEYS = ('eyeLookUpLeft', 'eyeLookDownLeft', 'eyeLookInLeft', 'eyeLookOutLeft',
            'eyeLookUpRight', 'eyeLookDownRight', 'eyeLookInRight', 'eyeLookOutRight')
GAIN = 0.30  # rad per unit blendshape in the harness eye drivers


def net_gaze(ch):
    """Per-eye net (pitch_up, yaw_out) in blendshape units."""
    pl = ch.get('eyeLookUpLeft', 0.0) - ch.get('eyeLookDownLeft', 0.0)
    pr = ch.get('eyeLookUpRight', 0.0) - ch.get('eyeLookDownRight', 0.0)
    yl = ch.get('eyeLookOutLeft', 0.0) - ch.get('eyeLookInLeft', 0.0)
    yr = ch.get('eyeLookOutRight', 0.0) - ch.get('eyeLookInRight', 0.0)
    return (pl, yl), (pr, yr)


# The iris disc sits ~6 mm from the eye-bone origin, so measured gaze
# ROTATION of the iris centroid under-reports bone rotation (pure-channel
# response at f110: pitch 17.17 deg per 0.30 rad = 0.982 efficiency; yaw
# only 2.00 deg per 0.30 rad = 0.116 efficiency — the eye bones' local Y
# axis is nearly aligned with the gaze axis on this rig, so yaw motion is
# mostly iris spin). The gaze METRIC and the fix therefore work in
# CENTROID space: target centroid displacement = the displacement the
# UNCAPPED, non-cancelling driver response would produce, computed from
# the rig's own calibrated pure-channel response vectors.
def apply_gaze_fix(frame):
    """Zero eyeLook*, write txEye* extension channels. The extension value
    is in BONE-RADIANS computed through the calibrated response: for pitch
    the centroid response efficiency is ~0.98, for yaw ~0.116, so the yaw
    extension must be ~8.6x the nominal 0.30*net to move the iris
    centroid by the intended amount. Per-eye, per-frame values are solved
    by the runner (solve_gaze.py) against measured centroid targets; this
    function applies an analytic first estimate."""
    fr = frame
    ch = fr.setdefault('ch', {})
    (pl, yl), (pr, yr) = net_gaze(ch)
    old = {k: ch.pop(k, 0.0) for k in EYE_KEYS}
    ch['txEyePitchL'] = round(GAIN * pl / PITCH_EFF, 5)
    ch['txEyeYawL'] = round(GAIN * yl / YAW_EFF, 5)
    ch['txEyePitchR'] = round(GAIN * pr / PITCH_EFF, 5)
    ch['txEyeYawR'] = round(GAIN * yr / YAW_EFF, 5)
    return dict(old=old, net=dict(pitchL=pl, yawL=yl, pitchR=pr, yawR=yr))


PITCH_EFF = 0.982  # measured at f110, pure eyeLookUpLeft=1.0
YAW_EFF = 0.116    # measured at f110, pure eyeLookOutLeft=1.0


IRIS_BIND = None


def iris_posed(M):
    """Skin prim 13 (Irises) with pass5's skin matrices (prim not in PB)."""
    global IRIS_BIND
    if IRIS_BIND is None:
        IRIS_BIND = colliders.prim_bind(pass5.G, pass5.acc, 13)
    pos, idx, si, sw = IRIS_BIND
    hom = np.concatenate([pos, np.ones((len(pos), 1))], axis=1)
    return np.einsum('vk,vkij,vj->vi', sw, M[si], hom)[:, :3]


def gaze_dirs(frame, cfg):
    """Per-eye gaze direction (unit, CAMERA-frame axes) from posed iris
    centroids. NOTE: this must be measured in the CAMERA frame, not head-
    rest axes — the head-pose path in pose() runs AFTER the driver stage
    and OVERWRITES the spine-chain local quats, so head-frame directions
    computed against rest axes are polluted by the head rotation (measured:
    a pure eyeLookUpLeft=0.01 frame showed a 42 deg head-frame 'gaze'
    swing). In the camera frame, direction changes are pure eye motion
    plus a rigid head rotation — and the TARGET is built in the same
    frame from the same frame's rest-gaze direction, so the rigid part
    cancels exactly."""
    wt, wq, M = pass5.pose_of(frame, cfg)
    P = iris_posed(M)
    hj = wt[rigmodel.SAN2NODE['head']]
    # CAMERA frame = world frame here (rig at origin, camera looks -Z...
    # actually +Z out of the face): directions are compared as raw world
    # vectors; the per-frame rest-gaze reference cancels head pose.
    Pl = P - hj
    eL = wt[rigmodel.SAN2NODE['eyeL']] - hj
    eR = wt[rigmodel.SAN2NODE['eyeR']] - hj
    # split by NEAREST eye joint (an X>0 split mis-assigns: the iris discs
    # straddle X=0 in head frame; verified 64/64 by nearest-joint)
    dL = np.linalg.norm(Pl - eL, axis=1)
    dR = np.linalg.norm(Pl - eR, axis=1)
    out = {}
    for name, mask, ej in (('L', dL < dR, eL), ('R', dR <= dL, eR)):
        c = Pl[mask].mean(0)
        d = c - ej
        out[name] = d / np.linalg.norm(d)
    return out, (eL, eR)


def iris_centroids(frame, cfg):
    """Per-eye iris centroid in world coords + eye-joint positions."""
    wt, wq, M = pass5.pose_of(frame, cfg)
    P = iris_posed(M)
    eL = wt[rigmodel.SAN2NODE['eyeL']]
    eR = wt[rigmodel.SAN2NODE['eyeR']]
    dL = np.linalg.norm(P - eL, axis=1)
    dR = np.linalg.norm(P - eR, axis=1)
    return {'L': P[dL < dR].mean(0), 'R': P[dR <= dL].mean(0)}, (eL, eR)


def target_centroid(rest_c, rest_dir_unit, pitch_up_rad, yaw_out_rad, side,
                    lever_mm):
    """Where the iris centroid SHOULD sit: rest centroid displaced along
    the calibrated response directions by lever * angle. Response
    directions are measured per frame-family from pure-channel poses by
    the runner and passed via rest_dir_unit = dict with 'pitch' and 'yaw'
    unit displacement vectors (centroid space)."""
    d = rest_c + rest_dir_unit['pitch'] * (lever_mm * pitch_up_rad) \
        + rest_dir_unit['yaw'] * (lever_mm * yaw_out_rad)
    return d


def intended_dirs(rest_dirs, ch):
    """Intended per-eye gaze direction: the frame's REST-gaze direction
    (same frame, gaze channels zeroed — so head pose and all other
    channels are identical) rotated by the intended per-eye rotation.
    Intended rotation = the one the tracked blendshapes specify under the
    drivers' own convention (0.30 rad/unit): pitch_up = GAIN*(Up-Down),
    yaw_out = GAIN*(Out-In), applied about the CAMERA-frame axes through
    the eye: up tilts the direction toward camera-up (+Y world), out
    tilts it away from the nose (L: toward +X world, R: toward -X world).
    Small-angle composition; error vs the bone-space composition is
    second-order (<1 deg at these amplitudes) and is measured, not
    assumed, by the before/after comparison in the metric runner."""
    (pl, yl), (pr, yr) = net_gaze(ch)

    def rodrigues(d, axis, ang):
        axis = axis / (np.linalg.norm(axis) + 1e-12)
        return (d * np.cos(ang) + np.cross(axis, d) * np.sin(ang)
                + axis * np.dot(axis, d) * (1 - np.cos(ang)))

    up = np.array([0.0, 1.0, 0.0])
    out = {}
    for side, p, y in (('L', pl, yl), ('R', pr, yr)):
        d = rest_dirs[side].astype(float)
        # pitch up by a about the horizontal axis perpendicular to d
        a = GAIN * p
        d = rodrigues(d, np.cross(up, d), a)
        # yaw OUT by b about world up: for the left eye out = toward +X,
        # for the right eye out = toward -X; rotation about +Y by angle
        # -b moves +Z toward +X, so L uses -b, R uses +b.
        b = GAIN * y
        d = rodrigues(d, up, -b if side == 'L' else b)
        out[side] = d / np.linalg.norm(d)
    return out


def ang_err_deg(a, b):
    return float(np.degrees(np.arccos(np.clip(np.dot(a, b), -1, 1))))
