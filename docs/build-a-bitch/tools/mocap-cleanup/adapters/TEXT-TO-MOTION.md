# Adapter — text-to-motion fill (video mocap + generated, combined) · README pick 9

The owner's combination: when a section of video mocap is missing or
unusable, GENERATE that section from the words — the motion
description written from watching the video — and retarget it into the
gap, instead of shipping the hole or a frozen frame.

- **Quality reference: MoMask** (Guo et al., CVPR 2024) —
  https://github.com/EricGuo5513/momask-codes — residual-quantised
  masked motion generation; best text-motion alignment of its class
  (FID 0.045 on HumanML3D). MoMask++ (SnapMoGen, 2025) is the
  successor to evaluate on the next pass.
- **Unified route: MotionGPT** (Jiang et al.) —
  https://github.com/OpenMotionLab/MotionGPT — motion as a language:
  the same model captions, generates and COMPLETES motion, so a
  description can condition a completion of the tracked prefix/suffix
  rather than a from-scratch generation.
- **Consumes:** the clip's `.motion.md` — one-line summary + emphasis
  words as the prompt, phase table as the timing scaffold — plus, for
  completion mode, the trusted tracked frames around the gap.
- **Emits:** a generated section in HumanML3D-style joint format →
  retarget stage → our body-solve schema, labelled GENERATED in the
  library. It enters the NLA stack (pick 10) as its own strip so the
  seam is a blend, not a cut.
- **Run contract:** GPU session per the ai-animation runbook (Wan
  workflow session can share it). Prompt = description text verbatim;
  seed + prompt + model commit logged beside the output.
- **Metric gate:** generated section must (a) match the description's
  phase timing ±10%, (b) pass the same jerk/skate gates as tracked
  motion after cleanup, (c) survive a watch check — a human (or the
  description author) confirms it reads as the described action.
- **Status:** NOT YET RUN in this tree (adapter + prompt contract
  landed 2026-11-09; first candidate is any clip whose description
  logs an unusable section).
