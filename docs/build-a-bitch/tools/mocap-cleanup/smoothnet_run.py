#!/usr/bin/env python3
"""SmoothNet inference wrapper — runs the upstream SmoothNet model
(Apache-2.0, https://github.com/cure-lab/SmoothNet) on our body-solve
position signals, as the learned leg of the filter bake-off.

The upstream repo is NOT vendored here: clone it (it is small) and point
SMOOTHNET_SRC at it, or pass --smoothnet-src. The checkpoint is NOT
vendored either: fetch the AIST-VIBE-3D window-32 checkpoint from Google
Drive (file 101TH_Z8uiXD58d_xkuFTh5bI4NtRm_cK — download VERIFIED by the
W5 lane, 11,103,523 B, sha256 e466a6a6...97635; see adapters/SMOOTHNET.md).

Method (upstream eval, simplified for our signals): the model is a
temporal-only fully-connected refinement network. Input (N, C, T) with
T == window_size, C = joints * 3. We slide the window over the clip
(step 1) and average overlapping outputs — the paper's own sliding
inference. Window / hidden sizes are read from the checkpoint's weight
shapes, never assumed. CPU inference (the network is a small MLP).
"""
import os
import sys

import numpy as np

UPSTREAM_ENV = "SMOOTHNET_SRC"


def _load_upstream():
    src = os.environ.get(UPSTREAM_ENV)
    if not src:
        here = os.path.dirname(os.path.abspath(__file__))
        for cand in (os.path.join(here, "smoothnet-upstream"),
                     os.path.join(os.getcwd(), "smoothnet-upstream")):
            if os.path.isdir(os.path.join(cand, "lib", "models")):
                src = cand
                break
    if not src or not os.path.isdir(os.path.join(src, "lib", "models")):
        raise RuntimeError(
            "SmoothNet upstream repo not found. Clone it first: "
            "git clone https://github.com/cure-lab/SmoothNet.git "
            "smoothnet-upstream  (Apache-2.0) and set SMOOTHNET_SRC to it.")
    sys.path.insert(0, src)
    from lib.models.smoothnet import SmoothNet
    return SmoothNet


def smooth_positions(signals, checkpoint_path, torch_python=None,
                     window=None):
    """Smooth {name: (T, 3)} position signals with a SmoothNet checkpoint.

    Returns {name: (T, 3)} smoothed signals. If torch_python names a
    Python with torch installed, inference runs as a subprocess under it
    (the system python on this VM has no torch); otherwise the current
    interpreter is used and must import torch.
    """
    import json
    import subprocess
    import tempfile
    payload = {"signals": {k: np.asarray(v, float).tolist()
                           for k, v in signals.items()},
               "checkpoint": checkpoint_path,
               "window": window}
    code = (
        "import json, sys, numpy as np\n"
        "d = json.load(open(sys.argv[1]))\n"
        "import smoothnet_run as sr\n"
        "out = sr._smooth_in_process(d['signals'], d['checkpoint'], "
        "d['window'])\n"
        "json.dump({k: v.tolist() for k, v in out.items()}, "
        "open(sys.argv[2], 'w'))\n")
    with tempfile.TemporaryDirectory() as td:
        inp = os.path.join(td, "in.json")
        outp = os.path.join(td, "out.json")
        json.dump(payload, open(inp, "w"))
        py = torch_python or sys.executable
        env = dict(os.environ)
        # The -c subprocess needs the staging dir (for smoothnet_run)
        # and SMOOTHNET_SRC (for the upstream lib) on its path.
        here = os.path.dirname(os.path.abspath(__file__))
        env["PYTHONPATH"] = here + os.pathsep + env.get("PYTHONPATH", "")
        if UPSTREAM_ENV not in env:
            for cand in (os.path.join(here, "smoothnet-upstream"),
                         os.path.join(os.getcwd(), "smoothnet-upstream")):
                if os.path.isdir(os.path.join(cand, "lib", "models")):
                    env[UPSTREAM_ENV] = cand
                    break
        r = subprocess.run([py, "-c", code, inp, outp],
                           capture_output=True, text=True, env=env)
        if r.returncode != 0:
            raise RuntimeError(f"SmoothNet inference failed "
                               f"(python={py}):\n{r.stdout}\n{r.stderr}")
        return {k: np.array(v) for k, v in json.load(open(outp)).items()}


def _smooth_in_process(signals, checkpoint_path, window=None):
    """In-process SmoothNet inference (runs under a torch python)."""
    import torch
    SmoothNet = _load_upstream()
    ckpt = torch.load(checkpoint_path, map_location="cpu",
                      weights_only=False)
    sd = ckpt["state_dict"]
    enc_w = sd["encoder.0.weight"]
    hidden = int(enc_w.shape[0])
    win = int(enc_w.shape[1]) if window is None else int(window)
    res_hidden = int(sd["res_blocks.0.linear1.weight"].shape[0])
    n_blocks = sum(1 for k in sd if k.startswith("res_blocks.")
                   and k.endswith("linear1.weight"))
    model = SmoothNet(window_size=win, output_size=win,
                      hidden_size=hidden, res_hidden_size=res_hidden,
                      num_blocks=n_blocks, dropout=0.0)
    model.load_state_dict(sd)
    model.eval()
    out = {}
    with torch.no_grad():
        for name, arr in signals.items():
            x = np.asarray(arr, dtype=np.float32)
            T = len(x)
            flat = x.reshape(T, -1)  # (T, C)
            C = flat.shape[1]
            # Slide window step 1, average overlaps; pad edges by
            # replicating the first/last frame so every frame is covered.
            # Accumulation runs on PADDED indices; the middle T rows are
            # the clip.
            pad = win // 2
            padded = np.concatenate(
                [np.repeat(flat[:1], pad, axis=0), flat,
                 np.repeat(flat[-1:], pad, axis=0)], axis=0)
            P = len(padded)
            acc = np.zeros((P, C), dtype=np.float64)
            cnt = np.zeros(P, dtype=np.float64)
            for s in range(0, P - win + 1):
                w = padded[s:s + win]           # (win, C)
                inp = torch.from_numpy(w.T[None, :, :])  # (1, C, win)
                y = model(inp).numpy()[0].T      # (win, C)
                acc[s:s + win] += y
                cnt[s:s + win] += 1
            smoothed_padded = acc / np.maximum(cnt[:, None], 1.0)
            smoothed = smoothed_padded[pad:pad + T]
            out[name] = smoothed.reshape(T, 3)
    return out


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("signals_json")
    ap.add_argument("checkpoint")
    ap.add_argument("out_json")
    ap.add_argument("--torch-python", default=None)
    a = ap.parse_args()
    signals = {k: np.array(v)
               for k, v in json.load(open(a.signals_json)).items()}
    res = smooth_positions(signals, a.checkpoint,
                           torch_python=a.torch_python)
    json.dump({k: v.tolist() for k, v in res.items()},
              open(a.out_json, "w"))
    print(f"smoothnet -> {a.out_json}: {sorted(res)}")
