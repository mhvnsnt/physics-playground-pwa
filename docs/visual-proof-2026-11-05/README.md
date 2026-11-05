# Visual proof t44–t46 (2026-11-05, America/Chicago)

New slugs only — does **not** overwrite rejected 11:12–11:27 prototypes.

| Slug | Source GLB | Clip | Duration | FPS | Engine | Moving joints (measured) |
|------|------------|------|----------|-----|--------|--------------------------|
| `kiriko-study-v5-t46` | `examples/kiriko/Kiriko_study_phone.glb` | `STUDY_v5_bvh` | 8.0s | 24 | EEVEE | 80 |
| `pond-study-v5-t46` | `examples/pond/Pond_study_phone.glb` | `STUDY_v5_bvh` | 8.0s | 24 | EEVEE | 54 |
| `adri-study-v5-t46` | `examples/adri/Adri_study_v5.glb` | `STUDY_v5_bvh` | 8.0s | 24 | EEVEE | 75 |

BVH source: `data/video-study/v5/v5.bvh` via `retarget_inject` secondary expand.

## Absolute paths (box)

- `/workspace/rt/living-systems/alive-video/kiriko-study-v5-t46-alive.mp4`
- `/workspace/rt/living-systems/alive-video/pond-study-v5-t46-alive.mp4`
- `/workspace/rt/living-systems/alive-video/adri-study-v5-t46-alive.mp4`
- Repo copies: `docs/visual-proof-2026-11-05/*-alive.mp4`
- Check frames: `docs/visual-proof-2026-11-05/check-frames/{slug}_f{08,35,62,90}.png` + `_midclip.png`

Render: Blender 5.2 `tools/portraits/render_alive_clip.py` fullbody, `ALIVE_TAA=2` `ALIVE_RES_PCT=50|60`. Source GLBs not overwritten.

Honest: EEVEE preview quality, some EEVEE shadow/hair artifacts — **not** claimed as GTA5 bar. Frames show non–T-pose full-body motion on the right characters.
