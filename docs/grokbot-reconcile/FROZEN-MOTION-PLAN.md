# Frozen-file motion plan — DRAFT (repo verification pending)

Method (Grokbot's, adopted where files check out): real tracked mocap retargeted
onto each frozen file's OWN rig, Blender 5.2, the repo's animation library.
No authored breathing presented as motion. Proof per model: motion video, frames
viewed, arm angles + bone-motion numbers. Staged only, nothing pushed, nothing live.

## Tooling (exists on this machine)
- Retarget driver: `~/workspace/models-do-top15/scripts/retarget_top15.py`
  + `render_clip.py`, `run_chunks.sh`; clip→model plan in `plan.json`;
  face mappings in `scripts/shape_maps/` (verified per model).
- Rig-motion template (fallback for models with no usable mocap mapping):
  `~/workspace/rig-motion-pass/pose_idle.py` — AUTHORED, labelled as such, never
  presented as tracked motion.
- Mocap source: `~/workspace/mocap-library/` — tracked CSVs for 241 videos;
  top-15 all-round clips first (301, 151, 034, 386, 295, 341, 029, 139, 070, 333,
  027, 098, 354, 111, 136); top-100 ranking as the wider pool.
- Face mappings verified in `~/workspace/face-tongue-wiring/mappings/` (9 models).

## Blender queue (one Blender at a time — never alongside, never kill another job)
Current order (from parent):
1. Kiriko v151 render (models-do-top15, running in chunks)
2. Qhala life clip (video 153, f1560-1799; retarget blend built, 1917/1917 frames keyed)
3. Adri deform fix (fix_v2.py + render_v3.py, sequenced runner waiting for 10 min free)
4. Favorites hold 1 (watcher1.sh, inventory + Pond-method re-exports)
5. Favorites hold 2
6. Adri 454 walk (video 454 retarget onto Adri's own rig)
7. **THIS PLAN — frozen-file retargets (below), in the order given**

Queue state at draft time (2026-11-05 ~13:48 UTC): no `blender` process running,
but the top15 driver ([1724 1725 10922]) is alive and watcher1 reports BUSY —
the slot is NOT free. Do not start Blender until the driver exits AND watcher1
reports free, then claim the slot the same way the other runners do.

## Verified-frozen files (local) — retarget targets, in queue order
Order = favorites first, then the rest; each gets ONE top-15 clip first, then
more if the first proves out. Clip choice avoids re-using a clip already
retargeted for that model in the 205-clip library (Kiriko 82 / Adri 60 / Lae'zel 63).

1. **Kiriko** — `integrated-rebuild/models/Kiriko_phone.glb` (624 joints, frozen
   AUTHORED_idle_60). Own rig: Genesis 246 + Rigify 624 (original blend has both).
   Clip: 151 (Mercedes Demon, 100% coverage, only lip-suck source) — already in
   the top15 job for Kiriko; this plan EXTENDS it if the top15 clip proves.
   Blockers: shipped mesh not bound to skin (worst fault) — favorites hold 1
   re-export comes first; retarget onto the RE-EXPORTED rig, not the broken GLB.
2. **Qhala** — lighter `Qhala.glb` (3.5 MB, 1463 joints, NO clips) and
   `Qhala_complete.glb` (T-pose spine-twist clip). Qhala life clip (video 153)
   is already queued ahead of this plan; this plan adds a second clip only after
   the life clip is measured and shown.
3. **Adri** — `Adri_phone.glb` (727 joints, frozen idle). Adri 454 walk is queued
   ahead; this plan adds a second clip after it.
4. **Daldri** — no clip at all; original blend 108 MB, own rig 1046 pose bones.
   Clip: 301 (Miss Anjela, 100% coverage, rank 1). Face mapping: verified
   (Daldri #2 face rig, 412 shipped / 489 original).
5. **Conduit** — no clip; original 540 MB rar. Clip: 034 (99.8%). Genesis-settled:
   needs 688 bones; Genesis = dormant leftover — retarget onto the active rig.
6. **Kasumi** — no clip; original 350 MB, 875 bones. Clip: 386 (96.2%).
   Face mapping verified (Kasumi #3, 275 face bones).
7. **Chun-li Summer** — no clip; original 482 MB rar. Clip: 295 (94.2%).
8. **Jessy** — 4 empty 0.0 s clips; original blend on disk. Clip: 341 (93%).
   Note: Jessy phone GLB rejected for T-pose arms-up — arm bones/IK fix first
   (favorites queue), retarget after.
9. **Rahkasa** — no clip. Clip: 029 (91.8%).
10. **Spooki** — root-bob-only idle; fixed_idle GLB exists. Clip: 139 (91.7%,
    longest strong all-rounder, 3715f).
11. **Ann** — idle frozen BUT `rig_fist` 0.417 s real action exists. Add one full
    clip: 070 (90.7%). Ann original blend on disk.
12. **Build-A-Bod** — no clip. Clip: 333 (90.5%). (Grokbot claimed real motion —
    contradicted locally; retarget gives it its first real clip.)
13. **GoldenThumbs** — frozen idle. Clip: 027 (90.1%). (Grokbot claimed real
    motion — contradicted locally.)
14. **Studio Female** — no clip. Clip: 098 (90%).
15. **Astra** — PoseLib is poses, not motion; idle is small sway only. Clip: 354
    (87.8%). Textures BLOCKED (45 images via //textures/, none on disk) — proof
    will honestly show magenta where textures are missing; do not land as fixed.
16. **Madelyn** — empty 0.0 s action. Clip: 111 (87.8%).
17. **Scarlett** — no clip. Clip: 136 (86.7%).
18. **Pond** (shipped 52-bone) — no clip; original 224-bone blend is the retarget
    base (Pond method). Clip: 052 (2154f, 75.6%, strong jiggle proxy) — Pond is
    already in the top15 lane; this plan extends it.

## NOT in this plan (no files on this machine — repo child to confirm)
- Piranha Plant, Essi, Poppy: no files anywhere locally. If the repo has them,
  they enter the queue at the end with their own rigs; if not, they stay OWED
  (Jay to send / source) — never faked.
- Lily / Nasira / Torin: no files. Same rule.
- 10 SmutBase environments: 0 downloaded, 0 URLs recovered — not motion targets
  at all; separate download problem.

## Per-model proof checklist (before any file is called done)
- [ ] Retarget blend keys every frame on the model's OWN rig (frame count logged)
- [ ] Arm-angle check: arms reach near sides (relaxed idle) or the clip's real
      pose — measured, not eyeballed; T-pose range (88-105deg from vertical) = FAIL
- [ ] Bone-motion numbers: channels >1deg + max rotation, same method as
      measure_glb_motion.py
- [ ] Motion video rendered (Cycles >=32 samples, denoised, bright plain background)
      and VIEWED frame by frame; video delivered in chat as it finishes
- [ ] Face driver moving on the 3D model (verified mapping only; unmapped = stated)
- [ ] Staged only; nothing pushed, nothing live
