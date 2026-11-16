"""House-basis fitter: identity landmarks -> PCA slider coefficients.
Usage:
  python3 fit.py <identity_landmarks.json> <out_dir> [--components N] [--lam LAMBDA]

Input format (identity_landmarks.json), produced by the landmark harness
(Phase 2, parallel agent) — if that file is not there yet, this is the contract:
  {"landmarks": [[x, y, z], ... 468 entries ...]}
  - MediaPipe Face Landmarker output: x,y in [0,1] image coords (x right,
    y down), z = relative depth (same scale as x/y, positive toward viewer).
  - A bare list [[x,y,z],...] or a dict {"0": [x,y,z], ...} are also accepted.
  - If the landmarks are already in template 3D units (x ~ +/-0.1, z ~1.6-1.8),
    the fitter detects that and skips the image-space alignment.

Method (measured, no guessing):
  1. Template landmark positions T (468x3) = basis mean at the landmark_map
     vertices.
  2. Image-space path (the normal case): project T through the same
     orthographic framing as template_front.png (x -> image x, z -> image y),
     align the input 2D landmarks to the projected mean by a 2D similarity
     (Umeyama) fit, then solve ridge least-squares for the PCA coefficients
     against the residual. The z (depth) channel is fitted too, at half
     weight — MediaPipe z is relative, not metric.
  3. Coefficients are clamped to +/-3 sigma (the plan's regulariser: beyond
     that the face stops looking human).
  4. Outputs: coefficients (+ sigma units), fitted head mesh (.npz + .obj),
     per-landmark error table (2D error as % of face width, per region),
     fit_report.json, and a front-view PNG of the fitted head.

Test: run with --synthetic <model> to build the input landmarks from that
model's own wrapped head (in-sample test: the fit should recover the model).
"""
import numpy as np, json, os, sys, argparse

BASE = os.path.dirname(os.path.abspath(__file__))  # fit.py lives in basis/ itself


def load_landmarks(path):
    d = json.load(open(path))
    lm = d.get("landmarks", d)
    if isinstance(lm, dict):
        lm = [lm[str(i)] for i in range(len(lm))]
    if isinstance(lm, list) and lm and isinstance(lm[0], dict):
        # Phase 2 harness format: [{"index": i, "x":..,"y":..,"z":..}, ...]
        lm = [[e["x"], e["y"], e["z"]] for e in lm]
    lm = np.array(lm, dtype=np.float64)
    assert lm.shape == (468, 3), f"expected (468,3), got {lm.shape}"
    return lm


def umeyama_2d(src, dst):
    """Similarity (scale+rotation+translation) mapping src->dst, 2D."""
    mu_s, mu_d = src.mean(0), dst.mean(0)
    X, Y = src - mu_s, dst - mu_d
    cov = X.T @ Y / len(src)
    U, S, Vt = np.linalg.svd(cov)
    D = np.diag([1, np.linalg.det(Vt.T @ U.T)])
    R = Vt.T @ D @ U.T
    # Umeyama scale: tr(D*S) / sigma_x^2, sigma_x^2 = sum||x-mu||^2 / n
    s = len(src) * (S * np.diag(D)).sum() / (X ** 2).sum()
    t = mu_d - s * R @ mu_s
    return s, R, t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input", nargs="?", default=None)
    ap.add_argument("out_dir")
    ap.add_argument("--components", type=int, default=13)
    ap.add_argument("--lam", type=float, default=0.05)
    ap.add_argument("--synthetic", default=None,
                    help="build input landmarks from this wrapped model instead")
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)

    b = np.load(os.path.join(BASE, "basis.npz"))
    mean = b["mean"].astype(np.float64)
    comps = b["components"].astype(np.float64)
    std = b["std"].astype(np.float64)
    faces = b["faces"]
    lmap = json.load(open(os.path.join(BASE, "landmark_map.json")))["map"]
    vidx = np.array([lmap[str(i)]["vertex"] for i in range(468)])
    # Fit weights: the map's pixel distance measures how far the landmark sits
    # from its vertex in the render (jaw-outline points sit past the silhouette
    # edge, so they are far yet still correctly assigned). Only the very far
    # ones (>20 px) are down-weighted; the map's own weight is a diagnostic.
    pdist = np.array([lmap[str(i)]["pixel_dist"] for i in range(468)])
    w_lm = np.where(pdist > 20.0, 0.5, 1.0)
    # Glasses-occluded landmarks (Phase 2 harness flags 62 indices, 52 inside
    # the 468 set): down-weight to 0.25 per the plan — eye/brow shape behind
    # glasses is not trusted at full weight.
    occ_list = []
    if not args.synthetic and args.input:
        try:
            occ_list = [i for i in json.load(open(args.input)).get(
                "occluded_landmark_indices_flat", []) if 0 <= i < 468]
            if occ_list:
                w_lm = w_lm.copy()
                w_lm[occ_list] *= 0.25
        except Exception:
            occ_list = []
    region = [lmap[str(i)]["region"] for i in range(468)]
    ncomp = min(args.components, len(std))
    T = mean.reshape(-1, 3)[vidx]  # (468,3) template landmark positions

    if args.synthetic:
        z = np.load(os.path.join(BASE, "wrapped", args.synthetic + "_wrapped.npz"))
        W = z["verts"].astype(np.float64).reshape(-1, 3)[vidx]
        # fake a photo: orthographic projection like template_front.png
        cam = json.load(open(os.path.join(BASE, "template_cam.json")))
        cx, cy, cz = cam["centre"]
        ortho = cam["ortho_scale"]
        Wd, Hd = cam["res"]
        px = (W[:, 0] - cx) / ortho * Wd + Wd / 2
        py = Hd / 2 - (W[:, 2] - cz) / ortho * Hd
        pz = (W[:, 1] - cy) / ortho * Wd  # depth, same scale as x
        P = np.stack([px / Wd, py / Hd, pz / Wd], axis=1)
        src_note = f"synthetic from {args.synthetic} wrapped head (in-sample test)"
    else:
        P = load_landmarks(args.input)
        src_note = args.input

    # --- detect coordinate frame ---
    if P[:, 0].min() > -1 and P[:, 0].max() < 1 and P[:, 2].min() > 0.5:
        # already in template 3D units: direct 3D fit
        frame = "template_3d"
        # similarity align T to P in 3D (Umeyama via 2D code path extended:
        # reuse the 2D solver on (x,z) plus depth y separately is wrong;
        # do a full 3D similarity here)
        mu_s, mu_d = T.mean(0), P.mean(0)
        X, Y = T - mu_s, P - mu_d
        cov = X.T @ Y / len(T)
        U, S, Vt = np.linalg.svd(cov)
        D = np.diag([1, 1, np.linalg.det(Vt.T @ U.T)])
        R = Vt.T @ D @ U.T
        s = len(T) * (S * np.diag(D)).sum() / (X ** 2).sum()
        Tal = (s * (T @ R.T)) + (mu_d - s * R @ mu_s)
        resid = P - Tal
        # design matrix: component landmark displacements, same transform
        A3 = np.stack([(s * (comps[k].reshape(-1, 3)[vidx] @ R.T))
                       for k in range(ncomp)], axis=2)  # (468,3,ncomp)
        A = A3.reshape(468 * 3, ncomp)
        r = resid.ravel()
        w = np.repeat(w_lm, 3)
        Aw = A * w[:, None]
        rw = r * w
        # Whitened ridge: solve in sigma units (u = c/sigma) so the penalty
        # is scale-free. lambda is a fraction of the mean data-term diagonal
        # (mild regulariser); the hard +/-3 sigma clamp does the real work.
        Aw_w = Aw * std[:ncomp][None, :]
        G = Aw_w.T @ Aw_w
        lam_eff = args.lam * np.trace(G) / ncomp
        u = np.linalg.solve(G + lam_eff * np.eye(ncomp), Aw_w.T @ rw)
        c = u * std[:ncomp]
        c = np.clip(c, -3 * std[:ncomp], 3 * std[:ncomp])
        fit3 = Tal + (A3 @ c)
        err = np.linalg.norm(P - fit3, axis=1)
        face_w = P[:, 0].max() - P[:, 0].min()
    else:
        frame = "image_2d_plus_depth"
        # project template landmarks to image space (same framing as the render)
        cam = json.load(open(os.path.join(BASE, "template_cam.json")))
        cx, cy, cz = cam["centre"]
        ortho = cam["ortho_scale"]
        Wd, Hd = cam["res"]
        Tpx = (T[:, 0] - cx) / ortho * Wd + Wd / 2
        Tpy = Hd / 2 - (T[:, 2] - cz) / ortho * Hd
        T2 = np.stack([Tpx / Wd, Tpy / Hd], axis=1)
        P2 = P[:, :2]
        # 2D similarity alignment (input -> template image space)
        s, R, t = umeyama_2d(P2, T2)
        Pa = (s * (P2 @ R.T)) + t
        # residual in image space, converted back to template units for the fit
        # (x: *ortho, y: *ortho, z: MediaPipe z is in x-units -> *ortho)
        resid2 = (Pa - T2) * np.array([Wd, Hd]) / np.array([Wd, Hd])  # normalised
        resid_xy = resid2 * ortho  # template units (x right, y down-> -z)
        # Depth residual: MediaPipe z minus the MEAN head's landmark depth,
        # centred (the global depth offset of a photo is unknowable).
        # T_z in the same normalised units as MediaPipe z:
        Tz_norm = (T[:, 1] - cy) / ortho
        dz = P[:, 2] - Tz_norm
        dz = dz - dz.mean()
        resid = np.stack([resid_xy[:, 0], dz * ortho * 0.5,
                          -resid_xy[:, 1]], axis=1)  # (468,3) template-ish
        # design matrix: components at landmarks, projected the same way
        A3 = np.zeros((468, 3, ncomp))
        for k in range(ncomp):
            d = comps[k].reshape(-1, 3)[vidx]
            A3[:, 0, k] = d[:, 0]
            A3[:, 1, k] = d[:, 1] * 0.5  # depth channel, half weight
            A3[:, 2, k] = d[:, 2]
        # weight the 2D channels by landmark weight; depth rows already halved
        A = A3.reshape(468 * 3, ncomp)
        r = resid.ravel()
        w = np.repeat(w_lm, 3)
        Aw = A * w[:, None]
        rw = r * w
        Aw_w = Aw * std[:ncomp][None, :]
        G = Aw_w.T @ Aw_w
        lam_eff = args.lam * np.trace(G) / ncomp
        u = np.linalg.solve(G + lam_eff * np.eye(ncomp), Aw_w.T @ rw)
        c = u * std[:ncomp]
        c = np.clip(c, -3 * std[:ncomp], 3 * std[:ncomp])
        fit3 = T + (A3 @ c)
        # error: 2D reprojection error as % of face width
        fpx = (fit3[:, 0] - cx) / ortho * Wd + Wd / 2
        fpy = Hd / 2 - (fit3[:, 2] - cz) / ortho * Hd
        ppx = Pa[:, 0] * Wd
        ppy = Pa[:, 1] * Hd
        err_px = np.sqrt((fpx - ppx) ** 2 + (fpy - ppy) ** 2)
        face_w_px = (Tpx.max() - Tpx.min())
        err = err_px / face_w_px * 100.0  # % of face width
        face_w = face_w_px

    fitted = mean + comps[:ncomp].T @ c
    fitted3 = fitted.reshape(-1, 3)
    np.savez_compressed(os.path.join(args.out_dir, "fitted_head.npz"),
                        verts=fitted3.astype(np.float32), faces=faces)
    with open(os.path.join(args.out_dir, "fitted_head.obj"), "w") as f:
        for v in fitted3:
            f.write(f"v {v[0]:.6f} {v[1]:.6f} {v[2]:.6f}\n")
        for tri in faces:
            f.write(f"f {tri[0]+1} {tri[1]+1} {tri[2]+1}\n")

    # per-region error table
    regions = {}
    for rg in sorted(set(region)):
        sel = np.array([r == rg for r in region])
        regions[rg] = {"n": int(sel.sum()),
                       "mean_err": round(float(err[sel].mean()), 3),
                       "max_err": round(float(err[sel].max()), 3)}
    worst = np.argsort(-err)[:10]
    report = {
        "source": src_note, "frame": frame,
        "n_components": ncomp, "lambda": args.lam,
        "coefficients": [round(float(x), 5) for x in c],
        "coefficients_sigma": [round(float(x / s), 3) for x, s in zip(c, std[:ncomp])],
        "clamped": bool(np.any(np.abs(c) >= 3 * std[:ncomp] - 1e-9)),
        "occluded_downweighted_n": len(occ_list),
        "occluded_downweighted": [int(i) for i in occ_list],
        "mean_err": round(float(err.mean()), 3),
        "median_err": round(float(np.median(err)), 3),
        "max_err": round(float(err.max()), 3),
        "err_units": "% of face width (2D)" if frame.startswith("image") else "template units (3D)",
        "per_region": regions,
        "worst_landmarks": [{"landmark": int(i), "region": region[i],
                             "err": round(float(err[i]), 3)} for i in worst],
    }
    with open(os.path.join(args.out_dir, "fit_report.json"), "w") as f:
        json.dump(report, f, indent=1)

    # front-view PNG of the fitted head
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    v = fitted3.copy()
    cc = (v.min(0) + v.max(0)) / 2
    v = (v - cc)
    v = v / max(v.max(0) - v.min(0))
    fig, ax = plt.subplots(figsize=(4, 4))
    ax.triplot(v[:, 0], v[:, 2], faces, lw=0.1, color="#3366cc")
    ax.set_aspect("equal")
    ax.set_xlim(-0.6, 0.6); ax.set_ylim(-0.6, 0.6)
    ax.axis("off")
    plt.tight_layout()
    plt.savefig(os.path.join(args.out_dir, "fitted_head_front.png"), dpi=100)
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
