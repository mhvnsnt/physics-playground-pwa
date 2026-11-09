"""Matched-camera likeness gate v2 — TEXTURED renders.

Same cameras, same references, same gate math as matched_camera_gate.py
(imported, not re-implemented). What changes is the render: the fitted
head now wears the skin baked from the model's own texture set
(bake_texture.py), so the tracker reads a textured face instead of a
clay one — the v1 gate report named the untextured-render bias as part
of its 3/4 failure.

Three arms, each with its own bake (the transfer is geometry-dependent):
  on_v2  multi-view identity (params v2)
  on_v1  frontal-only identity (params v1) — comparability arm
  off    template (no identity)

Eyes: GNM ships eyeball geometry (sclera / iris / pupil materials). The
identity basis barely moves it, so before rendering, each eyeball
cluster is translated by the residual between where the fitted eye
outline moved and where the eyeball actually followed — placement is
measured, and the offsets are written to the metrics JSON. Iris colour
is the owner-picked Angel brown: sampled from the hero set's iris
texture (iris-brown-angel-daz.png) at the model's own iris UVs. Sclera
and teeth colours are sampled from the model's own eye / mouth maps.

Usage: see --help. Run from this directory (imports matched_camera_gate).
"""

import argparse
import json
import os

import numpy as np
from PIL import Image, ImageDraw

from matched_camera_gate import (load_container, forward, barycentric_points,
                                 gate_metrics)


def sample_many(tex, uvs):
    h, w, _ = tex.shape
    x = np.mod(uvs[:, 0], 1.0) * (w - 1)
    y = np.mod(uvs[:, 1], 1.0) * (h - 1)
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    x1, y1 = np.minimum(x0 + 1, w - 1), np.minimum(y0 + 1, h - 1)
    fx, fy = (x - x0)[:, None], (y - y0)[:, None]
    return ((tex[y0, x0] * (1 - fx) + tex[y0, x1] * fx) * (1 - fy) +
            (tex[y1, x0] * (1 - fx) + tex[y1, x1] * fx) * fy)


def load_prim_uv(src_dir, prim_id):
    return np.fromfile(f'{src_dir}/{prim_id}.uv.bin', dtype=np.float32).reshape(-1, 2)


def load_prim_pos(src_dir, prim_id):
    return np.fromfile(f'{src_dir}/{prim_id}.pos.bin', dtype=np.float32).reshape(-1, 3)


def vertex_normals(verts, tris):
    normals = np.zeros_like(verts)
    tri_verts = verts[tris]
    face_n = np.cross(tri_verts[:, 1] - tri_verts[:, 0],
                      tri_verts[:, 2] - tri_verts[:, 0])
    for k in range(3):
        np.add.at(normals, tris[:, k], face_n)
    length = np.linalg.norm(normals, axis=1, keepdims=True)
    return normals / np.maximum(length, 1e-12)


def render_textured(verts_r, tris, uvs, tri_mat, bake, flat_colors,
                    cam_pos, target, fov_deg, width, height):
    """Pinhole render in render-vertex space with UV texture sampling.
    Same camera model and shading as the v1 gate renderer."""
    fwd = target - cam_pos
    fwd = fwd / np.linalg.norm(fwd)
    right = np.cross(fwd, np.array([0.0, 1.0, 0.0]))
    right = right / np.linalg.norm(right)
    up = np.cross(right, fwd)

    rel = verts_r - cam_pos
    cam = np.stack([rel @ right, rel @ up, -(rel @ fwd)], axis=1)
    focal = (height / 2) / np.tan(np.radians(fov_deg) / 2)
    with np.errstate(divide='ignore', invalid='ignore'):
        px = focal * cam[:, 0] / -cam[:, 2] + width / 2
        py = -focal * cam[:, 1] / -cam[:, 2] + height / 2
    depth = -cam[:, 2]

    normals = vertex_normals(verts_r, tris)
    light = np.array([0.35, 0.55, 0.75])
    light = light / np.linalg.norm(light)
    shade = 0.38 + 0.62 * np.clip(normals @ light, 0, 1)

    img = np.zeros((height, width, 3), dtype=np.float32)
    img[:] = (0.42, 0.40, 0.39)
    zbuf = np.full((height, width), np.inf, dtype=np.float32)

    tri_px = np.stack([px[tris], py[tris]], axis=-1)
    tri_d = depth[tris]
    tri_sh = shade[tris]
    tri_uv = uvs[tris]
    order = np.argsort(tri_d.mean(axis=1))[::-1]
    bh, bw, _ = bake.shape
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
        sh = (w0 * tri_sh[t][0] + w1 * tri_sh[t][1] + w2 * tri_sh[t][2])
        m = int(tri_mat[t])
        if m == 0:
            uvw = (w0[:, :, None] * tri_uv[t][0] + w1[:, :, None] * tri_uv[t][1] +
                   w2[:, :, None] * tri_uv[t][2])
            col = sample_many(bake, uvw.reshape(-1, 2)).reshape(
                uvw.shape[0], uvw.shape[1], 3) * sh[:, :, None]
        else:
            col = np.broadcast_to(np.array(flat_colors[m]) * sh[:, :, None],
                                  (maxy - miny + 1, maxx - minx + 1, 3))
        patch = img[miny:maxy + 1, minx:maxx + 1]
        patch[hit] = col[hit]
        region[hit] = z[hit]
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


def place_eyeballs(fitted, template, sections):
    """Translate each eyeball cluster by the residual between the fitted
    eye outline's movement and the cluster's own movement. Returns
    (verts_with_placement, offsets_mm per side)."""
    comp = sections['component_id'].astype(int).ravel()
    lm_f = barycentric_points(sections, fitted)
    lm_t = barycentric_points(sections, template)
    out = fitted.copy()
    offsets = {}
    for side, comp_id, sl in (('left', 1, slice(42, 48)), ('right', 2, slice(36, 42))):
        m = comp == comp_id
        socket_shift = lm_f[sl].mean(0) - lm_t[sl].mean(0)
        cluster_shift = fitted[m].mean(0) - template[m].mean(0)
        offset = socket_shift - cluster_shift
        out[m] += offset
        offsets[side] = [round(float(x) * 1000, 3) for x in offset]
    return out, offsets


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--container', required=True)
    ap.add_argument('--params-v2', required=True)
    ap.add_argument('--params-v1', default=None)
    ap.add_argument('--bake-v2', required=True)
    ap.add_argument('--bake-v1', default=None)
    ap.add_argument('--bake-template', required=True)
    ap.add_argument('--track', required=True)
    ap.add_argument('--identity', required=True)
    ap.add_argument('--ref-images', default=None)
    ap.add_argument('--model', required=True)
    ap.add_argument('--source-dir', required=True,
                    help='extracted Megami prims (for eye/teeth colour sampling)')
    ap.add_argument('--iris-tex', required=True,
                    help='the hero set iris texture (owner-picked Angel brown)')
    ap.add_argument('--out', required=True)
    ap.add_argument('--width', type=int, default=720)
    ap.add_argument('--height', type=int, default=1280)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    meta, S = load_container(args.container)
    template = forward(meta, S)
    id_v2 = json.load(open(args.params_v2))['gnm']['identity']['coefficients']
    fitted_v2 = forward(meta, S, identity=id_v2)
    arms = {'on_v2': (fitted_v2, args.bake_v2)}
    if args.params_v1 and args.bake_v1:
        id_v1 = json.load(open(args.params_v1))['gnm']['identity']['coefficients']
        arms['on_v1'] = (forward(meta, S, identity=id_v1), args.bake_v1)
    arms['off'] = (template, args.bake_template)

    # ---- Eye / teeth colours, sampled from the model's own maps ----------
    man = json.load(open(f'{args.source_dir}/manifest.json'))
    tex_of = {p['id']: p['texFile'] for p in man['prims']}
    iris_tex = np.asarray(Image.open(args.iris_tex).convert('RGB'),
                          dtype=np.float64) / 255.0
    iris_rgb = sample_many(iris_tex, load_prim_uv(args.source_dir, 'body_p11_Irises-2')).mean(0)
    sclera_tex = np.asarray(Image.open(tex_of['body_p12_Sclera-2']).convert('RGB'),
                            dtype=np.float64) / 255.0
    scl_pos = load_prim_pos(args.source_dir, 'body_p12_Sclera-2')
    front = scl_pos[:, 2] > scl_pos[:, 2].mean()  # anterior cap of the ball
    sclera_rgb = sample_many(sclera_tex,
                             load_prim_uv(args.source_dir, 'body_p12_Sclera-2')[front]).mean(0)
    teeth_tex = np.asarray(Image.open(tex_of['body_p3_Teeth-2']).convert('RGB'),
                           dtype=np.float64) / 255.0
    teeth_rgb = sample_many(teeth_tex, load_prim_uv(args.source_dir, 'body_p3_Teeth-2')).mean(0)
    flat_colors = {
        1: tuple(teeth_rgb),          # teeth — her mouth map mean
        2: (0.62, 0.30, 0.28),        # gums (v1)
        3: (0.58, 0.26, 0.24),        # tongue (v1)
        4: tuple(sclera_rgb),         # sclera — her eye map, anterior cap
        5: tuple(iris_rgb),           # iris — owner-picked Angel brown
        6: (0.02, 0.02, 0.02),        # pupil
    }
    print('iris (Angel brown, sampled):', np.round(iris_rgb * 255, 1))
    print('sclera (anterior cap mean):', np.round(sclera_rgb * 255, 1))
    print('teeth (map mean):', np.round(teeth_rgb * 255, 1))

    # ---- Head frame + cameras (identical construction to v1) -------------
    lm68 = barycentric_points(S, template)
    eye_r = lm68[36:42].mean(axis=0)
    eye_l = lm68[42:48].mean(axis=0)
    center = (eye_r + eye_l) / 2
    head_h = np.linalg.norm(lm68[27] - lm68[8]) * 1.9
    assert lm68[30][2] > center[2] and lm68[8][1] < center[1]
    dist = (head_h / 2) / (np.tan(np.radians(55) / 2) * 0.5)
    el = np.radians(4.8)
    az52 = np.radians(52)
    cameras = {
        'front': center + dist * np.array([0.0, -np.sin(el), np.cos(el)]),
        'q34_plus52': center + dist * np.array([np.sin(az52), 0.0, np.cos(az52)]),
        'q34_minus52': center + dist * np.array([-np.sin(az52), 0.0, np.cos(az52)]),
    }

    uv_src = S['uv_source'].astype(np.int64)
    uvs = S['vertex_uvs'].astype(np.float64)
    uv_tris = S['uv_triangles'].astype(np.int64)
    mat_model = S['material_id'].astype(int).ravel()
    tri_mat = mat_model[uv_src[uv_tris[:, 0]]]
    mixed = int((mat_model[uv_src[uv_tris]] != tri_mat[:, None]).any(axis=1).sum())
    print(f'uv triangles with mixed materials: {mixed} (first-vertex material used)')

    # ---- References (identical to v1) --------------------------------------
    ident = json.load(open(args.identity))
    A_front = np.array(ident['landmarks2d'])
    front_fw = float(ident['face_w'])
    track = json.load(open(args.track))
    A_q34 = np.array(track['482_f003.png']['landmarks'])[:, :2]
    q34_fw = float(np.linalg.norm(A_q34[234] - A_q34[1]) +
                   np.linalg.norm(A_q34[263] - A_q34[1]))
    refs = {
        'front': (A_front, [33, 263, 133, 362, 1], front_fw, 'f0002.png'),
        'q34': (A_q34, [263, 362, 1, 2, 152], q34_fw, '482_f003.png'),
    }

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

    metrics = {'cameras': {}, 'pass_bar_pct': 3.0,
               'iris_rgb': [round(float(x) * 255, 1) for x in iris_rgb],
               'sclera_rgb': [round(float(x) * 255, 1) for x in sclera_rgb],
               'teeth_rgb': [round(float(x) * 255, 1) for x in teeth_rgb],
               'mixed_material_uv_triangles': mixed,
               'eye_placement_offsets_mm': {}}
    renders = {}
    tracked = {}
    for label, (verts, bake_path) in arms.items():
        placed, offsets = place_eyeballs(verts, template, S)
        metrics['eye_placement_offsets_mm'][label] = offsets
        print(f'{label}: eyeball placement offsets (mm) {offsets}')
        bake = np.asarray(Image.open(bake_path).convert('RGB'), dtype=np.float64) / 255.0
        verts_r = placed[uv_src]
        for cam_name, cam_pos in cameras.items():
            path = f'{args.out}/gate2_{cam_name}_{label}.png'
            img = render_textured(verts_r, uv_tris, uvs, tri_mat, bake,
                                  flat_colors, cam_pos, center, 55.0,
                                  args.width, args.height)
            Image.fromarray(img).save(path)
            renders[(cam_name, label)] = path
            S_lm = track_image(path)
            tracked[(cam_name, label)] = S_lm
            print(f'{cam_name}/{label}: {"tracked " + str(len(S_lm)) if S_lm is not None else "NO FACE"}')

    for ref_name, (A, anchors, fw, _img) in refs.items():
        cam_names = ['front'] if ref_name == 'front' else ['q34_plus52', 'q34_minus52']
        for cam_name in cam_names:
            for label in arms:
                S_lm = tracked.get((cam_name, label))
                entry = metrics['cameras'].setdefault(cam_name, {})
                if S_lm is None:
                    entry[label] = {'tracked': False}
                    continue
                m = gate_metrics(S_lm, A, anchors, fw)
                m.pop('per_landmark_err_pct')
                m['tracked'] = True
                entry[label] = m
                print(f'gate {ref_name} via {cam_name} {label}: mean '
                      f'{m["mean_err_pct"]}% max {m["max_err_pct"]}% regions {m["regions"]}')
    json.dump(metrics, open(f'{args.out}/gate_metrics_v2.json', 'w'), indent=1)

    # ---- Proof sheets -------------------------------------------------------
    if args.ref_images:
        labels = {'on_v2': 'V2 MULTIVIEW', 'on_v1': 'V1 FRONTAL', 'off': 'TEMPLATE'}
        for ref_name, (_A, _a, _fw, img_name) in refs.items():
            cam_name = 'front' if ref_name == 'front' else 'q34_plus52'
            ref_path = f'{args.ref_images}/{img_name}'
            if not os.path.exists(ref_path):
                continue
            h = 640
            def panel(im, text):
                im = im.resize((int(im.width * h / im.height), h))
                strip = Image.new('RGB', (im.width, 28), (20, 20, 20))
                ImageDraw.Draw(strip).text((6, 7), text, fill=(255, 255, 255))
                out = Image.new('RGB', (im.width, h + 28))
                out.paste(strip, (0, 0))
                out.paste(im, (0, 28))
                return out
            parts = [panel(Image.open(ref_path).convert('RGB'), 'REFERENCE')]
            for label in arms:
                parts.append(panel(Image.open(renders[(cam_name, label)]).convert('RGB'),
                                   labels[label]))
            sheet = Image.new('RGB', (sum(p.width for p in parts), h + 28))
            x = 0
            for p in parts:
                sheet.paste(p, (x, 0))
                x += p.width
            sheet_path = f'{args.out}/proof_sheet2_{ref_name}.png'
            sheet.save(sheet_path)
            print('proof sheet:', sheet_path)

        # Eye close-up sheet (front): reference vs v2, landmark-matched crops
        A = refs['front'][0]
        S_v2 = tracked.get(('front', 'on_v2'))
        ref_path = f'{args.ref_images}/f0002.png'
        if S_v2 is not None and os.path.exists(ref_path):
            def eye_crop(img_path, lm, W, H):
                im = Image.open(img_path).convert('RGB')
                pts = lm[[33, 263, 133, 362, 159, 145, 386, 374]] * np.array([W, H])
                cx, cy = pts[:, 0].mean(), pts[:, 1].mean()
                r = max(pts[:, 0].max() - pts[:, 0].min(), 1) * 0.85
                box = (int(cx - r), int(cy - r * 0.62), int(cx + r), int(cy + r * 0.62))
                return im.crop(box).resize((560, int(560 * (box[3] - box[1]) / (box[2] - box[0]))))
            ref_im = Image.open(ref_path)
            c_ref = eye_crop(ref_path, A, ref_im.width, ref_im.height)
            c_v2 = eye_crop(renders[('front', 'on_v2')], S_v2, args.width, args.height)
            hh = max(c_ref.height, c_v2.height)
            sheet = Image.new('RGB', (c_ref.width + c_v2.width, hh))
            sheet.paste(c_ref, (0, 0))
            sheet.paste(c_v2, (c_ref.width, 0))
            sheet.save(f'{args.out}/proof_eyes_front.png')
            print('eye sheet: proof_eyes_front.png (reference | v2)')
    print('GATE V2 DONE')


if __name__ == '__main__':
    main()
