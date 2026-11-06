# mdown test log — 2026-11-04

All tests on already-tracked public files only. No tracked video was
re-downloaded for testing; no private content was touched.

## download.py

- `sites` (2026-11-04): 1,754 extractors. Named families present:
  youtube (21 name hits incl. `youtube`, `youtube:clip`), tiktok (8
  incl. `TikTok`), facebook (5 incl. `facebook`, `facebook:reel`),
  instagram (5 incl. `Instagram`), twitter (6 incl. `twitter`),
  reddit (1: `Reddit`). Honest limit: some upstream sub-extractors are
  marked CURRENTLY BROKEN by yt-dlp itself (TikTok sound/tag/live
  variants, Instagram user) — reported, not hidden.
- `info` on video 138's reel (https://www.facebook.com/reel/1763472528203376):
  resolves to m.facebook.com/watch/?v=1763472528203376, qualities
  available [1080p] only — what the source actually offers, not invented
  lower qualities. No download performed.
- `probe` + `verify` on video 138's file: hash matches the Part A record
  (d8f043f2…e855890), duration/resolution match.
- `bulk` error path (from v2, same code): bogus reel id 0000000000000000
  → HTTP 404, FAILED logged, no file claimed. Bulk success path shares
  the tested `do_download` code path; first real bulk run should be
  observed and its log checked before bulk is called proven.

## watch.py (eyes + 60 Hz chain)

- `--reuse` on video 138's already-tracked files (2026-11-04): 783
  viewing frames extracted at source 30 fps; `fps60_claim: false`
  (correct — a 30 fps source cannot become 60 fps by extraction; 60
  would only duplicate); motion-notes JSON counts match the tracking
  run exactly: pose 783/783, face 0/783, blendshapes 0/783,
  eyes/lips 0/783, hands 783/783, body_params 783/783.
- One counting bug found by this test and fixed: body_params CSVs carry
  `pose_detected`, not `detected` — watch.py now counts that column for
  body_params (783, not 0).
- Not yet proven on a fresh 60 fps source: the fps>=60 branch
  (`fps60_claim: true`, extract at 60) awaits a real 60 fps clip before
  it is claimed proven. Supporting evidence for the extraction step:
  the deep-research job's synthetic 60 fps test (5 s, exactly 300 PNGs).

## FDown-style resolver (2026-11-04, staged, not yet re-landed)

How FDown's method works, in plain terms: its link box takes a pasted
public Facebook link, works out which video it is, fetches that video's
public page the way any visitor's browser would, and reads the direct
video file links that page itself publishes — then offers them back as
HD/SD direct downloads, with no watermark added. mdown's new resolver
does that same job in our own code, against facebook.com directly (it
does not call FDown's service): reel ID from the URL → public watch
page → published `playable_url` / `browser_native_*` fields → HD first,
then SD → direct download → same probe/hash/log verification as the
yt-dlp path. Direct URLs are never printed or logged (signed, expiring
CDN links); only label/field/host are recorded.

What was measured before writing it:
- /reel/<id> and /share/r/<code> forms: HTTP 400 to a plain
  browser-UA request, no login/cookie, all three test reels.
- /watch/?v=<id> form: HTTP 200, ~500 KB, all three test reels.
  Mobile forms redirect to the same www shell page; mbasic errors.
- The 200 watch pages carry NO published video URL fields and NO
  facebook-CDN .mp4 strings (0 hits on every field, all three reels):
  Facebook serves these reels as a JS shell whose video data loads via
  later calls, so a plain page read cannot list qualities for them.
  This is also why yt-dlp reports "Cannot parse data" on both the reel
  and watch forms for all three.

Per-URL test results (`download.py fdown-info <reel URL>`, listing
only, no download — files for all three already exist on disk from the
FDown browser recovery, so no re-download was performed or needed):
- Video 135 (reel 1642391704295605): yt-dlp FAILED "Cannot parse data"
  (reel + watch forms); FDown-style resolver FAILED — no published
  video URL on the public watch page. Resolver path works mechanically
  (fetch → parse → clean failure) but cannot list qualities here.
- Video 136 (reel 1489495192724219): same result, both paths fail.
- Video 142 (reel 1099140799782558): same result, both paths fail.
- Control (video 138, reel 1763472528203376): `download.py info` still
  resolves via yt-dlp ([1080p] offered) — the yt-dlp path is intact and
  the resolver is only a fallback, never the first try.
- `download.py download` on video 135's reel: combined honest failure
  (yt-dlp error + resolver error + proven browser route named), and
  the output directory stayed empty — no file claimed.

Still unproven: a reel whose public watch page DOES publish video URLs
(the resolver's success path — code written, fallback wired, but no
such reel was among the test set, so the download-via-resolver step is
not yet proven end-to-end); and FDown's server-side step for JS-shell
reels (what its backend does after the shell page loads) — that part
cannot be learned from FDown's public page text, which strips its
client scripts, and it was NOT guessed. For JS-shell reels the proven
route remains FDown.vn's public link box via the live browser, which
recovered 135/136/142 on 2026-11-04. A live-browser inspection of
FDown's form submission (parent job) is the remaining way to learn
that server step, if Jay wants the resolver to cover shell reels too.

## What is still owed

- A real multi-site download test (one public clip per family) — not run
  yet, because the task forbids re-downloading tracked videos and no
  fresh public test links were supplied. Until then, site coverage is
  proven at the extractor level, not at the download level, for
  YouTube/TikTok/Instagram/Twitter/Reddit. Facebook download itself is
  proven by Part A (videos 138–141 downloaded via the same yt-dlp path).
- A live `watch.py` (full track, not `--reuse`) run through the mdown
  copy of track.py — the per-video trackers used for Part A are the same
  code, but the mdown copy's end-to-end run should be observed once.

## Browser resolver — built + tested 2026-11-06 (worker f3ff377c, Jay-approved)

Why: mdown's yt-dlp path died on SSL CERTIFICATE_VERIFY_FAILED (no
--no-check-certificates passed) and, with that bypassed, plain yt-dlp
hit "Cannot parse data" on blocked reels; the server-side
fdown_style_resolve found no video URL (Facebook serves a JS shell to
server-side fetchers; curl got HTTP 400 + a 1,542-byte "Sorry,
something went wrong" page). The same reel page loads fine in a real
browser session. Fix: a headless-Chromium resolver as the 3rd fallback
(yt-dlp -> fdown_style_resolve -> browser_resolve), plus
--no-check-certificates added to mdown's yt-dlp calls.

Build notes:
- Playwright Python was NOT installed anywhere; Chromium binaries
  already existed in ~/.cache/ms-playwright/ (chromium-1248 +
  chromium_headless_shell-1248). Dedicated venv ~/workspace/mdown/venv/
  created with playwright + yt-dlp (2026.10.26).
- Blocker found + solved: this VM's Chromium cannot CONNECT-tunnel to
  the egress proxy directly (ERR_TUNNEL_CONNECTION_FAILED on every
  variant) while a plain Python socket's identical CONNECT gets HTTP
  200. Fix: localhost CONNECT relay (_ConnectRelay in download.py) —
  Chromium talks to 127.0.0.1, the relay forwards to the upstream proxy
  from HTTPS_PROXY and splices the sockets (blind TCP splice after the
  200; TLS stays end-to-end, relay never sees plaintext). Relay proven:
  example.com loaded in headless Chromium via relay ("RELAY TEST -> OK,
  title: Example Domain").
- browser_resolve (download.py): loads the reel URL in headless
  Chromium via the relay, waits for <video> (45 s) + muted play + 8 s
  settle, collects video-element currentSrc first, then network .mp4
  responses, then page-data fields; detects the 18+ age gate
  explicitly; hides navigator.webdriver; returns the same dict shape as
  fdown_style_resolve (direct URLs never printed/logged). New command:
  `download.py browser-info <url>` (listing only). `download_direct`
  now uses an unverified TLS context (same as the pinned route; file
  still verified by ffprobe + SHA after download).
- Public videos only, no login, no cookie, no FDown branding/code/
  endpoints, no private-video route.

Test results — batch 1 (2026-11-06 ~09:45, /tmp/mdown_batch1*.log):
- 479 (reel 3274931339563828, Slam Bam Whamm): browser LOADS the page
  (title='Facebook', no error page) — but Facebook serves an 18+ login
  wall ("Log in to view this 18+ content") with 0 video elements and 0
  video requests. FAILED, age-gated.
- 478 (reel 28967171242933634): same, age-gated. FAILED.
- 481 (reel 1165300729183281): same, age-gated. FAILED.
- Hiding navigator.webdriver changed nothing: this is a content-level
  age gate, NOT headless detection. mdown does not log in, so it
  reports the gate and stops.

Test results — batch 2 (2026-11-06 15:54–16:09 UTC, /tmp/mdown_batch2*.log):
- 486 (reel 1867691874611962): FAILED, age-gated.
- 480 (reel 4722233844679190, Slam Bam Whamm): FAILED, age-gated.
- 477 (reel 1731261551500969): FAILED, age-gated.
- 476 (reel 1659202622580287): WIN — v476.mp4, 1,429,233 B, SHA-256
  366f00f72043e934bbdb2f06da92c910289c480cf132351a647b66338c0327c7,
  AV1 1080x1920 30 fps, 6.872 s, title "Where my papi at? |
  AngelFerrnandezz", 25K views, 1.7K reactions. (Downloaded via the
  yt-dlp path — the wall varies per reel, not just by URL form.)
  Full deeper mocap worker spawned for it.
- 475 (reel 2274740683449375): FAILED, age-gated. (Note: FDown's
  earlier "private" verdict on this reel was wrong — it is public but
  18+-gated, which is why logged-out fetchers see nothing.)
- 474 (reel 1461099369565416): FAILED — headless-Chromium page CRASHED
  during the 8 s settle (TargetClosedError: Page.wait_for_timeout:
  Page crashed). No verdict obtained. One browser attempt used per
  run rules; no retry in this run.
- 465 (reel 1390604636498411): FAILED — page loaded but NO video URL
  appeared (no video element, no video network request); NOT an
  age-gate verdict, the reel simply did not play in headless Chromium.
- 464 (reel 1240853424749072): FAILED, age-gated.

Test results — batch 3 (2026-11-06 16:10–16:15 UTC, /tmp/mdown_batch3*.log):
- 492 (reel 2224277351452156, zoeycakezz squats side view): FAILED, age-gated.
- 493 (reel 2948444595530597, zoeycakezz squats): FAILED, age-gated.
- 494 (reel 1000981922362933, zoeycakezz back view): FAILED, age-gated.

Score so far: browser resolver run on 14 reels (479, 478, 481, 486,
480, 477, 476, 475, 474, 465, 464, 492, 493, 494) — 1 win (476, via
yt-dlp path, not the browser), 11 age-gated, 1 page crash, 1 no-video.
The resolver itself works (it loads pages and correctly reports the
gate); the wall on these reels is Facebook's 18+ login gate, which no
logged-out tool can pass. Remaining route for gated reels: the live
browser link box, or Jay sends the file. Every failure recorded in
that video's FAILED.md; every win gets ffprobe verify + full deeper
mocap + INDEX-UPDATE.

Still owed: older FAILED set in MASTER-INDEX.json (147 total) in small
batches, newest first — batch 4 next.

Test results — batch 4 (2026-11-06 16:18–16:28 UTC, /tmp/mdown_batch4*.log):
- 463 (x.com/bedras/status/2118032735096787387): FAILED — yt-dlp
  twitter extractor "Unable to download JSON metadata: The read
  operation timed out" (api.x.com hangs from this VM). Never reached
  the resolvers.
- 461 (reel 1709689324159984): FAILED, age-gated.
- 460 (reel 1151587437405513): FAILED — page loaded, no video URL
  (video_elements=0); NOT an age-gate verdict.
- 458 (reel 2160721151498542): FAILED — page loaded, no video URL
  (video_elements=0); NOT an age-gate verdict.
- 391 (reel 26826713750359432): FAILED, age-gated.
- 390 (share 1ENTXfvNn6, Melanin Beauties — canonical is a page URL):
  FAILED — yt-dlp generic extractor "IncompleteRead" on the share URL.
- 358 (reel 1782045853015815, Miss Anjela): FAILED, age-gated.
- 357 (reel 2183125893086830, Miss Anjela): FAILED, age-gated.

Score so far: 22 reels attempted (batches 1–4) — 1 win (476, via
yt-dlp path), 15 age-gated, 2 page-loads with no video URL, 1 page
crash, 1 X metadata timeout, 1 share-URL IncompleteRead, 1 no-video.
Pattern holding: the wall is Facebook's 18+ login gate on these
reels, which no logged-out tool can pass. Pornhub entries in the
FAILED set are NOT attempted (site-wide blocked in Tennessee).
