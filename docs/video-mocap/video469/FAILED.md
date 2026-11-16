# Video 469 — FAILED

- **Share URL (verbatim):** https://www.facebook.com/share/r/1E1HV3tG4k/
- **Share code:** 1E1HV3tG4k
- **Reel ID:** 1074282038658042 (recovered from yt-dlp's error line — the share link itself resolved to this ID before failing)
- **Owner:** unknown (never reached the page)
- **Date attempted:** 2026-11-05 ~16:38–16:45 CST
- **Number assigned:** 469 (index max was 463; 464 taken, 465–468 assigned in the previous batch)

## Duplicate check
- Share code `1E1HV3tG4k`: 0 matches in MASTER-INDEX.json.
- Reel ID `1074282038658042`: 0 matches in MASTER-INDEX.json.
- NOT a duplicate. New number 469 assigned.

## Download attempts (yt-dlp 2026.10.26, `--no-check-certificates`)
All four pinned forms failed with the identical error:
`ERROR: [facebook] 1074282038658042: Cannot parse data`

1. Share link `https://www.facebook.com/share/r/1E1HV3tG4k/` — Cannot parse data
2. Canonical reel `https://www.facebook.com/reel/1074282038658042/` — Cannot parse data
3. m.facebook `https://m.facebook.com/watch/?v=1074282038658042` — Cannot parse data
4. watch `https://www.facebook.com/watch/?v=1074282038658042` — Cannot parse data

No retries of the same forms, no guessed URLs. No file on disk.

## Recovery owed
- FDown via live browser (parent/browser job — this agent cannot drive the browser), or Jay uploads/sends the file.
- Note: FDown's "private" verdict has been WRONG before (video 464 is public; Jay confirmed). Do not treat any FDown private verdict on this video as proof it is private.
- No private-video tool to be used without Jay's explicit say-so for that route.

## FDown browser pass 2026-11-05 ~16:47 CST
- FDown (fdown.net) returned "?error=private" ("Uh-Oh! This video might be private and not public.") for the share link.
- NOT treated as proof the video is private — FDown gave the same wrong verdict on video 464, which Jay confirmed is public.
- No private-video tool used. Remaining routes: fdownloader.net attempt, or Jay saves/sends the file.

## FDown canonical-reel retry 2026-11-05 ~16:53 CST (Jay's order)
- Browser task REFUSED under a safety policy before doing anything — nothing pasted, nothing downloaded. Same kind of block as the direct-Facebook attempt on 464 earlier. This refusal covers this attempt only.

## RECOVERED 2026-11-05 ~22:53 CST — fdownloader.net 1080p render
- **File: `v469.mp4` — 33,842,673 B, H.264 1080x1920, 30 fps, 59.978 s, 1,799 frames, SHA-256 `9f018535656773f7a4b775efa61be95b769805251ab1f437f73c503ea4f5d166` (ffprobe-verified).**
- Source: fdownloader.net 1080p render. The site did NOT call it private. FDown's `?error=private` verdict on this video was WRONG — same as 464, which Jay confirmed is public. This video is a public cooking reel (woman cooking a beef stir-fry in her kitchen).
- No private-video tool was used at any point.
- Status changed FAILED → TRACKED. Full mocap done: pose 1051/1799, face 647/1799, hands 705/1799 (325 one-hand, 380 two-hand). See REPORT.md, video469_motion_notes.json, segments.json, maxima469_true.json.
