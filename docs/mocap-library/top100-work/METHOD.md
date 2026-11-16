# Top-100 All-Round Method

Saved 2026-11-04 ~23:21 at Jay's order ("save that as a way to do whatever this is called").
This is the standing method for picking, studying, and mocapping the best clips
in the library — used first for the Top 15, then for the Top 100.

## Name
**Top-100 All-Round Method** — the best-clips all-round library method.

## The method, in order

1. **Measure coverage from disk, never by feel.** For every tracked video
   folder, read the pose, face-mesh, and hands CSVs and count `detected`
   frames over total frames per track. A CSV's row total is NOT a detection
   count. Handle every CSV/JSON layout in the library; where CSVs differ,
   use motion-notes JSON counts or REPORT.md counts, and say which source
   was used. Record the scope (how many folders the format covered).
2. **Rank by mean coverage.** Score = (pose% + face% + hands%) / 3.
   "Best all round" means all three tracks strong in the same clip.
3. **Creator diversity cap.** Take the creator from each folder's own
   owner field (REPORT / motion-notes / index entry) — never guessed from
   a filename. Cap at most 4 clips per creator in the 100, so one creator
   cannot fill the list.
4. **Face-only clips go on a separate face-specialists list.** A clip whose
   pose rows are extrapolation (hands ≈ 0, body not visible) is a face
   clip, not an all-round clip. It is still valuable — just listed
   separately, never ranked as all-round.
5. **Gap-fill, never claim.** For each picked clip, verify the full deeper
   pass exists: pose 33, face mesh 478 + 52 blendshapes, eyes/lips table,
   hands 2×21, body params, jiggle/volume proxy, segment map (segment-split
   rule). Re-run whatever track is missing. Never claim a missing track.
6. **Apply the catalogs + the 10 study angles, per clip.** Faces catalog
   (which entries the clip actually covers, peak values + frame numbers),
   acts catalog (system level, lead-subject-only, never averaged across
   cuts/subjects), and the 10 angles: pose, face, eyes, lips, hands,
   segmentation, depth estimate (relative only), optical flow/rhythm,
   jiggle proxy, frame check.
7. **Retarget note per clip.** Best model first: Adri for thick/bounce/hip/
   body motion, original Kiriko for face/lean posing, Qhala where her rig
   fits — with the clip's limits stated.
8. **Source more like them.** For the top creators, find additional public
   clips in the same motion families (Facebook share/reel, TikTok, X
   creator-posted clips, direct public video pages). Normal free route
   only, duplicate-check share code AND reel/post ID first. Paywalled,
   sign-in-gated, or leak-only clips stay OWED for Jay to send a link for
   — never worked around, never substituted with another performer's clip.
9. **Gaps list.** What the set still cannot teach (tongue, cheek suck/puff,
   lip bite isolated, head tilt-back, solo-act clips, two-person+face
   pairings), with the exact clip kinds that would fill each gap.
10. **Stage, then land.** Text and docs only in the repo (rankings, study,
    research, method) — never raw video, CSVs, GLBs, or model files.
    Small chunked commits, per-item verification, HEAD checked after.
    Nothing is called landed until the land job verifies it.

## Standing honesty rules (apply to every run of this method)
- No cm, no mass from pixels, no tongue column invented.
- Cheek suck/puff read 0.0 everywhere — a tracker fix, not a footage fix.
- Not-visible is recorded, never invented or filled in.
- Short perfect clips rank high on coverage alone — always show frame
  count beside the score, and name the long workhorses separately.
- Stills are not motion; an authored sequence is labelled AUTHORED,
  never called tracked motion.

## Addendum — how this ranking pass (2026-11-04, top-100) applied the method

Recorded by the ranking subagent so the numbers in TOP100.md / TOP100.json
can be reproduced exactly. The method above stands; this addendum only
pins down the numbers and the orders that arrived after 23:21.

- **Score used:** mean(pose, face, hands detected rates) + gap bonus
  (+0.02 per distinct rare/authorable catalog entry measurably covered,
  max +0.06). The gap bonus is a tie-breaker-scale nudge, not a rewrite
  of the mean. Example: video 151 scores 1.02 (mean 1.00 + 0.02).
- **Cap used:** 4 per recorded owner string; 8 for owner-unrecorded
  (blank is not one creator, diversity there is unverifiable — flagged).
  PRTY DEPT. capped at 4 and flagged: its canonical reel IDs are
  known-corrupted, so it is treated as one recorded owner pending audit.
- **Face-only definition used:** pose rate < 0.20 and face rate >= 0.50.
  Under that definition the specialists list is EMPTY in this library
  (only 3 clips have pose < 0.20 at all, none with face >= 0.50, because
  MediaPipe pose still detects head/shoulders on cropped face clips).
  The method's step-4 wording ("pose rows are extrapolation, hands ≈ 0,
  body not visible") was also checked: no top-100 clip was moved to
  specialists on that basis either — face clips like 143 still carry
  real head/shoulder pose detections, not extrapolated rows. A face-strong
  list (face rate >= 0.90, top 20) is published instead, labelled
  face-strong, never face-only.
- **10 study angles used:** the parent task's list — pose, face, eyes,
  lips, hands, body params, silhouette, rhythm, jiggle proxy, segment
  structure. (Step 6 above lists segmentation / depth estimate /
  optical flow / frame check instead of body params / silhouette /
  segments; depth estimate and optical flow were NOT computed in this
  pass and rhythm is recorded as "not computed" — never guessed.
  A future pass should compute optical flow / rhythm and relative depth
  and add them as angles 11–12 rather than silently swapping the list.)
- **Models order, 2026-11-04 ~23:24 (Jay, replying to video 136):**
  the top-15 clips are retargeted onto Adri, original Kiriko
  ("Kimiko" read as Kiriko — no Kimiko model is on file), and Pond;
  ALL nude full body on all clips, one model per clip, mixed across
  the three. Qhala is deferred from that pass. This supersedes step 7's
  "Qhala where her rig fits" for the top-15 pass only.
- **Qhala's own set, 2026-11-04 ~23:25 (Jay):** Qhala gets 5 NEW clips
  of her own, not among the 15 assigned, not previously retargeted for
  her, nude full body, picked from this top-100 pool. Named first picks:
  153 and 052. Variety: posing+hip sway, dance, walk/turn, talking+sway,
  one face-strong clip, different creators where possible.
- **Landing:** method + top-15 ranking were ordered to land 2026-11-04
  ~23:21; the full top-100 files land when the coordinator finishes
  staging them. Landing is text/docs only, by the land job — this
  ranking job pushes nothing.
