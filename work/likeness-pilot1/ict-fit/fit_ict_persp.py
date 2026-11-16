"""Perspective-aware ICT-FaceKit Light identity fit.

Why: the orthographic fitter (fit_ict.py) assumes a parallel projection.
A selfie camera is NOT parallel — at ~50 cm the jaw angles and chin sit
farther from the lens than the nose, so perspective compresses the face
periphery. Measured on Angel's two videos: the 457 selfie reads jaw/eye
1.458 and jaw/height 0.752, while the farther 482 take reads 1.615 / 0.828
— a ~10% jaw disagreement between two takes of the same face. The
orthographic fit cannot reconcile that: 457 fails the max gate on the jaw
(7.5%), 482 fails it by 0.48 (6.48%). The two videos agree everywhere else
(median inter-video landmark disagreement 2.65%).

Method (same ridge solve as fit_ict.py, Gauss-Newton iterated): pinhole
camera at distance D along +Z from the face centre CZ, focal length set so
the projection matches the orthographic template mapping at z = CZ
(f_px = D * W / ORTHO). Each iteration linearises the perspective
projection around the current identity weights and ridge-solves for the
update (same lambda convention, same +-3 sigma clamp, same per-landmark
weights, same half-weight mean-subtracted depth channel). D is swept and
reported; the best D is the one with the lowest max error.

Usage:
  python3 fit_ict_persp.py <identity_landmarks.json> <out_dir> [--lam L]
      [--dist D] [--dist-sweep] [--synthetic-persp D]
  --dist-sweep: try D in [40,50,60,80,100,150,200,400] and report the curve.
  --synthetic-persp D: control — a known ICT identity projected with
      perspective at distance D; the fitter at that D must recover ~0 error.
"""
import numpy as np, json, os, sys, argparse

BASE = os.path.dirname(os.path.abspath(__file__))
ICT = np.load(os.path.join(BASE, "ict_basis.npz"))
MEAN = ICT["mean"].astype(np.float64).reshape(-1, 3)
COMPS = ICT["components"].astype(np.float64)
STD = ICT["std"].astype(np.float64)
FACES = ICT["faces"]
LMAP = json.load(open(os.path.join(BASE, "ict_landmark_map.json")))["map"]
VIDX = np.array([LMAP[str(i)]["vertex"] for i in range(468)])
W_LM = np.array([LMAP[str(i)]["weight"] for i in range(468)], dtype=float)
REGION = [LMAP[str(i)]["region"] for i in range(468)]
CAM = json.load(open(os.path.join(BASE, "ict_template_cam.json")))
CX, CY, CZ = CAM["centre"]
ORTHO = CAM["ortho_scale"]
W, H = CAM["res"]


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


def project_persp(F, D):
    """F: (468,3) ICT cm. Returns normalised image coords (x, y-down)."""
    dz0 = F[:, 2] - CZ
    scale = D / (D - dz0)
    px = scale * (F[:, 0] - CX) / ORTHO + 0.5
    py = 0.5 - scale * (F[:, 1] - CY) / ORTHO
    return np.stack([px, py], axis=1)


def fit_persp(P, ncomp=100, lam=1.0, D=60.0, iters=12, c0=None, no_depth=False):
    """P: (468,3) normalised input landmarks. Returns (c, report-dict)."""
    T = MEAN[VIDX]
    Tz_norm = -(T[:, 2] - CZ) / ORTHO
    c = np.zeros(ncomp) if c0 is None else c0.copy()
    for it in range(iters):
        F = T + np.einsum("k,kij->ij", c, COMPS[:ncomp][:, VIDX])
        F2 = project_persp(F, D)
        s, R, t = umeyama_2d(P[:, :2], F2)
        Pa = (s * (P[:, :2] @ R.T)) + t
        # residual in template cm
        resid_x = (Pa[:, 0] - F2[:, 0]) * ORTHO
        resid_y = -(Pa[:, 1] - F2[:, 1]) * ORTHO
        dz = P[:, 2] - Tz_norm
        dz = dz - dz.mean()
        resid = np.stack([resid_x, resid_y, dz * ORTHO * 0.5], axis=1)
        # Jacobian of the FITTED projection (in template-cm residual units):
        # A satisfies fitted(c+dc) ~= fitted(c) + A*dc, and the solve sets
        # A*dc = (input - fitted). x-row: d(F2_x*ORTHO)/dc. y-row: the
        # fitter's y residual is -(Pa - F2)*ORTHO, so the y-row is
        # d(-F2_y*ORTHO)/dc = +D*(...)/den^2 (NOT minus — a flipped sign
        # here made the first version diverge: control mean 2.57% / max 9.21%
        # instead of ~0%).
        dz0 = F[:, 2] - CZ
        den = (D - dz0)
        A3 = np.zeros((468, 3, ncomp))
        for k in range(ncomp):
            dd = COMPS[k][VIDX]
            A3[:, 0, k] = D * (dd[:, 0] * den + (F[:, 0] - CX) * dd[:, 2]) / den ** 2
            A3[:, 1, k] = D * (dd[:, 1] * den + (F[:, 1] - CY) * dd[:, 2]) / den ** 2
            A3[:, 2, k] = -dd[:, 2] * 0.5
        A = A3.reshape(468 * 3, ncomp)
        r = resid.ravel()
        w = np.repeat(W_LM, 3)
        if no_depth:
            w[2::3] = 0.0  # drop the depth channel entirely
        Aw = A * w[:, None]
        rw = r * w
        Aw_w = Aw * STD[:ncomp][None, :]
        G = Aw_w.T @ Aw_w
        lam_eff = lam * np.trace(G) / ncomp
        u = np.linalg.solve(G + lam_eff * np.eye(ncomp), Aw_w.T @ rw)
        dc = u * STD[:ncomp]
        c = np.clip(c + dc, -3 * STD[:ncomp], 3 * STD[:ncomp])
        if np.abs(dc).max() < 1e-4:
            break
    # final error (2D reprojection, % of face width)
    F = T + np.einsum("k,kij->ij", c, COMPS[:ncomp][:, VIDX])
    F2 = project_persp(F, D)
    s, R, t = umeyama_2d(P[:, :2], F2)
    Pa = (s * (P[:, :2] @ R.T)) + t
    fpx, fpy = F2[:, 0] * W, F2[:, 1] * H
    ppx, ppy = Pa[:, 0] * W, Pa[:, 1] * H
    err_px = np.sqrt((fpx - ppx) ** 2 + (fpy - ppy) ** 2)
    face_w_px = (F2[:, 0].max() - F2[:, 0].min()) * W
    err = err_px / face_w_px * 100.0
    return c, err, F, it + 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input", nargs="?", default=None)
    ap.add_argument("out_dir")
    ap.add_argument("--components", type=int, default=100)
    ap.add_argument("--lam", type=float, default=1.0)
    ap.add_argument("--dist", type=float, default=None,
                    help="camera distance in cm (default: 60, or the synthetic D for controls)")
    ap.add_argument("--dist-sweep", action="store_true")
    ap.add_argument("--no-depth", action="store_true",
                    help="fit on x/y only (drop the half-weight depth channel)")
    ap.add_argument("--synthetic-persp", type=float, default=None)
    args = ap.parse_args()
    ncomp = args.components
    os.makedirs(args.out_dir, exist_ok=True)

    if args.synthetic_persp is not None:
        s = json.load(open(os.path.join(
            os.path.dirname(BASE), "ict-facekit", "sample_data",
            "sample_identity_coeffs.json")))
        w_true = np.array(s["identity_coefficients"][:100], dtype=float)
        deformed = MEAN + (w_true[:, None, None] * COMPS).sum(axis=0)
        L = deformed[VIDX]
        F2 = project_persp(L, args.synthetic_persp)
        pz = -(L[:, 2] - CZ) / ORTHO
        P = np.stack([F2[:, 0], F2[:, 1], pz], axis=1)
        src_note = (f"synthetic ICT identity, perspective-projected at "
                    f"D={args.synthetic_persp} cm")
        w_true_note = [round(float(x), 3) for x in w_true]
        if args.dist_sweep:
            dists = [40, 50, 60, 80, 100, 150, 200, 400]
        elif args.dist is not None:
            dists = [args.dist]
        else:
            dists = [args.synthetic_persp]
    else:
        d = json.load(open(args.input))
        lm = d["landmarks"]
        P = np.array([[float(p["x"]), float(p["y"]), float(p["z"])] for p in lm],
                     dtype=np.float64)
        src_note = args.input
        w_true_note = None
        if args.dist_sweep:
            dists = [40, 50, 60, 80, 100, 150, 200, 400]
        elif args.dist is not None:
            dists = [args.dist]
        else:
            dists = [60.0]

    results = []
    for D in dists:
        c, err, F, niter = fit_persp(P, ncomp=ncomp, lam=args.lam, D=D,
                                    no_depth=args.no_depth)
        regions = {}
        for rg in sorted(set(REGION)):
            sel = np.array([x == rg for x in REGION])
            regions[rg] = {"n": int(sel.sum()),
                           "mean_err": round(float(err[sel].mean()), 3),
                           "max_err": round(float(err[sel].max()), 3)}
        worst = np.argsort(-err)[:10]
        rec = {"D_cm": D, "mean_err": round(float(err.mean()), 3),
               "median_err": round(float(np.median(err)), 3),
               "max_err": round(float(err.max()), 3),
               "n_clamped": int((np.abs(c) >= 3 * STD[:ncomp] - 1e-9).sum()),
               "iters": niter,
               "per_region": regions,
               "worst_landmarks": [{"landmark": int(i), "region": REGION[i],
                                    "err": round(float(err[i]), 3)} for i in worst]}
        results.append((D, c, err, F, rec))
        print(f"D={D:>4} cm: mean {rec['mean_err']:.3f}%  median "
              f"{rec['median_err']:.3f}%  max {rec['max_err']:.3f}%  "
              f"clamped {rec['n_clamped']}  iters {niter}")

    # best D = lowest max, then lowest mean
    results.sort(key=lambda r: (r[4]["max_err"], r[4]["mean_err"]))
    D, c, err, F, rec = results[0]
    fitted = MEAN + (c[:, None, None] * COMPS[:ncomp]).sum(axis=0)
    fitted3 = fitted.reshape(-1, 3)
    np.savez_compressed(os.path.join(args.out_dir, "fitted_head.npz"),
                        verts=fitted3.astype(np.float32), faces=FACES)
    with open(os.path.join(args.out_dir, "fitted_head.obj"), "w") as f:
        for v in fitted3:
            f.write("v %.6f %.6f %.6f\n" % (v[0], v[1], v[2]))
        for tri in FACES:
            f.write("f %d %d %d\n" % (tri[0] + 1, tri[1] + 1, tri[2] + 1))
    report = {
        "model": "ICT-FaceKit Light (MIT), commit da5f95a607f5e6b37755b38d3385d7f2853732e5",
        "method": "perspective-aware fit (pinhole camera, Gauss-Newton iterated ridge)",
        "source": src_note, "frame": "image_2d_plus_depth (ICT axes: X lr, Y up, Z fwd)",
        "n_components": ncomp, "lambda": args.lam, "best_D_cm": D,
        "dist_sweep": [{"D_cm": r[4]["D_cm"], "mean_err": r[4]["mean_err"],
                        "median_err": r[4]["median_err"], "max_err": r[4]["max_err"]}
                       for r in sorted(results, key=lambda r: r[0])],
        "coefficients": [round(float(x), 5) for x in c],
        "coefficients_sigma": [round(float(x), 3) for x in c],
        "clamped": bool(np.any(np.abs(c) >= 3 * STD[:ncomp] - 1e-9)),
        "n_clamped": rec["n_clamped"],
        "mean_err": rec["mean_err"], "median_err": rec["median_err"],
        "max_err": rec["max_err"],
        "err_units": "% of face width (2D)",
        "per_region": rec["per_region"],
        "worst_landmarks": rec["worst_landmarks"],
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
    print(f"BEST D={D} cm: mean {rec['mean_err']}% max {rec['max_err']}%")
    print(json.dumps({k: report[k] for k in
                      ("best_D_cm", "mean_err", "median_err", "max_err")}, indent=1))


if __name__ == "__main__":
    main()
