# Failed-video recovery sweep — master report (2026-11-07)

Jay's order: get ALL the failed videos from the last few days, the way that works — poster page pulls. Coordinator: recovery-sweep coordinator (subagent). Report to the parent agent, not to Jay.

**Excluded, and it stays excluded: 886 (reel 1163265472805334).** Explicit close-up, not a mocap clip — that download was refused and stays refused. Not retried, not in any pull, not worked around.

## Headline numbers

- **23 reels recovered** via poster page pulls (Melanin 10 + Yeahimtyeshae 10 + Mum Liam 3), **59,892,212 B** total.
- **Targeted failed reels still failed: 100+** — the page-pull route only recovers what Facebook serves logged-out; the rest need a signed-in browser or Jay.
- **Wave 1 is fully resolved.** All 7 child agents are done (5 reported normally, 2 died in runtime faults after their work was already on disk and verified — Mookie.mj, identifier).

## Per-poster results

| Poster | Grid total | Downloaded | Failed | Notes |
|---|---|---|---|---|
| Melanin Beauties | 10 (capped) | 10 (905–914) | 0 | 904 itself NOT recovered — takeover-only |
| Yeahimtyeshae | 10 (capped) | 10 (2100–2109) | 0 | 899 NOT in the partial grid; 2110 NOT in the partial grid — both takeover-only |
| Mum Liam | 3 (partial/blocked) | 3 (2500–2502) | 0 | 2112 NOT in the grid; takeover-only |
| Slam Bam Whamm | unknown (walled) | 0 | 4 (478–481) | Grid blocked logged-out (18+ wall); page verified, 28K followers |
| Pia Pear | unknown (walled) | 0 | 1 (888) | Grid not listable logged-out (login prompt; facebook-cli 403) |
| Mookie.mj | 0 (walled) | 0 | 1 (901) | Reels tab is a login shell only — 0 reels served logged-out |
| Boujee Kiity (64 gated) | 378 (2026-11-06 snapshot) | 0 | 65 (64 + 508) | Re-attempted once per form; every one "Cannot parse data" |
| Unknown posters (identifier) | — | 0 | 32 checked | 0 posters identified (see below) |

## Recovered — 23 reels

### Melanin Beauties (agent 78a4c654, parent-spawned) — 10/10, 25,654,221 B
Grid: `~/workspace/video-mocap/melanine-beauties-grid/` (10-reel logged-out cap).

| Video | Reel ID | Bytes | SHA256 (first 12) |
|---|---|---|---|
| 905 | 1160578596545509 | 2,302,049 | af0b9c5bc6bf |
| 906 | 1586533616574512 | 1,581,808 | 18ef5d36f322 |
| 907 | 1615250620346092 | 6,875,661 | e6ec7214f88c |
| 908 | 1648814686945770 | 2,475,297 | 8496712a0df4 |
| 909 | 1660027938923046 | 2,482,600 | def0349a779a |
| 910 | 1694963842207344 | 3,272,793 | 1d0c99493bc9 |
| 911 | 1879381613055590 | 1,180,612 | be57e774721c |
| 912 | 2054544071729915 | 1,926,123 | 745004105d46 |
| 913 | 2200169690874158 | 2,474,032 | 8d9e65886331 |
| 914 | 2455928835214531 | 1,083,246 | 7fc0532158a7 |

### Yeahimtyeshae (agent 4ea5af5a) — 10/10, 27,429,691 B
Grid: `~/workspace/video-mocap/yeahimtyeshae-grid/` (10-reel logged-out cap).

| Video | Reel ID | Bytes | SHA256 (first 12) |
|---|---|---|---|
| 2100 | 940707195586433 | 7,581,435 | 2b0b975fb354 |
| 2101 | 956792807191719 | 1,060,019 | dd4b751b1acb |
| 2102 | 976393905025462 | 2,529,266 | 114022618a2c |
| 2103 | 993456020480094 | 2,639,384 | bcc15fae2811 |
| 2104 | 994679027013164 | 2,125,676 | 7192a710a51b |
| 2105 | 1140636422280105 | 1,764,047 | 85e2ed1a28cc |
| 2106 | 1171609918623873 | 1,422,220 | 446511329dd9 |
| 2107 | 1794675328495404 | 1,350,654 | 832a9bc02550 |
| 2108 | 1825736138764920 | 4,930,755 | 215eeb10f300 |
| 2109 | 39768511946096343 | 2,025,915 | d3dc7a0f85fc |

### Mum Liam (agent 614c1ee9) — 3/3, 6,808,300 B
Grid: `~/workspace/video-mocap/mum-liam-grid/` — PARTIAL: only 3 reels found; the logged-out view did not render/scroll (scrollHeight stuck at 800, empty page title). Not the full page.

| Video | Reel ID | Bytes | SHA256 (first 12) | Caption |
|---|---|---|---|---|
| 2500 | 1121954684022787 | 3,271,087 | 6e85b6d5ca95 | 🥰🥰 |
| 2501 | 1125608680016262 | 1,928,838 | fa51b7a5dd8f | "Happiness is free" |
| 2502 | 1359204629490728 | 1,608,375 | ca59fcf48259 | "Front, front, back. You." |

## Still failed — poster known

| Video | Poster | Reel ID | Exact error / status | Remaining route |
|---|---|---|---|---|
| 888 | Pia Pear (100011427111052, catlife1026) | 1909453307105168 | yt-dlp all forms "Cannot parse data"; grid not listable logged-out (login prompt; facebook-cli 403) | Jay takeover in open tab t1 / Jay sends file |
| 899 | Yeahimtyeshae | 1412515050357148 | yt-dlp all forms "Cannot parse data"; gallery-dl failed; NOT in the partial grid (10-reel cap) | Jay takeover in open tab t1 / Jay sends file |
| 901 | Mookie.mj (100036923950144) | 976805815016309 | yt-dlp all forms "Cannot parse data" (×2 attempts); grid 0 reels logged-out (login shell) | Signed-in browser grid listing + save, or Jay sends file |
| 904 | Melanin Beauties / ShanTheSiren | 1117235380908053 | yt-dlp all forms "Cannot parse data"; plays fine signed in, no gate, no Download option | Jay takeover in open tab / Jay sends file |
| 2110 | Yeahimtyeshae | 4575303206052572 | yt-dlp all 3 forms "Cannot parse data"; NOT in the partial Yeahimtyeshae grid (0 hits) — absence proves nothing, grid is capped | Jay takeover in open tab t1 / Jay sends file; signed-in listing is the only way to see the full grid |
| 2112 | Mum Liam (61595973725250, verified) | 2865309770534531 | yt-dlp all 3 forms "Cannot parse data" (+1 grid retry, same error); NOT in the partial Mum Liam grid | Jay takeover in open tab t1 / Jay sends file; signed-in listing is the only way to see the full grid |
| 478 | Slam Bam Whamm (61594424345463) | 28967171242933634 | yt-dlp all 3 forms "Cannot parse data"; grid walled logged-out | Jay takeover / Jay sends file / signed-in grid listing |
| 479 | Slam Bam Whamm | 3274931339563828 | yt-dlp all 3 forms "Cannot parse data"; grid walled logged-out | Same as 478 |
| 480 | Slam Bam Whamm | 4722233844679190 | yt-dlp forms "Cannot parse data"; grid walled logged-out | Same as 478 |
| 481 | Slam Bam Whamm | 1165300729183281 | yt-dlp forms "Cannot parse data"; grid walled logged-out | Same as 478 |
| 508 | Boujee Kiity (confirmed: line 76 of the 378 grid) | 28341294762164568 | All 3 forms "Cannot parse data" (re-attempted in this sweep) | Jay takeover / Jay sends file |
| 64 Boujee gated | Boujee Kiity | (see reattempt-64-results.json) | Every reel, every form: "Cannot parse data" (re-attempted once per form in this sweep) | Jay takeover / Jay sends file |

## Still failed — poster unknown (identifier agent 05c18d93)

The identifier ran mdown browser-info (logged-out headless Chromium) on 31 reels + 889 already known. **0 posters identified.** For gated reels nothing is served logged-out, so no author info is available by this route — the method is exhausted for these reels. Full map: `~/workspace/video-mocap/failed-recovery/poster-map.json`. Logs: `~/workspace/video-mocap/failed-recovery/logs/`.

| Video | Reel ID | Result | Remaining route |
|---|---|---|---|
| 340 | 1283964474810336 | age-gated 18+ | Signed-in browser / Jay sends file |
| 343 | 1075563008569902 | age-gated 18+ | Signed-in browser / Jay sends file |
| 344 | 1082236717850416 | age-gated 18+ | Signed-in browser / Jay sends file |
| 345 | 28503706502603609 | age-gated 18+ | Signed-in browser / Jay sends file |
| 346 | 1465054368845043 | age-gated 18+ | Signed-in browser / Jay sends file |
| 348 | 955995317057859 | age-gated 18+ | Signed-in browser / Jay sends file |
| 350 | 2636944266722751 | age-gated 18+ | Signed-in browser / Jay sends file |
| 356 | 1081431368218107 | age-gated 18+ | Signed-in browser / Jay sends file |
| 357 | 2183125893086830 | age-gated 18+ | Signed-in browser / Jay sends file |
| 358 | 1782045853015815 | age-gated 18+ | Signed-in browser / Jay sends file |
| 391 | 26826713750359432 | age-gated 18+ | Signed-in browser / Jay sends file |
| 458 | 2160721151498542 | Page crashed (Playwright TargetClosedError), twice incl. retry | Signed-in browser / Jay sends file |
| 460 | 1151587437405513 | Page loaded, no video element (video_elements=0) | Signed-in browser / Jay sends file |
| 461 | 1709689324159984 | age-gated 18+ | Signed-in browser / Jay sends file |
| 464 | 1240853424749072 | age-gated 18+ | Signed-in browser / Jay sends file |
| 465 | 1390604636498411 | Timeout (exit 124), retry also failed | Signed-in browser / Jay sends file |
| 469 | 1074282038658042 | age-gated 18+ | Signed-in browser / Jay sends file |
| 474 | 1461099369565416 | Page loaded, no video element (video_elements=0) | Signed-in browser / Jay sends file |
| 475 | 2274740683449375 | **Not covered by the identifier sweep** — FAILED.md (2026-11-05): yt-dlp all forms "Cannot parse data", owner unknown | Signed-in browser / Jay sends file |
| 477 | 1731261551500969 | age-gated 18+ | Signed-in browser / Jay sends file |
| 486 | 1867691874611962 | age-gated 18+ | Signed-in browser / Jay sends file |
| 492 | 2224277351452156 | age-gated 18+ | Signed-in browser / Jay sends file |
| 493 | 2948444595530597 | age-gated 18+ | Signed-in browser / Jay sends file |
| 494 | 1000981922362933 | age-gated 18+ | Signed-in browser / Jay sends file |
| 502 | 2208756906656594 | age-gated 18+ | Signed-in browser / Jay sends file |
| 504 | 1372423801440057 | Page loaded, no video element (video_elements=0) | Signed-in browser / Jay sends file |
| 505 | 1883873866377031 | age-gated 18+ | Signed-in browser / Jay sends file |
| 889 | 1185046337810167 | age-gated 18+ (already known from its FAILED.md; not re-checked) | Signed-in browser / Jay sends file |
| 891 | 1752488512520346 | age-gated 18+ | Signed-in browser / Jay sends file |
| 896 | 1638189881052184 | age-gated 18+ | Signed-in browser / Jay sends file |

Note: 463 is an X post (bedras, status 2118032735096787387) — out of scope for Facebook page pulls, handled separately.

## Sweep-level findings

1. **Logged-out grid pulls cap at 10 reels per page** (Melanin + Yeahimtyeshae both hit it). Full grids need signed-in listings — parent/main-agent side.
2. **Some pages serve 0 reels logged-out, not 10** — Mookie.mj's reels tab is a login shell; Slam Bam Whamm's grid is 18+-walled; Pia Pear's grid gives a login prompt (facebook-cli 403). The wall varies per poster.
3. **"Age-gated" logged-out does not mean gated signed in** — 899, 901, 904, 2110, 2112 all play fine signed in with no gate. The logged-out verdict is about serving, not the reel.
4. **Re-attempting yt-dlp on already-failed reels recovers nothing** — Boujee 0/65, all identical "Cannot parse data". The route that works is the grid pull for reels Facebook *does* serve logged-out.
5. **Poster identification from logged-out checks is a dead end for gated reels** — 0/32 identified. The only identification route left is the signed-in browser.
6. **2110 and 2112 are NOT in their posters' partial grids** — absence proves nothing (grids capped/partial). Both stay takeover-only.

## Numbering ledger (coordinator-owned, no collisions)

- 905–914: Melanin Beauties grid (10)
- 2000–2099: Pia Pear (unused — grid walled)
- 2100–2109: Yeahimtyeshae grid (10)
- 2200–2299: Mookie.mj (unused — grid empty logged-out)
- 2300–2399: Slam Bam Whamm (unused — grid walled)
- 2400–2499: Boujee Kiity new grid reels (unused — no re-list done)
- 2500–2502: Mum Liam grid (3)
- Highest folder on disk at sweep end: video2502. MASTER-INDEX.json was never edited by this sweep.

## What remains (parent-side, not sweep work)

- **Signed-in grid listings** for: Slam Bam Whamm, Mookie.mj, Pia Pear, Mum Liam (full grid), Yeahimtyeshae (full grid — for 899 + 2110), Melanin Beauties (full grid — for 904 + ShanTheSiren).
- **Jay takeover / Jay sends file** for: 888, 899, 901, 904, 2110, 2112, 478–481, the 64 Boujee gated + 508, and the 32 unknown-poster reels above.
- **Mocap** on the 23 recovered reels (905–914, 2100–2109, 2500–2502) — not run in this sweep, per the brief.
- Context, not sweep scope: 2111 and 2113 were downloaded by parent-side agents (v2111.mp4 5,471,716 B, pipeline running; v2113.mp4 on disk).

## Files

- This report: `~/workspace/video-mocap/FAILED-RECOVERY-2026-11-07.md`
- Progress log: `~/workspace/video-mocap/failed-recovery/progress.md`
- Poster map (identifier, incl. negative result): `~/workspace/video-mocap/failed-recovery/poster-map.json`
- Identifier logs: `~/workspace/video-mocap/failed-recovery/logs/`
- Grids: `~/workspace/video-mocap/{melanine-beauties,yeahimtyeshae,mum-liam,slam-bam-whamm,pia-pear,boujee-kiity}-grid/`
- Boujee re-attempt record: `~/workspace/video-mocap/boujee-kiity-grid/reattempt-64-results.json`
