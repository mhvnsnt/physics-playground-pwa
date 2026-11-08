#!/usr/bin/env python3
"""Animation quality-gate record. Visual gates CANNOT be auto-passed.

Usage: qc_animation.py <character> <clip> [--visual-passed] [--note TEXT]
Writes a JSON record with every gate. Gates that need a human/agent eye
(full-body, knees, feet, sliding, hip/shoulder, weight transfer, rig
explosions, proportions, textured final video, frame-by-frame QC) default
to NOT PASSED. Passing --visual-passed asserts a visual inspection was
actually done and must name the video file inspected in --note.
A successful retarget script is NOT proof. Owner-rejected labels
(CLUMSY, INHUMAN, ZOMBIE, LOW_QUALITY_FRONT_UNTEXTURED) are recorded
as-is and are never overwritten by this script.
"""
import json
import sys

GATES = [
    "full_body_not_upper_body_only",
    "correct_left_right_legs",
    "knees_bend_correct_direction",
    "feet_contact_ground",
    "no_sliding_planted_foot",
    "natural_hip_shoulder_movement",
    "correct_weight_transfer",
    "no_rig_explosions_or_disappearing_parts",
    "original_proportions_preserved",
    "full_textured_character_in_final_video",
    "video_proof_and_frame_by_frame_qc",
]


def main():
    if len(sys.argv) < 3:
        print("usage: qc_animation.py <character> <clip> "
              "[--visual-passed] [--note TEXT]", file=sys.stderr)
        return 2
    character, clip = sys.argv[1], sys.argv[2]
    visual = "--visual-passed" in sys.argv
    note = ""
    if "--note" in sys.argv:
        note = sys.argv[sys.argv.index("--note") + 1]
    if visual and not note:
        print("REFUSED: --visual-passed requires --note naming the video "
              "file actually inspected.", file=sys.stderr)
        return 2
    gates = {g: ("PASSED_VISUAL" if visual else "NOT_PASSED")
             for g in GATES}
    rec = {"character": character, "clip": clip,
           "gates": gates,
           "visual_note": note,
           "deliverable": visual and all(
               v == "PASSED_VISUAL" for v in gates.values())}
    # A record with visual=False is a valid record of an unpassed clip;
    # it must never be read as approval.
    print(json.dumps(rec, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
