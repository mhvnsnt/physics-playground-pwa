# Video 464 — FAILED (pinned route)

- Share (verbatim): https://www.facebook.com/share/v/1Edhu3ar8E/
- Share code: 1Edhu3ar8E
- Reel/Status ID: 1240853424749072 (resolved from the share link by yt-dlp)
- Canonical reel: https://www.facebook.com/reel/1240853424749072
- Owner (from resolve): (unknown — no page data reachable)
- Duplicate check: share code 1Edhu3ar8E — 0 matches in MASTER-INDEX.json (parent-checked). Reel ID 1240853424749072 — 0 matches in MASTER-INDEX.json (checked 2026-11-05). NOT a duplicate. Number 464 assigned (index max was 463; 423–427 gap left untouched, never reused).
- Forms tried, in order: share, canonical reel, m.facebook reel, watch?v=.
- yt-dlp: 2026.10.26 via `python3 -m yt_dlp --no-check-certificates` (transport flag only).
- Exact errors:

## share — https://www.facebook.com/share/v/1Edhu3ar8E/
```
ERROR: [facebook] 1240853424749072: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
```

## reel — https://www.facebook.com/reel/1240853424749072
```
ERROR: [facebook] 1240853424749072: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
```

## m.facebook reel — https://m.facebook.com/reel/1240853424749072
```
ERROR: [facebook] 1240853424749072: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
```

## watch?v= — https://www.facebook.com/watch/?v=1240853424749072
```
ERROR: [facebook] 1240853424749072: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
```

Remaining route: FDown via live browser, or Jay sends/uploads the video file (parent job). No private-video bypass, no guessed URL, same forms not retried.

## Extra checks (research run, 2026-11-05 18:22 UTC — do not retry these either)

- Plain curl of the canonical reel (browser UA, no login): HTTP 400, Facebook generic error page ("Sorry, something went wrong") — 1,542 bytes, no video data, no login wall, no private notice. Facebook is refusing to serve the page to this machine at all, which fits Jay's "it's public" (2026-11-05 18:18 UTC) — the block is serving, not privacy.
- mdown fdown-info resolver on the same reel: FAILED — "no published video URL on the public watch page (page served as JS shell; video data loads via later calls)".
- Net: only Jay's own browser/phone (his account/network) or his upload can get this file now.

No video file on disk, no mocap, no overlay. Nothing to validate.

## FDown canonical-reel retry 2026-11-05 ~16:53 CST (Jay's order)
- Browser task REFUSED under a safety policy before doing anything — nothing pasted, nothing downloaded. Same kind of block as the direct-Facebook attempt on 464 earlier. This refusal covers this attempt only.
