# Scruppy97 classic meme motion + back-view motion — system-level definition

Status: RESEARCH + AUTHORED DEFINITION ONLY. No video of the meme motion was found
on disk, and no timing below is measured from a video. Anything timed here is
authored, not tracked (see AUTHORED-SEQUENCE.md).

## Honest search result

Public web search did NOT return a verified canonical definition of one single
"meme motion": no named dance step, no verified clip title, no measured beat or
duration was found from a reliable source. The creator is publicly listed as a
verified adult creator under the handle @scruppy97, but third-party indexes
conflict on appearance details and are not treated as authoritative.
Therefore this document does NOT claim a specific meme clip, song, or step.
It defines the motion from what is recognisable across the stills set plus the
general short-loop meme pattern, and marks every part that is inferred.

## What makes it recognisable (system level, from the stills + loop pattern)

1. Visual signature: teal/green hair, bedroom/living-room setting, direct-to-camera
   framing. The viewer recognises the clip in one frame before any motion starts.
2. Short loop: the meme form is a short, loopable clip (a few seconds, fixed camera,
   one subject, no cuts). Loopability — start pose matching end pose — is what makes
   it reusable as a reaction/meme, not any single pose.
3. Rhythmic bounce: head, torso, and hips moving on a steady beat, with the camera
   fixed so the bounce reads as body motion, not camera motion. Front version:
   head bob + torso bounce + direct gaze. Rear version: hip bounce/sway + slight
   spine arch, arms at sides, back to camera.
4. Lean-and-return: the front lean poses in the stills (S3–S6) are the mid-points
   of a lean-forward-and-return cycle, not held poses. In a real clip the lean
   would be the down-beat and the return the up-beat.
5. Back-view variant: the rear stills (S8–S9) are the back-view form of the same
   bounce — same fixed camera, same steady rhythm, subject facing away, hips as
   the main moving region, arms at sides, no face visible.

## Tracker-channel map (what a real video of each form would track)

| Motion form | Pose channels | Face channels | Hand channels | Jiggle / body-param channels |
|---|---|---|---|---|
| Front bounce (direct camera) | Head pitch/bob, shoulder line, spine lean, torso vertical oscillation | jawOpen, mouthPucker, eyeBlink (tracked timing only from video), eyeLook, browInnerUp/Down | Hands at sides / near hip — wrist + finger landmarks if in frame | Torso silhouette oscillation amplitude + dominant frequency (proxy, not tissue displacement) |
| Front lean-and-return | Spine pitch angle over time, head pitch, shoulder forward shift | Face partly visible when head is down — partial face track, never filled | Arm line, hand placement | Torso lean angle; no jiggle claim while leaning (motion is lean, not bounce) |
| Back-view bounce | Hip sway side-to-side, hip vertical bounce, spine arch, shoulder counter-rotation, weight shift | NONE — face not visible, recorded as 0, never invented | Arms at sides — wrist landmarks if in frame | Hip silhouette oscillation amplitude + frequency (proxy); thigh-gap value only where the silhouette shows it, else not-visible |
| Small full-body standing (S10 form) | Whole-body pose if video existed: head, shoulders, hips, knees, feet | Low detail at this resolution — face track would be thin even in video | Hands at sides | Whole-body sway only; no region jiggle claim at low resolution |

## What is NOT defined here

- No beat (BPM), no exact bounce amplitude in cm, no exact duration: none of these
  can be measured from stills, and none is invented here.
- No specific song, clip title, or platform post is named as "the meme clip":
  none was verified.
- No contact, rhythm, or timing value from any adult act is stated: this study
  covers pose, framing, bounce, and lean only, at system level.
