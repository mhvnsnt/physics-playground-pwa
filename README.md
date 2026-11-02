# Physique Lab
A phone-first physics lab in a web page — no build step, open `index.html`.
Models: Scarlett, Madelyn, Pond, Ryusan, Tobi, Menajerii, Megami, Chatur (in `examples/`).
Labs (12): inspect, jiggle, softbody, fluid, ragdoll, face, morph, rig, moveset, fight, funnel, autonomic.
Plus a standalone gesture + almost-VR demo: `lab/gesture-vr-demo.html` (stand-in figure only, NOT a real downloaded model yet — see its banner).
Load a local model: Models tab, device-only (IndexedDB, never uploaded, never committed by the app).
Docs: `docs/gesture-vr-wiring.md`, `docs/fullstack-adult-10-wiring.md`, `docs/physics-sandbox-kinetic-pullin.md`, `docs/physique-lab-stub-audit.md` (28 stub/unwired items, honest status).
Physics defaults: jiggle Verlet rope stiffness 60 / damping 1.4; softbody XPBD stiffness 12 / damping 0.12 / pressure 0.8.
Unreal lane: engine source is `mhvnsnt/UnrealEngine` (release branch, separate repo) — NO Unreal files are in this repo yet, and Aura AI has no Linux installer (Windows/macOS only).
