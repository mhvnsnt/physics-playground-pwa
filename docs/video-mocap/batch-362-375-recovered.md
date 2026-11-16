# Facebook batch 362–375 recovered — FAILED → TRACKED (side-chat follow-up)

**Result: 6 videos, all FAILED in batch 361–375, now TRACKED.**
**Parent batch:** `batch-361-375.md` / `batch-361-375.json` (commit 56f3c4e),
where these 6 were the 6 FAILED entries. This file records their recovery;
it does NOT rewrite that batch's original FAILED status as if it never happened.
Local source files (NOT in this repo): `~/workspace/video-mocap/videoNNN/REPORT.md`,
`RECOVERED.md`, `videoNNN_motion_notes.json`, and CSVs per video, plus
`~/workspace/video-mocap/fb-batch-362-375-recovered-summary.json`.
No raw video, image, .blend, GLB, key, or cookie is landed in this batch.
Machine-readable companion to this file: `batch-362-375-recovered.json` in this folder.

**Master-index rule — read before reconciling:** do NOT overwrite
`~/workspace/mocap-library/MASTER-INDEX.json` / `.md` with this batch.
Sibling batches write that index concurrently. At reconciliation, APPEND
the 6 entries in `batch-362-375-recovered.json`, flipping status
FAILED → TRACKED, and recompute totals from the list — do not paste
totals over a newer total.

**Recovery route (all 6):** FDown.vn public link box, live-browser route,
highest DIRECT MP4 offered. 1080P was Render-only and was NOT counted as a
download. No login, no private-video tool, no paywall bypass, no yt-dlp retry.
Actual pixels are ffprobe values, never the FDown quality label.
Video 365 nuance, stated plainly: FDown's share link said 'private video,
use the Private Video Downloader tool' — that tool was NOT used; the
canonical user-video link in the same public box succeeded. No
private-video bypass is claimed.

**Tracker limits, carried over (do not soften them):**
- Tracker = MediaPipe Pose (33) + Face (478-mesh + 52 blendshapes) + eyes/lips
  + Hands (2×21) + selfie-mask body parameters. There is NO tongue column:
  any visible tongue is reference only, never tracked.
- Jiggle values are mask-width proxies only, never true tissue movement.
  Body widths are pixel / normalised estimates, never tape measurements.
- Not-visible is recorded as not-visible, never invented. Face / hand counts
  below frame counts mean the detector dropped out on those frames.

## Tracked — 6 (recovered)

| Video | Reel / video ID | Size / format | Frames | Pose | Face mesh / blendshapes | Hands | Motion |
|---|---|---|---|---|---|---|---|
| 362 | 1633995028468906 | 2,481,272 B, H.264 576×1024, 25.0 fps, 29.954 s | 748 (nominal 749) | 397/748 | 8/748 | 355/748 (244 one, 111 two) | Indoor club/bar posing + walk |
| 363 | 915484651531130 | 7,513,919 B, H.264 720×1280, 25.0 fps, 19.734 s | 491 (nominal 493) | 320/491 | 53/491 | 250/491 (174 one, 76 two) | Posing/turning + mannequin cutaway (2 segments) |
| 365 | 127354398202548 | 3,448,786 B, H.264 640×800, 30.0 fps, 18.83 s | 556 (nominal 565) | 535/556 | 0/556 | 25/556 (21 one, 4 two) | Stage/club pole-area posing |
| 367 | 1605145504690598 | 3,085,043 B, H.264 720×1280, 30.0 fps, 19.267 s | 578 (nominal 578) | 578/578 | 576/578 | 578/578 (496 one, 82 two) | Mirror selfie, restroom |
| 371 | 961645320106160 | 2,001,280 B, H.264 720×1280, 30.0 fps, 12.4 s | 372 (nominal 372) | 363/372 | 136/372 | 240/372 (170 one, 70 two) | Bedroom walk + pose |
| 375 | 1800611914686298 | 11,445,221 B, H.264 720×1280, 30.0 fps, 62.761 s | 1879 (nominal 1883) | 1877/1879 | 0/1879 | 711/1879 (569 one, 142 two) | Living-room dance, mostly back-to-camera |

### 362 — recovered

- Share: https://www.facebook.com/share/r/14sn4whtRVP/
- Canonical: https://www.facebook.com/reel/1633995028468906/
- Source mp4 (local only): `v362.mp4`, SHA-256
  `bcb9d6d852d4ec922fe1a2ba00cb750cfac3d202cab6724cae836d209538b75e`
- Motion label: FEMALE single-subject, indoor club/bar, bent-over back-to-camera posing then standing facing camera and walking. One continuous take under the gt(0.35) threshold; the detector flags at frames 1-2 are the opening frames, not a mid-clip cut, so no segment split is made.
- Segments: 0-747: one continuous take, no mid-clip cut (detector flags at frames 1-2 are opening frames only). Female single-subject, club/bar posing and walk. Face 8/748 (face away most of clip); pose gaps are close crops and back-view frames.
- Recovery: FDown.vn public link box, share link worked, highest DIRECT MP4 (720P HD label; actual pixels from ffprobe below, never the label). 1080P was Render-only, not counted.
- Motion-notes: `video362_motion_notes.json`, check frames in REPORT.md.

### 363 — recovered

- Share: https://www.facebook.com/share/r/1JCPbsn782/
- Canonical: https://www.facebook.com/reel/915484651531130/
- Source mp4 (local only): `v363.mp4`, SHA-256
  `84c6201aa1534a0d17481b920b3f4920700bcc3b010c4002a04a412f2762e9c7`
- Motion label: TWO SEGMENTS. Segment A (frames 0 to ~182): FEMALE single-subject posing/turning indoors, black top and patterned skirt. Segment B (frames ~183 to 490): NON-PERSON product cutaway, kept and labelled — a mannequin head with long wavy hair being handled/combed; a handler's hand/arm is visible but the subject is a mannequin, not a person. Cut at ~frame 183 (7.32 s) found with gt(0.2) scene detection; the gt(0.35) detector missed it. Verified with probe frames 175 (woman) and 200 (mannequin).
- Segments: 0-~182: female single-subject posing/turning. ~183-490: non-person product cutaway (mannequin head, hair handled/combed), kept and labelled, never deleted.
- Recovery: FDown.vn public link box, share link worked, highest DIRECT MP4 (720P HD label; actual pixels from ffprobe below). 1080P was Render-only, not counted.
- Motion-notes: `video363_motion_notes.json`, check frames in REPORT.md.

### 365 — recovered

- Share: https://www.facebook.com/share/v/14vnLatrUf2/
- Canonical: https://www.facebook.com/steve.yell.1/videos/127354398202548/
- Source mp4 (local only): `v365.mp4`, SHA-256
  `95aef7e22a450731c03d5852c7fb823f0ce93ad062beca7254ced143ba46a8e9`
- Motion label: FEMALE single-subject, stage/club pole area, crouched and kneeling back-to-camera posing, turning, squatting by a pole. One continuous take, no scene cuts under gt(0.35). Face 0/556 (face away/profile throughout); hands 25/556 (hands mostly on floor/pole, low detection).
- Segments: 0-555: one continuous take. Female single-subject, stage posing by a pole. Face not visible in track (0/556); hands rarely detected.
- Recovery: FDown.vn public link box: share link gave 'This is a private video. Please use the Private Video Downloader tool' — that tool was NOT used. Canonical user-video link https://www.facebook.com/steve.yell.1/videos/127354398202548/ in the same public box succeeded, highest DIRECT MP4. NOT a reel. No private-video bypass claimed.
- Motion-notes: `video365_motion_notes.json`, check frames in REPORT.md.

### 367 — recovered

- Share: https://www.facebook.com/share/r/1ETRcTJCHA/
- Canonical: https://www.facebook.com/reel/1605145504690598/
- Source mp4 (local only): `v367.mp4`, SHA-256
  `abbcef90b83afa5d2e7341ed2560104baa6be32ea6b7346d0510840f664270ea`
- Motion label: FEMALE single-subject, mirror selfie in a restroom, striped jumpsuit, phone in hand, slight posing/turning, on-screen text overlay. One continuous take, no scene cuts under gt(0.35). Face 576/578, hands 578/578.
- Segments: 0-577: one continuous take. Female single-subject, mirror selfie posing.
- Recovery: FDown.vn public link box, share link worked, highest DIRECT MP4 (720P HD label; actual pixels from ffprobe below). 1080P was Render-only, not counted.
- Motion-notes: `video367_motion_notes.json`, check frames in REPORT.md.

### 371 — recovered

- Share: https://www.facebook.com/share/r/1EjGa16P4Q/
- Canonical: https://www.facebook.com/reel/961645320106160/
- Source mp4 (local only): `v371.mp4`, SHA-256
  `7fb4353a0936a08a41ab2edfc045081b85eaa3304832081cb59be700cb58eff9`
- Motion label: FEMALE single-subject, bedroom, blue outfit, walking toward camera, turning, posing. One continuous take, no scene cuts under gt(0.35). Face 136/372 (face away at start/end, visible mid-clip); pose 363/372.
- Segments: 0-371: one continuous take. Female single-subject, bedroom walk and pose.
- Recovery: FDown.vn public link box, share link worked, highest DIRECT MP4 (720P HD label; actual pixels from ffprobe below). 1080P was Render-only, not counted.
- Motion-notes: `video371_motion_notes.json`, check frames in REPORT.md.

### 375 — recovered

- Share: https://www.facebook.com/reel/1800611914686298/
- Canonical: https://www.facebook.com/reel/1800611914686298/
- Source mp4 (local only): `v375.mp4`, SHA-256
  `2a91e78ca087a868237bfda567c7a906e9aa9de908b845b07783df826abaca43`
- Motion label: FEMALE single-subject, living-room dance, mostly back-to-camera, turning, hip movement, long hair, 62.76 s. One continuous take, no scene cuts under gt(0.35). Face 0/1879 (face away throughout); hands 711/1879.
- Segments: 0-1878: one continuous take. Female single-subject, living-room dance, mostly back-to-camera.
- Recovery: FDown.vn public link box, reel link worked, highest DIRECT MP4 (720P HD label; actual pixels from ffprobe below). 1080P was Render-only, not counted.
- Motion-notes: `video375_motion_notes.json`, check frames in REPORT.md.

## Not in this landing

- No retarget to Adri / Kiriko original is claimed for any video in this
  batch. Retarget is owed, pending a retarget job on the tracked CSVs.
- No video is claimed live, playable on a phone, or served. This batch is
  docs / index only; the served lab is unchanged by it.
- Master-index totals are NOT updated here (see reconciliation rule above).
- Video 370's frame-exact shot split is a separate follow-up and is NOT
  in this landing.
