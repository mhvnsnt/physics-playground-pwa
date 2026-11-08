# v2 test log (2026-11-04)

Tested on metadata/format listing only for already-tracked content — no
already-tracked video was re-downloaded just to test.

1. `python3 download.py info https://www.facebook.com/reel/1763472528203376`
   (video 138's reel, already tracked):
   - Resolves to canonical https://m.facebook.com/watch/?v=1763472528203376
   - Title: "Stomach Vacuum for Core Control & Strength." — IamSugar, 26.1 s
   - qualities_available: [1080p] only — that is what the source actually
     offers for this reel (single video format, 1080x1920 portrait); the
     tool reports offered qualities, it does not invent 720p/540p/360p.
   - PASS.
2. `python3 download.py probe ~/workspace/video-mocap/video138/v138.mp4`
   - sha256 d8f043f203290323ef6278d4882b86913b529911bd0c240d78674d961e855890,
     duration 26.112 s — matches the Part A record. PASS.
3. `python3 download.py verify <same file> <same sha256>` — match: true. PASS.
4. `python3 download.py bulk <list with one bogus reel id 0000000000000000>`
   - FAILED with HTTP 404, written to download-log.jsonl, exit non-zero,
     no file claimed. PASS (error path).
5. Bulk success path: NOT run against an already-tracked video (deliberate
   — task forbids re-downloading tracked content just to test). It shares
   the `do_download` code path used by the tested `download` command and
   by the Part A yt-dlp downloads; first real bulk run should be observed
   on a fresh list and its log checked.

Known limits (honest):
- Qualities are limited to what the source exposes; "Cannot parse data"
  reels fail here exactly as in v1 — v2 does not magically fix unparseable
  reels. Those go to the browser route (parent runs it; generic agents
  cannot operate the live browser).
- AV1 originals still need an H.264 working copy for OpenCV tracking.
