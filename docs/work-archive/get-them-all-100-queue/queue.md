# Get-them-all 100% — download queue (QUEUE PREPARATION ONLY, 2026-11-03)

## Header — rules for working this queue

- **SmutBase downloads are NEVER parallel: one file at a time, parent live-browser only.** This file was prepared by a subagent that did NOT download anything and did NOT operate a live browser. Nothing in this file is a download claim.
- **Files are local/device-only, NEVER into a public repo.** Model files stay on Jay's own machine / workspace device copies; repo landings are docs/code/status only.
- **No URL in this file was guessed.** A URL appears verbatim only if it was recovered verbatim from an existing doc (staging todo / queue docs). Otherwise the row says **URL NOT RECOVERED** — the URL must come from Jay's original sent links, never invented.
- **A manifest list is not downloaded files.** The environments manifest and the 30-toy manifest are lists only; every entry in them is NOT_DOWNLOADED unless a file is verified on disk below.
- **This file is workspace-only. It was NOT pushed to the repo.** The parent works through it one live-browser task at a time, smallest first where a size is recorded.

## Already-downloaded favorites — list as DOWNLOADED, not missing

All six verified on disk 2026-11-03 in `browser_downloads/sess-730209713/` (stat-checked for this queue). Do NOT re-download them.

| Favorite | Todo id | File on disk | Bytes |
|---|---|---|---|
| Qhala Upgrade 1.1 | 129 | `browser_downloads/sess-730209713/browser-download-20261103T155142.223669264Z-0-Qhala_Upgrade_Version_1.1_XiMddxB.blend` | 117,072,476 |
| Kasumi | 130 | `browser_downloads/sess-730209713/browser-download-20261103T155753.344721497Z-1-DOA_-_Kasumi.blend` | 350,636,704 |
| Melanie Hazelton | 180 | `browser_downloads/sess-730209713/browser-download-20261103T161126.234881845Z-2-MEL_LBF_V2_P.blend` | 355,661,664 |
| Chun-li Summer (SUMMER ONLY — do not substitute Thick) | 181 | `browser_downloads/sess-730209713/browser-download-20261103T162412.821922759Z-3-Chunli_Summer.rar` | 482,206,622 |
| Conduit (Apex, lacoux3d) | 179 | `browser_downloads/sess-730209713/browser-download-20261103T164501.021888987Z-4-Conduit_Apex.rar` | 540,977,380 |
| Daldri 2.0 | 178 | `browser_downloads/sess-730209713/browser-download-20261103T170424.632030939Z-5-Daldri_Final_2.02_H9dlq2G.blend` | 108,735,384 |

**Lae'zel FUTA:** already downloading separately (second file only; the female file is NOT re-downloaded). It is NOT counted as downloaded in this queue — no FUTA file was verified on disk in this run — and it is NOT part of the 200-entry counts below. (The female Lae'zel file is todo id 182, already on disk from an earlier session.)

## CONFLICT FLAG — Mucki's House (parent must resolve)

This lane task says Mucki's House is EXCLUDED (Cinema4D, not Blender lane) and it is therefore NOT queued as a download below. BUT a newer MEMORY entry (2026-11-03 ~11:16, scope expansion) says even Cinema4D / out-of-lane parts must be gotten/converted, leaving none of Jay's URLs out — which would put Mucki's House back IN with a conversion route researched per item. This queue follows the lane task (excluded) and flags the conflict rather than silently deciding it. Do not queue Mucki's House until the parent resolves this.

## Section A — Environments (4 named Infected_Heart maps ONLY)

Source: `finish-everything/props/environments-manifest.json` names only the Infected_Heart subset (Boxing Ring / Concert Stage / Sandy Beach / Stony Beach) as verified fragments; it records NO URLs, NO sizes, and NO licences for any of them, and its status is NOT_DOWNLOADED. The gap audit (P24) confirms: 10 SmutBase environments listed, none downloaded. No environment file exists on disk (props inventory, Section F).

| Map | URL | Status | Size | Licence |
|---|---|---|---|---|
| Boxing Ring (Infected_Heart) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |
| Concert Stage (Infected_Heart) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |
| Sandy Beach (Infected_Heart) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |
| Stony Beach (Infected_Heart) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |

**Excluded, not queued:** Mucki's House (Cinema4D, not Blender lane) — see conflict flag above. It is NOT a download in this queue.

**Section A counts:** 4 entries — 0 DOWNLOADED, 0 NOT DOWNLOADED (with URL), 4 URL NOT RECOVERED. URLs must be recovered from Jay's original sent links before any of these 4 can be downloaded.

## Section B — All-URLs queue (200 tracked entries)

Base: staging todo `all-downloads-100-push/docs/all-urls-todo.json` (200 entries). **Ordering:** smallest first where a size is recorded (168 entries, sorted by the first stated size in the todo size field — discrepancy entries keep their discrepancy text and sort on the first stated size; the 6 verified favorites sort on verified on-disk bytes), then the remaining 32 entries in todo-id order. **Status meanings:** DOWNLOADED = on disk in some form per the staging todo, or verified in sess-730209713 for the 6 favorites (todo_status in brackets preserves the staging wording, e.g. partial / landed_repo_metadata); NOT DOWNLOADED = URL recovered but file not on disk; URL NOT RECOVERED = no verbatim URL recovered (the row's size, where recorded, is still shown — a recorded size is not a URL).

**Section B counts (200): DOWNLOADED 34, NOT DOWNLOADED 35, URL NOT RECOVERED 131.** Separately: URLs recovered verbatim for 49 of the 200, URL field NOT RECOVERED for 151 of the 200 — the difference from the 131 status rows is 20 DOWNLOADED entries whose URL field was never recovered (their files are on disk anyway; see queue.json).

| # | Todo id | Name | Batch | URL | Status (staging todo_status) | On-disk path | Size recorded | Licence |
|---|---|---|---|---|---|---|---|---|
| 1 | 79 | Grussy rig_tools | G | URL NOT RECOVERED | URL NOT RECOVERED (failed) |  | 58.03 KB | NOT STATED |
| 2 | 186 | Wetness Shader node group only | Batch not reported | URL NOT RECOVERED | DOWNLOADED (downloaded_not_wired) | browser_downloads/sess-1454347494/Wetness_Shader_node_group_only_WTx8q5y.zip | 97,459 bytes on disk | NOT REPORTED YET |
| 3 | 6 | CandyShop candycorn | B | URL NOT RECOVERED | DOWNLOADED (landed_repo_metadata) | browser_downloads/sess-1454347494/candyshop_candycorn_1_0_0.blend | 130 KB (site) / 132,748 bytes on disk | CC BY-NC-SA 4.0 |
| 4 | 200 | Cum Geometry v3 | Batch I (per on-disk-models.json) | URL NOT RECOVERED | DOWNLOADED (landed_repo_metadata) | browser_downloads/sess-1454347494/Cum_Geometry_v3_by_Ren_Ceifer.blend | 149,250 bytes on disk | CC BY 4.0 |
| 5 | 32 | Fishnet Material | C | URL NOT RECOVERED | URL NOT RECOVERED (failed) |  | 155.13 KB | CC BY-NC |
| 6 | 7 | CandyShop lollipop | B | URL NOT RECOVERED | URL NOT RECOVERED (failed) |  | 175.42 KB | NOT STATED |
| 7 | 89 | Toybox: Rigged Insertables | H | https://smutba.se/project/d97102bc-f55b-4ff4-abef-fda120463ea5/ | NOT DOWNLOADED (not_started) |  | 14 files, 193.14 KB smallest / 10.99 MB largest | NOT STATED |
| 8 | 88 | NaughTyRig | H | https://smutba.se/project/c278fcf4-1ab6-4ceb-be57-8231a4e7fad7/ | NOT DOWNLOADED (not_started) |  | 197.4 KB zip | NOT STATED |
| 9 | 198 | Speculum | Batch M (per on-disk-models.json) | URL NOT RECOVERED | DOWNLOADED (landed_repo_metadata) | browser_downloads/sess-1454347494/Speculum.blend | 292,889 bytes on disk | CC BY-NC 4.0 |
| 10 | 8 | CandyShop candycane | B | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 361.08 KB | NOT STATED |
| 11 | 9 | CandyShop popsicle | B | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 515.78 KB | NOT STATED |
| 12 | 190 | GoldenThumbs Feminine Humanoid Base Mesh | Primaries | https://opengameart.org/content/feminine-humanoid-base-mesh | DOWNLOADED (downloaded_not_wired) | local-models/primaries/golden-thumbs-feminine-humanoid-base-mesh.blend | 609,787 bytes on disk | CC0 |
| 13 | 75 | [NULL] 2.0 | F | URL NOT RECOVERED | URL NOT RECOVERED (failed) |  | 958.99 KB | CC BY-NC-SA |
| 14 | 199 | Fusta | Batch I (per on-disk-models.json) | URL NOT RECOVERED | DOWNLOADED (landed_repo_metadata) | browser_downloads/sess-1454347494/Fusta.blend | 1,639,292 bytes on disk | CC0 1.0 |
| 15 | 50 | Yeah!-Chan gal | E | URL NOT RECOVERED | DOWNLOADED (landed_repo_metadata) | browser_downloads/sess-1454347494/yeahgal_v2.blend | 2,224,563 bytes on disk | CC0 |
| 16 | 52 | Overwatch Themed Butt Plugs (OWTBP) | E | URL NOT RECOVERED | DOWNLOADED (landed_repo_metadata) | browser_downloads/sess-1454347494/OWTBP_ywjBsWZ.blend | 2,273,490 bytes on disk | NOT STATED |
| 17 | 51 | Yeah!-Chan boy file | E | URL NOT RECOVERED | DOWNLOADED (downloaded_not_menu) | browser_downloads/sess-1454347494/yeahboy.blend | 2,316,541 bytes on disk | CC0 |
| 18 | 10 | Laa Laa (Slendytubbies) | B | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 2.69 MB | NOT STATED |
| 19 | 97 | Metaball Squirt (metaballFluid_Squirt_v1.01) | J | URL NOT RECOVERED | URL NOT RECOVERED (failed) |  | 3.28 MB | NOT STATED |
| 20 | 95 | Nyotengu v1.2 | H | https://smutba.se/project/d9bb21fc-0408-42c5-b43d-55b67087a556/ | NOT DOWNLOADED (not_started) |  | 3.37 MB main + 30.69 MB textures | NOT STATED |
| 21 | 11 | Dipsy (Slendytubbies) | B | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 3.55 MB | NOT STATED |
| 22 | 110 | Rouge The Onahole | K | URL NOT RECOVERED | URL NOT RECOVERED (failed) |  | 3.61 MB | NOT STATED |
| 23 | 12 | Tinky Winky (Slendytubbies) | B | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 3.65 MB | NOT STATED |
| 24 | 135 | Nico Robin | Replacement 4 (also 16-file job, first) | https://smutba.se/project/6aeadf7a-9be6-4285-ad47-a0c1abfeb6f6/ | NOT DOWNLOADED (failed) |  | 3.89 MB | CC BY-NC-ND |
| 25 | 53 | K3RF (extra textures landed; main file missing) | E | URL NOT RECOVERED | DOWNLOADED (partial) | browser_downloads/sess-1454347494/Extra_Textures_and_Ease_Menu.zip (textures + Ease Menu only) | extras 4,163,673 bytes on disk; main file size NOT RECOVERED | NOT STATED |
| 26 | 134 | Build-A-Bod Female only | SmutBase 13 | https://smutba.se/project/0b8ceb43-a258-4dbf-b867-e07d500f2d70/ | DOWNLOADED (wired_device_only) | browser_downloads/sess-3768164200/BuildABod_Female_1_3.7z | 4.18 MB female file; 4,386,706 bytes on disk (7z) | CC BY 4.0 |
| 27 | 101 | Metaball cum | J | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 4.66 MB | NOT STATED |
| 28 | 30 | Teeth and Tongue Mesh Pack | C | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 4.71 MB | Beerware |
| 29 | 77 | Kabal Penis | F | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 4.9 MB | NOT STATED |
| 30 | 13 | Po (Slendytubbies) | B | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 5.7 MB | NOT STATED |
| 31 | 109 | Amy rose (leonite) | K | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 6.72 MB | CC BY-ND 3.0 |
| 32 | 94 | Widowmaker Spider v4.6 | H | https://smutba.se/project/b47d2b44-c636-4732-814d-dadd49dfb65a/ | NOT DOWNLOADED (not_started) |  | 7.15 MB | NOT STATED |
| 33 | 41 | Rumi Usagiyama IK+Rigify (leonite) | C | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 7.21 MB | NOT STATED |
| 34 | 92 | Fluid Painter NSFW | H | https://smutba.se/project/91fca296-c230-459e-b745-00ae0fed1684/ | NOT DOWNLOADED (not_started) |  | 8.28 MB | NOT STATED |
| 35 | 72 | Core Chan | F | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 8.33 MB | CC BY-SA |
| 36 | 169 | Spooki | Bulma + proportions 10 | URL NOT RECOVERED | DOWNLOADED (landed_repo_metadata) | browser_downloads/sess-1454347494/Spooki_-_Public_Release.zip | 8.86 MB site-listed / 9,289,900 bytes on disk | NOT STATED in retry report |
| 37 | 70 | Allay Minecraft | F | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 8.89 MB | CC BY |
| 38 | 156 | Dr. Drigg Fortnite Female Base | Areola / body-type 10 | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 9.55 MB | NOT STATED |
| 39 | 54 | Halloween Themed Sex Toys (HTST) | E | URL NOT RECOVERED | DOWNLOADED (landed_repo_metadata) | browser_downloads/sess-1454347494/HTST.blend | 10,588,951 bytes on disk | NOT STATED |
| 40 | 55 | Halloween Themed Sex Toys 2 (HTST2) | E | URL NOT RECOVERED | DOWNLOADED (wired_device_only) | browser_downloads/sess-1454347494/HTST_XEc2G42.blend | 10,883,795 bytes on disk | NOT STATED |
| 41 | 56 | Rahkasa | E | URL NOT RECOVERED | DOWNLOADED (wired_device_only) | browser_downloads/sess-1454347494/Rahkasa.blend | 11,017,893 bytes on disk | CC0 |
| 42 | 57 | Halloween Themed Sex Toys 3 (HTST3) | E | URL NOT RECOVERED | URL NOT RECOVERED (failed) |  | 10.55 MB | NOT STATED |
| 43 | 108 | rouge the bat (leonite) | K | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 11.85 MB | CC0 |
| 44 | 31 | Thicc Miss Circle | C | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 12.42 MB | NOT STATED |
| 45 | 183 | Astra (Valorant) | Melanie-like 4 | https://smutba.se/project/eac7dd0a-873b-4f16-9da0-b7cdac399445/ | DOWNLOADED (wired_device_only) | browser_downloads/sess-3768164200/foxxo7d_astra_gndIjvl.blend | 13.2 MB main (textures 163.85 MB); 13,839,497 bytes on disk | NOT STATED in inventory |
| 46 | 74 | Human Cage | F | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 14.13 MB | CC BY |
| 47 | 34 | Mina Ashido | C | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 15.11 MB | NOT STATED |
| 48 | 37 | Charmcaster | C (also D duplicate) | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 15.2 MB | CC BY-SA |
| 49 | 14 | Edith Up | B | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 16.13 MB | NOT STATED |
| 50 | 87 | Ultimate Cum Library v2 | H | https://smutba.se/project/623b84b7-7fe0-4a74-92b1-e28b1695fbbc/ | NOT DOWNLOADED (failed) |  | txt 404 B + main 16.96 MB | NOT STATED |
| 51 | 107 | Honey The Cat Stylized | K | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 17.9 MB | NOT STATED |
| 52 | 58 | Halloween Themed Sex Toys 4 (HTST4) | E | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 18.52 MB | NOT STATED |
| 53 | 24 | KM Eve and Evan Probe | C | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 18.9 MB | NOT STATED |
| 54 | 157 | Nicole (thick hourglass) | Areola / body-type 10 | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 20.71 MB | NOT STATED |
| 55 | 78 | King Spade | F | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 21.86 MB | NOT STATED |
| 56 | 93 | Domina 1.0 | H | https://smutba.se/project/80a1c99e-9ec7-43fc-90d8-b1b8c6eec861/ | NOT DOWNLOADED (not_started) |  | 22.64 MB main + 79.55 MB textures | NOT STATED |
| 57 | 126 | Jessy 2.0 | SmutBase 13 | https://smutba.se/project/19f608d9-7740-4659-9043-8a2d323db8a5/ | DOWNLOADED (landed_repo_metadata) | browser_downloads/sess-3768164200/Jessy_v2.blend | 26.31 MB file; 27,588,506 bytes on disk | CC BY-NC-ND 4.0 |
| 58 | 143 | Tsunade | 16-file job | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 26.42 MB | CC0 |
| 59 | 121 | Roxanne Wolf | Batch 3 | https://smutba.se/project/1a2773b7-8d58-49a7-aece-a250b74238d1/ | NOT DOWNLOADED (not_started) |  | 27.99 MB + 30.23 MB textures | CC BY-NC-ND |
| 60 | 36 | Tsuyu Asui | C | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 32.65 MB | NOT STATED |
| 61 | 188 | The Wolf + Rig, Werewolf version (GLB) | Sketchfab / separate GLB download | URL NOT RECOVERED | DOWNLOADED (wired_device_only) | browser_downloads/sess-1454347494/the_wolf__rig_blender_werewolf_version.glb | 35,225,136 bytes on disk (GLB) | NOT STATED |
| 62 | 187 | The Wolf + Rig, Women's version | Sketchfab approved set (also TeraBox Wolf job) | URL NOT RECOVERED | DOWNLOADED (wired_device_only) | browser_downloads/sess-1454347494/the-wolf-rig-blender-womens-version-porn.zip | 37,448,458 bytes on disk (TeraBox zip); GLB inside 35,340,484 bytes; page lists 1.1M tris | CC Attribution (Sketchfab page) |
| 63 | 184 | Milking machine v1.03 | Batch not reported | URL NOT RECOVERED | DOWNLOADED (wired_device_only) | browser_downloads/sess-1454347494/milking_machine_-_v1.03_auMRVjL.blend | 37,834,254 bytes on disk | NOT REPORTED YET |
| 64 | 185 | Milking machine v1.02 | Batch not reported | URL NOT RECOVERED | DOWNLOADED (wired_device_only) | browser_downloads/sess-1454347494/milking_machine_-_v1.02.blend | 38,136,240 bytes on disk | NOT REPORTED YET |
| 65 | 171 | Kyoko | Bulma + proportions 10 | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 43.17 MB live (earlier 65.56 MB) | Beerware (live listing; earlier listing said 65.56 MB CC BY-NC) |
| 66 | 170 | Lady Annalie (Ann v1.11 Public) | Bulma + proportions 10 | URL NOT RECOVERED | DOWNLOADED (wired_device_only) | browser_downloads/sess-1454347494/Ann_v1.11_Public.blend | 43.67 MB site-listed / 45,793,332 bytes on disk | NOT STATED |
| 67 | 44 | KM Gengar | D | URL NOT RECOVERED | DOWNLOADED (partial) | browser_downloads/sess-1454347494/textures_lzOS7fR.zip (textures only, 4,608,107 bytes) | blend 44.18 MB / textures 4.39 MB / SFM 5.65 MB / unitypackage 57.51 MB | CC0 |
| 68 | 29 | Kyoka Jiro | C | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 45.28 MB | NOT STATED |
| 69 | 191 | Blender Studio Human Base Meshes (female only) | Primaries | https://www.blender.org/download/demo-files/#assets | DOWNLOADED (downloaded_not_wired) | local-models/primaries/human-base-meshes-bundle-v1.4.1.zip | 50,643,039 bytes on disk (zip) | CC0 |
| 70 | 33 | Rumi Usagiyama / Mirko (kirigame_5) | C | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 49.82 MB | NOT STATED |
| 71 | 26 | Carnage Marvel Tokon | C | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 52.33 MB | NOT STATED |
| 72 | 105 | Amy the Hedgehog v2 | K | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 54.37 MB | CC0 |
| 73 | 152 | Harley Quinn G&M | 16-file job | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 56.21 MB | NOT STATED |
| 74 | 158 | Danica | Areola / body-type 10 | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 57.28 MB / 56.03 MB | NOT STATED |
| 75 | 131 | Helen Parr | SmutBase 13 | https://smutba.se/project/26ac3ae3-33a2-4501-b425-e4b2413e9de6/ | NOT DOWNLOADED (not_started) |  | 57.6 MB reworked / 56.05 MB original | CC BY 4.0 |
| 76 | 28 | Momo Yaoyorozu IK+Rigify | C | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 58.66 MB | CC BY-ND |
| 77 | 23 | Cheelai | C | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 59.27 MB | NOT STATED |
| 78 | 142 | Yor Forger + Bond | 16-file job | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 59.29 MB | CC0 |
| 79 | 45 | Meggy Spletzer | D | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 62.74 MB | NOT STATED |
| 80 | 102 | Cream The Rabbit W/ Rouge Suit | K | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 65.71 MB | CC BY-NC-ND |
| 81 | 114 | Farnese thicc (small file only) | Batch 3 | https://smutba.se/project/a83f70d2-5efc-478d-ab74-3a784458437d/ | NOT DOWNLOADED (not_started) |  | 68.06 MB small file (also listed: 124.53 MB, 420.2 MB) | CC BY |
| 82 | 47 | Miasma | D | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 70.26 MB | NOT STATED |
| 83 | 111 | KM Rouge Proportions Mod | K | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 70.41 MB | NOT STATED |
| 84 | 48 | Kirill Volkov | D | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 73.11 MB | NOT STATED |
| 85 | 137 | Lifeline (Apex) | Melanie-like 4 | https://smutba.se/project/f3e9b667-04e6-4907-bdb0-79e2c5ba7262/ | NOT DOWNLOADED (not_started) |  | 78.61 MB update file | NOT STATED |
| 86 | 128 | Torin (Thicc Torin + IK Rig) | SmutBase 13 | https://smutba.se/project/678fb578-0c8e-4c37-935e-4ff38901d52f/ | NOT DOWNLOADED (not_started) |  | 80.36 MB / 80.35 MB | CC BY-NC-ND 4.0 |
| 87 | 42 | Android 18 | D | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 81.84 MB | CC BY-SA |
| 88 | 40 | PVZ PeaBlaze | C | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 83.08 MB | NOT STATED |
| 89 | 27 | Servant-Chan | C | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 84.87 MB | NOT STATED |
| 90 | 38 | Tickle Chair | C | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 94.02 MB | Beerware |
| 91 | 144 | Makima | 16-file job | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 96.81 MB main + 604.75 MB textures | NOT STATED |
| 92 | 150 | Marge Simpson | 16-file job | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 99.23 MB | NOT STATED |
| 93 | 112 | Thicc Videl | Batch 3 | https://smutba.se/project/99d607a4-5c19-4c2d-b033-16734171a7f0/ | NOT DOWNLOADED (failed) |  | 102.15 MB | CC0 |
| 94 | 178 | Daldri 2.0 | Taste board (rank 4) | https://smutba.se/project/4c4e873f-ffe1-4322-bd23-b671b06ac848/ | DOWNLOADED (not_started) | browser_downloads/sess-730209713/browser-download-20261103T170424.632030939Z-5-Daldri_Final_2.02_H9dlq2G.blend | 108,735,384 bytes on disk (verified 2026-11-03, sess-730209713) | CC BY-NC-ND 4.0 — licence/creator supplemented from parent task / MEMORY 2026-11-03 (staging todo said NOT STATED) |
| 95 | 129 | Qhala Blender Upgrade 1.1 | SmutBase 13 | https://smutba.se/project/4c7cfba9-6c9e-47ac-a450-8bd7cda0a52e/ | DOWNLOADED (downloaded_not_wired) | browser_downloads/sess-730209713/browser-download-20261103T155142.223669264Z-0-Qhala_Upgrade_Version_1.1_XiMddxB.blend | 117,072,476 bytes on disk (verified 2026-11-03, sess-730209713) | CC BY-NC-SA 4.0 (earlier check said CC BY-NC 4.0 - re-check) |
| 96 | 172 | Robot Policewoman | Bulma + proportions 10 | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 120.51 MB live (earlier 23.03 MB) | NOT STATED |
| 97 | 104 | KaiRouge | K | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 122.58 MB | NOT STATED |
| 98 | 166 | Amazon (Dragon's Crown) | Amazon group | https://smutba.se/project/4b1f26cb-2c7a-471b-89cb-6aaeb51019fc/ | NOT DOWNLOADED (failed) |  | 132.37 MB site-listed | NOT STATED |
| 99 | 73 | O'Pai | F | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 137.39 MB | NOT STATED |
| 100 | 35 | Roku God of Nothing | C | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 139.19 MB | NOT STATED |
| 101 | 140 | Amethyst (the pink one, v1.0.1) | Amethyst alone | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 139.93 MB | NOT STATED |
| 102 | 138 | Sheva Alomar (main file only) | Melanie-like 4 | https://smutba.se/project/affd62a4-5c29-4603-b579-f98a7c91e8c0/ | NOT DOWNLOADED (not_started) |  | 144.63 MB main (textures 692.17 MB held back) | NOT STATED |
| 103 | 91 | KinoPeach / Wii-fit trainer | H | https://smutba.se/project/8fe5624b-66f0-4eef-9e71-9a93cde58781/ | NOT DOWNLOADED (not_started) |  | 155.01 MB / 141.23 MB | NOT STATED |
| 104 | 25 | spikeDk | C | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 172.43 MB | NOT STATED |
| 105 | 39 | Ghostface Female | C | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 176.04 MB | NOT STATED |
| 106 | 151 | Shego | 16-file job | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 177.13 MB | NOT STATED |
| 107 | 173 | Meriem | Bulma + proportions 10 | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 180.43 MB | NOT STATED |
| 108 | 133 | Hilde | SmutBase 13 | https://smutba.se/project/967ea55c-9d51-44a6-a829-994d2dc2bc01/ | NOT DOWNLOADED (not_started) |  | 188.36 MB | CC BY-NC-ND 4.0 |
| 109 | 123 | Kiriko, original (SultryRenders) | SmutBase 13 | https://smutba.se/project/7ab30c08-4df9-446f-a256-db30c6bfe71e/ | NOT DOWNLOADED (not_started) |  | 198.97 MB vs 1.45 GB - DISCREPANCY, re-check at download | CC BY 4.0 on first check; CC BY-NC-ND 4.0 on second check - DISCREPANCY, re-check at download |
| 110 | 189 | Kiriko Blacked | Downloaded via another job (NOT SmutBase 13) | URL NOT RECOVERED | DOWNLOADED (wired_device_only) | browser_downloads/sess-3768164200/SultryRendersKiriko_Blacked.rar | 208,638,263 bytes on disk (rar) | CC BY-NC-ND 4.0 (earlier page view said CC BY 4.0 - DISCREPANCY, re-check) |
| 111 | 125 | Halloween Special | SmutBase 13 | https://smutba.se/project/ead15e47-2bc7-4a25-8fd2-39fbc724cbba/ | NOT DOWNLOADED (not_started) |  | 202.07 MB | CC BY 4.0 |
| 112 | 49 | Naoe Fujibayashi | D | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 205.95 MB main / 720.2 MB textures / 56.38 MB moisture | CC BY-SA |
| 113 | 132 | Ultimate Kiriko, curvy file only | SmutBase 13 | https://smutba.se/project/5c11fba8-1a0f-4b8e-a132-1ed48f64382a/ | NOT DOWNLOADED (not_started) |  | 212.84 MB curvy file (NOT the 3.22 GB full file) | CC BY-NC-ND 4.0 |
| 114 | 159 | Sigrid | Areola / body-type 10 | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 219.72 MB | NOT STATED |
| 115 | 160 | Sable Ward (main only) | Areola / body-type 10 | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 220.82 MB main only | NOT STATED |
| 116 | 117 | Minthara | Batch 3 | https://smutba.se/project/d9f8b457-16b7-4206-bd88-1700603b3ea8/ | NOT DOWNLOADED (not_started) |  | 222.27 MB | CC BY-SA |
| 117 | 43 | She Hulk Futa+Female (NinNinja) | D | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 236.77 MB main / 232.15 MB textures / 431.35 MB female blend / 212.0 MB female textures | CC0 |
| 118 | 106 | Rouge the Bat (nottanj) | K | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 239.12 MB | NOT STATED |
| 119 | 119 | Nxyara | Batch 3 | https://smutba.se/project/0f45faeb-d1c5-4d01-be68-08f12d3ca1a7/ | NOT DOWNLOADED (not_started) |  | 240.24 MB (file spelled Nyxara) | CC BY-NC-ND |
| 120 | 96 | Pharah v2.0 | H | https://smutba.se/project/ef1e3c65-af73-4ade-b710-c0f071aba470/ | NOT DOWNLOADED (not_started) |  | 265.29 MB main (+ 16.29 MB model guide) | NOT STATED |
| 121 | 192 | MPFB system assets | Primaries | https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip | DOWNLOADED (downloaded_not_wired) | local-models/primaries/mpfb-system-assets-cc0.zip | 280,737,770 bytes on disk (zip) | CC0 |
| 122 | 69 | Anal Candle Holder | F | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 274.08 MB | CC BY-SA |
| 123 | 120 | Blue Diamond | Batch 3 | https://smutba.se/project/f8436d7e-ada1-4b5f-bd0d-c06288ac0021/ | NOT DOWNLOADED (not_started) |  | 275.62 MB | CC BY-NC-ND |
| 124 | 113 | Da'ree | Batch 3 | https://smutba.se/project/f4d5b5ea-6366-47b3-a410-484784a69e2f/ | NOT DOWNLOADED (failed) |  | 278.27 MB | CC BY-SA |
| 125 | 161 | K/DA Ahri | Areola / body-type 10 | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 281.93 MB | NOT STATED |
| 126 | 162 | Cydney | Areola / body-type 10 | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 282.31 MB | NOT STATED |
| 127 | 174 | Tifa (main file only) | Bulma + proportions 10 | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 282.87 MB main only | NOT STATED |
| 128 | 90 | D.va set (Overwatch models used in D.va does Overwatch) | H | https://smutba.se/project/736d2598-5184-4386-8e73-5c1e5a7f8af7/ | NOT DOWNLOADED (not_started) |  | 13 files, 287.39 MB smallest / 739.29 MB largest | NOT STATED |
| 129 | 1 | Colette Tatou 2.0 | A (also G duplicate) | URL NOT RECOVERED | URL NOT RECOVERED (failed) |  | 293.05 MB | NOT STATED |
| 130 | 46 | Summer Festival Sombra | D | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 294.14 MB | NOT STATED |
| 131 | 139 | Bangalore (Apex) | Melanie-like 4 | https://smutba.se/project/e09f74b3-a9c8-4b6e-8e26-c4f7763829cc/ | NOT DOWNLOADED (not_started) |  | 303.5 MB | NOT STATED |
| 132 | 3 | Thog | A | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 309.14 MB | NOT STATED |
| 133 | 71 | K'Ino | F | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 310.92 MB | CC BY-NC-ND |
| 134 | 175 | Bellara | Bulma + proportions 10 | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 315.21 MB live | NOT STATED |
| 135 | 130 | Kasumi | SmutBase 13 | https://smutba.se/project/f608229b-c1c6-4ee5-bfdd-1181774fd04e/ | DOWNLOADED (not_started) | browser_downloads/sess-730209713/browser-download-20261103T155753.344721497Z-1-DOA_-_Kasumi.blend | 350,636,704 bytes on disk (verified 2026-11-03, sess-730209713) | CC BY-NC 4.0 |
| 136 | 180 | Melanie Hazelton | Taste board (rank 6) | https://smutba.se/project/53d11e6b-83c5-4113-a923-3caed1ff571b/ | DOWNLOADED (not_started) | browser_downloads/sess-730209713/browser-download-20261103T161126.234881845Z-2-MEL_LBF_V2_P.blend | 355,661,664 bytes on disk (verified 2026-11-03, sess-730209713) | CC BY-NC-ND 4.0 |
| 137 | 103 | Lien-Da | K | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 339.72 MB | NOT STATED |
| 138 | 182 | Lae'zel (BG3) | Replacement 4 | https://smutba.se/project/d441579f-a611-42d9-bfa8-40f50984387d/ | DOWNLOADED (landed_repo_metadata) | browser_downloads/sess-3981013177/Laezel.zip | 357,197,367 bytes on disk (zip) | CC BY-NC-ND |
| 139 | 163 | Follie | Areola / body-type 10 | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 367.94 MB | NOT STATED |
| 140 | 176 | Leifang | Bulma + proportions 10 | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 374.27 MB | NOT STATED |
| 141 | 164 | Mesa Heirloom | Areola / body-type 10 | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 381.09 MB | NOT STATED |
| 142 | 167 | Dame Aylin, normal ONLY | Amazon group | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 381.98 MB (NOT the futa 384.18 MB file) | NOT STATED |
| 143 | 146 | Ashe | 16-file job | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 384 MB | NOT STATED |
| 144 | 127 | Nasira | SmutBase 13 | https://smutba.se/project/980f9590-6251-4f90-a5b7-639544b674b0/ | NOT DOWNLOADED (not_started) |  | 385.39 MB | CC BY-NC-ND 4.0 |
| 145 | 84 | Dara-San | G (also Replacement 4) | https://smutba.se/project/864de61e-e81f-406e-8922-018106660026/ | NOT DOWNLOADED (not_started) |  | 386.67 MB | CC BY-SA |
| 146 | 118 | Junker Queen (latest only) | Batch 3 | https://smutba.se/project/82e52f32-fa21-409e-a88d-58533264095c/ | NOT DOWNLOADED (not_started) |  | 405.56 MB latest file only | CC BY-NC-ND |
| 147 | 116 | Bulma (lacoux3d) | Batch 3 | https://smutba.se/project/ebcb24ea-390e-4603-841d-10340977180c/ | NOT DOWNLOADED (not_started) |  | 425.47 MB | CC BY-NC-ND |
| 148 | 153 | Elsa Firebox | 16-file job | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 443.41 MB | NOT STATED |
| 149 | 165 | Hong Meiling BF | Areola / body-type 10 | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 445.52 MB | NOT STATED |
| 150 | 181 | Chun-li Summer | Taste board (honorary mention) | https://smutba.se/project/dbcad576-a02a-4573-ae7e-6ae8558d6c80/ | DOWNLOADED (not_started) | browser_downloads/sess-730209713/browser-download-20261103T162412.821922759Z-3-Chunli_Summer.rar | 482,206,622 bytes on disk (verified 2026-11-03, sess-730209713) | CC BY 4.0 — licence/creator supplemented from parent task / MEMORY 2026-11-03 (staging todo said NOT STATED) |
| 151 | 4 | Bulma NEW V2 + Old (banchouforte) | A; Bulma + proportions 10 | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | V2 480.72 MB + Old 155.47 MB | NOT STATED |
| 152 | 155 | Nicole Watterson | 16-file job | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 483.31 MB | NOT STATED |
| 153 | 5 | Chi-Chi and Videl REMAKE | A | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 487.92 MB | NOT STATED |
| 154 | 179 | Conduit | Taste board (rank 5) | https://smutba.se/project/a575b642-a674-4afe-936b-e2cba9fdc7d7/ | DOWNLOADED (not_started) | browser_downloads/sess-730209713/browser-download-20261103T164501.021888987Z-4-Conduit_Apex.rar | 540,977,380 bytes on disk (verified 2026-11-03, sess-730209713) | CC BY 4.0 — licence/creator supplemented from parent task / MEMORY 2026-11-03 (staging todo said NOT STATED) |
| 155 | 115 | Valkyrie | Batch 3 | https://smutba.se/project/d8436093-950b-4671-b29d-13a607067340/ | NOT DOWNLOADED (not_started) |  | 529.32 MB | CC BY |
| 156 | 122 | Adri | SmutBase 13 | https://smutba.se/project/e371196e-c8ac-4c48-b9ee-a73450bc474e/ | DOWNLOADED (wired_device_only) | browser_downloads/sess-3768164200/Adrii_v5.2.rar | 546.07 MB / 324.11 MB page files; 339,853,206 bytes on disk (rar) | CC BY-NC-ND 4.0 |
| 157 | 2 | Amy Wong | A | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 551.61 MB | NOT STATED |
| 158 | 141 | Mei (Overwatch) | 16-file job (also D duplicate note) | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 647.95 MB | NOT STATED |
| 159 | 168 | She-Hulk (Digital Hell) | Amazon group | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 661.1 MB (shehulk.7z) | NOT STATED |
| 160 | 136 | Vo | Replacement 4 | https://smutba.se/project/20bf8157-3e5d-4770-ad60-a96c9629d3f3/ | NOT DOWNLOADED (not_started) |  | 787.96 MB | CC BY-NC-ND |
| 161 | 177 | Yennefer | Bulma + proportions 10 | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 809.66 MB live | CC0 live (earlier listing said ColonelYobo CC BY-NC-ND; that Yennefer was NOT FOUND in a separate search) |
| 162 | 148 | Widowmaker All-in-One | 16-file job | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 868.89 MB | NOT STATED |
| 163 | 147 | Mercy All-in-One | 16-file job | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 898 MB | NOT STATED |
| 164 | 149 | Symmetra | 16-file job | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 1.01 GB | NOT STATED |
| 165 | 145 | Yoruichi | 16-file job | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 1.18 GB | NOT STATED |
| 166 | 154 | Jessica Rabbit | 16-file job | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 1.26 GB | NOT STATED |
| 167 | 76 | Ahsoka Tano | F | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | 1.31 GB | NOT STATED |
| 168 | 124 | Lily | SmutBase 13 | https://smutba.se/project/e81f0dce-95c0-48b1-a7c3-b1d3d4438799/ | NOT DOWNLOADED (not_started) |  | 1.58 GB vs 1.12 GB - DISCREPANCY, re-check | CC BY-NC-ND 4.0 |
| 169 | 15 | Crusher | B | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 170 | 16 | Hara | B | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 171 | 17 | Droid Lady | B | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 172 | 18 | Mileena | B | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED (+ 835 MB textures noted in retry-queue.md) | NOT STATED |
| 173 | 19 | Marl | B | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 174 | 20 | PeaBlaze (Batch B) | B | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 175 | 21 | Leela | B | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 176 | 22 | Kefla | B | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 177 | 59 | Biker Couple | E | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 178 | 60 | Miss Danger | E | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 179 | 61 | Hornet | E | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 180 | 62 | The Boss Remake | E | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 181 | 63 | ROKMC-Chan | E | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 182 | 64 | Slaanesh prop | E | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 183 | 65 | Desert Gobbo | E | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 184 | 66 | Sugar (Batch E) | E | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 185 | 67 | Toru Hagakure | E | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 186 | 68 | Hellraiser props | E | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 187 | 80 | Grave bundle | G | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 188 | 81 | Nyanlathotep | G | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 189 | 82 | Hobkobbo props | G | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 190 | 83 | Princess Peach Touring | G | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 191 | 85 | Mikiko/Kaito Duo | G | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 192 | 86 | Sugar Dr. Drigg | G | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 193 | 98 | Quick Sticky Strings | J | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 194 | 99 | Tristana | J | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 195 | 100 | Nidalee | J | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 196 | 193 | Thick Female base (Sketchfab) | Sketchfab approved set | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 197 | 194 | Thick females base (Sketchfab) | Sketchfab approved set | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 198 | 195 | Low Poly Female (Sketchfab) | Sketchfab approved set | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 199 | 196 | Nicki Minaj (Sketchfab) | Sketchfab approved set | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |
| 200 | 197 | Megan Thee Stallion Avatar (Sketchfab) | Sketchfab approved set | URL NOT RECOVERED | URL NOT RECOVERED (not_started) |  | NOT RECOVERED | NOT STATED |

## Section C — Unitemised batch slots (77, NOT counted in the 200)

Re-verified from the staging todo's `unitemised_batch_slots_not_urls` field (not copied blindly): Batch I = 15 links, 13 new, minus Fusta and Cum Geometry v3 already attributed on disk = **11 slots**; Batch L = 62 links, 60 unique = **60 slots** (batch title seen: 'A Bag Of Baginas: Animatable Vaginas' — title only, no item names or URLs recovered); Batch M = 10 links, 7 unique, minus Speculum already attributed on disk = **6 slots**. Total 11 + 60 + 6 = **77**. No name, URL, size, or licence is recovered for any slot — do not invent them.

**Batch M gate — read before touching Batch M:** one Batch M item is v1.01 and needs Jay's in-person 18+ confirmation. Batch M slots must NOT be presented as queued for download until that confirmation happens.

| Slot | Batch | Name | URL | Status | Size | Licence | Note |
|---|---|---|---|---|---|---|---|
| Batch I-01 | I | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch I-02 | I | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch I-03 | I | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch I-04 | I | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch I-05 | I | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch I-06 | I | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch I-07 | I | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch I-08 | I | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch I-09 | I | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch I-10 | I | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch I-11 | I | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-01 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-02 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-03 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-04 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-05 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-06 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-07 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-08 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-09 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-10 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-11 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-12 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-13 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-14 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-15 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-16 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-17 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-18 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-19 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-20 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-21 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-22 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-23 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-24 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-25 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-26 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-27 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-28 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-29 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-30 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-31 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-32 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-33 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-34 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-35 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-36 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-37 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-38 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-39 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-40 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-41 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-42 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-43 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-44 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-45 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-46 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-47 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-48 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-49 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-50 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-51 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-52 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-53 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-54 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-55 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-56 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-57 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-58 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-59 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch L-60 | L | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown |  |
| Batch M-01 | M | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown | Batch M v1.01 gate applies to the batch: do NOT proceed past its 18+ dialog without Jay confirming it in person; this slot must NOT be presented as queued for download until then. |
| Batch M-02 | M | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown | Batch M v1.01 gate applies to the batch: do NOT proceed past its 18+ dialog without Jay confirming it in person; this slot must NOT be presented as queued for download until then. |
| Batch M-03 | M | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown | Batch M v1.01 gate applies to the batch: do NOT proceed past its 18+ dialog without Jay confirming it in person; this slot must NOT be presented as queued for download until then. |
| Batch M-04 | M | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown | Batch M v1.01 gate applies to the batch: do NOT proceed past its 18+ dialog without Jay confirming it in person; this slot must NOT be presented as queued for download until then. |
| Batch M-05 | M | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown | Batch M v1.01 gate applies to the batch: do NOT proceed past its 18+ dialog without Jay confirming it in person; this slot must NOT be presented as queued for download until then. |
| Batch M-06 | M | (unnamed slot — no name recovered) | URL NOT RECOVERED | URL NOT RECOVERED | unknown | unknown | Batch M v1.01 gate applies to the batch: do NOT proceed past its 18+ dialog without Jay confirming it in person; this slot must NOT be presented as queued for download until then. |

**Section C counts:** 77 entries — 0 DOWNLOADED, 0 NOT DOWNLOADED (with URL), 77 URL NOT RECOVERED.

## Separate note — 30-toy list (LIST ONLY, NOT merged into this queue)

Source: `finish-everything/props/props-30-manifest.json` — 35 manifest entries (5 + 30, with duplicates: Just Handcuffs, Hitachi Magic Wand, Simple Dildo/Vibrator, Rigged IK/FK Dildo, dildo bat each appear twice). Every entry: `NOT_DOWNLOADED`, `wired: false`. None of the 30 SmutBase toys is downloaded. They are noted here only for context and are NOT part of Sections A–C. Props already on disk (milking machine, HTST, Speculum, Fusta, etc.) are covered by the props inventory, not by this queue file.

## Grand totals

- Section A environments: 4 (0 downloaded / 4 URL not recovered).
- Section B all-URLs: 200 (34 downloaded / 35 not downloaded / 131 URL not recovered).
- Section C batch slots: 77 (0 downloaded / 77 URL not recovered).
- **Total queue lines: 281 (4 + 200 + 77). Still needing a download or URL recovery: 247 (4 + 166 not-downloaded-or-unrecovered in Section B + 77).**

## Sources (all read for this queue; nothing invented)

- `~/workspace/all-downloads-100-push/docs/all-urls-todo.json (staging todo, 200 entries)`
- `~/workspace/finish-everything/props/environments-manifest.json`
- `~/workspace/gap-to-100-audit-2026-11-03.md`
- `~/workspace/missing-favorites-queue-2026-11-03.md`
- `~/workspace/guys-futas-props-inventory/inventory.md`
- `On-disk verification: ~/workspace/browser_downloads/sess-730209713/ (stat, 2026-11-03)`
- `finish-everything/props/props-30-manifest.json` (35 entries, all NOT_DOWNLOADED) — toys context only.
- Staging todo counts cross-checked against the older hold-none-work copy: that copy still showed 28 downloaded / 172 not yet (pre-Qhala-plus-5), confirming the staging copy is the newer one; this queue's 34 downloaded = staging 29 + the 5 newly verified favorites (Kasumi, Melanie, Chun-li, Conduit, Daldri). Qhala was already inside the staging 29.

