#!/usr/bin/env python3
"""MediaPipe Hands (21 pts/hand) -> joint angles — the finger solve
(R4 §5 own-build item 2, W6).

MediaPipe Hand Landmarker gives 21 POSITIONS per hand (wrist + 4 per
finger incl. tip), 3D in metres, Apache-2.0. It gives no joint ROTATIONS,
and no shipped clip carries finger bones at all today (0 finger joints in
every shipped mocap clip). This module is the solve step between them:
positions -> MANO 16-joint angles -> target-rig finger bones.

MANO topology (16 joints): wrist + 3 per finger (MCP, PIP, DIP for the
four fingers; CMC, MCP, IP for the thumb). MediaPipe landmarks:
  wrist 0 | thumb 1 CMC, 2 MCP, 3 IP, 4 TIP
  index 5 MCP, 6 PIP, 7 DIP, 8 TIP | middle 9-12 | ring 13-16 | pinky 17-20
Per joint we return the LOCAL rotation quaternion that takes the parent
segment direction into the child segment direction (qbetween, in the
parent joint's frame) — directly usable as a finger-bone local rotation —
plus the plain flexion angle in degrees for the gate / debug.

Wrist-to-hand handoff (the seam between the body tracker and the hand
tracker): the body wrist (Pose / Vision) gives the wrist POSITION; the
palm basis from the landmarks gives the hand ORIENTATION (palm Y =
wrist->middle-MCP, palm X = index-MCP->pinky-MCP). Fingers are solved
relative to that one consistent hand frame, so the body and hand tracks
from the same take, same camera, never fight each other.

Limits (R4 §3, stated plainly): raw Hand Landmarker output has stage-0
jitter worst on fast finger motion and self-occlusion (fist, fingers
curled into a cheek — precisely the hook beat). Landmark series MUST pass
the gated pipeline (pop repair -> One Euro with the "finger" profile ->
plant/IK) before they drive bones. An occluded finger stays a prior's
guess or a re-shoot — this solve invents nothing.
"""
import numpy as np

# finger -> (landmark indices from base to tip, MANO joint names)
FINGERS = {
    "thumb": {"lm": [1, 2, 3, 4], "joints": ["thumb_cmc", "thumb_mcp", "thumb_ip"]},
    "index": {"lm": [5, 6, 7, 8], "joints": ["index_mcp", "index_pip", "index_dip"]},
    "middle": {"lm": [9, 10, 11, 12], "joints": ["middle_mcp", "middle_pip", "middle_dip"]},
    "ring": {"lm": [13, 14, 15, 16], "joints": ["ring_mcp", "ring_pip", "ring_dip"]},
    "pinky": {"lm": [17, 18, 19, 20], "joints": ["pinky_mcp", "pinky_pip", "pinky_dip"]},
}


def _norm(v):
    n = np.linalg.norm(v)
    return v / n if n > 1e-12 else v


def _qbetween(u, v):
    """Quaternion (x, y, z, w) rotating unit vector u onto unit vector v."""
    u, v = _norm(np.asarray(u, float)), _norm(np.asarray(v, float))
    c = float(np.dot(u, v))
    if c < -0.999999:
        ax = np.cross(u, [1, 0, 0])
        if np.linalg.norm(ax) < 1e-6:
            ax = np.cross(u, [0, 1, 0])
        ax = _norm(ax)
        return np.array([ax[0], ax[1], ax[2], 0.0])
    w = np.cross(u, v)
    q = np.array([w[0], w[1], w[2], 1 + c])
    return q / np.linalg.norm(q)


def _qmul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return np.array([
        aw * bx + ax * bw + ay * bz - az * by,
        aw * by - ax * bz + ay * bw + az * bx,
        aw * bz + ax * by - ay * bx + az * bw,
        aw * bw - ax * bx - ay * by - az * bz])


def _qinv(q):
    return np.array([-q[0], -q[1], -q[2], q[3]])


def _qrot(q, v):
    """Rotate vector v by quaternion q (x, y, z, w)."""
    p = np.array([v[0], v[1], v[2], 0.0])
    return _qmul(_qmul(q, p), _qinv(q))[:3]


def palm_basis(lm):
    """Hand frame from landmarks: (X, Y, Z) columns.

    Y = wrist -> middle MCP (palm long axis); X = index MCP -> pinky MCP
    (palm wide axis); Z = X x Y (palm normal, out of the back of the hand).
    """
    lm = np.asarray(lm, dtype=float)
    y = _norm(lm[9] - lm[0])
    x = _norm(lm[17] - lm[5])
    z = _norm(np.cross(x, y))
    x = _norm(np.cross(y, z))
    return np.stack([x, y, z], axis=1)


def solve_hand(lm):
    """Solve one hand's landmarks (21, 3) -> MANO 16-joint result.

    Returns {"quats": {joint_name: [x, y, z, w]},   # local rotations
             "flexion_deg": {joint_name: deg},      # 0 = straight
             "spread_deg": {finger: deg},           # vs middle finger
             "palm_basis": [[...], ...]}            # 3x3, columns X/Y/Z
    The local rotation of joint J is the rotation from the incoming
    segment direction to the outgoing segment direction, expressed in
    the parent joint's frame (walked down the finger from the palm, so
    each quat is parent-relative and chains by multiplication).
    """
    lm = np.asarray(lm, dtype=float)
    if lm.shape != (21, 3):
        raise ValueError(f"expected (21, 3) landmarks, got {lm.shape}")
    basis = palm_basis(lm)
    quats, flexion = {}, {}
    # Parent orientation per finger, walked from the palm frame.
    for finger, spec in FINGERS.items():
        idx = spec["lm"]
        # Incoming direction into the base joint: palm Y for fingers,
        # wrist->CMC for the thumb.
        if finger == "thumb":
            parent_dir = _norm(lm[idx[0]] - lm[0])
        else:
            parent_dir = basis[:, 1]
        parent_q = np.array([0.0, 0.0, 0.0, 1.0])  # palm frame
        for j, joint in enumerate(spec["joints"]):
            a = lm[idx[j]]
            b = lm[idx[j + 1]]
            seg = _norm(b - a)
            # Local rotation: parent frame -> this segment, relative to
            # the rotation the parent already carries.
            q_world = _qbetween(parent_dir, seg)
            q_local = _qmul(_qinv(parent_q), q_world)
            q_local = q_local / np.linalg.norm(q_local)
            quats[joint] = [float(v) for v in q_local]
            ang = float(np.degrees(np.arccos(
                np.clip(np.dot(parent_dir, seg), -1.0, 1.0))))
            flexion[joint] = ang
            parent_dir = seg
            parent_q = _qmul(parent_q, q_local)
    # Spread: each finger's MCP direction vs the middle finger's, in the
    # palm plane (angle between the first segments, projected on palm XY).
    spread = {}
    mid_dir = _norm(lm[10] - lm[9])
    for finger in ("index", "ring", "pinky"):
        idx = FINGERS[finger]["lm"]
        d = _norm(lm[idx[1]] - lm[idx[0]])
        spread[finger] = float(np.degrees(np.arccos(
            np.clip(np.dot(mid_dir, d), -1.0, 1.0))))
    spread["thumb"] = float(np.degrees(np.arccos(np.clip(
        np.dot(mid_dir, _norm(lm[2] - lm[1])), -1.0, 1.0))))
    return {"quats": quats, "flexion_deg": flexion, "spread_deg": spread,
            "palm_basis": [[float(v) for v in row] for row in basis]}


def solve_hand_series(landmarks, fps=30.0):
    """Solve a (T, 21, 3) landmark series frame by frame.

    Returns a list of per-frame solve_hand results. Series-level
    filtering is NOT done here — run the landmark series through the
    gated pipeline first (pop repair -> One Euro "finger" profile),
    then solve. Solving first and filtering angles second is also valid;
    either way the jitter lives in the positions, so filter positions.
    """
    lm = np.asarray(landmarks, dtype=float)
    if lm.ndim != 3 or lm.shape[1:] != (21, 3):
        raise ValueError(f"expected (T, 21, 3), got {lm.shape}")
    return [solve_hand(frame) for frame in lm]


def hand_frame_handoff(lm, wrist_pos):
    """Wrist-to-hand handoff: body wrist position + landmark palm basis.

    Returns {"wrist_pos": [...], "palm_basis": [[...]]} — the single
    consistent hand frame the finger quats hang under. The body tracker
    owns the wrist position; the hand tracker owns the orientation and
    the fingers. Both come from the same take, same camera.
    """
    basis = palm_basis(np.asarray(lm, dtype=float))
    return {"wrist_pos": [float(v) for v in np.asarray(wrist_pos, float)],
            "palm_basis": [[float(v) for v in row] for row in basis]}
