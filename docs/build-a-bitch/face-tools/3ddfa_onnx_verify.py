#!/usr/bin/env python3
"""L3ah — headless 3DDFA_V2 ONNX verification harness (face-tools).

Runs the VENDORED 3DDFA_V2 code (docs/build-a-bitch/vendor/3ddfa-v2) end to
end on CPU, using ONLY the upstream repo's own converters:

  * FaceBoxes detector  : FaceBoxes/FaceBoxes_ONNX.py  (auto-converts
    weights/FaceBoxesProd.pth -> FaceBoxesProd.onnx on first run)
  * TDDFA param regressor: TDDFA_ONNX.py / utils/onnx.py convert_to_onnx
    (weights/mb1_120x120.pth / mb05_120x120.pth -> .onnx on first run)
  * BFM decoder          : bfm/bfm_onnx.py convert_bfm_to_onnx
    (configs/bfm_noneck_v3.pkl -> .onnx on first run)

The generated .onnx files are REGENERABLE and are NOT shipped in the repo
(see VENDOR.md): this script prints their sha256, and the lane moves them
out of the repo tree after the run. The durable record is
face-tools/3ddfa-onnx-verify.md.

Usage (run from the vendor/3ddfa-v2 dir, with the venv-torch python):
  python <face-tools>/3ddfa_onnx_verify.py --image examples/inputs/emma.jpg \
      --out /tmp/l3ah-proof/emma-overlay.png
  python <face-tools>/3ddfa_onnx_verify.py --video <reel.mp4> --frames 48 \
      --out /tmp/l3ah-proof/reel-overlay.mp4 --out-frames /tmp/l3ah-proof/frames

Outputs: overlay PNG (68 landmarks green, face bbox red) and/or overlay MP4.
Exit 0 only if >= 1 face is detected AND 68 landmarks are reconstructed on
every processed frame/image; otherwise exit 1 with the failure printed.
"""

import argparse
import hashlib
import json
import os
import os.path as osp
import sys

VENDOR = osp.abspath(osp.join(osp.dirname(osp.realpath(__file__)), "..", "vendor", "3ddfa-v2"))
sys.path.insert(0, VENDOR)

import cv2  # noqa: E402
import numpy as np  # noqa: E402


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build_models(arch):
    """Instantiate the upstream ONNX classes; conversions happen inside."""
    import FaceBoxes.FaceBoxes_ONNX as fb_mod
    from FaceBoxes.FaceBoxes_ONNX import FaceBoxes_ONNX
    from TDDFA_ONNX import TDDFA_ONNX

    # Vendored layout puts FaceBoxesProd.pth in weights/ (FaceBoxes/weights/
    # was removed by build-payloads.sh); the module default points at the
    # removed dir, so point it at the real weight before constructing.
    fb_mod.onnx_path = osp.join(VENDOR, "weights", "FaceBoxesProd.onnx")
    face_boxes = FaceBoxes_ONNX()

    if arch == "mb05":
        widen, ckpt = 0.5, "weights/mb05_120x120.pth"
    else:
        widen, ckpt = 1.0, "weights/mb1_120x120.pth"
    tddfa = TDDFA_ONNX(
        checkpoint_fp=osp.join(VENDOR, ckpt),
        arch="mobilenet",
        widen_factor=widen,
        size=120,
        num_params=62,
        bfm_fp=osp.join(VENDOR, "configs", "bfm_noneck_v3.pkl"),
    )
    return face_boxes, tddfa


def run_frame(img, face_boxes, tddfa):
    """Detect + regress one BGR image. Returns (overlay_bgr, report dict)."""
    boxes = face_boxes(img)
    boxes = [b for b in boxes if b[4] >= 0.5]
    if not boxes:
        return img, {"faces": 0}
    param_lst, roi_box_lst = tddfa(img, boxes)
    ver_lst = tddfa.recon_vers(param_lst, roi_box_lst, dense_flag=False)
    out = img.copy()
    faces = []
    for box, param, ver in zip(boxes, param_lst, ver_lst):
        x0, y0, x1, y1 = [int(v) for v in box[:4]]
        cv2.rectangle(out, (x0, y0), (x1, y1), (0, 0, 255), 2)
        pts = ver[:2, :].T  # (68, 2) x,y
        assert pts.shape == (68, 2), f"expected 68 landmarks, got {pts.shape}"
        for (x, y) in pts.astype(int):
            cv2.circle(out, (int(x), int(y)), 2, (0, 255, 0), -1)
        faces.append({
            "bbox": [x0, y0, x1, y1],
            "score": float(box[4]),
            "landmarks": 68,
            "param_min": float(np.min(param)),
            "param_max": float(np.max(param)),
            "landmark_x_range": [float(np.min(pts[:, 0])), float(np.max(pts[:, 0]))],
            "landmark_y_range": [float(np.min(pts[:, 1])), float(np.max(pts[:, 1]))],
        })
    return out, {"faces": len(faces), "face_list": faces}


def onnx_inventory():
    inv = {}
    for rel in ("weights/FaceBoxesProd.onnx", "weights/mb1_120x120.onnx",
                "weights/mb05_120x120.onnx", "configs/bfm_noneck_v3.onnx"):
        p = osp.join(VENDOR, rel)
        if osp.exists(p):
            inv[rel] = {"bytes": os.path.getsize(p), "sha256": sha256_of(p)}
    return inv


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", default=None)
    ap.add_argument("--video", default=None)
    ap.add_argument("--frames", type=int, default=48,
                    help="frames sampled evenly from --video")
    ap.add_argument("--arch", default="mb1", choices=["mb1", "mb05"])
    ap.add_argument("--out", default=None)
    ap.add_argument("--out-frames", default=None)
    args = ap.parse_args()

    face_boxes, tddfa = build_models(args.arch)
    report = {"arch": args.arch, "onnx": onnx_inventory()}

    if args.image:
        img = cv2.imread(args.image)
        if img is None:
            print(f"FATAL: cannot read image {args.image}")
            return 1
        overlay, rep = run_frame(img, face_boxes, tddfa)
        report["image"] = {"path": args.image, "shape": list(img.shape), **rep}
        if rep["faces"] == 0:
            print("FAIL: no face detected in image")
            print(json.dumps(report, indent=2))
            return 1
        if args.out:
            os.makedirs(osp.dirname(osp.abspath(args.out)), exist_ok=True)
            cv2.imwrite(args.out, overlay)
            report["image"]["overlay"] = args.out

    if args.video:
        cap = cv2.VideoCapture(args.video)
        if not cap.isOpened():
            print(f"FATAL: cannot open video {args.video}")
            return 1
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
        idxs = sorted(set(int(i * total / args.frames) for i in range(args.frames)))
        frames, per_frame = [], []
        for i in idxs:
            cap.set(cv2.CAP_PROP_POS_FRAMES, i)
            ok, frame = cap.read()
            if not ok:
                per_frame.append({"frame": i, "faces": -1, "error": "read failed"})
                continue
            overlay, rep = run_frame(frame, face_boxes, tddfa)
            per_frame.append({"frame": i, **rep})
            frames.append(overlay)
        cap.release()
        good = [r for r in per_frame if r.get("faces", 0) > 0]
        report["video"] = {"path": args.video, "total_frames": total,
                           "fps": fps, "sampled": len(idxs),
                           "frames_with_face": len(good), "per_frame": per_frame}
        if not frames or len(good) != len(idxs):
            print(f"FAIL: face found on {len(good)}/{len(idxs)} sampled frames")
            print(json.dumps(report, indent=2))
            return 1
        if args.out_frames:
            os.makedirs(args.out_frames, exist_ok=True)
            for j, f in enumerate(frames):
                cv2.imwrite(osp.join(args.out_frames, f"frame-{j:03d}.png"), f)
        if args.out:
            os.makedirs(osp.dirname(osp.abspath(args.out)), exist_ok=True)
            h, w = frames[0].shape[:2]
            vw = cv2.VideoWriter(args.out, cv2.VideoWriter_fourcc(*"mp4v"),
                                 24.0, (w, h))
            for f in frames:
                vw.write(f)
            vw.release()
            report["video"]["overlay_mp4"] = args.out

    report["onnx"] = onnx_inventory()
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
