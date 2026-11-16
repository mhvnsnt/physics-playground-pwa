#!/usr/bin/env python3
"""Assign per-check + overall verdicts, build the audit table + fix queue.
Reads audit_metrics.json + survey.json + top100.json. Writes audit_table.csv,
audit_table.json, fix_queue.json. Read-only on source data.
"""
import json, csv, os

AUD = "/home/hatch/workspace/video-mocap-audit"
m = json.load(open(os.path.join(AUD, "audit_metrics.json")))
s = json.load(open(os.path.join(AUD, "survey.json")))
top100 = json.load(open("/home/hatch/workspace/top100-work/top100.json"))
top_rank = {}
for e in top100["top100"]:
    try:
        top_rank[int(e["video_folder"].replace("video", ""))] = e["rank"]
    except Exception:
        pass

def band(x, lo, hi):
    """PASS / MARGINAL / FAIL / UNMEASURED for a numeric check (higher is worse)."""
    if x is None:
        return "UNMEASURED"
    if x < lo:
        return "PASS"
    if x <= hi:
        return "MARGINAL"
    return "FAIL"

def cov_band(x):
    if x is None:
        return "UNMEASURED"
    if x == "not_tracked":
        return "NOT_TRACKED"
    if x >= 0.9:
        return "PASS"
    if x >= 0.5:
        return "MARGINAL"
    return "FAIL"

rows = []
for num_s, v in sorted(m.items(), key=lambda kv: int(kv[0])):
    num = int(num_s)
    r = {"video": num}
    r["index_status"] = v.get("index_status")
    r["owner"] = v.get("owner")
    r["motion"] = v.get("motion")
    r["top100_rank"] = top_rank.get(num)
    r["has_retarget"] = bool(v.get("has_retarget"))
    r["retarget_models"] = ",".join(v.get("retarget_models") or [])
    r["has_mp4"] = bool(v.get("has_mp4"))
    r["pose_src"] = v.get("pose_src")
    r["frames"] = v.get("total_frames")
    r["W"] = v.get("W")
    r["H"] = v.get("H")
    # --- measured numbers ---
    r["jump_body_med_px"] = v.get("jump_body_med_px")
    r["jump_body_p99_px"] = v.get("jump_body_p99_px")
    r["jump_body_max_px"] = v.get("jump_body_max_px")
    r["frame_med_jump_med_px"] = v.get("frame_med_jump_med_px")
    r["frame_tele_pct"] = v.get("frame_tele_rel5pctH_pct")
    r["frame_tele_thresh_px"] = v.get("frame_tele_thresh_px")
    r["pose_cov"] = v.get("pose_cov")
    r["face_cov"] = v.get("face_cov")
    r["hands_cov"] = v.get("hands_cov")
    r["lockon_first30"] = v.get("lockon_first30")
    r["lockon_first30_n"] = v.get("lockon_first30_n")
    r["lockon_frac"] = v.get("lockon_frac")
    r["arm_angle_med"] = v.get("arm_angle_med")
    r["arm_angle_p90"] = v.get("arm_angle_p90")
    r["arm_longest_both_over60_s"] = v.get("arm_longest_both_over60_s")
    r["arm_frac_both_over60"] = v.get("arm_frac_both_over60")
    r["has_visibility"] = v.get("has_visibility")
    r["vis_excluded_pct"] = v.get("vis_excluded_pct")
    r["frame_gap_median"] = v.get("frame_gap_median")
    r["group_jump_med_px"] = json.dumps(v.get("group_jump_med_px") or {})
    r["overlays"] = ";".join(v.get("overlays") or [])
    r["darkgap_candidate"] = v.get("darkgap_candidate")
    br = v.get("body_regions") or {}
    r["body_regions_rows"] = br.get("rows")
    r["body_regions_visible"] = json.dumps(br.get("visible") or {})
    r["body_vis_med"] = v.get("body_vis_med")
    r["face_vis_med"] = v.get("face_vis_med")
    r["body_vis_max"] = v.get("body_vis_max")
    r["body_vis_frac_ge50"] = v.get("body_vis_frac_ge50")
    r["below_shoulder_vis_max"] = v.get("below_shoulder_vis_max")
    r["hip_vis_med"] = v.get("hip_vis_med")
    # --- per-check verdicts ---
    r["jump_verdict"] = band(v.get("frame_tele_rel5pctH_pct"), 1.0, 5.0)
    lk = v.get("lockon_frac")
    if lk is None:
        r["lockon_verdict"] = "UNMEASURED"
    elif lk >= 0.6667:
        r["lockon_verdict"] = "PASS"
    elif lk >= 0.3333:
        r["lockon_verdict"] = "MARGINAL"
    else:
        r["lockon_verdict"] = "FAIL"
    # Bands are the old >=20/30 and >=10/30 rules as fractions (2/3, 1/3), so
    # gap-1 CSVs keep exactly their old verdicts.
    r["lockon_frac"] = lk
    r["pose_cov_verdict"] = cov_band(v.get("pose_cov"))
    r["face_cov_verdict"] = cov_band(v.get("face_cov"))
    r["hands_cov_verdict"] = cov_band(v.get("hands_cov"))
    # Arm aliveness: the skill rejects arms held >60deg from vertical FOR SECONDS.
    # Angle alone is not enough: raised-arms dance/stretch also holds >60deg but
    # the arms MOVE. TPOSE_LIKE requires the arms to be BOTH raised AND still
    # (arm-group median jump < 3 px/frame). Raised-but-moving = review flag only.
    lg = v.get("arm_longest_both_over60_s")
    arm_jump = (v.get("group_jump_med_px") or {}).get("arm")
    r["arms_raised_review"] = bool(lg is not None and lg >= 2.0)
    if lg is None:
        r["arm_verdict"] = "UNMEASURED"
    elif lg >= 2.0 and arm_jump is not None and arm_jump < 3.0:
        r["arm_verdict"] = "TPOSE_LIKE"
    else:
        r["arm_verdict"] = "PASS"
    # overlay: old renderer draws all points in a detected row + text bar (verified
    # in overlay485/496/497/498/499/501 scripts); no new-pipeline overlay exists yet.
    r["overlay_verdict"] = "FAIL_OLD_RENDERER" if (v.get("overlays")) else "MISSING"
    # regions: verified-vs-visible only for known cases; the rest unverified.
    if v.get("has_correction"):
        r["regions_verdict"] = "CORRECTED_IN_NOTES"
    elif num in (498, 499):
        r["regions_verdict"] = "KNOWN_ERROR"
    elif br.get("rows"):
        r["regions_verdict"] = "UNVERIFIED"
    else:
        r["regions_verdict"] = "NO_REGIONS_CSV"
    # face recovery owed?
    fc = v.get("face_cov")
    pc = v.get("pose_cov")
    r["face_recovery_owed"] = bool(
        isinstance(fc, float) and isinstance(pc, float) and fc < 0.5 and pc >= 0.5
        and v.get("has_mp4"))
    # Body-visibility flag: the tracker claims a body in nearly every frame while
    # NOTHING below the shoulders was ever confidently visible
    # (best below-shoulder landmark median visibility < 0.5). The pose rows below
    # the shoulders are extrapolation, not observed body data. (Shoulders alone
    # don't count: in a head-and-shoulders shot the shoulders ARE in frame while
    # everything below is invented. A side-view clip like 295 Pond passes because
    # its near-side elbow/wrist/hip are genuinely visible.)
    pc = v.get("pose_cov")
    bsv = v.get("below_shoulder_vis_max")
    r["body_vis_flag"] = bool(bsv is not None and bsv < 0.5
                             and isinstance(pc, float) and pc >= 0.9)
    # --- overall verdict ---
    if not v.get("has_mp4") and not v.get("pose_csv"):
        r["overall"] = "NEEDS_DOWNLOAD"
    elif v.get("pose_csv") and not v.get("has_mp4"):
        r["overall"] = "HAS_TRACK_NO_VIDEO"
    elif v.get("has_mp4") and not v.get("pose_csv"):
        r["overall"] = "UNTRACKED"
    elif (r["body_vis_flag"] and isinstance(v.get("face_cov"), float)
          and v.get("face_cov") >= 0.5):
        # Face close-up: the body is not in frame; the ~100% pose rows are
        # extrapolation, not body data. Not a body track at all — re-tracking
        # cannot fix it. Face is the real content.
        r["overall"] = "FACE_ONLY"
    else:
        fails = [k for k in ("jump_verdict", "lockon_verdict", "pose_cov_verdict")
                 if r[k] == "FAIL"]
        if r["arm_verdict"] == "TPOSE_LIKE":
            fails.append("arm_verdict")
        if fails:
            r["overall"] = "FAIL"
            r["fail_checks"] = ",".join(fails)
        elif any(r[k] == "MARGINAL" for k in
                 ("jump_verdict", "lockon_verdict", "pose_cov_verdict")):
            r["overall"] = "MARGINAL"
        else:
            r["overall"] = "PASS"
    rows.append(r)

# ---- fix queue ----
T0 = [498, 497, 496, 485, 482, 503]  # parent-ordered proof sequence (+483 multi, separate)
by_num = {r["video"]: r for r in rows}
def in_tier(r, overall):
    return r["overall"] == overall and r["video"] not in T0
fail = [r for r in rows if in_tier(r, "FAIL")]
marg = [r for r in rows if in_tier(r, "MARGINAL")]
t1_fail = sorted([r for r in fail if r["top100_rank"] is not None],
                 key=lambda r: r["top100_rank"])
t1_marg = sorted([r for r in marg if r["top100_rank"] is not None],
                 key=lambda r: r["top100_rank"])
t2_fail = [r for r in fail if r["top100_rank"] is None and r["has_retarget"]]
t2_marg = [r for r in marg if r["top100_rank"] is None and r["has_retarget"]]
rest_fail = sorted([r for r in fail if r["top100_rank"] is None and not r["has_retarget"]],
                   key=lambda r: -(r["frame_tele_pct"] or 0))
rest_marg = sorted([r for r in marg if r["top100_rank"] is None and not r["has_retarget"]],
                   key=lambda r: -(r["frame_tele_pct"] or 0))
queue = {
    "T0_proof_sequence_parent_ordered": T0 + ["483-multi"],
    "T1_top100_FAIL_by_rank": [r["video"] for r in t1_fail],
    "T1_top100_MARGINAL_by_rank": [r["video"] for r in t1_marg],
    "T2_retarget_FAIL": [r["video"] for r in t2_fail],
    "T2_retarget_MARGINAL": [r["video"] for r in t2_marg],
    "T3_other_FAIL_by_tele_rate": [r["video"] for r in rest_fail],
    "T4_other_MARGINAL_by_tele_rate": [r["video"] for r in rest_marg],
    "PASS_no_retrack_overlay_only": sorted(r["video"] for r in rows if r["overall"] == "PASS"),
    "FACE_ONLY_relabel_no_body_retrack": sorted(r["video"] for r in rows if r["overall"] == "FACE_ONLY"),
    "BODY_VIS_FLAG_pose_claimed_but_barely_seen": sorted(r["video"] for r in rows if r.get("body_vis_flag")),
    "ARMS_RAISED_REVIEW": sorted(r["video"] for r in rows if r.get("arms_raised_review")),
    "NEEDS_DOWNLOAD": sorted(r["video"] for r in rows if r["overall"] == "NEEDS_DOWNLOAD"),
    "HAS_TRACK_NO_VIDEO_redownload_before_retrack": sorted(
        r["video"] for r in rows if r["overall"] == "HAS_TRACK_NO_VIDEO"),
    "UNTRACKED_mp4_no_pose": sorted(r["video"] for r in rows if r["overall"] == "UNTRACKED"),
    "face_recovery_owed": sorted(r["video"] for r in rows if r.get("face_recovery_owed")),
    "darkgap_check_owed": sorted(r["video"] for r in rows
                                 if r["darkgap_candidate"] and r["video"] not in (484, 498, 499, 501)),
}
json.dump(rows, open(os.path.join(AUD, "audit_table.json"), "w"), indent=1, default=str)
json.dump(queue, open(os.path.join(AUD, "fix_queue.json"), "w"), indent=1, default=str)
fields = ["video", "index_status", "owner", "motion", "top100_rank", "has_retarget",
          "retarget_models", "has_mp4", "pose_src", "frames", "W", "H",
          "jump_body_med_px", "jump_body_p99_px", "jump_body_max_px",
          "frame_med_jump_med_px", "frame_tele_pct", "frame_tele_thresh_px",
          "pose_cov", "face_cov", "hands_cov", "lockon_first30", "lockon_first30_n", "lockon_frac",
          "arm_angle_med", "arm_angle_p90", "arm_longest_both_over60_s", "arm_frac_both_over60",
          "arms_raised_review", "body_vis_med", "face_vis_med", "body_vis_max",
          "body_vis_frac_ge50", "below_shoulder_vis_max", "hip_vis_med", "body_vis_flag",
          "has_visibility", "vis_excluded_pct", "frame_gap_median", "group_jump_med_px",
          "overlays", "overlay_verdict", "darkgap_candidate",
          "body_regions_rows", "body_regions_visible", "regions_verdict",
          "jump_verdict", "lockon_verdict", "pose_cov_verdict", "face_cov_verdict",
          "hands_cov_verdict", "arm_verdict", "face_recovery_owed", "overall", "fail_checks"]
with open(os.path.join(AUD, "audit_table.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
    w.writeheader()
    for r in rows:
        w.writerow(r)
from collections import Counter
print("overall:", dict(Counter(r["overall"] for r in rows)))
print("jump:", dict(Counter(r["jump_verdict"] for r in rows)))
print("lockon:", dict(Counter(r["lockon_verdict"] for r in rows)))
print("pose_cov:", dict(Counter(r["pose_cov_verdict"] for r in rows)))
print("face_cov:", dict(Counter(r["face_cov_verdict"] for r in rows)))
print("hands_cov:", dict(Counter(r["hands_cov_verdict"] for r in rows)))
print("arm:", dict(Counter(r["arm_verdict"] for r in rows)))
print("overlay:", dict(Counter(r["overlay_verdict"] for r in rows)))
print("regions:", dict(Counter(r["regions_verdict"] for r in rows)))
print("queue sizes:", {k: len(v) for k, v in queue.items()})
print("wrote audit_table.csv/json + fix_queue.json")
