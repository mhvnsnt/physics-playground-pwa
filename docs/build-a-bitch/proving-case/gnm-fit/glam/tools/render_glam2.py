"""GLAM proof pass 2: bare | +natural (v1) | +glam lashes (pass 2).

Fork of render_glam.py: same matched cameras, same bakes (bare v2 bake /
glam makeup bake + lip plump for both lash arms — the lash set is the only
difference between the two lash arms). Front gets all three arms; q34 gets
the glam arm. Eyes sheet = reference eye crop (detail_457_f001, tracked)
beside the three render eye crops.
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
OUT = '/home/hatch/workspace/_gnmglam-20261109/work/glam2_out'
REFDIR = '/home/hatch/workspace/_pilot2-v2-20261108/angel'
W, H = 720, 1280
import os
os.makedirs(OUT, exist_ok=True)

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

lash_nat = np.load(f'{B}/lashes.npz')
lash_glam = np.load(f'{B}/lashes_glam.npz')
plump = np.load(f'{B}/lip_plump_offsets.npz')
bake_bare = np.asarray(Image.open('/home/hatch/workspace/_gnmfit2-20261109/work/bake_v2.png').convert('RGB'), dtype=np.float64) / 255.0
bake_glam = np.asarray(Image.open(f'{B}/gnm_glam_bake_v1.png').convert('RGB'), dtype=np.float64) / 255.0

def render(verts_model, bake, lash, cam_pos):
    verts_r = verts_model[uv_src]
    tris, tm, uv = uv_tris, tri_mat, uvs
    if lash is not None:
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

ARMS = {
    'bare': (placed, bake_bare, None),
    'natural': (placed_glam, bake_glam, lash_nat),
    'glam': (placed_glam, bake_glam, lash_glam),
}
renders = {}
for arm, (vm, bk, lash) in ARMS.items():
    img = render(vm, bk, lash, cameras['front'])
    p = f'{OUT}/front_{arm}.png'
    Image.fromarray(img).save(p); renders[('front', arm)] = p; print('rendered', p)
img = render(placed_glam, bake_glam, lash_glam, cameras['q34'])
Image.fromarray(img).save(f'{OUT}/q34_glam.png'); renders[('q34', 'glam')] = f'{OUT}/q34_glam.png'
print('rendered q34 glam')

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
       panel(Image.open(renders[('front', 'bare')]), 'BARE V2'),
       panel(Image.open(renders[('front', 'natural')]), 'V2 + GLAM MAKEUP + NATURAL LASHES (v1)'),
       panel(Image.open(renders[('front', 'glam')]), 'V2 + GLAM MAKEUP + GLAM LASHES (pass 2)')],
      f'{OUT}/proof_lashes_front.png')

# eyes sheet: reference crop from detail_457_f001 (tracked eye box) + render crops
ref = Image.open(f'{REFDIR}/detail_457_f001.png').convert('RGB')
ident = json.load(open('/home/hatch/workspace/_pilot2-v2-20261108/angel_identity.json'))
A = np.array(ident['landmarks2d'])  # 478-topology, normalised
# detail frame is a different image than the identity source; use fixed
# relative eye-band crop of the detail frame (eyes sit upper-middle).
rw, rh = ref.size
ref_crop = ref.crop((int(rw * 0.28), int(rh * 0.16), int(rw * 0.72), int(rh * 0.34)))
pj = project(lm_bare, cameras['front'])
eye68 = list(range(17, 48))
pts = pj[eye68]
cx, cy = pts[:, 0].mean(), pts[:, 1].mean()
bw = (pts[:, 0].max() - pts[:, 0].min()) * 1.5
bh = (pts[:, 1].max() - pts[:, 1].min()) * 2.6
box = (int(cx - bw / 2), int(cy - bh * 0.72), int(cx + bw / 2), int(cy + bh * 0.28))

def crop_render(path):
    return Image.open(path).convert('RGB').crop(box)

parts = [panel(ref_crop, 'REFERENCE GLAM EYES (detail 457)', h=300),
         panel(crop_render(renders[('front', 'bare')]), 'BARE V2', h=300),
         panel(crop_render(renders[('front', 'natural')]), 'NATURAL LASHES (v1)', h=300),
         panel(crop_render(renders[('front', 'glam')]), 'GLAM LASHES (pass 2)', h=300)]
sheet(parts, f'{OUT}/proof_lashes_eyes.png')
print('DONE')
