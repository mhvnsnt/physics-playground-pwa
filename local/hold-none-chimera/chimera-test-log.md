# Chimera test log — 2026-11-02

Plain record of what was actually run in this job.
Nothing here was pushed to GitHub. The parent pushes.

## Repo facts checked (from the earlier 154-repo audit listings, not re-downloaded)

- `python3` over `../audit/raw/all_repos.json` (154 repos): found
  `mhvnsnt/game-reverse-engineering` (C#, private, "Reverse-engineering
  teardowns for the Western Heart chimera build (No Mercy, WMXIX, Tekken,
  etc.)"), 11 `teardown-*` repos, `mhvnsnt/western-heart`,
  `mhvnsnt/wwe-wrestler-models`, `mhvnsnt/chimera-emulator-hub`,
  `mhvnsnt/chimera-rom-nomercy`, `mhvnsnt/chimera-roms`.
- No repo named GRE exists in that list — GRE = game-reverse-engineering.
- Audit verdicts kept: game-reverse-engineering SKIPPED-FILES,
  all teardown-* SKIPPED-FILES, wwe-wrestler-models SKIPPED-FILES,
  chimera-rom-* SKIPPED-FILES, western-heart PATTERN ONLY
  (teardown/ dir excluded), chimera-emulator-hub CHECK FIRST (not root-read).
- No repo code was cloned, downloaded, or read in this job beyond those
  audit listings and descriptions. No Steam sign-in, no download, no
  extraction, no Steam Guard code.

## Tests run — 8/8 pass

```
node --test chimera-lab.test.js
  mix: town + arena + lab combines systems, rejects unknown worlds — PASS
  moveset: good data passes, duplicate ids / bad frames / negative damage fail — PASS
  rival memory: results change streak and tag, remembered per rival — PASS
  factions: honour moves standing through every band, flags per faction — PASS
  calendar: days advance, weekdays cycle, bonds rank up — PASS
  needs: hours drain energy/hunger/mood, clamp at 0, warnings fire — PASS
  creature + card gate: sliders clamp, card needs name and adultsOnly true — PASS
  spring: a poke settles, stays finite — PASS
  tests 8, pass 8, fail 0, skipped 0
node --check chimera-lab.js / build-chimera-test.js — OK
```

## Test build generated + checked

```
node build-chimera-test.js
  Built chimera-test-build.html (14144 bytes, 14 UI ids present, lab JS syntax OK)
  UI ids checked: worldBtns, mixOut, labCanvas, moveOut, winBtn, loseBtn,
  rivalOut, dayBtn, bondBtn, honorBtn, townOut, slBody, slBulk, creatureOut
```

## Test link uploaded (temporary)

```
/opt/hatch/bin/remote-storage upload-file --path ~/workspace/hold-none-work/chimera/chimera-test-build.html
  ok: true, bytes: 14144, content_type: application/octet-stream
  url: https://muse.ai/files/1410076598863301/948946534702596/x5ay0z4j4psbjku1eeoa90fb/chimera-test-build.html
  expires_at: 2026-11-05T02:29:13+00:00
  Anyone with the link can open it until it expires. It is a test link,
  not a public release. For a permanent link, the parent serves
  chimera-test-build.html from the private repo.
```

## Tools-job tests re-confirmed as the base (not re-run here, see ../tools/test-log.md)

- Tools folder: 12 pass, 0 fail, 1 skipped (Rapier node:test skip; the
  standalone Rapier script passed separately, ball rested at y=0.4999).
- HS2 existing tests: 11 pass, 0 fail.
- gltfpack 1.3: goldenthumbs 711,760 -> 171,920 bytes (75.8% smaller);
  scarlett already gltfpack-compressed (0.2% on re-run).
- glTF-Transform 4.5.1 validate on goldenthumbs: no errors, 1 warning, 1 info.

## Explicitly NOT done (do not claim otherwise)

- No GitHub push (by this subagent, by design — parent pushes to the private repo).
- No Blender 5.2 run, no Unreal Editor 5.8 run, no Lyra build packaged.
- No phone test, no camera test, no Mixamo download, no SmutBase download,
  no Aura AI session, no live browser visit, no purchase.
- No teardown file, GRE file, ROM, leaked file, or commercial game file
  was read, copied, downloaded, or included anywhere in this job.
