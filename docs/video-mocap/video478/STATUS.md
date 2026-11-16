# Video 478 — STATUS (not downloaded yet; background-stage network block)

- Share: https://www.facebook.com/share/r/19v4WEYcxV/
- Canonical reel (resolved by yt-dlp from the share link, 2026-11-06 ~14:21 UTC): https://www.facebook.com/reel/28967171242933634/
- Reel ID: 28967171242933634
- Assigned number: 478 (next after 477; folder was already empty at 14:20 UTC)
- Duplicate check: share code 19v4WEYcxV and reel ID 28967171242933634 NOT found in ~/workspace/video-mocap/ or ~/workspace/mocap-library/MASTER-INDEX.json. This is a NEW video.
- Creator ("her"): UNKNOWN — no page/uploader metadata was returned, so "more videos from her" cannot be sourced yet. The creator can only be identified once the reel page or file is readable.

## Attempts in this background research run (2026-11-06 ~14:21–14:22 UTC)

1. Share form, plain yt-dlp: `SSL: CERTIFICATE_VERIFY_FAILED ... self-signed certificate in certificate chain` (generic extractor).
2. Share form, `--no-check-certificate`: resolved the reel ID above, then `ERROR: [facebook] 28967171242933634: Unable to download webpage: HTTP Error 403: Forbidden`.
3. Reel form, `--no-check-certificate`: same `HTTP Error 403: Forbidden`.

- The run also reported a background egress restriction ("read_only_preparation: A request was denied because it is not permitted during background preparation") on attempts 2–3, so the 403 may be this stage's network block, NOT Facebook refusing the video. Do NOT record this as a "Cannot parse data" failure or as proof the reel is private.
- No file downloaded. No URL guessed. No login/cookie used.

## Next route (for the main agent / delivery)

1. Retry the pinned forms from the main chat (not background-restricted): share, reel, and mobile-watch (`https://m.facebook.com/watch/?v=28967171242933634`), plain `python3 -m yt_dlp` first.
2. If those fail with "Cannot parse data", follow the standing route: FDown browser pass (Jay authorised FDown browser use for struggling videos, 2026-11-04), then other public downloader sites, then Jay upload / browser takeover.
3. Once a file exists: identify the creator from the reel page, then source "more videos from her" from her page/reels — that part is still owed and cannot start until the creator is known.
4. Then: full deeper mocap + library study per the standing all-videos rule, and answer Jay's standing question for a new video (good for mocap / making a model of her) from the file, not the link.
