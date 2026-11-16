# Pulled (pinned binary): OpenSim 4.6 (musculoskeletal modelling)

- **Upstream:** github.com/opensim-org/opensim-core
- **Pinned:** git commit `963ab4b1d9a7c90df4b88367c573a1c1e9c3242a`; distribution pin: PyPI `opensim==4.6` (wheel set per platform; reference wheel recorded at pull: `opensim-4.6-1-cp311-cp311-macosx_15_0_universal2.whl`, sha256 `bc7664c5bbde991ffa79cafe556a542bca473ace18bb6bfebe1bacb7203f07b2` — bake installs the wheel matching its platform from the same 4.6 release).
- **Licence verdict (primary text): Apache-2.0** — root `LICENSE.txt` (vendored as `LICENSE`), OpenSim's standard Apache grant.
- **Why no source copy:** compiled C++ engine (~257 MB repo); pinned-binary treatment as with MuJoCo.
- **Role in the involuntary stack:** the muscle-activation joint: OpenSim solutions (activation time series per muscle) bias the pipeline's tension channels. `tools/reaction/adapters.py:read_opensim_activations` consumes OpenSim activation exports into `inv_tensionGlobal` offsets — the adapter is the wiring; solved activations bias, never replace, the researched involuntary drivers.
- **Status: PULLED (pinned + hash-recorded) + FORMAT-WIRED (adapter tested). Full musculoskeletal solves are bake work; no solve is claimed here.**

## Files vendored byte-identical (sha256)

- `LICENSE` -- cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30 (11358 B)
