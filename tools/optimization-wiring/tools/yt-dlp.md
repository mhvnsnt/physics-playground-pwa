# yt-dlp 2026.10.26

- What it does: downloads public Facebook reels (share -> canonical reel
  -> download), the first step of every video job.
- Licence/cost: free, open-source (Unlicense). No purchase.
- Measured: `2026.10.26`, invoked as `python3 -m yt_dlp` (bare `yt-dlp`
  is NOT on PATH on this VM).
- Wiring: `scripts/download_route.py` tries share, reel, then mobile-watch
  forms in order, stops at first verified success, and on "Cannot parse
  data" on all forms writes FAILED.md with the exact reel ID and error
  plus an FDown handoff note. It never retries the same forms, never
  guesses URLs, never uses a private-video tool, and never claims a
  browser visit.
- Before/after: before = ad-hoc per-job download code, failures re-tried
  by hand; after = one pinned route script with a machine-readable
  FAILED record the FDown browser job can pick up.
