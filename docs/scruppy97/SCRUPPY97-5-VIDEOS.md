# Scruppy97 — 5 videos attempt (2026-11-05)

**Result: 0 of 5 downloaded, 0 tracked.** Nothing was substituted, no still was
presented as video, and the authored sequence stays labelled AUTHORED.

## The 5 attempted (all her own X posts, from the browser pass's 17)

| # | Status ID | Date | Length (Google Videos) | Outcome |
|---|---|---|---|---|
| 1 | 1924116086179393746 | May 18, 2025 | 2:10 | FAILED — guest-token read timeout |
| 2 | 1920842595514650878 | May 9, 2025 | 2:13 | FAILED — guest-token read timeout |
| 3 | 1917256929379864938 | Apr 29, 2025 | 2:15 | FAILED — guest-token read timeout |
| 4 | 1915791019846598738 | Apr 25, 2025 | 2:15 | FAILED — guest-token read timeout |
| 5 | 1895142351938703601 | Feb 27, 2025 | 2:14 | FAILED — guest-token read timeout |

All 5 status IDs were verified absent from the master index before attempting
(0 hits each). No duplicate risk.

## Exact errors

- Plain route (`python3 -m yt_dlp`): `SSL: CERTIFICATE_VERIFY_FAILED —
  self-signed certificate in certificate chain` (the VM's TLS interception).
  Retried with `--no-check-certificates` (environmental cert issue only, not a
  platform gate): the SSL error cleared, then every URL failed at
  `Downloading guest token` with `ERROR: Unable to download JSON metadata:
  The read operation timed out (caused by TransportError(...))`.
  Retried with `--socket-timeout 60 --retries 3` in a background run
  (log: `~/workspace/video-mocap/scruppy97-5-work/download-attempts.log`):
  all 5 failed identically.
- Syndication API (`--extractor-args twitter:api=syndication`, responds
  without a guest token): `No video could be found in this tweet` — tested
  on 1924116086179393746, 1825854394828558770, 1866467841756811724,
  1838032156515279096. Consistent with age-restricted account media not being
  exposed via the unauthenticated syndication endpoint.
- Tweet page HTML (curl, 200 in 1.3 s): shell only — one poster-frame image
  (`pbs.twimg.com/media/GxJIrSUagAAK-ZP`), zero `video_info`/`variants`/`mp4`
  entries. Media loads via the GraphQL API only.

## Diagnosis (measured)

- `api.x.com` (guest-token endpoint): hangs — curl POST produces no response
  within 30 s, on every attempt.
- `x.com` tweet page: 200 in ~1.3 s. `video.twimg.com`: reachable (400 on
  root). So the block is specific to the X API endpoint from this VM, not
  general X connectivity.
- The account is age-restricted (18+, "Age-restricted adult content" in the
  page HTML). The unauthenticated routes that work for public accounts do not
  expose this account's video media.

## What was NOT done

- No sign-in, no cookies from any account, no leak/aggregation site, no
  guessed URLs, no third-party mirror, no downloader that bypasses the
  platform's access control.
- The first download child subagent died in a daemon restart with an empty
  downloads folder; the attempts above were run directly after that.

## Still owed

All 5 forms remain owed: (1) front bounce loop, (2) back-view rear bounce/
sway, (3) lean-forward-and-return cycle, (4) seated torso bounce, (5) one
more front or rear loop. The 17 status URLs are listed in the coordinator
brief; the 12 not attempted are: 1919061719831171191, 1915439617861378137,
1865763515581047221, 1871241412634919243, 1826595235767763021,
1950220125782618438, 1851046628616024377, 1866467841756811724,
1825854394828558770, 1838032156515279096, 1873396384130556271,
1887173586978263502.

## Remaining routes (per the task: never work around the gate)

1. Jay takes over the live browser on her X profile/posts (signed-in view can
   play and download the videos) and sends the files.
2. Jay sends the video files directly.
3. Retry later from a network where api.x.com is reachable — the failure is
   endpoint-specific to this VM, so a different network may succeed with the
   plain yt-dlp route. No retry of the same failing forms is scheduled.
