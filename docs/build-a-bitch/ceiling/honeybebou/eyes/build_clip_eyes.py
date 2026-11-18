"""Build the Lane 2 eyes proof clip: v2 clip.json with the eyeLook channels
replaced by the iris-measured per-eye yaw/pitch from drive-eyes.json.

Everything else (face ch, tongue, head, arm, corr, cfg) is copied verbatim
from the v2 clip — the ONLY delta is the eyeballs.

Mapping (validated: eye A = image-left = ARKit Right = harness eyeR;
eye B = image-right = ARKit Left = harness eyeL):
  eyeR (A): inward  = +yaw_A -> eyeLookInRight  = rad(inA)/0.30
           outward = -yaw_A -> eyeLookOutRight = rad(-inA)/0.30
           up      = +pit_A -> eyeLookUpRight   = rad(pitA)/0.30
           down    = -pit_A -> eyeLookDownRight = rad(-pitA)/0.30
  eyeL (B): inward  = -yaw_B -> eyeLookInLeft   = rad(inB)/0.30   (inB = -yawB)
           outward = +yaw_B -> eyeLookOutLeft  = rad(-inB)/0.30
           up/down from pitB likewise (eyeLookUpLeft / eyeLookDownLeft).

Channel unit is 0.30 rad (the harness driver gain). Values > 1.0 are allowed
and intentional: the iris-measured canthus cross reaches ~34 deg (1.98 units)
while the ARKit nominal range 0..1 only encodes 17.2 deg. The drivers apply
w raw (no clamp in the harness) — verified by reading buildDrivers().
"""
import json
import math

EYES = '/home/hatch/workspace/_honeybebou-newmodel-20261117/eyes'
SRC_CLIP = '/home/hatch/workspace/_honeybebou-face-20261117/render/hook-www/clip.json'
DRIVE_EYES = EYES + '/drive-eyes.json'
OUT = EYES + '/hook-www/clip.json'

clip = json.load(open(SRC_CLIP))
drv = json.load(open(DRIVE_EYES))
assert len(clip['frames']) == 216 and len(drv['frames']) == 216
GAIN = 0.30

maxch = 0.0
for cf, df in zip(clip['frames'], drv['frames']):
    assert cf['i'] == df['i']
    e = df['eyes']
    yawA, yawB = e['yaw_deg']['L'], e['yaw_deg']['R']
    pitA, pitB = e['pitch_deg']['L'], e['pitch_deg']['R']
    inA, inB = yawA, -yawB
    ch = cf['ch']
    ch['eyeLookInRight'] = math.radians(inA) / GAIN if inA > 0 else 0.0
    ch['eyeLookOutRight'] = math.radians(-inA) / GAIN if inA < 0 else 0.0
    ch['eyeLookUpRight'] = math.radians(pitA) / GAIN if pitA > 0 else 0.0
    ch['eyeLookDownRight'] = math.radians(-pitA) / GAIN if pitA < 0 else 0.0
    ch['eyeLookInLeft'] = math.radians(inB) / GAIN if inB > 0 else 0.0
    ch['eyeLookOutLeft'] = math.radians(-inB) / GAIN if inB < 0 else 0.0
    ch['eyeLookUpLeft'] = math.radians(pitB) / GAIN if pitB > 0 else 0.0
    ch['eyeLookDownLeft'] = math.radians(-pitB) / GAIN if pitB < 0 else 0.0
    maxch = max(maxch, max(abs(v) for k, v in ch.items() if k.startswith('eyeLook')))

import time
# Exec child-process writes are intermittently EPERM-blocked on this VM
# (known flicker, windows of seconds-minutes). Retry the dump until it lands.
for attempt in range(60):
    try:
        json.dump(clip, open(OUT, 'w'))
        break
    except (PermissionError, OSError) as e:
        if attempt == 59:
            raise
        time.sleep(5)
print('wrote', OUT, len(clip['frames']), 'frames')
print('max |eyeLook channel| = %.2f (1.0 = 17.2 deg; canthus cross reaches ~2.0)' % maxch)
for i in (0, 8, 12, 47, 127, 142, 178, 200, 215):
    ch = clip['frames'][i]['ch']
    print('f%-3d InR %.2f OutR %.2f UpR %.2f | InL %.2f OutL %.2f UpL %.2f' % (
        i, ch['eyeLookInRight'], ch['eyeLookOutRight'], ch['eyeLookUpRight'],
        ch['eyeLookInLeft'], ch['eyeLookOutLeft'], ch['eyeLookUpLeft']))
# verify the v2 clip's non-eye channels are untouched (compare against source)
src = json.load(open(SRC_CLIP))
diffs = 0
for cf, sf in zip(clip['frames'], src['frames']):
    for k, v in sf['ch'].items():
        if not k.startswith('eyeLook') and cf['ch'].get(k) != v:
            diffs += 1
print('non-eye channel diffs vs v2 clip:', diffs)
