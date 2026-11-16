# HOLD 2 — plan + state (updated live while waiting for a Blender slot)

## Hold 1 actual outcome (not what the brief assumed)
- HOLD1-DONE written 14:21 UTC, but the export step FAILED: `export_all.py`
  line 82 `me.shape_keys.key_blocks.remove(k)` → AttributeError
  (`bpy_prop_collection` has no `remove`). ZERO GLBs exported. proof/ empty.
- Inventory: Qhala DONE only (431 objects, qhala_rig 1463, cobra 774, 0 actions;
  body keys 35, brows 7, lashes 40, head 37, TinyEye 15). Adri OPEN, never DONE.
  Kiriko never opened. Diag JSONs of the three SHIPPED GLBs exist (audit/).
- Produced: qhala_work.blend (112M, partial — crash was mid-Qhala), export_all.py,
  motion_proof.py, inventory scripts + Qhala inventory JSON.

## Fixes already applied (no Blender needed)
- `exports/export_all.py`: prune_shape_keys now uses `ob.shape_key_remove(k)`.
- `exports/motion_proof.py`: (a) `--keep-constraints` — Qhala v153 keys IK-target
  LOCATIONS and needs the live IK chain (muting IK would freeze her in T-pose);
  (b) `--render-start/--render-end` — GLB always carries the full window, only
  the rendered proof frames are a short 24f window (full-window motion renders
  would take 8–13 h per model at ~60–100 s/frame).

## Driver
- `hold2_run.sh` (pid 32928, launched 14:46): per-phase slot claims (fair queue).
  Phase 1 inventory_all (all 3) → Phase 2 export_all (fixed) → Phase 3 Adri 301
  bake → Phase 4 action probe (Qhala's action name unknown — `strings` found no
  RETARGET name in v153_qhala.blend) → pauses at HOLD2-PHASES14-DONE for the
  motion_proof args, then 5a/5b/5c motion proofs.
- Blender env: `env -u LD_LIBRARY_PATH` (noegl) on every invocation.
- Adri 301 bake cmd: run_commands.sh line 22 (pose/face/hands CSVs verified on
  disk; 301 pose rows = 523 frames).

## Motion sources (verified on disk)
- Qhala v153: `models-do-top15/qhala-lane/v153_qhala.blend`, 1917/1917 keyed,
  IK-target driven, face 48 mapped (+ cheekPuff/jawForward/jawLeft/jawRight
  candidates used). Window for proof: 1561–1800 (8 s, from qhala-life job).
- Kiriko v151: `models-do-top15/out/v151-kiriko.blend`, action
  RETARGETED_TOP15_v151_kiriko, 160f, armature "Kiriko", 47 face channels.
  Render mp4 already exists (top15 driver finished).
- Adri 301: NOT baked yet — phase 3 of this driver.

## Queue state (2026-11-05 ~15:33 UTC)
- Qhala lane render holds the slot (Blender pid 1912 since ~15:08,
  `render_seq_qhala.py -- v153_qhala.blend v153_frames 1 200`, lock
  `qhala-153-render`). PROGRESSING: v153_frames 91 → 143 files in ~15 min
  (latest frame_0139.png, ~17 s/frame). Frames 1–200 should finish ~20 min
  after 15:43, then the slot frees. (Earlier note misread it as the life job's
  front/back render — frames-front/back are the LIFE job's dirs, still empty;
  this Blender writes to the lane's v153_frames.)

## FINAL STATUS 20:04 UTC — HOLD 2 BLOCKED on the Blender queue (driver dead)
- Lane render NEVER released the slot: chunks 1–200 (pid 1912) → 201–400
  (pid 8157) → 401–600 (pid 14040, relaunched once as 2339 mid-chunk) →
  601–800 (pid 3843) → 801–1000 (pid 11980) → 1001–1200 (pid 3227, running
  at 20:04). v153_frames 1027/1917. Rate ~18 frames/5 min (~17 s/frame);
  full 1917-frame render finishes ~01:30 UTC 2026-11-06 at this rate.
- The hold2 driver died TWICE silently while waiting (instance 1 pid 32928,
  launched 14:46, gone by 17:11 with no log past PHASE_START; instance 2
  relaunched 17:11:35 with setsid+nohup, gone by 20:04, log untouched since
  17:11:35, no HOLD2-BLOCKED written). Cause unknown — likely the runtime
  reaps detached background processes. Do NOT assume a relaunched driver
  survives; whoever resumes should run phases in the foreground or from a
  cron/scheduled job, not a detached nohup.
- HOLD 2 PRODUCED NOTHING that needs Blender: no re-export GLBs, no Adri 301
  bake, no motion GLBs, no proof renders. proof/ still empty.
- All non-Blender prep IS done and verified (see above): export bug fixed,
  motion_proof.py fixed (keep-constraints + short render window), Adri 301
  CSVs + command ready, motion sources verified, diag baselines read,
  wiring plan written.
- RESUME (when the lane finishes and the slot is genuinely free — no Blender
  AND no lock markers): `cd ~/workspace/favorites-source-fix && ./hold2_run.sh`
  — but run it ATTACHED (foreground exec with long yield, or split per phase),
  and check `tail hold2.log` every few minutes; if the driver vanishes again,
  run each phase command by hand from hold2_run.sh in order.
- QUEUE-FIXES APPLIED 2026-11-05 20:09 UTC (Adri 454 warning): wait_free is
  marker-based (no process-pattern match, no phantom-driver risk); claim()
  has a post-loop guard (re-check + read-back verify, pid-based
  others_markers()); run_phase aborts if the claim is not held; manual
  checks run from hold2_poll.sh, never inline. Guard tested live 4/4.
- Also owed from hold 1 (carried into hold 2): Adri + Kiriko inventory JSONs
  (only Qhala DONE); the fixed export_all.py re-run is phase 2 of the driver.
- Stale lock cleared 15:06: `qhala-153-render`/`owner` markers pointed at dead
  pid 30223 (started 14:32:35Z); life job had refused to stomp it and re-queued.
  After clearing, the life job legitimately re-claimed and is rendering.
- Adri deform runner released its marker (adri-deform-fix_v2.txt gone ~15:06).
- Driver wait cap: 170 min per phase (inventory wait expires ~17:36 if no slot).

## Wiring plan (step 4, after GLBs exist + verified)
- Select loads `entry.glb` from roster-data.js; loader is sequential (never parse
  two big GLBs concurrently — SwiftShader crash). Fixed motion GLBs replace the
  shipped files at the same `models/<name>.glb` paths (or new paths + roster edit).
- Qhala roster row flips `playable: false → true` ONLY when her real clip is
  measured (arm angles + bone motion) and playing via pickIdleClip content check.
- Motion GLB = select file (model + real clip); base re-export (no animations,
  originals have 0 actions) is the static fixed model underneath.

## FOCUS CHANGE — Jay, 2026-11-06 ~00:34 UTC (18:34 CST): Adri FIRST, then Kiriko, Qhala PARKED
- Order is now Adri → Kiriko → Qhala (parked until Jay says so). No v153 proof renders, no Qhala wiring, no Qhala export in hold 2.
- Driver for this order: `hold2_run_adri_first.sh` (copy of hold2_run.sh; original untouched). Jobs file `jobs-adri-kiriko.json` (Adri + Kiriko only). Phase 1 inventory, phase 2 export, phase 4 probe all filtered to Adri+Kiriko; phase 3 Adri 301 bake unchanged.
- Hold 1 produced NO Qhala GLB (only qhala_work.blend), so there are no hold-1 Qhala files to leave alone — nothing to do there.
- Motion proofs after phases 1-4: 5a Adri, 5b Kiriko only.

## RETRY 01:20 UTC — phase 1 inventory rc=137 (OOM-kill) on Adri
- 01:18:50 driver start, claim OK, inventory opened Adrii_v5.2.blend fine (read 00:04, driver warnings 00:12), Blender pid 12116 Killed ~01:20:13, rc=137, HOLD2-BLOCKED written, driver exited 1. No inventory JSONs written.
- Cause: machine pressure — track470.py (video 470 tracking, another job, DO NOT kill) held 2.7 GB RSS at the time; lane post-render work likely overlapped. Free RAM at 01:21 was 3.2 GB / available 3.8 GB; by 01:23 free 2.7 GB / available 3.7 GB, track470 still running (frame ~16680, pose CSV 15.3 MB, still going).
- Fix applied: phase 1 split per-model (1a Kiriko alone, 1b Adri alone, fresh Blender each) in hold2_run_adri_first.sh; jobs-adri.json + jobs-kiriko.json created. Stale HOLD2-BLOCKED removed before relaunch. If 1b OOMs again, wait for track470.py to finish before retrying Adri.

## RETRY 01:23 UTC — phase 1a inventory-kiriko ALSO rc=137: root cause found + fixed
- Kiriko inventory (28 MB blend) also Killed at ~91 s, right after the line-48 materials loop started — same spot as Adri. A small blend cannot OOM on its own: the killer is the vertex-group summary loop (one full vertex scan PER GROUP in pure Python, with bpy wrapper churn per vertex). It ballooned RSS while running minutes-long, until the OOM killer fired. Both deaths fit this exactly.
- FIX: inventory_all.py vertex-group summary rewritten as a SINGLE pass over vertices (dict max per group index). Output identical (same group order, same top-8 by max weight, empty groups 0.0). py_compile OK.
- export_all.py checked: no nested vertex loops (mask delete via C-level vertex_group_select, prune via shape_key_remove) — safe from this killer.
- Stale HOLD2-BLOCKED removed; relaunching driver (phases 1a/1b/2/3/4).

## RETRY 01:26 UTC — Kiriko inventory SUCCEEDED (instrumented run): real cause = image loading
- Instrumented run (per-mesh RSS prints + external sampler): rc=0, 66 s, max RSS 3,895,836 KB. kiriko_inventory.json written (95,853 B): 160 objects, 154 meshes, 74 images, 32 mats; armatures Kiriko 246 + Kiriko_RIGIFY 624 = 870; Kiriko Mesh 20,516v/415 keys/175 groups; Hair 217,516v; Mask 1,017v + PS Panty 596v/268 keys PRESENT in original (both missing from shipped GLB — confirms audit).
- Growth curve: 635 MB at open → 932 MB after Kiriko Mesh → 1,914 MB at Mask → 3.9 GB peak AFTER the meshes loop (the all-images pass). 73/74 images ended has_data=True with real 4096px sizes: img.size LOADS pixel data. That is the balloon that OOM-killed the 01:18/01:21/01:23 runs under track470.py's 2.7 GB pressure.
- FIX: img_info no longer touches img.size — size comes from PNG/JPEG file-header parsing (new _file_image_size). First version had a JPEG bug (missed the 2-byte SOF length → 4096x4360 vs true 4096x4096, caught by ffprobe cross-check); fixed + validated 78/79 exact vs ffprobe (1 miss: DTHDR-RuinsB-500.hdr, Radiance HDR — unsupported, honestly [0,0] + on_disk True).
- track470.py FINISHED ~01:28 UTC (freed 2.7 GB; available RAM now ~4.7 GB). Relaunching driver with the fixed inventory.

## RETRY 01:31 UTC — inventories PASS, export crashed on Adri prune (ReferenceError)
- inventory-kiriko rc=0 in 11 s, inventory-adri rc=0 in 16 s (fixed img_info: no image loading). Export opened Adri, then crashed in prune_shape_keys: `dropped.append(k.name)` AFTER shape_key_remove — the RNA struct is dead by then (ReferenceError: StructRNA of type ShapeKey has been removed). Blender still exited rc=0 (script-error exit quirk) — the driver's *_export.json existence gate caught it, correctly.
- FIX: capture kname BEFORE shape_key_remove in export_all.py. Rest of export_all.py reviewed: modifiers.remove() is a real API method (unlike key_blocks.remove); no other post-removal accesses; mask delete uses C-level ops; relink touches filepath only (no image load).
- Relaunching driver (1a/1b fast re-verify, then export, Adri 301 bake, probe).

## RETRY 01:32 UTC — export crashed on Adri 'Hair 1' view-layer selection
- Prune fix worked (no ReferenceError). Export then died at select: RuntimeError: Object 'Hair 1' cannot be selected because it is not in View Layer 'ViewLayer' — Adri's original keeps hair in an EXCLUDED collection; resolve() finds it via bpy.data.objects but select_set needs view-layer membership.
- FIX: before selecting, link any char/arm object missing from the view layer into the scene collection (export_all.py).
- Adri inventory DONE (from the 01:32 run): 181 objects; armatures Adri Rig 727 + Hair 1 Rig 89 + Hair 2 Rig 57; actions []; Adri Mesh 20,525v/557 keys; inventory peak RSS 1,335.6 MB (fixed img_info — was 3.9 GB for Kiriko before the fix).
- Relaunching driver.

## RETRY 01:33 UTC — export segfault AFTER completion (rc=139); Adri GLB VERIFIED GOOD, Kiriko GLB STATIC + BARE
- Export itself SUCCEEDED for both: Adri_phone.glb 129,039,208 B (EXPORT_DONE; Adri Mesh kept 137/dropped 420 keys, Dress 3/148, Bottom 1/70, Eyelashes 67/0), Kiriko_phone.glb 21,574,348 B (Kiriko Mesh 10/405, Eyebrowns 6/6, Eyelashes 12/0, PS Panty 268/0). Both work blends saved (adri 332 MB, kiriko 12.7 MB). Blender then segfaulted on interpreter shutdown AFTER EXPORT_ALL_DONE (crash.txt: native backtrace in libc) — post-completion, artifacts intact. Driver now tolerates a non-zero export rc when both *_export.json exist.
- ADRI VERIFIED GOOD (diagnose_glb.py): 8 meshes ALL skinned, 3 skins (727+89+57), 32 images, 39 materials, morphs 136 on Adri Mesh / 66 eyelashes / 2 dress. Fixes every audit fault (hair+clothing present, morphs present). 0 animations (original has 0 actions — motion comes from the 301 bake).
- KIRIKO VERIFIED BAD (same faults as shipped): 6 meshes ALL skinned=False, only 1 skin (624 Rigify, orphaned), 0 images, 31 materials all BARE (no pbr, no textures). Two root causes, both probed in kiriko_work.blend:
  (a) SKIN: Genesis armature 'Kiriko' has hide_render=True in the ORIGINAL (Daz hides its deform rig); the glTF exporter drops render-hidden armatures and their skins. FIX applied: force hide_render=False on the keep set in export_all.py.
  (b) MATERIALS: bsdf=0 on every Kiriko material — Surface comes from DAZ shader GROUP nodes ('DAZ Diffuse/Top Coat/Glossy/Dual Lobe/Metal/Transparent/Thin Wall/Translucent/Volume', 'Ultimate Moisture Shell_*', 'Advaced Pussy Redux Shell_*', LIE image-layer groups) wrapping old Diffuse/Glossy BSDFs. Blender's glTF exporter only reads a direct Principled BSDF, so it exports bare materials. Adri's materials are direct Principled — hers worked. FIX OWED: a DAZ-group → Principled converter (bake the LIE-composited base color per material + reuse normal maps + scalar roughness) — separate step AFTER the bake/probe, before Kiriko's motion proof. Relink is NOT the cause (73 images relinked to absolute paths, tex_missing=[]).
- Relaunching driver (export with hide_render fix + segfault tolerance, then Adri 301 bake, probe).

## RETRY 01:41 UTC — Adri 301 BAKE DONE; export OOM on Kiriko; probe API crash
- BAKE DONE: models-do-top15/out/v301-adri.blend 356,019,650 B + v301-adri.json 33,954 B (01:48). Action RETARGETED_TOP15_v301_adri on 'Adri Rig', 523 frames keyed (Blender 1-523), 47 face channels keyed, 5 skipped (cheekPuff, jawForward, jawLeft, jawRight, mouthFunnel) — same as the 454 bake. face_axis 1 / face_scale 0.35 PROVISIONAL (face test still owed to validate the axis). 9 meshes hidden.
- EXPORT: Adri re-exported fine (GLB rewritten 01:43, same 129,039,208 B). Blender then OOM-killed (rc=137) DURING Kiriko's export in the same process — Kiriko GLB/JSON still stale from 01:35, so the hide_render skin fix has NOT taken effect for her yet. The tolerance gate passed on STALE JSONs (flaw: existence-only check).
- FIXES: (1) export split per-model (2a Adri, 2b Kiriko, fresh Blender each) using jobs-adri.json / jobs-kiriko.json; (2) export JSONs deleted BEFORE the phase so stale artifacts can never pass the gate.
- PROBE: crashed AttributeError: 'Action' object has no attribute 'fcurves' — Blender 5.2 removed Action.fcurves (layered actions). FIX: probe counts fcurves via layers/strips/channelbag with fallback; frame_range wrapped too. (inventory_all.py has the same call but originals have 0 actions, so it never evaluates — left alone.)
- Relaunching driver (1a/1b, 2a/2b, bake re-run, probe).

## RETRY 01:50 UTC — phases 1-4 DONE; Kiriko skin root cause FOUND + FIXED
- Inventories: kiriko rc=0 (4 s), adri rc=0 (7 s). Exports: adri rc=139 + kiriko rc=139 (post-completion shutdown segfaults, artifacts intact, JSONs fresh). Bake adri301 rc=0 (4m42s, re-run; same 523f / 47 face channels). Probe rc=0 BUT no ACTIONS_PROBE — the probe crashed on `strip.channelbag` being a CALLABLE in Blender 5.2 (`'bpy_func' object has no attribute 'fcurves'`).
- Probe fix (fixed file at /tmp/hold2_probe_actions.py): call channelbag() when callable, guard per strip. Re-ran per blend: v151-kiriko action RETARGETED_TOP15_v151_kiriko range [1.0, 160.0]; v301-adri RETARGETED_TOP15_v301_adri range [1.0, 523.0]. NOTE: probe reports fcurves 0 for both — the layered-action traversal does not reach the fcurves; the bake JSONs (523 frames keyed, 47 face channels) + frame ranges prove the actions are populated. Do NOT read fcurves=0 as empty actions.
- KIRIKO SKIN ROOT CAUSE (the real one, not hide_render): the Daz importer called hide_set(True) on the Genesis armature 'Kiriko' — a VIEW-LAYER-LOCAL hide. hide_viewport=False, hide_render=False (after the earlier fix), collection fine — but hide_get()=True / visible_get()=False, and the glTF exporter skips invisible objects entirely even when selected. Proven by min-export: mesh + Genesis selected -> GLB had mesh only, 0 skins. Rigify (visible_get()=True) exported fine.
- FIX in exports/export_all.py: keep-set loop now also calls o.hide_set(False). Re-exported Kiriko only (02:03, rc=139 segfault post-completion, artifacts intact): NEW GLB 23,217,632 B — 2 skins (246 Genesis + 624 Rigify), 5/6 meshes skinned=True (Mask-3 unskinned: no armature modifier in the original, a static accessory — correct). Morphs kept (Genesis8Female 9, Eyebrowns 5, Eyelashes 11, PS Panty 267).
- REMAINING Kiriko fault: MATERIALS — 0 images, 31 bare materials (DAZ shader groups). Converter owed next (inspect the node trees first, then DAZ-group -> Principled).
- PHASES 1-4 COMPLETE. Marker HOLD2-PHASES14-DONE written 2026-11-06 ~02:05 UTC.

## KIRIKO MATERIALS — CONVERTER DONE, GLB FULLY VERIFIED (02:13 UTC)
- Root cause: 31 materials had no Principled BSDF (DAZ shader groups + LIE image-layer groups); exporter wrote bare materials + 0 images.
- Converter added to exports/export_all.py (convert_daz_material, runs on the export copy only): Base Color from the composited color feeding 'DAZ Diffuse' (LIE group output / texture / Gamma / Mix B-then-A); Normal from the Bump node feeding 'DAZ Diffuse'; scalar roughness/metallic/alpha by class (skin 0.55, lips 0.35, eyes 0.25, nails 0.30, helmet 0.40/metal 0.60, panty 0.80); real *_Roughness/*_Metallic maps wired when present (Panty, Helmet verified in GLB).
- Skin fix (same session): hide_set(False) on the keep set — the Daz importer had called hide_set(True) on Genesis 'Kiriko' (hide_viewport=False but hide_get()=True / visible_get()=False); the exporter skips invisible objects even when selected. Min-export proved it (mesh+Genesis selected -> mesh only, 0 skins).
- 6 no-color-source materials resolved by inspection: Cornea-3 (transparent shell, no texture -> white + alpha 0.40 BLEND); EyeMoisture-5 (same); Layer1/2 (eyebrow shells, no texture -> DAZ Diffuse default color + alpha 0.25 BLEND, GUESS - verify on stills); Eyelashes-1 (white strands on black JPG, luminance = transparency -> prebuilt RGBA PNG exports/kiriko_eyelashes_rgba.png, 1,877,150 B, black strands + alpha=luminance, wired + Alpha 0.999 -> alphaMode BLEND, verified in GLB). NOTE: tex_missing lists kiriko_eyelashes_rgba.png - misleading only; the image IS embedded (23 images in GLB), the relink check runs before pixels load.
- FINAL Kiriko_phone.glb (02:13, 134,085,044 B): 6 meshes, 2 skins (246 Genesis + 624 Rigify), 5/6 skinned (Mask static, correct - no armature modifier in original), 31/31 materials PBR, 23 images, morphs kept per AUDIT s4. Kiriko export = DONE. Remaining for Kiriko: motion proof 5b (v151) + wiring.
- Adri_phone.glb (129,039,208 B): verified good earlier (8 meshes all skinned, 3 skins 727+89+57, 32 images, morphs 136). Remaining for Adri: motion proof 5a (v301) + wiring.
- /tmp cleanup warning: /tmp files vanish between turns (hold2_once.sh, probe scripts, diag JSONs all lost once). Durable helpers now live in favorites-source-fix/tools/ (hold2_once.sh, hold2_once_export.sh, hold2_probe_actions.py, dump_mats.py).

## MOTION PROOF 5a Adri — QUEUED behind the deform job (02:15 UTC)
- motion_proof.py FIXED for Blender 5.2: Action.fcurves is gone (layered actions) - added count_action_fcurves() (layers/strips/channelbag callable). Added --hide-meshes (proof matches each bake's hidden list).
- Adri window picked from source CSVs: video 301 pose 100% + face 100% detected (523/523). Best 24f motion window: source frames 397-420 = Blender 398-421 (motion proxy 0.01861, highest of all windows with pose 1.00 + face 1.00). Still frame Blender 400 (browInnerUp peak 0.7203 @ src 399). GLB carries the FULL clip (win 1-523); renders only 398-421 front+back + 2 stills at 400.
- Runner: tools/run_motion_proof.sh adri 1 523 398 421 400. Launch 02:15: CLAIM-REFUSED - the Adri deform job holds the slot (adri-deform pid 3121, Blender 3128, fix_v2b_work4.py, started 02:14:44). DO NOT disturb it. Proof waits; poll with hold2_poll.sh on short sleeps, relaunch when the slot frees.
- Kiriko proof window NOT yet picked (analyze video 151 CSVs before launching 5b).

## KIRIKO PROOF WINDOW (picked 02:17 UTC, from source CSVs)
- Video 151: 160 frames, pose 100% + face 100% detected. Best 24f motion window: source 15-38 = Blender 16-39 (motion proxy 0.06041, liveliest). Still frame Blender 131 (mouthPucker peak 0.945 - the lip-suck, the point of clip 151; OUTSIDE the render window, which is fine - the still renders independently). GLB carries the full clip (win 1-160). Runner: tools/run_motion_proof.sh kiriko 1 160 16 39 131. Launch only after Adri's proof finishes + slot frees.

## EGL ABORT — ROOT CAUSE FOUND + FIXED (02:36 UTC)
- Adri motion proof aborted rc=134 (SIGABRT) at the first render: "Couldn't open libEGL.so.1" (no libEGL anywhere on the box: not in Blender lib/, not system-wide). The motion GLB had already exported fine (122,671,780 B).
- Bisection (11 runs): NOT the env wrapper (plain Blender aborts too), NOT the denoiser (OIDN set explicitly + denoise OFF both abort), NOT device CPU set at runtime, NOT the stored device/denoiser (fixed + saved, still aborts), NOT Subsurf (13 disabled, aborts), NOT meshes/armatures (all 164 hidden, aborts), NOT frame_set/drivers (frame_set completes fine). PROVEN: all 181 objects hidden + use_compositing=False + use_sequencer=False RENDERS (bisect 9, PNG saved); same with compositing=True aborts (bisect 10); compositing=True + sequencer=False aborts (bisect 11). TRIGGER = scene.render.use_compositing=True (DAZ originals store it True with an EMPTY compositor tree; the compositor inits the GPU/EGL backend at render start). Qhala's bake blend stores it False, which is why her lane rendered 1917 frames fine. CUEW warning is a red herring (appears on no-render probes too, rc=0).
- FIX: (1) motion_proof.py setup_bright_scene now sets use_compositing=False, use_sequencer=False, device CPU, denoiser OPENIMAGEDENOISE. (2) export_all.py bakes render-safe scene settings into every work blend at export time. (3) Stored fix applied to both work blends via tools/fix_render_settings.py (Adri: was CPU/OIDN/compositing True -> now False/False; Kiriko: was GPU/denoiser blank/compositing True -> now CPU/OIDN/False/False).
- Re-running Adri proof 5a now (full 523f GLB, render 398-421, still 400).

## MOTION PROOF 5a Adri — STILLS DONE, MOTION FRAMES OOM-KILLED, GLB BODY FROZEN (02:57 UTC)
- 3rd proof run (with texture downscale to 1024px for renders): GLB exported (122,671,780 B), STILLS_DONE - still_front.png + still_34.png at frame 400 exist (1,232,121 B + 1,232,118 B). Then OOM-killed rc=137 at 02:57:07 at the first motion_front frame (motion_front/ empty, no motion_back/). A sibling `splice_fix.py` (17% mem) appeared during the run; memory pressure is the killer, not the proof code.
- STILLS VIEWED: Adri renders fully textured (skin, hair, nails) on bright background, full body framed - BUT frame 400 shows arms out near T-pose + neutral face. NOT proof of frozen: frame 400 is a neutral moment of the walk (see below).
- ACTION IS REAL (measured in v301-adri.blend): 213 fcurves, all 523 keys; 56 varying >1e-3. Motion is in rotation_euler[1]: DEF-forearm.L -0.33..1.20 rad, DEF-thigh.R -0.69..0.35, DEF-upper_arm.L -0.56..0.19, spine, lips/brows/eyelids. Evaluated pose in adri_motion.blend (action set, 420 constraints muted) matches the action: upper_arm.L Y -0.032 (f1) / -0.063 (f400) / -0.561 (f523); thigh.L Y 0.04 / 0.20 / -0.10. Frame 400 IS near-bind for the big bones - the still catches a neutral walk moment, arms passing through horizontal.
- GLB BUG (separate, real): Adri_motion.glb animation has 2183 channels but 2142 samplers have only 2 keys, and the DEF body rotation channels are IDENTICAL at both keys (e.g. DEF-upper_arm.L quat [-0.274, 0.658, -0.322, 0.623] at t=0.04 and t=21.79) - body frozen in the GLB. Only the 41 face channels carry 523 keys. The exporter sampled the body as constant despite the action varying. Focused test running: minimal GLB export from adri_motion.blend as-is, then check DEF keys.
- NEXT: (1) await focused-export result - if it also freezes, the exporter needs a different approach for this rig (likely the COPY_TRANSFORMS constraints: even muted, the exporter may sample the constraint-driven bind pose for DEF bones; face bones have only LIMIT constraints, so they sample fine). (2) Re-render motion frames only (resume script - motion_proof re-does GLB+stills; a resume that skips to the motion loop is owed) and encode the mp4. (3) Face-axis check: the still face looks neutral at 400 despite browInnerUp 0.72 in the source - the face mapping (axis 1 / scale 0.35 PROVISIONAL) is NOT yet validated; a closer face still at a high-expression frame is owed.
- NOTE on the fcurve counter: Blender 5.2 channelbag is a CALLABLE TAKING A SLOT: strip.channelbag(slot). The probe/motion_proof count helper that calls it with no args silently returns 0 - that is why 'fcurves 0' was reported everywhere. The real count is 213. The helper should be fixed to pass a.slots[0].

## 2026-11-06 ~03:10 UTC — GLB FROZEN-BODY ROOT CAUSE FOUND + FIXED (motion_proof.py)

- Focused export test (proc_7f361c8f1493): exporting Adri_motion.glb from
  proof/adri301/adri_motion.blend as-is ALSO freezes the DEF body channels
  (74 DEF rotation channels, all exactly 2 identical keys; DEF-upper_arm.L
  quat [-0.274, 0.658, -0.322, 0.623] at t=0.04 and t=21.79). The bug is NOT
  in motion_proof.py's export call — it is in the RIG/ACTION combination.
- force_sampling=False is WORSE (49 channels total, ZERO DEF rotation
  channels — the exporter cannot read fcurves from layered actions).
- The action's body fcurves are REAL and oscillating (186-250 direction
  changes over 523 frames — jittery, unsmoothed retarget, but real motion).
- ROOT CAUSE (proc_c103774f91c2): DEF-upper_arm.L has rotation_mode =
  QUATERNION in the work blend, but the retarget action keys
  rotation_euler fcurves. On a quaternion-mode bone, euler fcurves are
  DEAD: rotation_euler reads back the fcurve value (-0.032/-0.063/-0.561)
  but the bone's matrix NEVER changes (m00=-0.745, m10=0.029 at f1/400/523)
  because the matrix is computed from rotation_quaternion, which the
  action never keys. The glTF exporter samples the pose matrix, so it
  writes 2 identical keys. Face bones are XYZ euler — that is why only
  the face (40 bones, 523 keys) + hips translation vary in the GLB.
- The bake blend (v301-adri.blend) has DEF-upper_arm.L = XYZ (the retarget
  script set XYZ on most bones it keyed) — but 14 bones with euler fcurves
  are still non-XYZ there: QUATERNION DEF-foot.L/R, DEF-shoulder.L/R,
  hips, ik_tongue01-04, tongue_root (10); YZX tongue01-04 (4). Those 14
  are dead (quat) or misinterpreted (wrong euler order) IN THE BAKE ITSELF
  — feet/shoulders/hips-rotation/tongue do not move in the v301 action.
  Same defect will be in the 454 bake and likely in Kiriko v151.
- FIX (in exports/motion_proof.py, working copy only): new
  iter_action_fcurves() (channelbag(slot) — also fixes the 0-fcurve
  count bug) + fix_rotation_modes() — after the action is appended, set
  rotation_mode='XYZ' on every bone with rotation_euler fcurves. The
  baked euler values are then interpreted as intended and actually drive
  the pose. Also fixes the 14 bake-level dead bones for the GLB.
- Focused re-export test with the fix (proc_1343f6f30d20) RUNNING — if DEF
  channels vary, run the full Adri 301 motion proof for the renders.
- ALSO OWED: fix retarget_top15.py to set rotation_mode='XYZ' on every
  bone it keys (so future bakes are correct at source, not just in the
  motion GLB). And note the retarget fcurves are very jittery (a turn
  every ~2 frames) — smoothing is a quality question for the parent.

- Focused re-export WITH the fix (proc_1343f6f30d20, /tmp/test_motion_fixed.glb):
  FIX VERIFIED. 70 bones' modes fixed in the work blend (17 QUATERNION
  body bones + 53 YZX face bones — the face was ALSO misinterpreted in
  the old GLB, YZX order instead of XYZ). DEF rotation channels now:
  {523 keys: 10, 2 keys: 64}; 25 DEF rotation channels vary first-to-last
  (the 10 with 523 keys are the jitteriest; 15 smooth ones optimize to
  2 keys; the other 49 DEF bones have NO fcurves in the action — bind,
  expected). DEF-upper_arm.L: 523 keys, first [-0.279, 0.648, -0.318,
  0.633] / mid [-0.274, 0.658, -0.322, 0.623] (= the old frozen value —
  mid-clip is near bind) / last [-0.352, 0.46, -0.234, 0.781]. BODY NO
  LONGER FROZEN. fcurve counter now reports 213 (was 0 — the slot fix).
- Full Adri 301 motion proof RE-LAUNCHED 2026-11-06 03:18 UTC with the
  fixed motion_proof.py (wrapper pid 12836; win 1-523, render 398-421,
  still 400). Memory was 3,738 MB available at launch (siblings down to
  body_regions + run_batch2 only).

- Retarget script check (read-only, 2026-11-06 ~03:20 UTC): retarget_top15.py
  set_rot() DOES set rotation_mode='XYZ' — but only for the jobs it rotates
  (spine/chest/neck/head + the 8 limb pairs). The keyframe loop keys
  rotation_euler for EVERY job in mp, including jobs never rotated:
  DEF-foot.L/R, DEF-shoulder.L/R, hips (rotation), tongue01-04,
  ik_tongue01-04, tongue_root — those get constant-zero euler fcurves and
  keep their original QUATERNION/YZX modes. So the 14 "dead" bones in the
  bake are a COVERAGE gap (the retarget never computes foot/shoulder/
  hips-twist/tongue rotations from the CSV), not a mode bug — nothing is
  lost in the bake itself, those bones simply never move in any retarget.
  The motion_proof XYZ fix is still the correct bridge for the WORK blend
  (whose bones are all original-mode). No retarget script change needed
  for this proof; foot/shoulder/hips-twist coverage is a retarget
  improvement for the parent to queue.

- MEMORY update 2026-11-06 ~03:35 UTC (from parent context, not my work):
  (1) FOCUS CHANGE (Jay 2026-11-05 ~21:28): POND takes QHALA'S PLACE.
  Order is now Adri first, then Kimiko, then Pond. Qhala stays parked
  (v153 clip fully rendered 1,917/1,917 frames on disk, unencoded).
  Pond coordinator spawned (boots GLB verify + headed in-game check +
  land, clip 333 render, clip 052 retarget, clip 295 video verify).
  (2) KIMIKO V151 FEEDBACK (Jay ~21:30, watching v151-kiriko.mp4):
  "real robotic, real broke, not targeted correctly, worse and broken" —
  she shakes a lot but titties/ass aren't jiggling; needs MORE shake and
  jiggle in ass, titties, fat areas (pussy/mons, lower stomach). Not
  realistic. LESSON: never send a clip on ffprobe alone — WATCH it first.
  A fix agent is running (diagnose retarget mapping + add Verlet jiggle
  driven by 151's tracked hip oscillation, baked per-frame on
  breasts/buttocks/lower belly/mons; re-render, watch, then show Jay).
  IMPLICATION FOR HOLD-2 PHASE 5b (Kiriko motion proof): do NOT just
  re-render the same v151 retarget — Jay already rejected that look.
  The jittery fcurves (a turn every ~2 frames) explain the "shakes a lot";
  the missing jiggle system explains "titties/ass aren't jiggling". My
  5b must wait for / build on the v151 fix agent's rework. Check its
  result before running run_motion_proof.sh kiriko.

- v151 fix agent DIAGNOSIS read (2026-11-06 ~03:45 UTC,
  ~/workspace/kimiko-v151-fix/DIAGNOSIS.md) — DIRECTLY AFFECTS ADRI TOO:
  (1) ELBOW WRAPAROUND: seg_angle is atan2 (+/-180); L forearm angle
  jumps +359.6 deg at f21, -359.5 at f55; the bake keys the raw angle, so
  lowerArm_L gets a ~2pi jump, then set_rot clamps to +/-1.2 rad — elbow
  PINNED at max. Fix: unwrap angle series before median subtraction
  (retarget_top15_v2.py, in their dir). (2) LEAN DOUBLED: bake applies
  FULL lean to spine AND chest (axis 2) + 0.5x twist each — ~2x real tilt.
  Fix: spine 0.5x + chest 0.5x. (3) NO SECONDARY MOTION: FK rotations
  only, no spring/cloth — breasts/buttocks/belly/mons rigid. Fix: Verlet
  spring bake (stiffness 60, damping 1.4, gravity -9.8) + Peanar cloth on
  pelvis_rear. Their pipeline: probe (P1-P4) -> v2 re-bake -> jiggle bake
  -> spread bake -> wet material -> back-view render (160f, 540x960,
  Cycles 32). They wait for a free slot (wait_free.sh).
  ADRI 301 WARNING: same script baked 301 — forearm.L series already
  shows 1.2 (the CLAMP) at f523 in my earlier sample. The Adri 301 proof
  rendering NOW may show a pinned arm and/or 2x lean. MUST WATCH the mp4
  before reporting (Jay's lesson). If defective, re-bake 301 with v2
  (unwrap + lean 0.5/0.5) once their v2 is validated — do not present the
  v1 Adri walk as finished. Adri 301 also has NO jiggle (rigid walk) —
  state that plainly. Kiriko 5b uses their v2 clip, NOT the old v151.

- Adri 301 WRAPAROUND CHECK (2026-11-06 ~03:55 UTC, from the FIXED test
  GLB, per-frame angular change of DEF quats): DEF-forearm.L max
  21.2 deg/frame, 22 frames >10 deg, tail (last 20f) median 0.0 deg with
  tail_max 19.18 deg — PINNED stretches + sudden jumps, the wraparound +
  clamp signature. DEF-thigh.R max 20.3 deg/frame, 18 frames >10 deg —
  also jumpy. DEF-forearm.R / upper arms smooth (max 2-5.3 deg/frame).
  CONCLUSION: Adri 301 has the SAME wraparound defect as Kiriko v151
  (left forearm + right thigh). The rotation-mode fix makes the bones
  MOVE, but the motion data itself is defective in those limbs. The
  current 301 proof renders will SHOW the defect (which is the point —
  watch before reporting). A v2 re-bake (unwrap, retarget_top15_v2.py)
  is OWED for Adri 301 after the v151 fix agent validates v2. Do NOT
  present the v1 Adri walk as finished.

- Adri 301 proof OOM-KILLED 2026-11-06 03:46:37 UTC (rc=137, PHASE_END
  in hold2.log; RELEASE clean). Got through: GLB export 03:21 (fixed,
  verified varying), stills 03:28 + 03:34, motion front frames 398-402
  (5/24); 0 back frames; NO mp4 (encode never reached). Resume script
  ready: tools/resume_adri301.py + tools/run_resume_301.sh (opens saved
  adri_motion.blend, renders only missing frames, encodes front/back
  mp4s + ffprobe). DECISION: do NOT run the v1 resume now — the v1 walk
  has known defects (pinned L forearm, jumpy R thigh, 2x lean, no
  jiggle); rendering 43 more frames of it wastes ~70 min of slot to
  produce a video that must be labelled defective. Wait for the v151
  fix agent's v2 (unwrap + lean 0.5/0.5), re-bake Adri 301 with v2, then
  render the proof ONCE, correct.
- Adri 454 face-test still FAILED (2026-11-06 03:48:38): Cycles V1/V2/V3
  segfault 139; Workbench still frame 504 ALSO exit 139, still=NO
  (FACETEST-FAIL / RENDER-FAIL written). Cube probe OK 03:48:24 — Cycles
  CPU works, so the crash is BLEND-SPECIFIC to v454-adri.blend (EGL
  errors then segfault; /tmp/v454-adri.crash.txt). Face-axis validation
  (face_axis 1 / scale 0.35 PROVISIONAL for both 454 and 301 bakes) is
  BLOCKED on the 454 blend. ALTERNATIVE: render a close-up face still
  from adri_motion.blend (301, renders fine) at frame 400 (browInnerUp
  peak 0.7203) — validates the same axis/scale without the crashing
  blend. Queued after the v151 agent's probe.
- Slot FREE as of ~03:49 UTC (no Blender, lock dir empty). v151 fix
  agent waiting (probe_phase.log: "waiting for a free Blender slot").
  Their probe + v2 re-bake are short; let them take the slot first.

- SLOT CONTENTION 2026-11-06 ~03:52 UTC: a Blender (pid 17729) is running
  WITHOUT holding BLENDER-LOCK — /home/hatch/workspace/free-gpu-work/
  render_retarget_gpu.py on retarget-361-375/v369_whole-adri (the SIDE
  CHAT lane's bright re-renders). The side-chat lane was told to wait its
  turn for a free slot; it did wait until the slot freed (~03:49) but
  launched WITHOUT claiming the lock. The v151 agent's wait_free.sh
  correctly waits on (no Blender process AND no lock dir), so it will NOT
  launch a second Blender — it just waits. No one should kill 17729 (not
  ours to kill; destroying its render helps no one). Wait for it to
  finish; then the waiters proceed. My face close-up + any resume wait
  behind the v151 probe.

- RETARGET DIAGNOSIS (side-chat Adri lane, MEMORY 2026-11-05 ~21:53,
  measured from baked GLBs): the 361-375 retargets do NOT do the source
  motion. Only 12/727 bones rotate >1 deg from frame 0; the moving bones
  mostly TWIST around their own long axis (v369 thigh alternates two
  quaternions 137.5 deg apart, 100-180 deg single-step jumps = 2D-angle
  flips); v369 knee bend 4.6 deg constant, arms 41.8 deg from vertical
  constant (rest A-pose), hips bob/slide only. The source DOES squat but
  the 2D-plane proxy kept the hip drop as root translation and never bent
  the knees. A retarget-pipeline fix (drive swing/flexion) is OWED before
  these clips can be presented as the source motion.
  IMPLICATION FOR ADRI 301: the same 2D-plane proxy baked 301. My measured
  upper_arm.L rotation_euler[1] variation is on the bone's local Y — the
  script's own comment says local Y is the long (twist) axis. So the 301
  "walk" is likely hips-translate + limbs-twist, not real knee/elbow
  flexion — the same "robotic" character Jay rejected in v151. The v2
  re-bake (unwrap + lean 0.5/0.5) fixes the JUMPS but NOT the
  twist-vs-flexion problem. The full pipeline fix is a separate, larger
  owed job. Do not present the 301 walk as a real walk until the motion
  is measured per-bone (swing vs twist) and the pipeline fix lands.
- Slot: side-chat Blender 17729 finished; v151 agent claimed the slot
  (marker kimiko-v151-fix.probe) and is running its probe now.

- v151 v2 VALIDATED (DIAGNOSIS.md 04:04 + spot frames watched): v1
  amplitudes match the source EXACTLY (upperArm 34.1/18.4, thigh 13.1/6.2);
  the wrap defect was the FOREARMS spinning through the clamp (74-82 deg
  spin vs 15-24 true); v2 unwraps + keys relative bend — elbow_L
  157.3-166.2 (capped 15 deg short at the extreme), elbow_R/knees/lean
  EXACT. Spot frames f1/f21/f55: phone hand up by her face, free arm
  swings, lean natural, pout reads. NO twist defect for Kiriko — all
  motion on axis 2 (SWING axis). "Adri's twist is Adri-specific (her
  map/axes), not present here." So Adri 301 needs a MAP/AXIS diagnosis
  (her lax mapping puts motion on the twist axis) — the v2 unwrap+lean
  fix alone does NOT fix Adri's twist. Jiggle bake next for Kiriko
  (jiggle_report.json 04:05: breasts k=8 lag 0.059m, belly k=12 lag 0.053m).
- Lock: v151 agent actively holds it (marker "17909 probe-manual
  03:52:58"; wrapper pid 15756 alive; jiggle_report + DIAGNOSIS written
  04:04-04:05). NOT stale. Pond-333 waiter also queued (pid 14778,
  since 03:30). My face close-up waits for a gap.
