# arzu - XXXSL sync transfer (Direction B, 2026-12-15)

Source: mhvnsnt/XXXSL `binaries-pieces/binaries-pieces/arzu-glb/` (arzu.glb, 22810628 bytes, sha256 `2510b1aa9ea63d161b4e9113f587ee1fc7924eca9bed353db8be2d35efc300ac`).
Transferred as base64 chunks because push-files is UTF-8 only (<=16 MiB/push) and the connector cannot display binary pieces.

Reassemble: `cat arzu.glb.b64.part* | base64 -d > arzu.glb` then verify sha256 equals manifest.json. Parts: 11 x <=3,000,000 base64 chars.
Registry: examples/xxxsl-sync/XXXSL_SYNC_REGISTRY.md
