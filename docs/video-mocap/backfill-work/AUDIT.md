# Backfill audit — old tracked videos (2026-11-04)

Scope: tracked videos numbered 1–142 only. Excluded (other running jobs, not duplicated here):
47 recovered videos (6,7,8,11,12,13,16,17,23,26,27,29,30,31,32,33,34,35,40,41,42,45,46,47,48,49,51,52,54,57,59,70,85,89,94,98,99,111,112,113,119,120,121,124,126,128,130),
video 44 (still failed, private per FDown, private tool not used), videos 143–152 (recent, full-frame),
the 9-new-links batch, the 1A7e single, and the 5 Bodiedbyshibbbsss links batch (numbers not yet assigned).

## What already exists for 1–130 tracked (82 videos)
- Body pose CSV: present for ALL 82 (original pass, every 2nd frame; videos 1–5 under descriptive
  filenames spine-stretch-tasha, hip-glute-front-makyia, mocap-jiggle-calypso, group-dance-step,
  hip-openers-aida; videos 37/50 as v37_pose.csv / v50_pose.csv). No pose file is actually missing.
- Face/eye/lip/hands/body-params: present for ALL 82 from the back-catalog pass, but SAMPLED only
  (every 3rd frame, ~10 fps, max 640 px wide) and the face file is a DERIVED table only
  (blink, gaze, brow, jaw, pucker...) — it does NOT contain the 478-landmark face mesh and does
  NOT contain the 52 blendshape categories. That is the genuine missing part.
- Per-video REPORT.md / motion-notes JSON: absent for 1–130 (only the root motion-notes.json
  entries and face-mocap-index.md exist). Compiled reports are generated from those existing
  records in this backfill; no content is invented for them.

## Classification (from face-mocap summary JSONs)
- Full face+eye+lip, face detected >=50% of sampled frames: 30 videos —
  3, 9, 14, 18, 22, 39, 43, 50, 53, 55, 56, 62, 65, 66, 69, 73, 74, 75, 83, 87, 91, 92,
  100, 105, 108, 110, 117, 122, 125, 127.
  DECISION: these get full-frame face mesh (478) + 52 blendshapes + eyes/lips re-tracking,
  because a face lesson is actually present. Hands 2x21 and body params come as a byproduct
  of the same run and are kept; existing sampled tracks are NOT deleted.
- Partial face (>0% but <50%): 17 videos — face layer exists sampled; full-frame face
  re-tracking would mostly add empty rows. NOT re-run; documented as partial in reports.
- No face frames (0%): 35 videos — face turned away / phone-obscured / glare / out of frame
  per the back-catalog index, NOT a missing file. NOT re-run; re-running the same detector
  does not create a face that is not visible. Values are never filled in.
- Pose detection <70% of sampled frames: 24 (0.47), 63 (0.484), 90 (0.293), 118 (0.605),
  129 (0.603). DECISION: NOT re-run. These are detector-limited (the detector misses on
  those framings); their pose rows already exist sampled, and a full-frame re-run with the
  same detector does not fix detection. Recorded as thin-pose in their reports.
- Hands in no frame: 2, 25, 36, 91, 106 (per back-catalog index) — hands out of frame /
  not visible, not a missing file. NOT re-run except where the video is also face-rich
  (91 is face-rich, so it gets hands 2x21 from the face run anyway).
- Videos 131–142: already full-frame (pose, face mesh, blendshapes, eyes/lips, hands,
  body params, REPORT.md, motion-notes JSON). NOT re-run. 131's body params exist
  (v131_body_params.csv); body widths there are honestly NOT MEASURABLE per its report.

## Backfill plan
1. Full-frame face re-tracking for the 30 face-rich videos above, max 640 px wide
   (same width cap as the sampled pass, for speed; frame rate is the upgrade, not resolution).
2. Compiled REPORT.md + motion-notes JSON for all 82 videos 1–130, from root
   motion-notes.json (label/motion/owner/caption) + face-mocap summaries + pose stats.
   Content descriptions come only from those records; where a record is silent, the
   report says so instead of inventing content.
3. Master index notes updated for backfilled videos at the end (single careful write,
   arithmetic asserted).

## Corrections found during backfill (2026-11-04)
- MASTER INDEX CORRUPTION, videos 1–5: the index gives all five the same owner/share/canonical
  (PRTY DEPT., share 1DsLTdsscA, reel 2146447042923797 — which is video 130's link). The original
  motion-notes records matched by video number give the correct values, e.g. video 1 = Tasha
  Philips / share 14toBTCGsQo, video 3 = Calypsodreamsss / share 1A2kjqtFeP / reel 1771480213931507.
  Compiled reports use the motion-notes values and flag the mismatch. The index itself was NOT
  rewritten in this job because sibling jobs (47-batch, new links) are writing it concurrently;
  a patch file + apply script are left at backfill-work/index_patch.json / apply_index_patch.py
  for the parent to apply once siblings finish.
- VALIDATION, video 69 (full 4-model tracker, 640 px): 233 frames — pose 230/233, face mesh
  201/233, blendshapes 201/233, eyes/lips 201/233, hands 208/233, body params 230/233.
  Full-frame face rate (86%) is higher than the sampled 50% rate, as expected from 3x sampling.
- SPEED DECISION: the 4-model tracker ran ~1.3 s/frame with sibling jobs competing, so the
  remaining 29 face-rich videos run FACE-ONLY (mesh + blendshapes + eyes/lips) at 640 px.
  Pose/hands/body-params already exist sampled for those videos and are not the missing part;
  the missing part was exactly the mesh + blendshape categories.
- SOURCE FIX PENDING: videos 3 (mocap-jiggle-calypso-h264.mp4) and 9 (v09-calypso-hampton-h264.mp4)
  were logged NO-SOURCE by the runner's filename patterns (hyphen vs underscore in -h264 names).
  They are queued for a second face-only pass with explicit sources after the main run.

## Completion (face re-tracking)
All 30 face-rich videos now have full-frame face mesh (478) + 52 blendshapes + eyes/lips
at 640 px in backfill-work/fullface/, plus video 69's full 4-model set (pose/hands/body-params).
Final two: video 125 — 2,240 frames, face 1,890; video 127 — 396 frames, face 245.
Runner log ends ALL-DONE. Compiled reports for all 30 carry a full-frame addition note.
