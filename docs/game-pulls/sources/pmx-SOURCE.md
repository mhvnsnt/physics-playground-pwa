# PMX / MMD physics format — SOURCE
- Status: PULLED (parser code) + spec documented — mmd-parser/ shallow clone, 1.2 MB, HEAD f1b77f19d4e4021fa66009b42262600bd8cec6d9.
- From: github.com/takahirox/mmd-parser. PMX 2.0/2.1 spec is community-published documentation; MMD itself is freeware; individual models carry their makers' own terms (checked per model at intake).
- Route/license: parser MIT.
- Wiring: ../wiring/pmx-to-fsmp-adapter.md → lab/core/fsmp.js (PMX rigid bodies + 6DOF spring joints become FSMP configs instead of hand-made ones).
