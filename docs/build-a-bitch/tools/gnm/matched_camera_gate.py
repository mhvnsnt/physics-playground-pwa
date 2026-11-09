"""Matched-camera likeness gate for GNM fits.

Renders a fitted GNM head (and the unfitted template, as the OFF baseline)
through the same matched cameras the Western Heart pilot-2 lane gated its
Blender renders with, tracks each render with MediaPipe FaceLandmarker, and
scores it with that lane's gate math, copied verbatim from its gate.py:

  * similarity-align the render's 478 tracked 2D landmarks onto the
    reference landmarks on a fixed anchor set;
  * per-landmark error = distance / reference face width x 100 (%);
  * report the mean over all 478 points plus per-region means
    (oval_jaw, lips, eye_L, eye_R, brow_L, brow_R, nose).

Cameras (from the pilot lane's cam_specs.json / shots JSONs, glTF space):
  front: view direction tilted up 4.8 deg (camera below the target line),
         fov 55, portrait aspect 0.5625;
  q34:   azimuth +52 deg, level, fov 55 (the mirrored -52 render is also
         gated; the reference decides which side is which, and both
         numbers are reported).

References:
  front: angel_identity.json landmarks2d (Procrustes mean of the neutral
         frames f0002 + f0004), anchors [33, 263, 133, 362, 1],
         face width = the sheet's face_w.
  q34:   angel_track.json frame 482_f003.png landmarks,
         anchors [263, 362, 1, 2, 152],
         face width = |A234 - A1| + |A263 - A1| (the lane's definition).

Pass bar (the standing face standard): mean error <= 3%.

The mesh vertices are computed from the GNMW container exactly as the
vendored GNMModel.js computes them at zero pose (bind == world when all
joint rotations are zero), from the int8-quantized bases — the gate scores
the artifact that ships, not the float npz.

Usage:
  python3 matched_camera_gate.py \
    --container=assets/gnm_head_web.bin \
    --params=proving-case/gnm-fit/angel-fernandez-gnm-params-v1.json \
    --track=/path/to/angel_track.json \
    --identity=/path/to/angel_identity.json \
    --ref-images=/path/to/angel_frames_dir \
    --model=/path/to/face_landmarker.task \
    --out=proving-case/gnm-fit
"""

import argparse
import json
import struct

import numpy as np


# --------------------------------------------------------------------------
# GNMW container (format per vendor/xrblocks-gnm/GNMModel.js parseContainer)
# --------------------------------------------------------------------------

DTYPES = {
    'float32': np.float32, 'int8': np.int8, 'uint8': np.uint8,
    'uint16': np.uint16, 'int32': np.int32,
}


def load_container(path):
    raw = open(path, 'rb').read()
    assert raw[:4] == b'GNMW', 'not a GNMW container'
    version, header_len = struct.unpack('<II', raw[4:12])
    assert version == 1, f'unsupported GNMW version {version}'
    header = json.loads(raw[12:12 + header_len])
    base = 12 + header_len
    sections = {}
    for s in header['sections']:
        arr = np.frombuffer(raw, dtype=DTYPES[s['dtype']],
                            count=s['byteLength'] // np.dtype(DTYPES[s['dtype']]).itemsize,
                            offset=base + s['offset'])
        sections[s['name']] = arr.reshape(s['shape']) if 'shape' in s else arr
    return header['meta'], sections


def forward(meta, sections, identity=None, expression=None):
    """Bind-pose vertices from the container, float64 (== world at zero pose)."""
    verts = sections['template'].astype(np.float64).copy()
    if identity is not None:
        basis = sections['identity_basis'].astype(np.float64)
        scales = sections['identity_scales'].astype(np.float64)
        verts += np.einsum('c,cij->ij', np.asarray(identity) * scales,
                           basis.reshape(meta['identityDim'], -1, 3))
    if expression is not None:
        basis = sections['expression_basis'].astype(np.float64)
        scales = sections['expression_scales'].astype(np.float64)
        verts += np.einsum('c,cij->ij', np.asarray(expression) * scales,
                           basis.reshape(meta['expressionDim'], -1, 3))
    return verts


def barycentric_points(sections, verts):
    idx = sections['landmark_indices'].astype(np.int64)
    w = sections['landmark_weights'].astype(np.float64)
    return (verts[idx] * w[:, :, None]).sum(axis=1)


# --------------------------------------------------------------------------
# Rendering (numpy z-buffer rasterizer, Gouraud shading)
# --------------------------------------------------------------------------

MATERIAL_COLORS = {
    0: (0.60, 0.44, 0.34),   # skin
    1: (0.92, 0.90, 0.86),   # teeth
    2: (0.62, 0.30, 0.28),   # gums
    3: (0.58, 0.26, 0.24),   # tongue
    4: (0.93, 0.92, 0.90),   # scleras
    5: (0.23, 0.13, 0.07),   # irises
    6: (0.02, 0.02, 0.02),   # pupils
}


def vertex_normals(verts, tris):
    normals = np.zeros_like(verts)
    tri_verts = verts[tris]
    face_n = np.cross(tri_verts[:, 1] - tri_verts[:, 0],
                      tri_verts[:, 2] - tri_verts[:, 0])
    for k in range(3):
        np.add.at(normals, tris[:, k], face_n)
    length = np.linalg.norm(normals, axis=1, keepdims=True)
    return normals / np.maximum(length, 1e-12)


def render(verts, tris, colors, cam_pos, target, fov_deg, width, height):
    """Pinhole render. Camera looks from cam_pos toward target, up = +Y of
    the head frame (the caller passes head-frame coordinates throughout)."""
    forward = target - cam_pos
    forward = forward / np.linalg.norm(forward)
    right = np.cross(forward, np.array([0.0, 1.0, 0.0]))
    right = right / np.linalg.norm(right)
    up = np.cross(right, forward)

    rel = verts - cam_pos
    cam = np.stack([rel @ right, rel @ up, -(rel @ forward)], axis=1)
    focal = (height / 2) / np.tan(np.radians(fov_deg) / 2)
    with np.errstate(divide='ignore', invalid='ignore'):
        px = focal * cam[:, 0] / -cam[:, 2] + width / 2
        py = -focal * cam[:, 1] / -cam[:, 2] + height / 2
    depth = -cam[:, 2]

    normals = vertex_normals(verts, tris)
    light = np.array([0.35, 0.55, 0.75])
    light = light / np.linalg.norm(light)  # in head frame, front-upper-right
    shade = 0.38 + 0.62 * np.clip(normals @ light, 0, 1)
    vcol = colors * shade[:, None]

    img = np.zeros((height, width, 3), dtype=np.float32)
    img[:] = (0.42, 0.40, 0.39)
    zbuf = np.full((height, width), np.inf, dtype=np.float32)

    tri_px = np.stack([px[tris], py[tris]], axis=-1)       # (T, 3, 2)
    tri_d = depth[tris]                                     # (T, 3)
    tri_c = vcol[tris]                                      # (T, 3, 3)
    order = np.argsort(tri_d.mean(axis=1))[::-1]            # far to near
    for t in order:
        pts = tri_px[t]
        d = tri_d[t]
        if (d <= 0).any():
            continue
        minx = max(int(np.floor(pts[:, 0].min())), 0)
        maxx = min(int(np.ceil(pts[:, 0].max())), width - 1)
        miny = max(int(np.floor(pts[:, 1].min())), 0)
        maxy = min(int(np.ceil(pts[:, 1].max())), height - 1)
        if minx > maxx or miny > maxy:
            continue
        (x0, y0), (x1, y1), (x2, y2) = pts
        denom = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(denom) < 1e-12:
            continue
        xs, ys = np.meshgrid(np.arange(minx, maxx + 1), np.arange(miny, maxy + 1))
        w0 = ((y1 - y2) * (xs - x2) + (x2 - x1) * (ys - y2)) / denom
        w1 = ((y2 - y0) * (xs - x2) + (x0 - x2) * (ys - y2)) / denom
        w2 = 1 - w0 - w1
        inside = (w0 >= -0.001) & (w1 >= -0.001) & (w2 >= -0.001)
        if not inside.any():
            continue
        z = w0 * d[0] + w1 * d[1] + w2 * d[2]
        region = zbuf[miny:maxy + 1, minx:maxx + 1]
        hit = inside & (z < region)
        if not hit.any():
            continue
        col = (w0[:, :, None] * tri_c[t][0] + w1[:, :, None] * tri_c[t][1] +
               w2[:, :, None] * tri_c[t][2])
        patch = img[miny:maxy + 1, minx:maxx + 1]
        patch[hit] = col[hit]
        region[hit] = z[hit]
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


# --------------------------------------------------------------------------
# Gate math — verbatim from the pilot-2 lane's gate.py (see module docstring)
# --------------------------------------------------------------------------

OVAL = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
LIPS = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 409, 270, 269, 267, 0, 37, 39, 40, 185, 57, 165, 167, 164, 393, 391, 308, 415, 310, 311, 312, 95, 88, 178, 87, 14, 317, 402, 318, 324]
LEYE = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
REYE = [263, 249, 390, 373, 374, 380, 381, 382, 362, 398, 384, 385, 386, 387, 388, 466]
LBROW = [70, 63, 105, 66, 107, 55, 65, 52, 53, 46]
RBROW = [300, 293, 334, 296, 336, 285, 295, 282, 283, 276]
NOSE = [1, 2, 4, 5, 6, 94, 98, 168, 195, 197, 240, 274, 278, 344, 440]
REGIONS = {'oval_jaw': OVAL, 'lips': LIPS, 'eye_L': LEYE, 'eye_R': REYE,
           'brow_L': LBROW, 'brow_R': RBROW, 'nose': NOSE}


def sim_fit(src, dst):
    cs, cd = src.mean(0), dst.mean(0)
    X, Y = src - cs, dst - cd
    U, Sv, Vt = np.linalg.svd(X.T @ Y)
    R = Vt.T @ U.T
    if np.linalg.det(R) < 0:
        Vt[-1] *= -1
        R = Vt.T @ U.T
    s = Sv.sum() / (X ** 2).sum()
    t = cd - s * R @ cs
    return s, R, t


def gate_metrics(S, A, anchors, ref_fw):
    s, R, t = sim_fit(S[anchors], A[anchors])
    S_al = (s * (R @ S.T).T) + t
    err = np.linalg.norm(S_al - A, axis=1) / ref_fw * 100
    return {
        'mean_err_pct': round(float(err.mean()), 2),
        'max_err_pct': round(float(err.max()), 2),
        'regions': {k: round(float(err[idx].mean()), 2)
                    for k, idx in REGIONS.items()},
        'per_landmark_err_pct': err,
    }


# --------------------------------------------------------------------------


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--container', required=True)
    ap.add_argument('--params', required=True)
    ap.add_argument('--track', required=True)
    ap.add_argument('--identity', required=True)
    ap.add_argument('--ref-images', default=None,
                    help='Dir holding f0002.png and 482_f003.png for the proof sheets.')
    ap.add_argument('--model', required=True, help='face_landmarker.task path')
    ap.add_argument('--out', required=True)
    ap.add_argument('--width', type=int, default=720)
    ap.add_argument('--height', type=int, default=1280)
    args = ap.parse_args()

    import os
    os.makedirs(args.out, exist_ok=True)
    from PIL import Image

    meta, sections = load_container(args.container)
    params = json.load(open(args.params))
    identity = params['gnm']['identity']['coefficients']

    template = forward(meta, sections)
    fitted = forward(meta, sections, identity=identity)

    # Head frame from the template's own 68 landmarks (iBUG ordering):
    # 36-41 subject right eye, 42-47 subject left eye, 30 nose tip, 8 chin.
    lm68 = barycentric_points(sections, template)
    eye_r = lm68[36:42].mean(axis=0)
    eye_l = lm68[42:48].mean(axis=0)
    center = (eye_r + eye_l) / 2
    head_h = np.linalg.norm(lm68[27] - lm68[8]) * 1.9  # brow-to-chin -> ~full head
    print(f'landmark check: nose tip z {lm68[30][2]:.3f} vs eye plane z '
          f'{center[2]:.3f}; chin y {lm68[8][1]:.3f} vs eye y {center[1]:.3f} '
          f'(model axes: +y up, +z anterior are asserted by these)')
    assert lm68[30][2] > center[2], 'nose tip is not anterior — axis assumption broken'
    assert lm68[8][1] < center[1], 'chin is not below eyes — axis assumption broken'

    tris = sections['triangles'].astype(np.int64)
    mat = sections['material_id'].astype(np.int64).ravel()
    colors = np.array([MATERIAL_COLORS[int(m)] for m in mat], dtype=np.float64)

    # Distance: head height fills ~50% of the frame height at fov 55.
    dist = (head_h / 2) / (np.tan(np.radians(55) / 2) * 0.5)
    el = np.radians(4.8)
    az52 = np.radians(52)
    cameras = {
        'front': center + dist * np.array([0.0, -np.sin(el), np.cos(el)]),
        'q34_plus52': center + dist * np.array([np.sin(az52), 0.0, np.cos(az52)]),
        'q34_minus52': center + dist * np.array([-np.sin(az52), 0.0, np.cos(az52)]),
    }

    # ---- References -------------------------------------------------------
    ident = json.load(open(args.identity))
    A_front = np.array(ident['landmarks2d'])
    front_fw = float(ident['face_w'])
    track = json.load(open(args.track))
    A_q34 = np.array(track['482_f003.png']['landmarks'])[:, :2]
    q34_fw = float(np.linalg.norm(A_q34[234] - A_q34[1]) +
                   np.linalg.norm(A_q34[263] - A_q34[1]))
    # Which way does her head turn in the 482 reference? Nose tip (1) offset
    # from the eye midpoint in image x decides the render side.
    eye_mid_img = (A_q34[33] + A_q34[263]) / 2
    print(f'482 reference: nose-tip image-x offset from eye midpoint = '
          f'{A_q34[1][0] - eye_mid_img[0]:+.4f} (frame width units)')

    refs = {
        'front': (A_front, [33, 263, 133, 362, 1], front_fw, 'f0002.png'),
        'q34': (A_q34, [263, 362, 1, 2, 152], q34_fw, '482_f003.png'),
    }

    # ---- Track renders ----------------------------------------------------
    import mediapipe as mp
    from mediapipe.tasks import python as mp_python
    from mediapipe.tasks.python import vision as mp_vision
    opts = mp_vision.FaceLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=args.model),
        running_mode=mp_vision.RunningMode.IMAGE, num_faces=1,
        output_face_blendshapes=True,
        output_facial_transformation_matrixes=True)
    landmarker = mp_vision.FaceLandmarker.create_from_options(opts)

    def track_image(path):
        res = landmarker.detect(mp.Image.create_from_file(path))
        if not res.face_landmarks:
            return None
        return np.array([[p.x, p.y] for p in res.face_landmarks[0]])

    results = {}
    renders = {}
    for cam_name, cam_pos in cameras.items():
        for label, verts in [('on', fitted), ('off', template)]:
            path = f'{args.out}/gate_{cam_name}_{label}.png'
            img = render(verts, tris, colors, cam_pos, center, 55.0,
                         args.width, args.height)
            Image.fromarray(img).save(path)
            renders[(cam_name, label)] = path
            S = track_image(path)
            if S is None:
                print(f'{cam_name}/{label}: MediaPipe found NO FACE in render')
                results[(cam_name, label)] = None
                continue
            print(f'{cam_name}/{label}: tracked {len(S)} landmarks')
            results[(cam_name, label)] = S

    metrics = {'cameras': {}, 'pass_bar_pct': 3.0}
    for ref_name, (A, anchors, fw, _img) in refs.items():
        cam_names = ['front'] if ref_name == 'front' else ['q34_plus52', 'q34_minus52']
        for cam_name in cam_names:
            for label in ['on', 'off']:
                S = results.get((cam_name, label))
                if S is None:
                    metrics['cameras'].setdefault(cam_name, {})[label] = {
                        'tracked': False}
                    continue
                m = gate_metrics(S, A, anchors, fw)
                m.pop('per_landmark_err_pct')
                m['tracked'] = True
                metrics['cameras'].setdefault(cam_name, {})[label] = m
                print(f'gate {ref_name} via {cam_name} {label.upper()}: '
                      f'mean {m["mean_err_pct"]}% max {m["max_err_pct"]}% '
                      f'regions {m["regions"]}')

    json.dump(metrics, open(f'{args.out}/gate_metrics.json', 'w'), indent=1)

    # ---- Proof sheets: reference photo | fitted (ON) | template (OFF) -----
    if args.ref_images:
        for ref_name, (_A, _a, _fw, img_name) in refs.items():
            cam_name = 'front' if ref_name == 'front' else 'q34_plus52'
            ref_path = f'{args.ref_images}/{img_name}'
            if not os.path.exists(ref_path):
                continue
            ref_img = Image.open(ref_path).convert('RGB')
            on_img = Image.open(renders[(cam_name, 'on')]).convert('RGB')
            off_img = Image.open(renders[(cam_name, 'off')]).convert('RGB')
            h = 640
            def scaled(im):
                return im.resize((int(im.width * h / im.height), h))
            parts = [scaled(ref_img), scaled(on_img), scaled(off_img)]
            sheet = Image.new('RGB', (sum(p.width for p in parts), h))
            x = 0
            for p in parts:
                sheet.paste(p, (x, 0))
                x += p.width
            sheet_path = f'{args.out}/proof_sheet_{ref_name}.png'
            sheet.save(sheet_path)
            print(f'proof sheet: {sheet_path} (reference | fitted | template)')

    print('GATE DONE')


if __name__ == '__main__':
    main()
