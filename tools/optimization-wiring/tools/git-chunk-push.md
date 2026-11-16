# Git chunked pushes (git 2.43.0, signed in as mhvnsnt)

- Bottleneck: a ~510 MB push died with HTTP 408 after ~21 min; git
  per-file limit is 100 MB; `.gitignore` ignores `*.glb`, so GLBs need
  `git add -f` at exact paths; `git add -A` is banned (it once swept
  in unintended files).
- Wiring: `scripts/push_chunk.sh` (refuses files >100 MB, adds only
  listed files with -f, verifies base HEAD, prints the new commit,
  keeps the commit locally if push fails) + `scripts/split_piece.py`
  (splits to <=95 MB pieces with a manifest of SHA-256s; verify by
  reassembly hash before any split is called landed).
- Measured: push_chunk dry-run refusal of a 101 MB file passes;
  split/verify round-trip passes (see tests/run_tests.sh, 21/21).
- Rule: a push from this wiring job itself is FORBIDDEN — the separate
  land-everything job owns pushes, to avoid colliding with it. This
  job delivers LANDING-MANIFEST.md for it instead.
