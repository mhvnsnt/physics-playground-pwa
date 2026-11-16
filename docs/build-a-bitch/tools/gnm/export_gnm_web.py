"""Exports the GNM head model to the GNMW web container the vendored
XR Blocks fitter loads (docs/build-a-bitch/vendor/xrblocks-gnm/GNMModel.js).

Adapted from upstream xrblocks/assets-gnm tools/export_gnm_web.py
(Apache-2.0) with two changes of scope, both forced by what we hold:

  * Inputs are our sha256-verified gnm_head.npz (google/gnm-v3, Apache-2.0)
    plus the GNM repo's head_sparse_68.txt landmark definition — the same
    two inputs upstream's exporter reads from a GNM checkout.
  * The semantic-sampler container (gnm_samplers_web.bin) is NOT written:
    the CVAE decoder .h5 files are not part of the gnm-v3 weights release
    we hold, and the fitter does not use the sampler. The UV sidecar IS
    written, exactly as upstream writes it.

Container layout (little endian), per GNMModel.js parseContainer:
  bytes 0..3   magic 'GNMW'
  uint32       format version (1)
  uint32       JSON header byte length
  ...          JSON header (utf-8, space-padded to 4-byte alignment)
  ...          binary sections, each 4-byte aligned, offsets relative to
               the end of the header

Usage:
  python export_gnm_web.py --npz=gnm_head.npz --landmarks=head_sparse_68.txt \
      --out_dir=assets [--expect-sha256=<hex>]

Requires only numpy.
"""

import argparse
import hashlib
import json
import os
import re

import numpy as np

# Per-vertex material ids (priority ordered, later wins). Mirrored from
# upstream export_gnm_web.py.
MATERIALS = ['skin', 'teeth', 'gums', 'tongue', 'scleras', 'irises', 'pupils']

DTYPE_NAMES = {
    np.dtype(np.float32): 'float32',
    np.dtype(np.int8): 'int8',
    np.dtype(np.uint8): 'uint8',
    np.dtype(np.uint16): 'uint16',
    np.dtype(np.int32): 'int32',
}


class ContainerWriter:
  """Accumulates named binary sections and writes a GNMW container file."""

  def __init__(self):
    self.sections = []
    self.blobs = []
    self.offset = 0

  def add(self, name, array):
    array = np.ascontiguousarray(array)
    dtype = DTYPE_NAMES[array.dtype]
    data = array.tobytes()
    self.sections.append({
        'name': name,
        'dtype': dtype,
        'shape': list(array.shape),
        'offset': self.offset,
        'byteLength': len(data),
    })
    pad = (-len(data)) % 4
    self.blobs.append(data + b'\x00' * pad)
    self.offset += len(data) + pad

  def write(self, path, meta):
    # Section offsets are relative to the end of the header; the reader adds
    # the base (12 + header length) itself.
    header = {'meta': meta, 'sections': self.sections}
    header_bytes = json.dumps(header, separators=(',', ':')).encode('utf-8')
    pad = (-len(header_bytes)) % 4
    header_bytes += b' ' * pad
    preamble = b'GNMW' + np.array([1, len(header_bytes)],
                                  dtype='<u4').tobytes()
    with open(path, 'wb') as f:
      f.write(preamble)
      f.write(header_bytes)
      for blob in self.blobs:
        f.write(blob)
    total = len(preamble) + len(header_bytes) + self.offset
    print(f'Wrote {path} ({total / 1e6:.2f} MB)')


def quantize_int8(matrix):
  """Symmetric per-row int8 quantization. matrix: (rows, cols) float32."""
  scales = np.abs(matrix).max(axis=1) / 127.0
  scales = np.maximum(scales, 1e-12).astype(np.float32)
  q = np.clip(np.round(matrix / scales[:, None]), -127, 127).astype(np.int8)
  return q, scales


def group_weight_matrix(groups, names, lookup):
  """Stacks the vertex-group weight rows for the requested group names."""
  index = {n: i for i, n in enumerate(names)}
  return np.stack([groups[index[n]] for n in lookup], axis=0)


def build_render_uvs(triangles, triangle_uvs, num_vertices):
  """Turns GNM's per-corner UVs into per-vertex UVs for a WebGL mesh.

  Verbatim from upstream export_gnm_web.py: seam vertices are duplicated;
  the first num_vertices render vertices stay in GNM order; duplicates are
  appended and carry the index they copy their position from.
  """
  uvs = np.zeros((num_vertices, 2), dtype=np.float64)
  source = np.arange(num_vertices, dtype=np.uint16)
  assigned = np.zeros(num_vertices, dtype=bool)
  duplicates = {}
  extra_uvs = []
  extra_source = []
  uv_triangles = np.array(triangles, dtype=np.int64, copy=True)

  quantized = np.round(triangle_uvs.astype(np.float64), 5)
  for face in range(len(triangles)):
    for corner in range(3):
      vertex = int(triangles[face, corner])
      uv = quantized[face, corner]
      if not assigned[vertex]:
        uvs[vertex] = uv
        assigned[vertex] = True
        continue
      if uvs[vertex, 0] == uv[0] and uvs[vertex, 1] == uv[1]:
        continue
      key = (vertex, uv[0], uv[1])
      index = duplicates.get(key)
      if index is None:
        index = num_vertices + len(extra_uvs)
        duplicates[key] = index
        extra_uvs.append(uv)
        extra_source.append(vertex)
      uv_triangles[face, corner] = index

  if extra_uvs:
    uvs = np.concatenate([uvs, np.array(extra_uvs, dtype=np.float64)])
    source = np.concatenate(
        [source, np.array(extra_source, dtype=np.uint16)])
  if len(uvs) > 65535:
    raise ValueError(f'{len(uvs)} render vertices overflows a uint16 index.')
  return uvs.astype(np.float32), source, uv_triangles.astype(np.uint16)


def main():
  parser = argparse.ArgumentParser()
  parser.add_argument('--npz', required=True, help='Path to gnm_head.npz.')
  parser.add_argument('--landmarks', required=True,
                      help='Path to head_sparse_68.txt from the GNM repo.')
  parser.add_argument('--out_dir', required=True)
  parser.add_argument('--expect-sha256', default=None,
                      help='Abort unless the npz hashes to this value.')
  args = parser.parse_args()

  raw = open(args.npz, 'rb').read()
  digest = hashlib.sha256(raw).hexdigest()
  print(f'npz sha256: {digest} ({len(raw)} bytes)')
  if args.expect_sha256 and digest != args.expect_sha256:
    raise SystemExit(f'npz sha256 mismatch: {digest} != {args.expect_sha256}')

  os.makedirs(args.out_dir, exist_ok=True)
  d = np.load(args.npz)
  num_vertices = d['template_vertex_positions'].shape[0]
  num_joints = d['template_joint_positions'].shape[0]
  identity_dim = d['vertex_identity_basis'].shape[0]
  expression_dim = d['expression_basis'].shape[0]
  print(f'GNM {d["variant"]} v{d["version"]}: {num_vertices} vertices, '
        f'{identity_dim} identity, {expression_dim} expression, '
        f'{num_joints} joints')

  # ---- Quantize the large bases (per-component int8). -----------------------
  identity_basis = d['vertex_identity_basis'].reshape(identity_dim, -1)
  expression_basis = d['expression_basis'].reshape(expression_dim, -1)
  correctives = d['pose_correctives_regressor']  # (9J, 3V)

  identity_q, identity_scales = quantize_int8(identity_basis)
  expression_q, expression_scales = quantize_int8(expression_basis)
  # The v3.0 open-source release ships an all-zero correctives regressor; only
  # export it when it carries signal (upstream behaviour).
  has_pose_correctives = bool(np.abs(correctives).max() > 0)
  if has_pose_correctives:
    correctives_q, correctives_scales = quantize_int8(correctives)

  # ---- Validate quantization error. ----------------------------------------
  rng = np.random.default_rng(0)
  coeff_id = rng.normal(size=(16, identity_dim)).astype(np.float32)
  coeff_ex = rng.normal(size=(16, expression_dim)).astype(np.float32)
  exact = coeff_id @ identity_basis + coeff_ex @ expression_basis
  approx = ((coeff_id * identity_scales) @ identity_q.astype(np.float32) +
            (coeff_ex * expression_scales) @ expression_q.astype(np.float32))
  err = np.abs(exact - approx)
  print(f'Bind-pose int8 error: max {err.max() * 1000:.4f} mm, '
        f'mean {err.mean() * 1000:.5f} mm')
  if has_pose_correctives:
    print('Pose-correctives regressor carries signal; exporting it.')
  else:
    print('Pose-correctives regressor is all zeros; skipping export.')

  # ---- Per-vertex classification maps. -------------------------------------
  groups = d['vertex_groups']
  group_names = [str(n) for n in d['vertex_group_names']]

  component_names = [str(n) for n in d['mesh_component_names']]
  component_weights = group_weight_matrix(groups, group_names, component_names)
  component_id = component_weights.argmax(axis=0).astype(np.uint8)

  material_id = np.zeros(num_vertices, dtype=np.uint8)
  for material_index, material in enumerate(MATERIALS):
    if material == 'skin':
      continue
    weights = group_weight_matrix(groups, group_names, [material])[0]
    material_id[weights > 1e-4] = material_index

  # Project interior eye labels onto the cornea shell (upstream behaviour).
  template = d['template_vertex_positions']
  exterior = np.where(
      group_weight_matrix(groups, group_names, ['eye_exteriors'])[0] > 1e-4
  )[0]
  interior = np.where(
      group_weight_matrix(groups, group_names, ['eye_interiors'])[0] > 1e-4
  )[0]
  if len(exterior) and len(interior):
    d2 = ((template[exterior][:, None, :] -
           template[interior][None, :, :]) ** 2).sum(-1)
    material_id[exterior] = material_id[interior[d2.argmin(axis=1)]]

  region_names = [n for n in group_names if n.endswith('_region')]
  region_weights = group_weight_matrix(groups, group_names, region_names)
  region_max = region_weights.max(axis=0)
  region_id = region_weights.argmax(axis=0).astype(np.uint8)
  region_id[region_max <= 1e-4] = 255

  # ---- Landmarks. -----------------------------------------------------------
  landmark_rows = []
  with open(args.landmarks, 'r', encoding='utf-8') as f:
    for line in f:
      parts = line.split()
      if len(parts) >= 6:
        landmark_rows.append([float(x) for x in parts[:6]])
  landmarks = np.array(landmark_rows, dtype=np.float64)
  landmark_indices = landmarks[:, 0::2].astype(np.uint16)
  landmark_weights = landmarks[:, 1::2].astype(np.float32)
  print(f'Landmarks: {landmark_indices.shape[0]}')

  # ---- UV unwrap. -----------------------------------------------------------
  render_uvs, uv_source, uv_triangles = build_render_uvs(
      d['triangles'], d['triangle_uvs'], num_vertices)
  num_render_vertices = len(uv_source)
  print(f'UVs: {num_render_vertices} render vertices '
        f'({num_render_vertices - num_vertices} seam duplicates)')

  # ---- Write the model container. ------------------------------------------
  writer = ContainerWriter()
  writer.add('template', d['template_vertex_positions'].astype(np.float32))
  writer.add('triangles', d['triangles'].astype(np.uint16))
  writer.add('quads', d['quads'].astype(np.uint16))
  writer.add('template_joints',
             d['template_joint_positions'].astype(np.float32))
  writer.add('joint_parents', d['joint_parent_indices'].astype(np.int32))
  writer.add('skinning_weights', d['skinning_weights'].astype(np.float32))
  writer.add('joint_identity_basis',
             d['joint_identity_basis'].astype(np.float32))
  writer.add('identity_basis', identity_q)
  writer.add('identity_scales', identity_scales)
  writer.add('expression_basis', expression_q)
  writer.add('expression_scales', expression_scales)
  if has_pose_correctives:
    writer.add('pose_correctives', correctives_q)
    writer.add('pose_correctives_scales', correctives_scales)
  writer.add('component_id', component_id)
  writer.add('material_id', material_id)
  writer.add('region_id', region_id)
  writer.add('vertex_uvs', render_uvs)
  writer.add('uv_source', uv_source)
  writer.add('uv_triangles', uv_triangles)
  writer.add('landmark_indices', landmark_indices)
  writer.add('landmark_weights', landmark_weights)

  meta = {
      'model': 'GNM Head',
      'gnmVersion': str(d['version']),
      'variant': str(d['variant']),
      'numVertices': int(num_vertices),
      'numRenderVertices': int(num_render_vertices),
      'numJoints': int(num_joints),
      'identityDim': int(identity_dim),
      'expressionDim': int(expression_dim),
      'identityNames': [str(n) for n in d['identity_names']],
      'expressionNames': [str(n) for n in d['expression_names']],
      'jointNames': [str(n) for n in d['joint_names']],
      'componentNames': component_names,
      'materialNames': MATERIALS,
      'regionNames': [re.sub('_region$', '', n) for n in region_names],
      'bboxMin': [float(x) for x in template.min(axis=0)],
      'bboxMax': [float(x) for x in template.max(axis=0)],
      'hasPoseCorrectives': has_pose_correctives,
  }
  writer.write(os.path.join(args.out_dir, 'gnm_head_web.bin'), meta)

  # ---- UV sidecar. ----------------------------------------------------------
  uv_writer = ContainerWriter()
  uv_writer.add('vertex_uvs', render_uvs)
  uv_writer.add('uv_source', uv_source)
  uv_writer.add('uv_triangles', uv_triangles)
  uv_writer.write(
      os.path.join(args.out_dir, 'gnm_head_uvs.bin'), {
          'model': 'GNM Head UVs',
          'gnmVersion': str(d['version']),
          'variant': str(d['variant']),
          'numVertices': int(num_vertices),
          'numRenderVertices': int(num_render_vertices),
      })


if __name__ == '__main__':
  main()
