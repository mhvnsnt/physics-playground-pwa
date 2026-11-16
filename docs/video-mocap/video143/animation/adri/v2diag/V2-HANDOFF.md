# Adri 143 v2 — HANDOFF TO PARENT (browser steps)

Two videos for Jay: (1) v2-improved — same 143 tracked motion, mapping
fixed; (2) v2-O-face — AUTHORED branch, eyes rolled back + jaw open
and moving. Diagnosis, code, and Colab packages are DONE and verified
locally. The renders need Colab (browser task). **No local Blender was
run** (Qhala lane holds the local machine) and none is needed — the
bake happens inside Blender ON Colab.

## Diagnosis in one paragraph (full version: adri/v2diag/DIAGNOSIS-V2.md)

Jay was right on every point, and each one is measured. (1) The mouth
doesn't open because v1 keyed the `_div2` jaw key at `min(1.0, 2×v)` —
but a `_div2` key at 1.0 is only HALF the Daz morph, so the jaw was
pinned at half-open for 177 frames (jawOpen > 0.5) while the lips moved
on their own; mouthClose is ~0 in the data, nothing held it shut. (2)
The eyes twitch because the tracked blink signal sits on a high floor
(median L 0.340 — she looks down with heavy lids the whole clip, the
48–81-frame "episodes" are downcast, not blinks); keyed raw at 2× the
lids jittered ~2/3 shut and no closure ever read. (3) Teeth slide
because the jaw moves while the lips stay shut — a consequence of (1).
Fixes: div2 keys keyed at 2× value, cap 2.0 (was 1.0); blink replaced
by event-based closures (12 L / 7 R events, times tracked and
cross-checked against eye_open dips in v143_eyes_lips.csv); O-face is
an authored overlay (eyes up 0.9, jaw ≥ 0.95 + 1.5 Hz sway, f300–456).

## Files (all verified: py_compile clean, notebooks valid JSON, parts total = job.blend size)

| File | SHA-256 (first 12) | Purpose |
|---|---|---|
| `~/workspace/video-mocap/video143/animation/face_timeline_v2.json` (819,474 B) | 58204e12199c | Corrected timeline (blink conditioned only; all else tracked) |
| `~/workspace/video-mocap/video143/animation/face_timeline_oface.json` (822,803 B) | 154378775cac | v2 + AUTHORED O-face overlay f300–456 |
| `~/workspace/video-mocap/video143/animation/apply_face_timeline_v2.py` | 3a26fae255ea | Bake script (div2 cap 2.0) — runs inside Blender on Colab |
| `~/workspace/video-mocap/video143/animation/adri_mapping.json` | (existing v1 file) | 51-channel mapping, unchanged |
| `~/workspace/video-mocap/video143/animation/build_timeline_v2.py` | — | Timeline builder (already run; outputs above) |
| `~/workspace/free-gpu-work/render_lowmem_gpu_v2.py` | 67b18e9be8d45 | Render script, `--surgery none` (job-1 winner) |
| `~/workspace/free-gpu-work/render_chunked.py` | 94f8653d4f13 | Chunked driver (one Blender per frame, resumable) |
| `~/workspace/free-gpu-work/assemble_video.py` | (existing) | PNGs → mp4 |
| `~/workspace/free-gpu-work/colab_adri143_v2_stills.ipynb` | 8b46251043a6 | Notebook A — bake + stills. RUN FIRST |
| `~/workspace/free-gpu-work/colab_adri143_v2_full.ipynb` | 455e456bff08 | Notebook B — full v2-improved. AFTER stills pass |
| `~/workspace/free-gpu-work/colab_adri143_oface_full.ipynb` | 0a52b8edd68c | Notebook C — full O-face. AFTER stills pass |
| `~/workspace/free-gpu-work/kaggle-upload/adri143/part_00`–`part_25` | total 263,610,451 B | adri_face.blend split (26 × 10 MB) — reuse, already verified |

Original `adri_face.blend` is untouched locally; the v1 `adri_face_test.mp4`
is untouched. New outputs go to `~/workspace/video-mocap/video143/animation/adri/`
as `adri_face_v2.mp4` / `adri_face_v2_render_log.json` and
`adri_face_oface.mp4` / `adri_face_oface_render_log.json`.

## STEP 1 — Notebook A: stills (do this now; no full render yet)

Browser task on Colab (sign in as Mars FMMG, T4 GPU, Internet ON,
Private notebook). Grant these files to the task:
- `colab_adri143_v2_stills.ipynb` (upload/open as the notebook)
- `kaggle-upload/adri143/part_00` … `part_25` → upload into `/content/parts/`
- `face_timeline_v2.json`, `face_timeline_oface.json`, `adri_mapping.json`,
  `apply_face_timeline_v2.py`, `render_lowmem_gpu_v2.py`, `assemble_video.py` → `/content/`
Run all cells in order. It reassembles job.blend (VERIFY size
263,610,451 + SHA-256 e1ca3c6f…46f11 — stop on mismatch), bakes both
blends, renders 10 stills, and ends at the cleanup cell (run cleanup
ONLY after downloading).
DOWNLOAD and bring back to me: `stills_v2/f0001.png, f0144.png, f0175.png,
f0368.png, f0443.png` + `stills_oface/f0001.png, f0144.png, f0368.png,
f0401.png, f0443.png` + `bake_v2.json` + `bake_oface.json` + the two
stills logs. **Do NOT run Notebook B or C until I have viewed the
stills and said go** — the stills are the control for the 2.0 div2 cap
(smile 0.95→1.90 and upper-lip 0.93→1.86 could overdrive; if a still
looks wrong I will adjust per-channel caps and rebuild the timelines
before the full renders).

## STEP 2 — Notebooks B + C: full renders (only after I approve the stills)

Same Colab setup, one notebook per video (each ~70 min, run them
one at a time): B bakes + chunked-renders v2-improved (153 frames) →
`render_v2.mp4`; C bakes + chunked-renders the O-face →
`render_oface.mp4`. Each downloads its mp4 + render log BEFORE
cleanup, deletes job.blend from Colab, verifies deletion. Bring both
mp4s + logs back to me; I ffprobe-verify (153 frames, 384×384, 24 fps)
and view the check frames before the parent shows Jay.

## Hard constraints (do not work around these)

- Colab ONLY. Do NOT fall back to Kaggle backend commits (they die at
  ~60 s, exit 137 — proven 3 times) or to local Blender (Qhala lane
  holds the machine; parallel Blenders get SIGKILLed).
- If Colab asks for phone verification or payment, STOP — that is Jay's step.
- `device_used` in every render log MUST say `GPU:CUDA` (or OPTIX). If
  it says CPU, report that honestly — it is not a GPU render.
- Tongue stays still in both videos (no tongue channel in the tracker
  data). Never fake tongue motion. The O-face is labelled AUTHORED
  everywhere it appears — never present it as tracked motion.
