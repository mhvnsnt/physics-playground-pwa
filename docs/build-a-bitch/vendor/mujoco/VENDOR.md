# Pulled (pinned binary): MuJoCo 4.0.0 (physics dynamics engine)

- **Upstream:** github.com/google-deepmind/mujoco
- **Pinned:** git commit `c2381c0ecc258d6c207f008cef87d472f26bf77e`; distribution pin: PyPI `mujoco==4.0.0`, wheel `mujoco-4.0.0-py3-none-any.whl`, sha256 `693a48af2b683c8613f750be66c69a3262014becb0f08674730c4d461a2f0a8d`.
- **Licence verdict (primary text): Apache-2.0** — root `LICENSE` (vendored), (c) DeepMind. No additional terms on the PyPI distribution.
- **Why no source copy:** MuJoCo is a compiled engine (155 MB C++ repo). This stack's slim-pull pattern vendors source for pure-Python components and pins compiled engines by exact distribution + hash (same treatment as OpenSim below). Nothing is hand-substituted: the pinned wheel IS the component.
- **Role in the involuntary stack:** the dynamics joint: secondary-motion settling for the reaction system (breath-driven chest motion, soft-tissue lag, tremor) is checked in MuJoCo before numbers are baked into a character's spring chain. The scene built for this is `tools/reaction/chest_dynamics.mjcf` (real −9.81 m/s² gravity per the project's real-physics programme; breath servo fed by the pipeline's `inv_chestRise`, tremor motor fed by `inv_tremor`, spring/damping values recorded in the file).
- **Status: PULLED (pinned + hash-recorded) + SCENE-WIRED. The MJCF is authored against the 4.0.0 schema; stepping it requires the wheel installed in the bake environment (not installed in the proof shell — recorded honestly, not claimed).**

## Files vendored byte-identical (sha256)

- `LICENSE` -- cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30 (11358 B)
