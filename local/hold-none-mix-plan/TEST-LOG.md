# Mix-plan test log — what was actually run, 2026-11-02

Plain simple language. This subagent did NOT push to GitHub. The parent
pushes and fills in commit IDs in `docs/chimera-pullin-10-20.md`.

## Node tests (this VM, Node v24.22.1)

Run from `mix-plan/code/`: `node --test chimera-mix.test.js`

Result: **15 tests, 15 pass, 0 fail.** Covers: core clamp/adult gate/
spring settle; maker physics; groups (invite/accept/leave/rivalry);
VR fallback in Node; Yarn runner; Smart slots; Mixamo map; GLB header;
vector store; look board; modding adapter; mocap validate; Live Link
Face data; day replay / capture / KO / care / biomech / notes / presets;
Rapier adapter (reports unavailable when the package is not installed —
that is the honest result in the plain test run, not a failure).

## Rapier, real (separate check, /tmp install)

`@dimforge/rapier3d-compat@0.21.0` installed into `/tmp/rapier-mix`
(not into this folder, not into a repo). `rapierDrop()` result:
`{"available":true,"restY":0.4999,"expectedRestY":0.5,"pass":true}`.
Same rest height as the earlier tools-job drop test.

## GLB, real (separate check)

`../phone-glbs/goldenthumbs_phone.glb` header: glTF version 2,
declared length 711760, actual length 711760, matching. This checks the
header only; it is not a load test on a phone.

## Blender selftests (tables/math only — no Blender on this VM)

- `python3 code/blender/rigify-wiggle-check.py --selftest` — PASS
- `python3 code/blender/diffeomorphic-mhx-check.py --selftest` — PASS
- `python3 code/blender/measureit-profile.py --selftest` — PASS

These test tables and maths. They do NOT prove Rigify, Wiggle 2,
Diffeomorphic, or MeasureIt work in Blender 5.2. That run is still owed.

## scrcpy / ADB check (this VM)

`sh code/scripts/adb-check.sh` result: `adb: NOT-FOUND`,
`scrcpy: NOT-FOUND`. No device is claimed. A real mirror needs a
machine with Android Platform Tools + scrcpy, a real Android phone,
USB debugging on, and the user tapping Allow on the phone.

## Deployable build

- File in this folder: `build/chimera-mix-build.html` (5,336 bytes,
  single file, no server, no login, no model/game file). Its inline
  JavaScript was extracted and passed `node --check`.
- Temporary file link (anyone with the link can open it until it
  expires): https://muse.ai/files/1410076598863301/1121688413799662/6rkvmlfdm5tv7jqnglum97jl/chimera-mix-build.html
- Expires: 2026-11-05 02:42 UTC. After that, serve `build/` statically
  from the private repo for a permanent link — the parent owns that step.
- Live-browser test of the build (tap the buttons on a real phone) was
  NOT done by this subagent (generic subagents cannot operate a live
  browser). That is the parent's verification step, not a claimed pass.

## What was NOT tested (repeat, so it is not lost)

No Unreal Editor build, no OpenXR session, no Live Link Face stream,
no WebXR immersive session, no MediaPipe camera loop, no Mixamo
download, no Blender run, no phone load test, no scrcpy mirror.
Each is listed as a gap with its machine in the pull-in doc.
