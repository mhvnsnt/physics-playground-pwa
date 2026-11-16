# Lane 1 — DILDO INSERTION (solo) — INDEX UPDATE (reconciliation)

Date: 2026-11-04/05. Lane agent: Acts-25 lane 1.

## Entries to add to MASTER-INDEX.json

NONE. Zero clips were tracked by this lane, so no new index entries
exist to reconcile. Do NOT add placeholder entries for the 5 owed clips.

## State verified at check time (for the reconciler)

- MASTER-INDEX.json: 375 videos, numbers 1–375 continuous, no gaps.
  Statuses: 241 TRACKED, 135 FAILED (one entry counted in the file's
  own tally; reconciler to re-count from the file, not from this note).
- No existing entry carries a solo toy / dildo-insertion lane label
  (motion_label / motion_type_derived scan: no match). Nothing was
  re-tracked and nothing was re-labelled.
- `~/workspace/video-mocap/video*` folders 376–391 are already taken
  by the FB 15-link batch (batch15). Next free numbers: 392, 393,
  394, 395, 396. No folders were created by this lane, so no number
  is claimed by a placeholder.
- No FDOWN-LIST entry from this lane: no Facebook link was supplied
  for this lane, so no download was attempted and no "Cannot parse
  data" error occurred here.

## When links arrive (reconciliation template)

For each arriving clip, add one entry with exactly these fields:

- video: <next free number, 392+ in arrival order>
- share_url / canonical_url: <verbatim link as sent, plus canonical
  reel/post URL as resolved — never a guessed URL>
- owner: <only if the source page itself states it; otherwise empty>
- status: TRACKED (only after CSVs + REPORT.md + overlay exist in
  `~/workspace/video-mocap/videoNNN/`) or FAILED (with download_error
  = exact yt-dlp error text)
- mp4: `vNNN.mp4`
- motion_type_derived: `dildo_insertion_solo`
- motion_label: <technical only: posture, rhythm, weight-shift,
  hold/release episodes, toy-shape class — no graphic detail>
- track_counts: pose / face_mesh / face_blendshapes (no tongue
  column) / eyes_lips / hands / body_params, each as counted rows
  over total frames
- segments: <segment map per the segment-split rule>
- lane: `acts25-lane1-dildo`

## Files produced by this lane

- `~/workspace/acts-25-work/ACTS25-STUDY.md` (lane 1 section; file
  created by this lane — other lanes append, do not overwrite)
- `~/workspace/acts-25-work/lane1-dildo_INDEX-UPDATE.md` (this file)

No video folders, CSVs, overlays, REPORT.md files, or motion-notes
files were produced by this lane.
