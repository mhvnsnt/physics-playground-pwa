# Motion Description Protocol — describe it in words, then aim the machines

Owner direction (2026-11-09): "you're watching the videos — you can
explain the mocap in words and see if it makes them better targeted."
A mocap clip without words is unsearchable, uncorrectable and
ungeneratable. Every clip in the library carries a description file
beside it (`<clip>.motion.md`), written from WATCHING the source video
(not from the tracker's numbers), in this structure:

## The template

```markdown
# Motion description — <clip id>
Source: <video / reel link or file> · Performer: <who> · Length: <s @ fps>

## One-line summary
<verb phrase a stranger could act out — this line is the text-to-motion
prompt seed>

## Phases (frame ranges, in order)
| Frames | Facing | What the body is doing |
|---|---|---|
| f0–40 | profile | <plain words: weight, steps, holds> |

## Contacts & weight
- Foot plants: <which foot, which frame ranges; shuffling vs stepping>
- Weight rhythm: <rate Hz if it reads as rhythm; where the sway/bounce peaks>

## Arms & hands
<per phase: held poses, transitions, gestures — with the numbers that
matter (e.g. elbow angle held ~80°, wrist toward camera +0.25 m)>

## Head & facing
<facing sweep, turns, where the head leads or lags the body>

## Emphasis & style words
<the adjectives a generator needs: e.g. "proud, playful, heavy-footed
waddle, gym-flex bravado" — style is data for generation, not decoration>

## Known tracker trouble (filled AFTER first track)
<where the track lies: occlusions, low-visibility joints, the frames the
cleanup stage should distrust — feeds gapfill gating + correction aim>

## Correction log (filled per cleanup pass)
<what was aimed at, which stage, metric before -> after>
```

## How the words get used (the three jobs)

1. **Take selection.** Two takes of the same action? The one whose
   tracked phases match the description's frame ranges wins; the other
   is a named reject, not a silent overwrite.
2. **Correction targeting.** The description says what the motion IS;
   the track is measured against it. If the description says "feet
   shuffling, plants long" and the track shows feet skating, the foot
   lock gets aimed and its skate metric must fall. If the description
   says "elbow dips to ~38° at f90" the filter must NOT smooth that
   transient away — amplitude guards check the named beats survive.
3. **Generation condition.** The one-line summary + emphasis words are
   the prompt for the text-to-motion fill stage (README pick 9) when a
   section is missing or unusable; phases give the generator its
   timing scaffold. Generated fills are labelled GENERATED in the
   library (ai-animation honesty rules) — words never launder a
   generated section into a "tracked" one.

## Rules

- Written from the video, before or blind to the tracker's solve where
  possible — the description is the ground truth the track is judged
  against, so it must not be copied FROM the track.
- Frame ranges are approximate (±5) — they aim work, they are not
  keyframe constraints.
- If you can't see it, say "not visible" — never invent a phase.
- One description per clip, versioned with the clip; corrections append
  to the log, never rewrite history.
