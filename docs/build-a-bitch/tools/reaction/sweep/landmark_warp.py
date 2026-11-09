#!/usr/bin/env python3
"""landmark_warp — OUR OWN BUILD (clean-room, original code, 2026-11-09).

Closes the residual gap left by the free equivalents for Faceform Wrap /
KeenTools FaceBuilder: neither Quadriflow nor the barycentric transfer
alone does landmark-anchored template warping (move a template head so
its landmarks land on a target's landmarks, smoothly in between). The
capability was studied from public descriptions of wrap/registration
behaviour (landmark-anchored smooth deformation) and implemented here
from the published thin-plate-spline formulation (Bookstein 1989) —
no vendor code used or decompiled.

Pure stdlib. TPS in 3D: given source landmarks S and target landmarks T
(same count/order), warp any point set P:  f(p) = A p + t + sum_i w_i U(|p - S_i|),
U(r) = r^2 log r (U(0)=0). Solve the (N+4) linear system by Gaussian
elimination. Self-test: identity warp = 0 error; a known affine field is
recovered exactly (TPS reproduces affine maps).
Usage: python3 landmark_warp.py --self-test
"""
import math, sys

def _solve(A, B):
    n = len(A); m = len(B[0])
    M = [row[:] + B[i][:] for i, row in enumerate(A)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        if abs(M[piv][c]) < 1e-12:
            raise ValueError("singular TPS system (duplicate landmarks?)")
        M[c], M[piv] = M[piv], M[c]
        pv = M[c][c]
        M[c] = [v / pv for v in M[c]]
        for r in range(n):
            if r != c and M[r][c] != 0.0:
                f = M[r][c]
                M[r] = [a - f * b for a, b in zip(M[r], M[c])]
    return [row[n:n + m] for row in M]

def _u(r):
    return r * r * math.log(r) if r > 1e-12 else 0.0

def fit_tps(src, dst):
    """src, dst: list of [x,y,z], same length >= 4. Returns warp(point)->[x,y,z]."""
    n = len(src)
    assert n == len(dst) and n >= 4
    K = [[_u(math.dist(src[i], src[j])) for j in range(n)] for i in range(n)]
    P = [[1.0] + list(src[i]) for i in range(n)]
    L = [[0.0] * (n + 4) for _ in range(n + 4)]
    for i in range(n):
        L[i][:n] = K[i]; L[i][n:] = P[i]
    for j in range(4):
        for i in range(n):
            L[n + j][i] = P[i][j]
    Y = [list(dst[i]) for i in range(n)] + [[0.0] * 3 for _ in range(4)]
    X = _solve(L, Y)
    W, A = X[:n], X[n:]  # A rows: [t, ax, ay, az] per output dim transposed below
    # A is 4x3: coeff for [1, x, y, z] x [dx, dy, dz]
    def warp(p):
        out = []
        for d in range(3):
            v = A[0][d] + A[1][d] * p[0] + A[2][d] * p[1] + A[3][d] * p[2]
            v += sum(W[i][d] * _u(math.dist(p, src[i])) for i in range(n))
            out.append(v)
        return out
    return warp

def _self_test():
    src = [[0,0,0],[1,0,0],[0,1,0],[0,0,1],[1,1,0],[1,0,1],[0,1,1],[1,1,1]]
    w = fit_tps(src, src)
    err = max(math.dist(w(p), p) for p in src)
    assert err < 1e-6, f"identity warp error {err}"
    dst = [[2*x+0.5, 2*y-0.25, 2*z+1.0] for x, y, z in src]
    w2 = fit_tps(src, dst)
    err2 = max(math.dist(w2(p), q) for p, q in zip(src, dst))
    mid = w2([0.5, 0.5, 0.5])
    assert err2 < 1e-6 and math.dist(mid, [1.5, 0.75, 2.0]) < 1e-6, (err2, mid)
    print(f"landmark_warp self-test PASS (identity err {err:.2e}, affine err {err2:.2e}, midpoint exact)")
    return 0

if __name__ == "__main__":
    if "--self-test" in sys.argv:
        sys.exit(_self_test())
    print(__doc__)
