# t61-v2 upright walk visual proof (2026-11-05, America/Chicago)

Replaces rejected t46 STUDY tumbling clips. **Not** GTA5 quality — upright locomotion proof.

## What changed

1. **Retarget** (`tools/roster/retarget_inject.py`): `--upright-hips` corrects pelvis in the FK loop so world +Y stays up before children solve; replace same-named clips; amplify off when upright. STUDY_v5 from bed mocap still tumbles if used without this — demos use **UAL Walk_Loop**.
2. **Render** (`tools/portraits/render_alive_clip.py`): ground plane, feet placed on Z=0, camera fit **once** on frame_start (locked, no mid-tumble re-fit), 720×1280, 24fps. Short walk cycles looped to 8.0s.

## Deliverables (new slugs — do not use t46)

| Slug | Source | Clip | Dur | Res |
|------|--------|------|-----|-----|
| `kiriko-walk-t61-v2` | `examples/kiriko/Kiriko_walk_phone.glb` | `Walk_Loop__retarget_ual` | 8.0s | 720×1280 |
| `pond-walk-t61-v2` | `examples/pond/Pond_walk_phone.glb` | same | 8.0s | 720×1280 |
| `adri-walk-t61-v2` | `examples/adri/Adri_walk_phone.glb` | same | 8.0s | 720×1280 |

### Absolute paths

- `/workspace/rt/living-systems/alive-video/kiriko-walk-t61-v2-alive.mp4`
- `/workspace/rt/living-systems/alive-video/pond-walk-t61-v2-alive.mp4`
- `/workspace/rt/living-systems/alive-video/adri-walk-t61-v2-alive.mp4`
- Repo: `docs/visual-proof-2026-11-05/*-walk-t61-v2-alive.mp4`
- Frames: `docs/visual-proof-2026-11-05/check-frames-t61-v2/{slug}_f{08,35,62,90}.png`

Check frames reviewed: upright, on ground, walking — not T-pose / not tumbling.
