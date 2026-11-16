# Chimera pull-in list — 19 items, wired or honestly gapped

Plain simple language. Free/open only. No purchase, no commercial game
file, no repack build, no model file in this list. "Wired" below means
what is actually in this folder and tested; "gap" means the exact step
still owed, on the exact machine it needs. A gap is not a failure to
hide — it is the next step, named.

Commit IDs: this subagent does NOT push to GitHub. After the parent
pushes, the parent fills in the commit ID for each row in the last
column. Until then every row reads `PENDING (parent push)`.

## The list

| # | Item | Free / licence status (as verified) | Wiring in this folder | Status | Commit ID |
|---|---|---|---|---|---|
| 1 | MediaPipe Pose / Face (Tasks Vision) | Apache-2.0 (search-verified this job; PoseLandmarker: 33 landmarks) | `code/capture-chain.js` (33-landmark map, low-visibility drop-out) + `code/mocap.js` (validate-before-retarget). Earlier: `tools/mediapipe-pose-map.js` import-tested | WIRED (map + validate). GAP: camera loop, WASM download, phone camera — needs a real browser + phone | PENDING (parent push) |
| 2 | WebXR (browser standard, via three.js) | Web standard, no licence to buy; three.js is MIT (search-verified) | `code/vr-presence.js` (detect → flat fallback, comfort defaults, stop-always) + `templates/vr-presence-template.json` + build demo check button | WIRED (state machine + real browser check in the build). GAP: immersive session — needs a WebXR browser + headset/phone | PENDING (parent push) |
| 3 | OpenXR (Khronos native standard) | Royalty-free open standard, Apache-2.0 (search-verified) | `code/openxr-profile.json` (actions, bindings, comfort, Editor steps) | TEMPLATE ONLY. GAP: Editor machine + headset runtime — no OpenXR session claimed | PENDING (parent push) |
| 4 | Live Link Face (Epic, iOS) | Free app (App Store price 0, search-verified); needs iPhone 12+ + Windows PC + Unreal | `code/livelink-face.js` (0–1 validation, common ARKit blendshapes → Physique Lab morphs) | DATA SHAPE WIRED. GAP: real stream — needs iPhone + Windows Editor on one network | PENDING (parent push) |
| 5 | Yarn Spinner (dialogue) | MIT, free, attribution in docs/credits required (search-verified) | `code/yarn-dialogue.js` (title nodes, lines, choices, set/jump/if; runner never touches needs) | WIRED (pattern runner). GAP: full runtime (markup, functions, line IDs) — later Unreal/Unity step; team-lifesim keeps Yarn only, no Ink | PENDING (parent push) |
| 6 | Unreal Smart Objects + StateTree | Part of Unreal (UE-Only Content rules apply to Lyra content, not to this pattern) | `code/smart-slots.js` (find/claim/use/release, tag filter, always-release) | PATTERN WIRED (phone-lab version). GAP: SmartObjectComponent + StateTree task pass in the Editor | PENDING (parent push) |
| 7 | Rapier JS (physics) | Apache-2.0 (search-verified) | `code/rapier-adapter.js` (real drop test when installed; honest unavailable when not) | WIRED + REALLY TESTED: ball rested at 0.4999 (expected 0.5) with @dimforge/rapier3d-compat 0.21.0 installed into /tmp for the test. GAP: bundle it into the PWA build (install step, not a code gap) | PENDING (parent push) |
| 8 | Mixamo (Adobe) | Free with an Adobe ID, no Creative Cloud subscription; characters + animations royalty-free for personal/commercial/non-profit projects (FAQ, search-verified). Humanoids only | `code/mixamo-map.js` (Mixamo + Manny → universal, 21 core bones; jiggle chains excluded by design) | MAP WIRED. GAP: clips — needs Jay's Adobe sign-in, hand-picked clips, licence re-read at download. No clip downloaded here | PENDING (parent push) |
| 9 | glTF tools: glTF-Transform + gltfpack + Khronos validator | glTF-Transform / meshoptimizer / validator are open Khronos-ecosystem tools (see tools/tools-wiring.md: CLI 4.5.1, gltfpack 1.3, validator library tested there) | `code/gltf-check.js` (real GLB header check, shrink + validate command builders, Meshopt/KTX2 loader note) | WIRED + REALLY TESTED: goldenthumbs_phone.glb header — glTF v2, declared 711760 = actual 711760. GAP: run shrink/validate on each new export (per-model step) | PENDING (parent push) |
| 10 | Rigify (Blender) + Wiggle 2 | Rigify ships with Blender (GPL ecosystem); Wiggle 2 compatibility with Blender 5.2 NOT verified here (see tools gap) | `code/blender/rigify-wiggle-check.py` (--selftest: chain table + clamped profile numbers) | TABLE WIRED, selftest passes. GAP: Blender 5.2 run — Rigify Generate + Wiggle 2 properties on a real rig | PENDING (parent push) |
| 11 | Diffeomorphic (DAZ → Blender, MHX/Rigify) | Add-on is open; DAZ CONTENT is skipped until Jay proves ownership item by item — the add-on licence is not a content licence | `code/blender/diffeomorphic-mhx-check.py` (--selftest: MHX name table, 100% on a full list) | TABLE WIRED, selftest passes. GAP: add-on install + import + table confirmed against the real add-on version; DAZ content gap stands separately | PENDING (parent push) |
| 12 | MeasureIt (Blender, bundled) | GPL, bundled with Blender (Blender Manual, search-verified) | `code/blender/measureit-profile.py` (--selftest: point-distance + proportion-ratio math) | MATH WIRED, selftest passes. GAP: enable MeasureIt in Blender, add the same segments in the viewport, compare numbers | PENDING (parent push) |
| 13 | FAISS (vector search library) | MIT (search-verified) | `code/vector-store.js` (cosine search, payload filter — same interface shape as a FAISS index) | PATTERN WIRED (local store). GAP: swap in real FAISS when the look library grows past hand-search size; no server needed for FAISS itself | PENDING (parent push) |
| 14 | Qdrant (vector database) | Apache-2.0 (search-verified); self-hosted software is free, managed cloud is a separate paid option and is NOT used here | `code/vector-store.js` (`qdrantCollection()` builder: Cosine, size, payload-filter note) | CONFIG WIRED. GAP: run a self-hosted Qdrant collection and point search() at it — only if the local store stops being enough | PENDING (parent push) |
| 15 | PureRef (reference canvas) | Freemium, closed-source proprietary (search-verified) — NOT open, so it is used as a workflow pattern only, never as bundled code | `code/look-board.js` + `templates/look-board-template.json` (board entries: proportion notes + tags, no image bytes) | PATTERN WIRED. GAP: none in code — Jay keeps using his own PureRef board beside the app if he wants one; Chimera never reads a .pur file | PENDING (parent push) |
| 16 | BeeRef (reference canvas) | Free, open-source, GPL-3.0 (search-verified) | Same `code/look-board.js` board shape (a BeeRef-style canvas holds entries + notes; Chimera's board holds the same entry shape as numbers) | PATTERN WIRED. GAP: none in code — BeeRef is the free canvas Jay can use beside the app; Chimera never reads a .bee file | PENDING (parent push) |
| 17 | BepInEx / KKAPI / Sideloader patterns | Patterns from the HS2/Koikatsu modding scene (not code pulled from those projects) | `code/modding-adapter.js` (manifest gate, loadAfter order, safe-failure plugin run, overlay conflict report) built on `hs2-modding/` | WIRED (original code). GAP: zip unpacking on the phone (listed, not unpacked, in this version) | PENDING (parent push) |
| 18 | KKManager patterns | Pattern from the same scene (scan/list/version/report, never download) | `code/modding-adapter.js` (`scanMods`, `checkUpdates` — report only) | WIRED (original code). GAP: update install as a separate, user-confirmed step from a source Jay approves | PENDING (parent push) |
| 19 | Free mocap (Mixamo / CC0 / Jay's own clips) + scrcpy / ADB (phone mirror) | Mocap: licence read per clip at download (Mixamo royalty-free per row 8; CC0 per its own page; Jay's own = his). scrcpy: free, open-source, Apache-2.0, no root (search-verified) | Mocap: `code/mocap.js` (validate-before-retarget, template from keys). scrcpy/ADB: `code/scripts/adb-check.sh` (reports tool presence, never claims a device) | MOCAP WIRED (validate + template). SCRCPY GAP, plainly: on this VM `adb` = NOT-FOUND, `scrcpy` = NOT-FOUND, no device. Full mirror needs a real Android phone + USB debugging + Allow tap, on another machine | PENDING (parent push) |
| — | Unreal IK Retargeter (counted inside rows 8 + 6, not a separate paid item) | Part of Unreal Editor | `code/mixamo-map.js` chains + `../tools/unreal/ik-retarget-map.json` (Manny chains: pelvis/spine/head/arms/legs) | MAP WIRED. GAP: create the IK Rig + Retargeter assets in the Editor, set the retarget pose by eye, batch-retarget | PENDING (parent push) |

Count check: 19 numbered rows + the IK Retargeter row folded into rows 8/6
= 20 named items in the task list, within the 10–20 range. No row above
is a purchase, and no row above bundles a commercial game file.

## Wiring status summary (one line each, no softening)

- Tested in Node here, passing: maker physics, groups, VR fallback,
  Yarn runner, Smart slots, Mixamo map, GLB header, vector store, look
  board, modding adapter, mocap validate, Live Link Face data, day
  replay, capture map, KO capture, companion care, biomech profile,
  motion notes, creator presets — 15 tests, 0 failures, plus 3 Blender
  selftests passing (tables/math only).
- Really tested outside Node here: Rapier drop (0.4999 vs 0.5 expected)
  and the real goldenthumbs_phone.glb header (711760 bytes, matching).
- Honestly NOT tested here: Unreal Editor anything (IK Retargeter
  assets, Smart Objects in the Editor, OpenXR session, Live Link Face
  stream), Blender anything (Rigify Generate, Wiggle 2, Diffeomorphic
  import, MeasureIt viewport), WebXR immersive session, phone camera
  (MediaPipe loop), Mixamo downloads, scrcpy mirror. Each has its gap
  row above with the machine it needs.
- Never done, by design: no download of a game, repack, ROM, leaked
  file, Discord-gated file, or model file; no purchase; no sign-in
  chased (Adobe, Steam, Discord, Epic).

## After the parent pushes (parent to fill in)

1. Push `mix-plan/` to the PRIVATE repo only, never a public repo, and
   never with model files added.
2. Fill in the Commit ID column above from the push.
3. Run the parent verification: `node --test code/chimera-mix.test.js`
   from `mix-plan/code/`, the three Blender selftests, and
   `sh code/scripts/adb-check.sh` on the mirroring machine.
4. Serve `build/` statically for a permanent deployable link (the
   Muse file link below expires — see the test log).
