# PROOF — the end-to-end Vision run (NOT yet run; follow-up spec)

**Status: NOT RUN.** This file is the verbatim follow-up command for a lane
that has disk-write ability. Nothing in this PR claims this run happened.

## Why it was not run in the wiring lane

1. No Rokoko addon files on local disk and the local PP clone is a partial
   clone whose addon blobs are not local; the sandbox blocks all disk
   writes after any network I/O in a session, so neither the addon nor
   any clip could be downloaded to disk.
2. No real clip files on disk (no Vision FBX; sparse checkout lacks the
   animation sources), for the same reason.
3. MemAvailable was below the 2800 MB gate (2459 MB at wiring time;
   2301 MB at successor resume).

What the wiring lane DID deliver instead: the step-5 driver
(`retarget_vision_fbx.py`, whose operator calls mirror the proven
`tools/blender/verify_rokoko_addon.py` from PR #245 exactly), the
machine config (`rokoko.json`), this runbook (`SPEC-A.md`), and a
wiring validation (in-memory syntax check of the driver, JSON parse of
the config, operator cross-check against the vendored addon source on
main). The Blender run below is the only missing proof.

## Prerequisites for the follow-up lane

- A lane with disk-write ability: the parent/main-agent lane, or a
  Colab/Kaggle Blender run. The sandbox exec EPERM rule (no disk writes
  after network I/O in a session) must not apply.
- Repo checked out with `tools/blender/rokoko-studio-live-blender/`
  present on disk (PR #245, v1.4.4).
- A real Vision FBX: Rokoko Spec A steps 1–4 already done (Starter
  account, two ~12 s phone takes, Create Vision processing, Studio
  cleanup + Mixamo preset + FBX export). See `SPEC-A.md` steps 1–4.
- A Mixamo-rigged target character FBX (Adri deform-skeleton /
  Mixamo-named proxy — never the 727-joint control rig; Kiriko via the
  DAZ Genesis 8 bridge in `SPEC-A.md` §5).
- Blender 5.2.4 (the Spec A target; 5.2.3 exists on the wiring lane's
  disk but had nothing to run). Gate before running: MemAvailable
  ≥ 2800 MB and load1 < 12; never touch a running render driver.

## The command (verbatim)

Run from the repo root, headless:

```sh
blender --background --python docs/build-a-bitch/tools/ai-animation/rokoko/retarget_vision_fbx.py -- \
    --fbx <vision-mixamo.fbx> --target <mixamo-character.fbx> \
    --out <clip.glb> [--report <report.json>]
```

`<clip.glb>` is the PWA clip (GLB with embedded animation, source label
`RETARGETED` — or `GENERATED` if the motion came from Create
text-to-motion). Keep the Vision FBX as the repo source clip; never
commit raw video bytes to git.

## Pass criteria (what the run must print / record)

- `RETARGET-PASS` on stdout, exit code 0.
- `report.json`: `addon_enables` true, `addon_version_1_4_4` true,
  both `operator_rsl.*` checks true, `build_bone_list` FINISHED with
  ≥ 10 bone pairs, `retarget_animation` FINISHED with a target action,
  `target_action_moves` true (≥ 2 moving fcurves), `glb_exported` true
  with a non-empty GLB (sha256 + bytes recorded in the report).
- Own-eyes gate: open the GLB and confirm the character actually moves
  like the take (joint-by-joint for Kiriko; twist distribution is the
  known loss point).

## What to land after a pass

- The `<clip.glb>` (or its release-asset location — GLBs go through the
  repo's normal large-file route, not a giant git blob), the
  `<report.json>`, and a `PROOF-RUN.md` in this folder recording the
  Blender version, the two input FBX hashes, the output GLB hash, and
  the own-eyes verdict. Then update `rokoko.json` `proof.status` and
  `SPEC-A.md` ("Not yet run" → the run date + report link) in a
  follow-up PR.
