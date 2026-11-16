# FREE TOOLS WIRING — gameplay build, 2026-11-04

Every tool below is FREE (open-source or free non-open-source). Licence/cost
per tool. Nothing paid was bought. A tool counts as WIRED only with a
staged file + a run/test + a visible result; otherwise it is RESEARCH-ONLY.

| Tool | Licence / cost | Status in this build | Evidence |
|---|---|---|---|
| Blender 5.2 LTS | Free, GPL | WIRED (already used throughout) | `~/workspace/blender/blender-5.2.0-linux-x64/blender`; Pond boots method, belly v3 input |
| Three.js | MIT, free | WIRED (live PWA v54) | Served viewer; meshopt decoder in repo `lab/lab.js` + `lab/lab-glbimport.js` (grep-verified in the v54 clone) |
| meshopt decoder (EXT_meshopt_compression) | MIT, free | WIRED — decoder check done | Kiriko meshopt GLB serves live (27,063,092 B); decoder present in repo lab code. Default for animated characters; never paired with Draco on one primitive |
| Draco (KHR_draco_mesh_compression) | Apache-2.0, free | RESEARCH-ONLY, staged rule | Static props only (geometry-only; morphs/animation pass through untouched). No Draco asset baked in this job |
| KTX2 / Basis Universal | Apache-2.0, free | NOT WIRED — tool absent on this VM | No `toktx`/`basisu` binary found; KTX2 asset test is staged as a procedure in the headed checklist, not claimed. Textures are never dropped to shrink a file |
| MediaPipe (Pose/Face/Hand/Segmentation) | Apache-2.0, free | WIRED (tracking pipeline) | 82 back-catalog videos + 131–134 tracked; landmarks, not a rig; AV1 must be converted to H.264 first (OpenCV reads 0 frames from AV1) |
| ffmpeg + yt-dlp | Free (GPL / public-domain-ish, see project licences) | WIRED | 60 fps pipeline proven: synthetic 60 fps 5 s clip -> exactly 300 PNGs (deep-research proof60) |
| Wiggle Bones (Blender addon) | Free (installed v1.1.2 per prior work) | PARTLY WIRED | Proved on a test chain; per-character bakes still owed. This job stages the bake parameters, not new bakes |
| XPBD (Macklin/Muller/Chentanez 2016) | Research method, free to implement | WIRED as staged runtime profile | `stage/physics-profiles.json` + `gameplay-physics.js`; PROPOSED, Jay preview required before live use |
| CMU mocap (BVH) | Free with acknowledgement; clips may not be resold | WIRED as source (prior walk v2) | CMU 137_38 walk already baked for Adri/Jessy v2; retarget plans in `stage/retarget-plans.json` |
| Quaternius animations | CC0, free | WIRED as in-repo source clips | UAL Idle_Loop + Business Man Idle in served GLBs; retarget source for NO-LIFE characters after per-character bone mapping |
| Unreal Engine patterns (Smart Objects, Anim Blueprints, blend spaces) | Engine free to use; patterns rebuilt, no code copied | PATTERNS-ONLY | `gameplay-world.js` (Smart-Object slots, interactables) + `gameplay-blend.js` (state machine, crossfade, additive gesture) |
| Godot / Jolt patterns | MIT, free | PATTERNS-ONLY | Referenced in research; no Godot/Jolt asset staged in this job |
| Vibration API (haptics) | Web standard, free | WIRED as staged module | `gameplay-haptics.js` with injectable vibrate fn; off switch; silent no-op when unsupported |
| DeviceOrientationEvent (parallax) | Web standard, free | WIRED as staged module | `gameplay-senses.js`; permission flow; clamped +/-8 deg; off switch; no sensor data stored or sent |

REJECTED: Unity (Jay's rule: Unreal, not Unity); Mixamo redistribution
(royalty-free but NOT open-licensed — no standalone redistribution);
paid tiers; verbatim commercial files; leaked material; guessed URLs.
