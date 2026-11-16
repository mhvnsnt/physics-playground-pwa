#!/usr/bin/env python3
"""Update the v369 GPU package to the FIXED model job GLB.

1. Splits adri-proof/adri_v369_fixed.glb into 10 MB parts under
   kaggle-upload/adri-retarget-v369/ (replacing the old parts, which
   were the 91 MB bald retarget GLB), verifies reassembly byte-for-byte.
2. Updates kaggle_adri_retarget_v369.ipynb + colab_adri_retarget_v369.ipynb:
   cell 3 (reassembly: part count, size, SHA-256) and cell 0 (fixed-model
   note: bare base + hair + eyelashes, no clothes; tattoos: none in the
   original file).
3. Prints the new size/SHA/part count for the STATUS-ADRI.md record.

Usage: python3 update_v369_package.py
"""
import hashlib, json, os, shutil, subprocess, sys

PROOF = os.path.expanduser('~/workspace/video-mocap/retarget-361-375/adri-proof')
GPU = os.path.expanduser('~/workspace/free-gpu-work')
JOB = os.path.join(PROOF, 'adri_v369_fixed.glb')
PARTS_DIR = os.path.join(GPU, 'kaggle-upload', 'adri-retarget-v369')
CHUNK = 10 * 1024 * 1024

assert os.path.exists(JOB), f'job GLB missing: {JOB}'
size = os.path.getsize(JOB)
h = hashlib.sha256()
with open(JOB, 'rb') as f:
    for chunk in iter(lambda: f.read(1 << 20), b''):
        h.update(chunk)
sha = h.hexdigest()
print('job GLB:', JOB, size, 'bytes, sha256:', sha)

# 1. split into parts (replace old)
shutil.rmtree(PARTS_DIR, ignore_errors=True)
os.makedirs(PARTS_DIR, exist_ok=True)
parts = []
with open(JOB, 'rb') as f:
    i = 0
    while True:
        data = f.read(CHUNK)
        if not data:
            break
        name = 'part_%s%s' % (chr(ord('a') + i // 26), chr(ord('a') + i % 26))
        p = os.path.join(PARTS_DIR, name)
        open(p, 'wb').write(data)
        parts.append(name)
        i += 1
print('parts:', len(parts), parts)
# verify reassembly
tmp = os.path.join(PARTS_DIR, '_reassemble_check.glb')
with open(tmp, 'wb') as out:
    for name in parts:
        with open(os.path.join(PARTS_DIR, name), 'rb') as f:
            shutil.copyfileobj(f, out)
h2 = hashlib.sha256()
with open(tmp, 'rb') as f:
    for chunk in iter(lambda: f.read(1 << 20), b''):
        h2.update(chunk)
os.remove(tmp)
assert h2.hexdigest() == sha, 'reassembly SHA mismatch'
print('REASSEMBLY OK:', len(parts), 'parts ->', size, 'bytes, sha matches')

# 2. update notebooks
for nb in ('kaggle_adri_retarget_v369.ipynb', 'colab_adri_retarget_v369.ipynb'):
    path = os.path.join(GPU, nb)
    d = json.load(open(path))
    cells = d['cells']
    # cell 0: fixed-model note appended to the Job paragraph
    src0 = ''.join(cells[0]['source'])
    note = ('\n\n**MODEL FIX (2026-11-06):** the render model is now the FIXED '
            'export — bare base + Hair 1 + Hair 2 + Eyelashes, NO clothes, '
            'textures from the original. The old phone GLB had one mesh and '
            'no hair (that is why the first smoke frame was bald). The v369 '
            'action was transferred onto the fixed rig by bone name (727 '
            'joints, identical order and names — no re-bake). Tattoos: NONE '
            'in the original file — no mesh/object/material/image named '
            'tattoo, nothing painted in the skin textures. Do not invent any.')
    if 'MODEL FIX' not in src0:
        src0 += note
    cells[0]['source'] = src0.splitlines(keepends=True)
    # cell 3: reassembly values
    src3 = ''.join(cells[3]['source'])
    import re
    src3 = re.sub(r"# 2b\. REASSEMBLE job\.glb from the uploaded parts \(the 91 MB GLB",
                  "# 2b. REASSEMBLE job.glb from the uploaded parts (the fixed-model GLB",
                  src3)
    src3 = re.sub(r"assert len\(parts\) == \d+", f"assert len(parts) == {len(parts)}", src3)
    src3 = re.sub(r"assert size == \d+", f"assert size == {size}", src3)
    src3 = re.sub(r"assert sha == '[0-9a-f]+'", f"assert sha == '{sha}'", src3)
    assert str(len(parts)) in src3 and str(size) in src3 and sha in src3, f'cell 3 update failed for {nb}'
    cells[3]['source'] = src3.splitlines(keepends=True)
    json.dump(d, open(path, 'w'), indent=1)
    print('updated', nb, '-> parts', len(parts), 'size', size, 'sha', sha[:12] + '...')

print(json.dumps({'job_glb': JOB, 'size': size, 'sha256': sha,
                  'parts': len(parts), 'part_names': parts}, indent=1))
