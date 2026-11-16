"""Fit the ICT-FaceKit Light identity model (100 PCA modes, 1-sigma units)
to MediaPipe 468 landmarks. Adapted from the house-basis fit.py (same
2D-similarity + ridge method, same §6 gate report) with the ICT axes:
X left-right, Y up, Z forward (nose toward +Z, camera at +Z), units cm.
MediaPipe z convention: nose (closest to camera) is most negative, so the
template depth channel is -(T_z - cz)/ortho.

Usage:
  python3 fit_ict.py <identity_landmarks.json> <out_dir> [--components N] [--lam L]
  python3 fit_ict.py --synthetic-ict <out_dir>   # control: known ICT identity
"""
import numpy as np, json, os, sys, argparse

BASE = os.path.dirname(os.path.abspath(__file__))
ICT = np.load(os.path.join(BASE, "ict_basis.npz"))
MEAN = ICT["mean"].astype(np.float64).reshape(-1, 3)
COMPS = ICT["components"].astype(np.float64)  # (100, 26719, 3) deltas, 1-sigma
STD = ICT["std"].astype(np.float64)           # ones(100)
FACES = ICT["faces"]
LMAP = json.load(open(os.path.join(BASE, "ict_landmark_map.json")))["map"]
VIDX = np.array([LMAP[str(i)]["vertex"] for i in range(468)])
W_LM = np.array([LMAP[str(i)]["weight"] for i in range(468)], dtype=float)
REGION = [LMAP[str(i)]["region"] for i in range(468)]
CAM = json.load(open(os.path.join(BASE, "ict_template_cam.json")))
CX, CY, CZ = CAM["centre"]
ORTHO = CAM["ortho_scale"]
W, H = CAM["res"]

FACE_OVAL = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397,
             365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58,
             132, 93, 234, 127, 162, 21, 54, 103, 67, 109]


def umeyama_2d(src, dst):
    mu_s, mu_d = src.mean(0), dst.mean(0)
    X, Y = src - mu_s, dst - mu_d
    cov = X.T @ Y / len(src)
    U, S, Vt = np.linalg.svd(cov)
    D = np.diag([1, np.linalg.det(Vt.T @ U.T)])
    R = Vt.T @ D @ U.T
    s = (Y * (X @ R.T)).sum() / (X ** 2).sum()
    t = mu_d - s * R @ mu_s
    return s, R, t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input", nargs="?", default=None)
    ap.add_argument("out_dir")
    ap.add_argument("--components", type=int, default=100)
    ap.add_argument("--lam", type=float, default=0.05)
    ap.add_argument("--synthetic-ict", action="store_true")
    args = ap.parse_args()
    ncomp = args.components
    os.makedirs(args.out_dir, exist_ok=True)

    T = MEAN[VIDX]  # (468,3) template landmark positions, ICT cm coords
    # project template landmarks to image space (same framing as the render)
    Tpx = (T[:, 0] - CX) / ORTHO * W + W / 2
    Tpy = H / 2 - (T[:, 1] - CY) / ORTHO * H
    T2 = np.stack([Tpx / W, Tpy / H], axis=1)

    if args.synthetic_ict:
        # control: a KNOWN ICT identity (sample coefficients, first 100 =
        # the Light modes) projected orthographically through the ICT cam.
        # The fitter must recover ~0 error and ~the input weights.
        s = json.load(open(os.path.join(
            os.path.dirname(BASE), "ict-facekit", "sample_data",
            "sample_identity_coeffs.json")))
        w_true = np.array(s["identity_coefficients"][:100], dtype=float)
        deformed = MEAN + (w_true[:, None, None] * COMPS).sum(axis=0)
        L = deformed[VIDX]
        px = (L[:, 0] - CX) / ORTHO * W + W / 2
        py = H / 2 - (L[:, 1] - CY) / ORTHO * H
        pz = -(L[:, 2] - CZ) / ORTHO  # MediaPipe z convention
        P = np.stack([px / W, py / H, pz], axis=1)
        src_note = "synthetic ICT identity (sample_identity_coeffs.json first 100)"
        w_true_note = [round(float(x), 3) for x in w_true]
    else:
        d = json.load(open(args.input))
        lm = d["landmarks"]
        P = np.array([[float(p["x"]), float(p["y"]), float(p["z"])] for p in lm],
                     dtype=np.float64)
        src_note = args.input
        w_true_note = None

    # 2D similarity alignment (input -> template image space)
    s, R, t = umeyama_2d(P[:, :2], T2)
    Pa = (s * (P[:, :2] @ R.T)) + t
    # residuals in template cm units: (x, y_up, depth-away), depth half weight
    resid_x = (Pa[:, 0] - T2[:, 0]) * ORTHO
    resid_y = -(Pa[:, 1] - T2[:, 1]) * ORTHO  # image y down -> template y up
    Tz_norm = -(T[:, 2] - CZ) / ORTHO
    dz = P[:, 2] - Tz_norm
    dz = dz - dz.mean()
    resid = np.stack([resid_x, resid_y, dz * ORTHO * 0.5], axis=1)
    # design matrix: (x, y_up, depth-away); depth = -d_z (camera at +Z)
    A3 = np.zeros((468, 3, ncomp))
    for k in range(ncomp):
        dd = COMPS[k][VIDX]
        A3[:, 0, k] = dd[:, 0]
        A3[:, 1, k] = dd[:, 1]
        A3[:, 2, k] = -dd[:, 2] * 0.5
    A = A3.reshape(468 * 3, ncomp)
    r = resid.ravel()
    w = np.repeat(W_LM, 3)
    Aw = A * w[:, None]
    rw = r * w
    Aw_w = Aw * STD[:ncomp][None, :]
    G = Aw_w.T @ Aw_w
    lam_eff = args.lam * np.trace(G) / ncomp
    u = np.linalg.solve(G + lam_eff * np.eye(ncomp), Aw_w.T @ rw)
    c = u * STD[:ncomp]
    c = np.clip(c, -3 * STD[:ncomp], 3 * STD[:ncomp])
    fit3 = T + (A3 @ c)
    # error: 2D reprojection error as % of face width
    fpx = (fit3[:, 0] - CX) / ORTHO * W + W / 2
    fpy = H / 2 - (fit3[:, 1] - CY) / ORTHO * H
    ppx = Pa[:, 0] * W
    ppy = Pa[:, 1] * H
    err_px = np.sqrt((fpx - ppx) ** 2 + (fpy - ppy) ** 2)
    face_w_px = (Tpx.max() - Tpx.min())
    err = err_px / face_w_px * 100.0
    face_w = face_w_px

    fitted = MEAN + (c[:, None, None] * COMPS[:ncomp]).sum(axis=0)
    fitted3 = fitted.reshape(-1, 3)
    np.savez_compressed(os.path.join(args.out_dir, "fitted_head.npz"),
                        verts=fitted3.astype(np.float32), faces=FACES)
    with open(os.path.join(args.out_dir, "fitted_head.obj"), "w") as f:
        for v in fitted3:
            f.write("v %.6f %.6f %.6f\n" % (v[0], v[1], v[2]))
        for tri in FACES:
            f.write("f %d %d %d\n" % (tri[0] + 1, tri[1] + 1, tri[2] + 1))

    regions = {}
    for rg in sorted(set(REGION)):
        sel = np.array([x == rg for x in REGION])
        regions[rg] = {"n": int(sel.sum()),
                       "mean_err": round(float(err[sel].mean()), 3),
                       "max_err": round(float(err[sel].max()), 3)}
    worst = np.argsort(-err)[:10]
    report = {
        "model": "ICT-FaceKit Light (MIT), commit da5f95a607f5e6b37755b38d3385d7f2853732e5",
        "source": src_note, "frame": "image_2d_plus_depth (ICT axes: X lr, Y up, Z fwd)",
        "n_components": ncomp, "lambda": args.lam,
        "coefficients": [round(float(x), 5) for x in c],
        "coefficients_sigma": [round(float(x), 3) for x in c],
        "clamped": bool(np.any(np.abs(c) >= 3 * STD[:ncomp] - 1e-9)),
        "n_clamped": int((np.abs(c) >= 3 * STD[:ncomp] - 1e-9).sum()),
        "occluded_downweighted_n": 0,
        "mean_err": round(float(err.mean()), 3),
        "median_err": round(float(np.median(err)), 3),
        "max_err": round(float(err.max()), 3),
        "err_units": "% of face width (2D)",
        "per_region": regions,
        "worst_landmarks": [{"landmark": int(i), "region": REGION[i],
                             "err": round(float(err[i]), 3)} for i in worst],
    }
    if w_true_note is not None:
        w_err = np.abs(c - np.array(w_true_note))
        report["synthetic_control"] = {
            "true_weights_first10": w_true_note[:10],
            "recovered_weights_first10": [round(float(x), 3) for x in c[:10]],
            "max_weight_err": round(float(w_err.max()), 4),
            "mean_weight_err": round(float(w_err.mean()), 4)}
    with open(os.path.join(args.out_dir, "fit_report.json"), "w") as f:
        json.dump(report, f, indent=1)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    v = fitted3.copy()
    cc = (v.min(0) + v.max(0)) / 2
    v = (v - cc)
    v = v / max(v.max(0) - v.min(0))
    fig, ax = plt.subplots(figsize=(4, 4))
    ax.triplot(v[:, 0], v[:, 1], FACES, lw=0.1, color="#3366cc")
    ax.set_aspect("equal")
    ax.set_xlim(-0.6, 0.6); ax.set_ylim(-0.6, 0.6)
    ax.axis("off")
    plt.tight_layout()
    plt.savefig(os.path.join(args.out_dir, "fitted_head_front.png"), dpi=100)
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
