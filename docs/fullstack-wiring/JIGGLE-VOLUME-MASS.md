# Jiggle / volume / mass — can they be mocapped from video?

Short answer, one paragraph each (the detail and the worked example follow):

- **Jiggle: YES as a proxy, NO as a tissue measurement.** From a 2D clip
  you can measure the oscillation of landmarks and silhouette widths
  after removing whole-body motion (detrending) — amplitude + dominant
  frequency per region. That is a real, repeatable number, and it is
  what this library already calls a "jiggle proxy". It is NOT measured
  tissue displacement: a 2D silhouette cannot separate skin/fat moving
  over muscle from the whole body moving, and a width oscillation can
  be a pose change, a camera move, or a mask glitch. The honest label
  is "detrended oscillation proxy, upper bound on tissue signal".
- **Volume: only as a relative proxy, never as a measurement.** A
  segmentation mask gives widths; widths squared are proportional to
  cross-section area IF framing and pose are fixed. In a moving clip
  they are not fixed, so the proxy swings with viewpoint — in the
  worked example below its IQR alone is 11.6% of its median, which no
  real body does during a hip sway. A volume figure in m^3 from pixels
  alone would be invented. With a calibrated scale (known height,
  calibration object, or depth-camera capture) the same proxy can be
  turned into an estimate with stated error bars — that calibration
  does not exist in this library today.
- **Mass: NO from video alone, YES as a labelled estimate once volume
  is calibrated.** Mass = volume x density, and both inputs are
  problems: volume needs the calibration above, and density is an
  assumption (human body ~1000 kg/m^3 water-like, +/-15% before any
  volume error, and it varies by body composition). Any kilogram
  figure printed from a 2D clip without a calibration step is a
  fabrication. The pipeline therefore reports mass as relative change
  only ("the estimate moves +X% when the proxy moves +X%") until a
  calibrated volume exists — and the estimator script refuses to
  print a kilogram figure without one.

## What we already do (measured, existing library)

- Jiggle proxies: detrended landmark/silhouette oscillation, amplitude
  + dominant frequency per segment (buttocks, thighs, chest, belly),
  in the backfill body-parameter tracks for 82 videos (1–130) and in
  every new video's `*_body_params.csv` since. Label in METHOD.md:
  "jiggle = detrended-motion proxies, not tissue displacement".
- Widths: silhouette mask widths in pixels + normalised units
  (shoulder/chest/waist/hip/thigh/calf), per frame, per region.
- Circumferences: pi x width, labelled ESTIMATE FROM 2D SILHOUETTE
  ONLY in every report — never tape-measure values, never cm.
- Buttock separation: visible / not-visible from silhouette/pose per
  frame only; NOT VISIBLE where the angle does not show it (152:
  "NOT VISIBLE as separation line in side profile").
- What is NOT in any CSV: a tongue column, a cheek/nose channel value
  above 0.0, a depth column in metres, a volume column, a mass column.
  Those absences are data, not oversights to paper over.

## Worked example — video 152, hip sway f70–209 (real files, recomputed)

Source: `~/workspace/video-mocap/video152/v152_body_params.csv`
(1080x1440 portrait, rear-view gym clip, 210 frames, 30 fps, pose
207/210). Method: `scripts/jiggle_volume_mass.py` — 15-frame moving
average detrending, median/MAD (5x) outlier rejection with exclusions
counted, FFT dominant frequency. Run it yourself:

```
python3 scripts/jiggle_volume_mass.py \
  ~/workspace/video-mocap/video152/v152_body_params.csv \
  --lo 70 --hi 209 --fps 30
```

Results (sway segment only, f70–209):

| Quantity | Value | Label |
|---|---|---|
| Hip-centre x, detrended std | 0.0007 (normalised frame width) | PROXY — lateral sway residual after detrending |
| Hip-centre x, peak-to-peak | 0.0043 | PROXY |
| Hip-centre x, dominant freq | 1.55 Hz | sway rhythm, not tissue frequency |
| Hip width (mask), detrended std | 2.74 px on a 268 px mean (~1.0%) | PROXY — width oscillation, upper bound on tissue signal |
| Hip width, peak-to-peak | 18.3 px | PROXY |
| Hip width, dominant freq | 0.93 Hz | sway rhythm (~1 cycle/s) |
| Hip width, outliers excluded | 9 of 138 frames (incl. f70 = 598 px, f75 = 648 px — mask glitches at segment start, where the true width is ~260 px) | counted, not hidden |
| Volume proxy (mean of squared chest/waist/hip widths), median | 57,817 px^2 | RELATIVE INDEX, not m^3 |
| Volume proxy, IQR | 52,692 – 59,419 px^2 (IQR/median 11.6%) | the proxy swings 11.6% inside one sway — a real body does not change volume 11.6% while swaying, so this swing is viewpoint/pose, NOT volume change |
| Volume proxy, min–max | 29,829 – 184,192 px^2 | min/max include mask glitches and pose extremes; never quote min/max as volume range |
| Mass | NOT COMPUTED | no absolute scale in this clip; see formula below |

Reading of the example, plainly: the sway rhythm is real (~1 Hz,
matching the visible hip sway f70–209), and the residual width
oscillation after removing body motion is ~1% — that 1% is the most
that could be tissue jiggle in this clip, and most of it is probably
still pose/camera/mask noise. A jiggle claim bigger than ~1% from
this clip would be inventing signal. The volume proxy's 11.6% IQR
swing is the reason volume is reported as a relative index with an
IQR, never as a single number and never in m^3.

## What 2D video CANNOT give (and what would)

| Wanted | 2D video gives | What would actually give it |
|---|---|---|
| Tissue displacement (mm of skin/fat travel) | silhouette/landmark oscillation proxy only | depth camera (TrueDepth structured light), multi-camera volumetric capture, or a marker/IMU suit on the subject |
| True depth (metres) | relative inverse depth (Depth Anything V2 Small: unit-less, per-image normalised, scale drifts frame to frame) | depth camera, stereo pair, LiDAR, or a calibrated multi-view set |
| True volume (m^3 / litres) | width-squared proxy in px^2 | calibrated volume: same proxy + known height/calibration object + a shape model fitted to the subject (and even then, an estimate with error bars) |
| True mass (kg) | nothing (no scale in frame) | a weigh-in, or calibrated volume x stated density (see formula) |
| Contact force / pressure | nothing (2D proximity is not contact) | pressure sensors, or a physics sim driven by motion (parameters PROPOSED only until Jay confirms) |

## The mass formula, for when a calibrated volume exists

```
mass_kg = volume_m3 x density_kg_m3
density default: 1000 kg/m^3 (water-like human body)
density uncertainty: at least +/-15% before ANY volume error
  (body composition varies: fat ~900, muscle ~1060, bone ~1900 kg/m^3)
total mass uncertainty = volume uncertainty + density uncertainty,
  combined — so a volume proxy with an 11.6% IQR swing already puts
  any mass estimate at +/-25% or worse before composition is counted.
```

That is why the estimator script prints the formula and the relative
rule, and refuses a kilogram figure: a mass number with +/-25%
error, printed without the error, is worse than no number, because
Jay would build physics on it.

## How jiggle/volume/mass wire into the game (once labelled)

- Jiggle proxy -> Wiggle Bones tuning STARTING POINT (spring
  stiffness/damping per region), then tuned by eye on the model in
  bright Cycles proof. The proxy never sets a physics parameter
  directly; Jay confirms every physics change (standing rule).
- Volume proxy -> a RELATIVE size signal only (e.g. "this clip's
  sway segment reads wider than that clip's"), never a body
  measurement, never a repo bio figure. Repo bios use mesh geometry
  from the model files, in American units, method + uncertainty
  labelled — a different, model-side measurement.
- Mass estimate -> only the XPBD/Verlet mass knob's starting range,
  labelled as an estimate with its error, and only after calibration.
  Until then, live defaults stand (jiggle Verlet 60/1.4/-9.8;
  softbody XPBD 12/0.12/0.8) and suggested changes stay PROPOSED.
