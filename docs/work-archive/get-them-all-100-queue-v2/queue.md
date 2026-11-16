# Get-them-all 100% — Queue v2 (QUEUE PREPARATION ONLY, 2026-11-03)

## Header — standing rules (read first)

- **SmutBase downloads are NEVER parallel: one file at a time, parent live-browser only.** This file downloads nothing. The parent works through it one browser task at a time, smallest first where a size is recorded.
- **Files are local/device-only, NEVER into a public repo.** Model files stay on Jay's own machine / device (workspace `browser_downloads/` or `local-models/`), never pushed to a public repo.
- **No URL is ever guessed.** A URL appears here only if it was recovered verbatim from an existing record (see Search log). Anything else is marked `URL NOT RECOVERED` with context, and needs Jay to re-send that one link.
- **Lae'zel FUTA is already downloading separately** (second file only; the female file is NOT re-downloaded). It is NOT in this queue as a new download. Todo #182 Lae'zel (BG3, female) is already DOWNLOADED below.
- **Already downloaded — listed as DOWNLOADED, not missing:** Qhala (#129), Kasumi (#130), Melanie Hazelton (#180), Chun-li Summer (#181), Conduit (#179), Daldri 2.0 (#178) — all six verified on disk in `browser_downloads/sess-730209713/` on 2026-11-03 (paths + byte sizes in Section B). Do NOT re-download them.
- **Standing limits still stand:** no commercial game files/code/art copied, decrypted or extracted; no leaked/ROM material; no paywall or sign-in bypass; no CAPTCHA solver; no paid purchases; no faked files.
- **Cinema 4D is IN (scope expansion 2026-11-03 ~11:16, overriding all prior exclusions).** `.c4d` items are included in this queue and marked `.c4d-needs-conversion`. A separate lane researches conversion routes; this queue does not convert anything and does not exclude C4D items.
- **Name rule (Jay, 2026-11-03 ~11:20): an odd, off-kilter, or explicit adult name is NEVER a reason to drop an item.** Get it anyway. If a local filename itself causes a handling block, store it locally under a neutral alias filename and record the original name verbatim in the accompanying doc/metadata (this queue + queue.json), so nothing is lost and the item stays findable. A rename must NEVER be used to bypass an age gate, paywall, sign-in, or a site adult-content block. Downloads still go only through the site's normal adult free route.
- **A manifest list is NOT a downloaded file.** Listing a name here does not mean the file exists. Only rows with a verified on-disk path + byte size count as DOWNLOADED.

## Counts (reconciled this run)

| Section | Total | DOWNLOADED | NOT DOWNLOADED | URL NOT RECOVERED | URLs recovered verbatim |
|---|---|---|---|---|---|
| B. All-URLs queue (200 tracked entries) | 200 | 32 | 168 | 151 of the 200 rows have no recovered URL (of those, 18 are DOWNLOADED from earlier sessions whose URL was never recorded, 133 are NOT DOWNLOADED) | 49 |
| B detail: of the 49 recovered-URL rows | 49 | 14 | 35 | — | 49 |
| C. Uncounted batch slots | 77 | 0 (unitemised — no names/URLs to verify) | 77 | 77 (no URL for any slot) | 0 |
| A. Environments | 5 named + 5 unnamed (of the 10) | 0 | 5 named + 5 unnamed | 5 named rows have no URL; the other 5 of the 10 have neither name nor URL recovered | 0 |
| TOTAL queue surface (200 + 77 + 5 named environments) | 282 | 32 | 250 | — | 49 |

### Count discrepancies vs prior audits — explained, not hidden

- Prior audit (all-downloads-100-push, 2026-11-03): 200 entries, 29 downloaded, 171 not yet. **This v2 queue: 32 DOWNLOADED, 168 NOT DOWNLOADED.** Difference = +5 newly downloaded favorites in `sess-730209713/` (Kasumi, Melanie, Chun-li Summer, Conduit, Daldri) minus 2 entries the prior audit counted as 'downloaded in some form' that this queue counts as NOT DOWNLOADED because only extras/textures are on disk and the main file is missing: #44 KM Gengar (textures zip only) and #53 K3RF (extra textures + Ease Menu only). Net: 29 − 2 + 5 = 32. The two partials are flagged in their rows, not silently dropped.
- Prior audit: 49 URLs recovered verbatim, 151 NOT recovered. **Unchanged in v2: 49 / 151.** Correction to the first draft of this file: the workspace-wide SmutBase grep actually returned 498 unique smutba.se strings, NOT 49 — most are unmapped transcript search-result / project URLs that cannot be assigned to a specific todo row without risking a similar-project substitution, which this brief forbids. The todo's own documented method already reviewed those transcripts and promoted only name-matching rows (49). No extra URL from that 498 was promoted into this queue, and none was guessed or substituted. The 3 non-SmutBase todo URLs (OpenGameArt, Blender demo-files, MakeHuman) are outside that grep by definition.
- Batch slots re-verified from `docs/all-urls-todo.json` `unitemised_batch_slots_not_urls`: Batch I 11 + Batch L 60 + Batch M 6 = **77, confirmed, not copied blindly**. Note the todo itself describes Batch I as '15 links, 13 new' (11 slots = 13 new minus Fusta and Cum Geometry v3, already itemised) and Batch M as '10 links, 7 unique' (6 slots = 7 unique minus Speculum, already itemised). Batch L: '62 links, 60 unique', all 60 unitemised.
- Todo #123 Kiriko, original (SultryRenders): URL recovered, but the todo records no on-disk path, so it is queued as NOT DOWNLOADED. Its file may duplicate #189 Kiriko Blacked (rar on disk) — the parent must check before any re-download; do NOT download it twice on assumption.

## A. Environments

All rows: NOT DOWNLOADED. No environment file exists on disk (confirmed by the guys/futas inventory search). No URL for any environment was found in any searched record — see Search log. Size/licence: unknown for all rows unless stated.

| # | Name | Format / note | URL | Size | Licence | Status |
|---|---|---|---|---|---|---|
| E1 | Infected_Heart — Boxing Ring | Map file, use only this file from the pack | URL NOT RECOVERED — named in `finish-everything/props/environments-manifest.json` ('use only Boxing Ring / Concert Stage / Sandy Beach / Stony Beach files') and in the 2026-11-03 gap audit; no project/file URL appears in any searched record. Sent by Jay, source record not found in searched files, needs Jay to re-send that one link. | unknown | unknown | NOT DOWNLOADED |
| E2 | Infected_Heart — Concert Stage | Map file, use only this file from the pack | URL NOT RECOVERED — same context as E1. | unknown | unknown | NOT DOWNLOADED |
| E3 | Infected_Heart — Sandy Beach | Map file, use only this file from the pack | URL NOT RECOVERED — same context as E1. | unknown | unknown | NOT DOWNLOADED |
| E4 | Infected_Heart — Stony Beach | Map file, use only this file from the pack | URL NOT RECOVERED — same context as E1. | unknown | unknown | NOT DOWNLOADED |
| E5 | Mucki's House | **.c4d-needs-conversion** — Cinema 4D, not Blender. INCLUDED per the 2026-11-03 scope expansion (prior 'excluded from the Blender lane' note is overridden); conversion is a separate lane's job, not this queue's. | URL NOT RECOVERED — named only as 'Mucki's House (Cinema4D, not Blender)' in `finish-everything/props/environments-manifest.json`; no project/file URL appears in any searched record. Sent by Jay, source record not found in searched files, needs Jay to re-send that one link. | unknown | unknown | NOT DOWNLOADED |
| E6–E10 | 5 further environments (names NOT recovered) | Part of the '10 SmutBase environments' approved earlier; only the 5 names above are verified fragments. | URL NOT RECOVERED — neither name nor URL appears in any searched record (the environments manifest itself says the full list 'is in parent chat/MEMORY, NOT re-verified here'). Sent by Jay, source record not found in searched files, needs Jay to re-send those links/names. | unknown | unknown | NOT DOWNLOADED |

No other `.c4d` item was found in any searched record (see Search log). If Jay sends another `.c4d` item, it joins this section as `.c4d-needs-conversion` — it is never excluded.

## B. All-URLs queue — 200 tracked entries, smallest first where a size is recorded

Order: smallest recorded size first; the 32 entries with no recorded size sit at the end in todo order (flagged `size not recorded`). 'Size' below is the todo's recorded size string; 'Verified bytes' is measured on disk this run where DOWNLOADED. Licence 'NOT STATED' is the todo's own value, not a gap filled by this queue.

| Queue order | Todo id | Name (batch) | URL | Status | Recorded size | Licence | Verified on-disk path + bytes |
|---|---|---|---|---|---|---|---|
| 1 | 79 | Grussy rig_tools (G) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 58.03 KB | NOT STATED | — |
| 2 | 186 | Wetness Shader node group only (Batch not reported) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | DOWNLOADED | 97,459 bytes on disk | NOT REPORTED YET | browser_downloads/sess-1454347494/browser-download-20261103T010934.316552662Z-10-Wetness_Shader_node_group_only_WTx8q5y.zip (97459 bytes) |
| 3 | 6 | CandyShop candycorn (B) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | DOWNLOADED | 130 KB (site) / 132,748 bytes on disk | CC BY-NC-SA 4.0 | browser_downloads/sess-1454347494/browser-download-20261103T005654.459786345Z-0-candyshop_candycorn_1_0_0.blend (132748 bytes) |
| 4 | 200 | Cum Geometry v3 (Batch I (per on-disk-models.json)) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | DOWNLOADED | 149,250 bytes on disk | CC BY 4.0 | browser_downloads/sess-1454347494/browser-download-20261103T011045.971987371Z-12-Cum_Geometry_v3_by_Ren_Ceifer.blend (149250 bytes) |
| 5 | 32 | Fishnet Material (C) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 155.13 KB | CC BY-NC | — |
| 6 | 7 | CandyShop lollipop (B) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 175.42 KB | NOT STATED | — |
| 7 | 89 | Toybox: Rigged Insertables (H) | https://smutba.se/project/d97102bc-f55b-4ff4-abef-fda120463ea5/ | NOT DOWNLOADED | 14 files, 193.14 KB smallest / 10.99 MB largest | NOT STATED | — |
| 8 | 88 | NaughTyRig (H) | https://smutba.se/project/c278fcf4-1ab6-4ceb-be57-8231a4e7fad7/ | NOT DOWNLOADED | 197.4 KB zip | NOT STATED | — |
| 9 | 198 | Speculum (Batch M (per on-disk-models.json)) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | DOWNLOADED | 292,889 bytes on disk | CC BY-NC 4.0 | browser_downloads/sess-1454347494/browser-download-20261103T010730.455452597Z-9-Speculum.blend (292889 bytes) |
| 10 | 8 | CandyShop candycane (B) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 361.08 KB | NOT STATED | — |
| 11 | 9 | CandyShop popsicle (B) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 515.78 KB | NOT STATED | — |
| 12 | 190 | GoldenThumbs Feminine Humanoid Base Mesh (Primaries) | https://opengameart.org/content/feminine-humanoid-base-mesh | DOWNLOADED | 609,787 bytes on disk | CC0 | local-models/primaries/golden-thumbs-feminine-humanoid-base-mesh.blend (609787 bytes) |
| 13 | 75 | [NULL] 2.0 (F) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 958.99 KB | CC BY-NC-SA | — |
| 14 | 199 | Fusta (Batch I (per on-disk-models.json)) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | DOWNLOADED | 1,639,292 bytes on disk | CC0 1.0 | browser_downloads/sess-1454347494/browser-download-20261103T011258.015015859Z-14-Fusta.blend (1639292 bytes) |
| 15 | 50 | Yeah!-Chan gal (E) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | DOWNLOADED | 2,224,563 bytes on disk | CC0 | browser_downloads/sess-1454347494/browser-download-20261103T005757.567774144Z-1-yeahgal_v2.blend (2224563 bytes) |
| 16 | 52 | Overwatch Themed Butt Plugs (OWTBP) (E) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | DOWNLOADED | 2,273,490 bytes on disk | NOT STATED | browser_downloads/sess-1454347494/browser-download-20261103T005902.566714316Z-3-OWTBP_ywjBsWZ.blend (2273490 bytes) |
| 17 | 51 | Yeah!-Chan boy file (E) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | DOWNLOADED | 2,316,541 bytes on disk | CC0 | browser_downloads/sess-1454347494/browser-download-20261103T010033.941397608Z-4-yeahboy.blend (2316541 bytes) |
| 18 | 10 | Laa Laa (Slendytubbies) (B) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 2.69 MB | NOT STATED | — |
| 19 | 97 | Metaball Squirt (metaballFluid_Squirt_v1.01) (J) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 3.28 MB | NOT STATED | — |
| 20 | 95 | Nyotengu v1.2 (H) | https://smutba.se/project/d9bb21fc-0408-42c5-b43d-55b67087a556/ | NOT DOWNLOADED | 3.37 MB main + 30.69 MB textures | NOT STATED | — |
| 21 | 11 | Dipsy (Slendytubbies) (B) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 3.55 MB | NOT STATED | — |
| 22 | 110 | Rouge The Onahole (K) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 3.61 MB | NOT STATED | — |
| 23 | 12 | Tinky Winky (Slendytubbies) (B) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 3.65 MB | NOT STATED | — |
| 24 | 135 | Nico Robin (Replacement 4 (also 16-file job, first)) | https://smutba.se/project/6aeadf7a-9be6-4285-ad47-a0c1abfeb6f6/ | NOT DOWNLOADED | 3.89 MB | CC BY-NC-ND | — |
| 25 | 53 | K3RF (extra textures landed; main file missing) (E) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — (extras/textures only on disk; main file NOT downloaded: browser_downloads/sess-1454347494/Extra_Textures_and_Ease_Menu.zip (textures + Ease Menu only)) |
| 26 | 134 | Build-A-Bod Female only (SmutBase 13) | https://smutba.se/project/0b8ceb43-a258-4dbf-b867-e07d500f2d70/ | DOWNLOADED | 4.18 MB female file; 4,386,706 bytes on disk (7z) | CC BY 4.0 | browser_downloads/sess-3768164200/browser-download-20261102T210615.854597374Z-1-BuildABod_Female_1_3.7z (4386706 bytes) |
| 27 | 101 | Metaball cum (J) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 4.66 MB | NOT STATED | — |
| 28 | 30 | Teeth and Tongue Mesh Pack (C) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 4.71 MB | Beerware | — |
| 29 | 77 | Kabal Penis (F) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 4.9 MB | NOT STATED | — |
| 30 | 13 | Po (Slendytubbies) (B) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 5.7 MB | NOT STATED | — |
| 31 | 109 | Amy rose (leonite) (K) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 6.72 MB | CC BY-ND 3.0 | — |
| 32 | 94 | Widowmaker Spider v4.6 (H) | https://smutba.se/project/b47d2b44-c636-4732-814d-dadd49dfb65a/ | NOT DOWNLOADED | 7.15 MB | NOT STATED | — |
| 33 | 41 | Rumi Usagiyama IK+Rigify (leonite) (C) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 7.21 MB | NOT STATED | — |
| 34 | 92 | Fluid Painter NSFW (H) | https://smutba.se/project/91fca296-c230-459e-b745-00ae0fed1684/ | NOT DOWNLOADED | 8.28 MB | NOT STATED | — |
| 35 | 72 | Core Chan (F) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 8.33 MB | CC BY-SA | — |
| 36 | 169 | Spooki (Bulma + proportions 10) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | DOWNLOADED | 8.86 MB site-listed / 9,289,900 bytes on disk | NOT STATED in retry report | browser_downloads/sess-1454347494/browser-download-20261103T011127.924078371Z-13-Spooki_-_Public_Release.zip (9289900 bytes) |
| 37 | 70 | Allay Minecraft (F) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 8.89 MB | CC BY | — |
| 38 | 156 | Dr. Drigg Fortnite Female Base (Areola / body-type 10) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 9.55 MB | NOT STATED | — |
| 39 | 54 | Halloween Themed Sex Toys (HTST) (E) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | DOWNLOADED | 10,588,951 bytes on disk | NOT STATED | browser_downloads/sess-1454347494/browser-download-20261103T010309.378239299Z-6-HTST.blend (10588951 bytes) |
| 40 | 55 | Halloween Themed Sex Toys 2 (HTST2) (E) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | DOWNLOADED | 10,883,795 bytes on disk | NOT STATED | browser_downloads/sess-1454347494/browser-download-20261103T010559.563231068Z-7-HTST_XEc2G42.blend (10883795 bytes) |
| 41 | 56 | Rahkasa (E) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | DOWNLOADED | 11,017,893 bytes on disk | CC0 | browser_downloads/sess-1454347494/browser-download-20261103T010712.710408734Z-8-Rahkasa.blend (11017893 bytes) |
| 42 | 57 | Halloween Themed Sex Toys 3 (HTST3) (E) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 10.55 MB | NOT STATED | — |
| 43 | 108 | rouge the bat (leonite) (K) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 11.85 MB | CC0 | — |
| 44 | 31 | Thicc Miss Circle (C) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 12.42 MB | NOT STATED | — |
| 45 | 183 | Astra (Valorant) (Melanie-like 4) | https://smutba.se/project/eac7dd0a-873b-4f16-9da0-b7cdac399445/ | DOWNLOADED | 13.2 MB main (textures 163.85 MB); 13,839,497 bytes on disk | NOT STATED in inventory | browser_downloads/sess-3768164200/browser-download-20261102T220554.597209273Z-5-foxxo7d_astra_gndIjvl.blend (13839497 bytes) |
| 46 | 74 | Human Cage (F) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 14.13 MB | CC BY | — |
| 47 | 34 | Mina Ashido (C) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 15.11 MB | NOT STATED | — |
| 48 | 37 | Charmcaster (C (also D duplicate)) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 15.2 MB | CC BY-SA | — |
| 49 | 14 | Edith Up (B) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 16.13 MB | NOT STATED | — |
| 50 | 87 | Ultimate Cum Library v2 (H) | https://smutba.se/project/623b84b7-7fe0-4a74-92b1-e28b1695fbbc/ | NOT DOWNLOADED | txt 404 B + main 16.96 MB | NOT STATED | — |
| 51 | 107 | Honey The Cat Stylized (K) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 17.9 MB | NOT STATED | — |
| 52 | 58 | Halloween Themed Sex Toys 4 (HTST4) (E) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 18.52 MB | NOT STATED | — |
| 53 | 24 | KM Eve and Evan Probe (C) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 18.9 MB | NOT STATED | — |
| 54 | 157 | Nicole (thick hourglass) (Areola / body-type 10) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 20.71 MB | NOT STATED | — |
| 55 | 78 | King Spade (F) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 21.86 MB | NOT STATED | — |
| 56 | 93 | Domina 1.0 (H) | https://smutba.se/project/80a1c99e-9ec7-43fc-90d8-b1b8c6eec861/ | NOT DOWNLOADED | 22.64 MB main + 79.55 MB textures | NOT STATED | — |
| 57 | 126 | Jessy 2.0 (SmutBase 13) | https://smutba.se/project/19f608d9-7740-4659-9043-8a2d323db8a5/ | DOWNLOADED | 26.31 MB file; 27,588,506 bytes on disk | CC BY-NC-ND 4.0 | browser_downloads/sess-3768164200/browser-download-20261102T210359.398904204Z-0-Jessy_v2.blend (27588506 bytes) |
| 58 | 143 | Tsunade (16-file job) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 26.42 MB | CC0 | — |
| 59 | 121 | Roxanne Wolf (Batch 3) | https://smutba.se/project/1a2773b7-8d58-49a7-aece-a250b74238d1/ | NOT DOWNLOADED | 27.99 MB + 30.23 MB textures | CC BY-NC-ND | — |
| 60 | 36 | Tsuyu Asui (C) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 32.65 MB | NOT STATED | — |
| 61 | 188 | The Wolf + Rig, Werewolf version (GLB) (Sketchfab / separate GLB download) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | DOWNLOADED | 35,225,136 bytes on disk (GLB) | NOT STATED | browser_downloads/sess-1454347494/browser-download-20261103T015729.167123732Z-20-the_wolf__rig_blender_werewolf_version.glb (35225136 bytes) |
| 62 | 187 | The Wolf + Rig, Women's version (Sketchfab approved set (also TeraBox Wolf job)) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | DOWNLOADED | 37,448,458 bytes on disk (TeraBox zip); GLB inside 35,340,484 bytes; page lists 1.1M tris | CC Attribution (Sketchfab page) | browser_downloads/sess-1454347494/browser-download-20261103T014438.666117426Z-19-the-wolf-rig-blender-womens-version-porn.zip (37448458 bytes) |
| 63 | 184 | Milking machine v1.03 (Batch not reported) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | DOWNLOADED | 37,834,254 bytes on disk | NOT REPORTED YET | browser_downloads/sess-1454347494/browser-download-20261103T010944.394386151Z-11-milking_machine_-_v1.03_auMRVjL.blend (37834254 bytes) |
| 64 | 185 | Milking machine v1.02 (Batch not reported) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | DOWNLOADED | 38,136,240 bytes on disk | NOT REPORTED YET | browser_downloads/sess-1454347494/browser-download-20261103T012015.703477615Z-17-milking_machine_-_v1.02.blend (38136240 bytes) |
| 65 | 171 | Kyoko (Bulma + proportions 10) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 43.17 MB live (earlier 65.56 MB) | Beerware (live listing; earlier listing said 65.56 MB CC BY-NC) | — |
| 66 | 170 | Lady Annalie (Ann v1.11 Public) (Bulma + proportions 10) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | DOWNLOADED | 43.67 MB site-listed / 45,793,332 bytes on disk | NOT STATED | browser_downloads/sess-1454347494/browser-download-20261103T011724.902650108Z-15-Ann_v1.11_Public.blend (45793332 bytes) |
| 67 | 44 | KM Gengar (D) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | blend 44.18 MB / textures 4.39 MB / SFM 5.65 MB / unitypackage 57.51 MB | CC0 | — (extras/textures only on disk; main file NOT downloaded: browser_downloads/sess-1454347494/textures_lzOS7fR.zip (textures only, 4,608,107 bytes)) |
| 68 | 29 | Kyoka Jiro (C) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 45.28 MB | NOT STATED | — |
| 69 | 191 | Blender Studio Human Base Meshes (female only) (Primaries) | https://www.blender.org/download/demo-files/#assets | DOWNLOADED | 50,643,039 bytes on disk (zip) | CC0 | local-models/primaries/human-base-meshes-bundle-v1.4.1.zip (50643039 bytes) |
| 70 | 33 | Rumi Usagiyama / Mirko (kirigame_5) (C) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 49.82 MB | NOT STATED | — |
| 71 | 26 | Carnage Marvel Tokon (C) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 52.33 MB | NOT STATED | — |
| 72 | 105 | Amy the Hedgehog v2 (K) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 54.37 MB | CC0 | — |
| 73 | 152 | Harley Quinn G&M (16-file job) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 56.21 MB | NOT STATED | — |
| 74 | 158 | Danica (Areola / body-type 10) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 57.28 MB / 56.03 MB | NOT STATED | — |
| 75 | 131 | Helen Parr (SmutBase 13) | https://smutba.se/project/26ac3ae3-33a2-4501-b425-e4b2413e9de6/ | NOT DOWNLOADED | 57.6 MB reworked / 56.05 MB original | CC BY 4.0 | — |
| 76 | 28 | Momo Yaoyorozu IK+Rigify (C) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 58.66 MB | CC BY-ND | — |
| 77 | 23 | Cheelai (C) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 59.27 MB | NOT STATED | — |
| 78 | 142 | Yor Forger + Bond (16-file job) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 59.29 MB | CC0 | — |
| 79 | 45 | Meggy Spletzer (D) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 62.74 MB | NOT STATED | — |
| 80 | 102 | Cream The Rabbit W/ Rouge Suit (K) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 65.71 MB | CC BY-NC-ND | — |
| 81 | 114 | Farnese thicc (small file only) (Batch 3) | https://smutba.se/project/a83f70d2-5efc-478d-ab74-3a784458437d/ | NOT DOWNLOADED | 68.06 MB small file (also listed: 124.53 MB, 420.2 MB) | CC BY | — |
| 82 | 47 | Miasma (D) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 70.26 MB | NOT STATED | — |
| 83 | 111 | KM Rouge Proportions Mod (K) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 70.41 MB | NOT STATED | — |
| 84 | 48 | Kirill Volkov (D) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 73.11 MB | NOT STATED | — |
| 85 | 137 | Lifeline (Apex) (Melanie-like 4) | https://smutba.se/project/f3e9b667-04e6-4907-bdb0-79e2c5ba7262/ | NOT DOWNLOADED | 78.61 MB update file | NOT STATED | — |
| 86 | 128 | Torin (Thicc Torin + IK Rig) (SmutBase 13) | https://smutba.se/project/678fb578-0c8e-4c37-935e-4ff38901d52f/ | NOT DOWNLOADED | 80.36 MB / 80.35 MB | CC BY-NC-ND 4.0 | — |
| 87 | 42 | Android 18 (D) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 81.84 MB | CC BY-SA | — |
| 88 | 40 | PVZ PeaBlaze (C) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 83.08 MB | NOT STATED | — |
| 89 | 27 | Servant-Chan (C) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 84.87 MB | NOT STATED | — |
| 90 | 38 | Tickle Chair (C) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 94.02 MB | Beerware | — |
| 91 | 144 | Makima (16-file job) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 96.81 MB main + 604.75 MB textures | NOT STATED | — |
| 92 | 150 | Marge Simpson (16-file job) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 99.23 MB | NOT STATED | — |
| 93 | 112 | Thicc Videl (Batch 3) | https://smutba.se/project/99d607a4-5c19-4c2d-b033-16734171a7f0/ | NOT DOWNLOADED | 102.15 MB | CC0 | — |
| 94 | 178 | Daldri 2.0 (Taste board (rank 4)) | https://smutba.se/project/4c4e873f-ffe1-4322-bd23-b671b06ac848/ | DOWNLOADED | size not recorded | NOT STATED | browser_downloads/sess-730209713/browser-download-20261103T170424.632030939Z-5-Daldri_Final_2.02_H9dlq2G.blend (108735384 bytes) |
| 95 | 129 | Qhala Blender Upgrade 1.1 (SmutBase 13) | https://smutba.se/project/4c7cfba9-6c9e-47ac-a450-8bd7cda0a52e/ | DOWNLOADED | 111.65 MB blend vs 1.32 GB rar + 0.8 MB previews - DISCREPANCY, verify which files are listed before downloading | CC BY-NC-SA 4.0 (earlier check said CC BY-NC 4.0 - re-check) | browser_downloads/sess-730209713/browser-download-20261103T155142.223669264Z-0-Qhala_Upgrade_Version_1.1_XiMddxB.blend (117072476 bytes) |
| 96 | 172 | Robot Policewoman (Bulma + proportions 10) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 120.51 MB live (earlier 23.03 MB) | NOT STATED | — |
| 97 | 104 | KaiRouge (K) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 122.58 MB | NOT STATED | — |
| 98 | 166 | Amazon (Dragon's Crown) (Amazon group) | https://smutba.se/project/4b1f26cb-2c7a-471b-89cb-6aaeb51019fc/ | NOT DOWNLOADED | 132.37 MB site-listed | NOT STATED | — |
| 99 | 73 | O'Pai (F) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 137.39 MB | NOT STATED | — |
| 100 | 35 | Roku God of Nothing (C) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 139.19 MB | NOT STATED | — |
| 101 | 140 | Amethyst (the pink one, v1.0.1) (Amethyst alone) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 139.93 MB | NOT STATED | — |
| 102 | 138 | Sheva Alomar (main file only) (Melanie-like 4) | https://smutba.se/project/affd62a4-5c29-4603-b579-f98a7c91e8c0/ | NOT DOWNLOADED | 144.63 MB main (textures 692.17 MB held back) | NOT STATED | — |
| 103 | 91 | KinoPeach / Wii-fit trainer (H) | https://smutba.se/project/8fe5624b-66f0-4eef-9e71-9a93cde58781/ | NOT DOWNLOADED | 155.01 MB / 141.23 MB | NOT STATED | — |
| 104 | 25 | spikeDk (C) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 172.43 MB | NOT STATED | — |
| 105 | 39 | Ghostface Female (C) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 176.04 MB | NOT STATED | — |
| 106 | 151 | Shego (16-file job) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 177.13 MB | NOT STATED | — |
| 107 | 173 | Meriem (Bulma + proportions 10) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 180.43 MB | NOT STATED | — |
| 108 | 133 | Hilde (SmutBase 13) | https://smutba.se/project/967ea55c-9d51-44a6-a829-994d2dc2bc01/ | NOT DOWNLOADED | 188.36 MB | CC BY-NC-ND 4.0 | — |
| 109 | 123 | Kiriko, original (SultryRenders) (SmutBase 13) | https://smutba.se/project/7ab30c08-4df9-446f-a256-db30c6bfe71e/ | NOT DOWNLOADED | 198.97 MB vs 1.45 GB - DISCREPANCY, re-check at download | CC BY 4.0 on first check; CC BY-NC-ND 4.0 on second check - DISCREPANCY, re-check at download | — |
| 110 | 189 | Kiriko Blacked (Downloaded via another job (NOT SmutBase 13)) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | DOWNLOADED | 208,638,263 bytes on disk (rar) | CC BY-NC-ND 4.0 (earlier page view said CC BY 4.0 - DISCREPANCY, re-check) | browser_downloads/sess-3768164200/browser-download-20261102T212018.774061466Z-3-SultryRendersKiriko_Blacked.rar (208638263 bytes) |
| 111 | 125 | Halloween Special (SmutBase 13) | https://smutba.se/project/ead15e47-2bc7-4a25-8fd2-39fbc724cbba/ | NOT DOWNLOADED | 202.07 MB | CC BY 4.0 | — |
| 112 | 49 | Naoe Fujibayashi (D) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 205.95 MB main / 720.2 MB textures / 56.38 MB moisture | CC BY-SA | — |
| 113 | 132 | Ultimate Kiriko, curvy file only (SmutBase 13) | https://smutba.se/project/5c11fba8-1a0f-4b8e-a132-1ed48f64382a/ | NOT DOWNLOADED | 212.84 MB curvy file (NOT the 3.22 GB full file) | CC BY-NC-ND 4.0 | — |
| 114 | 159 | Sigrid (Areola / body-type 10) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 219.72 MB | NOT STATED | — |
| 115 | 160 | Sable Ward (main only) (Areola / body-type 10) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 220.82 MB main only | NOT STATED | — |
| 116 | 117 | Minthara (Batch 3) | https://smutba.se/project/d9f8b457-16b7-4206-bd88-1700603b3ea8/ | NOT DOWNLOADED | 222.27 MB | CC BY-SA | — |
| 117 | 43 | She Hulk Futa+Female (NinNinja) (D) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 236.77 MB main / 232.15 MB textures / 431.35 MB female blend / 212.0 MB female textures | CC0 | — |
| 118 | 106 | Rouge the Bat (nottanj) (K) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 239.12 MB | NOT STATED | — |
| 119 | 119 | Nxyara (Batch 3) | https://smutba.se/project/0f45faeb-d1c5-4d01-be68-08f12d3ca1a7/ | NOT DOWNLOADED | 240.24 MB (file spelled Nyxara) | CC BY-NC-ND | — |
| 120 | 96 | Pharah v2.0 (H) | https://smutba.se/project/ef1e3c65-af73-4ade-b710-c0f071aba470/ | NOT DOWNLOADED | 265.29 MB main (+ 16.29 MB model guide) | NOT STATED | — |
| 121 | 192 | MPFB system assets (Primaries) | https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip | DOWNLOADED | 280,737,770 bytes on disk (zip) | CC0 | local-models/primaries/mpfb-system-assets-cc0.zip (280737770 bytes) |
| 122 | 69 | Anal Candle Holder (F) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 274.08 MB | CC BY-SA | — |
| 123 | 120 | Blue Diamond (Batch 3) | https://smutba.se/project/f8436d7e-ada1-4b5f-bd0d-c06288ac0021/ | NOT DOWNLOADED | 275.62 MB | CC BY-NC-ND | — |
| 124 | 113 | Da'ree (Batch 3) | https://smutba.se/project/f4d5b5ea-6366-47b3-a410-484784a69e2f/ | NOT DOWNLOADED | 278.27 MB | CC BY-SA | — |
| 125 | 161 | K/DA Ahri (Areola / body-type 10) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 281.93 MB | NOT STATED | — |
| 126 | 162 | Cydney (Areola / body-type 10) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 282.31 MB | NOT STATED | — |
| 127 | 174 | Tifa (main file only) (Bulma + proportions 10) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 282.87 MB main only | NOT STATED | — |
| 128 | 90 | D.va set (Overwatch models used in D.va does Overwatch) (H) | https://smutba.se/project/736d2598-5184-4386-8e73-5c1e5a7f8af7/ | NOT DOWNLOADED | 13 files, 287.39 MB smallest / 739.29 MB largest | NOT STATED | — |
| 129 | 1 | Colette Tatou 2.0 (A (also G duplicate)) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 293.05 MB | NOT STATED | — |
| 130 | 46 | Summer Festival Sombra (D) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 294.14 MB | NOT STATED | — |
| 131 | 139 | Bangalore (Apex) (Melanie-like 4) | https://smutba.se/project/e09f74b3-a9c8-4b6e-8e26-c4f7763829cc/ | NOT DOWNLOADED | 303.5 MB | NOT STATED | — |
| 132 | 3 | Thog (A) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 309.14 MB | NOT STATED | — |
| 133 | 71 | K'Ino (F) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 310.92 MB | CC BY-NC-ND | — |
| 134 | 175 | Bellara (Bulma + proportions 10) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 315.21 MB live | NOT STATED | — |
| 135 | 122 | Adri (SmutBase 13) | https://smutba.se/project/e371196e-c8ac-4c48-b9ee-a73450bc474e/ | DOWNLOADED | 546.07 MB / 324.11 MB page files; 339,853,206 bytes on disk (rar) | CC BY-NC-ND 4.0 | browser_downloads/sess-3768164200/browser-download-20261102T210735.468903080Z-2-Adrii_v5.2.rar (339853206 bytes) |
| 136 | 130 | Kasumi (SmutBase 13) | https://smutba.se/project/f608229b-c1c6-4ee5-bfdd-1181774fd04e/ | DOWNLOADED | 334.39 MB | CC BY-NC 4.0 | browser_downloads/sess-730209713/browser-download-20261103T155753.344721497Z-1-DOA_-_Kasumi.blend (350636704 bytes) |
| 137 | 180 | Melanie Hazelton (Taste board (rank 6)) | https://smutba.se/project/53d11e6b-83c5-4113-a923-3caed1ff571b/ | DOWNLOADED | 339.19 MB | CC BY-NC-ND 4.0 | browser_downloads/sess-730209713/browser-download-20261103T161126.234881845Z-2-MEL_LBF_V2_P.blend (355661664 bytes) |
| 138 | 103 | Lien-Da (K) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 339.72 MB | NOT STATED | — |
| 139 | 182 | Lae'zel (BG3) (Replacement 4) | https://smutba.se/project/d441579f-a611-42d9-bfa8-40f50984387d/ | DOWNLOADED | 357,197,367 bytes on disk (zip) | CC BY-NC-ND | browser_downloads/sess-3981013177/browser-download-20261102T223055.904083983Z-0-Laezel.zip (357197367 bytes) |
| 140 | 163 | Follie (Areola / body-type 10) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 367.94 MB | NOT STATED | — |
| 141 | 176 | Leifang (Bulma + proportions 10) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 374.27 MB | NOT STATED | — |
| 142 | 164 | Mesa Heirloom (Areola / body-type 10) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 381.09 MB | NOT STATED | — |
| 143 | 167 | Dame Aylin, normal ONLY (Amazon group) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 381.98 MB (NOT the futa 384.18 MB file) | NOT STATED | — |
| 144 | 146 | Ashe (16-file job) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 384 MB | NOT STATED | — |
| 145 | 127 | Nasira (SmutBase 13) | https://smutba.se/project/980f9590-6251-4f90-a5b7-639544b674b0/ | NOT DOWNLOADED | 385.39 MB | CC BY-NC-ND 4.0 | — |
| 146 | 84 | Dara-San (G (also Replacement 4)) | https://smutba.se/project/864de61e-e81f-406e-8922-018106660026/ | NOT DOWNLOADED | 386.67 MB | CC BY-SA | — |
| 147 | 118 | Junker Queen (latest only) (Batch 3) | https://smutba.se/project/82e52f32-fa21-409e-a88d-58533264095c/ | NOT DOWNLOADED | 405.56 MB latest file only | CC BY-NC-ND | — |
| 148 | 116 | Bulma (lacoux3d) (Batch 3) | https://smutba.se/project/ebcb24ea-390e-4603-841d-10340977180c/ | NOT DOWNLOADED | 425.47 MB | CC BY-NC-ND | — |
| 149 | 153 | Elsa Firebox (16-file job) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 443.41 MB | NOT STATED | — |
| 150 | 165 | Hong Meiling BF (Areola / body-type 10) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 445.52 MB | NOT STATED | — |
| 151 | 181 | Chun-li Summer (Taste board (honorary mention)) | https://smutba.se/project/dbcad576-a02a-4573-ae7e-6ae8558d6c80/ | DOWNLOADED | size not recorded | NOT STATED | browser_downloads/sess-730209713/browser-download-20261103T162412.821922759Z-3-Chunli_Summer.rar (482206622 bytes) |
| 152 | 4 | Bulma NEW V2 + Old (banchouforte) (A; Bulma + proportions 10) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | V2 480.72 MB + Old 155.47 MB | NOT STATED | — |
| 153 | 155 | Nicole Watterson (16-file job) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 483.31 MB | NOT STATED | — |
| 154 | 5 | Chi-Chi and Videl REMAKE (A) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 487.92 MB | NOT STATED | — |
| 155 | 179 | Conduit (Taste board (rank 5)) | https://smutba.se/project/a575b642-a674-4afe-936b-e2cba9fdc7d7/ | DOWNLOADED | size not recorded | NOT STATED | browser_downloads/sess-730209713/browser-download-20261103T164501.021888987Z-4-Conduit_Apex.rar (540977380 bytes) |
| 156 | 115 | Valkyrie (Batch 3) | https://smutba.se/project/d8436093-950b-4671-b29d-13a607067340/ | NOT DOWNLOADED | 529.32 MB | CC BY | — |
| 157 | 2 | Amy Wong (A) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 551.61 MB | NOT STATED | — |
| 158 | 141 | Mei (Overwatch) (16-file job (also D duplicate note)) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 647.95 MB | NOT STATED | — |
| 159 | 168 | She-Hulk (Digital Hell) (Amazon group) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 661.1 MB (shehulk.7z) | NOT STATED | — |
| 160 | 136 | Vo (Replacement 4) | https://smutba.se/project/20bf8157-3e5d-4770-ad60-a96c9629d3f3/ | NOT DOWNLOADED | 787.96 MB | CC BY-NC-ND | — |
| 161 | 177 | Yennefer (Bulma + proportions 10) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 809.66 MB live | CC0 live (earlier listing said ColonelYobo CC BY-NC-ND; that Yennefer was NOT FOUND in a separate search) | — |
| 162 | 18 | Mileena (B) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 163 | 148 | Widowmaker All-in-One (16-file job) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 868.89 MB | NOT STATED | — |
| 164 | 147 | Mercy All-in-One (16-file job) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 898 MB | NOT STATED | — |
| 165 | 149 | Symmetra (16-file job) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 1.01 GB | NOT STATED | — |
| 166 | 145 | Yoruichi (16-file job) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 1.18 GB | NOT STATED | — |
| 167 | 154 | Jessica Rabbit (16-file job) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 1.26 GB | NOT STATED | — |
| 168 | 76 | Ahsoka Tano (F) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | 1.31 GB | NOT STATED | — |
| 169 | 124 | Lily (SmutBase 13) | https://smutba.se/project/e81f0dce-95c0-48b1-a7c3-b1d3d4438799/ | NOT DOWNLOADED | 1.58 GB vs 1.12 GB - DISCREPANCY, re-check | CC BY-NC-ND 4.0 | — |
| 170 | 15 | Crusher (B) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 171 | 16 | Hara (B) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 172 | 17 | Droid Lady (B) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 173 | 19 | Marl (B) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 174 | 20 | PeaBlaze (Batch B) (B) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 175 | 21 | Leela (B) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 176 | 22 | Kefla (B) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 177 | 59 | Biker Couple (E) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 178 | 60 | Miss Danger (E) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 179 | 61 | Hornet (E) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 180 | 62 | The Boss Remake (E) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 181 | 63 | ROKMC-Chan (E) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 182 | 64 | Slaanesh prop (E) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 183 | 65 | Desert Gobbo (E) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 184 | 66 | Sugar (Batch E) (E) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 185 | 67 | Toru Hagakure (E) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 186 | 68 | Hellraiser props (E) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 187 | 80 | Grave bundle (G) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 188 | 81 | Nyanlathotep (G) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 189 | 82 | Hobkobbo props (G) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 190 | 83 | Princess Peach Touring (G) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 191 | 85 | Mikiko/Kaito Duo (G) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 192 | 86 | Sugar Dr. Drigg (G) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 193 | 98 | Quick Sticky Strings (J) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 194 | 99 | Tristana (J) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 195 | 100 | Nidalee (J) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 196 | 193 | Thick Female base (Sketchfab) (Sketchfab approved set) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 197 | 194 | Thick females base (Sketchfab) (Sketchfab approved set) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 198 | 195 | Low Poly Female (Sketchfab) (Sketchfab approved set) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 199 | 196 | Nicki Minaj (Sketchfab) (Sketchfab approved set) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |
| 200 | 197 | Megan Thee Stallion Avatar (Sketchfab) (Sketchfab approved set) | URL NOT RECOVERED — sent by Jay, source record not found in searched files, needs Jay to re-send that one link | NOT DOWNLOADED | size not recorded | NOT STATED | — |

## C. Uncounted batch slots — 77 (separate section, NOT part of the 200)

| Batch | Slots | What is known | Status |
|---|---|---|---|
| Batch I | 11 | 15 links, 13 new; minus Fusta and Cum Geometry v3 (already itemised as #199/#200). The running Batch I job delivered NO list — no names, no URLs. Do not invent them. | NOT DOWNLOADED — unitemised |
| Batch L | 60 | 62 links, 60 unique. Title seen: 'A Bag Of Baginas: Animatable Vaginas'. The running Batch L job delivered NO list — no names, no URLs. Do not invent them. | NOT DOWNLOADED — unitemised |
| Batch M | 6 | 10 links, 7 unique; minus Speculum (already itemised as #198). The running Batch M job delivered NO list — no names, no URLs. Do not invent them. **Batch M v1.01 needs Jay's in-person 18+ confirmation and must NOT be presented as queued for download until then.** | NOT QUEUED FOR DOWNLOAD until Jay confirms the 18+ dialog in person |

Timestamp link batches sent 17:48–18:21 (5 + 14 + 19 + 8 + 15 + 10 + 8 new, plus 10 sent 18:21) are NOT counted separately: the todo notes no separate itemised list was recovered for them and treats them as the same material as batches A–M above. Do NOT double-count them. If the parent holds the original chat links, map them onto Section B's URL NOT RECOVERED rows and onto these slots, and update the todo in place.

## D. Toys — list-only, NOT merged into this queue

The 30-toy list (`finish-everything/props/props-30-manifest.json`, 35 entries counting duplicates: 5 + 30, with Just Handcuffs, Hitachi Magic Wand, Simple Dildo/Vibrator, Rigged IK/FK Dildo and dildo bat each appearing twice) is **list-only, every entry NOT_DOWNLOADED, wired: false**. It is noted here separately per the brief and is NOT merged into Sections A–C. Toys already on disk (HTST, milking machine, Speculum, Fusta, Cum Geometry, OWTBP, candycorn) appear in Section B under their todo ids, not via the toy list.

## Search log — full search actually run (so 'not recovered' is earned, not assumed)

Files/records searched this run:
- `~/workspace/all-downloads-100-push/docs/all-urls-todo.json` (200 entries, incl. `sources_checked` and `unitemised_batch_slots_not_urls`) — primary source for Section B and Section C counts.
- `~/workspace/all-downloads-100-push/docs/all-downloads-100-queue.md` and `all-downloads-100-queue.json` (fresh audit + sequential queue, 2026-11-03).
- `~/workspace/finish-everything/props/environments-manifest.json` (only 2 verified fragments: Mucki's House, Infected_Heart subset).
- `~/workspace/finish-everything/props/props-30-manifest.json` (toy list, Section D).
- `~/workspace/gap-to-100-audit-2026-11-03.md` (D15/N12/N13 counts, P24 environments).
- `~/workspace/gap-to-100-audit.md` (E3 environment row).
- `~/workspace/missing-favorites-queue-2026-11-03.md` (verbatim URLs for #129/#178/#179/#180/#130/#181, cross-checked against the todo).
- `~/workspace/guys-futas-props-inventory/inventory.md` + `inventory.json` (on-disk verification context, 30-toy list context, 'no environment file on disk').
- `~/workspace/guys-futas-live-menu-push/docs/guys-futas-props-environments.md` (environment fragments).
- `~/workspace/session-log-push/docs/session-log-2026-11-03.md` (environment fragments).
- Workspace-wide grep for `Mucki|Infected_Heart|Boxing Ring|Concert Stage|Sandy Beach|Stony Beach|.c4d|Cinema4D` across `*.md`/`*.json` (only the files above matched, plus proactivity transcript snapshots).
- Workspace-wide grep for `smutba.se` URLs across `*.md`/`*.json` (completed this run): 498 unique strings. The bulk are unmapped transcript search-result and project URLs plus search/query URLs — they were NOT promoted to any todo row, because assigning one to a row without a name match would risk substituting a similar project, which this brief forbids. The todo's 49 recovered URLs remain the verified set; the 3 non-SmutBase todo URLs (OpenGameArt, Blender demo-files, MakeHuman) are outside that grep by definition.
- Workspace-wide grep for `.c4d` across `*.md`/`*.json` (excluding proactivity snapshots): no `.c4d` file item besides the Mucki's House reference — no other C4D item was found to add.
- On-disk verification: `stat` of all six `sess-730209713` files and suffix-matched resolution of every other DOWNLOADED row's todo path (todo paths omit the browser's `browser-download-<timestamp>-<n>-` prefix; resolved by basename suffix within the session directory and byte-checked where the todo records bytes).
- MEMORY.md standing context (injected): favorites order, Lae'zel female-default/futa-switch note, SmutBase one-at-a-time rule, private-use-only rule.

Result: **49 URLs recovered verbatim** (all already in the todo; none newly recovered this run beyond the todo's set), **151 rows URL NOT RECOVERED**, **77 batch slots with no URL**, **5 named environments with no URL**. Nothing was guessed, no similar project was substituted, no manifest list was presented as a downloaded file.

## Name-rule audit — items set aside for their name (Jay rule, 2026-11-03 ~11:20)

**None. Zero items in this lane were set aside, dropped, or held back because of an odd, off-kilter, or explicit adult name.** Audit result, checked against the queue as written:

- All 200 Section B rows are carried verbatim, including explicit adult names: e.g. #52 Overwatch Themed Butt Plugs (OWTBP), #87 Ultimate Cum Library v2, #200 Cum Geometry v3, #54/#55 Halloween Themed Sex Toys 1/2, and the toy-list names in Section D. None was renamed, softened, or removed.
- Batch L's title is carried verbatim in Section C: 'A Bag Of Baginas: Animatable Vaginas'. Its 60 slots stay unitemised only because the running job delivered no list — not because of the title.
- The only holds in this queue are NOT name holds, and they stand unchanged under the new rule: (1) Batch M v1.01 is held for Jay's in-person 18+ confirmation — an age-gate hold, and the new rule explicitly forbids using a rename to bypass an age gate; (2) #44/#53 are NOT DOWNLOADED because only extras/textures are on disk (main file missing); (3) URL NOT RECOVERED rows are held for Jay to re-send the link (never guessed).
- No local filename in this queue needed a neutral alias yet: no handling block caused by a filename was encountered in this preparation-only lane (nothing was downloaded here). Procedure going forward, recorded here so it is not lost: if a downloaded file's own filename blocks handling, store it locally under a neutral alias, record the original filename verbatim in queue.json (new `original_filename` / `local_alias` fields) and in this doc, and keep the item findable under both names. The alias is a local handling workaround only — never a route around an age gate, paywall, sign-in, or site adult-content block, and downloads still go only through the site's normal adult free route.

## How the parent works this queue

1. Work Section B in queue order (smallest first), one live-browser task at a time, SmutBase never parallel. Skip DOWNLOADED rows. Skip URL NOT RECOVERED rows until Jay re-sends that link — do not guess it.
2. Section A: ask Jay to re-send the Infected_Heart and Mucki's House links (and the 5 unnamed environment names/links); Mucki's House goes to the C4D conversion lane after download, not the Blender lane.
3. Section C: do not download any slot until its running job's list arrives or Jay maps his original links onto the slots. Batch M v1.01 waits for Jay's in-person 18+ confirmation.
4. After each download: verify filename + bytes + file type on disk, then update the todo in place (never recreate it).

