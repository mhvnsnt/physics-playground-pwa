#!/usr/bin/env python3
"""Validate the Adri GPU package — structure, not a GPU run.

Checks (all runnable on this GPU-less box):
  1. Both notebooks are valid nbformat-4 JSON, 7 cells, order md + 6 code,
     unique string cell ids.
  2. Every code cell's Python compiles (shell `!` lines stripped first) and
     every name it loads was defined in that cell or an earlier one
     (the Phase-2 bug class: undefined `total`/`resume` must not repeat).
  3. SHA/size constants in the notebooks match split_manifest.json.
  4. GPU scripts compile; render script sets Cycles GPU (single first CUDA
     device), contains no `scene.cycles.device = "CPU"`, no
     `BLENDER_EEVEE_NEXT`, and no `/home/hatch` string literal in code.
  5. The diffs vs the local scripts touch ONLY the intended regions
     (docstring, env paths, engine default, GPU device block, font lookup)
     — the key-cycle logic and the drawtext label logic are untouched.
  6. The 9 blend parts stream-hash to the original blend SHA/size.
  7. MANIFEST.json covers every package file with matching size/SHA.

Usage:
  python3 validate_package.py            # verify against MANIFEST.json
  python3 validate_package.py --write-manifest   # (re)generate MANIFEST.json

What this does NOT validate (needs a real GPU — stated plainly in README):
  Blender finding a CUDA device, the render completing, the gate passing,
  ffmpeg/font presence on the GPU image, render time, the download.
"""
import ast
import builtins
import difflib
import hashlib
import json
import os
import subprocess
import sys

PKG = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = "/home/hatch/workspace/adri-face-keys"
BLEND_SHA = "1ce202fb85b3290ec6e163b2590ca182fdcb4a39bc9ddf37a1635a61cfcbedda"
BLEND_SIZE = 355696902
N_PARTS = 9
TOTAL_FRAMES = 1788
FAILURES = []


def fail(msg):
    FAILURES.append(msg)
    print("FAIL:", msg)


def code_lines(text):
    """Lines of a Python source that are CODE, not docstrings/comments.
    Used by the diff guards so docstring prose mentioning a keyword does
    not count as touching that logic. Tracks triple-quoted blocks by
    counting quote runs per line (a docstring may close mid-line)."""
    out = []
    in_doc = False
    for ln in text.splitlines():
        stripped = ln.strip()
        if stripped.startswith("#"):
            continue
        n = ln.count('"""') + ln.count("'''")
        if in_doc:
            if n % 2 == 1:
                in_doc = False
            continue
        if n % 2 == 1:
            in_doc = True
            continue
        if stripped.startswith('"""') or stripped.startswith("'''"):
            continue  # single-line docstring
        out.append(ln)
    return out


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def guarded_diff_guard(old_text, new_text, guarded, label):
    """Fail if a CODE line changed by the diff mentions a guarded keyword."""
    old_code = code_lines(old_text)
    new_code = code_lines(new_text)
    diff = list(difflib.unified_diff(old_code, new_code, lineterm=""))
    for ln in diff:
        if ln.startswith(("+", "-")) and not ln.startswith(("+++", "---")):
            for kw in guarded:
                if kw in ln:
                    fail("%s diff touches guarded logic (%s): %s"
                         % (label, kw, ln[:100]))


def file_size(path):
    return os.path.getsize(path)


# ---------------------------------------------------------------- notebooks
def py_lines_from_cell(cell):
    """Python source of a code cell with shell `!` lines removed."""
    out = []
    for ln in "".join(cell["source"]).splitlines():
        if ln.lstrip().startswith("!"):
            continue
        out.append(ln)
    return "\n".join(out)


def check_notebook(path, expect_workdir, forbid_workdir):
    print("checking notebook:", os.path.basename(path))
    with open(path) as f:
        doc = json.load(f)
    if doc.get("nbformat") != 4:
        fail("%s: nbformat != 4" % path)
    cells = doc["cells"]
    if len(cells) != 7:
        fail("%s: %d cells, expected 7" % (path, len(cells)))
    types = [c["cell_type"] for c in cells]
    if types != ["markdown"] + ["code"] * 6:
        fail("%s: cell order %s, expected md + 6 code" % (path, types))
    ids = [c.get("id") for c in cells]
    if len(set(ids)) != len(ids) or any(not isinstance(i, str) for i in ids):
        fail("%s: cell ids not unique strings: %r" % (path, ids))

    # defined-before-use across cells, in order (Phase-2 bug class).
    # For each statement: names bound by for/with/comprehension targets bind
    # BEFORE the statement's body runs, so they are seeded first; every
    # other load is checked against names defined so far, then the
    # statement's stores are added. (Plain `x = x + 1` still flags: the
    # assign target is not seeded early.)
    defined = set(dir(builtins))
    n_fail_before = len(FAILURES)
    for idx, cell in enumerate(cells):
        if cell["cell_type"] != "code":
            continue
        src = py_lines_from_cell(cell)
        try:
            tree = ast.parse(src)
        except SyntaxError as e:
            fail("%s cell %d (%s): SyntaxError %s" % (path, idx, cell["id"], e))
            continue
        for stmt in tree.body:
            early = set()
            for node in ast.walk(stmt):
                if isinstance(node, ast.comprehension):
                    for n2 in ast.walk(node.target):
                        if isinstance(n2, ast.Name) and isinstance(n2.ctx, ast.Store):
                            early.add(n2.id)
                elif isinstance(node, ast.For):
                    for n2 in ast.walk(node.target):
                        if isinstance(n2, ast.Name) and isinstance(n2.ctx, ast.Store):
                            early.add(n2.id)
                elif isinstance(node, ast.With):
                    for item in node.items:
                        if item.optional_vars is not None:
                            for n2 in ast.walk(item.optional_vars):
                                if isinstance(n2, ast.Name) and isinstance(n2.ctx, ast.Store):
                                    early.add(n2.id)
            defined |= early
            for node in ast.walk(stmt):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    continue  # bodies checked at call time, not at def time
                if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                    if node.id not in defined:
                        fail("%s cell %d (%s): name '%s' used before definition"
                             % (path, idx, cell["id"], node.id))
            for node in ast.walk(stmt):
                if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
                    defined.add(node.id)
                elif isinstance(node, (ast.Import, ast.ImportFrom)):
                    for a in node.names:
                        defined.add((a.asname or a.name).split(".")[0])
                elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    defined.add(node.name)
    text = "".join("".join(c.get("source", [])) for c in cells)
    if BLEND_SHA not in text:
        fail("%s: blend SHA constant missing" % path)
    if str(BLEND_SIZE) not in text:
        fail("%s: blend size constant missing" % path)
    if "== %d" % N_PARTS not in text and "len(parts) == %d" % N_PARTS not in text:
        fail("%s: part-count constant (9) missing" % path)
    if str(TOTAL_FRAMES) not in text:
        fail("%s: frame total (1788) missing" % path)
    if expect_workdir not in text:
        fail("%s: expected workdir %s missing" % (path, expect_workdir))
    if forbid_workdir in text:
        fail("%s: contains the other platform's workdir %s" % (path, forbid_workdir))
    if "/home/hatch" in text:
        fail("%s: contains a /home/hatch path" % path)
    if "download.blender.org/release/Blender5.2/blender-5.2.0-linux-x64.tar.xz" not in text:
        fail("%s: Blender 5.2.0 download URL missing" % path)
    if len(FAILURES) == n_fail_before:
        print("  notebook OK:", os.path.basename(path))


# ---------------------------------------------------------------- GPU scripts
def check_gpu_scripts():
    print("checking GPU scripts")
    n_fail_before_scripts = len(FAILURES)
    render = os.path.join(PKG, "render_adri_face_keys_gpu.py")
    encode = os.path.join(PKG, "encode_adri_face_keys_gpu.py")
    for p in (render, encode):
        r = subprocess.run([sys.executable, "-m", "py_compile", p],
                           capture_output=True, text=True)
        if r.returncode != 0:
            fail("%s: py_compile failed: %s" % (p, r.stderr[-500:]))
    rs = open(render).read()
    if 'scene.cycles.device = "GPU"' not in rs:
        fail("render script: cycles GPU device not set")
    if 'scene.cycles.device = "CPU"' in rs:
        fail("render script: still hard-codes cycles CPU")
    if "BLENDER_EEVEE_NEXT" in rs:
        fail("render script: BLENDER_EEVEE_NEXT (does not exist in 5.2)")
    if '"/home/hatch' in rs or "'/home/hatch" in rs:
        fail("render script: /home/hatch string literal in code")
    if "compute_device_type" not in rs or '"CUDA"' not in rs:
        fail("render script: CUDA compute-device setup missing")
    if "mutedrivers" not in rs or "146" not in rs:
        fail("render script: mutedrivers route / 146-key assert missing")
    if "GATE PASSED" not in rs:
        fail("render script: first-key gate missing")
    # Diff guard: changed lines must not touch key-cycle / camera / light logic.
    local = open(os.path.join(SRC_DIR, "render_adri_face_keys.py")).read()
    guarded_diff_guard(local, rs,
                       ("keyframe_key", "RAMP", "HOLD", "GATE", "FACE_MESHES",
                        "CLOTHES_HIDE", "add_area_light", "bone_world_pos",
                        "find_key_driver", "TOTAL = LEAD_IN"),
                       "render script")
    es = open(encode).read()
    if "find_font" not in es:
        fail("encode script: font fallback missing")
    if '"/home/hatch' in es or "'/home/hatch" in es:
        fail("encode script: /home/hatch string literal in code")
    local_e = open(os.path.join(SRC_DIR, "encode_adri_face_keys.py")).read()
    guarded_diff_guard(local_e, es,
                       ("drawtext", "filters.append", "subprocess.run(cmd",
                        "ffprobe", "def esc", "crf"),
                       "encode script")
    if len(FAILURES) == n_fail_before_scripts:
        print("  GPU scripts OK")


# ---------------------------------------------------------------- split
def check_split():
    print("checking blend split")
    n_fail_before = len(FAILURES)
    man = json.load(open(os.path.join(PKG, "split_manifest.json")))
    if man["source_sha256"] != BLEND_SHA or man["source_size"] != BLEND_SIZE:
        fail("split_manifest: source SHA/size mismatch")
    parts = man["parts"]
    if len(parts) != N_PARTS:
        fail("split_manifest: %d parts, expected %d" % (len(parts), N_PARTS))
    h = hashlib.sha256()
    total = 0
    for p in parts:
        path = os.path.join(PKG, p["name"])
        if not os.path.exists(path):
            fail("missing part: %s" % p["name"])
            continue
        if file_size(path) != p["size"]:
            fail("part size mismatch: %s" % p["name"])
        if sha256_file(path) != p["sha256"]:
            fail("part SHA mismatch: %s" % p["name"])
        with open(path, "rb") as f:
            for b in iter(lambda: f.read(1 << 20), b""):
                h.update(b)
                total += len(b)
    if total != BLEND_SIZE:
        fail("streamed total %d != %d" % (total, BLEND_SIZE))
    if h.hexdigest() != BLEND_SHA:
        fail("streamed reassembly SHA mismatch")
    # keys.json identical to the source
    if sha256_file(os.path.join(PKG, "keys.json")) != sha256_file(
            os.path.join(SRC_DIR, "keys.json")):
        fail("keys.json differs from the source")
    if len(FAILURES) == n_fail_before:
        print("  split OK: %d parts stream-hash to the original blend" % len(parts))


# ---------------------------------------------------------------- manifest
def write_manifest():
    entries = {}
    for fn in sorted(os.listdir(PKG)):
        if fn in ("MANIFEST.json", "__pycache__"):
            continue
        path = os.path.join(PKG, fn)
        if os.path.isfile(path):
            entries[fn] = {"size": file_size(path),
                           "sha256": sha256_file(path)}
    with open(os.path.join(PKG, "MANIFEST.json"), "w") as f:
        json.dump({"built": "2026-11-08",
                   "source_blend_sha256": BLEND_SHA,
                   "source_blend_size": BLEND_SIZE,
                   "files": entries}, f, indent=2)
    print("MANIFEST.json written:", len(entries), "files")


def check_manifest():
    print("checking MANIFEST.json")
    n_fail_before = len(FAILURES)
    path = os.path.join(PKG, "MANIFEST.json")
    if not os.path.exists(path):
        fail("MANIFEST.json missing — run with --write-manifest first")
        return
    man = json.load(open(path))
    for fn, entry in man["files"].items():
        p = os.path.join(PKG, fn)
        if not os.path.exists(p):
            fail("manifest lists missing file: %s" % fn)
        elif file_size(p) != entry["size"]:
            fail("manifest size mismatch: %s" % fn)
        elif sha256_file(p) != entry["sha256"]:
            fail("manifest SHA mismatch: %s" % fn)
    on_disk = {fn for fn in os.listdir(PKG)
               if fn not in ("MANIFEST.json", "__pycache__")
               and os.path.isfile(os.path.join(PKG, fn))}
    if set(man["files"]) != on_disk:
        fail("manifest/file mismatch: manifest=%s disk=%s"
             % (sorted(man["files"]), sorted(on_disk)))
    if len(FAILURES) == n_fail_before:
        print("  manifest OK")


def main():
    if "--write-manifest" in sys.argv:
        write_manifest()
        return
    check_notebook(os.path.join(PKG, "colab_adri_face_keys.ipynb"),
                   "/content/adrijob", "/teamspace/studios/this_studio/adrijob")
    check_notebook(os.path.join(PKG, "lightning_adri_face_keys.ipynb"),
                   "/teamspace/studios/this_studio/adrijob", "/content/adrijob")
    check_gpu_scripts()
    check_split()
    check_manifest()
    if FAILURES:
        print("\nVALIDATION FAILED: %d problem(s)" % len(FAILURES))
        sys.exit(1)
    print("\nVALIDATION PASSED — package structure is sound (GPU run itself "
          "is NOT validated; see README)")


if __name__ == "__main__":
    main()
