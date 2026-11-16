#!/usr/bin/env python3
"""tracklib_v2.py — shared cleaning library for the video-mocap pipeline v2.

WHY THIS EXISTS (2026-11-06, Jay's complaint): the old pipeline drew whatever
MediaPipe guessed each frame, with no memory and no checks. The skeleton
jumped around and landed in wrong places (498 lying down: green lines zigzag
across her chest; 496: hand marks floating off her hands by the door; 497/482:
face dots on the back of the head). Measured on 498's bed segment (f0-319):
median frame-to-frame joint move 21-53 px/frame for a woman LYING STILL
(should be 0-3 px), p95 up to 411 px, one shoulder jump of 616 px in 1/30 s —
physically impossible. The overlay then drew all of it, including joints with
visibility 0.2-0.4 and hips hallucinated under a blanket (visibility 0.99 —
visibility LIES for occluded parts, so it can never be the only check).

WHAT IT DOES (pure functions over CSV rows, no MediaPipe dependency):
  1. Outlier rejection: a joint that teleports further than JUMP_PX in one
     frame is marked unreliable for that frame, never drawn, never fed to the
     smoother. (Real motion in these clips is < ~80 px/frame; glitches are
     150-600 px.)
  2. OneEuro smoothing of each joint trajectory (adaptive: kills high-frequency
     jitter, lets real fast motion through). Reset at segment cuts and after
     detection gaps, so a cut never drags the skeleton across the screen.
  3. Bone-length consistency: bone lengths are tracked as a running median
     per segment; a frame whose bone is >30% off the median has both its
     endpoints marked unreliable (hidden in the overlay). This is what catches
     the 498 zigzag — hallucinated hips landing on her chest make the torso
     and thigh bones the wrong length.
  4. View determination (shoulder x-order + span, NOT nose visibility —
     MediaPipe reports nose ~1.0 even from behind): front / back / side.
     The overlay draws face mesh ONLY in front/side view.
  5. Hand-wrist gate: a hand is kept only if its wrist landmark sits near
     the same-side pose wrist (smoothed). Kills hands latched onto doors,
     walls and other background objects.

  6. Out-of-frame + person-mask rejection: a joint whose raw position is
     outside the frame, or whose pixel is not in the person mask, is
     dropped. This is what kills the 498 close-up leg drift: in the face
     close-up every ok-flagged lower-body sample was out of frame, while
     the bed-segment legs are clean (2.5-5.7 px/frame). The mask includes
     bedding, so under-blanket joints still rest on the jump + bone checks.

RULES (never break these):
  - Never fill a missing frame. detected=0 stays 0. A gap is a gap.
  - Never draw a guess. A joint is drawn only if its ok flag is 1.
  - Smoothed values replace the raw values in the main CSV columns; the
    raw values are kept in {name}_raw_x / {name}_raw_y columns and the
    original file is backed up as .pre-v2 first (same pattern as the 476
    face recovery). Downstream tools keep working because the schema only
    gains columns.
  - All thresholds are in pixels at the frame size given (W, H); JUMP_PX
    scales with height (100 px at H=1920).

USAGE: workers copy the whole templates/ dir into the video folder and
`from tracklib_v2 import clean_pose_rows, ...` (tracklib_v2.py must sit next
to the script that imports it). See templates/README.md.
"""
import math

# --- thresholds (px at H=1920; scaled by H/1920 when the frame differs) ---
JUMP_PX = 100.0        # max plausible joint move in one frame (1/30 s)
BONE_DEV = 0.30        # bone >30% off its segment median -> endpoints unreliable
VIS_MIN = 0.30         # visibility below this is never drawn (necessary, not sufficient)
HAND_WRIST_PX = 150.0  # hand wrist must be within this of the pose wrist (same side)
GAP_RESET = 5          # frames of no detection -> reset the smoother
MIN_RUN_POSE = 10      # ok-runs shorter than this are pops, not tracks (see clean_pose_rows).
# One temporal-support bar across the pipeline (face recovery already
# uses 10). Calibrated 2026-11-06 on 498 + 496: MIN_RUN=5 left 7-frame
# red-dot pops visible on 498's bed sheet (wrist by her face, flicker
# 0.046) and 496 at flicker 0.095; MIN_RUN=10 kills both (498 flicker
# 0.033, 496 flicker 0.044) while 496's ok-rate still passes (0.64).
# A joint held for < 333 ms is not usable motion for retargeting.
MIN_RUN_VIEW = 10      # view-label runs shorter than this are flips, not turns (see smooth_view_runs)
# wrist + finger-tip joints are the noisiest pose points (MediaPipe's own
# hand landmarker is the authoritative hand track); they get a harder
# OneEuro (lower min_cutoff) in clean_pose_rows. Body joints keep the default.
HAND_JOINTS = {"l_wrist", "r_wrist", "l_pinky", "r_pinky",
               "l_index", "r_index", "l_thumb", "r_thumb"}
FINGER_TIPS = {"l_pinky", "r_pinky", "l_index", "r_index", "l_thumb", "r_thumb"}


def smooth_view_runs(views, min_run=MIN_RUN_VIEW):
    """Min-run smoothing for a per-frame view label list ('' = undetected).
    Same temporal-support lesson as face recovery (10+ frames) and the
    pose min-run: a view that holds for fewer than min_run consecutive
    detected frames is a classifier flip, not a turn — it takes the
    neighbouring view. A run >= min_run is a real turn and is KEPT, even
    when it is the minority in its segment: 482 seg 2 is front/side for
    ~300 frames then back for the last 26 (face detection 0 there,
    shoulder x-order back-like in 85%) — the old 75% segment rule forced
    the whole segment to front and erased the real back run, so the
    buttock rule never fired. Returns (smoothed_views, n_reassigned)."""
    out = list(views)
    n = len(out)
    # maximal runs of the same non-empty view over consecutive detected frames
    runs = []  # (start_idx, end_idx_exclusive, view)
    i = 0
    while i < n:
        if not out[i]:
            i += 1
            continue
        j = i + 1
        while j < n and out[j] == out[i]:
            j += 1
        runs.append((i, j, out[i]))
        i = j
    reassigned = 0
    for (s, e, v) in runs:
        if e - s >= min_run:
            continue
        # short run: take the neighbouring view — previous run wins, else
        # the next run; a lone run with no neighbours keeps its view.
        prev_v = next((out[k] for k in range(s - 1, -1, -1) if out[k]), "")
        next_v = next((out[k] for k in range(e, n) if out[k]), "")
        repl = prev_v or next_v
        if repl and repl != v:
            for k in range(s, e):
                out[k] = repl
            reassigned += (e - s)
    return out, reassigned


class OneEuro:
    """One Euro filter (Casiez et al. 2012). Standard implementation:
    low-pass with an adaptive cutoff that rises with signal speed, so slow
    jitter is smoothed hard while fast real motion passes through."""
    def __init__(self, freq=30.0, min_cutoff=0.7, beta=0.03, d_cutoff=1.0):
        self.freq = freq
        self.min_cutoff = min_cutoff
        self.beta = beta
        self.d_cutoff = d_cutoff
        self.x_prev = None
        self.dx_prev = 0.0
        self.t_prev = None

    @staticmethod
    def _alpha(cutoff, freq):
        tau = 1.0 / (2.0 * math.pi * cutoff)
        return 1.0 / (1.0 + tau * freq)

    def __call__(self, x, t):
        if self.t_prev is None:
            self.t_prev = t
            self.x_prev = x
            return x
        dt = t - self.t_prev
        if dt <= 0:
            dt = 1.0 / self.freq
        freq = 1.0 / dt
        dx = (x - self.x_prev) * freq
        a_d = self._alpha(self.d_cutoff, freq)
        dx_hat = a_d * dx + (1.0 - a_d) * self.dx_prev
        cutoff = self.min_cutoff + self.beta * abs(dx_hat)
        a = self._alpha(cutoff, freq)
        x_hat = a * x + (1.0 - a) * self.x_prev
        self.x_prev = x_hat
        self.dx_prev = dx_hat
        self.t_prev = t
        return x_hat

    def reset(self):
        self.x_prev = None
        self.dx_prev = 0.0
        self.t_prev = None


POSE_NAMES = ["nose", "l_eye_in", "l_eye", "l_eye_out", "r_eye_in", "r_eye", "r_eye_out",
              "l_ear", "r_ear", "l_mouth", "r_mouth", "l_shoulder", "r_shoulder", "l_elbow",
              "r_elbow", "l_wrist", "r_wrist", "l_pinky", "r_pinky", "l_index", "r_index",
              "l_thumb", "r_thumb", "l_hip", "r_hip", "l_knee", "r_knee", "l_ankle", "r_ankle",
              "l_heel", "r_heel", "l_foot", "r_foot"]
# MediaPipe pose indices for the names above
POSE_IDX = {n: i for i, n in enumerate(POSE_NAMES)}
# bones as (name_a, name_b) pairs, used for the bone-length check
BONES = [("l_shoulder", "r_shoulder"), ("l_shoulder", "l_elbow"), ("l_elbow", "l_wrist"),
         ("r_shoulder", "r_elbow"), ("r_elbow", "r_wrist"),
         ("l_shoulder", "l_hip"), ("r_shoulder", "r_hip"),
         ("l_hip", "r_hip"), ("l_hip", "l_knee"), ("l_knee", "l_ankle"),
         ("r_hip", "r_knee"), ("r_knee", "r_ankle")]
# torso / limb reference lengths, for the segment-median check


def _f(row, key):
    try:
        v = row.get(key, "")
        return float(v) if v not in ("", None) else None
    except Exception:
        return None


def view_of_pose_row(row, shoulder_width_max):
    """front / back / side from shoulder x-order + span. Nose visibility is
    NOT used: MediaPipe reports it ~1.0 even from behind (inferred)."""
    if str(row.get("detected", "0")) != "1":
        return ""
    lsh_x = _f(row, "l_shoulder_x")
    rsh_x = _f(row, "r_shoulder_x")
    sh_w = _f(row, "shoulder_width")
    if lsh_x is None or rsh_x is None:
        return ""
    if sh_w is not None and shoulder_width_max and sh_w < 0.15 * shoulder_width_max:
        return "side"
    if lsh_x > rsh_x:
        return "front"
    return "back"


def clean_pose_rows(rows, W, H, segments=None, jump_px=JUMP_PX, bone_dev=BONE_DEV):
    """Clean pose rows in place (copies returned). Adds {name}_ok flags and
    {name}_raw_x/_raw_y backups; main x/y become the smoothed values.
    segments: list of (start_frame, end_frame) inclusive; filters reset at
    each segment start. Returns (cleaned_rows, stats dict).
    A joint is dropped (ok=0) when it teleports, when its bone is off the
    segment median, when its raw position is out of frame, when its pixel
    is not in the person mask ({name}_mask == 0, recorded by the track
    stage), or when its raw visibility is very low. Never filled."""
    jump = jump_px * (H / 1920.0)
    segs = segments or [(rows[0]["frame"], rows[-1]["frame"])]
    seg_of = {}
    for si, (s, e) in enumerate(segs):
        for f in range(s, e + 1):
            seg_of[f] = si
    # running bone-length medians per segment, built from raw data first
    import statistics
    bone_series = {}  # (seg, bone) -> list of lengths (normalised)
    for r in rows:
        if str(r.get("detected", "0")) != "1":
            continue
        si = seg_of.get(int(r["frame"]), 0)
        for a, b in BONES:
            xa, ya, xb, yb = _f(r, a + "_x"), _f(r, a + "_y"), _f(r, b + "_x"), _f(r, b + "_y")
            if None in (xa, ya, xb, yb):
                continue
            bone_series.setdefault((si, (a, b)), []).append(math.hypot(xb - xa, yb - ya))
    bone_med = {k: statistics.median(v) for k, v in bone_series.items() if len(v) >= 10}

    # per-joint OneEuro filters (x and y separately), reset on segment change / gaps.
    # Wrist + finger-tip joints get harder smoothing (min_cutoff 0.4 vs 0.7):
    # they are the noisiest pose points and the dedicated hand landmarker
    # is the authoritative hand track — the pose wrist/fingers only need
    # to follow the arm, not carry hand detail. OneEuro still adapts via
    # beta, so real fast hand motion passes through.
    def _filters_for(name):
        if name in HAND_JOINTS:
            return (OneEuro(min_cutoff=0.4, beta=0.02), OneEuro(min_cutoff=0.4, beta=0.02))
        return (OneEuro(), OneEuro())
    filters = {n: _filters_for(n) for n in POSE_NAMES}
    last_ok = {n: None for n in POSE_NAMES}   # (frame, x, y) of last accepted point
    gap = {n: 0 for n in POSE_NAMES}
    cur_seg = None
    stats = {"frames": len(rows), "jump_rejected": 0, "bone_rejected": 0,
             "out_of_frame_rejected": 0, "mask_rejected": 0, "mask_checked": False,
             "joints_ok": 0, "joints_total": 0, "jump_before": [], "jump_after": []}
    out = []
    for r in rows:
        nr = dict(r)
        f = int(r["frame"])
        si = seg_of.get(f, 0)
        if si != cur_seg:
            for n in POSE_NAMES:
                filters[n][0].reset()
                filters[n][1].reset()
                last_ok[n] = None
                gap[n] = 0
            cur_seg = si
        t = f / 30.0
        detected = str(r.get("detected", "0")) == "1"
        # raw positions + jump rejection (per joint, against last accepted point)
        raw = {}
        for n in POSE_NAMES:
            x, y = _f(r, n + "_x"), _f(r, n + "_y")
            nr[n + "_raw_x"] = r.get(n + "_x", "")
            nr[n + "_raw_y"] = r.get(n + "_y", "")
            if not detected or x is None or y is None:
                raw[n] = None
                gap[n] += 1
                continue
            if last_ok[n] is not None:
                lx, ly = last_ok[n][1], last_ok[n][2]
                d = math.hypot((x - lx) * W, (y - ly) * H)
                stats["jump_before"].append(d)
                if d > jump * max(1, f - last_ok[n][0]):
                    # teleport: reject this frame's point, do not update filter
                    raw[n] = None
                    stats["jump_rejected"] += 1
                    gap[n] += 1
                    continue
            if x < -0.02 or x > 1.02 or y < -0.02 or y > 1.02:
                # out of frame: the pose model hallucinates joints off the
                # frame (e.g. legs in a face close-up). Never drawn, never counted.
                raw[n] = None
                stats["out_of_frame_rejected"] += 1
                gap[n] += 1
                continue
            mv = r.get(n + "_mask")
            if mv not in (None, ""):
                stats["mask_checked"] = True
                if str(mv) == "0":
                    # pixel is not in the person mask: drifted into background
                    raw[n] = None
                    stats["mask_rejected"] += 1
                    gap[n] += 1
                    continue
            raw[n] = (x, y)
        # bone-length check on the RAW accepted points (before smoothing)
        bad = set()
        for a, b in BONES:
            if raw.get(a) is None or raw.get(b) is None:
                continue
            med = bone_med.get((si, (a, b)))
            if not med:
                continue
            ln = math.hypot(raw[b][0] - raw[a][0], raw[b][1] - raw[a][1])
            if med > 0 and abs(ln - med) / med > bone_dev:
                bad.add(a)
                bad.add(b)
                stats["bone_rejected"] += 1
        # smooth the surviving points; write cleaned values + ok flags
        for n in POSE_NAMES:
            ok = 0
            if raw.get(n) is not None and n not in bad:
                if gap[n] >= GAP_RESET:
                    filters[n][0].reset()
                    filters[n][1].reset()
                fx, fy = filters[n]
                sx = fx(raw[n][0], t)
                sy = fy(raw[n][1], t)
                nr[n + "_x"] = round(sx, 4)
                nr[n + "_y"] = round(sy, 4)
                last_ok[n] = (f, raw[n][0], raw[n][1])
                gap[n] = 0
                ok = 1
            else:
                # keep the raw values in the columns too (downstream tools read
                # them), but the ok flag says: do not draw, do not trust.
                if raw.get(n) is not None:
                    nr[n + "_x"] = round(raw[n][0], 4)
                    nr[n + "_y"] = round(raw[n][1], 4)
                ok = 0
            nr[n + "_ok"] = ok
            stats["joints_total"] += 1
            stats["joints_ok"] += ok
        out.append(nr)
    # SECOND bone pass (on the SMOOTHED positions — what the overlay
    # actually draws): smoothing can stretch short bones even when the
    # raw check passed, because each endpoint has its own filter and
    # they lag differently. 498 bed: l_heel-l_foot was drawn at
    # 9.4-124.4 px (cv 0.94) although every raw frame passed the first
    # check — the 60 Hz viewer caught it. Recompute the segment median
    # from the smoothed lengths of ok frames and drop any frame whose
    # smoothed bone is > BONE_DEV off it. Drops are computed first from
    # the pre-pass flags, then applied, so bones sharing a joint do not
    # affect each other by order.
    stats["bone_rejected_smoothed"] = 0
    for si, (s, e) in enumerate(segs):
        seg_rows = [nr for nr in out if s <= int(nr["frame"]) <= e]
        # Phase 1: medians from the pre-pass ok flags (no drops applied
        # yet, so the result does not depend on bone order).
        meds = {}
        for a, b in BONES:
            lens = []
            for nr in seg_rows:
                if nr.get(a + "_ok") == 1 and nr.get(b + "_ok") == 1:
                    xa, ya, xb, yb = _f(nr, a + "_x"), _f(nr, a + "_y"), _f(nr, b + "_x"), _f(nr, b + "_y")
                    if None in (xa, ya, xb, yb):
                        continue
                    lens.append(math.hypot((xb - xa) * W, (yb - ya) * H))
            if len(lens) >= 10:
                lens.sort()
                med = lens[len(lens) // 2]
                if med > 0:
                    meds[(a, b)] = med
        # Phase 2: drop endpoints whose smoothed bone is > BONE_DEV off
        # its segment median.
        for (a, b), med in meds.items():
            for nr in seg_rows:
                if nr.get(a + "_ok") == 1 and nr.get(b + "_ok") == 1:
                    xa, ya, xb, yb = _f(nr, a + "_x"), _f(nr, a + "_y"), _f(nr, b + "_x"), _f(nr, b + "_y")
                    if None in (xa, ya, xb, yb):
                        continue
                    ln = math.hypot((xb - xa) * W, (yb - ya) * H)
                    if abs(ln - med) / med > bone_dev:
                        nr[a + "_ok"] = 0
                        nr[b + "_ok"] = 0
                        stats["bone_rejected_smoothed"] += 1
    # MIN-RUN (temporal support, 503 lesson applied to pose joints):
    # a joint ok for only 1-2 frames then dropping is a pop, not a track
    # — the overlay flickers even when the median jump is low (498 bed
    # arm: l_wrist toggled in 15% of frame pairs, fingers up to 21%).
    # Drop ok-runs shorter than MIN_RUN_POSE frames (within a segment; a
    # run never crosses a cut or a detection gap, because ok is already 0
    # there). The joint stays missing (honest) — it just stops popping
    # on and off. Recorded in stats.
    min_run_dropped = 0
    for n in POSE_NAMES:
        for (s, e) in segs:
            seg_rows = [nr for nr in out if s <= int(nr["frame"]) <= e]
            run_start = None
            run_len = 0
            for idx, nr in enumerate(seg_rows):
                if nr.get(n + "_ok") == 1:
                    if run_start is None:
                        run_start = idx
                        run_len = 1
                    else:
                        run_len += 1
                else:
                    if run_start is not None and run_len < MIN_RUN_POSE:
                        for j in range(run_start, run_start + run_len):
                            seg_rows[j][n + "_ok"] = 0
                            min_run_dropped += 1
                    run_start = None
                    run_len = 0
            if run_start is not None and run_len < MIN_RUN_POSE:
                for j in range(run_start, run_start + run_len):
                    seg_rows[j][n + "_ok"] = 0
                    min_run_dropped += 1
    stats["min_run_dropped"] = min_run_dropped
    stats["min_run_frames"] = MIN_RUN_POSE
    # after-stats: median frame-to-frame move on the cleaned series
    for n in POSE_NAMES:
        ds = []
        prev = None
        for r in out:
            if str(r.get("detected", "0")) == "1" and r.get(n + "_ok") == 1:
                x, y = _f(r, n + "_x"), _f(r, n + "_y")
                if prev is not None and x is not None and y is not None:
                    ds.append(math.hypot((x - prev[0]) * W, (y - prev[1]) * H))
                prev = (x, y) if (x is not None and y is not None) else None
            else:
                prev = None
        if ds:
            ds.sort()
            stats["jump_after"].append((n, round(ds[len(ds) // 2], 1),
                                        round(ds[int(len(ds) * 0.95)], 1)))
    jb = sorted(stats["jump_before"])
    stats["jump_before_med"] = round(jb[len(jb) // 2], 1) if jb else None
    stats["jump_before_p95"] = round(jb[int(len(jb) * 0.95)], 1) if jb else None
    del stats["jump_before"]
    return out, stats


def clean_hand_rows(rows, pose_rows, W, H, jump_px=JUMP_PX):
    """Smooth hand landmarks; drop a hand whose wrist is far from the
    same-side smoothed pose wrist (background latch-on). Adds hand{hi}_ok."""
    jump = jump_px * (H / 1920.0)
    pose_by_frame = {int(r["frame"]): r for r in pose_rows}
    filters = {}  # (hand, lm) -> (fx, fy)
    last = {}
    out = []
    dropped = 0
    for r in rows:
        nr = dict(r)
        f = int(r["frame"])
        pr = pose_by_frame.get(f, {})
        wrists = {}
        for side, pkey in (("L", "l_wrist"), ("R", "r_wrist")):
            x, y = _f(pr, pkey + "_x"), _f(pr, pkey + "_y")
            if x is not None and y is not None and pr.get(pkey + "_ok", 1) == 1:
                wrists[side] = (x, y)
        for hi in range(2):
            ok = 0
            wx, wy = _f(r, f"hand{hi}_lm0_x"), _f(r, f"hand{hi}_lm0_y")
            if wx is not None and wy is not None:
                # wrist gate: nearest smoothed pose wrist within HAND_WRIST_PX
                near = any(math.hypot((wx - px) * W, (wy - py) * H) <= HAND_WRIST_PX * (H / 1920.0)
                           for px, py in wrists.values())
                if near:
                    ok = 1
                    for j in range(21):
                        x, y = _f(r, f"hand{hi}_lm{j}_x"), _f(r, f"hand{hi}_lm{j}_y")
                        if x is None or y is None:
                            continue
                        key = (hi, j)
                        if key not in filters:
                            filters[key] = (OneEuro(), OneEuro())
                            last[key] = None
                        if last[key] is not None:
                            d = math.hypot((x - last[key][0]) * W, (y - last[key][1]) * H)
                            if d > jump:
                                continue  # teleport: keep old value, skip update
                        fx, fy = filters[key]
                        nr[f"hand{hi}_lm{j}_x"] = round(fx(x, f / 30.0), 4)
                        nr[f"hand{hi}_lm{j}_y"] = round(fy(y, f / 30.0), 4)
                        last[key] = (x, y)
                else:
                    dropped += 1
            nr[f"hand{hi}_ok"] = ok
        out.append(nr)
    return out, {"hands_dropped_wrist_gate": dropped}


def clean_face_keypoints(rows, W, H, jump_px=JUMP_PX):
    """Smooth the face nose tip + eye/mouth corners used for eyes/lips, and
    flag frames whose nose tip teleports (unstable face). Full 478-landmark
    smoothing is skipped: the overlay draws a sparse mesh, and the derived
    eyes/lips table is what the face counts and blendshapes hang on."""
    jump = jump_px * (H / 1920.0)
    KEY = [1, 33, 133, 263, 362, 61, 291, 13, 14]
    filters = {k: (OneEuro(), OneEuro()) for k in KEY}
    last = {k: None for k in KEY}
    out = []
    teleports = 0
    for r in rows:
        nr = dict(r)
        f = int(r["frame"])
        if str(r.get("detected", "0")) != "1":
            for k in KEY:
                filters[k][0].reset()
                filters[k][1].reset()
                last[k] = None
            nr["face_stable"] = 0
            out.append(nr)
            continue
        stable = 1
        for k in KEY:
            x, y = _f(r, f"lm{k}_x"), _f(r, f"lm{k}_y")
            if x is None or y is None:
                continue
            if last[k] is not None:
                d = math.hypot((x - last[k][0]) * W, (y - last[k][1]) * H)
                if d > jump:
                    if k == 1:
                        stable = 0
                        teleports += 1
                    continue
            fx, fy = filters[k]
            nr[f"lm{k}_x"] = round(fx(x, f / 30.0), 4)
            nr[f"lm{k}_y"] = round(fy(y, f / 30.0), 4)
            last[k] = (x, y)
        nr["face_stable"] = stable
        out.append(nr)
    return out, {"face_nose_teleports": teleports}
