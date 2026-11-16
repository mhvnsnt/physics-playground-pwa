#!/usr/bin/env python3
"""Consolidate the six T1 batch reports into one table, grounded in the gate JSONs.

Reads fix_queue.json for the T1 clip lists, then each clip's vNNN_gate_v2.json
(gate verdict, ok-rate, worst body joint + n, teleports, flicker, face,
cleavage, per-segment verdicts, and the merged viewer verdict / worst median /
flicker / chest CSV / zigzag CSV / bone cv max / teleports / frames decoded).

Known merge artifacts (viewer_worst_median in the gate JSON is the UNGATED top
joint, not the gated worst — the viewer itself is correct; the merge took the
max over per_joint): clip 111 (merged 4.89 l_thumb finger tip; gated 4.86
r_knee), clip 136 (merged 13.42 r_foot n=9; gated 9.19 l_heel), clip 217
(merged 14.46 l_index finger tip; gated 7.79 l_eye_in). These three are
overridden here with the gated values from viewer_report.json. Verdicts are
unaffected (all three are viewer PASS either way).

Watched faults decided by the coordinator (meters PASS, watch fails):
- 141: leg track hallucinated onto a foreground glass bowl (legs hidden behind
  a counter) — WATCHED FAIL, not a clean pass.

Writes ROLLOUT-T1-2026-11-06.md and prints a summary.
"""
import json, os, re

BASE = "/home/hatch/workspace/video-mocap"
Q = json.load(open(os.path.join(BASE, "../video-mocap-audit/fix_queue.json")))
FAIL24 = Q["T1_top100_FAIL_by_rank"]
MARG29 = Q["T1_top100_MARGINAL_by_rank"]

# gated viewer worst-median overrides (merge artifact corrections)
GATED_OVERRIDE = {
    111: (4.86, "r_knee"),
    136: (9.19, "l_heel"),
    217: (7.79, "l_eye_in"),
}

# Batch B's merged gate JSONs lack viewer_worst_median / viewer_bone_cv_max
# (that batch's merge did not include them). Values below are from
# ROLLOUT-T1-BATCH-B.md (the viewer_report.json numbers), verified against the
# batch report text.
B_VIEWER = {
    166: (4.50, "r_foot", 0.745),
    51: (5.0, "l_heel", 0.44),
    362: (4.86, "r_ankle", 0.771),
    365: (5.66, "r_ankle", 0.188),
    41: (11.54, "l_heel", 0.531),
    6: (1.07, "nose", 0.46),
    172: (7.46, "r_knee", 0.175),
    40: (5.48, "r_ear", None),  # ZERO bones drawn in the whole clip
    171: (6.65, "r_foot", 0.138),
}

# clip -> batch letter (for the source report)
BATCH = {}
for c in [70, 111, 133, 49, 13, 112, 363, 384, 8]:
    BATCH[c] = "A"
for c in [166, 51, 362, 365, 41, 6, 172, 40, 171]:
    BATCH[c] = "B"
for c in [159, 47, 146, 35, 119, 134, 139, 136, 217]:
    BATCH[c] = "C"
for c in [130, 153, 366, 52, 85, 11, 141, 150, 132]:
    BATCH[c] = "D"
for c in [17, 142, 26, 48, 131, 375, 128, 32, 54]:
    BATCH[c] = "E"
for c in [218, 374, 30, 31, 163, 57, 33, 42]:
    BATCH[c] = "F"

WATCHED_FAULT = {141: "leg track hallucinated onto foreground glass bowl (legs hidden behind counter); knees on bowl rim, feet at bowl bottom, all 15 frames f0-14"}

rows = []
for queue, clips in [("FAIL", FAIL24), ("MARGINAL", MARG29)]:
    for c in clips:
        d = os.path.join(BASE, "video%03d" % c)
        gpath = os.path.join(d, "v%03d_gate_v2.json" % c)
        if not os.path.exists(gpath):
            rows.append({"clip": c, "queue": queue, "batch": BATCH.get(c, "?"),
                         "run": False, "note": "NOT RUN"})
            continue
        j = json.load(open(gpath))
        cj = j.get("cleaned_jumps_px_per_frame", {})
        wname = j.get("cleaned_median_worst_joint_name")
        wval = j.get("cleaned_median_worst_joint")
        wn = cj.get(wname, {}).get("n") if wname else None
        segs = j.get("ok_rate_by_segment", [])
        seg_fail = [s for s in segs if s.get("verdict") == "FAIL"]
        seg_pass_vacuous = [s for s in segs
                            if s.get("verdict") == "PASS"
                            and s.get("in_frame_joints", 1) == 0]
        v = j.get("viewer", {}) or {}
        vw, vj = v.get("viewer_worst_median"), v.get("viewer_worst_median_joint")
        vcv = v.get("viewer_bone_cv_max")
        if c in GATED_OVERRIDE:
            vw, vj = GATED_OVERRIDE[c]
        if c in B_VIEWER:
            vw, vj, vcv = B_VIEWER[c]
        # viewer flicker worst toggles
        vf = v.get("viewer_flicker_worst")
        if isinstance(vf, list) and vf:
            vf_str = "%s %d" % (vf[0].get("joint"), vf[0].get("toggles"))
        elif isinstance(vf, dict):
            vf_str = str(vf)
        else:
            vf_str = "?"
        rows.append({
            "clip": c, "queue": queue, "batch": BATCH.get(c, "?"), "run": True,
            "frames": j.get("frames"),
            "gate": j.get("verdict"),
            "gate_reasons": j.get("fail_reasons") or [],
            "ok_rate": j.get("pose_ok_rate"),
            "worst_joint": wname, "worst_med": wval, "worst_n": wn,
            "teleports": j.get("cleaned_teleports_remaining"),
            "flicker": j.get("flicker_worst_rate"),
            "flicker_joint": j.get("flicker_worst_joint"),
            "face": j.get("face_detected_frames"),
            "cleavage": (j.get("regions_visible_counts") or {}).get("cleavage_visible"),
            "n_segs": len(segs), "seg_fail": len(seg_fail),
            "seg_fail_detail": [(s["segment"], round(s.get("in_frame_ok_rate") or 0, 3),
                                 s.get("worst_body_median_px_per_frame"),
                                 s.get("worst_body_median_joint")) for s in seg_fail],
            "seg_vacuous": len(seg_pass_vacuous),
            "viewer": v.get("viewer_verdict"),
            "viewer_reasons": v.get("viewer_fail_reasons") or [],
            "viewer_worst": vw, "viewer_worst_joint": vj,
            "viewer_flicker": vf_str,
            "viewer_chest_csv": v.get("viewer_chest_line_csv_frames"),
            "viewer_zigzag_csv": v.get("viewer_face_zigzag_csv_frames"),
            "viewer_cv": vcv,
            "viewer_cv_disp": ("— (0 bones drawn)" if (c == 40 and vcv is None)
                               else ("%.3f" % vcv) if isinstance(vcv, (int, float)) else "?"),
            "viewer_tele": v.get("viewer_teleports"),
            "viewer_frames": v.get("viewer_frames_decoded"),
            "watched_fault": WATCHED_FAULT.get(c),
        })

def combined(r):
    if not r["run"]:
        return "NOT RUN"
    if r["watched_fault"]:
        return "WATCHED FAIL"
    if r["gate"] != "PASS":
        return "FAIL"
    if r["viewer"] != "PASS":
        return "MIXED"
    if r["seg_fail"] > 0:
        return "MIXED"
    return "CLEAN PASS"

for r in rows:
    r["combined"] = combined(r)

clean = [r for r in rows if r["combined"] == "CLEAN PASS"]
mixed = [r for r in rows if r["combined"] == "MIXED"]
wfail = [r for r in rows if r["combined"] == "WATCHED FAIL"]
fail = [r for r in rows if r["combined"] == "FAIL"]
notrun = [r for r in rows if r["combined"] == "NOT RUN"]
gate_pass = [r for r in rows if r.get("gate") == "PASS"]
viewer_pass = [r for r in rows if r.get("viewer") == "PASS"]

def fmt_med(v):
    return ("%.1f" % v) if isinstance(v, (int, float)) else "?"

lines = []
lines.append("# T1 rollout through the v3 mocap pipeline — consolidated report (2026-11-06)")
lines.append("")
lines.append("All 53 T1 clips (top-100 FAIL 24 + top-100 MARGINAL 29, from "
             "`~/workspace/video-mocap-audit/fix_queue.json`) re-run through the "
             "rebuilt v3 pipeline (`--only clean,recover,regions,overlay,gate`), "
             "viewer-checked (60 Hz, `--bone-list current`), and watched in motion "
             "(15-frame consecutive sheets, 2+ windows per clip). Nothing delivered "
             "to Jay, nothing pushed to the repo, no Blender. Bar NOT lowered.")
lines.append("")
lines.append("Per-batch reports (source detail): "
             "`ROLLOUT-T1-BATCH-A.md` (FAIL 70,111,133,49,13,112,363,384,8), "
             "`ROLLOUT-T1-BATCH-B.md` (FAIL 166,51,362,365,41,6,172,40,171), "
             "`ROLLOUT-T1-BATCH-C.md` (FAIL 159,47,146,35,119,134 + MARG 139,136,217), "
             "`ROLLOUT-T1-BATCH-D.md` (MARG 130,153,366,52,85,11,141,150,132), "
             "`ROLLOUT-T1-BATCH-E.md` (MARG 17,142,26,48,131,375,128,32,54), "
             "`ROLLOUT-T1-BATCH-F.md` (MARG 218,374,30,31,163,57,33,42).")
lines.append("")
lines.append("## Tally (53 clips)")
lines.append("")
lines.append("| Outcome | Count | Clips |")
lines.append("|---|---|---|")
lines.append("| **CLEAN PASS** (gate PASS + viewer PASS + all segments PASS + watched clean) | **%d** | %s |" % (
    len(clean), ", ".join(str(r["clip"]) for r in clean)))
lines.append("| MIXED (gate PASS but viewer FAIL and/or a segment FAILs) | %d | %s |" % (
    len(mixed), ", ".join(str(r["clip"]) for r in mixed)))
lines.append("| WATCHED FAIL (meters PASS, watch found a fault) | %d | %s |" % (
    len(wfail), ", ".join(str(r["clip"]) for r in wfail)))
lines.append("| FAIL (gate FAIL) | %d | %s |" % (
    len(fail), ", ".join(str(r["clip"]) for r in fail)))
lines.append("| NOT RUN | %d | %s |" % (
    len(notrun), ", ".join(str(r["clip"]) for r in notrun)))
lines.append("")
lines.append("Gate PASS %d/52 run; viewer PASS %d/52 run. "
             "Clean PASS/PASS rate: **%d/52 run (%.0f%%)**." % (
    len(gate_pass), len(viewer_pass), len(clean), 100.0 * len(clean) / 52))
lines.append("")
lines.append("## Per-clip table")
lines.append("")
lines.append("Worst joint = gate's worst well-sampled body median (median px/frame, n jumps). "
             "Viewer worst = the viewer's gated worst median (n>=10, finger tips excluded). "
             "Watched = Y for every run clip (2+ consecutive 15-frame windows each; "
             "sheet windows are in the per-batch reports).")
lines.append("")
lines.append("| Clip | Q | Gate | Viewer | Combined | ok-rate | Worst joint (med, n) | Tele | Flicker (gate) | Face | Cleav | Viewer worst | Viewer flicker | Chest CSV | Zigzag CSV | Bone cv max | Watched |")
lines.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for r in rows:
    if not r["run"]:
        lines.append("| %d | %s | NOT RUN | — | NOT RUN | — | — | — | — | — | — | — | — | — | — | — | N |" % (r["clip"], r["queue"]))
        continue
    lines.append("| %d | %s | %s | %s | **%s** | %.3f | %s %s (n=%s) | %s | %.3f %s | %s/%s | %s | %s | %s | %s | %s | %s | Y |" % (
        r["clip"], r["queue"], r["gate"], r["viewer"], r["combined"],
        r["ok_rate"] if r["ok_rate"] is not None else -1,
        r["worst_joint"], fmt_med(r["worst_med"]), r["worst_n"],
        r["teleports"], r["flicker"] if r["flicker"] is not None else -1,
        r["flicker_joint"], r["face"], r["frames"], r["cleavage"],
        (fmt_med(r["viewer_worst"]) + " " + str(r["viewer_worst_joint"])) if r["viewer_worst"] is not None else "?",
        r["viewer_flicker"], r["viewer_chest_csv"], r["viewer_zigzag_csv"],
        r["viewer_cv_disp"]))
lines.append("")
lines.append("## Clips still failing — with fail reasons")
lines.append("")
lines.append("### FAIL (gate FAIL, %d clips)" % len(fail))
lines.append("")
for r in fail:
    reasons = "; ".join(r["gate_reasons"]) if r["gate_reasons"] else "?"
    extra = ""
    if r["viewer"] != "PASS":
        extra = " | viewer also FAIL: %s" % ("; ".join(r["viewer_reasons"]) if r["viewer_reasons"] else "?")
    lines.append("- **%d** (%s, batch %s): gate %s — %s%s [ok-rate %.3f, worst %s %s (n=%s), tele %s, flicker %.3f %s, face %s/%s, cleavage %s]" % (
        r["clip"], r["queue"], r["batch"], r["gate"], reasons, extra,
        r["ok_rate"], r["worst_joint"], fmt_med(r["worst_med"]), r["worst_n"],
        r["teleports"], r["flicker"], r["flicker_joint"], r["face"], r["frames"], r["cleavage"]))
lines.append("")
lines.append("### MIXED (gate PASS, viewer FAIL and/or a segment FAILs, %d clips)" % len(mixed))
lines.append("")
for r in mixed:
    if r["viewer"] != "PASS":
        vwhy = "; ".join(r["viewer_reasons"]) if r["viewer_reasons"] else "?"
        vpart = "viewer %s — %s" % (r["viewer"], vwhy)
    else:
        vpart = "viewer PASS (MIXED on segments, not the viewer)"
    seg = ""
    if r["seg_fail"]:
        seg = " | %d/%d segments FAIL: %s" % (r["seg_fail"], r["n_segs"],
              ", ".join("[%s-%s] ok-rate %s, worst %s %s" % (a, b, v, w, jn)
                        for (a, b), v, w, jn in r["seg_fail_detail"]))
    lines.append("- **%d** (%s, batch %s): gate PASS (ok-rate %.3f) but %s%s" % (
        r["clip"], r["queue"], r["batch"], r["ok_rate"], vpart, seg))
lines.append("")
lines.append("### WATCHED FAIL (meters PASS, watch found a fault, %d clip)" % len(wfail))
lines.append("")
for r in wfail:
    lines.append("- **%d** (%s, batch %s): gate PASS (ok-rate %.3f), viewer PASS — but %s" % (
        r["clip"], r["queue"], r["batch"], r["ok_rate"], r["watched_fault"]))
lines.append("")
lines.append("### NOT RUN (%d clip)" % len(notrun))
lines.append("")
for r in notrun:
    lines.append("- **%d** (%s, batch %s): pipeline crash in `ensure_h264` — "
                 "`ValueError: int(b'406,')` at `mocap_pipeline.py:137`; ffprobe "
                 "`-of csv=p=0` emits `406,` (trailing comma) for v031.mp4 only. "
                 "Raw CSVs untouched. Pipeline fix owed, then re-run 031. "
                 "Batch F agent did NOT patch the shared pipeline." % (
        r["clip"], r["queue"], r["batch"]))
lines.append("")
lines.append("## What the re-run proved (and what it did not)")
lines.append("")
lines.append("- **The three faults Jay saw on 498 are gone on all 52 run clips, measured "
             "three ways.** Chest-line CSV 0 and face-zigzag CSV 0 on every clip (gate + "
             "viewer + watched sheets). No chest line and no face zigzag drawn anywhere. "
             "The v3 topology (15 body-only pairs, no shoulder line, no pose face chain) "
             "held.")
lines.append("- **0 teleports remaining on every run clip** (gate + viewer). The cut-reset "
             "fix held wherever real cuts exist (real cuts came from `make_segments.py`, "
             "ffmpeg scene gt 0.35 — the numbered `vNNN_segments.json` files were bogus "
             "and were NOT used).")
lines.append("- **The dominant failure is honest sparsity, not bad drawing.** 30 gate FAILs: "
             "most on pose ok-rate only (worst well-sampled body median ≤ 15 on nearly "
             "every clip, teleports 0). The overlays are sparse/empty where the track "
             "does not hold — nothing is drawn where it should not be. The viewer PASSes "
             "on 51 and 40 and 131 are hollow (near-zero bones drawn); the viewer FAILs "
             "are mostly foot-bone stretch (ankle–heel / heel–foot cv 0.53–1.42), visible "
             "by eye on 033 (bones dangling below her feet) and 030.")
lines.append("- **Flicker fails are real and few:** 085 (r_pinky 0.066), 011 (l_elbow 0.051, "
             "viewer 14 vs limit 13 — one toggle), 132 (l_foot 0.070), 374 (l_knee 0.060), "
             "057 (0.051 + flicker 13/12). The flicker gate caught what the old median-only "
             "gate would have passed.")
lines.append("")
lines.append("## Findings the parent needs (from the batch reports)")
lines.append("")
lines.append("1. **133 and 134 are not person videos — not mocap-able.** 133 is a Blender "
             "screen recording (Snorlax-like 3D model, then a wireframe sphere with Blender "
             "UI); 134 is a Blender tutorial screen capture. Their low pose counts are "
             "correct behaviour. Re-tracking cannot fix them; they do not belong in the "
             "mocap queue.")
lines.append("2. **384's segment-3 'PASS' tracks her shadow**, not her body (camera films "
             "her shadow on pavement; tracker locks onto it). The viewer foot-bone cv "
             "(up to 1.061) caught the stretching shadow feet.")
lines.append("3. **141's leg track is hallucinated onto a foreground glass bowl** (legs "
             "hidden behind a counter). Meters PASS; the watch fails it. Recorded as "
             "WATCHED FAIL, not a clean pass. 141's clip PASS also hides 13/24 failing "
             "per-segments (a 23-cut cooking montage).")
lines.append("4. **26 tracked the background dancer** (two-person clip, single-person "
             "pipeline — foreground untracked). 146 is two women (face mesh + leg bones "
             "on the left woman only). Multi-person clips need the per-person treatment, "
             "not the single-person pipeline.")
lines.append("5. **Gate quirk — vacuous PASS on empty segments.** 133's segment [72,128], "
             "134's two empty segments, and 141's f1821–1880 segment report PASS with 0 "
             "in-frame joints and ok-rate None. A no-data segment should not PASS. "
             "Also 142's seg 1 is degenerate (0 in-frame joints).")
lines.append("6. **Viewer merge artifact (verdicts unaffected).** The merged "
             "`viewer_worst_median` in the gate JSON is the *ungated* top joint for 111 "
             "(4.89 l_thumb, a finger tip; gated 4.86 r_knee), 136 (13.42 r_foot n=9; "
             "gated 9.19 l_heel), and 217 (14.46 l_index, a finger tip; gated 7.79 "
             "l_eye_in). The viewer itself computes the gated value correctly (checked "
             "in `viewer_report.json`); those batches' merge step took the max over "
             "`per_joint` instead of `jumps.worst_median`. This table uses the gated "
             "values for those three. All three are viewer PASS either way.")
lines.append("7. **Gate worst-joint pick includes pose face landmarks** (047 l_eye_out, "
             "217 l_eye_in) — face landmarks are in the worst-joint pool although the "
             "face is not a body joint. Worth a look, not a verdict-changer (both clips "
             "fail on ok-rate anyway).")
lines.append("8. **Arm-angle meter vs. watched sheets:** the three passing clips in Batch A "
             "show 8.6–16.2 s both-arms->60°, but the watched sheets show real poses "
             "(hands in hair, selfie arm, yoga flow) — the meter alone cannot tell a "
             "T-pose from arms-up activity.")
lines.append("9. **Small face-mesh misplacements, seen while watching, none verdict-changing:** "
             "166 (on back of head ~5 of 16 face frames), 6 (one-frame flash on torso), "
             "172 (on hand 2 frames), 40 (on backside 1 frame), 17 (on back of head when "
             "bent face-down). 217's torso box is misplaced on the arched pose (stable, "
             "not jumping). 32's left elbow misplaced f78–89. 150's face track dies after "
             "f22 (21/373 — black face mask defeats the landmarker).")
lines.append("10. **Pipeline bug — 031 not run.** `ensure_h264` crashes on v031.mp4's ffprobe "
              "csv output (`406,` trailing comma). Fix the ffprobe parsing (strip the "
              "comma / use a different output format), then re-run 031 through v3. Do not "
              "hand-patch around it per clip.")
lines.append("11. **Open question — viewer bone-cv bar for tiny bones.** The viewer bone-cv "
              "fails are all short foot bones (means 12–43 px, cv 0.545–1.424 vs the 0.5 "
              "bar). Does the 0.5 cv bar need a floor for tiny bones, like the jump "
              "medians got? NOT decided here; the fails stand as-is. (Batch D flag.)")
lines.append("12. **218 was already v2-cleaned** (33 `_ok` cols + Nov 5 `.pre-v2` backups) "
              "despite the brief saying raws were never cleaned. Batch F restored the "
              "true raw from `.pre-v2` (md5-verified) and re-ran once — its gate is from "
              "a single clean of true raw.")
lines.append("")
lines.append("## Incidents during the rollout (all recovered, none hidden)")
lines.append("")
lines.append("- VM restarted/rebooted ~02:07–02:08 mid-batch (Batch B's 006 run, Batch E's "
             "run, Batch D's 052 recover, Batch F's 030 clean). Half-cleaned CSVs were "
             "restored from `.pre-v2` and re-run; completed work survived in the workspace. "
             "Batch B's agent recovered on its own; Batch E needed a resume agent.")
lines.append("- `/tmp` (512 MB tmpfs) hit 100% full from viewer outputs — later batches moved "
             "viewer out-dirs into the workspace (`batch-c-viewer/`, `viewer_tmp/`, "
             "`batchF_viewer_out/`). Nothing was deleted from other batches.")
lines.append("- 139 stalled on a truncated `v139_h264.mp4` left by a killed run (`ensure_h264` "
             "reuses it unchecked) — deleted, re-transcoded (3,715 frames verified), ran clean.")
lines.append("- 159's sheets were short (20/37) — rebuilt, now 37.")
lines.append("- Batch F's run log lost its tail (057/033/042 GATE lines never flushed) when the "
             "loop shell vanished; all gate JSONs on disk are complete and timestamped in "
             "sequence — verdicts above are from the JSONs.")
lines.append("")
lines.append("## Next steps (for the parent)")
lines.append("")
lines.append("1. Fix the `ensure_h264` ffprobe parsing bug, then re-run 031 through v3 "
             "(it is the only T1 clip not run).")
lines.append("2. Decide the viewer bone-cv floor question (finding 11) — it decides whether "
             "the foot-bone cv FAILs (153, 366, 052, 085, 142, 26, 32, 030, 033, 374, 042, "
             "041, 362, 384) are real or a meter artifact on tiny bones.")
lines.append("3. Decide the vacuous-PASS gate quirk (finding 5) — empty segments should not PASS.")
lines.append("4. The 10 clean PASS/PASS clips (070, 049, 008, 6, 159, 130, 150, 17, 375, 54) "
             "are the proven T1 set. The 11 MIXED clips need a better track or a meter "
             "decision (foot-bone cv), not a bar change. The 30 FAILs need re-tracking "
             "(pose recovery / better tracking), not a bar change. 133 + 134 are not "
             "mocap material and should leave the queue.")
lines.append("")

out = "\n".join(lines)
with open(os.path.join(BASE, "ROLLOUT-T1-2026-11-06.md"), "w") as fh:
    fh.write(out)
print(out[:2000])
print("...")
print("clean=%d mixed=%d wfail=%d fail=%d notrun=%d gate_pass=%d viewer_pass=%d" % (
    len(clean), len(mixed), len(wfail), len(fail), len(notrun), len(gate_pass), len(viewer_pass)))
print("WROTE ROLLOUT-T1-2026-11-06.md, %d bytes" % len(out))
