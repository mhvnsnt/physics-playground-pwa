# Senses and actuators — standard APIs, off switches, no-ops

## For the game (player-facing)
- Touch (Pointer/Touch events, web standard): tap <300 ms + <10 px +
  raycast = poke; drag = orbit; pinch = zoom; double-tap = frame.
  Implemented and classified in `scripts/senses_actuators.js`
  (classifyTouch tested in node).
- Haptics (Vibration API, web standard): poke 15 ms, press/grab
  30-60-30, switch 20 ms. Off switch (`setHaptics(false)`) and
  unsupported devices = silent no-op, never an error (tested: buzz
  returns false with no navigator).
- Orientation (DeviceOrientation events, web standard): parallax
  clamped to +/-8 degrees. No permission = no events = no fake tilt
  synthesized. Off switch included.
- Camera/gallery (device reads): the game reads the user's own uploads
  only through the app's existing media flow — not wired here, and
  not claimed. Browser live checks (headed phone captures) are a
  parent-agent browser job, not a subagent capability.

## For the agent's own work (pipeline senses/actuators)
- Senses: file/mocap inputs on disk, ffprobe verification, frame
  existence checks, lock files, index arithmetic assertions, GPU probe
  JSON — every input is checked before it is trusted.
- Actuators: Blender renders (queued, chunked), file writes (atomic
  index writes, split pieces with hash manifests), repo pushes
  (chunked, via the land-everything job — NOT from this job),
  browser actions (parent only).
- Every actuator has a safe failure mode: queue aborts instead of
  running parallel, index tool refuses duplicates, push tool refuses
  oversize files, GLB tool refuses to fake an optimization, GPU
  scripts fall back to CPU and print the device actually used.
