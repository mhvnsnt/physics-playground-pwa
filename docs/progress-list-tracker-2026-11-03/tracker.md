# Physique Lab — Progress-list tracker (Lane 9) — 2026-11-03

Source of truth: `~/workspace/progress-list-2026-11-03.md` (11:20 CST snapshot).
This tracker re-states each item's **11:20 %** and adds its **current lane status**.
It does NOT change any 11:20 % — no item moved % in this lane, because this lane
did tracking + verification only and did not wire, download, or rebuild anything.

**Status meaning:** `running` = a job is actively working its remaining chain;
`blocked` = gated on a named parent/Jay/external step; `not started` = no active
job on its remaining chain (even if a file is already downloaded);
`completed` = meets the list's own 100% definition (downloaded → loaded as-is →
textured → moving → phone copy → in a menu → proven on a real phone, Jay preview
where a character is involved). **Completed: 0 of 50.** Code landed alone is NOT 100%.

**Status counts (50 rows):** running 19, blocked 5, not started 26, completed 0.

## Recalculated overall percentage — read this before quoting a number

- **11:20 overall (progress list's own figure): ~40%.** That is the list's overall
  impression, weighting code/labs/menus (furthest along) most heavily.
- **Row-mean recalculation: 29.0%.** Method: unweighted mean of the 48 quantified
  rows (sum 1,394 ÷ 48). For the two dual-figure items the *finished-system*
  figure is used, not the code figure: Menus v3 55% (not 75% as code),
  Adult/mature scaling 40% (not 70% as code). Using the code figures instead
  gives 30.0% — still well below 40%.
- **Muse-side-only figure: 29.7%.** Same mean excluding the single purely
  Jay-gated row (Deploy / live phone test, 0%, blocked on Jay's GitHub code
  approval): 1,394 ÷ 47. This is the honest "everything Muse-side can move"
  baseline; it still includes other blocked rows (Kenney 403, Lyra VM limits,
  video retargets needing uploads) because those blocks are external, not Jay's.
- **Why the gap is method, not regression:** the 11:20 ~40% is an impression
  weighted toward finished code; the 29.0% row-mean gives a 0% SmutBase-toys
  row and a 0% deploy row the same weight as a 75% Jessy row. Neither figure
  claims any item is phone-proven — **no phone proof exists for any item yet.**
- The 2 unquantified rows (new video batches, odd-named-files rule) are excluded
  from every mean above.

## Rules this lane obeyed

- No duplication of running jobs: menus v4, Qhala fix, bare-base variants, walk
  fix, video umbrella, Vercel deploy are tracked only, never rebuilt here.
- No live-browser download, paywall/sign-in/CAPTCHA bypass, paid purchase,
  guessed URL, or faked file in this lane. No push to the repo from this lane
  (docs staged only). Model files never into a public repo.
- Jiggle tuning NEVER auto-applied. No phone proof claimed without a verified
  live link + real phone test. No Workbench render presented as textured Cycles,
  no clay copy presented as textured, no pose block/idle bob/pose CSV presented
  as a playable clip.
- Tools verified on this VM in this lane: Blender **5.2.0 LTS** (build
  2026-07-14; a newer patch such as 5.2.3 is NOT on this VM and is not claimed),
  ffmpeg **8.1.2**, RAM **7.7 GB** (vs 16 GB Unreal Editor minimum, no GPU).
  Unreal Engine most recent is the lane — NOT Unity. Rigify, Diffeomorphic where
  applicable, Wiggle Bones for jiggle bakes, MediaPipe for mocap, yt-dlp + ffmpeg
  for video. No hand-tooled hacks, no partial stubs presented as done.
- Odd/explicit names never drop an item; neutral alias only if a filename
  itself blocks handling, original preserved verbatim, never to bypass a gate.

## Tracker — one row per progress-list item, in list order

| # | Item | 11:20 % | Owner lane / job | Status | Exact next step + who |
|---|---|---|---|---|---|
| 1 | Windowed menus (all menus as windows over the live game, never full screens) | 5% | Menus v4 job (on v3 HEAD d1befb79 / cache v41) — track only | running | v4 delivers true windowed system + live world behind every menu; headed live-browser check after — Parent (live-browser) |
| 2 | Live world preview window, always active, game playing before character select | 10% | Menus v4 job — track only | running | v4 delivers always-on live world; verify it stays live through character select — Parent (live-browser) |
| 3 | GTA 5 style character bounce (pick a character, camera smoothly moves to them in same world, no reload) | 10% | Menus v4 job — track only | running | v4 delivers live bounce camera (no reload); verify smooth move in same world — Parent (live-browser) |
| 4 | Invisible god mode (omniscient, invisible, free god camera, direct the world, not a character) | 0% | Menus v4 job (briefed) — track only | running | v4 writes first god-mode code, distinct from first-person, not merged — Parent (live-browser) |
| 5 | First-person mode | 10% | Menus v4 job — track only | running | v4 delivers playable first-person mode from camera patterns; then headed + phone test — Parent / Jay (phone test) |
| 6 | Tomodachi / Sims-style life-sim play | 40% | Get-all life-sim lane (no active build job) | not started | Stage build order first (houses → town → full dialogue/relationships); no houses claimed built — Muse-side (stage plan) |
| 7 | VR play | 5% | Future lane only (documented, not working) | not started | Keep as documented future lane only; no VR work, no phone VR claim, until a VR lane is ordered — Muse-side (docs only) |
| 8 | Menus v3 code (art-led overlays, 24 immersive + 8 scaling menus, cache v41) | 75% code / 55% finished | Menus v4 job on top of v3 — track only, do NOT rebuild menus here | running | Headed live-browser check of v3 + phone test still owed; v4 supersedes as it lands — Parent / Jay (phone test) |
| 9 | Adri (favorite) | 65% | Walk-fix job + bare-base variants job (running); jiggle tuning unowned | running | Walk-fix retargets real mocap walk to Adri first (arms opposite legs, no zombie arms); bare-base proof render; jiggle tuning only with Jay confirmation — Muse-side / Jay (approval + preview) |
| 10 | Original Kiriko (favorite) | 70% | Bare-base variants job (running); get-all favorites wiring | running | Bare-base proof render; served entry; real clip to replace authored idle; jiggle chains measured (currently null); phone proof — Muse-side / Jay (phone test + preview) |
| 11 | Qhala (favorite) | 35% | Qhala fix job (running) — track only | running | Fix job: lights, camera, glow, rig, fresh phone copy; then Pass 1 re-render + Pass 2; original untouched — Muse-side (fix job) / Jay (preview) |
| 12 | Daldri (favorite) | 20% | Daldri full-wiring job (running, ordered 2026-11-03 ~11:39) + get-all favorites wiring | running | Daldri job: rig from her own rig + textures, moving out of T-pose, research-based jiggle chain (numbers only in docs); then phone GLB → live mini → Jay preview — Muse-side (Daldri job) / Jay (preview; jiggle approval) |
| 13 | Conduit (favorite) | 20% | Get-all favorites wiring (no active job) | not started | Load as-is → textured Pass 1 → Pass 2 → phone GLB → live mini → Jay preview — Muse-side |
| 14 | Melanie Hazelton (favorite) | 20% | Get-all favorites wiring (no active job) | not started | Load as-is → textured Pass 1 → Pass 2 → phone GLB → live mini → Jay preview — Muse-side |
| 15 | Jessy 2.0 (favorite) | 75% | Bare-base variants job (running); walk-fix queue (after Adri) | running | Bare-base proof render; real mocap walk after Adri; real/retargeted clip into phone GLB; phone proof — Muse-side / Jay (phone test + preview) || 16 | Kasumi (favorite) | 20% | Get-all favorites wiring (no active job) | not started | Load as-is → textured Pass 1 → Pass 2 → phone GLB → live mini → Jay preview — Muse-side |
| 17 | Chun-li Summer (favorite) | 20% | Get-all favorites wiring (no active job) | not started | Extract Chunli_Summer.rar → load as-is → Pass 1 → Pass 2 → phone GLB → mini → Jay preview (Summer only, not Thick) — Muse-side |
| 18 | Lae'zel female (favorite) | 60% | Get-all favorites wiring | not started | Replace clay phone copy (0 textures) with textured copy; add frames 151–501 to phone GLB; textured showcase; phone proof — Muse-side / Jay (phone test) |
| 19 | Lae'zel FUTA mode (switchable; female is default) | 5% | Parent live-browser download (second file only; female file NOT re-downloaded) + get-all wiring | running | Finish FUTA download → verify size/hash → extract → real FUTA GLB → gate the switch on that GLB; female default unchanged — Parent (download) / Muse-side (wiring after) |
| 20 | Astra | 40% | Get-all other-models wiring (no active job) | not started | Re-download texture pack (44/45 pictures missing) via legitimate route; blend renders black until then; then real clip — Parent (download if needed) / Muse-side |
| 21 | GoldenThumbs | 50% | Get-all other-models wiring (no active job) | not started | Served entry; real clip to replace authored idle; phone proof — Muse-side / Jay (phone test) |
| 22 | Blender Studio female | 45% | Get-all other-models wiring (no active job) | not started | Textured showcase (not plain material); real clip; phone proof — Muse-side / Jay (phone test) |
| 23 | Build-A-Bod Female | 45% | Get-all other-models wiring (no active job) | not started | Real clip to replace authored idle; served entry; phone proof — Muse-side / Jay (phone test) |
| 24 | Wolf werewolf | 50% | Get-all other-models wiring (no active job) | not started | Lighter phone version; jiggle measurement (Jay-confirmed before any tuning) — Muse-side / Jay (approval) |
| 25 | Wolf women's | 25% | Get-all other-models wiring (no active job) | not started | Unzip → measure inner GLB → skinned phone copy → Pass 1 → Pass 2 → mini — Muse-side |
| 26 | Western Heart 8 (Scarlett, Madelyn, Pond, Ryusan, Tobi, Menajerii, Megami, Chatur) | 60% served | Get-all Western Heart wiring (no active job) | not started | Measured profiles per character (current profiles are defaults); fix Scarlett card distortion on import; phone proof — Muse-side / Jay (preview) |
| 27 | Animation library | 45% | Get-all animation lane; this lane verified the count (see checks note) | not started | Count stays 10: Adri AUTHORED_idle_60 already counted; Jessy Pass 2 is a rendered mp4 demo, NOT a GLB clip, so it cannot be added until a Jessy GLB clip is exported. Then add real/retargeted full-body clips; root-bob idles alone are not full-body clips — Muse-side (export Jessy GLB clip first) |
| 28 | Walk animation | 15% | Walk-fix job (running) — track only | running | Retarget real mocap walks + open-licensed community packs to Adri first, then Jessy, Kiriko, Qhala; arms opposite legs, relaxed elbows, hip sway, weight shift; AUTHORED_LIFE walk is NOT a finished walk — Muse-side (walk-fix job) / Jay (preview) |
| 29 | Bare-base variants (Jessy, Kiriko, Adri, Qhala) | 10% | Bare-base variants job (running) — track only | running | Working-copy variants only (originals untouched, clothes removed/hidden only in variant); proof render owed per character — Muse-side (variants job) / Jay (preview) |
| 30 | Portraits and poses | 70% | Get-all portraits lane; this lane verified the files (see checks note) | not started | Stage the binary-upload route for the 32 PNGs (device-only in portraits-library-work/cards + poses); do NOT claim them served until the repo actually serves them; then full cards + 5 poses for remaining 8 — Muse-side (stage route) / Parent (repo landing check) |
| 31 | Video tracking 1–58 | 47% | Video umbrella job (running) | running | Umbrella job final tally; pose CSVs stay labelled tracking data, never playable clips — Muse-side (umbrella job) |
| 32 | Video retargets to models | 15% | Video umbrella / retarget lane | blocked | Only 1 retarget baked (Kiriko spine stretch, spine/hips/legs only, arms not done). Failed videos need a Jay-uploaded file or live-browser download — NOT a yt-dlp retry — Jay (upload) / Parent (download) |
| 33 | New video batches 09:12 / 09:14 / 09:18 | unverified (no %) | Video umbrella job (running) | running | Umbrella job publishes a result file with final tally; that tally then moves rows 31–32; no tally claimed before the file exists — Muse-side (umbrella job) |
| 34 | Props on disk (milking machine, HTST, speculum, cum geometry, Fusta, Spooki, candycorn) | 35% | Get-all props lane (no active job) | not started | Measure attach points for every prop (none measured yet); wire as collection items; phone proof — Muse-side |
| 35 | SmutBase toys (30 listed) | 0% | Get-all props lane; Toybox browser task awaiting Jay's choice | blocked | Toybox update 11:39: SmutBase search found exactly 1 project 'Toybox: Rigged Insertables' (creator crute, CC BY-SA 4.0) but NO single main file — 14 separate .blend files. Waits on Jay's choice: first file now then rest one at a time, or all 14 as one set one at a time. No Toybox file downloaded yet. Other 29 toys unstarted; downloads one at a time, exact-name match only, never guessed — Jay-only (Toybox choice) / Parent (downloads after choice) |
| 36 | Environments | 5% | Get-all environments lane (no active job) | not started | Get named maps only: Boxing Ring, Concert Stage, Sandy Beach, Stony Beach; nothing on disk yet, nothing claimed — Parent (downloads) / Muse-side (wiring) |
| 37 | Cinema 4D conversion (Mucki's House and any other C4D parts) | 0% | C4D conversion research (starting) | running | Publish research + conversion route (industry-standard tools); convert Mucki's House first; nothing dropped for being C4D — Muse-side (research/route) |
| 38 | Kenney UI pictures | 0% | Get-all assets lane | blocked | Page confirms CC0 but direct zip blocked with 403. Do NOT fake the download; SVG system stays in use until another legitimate route works — Parent (alternate legitimate route) |
| 39 | MPFB thick female | 10% | Get-all generation lane (no active generation run) | not started | Run a generation from the verified system-assets zip (268 MB on disk) → thick female → full chain (Pass 1, Pass 2, phone, mini) — Muse-side |
| 40 | AnatomyTOOL June 2025 zips | 0% | Get-all anatomy lane (layers lab exists) | not started | Download zips via legitimate route → wire female proxies to a model; layers lab alone is not a wired model — Parent (downloads) / Muse-side (wiring) |
| 41 | Adult / mature scaling layers | 70% code / 40% finished | Get-all systems lane (code landed) | not started | Per-character tuning + phone proof; vehicles direction stays HELD; consent bar + Stop control already in code — Muse-side / Jay (phone test + tuning approval) |
| 42 | Physics: jiggle / softbody defaults | 45% | Get-all physics lane | not started | Per-character jiggle measurement + tuning for every favorite; tuning NEVER auto-applied — Muse-side (measurement) / Jay (approval per character) |
| 43 | Face and voice | 35% | Get-all face/voice lane | not started | Stage the real-model clipping test plan (no real-model clipping test data found on disk in this lane, so no test is claimed); live phone-camera face tracking stays on/off + sliders only until a real test exists — Muse-side (stage plan) |
| 44 | Life-sim wiring | 40% | Get-all life-sim lane (systems + wiring order exist) | not started | Build in order: houses → town → full dialogue/relationships play; systems code alone is not playable life-sim — Muse-side |
| 45 | Save and collection | 60% as code | Get-all systems lane (code landed, device-local only) | not started | Phone proof of save/load + collection on a real phone via a verified live link; device-local labs alone are not finished — Jay (phone test, after deploy unblocks) |
| 46 | Lyra / Unreal 5.8 | 20% | Unreal lane (most recent Unreal, NOT Unity) | blocked | Skeletons only. Editor NOT run on this VM: 7.7 GB RAM vs 16 GB minimum, no GPU — stated plainly, no Editor run faked. Next: a machine that can run the Editor, or a free headless GPU route first; Lyra Content is not in the PWA lane — Jay (capable machine / GPU-route decision) |
| 47 | All-URLs collection queue | 17% | Get-all coordinator (running) | running | Continue one-at-a-time legitimate downloads; ~166 of 200 still not downloaded plus 77 uncounted batch slots; model files never into a public repo — Parent (downloads) / Muse-side (wiring) |
| 48 | URL recovery | 25% | Get-all coordinator (running) | running | Re-recover remaining 151 of 200 verbatim from everything Jay sent, with context for any truly unfindable; never guessed, never substituted — Muse-side |
| 49 | Deploy / live phone test | 0% live | Vercel deploy job — BLOCKED, do not touch the sign-in | blocked | BLOCK: Vercel is connected but the live link waits on Jay's GitHub code approval for the Vercel GitHub app, which he has not yet tapped. No URL is claimed until a deployment is verified and the page is checked loading. Do NOT retry the failed 2026-11-03 ~11:27 import the same way without Jay's go-ahead + a finished GitHub sign-in — Jay-only (tap approval + go-ahead for a fresh import) |
| 50 | Odd-named files — rule, not a percentage | rule (no %) | Standing rule for all lanes | not started | Apply everywhere: explicit/off-kilter names are gotten anyway; neutral local alias ONLY if a filename itself blocks handling, original preserved verbatim; never to bypass a gate — Muse-side (all lanes) |

## What this lane actually completed (small Muse-side verifications, not % moves)

- **Animation-library count checked, not inflated.** `animation-library-work/animation-library.md`
  counts **10 clips across 9 characters**; Adri `AUTHORED_idle_60` (60 frames, 727
  bones, root-bob idle) is already in that 10. Jessy has a rendered Pass 2 demo
  (`fullbody-demos/jessy/jessy_pass2_motion.mp4` + frames) but the library doc
  records no Jessy clip in her phone GLB, so Jessy is NOT added to the count.
  Adding her before a Jessy GLB clip is exported would be a faked clip.
  Detail in `checks-2026-11-03.md` in this folder.
- **Portraits counted, not claimed served.** 32 PNGs found device-only in
  `portraits-library-work/cards` + `poses` (12 cards + 20 poses). No served route
  exists yet; the binary-upload route is staged in row 30, not claimed done.
- **Tool versions verified, not assumed.** Blender 5.2.0 LTS, ffmpeg 8.1.2,
  7.7 GB RAM — see Rules above. A newer Blender patch (e.g. 5.2.3) is not on
  this VM and is not claimed.
- **Face/voice test staged, not faked.** No real-model clipping test data was
  found on disk in this lane, so no clipping test is claimed; row 43 stages the
  test plan instead.

## Blocked on parent / Jay — the exact blocks

1. **Deploy / live phone test (row 49, Jay-only):** GitHub code approval for the
   Vercel GitHub app not yet tapped. This single block gates ALL phone proof for
   every item. No URL exists until a deployment is verified.
2. **Video retargets (row 32, Jay/Parent):** failed videos need a Jay-uploaded
   file or a live-browser download; yt-dlp retry is not the route.
3. **Kenney UI pictures (row 38, Parent):** direct zip blocked with 403; needs
   another legitimate route.
4. **Lyra / Unreal Editor (row 46, Jay):** needs a machine with ≥16 GB RAM + GPU,
   or a free headless GPU route first; this VM (7.7 GB, no GPU) cannot run it.
5. **Downloads in general (rows 19, 20, 35, 36, 40, 47, Parent live-browser):**
   this lane cannot do live-browser downloads; each needs a parent browser task,
   one at a time for SmutBase.

## Late update applied during this lane (2026-11-03 ~11:39, from memory)

- **Daldri full wiring job now running** (row 12 changed not started → running):
  rig from her own rig + textures, moving out of T-pose, research-based jiggle
  chain, numbers only in docs.
- **All-model measurements job now running** (cross-cutting, no new row — the
  progress list has no separate measurements row): every model/character measured
  like women are measured — waist, hip, bust, ratios, weight estimate, height,
  in American units (pounds, ft, inches), from mesh geometry only, estimates
  labelled with method + uncertainty, landed in repo bios. Never guessed, never
  presented as real-person medical data. This job touches rows 9–26 as it lands
  but does not change any 11:20 % by itself.
- **Toybox (row 35 changed not started → blocked):** see row 35. Toybox project
  URL on file is https://smutba.se/project/d97102bc-f55b-4ff4-abef-fda120463ea5/
  (creator crute, CC BY-SA 4.0), found by SmutBase search — copied from the
  memory record, not guessed by this lane. Awaiting Jay's choice before any file
  is downloaded.

## Machine-readable companion

`tracker.json` in this folder carries the same 50 rows (item, 11:20 %,
owner, status, next step, who).
