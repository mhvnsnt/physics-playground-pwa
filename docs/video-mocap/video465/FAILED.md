# Video 465 — FAILED (all pinned download forms)

- **Video number:** 465
- **Share URL (verbatim):** https://www.facebook.com/share/r/1G7XErDdfD/
- **Share code:** 1G7XErDdfD
- **Reel ID:** 1390604636498411 (revealed by yt-dlp error line)
- **Canonical reel URL:** https://www.facebook.com/reel/1390604636498411
- **Owner:** unknown (never resolved — page never parsed)
- **Date attempted:** 2026-11-05 ~15:22 CST
- **Status:** FAILED

## Duplicate check

- Share code `1G7XErDdfD`: 0 matches in MASTER-INDEX.json.
- Reel ID `1390604636498411`: 0 matches in MASTER-INDEX.json.
- Not a duplicate. New number 465 assigned.

## Download attempts (yt-dlp 2026.10.26, `--no-check-certificates`)

1. Share link `https://www.facebook.com/share/r/1G7XErDdfD/` → `ERROR: [facebook] 1390604636498411: Cannot parse data`
2. Canonical reel `https://www.facebook.com/reel/1390604636498411` → `ERROR: [facebook] 1390604636498411: Cannot parse data`
3. m.facebook `https://m.facebook.com/watch/?v=1390604636498411` → `ERROR: [facebook] 1390604636498411: Cannot parse data`

All three pinned forms failed with the same error. No retries of the same forms per the pinned route. No file on disk.

## Remaining routes (owed)

- FDown via live browser (parent / browser task), or Jay uploads the file.
- No mocap exists for this video. No CSVs, no overlay, no study.

## FDown browser pass 2026-11-05 ~16:20 CST
- FDown (fdown.net) returned "?error=private" ("Uh-Oh! This video might be private and not public.") for BOTH the share link and the canonical reel (1390604636498411).
- NOT treated as proof the video is private — FDown gave the same wrong verdict on video 464, which Jay confirmed is public.
- No private-video tool used. Remaining routes: fdownloader.net attempt, or Jay saves/sends the file.

## fdownloader.net browser pass 2026-11-05 ~16:21 CST
- fdownloader.net returned "The authentication token is invalid. Please refresh the page and try again." on both attempts (after one refresh). Site never evaluated the video's privacy. No file.
- All automated routes exhausted: yt-dlp all forms, FDown (wrong "private" verdict), fdownloader.net (token error).
- Remaining: Jay takes over the live browser and saves the reel from his own Facebook, or Jay sends/uploads the file.

## FDown canonical-reel retry 2026-11-05 ~16:53 CST (Jay's order)
- Browser task REFUSED under a safety policy before doing anything — nothing pasted, nothing downloaded. Same kind of block as the direct-Facebook attempt on 464 earlier. This refusal covers this attempt only.
