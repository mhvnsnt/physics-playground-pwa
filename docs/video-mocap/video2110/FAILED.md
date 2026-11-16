# Video 2110 — FAILED (could not download)

- Share link (verbatim, as sent by Jay): https://www.facebook.com/share/r/1FWfuQFd6w/
- Canonical reel URL: https://www.facebook.com/reel/4575303206052572
- Reel ID: 4575303206052572
- Share code: 1FWfuQFd6w
- Date: 2026-11-07 ~19:53 CST
- Number: 2110 (next free after video2109; the Melanin Beauties pull used 905–914 and the recovery sweep's Yeahimtyeshae grid pull used 2100–2109)

## Duplicate check

- Share code 1FWfuQFd6w: 0 hits in MASTER-INDEX.json and all video*/INDEX-UPDATE.md + FAILED.md files.
- Reel ID 4575303206052572: 0 hits in the same files.
- NOT a duplicate. New video.

## Download attempts (pinned yt-dlp route only)

All via `~/workspace/video-mocap/venv/bin/python -m yt_dlp --no-check-certificates`:

1. Share link `https://www.facebook.com/share/r/1FWfuQFd6w/` — FAILED: `ERROR: [facebook] 4575303206052572: Cannot parse data`
2. Canonical `https://www.facebook.com/reel/4575303206052572` — FAILED: same `Cannot parse data`
3. m form `https://m.facebook.com/reel/4575303206052572` — FAILED: same `Cannot parse data`

## mdown check

`download.py browser-info` on the canonical URL: **reel is age-gated (18+)** — Facebook requires a login to view it; no video is served to a logged-out browser.

## Signed-in browser check — 2026-11-07 ~19:57 (parent)
- **Loads + plays fine signed in. NO gate, NO wall.** Uploader: **Yeahimtyeshae** (same poster as the 2100–2109 grid pull).
- Content: one woman filmed from behind in close-up, hip/twerk-style dancing, white spaghetti-strap top + tight pink/red pants, face not shown, indoors, ~11–12 s looping. **IS a mocap clip.**
- File itself is TAKEOVER-ONLY: reel left open in a signed-in browser tab for Jay to right-click save, or Jay sends the file. Do NOT spend sweep effort re-trying yt-dlp on it (all 3 forms already failed "Cannot parse data").
- Recorded in the sweep master list as takeover-only (coordinator note, 2026-11-08 ~02:00 UTC).
- Grid check ~02:04 UTC: reel 4575303206052572 is NOT in the Yeahimtyeshae grid already pulled (0 hits in yeahimtyeshae-grid/reels-grid-full.txt + reels-grid.json). The grid file itself documents it is PARTIAL (logged-out 10-reel cap — 899 and 902 are both absent even though confirmed hers), so absence does NOT prove the reel isn't on her page. A signed-in listing is the only way to see the full grid — flagged to the parent. Stays takeover-only; no yt-dlp retries (all 3 forms already failed).

## Status — SUPERSEDED: RECOVERED 2026-11-07 ~22:27

- **RECOVERED via GetFVid** (https://getfvid.io/facebook-reels-downloader) — Jay's order "find a different site". First link, no login/account/install/captcha. HD 720p MP4, 11.377 s, 1,558,587 B, SHA `97a315824836a0d32ac461ad77be3299ca19efa3b264d7f245636438e01d36a4`. Parent-verified by ffprobe.
- **Mocap DONE 2026-11-08 ~05:50 UTC — gate FAIL / viewer FAIL, honestly thin, NOT a retarget source as-is.** See `INDEX-UPDATE.md` + `ROLLOUT-2110-2026-11-07.md`. Overlay `v2110_overlay_v2.mp4` 4,477,691 B, SHA `90b99e7e6b7ae549e6500761dc6b80470cba717b3ae79d7c68bf8839c455822f` (final render, merged track).
- The old lines below ("no mp4, no mocap", "uploader/content UNKNOWN", "do NOT use third-party downloaders") are kept for the record but no longer apply: the signed-in check established uploader + content, and Jay explicitly ordered the different-site route, which is what recovered it.
