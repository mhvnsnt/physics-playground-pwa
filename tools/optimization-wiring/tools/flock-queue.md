# flock job queue (util-linux flock)

- Bottleneck: parallel Blender jobs OOM-killed each other on a 7.7 GB
  VM, and a VM restart killed jobs with no checkpoint.
- Wiring: `scripts/blender_queue.sh` — an exclusive flock on a lock
  file, 60-min wait, then abort rather than run in parallel. This is
  the standard mechanism, not a hand-rolled PID file (PID files lie
  after a restart; flock releases when the holder dies).
- Measured: lock-wait behaviour tested (second job waited ~2 s for a
  3 s holder and then ran; log shows "lock acquired").
- Companion rule: every long job writes progress per unit (per frame,
  per video, per piece) so a restart resumes instead of restarting —
  render_chunk.py (per frame), index_atomic.py (per entry), split_piece
  (per piece), download_route.py (per form, FAILED record on failure).
