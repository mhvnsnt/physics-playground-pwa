#!/usr/bin/env python3
"""Calibration analysis: distributions + anchors for the audit gate."""
import json
import numpy as np

m = json.load(open("/home/hatch/workspace/video-mocap-audit/audit_metrics.json"))
fm = [v for v in m.values() if v.get("frame_tele_rel5pctH_pct") is not None]
print("videos with frame-median metric:", len(fm))
a = np.array([v["frame_tele_rel5pctH_pct"] for v in fm])
print("frame-tele5pctH pct: p10=%.2f p25=%.2f med=%.2f p75=%.2f p90=%.2f max=%.2f" % (
    np.percentile(a, 10), np.percentile(a, 25), np.median(a),
    np.percentile(a, 75), np.percentile(a, 90), a.max()))
print("frame-tele <1pct:", int((a < 1).sum()), "| 1-5pct:", int(((a >= 1) & (a <= 5)).sum()),
      "| >5pct:", int((a > 5).sum()))
print()
print("ANCHORS frame-median + arms:")
for n in (1, 2, 151, 301, 482, 483, 484, 485, 487, 496, 497, 498, 499, 500, 503):
    v = m[str(n)]
    print(n, "| fmed_med=", v.get("frame_med_jump_med_px"),
          "fmed_p99=", v.get("frame_med_jump_p99_px"),
          "ftele5=", v.get("frame_tele_rel5pctH_pct"),
          "| arm_med=", v.get("arm_angle_med"),
          "arm_frames=", v.get("arm_frames_measured"),
          "arm_frac60=", v.get("arm_frac_both_over60"),
          "arm_longest60s=", v.get("arm_longest_both_over60_s"))
print()
print("lock-on distribution (pose detected in first 30 rows), videos with pose csv:")
lk = np.array([v["lockon_first30"] for v in m.values() if v.get("lockon_first30") is not None])
print("lockon 30/30:", int((lk == 30).sum()), "| 20-29:", int(((lk >= 20) & (lk < 30)).sum()),
      "| 10-19:", int(((lk >= 10) & (lk < 20)).sum()), "| <10:", int((lk < 10).sum()))
print()
print("pose coverage distribution:")
pc = np.array([v["pose_cov"] for v in m.values() if isinstance(v.get("pose_cov"), float)])
print("pose_cov >=0.9:", int((pc >= 0.9).sum()), "| 0.5-0.9:", int(((pc >= 0.5) & (pc < 0.9)).sum()),
      "| <0.5:", int((pc < 0.5).sum()))
print()
print("face coverage (folder-era videos with face csv):")
fc = [(int(k), v["face_cov"]) for k, v in m.items()
      if isinstance(v.get("face_cov"), float)]
print("n=", len(fc), "face_cov==0:", sum(1 for _, c in fc if c == 0),
      "face_cov<0.5:", sum(1 for _, c in fc if c < 0.5),
      "face_cov>=0.5:", sum(1 for _, c in fc if c >= 0.5))
print("face_cov==0 videos:", [n for n, c in fc if c == 0][:40])
