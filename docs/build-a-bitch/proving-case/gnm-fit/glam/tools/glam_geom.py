"""GLAM layer geometry prep: lash ribbons + lip-plump offsets + UV position map.

Everything is built on the LANDED v2 fit (PR #131 params, eyeball placement
as in matched_camera_gate_v2.place_eyeballs). Model units are metres.
Outputs (build/):
  lashes.npz        ribbon verts (render space) + tris + per-vertex shade
  lashes.glb        the same ribbons as a standalone toggleable GLB asset
  lip_plump_offsets.npz  model-vert indices + offsets (metres)
  uv_position.npz   1024x1024 UV-space 3D position map of the fitted head
                    (for the makeup painter) + validity mask
  anchors.json      3D anchor polylines (lid margins, brows, lips) + scales
"""
import sys, json, struct
sys.path.insert(0, '/home/hatch/workspace/_gnmfit-20261109/stage/docs/build-a-bitch/tools/gnm')
sys.path.insert(0, '/home/hatch/workspace/_gnmfit2-20261109/work')
import numpy as np
from matched_camera_gate import load_container, forward, barycentric_points
from matched_camera_gate_v2 import place_eyeballs, vertex_normals

C = '/home/hatch/workspace/_gnmfit-20261109/stage/docs/build-a-bitch/tools/gnm/assets/gnm_head_web.bin'
PARAMS = '/home/hatch/workspace/_gnmfit2-20261109/stage/docs/build-a-bitch/proving-case/gnm-fit/angel-fernandez-gnm-params-v2.json'
OUT = '/home/hatch/workspace/_gnmglam-20261109/work/build'

meta, S = load_container(C)
idv = json.load(open(PARAMS))['gnm']['identity']['coefficients']
template = forward(meta, S)
fitted = forward(meta, S, identity=idv)
placed, offsets_mm = place_eyeballs(fitted, template, S)
tris = S['triangles'].astype(np.int64)
normals = vertex_normals(placed, tris)
lm = barycentric_points(S, placed)
IOD = float(np.linalg.norm(lm[36:42].mean(0) - lm[42:48].mean(0)))
print('IOD m', IOD, 'eyeball offsets mm', offsets_mm)

# ---- pass-2 reuse: geometry state (placed/normals/lm) without v1 outputs
def write_glb(path, verts, tris):
    pos = verts.astype(np.float32)
    idx = tris.astype(np.uint32).ravel()
    binbuf = pos.tobytes() + idx.tobytes()
    pad = (4 - len(binbuf) % 4) % 4
    binbuf += b'\x00' * pad
    gltf = {
        'asset': {'version': '2.0', 'generator': 'glam-layer prep_geometry.py'},
        'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'name': 'glam_lashes'}],
        'meshes': [{'name': 'glam_lashes', 'primitives': [{'attributes': {'POSITION': 0}, 'indices': 1, 'material': 0, 'mode': 4}]}],
        'materials': [{'name': 'lash_dark', 'pbrMetallicRoughness': {'baseColorFactor': [0.05, 0.04, 0.04, 1.0], 'metallicFactor': 0.0, 'roughnessFactor': 0.9}, 'doubleSided': True}],
        'buffers': [{'byteLength': len(binbuf)}],
        'bufferViews': [
            {'buffer': 0, 'byteOffset': 0, 'byteLength': pos.nbytes, 'target': 34962},
            {'buffer': 0, 'byteOffset': pos.nbytes, 'byteLength': idx.nbytes, 'target': 34963}],
        'accessors': [
            {'bufferView': 0, 'componentType': 5126, 'count': len(pos), 'type': 'VEC3',
             'min': pos.min(0).tolist(), 'max': pos.max(0).tolist()},
            {'bufferView': 1, 'componentType': 5125, 'count': len(idx), 'type': 'SCALAR'}],
    }
    js = json.dumps(gltf).encode()
    js += b' ' * ((4 - len(js) % 4) % 4)
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(binbuf)))
        f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack('<II', len(binbuf), 0x004E4942)); f.write(binbuf)
