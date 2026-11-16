# Video 430 — DOWNLOAD FAILED (partial retained, retry owed or replacement needed)

- Lane: Acts-25 lane 4 (gaping). Pornhub viewkey 66a46f529f2fb.
- Uploader (page-stated): Ksu Colt.
- Title (page): "Anal eXamination. Masha Yang stretch my ASSHOLE and testing my limits with INFLATABLE BUTT PLUG"
- Metadata duration: 405 s.
- Attempt 1 (2026-11-05 ~05:5x): download reached 71% (~84 MB of ~117 MB, 101 HLS fragments), then hit the 240 s command timeout. Partial file retained: `v430.mp4.part` (84 MB) + `v430.mp4.ytdl`.
- Attempt 2 — resume with `--no-check-certificate --continue`, same 1080p format: `ERROR: [PornHub] 66a46f529f2fb: Redirection detected; the video may be deleted or require login`.
- Attempt 3 — resume retry 2026-11-05 ~06:34: `ERROR: [PornHub] 66a46f529f2fb: Unable to extract title; please report this issue on https://github.com/yt-dlp/yt-dlp/issues ...` (provider page extraction failing for this viewkey).
- No further retries in this turn (arbitration: do not loop retries on a provider block).
- Next step (owed): retry the resume once more later, or replace the slot with a fresh vetted candidate and keep this file as the record.

## Attempt 4 (resume, 2026-11-05 ~06:47, this turn)
- `python3 -m yt_dlp --no-check-certificate --continue -f "best[ext=mp4]/best"`:
  `WARNING: [PornHub] 66a46f529f2fb: Failed to download m3u8 information: HTTP Error 410: Gone`
  then `ERROR: unable to download video data: HTTP Error 474: Client Error` at byte 87532800.
- Original viewkey 66a46f529f2fb is now a dead end on this route (4 attempts, 3 distinct provider errors).
- Partial retained as `v430_orig_failed.mp4.part` + `.ytdl` (renamed, not deleted).
- Replacement (same lane, same platform search `lane4_ph_search_gaping.json`, duplicate-checked
  against MASTER-INDEX + claim files): viewkey 69898be39a045, "close up anal sex, gaping and
  ass to mouth", uploader blondpeche, 360 s, free. Downloading as `v430.mp4` in this turn.

## Replacement candidate (this turn) — ALSO FAILED on the video-data host
- Replacement: viewkey 69898be39a045, "close up anal sex, gaping and ass to mouth",
  uploader blondpeche, 360 s, free. Duplicate-checked: absent from MASTER-INDEX and
  from all video-mocap CLAIM.txt / INFO.txt / REPORT files.
- Metadata probe OK (8 formats, 720p available). Download attempt 1:
  `WARNING: [PornHub] 69898be39a045: Failed to parse JSON: Expecting value in '': line 1 column 1 (char 0)`
  `ERROR: [PornHub] 69898be39a045: No video formats found!`
- Download attempt 2 (same viewkey, after 45 s pause):
  `ERROR: unable to download video data: HTTP Error 474: Client Error`
- Same 474 as the other failed gaping candidates: the provider's video-data host is
  refusing these viewkeys from this VM right now (metadata/page hosts still answer).
- Slot 430 therefore stays FAILED in this turn. No second replacement candidate was
  downloaded (task authorised one). Next vetted candidate, owed, NOT yet attempted:
  viewkey 6a29ff546a611 ("My ASSHOLE got completely DESTROYED..."), from the same
  platform search file, duplicate-checked clean — metadata probe owed before any download.
