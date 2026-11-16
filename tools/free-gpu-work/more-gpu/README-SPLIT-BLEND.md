# daldri_tail_motion.blend — split parts (reassembly)

The working Blender file `daldri_tail_motion.blend` (Daldri tail-motion
render) is 110 MB, over git's 100 MB per-file limit, so it is stored here
as three split parts instead of one file. The `.blend` file itself is
never staged (original/working-blend rule); only these parts land.

## Parts

| Part | Size (B) | SHA-256 |
|---|---:|---|
| daldri_tail_motion.blend.parta | 41,943,040 | 85aba3d318ea82a6c1e0704ad695c691d1bd06c353d4eb0a6a5c0ccaa9a12067 |
| daldri_tail_motion.blend.partb | 41,943,040 | f28bef078ce342fc7d91be40e1a9dc0fcb5f8b7903f09361aa76a47b8c06c7a5 |
| daldri_tail_motion.blend.partc | 26,813,773 | 9d9561ce5254bec38ecc8c4aef7963eb040578ae72eca08f85dc037f3ab3b073 |

## Reassembly

```sh
cat daldri_tail_motion.blend.parta \
    daldri_tail_motion.blend.partb \
    daldri_tail_motion.blend.partc > daldri_tail_motion.blend
sha256sum daldri_tail_motion.blend
```

Expected reassembled SHA-256:

```
5ac3c76965dee8f78e53996cb3b0d534095bf465a15c935d8eb1f39bf78ca373
```

Expected reassembled size: 110,699,853 bytes. Verified 2026-11-08 by
concatenating the three parts and hashing (matches the
`more_gpu_manifest.json` entries for the parts).

## Important: the parts are a snapshot, not the current file

The parts were split 2026-11-08 ~16:51. The live workspace blend kept
being edited afterwards (tail-motion agent), so the current
`~/workspace/daldri-work/daldri_tail_motion.blend` (110,667,168 B,
SHA-256 `438104e714bd93811784c545a03ee0631db9165424cda7e0e138c6987b8e5137`,
mtime 2026-11-08 18:05) does NOT match the reassembled file. That is
expected: the parts reproduce the blend as it was at split time, not
the later edit. Do not "fix" the parts to match the current blend.
