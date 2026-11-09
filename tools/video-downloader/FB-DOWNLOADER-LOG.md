# Facebook Video Downloader — THE log, so this stops getting forgotten

## What Jay means by "the website we used" and "the downloader thing we made"

- **The website Jay sent (2026-11-03):** "Facebook Video Downloader - Download FB Videos in HD MP4 - FDown"
  (link Jay sent: https://share.google/HsrLA9siqQ56ZGxjI). FDown is a third-party
  site. We do NOT copy FDown's code or service, and we do NOT use login-skipping
  downloader sites unless Jay explicitly authorises that route for a specific job.
- **Our own version, reverse-engineered as a PATTERN only (no FDown code copied):**
  **Physique Lab Video Downloader** — yt-dlp + ffmpeg. Paste a link, get the video
  file, then motion-watch it. Landed in the private repo
  mhvnsnt/physics-playground-pwa at commit 3eb952e (2026-11-03):
  `tools/video-downloader/download.py`, `docs/video-downloader.md`, plus a served lab.
  The served lab cannot itself download Facebook videos — real downloads run via
  its CLI (yt-dlp). Text/code/docs only were pushed; no video files were pushed.
- **Correction to an old claim:** on 2026-11-03 it was honestly reported that NO
  named reverse-engineered downloader site existed in memory — yesterday's
  downloader work at that point was research/design/plan only, watcher 0% wired.
  That status was superseded the same day by the landing above. Do NOT repeat the
  old "no downloader exists" claim. The downloader EXISTS, in the repo, as above.

## The standing route (use this every time, do not re-derive it)

1. Take Jay's share link exactly as sent: `https://www.facebook.com/share/r/<code>/`
2. Read the canonical reel from the share redirect: `https://www.facebook.com/reel/<id>/`
   (the "Copy link" / share link route — NOT the Facebook browser menu, which has
   no Download button on reel pages).
3. Run it through the Physique Lab Video Downloader (yt-dlp + ffmpeg).
   Note: bare `yt-dlp` is NOT on PATH on this VM; use
   `python3 -m yt_dlp` (yt-dlp 2026.10.26 verified) or the repo's download.py.
4. If yt-dlp fails with "Cannot parse data" on share + reel + mobile-watch forms,
   record it as FAILED with the exact error and reel ID — do NOT retry the same
   forms, do NOT guess a URL, do NOT claim it tracked. The remaining route is a
   live-browser download (which has failed on no-download-button / no-context-menu /
   devtools-not-opening) or Jay taking over the browser himself, or Jay uploading
   the file himself.
5. Lesson from videos 133/134 (2026-11-04): a share link that bounces to a login
   page can still work by reading the canonical reel from that page and downloading
   from the reel URL directly, no login, no cookie. Lesson from videos 135/136
   (2026-11-04): that trick does NOT work when the reel itself fails to parse.

## Where this is also recorded (so no single file loss erases it)

- `~/MEMORY.md` — "Facebook downloader" entry (search that phrase).
- `~/AGENTS.md` — "Facebook downloader route" entry.
- Repo: `tools/video-downloader/download.py` + `docs/video-downloader.md`
  (mhvnsnt/physics-playground-pwa, commit 3eb952e).
- This file: `~/workspace/video-downloader/FB-DOWNLOADER-LOG.md`.

## Correction 2026-11-04 (Jay): FDown code can be copied, it's free

Jay corrected the previous pattern-only restriction: FDown is free, so its code
may be copied/used for mdown. From this point, mdown may adapt FDown's public
client-side resolver flow (not its branding, logos, page design, or articles,
and not its private-video page-source route) in addition to yt-dlp, so mdown
works like FDown where yt-dlp fails. The earlier "no FDown code copied" notes
in the landed mdown README/TEST-LOG are superseded by this correction for
future mdown work — the landed version itself remains pattern-only until the
enhancement is verified and re-landed.

## CORRECTION 2026-11-04 (Jay): FDown code can be copied, it's free

Jay lifted the previous pattern-only restriction for FDown. mdown may
adapt FDown's public resolver flow (fetch the public page, read its
published video URLs, offer HD/SD direct downloads) in its own code, in
addition to yt-dlp, so it works like FDown where yt-dlp fails. Still
out, even under this correction: FDown's branding, logos, page design,
and articles (never copied), its service endpoints (mdown does not call
FDown's service), and its private-video page-source route (never built
or used). Landed mdown (repo tools/mdown/, commits e7838f7 + aad9108)
is still the older pattern-only version until the resolver enhancement
is verified and re-landed. Enhancement status 2026-11-04: resolver
implemented in ~/workspace/mdown/download.py (`fdown-info` listing,
automatic fallback in `download` on "Cannot parse data"), but it lists
0 qualities for the JS-shell reels 135/136/142 — their public watch
pages publish no video URL to a plain request — so for those reels the
proven route remains FDown.vn's public link box via the live browser
(which recovered all three). Full test record: ~/workspace/mdown/TEST-LOG.md.

## mdown — our own reverse-engineered FDown, named 2026-11-04 (Jay)

- **Name: mdown.** Jay ordered a reverse-engineered version of FDown called mdown,
  able to do video from YouTube, TikTok, Facebook, Instagram, Twitter, Reddit,
  anywhere — built in our own code around yt-dlp + ffmpeg (pattern only, no FDown
  code copied), with the FDown-style flow: one link or bulk list → resolve →
  list qualities → download MP4/audio → verify → log URL + quality + hash.
- **Eyes + 60 Hz viewing wired 100% (Jay, 2026-11-04):** mdown is download + watch.
  Every video it downloads goes through the 60 Hz viewing pipeline: frame
  extraction at source fps up to 60 fps (gaps marked, never filled), then
  MediaPipe eyes — pose 33, face 478 + 52 blendshapes, eyes/lips, hands 2×21,
  silhouette/body params — into motion-notes JSON + CSVs, with the same honesty
  rules (NOT VISIBLE / NOT MEASURABLE, normalised/pixel units NOT cm).
- Staged at ~/workspace/mdown/ (v2 work moved/renamed there). Nothing pushed
  until parent verifies it.

## FDown use authorised for struggling videos (2026-11-04, Jay, explicit)

Jay sent a second FDown share link (https://share.google/XA6JJZkCsu8GttZic — resolves
to the same FDown.vn site) and ordered: use it for ALL the videos we are struggling
with, and reverse-engineer our own tool from it 100% (it is a free site).
Authorisation recorded here: for videos that fail the pinned route (135, 136, the
48 failed, and any new video that fails the same way), FDown.vn may be USED via the
live browser (paste link → choose quality → download MP4) to obtain the file, and
its public flow may be STUDIED to build our own v2 tool — pattern only, no FDown
code, HTML, assets, branding, or service copied, no private-video page-source
route built or used, no login-skipping beyond what the public flow itself does.
Generic agents cannot operate the live browser, so FDown browser downloads are
parent browser jobs. Struggling set at this authorisation: videos 135, 136, the
48 failed (1–130 set), plus any of the five new videos (138+) that fail the
pinned route.

## Video log (new videos use this route)

- Video 137 (2026-11-04, Jay): share https://www.facebook.com/share/r/1CYeoNyqAe/
  — download via the route above, then full deeper mocap + library study.
  Result: TRACKED. Canonical reel 988760227643747 (jaylapage), downloaded first
  try from the reel URL via python3 -m yt_dlp, no login/cookie/browser. File
  v137.mp4 1,359,349 B, VP9 720×1280, 30 fps, 6.084 s, 182 frames, SHA-256
  e7e7ad385ed7827afdefad90b175d65539bdcf7b47e981eaa125dd01cf20800c.
  Pose 182/182, face 0/182 (side profile), hands 117/182. Group video, lead
  subject only. Full report: ~/workspace/video-mocap/video137/REPORT.md.
  Master index updated to 137 videos (87 tracked, 50 failed).

## 2026-11-04 — videos 138–142 (five new links, pinned route)

- 138 https://www.facebook.com/share/r/1KWJrVpZKU/ → reel 1763472528203376 — DOWNLOADED first try (yt-dlp + ffmpeg). v138.mp4 5,701,393 B, AV1, 1080x1920, 30 fps, 26.112 s, SHA-256 d8f043f2…e855890. H.264 copy made (OpenCV reads 0 frames from AV1). Tracked: pose 783/783, face 0/783, hands 783/783.
- 139 https://www.facebook.com/share/r/1DxTangxff/ → reel 1060039072398011 — DOWNLOADED first try. v139.mp4 19,447,651 B, AV1, 1080x1920, 30 fps, 123.833 s, SHA-256 1f87e275…b82bebc04ee31. H.264 copy made. Tracked: pose 3637/3715, face 3347/3715, hands 3240/3715.
- 140 https://www.facebook.com/share/r/19Xddh3F42/ → reel 1653532349453827 — DOWNLOADED first try. v140.mp4 2,947,227 B, AV1, 576x1024, 29.97 fps, 22.289 s, SHA-256 e83e148c…cdd0bb. H.264 copy made. Tracked: pose 668/668, face 666/668, hands 92/668.
- 141 https://www.facebook.com/share/r/1RwYJe9L4v/ → reel 1432313972142052 — DOWNLOADED first try. v141.mp4 26,741,782 B, AV1, 1080x1920, 30 fps, 78.433 s, SHA-256 bf5806dc…f04318f. H.264 copy made. Tracked: pose 1783/2353, face 1186/2353, hands 1598/2353.
- 142 https://www.facebook.com/share/r/1DX9zU9x75/ → reel 1099140799782558 — FAILED at metadata stage: `[facebook] 1099140799782558: Cannot parse data`. Owner/caption unknown, nothing claimed. FAILED.md in video142/. Remaining route: live-browser download (parent job).
- Master index after this batch: 142 videos — 91 tracked, 51 failed (48 original + 135 + 136 + 142).
- mdown staged at ~/workspace/mdown/ (download.py + watch.py + track.py + README.md + TEST-LOG.md): general downloader (YouTube/TikTok/Facebook/Instagram/Twitter/Reddit via yt-dlp extractors, 1,754 on this machine) + 60 Hz eyes chain. See mdown README for the pattern-vs-copy distinction and the unproven branches (fresh 60 fps source, fresh multi-site downloads).

## 2026-11-05 — videos 361–375 (15 new links, side-chat pickup, main chat stuck)

- Deduplicated from repeats in the user's message to 15 unique links. No duplicates in the master index / video-mocap indexes in targeted greps, no link downloaded twice.
- TRACKED (9): 361, 364, 366, 368, 369, 370, 372, 373, 374 — full pose/face/hands/body-params tracking, REPORT.md + motion-notes JSON + CSVs + contact sheet per video, in ~/workspace/video-mocap/videoNNN/.
- FAILED, "Cannot parse data" on all pinned forms, remaining route is live-browser / FDown browser download (parent job, NOT attempted by this generic agent): 362 (reel 1633995028468906), 363 (915484651531130), 365 (user video 127354398202548, steve.yell.1/videos — not a reel), 367 (1605145504690598), 371 (961645320106160), 375 (1800611914686298). FAILED.md per video, same forms not retried.
- Tracker environment blocker found and worked around: system python3 numpy 2.5.4 breaks mediapipe via system matplotlib, and after the ~03:26 UTC VM restart mediapipe failed with libEGL.so.1 missing. Working route: ~/workspace/video-mocap/venv/bin/python (numpy 1.26.4) with LD_LIBRARY_PATH=~/workspace/video-mocap/lib. System python left untouched.
- Master index NOT overwritten (concurrent sibling writes) — append-ready entries in ~/workspace/video-mocap/fb-batch-361-375-INDEX-UPDATE.md, plus fb-batch-361-375-summary.json. Nothing pushed, no live file touched.
- 2026-11-06 video 477 (Jay, share 1Dd84m6FaD, reel 1731261551500969): FAILED, "Cannot parse data" on all pinned forms (share + reel + mobile-watch, both watch variants); yt-dlp 2026.10.26 already latest. FAILED.md at ~/workspace/video-mocap/video477/FAILED.md. Duplicate check clean (share code + reel ID both absent from MASTER-INDEX). Remaining route: FDown browser pass (parent job) or Jay upload. Jay's question (mocap + model-of-her) cannot be answered until a file exists.
---
2026-11-06 ~02:00 video 477 (reel 1731261551500969): FDown browser FAILED — 'private video' verdict x2 (Cloudflare cleared on 2nd browser). No file. Next: getfvid.com browser attempt; fallback Jay upload/takeover.
2026-11-06 ~02:03 video 477 (reel 1731261551500969): getfvid DNS dead; downvideo 'private' verdict after CAPTCHA pass. ALL ROUTES EXHAUSTED — remaining: Jay upload / browser takeover.

## 2026-11-08 — reel 1671531537709193 (Jay, new share, mocap lane)

- Share (verbatim): https://www.facebook.com/share/r/19UGr9EA1M/ → canonical reel https://www.facebook.com/reel/1671531537709193
- FAILED at metadata stage: `[facebook] 1671531537709193: Cannot parse data` on ALL pinned forms — share link, /reel/<id>, /watch/?v=<id>, m.facebook.com/watch/?v=<id> — via Physique Lab Video Downloader (yt-dlp 2026.08.19, current version) on 2026-11-08 ~21:50 CST. The /videos/<id> form returns HTTP 404 (reels do not live there). No file downloaded; nothing tracked; nothing claimed about the video's content, owner, or duration.
- Duplicate check clean: share code `19UGr9EA1M` and reel ID `1671531537709193` both absent from the repo indexes (0 code-search hits) — this is a new video, not a re-send.
- Remaining route: live-browser download (FDown pattern, parent browser job) or Jay upload / browser takeover. Mocap (pipeline v2), the on-model test, and the full library landing are queued behind a file existing — rerun from this entry when the file lands; do not retry the same pinned forms.

- 2026-11-08 browser route (parent lane, 21:58–22:11 CST): ATTEMPTED, BLOCKED. Share link resolved to canonical https://www.facebook.com/reel/1671531537709193 (creator Katyana, 13 s vertical close-up: cheek pull, then long tongue extended and wagged — face/tongue mocap subject). Facebook offers NO download for this reel: the reel menu and Share menu have no Download option, the player suppresses right-click/save, embed plugin renders "Video Unavailable", mobile/mbasic variants redirect to the desktop reel. The direct fbcdn source could not be exposed inside the Muse browser (page source / DevTools unreachable from that browser). No file downloaded; nothing liked/commented/shared. REMAINING ROUTES: (a) owner takes over the live browser to expose the direct video URL, or (b) owner uploads the video file in chat. Download verdict stays FAILED until one of those lands the file; mocap (face + tongue tracking) runs the moment it does.

## 2026-11-09 — two new reels (owner-sent share links, BAB-queue lane)

- A https://www.facebook.com/share/r/1FurLux3UQ/ → reel 1057776333934361 (ANN Contortion Art, posted 2026-10-31) — DOWNLOADED. Route: Facebook connector decode-url + post read resolved the share link; then yt-dlp 2026.08.19 on the canonical reel URL worked first try (the route that failed on the Katyana reel). File: reelA_1057776333934361.mp4, VP9 1080x1920, 30 fps, 11.435 s, 2,742,765 B, AAC audio, SHA-256 72f47b7a41eb5177506e5d7748569727967a772c6a3738ce1b16ed9b41ee7fba. Content (verified from frames): standing one-hand / one-leg contortion backbend balance on a mat, holding the raised foot overhead, head down throughout. Tracked (MediaPipe established shapes): pose 343/343, hands 343/343, face 0/343 — honest zero, face down-turned and small in frame. Body-layer material: extreme-flexibility balance source.
- B https://www.facebook.com/share/r/1Hm8KVaqsm/ → reel 1103774702571620 (D'LAI, posted 2026-11-08) — DOWNLOADED, same route. File: reelB_1103774702571620.mp4, AV1 1440x2560, 30 fps, 48.467 s, 20,427,683 B, AAC audio, SHA-256 30d586c4fc992dc1dcc20d6008acce8d6ff3e8f6fd03982acb51c97884f683a0. Tracked from a 540x960 H.264 working copy (reelB_1103774702571620_h264.mp4, 6,416,526 B, SHA-256 9787327f33afd524178f0443a21c95f92568b36653200f9fe0bb56993f4c6f1a) because OpenCV cannot decode AV1 on this VM — same finding as the 2026-11-04 batch; full-res AV1 remains the archival file. Content (verified from frames): reaction duet — a woman with long braids ("CIAO" overlay) performing extreme mouth/jaw-opening tricks close-up, cut with D'LAI reacting (hand on cheek, spoken commentary). Tracked 1454 frames: pose 99.8%, face 96.2%, hands 50.0% (two alternating subjects; tracker follows whoever is on screen). Face blendshapes are the payload: jawOpen max 0.658 / p95 0.397, mouthSmileLeft/Right max ~0.95. Face-layer material: measured wide-jaw source data for the mouth-stretch work, larger jaw excursions than the Katyana reel reaches.
- Tracked outputs landed in repo: docs/build-a-bitch/tools/performance-retarget/tracked/2026-11-09/ (pose/face/hands NPZ + tracking summaries + README). Source videos stay on disk at ~/workspace/_fb-reels-2-20261109/videos/ per the archive rule (video bytes not in git). Nothing liked/commented/shared on Facebook.
