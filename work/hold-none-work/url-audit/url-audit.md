# URL audit — every URL Jay sent, no hold-back

Private, consensual adult NSFW M-rated sandbox, adults only.
Nothing in this file is a model file. Model files stay on the user's own
machine, private, never in the repo.

This audit was built from the same single dataset as `all-urls-todo.json`,
`all-urls-todo.md` and `url-audit.csv` in this folder, so all four files
agree. The to-do files are the persistent queue; this file is the audit
record of how the counts were reached and what is still blocked.

## Headline counts (must add up)

| Group | Count |
|---|---|
| Total tracked entries | 200 |
| Repo-metadata-landed (`content/models.json` at HEAD, device-only or local) | 10 |
| Wired-device-only (phone GLB in workspace, repo menu/profile not yet pushed) | 11 |
| Downloaded, not wired | 4 |
| Downloaded, not a menu character (Yeah!-Chan boy file, male rule) | 1 |
| Partial (textures/extras only, main file missing) | 2 |
| **Downloaded on disk in some form** | **28** |
| Failed (tried, or outcome unknown after a failed/terminal job) | 13 |
| Not started / reported NOT LANDED | 159 |
| **Not yet downloaded** | **172** |
| URLs recovered verbatim | 49 |
| URL NOT RECOVERED (never guessed) | 151 |
| Whole-batch slots with no name or URL yet (NOT in the 200) | 77 (Batch I 11 + Batch L 60 + Batch M 6) |
| Already-in-repo models (appendix, NOT in the 200) | 8 |

Check: 10 + 11 + 4 + 1 + 2 = 28 downloaded; 28 + 13 + 159 = 200;
49 + 151 = 200.

## What was checked

- Repo mhvnsnt/physics-playground-pwa HEAD 32c2f3057b7972e1757c5aba3e39e3b5df9050a3,
  verified via `get_file_contents`: `docs/all-downloads-retry-queue.json`
  (queue 39 rows, of which rows 36-39 are pointers to the full C/D/F/K
  lists of 19 + 8 + 10 + 10 entries), `docs/all-downloads-retry-queue.md`,
  `docs/batch-inventory.json` (25 verified-on-disk files, 16-row retry
  queue), `docs/batch-inventory.md`, `docs/all-models-manifest.md`,
  `content/on-disk-models.json` (10 menu-wired, 17 held-back, 8 already
  in repo), `content/models.json` (18 entries: 8 local + 10 device-only).
- Workspace manifests that recovered real URLs: `taste-board.md`,
  `taste-profile.json`, `physique-lab-collection-manifest.md`,
  `nsfw-physics-animation-library.md` (24 URLs: 10 Batch H projects, Amazon,
  9 SmutBase-13 projects, 4 taste-board projects), plus main-chat
  transcript snapshots in `proactivity/hidden_files/` (messages
  2026-11-02 20:59-22:15 UTC, 25 more URLs: all of Batch 3, all of
  Replacement 4, all of Melanie-like 4, Helen Parr, Ultimate Kiriko
  curvy, Hilde, Build-A-Bod, and the 3 primaries source URLs). Total
  recovered: 49.
- Workspace on-disk check 2026-11-02: `browser_downloads/` 25 files
  (sess-3768164200: 5, sess-3981013177: 1, sess-1454347494: 19),
  `local-models/primaries/` 3 files, `hold-none-work/phone-glbs/` 16
  phone GLBs, `all-models-work/phone-glbs/` 12 phone GLBs,
  `real-model-demo-v2/laezel_real.glb` present (4.6 MB).
- No live browser was operated by this audit (generic subagents cannot).
  No download is claimed that was not verified on disk. No file was
  pushed to GitHub by this audit; the four files in this folder are for
  the parent to push with a verified commit and verify back from repo HEAD.

## GLBs: repo-landed vs device-only (exact)

- Repo-landed GLBs from this audit: **0**. Binary GLBs cannot go through
  the repo's UTF-8 snapshot push at all, even under 16 MiB, so no phone
  GLB here is repo-landed, whatever its size.
- Device-only phone GLBs in the workspace now: the 10 repo-menu entries'
  GLBs (in `all-models-work/phone-glbs/` and `real-model-demo-v2/`), plus
  the 11 wired-device-only models' phone GLBs in
  `hold-none-work/phone-glbs/` (adri, ann, astra, buildabod, htst2,
  kiriko, milking_v102, milking_v103, rahkasa, wolf_werewolf — which
  has two files, phone + static — and wolf_womens; plus scarlett/madelyn
  for the appendix models), plus the test-only goldenthumbs phone GLB
  and the unconfirmed studio_female_realistic phone GLB (neither counted
  as wired).
- Route still needed: Git LFS, a release asset, or a direct private
  upload, chosen by Jay and verified back. Until then, every phone GLB
  loads only through the app's Load-from-device (IndexedDB) flow.
- The 8 already-in-repo GLBs in `examples/` are repo files from earlier
  work, not batch URLs, and are not counted as batch landings.

## Wiring owed, by file (downloaded but not yet fully wired)

- Menu/profile owed (phone GLB exists, repo text not yet pushed): Adri,
  Build-A-Bod Female, Astra, Rahkasa, HTST2, Lady Annalie, Milking v1.02,
  Milking v1.03, Wolf Women's, Wolf Werewolf, Kiriko Blacked — plus
  Scarlett/Madelyn (workspace profiles + menu entries already written,
  parent to push).
- Repair-then-verify first: Lady Annalie and Milking v1.02 (Blender 5.2
  shape-key errors reported; repaired blends exist in
  `hold-none-work/held-back/` — verify the repair, do not assume it).
- Rig-then-build: GoldenThumbs (test-only phone GLB is not usable),
  Blender Studio bases (pick one female mesh, then rig; verify the
  studio_female_realistic phone GLB before counting it), MPFB (add-on
  itself not local, no character yet).
- Props-lab wiring owed: HTST, OWTBP, Speculum, Fusta, candycorn,
  Cum Geometry v3 (menu metadata landed, lab wiring not done).
- Profiles for every landed/wired entry are defaults only until Jay
  confirms per character in a preview. Moving clips: only Lae'zel has a
  real embedded clip (frames 1-501, demo excerpt 1-150); Scarlett/Madelyn
  have a real retargeted 72-frame clip in the workspace; everything else
  measured so far is 0-frame actions or a 12-frame action only.
- Phone test on a real phone: NOT done for any new entry. Live-browser
  registration of menu entries: NOT verified by this audit.

## Not-yet order (summary; full order is in all-urls-todo.md)

0. Confirm the running jobs (Bulma retry, Batch I, Batch L, Batch M,
   TeraBox Wolf) before starting anything new; never run a parallel
   SmutBase download.
1. Batch H txt file (404 B, recovered URL), alone, then Batch H in order.
2. Amazon group in order (Amazon recovered URL; Aylin normal, then
   She-Hulk Digital Hell, both URL recovery first).
3. SmutBase 13 with recovered URLs, smallest first (Torin first;
   Qhala/Lily/Kiriko only after their discrepancies are re-checked).
4. Taste board with recovered URLs, rank order.
5. URL recovery from Jay's original sent links, then one-at-a-time
   downloads, smallest first per batch, with Videl -> Da'ree, Nico first,
   and the Batch M v1.01 / Kyoko / Amethyst / Vo / Sketchfab blockers
   honoured exactly as written on their rows.
6. Wiring (Step 7 in the to-do file) for every downloaded file.

## Blockers that stop a download (not sizes)

- URL NOT RECOVERED: 151 rows. The URL must come from Jay's original
  sent links. Guessing a SmutBase project UUID would download the wrong
  project, so it is never done.
- Jay's word needed: Amethyst (retry or pause), Vo (fresh attempt),
  Batch M v1.01 (18+ dialog in person).
- Fresh attempt needed (not the old way): Kyoko, Areola batch.
- Sign-in needed: Sketchfab 5.
- Running jobs: Bulma retry, Batch I, Batch L, Batch M, TeraBox Wolf.
- No URL was held back because it is large or heavy. The largest items
  (Ahsoka Tano 1.31 GB, Lily 1.12-1.58 GB, original Kiriko up to 1.45 GB,
  Qhala rar 1.32 GB, Jessica Rabbit 1.26 GB, Yoruichi 1.18 GB) are all
  listed with their sizes and their exact blockers; size only affects
  their position (last in their batch), never whether they are listed.

## Post-audit transcript check (correction to the first version of this audit)

After the first version was written, a full-workspace URL sweep found
~143 additional SmutBase URL strings, almost all of them only in the
`proactivity/hidden_files/` conversation transcripts. Those transcripts
are assistant search-result lists as well as user messages, so their URLs
were NOT bulk-promoted into this audit. Only URLs that name-match a row
already in this audit were promoted (the 25 above, taking recovered URLs
from 24 to 49 and URL NOT RECOVERED rows from 176 to 151; row count and
download statuses are unchanged). The rest were NOT added as rows,
because no batch membership or Jay approval is recorded for them in the
checked manifests — the parent must confirm before adding any of them.

Two transcript items are named here so they are not lost, without being
added as rows: the 'extra 5' companions of Melanie Hazelton — Tanya
(Mortal Kombat 1, Plague99, CC BY-NC-ND 4.0, 355.22 MB), Quodretika
Deangela McNeely (HentaicoreR18, CC BY-NC-ND 4.0, 198.32 MB), Nahralab
(SegsUltimate, CC BY-SA 4.0, 15.11 MB) and Rio Morales [Spiderverse]
(CottonChad, Beerware, 322.3 MB). They were presented to Jay with the
question whether to add them, and no approval for them is recorded in
the manifests checked. If Jay did approve them, add them as 4 new rows
and update the counts in place; do not silently renumber the existing 200.

## Source-count mismatches (flagged, not hidden)

See the same section in `all-urls-todo.md`: Batch B 15 links vs 17 named
entries, Batch E 17 links vs 19 file-level entries, Batch C/D/G/J
duplicate notes, SmutBase-13 discrepancies, and live-vs-earlier listing
differences for Kyoko, Robot Policewoman and Yennefer. Where sources
disagreed, this audit kept the named entries, flagged the disagreement
on the row, and did not invent a reconciling number.

## Full list

| # | Name | Batch | URL | Creator / licence | Size | Status | On-disk / repo |
|---|---|---|---|---|---|---|---|
| 1 | Colette Tatou 2.0 | A (also G duplicate) | URL NOT RECOVERED | Gladiatus13 / NOT STATED | 293.05 MB | failed | - ; - |
| 2 | Amy Wong | A | URL NOT RECOVERED | TheSpig / NOT STATED | 551.61 MB | not_started | - ; - |
| 3 | Thog | A | URL NOT RECOVERED | TheSpig / NOT STATED | 309.14 MB | not_started | - ; - |
| 4 | Bulma NEW V2 + Old (banchouforte) | A; Bulma + proportions 10 | URL NOT RECOVERED | banchouforte / NOT STATED | V2 480.72 MB + Old 155.47 MB | not_started | - ; - |
| 5 | Chi-Chi and Videl REMAKE | A | URL NOT RECOVERED | banchouforte / NOT STATED | 487.92 MB | not_started | - ; - |
| 6 | CandyShop candycorn | B | URL NOT RECOVERED | crute / CC BY-NC-SA 4.0 | 130 KB (site) / 132,748 bytes on disk | landed_repo_metadata | browser_downloads/sess-1454347494/candyshop_candycorn_1_0_0.blend ; content/models.json (device-only entry; phone GLB device-only, NOT a repo file) |
| 7 | CandyShop lollipop | B | URL NOT RECOVERED | crute / NOT STATED | 175.42 KB | failed | - ; - |
| 8 | CandyShop candycane | B | URL NOT RECOVERED | crute / NOT STATED | 361.08 KB | not_started | - ; - |
| 9 | CandyShop popsicle | B | URL NOT RECOVERED | crute / NOT STATED | 515.78 KB | not_started | - ; - |
| 10 | Laa Laa (Slendytubbies) | B | URL NOT RECOVERED | Mtoon / NOT STATED | 2.69 MB | not_started | - ; - |
| 11 | Dipsy (Slendytubbies) | B | URL NOT RECOVERED | Mtoon / NOT STATED | 3.55 MB | not_started | - ; - |
| 12 | Tinky Winky (Slendytubbies) | B | URL NOT RECOVERED | Mtoon / NOT STATED | 3.65 MB | not_started | - ; - |
| 13 | Po (Slendytubbies) | B | URL NOT RECOVERED | Mtoon / NOT STATED | 5.7 MB | not_started | - ; - |
| 14 | Edith Up | B | URL NOT RECOVERED | JawSFM via Norman_Reedus / NOT STATED | 16.13 MB | not_started | - ; - |
| 15 | Crusher | B | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 16 | Hara | B | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 17 | Droid Lady | B | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 18 | Mileena | B | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED (+ 835 MB textures noted in retry-queue.md) | not_started | - ; - |
| 19 | Marl | B | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 20 | PeaBlaze (Batch B) | B | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 21 | Leela | B | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 22 | Kefla | B | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 23 | Cheelai | C | URL NOT RECOVERED | DistantThunder01 / NOT STATED | 59.27 MB | not_started | - ; - |
| 24 | KM Eve and Evan Probe | C | URL NOT RECOVERED | IronGut / NOT STATED | 18.9 MB | not_started | - ; - |
| 25 | spikeDk | C | URL NOT RECOVERED | Sakana / NOT STATED | 172.43 MB | not_started | - ; - |
| 26 | Carnage Marvel Tokon | C | URL NOT RECOVERED | grain / NOT STATED | 52.33 MB | not_started | - ; - |
| 27 | Servant-Chan | C | URL NOT RECOVERED | Cheeseboi / NOT STATED | 84.87 MB | not_started | - ; - |
| 28 | Momo Yaoyorozu IK+Rigify | C | URL NOT RECOVERED | leonite / CC BY-ND | 58.66 MB | not_started | - ; - |
| 29 | Kyoka Jiro | C | URL NOT RECOVERED | leonite / NOT STATED | 45.28 MB | not_started | - ; - |
| 30 | Teeth and Tongue Mesh Pack | C | URL NOT RECOVERED | baloonyboi / Beerware | 4.71 MB | not_started | - ; - |
| 31 | Thicc Miss Circle | C | URL NOT RECOVERED | 8bit-After-Dark / NOT STATED | 12.42 MB | not_started | - ; - |
| 32 | Fishnet Material | C | URL NOT RECOVERED | RenCeifer / CC BY-NC | 155.13 KB | failed | - ; - |
| 33 | Rumi Usagiyama / Mirko (kirigame_5) | C | URL NOT RECOVERED | kirigame_5 / NOT STATED | 49.82 MB | not_started | - ; - |
| 34 | Mina Ashido | C | URL NOT RECOVERED | leonite / NOT STATED | 15.11 MB | not_started | - ; - |
| 35 | Roku God of Nothing | C | URL NOT RECOVERED | Cabot / NOT STATED | 139.19 MB | not_started | - ; - |
| 36 | Tsuyu Asui | C | URL NOT RECOVERED | leonite / NOT STATED | 32.65 MB | not_started | - ; - |
| 37 | Charmcaster | C (also D duplicate) | URL NOT RECOVERED | WU The Wise / CC BY-SA | 15.2 MB | not_started | - ; - |
| 38 | Tickle Chair | C | URL NOT RECOVERED | Clairvaux / Beerware | 94.02 MB | not_started | - ; - |
| 39 | Ghostface Female | C | URL NOT RECOVERED | Vibinz_Art / NOT STATED | 176.04 MB | not_started | - ; - |
| 40 | PVZ PeaBlaze | C | URL NOT RECOVERED | unknown35412412412 / NOT STATED | 83.08 MB | not_started | - ; - |
| 41 | Rumi Usagiyama IK+Rigify (leonite) | C | URL NOT RECOVERED | leonite / NOT STATED | 7.21 MB | not_started | - ; - |
| 42 | Android 18 | D | URL NOT RECOVERED | DistantThunder01 / CC BY-SA | 81.84 MB | not_started | - ; - |
| 43 | She Hulk Futa+Female (NinNinja) | D | URL NOT RECOVERED | NinNinja / CC0 | 236.77 MB main / 232.15 MB textures / 431.35 MB female blend / 212.0 MB female textures | not_started | - ; - |
| 44 | KM Gengar | D | URL NOT RECOVERED | IronGut / CC0 | blend 44.18 MB / textures 4.39 MB / SFM 5.65 MB / unitypackage 57.51 MB | partial | browser_downloads/sess-1454347494/textures_lzOS7fR.zip (textures only, 4,608,107 bytes) ; - |
| 45 | Meggy Spletzer | D | URL NOT RECOVERED | Seytunu / NOT STATED | 62.74 MB | not_started | - ; - |
| 46 | Summer Festival Sombra | D | URL NOT RECOVERED | GxSombra / NOT STATED | 294.14 MB | not_started | - ; - |
| 47 | Miasma | D | URL NOT RECOVERED | BlueRender3D / NOT STATED | 70.26 MB | not_started | - ; - |
| 48 | Kirill Volkov | D | URL NOT RECOVERED | ArtherArts3D / NOT STATED | 73.11 MB | not_started | - ; - |
| 49 | Naoe Fujibayashi | D | URL NOT RECOVERED | misguidedrocket / CC BY-SA | 205.95 MB main / 720.2 MB textures / 56.38 MB moisture | not_started | - ; - |
| 50 | Yeah!-Chan gal | E | URL NOT RECOVERED | NOT STATED in batch report / CC0 | 2,224,563 bytes on disk | landed_repo_metadata | browser_downloads/sess-1454347494/yeahgal_v2.blend ; content/models.json (device-only entry; phone GLB device-only, NOT a repo file) |
| 51 | Yeah!-Chan boy file | E | URL NOT RECOVERED | NOT STATED in batch report / CC0 | 2,316,541 bytes on disk | downloaded_not_menu | browser_downloads/sess-1454347494/yeahboy.blend ; - |
| 52 | Overwatch Themed Butt Plugs (OWTBP) | E | URL NOT RECOVERED | Limeless / NOT STATED | 2,273,490 bytes on disk | landed_repo_metadata | browser_downloads/sess-1454347494/OWTBP_ywjBsWZ.blend ; content/models.json (device-only entry; phone GLB device-only, NOT a repo file) |
| 53 | K3RF (extra textures landed; main file missing) | E | URL NOT RECOVERED | Operfwend / NOT STATED | extras 4,163,673 bytes on disk; main file size NOT RECOVERED | partial | browser_downloads/sess-1454347494/Extra_Textures_and_Ease_Menu.zip (textures + Ease Menu only) ; - |
| 54 | Halloween Themed Sex Toys (HTST) | E | URL NOT RECOVERED | Limeless / NOT STATED | 10,588,951 bytes on disk | landed_repo_metadata | browser_downloads/sess-1454347494/HTST.blend ; content/models.json (device-only entry; phone GLB device-only, NOT a repo file) |
| 55 | Halloween Themed Sex Toys 2 (HTST2) | E | URL NOT RECOVERED | Limeless / NOT STATED | 10,883,795 bytes on disk | wired_device_only | browser_downloads/sess-1454347494/HTST_XEc2G42.blend ; NOT in repo: phone GLB is device-only |
| 56 | Rahkasa | E | URL NOT RECOVERED | TSP172 / CC0 | 11,017,893 bytes on disk | wired_device_only | browser_downloads/sess-1454347494/Rahkasa.blend ; NOT in repo: phone GLB is device-only |
| 57 | Halloween Themed Sex Toys 3 (HTST3) | E | URL NOT RECOVERED | Limeless / NOT STATED | 10.55 MB | failed | - ; - |
| 58 | Halloween Themed Sex Toys 4 (HTST4) | E | URL NOT RECOVERED | Limeless / NOT STATED | 18.52 MB | not_started | - ; - |
| 59 | Biker Couple | E | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 60 | Miss Danger | E | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 61 | Hornet | E | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 62 | The Boss Remake | E | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 63 | ROKMC-Chan | E | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 64 | Slaanesh prop | E | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 65 | Desert Gobbo | E | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 66 | Sugar (Batch E) | E | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 67 | Toru Hagakure | E | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 68 | Hellraiser props | E | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 69 | Anal Candle Holder | F | URL NOT RECOVERED | Lappkinss / CC BY-SA | 274.08 MB | not_started | - ; - |
| 70 | Allay Minecraft | F | URL NOT RECOVERED | TSP172 / CC BY | 8.89 MB | not_started | - ; - |
| 71 | K'Ino | F | URL NOT RECOVERED | Samzan / CC BY-NC-ND | 310.92 MB | not_started | - ; - |
| 72 | Core Chan | F | URL NOT RECOVERED | TSP172 / CC BY-SA | 8.33 MB | not_started | - ; - |
| 73 | O'Pai | F | URL NOT RECOVERED | Samzan / NOT STATED | 137.39 MB | not_started | - ; - |
| 74 | Human Cage | F | URL NOT RECOVERED | usuarium3D / CC BY | 14.13 MB | not_started | - ; - |
| 75 | [NULL] 2.0 | F | URL NOT RECOVERED | NEET / CC BY-NC-SA | 958.99 KB | failed | - ; - |
| 76 | Ahsoka Tano | F | URL NOT RECOVERED | Matcat / NOT STATED | 1.31 GB | not_started | - ; - |
| 77 | Kabal Penis | F | URL NOT RECOVERED | rololo / NOT STATED | 4.9 MB | not_started | - ; - |
| 78 | King Spade | F | URL NOT RECOVERED | BaconatorDeluxe / NOT STATED | 21.86 MB | not_started | - ; - |
| 79 | Grussy rig_tools | G | URL NOT RECOVERED | justyschultzy / NOT STATED | 58.03 KB | failed | - ; - |
| 80 | Grave bundle | G | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 81 | Nyanlathotep | G | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 82 | Hobkobbo props | G | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 83 | Princess Peach Touring | G | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 84 | Dara-San | G (also Replacement 4) | https://smutba.se/project/864de61e-e81f-406e-8922-018106660026/ | Samzan / CC BY-SA | 386.67 MB | not_started | - ; - |
| 85 | Mikiko/Kaito Duo | G | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 86 | Sugar Dr. Drigg | G | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 87 | Ultimate Cum Library v2 | H | https://smutba.se/project/623b84b7-7fe0-4a74-92b1-e28b1695fbbc/ | VRAnimeTed / NOT STATED | txt 404 B + main 16.96 MB | failed | - ; - |
| 88 | NaughTyRig | H | https://smutba.se/project/c278fcf4-1ab6-4ceb-be57-8231a4e7fad7/ | nekomata / NOT STATED | 197.4 KB zip | not_started | - ; - |
| 89 | Toybox: Rigged Insertables | H | https://smutba.se/project/d97102bc-f55b-4ff4-abef-fda120463ea5/ | crute / NOT STATED | 14 files, 193.14 KB smallest / 10.99 MB largest | not_started | - ; - |
| 90 | D.va set (Overwatch models used in D.va does Overwatch) | H | https://smutba.se/project/736d2598-5184-4386-8e73-5c1e5a7f8af7/ | Rikolo / NOT STATED | 13 files, 287.39 MB smallest / 739.29 MB largest | not_started | - ; - |
| 91 | KinoPeach / Wii-fit trainer | H | https://smutba.se/project/8fe5624b-66f0-4eef-9e71-9a93cde58781/ | FristiStains / NOT STATED | 155.01 MB / 141.23 MB | not_started | - ; - |
| 92 | Fluid Painter NSFW | H | https://smutba.se/project/91fca296-c230-459e-b745-00ae0fed1684/ | Miki3dx / NOT STATED | 8.28 MB | not_started | - ; - |
| 93 | Domina 1.0 | H | https://smutba.se/project/80a1c99e-9ec7-43fc-90d8-b1b8c6eec861/ | Dzooworks / NOT STATED | 22.64 MB main + 79.55 MB textures | not_started | - ; - |
| 94 | Widowmaker Spider v4.6 | H | https://smutba.se/project/b47d2b44-c636-4732-814d-dadd49dfb65a/ | Mavixtious / NOT STATED | 7.15 MB | not_started | - ; - |
| 95 | Nyotengu v1.2 | H | https://smutba.se/project/d9bb21fc-0408-42c5-b43d-55b67087a556/ | Mavixtious / NOT STATED | 3.37 MB main + 30.69 MB textures | not_started | - ; - |
| 96 | Pharah v2.0 | H | https://smutba.se/project/ef1e3c65-af73-4ade-b710-c0f071aba470/ | pharah-best-girl / NOT STATED | 265.29 MB main (+ 16.29 MB model guide) | not_started | - ; - |
| 97 | Metaball Squirt (metaballFluid_Squirt_v1.01) | J | URL NOT RECOVERED | RenderingButts / NOT STATED | 3.28 MB | failed | - ; - |
| 98 | Quick Sticky Strings | J | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 99 | Tristana | J | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 100 | Nidalee | J | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 101 | Metaball cum | J | URL NOT RECOVERED | RenderingButts / NOT STATED | 4.66 MB | not_started | - ; - |
| 102 | Cream The Rabbit W/ Rouge Suit | K | URL NOT RECOVERED | TheClashingPrincess / CC BY-NC-ND | 65.71 MB | not_started | - ; - |
| 103 | Lien-Da | K | URL NOT RECOVERED | MasterManki7777 / NOT STATED | 339.72 MB | not_started | - ; - |
| 104 | KaiRouge | K | URL NOT RECOVERED | TwilightV0ids / NOT STATED | 122.58 MB | not_started | - ; - |
| 105 | Amy the Hedgehog v2 | K | URL NOT RECOVERED | LaZzAM90 / CC0 | 54.37 MB | not_started | - ; - |
| 106 | Rouge the Bat (nottanj) | K | URL NOT RECOVERED | nottanj / NOT STATED | 239.12 MB | not_started | - ; - |
| 107 | Honey The Cat Stylized | K | URL NOT RECOVERED | Amero The Bnnuy / NOT STATED | 17.9 MB | not_started | - ; - |
| 108 | rouge the bat (leonite) | K | URL NOT RECOVERED | leonite / CC0 | 11.85 MB | not_started | - ; - |
| 109 | Amy rose (leonite) | K | URL NOT RECOVERED | leonite / CC BY-ND 3.0 | 6.72 MB | not_started | - ; - |
| 110 | Rouge The Onahole | K | URL NOT RECOVERED | BadTumaki / NOT STATED | 3.61 MB | failed | - ; - |
| 111 | KM Rouge Proportions Mod | K | URL NOT RECOVERED | eXcito / NOT STATED | 70.41 MB | not_started | - ; - |
| 112 | Thicc Videl | Batch 3 | https://smutba.se/project/99d607a4-5c19-4c2d-b033-16734171a7f0/ | Engimaniac / CC0 | 102.15 MB | failed | - ; - |
| 113 | Da'ree | Batch 3 | https://smutba.se/project/f4d5b5ea-6366-47b3-a410-484784a69e2f/ | Samzan / CC BY-SA | 278.27 MB | failed | - ; - |
| 114 | Farnese thicc (small file only) | Batch 3 | https://smutba.se/project/a83f70d2-5efc-478d-ab74-3a784458437d/ | Daelus / CC BY | 68.06 MB small file (also listed: 124.53 MB, 420.2 MB) | not_started | - ; - |
| 115 | Valkyrie | Batch 3 | https://smutba.se/project/d8436093-950b-4671-b29d-13a607067340/ | lacoux3d / CC BY | 529.32 MB | not_started | - ; - |
| 116 | Bulma (lacoux3d) | Batch 3 | https://smutba.se/project/ebcb24ea-390e-4603-841d-10340977180c/ | lacoux3d / CC BY-NC-ND | 425.47 MB | not_started | - ; - |
| 117 | Minthara | Batch 3 | https://smutba.se/project/d9f8b457-16b7-4206-bd88-1700603b3ea8/ | MuscleWomanEnjoyer / CC BY-SA | 222.27 MB | not_started | - ; - |
| 118 | Junker Queen (latest only) | Batch 3 | https://smutba.se/project/82e52f32-fa21-409e-a88d-58533264095c/ | GREENGRASS / CC BY-NC-ND | 405.56 MB latest file only | not_started | - ; - |
| 119 | Nxyara | Batch 3 | https://smutba.se/project/0f45faeb-d1c5-4d01-be68-08f12d3ca1a7/ | MuscleWomanEnjoyer / CC BY-NC-ND | 240.24 MB (file spelled Nyxara) | not_started | - ; - |
| 120 | Blue Diamond | Batch 3 | https://smutba.se/project/f8436d7e-ada1-4b5f-bd0d-c06288ac0021/ | Samzan / CC BY-NC-ND | 275.62 MB | not_started | - ; - |
| 121 | Roxanne Wolf | Batch 3 | https://smutba.se/project/1a2773b7-8d58-49a7-aece-a250b74238d1/ | YogherArts / CC BY-NC-ND | 27.99 MB + 30.23 MB textures | not_started | - ; - |
| 122 | Adri | SmutBase 13 | https://smutba.se/project/e371196e-c8ac-4c48-b9ee-a73450bc474e/ | MilkGuy_3D / CC BY-NC-ND 4.0 | 546.07 MB / 324.11 MB page files; 339,853,206 bytes on disk (rar) | wired_device_only | browser_downloads/sess-3768164200/Adrii_v5.2.rar ; NOT in repo: phone GLB is device-only |
| 123 | Kiriko, original (SultryRenders) | SmutBase 13 | https://smutba.se/project/7ab30c08-4df9-446f-a256-db30c6bfe71e/ | SultryRenders / CC BY 4.0 on first check; CC BY-NC-ND 4.0 on second check - DISCREPANCY, re-check at download | 198.97 MB vs 1.45 GB - DISCREPANCY, re-check at download | not_started | - ; - |
| 124 | Lily | SmutBase 13 | https://smutba.se/project/e81f0dce-95c0-48b1-a7c3-b1d3d4438799/ | SultryRenders / MilkGuy_3D - DISCREPANCY, re-check / CC BY-NC-ND 4.0 | 1.58 GB vs 1.12 GB - DISCREPANCY, re-check | not_started | - ; - |
| 125 | Halloween Special | SmutBase 13 | https://smutba.se/project/ead15e47-2bc7-4a25-8fd2-39fbc724cbba/ | SultryRenders / CC BY 4.0 | 202.07 MB | not_started | - ; - |
| 126 | Jessy 2.0 | SmutBase 13 | https://smutba.se/project/19f608d9-7740-4659-9043-8a2d323db8a5/ | SussyNSFW / CC BY-NC-ND 4.0 | 26.31 MB file; 27,588,506 bytes on disk | landed_repo_metadata | browser_downloads/sess-3768164200/Jessy_v2.blend ; content/models.json (device-only entry; phone GLB device-only, NOT a repo file) |
| 127 | Nasira | SmutBase 13 | https://smutba.se/project/980f9590-6251-4f90-a5b7-639544b674b0/ | Samzan (earlier report said SmolBurger) - re-check / CC BY-NC-ND 4.0 | 385.39 MB | not_started | - ; - |
| 128 | Torin (Thicc Torin + IK Rig) | SmutBase 13 | https://smutba.se/project/678fb578-0c8e-4c37-935e-4ff38901d52f/ | dunkbutt / CC BY-NC-ND 4.0 | 80.36 MB / 80.35 MB | not_started | - ; - |
| 129 | Qhala Blender Upgrade 1.1 | SmutBase 13 | https://smutba.se/project/4c7cfba9-6c9e-47ac-a450-8bd7cda0a52e/ | AnnoAD / CC BY-NC-SA 4.0 (earlier check said CC BY-NC 4.0 - re-check) | 111.65 MB blend vs 1.32 GB rar + 0.8 MB previews - DISCREPANCY, verify which files are listed before downloading | not_started | - ; - |
| 130 | Kasumi | SmutBase 13 | https://smutba.se/project/f608229b-c1c6-4ee5-bfdd-1181774fd04e/ | Arhoangel / uploader GamePlayerFR / CC BY-NC 4.0 | 334.39 MB | not_started | - ; - |
| 131 | Helen Parr | SmutBase 13 | https://smutba.se/project/26ac3ae3-33a2-4501-b425-e4b2413e9de6/ | JawSFM / CC BY 4.0 | 57.6 MB reworked / 56.05 MB original | not_started | - ; - |
| 132 | Ultimate Kiriko, curvy file only | SmutBase 13 | https://smutba.se/project/5c11fba8-1a0f-4b8e-a132-1ed48f64382a/ | HentaicoreR18 / CC BY-NC-ND 4.0 | 212.84 MB curvy file (NOT the 3.22 GB full file) | not_started | - ; - |
| 133 | Hilde | SmutBase 13 | https://smutba.se/project/967ea55c-9d51-44a6-a829-994d2dc2bc01/ | TheDirtDen / CC BY-NC-ND 4.0 | 188.36 MB | not_started | - ; - |
| 134 | Build-A-Bod Female only | SmutBase 13 | https://smutba.se/project/0b8ceb43-a258-4dbf-b867-e07d500f2d70/ | Neroticus / CC BY 4.0 | 4.18 MB female file; 4,386,706 bytes on disk (7z) | wired_device_only | browser_downloads/sess-3768164200/BuildABod_Female_1_3.7z ; NOT in repo: phone GLB is device-only |
| 135 | Nico Robin | Replacement 4 (also 16-file job, first) | https://smutba.se/project/6aeadf7a-9be6-4285-ad47-a0c1abfeb6f6/ | ShaggySculpts / CC BY-NC-ND | 3.89 MB | failed | - ; - |
| 136 | Vo | Replacement 4 | https://smutba.se/project/20bf8157-3e5d-4770-ad60-a96c9629d3f3/ | lacoux3d / CC BY-NC-ND | 787.96 MB | not_started | - ; - |
| 137 | Lifeline (Apex) | Melanie-like 4 | https://smutba.se/project/f3e9b667-04e6-4907-bdb0-79e2c5ba7262/ | Jucypook / NOT STATED | 78.61 MB update file | not_started | - ; - |
| 138 | Sheva Alomar (main file only) | Melanie-like 4 | https://smutba.se/project/affd62a4-5c29-4603-b579-f98a7c91e8c0/ | Trunks_MS / NOT STATED | 144.63 MB main (textures 692.17 MB held back) | not_started | - ; - |
| 139 | Bangalore (Apex) | Melanie-like 4 | https://smutba.se/project/e09f74b3-a9c8-4b6e-8e26-c4f7763829cc/ | xzCrystal3D / NOT STATED | 303.5 MB | not_started | - ; - |
| 140 | Amethyst (the pink one, v1.0.1) | Amethyst alone | URL NOT RECOVERED | OctoStash / NOT STATED | 139.93 MB | not_started | - ; - |
| 141 | Mei (Overwatch) | 16-file job (also D duplicate note) | URL NOT RECOVERED | NOT STATED / NOT STATED | 647.95 MB | not_started | - ; - |
| 142 | Yor Forger + Bond | 16-file job | URL NOT RECOVERED | NOT STATED / CC0 | 59.29 MB | not_started | - ; - |
| 143 | Tsunade | 16-file job | URL NOT RECOVERED | NOT STATED / CC0 | 26.42 MB | not_started | - ; - |
| 144 | Makima | 16-file job | URL NOT RECOVERED | NOT STATED / NOT STATED | 96.81 MB main + 604.75 MB textures | not_started | - ; - |
| 145 | Yoruichi | 16-file job | URL NOT RECOVERED | NOT STATED / NOT STATED | 1.18 GB | not_started | - ; - |
| 146 | Ashe | 16-file job | URL NOT RECOVERED | NOT STATED / NOT STATED | 384 MB | not_started | - ; - |
| 147 | Mercy All-in-One | 16-file job | URL NOT RECOVERED | NOT STATED / NOT STATED | 898 MB | not_started | - ; - |
| 148 | Widowmaker All-in-One | 16-file job | URL NOT RECOVERED | NOT STATED / NOT STATED | 868.89 MB | not_started | - ; - |
| 149 | Symmetra | 16-file job | URL NOT RECOVERED | NOT STATED / NOT STATED | 1.01 GB | not_started | - ; - |
| 150 | Marge Simpson | 16-file job | URL NOT RECOVERED | NOT STATED / NOT STATED | 99.23 MB | not_started | - ; - |
| 151 | Shego | 16-file job | URL NOT RECOVERED | NOT STATED / NOT STATED | 177.13 MB | not_started | - ; - |
| 152 | Harley Quinn G&M | 16-file job | URL NOT RECOVERED | NOT STATED / NOT STATED | 56.21 MB | not_started | - ; - |
| 153 | Elsa Firebox | 16-file job | URL NOT RECOVERED | NOT STATED / NOT STATED | 443.41 MB | not_started | - ; - |
| 154 | Jessica Rabbit | 16-file job | URL NOT RECOVERED | NOT STATED / NOT STATED | 1.26 GB | not_started | - ; - |
| 155 | Nicole Watterson | 16-file job | URL NOT RECOVERED | NOT STATED / NOT STATED | 483.31 MB | not_started | - ; - |
| 156 | Dr. Drigg Fortnite Female Base | Areola / body-type 10 | URL NOT RECOVERED | NOT STATED / NOT STATED | 9.55 MB | not_started | - ; - |
| 157 | Nicole (thick hourglass) | Areola / body-type 10 | URL NOT RECOVERED | NOT STATED / NOT STATED | 20.71 MB | not_started | - ; - |
| 158 | Danica | Areola / body-type 10 | URL NOT RECOVERED | NOT STATED / NOT STATED | 57.28 MB / 56.03 MB | not_started | - ; - |
| 159 | Sigrid | Areola / body-type 10 | URL NOT RECOVERED | NOT STATED / NOT STATED | 219.72 MB | not_started | - ; - |
| 160 | Sable Ward (main only) | Areola / body-type 10 | URL NOT RECOVERED | NOT STATED / NOT STATED | 220.82 MB main only | not_started | - ; - |
| 161 | K/DA Ahri | Areola / body-type 10 | URL NOT RECOVERED | NOT STATED / NOT STATED | 281.93 MB | not_started | - ; - |
| 162 | Cydney | Areola / body-type 10 | URL NOT RECOVERED | NOT STATED / NOT STATED | 282.31 MB | not_started | - ; - |
| 163 | Follie | Areola / body-type 10 | URL NOT RECOVERED | NOT STATED / NOT STATED | 367.94 MB | not_started | - ; - |
| 164 | Mesa Heirloom | Areola / body-type 10 | URL NOT RECOVERED | NOT STATED / NOT STATED | 381.09 MB | not_started | - ; - |
| 165 | Hong Meiling BF | Areola / body-type 10 | URL NOT RECOVERED | NOT STATED / NOT STATED | 445.52 MB | not_started | - ; - |
| 166 | Amazon (Dragon's Crown) | Amazon group | https://smutba.se/project/4b1f26cb-2c7a-471b-89cb-6aaeb51019fc/ | Overthere / NOT STATED | 132.37 MB site-listed | failed | - ; - |
| 167 | Dame Aylin, normal ONLY | Amazon group | URL NOT RECOVERED | NOT STATED / NOT STATED | 381.98 MB (NOT the futa 384.18 MB file) | not_started | - ; - |
| 168 | She-Hulk (Digital Hell) | Amazon group | URL NOT RECOVERED | Digital Hell / NOT STATED | 661.1 MB (shehulk.7z) | not_started | - ; - |
| 169 | Spooki | Bulma + proportions 10 | URL NOT RECOVERED | GuacamoleMuffler / NOT STATED in retry report | 8.86 MB site-listed / 9,289,900 bytes on disk | landed_repo_metadata | browser_downloads/sess-1454347494/Spooki_-_Public_Release.zip ; content/models.json (device-only entry; phone GLB device-only, NOT a repo file) |
| 170 | Lady Annalie (Ann v1.11 Public) | Bulma + proportions 10 | URL NOT RECOVERED | NOT STATED in retry report / NOT STATED | 43.67 MB site-listed / 45,793,332 bytes on disk | wired_device_only | browser_downloads/sess-1454347494/Ann_v1.11_Public.blend ; NOT in repo: phone GLB is device-only |
| 171 | Kyoko | Bulma + proportions 10 | URL NOT RECOVERED | NOT STATED / Beerware (live listing; earlier listing said 65.56 MB CC BY-NC) | 43.17 MB live (earlier 65.56 MB) | not_started | - ; - |
| 172 | Robot Policewoman | Bulma + proportions 10 | URL NOT RECOVERED | Engimaniac (live listing; earlier listing said TheMorbidious) / NOT STATED | 120.51 MB live (earlier 23.03 MB) | not_started | - ; - |
| 173 | Meriem | Bulma + proportions 10 | URL NOT RECOVERED | NOT STATED / NOT STATED | 180.43 MB | not_started | - ; - |
| 174 | Tifa (main file only) | Bulma + proportions 10 | URL NOT RECOVERED | NOT STATED / NOT STATED | 282.87 MB main only | not_started | - ; - |
| 175 | Bellara | Bulma + proportions 10 | URL NOT RECOVERED | NOT STATED / NOT STATED | 315.21 MB live | not_started | - ; - |
| 176 | Leifang | Bulma + proportions 10 | URL NOT RECOVERED | NOT STATED / NOT STATED | 374.27 MB | not_started | - ; - |
| 177 | Yennefer | Bulma + proportions 10 | URL NOT RECOVERED | NOT STATED / CC0 live (earlier listing said ColonelYobo CC BY-NC-ND; that Yennefer was NOT FOUND in a separate search) | 809.66 MB live | not_started | - ; - |
| 178 | Daldri 2.0 | Taste board (rank 4) | https://smutba.se/project/4c4e873f-ffe1-4322-bd23-b671b06ac848/ | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 179 | Conduit | Taste board (rank 5) | https://smutba.se/project/a575b642-a674-4afe-936b-e2cba9fdc7d7/ | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 180 | Melanie Hazelton | Taste board (rank 6) | https://smutba.se/project/53d11e6b-83c5-4113-a923-3caed1ff571b/ | MsLewd / CC BY-NC-ND 4.0 | 339.19 MB | not_started | - ; - |
| 181 | Chun-li Summer | Taste board (honorary mention) | https://smutba.se/project/dbcad576-a02a-4573-ae7e-6ae8558d6c80/ | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 182 | Lae'zel (BG3) | Replacement 4 | https://smutba.se/project/d441579f-a611-42d9-bfa8-40f50984387d/ | MuscleWomanEnjoyer / CC BY-NC-ND | 357,197,367 bytes on disk (zip) | landed_repo_metadata | browser_downloads/sess-3981013177/Laezel.zip ; content/models.json (device-only entry; phone GLB device-only, NOT a repo file) |
| 183 | Astra (Valorant) | Melanie-like 4 | https://smutba.se/project/eac7dd0a-873b-4f16-9da0-b7cdac399445/ | foxxo7D / NOT STATED in inventory | 13.2 MB main (textures 163.85 MB); 13,839,497 bytes on disk | wired_device_only | browser_downloads/sess-3768164200/foxxo7d_astra_gndIjvl.blend ; NOT in repo: phone GLB is device-only |
| 184 | Milking machine v1.03 | Batch not reported | URL NOT RECOVERED | NOT REPORTED YET / NOT REPORTED YET | 37,834,254 bytes on disk | wired_device_only | browser_downloads/sess-1454347494/milking_machine_-_v1.03_auMRVjL.blend ; NOT in repo: phone GLB is device-only |
| 185 | Milking machine v1.02 | Batch not reported | URL NOT RECOVERED | NOT REPORTED YET / NOT REPORTED YET | 38,136,240 bytes on disk | wired_device_only | browser_downloads/sess-1454347494/milking_machine_-_v1.02.blend ; NOT in repo: phone GLB is device-only |
| 186 | Wetness Shader node group only | Batch not reported | URL NOT RECOVERED | NOT REPORTED YET / NOT REPORTED YET | 97,459 bytes on disk | downloaded_not_wired | browser_downloads/sess-1454347494/Wetness_Shader_node_group_only_WTx8q5y.zip ; - |
| 187 | The Wolf + Rig, Women's version | Sketchfab approved set (also TeraBox Wolf job) | URL NOT RECOVERED | Teva (@TerrAxy), rig by LizzyGlizzy Art / CC Attribution (Sketchfab page) | 37,448,458 bytes on disk (TeraBox zip); GLB inside 35,340,484 bytes; page lists 1.1M tris | wired_device_only | browser_downloads/sess-1454347494/the-wolf-rig-blender-womens-version-porn.zip ; NOT in repo: phone GLB is device-only |
| 188 | The Wolf + Rig, Werewolf version (GLB) | Sketchfab / separate GLB download | URL NOT RECOVERED | NOT STATED / NOT STATED | 35,225,136 bytes on disk (GLB) | wired_device_only | browser_downloads/sess-1454347494/the_wolf__rig_blender_werewolf_version.glb ; NOT in repo: phone GLB is device-only |
| 189 | Kiriko Blacked | Downloaded via another job (NOT SmutBase 13) | URL NOT RECOVERED | SultryRenders / CC BY-NC-ND 4.0 (earlier page view said CC BY 4.0 - DISCREPANCY, re-check) | 208,638,263 bytes on disk (rar) | wired_device_only | browser_downloads/sess-3768164200/SultryRendersKiriko_Blacked.rar ; NOT in repo: phone GLB is device-only |
| 190 | GoldenThumbs Feminine Humanoid Base Mesh | Primaries | https://opengameart.org/content/feminine-humanoid-base-mesh | GoldenThumbs / CC0 | 609,787 bytes on disk | downloaded_not_wired | local-models/primaries/golden-thumbs-feminine-humanoid-base-mesh.blend ; - |
| 191 | Blender Studio Human Base Meshes (female only) | Primaries | https://www.blender.org/download/demo-files/#assets | Blender Studio / CC0 | 50,643,039 bytes on disk (zip) | downloaded_not_wired | local-models/primaries/human-base-meshes-bundle-v1.4.1.zip ; - |
| 192 | MPFB system assets | Primaries | https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip | MPFB project / CC0 | 280,737,770 bytes on disk (zip) | downloaded_not_wired | local-models/primaries/mpfb-system-assets-cc0.zip ; - |
| 193 | Thick Female base (Sketchfab) | Sketchfab approved set | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 194 | Thick females base (Sketchfab) | Sketchfab approved set | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 195 | Low Poly Female (Sketchfab) | Sketchfab approved set | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 196 | Nicki Minaj (Sketchfab) | Sketchfab approved set | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 197 | Megan Thee Stallion Avatar (Sketchfab) | Sketchfab approved set | URL NOT RECOVERED | NOT STATED / NOT STATED | NOT RECOVERED | not_started | - ; - |
| 198 | Speculum | Batch M (per on-disk-models.json) | URL NOT RECOVERED | JustFry3D / CC BY-NC 4.0 | 292,889 bytes on disk | landed_repo_metadata | browser_downloads/sess-1454347494/Speculum.blend ; content/models.json (device-only entry; phone GLB device-only, NOT a repo file) |
| 199 | Fusta | Batch I (per on-disk-models.json) | URL NOT RECOVERED | Vinny_arts (BDSM Vinny Collection) / CC0 1.0 | 1,639,292 bytes on disk | landed_repo_metadata | browser_downloads/sess-1454347494/Fusta.blend ; content/models.json (device-only entry; phone GLB device-only, NOT a repo file) |
| 200 | Cum Geometry v3 | Batch I (per on-disk-models.json) | URL NOT RECOVERED | RenCeifer / CC BY 4.0 | 149,250 bytes on disk | landed_repo_metadata | browser_downloads/sess-1454347494/Cum_Geometry_v3_by_Ren_Ceifer.blend ; content/models.json (device-only entry; phone GLB device-only, NOT a repo file) |

## Appendix: already in the repo (not batch URLs, not in the 200)

Scarlett, Madelyn, Pond, Ryusan, Tobi, Menajerii, Megami, Chatur — see
`all-urls-todo.md` appendix for their repo paths and phone GLBs.
