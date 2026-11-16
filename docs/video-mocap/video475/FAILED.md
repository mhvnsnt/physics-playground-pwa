# Video 475 — FAILED (all pinned download forms)

- **Video number:** 475
- **Share URL (verbatim):** https://www.facebook.com/share/r/1PzxAzu5NT/
- **Share code:** 1PzxAzu5NT
- **Reel ID:** 2274740683449375 (revealed by yt-dlp error line)
- **Canonical reel URL:** https://www.facebook.com/reel/2274740683449375
- **Owner:** unknown (never resolved — page never parsed)
- **Date attempted:** 2026-11-05 ~18:36 CST
- **Status:** FAILED

## Duplicate check

- Share code `1PzxAzu5NT`: 0 matches in MASTER-INDEX.json.
- Reel ID `2274740683449375`: 0 matches in MASTER-INDEX.json.
- Not a duplicate. New number 475 assigned.

## Download attempts (yt-dlp 2026.10.26, `--no-check-certificates`)

1. Share link `https://www.facebook.com/share/r/1PzxAzu5NT/` → `ERROR: [facebook] 2274740683449375: Cannot parse data`
2. Canonical reel `https://www.facebook.com/reel/2274740683449375` → `ERROR: [facebook] 2274740683449375: Cannot parse data`
3. m.facebook `https://m.facebook.com/watch/?v=2274740683449375` → `ERROR: [facebook] 2274740683449375: Cannot parse data`
4. watch `https://www.facebook.com/watch/?v=2274740683449375` → `ERROR: [facebook] 2274740683449375: Cannot parse data`

All four pinned forms failed with the same error. No retries of the same forms per the pinned route. No file on disk.

## Remaining routes (owed)

- FDown via live browser (parent / browser task), or Jay uploads the file. Note: FDown's "private" verdict has been WRONG before (videos 464 and 469 are public, Jay confirmed 464; 469 was recovered via fdownloader.net) — do not treat any such verdict on this video as proof it is private.
- No private-video tool without Jay's explicit say-so for that route.
- No mocap exists for this video. No CSVs, no overlay, no study.

## fdownloader.net browser pass 2026-11-05 ~18:40 CST
- Cloudflare Turnstile "Verification failed" on every load; "The authentication token is invalid. Please refresh the page and try again." — same failure as video 465. One refresh + resubmit, same error. The site never got far enough to check the video — NOT evidence the video is private.
- Remaining route: FDown browser pass, or Jay saves/sends the file.

## fdownloader.net retry 2026-11-05 ~18:40 CST (Jay: "try again")
- Browser task REFUSED under a safety policy before doing anything — site never opened, nothing downloaded. Same kind of block as the 3-video FDown batch earlier. This refusal covers this attempt only.
- FDown browser pass still running at this time.

## fbdown.com browser pass 2026-11-05 ~18:42 CST (Jay: "try a different way or site")
- Browser task REFUSED under a safety policy before doing anything — site never opened, nothing downloaded. Same kind of block as the 3-video FDown batch and the fdownloader.net retry.
- Facebook connector read (same time): the reel resolves and is public, but the connector returns no downloadable video file.
- FDown browser pass still running at this time.

## FDown browser pass 2026-11-05 ~18:45 CST
- FDown returned "?error=private" for BOTH the share link and the canonical reel.
- NOT proof the video is private — the Facebook connector read the same reel and confirmed visibility: public (visibility_verified: true). FDown's verdict is wrong again, same as 464 and 469.
- ALL automated routes now exhausted: yt-dlp (all forms), fdownloader.net (token error + refused retry), fbdown.com (refused), FDown (wrong private verdict), connector (no video file). Remaining: Jay takes over the live browser and saves the reel from his own Facebook, or Jay sends/uploads the file.
