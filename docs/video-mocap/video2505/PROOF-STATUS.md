# 2505 RTMW proof — status

- **Status: DONE — VERDICT FAIL** (2026-11-08 ~13:20 CST / 19:20 UTC)
- Claim file DELETED; CPU slot free; no track running.
- Track DONE 19:05 UTC (1810.5 s, 6.91 s/f, 262/262). Driver DONE 19:08 UTC. Viewer DONE 19:11 UTC. Overlay watched end to end (6/18 sheets + full-res f30/f150 head crops).
- GATE: PASS (ok-rate 0.707, worst median 9.9, flicker worst body 0.038, teleports 0).
- VIEWER: FAIL — l_heel-l_foot bone cv 0.629 vs bar 0.5 (11 frames). Everything else in viewer passes.
- WATCHED: torso/arms/hips stick and follow the twerk, no flicker visible, NO face drawn anywhere (face-on-back defect gone). LEGS NOT HELD: no knees/ankles/heels/feet drawn in any frame; raw legs teleport, cleaner drops them.
- Face (measured): face-68 median SimCC 5.99; face cluster on head, below shoulders 0/262 frames; pose-nose n=255/262.
- Deliverables: ROLLOUT-2505-RTMW-2026-11-08.md + INDEX-UPDATE.md (updated) in this folder.
- Rollout does NOT proceed to 904 on this proof. Parent decides: SDPose/ViTPose-H second opinion on free GPU, or one probe of 904.
- Reminder: 2504 died at f810/1971 ~18:18 UTC (likely EDQUOT); checkpoint intact — its owner resumes from f810, NOT from 0.
