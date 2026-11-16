# Export — pipeline outputs → game animation library

| File | What it does |
|---|---|
| `export_to_library.py` | Converts a mocap-pipeline index (flat entry list from the video-mocap index builder) into game-library entries, format `physique-lab.animation-library/1`, emitted as a **delta** against an existing library JSON. Stdlib only. |
| `validate_workflow.py` | Structural validation of ComfyUI API-format workflow JSONs before a GPU run (see `../workflows/README.md`). Stdlib only. |
| `SMOKE-REPORT-2026-11-09.md` | The recorded smoke run of both tools against the held spec data. |

Exporter rules (enforced in code, not by convention):

- Existing (character, clip_name) pairs are **skipped**, never duplicated.
- An entry without provenance (**sha256 + size_bytes**) is **rejected**.
- A field the source index did not measure is emitted as `null` **and**
  named in the entry's `measurement_gaps` — nothing is backfilled, no
  duration is guessed from keyframe counts, loopability is never
  asserted without a first/last keyframe measurement from the GLB.
- Source labels: mocap bakes stay `RETARGETED`; the `GENERATED` label
  is assigned only when the input entry explicitly carries
  `"origin": "video_generation"`. The label definition ships inside
  the delta (`source_labels_extension`) so a library merge can't
  silently change its meaning.
- The delta carries its own `merge_rule`: gaps close only with values
  measured from the GLB itself (pipeline Stage 4). Format-valid
  entries with open gaps are **not yet countable clips**.

Usage:

```bash
python3 export_to_library.py \
    --mocap-index /path/to/mocap-library.json \
    --library     /path/to/animation-library.json \
    --out         library-delta.json \
    [--report     export-report.md]
```

Exit 0 = delta written and self-validated; 1 = validation failure.
