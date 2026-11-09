"""GLAM proof renders: bare v2 vs v2+glam through the gate's matched cameras.

Reuses matched_camera_gate_v2.render_textured / place_eyeballs verbatim.
Glam arm = glam composite bake + lash ribbons (flat material 7) + lip-plump
offsets. Also writes proof sheets (reference | bare | glam) and landmark-
projected eye / lip close-up sheets. No MediaPipe needed here.
"""
import sys, json
sys.path.insert(0, '/home/hatch/workspace/_gnmfit-20261109/stage/docs/build-a-bitch/tools/gnm')
sys.path.insert(0, '/home/hatch/workspace/_gnmfit2-20261109/work')
import numpy as np
from PIL import Image, ImageDraw
from matched_camera_gate import load_container, forward, barycentric_points
from matched_camera_gate_v2 import render_textured, place_eyeballs

C = '/home/hatch/workspace/_gnmfit-20261109/stage/docs/build-a-bitch/tools/gnm/assets/gnm_head_web.bin'
PARAMS = '/home/hatch/workspace/_gnmfit2-20261109/stage/docs/build-a-bitch/proving-case/gnm-fit/angel-fernandez-gnm-params-v2.json'
B = '/home/hatch/workspace/_gnmglam-20261109/work/build'
OUT = '/home/hatch/workspace/_gnmglam-20261109/work/glam_out'
REFDIR = '/home/hatch/workspace/_pilot2-v2-20261108/angel'
W, H = 720, 1280

meta, S = load_container(C)
idv = json.load(open(PARAMS))['gnm']['identity']['coefficients']
template = forward(meta, S)
fitted = forward(meta, S, identity=idv)
placed, off = place_eyeballs(fitted, template, S)

gm = json.load(open('/home/hatch/workspace/_gnmfit2-20261109/work/gate_out/gate_metrics_v2.json'))
flat_colors = {
    1: tuple(np.array(gm['teeth_rgb']) / 255.0),
    2: (0.62, 0.30, 0.28), 3: (0.58, 0.26, 0.24),
    4: tuple(np.array(gm['sclera_rgb']) / 255.0),
    5: tuple(np.array(gm['iris_rgb']) / 255.0),
    6: (0.02, 0.02, 0.02),
    7: (0.05, 0.042, 0.042),   # lash ribbons
}
uv_src = S['uv_source'].astype(np.int64)
uvs = S['vertex_uvs'].astype(np.float64)
uv_tris = S['uv_triangles'].astype(np.int64)
mat_model = S['material_id'].astype(int).ravel()
tri_mat = mat_model[uv_src[uv_tris[:, 0]]]

lm68_t = barycentric_points(S, template)
eye_r, eye_l = lm68_t[36:42].mean(0), lm68_t[42:48].mean(0)
center = (eye_r + eye_l) / 2
head_h = np.linalg.norm(lm68_t[27] - lm68_t[8]) * 1.9
dist = (head_h / 2) / (np.tan(np.radians(55) / 2) * 0.5)
el, az = np.radians(4.8), np.radians(52)
cameras = {
    'front': center + dist * np.array([0.0, -np.sin(el), np.cos(el)]),
    'q34': center + dist * np.array([np.sin(az), 0.0, np.cos(az)]),
}

def project(verts, cam_pos):
    fwd = center - cam_pos; fwd = fwd / np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 1, 0]); right = right / np.linalg.norm(right)
    up = np.cross(right, fwd)
    rel = verts - cam_pos
    cam = np.stack([rel @ right, rel @ up, -(rel @ fwd)], 1)
    focal = (H / 2) / np.tan(np.radians(55) / 2)
    return np.stack([focal * cam[:, 0] / -cam[:, 2] + W / 2,
                     -focal * cam[:, 1] / -cam[:, 2] + H / 2], 1)

lash = np.load(f'{B}/lashes.npz')
plump = np.load(f'{B}/lip_plump_offsets.npz')
bake_bare = np.asarray(Image.open('/home/hatch/workspace/_gnmfit2-20261109/work/bake_v2.png').convert('RGB'), dtype=np.float64) / 255.0
bake_glam = np.asarray(Image.open(f'{B}/gnm_glam_bake_v1.png').convert('RGB'), dtype=np.float64) / 255.0

def render(verts_model, bake, with_lashes, cam_pos):
    verts_r = verts_model[uv_src]
    tris, tm, uv = uv_tris, tri_mat, uvs
    if with_lashes:
        lv = lash['verts'].astype(np.float64)
        lt = lash['tris'] + len(verts_r)
        verts_r = np.vstack([verts_r, lv])
        tris = np.vstack([tris, lt])
        tm = np.concatenate([tm, np.full(len(lt), 7)])
        uv = np.vstack([uv, np.zeros((len(lv), 2))])
    return render_textured(verts_r, tris, uv, tm, bake, flat_colors, cam_pos, center, 55.0, W, H)

placed_glam = placed.copy()
placed_glam[plump['indices']] += plump['offsets']
lm_bare = barycentric_points(S, placed)
lm_glam = barycentric_points(S, placed_glam)

renders = {}
for cam_name, cam_pos in cameras.items():
    for arm, (vm, bk, lash_on) in {
            'bare': (placed, bake_bare, False),
            'glam': (placed_glam, bake_glam, True)}.items():
        img = render(vm, bk, lash_on, cam_pos)
        p = f'{OUT}/glam_{cam_name}_{arm}.png'
        Image.fromarray(img).save(p)
        renders[(cam_name, arm)] = p
        print('rendered', p)
json.dump({'center': center.tolist()}, open(f'{OUT}/render_info.json', 'w'))

# ---------------------------------------------------------------- sheets
def panel(im, text, h=640):
    im = im.resize((int(im.width * h / im.height), h))
    strip = Image.new('RGB', (im.width, 28), (20, 20, 20))
    ImageDraw.Draw(strip).text((6, 7), text, fill=(255, 255, 255))
    out = Image.new('RGB', (im.width, h + 28))
    out.paste(strip, (0, 0)); out.paste(im, (0, 28))
    return out

def sheet(parts, path):
    s = Image.new('RGB', (sum(p.width for p in parts), parts[0].height))
    x = 0
    for p in parts:
        s.paste(p, (x, 0)); x += p.width
    s.save(path); print('sheet', path)

sheet([panel(Image.open(f'{REFDIR}/f0002.png').convert('RGB'), 'REFERENCE GLAM (video 457)'),
       panel(Image.open(renders[('front', 'bare')]), 'BARE V2 (PR #131)'),
       panel(Image.open(renders[('front', 'glam')]), 'V2 + GLAM LAYER')],
      f'{OUT}/proof_glam_front.png')
sheet([panel(Image.open(f'{REFDIR}/482_f003.png').convert('RGB'), 'REFERENCE GLAM 3/4 (482)'),
       panel(Image.open(renders[('q34', 'bare')]), 'BARE V2'),
       panel(Image.open(renders[('q34', 'glam')]), 'V2 + GLAM LAYER')],
      f'{OUT}/proof_glam_q34.png')

def crop_sheet(ref_img, ref_pts, arms_pts, path, pad=0.55, tw=520):
    def crop(im, pts):
        pts = np.asarray(pts, float)
        cx, cy = pts[:, 0].mean(), pts[:, 1].mean()
        w = max(pts[:, 0].max() - pts[:, 0].min(), 1) * (1 + pad)
        h = max(pts[:, 1].max() - pts[:, 1].min(), 1) * (1 + pad)
        box = (int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2))
        return im.crop(box).resize((tw, int(tw * (box[3] - box[1]) / max(box[2] - box[0], 1))))
    parts = [panel(crop(ref_img, ref_pts), 'REFERENCE GLAM', h=300)]
    for (im, pts, name) in arms_pts:
        parts.append(panel(crop(im, pts), name, h=300))
    sheet(parts, path)

ident = json.load(open('/home/hatch/workspace/_pilot2-v2-20261108/angel_identity.json'))
A = np.array(ident['landmarks2d'])
ref_im = Image.open(f'{REFDIR}/f0002.png').convert('RGB')
eye_idx_mp = [33, 263, 133, 362, 159, 145, 386, 374, 70, 300]  # eyes+brows (478-topology approx via identity sheet)
ref_eye_pts = A[eye_idx_mp] * np.array([ref_im.width, ref_im.height])
pj_b = project(lm_bare, cameras['front']); pj_g = project(lm_glam, cameras['front'])
eye68 = list(range(17, 48))
crop_sheet(ref_im, ref_eye_pts,
           [(Image.open(renders[('front', 'bare')]), pj_b[eye68], 'BARE V2'),
            (Image.open(renders[('front', 'glam')]), pj_g[eye68], 'V2 + GLAM')],
           f'{OUT}/proof_glam_eyes.png')
lip_idx_mp = list(range(48, 68))
# identity sheet is 478-topology; lip landmarks differ -- use mouth box from A points 48..67 of 478 set is wrong;
# instead use projected geometry only for renders and a manual relative box for the reference.
ref_lip_pts = A[[61, 291, 0, 17, 13, 14]] * np.array([ref_im.width, ref_im.height])
crop_sheet(ref_im, ref_lip_pts,
           [(Image.open(renders[('front', 'bare')]), pj_b[range(48, 68)], 'BARE V2'),
            (Image.open(renders[('front', 'glam')]), pj_g[range(48, 68)], 'V2 + GLAM')],
           f'{OUT}/proof_glam_lips.png')
print('DONE')
