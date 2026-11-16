# Video 2110 — INDEX UPDATE

- **Video:** 2110
- **Share:** https://www.facebook.com/share/r/1FWfuQFd6w/
- **Canonical reel:** https://www.facebook.com/reel/4575303206052572
- **Uploader:** Yeahimtyeshae (same poster as 899 / 902 / 2111)
- **Status:** RECOVERED + MOCAP DONE — gate FAIL / viewer FAIL (thin, not wrong)
- **Recovered:** 2026-11-07 ~22:27 via GetFVid reels page (https://getfvid.io/facebook-reels-downloader), first link, no login/account/install/captcha. See FAILED.md for the recovery note.

## File

- `v2110.mp4` — 1,558,587 B, SHA256 `97a315824836a0d32ac461ad77be3299ca19efa3b264d7f245636438e01d36a4`
- H.264, 576x1024, 30 fps, 11.377 s, 341 frames, AAC audio
- Source: GetFVid HD 720p MP4 (Facebook's own file, not re-encoded)

## Content

- One woman, one take, no cuts (single segment f0–340)
- Filmed from behind in close-up the whole clip; face never shown
- White spaghetti-strap top + tight pink/red pants, long braids, pink "Yeahimtyeshae" watermark
- Hip/twerk dance: standing back view, 3/4 side view with hand on hip (~f90), bends over toward camera with buttocks filling the frame (~f180–187), arms up to hair (~f188+), extreme close-up twerk to the end
- Audio: "Dolly Babe · Pink Blush (Remix) [feat. Megan Thee Stallion]" (per the earlier signed-in check)

## Mocap (v3, full pipeline, 2026-11-08 ~05:24 UTC)

- **Gate verdict: FAIL** — `v2110_gate_v2.json` (final numbers, merged track — see pipeline incident note)
  - pose ok-rate 0.429 < 0.60
  - flicker: l_ear ok toggles 0.059 of frame pairs > 0.05
- **Viewer verdict: FAIL** — `viewer/viewer_gate.json` (341/341 frames decoded continuously)
  - flicker on 7 pose face joints (l_ear 20 toggles, 6 more at 18; limit 17) — face landmarks hallucinated on her hair/braids, toggling on/off
  - face-zigzag CSV 51 frames (f47–56 + f81–121), pixel green in face box 0 frames — NOT a visible defect (old20 meter, same as 900)
  - bone stability: eye/mouth bone-length cv 0.53–0.66 (hallucinated face bones wobble)
  - chest line: Hough reports 6 frames, but the lines are at −81° (near-vertical, 351–385 px) — that is the SPINE bone, not a horizontal chest line; CSV chest count 0. False positive, same class as the known Hough issue.
- Pose detected 266/341 main pass; pose_recover (0.3 retry) recovered 31 → 297/341 (final merged track; the first gate run measured 0.401 on the unmerged track — see incident note)
- Cleaned worst median 3.0 l_ear; teleports 0 after cleaning (raw 1,158); joints ok 4,855/11,253
- Face mesh 51/341 — all hallucinated on hair (watched f90 sheet: blue dots on braids, no face)
- Eyes/lips 0/341 — NOT a face-retarget source
- Hands 0/341 (100 raw hand frames, all dropped by the wrist gate)
- No ankle/heel/foot joint survives cleaning; shoulders/elbows barely (l_elbow n=9)
- First second: pose 28/30, face 0/30 — locks on immediately
- Arm angle L median 44.4°, R 32.4°, both above 60° longest 0.67 s — NOT T-posed/frozen arms
- Body-part range px: head 258.6, arms 175.7, torso 41.0, legs 151.5
- Regions: hip_visible 10/341, breast/cleavage/buttock/mons 0
- Folded/occluded unusable frames: 193/341
- View correction flips front/back repeatedly (side 27, back 142, front 97) — the tracker misreads her back as front when she bends/turns

## Watch (5×15 consecutive-frame sheets: f0, f90, f180, f240, f300)

- Thin, not wrong. No skeleton in most frames; where drawn, a few dots or one spine line, roughly placed.
- f0: no skeleton anywhere. f90: blue face-mesh dots on her braids + one green spine line, roughly on her body; on the final overlay the recovered frames also draw her raised right arm (shoulder→elbow→wrist) in the later frames of the sheet, following her actual arm — roughly correct, not wrong. f180: buttocks fill the frame, no skeleton; then arms-up back view, no skeleton. f240: a few scattered red dots, no bones. f300: extreme close-up twerk, no skeleton.
- The three 498 faults: chest line ABSENT, face zigzag NOT visible in pixels, flicker present only on hallucinated face points (body joints 0–6 toggles, all under limit).

## Verdict

**FAIL/FAIL — honestly thin. NOT a retarget source as-is.** Same family as 902 / 2111 (from behind, close-up, face away). RTMW candidate (the 903-split pilot proved RTMW finds legs/hips/feet where MediaPipe finds nothing on this kind of clip).

## Outputs

- `v2110_overlay_v2.mp4` — 4,477,691 B, SHA256 `90b99e7e6b7ae549e6500761dc6b80470cba717b3ae79d7c68bf8839c455822f`, H.264 (mpeg4) 576x1024, 30 fps, 341f, 11.367 s (final render, merged track; the first render was 4,419,783 B, SHA `558f7860…`, on the unmerged track)
- `v2110_gate_v2.json`, `v2110_clean_v2.json`, `v2110_pipeline_v2.json`
- `v2110_pose.csv` (merged after pose_recover), `v2110_pose_retry.csv`, `v2110_pose_recovery.json`
- `v2110_face_mesh.csv`, `v2110_face_blendshapes.csv`, `v2110_eyes_lips.csv`, `v2110_hands.csv`, `v2110_body_params.csv`, `v2110_body_regions.csv`, `v2110_body_regions_summary.json`
- `viewer/viewer_gate.json`, `viewer/viewer_report.json`, `viewer/sheets/` (23× 15-frame sheets)
- `pipeline.log`, `pipeline2.log`, `pipeline3.log` (see ROLLOUT file for the exit-120 incident)

## Pipeline incident (recorded, not hidden)

Two FULL pipeline runs died before finishing. **CORRECTED 2026-11-08 ~06:05 (delayed completion notice for run 1): run 1 did NOT die silently with exit 120 — it finished track + pose_recover + clean + recover and died in stage_regions on `OSError(122, 'Disk quota exceeded')` writing its CSV (EXIT=1; the traceback arrived garbled by a "lost sys.stderr" artifact, which is why the early log reads looked like a silent mid-pose_recover death).** Run 2 DID exit 120 with its log ending at pose_recover retry frame 180 and no traceback — still unexplained, but it ran while the quota flake was active (the flake also killed a shell redirect minutes later), so quota is a plausible contributor; the 120 code matches no `sys.exit` in the pipeline source. VM was under extreme memory pressure at the time (three RTMW tracking jobs ~1 GB each + the Blender feet-end render running; 154 MB free). The documented `--only clean,recover,regions,overlay,gate` re-run completed cleanly (EXIT=0).
- **Merge-loss catch (found by verification, fixed):** run 2's re-track OVERWROTE run 1's merged pose.csv, and run 2 died in pose_recover before re-merging — so the first gate/viewer ran on the RAW 266-frame track (ok-rate 0.401, face 41). Caught by checking the recovered frames' detected flags (0/13). Fix: `--only pose_recover,clean,recover,regions,overlay,gate` (`pipeline4.log`, EXIT=0) — the merge restored (13/13 recovered frames detected, gate 297 frames, ok-rate 0.429, face 51). The viewer was re-run on the final overlay. All numbers in this file are the FINAL merged-track numbers. The verdict never changed (FAIL either way).
