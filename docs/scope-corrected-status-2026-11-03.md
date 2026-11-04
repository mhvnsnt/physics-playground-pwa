# Scope-corrected get-all to 100% — verified status, 2026-11-03

Coordinator takeover (previous get-all / menus v5 agents closed). Nothing below claims
another agent's work as this job's own; every item was verified on disk first.

## Scope rules (Jay ~13:04, also in AGENTS.md)
- Models/characters: ONLY SmutBase and the other models already collected.
  NO characters/models from commercial games. Games are for STUDYING how they work
  only (systems, menus, animation, physics, life-sim), not for pulling characters,
  models, code files, or animations from them.
- Code template bases: FULL open-licensed bases (Godot, Lyra UE-Only skeleton,
  Ren'Py, Three.js, Jolt, etc., licence recorded per file), adapted COMPLETELY to
  Jay's universe and directions — Chimera/Lyra private mod, favorites first,
  adult/mature system numbers only, bright lighting, glass UI, live world —
  different from the other stuff, a complete start in the correct directions,
  not a commercial copy. No verbatim commercial code, no commercial
  model/animation files, no leaked material, no paid purchases, no logos /
  trademarked characters / literal dialogue reused.
- Private use only: characters may be used in this private environment,
  non-commercial, non-published, non-sold. Model files never into a public repo.

## Menus v5 — VERIFIED LANDED, not re-pushed
- Repo HEAD (read back via GitHub, 2026-11-03): ba62f2e54abdce88129448b10d852290031c1570,
  "Menus v5 2026-11-03: live real-time world + glass windows, measured rebuild, cache v43".
- Files on disk verified: ~/workspace/menus-v5-work/docs-menus-v5.md,
  lab-menus-v5-world.js, menus-v5.test.mjs — test re-run here: 40 passed, 0 failed.
- v5 fixes the measured v4 cause: every v4 window shared one absolute spot, so two
  windows overlapped 100%. v5 uses a single-active window stack (Lyra Common UI
  pattern, rebuilt), glass recipe blur 16px / saturate 160%, grid 12px gaps,
  48px touch targets, HUD 120px in two glass bars, live real-time Three.js world
  (ground, lots, buildings, trees, bright lighting — NO dark lighting unless Jay asks).
- NOT finished: headed live-browser VIDEO proof is still owed by the parent.
  v4 harness screenshots must NOT be presented as finished. Phone proof is 0%
  until a live link exists (Vercel import still unconfirmed at last check).

## Working models — verified on disk (showcase inventory, not re-inflated)
- Library count: 10 clips, 9 characters (8 AUTHORED root-bob idles, 1 RETARGETED, 1 REAL).
- With a video: Adri, Jessy 2.0, original Kiriko, Lae'zel female (CLAY excerpt only).
  Qhala: textured fixed still + fixed phone GLB, motion OWED.
- Reclassifications landed in this job: Adri demo -> zombie / Frankenstein mummy walk;
  Kiriko demo -> inhuman walk. See animation-library-work/reclassifications-2026-11-03.md.
  Both files kept, neither counts as a normal walk. Normal walks owed for both.
- Jessy arms fix owed: arms up in T-pose in motion; pose from original blend,
  phone GLB rejected for posing.
- Lae'zel motion fix owed: too still, no jiggle, arms world-locked; textured motion
  from full clip 1–501 owed (clay/textured never mixed).

## Bare-base variants — sibling job, verified status at audit time
- Jessy VERIFIED: jessy_bare.blend 28,186,428 B, 525 bones, all verts weighted,
  clothes hidden by name (shirt, Bra, Pants, Tennis), proof PNG on disk.
- Kiriko VERIFIED: kiriko_bare.blend 28,457,777 B, 624 bones, all verts weighted,
  clothes hidden (PS Panty Mesh, Mask), proof PNG on disk.
- Qhala: bare blend verified, reframe preview (Workbench only) fits the full figure;
  corrected textured Cycles reframe OWED — killed twice with OOM (exit 137) while
  sibling Blender jobs ran. Workbench preview is NOT presented as textured proof.
- Adri: bare blend VERIFIED (355,690,613 B, 727+89+57 bones, all verts weighted,
  clothes hidden by name); proof PNG OWED — Cycles render killed with OOM after
  the blend was saved. Do NOT claim an Adri bare PNG until a quiet-window render succeeds.
- Originals untouched throughout.

## Qhala complete — sibling job, in progress at audit time
- qhala_COMPLETE.blend 116 MB, qhala_profile.json (1,463-bone rig + 774-bone hidden
  metarig, original MD5 d389801a9aaacb9298822d077ffdec99, untouched), live-mini JSON
  staged (AUTHORED 144-frame motion, bright lighting, touch rules).
- Pass 2 frames directory is EMPTY at audit time, so no Qhala Pass 2 video exists yet.
  Head glTF warning and phone-eye viewer check remain open items from the fix job.

## Measurements — sibling job, partial at audit time
- Results on disk for 10 characters: Adri, Astra, Blender Studio Female, Build-A-Bod
  Female, GoldenThumbs, Jessy 2.0, Kiriko original, Lae'zel female, Scarlett, Wolf women's.
  Sample checked: Adri and Kiriko results carry mesh objects, height in metres,
  bust/waist/hip/neck landmarks — these are mesh-geometry estimates, not real-person
  medical data, and bios landing in the repo is still owed (staging dir exists).
- OWED (batch timed out / no output, rc=124 / -9): Qhala, Daldri, Conduit,
  Melanie Hazelton, Kasumi, Chun-li Summer, Wolf werewolf. Jessy was skipped in
  that batch run. None of these are guessed — they are owed after a quiet run.

## Downloaded only — files verified on disk, wiring owed
- Daldri .blend 104 MB, Conduit .rar 516 MB, Melanie .blend 340 MB, Kasumi .blend 335 MB,
  Chun-li Summer .rar 460 MB (Summer only), Lae'zel FUTA .zip 438 MB (female stays default).
  None extracted/wired by this job; chains owed in the order above, favorites first.

## Toys, environments, physics — verified, not duplicated
- Toybox: 1 of 14 downloaded — AnalHook_V1.0.0.blend, 194 KB on disk,
  SHA-256 38f27048f4e3e9aaeeed1df0bd19290ef4dd1f5e512888341dd92a9e2d64881f,
  creator crute, CC BY-SA 4.0. Remaining 13 queued ONE AT A TIME via parent browser
  task only (this subagent cannot run a live browser) — do not claim them downloaded.
- Environments: none on disk as finished environments (town lot GLB from v4 is a local
  source asset, not a wired in-app scene; C4D conversion lane still owed).
- Physics rugged test (Kiriko + AnalHook): work dir lane12-physics-rugged-test exists
  with Kiriko/hook inspection scripts and results.json; no verified test video was
  found at audit time — test video owed, not claimed.
- Games research catalog: DONE by a prior job (43 items, 3 open patterns + Three.js
  already used, 39 research-only) at ~/workspace/nsfw-games-research/catalog.md —
  used here as STUDY material only, not duplicated.

## Blockers — plain, not faked
1. Vercel live link: unconfirmed. No production URL may be claimed until a deployment
   is verified loading. Phone proof for every lane is 0% until then.
2. Headed live-browser VIDEO proof for menus v5 live world: owed by parent.
3. OOM on 7.7 GB VM: Adri bare PNG, Qhala corrected reframe, and several measurement
   runs need a quiet memory window (no parallel Blender jobs).
4. Toybox files 2–14, environments, and all downloaded-only model chains need
   parent browser downloads / sibling Blender runs respectively — this coordinator
   job cannot do live-browser work and does not claim them.
5. NO character has a full animation set yet. Kiriko (3 items) is the fullest;
   Lae'zel's 1 REAL clip is an excerpt only.

## What this job actually landed in this run
- Walk reclassifications (Adri zombie, Kiriko inhuman) — verified files, count unchanged.
- This status doc, staged for parent push (text only, no model binaries).
- Menus v5 landing VERIFIED (HEAD ba62f2e, cache v43) — no duplicate push made.
