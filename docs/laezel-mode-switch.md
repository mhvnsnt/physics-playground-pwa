# Lae'zel mode switch — Female (default) / Futa (switchable)

Jay order 2026-11-03 ~09:57 CST. This overturns the earlier held-only default:
Lae'zel is female by default, with an option to switch to futa mode.
System labels only in this doc and in code: mode `female` / `futa`. No graphic detail.

## What is wired

- Default on load: **Female**, always. Female file is on disk and already wired:
  Laezel.zip 340.65 MB, Lae'zel.blend 675,653,991 B, BG3 Female Rig 417 bones
  (418 joints in phone GLB), 48 actions, real clip frames 1-501, profile live
  defaults jiggle 60 / 1.4 / -9.8, XPBD 12 / 0.12 / 0.8.
- Switch: a clear Female / Futa toggle in the Lae'zel Modes lab, and the same
  toggle is meant for Character Select / Live Menu (same `LaezelModes` module,
  same storage key). Switching swaps the model file that is loaded.
- Revert: tapping Female always restores the female file, rig, and clip.
- Saved choice: device only, localStorage `physique-lab.laezel-mode/1`.
  Nothing about the choice is shared or pushed to the repo.

## Futa mode — honest status at build time

- Futa file is **NOT on disk** at build time. Searched the whole workspace
  (browser_downloads sessions, real-model-demo-v2, fullbody-demos, live-menu
  demo, missing-favorites-work): no `Laezel_FUTA.zip`, no `Lae'zel FUTA.blend`.
- Source (verbatim, same SmutBase page as female):
  https://smutba.se/project/d441579f-a611-42d9-bfa8-40f50984387d/
  Creator MuscleWomanEnjoyer, licence CC BY-NC-ND 4.0,
  file Laezel_FUTA.zip 437.31 MB, contents Lae'zel FUTA.blend.
- Until that file is downloaded and verified, the toggle **stays on Female**
  when Futa is tapped, and says so plainly ("futa-not-on-disk"). It never
  substitutes the female mesh, another character, or a generic model as futa.
- When the FUTA file arrives, the chain is, one step at a time:
  1. Verify size on disk (expect 437.31 MB) and archive integrity.
  2. Load the FUTA blend as-is (no-regeneration rule). Do NOT overwrite
     the female file. Keep female and futa files separate.
  3. Measure the FUTA rig: bone count, 21-job bone map, actions, clip range.
     Do NOT assume it matches the female rig. If it differs, record the diff.
  4. Measure FUTA jiggle chains from the FUTA file. Do NOT copy female chains.
  5. Build a device-only FUTA phone GLB, textured (not clay as textured).
  6. Textured Pass 1 (T-pose first showcase only, hair/texture/eyes on),
     then motion Pass 2 (REAL clip if the bone map matches, otherwise
     AUTHORED idle) — shown in chat, honestly labelled.
  7. Only then does `futaAvailable` become true and the toggle apply futa.
  8. Clip carry-over rule: same pose/clip only where bones match;
     otherwise AUTHORED idle, labelled as such.

## Files in this push

- `lab/lab-laezel-modes.js` — switch module + Lae'zel Modes lab panel.
  `node --check` pass; logic tests 10/10 pass (see lab file test).
- `content/profiles/laezel-modes.json` — mode record, schema
  `physique-lab.laezel-modes/1`, JSON-validated.
- `docs/laezel-mode-switch.md` — this doc.

## Browser download step (for parent, sequential, NOT parallel)

Kasumi is currently downloading in the parent browser task. Do NOT start
this download in parallel with it. After Kasumi finishes, one file at a time:

1. Open https://smutba.se/project/d441579f-a611-42d9-bfa8-40f50984387d/
2. Download the second file listed on that page: Laezel_FUTA.zip, 437.31 MB
   (the female Laezel.zip 340.65 MB is already on disk — do not re-download it).
3. Save to `~/workspace/laezel-futa-work/` on the VM.
4. Confirm byte size matches 437.31 MB, then run steps 1-8 above.

## What remains not done

1. FUTA download itself (browser step above, sequential after Kasumi).
2. FUTA rig/bone-map measurement, FUTA phone GLB, FUTA textured Pass 1
   and motion Pass 2 — all blocked on step 1, none claimed here.
3. Live-browser / real-phone tap test of the toggle — headless logic tests
   only in this job; live check is parent-side.
4. Private use only: model files local/device-only, never into a public repo.
   This push is text/code/docs only.
