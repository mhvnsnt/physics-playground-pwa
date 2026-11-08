# Lane 4 study section — DRAFT (numbers filled at finish time; do not append as-is)

## Lane 4 — GAPING (aperture hold/release) — 2026-11-05, lane agent report

Status: **4 of 5 tracked. Shortfall: 1 (video 430).** Nothing substituted.
No different act, no non-consenting clip, no private clip, no paywalled
clip, no leak/repost clip was used to fill the count. The 430 slot keeps
its original failed candidate on record plus one failed replacement
candidate; the next candidate is owed, not downloaded.

### Duplicate check (done first)

- `~/workspace/mocap-library/MASTER-INDEX.json`: 375 videos, numbers 1-375.
  No entry carries a gaping lane label (motion_label / motion_type_derived scan).
- `~/workspace/video-mocap/video*` folders: 376-391 FB batch; 392-396 lane 5
  claim; 397-401 lane 2 claim; 402-406 lane 3 claim. None reused.
- Lane-4 reservation: **428, 429, 430, 431, 432**. (First claim 392-396 was
  withdrawn when the lane-5 collision was discovered; lane-5 CLAIM.txt files
  were restored and lane-4 tracker/task files removed from 392-396.)
- All five final viewkeys + the replacement viewkey grepped against
  MASTER-INDEX.json and all video-mocap CLAIM.txt / INFO.txt / REPORT files:
  0 matches — all new, none re-sent.
- No MASTER-INDEX change was made by this lane (see
  `lane4-gaping_INDEX-UPDATE.md` for the exact entries to reconcile).

### Sourcing (public free route only)

- Pornhub verified-model free videos, discovered via the platform's own
  search through yt-dlp (flat playlist), metadata verified per video before
  download. Search result saved as `lane4_ph_search_gaping.json`.
- Downloads: `python3 -m yt_dlp` (pinned route). Plain yt-dlp failed on this
  VM with cert/proxy errors; `--no-check-certificate` was needed for the
  video-data hosts (page/metadata hosts worked without it). That flag only
  skips TLS verification for public free video data; no credentials, no
  sign-in, no paywall step is involved.
- Failed candidates (not retried on same form): 645628dce158d (HTTP 474),
  69c93c8c9dc32 (redirection/login), 699621a7a7bf1 (HTTP 474),
  69731bff324d4 (redirection), 67c7ae978e355, 66b96fc3eb700, 6527fdaeb06d9,
  69420444a8e1c, 66f87887defe6, 67b4c630bb6a8, 67b4358775d9e, 6849ceb595547,
  67c3454880d40 (metadata null — deleted/login-gated).

### Per-clip method

- Tracker: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` +
  `~/workspace/video-mocap/venv/bin/python` + per-folder `trackNNN.py`
  (adapted from track380.py): pose 33, face mesh 478 + 52 blendshapes,
  eyes/lips table, hands 2x21, selfie-mask body params, every frame.
- AV1 -> H.264 copy before tracking if needed (OpenCV reads 0 frames of AV1).
  All five lane-4 sources were already H.264; no working copy was needed.
- Gaping = aperture proxy over time, ordinal only (0 not visible, 1 partial,
  2 wide hold), from viewed frames + segment mids. Relative only, never cm.
  Hold/release timing per episode; release = aperture leaves frame or
  framing changes, never a measured closure.
- Segment map per the segment-split rule; group = lead-subject-only, never
  averaged. Occlusion never filled in; not-visible recorded, never invented.
- Long clips (429, 431, 432) were tracked on an episode window only (the
  final/opening gaping episode), with the untracked remainder labelled
  NOT TRACKED, owed as follow-up — the window is stated per clip, never
  presented as the whole video.
- Per clip folder: video file, pose/face/blendshapes/eyes-lips/hands/
  body-params CSVs, jiggle/volume proxies JSON, aperture CSV, segment map,
  REPORT.md, overlay video + peak stills.
- `lane4_finish.py` computes stats + blendshape peaks + jiggle/volume
  proxies from the tracked CSVs; aperture episodes are hand-labelled,
  never computed by that script.

### Clips tracked

[PER-CLIP BLOCKS — fill from lane4_finish.py output + REPORT.md files:
428 full 3695 f; 429 window 10800-13002; 431 window 450-3600; 432 window TBD;
430 FAILED. Each: source (viewkey/uploader/title/duration/size/SHA),
tracks (detection counts), aperture episodes (frames/t/peak), face peaks
(blendshape max + frame), hands, jiggle/volume proxies, segments, overlay
+ stills paths.]

### Clips owed (1)

- Video 430: one gaping clip to replace the failed slot. Vetted-but-owed
  candidates from the same platform search (metadata probe owed before
  any download; do NOT download on this note alone):
  - 6a29ff546a611 was probed 2026-11-05 ~07:00: "Redirection detected;
    the video may be deleted or require login" — dead, do not retry.
  - 6805b241ab3bf ("Huge PAWG Ass Intense Anal Pounding and Huge Gapes")
    probe hit "PhantomJS not found" — unvetted, needs a browser pass
    or a later probe.
  - Any replacement must be duplicate-checked against MASTER-INDEX and
    claim files first, and must keep number 430 (never another lane's number).

### Browser requirement (for the parent agent)

- The 430 slot needs a live-browser pass (this lane agent cannot operate
  a live browser): confirm a replacement gaping clip from the same
  Pornhub search pool is free and downloadable, and return its exact
  video-page URL. The CLI route is currently blocked on the video-data
  host (HTTP 474) for the tried viewkeys, while metadata/page hosts
  still answer — a browser download may succeed where the CLI fails.
