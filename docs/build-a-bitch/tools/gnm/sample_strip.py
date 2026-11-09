"""Skin-tone sample strip: her source texture vs the bake vs the photo.

Rows = face regions (forehead, cheek L/R, chin, lips). Columns:
  1. HER TEXTURE — patch of her own head map at the region's median
     transferred source UV (from bake_texture.py's .srcuv.npz record).
  2. BAKE — patch of the baked GNM-UV texture at the region's median
     GNM UV.
  3. PHOTO — patch of the f0004 reference at the region's landmark
     centre (same centres the complexion measurement used).
Mean RGB of each patch is printed under it. If the bake preserved her
tonal variation, columns 1 and 2 track each other region by region
while both differ from the photo column in the same direction (the
photo is lit video; her texture is albedo — Principle 1: hers wins).
"""

import argparse
import json

import numpy as np
from PIL import Image, ImageDraw

REPORT_REGIONS = {'forehead': [0], 'cheek_L': [15], 'cheek_R': [16],
                  'chin': [19], 'lips': [17, 18], 'nose': [10]}
ROWS = ['forehead', 'cheek_L', 'cheek_R', 'chin', 'lips']


def crop_uv(img, uv, half):
    """Square crop around a glTF-convention uv point."""
    W, H = img.size
    cx, cy = (uv[0] % 1.0) * (W - 1), (uv[1] % 1.0) * (H - 1)
    r = half * W
    box = (int(max(cx - r, 0)), int(max(cy - r, 0)),
           int(min(cx + r, W)), int(min(cy + r, H)))
    return img.crop(box)


def crop_px(img, cx, cy, r):
    W, H = img.size
    box = (int(max(cx - r, 0)), int(max(cy - r, 0)),
           int(min(cx + r, W)), int(min(cy + r, H)))
    return img.crop(box)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--srcuv', required=True)
    ap.add_argument('--bake', required=True)
    ap.add_argument('--photo', required=True)
    ap.add_argument('--track', required=True)
    ap.add_argument('--photo-frame', default='f0004.png')
    ap.add_argument('--out', required=True)
    args = ap.parse_args()

    z = np.load(args.srcuv, allow_pickle=True)
    region = z['region']
    src_uv, src_tex = z['src_uv'], z['src_tex']
    gnm_uv = z['gnm_uv']
    tex_paths = [str(p) for p in z['tex_paths']]
    # her head map = the texture used by the most skin verts
    head_tex_idx = int(np.bincount(src_tex).argmax())
    head_tex = Image.open(tex_paths[head_tex_idx]).convert('RGB')
    bake = Image.open(args.bake).convert('RGB')
    photo = Image.open(args.photo).convert('RGB')
    PW, PH = photo.size

    track = json.load(open(args.track))
    lm = np.array(track[args.photo_frame]['landmarks'])[:, :2]
    photo_centers = {
        'forehead': (lm[151] * 0.45 + lm[10] * 0.55) * [PW, PH],
        'cheek_L': lm[425] * [PW, PH],
        'cheek_R': lm[205] * [PW, PH],
        'chin': (lm[199] * 0.6 + lm[152] * 0.4) * [PW, PH],
        'lips': (lm[0] * 0.5 + lm[17] * 0.5) * [PW, PH],
    }

    CELL, HDR, LBL, CAP = 190, 34, 92, 26
    sheet = Image.new('RGB', (LBL + 3 * CELL, HDR + len(ROWS) * (CELL + CAP)),
                      (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    for j, name in enumerate(['HER TEXTURE', 'BAKE (GNM UV)', 'PHOTO f0004']):
        d.text((LBL + j * CELL + 8, 10), name, fill=(255, 255, 255))
    means = {}
    for i, row in enumerate(ROWS):
        y0 = HDR + i * (CELL + CAP)
        d.text((8, y0 + CELL // 2), row, fill=(255, 255, 255))
        m = np.isin(region, REPORT_REGIONS[row])
        m_tex = m & (src_tex == head_tex_idx)
        patches = [
            crop_uv(head_tex, np.median(src_uv[m_tex], axis=0), 0.05),
            crop_uv(bake, np.median(gnm_uv[m], axis=0), 0.05),
            crop_px(photo, *photo_centers[row], 0.055 * PW),
        ]
        means[row] = {}
        for j, patch in enumerate(patches):
            arr = np.asarray(patch, dtype=np.float64)
            mean = arr.reshape(-1, 3).mean(0)
            means[row][['source', 'bake', 'photo'][j]] = [round(float(x), 1) for x in mean]
            sheet.paste(patch.resize((CELL, CELL)), (LBL + j * CELL, y0))
            d.text((LBL + j * CELL + 8, y0 + CELL + 6),
                   f'RGB {mean[0]:.0f} {mean[1]:.0f} {mean[2]:.0f}',
                   fill=(230, 230, 230))
    sheet.save(args.out)
    print(json.dumps(means, indent=1))
    print('strip ->', args.out)


if __name__ == '__main__':
    main()
