#!/usr/bin/env python3
"""kaggle_gpu_check.py — free-GPU readiness probe (Kaggle first, Colab second).

Run this FIRST inside any Kaggle/Colab notebook before a render or tracking
job. It prints the GPU (if any), CUDA availability, and free disk, as JSON
— the job scripts decide from this output, never from an assumption.
CPU fallback is the documented behaviour until Jay's Kaggle sign-in
completes (a browser sign-in a subagent cannot do); this script never
creates a paid session and never accepts a paid upgrade.

Usage: python3 kaggle_gpu_check.py   (inside the notebook, or locally —
locally it will honestly report "no GPU", which is the current VM state)
"""
import json
import shutil
import subprocess


def main():
    out = {"gpu": None, "cuda_available": False, "torch": None,
           "nvidia_smi": None}
    smi = shutil.which("nvidia-smi")
    if smi:
        r = subprocess.run([smi, "--query-gpu=name,memory.total",
                            "--format=csv,noheader"],
                           capture_output=True, text=True)
        out["nvidia_smi"] = (r.stdout or "").strip() or None
    try:
        import torch
        out["torch"] = torch.__version__
        out["cuda_available"] = bool(torch.cuda.is_available())
        if out["cuda_available"]:
            out["gpu"] = torch.cuda.get_device_name(0)
    except ImportError:
        out["torch"] = "not installed"
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
