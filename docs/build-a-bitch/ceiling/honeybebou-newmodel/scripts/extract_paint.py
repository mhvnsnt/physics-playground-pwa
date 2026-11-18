#!/usr/bin/env python3
"""Step 2: source-extracted paint texture — MediaPipe Face Mesh unwrap into
G8F UV space + median composite. EVERY pixel comes from a source frame.

Method (no drawing, no invented colours):
- 15 TPS control points: MediaPipe landmark image coords -> G8F UV px1024
  (UV-ANCHORS.json). Reverse TPS (UV -> image) via scipy RBFInterpolator
  (thin_plate_spline, exact), evaluated on the 1024x1024 UV grid, sampled
  with cv2.remap (bilinear). Face-oval mask + lip mask are rasterised in
  image space and remapped the same way.
- White balance per frame: the white base is matte WHITE over the whole
  face (STUDY.md). Median colour of near-white, low-saturation pixels
  inside the face oval gives the per-frame illuminant; channel gains
  neutralise it. Gains are measured from the source, recorded per frame.
- Composite: per-UV-pixel median across the selected frames (general set);
  the lip region uses only relaxed/closed-mouth frames (mouth-pull frames
  stretch the lip paint). Variant frames (purple/red/heart nose) are never
  used for the nose — only cyan-blue-dot exact frames are in the set.
- RGBA overlay: alpha from measured paint-vs-base segmentation (saturation
  distance from the white base after white-balance), soft-thresholded.
  Documented, not hand-edited.

Run with the paint-source venv:
  LD_LIBRARY_PATH=$PWD/lib ./venv-mp/bin/python extract_paint.py
"""
import json, os
import cv2
import numpy as np
from scipy.interpolate import RBFInterpolator

BASE = "/home/hatch/workspace/_honeybebou-newmodel-20261117/paint-source"
HUNT = "/home/hatch/workspace/_honeybebou-newmodel-20261117/source-hunt"

# NOTE: upper/lower lid anchors are DROPPED — in UV-ANCHORS.json the lid
# anchors coincide exactly with each other in UV space (upper_lid_L and
# lower_lid_L are both px (641,568); same for R at (383,568)). Duplicate
# control points make the thin-plate spline singular (measured: RBF returns
# 1e19 garbage). The lid region is interpolated between the eye centre,
# brow line and outer corner, which bracket it. 11 control points remain.
# L/R are the MODEL's left/right. In a frontal photo the model's left eye
# is on the image-right side; MediaPipe 468/473 are the subject's left/right
# iris centres, so 468 (subject-left, image-right) -> eye_center_L.
ANCHOR_LM = {
    "nose_tip": 1,
    # Iris indices use the OPPOSITE convention from the other landmarks
    # (measured on best_ig156: lm468 x=276 image-left, lm473 x=719
    # image-right, while all other "left" landmarks are image-right).
    # eye_center_L is the model's left eye (image-right) -> 473.
    "eye_center_L": 473, "eye_center_R": 468,
    "outer_eye_corner_L": 263, "outer_eye_corner_R": 33,
    "brow_line_L": 296, "brow_line_R": 66,
    "cheek_dot_L": 425, "cheek_dot_R": 205,
    "chin": 152, "forehead_top": 10,
}
FACE_OVAL = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288,
             397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136,
             172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
LIPS_OUTER = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 308,
              324, 318, 402, 317, 14, 87, 178, 88, 95]

# General composite set v2 (2026-11-18, after own-eyes check of v1):
# v1 (11 frames) median came out SMEARED — the big-smile stills (fb330,
# fb225) squeeze the whole face (cheeks lifted, eyes squinted) and the
# open-mouth frames shift the jaw, so the median averages different
# expressions into a melted face. The single-frame warps are sharp.
# v2 uses ONLY the consistent-expression frames: relaxed, closed mouth,
# eyes on camera (all from the IG reel + original reel final pose).
# best_ig156 is excluded from v2 general (mouth open, tongue out) — its
# warp is excellent for eyes/nose/cheeks but the open jaw shifts the
# lower face; it stays as a reference frame.
GENERAL = ["ig_170", "ig_185", "ig_200", "ig_210", "orig_190", "orig_200",
           "orig_210"]
# Lip region: relaxed / closed-mouth frames only (mouth_open < 0.06).
LIPS = ["ig_170", "ig_185", "ig_200", "ig_210", "orig_190", "orig_200",
        "orig_210"]
UV = 1024

def load_anchors():
    a = json.load(open("/home/hatch/workspace/_honeybebou-newmodel-20261117/model/UV-ANCHORS.json"))
    uv = {}
    for name, rec in a["anchors"].items():
        uv[name] = np.array(rec["px1024"], dtype=np.float64)
    return uv

def white_balance(bgr, oval_poly):
    """Median colour of near-white low-saturation pixels inside the face
    oval = the illuminant on the known-white base. Returns (gains, n_px)."""
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    mask = np.zeros(bgr.shape[:2], dtype=np.uint8)
    cv2.fillPoly(mask, [oval_poly.astype(np.int32)], 255)
    h, s, v = cv2.split(hsv)
    white = (mask > 0) & (s < 38) & (v > 180)
    n = int(white.sum())
    if n < 500:
        return np.ones(3), n
    med = np.median(bgr[white].reshape(-1, 3).astype(np.float64), axis=0)  # BGR
    lum = float(np.mean(med))
    gains = lum / np.maximum(med, 1.0)  # BGR gains
    gains = np.clip(gains, 0.5, 2.0)
    return gains, n

def warp_frame(bgr, ctrl, uv_pts, gains, pts):
    """White-balance, reverse-TPS warp into 1024x1024 G8F UV space.
    Returns (warped_rgb float, face_mask, lip_mask)."""
    wb = cv2.convertScaleAbs(bgr, alpha=1.0)  # copy
    # apply BGR gains
    f = bgr.astype(np.float64)
    f = f * gains[None, None, :]
    wb = np.clip(f, 0, 255).astype(np.uint8)
    rgb = cv2.cvtColor(wb, cv2.COLOR_BGR2RGB).astype(np.float32)
    # reverse TPS: UV px -> image coords (ctrl = the 15 anchor landmarks)
    rbf_x = RBFInterpolator(uv_pts, ctrl[:, 0], kernel="thin_plate_spline", smoothing=0)
    rbf_y = RBFInterpolator(uv_pts, ctrl[:, 1], kernel="thin_plate_spline", smoothing=0)
    yy, xx = np.mgrid[0:UV, 0:UV]
    grid = np.stack([xx.ravel(), yy.ravel()], axis=1).astype(np.float64)
    map_x = rbf_x(grid).reshape(UV, UV).astype(np.float32)
    map_y = rbf_y(grid).reshape(UV, UV).astype(np.float32)
    warped = cv2.remap(rgb, map_x, map_y, cv2.INTER_LINEAR,
                       borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    # face-oval mask: rasterise in image space, remap nearest
    oval_mask = np.zeros(bgr.shape[:2], dtype=np.uint8)
    cv2.fillPoly(oval_mask, [pts[FACE_OVAL].astype(np.int32)], 255)
    face_mask = cv2.remap(oval_mask, map_x, map_y, cv2.INTER_NEAREST,
                          borderMode=cv2.BORDER_CONSTANT, borderValue=0) > 127
    lip_mask_img = np.zeros(bgr.shape[:2], dtype=np.uint8)
    cv2.fillPoly(lip_mask_img, [pts[LIPS_OUTER].astype(np.int32)], 255)
    # dilate the lip mask a little (the painted extensions sit beyond the lip line)
    lip_mask_img = cv2.dilate(lip_mask_img, np.ones((15, 15), np.uint8))
    lip_mask = cv2.remap(lip_mask_img, map_x, map_y, cv2.INTER_NEAREST,
                         borderMode=cv2.BORDER_CONSTANT, borderValue=0) > 127
    return warped, face_mask, lip_mask

def main():
    fm = json.load(open(BASE + "/facemesh.json"))
    by_name = {r["name"]: r for r in fm if r.get("ok")}
    uv = load_anchors()
    anchor_names = list(ANCHOR_LM.keys())
    uv_pts = np.array([uv[n] for n in anchor_names], dtype=np.float64)
    print("anchors:", len(anchor_names))
    # sanity: L/R check — landmark 468 (subject-left iris) must be image-right
    r0 = by_name["best_ig156"]
    p0 = np.array(r0["landmarks"])
    print(f"L/R check best_ig156: lm468 x={p0[468,0]:.0f} lm473 x={p0[473,0]:.0f} "
          f"(468 should be > 473: subject-left iris is image-right)")
    print(f"  nose lm1=({p0[1,0]:.0f},{p0[1,1]:.0f}) chin lm152=({p0[152,0]:.0f},{p0[152,1]:.0f}) "
          f"forehead lm10=({p0[10,0]:.0f},{p0[10,1]:.0f})")

    warped_list, masks, lip_masks, info = [], [], [], []
    for name in GENERAL + [n for n in LIPS if n not in GENERAL]:
        rec = by_name[name]
        bgr = cv2.imread(rec["path"])
        pts = np.array(rec["landmarks"], dtype=np.float64)
        ctrl = np.array([pts[ANCHOR_LM[n]] for n in anchor_names], dtype=np.float64)
        gains, n_white = white_balance(bgr, pts[FACE_OVAL])
        w, fm_, lm_ = warp_frame(bgr, ctrl, uv_pts, gains, pts)
        warped_list.append(w); masks.append(fm_); lip_masks.append(lm_)
        info.append({"name": name, "path": rec["path"], "kind": rec["kind"],
                     "yaw": rec["yaw_deg"], "pitch": rec["pitch_deg"],
                     "lap_var": rec["lap_var"], "mouth_open": rec["mouth_open"],
                     "wb_gains_bgr": [round(float(g), 3) for g in gains],
                     "white_px": n_white, "in_lip_set": name in LIPS})
        print(f"{name}: warped, wb gains BGR {np.round(gains,3)}, white px {n_white}", flush=True)
        cv2.imwrite(BASE + f"/warp_{name}.png",
                    cv2.cvtColor(np.clip(w, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))

    W = np.stack(warped_list)          # (N, 1024, 1024, 3)
    M = np.stack(masks)                # (N, 1024, 1024) bool
    L = np.stack(lip_masks)
    is_lip_set = np.array([i["in_lip_set"] for i in info])
    # general composite: per-pixel median over valid samples
    comp = np.zeros((UV, UV, 3), dtype=np.float64)
    count = np.zeros((UV, UV), dtype=np.int32)
    for i in range(len(info)):
        comp[M[i]] += W[i][M[i]]
        count[M[i]] += 1
    # median needs the stack; do it with nan-median
    Ws = np.where(M[..., None], W, np.nan)
    med = np.nanmedian(Ws, axis=0)
    # lip region: median over lip-set frames only
    Ws_lip = np.where((M & is_lip_set[:, None, None])[..., None], W, np.nan)
    med_lip = np.nanmedian(Ws_lip, axis=0)
    lip_union = L[is_lip_set].any(axis=0) if is_lip_set.any() else np.zeros((UV, UV), bool)
    final = np.where(lip_union[..., None], med_lip, med)
    valid = count >= 1
    lip_valid = lip_union & (np.sum(M & is_lip_set[:, None, None], axis=0) >= 2)
    final_valid = valid & (~lip_union | lip_valid)
    final = np.where(final_valid[..., None], final, 0)
    # RGBA overlay: alpha from saturation distance from the white base
    hsv = cv2.cvtColor(np.clip(final, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV)
    sat = hsv[..., 1].astype(np.float64) / 255.0
    alpha = np.clip((sat - 0.10) / 0.25, 0, 1)
    alpha = cv2.GaussianBlur(alpha.astype(np.float32), (0, 0), 1.0)
    alpha = np.where(final_valid, alpha, 0).astype(np.float32)
    rgb8 = np.clip(final, 0, 255).astype(np.uint8)
    rgba = np.dstack([rgb8, (alpha * 255).astype(np.uint8)])
    cv2.imwrite(BASE + "/honeybebou_paint_source.png",
                cv2.cvtColor(rgb8, cv2.COLOR_RGB2BGR))
    cv2.imwrite(BASE + "/honeybebou_paint_source_rgba.png",
                cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA))
    # coverage stats
    print(f"valid px: {int(final_valid.sum())} / {UV*UV} "
          f"({100*final_valid.mean():.1f}%); lip px: {int(lip_union.sum())}")
    print(f"median samples/px: {float(np.median(count[valid])):.1f}; "
          f"min samples in face: {int(count[valid].min())}")
    json.dump({"frames": info, "uv": UV,
               "valid_px": int(final_valid.sum()),
               "lip_px": int(lip_union.sum())},
              open(BASE + "/extract-report.json", "w"), indent=1)
    print("wrote honeybebou_paint_source.png + _rgba.png + extract-report.json")

if __name__ == "__main__":
    main()
