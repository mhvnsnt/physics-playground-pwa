# STAGE MANIFEST — deep research work, 2026-11-04

STAGED ONLY — nothing pushed to any repo, nothing applied live.
Parameters are PROPOSED starting points, not verified fits; Jay preview
required before any live use.

| Staged file | What it is | Test / proof |
|---|---|---|
| stage/kiriko-belly-params.json | Per-area soft-body parameters: Kiriko belly first, breast/buttock/thigh per side, common cage + Surface Deform rules | JSON parses (python -m json.tool PASS); no Blender bake run in this job — bake is the belly v3 job's work |
| stage/60fps-pipeline.md | yt-dlp 60 fps format check → H.264 normalisation → fps=60 extraction → per-frame tracking, with verification + duplication check | Proof: proof60/PROOF.md — synthetic 60 fps 5 s clip, ffprobe 60/1, 300 frames, extraction returned exactly 300 PNGs |
| stage/export-pipeline.md | Blender-first export pipeline: original-first rule, full export settings, Mask export-copy rule, meshopt-first compression, texture rule, proof floor, life-and-motion rule | Doc only; one-mesh Mask export test still owed (flagged in REPORT.md §5) |
| stage/staged-patch-outlines.md | Game-systems research outlines + pointers to the concrete gap-fill staged code (neighbour switch, push-out, phone-proof, PR reconciliations) | Gap-fill tests cited: gap-fill 20/20, menus-v6 67/67 (run by the gap-fill job, not re-run here); headed phone proof still owed |
| proof60/test60.mp4 + frame_*.png + PROOF.md | Synthetic 60 fps proof clip and its 300 extracted frames | ffprobe 60/1, 300 frames = 5 s × 60 fps exactly |

Research area files (not stage, but deliverables of this job):
- area-a-softbody.md (740 lines), area-b-mocap-retarget.md (857 lines),
  area-c-gamesystems.md (322 lines), area-d-rendering-tools.md (413 lines),
  top-tools-audit.md (139 lines) — each with its own Sources section (URLs
  actually fetched).
- TOP-10.md — plain-language top-10 list with licence + wired yes/no.
- REPORT.md — this job's synthesis.

Deliberately NOT in this stage: any repo file edit, any .blend, any GLB,
any commercial-game file, any guessed URL, any claimed live change.
