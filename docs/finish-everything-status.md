# Finish Everything — Status (Physique Lab)
Date: 2026-11-02. Repo: mhvnsnt/physics-playground-pwa, main after bbd4579 (gesture demo), d3da2d (fullstack doc), 074a91e (physics catalog), and 2487206 (stub audit + Unreal/Aura plan, landed by parent — NOT by this run).
Rule used throughout: a thing is DONE only if it was run and measured. A plan, a list, or a still picture is NOT done. Paid/closed game code and models are patterns only, never copied. Blocked sign-ins are reported, never bypassed. No push was made by this subagent — files below are listed to land, with proposed repo paths.

## How far to 100%? Honest answer first
- **Docs / plans landed or ready: high.** Gesture demo, fullstack doc, physics catalog, stub audit (28 items), Unreal/Aura plan are in the repo or ready.
- **Code that actually runs on this machine: partial, and this run added real pieces** (see below).
- **Real models in the app: NOT 100%.** The repo already has 8 GLBs (Scarlett, Madelyn, Pond, Ryusan, Tobi, Menajerii, Megami, Chatur — audit correction: the earlier HTML deploy check was a deploy problem, not repo absence). NO new SmutBase model (Adri, Kiriko, Qhala, Videl, Da'ree, Nico, Amethyst, etc.) is in the repo yet. Batch 3 fresh retry FAILED 2026-11-02 17:00 CST (Videl + Da'ree CDN timeouts, other 8 not attempted) — that is a download blocker, not a code blocker.
- **Unreal editor / Aura: 0% run.** Engine source fork mhvnsnt/UnrealEngine (release branch) exists outside this repo. No .uproject, no Aura output, no Unreal editor run here. Aura has NO Linux installer (Windows/macOS only).
- **Phone test / headset test: 0%.** This Linux VM has no touchscreen, gyro, or headset. Every gesture/viewer claim below still needs Jay's Android phone.

## Lane 1 — Real model intake machine
Status: **IN PROGRESS — code run, first real model measured, NOT finished**
- DONE in this run: `finish-everything/intake/intake_check.py` (GLB magic/version, JSON chunk, meshes/primitives/nodes/skins/animations/images, phone-budget flag, explicit NOT_CHECKED_YET list) + `finish-everything/blender/inspect_export.py` (Blender headless inspect + GLB export).
- DONE in this run, REAL model measured: Astra (foxxo7D, SmutBase .blend 14 MB, local file only, NOT landed to repo) via Blender 5.2.0 LTS:
  - Main armature `Armature_Astra`: 1,099 bones; total armatures 1,413 bones (incl. metarig 299 + weapon rig 15).
  - Body mesh `Astra`: 16,188 verts / 32,314 tris, 6 materials. Full file: 54,379 verts / 86,900 tris.
  - Exported GLB: 17 MB, 23 meshes, 32 primitives, 1,759 nodes, 3 skins, 0 animations, 1 image entry. GLB valid: yes. Has animation: NO — so a moving test needs a Western Heart / Mixamo clip retargeted next, not claimed here.
  - Phone budget (≤50k tris): full file OVER budget (86,900). Body mesh alone is UNDER (32,314). Phone version (decimate 0.5, WGT widgets + weapon excluded) was attempted in this run and did NOT finish: the Blender decimate export ran >5 minutes on the 1,400-bone Rigify file and was stopped, no phone GLB was verified on disk. Do NOT claim a phone GLB exists. The honest phone path is body-mesh-only (32,314 tris, under budget) plus hair/clothing selected, NOT the full 86,900-tri file — that export must be re-run with WGT/widget objects deleted first, not just deselected.
- NOT DONE: bare-base human review, rig/weight quality, licence re-check for Astra, phone GLB verification, bone map applied to Astra, profile measured, moving scene test, Jay preview confirmation.
- Land list (when verified): `finish-everything/blender/inspect_export.py` → `tools/blender5/inspect_export.py` (new file, no overwrite); `finish-everything/intake/intake_check.py` → `tools/intake_check.py`. Do NOT land Astra .blend/.glb from this run until Jay confirms the landing path for model files.
- Next step: finish phone GLB, run intake_check on it, then retarget one Western Heart move to Astra and record a moving test.

## Lane 2 — Blender + MPFB / Rigify / Wiggle 2, one own-built character
Status: **IN PROGRESS — Blender run, base measured, NOT rigged, NOT jiggle-tested**
- DONE in this run: Blender 5.2.0 LTS verified (`blender --version` on this VM). GoldenThumbs Feminine Humanoid base mesh (local, CC0) inspected + exported: `Character` mesh 623 verts / 1,218 tris, 0 materials, **0 bones — base mesh only, NOT rigged**. GLB 915 KB.
- BLOCKED / NOT DONE: MPFB addon itself is NOT local (only MPFB system-assets zip 268 MB is local; the addon + its Blender 5.2 compatibility were NOT verified in this run — do not claim MPFB ran). Rigify meta-rig generation on the GoldenThumbs base, Wiggle 2 chain setup (blend-physics-playground recipe: stiffness 800→60, damping 3.0→0.4 root→tip), and any measured jiggle test are all NOT DONE.
- Next step: install MPFB addon version-checked for Blender 5.2 (or a Blender 4.x build if MPFB requires it), generate one Rigify rig on the GoldenThumbs base, add ONE jiggle chain, measure pendulum/free-decay, and only then call that character wired.

## Lane 3 — Video viewer / watcher (continuous, not stills)
Status: **IN PROGRESS — viewer core written + syntax-checked, NOT phone-tested, watcher code NOT in repo**
- DONE in this run: `finish-everything/video-viewer/video-viewer-lab.html` — local-device video only (never uploaded), `<video>` + `requestVideoFrameCallback` (one callback per presented frame, in order, re-registered inside), downscaled frame-to-frame motion signal, live graph, export to `physique-lab.physics-notes/1` JSON. JS syntax checked with `node --check`: PASS. rAF fallback is labelled as display-refresh only, not per-video-frame.
- NOT DONE: pose/body-part tracking (needs MediaPipe), profile-patch preview (observed vs current, user-confirm only), IndexedDB save, phone test, and the watcher/downloader code itself (yt-dlp/ffmpeg wrapper) — audit items 17–18 remain 0% in-repo. No video was downloaded and no motion data was measured from the Facebook reel — do not claim it.
- Land list: `finish-everything/video-viewer/video-viewer-lab.html` → `lab/video-viewer-lab.html` (new file, standalone; merging into Lab.order + sw.js bump is a separate step, with the viewer labelled as motion-signal-only until pose tracking lands).
- Next step: phone test with a clip Jay owns, then wire MediaPipe pose tracking and the profile-patch preview.

## Lane 4 — Life-sim wiring (WIRING-ORDER.md)
Status: **IN PROGRESS — Step 2 core run + tested, everything else PLAN ONLY**
- DONE in this run: `finish-everything/life-sim/clock-needs.js` + test — clock, 4 schedule blocks (morning/midday/evening/night), 5 needs 0–100 clamped, decay per hour, critical-need (<25) overrides schedule, otherwise schedule wins. Test output: `clock-needs: ALL TESTS PASSED — full-day walk, clamp, schedule vs critical-need override` (node, 24-hour walk, clamp, override). This is the web-lab version, NOT the Unreal town.
- NOT DONE: Step 0 private folder/.gitignore in-repo (patch ready, see Patches), Step 1 first screen, Step 3 Smart Objects, Step 4 Yarn Spinner talk, Step 5 relationships/mood/face, Step 6 save/load, Step 7 character maker, Step 8 houses/town. All of those still need Unreal/Blender or are plan-only in `life-sim-wireup/`.
- Land list: `finish-everything/life-sim/clock-needs.js` + test → `local/life-sim/clock-needs.js` (proposed, unserved folder; do NOT put in served `lab/` until it is wired to a screen).
- Next step: build the first screen (Step 1) around this clock/needs core — New Town / Load Town / test room, no dead buttons — then Smart Object chair (Step 3, one chair first).

## Lane 5 — Unreal lane prep (no Windows editor)
Status: **IN PROGRESS — prep data done, Unreal editor run: NOT DONE**
- DONE in this run: `finish-everything/unreal/ik-retarget-map.json` (schema `physique-lab.unreal-ik-retarget/1`) — 21 standard jobs mapped VRM 1.0 ↔ Mixamo ↔ Unreal Manny/Quinn, plus 11 extra chains (tail, ears, hair, breast, butt, thigh, belly) flagged as hand-map-per-character, NOT forced onto Manny bones. Jiggle chains, PWA defaults, and the cross-engine lock rule (same impulse matches in two engines within frequency ±20%, amplitude ±25%, settle ±30%) are in the file.
- NOT DONE: no .uproject, no IK Rig / IK Retargeter asset created in Unreal Editor, no Chaos physics test, no Aura output. Aura: signed in, never used, no Linux installer. Engine source: mhvnsnt/UnrealEngine fork, release branch, separate repo — NOT a game project.
- Land list: `finish-everything/unreal/ik-retarget-map.json` → `docs/unreal-ik-retarget-map.json` (data only, clearly marked PREP ONLY).
- Next step (needs Jay): name the game .uproject (engine fork ≠ game project) + confirm a Windows machine for Aura/Unreal install. On Linux, the next prep step is a source-build attempt from the fork (Setup.sh, 18+ GiB binaries) — NOT started here, disk 147 GB free, RAM 7.7 GB tight.

## Lane 6 — Props / environments intake (65 props / 10 environments listed)
Status: **BLOCKED — no prop/environment file downloaded or wired in this run**
- Verified in this run: 3 starter OBJ placeholders in `free-makeown-starter-kit/` are geometry only — rounded-handle 192 verts/320 faces, bat-shape 224/384, wand-shape 224/384. They are NOT finished props, NOT rigged, NOT physics-tested. Do not wire them as finished props.
- All listed props (30 SmutBase adult props + 20 new anal/rectal props + first 15 props = 65 listed, overlap not fully deduped) and all 10 SmutBase environments: NOT DOWNLOADED in this run, NOT WIRED. SmutBase download clicks were never verified in earlier checks; test a small file first, no sign-in/age bypass.
- Land list: none for props/environments yet — a manifest only, no files to land.
- Next step: download the 5 easiest make-own practice props first (Simple Dildo/Vibrator, Hitachi Wand, dildo bat, Just Handcuffs, Rigged IK/FK Dildo), one at a time, through the full intake checklist (file → phone version → collision capsule/sphere → profile → scene test → Jay confirm).

## Patches ready to land (audit items, NOT applied by this subagent)
- `finish-everything/patches/root-README.md` → `README.md` (audit 1, new file)
- `finish-everything/patches/gitignore` → `.gitignore` (audit 25, MUST land before any further model/video landing)
- `finish-everything/patches/README-and-gitignore-and-sw.patch.md` → instructions for sw.js v18→v19 + gesture demo in precache (audit 23, bump ONLY with the asset change) and a gesture-demo entry point in index.html (audit 2, keep stand-in banner).
- Full audit: `~/workspace/physique-lab-stub-audit.md` (28 items, already landed by parent as docs/physique-lab-stub-audit.md, commit 2487206). This run does NOT re-claim that audit as its own work.

## What still needs Jay (in order)
1. Phone test: gesture demo + video viewer on his Android phone (drag/pinch/tap/double-tap/long-press/swipe/flick, gyro, WebXR status).
2. Unreal game project name: engine fork mhvnsnt/UnrealEngine ≠ game .uproject — name the game project, or say "create a fresh UE project".
3. Windows machine for Aura/Unreal: Aura 1.2.4 is Windows/macOS only, no Linux installer found.
4. Sign-ins (blocked, never bypassed): Sketchfab, TeraBox (share 2 = Wolf zip, Google sign-in just sent by parent), Daz, BlendSwap.
5. Model download retry: Videl first, single-file, after CDN clears (batch 3 retry failed 2026-11-02 17:00 CST).
6. Confirm landing paths for model files + the 4 fullstack stubs (local/fullstack/, NOT RUN) — docs/code landing is ready, model landing is not decided here.
