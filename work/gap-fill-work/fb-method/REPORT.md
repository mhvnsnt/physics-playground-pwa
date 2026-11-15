# Gap-fill FACEBOOK-VIDEO METHOD test — REPORT, 2026-11-04

Private only. Nothing pushed by this job. No mass download: video 6 ONLY
was tested, and it did NOT download. The other 47 failed videos were NOT
attempted. No cookies from Jay's browser were used, no credential reuse,
no sign-in, no gate/paywall bypass of any kind.

## Target (first entry of the clean list, in order)

- Video 6, owner Daphaney Ramera (as recorded in the clean list)
- Share link (verbatim from
  `~/workspace/failed-unverified-2026-11-03/fb-failed-browser-list-clean.md`):
  https://www.facebook.com/share/r/19cRHmRgeg/
- Canonical (verbatim from the same list):
  https://www.facebook.com/reel/1590163615644842
- Prior failure class: cannot_parse_data — yt-dlp 2026.10.26 failed on
  share, canonical, and m.facebook.com/watch forms. The clean list also
  records that videos 6/7/8 play signed-in on Facebook but their reel
  pages have NO download button and devtools would not open in the
  prior browser job, so zero were downloaded there.

## Result — FAILED, both tools, no file

**Video 6: NOT downloaded, NOT verified. No video file exists from this
test, so there is no ffprobe result to report and NO METHOD.md is staged
(the task stages METHOD.md only if the method works).**

Evidence logs are kept in `test-v6/` (4 small files, no video):
`gallery-dl-v6-canonical.log`, `gallery-dl-v6-share.log`,
`cobalt-v6-canonical.json`, `cobalt-v6-share.json`.

### Tool 1 — gallery-dl (tried first, as tasked)

- Tool: gallery-dl 1.32.19, installed fresh in a venv
  (`/tmp/gdl-venv`, Python 3.12.3), run with default/standard options,
  no config files, no cookies, no login.
- Fits Facebook? PARTLY, and not for reels. Its own supported-sites
  doc lists Facebook as: Albums, Avatars, User Profile Information,
  Photos, Profile Photos, Sets, User Profiles, Videos — Authentication:
  Cookies. Source: https://github.com/mikf/gallery-dl/blob/master/docs/supportedsites.md
  (Facebook row, verified 2026-11-04).
- Decisive evidence from the installed code itself
  (`gallery_dl/extractor/facebook.py`, 1.32.19):
  `FacebookVideoExtractor.pattern = BASE_PATTERN +
  r"/([^/?#]+/videos/|watch/?\?v=)([^/?&#]+)"`
  That pattern matches only `/<user>/videos/` and `/watch/?v=` — it
  does NOT match `/reel/<id>` and does NOT match `/share/r/<code>`.
- Exact commands (destination: `test-v6/`):
  - `gallery-dl --verbose --destination . "https://www.facebook.com/reel/1590163615644842"`
  - `gallery-dl --verbose --destination . "https://www.facebook.com/share/r/19cRHmRgeg/"`
- Exact results (both, exit code 64, before any network fetch of media):
  - Canonical: `[gallery-dl][error] Unsupported URL 'https://www.facebook.com/reel/1590163615644842'`
  - Share: `[gallery-dl][error] Unsupported URL 'https://www.facebook.com/share/r/19cRHmRgeg/'`
- Conclusion: gallery-dl, as installed, clearly does NOT support
  Facebook reels or share links. This failure is at URL matching, not
  at login: even a logged-in run could not be routed by this extractor
  for these two URL forms. Do not offer gallery-dl for the 48-video job.

### Tool 2 — Cobalt, self-hosted (the one additional tool allowed)

- Tool: Cobalt API 11.7.1 (AGPL-3.0), cloned from
  https://github.com/imputnet/cobalt, commit a636575b09de1fc55d9b8cd98cac88f5f2f16b42,
  run locally on this VM (`API_URL=http://localhost:9000/`, Node
  v24.22.1, pnpm 12.16.1). No public Cobalt instance was used — Cobalt's
  own API README states "there is currently no publicly available
  pre-hosted api" and recommends running your own instance.
  Source: https://github.com/imputnet/cobalt/blob/HEAD/api/README.md
- Fits Facebook? On paper, yes for public videos only. That README's
  supported-services table lists `facebook | ✅ video | ❌ audio |
  ✅ only-video`, with the note "supports public accessible videos
  content only." Video 6 is recorded as a public post, so it was a fair
  test.
- Install note (honest, for reproducibility): the first install in
  /tmp failed with `ENOSPC: no space left on device` because /tmp is a
  512 MB tmpfs; the install was moved to workspace scratch and then
  completed (`pnpm install` — Done in 4m 33.1s, ffmpeg-static Done).
  The scratch checkout (453 MB of node_modules) was deleted after the
  test; only the small test logs/JSONs are kept.
- Exact requests (POST http://localhost:9000/, JSON body, no cookies,
  no login):
  - `{"url":"https://www.facebook.com/reel/1590163615644842"}`
  - `{"url":"https://www.facebook.com/share/r/19cRHmRgeg/"}`
- Exact results (both HTTP 400, no tunnel URL, no file):
  - Canonical: `{"status":"error","error":{"code":"error.api.fetch.empty"}}` (3.11 s)
  - Share: `{"status":"error","error":{"code":"error.api.fetch.empty"}}` (1.82 s)
- Conclusion: self-hosted Cobalt also fails on video 6, in both URL
  forms, with Facebook returning nothing usable to its fetcher
  (`error.api.fetch.empty`). This is consistent with the yt-dlp
  cannot-parse-data failure: the video data is not being served to an
  unauthenticated fetcher at all. Cobalt is NOT a working method for
  video 6 as tested, and must not be offered as a proven route for the
  other 47.

### Tools researched but NOT run (only two tools were run, per task)

- yt-dlp: already tried in all recorded forms on video 6 — excluded
  by the task, not re-run.
- yt-dlp wrappers/GUIs (Parabolic, Open Video Downloader, Seal, etc.):
  they wrap yt-dlp, so they inherit the same extraction failure; not a
  distinct method, not run.
- JDownloader 2, 4K Video Downloader, ClipGrab, lux, you-get: either
  closed/paid, or no evidence of a Facebook-reel extractor distinct
  from yt-dlp's. None was run and none is claimed to work.
- Third-party "Facebook downloader" websites: not run, not recommended
  here — sending Jay's links/files to an unvetted third party is not a
  method to offer without his explicit choice.

## What this means for the 48-video job

Unauthenticated command-line downloading is now 0-for-3 on video 6:
yt-dlp (cannot_parse_data, prior job), gallery-dl (Unsupported URL —
wrong extractor pattern for reels/share links), Cobalt self-hosted
(error.api.fetch.empty). That does NOT prove the other 47 are
undownloadable — video 6 is one sample, and the 6 timeout/connection
failures (videos 29–34) are a different failure class — but it does
mean there is NO tested CLI method to offer Jay for this job today.

## Recommendation to offer Jay (decision still owed by him)

Offer exactly this, and do not silently mass-download anything:

1. **Jay takes over the browser himself (signed-in, his own browser):**
   open each reel, play it, and save it by whatever route his own
   browser offers while signed in. Caveat, stated plainly: the prior
   browser job found NO download button on these reel pages and
   devtools would not open there, so this route is still unproven —
   it is the only route left that uses his own signed-in session, and
   it needs him (or a headed browser agent he authorises) to try it on
   video 6 first before anyone touches the other 47.
2. **Or pause the 48-video job.** The 82 tracked videos are unaffected;
   nothing here changes their status.
3. **Not offered as proven:** gallery-dl, Cobalt, or any other CLI tool
   for these reels. A Cobalt run WITH a cookies file is mentioned in
   Cobalt's docs for services that require authentication, but it was
   NOT tested here (the task forbade using Jay's browser cookies), and
   it would need Jay's own explicit decision and his own cookie export
   — it is not a recommendation, only a fact that the option exists in
   the docs. Even then, gallery-dl could not route these URLs at all,
   so cookies would not fix that tool.

## Browser's-own-save path — method description for the parent agent

(This subagent cannot run a live browser and did not visit any site.
The following is a description for a parent/headed-browser agent only,
not a claim of a visit or a result.)

- In Jay's signed-in browser, open the video 6 reel page, confirm it
  plays, then look for any browser-native save/media action the page
  itself offers. Prior evidence says there is no download button on
  these reel pages, so if none appears, that route ends there for that
  video — record the page state plainly, do not force a download.
- Do NOT use devtools tricks, cookie exports, or sign-in workarounds
  unless Jay explicitly authorises that specific step; the prior job
  already records devtools would not open in that browser session.
- If a file is ever saved this way for video 6, verify it the same
  strict way before repeating: file on disk + ffprobe size, duration,
  fps, frames — then, and only then, write a METHOD.md and offer the
  repeat for the remaining videos one at a time.

## Other open items

See `../other/OTHER-ITEMS.md` — every open item found in
`land-fold-work/REPORT.md` Part 4 and `merge-land-work/REPORT.md` that
is NOT covered by the game-code or Blender-export gap-fill jobs
(neighbour switch, push-out, phone proof, PRs, Toybox, Lae'zel, and
recovery favorites are excluded from that list as tasked, and are not
re-done here).

## Deliverables (this job)

- [REPORT.md](sandbox://workspace/gap-fill-work/fb-method/REPORT.md) (this file)
- `test-v6/` logs + Cobalt JSONs (evidence, no video file):
  gallery-dl-v6-canonical.log, gallery-dl-v6-share.log,
  cobalt-v6-canonical.json, cobalt-v6-share.json
- NO METHOD.md — the method did not work, so none is claimed.
- [OTHER-ITEMS.md](sandbox://workspace/gap-fill-work/other/OTHER-ITEMS.md)
