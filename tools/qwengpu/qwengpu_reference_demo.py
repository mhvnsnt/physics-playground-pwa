#!/usr/bin/env python3
"""Physique Lab — qwenGPU reference-interpreter demo (NOT a model run).

What this is, plainly:
  qwenGPU compiles a small SIMT GPU into Qwen3.5-2B weights. The merged
  model itself is supposed to execute CUDA kernels token by token.
  This script does NOT run that merged model — it runs qwenGPU's own
  pure-Python reference SIMT interpreter (qgpu/sim.py), which the
  upstream README says is the ground truth the weights must match,
  and which upstream says matched a real Tesla T4 on 49/49 kernels.

  Use it to check, on this machine, that the exact kernels Physique Lab
  would want (dot product, vector add, saxpy) really compute exact
  integer results — before anyone spends 16 GB and a model download
  on the merged-model run.

Usage:
  QWENGPU_DIR=~/workspace/qwengpu-work/qwenGPU \
    python3 tools/qwengpu/qwengpu_reference_demo.py

  QWENGPU_DIR must point at a checkout of
  https://github.com/vixhal-baraiya/qwenGPU (MIT code).
  If it is missing, this script exits 2 with instructions and
  computes NOTHING — it never fakes a model result.

Kernels checked here (from that checkout, kernels/*.ptx):
  dot   [1,2,3] @ [4,5,6]  -> 32   (the demo in the MarkTechPost article)
  vadd  [1,2,3] + [10,20,30] -> [11,22,33]
  saxpy 2 * [1,2,3] + [10,20,30] -> [12,24,36]
"""
import os
import sys

QWENGPU_DIR = os.environ.get("QWENGPU_DIR", "")
if not QWENGPU_DIR or not os.path.isdir(QWENGPU_DIR):
    print("NOT RUN: QWENGPU_DIR is not set to a qwenGPU checkout.")
    print("  git clone https://github.com/vixhal-baraiya/qwenGPU")
    print("  QWENGPU_DIR=<that checkout> python3 tools/qwengpu/qwengpu_reference_demo.py")
    print("No model was run and no result is claimed.")
    raise SystemExit(2)

sys.path.insert(0, QWENGPU_DIR)
from pathlib import Path

from qgpu import ptx
from qgpu.sim import GLOBAL_BASE, Memory, launch

KERNELS = Path(QWENGPU_DIR) / "kernels"


class Dev:
    """Device memory, mirroring upstream tests/test_kernels.py (numpy-free)."""

    def __init__(self) -> None:
        self.mem = Memory(1 << 20, GLOBAL_BASE)

    def buf(self, values):
        values = [int(v) & 0xFFFFFFFF for v in values]
        addr = self.mem.alloc(4 * max(len(values), 1))
        self.mem.write_i32(addr, values)
        return addr

    def zeros(self, n):
        return self.buf([0] * n)

    def get(self, addr, n):
        return self.mem.read_i32(addr, n, True)


def check(name, args_fn, want):
    d = Dev()
    kernel = ptx.load(KERNELS / f"{name}.ptx")[name]
    out_addr, args = args_fn(d)
    launch(kernel, d.mem, (1,), (32,), args)
    got = d.get(out_addr, len(want))
    ok = list(got) == list(want)
    print(f"{name}: got={list(got)} want={list(want)} {'PASS' if ok else 'FAIL'}")
    return ok


def main() -> int:
    results = []
    results.append(check(
        "dot",
        lambda d: (lambda a, b, o: (o, [a, b, o, 3]))(
            d.buf([1, 2, 3]), d.buf([4, 5, 6]), d.zeros(1)),
        [32],
    ))
    results.append(check(
        "vadd",
        lambda d: (lambda a, b, o: (o, [a, b, o, 3]))(
            d.buf([1, 2, 3]), d.buf([10, 20, 30]), d.zeros(3)),
        [11, 22, 33],
    ))
    results.append(check(
        "saxpy",
        lambda d: (lambda x, y: (y, [2, x, y, 3]))(
            d.buf([1, 2, 3]), d.buf([10, 20, 30])),
        [12, 24, 36],
    ))
    print(f"reference interpreter: {sum(results)}/{len(results)} kernels PASS")
    print("NOTE: this is the reference interpreter, NOT the merged Qwen3.5-2B model.")
    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
