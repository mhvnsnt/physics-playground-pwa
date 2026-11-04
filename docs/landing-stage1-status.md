# Landing stage 1 — status (honest, not 100% end-to-end)

Landed 2026-11-02 (parent-agent run): docs/code only. NO model files, NO GLBs,
NO .blend downloads, NO videos, NO cookies, NO keys, NO textures landed.
Model work stays private/local only (user confirmed 2026-11-02 ~18:55:
private only, nobody has access, nobody will see or use any of this but him).

Contents and their real status:
- docs/linux-windows-apps-fix.md — research/fix plan only. Aura is Windows/macOS
  only; Daz Studio is Windows/macOS only; Linux-native route is Diffeomorphic
  in Blender. NOT installed, NOT run on a Windows/cloud PC here.
- docs/real-model-demo-v2.md + docs/real-model-demo-v2-inventory.md — README /
  inventory pattern ONLY. The v2 demo page (index.html) is NOT landed because
  it needs laezel_real.glb / astra_animated.glb beside it, and those GLBs are
  NOT landed (large-file route still needed). Do not present this as a working
  demo in the repo.
- local/five-other-v2/ — standalone, tested code/logs only. Rapier lab
  integration + tests, save-idb.js + IndexedDB test output, bone_map_v2.gd,
  glTF log + load output (meshopt-load-test.html NOT landed: it loads
  astra-meshopt.glb, which is not landed). NOT merged into served lab/lab.js
  or any served folder — that merge still needs Jay's confirmation.
- local/top3/ — merged PWA lab page + core + Node tests + run doc. PARTIAL:
  Node tests pass, headless jiggle chains only; GLB bone jiggle NOT done,
  rendered scene test NOT done, phone serving-path test NOT done. NOT merged
  into the served app. It loads examples/chatur/Chatur.glb by repo path
  (already in the repo as a Western Heart GLB), not a newly landed model.
- local/extra3/ — Mixamo clip-type list/map, Yarn dialogue skeleton + tests,
  MediaPipe/VRM mapping + tests. Lists/maps/skeletons only; NO Mixamo clips
  downloaded (Adobe ID sign-in is Jay's step), NO live MediaPipe capture.
- local/lyra-pattern/, local/lyra-mobile/, local/lyra-5.8/ — skeleton JSON /
  Config / Source headers / widget specs only. NOT compiled, NOT run in an
  Unreal Editor, NO Lyra Content, NO .uasset / .umap files. Lyra 5.8 skeleton
  is NOT a converted Lyra project.
- docs/blender-top3-run.md — Blender 5.2 run report. PARTIAL: Rigify generated
  rig unfitted, Wiggle 2 tip motion 0.0 m in 5.2 headless, MPFB add-on not local.
- docs/physique-lab-reverse-engineer-log.md — repo log: paid -> free + own-build,
  access table, wiring status. Docs only.

NOT 100% wired end-to-end for any new model. See each file's own status lines.
