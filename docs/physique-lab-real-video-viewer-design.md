# Physique Lab — REAL Video Viewer: Continuous 60 Hz+ Watching, Not Stills

Design + implementation plan ONLY. No code was written to GitHub,
no video was downloaded, no gate / DRM / paywall was bypassed,
no explicit description is included. Physics only.

Repo checked at: `mhvnsnt/physics-playground-pwa`, HEAD
`5a24caa0cbe03cfb540d9f1ade8c80d517a7cf4c` (Physique Lab v18).
Static, framework-free PWA, no build step. Scripts load in order
in `index.html`; labs register as
`window.PhysicsLab.labs[id] = { title, hint, enter(ctx), exit(ctx),
update(dt), buildControls(el, ctx) }` in `lab/lab.js`.
Current `Lab.order`:
`inspect, jiggle, softbody, fluid, ragdoll, face, morph, rig,
moveset, fight, funnel, autonomic`.
`sw.js` precaches with `CACHE = 'physics-playground-v18'`
(`skipWaiting()` + `clients.claim()`).
Local-device pattern already proven in `local-models.js`:
File System Access API with `<input>` fallback, drag-drop,
IndexedDB `wh-local-models`, object URLs revoked on switch,
nothing uploaded or committed.

This design extends, and does not replace, the earlier
`physique-lab-video-watcher-design.md` (tools/video-watcher +
`lab/lab-video-notes.js` for imported JSON). That design was
JSON-import only. This one is the viewer itself.

## 0. The core distinction the user asked for

Per-frame stills = the app grabs one image every N seconds,
analyses it in isolation, and throws the motion between frames
away. Timing, phase, damping, and bounce are then guesses.

Continuous watching = the video element plays at native rate,
and a callback fires for *every presented frame*, in order,
with that frame's own timestamp. The tracker keeps state
across frames (previous position, velocity, peak history),
so the output is a time series, not a pile of stills.

Three APIs that are often confused, and which one this uses:

| API | What it gives | Why it is / is not the watcher |
|---|---|---|
| `requestAnimationFrame` (rAF) | One callback per display refresh, typically 60 Hz, tied to the screen, not to the video | NOT sufficient alone. On a 60 Hz screen it cannot prove 90/120 fps source frames, and it fires even when the video has not advanced. Use it only to render the overlay / graph. |
| `HTMLVideoElement.requestVideoFrameCallback` (rVFC) | One callback per *presented video frame*, with `presentationTime`, `expectedDisplayTime`, `width`, `height`, `mediaTime`, `presentedFrames`, `processingDuration` | PRIMARY in-PWA capture. It is the browser's own "a new video frame is on screen now" signal, in playback order, at playback rate. Re-register it inside every callback (it is one-shot). |
| WebCodecs `MediaStreamTrackProcessor` / `VideoDecoder` + `VideoFrame` | Decoded frames independent of display, not capped by screen refresh | OPTIONAL uncapped path (see §3). Needed if the user truly wants >display-refresh analysis in-browser. Otherwise the offline Python companion is the uncapped path. |
| `canvas.captureStream()` / `MediaRecorder` | A re-encoded stream of what was drawn | That is the existing `lab-capture.js` pattern (snapshot / record of the lab canvas). It is output, not input analysis. Do not confuse it with watching. |

Honest limit, stated up front: on a 60 Hz phone screen,
rVFC cannot *display* 120 distinct frames per second — the
screen cannot show them. What rVFC *does* give is every frame
the browser actually presents, with a timestamp and a
`presentedFrames` counter, so drops are measured, not hidden.
For analysis above the display refresh, use either WebCodecs
decode (no display) or the offline companion (§6), which has
no display cap at all. The viewer must log which path was used
and what was dropped, on every run.

## 1. User journey (local video first — the usable path)

1. User opens Physique Lab → Lab → **Video** (new lab, §2).
2. User taps **Open video…** (File System Access picker,
   `<input type="file" accept="video/*">` fallback, drag-drop
   onto the video panel — same pattern as `local-models.js`).
   The file is read in-browser only. It is never uploaded,
   never committed, never added to the deployed bundle.
3. The video plays in a `<video>` element at native rate
   (`playbackRate = 1` for analysis; see §4 for slow-mo rules).
   The tracker starts on play and stops on pause / end.
4. The user defines regions, or picks a preset mapping to the
   7 jiggle categories (`breast, butt, thigh, belly, hair,
   tail, skirt` — exact ids from `lab/lab-jiggle.js`).
   Regions are rectangles / points drawn on an overlay canvas
   aligned to the video element, in *video coordinates*
   (normalised 0–1), not screen pixels, so resize does not
   break tracking.
5. While it plays, a live displacement-vs-time graph draws
   underneath, with peak markers, and the current
   frequency / amplitude / settle estimate updates live.
   Scrubbing the timeline seeks both video and graph together.
6. On pause / end (or on **Export notes**), the viewer
   produces the physics-notes JSON (§5) and offers:
   (a) download JSON locally, (b) save to IndexedDB on-device,
   (c) **Preview as profile patch** — observed vs. current
   character profile, side by side, applied only on explicit
   confirmation, never auto-applied (see §7).
7. **Forget** removes the IndexedDB record and revokes the
   object URL, mirroring `local-models.js`'s Remove behaviour.

No step in this journey requires a network URL, a login,
or a download. That is why local upload is the first usable
path, and why a gated link cannot be substituted for it (§8).

## 2. File layout (code only, no media in repo)

New files only, plus the four touched files listed at the end.
No video, frame, thumbnail, or model weight is committed.

```
.gitignore                                # NEW if not already added by the
                                          # watcher lane — same block as below
lab/
  lab-video.js                            # NEW lab: registers
                                          # PhysicsLab.labs.video, UI, lifecycle
  core/
    video-capture.js                      # NEW: rVFC loop, WebCodecs opt-in,
                                          # frame bookkeeping, drop detection
    video-track.js                        # NEW: ROI + optical-flow / centroid
                                          # tracking, displacement series
    video-notes.js                        # NEW: shared math — peaks, FFT check,
                                          # log-decrement damping, stretch,
                                          # contact, settle (ported, not copied,
                                          # from tools/video-watcher/physics_notes.py)
    video-store.js                        # NEW: IndexedDB 'wh-local-videos'
                                          # (notes + samples only; video Blob
                                          # stored ONLY if user opts in, see §4)
tools/video-watcher/                      # EXISTING design, updated for 60+ fps:
  watch.py                                # UPDATED: fps = min(source, max_fps),
                                          # default max_fps 120, --max-fps flag
  physics_notes.py                        # UNCHANGED schema math, but
                                          # fps_analysis now ≤ 120, not ≤ 60
  schema.json                             # UPDATED: fps_analysis maximum 120,
                                          # capture_path: "rVFC" | "webcodecs" |
                                          # "ffmpeg", dropped_frames, presented_frames
  tests/test_physics_notes.py             # UPDATED: synthetic 90/120 Hz cases
docs/
  VIDEO-VIEWER.md                         # NEW: user doc, limits, gates
examples/
  video-notes/
    synthetic-physics-notes.json          # already in watcher design;
                                          # add a 90 Hz synthetic example here
```

Touched files (only with parent approval, §9):
- `lab/lab.js` — append `'video'` to `Lab.order`, add to
  `Lab.titles` (`video: 'Video Viewer'`), and change the
  silent lab-skip to a visible error row (audit finding:
  `buildPicker` currently skips a failed lab quietly).
- `index.html` — add, after `lab/lab-autonomic.js`:
  `<script src="lab/core/video-capture.js">`,
  `<script src="lab/core/video-track.js">`,
  `<script src="lab/core/video-notes.js">`,
  `<script src="lab/core/video-store.js">`,
  `<script src="lab/lab-video.js">`.
  Order matters: core files before the lab file, lab file
  after `lab/lab.js` (it needs `Lab.ui` and `Lab.ctx`).
  No new markup in `index.html` is required — the lab builds
  its own controls into `#labControls` / `#labView`, as
  every other lab does. The video element + overlay canvas
  live inside `#labView`, NOT in the three.js `#labCanvas`,
  so OrbitControls never fights video gestures.
- `sw.js` — add the five new files to `ASSETS` and bump
  `CACHE` from `'physics-playground-v18'` to
  `'physics-playground-v19'`. Without the bump, users stay
  on the old worker and never see the lab.
- `docs/ARCHITECTURE.md` — one row for the Video lab.

`.gitignore` (required, same block as the watcher lane):

```gitignore
tools/video-watcher/work/
downloads/
*.mp4
*.mov
*.webm
*.mkv
*.m4a
*.mp3
frames/
*.cookies.txt
cookies.txt
.env
*.env
*.key
*.pem
```

The PWA has no legitimate need to commit video, so the
broad `*.mp4` etc. rule is deliberate: any future video asset
must be force-added explicitly and reviewed.

## 3. Playback / capture API details (in-PWA)

### 3.1 The rVFC loop — the heart of "actually watching"

```js
// video-capture.js — sketch, vanilla, no framework
var video = document.createElement('video');
video.playsInline = true;
video.preload = 'metadata';
video.src = URL.createObjectURL(file); // local file only
// NEVER set video.src to a gated share URL here — see §8.

var state = {
  running: false, samples: [], lastPresented: -1,
  dropped: 0, presented: 0, startMediaTime: null
};

function onFrame(now, metadata) {
  if (!state.running) return;
  // metadata: presentationTime, expectedDisplayTime, width,
  // height, mediaTime, presentedFrames, processingDuration
  var delta = (state.lastPresented >= 0)
    ? metadata.presentedFrames - state.lastPresented : 0;
  if (delta > 1) state.dropped += (delta - 1);
  state.lastPresented = metadata.presentedFrames;
  state.presented = metadata.presentedFrames;

  // Draw THIS presented frame, once, to a small offscreen
  // canvas for tracking. Do NOT draw on rAF — that would
  // re-sample the same frame or miss one.
  trackCanvas.getContext('2d').drawImage(
    video, 0, 0, trackW, trackH);
  VideoTrack.step(trackCanvas, {
    mediaTime: metadata.mediaTime,
    presentationTime: metadata.presentationTime,
    presentedFrames: metadata.presentedFrames,
    videoWidth: metadata.width, videoHeight: metadata.height
  });

  video.requestVideoFrameCallback(onFrame); // re-register: one-shot
}
video.addEventListener('play', function () {
  state.running = true; state.lastPresented = -1;
  video.requestVideoFrameCallback(onFrame);
});
video.addEventListener('pause', function () { state.running = false; });
video.addEventListener('ended', function () {
  state.running = false; VideoNotes.finalise(state);
});
```

Rules that make this "watching", not stills:
- **One sample per presented frame, in order.** The
  sample's time is `metadata.mediaTime` (video time), not
  `performance.now()` and not the rAF time. `mediaTime`
  is what makes scrub, pause, and loop correct.
- **Drop accounting is mandatory.** `presentedFrames`
  delta > 1 means the browser skipped frames (decode, CPU,
  or display). Log `dropped_frames` and
  `presented_frames` in every export. A run with >5%
  dropped frames must be flagged low-confidence, not
  silently treated as continuous.
- **Downscale for tracking, never upscale for analysis.**
  Tracking canvas is capped (e.g. 320–480 px wide, aspect
  preserved). The displayed `<video>` stays full-size;
  the tracker works on the small copy. Amplitudes are
  normalised by a reference length measured in the same
  clip (§5), so downscaling does not change the numbers.
- **Pause the three.js lab loop while Video is active,
  or keep it cheap.** `lab.js` only renders while
  `#tab-lab` is active; the Video lab should not also run
  a heavy 3D scene in the background. On `enter`, the
  lab may hide / pause the model; on `exit`, it must
  cancel rVFC, revoke the object URL if the user chose
  Forget, and restore the model lab state.
- **No `setInterval` sampling.** A timer at 16 ms is not
  a video frame, it drifts, and it re-reads the same frame
  on slow devices. If rVFC is unavailable (old browser),
  the lab must say so and offer the offline companion
  instead of silently falling back to a timer.

### 3.2 Above display refresh: WebCodecs opt-in (optional, not default)

If the user wants decoded-frame analysis above the screen
refresh (e.g. a 120 fps source on a 60 Hz phone):

- Feature-detect `window.VideoDecoder` and
  `MediaStreamTrackProcessor`. If absent, hide the option
  with a message — do not fake it with rAF.
- Path: demux the local file (WebCodecs has no demuxer;
  the practical in-browser route is `video.captureStream()`
  → `MediaStreamTrackProcessor` → `VideoFrame` reader, or
  a vendored/approved demuxer — that demuxer choice is a
  separate approval, because it adds a dependency and a
  licence to record). Each `VideoFrame` carries its own
  `timestamp` (microseconds, video timeline) and is closed
  after use (`frame.close()` — leaking frames stalls decode).
- Log `capture_path: "webcodecs"` vs `"rVFC"` in the export,
  so a 120 fps WebCodecs run is never confused with a
  60 fps rVFC run.
- Default stays rVFC. WebCodecs is an advanced toggle,
  off by default, because it is the least-tested path on
  mobile and the easiest to get wrong (frame leaks,
  timestamp units, codec support).

### 3.3 Tracking — Stage A (no pose model vendored) and Stage B (optional)

Stage A — ships first, needs no model, no weights, no licence:
- **Regions:** user-drawn rectangles (or points) on the
  overlay, stored normalised (x, y, w, h in 0–1 video
  coordinates), each mapped to one jiggle category or to
  `custom:<name>`. Preset: the 7 jiggle categories.
- **Per-frame, per-region:** compute a centroid / mean
  motion vector from the downscaled frame. Practical,
  dependency-free method: grayscale block-matching /
  centroid of motion (frame difference inside the ROI,
  thresholded, centroid of changed pixels) plus a
  Lucas–Kanade-style local shift if the ROI is textured.
  This is deliberately simpler than OpenCV — it measures
  *this region moved this far this way*, which is what
  jiggle calibration needs, and it fails visibly (empty
  ROI, low motion energy) instead of inventing a pose.
- **Detrend:** subtract the whole-frame / body-anchor
  motion (a large, user-marked anchor region, or the
  frame's median flow) before measuring a region, or
  body sway will be counted as jiggle. The earlier
  visual-test plan already requires this step.
- **Confidence per region per segment:** motion energy,
  fraction of frames with a valid centroid, and drop rate.
  A region that is occluded, out of frame, or flat for
  >20% of a segment gets confidence < 0.5 and must not
  drive a profile patch.

Stage B — only with separate approval:
- Pose estimator (browser MediaPipe Pose, or a local
  Python model in the companion) mapped to
  `lab/core/humanoid.js` roles and then to the 7 jiggle
  categories. Weights must never live in the repo by
  default; licence, privacy (on-device vs. upload), and
  accuracy on fast / occluded motion must be recorded.
  Stage B output uses the *same* JSON (§5) with
  `pose_model` named and confidence lowered where
  tracking is lost. Stage A must work without it.

## 4. Playback controls, storage, and performance guardrails

- **Controls (in `#labControls`):** Open video…, Play/Pause,
  Seek slider (synced to graph), Speed (analysis at 1×;
  0.25×/0.5× are *inspection only* and must be flagged in
  the export — timing measured at slow speed is not the
  same as timing at 1×), A–B loop (loop start/end for a
  single oscillation), Frame step (pause + step one
  presented frame, using `video.currentTime` + seek, and
  logging that the step was manual), Region editor
  (add / move / delete ROI, preset mapping), Export notes,
  Save on device, Forget.
- **Timeline graph:** a 2D canvas in `#labView` under the
  video, plotting normalised displacement vs. `mediaTime`
  for the selected region, with peak markers. Clicking
  the graph seeks the video to that time; playing the
  video moves a playhead on the graph. This is the
  visible proof that watching is continuous — a stills
  tool cannot draw this graph without gaps.
- **Storage:** IndexedDB `wh-local-videos`, object stores
  `notes` (physics-notes JSON) and `samples` (time series,
  §5). The video Blob itself is stored ONLY if the user
  explicitly opts in ("Keep video on this device"), with
  a size warning — a 1.58 GB-style file will blow the
  quota on many phones, and the lab must say so before
  storing. Default: do not persist the Blob; re-upload
  from the user's device on next visit. This mirrors
  `local-models.js` (device-only, never uploaded) but
  is stricter for video size.
- **Performance:** tracking canvas ≤ 480 px wide, ROI
  count capped (e.g. 8), no per-frame allocations in the
  hot loop (reuse canvases, Float32Arrays), `video`
  element `preload="metadata"` until play, and a
  "Performance" readout: presented fps (presentedFrames
  / elapsed media time), dropped %, and processing
  duration. If presented fps falls below 80% of source
  fps for >2 s, toast a warning and flag the run.
- **Mobile:** `playsInline`, no fullscreen requirement,
  touch drag for ROI, pinch must not fight the video
  panel (the video panel claims gestures, as labs do in
  `lab.js` by returning true from `onPointerDown`).

## 5. Continuous motion data format

Two files, one story. Do not dump frames, do not dump
images. Both use the same physics vocabulary as the
jiggle / softbody labs, so a patch can be compared
apples-to-apples.

### 5.1 Summary: physics-notes JSON (schema `physique-lab.physics-notes/1`)

This is the file the lab preview consumes, and the file
the Python companion already produces. Updated for 60+ fps:

```json
{
  "schema_version": "physique-lab.physics-notes/1",
  "source": {
    "kind": "local_file",
    "url_host": null,
    "status": "local",
    "resolved_canonical_url": null,
    "error": null
  },
  "clip": {
    "duration_s": 12.4,
    "fps_source": 120,
    "fps_analysis": 120,
    "fps_display": 60,
    "width": 1280, "height": 720,
    "reference_length_px": 400,
    "reference_length_note": "standing height in frame, user-marked"
  },
  "analysis": {
    "tool": "lab/lab-video.js + lab/core/video-track.js",
    "capture_path": "rVFC",
    "frame_step": 1,
    "method": "ROI centroid motion, whole-frame detrended",
    "pose_model": null,
    "notes": "Analysis at 1x playback. Dropped 3 of 1240 presented frames (0.2%)."
  },
  "capture": {
    "presented_frames": 1240,
    "dropped_frames": 3,
    "dropped_pct": 0.2,
    "presented_fps_measured": 119.8,
    "playback_rate": 1.0
  },
  "regions": [
    {
      "region": "tail",
      "oscillations": [{
        "t_start_s": 2.0, "t_end_s": 6.0,
        "frame_start_60fps": 120, "frame_end_60fps": 360,
        "frequency_hz": 3.0, "period_s": 0.333,
        "amplitude_norm": 0.05,
        "amplitude_peak_to_trough_norm": 0.10,
        "damping_ratio": 0.12, "settle_time_s": 1.4,
        "peak_count": 12, "confidence": 0.92
      }],
      "stretch": { "max_ratio": 1.08, "mean_ratio": 1.01, "t_max_s": 3.5 },
      "sag_norm": 0.02, "confidence": 0.92
    }
  ],
  "events": [
    { "type": "bounce_peak", "t_seconds": 3.5, "frame_60fps": 210,
      "region": "tail", "velocity_before_norm_per_s": 0.4,
      "velocity_after_norm_per_s": -0.3, "confidence": 0.9 }
  ],
  "suggested_profile_patch": null
}
```

Field rules (from the watcher design, unchanged in spirit):
- Dual time everywhere: `t_seconds` AND `frame_60fps`
  (`round(t * 60)`), so notes drop into the 60 Hz fight
  sim and moveset `startupF / activeF / recoveryF` fields.
  At 120 fps analysis, also keep `frame_analysis` if
  the consumer needs the native index — do not silently
  resample 120 fps data to 60 fps without logging it.
- Amplitudes normalised by `reference_length_px`, never
  raw pixels. Stretch is `current / rest` (so 1.15 ≈
  softbody strain 0.15, as in `lab-softbody.js`).
- Frequency = 1 / mean peak interval, cross-checked by
  FFT where ≥ 8 peaks; `null` if irregular, never a
  fake average. Damping ratio by log-decrement:
  `delta = ln(A_n / A_{n+1})`,
  `zeta = delta / sqrt(4π² + delta²)`.
  Settle = time until envelope stays < 10% of largest peak.
- Weight is a proxy only (sag + settle, relative, never
  kilograms), `massScale` from it capped at confidence
  < 0.6 unless a real rig mass is supplied.
- `suggested_profile_patch.applied` is always `false`
  in the exported file. The lab preview is the only place
  a patch can be confirmed, and it writes a *local*
  profile copy, never a committed file by itself (§7).

### 5.2 Raw time series (for audit, not for the profile patch)

Stored separately in IndexedDB (`samples` store), and
exportable as JSONL on request, so a number in §5.1 can
be traced back to the frames that produced it:

```json
{"t_s": 2.016, "mediaTime": 2.016, "presentedFrames": 242,
 "region": "tail", "x_norm": 0.512, "y_norm": 0.431,
 "dx_norm": 0.0012, "dy_norm": -0.0008,
 "vx_norm_per_s": 0.14, "vy_norm_per_s": -0.09, "confidence": 0.95}
```

One line per presented frame per region. No image data.
If the series is > 100k lines, the export must downsample
for download (every Nth sample, flagged) and keep the full
series only on-device.

### 5.3 How the same schema is produced offline (Python companion)

`tools/video-watcher/watch.py` (updated):
- `ffprobe` → duration, fps, size, codec.
- `ffmpeg -i <work>/<safe-id>.ext -vf fps=min(source_fps, max_fps)
  -q:v 2 <work>/frames/%06d.png` — no upscale, frames in
  `work/` only, deleted by default (`--keep-frames` for debug).
- Default `max_fps = 120` (was 60 in the first design).
  Flag `--max-fps` overrides it. If source > max, log
  the downsample in `analysis.notes` and in `clip`.
- Same `physics_notes.py` math (peaks, FFT, log-decrement,
  stretch, contact, settle) → same `physique-lab.physics-notes/1`
  JSON, with `capture_path: "ffmpeg"` and
  `fps_analysis` = the ffmpeg fps used.
- A 90 Hz and a 120 Hz synthetic test must be added to
  `tests/test_physics_notes.py` (sine-wave fixtures at
  those rates), so the 60+ path is tested, not just claimed.

The PWA and Python outputs are interchangeable at the
JSON level: a notes file from either can be imported by
`lab-video-notes.js` / the Video lab preview, because
`schema_version`, region ids, and dual time are identical.
The only difference is `analysis.tool` and `capture_path`.

## 6. How output feeds jiggle / softbody profiles (review gate)

Current profile shape (verified, `content/profiles/pond.json`):
```json
{
  "id": "pond",
  "jiggle": { "stiffness": 62, "damping": 1.5, "gravity": 1.0,
    "sizes": { "breast": 1.0, "butt": 1.0, "thigh": 1.2,
               "belly": 0.9, "hair": 1.0, "tail": 1.0, "skirt": 1.0 } },
  "softbody": { "stiffness": 12, "damping": 0.12, "pressure": 0.8 },
  "ragdoll": { "massScale": 1.0, "friction": 0.6, "restitution": 0.2 }
}
```
Lab defaults (verified): jiggle `stiffness 60, damping 1.4,
gravity 1.0`, size range 0.5–2.5 with
`iterMul = 1/size, dampMul = 1/sqrt(size),
gravMul = 0.6 + 0.4*size`; softbody `stiffness 12,
damping 0.12, pressure 0.8`.

Mapping (starting hypothesis, to be calibrated by synthetic
+ first-real-clip tests, recorded in `docs/VIDEO-VIEWER.md`
when chosen — not asserted as final):
- Higher observed frequency + faster settle →
  higher jiggle `stiffness` and higher `damping`.
- Larger normalised amplitude + longer settle →
  larger `sizes[region]` (clamped 0.5–2.5), which via
  `sizeFactors` softens iterations and lengthens settle
  in the sim itself.
- Larger stretch ratio → lower softbody `stiffness` /
  higher `pressure` trade-off, shown as a range, not a
  single value, until calibration data exists.
- Contact / bounce events → `ragdoll.restitution` hint
  only, with confidence from the event confidence.

Review gate (non-negotiable):
1. Video lab shows: observed (from JSON) vs. current
   profile (from `Lab.currentProfile` / `content/profiles/`)
   vs. suggested patch, side by side, per region.
2. User picks a target character and confirms, region by
   region or whole-patch, in the lab UI.
3. Only then does the lab write a *local* profile copy
   (IndexedDB / download). It never writes
   `content/profiles/*.json` in the repo, never commits
   a profile change, and never auto-applies on import.
   A repo profile change, if wanted later, is a separate
   PR with its own approval.
4. Low-confidence regions (confidence < 0.5, or dropped
   > 5%, or ROI occluded > 20%) are shown greyed out
   and cannot be confirmed until re-measured.

This is what "wired into the repo" means here: the
*viewer code and the profile-preview logic* live in the
repo; the *video and the measured profile* live only on
the user's device until they explicitly choose otherwise.

## 7. (Renumbered in text: §6 is the gate; this is the checklist)

## 8. Local video vs. gated Facebook share link — why they are different paths

Local file (usable first path):
- Source kind: `local_file`. No network, no metadata probe,
  no allowlist, no yt-dlp. The user already has the file
  on their device and chooses to open it. The viewer reads
  it via Blob URL, in-browser only.
- What can go wrong: unsupported codec, file too large
  for IndexedDB if the user opts to keep it, or a
  dropped-frame run on a slow phone. All three are
  reported in the UI, not hidden.

Gated share link (not a substitute):
- Earlier check (metadata-only fetch, no download, no
  sign-in, no cookie, no retry) of
  `https://www.facebook.com/share/r/1DsLTdsscA/` did NOT
  resolve publicly: "No public post data is available…
  the post may be private, deleted, or restricted."
  No HTTP status was returned by that tool, so the cause
  (login / age / privacy / deletion / redirect) was not
  proven by that check alone — and must not be guessed.
- The viewer / watcher pipeline for a URL must therefore
  be: allowlist (facebook.com, tiktok.com, youtube.com,
  youtu.be) → metadata-only `yt-dlp --dump-json
  --no-download --no-playlist` → on login / age /
  private / DRM / unavailable: STOP with a structured
  error (`source.status: "gated"` / `"failed"`, exact
  extractor error), no cookie fallback, no download,
  no notes, no fake analysis.
- Even if the user can view that link in their own
  logged-in browser, that does NOT authorise downloading
  gated content into this lane, and it does NOT turn
  the share slug into a local file. The correct user
  actions are, in order: (a) send a public, non-gated
  URL they have the right to use, (b) upload the video
  file locally (the §1 path), or (c) supply a canonical
  reel/watch URL — and even then, if yt-dlp reports a
  gate, the lane stops. The viewer UI must offer (a)
  and (b) as buttons on the gated-error screen, not a
  dead end.
- No keys, tokens, or cookies in any committed file,
  and no cookie file in `work/` that could be used to
  bypass a gate. The `.gitignore` block in §2 exists
  for exactly this reason.

## 9. What needs user / parent approval to implement

Do not start the PR until these are confirmed, in order:

1. **Branch + PR scope.** Branch name (suggest
   `feat/video-viewer` or the parent's naming), and
   whether the first PR is (a) viewer lab only, or
   (b) viewer lab + Python `max_fps` update together.
   Recommendation: (b) together, because the schema
   change (`fps_analysis ≤ 120`, `capture` block) must
   land in both places or imports will disagree.
2. **Lab registration + sw.js bump.** Approve adding
   `'video'` to `Lab.order` / `Lab.titles`, the five
   script tags in `index.html`, the five files in
   `sw.js` `ASSETS`, and the `v18 → v19` cache bump.
   Without the bump, the lab will not reach existing
   PWA users.
3. **Visible-error rule.** Approve changing the silent
   lab-skip in `buildPicker` to a visible error row
   for the Video lab (and, if the parent agrees, for
   all labs — that is a small, separate behaviour change).
4. **Pose-model decision (Stage B only).** Stage A ships
   without a model. If Stage B is wanted, approve the
   model (browser MediaPipe vs. local Python), its
   licence, where weights live (never in repo by
   default), and its on-device vs. upload privacy.
   Do not bundle Stage B into the first PR by default.
5. **WebCodecs demuxer decision (optional).** If the
   uncapped in-browser path is wanted, approve the
   demuxer / dependency and its licence, or accept
   rVFC + offline Python as the 60+ paths and leave
   WebCodecs out of v1.
6. **Calibration + first test clip.** Approve the
   synthetic 90/120 Hz fixtures, and a first real test
   clip via the local-upload path (§1) or a public,
   non-gated URL — not the gated Facebook share link
   (§8). No profile patch is trusted until synthetic
   + first-real-clip calibration is recorded.
7. **Review-gate confirmation.** Confirm §6: no
   `content/profiles/*.json` change is ever
   auto-applied from viewer output; each patch is
   approved region-by-region in the lab preview, and
   any repo profile change is a separate PR.
8. **Dependency / licence notes.** No new PWA
   dependency for Stage A (vanilla + three.js already
   vendored). For the companion: yt-dlp, ffmpeg
   (system), OpenCV headless, numpy — versions pinned
   at implementation, plus a `docs/THIRD-PARTY-LICENSES.md`
   entry. No API key is needed in public-only / local
   mode.

## 10. Test plan for the viewer itself (before it is trusted)

- Synthetic clip (generated locally, e.g. a bouncing /
  oscillating object at known 3 Hz, 90 fps and 120 fps):
  viewer must recover frequency within ±20%, amplitude
  within ±25%, settle within ±30% (starter tolerances
  from the visual-test plan, to be replaced by
  calibration data).
- Drop test: throttle CPU / play a 120 fps clip on a
  60 Hz device — viewer must report dropped % and
  flag low confidence, not claim 120 fps capture.
- Scrub test: seek to a known event time — graph
  playhead, video frame, and sample `mediaTime` must
  agree within one frame.
- Forget test: after Forget, IndexedDB record and
  object URL are gone, and a reload does not restore
  the video.
- Gated-link test: paste the Facebook share link (or
  any gated URL) into the URL path — viewer must stop
  with the structured gated error and offer local
  upload / public URL, with no download attempt and
  no notes file produced.
- Profile-preview test: import a synthetic notes JSON
  — preview shows observed vs. current vs. suggested,
  and *no* profile file changes until the user confirms.

## 11. What this design does NOT do

- It does not download, upload, or commit any user video.
- It does not bypass a login, age gate, DRM, or paywall.
- It does not add a server, an API key, or a pose-model
  weight to the repo.
- It does not auto-tune a character. It measures, it
  suggests, and the user confirms.
- It does not claim that a 60 Hz screen *shows* 120 fps.
  It claims, precisely, that rVFC measures what was
  presented, WebCodecs / ffmpeg measure what was
  decoded, and drops are logged in both cases.
