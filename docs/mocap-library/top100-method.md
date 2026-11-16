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
