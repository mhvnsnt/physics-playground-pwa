# MediaPipe tongueOut check — video 143: PROVEN LIMIT, no fix available from MediaPipe here

Date: 2026-11-04. Private only. Nothing pushed to any repo. No paid tools. No guessed URLs. No invented tongue values.

## Verdict, plainly

**MediaPipe does NOT output a `tongueOut` channel for video 143 with the tracker and model file actually in use here — and upgrading MediaPipe does not fix it.**

- There is therefore **no** `v143_face_blendshapes_tongue.csv` with real tongue values, and none was created. Creating one would mean inventing values, copying tongue data from another video, or zero-filling a channel that does not exist — all explicitly forbidden for this job, so none of that was done.
- **tongueOut max / frame: NOT MEASURED, because the category does not exist in the output.** It is not "max 0", and there are not "0 frames above 0". A missing category is not a zero score.
- The tongue IS visibly out in the source video (see "Known tongue moments" below), so this is a real gap: a model test driven only by these blendshapes will have a still tongue unless a tongue layer is authored separately (a separate job, not done here).

## 1. What the existing tracker actually used

`~/workspace/video-mocap/video143/track143.py` (copied from video 142's tracker, input changed to `v143-h264.mp4`):

- **MediaPipe Tasks API Face Landmarker — NOT the legacy Face Mesh API.** It imports `mediapipe.tasks.python.vision`, builds `FaceLandmarkerOptions` with `running_mode=VIDEO`, `num_faces=1`, `output_face_blendshapes=True`, `output_facial_transformation_matrixes=False`, using the bundled model file `face_landmarker.task` in the same folder.
- Tracking input: `v143-h264.mp4` (H.264 working copy), 457 frames at 30 fps, as with the other videos. The original `v143.mp4` was not re-tracked.
- Working combo confirmed again in this job: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` plus `~/workspace/video-mocap/venv/bin/python` (system Python has the numpy/matplotlib clash; the venv without `LD_LIBRARY_PATH` lacks libEGL).

## 2. Installed MediaPipe version and what its output actually contains

Evidence is from the installed library + model run on this VM, not from web claims.

- **Installed in the project venv: MediaPipe 1.2.0** (`~/workspace/video-mocap/venv/`, Python 3.12; `mediapipe.__version__ == "1.2.0"`, pip metadata confirms 1.2.0).
- **Model file:** `~/workspace/video-mocap/video143/face_landmarker.task`, 3,758,596 bytes, md5 `b0e7274907a1644404fef66b28dd6d85`. The identical file (same size, same md5) is copied into video131–video147 and `face-mocap/` — this is one model version across the whole project, not a video-143-only file.
- **No "tongue" string anywhere in the installed MediaPipe 1.2.0 package** (grep over `site-packages/mediapipe/` returned nothing).
- **Original blendshape CSV:** `v143_face_blendshapes.csv` — 457 data rows, header of 55 columns = `frame, t, detected` + **52 blendshape columns, no tongue column**. Its header, in order:

  `_neutral, browDownLeft, browDownRight, browInnerUp, browOuterUpLeft, browOuterUpRight, cheekPuff, cheekSquintLeft, cheekSquintRight, eyeBlinkLeft, eyeBlinkRight, eyeLookDownLeft, eyeLookDownRight, eyeLookInLeft, eyeLookInRight, eyeLookOutLeft, eyeLookOutRight, eyeLookUpLeft, eyeLookUpRight, eyeSquintLeft, eyeSquintRight, eyeWideLeft, eyeWideRight, jawForward, jawLeft, jawOpen, jawRight, mouthClose, mouthDimpleLeft, mouthDimpleRight, mouthFrownLeft, mouthFrownRight, mouthFunnel, mouthLeft, mouthLowerDownLeft, mouthLowerDownRight, mouthPressLeft, mouthPressRight, mouthPucker, mouthRight, mouthRollLower, mouthRollUpper, mouthShrugLower, mouthShrugUpper, mouthSmileLeft, mouthSmileRight, mouthStretchLeft, mouthStretchRight, mouthUpperUpLeft, mouthUpperUpRight, noseSneerLeft, noseSneerRight`

## 3. Re-run / probe result (face-only, full video, both versions)

A face-only probe was run over all 457 frames of `v143-h264.mp4` with the same `face_landmarker.task`, twice:

| Run | MediaPipe | Frames | Blendshapes detected | Categories | `tongueOut`? | Any tongue category? |
|---|---|---|---|---|---|---|
| Project venv | 1.2.0 | 457 | 457/457 | 52, identical list on every frame | No | None |
| Isolated test venv (deleted after the test; main venv untouched) | 1.2.2 (latest on PyPI at check time, per `pip index versions mediapipe`) | 457 | 457/457 | 52, identical list on every frame | No | None |

So **upgrading the pip library from 1.2.0 to 1.2.2, with the same model file, changes nothing**: the category list is fixed by the model, not by the library version. The output count stays 52 because `_neutral` is included and `tongueOut` is not — the "52" in the docs and the "52" here are not the same 52 as ARKit's list.

Note on web claims: some third-party pages list `tongueOut` as part of a 52-blendshape ARKit-style set, and Google's own Face Landmarker guide says only "52 blendshapes" without naming them. Neither overrides the run above. One independent research source even notes `tongueOut` as "zero-filled when absent" — consistent with this finding: the installed model simply does not emit it. Web pages were used only as background; the verdict rests on the two runs above.

## 4. Known tongue moments in video 143 (for context — NOT tracked values)

From the video's own `REPORT.md` and `video143_motion_notes.json` (no new frame ranges invented here):

- Head-and-shoulders face-expression clip, 457 frames, 30 fps, cristongue22: "mouth opened very wide with her tongue out, eyes rolling and glancing side to side, and a puckered-lip pout at the end"; "tongue out in most check frames".
- The prior report already recorded: "MediaPipe's 52 blendshapes have NO tongue channel, so tongue motion is NOT in any CSV here. It would have to be authored separately, never claimed as tracked." This job confirms that statement with a fresh run instead of repeating it on trust.
- Do NOT use `jawOpen` as a tongue proxy: `jawOpen` above 0.6 on 106 frames (per the motion notes) measures jaw opening, not tongue protrusion. No tongue frame list, tongue max, or tongue timing is claimed in this report.

## 5. Options going forward (reported, NOT done)

1. **A different/updated `face_landmarker.task` model** is the only MediaPipe-side route that could in principle add `tongueOut`, since the library upgrade alone did not. No such model was downloaded or tested in this job (no URL guessed, no model swapped into the project), so this is an untested option, not a fix. Any candidate model would need to come from an official MediaPipe source and be re-probed frame-by-frame exactly as above before any claim is made.
2. **Upgrading the project venv 1.2.0 → 1.2.2 is safe for this output** (identical 52-category output on all 457 frames in the isolated test) — but it does NOT add tongue, so it should not be sold as the tongue fix. The main venv was left at 1.2.0.
3. **A non-MediaPipe tongue layer** (authored separately, or a dedicated mouth/tongue detector) is outside this job's scope and was not built. If it is built later, its values must be labelled as authored/detected-by-that-tool, never as MediaPipe `tongueOut`.

Practical note from the isolated test: `/tmp` on this VM is a 512 MB ramdisk and too small for a MediaPipe venv install (it failed with "No space left on device"); the successful isolated venv was built under the home directory instead and removed afterwards.

## 6. Files

New files (distinct names; originals NOT overwritten):

- `~/workspace/face-tongue-wiring/mediapipe-tongueout-report.md` — this report.
- `~/workspace/video-mocap/video143/v143_tongueout_probe_120.json` — full 457-frame probe, MediaPipe 1.2.0: category list, counts, `has_tongueOut: false`.
- `~/workspace/video-mocap/video143/v143_tongueout_probe_122.json` — full 457-frame probe, MediaPipe 1.2.2, plus per-frame scores for sample frames 0, 100, 200, 300, 400, 456: same 52 categories, `has_tongueOut: false`.

Untouched originals (verified after the probes — same files, no rewrite):

- `~/workspace/video-mocap/video143/v143_face_blendshapes.csv` (457 rows, no tongue column)
- `~/workspace/video-mocap/video143/track143.py`, `v143.mp4`, `v143-h264.mp4`, `face_landmarker.task`
- No `v143_face_blendshapes_tongue.csv` exists, deliberately: there are no genuine tongueOut values to put in it.
