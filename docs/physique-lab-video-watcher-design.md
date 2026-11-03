# Physique Lab — Video Downloader + Motion Watcher: Design Only

**Scope of this document:** Research and design only. No code was written to
`mhvnsnt/physics-playground-pwa`, no video was downloaded into any repo,
no login / age gate / DRM / paywall was bypassed, and no explicit content
is described. All motion output below is physics-only.

**Repo checked at:** `mhvnsnt/physics-playground-pwa`, HEAD
`5a24caa0cbe03cfb540d9f1ade8c80d517a7cf4c` (v18, Physique Lab rebrand).
Identity check: `mhvnsnt`, 48 public repos. Direct file/commit reads work;
GitHub repository search via MCP still returned 502s at the parent check,
so this design is grounded in direct reads, not search.

## 0. What already exists in Physique Lab (grounding)

- Static, framework-free PWA. No build step: `index.html` loads plain
  scripts in order, `sw.js` precaches them — **bump the `sw.js` version
  string whenever a lab file changes** (per `docs/ARCHITECTURE.md`).
- Vendored: three.js r147 (UMD), Rapier (lazy-loaded), Matter.js
  (archive only), marked. **No pose-estimation model is vendored.**
  That is the main implementation decision (see §4, Stage B).
- Labs register as `PhysicsLab.labs[id] = { title, hint, enter(ctx),
  exit(), buildControls(el), update(dt) }` in `lab/lab.js`.
- Jiggle lab: `lab/lab-jiggle.js` — verlet rope anchored at the chain
  root, bones re-posed every frame. Categories (exact lab ids):
  `breast`, `butt`, `thigh`, `belly`, `hair`, `tail`, `skirt`.
  Defaults: `stiffness: 60, damping: 1.4, gravity: 1.0`, gravity
  constant `-9.8`. Size-adaptive factors:
  `iterMul = 1/size`, `dampMul = 1/sqrt(size)`,
  `gravMul = 0.6 + 0.4*size`, size range 0.5 (small/firm) to 2.5 (large/soft).
- Softbody lab: `lab/lab-softbody.js` + `lab/core/xpbd.js` — verlet /
  XPBD blob, distance constraints + volume-preservation (pressure).
  Defaults: `stiffness: 12, damping: 0.12, pressure: 0.8`.
  Strain is `|edge - rest| / rest`, shown as a colour ramp.
- Profiles: `content/profiles/<character>.json`, e.g. Pond:
  ```json
  {
    "id": "pond",
    "jiggle": {
      "stiffness": 62, "damping": 1.5, "gravity": 1.0,
      "sizes": { "breast": 1.0, "butt": 1.0, "thigh": 1.2,
                 "belly": 0.9, "hair": 1.0, "tail": 1.0, "skirt": 1.0 }
    },
    "softbody": { "stiffness": 12, "damping": 0.12, "pressure": 0.8 },
    "ragdoll": { "massScale": 1.0, "friction": 0.6, "restitution": 0.2 }
  }
  ```
  Note in the file itself: these are defaults derived from build,
  not measured parameters — so a watcher must output a *suggested
  patch* for review, never silently overwrite a profile.
- Movesets: `content/movesets/*.json` — moves carry
  `startupF / activeF / recoveryF / hitstunF / blockstunF` (frames).
  Fight sim is a deterministic 60 Hz sim (`lab/lab-fight.js`,
  `lab/core/fight-ai.js`). **Therefore motion notes must carry both
  seconds and 60 fps frame numbers.**
- Humanoid core: `lab/core/humanoid.js` — bone roles / semantic
  roles used by Rig & IK. A pose-based watcher should map to these
  roles, not to ad-hoc bone names.
- Local-device pattern already in the app: `local-models.js` uses
  File System Access API, `<input>` fallback, drag-drop, and
  IndexedDB (`wh-local-models`). The watcher should reuse this
  pattern for importing a notes JSON — it keeps video out of the
  repo and out of the deployed PWA bundle.
- **No `.gitignore` exists at HEAD.** Adding one is a required part
  of this lane, not an optional cleanup.

## 1. Proposed repo file layout (code only)

New files only; no downloaded media, no frames, no credentials,
no model weights in the repo unless the main agent explicitly
approves a vendored, licensed weight file later.

```
.gitignore                                # NEW — see §1.1, required
tools/video-watcher/
  README.md                             # usage, gates, privacy, limits
  cli.py                                # argparse entry point, allowlist + gate check
  download.py                           # yt-dlp wrapper (metadata-first, local output only)
  probe.py                              # ffprobe wrapper: duration, fps, size, codec
  watch.py                              # ffmpeg frame extraction + feature extraction
  physics_notes.py                      # peak / oscillation / stretch / contact math
  schema.json                           # JSON Schema for the notes file (§2)
  validate.py                           # validate notes against schema + ranges
  requirements.txt                      # yt-dlp, ffmpeg (system), opencv-python-headless, numpy
  tests/
    test_physics_notes.py               # synthetic sine-wave recovery tests (no real video)
    fixtures/
      synthetic-notes.json              # expected output for the synthetic test
lab/
  lab-video-notes.js                    # NEW lab: import notes JSON, preview, suggest params
docs/
  VIDEO-WATCHER.md                      # short doc, linked from docs/ARCHITECTURE.md table
examples/
  video-notes/
    synthetic-physics-notes.json        # hand-made, non-real example — NOT from any user link
```

Existing files touched only if the main agent approves the PR:
`lab/lab.js` (register the new lab), `index.html` (script order, only
if the lab needs a new script tag), `sw.js` (version bump),
`docs/ARCHITECTURE.md` (add one row to the lab table).
No change to `content/profiles/*.json` or `content/movesets/*.json`
by the watcher itself — see review gate in §4.

### 1.1 `.gitignore` guardrails (to be added at repo root)

```gitignore
# Video Watcher — local work only, never committed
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

Notes:
- The work directory is the *only* place a downloaded file or an
  extracted frame may land. Default: `tools/video-watcher/work/`,
  overridable by `VIDEO_WATCHER_WORK_DIR` to a directory outside
  the repo (preferred on a shared machine).
- `*.mp4` etc. are deliberately broad: the repo is a static PWA
  and has no legitimate need to commit video. If a future asset
  genuinely needs committing, it must be force-added explicitly
  and reviewed — the ignore rule forces that conversation.
- Cookie / credential files are ignored in every form, and the
  design in §4 forbids using them to bypass a gate (see §3).
- No keys in files: any API key, token, or session value belongs
  in the platform's Secrets / secure flow, never in a committed
  file, exactly as the user already requires for Gemini-style
  secrets. This lane needs **no API key at all** in its default
  (public-only) mode.

## 2. Physics-notes JSON schema

Design principles:
1. **Observed vs. suggested are separate objects.** The watcher
   reports what it measured; a separate `suggested_profile_patch`
   is a proposal. The lab preview shows both side by side.
2. **All amplitudes are normalised**, not raw pixels: divide by a
   reference length measured in the same clip (e.g. standing
   height in the same frame). Pixel amplitudes do not transfer
   between clips, cameras, or characters.
3. **Time is dual:** `t_seconds` and `frame_60fps` (rounded,
   `frame_60fps = round(t_seconds * 60)`), so notes drop directly
   into the 60 Hz fight sim and the moveset frame fields.
4. **Weight is a proxy, labelled as such.** Video alone cannot
   measure mass. `weight_proxy` is a relative tuning hint derived
   from sag + settle time (see §2.1), with `weight_proxy_method`
   and a low confidence unless a real rig mass is supplied.
5. **Every segment carries confidence** and a `method` string, so
   a low-confidence segment is never silently applied.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "type": "object",
  "required": ["schema_version", "source", "clip", "analysis", "regions", "events"],
  "properties": {
    "schema_version": { "type": "string", "const": "physique-lab.physics-notes/1" },
    "source": {
      "type": "object",
      "required": ["kind", "status"],
      "properties": {
        "kind": { "type": "string", "enum": ["url", "local_file", "synthetic"] },
        "url_host": { "type": ["string", "null"] },
        "status": { "type": "string", "enum": ["public", "gated", "failed", "synthetic"] },
        "resolved_canonical_url": { "type": ["string", "null"] },
        "error": { "type": ["string", "null"] }
      },
      "additionalProperties": false
    },
    "clip": {
      "type": "object",
      "required": ["duration_s", "fps_source", "fps_analysis", "width", "height"],
      "properties": {
        "duration_s": { "type": "number", "exclusiveMinimum": 0 },
        "fps_source": { "type": "number", "exclusiveMinimum": 0 },
        "fps_analysis": { "type": "number", "minimum": 1, "maximum": 60 },
        "width": { "type": "integer", "minimum": 1 },
        "height": { "type": "integer", "minimum": 1 },
        "reference_length_px": { "type": ["number", "null"] },
        "reference_length_note": { "type": "string" }
      },
      "additionalProperties": false
    },
    "analysis": {
      "type": "object",
      "required": ["tool", "frame_step", "method"],
      "properties": {
        "tool": { "type": "string" },
        "frame_step": { "type": "integer", "minimum": 1 },
        "method": { "type": "string" },
        "pose_model": { "type": ["string", "null"] },
        "notes": { "type": "string" }
      },
      "additionalProperties": false
    },
    "regions": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["region", "oscillations", "stretch", "confidence"],
        "properties": {
          "region": { "type": "string", "enum": ["breast", "butt", "thigh", "belly", "hair", "tail", "skirt"] },
          "oscillations": {
            "type": "array",
            "items": {
              "type": "object",
              "required": ["t_start_s", "t_end_s", "frequency_hz", "amplitude_norm", "damping_ratio", "settle_time_s"],
              "properties": {
                "t_start_s": { "type": "number", "minimum": 0 },
                "t_end_s": { "type": "number", "minimum": 0 },
                "frame_start_60fps": { "type": "integer", "minimum": 0 },
                "frame_end_60fps": { "type": "integer", "minimum": 0 },
                "frequency_hz": { "type": ["number", "null"], "minimum": 0 },
                "period_s": { "type": ["number", "null"], "minimum": 0 },
                "amplitude_norm": { "type": ["number", "null"], "minimum": 0 },
                "amplitude_peak_to_trough_norm": { "type": ["number", "null"], "minimum": 0 },
                "damping_ratio": { "type": ["number", "null"], "minimum": 0 },
                "settle_time_s": { "type": ["number", "null"], "minimum": 0 },
                "peak_count": { "type": "integer", "minimum": 0 },
                "confidence": { "type": "number", "minimum": 0, "maximum": 1 }
              },
              "additionalProperties": false
            }
          },
          "stretch": {
            "type": "object",
            "required": ["max_ratio", "mean_ratio"],
            "properties": {
              "max_ratio": { "type": "number", "exclusiveMinimum": 0 },
              "mean_ratio": { "type": "number", "exclusiveMinimum": 0 },
              "t_max_s": { "type": ["number", "null"] }
            },
            "additionalProperties": false
          },
          "sag_norm": { "type": ["number", "null"] },
          "confidence": { "type": "number", "minimum": 0, "maximum": 1 }
        },
        "additionalProperties": false
      }
    },
    "events": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["type", "t_seconds"],
        "properties": {
          "type": { "type": "string", "enum": ["contact", "bounce_peak", "direction_reversal", "settle"] },
          "t_seconds": { "type": "number", "minimum": 0 },
          "frame_60fps": { "type": "integer", "minimum": 0 },
          "region": { "type": ["string", "null"] },
          "velocity_before_norm_per_s": { "type": ["number", "null"] },
          "velocity_after_norm_per_s": { "type": ["number", "null"] },
          "confidence": { "type": "number", "minimum": 0, "maximum": 1 }
        },
        "additionalProperties": false
      }
    },
    "suggested_profile_patch": {
      "type": ["object", "null"],
      "properties": {
        "target_character_id": { "type": ["string", "null"] },
        "jiggle": {
          "type": "object",
          "properties": {
            "stiffness": { "type": "number" },
            "damping": { "type": "number" },
            "gravity": { "type": "number" },
            "sizes": {
              "type": "object",
              "additionalProperties": { "type": "number", "minimum": 0.5, "maximum": 2.5 }
            }
          },
          "additionalProperties": false
        },
        "softbody": {
          "type": "object",
          "properties": {
            "stiffness": { "type": "number" },
            "damping": { "type": "number" },
            "pressure": { "type": "number" }
          },
          "additionalProperties": false
        },
        "ragdoll": {
          "type": "object",
          "properties": {
            "massScale": { "type": "number" },
            "friction": { "type": "number" },
            "restitution": { "type": "number" }
          },
          "additionalProperties": false
        },
        "weight_proxy": {
          "type": ["object", "null"],
          "properties": {
            "relative": { "type": "number" },
            "method": { "type": "string" },
            "confidence": { "type": "number", "minimum": 0, "maximum": 1 }
          },
          "additionalProperties": false
        },
        "applied": { "type": "boolean", "const": false },
        "review_note": { "type": "string" }
      },
      "additionalProperties": false
    }
  },
  "additionalProperties": false
}
```

### 2.1 How each field is derived (so the numbers are checkable)

- **Frequency:** peak-to-peak interval in the region's displacement
  series, cross-checked by FFT peak where the series is long
  enough (≥ 8 peaks). `frequency_hz = 1 / mean_peak_interval_s`.
  If peaks are irregular, `frequency_hz` is `null` and the
  individual intervals are the truth — do not average away
  irregular motion into a fake single frequency.
- **Amplitude (normalised):** `(peak - trough) / 2 / reference_length`.
  `amplitude_peak_to_trough_norm` is the full swing, kept
  alongside the half-amplitude so a consumer cannot confuse them.
- **Damping ratio:** logarithmic decrement across successive
  peaks: `delta = ln(A_n / A_{n+1})`, `zeta = delta / sqrt(4π² + delta²)`.
  A larger `zeta` maps to a larger lab `damping` suggestion; the
  mapping table lives in `physics_notes.py` and is tested with
  synthetic data, not hard-coded per clip.
- **Settle time:** time from the largest peak until the envelope
  stays below 10% of that peak.
- **Stretch:** `current_length / rest_length` for the tracked
  segment in each frame; `max_ratio` / `mean_ratio` summarise it.
  This is the same ratio idea as the softbody lab's strain
  (`|edge - rest| / rest`), so a stretch of 1.15 ≈ strain 0.15.
- **Contact:** a frame where vertical velocity changes sign
  while the tracked point is at/near the ground reference, or
  where two tracked regions' trajectories converge and rebound.
  `velocity_before` / `velocity_after` are in normalised units
  per second, so restitution-style reasoning is possible without
  claiming a real-world speed.
- **Weight proxy:** sag under gravity + settle time, relative
  only (e.g. `relative: 1.2` means "settles ~20% slower / sags
  more than the reference character in the same pipeline").
  It must never be written as a kilogram value, and
  `suggested_profile_patch.ragdoll.massScale` may only be
  suggested from it with `confidence < 0.6` unless a real rig
  mass is supplied by the user.
- **Suggested jiggle mapping (starting point, to be tuned by
  test, not asserted):** higher observed frequency + faster
  settle → higher `stiffness` / higher `damping`; larger
  normalised amplitude + longer settle → larger `sizes[region]`
  (clamped 0.5–2.5, the lab's own range) and, via the lab's
  `sizeFactors`, softer iterations and longer settle in the
  sim itself. The exact coefficients must come from the
  synthetic + first-real-clip calibration, and must be recorded
  in `tools/video-watcher/README.md` when chosen.

### 2.2 Minimal example (synthetic — not from any real video)

```json
{
  "schema_version": "physique-lab.physics-notes/1",
  "source": { "kind": "synthetic", "url_host": null, "status": "synthetic",
              "resolved_canonical_url": null, "error": null },
  "clip": { "duration_s": 2.0, "fps_source": 60, "fps_analysis": 60,
            "width": 1280, "height": 720,
            "reference_length_px": 400, "reference_length_note": "standing height in frame" },
  "analysis": { "tool": "tools/video-watcher", "frame_step": 1,
                "method": "synthetic sine-wave fixture", "pose_model": null, "notes": "" },
  "regions": [
    { "region": "tail",
      "oscillations": [{ "t_start_s": 0.0, "t_end_s": 2.0,
        "frame_start_60fps": 0, "frame_end_60fps": 120,
        "frequency_hz": 3.0, "period_s": 0.333,
        "amplitude_norm": 0.05, "amplitude_peak_to_trough_norm": 0.10,
        "damping_ratio": 0.12, "settle_time_s": 1.4,
        "peak_count": 6, "confidence": 1.0 }],
      "stretch": { "max_ratio": 1.08, "mean_ratio": 1.01, "t_max_s": 0.5 },
      "sag_norm": 0.02, "confidence": 1.0 }
  ],
  "events": [
    { "type": "bounce_peak", "t_seconds": 0.5, "frame_60fps": 30,
      "region": "tail", "velocity_before_norm_per_s": 0.4,
      "velocity_after_norm_per_s": -0.3, "confidence": 1.0 }
  ],
  "suggested_profile_patch": null
}
```

## 3. Facebook link check — exact result

**Link checked:** `https://www.facebook.com/share/r/1DsLTdsscA/`
(supplied by the user; this is a share/reel slug, not a canonical
video ID — no video ID, title, duration, or thumbnail can be
stated from it).

**Method used:** one metadata-only text fetch of that exact URL.
No download, no sign-in, no cookie, no other endpoint, no retry.

**Result: NOT resolved publicly by that fetch.**
The fetch failed with: "No public post data is available for
[that URL]. Instagram, Threads and Facebook posts are served only
through Meta's post API — the post may be private, deleted, or
restricted, and it cannot be fetched as a web page."
No source HTTP status was returned by the tool, so the failure
cannot be narrowed further from this check alone: it does **not**
prove, by itself, whether the underlying cause is login-gating,
age-gating, privacy, deletion, or a share-link redirect that the
fetcher cannot follow.

**What was NOT done, and must not be assumed:**
- No bypass was attempted, and no bypass is proposed.
- No content was viewed, downloaded, or described.
- No claim is made that the link "works" or "doesn't work" in
  the user's own logged-in browser — that is a separate check
  the main agent / user would need to run, and it still would
  not authorise downloading gated content into the lane.

**Consequence for the lane:** this link is **not usable as the
first end-to-end test** in its current form. The pipeline in §4
would stop at the gate check with `source.status = "gated"` (or
`"failed"` with the exact extractor error) and produce no notes
rather than fake an analysis.

## 4. Pipeline (public-only, gated = stop)

```
paste URL
  → allowlist: facebook.com, tiktok.com, youtube.com, youtu.be
    (anything else: reject, no download)
  → metadata-only probe: yt-dlp --dump-json --no-download --no-playlist
    - on "login required" / "age" / "private" / "DRM" / "unavailable":
      STOP, write a structured error, no download, no cookie fallback
  → download (local work dir only):
      yt-dlp -f "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b"
             -o "<work>/<safe-id>.%(ext)s"
    Safe-id output template (not the title): avoids the known
    Facebook-Reel failure where a long title becomes an invalid
    filename (yt-dlp issue #15471, seen in research).
  → probe: ffprobe duration / fps / size / codec
  → normalise: ffmpeg fps filter to min(source_fps, 60),
    no upscale, frames to work/ only, deleted by default after
    feature extraction (--keep-frames only for debugging)
  → Stage A (no new model): OpenCV optical-flow / region tracking
    → displacement series → §2.1 math → physics-notes JSON
  → Stage B (only if main agent approves a pose model): pose
    estimator mapped to lab/core/humanoid.js roles and the 7
    jiggle categories → same JSON, with pose_model named and
    confidence lowered where tracking is lost
  → validate: schema + ranges (sizes 0.5–2.5, confidence 0–1,
    fps_analysis ≤ 60, frame numbers consistent with seconds)
  → lab preview: lab-video-notes.js imports the JSON locally
    (File System Access / input fallback, as in local-models.js),
    shows observed vs. current profile, and only on explicit
    user confirmation writes a local profile copy. It never
    commits a profile change by itself.
```

**Explicit non-goals / guardrails:**
- No DRM, paywall, private-content, login, or age-gate bypass.
- No keys, tokens, or cookies in any committed file.
- No downloaded video, frame, or thumbnail in the repo or in
  the deployed PWA bundle. The PWA stays static; the watcher is
  a local tool + a local JSON importer, not a server upload.
- No explicit description or caption output. Output fields are
  the physics fields in §2 only. If a future step needs a
  human-readable summary, it must be generated from those
  numbers (e.g. "3 Hz oscillation, 1.4 s settle"), not from
  viewing notes.
- No copying of any third-party site's code. yt-dlp and ffmpeg
  are used as external tools, invoked by original code in
  `tools/video-watcher/`; their licences must be recorded in
  `docs/THIRD-PARTY-LICENSES.md` at implementation time.

## 5. What still needs the main agent / user to proceed

1. **A usable first test clip.** The Facebook share link above
   does not resolve publicly by the metadata check (§3). Options
   for the main agent to put to the user, in order:
   a. a public, non-gated test video URL (YouTube / TikTok /
      public Facebook) the user has the right to use for this;
   b. a synthetic test video (generated locally, e.g. a
      bouncing / oscillating object) — sufficient to prove the
      pipeline and the §2.1 math end-to-end with zero rights
      or gating questions;
   c. the user confirming, in their own browser, whether the
      share link is viewable to them, and if so supplying its
      canonical reel/watch URL. Even then, if yt-dlp reports
      a gate, the lane stops — the main agent must not turn
      that confirmation into a bypass.
2. **Implementation approval + branch/PR workflow.** Read access
   to `physics-playground-pwa` is verified; write access is not
   yet proven. The main agent must create a branch, and each
   MCP write call will ask for fresh approval. Confirm the
   branch name and whether the first PR is code-only (no lab
   registration yet) or code + lab preview together.
3. **Pose-model decision (Stage B).** Stage A (optical flow)
   can ship without a model. If the user wants bone-chain
   mapping, the main agent must choose and licence-check a
   pose estimator (browser MediaPipe vs. local Python model),
   including where its weights live (never in the repo by
   default) and its accuracy limits on fast / occluded motion.
4. **Calibration of the suggestion mapping.** The §2.1
   jiggle/softbody coefficient table is a starting hypothesis.
   It needs synthetic tests (already in the layout) plus at
   least one real, public clip before any suggested patch is
   trusted for a character profile.
5. **Review gate for profiles.** Confirm that no
   `content/profiles/*.json` change is ever auto-applied from
   watcher output — the user (or a designated reviewer) must
   approve each patch in the lab preview, character by character.
6. **Dependency approval.** yt-dlp, ffmpeg (system install),
   OpenCV (headless), numpy — versions to be pinned at
   implementation time — plus a note in
   `docs/THIRD-PARTY-LICENSES.md`. No other dependency is
   needed for Stage A.
7. **Out of scope for this lane (do not fold in here):** the
   separate collection work (model counts, gender rules, and
   the user-perspective / industry-standard UX audit mentioned
   in the parent transcript). Those need their own design and
   must not block or be mixed into this video-watcher PR.
