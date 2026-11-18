#!/usr/bin/env python3
"""Step 2b: DENSE source-extracted paint texture (v3).

v1/v2 (11-point TPS per frame + median) came out SMEARED on own-eyes
check: the thin-plate spline aligns only the 11 anchors exactly, so
lashes/glitter/brow-line edges land a few px differently per frame and the
median blurs them. The single-frame warps are sharp — the median is the
problem, not the source.

v3 method (dense mesh warp, industry-standard texture extraction):
1. Canonical layout = mean of the 7 neutral frames' 468 landmarks,
   normalised (nose tip -> (512,640), face height forehead->chin = 900px)
   on a 1024x1024 canvas. Measured, not drawn.
2. Delaunay triangulation of the canonical points (scipy).
3. Per frame: per-triangle affine warp into canonical space (exact at
   every landmark, so fine detail aligns across frames). White-balance
   applied first (same measured white-base method as v1/v2).
4. Per-pixel median of the 7 canonically-warped frames.
5. ONE thin-plate spline (canonical 11 anchors -> G8F UV px1024) applied
   once to the sharp composite (no cross-frame blur from this step).
6. Lip region: the 7 frames are all closed-mouth, so no separate set.

Run: LD_LIBRARY_PATH=$PWD/lib ./venv-mp/bin/python extract_dense.py
"""
import json
import cv2
import numpy as np
from scipy.interpolate import RBFInterpolator
from scipy.spatial import Delaunay

BASE = "/home/hatch/workspace/_honeybebou-newmodel-20261117/paint-source"
UV = 1024
NEUTRAL = ["ig_170", "ig_185", "ig_200", "ig_210", "orig_190", "orig_200",
           "orig_210"]
ANCHOR_LM = {
    "nose_tip": 1, "eye_center_L": 473, "eye_center_R": 468,
    "outer_eye_corner_L": 263, "outer_eye_corner_R": 33,
    "brow_line_L": 296, "brow_line_R": 66,
    "cheek_dot_L": 425, "cheek_dot_R": 205,
    "chin": 152, "forehead_top": 10,
}
FACE_OVAL = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288,
             397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136,
             172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]

def white_balance(bgr, oval_poly):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    mask = np.zeros(bgr.shape[:2], dtype=np.uint8)
    cv2.fillPoly(mask, [oval_poly.astype(np.int32)], 255)
    h, s, v = cv2.split(hsv)
    white = (mask > 0) & (s < 38) & (v > 180)
    n = int(white.sum())
    if n < 500:
        return np.ones(3), n
    med = np.median(bgr[white].reshape(-1, 3).astype(np.float64), axis=0)
    lum = float(np.mean(med))
    return np.clip(lum / np.maximum(med, 1.0), 0.5, 2.0), n

def build_maps(canonical, frame_pts, tri):
    """Inverse maps canonical(1024x1024) -> frame coords, per-triangle affine."""
    map_x = np.full((UV, UV), -1, dtype=np.float32)
    map_y = np.full((UV, UV), -1, dtype=np.float32)
    for t in tri.simplices:
        src = frame_pts[t].astype(np.float32)   # 3x2 frame coords
        dst = canonical[t].astype(np.float32)   # 3x2 canonical coords
        M = cv2.getAffineTransform(dst, src)    # canonical -> frame
        x0, y0 = np.floor(dst.min(axis=0)).astype(int)
        x1, y1 = np.ceil(dst.max(axis=0)).astype(int)
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(UV, x1 + 1), min(UV, y1 + 1)
        if x1 <= x0 or y1 <= y0:
            continue
        xs, ys = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
        # barycentric inside-test in canonical space
        d = dst
        den = (d[1, 1] - d[2, 1]) * (d[0, 0] - d[2, 0]) + (d[2, 0] - d[1, 0]) * (d[0, 1] - d[2, 1])
        if abs(den) < 1e-9:
            continue
        a = ((d[1, 1] - d[2, 1]) * (xs - d[2, 0]) + (d[2, 0] - d[1, 0]) * (ys - d[2, 1])) / den
        b = ((d[2, 1] - d[0, 1]) * (xs - d[2, 0]) + (d[0, 0] - d[2, 0]) * (ys - d[2, 1])) / den
        c = 1 - a - b
        inside = (a >= -0.02) & (b >= -0.02) & (c >= -0.02)
        if not inside.any():
            continue
        sx = M[0, 0] * xs + M[0, 1] * ys + M[0, 2]
        sy = M[1, 0] * xs + M[1, 1] * ys + M[1, 2]
        region_x = map_x[y0:y1, x0:x1]
        region_y = map_y[y0:y1, x0:x1]
        region_x[inside] = sx[inside]
        region_y[inside] = sy[inside]
    return map_x, map_y

def main():
    fm = json.load(open(BASE + "/facemesh.json"))
    by_name = {r["name"]: r for r in fm if r.get("ok")}
    uv_anchors = json.load(open("/home/hatch/workspace/_honeybebou-newmodel-20261117/model/UV-ANCHORS.json"))["anchors"]
    # canonical layout: mean of normalised neutral landmarks
    normed = []
    for name in NEUTRAL:
        p = np.array(by_name[name]["landmarks"], dtype=np.float64)
        nose = p[1].copy()
        fh = np.linalg.norm(p[152] - p[10])
        q = (p - nose) * (900.0 / fh) + np.array([512.0, 640.0])
        normed.append(q)
    canonical = np.mean(normed, axis=0)
    print("canonical layout built from", len(normed), "frames; "
          f"nose at {canonical[1]}, chin at {canonical[152]}, forehead at {canonical[10]}")
    tri = Delaunay(canonical)
    print("delaunay triangles:", len(tri.simplices))
    # canonical face-oval mask
    oval_mask = np.zeros((UV, UV), dtype=np.uint8)
    cv2.fillPoly(oval_mask, [canonical[FACE_OVAL].astype(np.int32)], 255)
    oval = oval_mask > 127

    warped, masks, info = [], [], []
    for name in NEUTRAL:
        rec = by_name[name]
        bgr = cv2.imread(rec["path"])
        pts = np.array(rec["landmarks"], dtype=np.float64)
        gains, n_white = white_balance(bgr, pts[FACE_OVAL])
        f = np.clip(bgr.astype(np.float64) * gains[None, None, :], 0, 255).astype(np.uint8)
        rgb = cv2.cvtColor(f, cv2.COLOR_BGR2RGB).astype(np.float32)
        mx, my = build_maps(canonical, pts, tri)
        w = cv2.remap(rgb, mx, my, cv2.INTER_LINEAR,
                      borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
        # valid where the map landed inside the frame
        valid = (mx >= 0) & (my >= 0) & (mx < bgr.shape[1]) & (my < bgr.shape[0]) & oval
        warped.append(w); masks.append(valid)
        info.append({"name": name, "wb_gains_bgr": [round(float(g), 3) for g in gains],
                     "white_px": n_white, "valid_px": int(valid.sum())})
        print(f"{name}: canonical warp done, valid {int(valid.sum())} px, wb {np.round(gains,3)}", flush=True)
        cv2.imwrite(BASE + f"/dense_{name}.png",
                    cv2.cvtColor(np.clip(w, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))

    W = np.stack(warped); M = np.stack(masks)
    med = np.nanmedian(np.where(M[..., None], W, np.nan), axis=0)
    valid = M.any(axis=0)
    comp = np.where(valid[..., None], med, 0)
    cv2.imwrite(BASE + "/dense_canonical.png",
                cv2.cvtColor(np.clip(comp, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
    print(f"canonical composite: valid {int(valid.sum())} px, median samples {float(np.median(M.sum(axis=0)[valid])):.1f}")

    # ONE TPS: canonical 7 anatomical anchors -> G8F UV px1024.
    # NOTE (2026-11-18): this 7-point warp is an INTERMEDIATE. The
    # deliverable warp is final_tps.py (11 points: 7 anatomical + 4
    # measured paint anchors, Newton-inverted remap). This section is
    # kept correct (Newton inverse, see below) so the script stands alone.
    # REMAP DIRECTION (v3g fix): cv2.remap needs the INVERSE TPS (for each
    # output UV pixel, the source canonical coords). Using the forward TPS
    # as the remap maps puts the features ~300px too high (measured on
    # v3e). The inverse is computed by Newton iteration on a 4px grid.
    tps_names = ["nose_tip", "eye_center_L", "eye_center_R",
                 "outer_eye_corner_L", "outer_eye_corner_R",
                 "chin", "forehead_top"]
    can_pts = np.array([canonical[ANCHOR_LM[n]] for n in tps_names], dtype=np.float64)
    uv_pts = np.array([uv_anchors[n]["px1024"] for n in tps_names], dtype=np.float64)
    rx = RBFInterpolator(can_pts, uv_pts[:, 0], kernel="thin_plate_spline", smoothing=0)
    ry = RBFInterpolator(can_pts, uv_pts[:, 1], kernel="thin_plate_spline", smoothing=0)

    def F(pts):
        pts = np.asarray(pts, dtype=np.float64)
        return np.stack([rx(pts), ry(pts)], axis=1)

    step = 4
    gy, gx = np.mgrid[0:UV:step, 0:UV:step]
    uv_c = np.stack([gx.ravel(), gy.ravel()], axis=1).astype(np.float64)
    c = uv_c.copy()
    eps = 1.0
    for _ in range(5):
        fc = F(c)
        r = fc - uv_c
        if np.max(np.abs(r)) < 0.01:
            break
        fx_p = F(c + np.array([eps, 0.0])); fx_m = F(c - np.array([eps, 0.0]))
        fy_p = F(c + np.array([0.0, eps])); fy_m = F(c - np.array([0.0, eps]))
        j00 = (fx_p[:, 0] - fx_m[:, 0]) / (2 * eps)
        j01 = (fy_p[:, 0] - fy_m[:, 0]) / (2 * eps)
        j10 = (fx_p[:, 1] - fx_m[:, 1]) / (2 * eps)
        j11 = (fy_p[:, 1] - fy_m[:, 1]) / (2 * eps)
        det = j00 * j11 - j01 * j10
        det = np.where(np.abs(det) < 1e-9, 1e-9, det)
        dx = (j11 * r[:, 0] - j01 * r[:, 1]) / det
        dy = (-j10 * r[:, 0] + j00 * r[:, 1]) / det
        c = c - np.stack([dx, dy], axis=1)
    resid = np.max(np.abs(F(c) - uv_c), axis=1)
    print(f"newton inverse: max residual {resid.max():.3f}px")
    map_x = cv2.resize(c[:, 0].reshape(gy.shape).astype(np.float32), (UV, UV),
                       interpolation=cv2.INTER_LINEAR)
    map_y = cv2.resize(c[:, 1].reshape(gy.shape).astype(np.float32), (UV, UV),
                       interpolation=cv2.INTER_LINEAR)
    final = cv2.remap(comp.astype(np.float32), map_x, map_y, cv2.INTER_LINEAR,
                      borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    fmask = cv2.remap(valid.astype(np.uint8) * 255, map_x, map_y, cv2.INTER_NEAREST,
                      borderMode=cv2.BORDER_CONSTANT, borderValue=0) > 127
    final = np.where(fmask[..., None], final, 0)
    rgb8 = np.clip(final, 0, 255).astype(np.uint8)
    cv2.imwrite(BASE + "/honeybebou_paint_source.png",
                cv2.cvtColor(rgb8, cv2.COLOR_RGB2BGR))
    # RGBA overlay from saturation distance from the white base
    hsv = cv2.cvtColor(rgb8, cv2.COLOR_RGB2HSV)
    sat = hsv[..., 1].astype(np.float64) / 255.0
    alpha = np.clip((sat - 0.10) / 0.25, 0, 1)
    alpha = cv2.GaussianBlur(alpha.astype(np.float32), (0, 0), 1.0)
    alpha = np.where(fmask, alpha, 0).astype(np.float32)
    rgba = np.dstack([rgb8, (alpha * 255).astype(np.uint8)])
    cv2.imwrite(BASE + "/honeybebou_paint_source_rgba.png",
                cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA))
    print(f"v3 done: valid {int(fmask.sum())} px ({100*fmask.mean():.1f}%)")
    # Verification: locate the painted teardrop (cyan-blue blob) and the
    # hot-pink brow line in the final UV image, and compare with the lane's
    # paint-placement anchors (cheek_dot 718,736 / 306,736; brow_line 699,433
    # / 325,433). The paint must land where the anatomy puts it; a big
    # mismatch means the anchor (draft placement) is wrong, not the warp.
    hsv_f = cv2.cvtColor(rgb8, cv2.COLOR_RGB2HSV)
    teal = cv2.inRange(hsv_f, np.array([85, 90, 60]), np.array([105, 255, 255]))
    teal = np.where(fmask, teal, 0).astype(np.uint8)
    n_lbl, _, stats, cents = cv2.connectedComponentsWithStats(teal, 8)
    blobs = [(int(stats[i, cv2.CC_STAT_AREA]), cents[i].tolist())
             for i in range(1, n_lbl) if stats[i, cv2.CC_STAT_AREA] >= 20]
    blobs.sort(reverse=True)
    print("teal blobs (area, centroid):", blobs[:6])
    print("lane cheek_dot anchors: L (718,736) R (306,736)")
    pink = cv2.inRange(hsv_f, np.array([145, 90, 120]), np.array([175, 255, 255]))
    pink = np.where(fmask, pink, 0).astype(np.uint8)
    # brow line = pink pixels in the upper face (y < 500), left/right halves
    for half, xlo, xhi in (("L", 512, 1024), ("R", 0, 512)):
        band = pink[:500, xlo:xhi]
        ys, xs = np.where(band > 0)
        if len(ys):
            print(f"pink brow {half}: centroid ({xs.mean()+xlo:.0f}, {ys.mean():.0f}), "
                  f"n={len(ys)}, y range {ys.min()}-{ys.max()}")
    print("lane brow_line anchors: L (699,433) R (325,433)")
    json.dump({"method": "dense-mesh-warp v3g (7 anatomical TPS anchors, Newton-inverted remap; deliverable warp is final_tps.py, 11 points)",
               "frames": info,
               "canonical": {"nose": canonical[1].tolist(),
                             "chin": canonical[152].tolist(),
                             "forehead": canonical[10].tolist()},
               "triangles": len(tri.simplices),
               "valid_px": int(fmask.sum())},
              open(BASE + "/extract-report.json", "w"), indent=1)

if __name__ == "__main__":
    main()
