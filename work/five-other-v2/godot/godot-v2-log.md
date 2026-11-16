# Godot lane — v2 log (2026-11-02, this job)
- Godot binary: Godot_v4.5-stable_linux.x86_64, version 4.5.stable.official.876b29033 (downloaded this job, kept in five-other-v2/godot-bin/ — NOT a repo landing).
- --check-only: character_controller.gd and bone_map.gd pass with no errors.
- Editor import: astra.glb (26,905,712 bytes, local real-model-demo export) imported headless with --editor --import: "Import Scene (104 steps)" DONE, exit 0, astra.glb.import written.
- In-scene check (check_astra.gd, headless): nodes=24, meshes=21, skeletons=1, bones=1099.
  - With v1 bone_map.gd: mapped_jobs=1 (only "head") — v1 names are VRM/Mixamo/Manny-Quinn only and do NOT match Rigify names.
  - With bone_map_v2.gd (Rigify aliases added, plus a right_eye job v1 was missing): mapped_jobs=23 — chest, hips, spine, neck, head, left/right shoulder, upper_arm, forearm, hand, thigh, shin, foot, toes, left/right eye. Extra chains breast/butt are present as bones (breast.L/R, Butt.L/R) but are jiggle followers, hand-mapped per character type, NOT canonical jobs.
  - Headless-run RID-leak warnings at exit are dummy-renderer noise in headless mode, not a scene failure; the ASTRA_CHECK line printed before them.
- Android export: ATTEMPTED, NO APK. Exact blockers from the editor:
  1. No export template at ~/.local/share/godot/export_templates/4.5.stable/android_debug.apk or android_release.apk
  2. Debug keystore not configured (Editor Settings nor preset)
  3. A valid Java SDK path is required in Editor Settings
  4. Invalid Android SDK path: missing platform-tools (adb) and build-tools (apksigner)
  Fix order: install Android SDK + Java SDK, generate a debug keystore, download Godot 4.5 export templates, then re-run --export-release. Signing a release APK additionally needs Jay's release keystore — do NOT invent one.
- GDExtension: NOT built. Toolchain check: g++ present, scons NOT installed, godot-cpp NOT local. Vital.sandbox is pattern only (no code copied); the Godot lane does not need a GDExtension to run, so building one here would be new code, not wiring. If Jay wants a GDExtension: install scons, clone godot-cpp for Godot 4.5, compile — that is a separate job.
- What is still NOT done: a rendered Godot scene on a device (headless import + check only, no GPU render here), Android APK, phone FPS test, solver-match test against the PWA Verlet rope (Godot jiggle here is a spring approximation, NOT a solver match).
