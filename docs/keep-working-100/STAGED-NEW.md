# Keep-working 100% — new staged GLBs (2026-11-03)
Base repo HEAD at start: 35cbabe (probe revert, after fd3f517e e2e-chain).
Binary landing route: parent browser web upload (<25 MB) / credentialed direct git push (>25 MB).
NEVER via MCP create_or_update_file (proven corrupt) or snapshot push (text-only).

## Done, verified on disk
- AnalHook_phone.glb — 47,460 B, sha256 fab6d70fdaed448ee5dd0a2cd2b2a6652f4da833caf102902c6be0ffac86b738
  Source: browser_downloads/sess-1062573267 AnalHook_V1.0.0.blend, Hook mesh + AnalHook_Armature only, WGT/WDGT widgets removed.
  GLB check: 1 mesh, 1 material, 0 images (metal material, no texture in source), 1 anim.
  Dest for landing: examples/toys/AnalHook.glb (parent to confirm dest naming against models patch).

## In progress, one Blender at a time
- Kasumi — export running in background, source DOA_-_Kasumi.blend (350,636,704 B).
- Next in order: Melanie Hazelton (MEL_LBF_V2_P.blend), Chun-li Summer ONLY (extracted "Chunli Summer .blend", 347 MB, Summer not Thick),
  Conduit (extracted "Conduit Model.blend", 606 MB, last — largest).
- Code systems (save/load, character switch, Play bridge, stub audit) are handled by a separate code-only child agent; its push is text/code only.

## Kasumi — OOM-BLOCKED, not work-blocked (3 attempts, all exit 137)
- Source verified on load: 68 meshes, 155 images, armature Kasumi_rig.
- Attempt 1 (standard GLB export): killed during glTF export, "Extracting primitive: Genesis8Female".
- Attempt 2 (-t 2): killed, same spot.
- Attempt 3 (morphs OFF, animations OFF, -t 2): killed, same spot.
- Cause: sibling Blender queue busy (belly-poke Cycles ~2.1 GB, Adri render ~1.3 GB, retarget ~0.2 GB) + Kasumi export spike; system OOM killer picks the exporter.
- Do NOT retry again in a busy queue. Quiet-window retry plan: single Blender only, -t 2, morphs off, then if still OOM, 1024px image cap in a working copy (textures kept, resolution capped — never silently dropped).
- Melanie, Chun-li Summer, Conduit are therefore NOT yet attempted — same OOM risk, larger blends (340/347/606 MB). Their sources are ready: Melanie MEL_LBF_V2_P.blend, Chun-li Summer extracted "Chunli Summer .blend" + 442 MB textures, Conduit extracted "Conduit Model.blend" + 467 MB textures.

## Priority fixes (headed check 2026-11-03 16:36-16:57 CST, v48)
Sent to the code-only child as FIRST priority, single push with save/load work:
1. D-pad input not reaching player (Player at stuck 0.0,3.0) — trace worldpreview vs Lab scene event path.
2. Poke registration not counting (Affection/Trust stuck 50, hint unchanged; proximity hints DO cycle) — raycast + Relationships Poke both must count.
3. About GitHub link points to blend-physics-playground (aaa118e) — fix to physics-playground-pwa.
4. Re-entry to same world physique-lab-world-1 must preserve player position (was 0.0,3.0 → -1.0,-5.0).
