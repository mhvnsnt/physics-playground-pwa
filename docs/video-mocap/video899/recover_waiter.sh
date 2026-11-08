#!/bin/bash
# 899 face-recovery retry waiter (launched 2026-11-08 ~05:45 UTC by the 899 restart agent).
# Context: the recover stage died twice silently under VM load (RTMW tracks + Blender
# feet-end render + pipelines for 888/901/2503 running, ~900 MB RAM available).
# This waiter waits for a quiet VM, runs --only recover once, and if faces were
# recovered refreshes overlay + gate + viewer and appends the outcome to the ROLLOUT file.
D=/home/hatch/workspace/video-mocap/video899
LOG=$D/recover_retry.log
echo "$(date -u): waiter started" >> "$LOG"
for i in $(seq 1 38); do
  avail=$(free -m | awk '/^Mem:/ {print $7}')
  rtmw=$(pgrep -f track_rtmw.py | wc -l)
  if [ "$avail" -ge 2000 ] && [ "$rtmw" -eq 0 ]; then break; fi
  sleep 120
done
echo "$(date -u): launching recover (avail=$(free -m | awk '/^Mem:/ {print $7}')MB, rtmw=$(pgrep -f track_rtmw.py | wc -l))" >> "$LOG"
cd /home/hatch/workspace/video-mocap || exit 1
LD_LIBRARY_PATH=/home/hatch/workspace/video-mocap/lib OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 \
  /home/hatch/workspace/video-mocap/venv/bin/python -u mocap_pipeline.py video899 --only recover >> "$D/pipeline_run2.log" 2>&1
echo "recover EXIT=$?" >> "$LOG"
python3 - "$D" >> "$LOG" 2>&1 <<'PY'
import json, os, subprocess, sys
d = sys.argv[1]
try:
    r = json.load(open(os.path.join(d, 'v899_face_recovery.json')))
except Exception as e:
    print('no face_recovery.json:', e); sys.exit(0)
print('recover result:', json.dumps(r))
if r.get('recovered', 0) > 0:
    env = dict(os.environ, LD_LIBRARY_PATH='/home/hatch/workspace/video-mocap/lib',
               OMP_NUM_THREADS='2', OPENBLAS_NUM_THREADS='2', MKL_NUM_THREADS='2')
    py = '/home/hatch/workspace/video-mocap/venv/bin/python'
    for args in (['-u', 'mocap_pipeline.py', 'video899', '--only', 'overlay,gate'],
                 ):
        p = subprocess.run([py] + args, cwd='/home/hatch/workspace/video-mocap',
                           env=env, capture_output=True, text=True)
        print(' '.join(args), 'EXIT=', p.returncode)
        print((p.stdout + p.stderr)[-2000:])
    v = subprocess.run([py, '-u', '/home/hatch/workspace/video-viewer/viewer.py', 'analyze',
                        'video899/v899_overlay_v2.mp4', '--pose-csv', 'video899/v899_pose.csv',
                        '--face-csv', 'video899/v899_face_mesh.csv',
                        '--out-dir', 'video899/viewer/', '--sheets'],
                       cwd='/home/hatch/workspace/video-mocap', env=env,
                       capture_output=True, text=True)
    print('viewer EXIT=', v.returncode)
    print((v.stdout + v.stderr)[-2000:])
    # merge viewer into gate JSON
    g = json.load(open(os.path.join(d, 'v899_gate_v2.json')))
    vg = json.load(open(os.path.join(d, 'viewer', 'viewer_gate.json')))
    g['viewer'] = vg
    json.dump(g, open(os.path.join(d, 'v899_gate_v2.json'), 'w'), indent=1)
    print('refreshed overlay+gate+viewer; new viewer verdict:', vg.get('viewer_verdict'))
    with open(os.path.join(d, 'ROLLOUT-899-2026-11-07.md'), 'a') as f:
        f.write('\n## Face-recovery retry (background waiter, %s)\n' % __import__('datetime').datetime.now(__import__('datetime').timezone.utc).strftime('%Y-%m-%d %H:%M UTC'))
        f.write('- Recovered %d face frames (runs kept: %s); after_face=%s.\n' % (r.get('recovered'), r.get('runs_kept'), r.get('after_face')))
        f.write('- Overlay + gate + viewer re-run; new viewer verdict: %s.\n' % vg.get('viewer_verdict'))
else:
    with open(os.path.join(d, 'ROLLOUT-899-2026-11-07.md'), 'a') as f:
        f.write('\n## Face-recovery retry (background waiter)\n- Recovered 0 face frames; face stays 0/450. No overlay/gate/viewer refresh needed.\n')
    print('0 faces recovered; nothing to refresh')
print('waiter done')
PY
echo "$(date -u): waiter done" >> "$LOG"
