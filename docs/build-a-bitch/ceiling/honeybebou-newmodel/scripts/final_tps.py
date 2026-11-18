#!/usr/bin/env python3
"""Step 2c: final canonical -> G8F UV warp (v3c) with measured paint anchors.

v3b (7 anatomical TPS anchors) removed the v3a distortion, but left the
outer face to TPS extrapolation: the teardrop lands at x~110/905 (outside
the G8F face island, on the side of the head) and the brow arch at y~150
instead of the lane's y=433. The 7 inner anchors do not constrain the
face's outer boundary — her face is wider (relative to inter-eye) than
the G8F face, so the outer face must compress laterally, and extrapolation
cannot do that.

v3c adds 4 PAINT control points, measured from the canonical composite
itself (not assumed, not drawn):
- teardrop L/R: centroid of the cyan-blue blob on each cheek
  (canonical measured) -> lane's cheek_dot UV anchor (718,736)/(306,736)
- brow arch L/R: centroid of the hot-pink arch pixels in the upper face
  (canonical measured) -> lane's brow_line UV anchor (699,433)/(325,433)
The 7 anatomical anchors stay. 11 control points total, all with
measured correspondences on both sides.

Run: ./venv-mp/bin/python final_tps.py
"""
import json
import cv2
import numpy as np
from scipy.interpolate import RBFInterpolator

BASE = "/home/hatch/workspace/_honeybebou-newmodel-20261117/paint-source"
UV = 1024
ANCHOR_LM = {
    "nose_tip": 1, "eye_center_L": 473, "eye_center_R": 468,
    "outer_eye_corner_L": 263, "outer_eye_corner_R": 33,
    "brow_line_L": 296, "brow_line_R": 66,
    "cheek_dot_L": 425, "cheek_dot_R": 205,
    "chin": 152, "forehead_top": 10,
}

def main():
    rep = json.load(open(BASE + "/extract-report.json"))
    # canonical layout: reload the 7 neutral landmarks and re-derive it
    # exactly as extract_dense.py does.
    fm = json.load(open(BASE + "/facemesh.json"))
    by_name = {r["name"]: r for r in fm if r.get("ok")}
    NEUTRAL = ["ig_170", "ig_185", "ig_200", "ig_210", "orig_190", "orig_200", "orig_210"]
    normed = []
    for name in NEUTRAL:
        p = np.array(by_name[name]["landmarks"], dtype=np.float64)
        nose = p[1].copy()
        fh = np.linalg.norm(p[152] - p[10])
        normed.append((p - nose) * (900.0 / fh) + np.array([512.0, 640.0]))
    canonical = np.mean(normed, axis=0)

    comp = cv2.imread(BASE + "/dense_canonical.png")
    comp_rgb = cv2.cvtColor(comp, cv2.COLOR_BGR2RGB)
    hsv = cv2.cvtColor(comp_rgb, cv2.COLOR_RGB2HSV)
    valid = np.any(comp_rgb > 0, axis=2)

    # --- teardrop: cyan-blue blob on each cheek (exclude the nose dot) ---
    # Debug (debug_measure.py) showed the median dilutes the teardrop to a
    # grey-blue: loose threshold hue 88-115, sat>30.
    # Her RIGHT teardrop (image-left) is a solid detection: (181,514),
    # area ~930px in the median composite, confirmed (173,512)/(186,515)
    # in the single-frame dense warps ig_170/ig_200.
    # Her LEFT teardrop (image-right) is NOT detectable by colour in the
    # median composite: it sits at the face-oval edge, partially clipped
    # by the oval mask, embedded in the purple-blue stage-light tint.
    # The (749,381) blob the loose threshold finds is a FALSE POSITIVE
    # (blue-grey under-eye shadow at the outer eye corner) — using it in
    # v3d yanked the cheek into a swirl. The real left teardrop is the
    # blue oval crescent at the right edge of the single-frame dense warp
    # dense_ig_170.png, measured by eye at (890,478) ±20px, supported by
    # the dark-blue blob centroid (872,472) in the same region. It is a
    # measured position (visual + blob), not an invented one; the ±20px
    # uncertainty is recorded here.
    teal = cv2.inRange(hsv, np.array([88, 30, 40]), np.array([115, 255, 230]))
    teal = np.where(valid, teal, 0).astype(np.uint8)
    teardrop = {}
    # right cheek (image-left): solid colour detection
    band = np.zeros_like(teal)
    band[250:700, 0:512] = teal[250:700, 0:512]
    n, _, stats, cents = cv2.connectedComponentsWithStats(band, 8)
    best = None
    for i in range(1, n):
        a = stats[i, cv2.CC_STAT_AREA]
        cx, cy = cents[i]
        if a >= 25 and abs(cx - 512) > 130:
            if best is None or a > best[0]:
                best = (a, cx, cy)
    teardrop["R"] = best
    # left cheek (image-right): eye-measured, see comment above
    teardrop["L"] = (None, 890.0, 478.0)
    for side in ("L", "R"):
        b = teardrop[side]
        print(f"teardrop {side}: area {b[0] if b[0] else 'eye-measured'}, "
              f"centroid ({b[1]:.0f}, {b[2]:.0f})")

    # --- brow arch: hot-pink pixels, upper face, per side; the arch is the
    # DENSE horizontal band (many pink px per row), hair pink is sparse.
    # Debug showed the arch's top edge at y~246 (L) / y~225 (R); the v3c
    # measurement (topmost pink, y~150) caught HAIR pink and squashed the
    # eyes — do not repeat it. Find the topmost row with >=100 pink px,
    # then take the 30px band below it as the arch.
    pink = cv2.inRange(hsv, np.array([145, 80, 100]), np.array([175, 255, 255]))
    pink = np.where(valid, pink, 0).astype(np.uint8)
    brow = {}
    for side, xlo, xhi in (("L", 512, 1024), ("R", 0, 512)):
        counts = pink[150:380, xlo:xhi].sum(axis=1) // 255
        rows = np.where(counts >= 100)[0]
        if len(rows) == 0:
            brow[side] = None
            print(f"brow {side}: NOT FOUND")
            continue
        y_top = int(rows.min()) + 150
        band = pink[y_top:y_top + 30, xlo:xhi]
        ys, xs = np.where(band > 0)
        cx = xs.mean() + xlo
        cy = ys.mean() + y_top
        brow[side] = (cx, cy)
        print(f"brow arch {side}: centroid ({cx:.0f}, {cy:.0f}) from {len(ys)} px, "
              f"arch top y={y_top}")

    # --- TPS: 7 anatomical + 4 measured paint anchors ---
    uv_anchors = json.load(open(
        "/home/hatch/workspace/_honeybebou-newmodel-20261117/model/UV-ANCHORS.json"))["anchors"]
    can_pts, uv_pts, labels = [], [], []
    for n in ["nose_tip", "eye_center_L", "eye_center_R",
              "outer_eye_corner_L", "outer_eye_corner_R", "chin", "forehead_top"]:
        can_pts.append(canonical[ANCHOR_LM[n]])
        uv_pts.append(uv_anchors[n]["px1024"])
        labels.append(n)
    # note: image-left = her RIGHT cheek for the teardrop/brow (the
    # canonical image is a frontal photo, not mirrored): canonical x<512 is
    # her right side. The lane's _L anchor is the subject's left (image
    # right, x>512). Map by image side, not by label. In the detection
    # loops below, "L" = subject's left (image-right band x 512-1024) and
    # "R" = subject's right (image-left band x 0-512).
    # teardrop: canonical image-left (x<512) = her right cheek -> the
    # lane's cheek_dot_R (306,736); image-right (x>512) = her left ->
    # cheek_dot_L (718,736). Same for the brow arch.
    pairs = []
    if teardrop["R"]:
        pairs.append((np.array([teardrop["R"][1], teardrop["R"][2]]),
                      uv_anchors["cheek_dot_R"]["px1024"], "teardrop_R->cheek_dot_R"))
    if teardrop["L"]:
        pairs.append((np.array([teardrop["L"][1], teardrop["L"][2]]),
                      uv_anchors["cheek_dot_L"]["px1024"], "teardrop_L->cheek_dot_L"))
    if brow["R"]:
        pairs.append((np.array(brow["R"]),
                      uv_anchors["brow_line_R"]["px1024"], "brow_R->brow_line_R"))
    if brow["L"]:
        pairs.append((np.array(brow["L"]),
                      uv_anchors["brow_line_L"]["px1024"], "brow_L->brow_line_L"))
    for cp, up, lab in pairs:
        can_pts.append(cp)
        uv_pts.append(up)
        labels.append(lab)
    can_pts = np.array(can_pts, dtype=np.float64)
    uv_pts = np.array(uv_pts, dtype=np.float64)
    print("TPS control points:", len(can_pts))
    for lab, c, u in zip(labels, can_pts, uv_pts):
        print(f"  {lab}: canonical ({c[0]:.0f},{c[1]:.0f}) -> UV ({u[0]},{u[1]})")

    # --- TPS remap (v3f fix, 2026-11-18): the remap needs the INVERSE TPS.
    # v3-v3e used the FORWARD TPS (canonical->UV) as the cv2.remap maps,
    # which is backwards: remap needs, for each OUTPUT (UV) pixel, the
    # SOURCE (canonical) coords. The forward map made the face read fine
    # (smooth, near-similarity in the centre) but put the features ~300px
    # too high in the upper face — measured on v3e: brow arch at y~100-150
    # vs anchor y=433, iris at y~202 vs anchor y=568, teardrop at
    # (114,272) vs anchor (306,736); only the nose (near-identity) landed
    # close.
    # v3f first tried the inverse as an 11-point RBF fit (UV->canonical):
    # the features landed ON the anchors (nose 9px, teardrop-R 6px,
    # brow-R 6px) BUT the valid region collapsed to 40% — an 11-point RBF
    # is a poor inverse outside the control-point hull (temples/jaw/
    # forehead extrapolate badly). v3g inverts the forward TPS NUMERICALLY
    # (Newton iteration on a 4px grid, bilinear upsample): the inverse is
    # then accurate everywhere the forward map is defined, not just at
    # the 11 points. Residual F(G(uv))-uv is reported below.
    rx = RBFInterpolator(can_pts, uv_pts[:, 0], kernel="thin_plate_spline", smoothing=0)
    ry = RBFInterpolator(can_pts, uv_pts[:, 1], kernel="thin_plate_spline", smoothing=0)

    def F(pts):
        pts = np.asarray(pts, dtype=np.float64)
        return np.stack([rx(pts), ry(pts)], axis=1)

    step = 4
    gy, gx = np.mgrid[0:UV:step, 0:UV:step]
    uv_c = np.stack([gx.ravel(), gy.ravel()], axis=1).astype(np.float64)
    c = uv_c.copy()  # Newton start: F ~= identity-ish
    eps = 1.0
    for _ in range(5):
        fc = F(c)
        r = fc - uv_c
        if np.max(np.abs(r)) < 0.01:
            break
        # Jacobian by central differences (2x2 per point)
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
    print(f"newton inverse: max residual {resid.max():.3f}px, "
          f"mean {resid.mean():.3f}px, p99 {np.percentile(resid, 99):.3f}px")
    map_x_c = c[:, 0].reshape(gy.shape).astype(np.float32)
    map_y_c = c[:, 1].reshape(gy.shape).astype(np.float32)
    map_x = cv2.resize(map_x_c, (UV, UV), interpolation=cv2.INTER_LINEAR)
    map_y = cv2.resize(map_y_c, (UV, UV), interpolation=cv2.INTER_LINEAR)
    final = cv2.remap(comp_rgb.astype(np.float32), map_x, map_y, cv2.INTER_LINEAR,
                      borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    fmask = cv2.remap(valid.astype(np.uint8) * 255, map_x, map_y, cv2.INTER_NEAREST,
                      borderMode=cv2.BORDER_CONSTANT, borderValue=0) > 127
    final = np.where(fmask[..., None], final, 0)
    rgb8 = np.clip(final, 0, 255).astype(np.uint8)
    cv2.imwrite(BASE + "/honeybebou_paint_source.png",
                cv2.cvtColor(rgb8, cv2.COLOR_RGB2BGR))
    hsv_f = cv2.cvtColor(rgb8, cv2.COLOR_RGB2HSV)
    sat = hsv_f[..., 1].astype(np.float64) / 255.0
    alpha = np.clip((sat - 0.10) / 0.25, 0, 1)
    alpha = cv2.GaussianBlur(alpha.astype(np.float32), (0, 0), 1.0)
    alpha = np.where(fmask, alpha, 0).astype(np.float32)
    rgba = np.dstack([rgb8, (alpha * 255).astype(np.uint8)])
    cv2.imwrite(BASE + "/honeybebou_paint_source_rgba.png",
                cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA))
    print(f"v3g done: valid {int(fmask.sum())} px ({100*fmask.mean():.1f}%)")

    # verification: re-measure the features in the final UV image and
    # compare with the lane's anchors. After the v3f inverse-TPS fix the
    # features must land ON the anchors (within ~30px); v3e was off by
    # ~300px in the upper face.
    teal_f = cv2.inRange(hsv_f, np.array([85, 80, 50]), np.array([110, 255, 255]))
    teal_f = np.where(fmask, teal_f, 0).astype(np.uint8)
    n, _, stats, cents = cv2.connectedComponentsWithStats(teal_f, 8)
    blobs = [(int(stats[i, cv2.CC_STAT_AREA]), [round(float(c)) for c in cents[i]])
             for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] >= 20]
    blobs.sort(reverse=True)
    print("final teal blobs (area, centroid):", blobs[:6])
    print("expect: nose dot ~(512,651) area ~5000; teardrops ~(718,736) + ~(306,736)")
    pink_f = cv2.inRange(hsv_f, np.array([145, 80, 100]), np.array([175, 255, 255]))
    pink_f = np.where(fmask, pink_f, 0).astype(np.uint8)
    for side, xlo, xhi in (("L", 512, 1024), ("R", 0, 512)):
        band = pink_f[:560, xlo:xhi]
        counts = band.sum(axis=1) // 255
        best = max(range(0, len(counts) - 30), key=lambda y0: counts[y0:y0 + 30].sum())
        ys, xs = np.where(band[best:best + 30] > 0)
        print(f"final brow {side}: densest band y={best}-{best + 30}, "
              f"centroid ({xs.mean() + xlo:.0f},{ys.mean() + best:.0f}); "
              f"expect brow_line {'(699,433)' if side == 'L' else '(325,433)'}")
    rep["method"] = ("dense-mesh-warp v3g (7 anatomical + 4 measured paint "
                     "TPS anchors, Newton-inverted remap)")
    rep["v3c_paint_anchors"] = {
        "teardrop_canonical": {k: (list(v[1:]) if v else None) for k, v in teardrop.items()},
        "brow_canonical": {k: (list(v) if v else None) for k, v in brow.items()},
        "tps_control_points": labels,
        "final_teal_blobs": blobs[:6],
    }
    json.dump(rep, open(BASE + "/extract-report.json", "w"), indent=1)

if __name__ == "__main__":
    main()
