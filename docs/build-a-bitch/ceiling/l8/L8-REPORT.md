# L8 — CEILING-COMPLETION: LAFAN1 completion + Megami motbin (C-82)

**Date:** 2026-11-17. **Lane:** L8 (closing lane). **Repo:** `mhvnsnt/physics-playground-pwa`.
**Audit baseline:** main HEAD `c2082ba53d8d4f7adf081d0a11a0a991bb7f8f5c` (PR #235 merge). Main moved once during the lane — PR #239 (VIDEO-LIBRARY.md + W20 pull-round, commit `82417c6a7a8a094d37b23a850feff9e241e89581`); the diff `c2082ba5..82417c6` touches NO LAFAN1 / `examples/` / moveset files, so the audit stands. PR branch cut from `7d71890b` (PR #292; L8e updated 2026-11-21 — was `4265cc4` at L8d, `2153d36` at L8c; see §7).
**Licence:** LAFAN1 is CC BY-NC-ND 4.0 — internal proof only, never shipped commercial content. Moveset data is in-repo Western Heart data. Licence status never gates pulling in or using material; it is logged honestly here.

## 1. The gap, as audited against main

- **(a) Adri — report + metrics only (PR #213).** The 4 LAFAN1 GLBs (`out/LAFAN1_*_Adri.glb`) were held at the W11 workdir; the PR carries report + metrics only.
- **(b) Vielra / Da'Ree / Megami v25 — walk1 only (W17, PR #221).** PR #221 carried NO animation GLBs at all (fans/jcm JSON + gate only); the walk1 GLBs were held at the W17 workdir. run1/sprint1/dance1 were never retargeted for them.
- **(c) Megami moveset — data in-repo, clips not in the PWA.** `content/movesets/megami.json` holds 250 of WH's 304 moves; its `_meta.note` states "Animation clips for these moves live in WH's T3/T7 motbin banks, not in the PWA". No `motbin` path exists in main's tree. LAFAN1 clips on Megami exist (PR #225, served build) but are generic locomotion, not the 304-move set.

## 2. Method correction — mean-frame distorts knee angles; world-frame is exact

This lane's biggest finding. W17's mean-frame retarget was tried first and **rejected by measurement**:

- New instrument `src/knee_probe.py` (world-space segment angle hip→knee vs knee→ankle). Source mixamo GLBs: walk1 max 85.4/88.5° @f124/f16; run1 115.2/116.4° @f80/f92.
- **Mean-frame** retargets DISTORT inter-bone angles: walk1 Vielra 52.4/45.8°, Da'Ree 61.3/58.1°, v25 48.6/49.2° (under-flexed); run1 Vielra 137.3/150.6°, Da'Ree 163.9/161.3°, v25 135.1/144.6° @f173/f180 (over-flexed, max at clip end). Mean-frame preserves per-bone world-orientation excursion only, not inter-bone angles. W17's own gate (excursion 0.0 + FFT) could not see this.
- **World-frame** retarget on Vielra reproduces source knee angles EXACTLY (walk 85.4/88.5, run 115.2/116.4). Control experiment, then applied to all 12.
- All 12 clips were rebuilt with `retarget_noamp.py --frame world --twins <twins-*.json>` (the tool is byte-identical to the on-main W5 copy `docs/build-a-bitch/tools/mocap-cleanup/retarget_noamp.py`, PR #203; `footlock.py` and `jitter_metrics.py` likewise byte-identical to main — no duplication in this PR). The 9 mean-frame GLBs built first are SUPERSEDED (sha256 recorded in `out-mean-frame/SHA256.txt`, bytes deleted to save disk; reproducible with `--frame mean`).
- W16's mean-frame need was Mae-Okyra-specific (world-frame laid her ~90° on her side); Vielra/Da'Ree/v25 rest orientations absorb the degenerate source rest, as Adri's did.
- FFT note (mean-frame runs, now moot): dance matched all 3; run1/sprint1 were exactly one bin down on all 3 (1.160 vs 1.326; 1.648 vs 1.978). Excursion check saturates at 180.0° on run1/sprint1 (all bones, incl. W17's own Kiriko/Megami gates) — vacuous for those clips.
- `world_delta_check.py` v1 checked only the LEFT product (constant for mean-frame) and scored world-frame clips 157–180° — a wrong-product artifact. `world_delta_check2.py` (mode-aware) checks both products; world-frame clips score 0.0001–0.0002° on the RIGHT product (W11 bar was 0.042°).

## 3. What landed — 16 clips (4 Adri recovered + 12 rebuilt)

| Model | Clips | Channels | FFT | Knee (L/R, deg) | World-delta |
|---|---|---|---|---|---|
| Adri (recovered, W11) | walk1/run1/sprint1/dance1 | 20 | match | walk 85.4/88.5, run 115.2/116.4, sprint 141.7/136.5, dance 130.8/148.9 | 0.042° (W11, constant rest-pose offset) |
| Vielra | walk1/run1/sprint1/dance1 | 32 | match 4/4 | identical to source on all 4 | 0.0001–0.0002° |
| Da'Ree | walk1/run1/sprint1/dance1 | 32 | match 4/4 | identical to source on all 4 | 0.0001–0.0002° |
| Megami v25 | walk1/run1/sprint1/dance1 | 32 | match 4/4 | identical to source on all 4 | 0.0001–0.0002° |

- Adri GLBs recovered from `~/workspace/_ceiling-100-20261116/build/w11-lafan1-adri/out/`; sha256 EXACTLY matches `w11-metrics.json` on main (walk1 `1efda1159223…`, run1 `ab4230369831…`, sprint1 `b4db1fb61a01…`, dance1 `35c7b43e95bf…`). Each carries 20ch `LAFAN1_*` + carried-over `AUTHORED_idle_60` (2183ch). No re-run needed for (a).
- Full per-clip table: `L8-GATE-TABLE.json` (bytes, sha256, drive speeds, foot-min-heights, wrist p95, knee frames/times, gate notes). Gate JSONs: `gate/<model>-<clip>.json`, `-wd2.json`, knee probes in `out/*.glb.knee.json`.
- Gate framing carried from W5/W11: overall `pass:false` SOLELY on the wrist-p95 hook bar (free-swinging clips) + sprint skate null (flight phase); skate + amplitude checks pass. Own-eyes verdict (W11) ALL 4 CLIPS PASS for Adri.
- Foot-min-height consistent with each model's W17 walk1 baseline (Da'Ree ~0.20 m — her known 124.5 mm rest/bind mismatch; v25 ~0.13 m; Vielra ~0.09 m).
- Targets verified: local `Vielra.glb` blob sha `35628a1e50a2…` (920 joints) and `Daree.glb` blob `f6881a1ba75c…` (1400 joints) match main exactly. Megami v25 target `megami-angel-graft-v25.glb` (470 joints, 487 nodes identical to the W17 walk1 output node list, sha `86e0f54726ab…`).

## 4. Megami motbin (C-82) — archive.org FIRST, live 2026-11-17

Per the owner law, archive.org was checked FIRST, live, with each item's actual files inspected (names/sizes/formats recorded):

| Query / item | Result |
|---|---|
| `advancedsearch q=motbin` | **0 results.** |
| `takken-7` | torrent + meta only (32,016 B). No game files. |
| `tekken-3-pc-game_202406` | 30 MB TAR fan PC port ("uiuiiu"), not PSX data. |
| `tekken-tag-tournament-2_202606` | 860 MB ZIP — a Tekken 6 PPSSPP mod, mislabeled, not TTT2. |
| `tekken-tag-tournament-2_202609` | **REAL TTT2 Xbox 360 GoD + DLCs**, 13,363,624,393 B 7z (72 files), sha1 `982599233e75d2a53bec1d2359acc1310cdec80d` — the identified next source for Jun's motions. |

- **Held T7 banks have NO Jun:** GRE `teardown/tekken7-steam/tkdata/mothead/json/` lists 56 motbin JSONs (akimot…zakmot), no Jun code; Jun Kazama is not a T7 fighter. WH clip-maps (8 fighters) contain no Megami/Jun. Prior work (F2 bank-0x0000 solved 2026-11-06; format-100 rotation encoding solved 2026-11-01 from shipping EXE, verified via Unicorn + round-trip 3.6e-7 on 8 King clips; `t7_motbin_to_json.py` converter exists) is T7-only.
- **NOT pulled:** 13.4 GB on a ~29 GB-free disk + GoD unpack + TTT2 motion-format work + Jun clip conversion = a full teardown lane. Recorded as the unblock path (see `content/movesets/megami-clips.json` → `motbinGap`).
- **C-82 cover in this lane:** `content/movesets/megami-clips.json` coverage map (250 moves in file, 54 missing, placeholder frame-data counts: startup 0.2 s ×28, active 0.05 s ×114, recovery 0.4 s ×115) + the 8 LAFAN1 locomotion clips now on Megami (4 served PR #225 + 4 v25 this lane). **0/250 attack moves have a dedicated clip.** The gap is named honestly; no motbin clips are claimed.

## 5. Proof

- Renderer: Blender 5.2.3 LTS under `xvfb-run -a` (libEGL.so.1 missing on this VM). Workbench, TEXTURE shading, 1280×720, 24 fps. `src/shoot_l8.py` (from W17 `shoot_w17.py`): frame = t×FPS (importer resamples to scene fps 24); bbox from LARGEST mesh (junk Icosphere + armature bones inflated it); `sensor_fit='VERTICAL'`; textures downscaled to 1024 px max (render-scene only); render result freed per frame; `use_persistent_data=True`.
- Proof videos (per model, front-3/4, title cards): `docs/build-a-bitch/ceiling/l8/proof/` — Vielra, Da'Ree, Megami v25 (walk/run/sprint/dance each); Adri reuses the W11 proof video (already shot from these exact GLBs: `~/workspace/_ceiling-100-20261116/build/w11-lafan1-adri/w11-lafan1-adri-proof-20261116.mp4`, 1280×720, 27.97 s; also `~/workspace/your_files/adri-lafan1-w11-sbs-20261116.mp4`).
- **L8c update (2026-11-17 ~10:20 EST):** per the owner DIRECT-TO-REPO law, GLBs and proof videos land as RELEASE ASSETS on tag `l8-lafan1-motbin` (draft release id 448804783), NOT in the PR tree. The Adri proof video is already uploaded there (`Adri-lafan1-reel.mp4`, sha256 `99aa4461b3ef8bad18774402f6860e85d3a9235faa1d5bacff932f2ad134e55c`). The 12 new proof clips are being shot by `shoot_batch_l8c.sh` (resume-in-place for the 3 partial Vielra segments; fresh segments render to `/tmp`, encode to `/tmp`, upload immediately, delete frames at once); each clip mp4 + per-model reel uploads to the same release as it lands.
- **L8d update (2026-11-20):** release-asset verification COMPLETE — all 16 GLBs verified by
  pull-back sha256 + size against the gate table / W11 metrics (one transient empty download
  on Vielra run1 re-checked PASS on retry). Adri reel sha matches L8c's recorded value;
  Vielra walk1 mp4 size matches, sha `c5903f79…` recorded. Proof frames at resume:
  Vielra-walk1 145/145, Vielra-run1 94/145, Vielra-sprint1 2/73, other 9 segments 0.
  Blender 5.2.3 had to be re-acquired (tools/ archived 2026-10-31; 4.0.2/4.5.7 reject the
  GLBs — no EXT_meshopt_compression); blender.org egress was degraded, so L8d is using a
  sibling lane's in-progress 5.2.3 download in the shared tools/ dir (read-only, same
  version/path the shooter expects). Remaining proof shoots resume-skip from existing frames.
- Side-knee stills at max-flexion times (walk1 L f124 t=4.133 s, R f16 t=0.533 s; run1 L f80 t=2.667 s, R f92 t=3.067 s) — 4 stills × 4 models — for the anatomy-direction gate (knee: shin folds backward, heel toward buttocks).
- **L8e update (2026-11-21): side-knee stills COMPLETE — 16/16 judged PASS (own-eyes, L8e).** All 16 stills are release assets on tag `l8-lafan1-motbin` (`<Model>-<clip>-<leg>-side-knee.png`; sizes + sha256 in `RELEASE-ASSETS.md`): Vielra 4/4, DaRee 4/4, MegamiV25 4/4, Adri 4/4 — every flexed knee folds backward (heel toward buttock), no hyperextension. Two DaRee walk1 stills first rendered FRONT-on (camera-side bug) and were judged FAIL; re-shot from the correct side and PASS. Camera-side fix in `src/shoot_l8.py` (SIDE arg): the four models do not share a world facing — Vielra/Adri profile from the -Y side, DaRee from +X, MegamiV25 from -X. Numeric backup: knee-direction probes on the GLBs (facing from anatomical L/R; hinge-axis test calibrated on walk1) give CORRECT flexion for all models, walk1 + run1, both legs, at max flexion (walk1 ankle-behind-knee 0.11–0.38 m; run1 hinge-test dots −0.03 to −0.43). The anatomy-direction gate is CLOSED by these stills + the numeric test (see §7).
- Verified frame (own-eyes): `proof/test4-vielra-walk1/f0000.png` — full figure head-to-shoes, textures ON (maid outfit, skin, hair), grey background. Framing good.
- Known renderer bug hit and fixed in-lane: a patch inserted `scene.render.use_persistent_data = True` before `scene` was assigned (NameError → Blender quit, 0 frames on 7 segments). Fixed by moving the line after `scene = bpy.context.scene`; batch re-run after a 13-frame verification.
- Proof-quality gate: each video probed (ffprobe) and watched whole; knee direction judged on the side stills, never numbers alone.

## 6. PR payload

16 GLBs (~430 MB) land as RELEASE ASSETS on tag `l8-lafan1-motbin` (draft release id 448804783; stream-uploaded, sha256-verified on download — see `L8-GATE-TABLE.json` for the local sha256 values and `RELEASE-ASSETS.md` for the pull-back-verified manifest). The PR itself carries only small files: `docs/build-a-bitch/ceiling/l8/L8-REPORT.md` (this file) + `L8-GATE-TABLE.json` + `RELEASE-ASSETS.md` + 12 gate JSONs + 12 wd2 JSONs + 12 knee JSONs + `content/movesets/megami-clips.json` + proof videos (also release assets, same tag) + L8 instruments (`src/knee_probe.py`, `src/world_delta_check2.py`, `src/shoot_l8.py`, `src/retarget_noamp.py` is byte-identical to the on-main W5 copy and is referenced, not duplicated; `src/build_gate_table.py`, `src/build_coverage.py`). This split is per the owner DIRECT-TO-REPO law (2026-11-17): no multi-GB local staging; small files via GitHub API, release assets via streaming upload.

## 7. Honest limits

- No Jun/T7 motbin clips exist to pull: Jun is not in Tekken 7. The TTT2 archive.org source is identified but NOT pulled (13.4 GB + a full teardown lane). Megami's 250 attack moves remain data-only; only locomotion is animated.
- Gate `overall_pass:false` stands solely on the wrist-p95 hook bar (free-swinging clips) — the same framing as W5/W11. Knee angles are exact at the joint level, and the anatomy-direction gate is now CLOSED by the own-eyes side-still verdicts (16/16 PASS, see §5) plus the numeric hinge-axis test (all CORRECT).
- W17's mean-frame walk1 GLBs (Vielra/Da'Ree/v25) are SUPERSEDED by the world-frame rebuilds in this PR; the old files are not landed anywhere.
- Sibling lane PR #240 (W17 Mae knee sign-flip: heel-behind anatomy fix + toolkit anatomy gate v1.3.4) landed during this lane; it touches only `ceiling/w17-kneefix/` and `ceiling/w18/tools/corrective_toolkit/`. It is a reminder that knee ANGLE magnitude (what the probe measures) is not knee DIRECTION — the L8 side-still gate (§5) is the direction check for these 4 models.
