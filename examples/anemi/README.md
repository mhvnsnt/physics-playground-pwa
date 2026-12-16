# anemi - XXXSL sync transfer (Direction B, 2026-12-15)

Source: mhvnsnt/XXXSL `binaries-pieces/binaries-pieces/anemi-glb/` (anemi.glb, 11182092 bytes, sha256 `584283b6e5d7af70a6b68e5b692a21e577cdbeac5f46f868d4345886644e2366`).
Transferred as base64 chunks because push-files is UTF-8 only (<=16 MiB/push) and the connector cannot display binary pieces.

Reassemble: `cat anemi.glb.b64.part* | base64 -d > anemi.glb` then verify sha256 equals manifest.json. Parts: 5 x <=3,000,000 base64 chars.
Registry: examples/xxxsl-sync/XXXSL_SYNC_REGISTRY.md
