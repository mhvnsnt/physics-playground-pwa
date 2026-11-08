# Authored pose sequence — SCRUPPY97_AUTHORED_FROM_STILLS_v01

**Label, on every use: AUTHORED FROM STILLS ONLY. Not video mocap. Not tracked.
Not measured.** The machine-readable version is AUTHORED-SEQUENCE.json in this
folder; this file is the human-readable version of the same sequence.

- Length: 5.0 seconds, 120 frames at 24 fps, loopable (frame 120 = frame 0 pose).
- Timing is authored to make a loop. It is NOT a measured beat from any clip.
- Values are 0–1 authored guides for a future drive test, not measurements.
- Tongue stays neutral throughout: no tongue motion is authored from stills.
- Cheek puff/suck is OWED on bone for both models (see MAPPING-ADRI-KIRIKO.md)
  and is NOT driven in this sequence.
- Blink points (frames 40 and 96) are authored placeholders. Real blink timing
  must come from tracked eyeBlink data in a real video (see the mocap blink rule),
  never from these placeholders.

| Beat | Time | Pose (system level) | Still reference | Key authored values |
|---|---|---|---|---|
| 1 | 0.00–0.60 | Neutral standing front, arms at sides, head forward, gaze to camera | S7, S10 | All face values 0 |
| 2 | 0.60–1.20 | Lean forward and return: spine +15° authored, head pitched down-forward, arms down-forward | S3–S6 (lean mid-points) | jawOpen 0.1, browInnerUp 0.1 |
| 3 | 1.20–2.00 | Front bounce, 2 cycles: head bob + torso bounce, arms at sides, gaze to camera | S1 framing only | jawOpen 0.15, mouthPucker 0.2, browInnerUp 0.2, authored blink f40 |
| 4 | 2.00–2.80 | Back view, rear bounce: hip sway + hip bounce, 2 cycles, slight spine arch, arms at sides, face not visible | S8, S9 framing only | hip sway 0.6 authored; face recorded 0 (not visible), NOT authored |
| 5 | 2.80–3.60 | Return to front, seated torso: seated, arms down, head three-quarter | S2 | jawOpen 0.1, mouthPucker 0.1 |
| 6 | 3.60–4.40 | Close-up face beat: jaw open, lips pucker, brow lift, gaze to camera, tongue neutral | S1 framing only | jawOpen 0.35, mouthPucker 0.5, browInnerUp 0.3, authored blink f96 |
| 7 | 4.40–5.00 | Settle to neutral, matching frame 0, ready to loop | S7, S10 | All face values 0 |

## How this would play on a model (when a drive test is run — NOT done here)

1. Adri first, original Kiriko second, each on its own controls
   (MAPPING-ADRI-KIRIKO.md). No Blender render was made in this job.
2. Body motion at joint-group level (head, spine, pelvis/hips, shoulders, arms);
   exact body bone names must be read from the rig before driving — none are
   invented in this document.
3. Jiggle as a spring layer only, tested on the model, never claimed as tracked.
4. If any beat reads wrong on the model (arms, lean, bounce), the authored values
   change and the change is logged — the stills do not overrule what the model shows.

## What this sequence is NOT

- Not the meme clip. No meme clip timing was measured.
- Not a walk, not a dance, not a full-body performance: legs are partial or
  cropped in most stills, so leg motion is not authored as precise.
- Not a substitute for video mocap. It exists so Jay can see the pose flow
  while the real video is still owed.
