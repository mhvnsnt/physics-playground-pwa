# Lane 4 — GAPING — INDEX UPDATE (for reconciliation)

Date: 2026-11-05. Lane agent: Acts-25 lane 4 (finisher turn). Adults only; technical notes only.

## Reconciliation status: 4 entries TRACKED, 1 entry FAILED

Four clips were tracked by this lane and may be merged into
`~/workspace/mocap-library/MASTER-INDEX.json` using the exact entries below.
One clip (430) is FAILED — its entry is a failure record, NOT a tracked clip.
No MASTER-INDEX edit was made by this lane; the coordinator merges from this file.

## Reserved numbers (lane-4 claim, 428-432)

| Number | Folder | Status | Source | Creator (page-stated) |
|--------|--------|--------|--------|-----------------------|
| 428 | `~/workspace/video-mocap/video428/` | TRACKED — full video | Pornhub viewkey 6754b41548543 | Rodrigo Amor |
| 429 | `~/workspace/video-mocap/video429/` | TRACKED — episode window 10800-13002 | Pornhub viewkey 6655b74aa52b0 | alexbreecooper |
| 430 | `~/workspace/video-mocap/video430/` | FAILED — original + 1 replacement failed; partial retained | Pornhub viewkey 66a46f529f2fb (original); 69898be39a045 (replacement, failed) | Ksu Colt (original); blondpeche (replacement) |
| 431 | `~/workspace/video-mocap/video431/` | TRACKED — episode window 450-3600 | Pornhub viewkey 6529cffdd2a65 | apocalypsex369 |
| 432 | `~/workspace/video-mocap/video432/` | TRACKED — episode window 450-3600 | Pornhub viewkey 65c3a36c60f52 | NowFaceBaby |

## Numbers explicitly NOT reused

- 1-375: MASTER-INDEX entries.
- 376-391: FB-batch folders (tracked or FAILED placeholders).
- 392-396: lane 5 claim (butthole winking). 397-401: lane 2 claim.
  402-406: lane 3 claim. 407-427: Stars-v2 job (video407 tracked by
  another agent in parallel; not touched by this lane).

## Exact index entries (TRACKED — merge as written)

- video: 428
- share_url / canonical_url: https://www.pornhub.com/view_video.php?viewkey=6754b41548543
- owner: Rodrigo Amor (as stated on the source page)
- status: TRACKED
- mp4: `v428.mp4` (54,256,437 B, H.264 1920x1080, 30 fps, 123.17 s, 3695 frames,
  SHA-256 72aede1ae39ed4f9d38e2a0fd2119457c022a5bb574fb653dea16418dac72e01)
- motion_type_derived: `gaping`
- motion_label: aperture hold/release; 4 hold episodes E1 f600-1053 (peak f900),
  E2 f1054-1386 (peak f1220), E3 f1799-2188 (peak f1944), E4 f2189-2548
  (peak f2400); ordinal aperture proxy only (0/1/2), never cm
- track_counts: pose 3405/3695; face_mesh 1900/3695; face_blendshapes 1900/3695
  (no tongue column); eyes_lips 1900/3695; hands 1524/3695 (1 hand: 1273,
  2 hands: 251); body_params 3695 rows
- face_peaks: mouthPucker 0.9984 @f122; eyeLookUpLeft 0.9986 @f870;
  browInnerUp 0.9925 @f982; jawOpen 0.9252 @f736; blinks 48
- aperture_channel: `v428_aperture.csv` (15 rows, sampled every 10 s + segment mids)
- segments: `segments_labeled.json` (12 segments; intro card f0-94 non-person)
- overlay: `overlays/v428_overlay.mp4` (3695 frames, 1920x1080, 0 decode errors)
  + 6 peak stills (f0122, f0736, f0900, f0982, f1944, f2400)
- report: `video428/REPORT.md`; proxies: `v428_jiggle_volume.json`
  (volume proxy mean 0.50548, std 0.22366, n=1564, relative index only)
- lane: `acts25-lane4-gaping`

- video: 429
- share_url / canonical_url: https://www.pornhub.com/view_video.php?viewkey=6655b74aa52b0
- owner: alexbreecooper (as stated on the source page)
- status: TRACKED (episode window only — see not_tracked)
- mp4: `v429.mp4` (132,931,172 B, H.264 1280x720, 30 fps, 433.4 s, 13002 frames,
  SHA-256 808bccfdbf6c0a05ace54184d2ae52b66bcf1dde8a1cc7e998d21dfc82029c00)
- motion_type_derived: `gaping`
- motion_label: aperture hold/release; 1 wide-hold episode E1 f12150-13002
  (peak f12150), hold to end of video, no release observed in-window;
  frames 10800-12149 toy-engaged, aperture not in free display;
  ordinal aperture proxy only (0/1/2), never cm
- track_counts (window frames 10800-13002, 2202 rows): pose 2041/2202;
  face_mesh 32/2202; face_blendshapes 32/2202 (no tongue column);
  eyes_lips 32/2202; hands 459/2202 (1 hand: 339, 2 hands: 120);
  body_params 2202 rows
- face_peaks: mouthPucker 0.941 @f10806; browDownLeft 0.9553 @f10809;
  eyeLookUpLeft 0.8758 @f10818; blinks 0 (face visible f10800-10831 only)
- aperture_channel: `v429_aperture.csv` (6 rows, sampled every 15 s)
- segments: `segments_labeled.json` (4 framing sub-segments in-window)
- not_tracked: frames 0-10799 (prep/toy handling), owed as follow-up
- overlay: `overlays/v429_overlay.mp4` (2202 frames, 1280x720, 0 decode errors)
  + 4 peak stills (f10806, f10818, f12150, f12600)
- report: `video429/REPORT.md`; proxies: `v429_jiggle_volume.json`
  (volume proxy mean 0.22476, std 0.17126, n=2035, relative index only)
- lane: `acts25-lane4-gaping`

- video: 431
- share_url / canonical_url: https://www.pornhub.com/view_video.php?viewkey=6529cffdd2a65
- owner: apocalypsex369 (as stated on the source page)
- status: TRACKED (episode window only — see not_tracked)
- mp4: `v431.mp4` (145,970,975 B, H.264 1280x720, 29.97 fps, 563.4 s, 16885 frames,
  SHA-256 b140d9363025a40f2dc4b909c0c01d81abc03dff5bcfa246519090addbc26fa0)
- motion_type_derived: `gaping`
- motion_label: aperture hold/release; E1 f450-1350 partial hold (peak f1350),
  E2 f2250 wide hold single sample (peak f2250), E3 f3600 wide hold at window
  end (peak f3600); E2/E3 extents NOT claimed beyond the viewed frame;
  ordinal aperture proxy only (0/1/2), never cm
- track_counts (window frames 450-3600, 3150 rows): pose 2008/3150;
  face_mesh 385/3150; face_blendshapes 385/3150 (no tongue column);
  eyes_lips 385/3150; hands 1332/3150 (1 hand: 1104, 2 hands: 228);
  body_params 3150 rows
- face_peaks: eyeLookUpLeft 0.9973 @f474; jawOpen 0.8932 @f474;
  browDownRight 0.9455 @f486; mouthSmileRight 0.9005 @f818; blinks 3
- aperture_channel: `v431_aperture.csv` (8 rows, sampled every 15 s)
- segments: `segments_labeled.json` (7 framing sub-segments in-window)
- not_tracked: frames 0-449 and 3601-16884, owed as follow-up
- overlay: `overlays/v431_overlay.mp4` (3151 frames, 1280x720, 0 decode errors;
  clean single-writer re-render after a two-writer collision corrupted the
  first render — see lane notes in the study section) + 9 peak stills on disk
  (f0474, f0818, f0917, f1800, f2225, f2250, f3090, f3433, f3600)
- report: `video431/REPORT.md`; proxies: `v431_jiggle_volume.json`
  (volume proxy mean 0.52019, std 0.25422, n=1002, relative index only)
- lane: `acts25-lane4-gaping`

- video: 432
- share_url / canonical_url: https://www.pornhub.com/view_video.php?viewkey=65c3a36c60f52
- owner: NowFaceBaby (as stated on the source page)
- status: TRACKED (episode window only — see not_tracked)
- mp4: `v432.mp4` (113,240,296 B, H.264 1290x720, 30 fps, 621.8 s, 18655 frames,
  SHA-256 376165c5a2218dd8f825dcbed22dc177d7484c931a7d0de9494c1d34dde488bf)
- motion_type_derived: `gaping`
- motion_label: aperture hold/release; E1 f900 partial, single viewed sample
  (peak f900); NO wide-hold episode visible in any 15 s sample inside the
  window — window is toy-engaged throughout; free hold display, if any, is
  in the NOT TRACKED remainder; ordinal aperture proxy only (0/1/2), never cm
- track_counts (window frames 450-3600, 3150 rows): pose 2973/3150;
  face_mesh 978/3150; face_blendshapes 978/3150 (no tongue column);
  eyes_lips 978/3150; hands 1843/3150 (1 hand: 1631, 2 hands: 212);
  body_params 3150 rows
- face_peaks: mouthPucker 0.9908 @f450; eyeLookUpLeft 0.9931 @f927;
  browInnerUp 0.9708 @f1426; mouthSmileRight 0.9312 @f926; blinks 59
- aperture_channel: `v432_aperture.csv` (8 rows, sampled every 15 s)
- segments: `segments_labeled.json` (2 framing sub-segments in-window)
- not_tracked: frames 0-449 and 3601-18654 (incl. floor kneeling sequence
  from ~t=300 s), owed as follow-up
- overlay: `overlays/v432_overlay.mp4` (3151 frames, 1290x720, 0 decode errors)
  + 8 peak stills on disk (f0450, f0897, f0900, f0927, f1010, f1426, f2341, f3467)
- report: `video432/REPORT.md`; proxies: `v432_jiggle_volume.json`
  (volume proxy mean 0.24449, std 0.10287, n=2965, relative index only)
- lane: `acts25-lane4-gaping`
- provenance note: 432's window tracking + overlay were run by a parallel
  agent during this turn; this lane verified the CSVs (3150 rows x 6),
  ran `lane4_finish.py`, viewed the window samples, wrote the aperture CSV,
  segment map, and REPORT.md, and verified the overlay (0 decode errors).

## Exact index entry (FAILED — do NOT mark as tracked)

- video: 430
- share_url / canonical_url: https://www.pornhub.com/view_video.php?viewkey=66a46f529f2fb
- owner: Ksu Colt (as stated on the source page)
- status: FAILED
- download_error (original, 4 attempts): attempt 1 — 71% then 240 s timeout;
  attempt 2 — "Redirection detected; the video may be deleted or require login";
  attempt 3 — "Unable to extract title"; attempt 4 — m3u8 "HTTP Error 410: Gone",
  then "unable to download video data: HTTP Error 474: Client Error"
- download_error (replacement viewkey 69898be39a045, blondpeche, 360 s, 2 attempts):
  attempt 1 — "Failed to parse JSON ... No video formats found!";
  attempt 2 — "unable to download video data: HTTP Error 474: Client Error"
- mp4: none (partial `v430_orig_failed.mp4.part` + `.ytdl` retained, 87,532,800 B)
- motion_type_derived: `gaping` (intended; NOT tracked)
- record: `video430/FAILED.md`
- lane: `acts25-lane4-gaping`

## Duplicate-check record

- MASTER-INDEX scanned for gaping lane labels: no match.
- All 5 final viewkeys + the replacement viewkey grepped against
  MASTER-INDEX.json and all video-mocap CLAIM.txt / INFO.txt / REPORT files:
  0 matches — all new, none re-sent.
- No share code, reel ID, or post ID was downloaded, so no duplicate
  download occurred.
- Search results that were aggregator / torrent / leak / mirror pages
  were rejected without download and without attribution; no performer
  name from those pages is recorded here.

## Files produced by this lane (this turn + prior lane-4 turn)

- `~/workspace/acts-25-work/ACTS25-STUDY.md` (lane 4 section appended;
  other lanes' sections untouched)
- `~/workspace/acts-25-work/lane4-gaping_INDEX-UPDATE.md` (this file)
- `~/workspace/acts-25-work/lane4_sourcing.md` (sourcing + finish log)
- `~/workspace/acts-25-work/lane4_ph_search_gaping.json`
  (official Pornhub search result, discovery record)
- `~/workspace/acts-25-work/lane4_finish.py` (stats + peaks + proxies)
- `~/workspace/acts-25-work/lane4_overlay.py` (overlay video + peak stills)
- `~/workspace/acts-25-work/lane4_stills.py` (peak stills only, no re-encode)
- `~/workspace/acts-25-work/lane4_make_window_tracker.py` (window tracker maker)
- `~/workspace/acts-25-work/lane4_prep432.sh`, `lane4_watcher.sh`
  (432 prep; tracker chaining watcher — both finished, no longer running)
- `~/workspace/video-mocap/video428/` … `video432/`: per-clip CSV sets,
  aperture CSVs, segment maps, jiggle/volume JSONs, REPORT.md files
  (428/429/431/432), FAILED.md (430), overlay videos + peak stills
  (428/429/431/432, all verified 0 decode errors).
