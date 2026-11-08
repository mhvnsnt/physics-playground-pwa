# Lane 4 (gaping) — sourcing log (Acts-25)
Public free route only: Pornhub verified-model free videos, discovered via the platform's own
search through yt-dlp (flat playlist), metadata verified per video before download.
No paywall, no sign-in, no leak/repost sites, no guessed video IDs.
Downloads: `python3 -m yt_dlp` (pinned route). Note: plain yt-dlp downloads failed on this VM
with cert/proxy errors; `--no-check-certificate` was needed for the video-data hosts
(the page/metadata hosts worked without it). That flag only skips TLS verification for
public free video data; no credentials, no sign-in, no paywall step is involved.

## Final five (videos 428-432)
| video | viewkey | page-stated uploader | title (page) | dur (metadata) | download result |
|---|---|---|---|---|---|
| 428 | 6754b41548543 | Rodrigo Amor | Gaping Her Ts Hole - Lola Morena | 123 s | OK 52 MB, h264 1920x1080 30 fps 3695 f |
| 429 | 6655b74aa52b0 | alexbreecooper | BBC Extreme Anal - AlexBreeCooper vs Hankey's 11 inch thick XXL BBC Dildo | 433 s | OK 127 MB (720p) |
| 430 | 66a46f529f2fb | Ksu Colt | Anal eXamination. Masha Yang stretch my ASSHOLE and testing my limits with INFLATABLE BUTT PLUG | 405 s | PARTIAL 84 MB (71%); resume hit redirection, retry owed |
| 431 | 6529cffdd2a65 | apocalypsex369 | POV Anal fuck leaves her ass gaping and asking for more. | 563 s | downloading (720p) |
| 432 | 65c3a36c60f52 | NowFaceBaby | Extreme anal gaping by NoFaceBaby | 621 s | queued after 431 |

## Failed candidates (not retried on same form; replacements sourced instead)
- 645628dce158d (MySkinnyGF, "The biggest PUSSY GAPE of my life!...", 303 s): `ERROR: unable to download video data: HTTP Error 474: Client Error` (with and without cert check).
- 69c93c8c9dc32 (Kristina Slut, "Intimate Stretch: Gaping Pussy & Womb Workout", 494 s): `ERROR: [PornHub] ... Redirection detected; the video may be deleted or require login` (also "No video formats found" on one attempt).
- 699621a7a7bf1 (Melodi Spreads, "GAPE INSPECTION FOR CLENCHING CUNT", 491 s): HTTP Error 474 (also "No video formats found" on one attempt).
- 69731bff324d4 ("gaping my ass with dildos / solo anal play"): metadata redirection — deleted or login-gated; not used.
- 67c7ae978e355, 66b96fc3eb700, 6527fdaeb06d9, 69420444a8e1c, 66f87887defe6, 67b4c630bb6a8, 67c3454880d40, 67b4358775d9e, 6849ceb595547: metadata null — deleted/login-gated; not used.
- 6664bf9d3c859 (Paradise Jessie, 1414 s) and 6529cffdd2a65 initially held as backups; 6529cffdd2a65 promoted to 431. 1414 s not used (runtime).

## Number collision note
428-432 were claimed only after 392-396 turned out to belong to lane 5 (butthole winking):
my first claim overwrote lane 5's CLAIM.txt in 392-396; on discovery I killed my download run,
restored lane-5 claim text in those folders, removed my tracker/task files there, and moved to
428-432. Lane 5's FAILED.md files in 392-396 were not touched.

## Video 430 — update 2026-11-05 ~06:34
- Resume retry 3: `ERROR: [PornHub] 66a46f529f2fb: Unable to extract title; please report this issue on https://github.com/yt-dlp/yt-dlp/issues ...`
- Partial 84 MB retained. No further retries this turn. See `video430/FAILED.md`.

## Finish log — 2026-11-05 (finisher turn)

- VM rebooted twice during this turn (first ~06:52, second ~08:55). First reboot
  killed 428's tracker at f2640/3695 (no CSVs — tracker writes at end); restarted
  from scratch, completed 3695 rows x 6. All files re-verified after the second reboot.
- 428: TRACKED full video. 3695 rows x 6 CSVs; pose 3405, face 1900, hands 1524.
  Aperture E1-E4 (peaks f900/1220/1944/2400). Overlay 3695 f, 1920x1080, 0 decode errors, 6 stills.
- 429: window tracker had died before this turn (after f10860, no CSVs); restarted once,
  completed window 10800-13002, 2202 rows x 6; pose 2041, face 32, hands 459.
  Aperture E1 f12150-13002 wide hold to end of video. Overlay 2202 f, 0 errors, 4 stills.
- 430: resume attempt 4 (this turn): m3u8 HTTP 410 Gone, then HTTP Error 474 at byte
  87532800 — original viewkey dead on this route. Replacement 69898be39a045
  ("close up anal sex, gaping and ass to mouth", blondpeche, 360 s, duplicate-checked,
  metadata probe OK): attempt 1 "Failed to parse JSON ... No video formats found!",
  attempt 2 HTTP Error 474. Slot stays FAILED. Next candidates probed, NOT downloaded:
  6a29ff546a611 dead ("Redirection detected..."), 6805b241ab3bf unvetted ("PhantomJS not found").
- 431: TRACKED window 450-3600, 3150 rows x 6; pose 2008, face 385, hands 1332.
  Aperture E1 partial (peak f1350), E2 wide f2250, E3 wide f3600. Overlay clean re-render
  3151 f, 0 errors, 9 stills on disk (see collision note below).
- 432: TRACKED window 450-3600, 3150 rows x 6; pose 2973, face 978, hands 1843.
  Aperture: one partial at f900; NO wide hold visible in-window (toy-engaged throughout);
  free hold, if any, is in the owed remainder (frames 3601+). Overlay 3151 f, 0 errors, 8 stills.
- Parallel agent: ran 432's window tracking + prep and the 431/432 overlays during this
  turn. Its 432 CSVs verified (3150 x 6), its 432 overlay verified clean. Its 431 overlay
  run collided with this lane's own 431 overlay run (two writers, same mp4 — 1456
  damaged-block errors on decode); this lane stopped its own run and re-rendered a
  single-writer clean 431 overlay (3151 f, 0 decode errors). Both agents' stills coexist.
- Lane final count: **4 of 5 tracked** (428, 429, 431, 432); 430 FAILED, owed.
- Deliverables: lane-4 section appended to ACTS25-STUDY.md; lane4-gaping_INDEX-UPDATE.md;
  REPORT.md + overlay + stills in each tracked folder; FAILED.md in video430.
