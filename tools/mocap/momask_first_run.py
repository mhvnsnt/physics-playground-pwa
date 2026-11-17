#!/usr/bin/env python3
"""momask_first_run.py — the first MoMask clip in THIS repo, seeded + logged (L5a, 2026-11-17).

Runs MoMask (CPU, via tools/mocap/text_to_clip.py's gen_momask) on one prompt,
then writes THREE artefacts for the same generation:
  1. NATIVE BVH OUT — upstream MoMask's own Joint2BVHConvertor
     (momask-codes visualization/joints2bvh.py, IK-based, template.bvh), both
     the foot-IK variant (*_ik.bvh, what gen_t2m.py saves) and the plain one.
     This is the "native BVH out" STACK-RANKED §2 row 18 cites.
  2. The engine JSON clip — text_to_clip.motion_to_clip, written by
     text_to_clip.write() to content/animations/momask/<KEY>.json.
  3. A run record (<KEY>.run.json) — prompt, seed, model + code commits,
     frame counts, file sizes + sha256 of every artefact.

The BVH then goes through the W5 gated pipeline:
  python3 docs/build-a-bitch/tools/mocap-cleanup/bvh_glb_adapter.py <KEY>.bvh <KEY>.body_solve.json
  python3 docs/build-a-bitch/tools/mocap-cleanup/cleanup_pipeline.py <KEY>.body_solve.json <KEY>.cleaned.json
  (gate numbers in <KEY>.metrics.json + own-eyes video — see MOMASK-FIRST-RUN.md)

Setup first (once): bash tools/mocap/setup_motion_models.sh
  (MoMask code + HumanML3D t2m weights live OUTSIDE the repo, under
  $MOTION_MODELS_DIR/momask — default /tmp/momask; override with MOMASK_DIR.)

Run under a torch python, e.g. the venv from setup:
  MOMASK_DIR=/tmp/momask <torch-python> tools/mocap/momask_first_run.py \
      --prompt "a woman throws a right hook punch" --name MOMASK_HOOK_01 --seed 0 --frames 40

Licence: MoMask MIT; HumanML3D/AMASS data licences apply to the weights and
the generated motion's training data — see tools/mocap/README.md.
"""
import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)

MOMASK = os.environ.get("MOMASK_DIR", "/tmp/momask")
DEFAULT_PROMPT = "a woman throws a right hook punch"
DEFAULT_NAME = "MOMASK_HOOK_01"


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _momask_commit():
    for p in (os.path.join(MOMASK, ".git", "HEAD"),):
        if os.path.exists(p):
            try:
                head = open(p).read().strip()
                if head.startswith("ref:"):
                    ref = head[5:].strip()
                    return open(os.path.join(MOMASK, ".git", ref)).read().strip()
                return head
            except Exception:
                return "unknown"
    return "unknown (no .git — cloned without history or copied)"


def main():
    ap = argparse.ArgumentParser(description="First MoMask clip in this repo (seeded, BVH out).")
    ap.add_argument("--prompt", default=DEFAULT_PROMPT)
    ap.add_argument("--name", default=DEFAULT_NAME)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--frames", type=int, default=40,
                    help="ask for roughly this many frames at 20 fps (hook ~2 s)")
    ap.add_argument("--steps", type=int, default=10)
    ap.add_argument("--cfg", type=float, default=4.0)
    ap.add_argument("--res-cfg", type=float, default=5.0)
    ap.add_argument("--temp", type=float, default=1.0)
    ap.add_argument("--out-dir", default=os.path.join(REPO, "content", "animations", "momask"))
    a = ap.parse_args()

    import numpy as np
    import torch
    import text_to_clip as t2c

    torch.manual_seed(a.seed)
    np.random.seed(a.seed)
    print(f"momask first run: prompt={a.prompt!r} name={a.name} seed={a.seed} frames~{a.frames}")
    print(f"momask dir: {MOMASK} (commit {_momask_commit()})")

    args = argparse.Namespace(steps=a.steps, cfg=a.cfg, res_cfg=a.res_cfg,
                              temp=a.temp, frames=a.frames, sample_length=False)
    res = t2c.gen_momask([a.prompt], args)
    if not res:
        print("MoMask generation failed (see above). Setup: bash tools/mocap/setup_motion_models.sh",
              file=sys.stderr)
        return 1
    text, joints = res[0]
    raw_n = len(joints)
    joints, ta, tb = t2c.trim_to_motion(joints)
    print(f"generated {raw_n} frames @ 20 fps, trimmed to motion span [{ta}:{tb}] = {len(joints)} frames")

    os.makedirs(a.out_dir, exist_ok=True)
    stem = os.path.join(a.out_dir, a.name)

    # 1. Native BVH out — upstream MoMask's own converter (IK over template.bvh).
    #    Joint2BVHConvertor loads ./visualization/data/template.bvh relative to cwd,
    #    so run the conversion with cwd inside the momask checkout.
    sys.path.insert(0, MOMASK)
    cwd = os.getcwd()
    os.chdir(MOMASK)
    try:
        from visualization.joints2bvh import Joint2BVHConvertor
        conv = Joint2BVHConvertor()
        bvh_ik = stem + "_ik.bvh"
        bvh = stem + ".bvh"
        conv.convert(np.asarray(joints), filename=bvh_ik, iterations=100, foot_ik=True)
        conv.convert(np.asarray(joints), filename=bvh, iterations=100, foot_ik=False)
    finally:
        os.chdir(cwd)
    print(f"BVH (native, upstream converter): {bvh_ik} + {bvh}")

    # 2. Engine JSON clip (same generation, Bannon converter).
    r = t2c.motion_to_clip(joints, nkeys=28)
    if not r:
        print("motion too short after trim", file=sys.stderr)
        return 1
    clip, nbones = r
    nbytes = t2c.write(a.name, clip, {"via": "momask_first_run/momask",
                                      "prompt": a.prompt, "seed": a.seed, "bones": nbones})
    print(f"JSON clip: {stem}.json ({nbytes} bytes, {clip['dur']} s, "
          f"{len(clip['keys'])} keys, {nbones} bones)")

    # 3. Run record.
    record = {
        "tool": "tools/mocap/momask_first_run.py (L5a first run)",
        "prompt": a.prompt, "name": a.name, "seed": a.seed,
        "frames_requested": a.frames, "frames_raw": raw_n,
        "frames_trimmed": len(joints), "trim_span": [ta, tb], "fps": 20.0,
        "momask_dir": MOMASK, "momask_commit": _momask_commit(),
        "text_to_clip_source": "mhvnsnt/Bannon @ c1fba777ae32f8c5b7d19cde95d85fab828e8490",
        "gen_args": {"steps": a.steps, "cfg": a.cfg, "res_cfg": a.res_cfg, "temp": a.temp},
        "bones_driven": nbones, "clip_dur_s": clip["dur"],
        "files": {},
    }
    for p in (bvh_ik, bvh, stem + ".json"):
        record["files"][os.path.basename(p)] = {
            "bytes": os.path.getsize(p), "sha256": _sha256(p)}
    with open(stem + ".run.json", "w") as f:
        json.dump(record, f, indent=1)
    print(f"run record: {stem}.run.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
