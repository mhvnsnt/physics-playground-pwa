#!/usr/bin/env python3
"""Assimp intake census — Physique Lab pipeline tool (TOP50 #43).

Assimp (BSD-3-Clause, github.com/assimp/assimp) reads 40+ model formats the
PWA's three.js r147 stack cannot (FBX, DAE, 3DS, Blend, X, MD5...). This tool
is the pipeline's front door for foreign-format intake: it censuses a file
(meshes, vertices, materials, animations, bones) BEFORE it enters the Blender
conversion lane, so a bad or empty file fails here instead of mid-pipeline.

Usage:
    pip install assimp-py        # wheel bundles libassimp (import-side build)
    python3 tools/assimp_intake.py <file> [<file> ...]

Exercised 2026-11-02 on:
  - KayKit Barbarian.fbx (19.9 MB): 13 meshes, 43,407 verts, 76 animations —
    an FBX the web app itself can never load directly.
  - UAL statue GLB: 2 meshes, 25,644 verts.
Note: the assimp-py wheel exposes import only; format EXPORT stays with the
Blender lane (bake_and_export.py). Exit code 1 if any file fails to parse.
"""
import sys


def census(path):
    import assimp_py
    scene = assimp_py.import_file(path, assimp_py.Process_Triangulate)
    verts = sum(len(m.vertices) for m in scene.meshes)
    bones = sum(len(getattr(m, "bones", []) or []) for m in scene.meshes)
    print(f"{path}")
    print(f"  meshes={len(scene.meshes)} vertices={verts} "
          f"materials={len(scene.materials)} animations={len(scene.animations)} "
          f"bones={bones}")
    for a in scene.animations[:6]:
        print(f"  clip: {a.name} ({a.duration:.1f} ticks @ {a.ticks_per_second}/s)")
    return True


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    ok = True
    for path in argv[1:]:
        try:
            census(path)
        except Exception as e:  # noqa: BLE001 - census tool: report and continue
            ok = False
            print(f"{path}\n  FAILED: {type(e).__name__}: {e}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
