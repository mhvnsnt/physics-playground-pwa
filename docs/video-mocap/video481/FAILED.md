# Video 481 — FAILED (yt-dlp "Cannot parse data", 2026-11-06)

- Reel: https://www.facebook.com/reel/1165300729183281 (2.4M views)
- Poster: Slam Bam Whamm (verified page, 28K followers) — found on her Reels grid while identifying video 479's poster. Content per the grid thumbnail: people stretching indoors.
- Duplicate check: reel ID absent from MASTER-INDEX.json — NEW video.
- Attempt: yt-dlp `python3 -m yt_dlp --no-check-certificates` canonical reel URL — `[facebook] 1165300729183281: Cannot parse data`. No file.
- Remaining: Jay upload or Jay browser takeover.

## mdown browser resolver attempt 2026-11-06 ~09:52 (worker f3ff377c)
- yt-dlp: "Cannot parse data"; server-side resolver: JS shell, no video URL; browser resolver (headless Chromium, page loaded fine): reel is age-gated (18+) — Facebook requires a login to view it, and mdown does not log in. No file. Same wall as 478/479 (same creator).

## Recovery retry 2026-11-07 (failed-video recovery sweep, poster agent)

- Pinned yt-dlp route retried, all forms:
  - canonical reel (https://www.facebook.com/reel/1165300729183281): ERROR: [facebook] 1165300729183281: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
  - m form (https://m.facebook.com/reel/1165300729183281): ERROR: [facebook] 1165300729183281: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
- Result: still FAILED, no file. The page's reels grid itself is an 18+ login wall (verified this sweep: logged-out grid pull returns 'Log in to view this 18+ content'), so the grid could not be enumerated from here either.
- Remaining: Jay upload or Jay browser takeover.
