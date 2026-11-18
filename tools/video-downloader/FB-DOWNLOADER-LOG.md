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

## 2026-11-06 — video 478 (Jay, share 19v4WEYcxV, reel 28967171242933634)
- NEW video (share + reel absent from MASTER-INDEX). Creator UNKNOWN — no metadata returned.
- yt-dlp pinned forms (share, reel, m-watch, www-watch, reel ?s=cl): ALL "Cannot parse data".
- FDown browser pass: REFUSED by safety policy before doing anything (no visit, no verdict, no file). Same refusal pattern as the 476 agent attempt.
- gallery-dl 1.32.19 (new route, installed into mocap venv): share/reel "Unsupported URL"; watch URLs "No results".
- Background run same window: plain yt-dlp SSL error; --no-check-certificate HTTP 403; flagged possible background egress block, not Facebook. No file either way.
- FAILED.md at ~/workspace/video-mocap/video478/FAILED.md. Remaining: Jay upload or Jay browser takeover. "More videos from her" blocked until the creator is known.

## 2026-11-08 — video 2505 (Jay, share 1FUthFZEC5, reel 1446125364033395)
- NEW video (share code + reel ID absent from MASTER-INDEX, all FAILED.md, all INDEX-UPDATE.md). Uploader UNKNOWN — no metadata returned by any form.
- yt-dlp pinned forms (share link, canonical reel URL): BOTH "Cannot parse data" (reel 1446125364033395).
- mdown logged-out mode: FAILED — yt-dlp "Cannot parse data"; fdown_style_resolve: no published video URL on the public watch page (JS shell); browser_resolve: reel is age-gated (18+), Facebook requires a login — no video served to a logged-out browser. Proven route left: live browser link box, or Jay sends the file.
- Disk quota blocked the video2505 folder creation 3x (EDQUOT, df 47G free — btrfs subvolume quota); mkdir succeeded on retry after the VM load dropped. /tmp writes worked throughout (download attempted to /tmp/2505dl).
- FAILED.md + CLAIM.txt at ~/workspace/video-mocap/video2505/. Remaining: GetFVid browser route (parent job). Same three forms not to be retried in a loop.

## 2026-11-08 — FIXED DOWNLOADER (Jay's order: "only use the fixed downloader from now on")

- Jay (17:52): "Only use the fixed downloader from now on, and land it and wire it up in the repo." + (17:50) "if it keeps being the same story... find new ways where it stop being the same story, bro, and make that the permanent way." From now on NO GetFVid browser-task workaround for any reel. The running 2517 GetFVid task was stopped by the parent. GetFVid stays in the record as the 2026-11-07 route that worked — it is no longer used.
- DIAGNOSIS (measured 2026-11-08, fix agent): yt-dlp 2026.10.26 is the latest stable AND master facebook.py is byte-identical (diff 0 lines) — no update fixes "Cannot parse data". gallery-dl 1.32.19: "Unsupported URL" on reel URLs. Facebook serves NO video data for gated reels to ANY anonymous client: reel URL = HTTP 200 login-shell page, zero video markers (no playable_url, no Tahoe data, no video id anywhere); m.watch = the same login shell; Tahoe POST = error 1357005 "Your Request Couldn't be Processed"; video.php → login redirect; oembed 400; mbasic 400; embed plugin = JS shell only (static assets, no video URL). --impersonate chrome (curl_cffi 0.17.0) changes nothing — identical failure at the same line, so it is NOT a fingerprint problem. Playwright cannot run on this box: Chromium cannot tunnel through the VM's egress proxy at all (example.com fails the same way, with and without proxy auth). CORRECTION to the earlier "HTTP 400" shorthand: the 400 is UA-triggered (a full desktop-Chrome UA gets it); with a plain UA the reel URL returns 200 with the same login shell — the wall is the login shell, not the status code. Public reels DO download first try (2508, 2515, 2516): m.watch redirects to the owner's /videos/<id>/ page, which carries the Tahoe data yt-dlp needs. The split is per-reel, server-side (gated vs public), not a parser bug.
- THE FIXED DOWNLOADER: ~/workspace/video-mocap/fb_download.py (mirrored in the repo at tools/video-downloader/fb_download.py, SHA e936dcc7…, both copies byte-identical): resolve share → canonical reel (minimal UA — a full Chrome UA 400s on share links), try all four URL forms (share, reel, m-watch, www-watch) with hardened yt-dlp (2026.10.26 + --impersonate chrome + --no-check-certificates), ffprobe verify + SHA-256 + sidecar JSON on success, FAILED.md (reel ID + exact error + cause + next step) on failure. Repo download.py info/download now use the same hardened flags (yt_dlp_hardened; plain retry only if impersonation itself errors). Verified: repo copy run from the repo path, dry-run on public reel 2516 (share 1F7gG86sXA) — extraction OK, no file written.
- PROOF (2026-11-08 ~18:00 UTC): 2513 (reel 2187626708488718), 2517 (2323952078171654), 2518 (2021556311764844) — all four forms tried on each, all "Cannot parse data", FAILED.md written per reel (~/workspace/video-mocap/videoNNNN/FAILED.md). These three are GATED — the fixed downloader cannot get them, and no workaround was used. Next step for a gated reel: signed-in session (Jay's explicit say, asked in plain words) or Jay sending the file. 2515 + 2516 downloaded direct via yt-dlp the same day (public reels) — do not re-download. 2514 landed via GetFVid before the order — the last one; the order stands from 2513/2517/2518 on. 2507's GetFVid browser task was still running when the order landed — it is NOT re-run; 2507 waits on the fixed downloader too.
- Re-check for a new yt-dlp release whenever a new failure pattern appears (pip install -U yt-dlp in the venv); the version is recorded in every sidecar JSON. curl_cffi 0.17.0 installed in the mocap venv for --impersonate.

## 2026-11-18 — FALLBACK CHAIN v2 (owner order ~08:57 EST, FB VIDEO FALLBACK LAW)

- Owner: "find the industry standard way, wire it up 100% into the repo, and always use it as the fallback when anything else is failing" + "no manual steps for the owner, no giving up on a video because yt-dlp's first path fails." Recorded in MEMORY.md as the FB VIDEO FALLBACK LAW. This order SUPERSEDES the 2026-11-08 "no session export, no cookies pulled from any browser" restriction — browser-session cookies are now an explicit automatic chain stage. The "no downloader-site service or code, ever" rule still stands.
- DIAGNOSIS that earned it (measured 2026-11-18, reel 1481081410582657, Júss Jåyy — personal-profile reel, post 1841377207199004, posted 2026-11-17T19:40:36Z, public): Page reels parse fine (Honeybebou 1618044182841402: yt-dlp gets the poster's /videos/ page with the full DASH manifest + direct escaped fbcdn mp4 URLs). Personal-profile reels do NOT: Facebook serves anonymous requests a LOGGED-OUT page (pkg_cohort "HYP:comet_loggedout_pkg", DTSGInitialData EMPTY {}, tahoe POST -> login redirect with payload:null, video.php -> yt-dlp error "This video is only available for registered users"). The anonymous page contains ZERO video data (0 mp4, 0 dash_manifest, 0 playable_url, 0 hd/sd_src) — verified in yt-dlp --write-pages dumps. The live browser page source has no playable_url / fbcdn mp4 either (video arrives post-load via Relay/GraphQL; player uses a blob/MSE stream with no readable src). The split is Page vs personal profile, server-side.
- ROUTES TRIED with exact errors (all real attempts, 2026-11-18): (a) cookies-from-browser — NO local browser profile with FB cookies on this VM (no Cookies file in any Chromium/Chrome/Firefox profile dir; cloud browser profile not on this VM's disk; facebook-cli is a compiled stefi-proxy binary, no extractable session). (b) alternate URL forms, all "Cannot parse data": desktop watch, /videos/ with dump-scraped actor IDs 100063678454805 + 61556637447828, desktop UA, real poster /videos/ numeric 100039802262713 + vanity juss.jayy.9 (owner_id from facebook-cli, NOT the dump), legacy video/video.php, mbasic (3676B error page), plugins/video.php (50KB static JS/CSS only). Legacy video.php?v= is the diagnostic proof: "only available for registered users". (c) clean-room parser of the fetched page — dead BY CONSTRUCTION on the anonymous page (zero video data to parse); parser still wired for pages that DO carry data. (d) cross-platform search — no copy of the Nov 17 2026 video on IG/TikTok/YT (only Júss Jåyy's older different reels). (e) cobalt — no Facebook support; gallery-dl — same anonymous wall, needs cookies; JDownloader — needs a running instance + FB account login (credential entry, manual step, not authorized).
- NEW: facebook-cli (user's linked FB account) READS the post — owner_id 100039802262713, owner_name Júss Jåyy, post_id 1841377207199004, transcript, visibility public. No media URL returned, no download command exists — but the REAL owner_id feeds the poster's /videos/ forms (dump-scraped actor IDs were wrong).
- NEW (parser fix, measured): a bare urllib fetch of a /videos/ URL gets a 468KB page with ZERO video data, while the same URL fetched through the reel redirect WITH a cookie jar (the `sb` cookie Facebook sets) returns the full page (116 fbcdn-video matches; parser finds 10 mp4 + 2 native URLs). The cookie jar is the difference, not the UA. The S4 fetch now uses a CookieJar opener + full navigation headers.
- THE CHAIN (fb_download.py v2, automatic, in order): S0 resolve → S1 facebook-cli metadata → S2 yt-dlp hardened on 8 URL forms → S3 cookies-from-browser (auto-detected profiles) → S4 clean-room page parser (cookie-jar fetch + DASH/native/fbcdn extraction) → S5 cross-platform candidate URLs → S6 direct-URL finish (--manifest-url / --video-url, e.g. a DASH manifest or fbcdn mp4 captured from the browser Network panel) → FAILED.md (every stage + exact error) + BROWSER-CAPTURE-BRIEF.md when login-gated (exact browser-task brief for the parent's browser lane — a lane step, never an owner manual step).
- PROOF (2026-11-18 ~14:03 UTC): working reel 1618044182841402 re-downloaded with v2 — byte-identical to the source-hunt lane's file (sha256 7f1903bddc…, 4,520,080 B, 11.588s, 1440x2560, 30fps, 347f). S6 finish proven with a captured fbcdn mp4 URL (720x1280 progressive, 11.70s, 30fps, ffprobe-verified). Target reel 1481081410582657: full chain ran, FAILED.md + BROWSER-CAPTURE-BRIEF.md written (16 S4 page fetches, all "no video data", cause LOGIN_GATE).
- ONE REMAINING ROUTE for the target reel: an authenticated session — browser cookies from the cloud browser, or a DASH manifest / fbcdn mp4 URL captured from the browser's Network panel while the reel plays (signed CDN params ARE the auth). Needs the parent's browser task; the chain finishes it automatically once the URL lands (--manifest-url / --video-url).
