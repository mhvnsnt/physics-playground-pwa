# Five other open things — v2 status (2026-11-02)
Plain-language summary first: 2 of the 5 are now as wired as they can honestly be without Jay's phone, his video, or an Android toolchain; 2 are measurably better but still blocked on one named thing each; 1 (video) is finished except the one step that only Jay can supply. Nothing here is claimed 100% end-to-end, because a phone test, a real-person pose, and an Android APK were not run — and no fake version of any of those is included.

No repo push was made in this job. Everything below is workspace-only. No model file was put in a public repo. No paid/closed code or asset was copied. Vital.sandbox is pattern only.

## 1. Godot 4 + Vital.sandbox pattern — PARTIAL (much better, Android still blocked)
- DONE this job:
  - Godot 4.5 editor downloaded and verified: 4.5.stable.official.876b29033.
  - --check-only passes for character_controller.gd and bone_map.gd.
  - EDITOR RUN WITH A REAL MODEL: astra.glb (26,905,712 bytes, the local real-model-demo export) imported headless with --editor --import — "Import Scene (104 steps)" DONE, exit 0.
  - In-scene check: nodes 24, meshes 21, skeletons 1, bones 1,099.
  - REAL BUG FOUND AND FIXED: v1 bone_map.gd mapped only 1 job on Astra ("head") because it only knew VRM/Mixamo/Manny-Quinn names. bone_map_v2.gd adds Rigify aliases (spine_fk, thigh_fk.L, breast/Butt followers excluded from canonical jobs, etc.) plus a right_eye job v1 was missing — now 23 jobs map on Astra, including every canonical job. Extra chains (breast, butt, thigh, belly, hair, tail) stay hand-mapped per character type.
  - Android export ATTEMPTED (export_presets.cfg written, --export-release run).
- BLOCKED — Android APK, no APK produced. Exact editor errors:
  1. No export template at ~/.local/share/godot/export_templates/4.5.stable/android_debug.apk or android_release.apk
  2. Debug keystore not configured (Editor Settings nor preset)
  3. A valid Java SDK path is required in Editor Settings
  4. Invalid Android SDK path: missing platform-tools (adb) and build-tools (apksigner)
  Fix order: install Android SDK + Java SDK, generate a debug keystore, download Godot 4.5 export templates, re-run. A release APK additionally needs Jay's release keystore — never invent one.
- NOT DONE: GDExtension build (g++ present, scons NOT installed, godot-cpp NOT local; the lane does not need a GDExtension to run, so building one would be new code, not wiring); rendered Godot scene on a device (headless only, no GPU render here); phone FPS test; solver-match test against the PWA Verlet rope (Godot jiggle is a spring approximation, NOT a solver match).
- Files: five-other-v2/godot/bone_map_v2.gd, five-other-v2/godot/godot-v2-log.md, five-other-v2/godot/project/ (editor-imported project copy, astra.glb + check_astra.gd + export_presets.cfg). Godot binary kept in five-other-v2/godot-bin/ (re-downloadable, ~130 MB, do NOT land a binary in a repo).

## 2. Khronos glTF ecosystem — PARTIAL (render-proven, but phone-candidate only)
- DONE this job:
  - RENDERED PWA LOAD TEST in a real browser: Chrome for Testing 141.0.7390.122 (downloaded this job), SwiftShader software WebGL, Three.js 0.160 vendored locally (CDN was blocked inside the test Chrome, so the test page no longer depends on a CDN).
  - Result: astra-meshopt.glb LOADED, rendered 2 frames. Rendered counts: meshes 29, tris 76,005, verts 45,000, skins 29, animations 0, textures 0, drawCalls 31, error null.
  - Validator (re-checked v1 report): 0 errors, 0 warnings, 5 infos; 75,785 tris, 44,832 verts, 28 draw calls, hasTextures false, animationCount 0. Rendered-vs-validator tri difference (76,005 vs 75,785) is a counting/triangulation difference, not a failure.
  - Screenshot proof: five-other-v2/gltf/meshopt-load.png — the figure renders (clay, no textures; camera framing is wide, the figure is small in frame, but load + render are proven).
  - Draco: still NOT the route (v1 libdraco.so.9 failure, not retried). Meshopt is the working route, now render-proven.
- DECISION: phone candidate ONLY, NOT a replacement. Meshopt Astra is 75,785–76,005 tris, ~52% OVER the 50,000-tri hero phone limit. File size (4.9 MB) is fine; textures 0 (Astra texture pack still missing, so it renders clay). The honest phone path for Astra remains body-mesh-only (32,314 tris, v1), which still needs its own render test.
- BLOCKED — landing: licence review NOT done. Re-read the SmutBase Astra page licence and confirm a compressed/slightly simplified Meshopt derivative is within private-use scope before any landing. Until then the Meshopt file stays workspace-only.
- Files: five-other-v2/gltf/meshopt-load-test.html, five-other-v2/gltf/meshopt-load-out.json, five-other-v2/gltf/meshopt-load.png, five-other-v2/gltf/gltf-v2-log.md, five-other-v2/gltf/vendor/three/ (vendored Three.js 0.160).

## 3. Rapier + XPBD solver contract — DONE (standalone + lab integration, served merge still owed)
- DONE this job:
  - v1 Node tests re-run: ALL PASS (jiggle maxTipX 0.843, settles step 67; softbody volume loss 0.000, no NaN).
  - New lab integration file: five-other-v2/rapier/rapier-lab-integration.js — follows the real PWA lab claim rule (onPointerDown returns true ONLY within 42 px of a jiggle-chain dot, so OrbitControls keeps rotate/pinch/pan everywhere else).
  - Integration tests: ALL PASS — tap on breast dot claims + selects breast; tap on butt dot claims + selects butt; tap away does NOT claim; tap 43 px from a dot does NOT claim (radius is 42); poke moves the selected chain tip (0 -> 0.316); integrated chain settles within 10 s (step 23); all tips finite.
  - Real-model plug-in test (data level): parsed astra.glb JSON directly — 1,121 nodes, 21 meshes, 1 skin, 1,099 joints, 0 animations. breast.L/R and Butt.L/R all exist AND are skinned joints (2/2, 2/2). This proves bone lookup for the jiggle chains; it is NOT yet bone-driven motion in a rendered scene — that step needs the served lab merge + a browser run.
  - v2 fix: rapier-xpbd.js export is now browser-safe (v1 threw on `module` in a browser); Node behaviour unchanged.
- STILL OWED (not faked): merge into the served lab's lab.js. The served lab was NOT cloned locally in this job (only workspace labs were available), so the integration file is workspace-only and must be merged with Jay's confirmation, then tested on a phone. Do NOT copy it into served folders silently.
- Files: five-other-v2/rapier/rapier-xpbd.js, five-other-v2/rapier/rapier-lab-integration.js, five-other-v2/rapier/rapier-lab-integration.test.js, five-other-v2/rapier/real-model-plugin-test.log.

## 4. ffmpeg + yt-dlp + MediaPipe video pipeline — DONE except the real-person step (BLOCKED on Jay)
- DONE this job (rebuilt from scratch, same results as v1 — reproducible, not a one-off):
  - ffmpeg 8.1.2: synthetic video re-verified, 60 fps, 2 s, 120 frames extracted in order.
  - Fresh venv (five-other-v2/video/venv, mediapipe 1.2.0 + opencv-python-headless + numpy). One missing system library fixed: libEGL.so.1 (apt: libegl1, libgl1, libglib2.0-0).
  - pose_pipeline.py re-run: frames 120, frames_with_pose 0, motion_max 1.827, motion_first 0.0 — EXACTLY matching v1. Astra still check: 0 landmarks. Output: five-other-v2/video/physics-notes.json (schema physique-lab.physics-notes/1).
  - yt-dlp 2026.10.26: version check only. No gated download attempted, no video downloaded here.
- BLOCKED, plainly: a real-person pose has NEVER been verified. Synthetic video and clay Astra stills both correctly give 0 poses — there is no person in them. That stays 0 until Jay sends a real-person input. Do NOT fake a pose detection, do NOT use a gated download to get one.
- Exactly what Jay needs to send (one of these): (1) a video file of a real person moving, sent as a file (his own phone recording is fine); (2) a clear full-body photo of a real person, facing the camera; or (3) a public, non-gated video link (no login, no share-password, no "cannot parse data" gate). Then the same pipeline runs unchanged: frames in order -> 33 pose landmarks -> physics-notes/1 -> reaction timing.
- Files: five-other-v2/video/pose_pipeline.py, five-other-v2/video/physics-notes.json, five-other-v2/video/video-v2-log.md. Venv is ~610 MB and re-installable — it can be deleted to save disk and rebuilt from the log.

## 5. Save/load + test harness — DONE (standalone + real-browser IndexedDB)
- DONE this job:
  - Node tests re-run: save/load round-trip PASS (2 characters, active kiriko), invalid roster rejected PASS (hunger 150), ALL SAVE TESTS PASSED.
  - 5 visual tests re-run: ALL PASS — pendulum settles step 68 (1.13 s), bounce minTipY -1.153, stretch recovers to 0.808 vs 0.8 rest, multi-frequency short 67 / long 70, longer chain settles later. Test 4 contact is STILL proxy-only — true collision response is NOT in this solver, and that caveat stays.
  - NEW: browser IndexedDB implementation, same physique-lab.save/1 shape (shape must NOT change between stores): five-other-v2/save-test/save-idb.js (openSaveDb, saveRosterIdb, loadRosterIdb, plus a localStorage fallback with the same validation).
  - Real-browser test (Chrome for Testing, same harness as the glTF test): idb true, roundTrip true, invalidRejected true, fallback true, error null. SAVE_IDB_RESULT confirmed in browser console.
- STILL OWED (not faked): the 5 visual tests on a REAL MODEL (current passes are procedural chains — they prove the solver, not a model); browser IndexedDB merged into the served lab (workspace file only until Jay confirms the merge); a phone test of save/load.
- Files: five-other-v2/save-test/save-idb.js, five-other-v2/save-test/save-idb-test.html, five-other-v2/save-test/save-idb-out.json, plus re-run copies of save-schema.js, visual-tests.js, save-schema.test.js.

## What Jay must supply — the complete list
1. Real-person video or photo (see item 4) — without it, pose tracking on a person stays unverified, no matter how many times the pipeline runs.
2. Phone test: load the Meshopt test page / the integrated lab on his Android and report what actually renders + FPS. No phone test was run here (no phone in this job).
3. Android toolchain decision: install Android SDK + Java SDK + export templates + debug keystore, or accept the Godot lane as desktop/headless-only for now. Release signing needs his release keystore if a release APK is ever wanted.
4. Merge confirmations (separate, Jay-confirmed steps, never silent): Rapier integration into served lab.js; IndexedDB save into the served lab; Meshopt file landing (after licence review); bone_map_v2 into the Godot lane's repo copy.
5. Per-character physics confirmation in a preview, as always — no profile is auto-applied by anything in this job.

## Disk note (so nothing here surprises later)
- five-other-v2 totals ~1.2 GB, mostly re-downloadable tooling: video venv ~610 MB, Chrome for Testing ~415 MB, Godot project copy ~105 MB (includes a local astra.glb copy + imported .godot data). All three can be deleted and rebuilt from the logs in this folder; the small code/test/log files are the deliverables that matter.
- /tmp on this VM is a 512 MB tmpfs and filled up during the Chrome download — that is why the first Chrome unzip stalled. Future browser-tool downloads must go to the workspace disk, not /tmp.
