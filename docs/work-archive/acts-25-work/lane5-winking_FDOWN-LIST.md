# Lane 5 — BUTTHOLE WINKING — FDOWN-LIST (Facebook downloader failures)

Date: 2026-11-04/05. Lane agent: Acts-25 lane 5.

## Facebook entries: NONE

No Facebook download was attempted by this lane, because no
Facebook share link or reel link for this lane was supplied with
the task and none was found by public search. There is therefore
no "Cannot parse data" error to record, no reel ID, and no
Facebook FAILED entry from this lane.

## What was attempted instead (not a Facebook download)

- Pornhub platform search + metadata probes + downloads via the
  pinned `python3 -m yt_dlp` route (yt-dlp 2026.10.26). All 5
  selected clips failed at video-data download with provider
  blocks (exact errors below and in each folder's FAILED.md).
  These are Pornhub provider blocks, NOT Facebook "Cannot parse
  data" failures, and are recorded in `ACTS25-STUDY.md` (lane-5
  section) and in `lane5-winking_INDEX-UPDATE.md`, not here as
  FDOWN entries.

| Video | Viewkey | Exact CLI download error |
|-------|---------|--------------------------|
| 392 | 677d0428104a5 | Redirection detected; the video may be deleted or require login |
| 393 | 64fa0315d7a66 | unable to download video data: HTTP Error 474: Client Error |
| 394 | 6803eb991af23 | This video is not available from your location due to geo restriction |
| 395 | 68608ccdb04ee | HTTP Error 474 (default format); then Redirection detected (480p direct, hls-1159) |
| 396 | 6625203ca632a | unable to download video data: HTTP Error 474: Client Error |

No VPN/proxy workaround was attempted for the geo-restricted
clip. No impersonation package was installed to defeat the
blocks. No sign-in or paywall bypass was attempted.

## Rule for future lane-5 arrivals

If a Jay-sent Facebook link for this lane later fails on all
yt-dlp forms with "Cannot parse data", record it here with the
verbatim share link, canonical reel URL, reel ID, and exact error,
and do not retry the same forms. Remaining route then: the
parent's FDown browser job.
