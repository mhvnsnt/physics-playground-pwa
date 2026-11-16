# Staged patch outlines — game systems (research, not applied)
Concrete staged code already exists in the gap-fill job — use it, do not duplicate it:
- Neighbour switch + building push-out: ~/workspace/gap-fill-work/game-code/stage/lab/lab-menus-v6-world.js (switch bar #v6SwitchBar, 900 ms easeInOutCubic camera blend, BUILDINGS AABBs + MTV push-out, tests 20/20 + menus-v6 67/67). Status: FIXED-STAGED, NOT-PROVEN-LIVE — needs a headed phone check after landing.
- Phone-proof procedure: ~/workspace/gap-fill-work/game-code/stage/phone-proof/PHONE-PROOF-PROCEDURE.md + phone-proof.mjs (Pixel 7 / iPhone 14 / Galaxy S22, cache check first). Status: STAGED PROCEDURE ONLY — a live-browser/phone run is still owed; this research job cannot operate a live browser.
- PR #41/#42/#43 reconciliation + PR #19/#20 reconciled AGENTS.md: ~/workspace/gap-fill-work/game-code/stage/pr41-reconciled/ + pr19-20-reconciled/. Nothing merged by either job.
Research outlines from area-c (generic paths, to be adapted to the real v6 files above, not landed as-is):
- Character select: one selectedModelId source of truth; one persistent preview scene, swap only the GLB group; touch thresholds tap <~300 ms + <~10 px + raycast hit = poke, drag >=10 px = orbit, pinch = zoom, double-tap = frame from bounding box; OrbitControls damping 0.05, polar clamp, distance from bounding-sphere radius.
- Saves: 3 versioned slots, headers localStorage, bodies IndexedDB, save on meaningful events only, corrupt slot quarantined, load uses the same camera blend as neighbour switch.
- Relationships: per-neighbour fondness (slow), trust (domain-specific), mood (short-term/decaying), daily poke/talk caps, threshold-only milestones — not one meter.
- Interaction: raycast an explicit selectables array only; dent (input-driven) and jiggle (spring-driven) kept separate and summed; press ~0.5 s, dent ramp 0.12-0.18 s, settle 0.8-1.2 s with 1-2 overshoots, clamped dt.
