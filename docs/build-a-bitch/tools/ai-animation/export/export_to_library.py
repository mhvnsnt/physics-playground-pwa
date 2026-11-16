#!/usr/bin/env python3
"""Export step: pipeline outputs -> Physique Lab animation library entries.

Contract: the game library format is `physique-lab.animation-library/1`
(see docs/build-a-bitch animation-library inventory: `clips[]` entries with
clip_id / clip_name / character / move / source / frames / fps / duration_s /
bones / channels / moving_channels / loopable / loop_check / file /
file_bytes, plus `source_labels`).

This exporter converts a mocap-pipeline index (the flat entry list produced
by the video-mocap index builder — one entry per retarget bake, carrying
clip_id, model, retarget_action, retarget_channels, retarget_max_keyframes,
source_file, size_bytes, sha256, method, motion_type, motion_label) into
library-format clip entries, and emits a DELTA against an existing library
JSON: entries whose (character, clip_name) already exists in the library
are skipped, never duplicated.

Honesty rules (same as the library's own counting rules):
- Only MEASURED values are written. A field the source index did not
  measure is emitted as null AND listed in the entry's `measurement_gaps`.
  Nothing is backfilled from row counts, durations are never guessed from
  keyframe counts, and loopability is never asserted without a first/last
  keyframe measurement.
- An entry without provenance (sha256 + size_bytes) is REJECTED, not
  exported. Provenance is what makes a clip re-checkable.
- Source label for mocap bakes stays RETARGETED (the library's existing
  label). Clips whose motion originates in the video-generation stage use
  the GENERATED label defined in the delta's `source_labels_extension`;
  this exporter only assigns GENERATED when the input entry carries
  `"origin": "video_generation"` explicitly.

Usage:
  python3 export_to_library.py \
      --mocap-index /path/to/mocap-library.json \
      --library     /path/to/animation-library.json \
      --out         library-delta.json \
      [--report     export-report.md]

Exit code 0 = delta written and self-validated; 1 = validation failure.
Stdlib only.
"""
import argparse, json, sys, collections

SCHEMA = "physique-lab.animation-library/1"

# Mocap model slug -> library character name. Extend when the mocap job
# bakes a new model; an unmapped slug is exported with a flagged
# title-cased name rather than silently dropped.
MODEL_TO_CHARACTER = {
    "adri": "Adri",
    "kiriko": "Kiriko (original, SultryRenders)",
    "laezel": "Lae'zel",
}

GENERATED_LABEL = (
    "Motion synthesized by the AI animation pipeline's video-generation "
    "stage (tools/ai-animation), then tracked by the control passes and "
    "baked onto the character's rig like a mocap retarget. The label says "
    "where the MOTION came from; the bake and measurement rules are the "
    "same as RETARGETED. A GENERATED clip is counted only after the same "
    "measured fields exist — generation alone never makes a clip."
)

# Fields a counted library clip carries. The exporter measures/derives the
# first group from the mocap index; the second group cannot be derived
# from an index and must arrive as measured input or stay a named gap.
DERIVABLE = ["clip_id", "clip_name", "character", "move", "source",
             "channels", "frames", "file", "file_bytes", "sha256",
             "meshes", "skins", "method", "motion_type"]
NOT_DERIVABLE = ["bones", "moving_channels", "fps", "duration_s",
                 "loopable"]


def convert(entry, existing_pairs):
    """One mocap index entry -> (library entry | None, skip reason | None)."""
    if not entry.get("sha256") or not entry.get("size_bytes"):
        return None, "rejected: no provenance (sha256/size_bytes missing)"
    model = entry.get("model") or ""
    character = MODEL_TO_CHARACTER.get(model)
    unmapped = character is None
    if unmapped:
        character = model.replace("_", " ").title()
    clip_name = entry.get("retarget_action")
    if not clip_name:
        return None, "rejected: no retarget_action (nothing was baked)"
    if (character, clip_name) in existing_pairs:
        return None, "already in library"
    gaps = list(NOT_DERIVABLE)
    move = entry.get("motion_label")
    if not move:
        move = None
        gaps.append("move (no motion_label in source index; "
                    "motion_type carried instead)")
    out = {
        "clip_id": entry["clip_id"],
        "clip_name": clip_name,
        "character": character,
        "move": move,
        "motion_type": entry.get("motion_type"),
        "source": ("GENERATED" if entry.get("origin") == "video_generation"
                   else "RETARGETED"),
        "frames": entry.get("retarget_max_keyframes"),
        "fps": None,
        "duration_s": None,
        "bones": None,
        "channels": entry.get("retarget_channels"),
        "moving_channels": None,
        "loopable": None,
        "loop_check": {"status": "not_measured",
                       "note": "Loopability requires first/last keyframe "
                               "values from the GLB itself; the source "
                               "index does not carry them."},
        "file": entry.get("source_file"),
        "file_bytes": entry.get("size_bytes"),
        "sha256": entry.get("sha256"),
        "meshes": entry.get("meshes"),
        "skins": entry.get("skins"),
        "method": entry.get("method"),
        "measurement_gaps": gaps,
    }
    if unmapped:
        out["character_mapping"] = "UNMAPPED model slug — name title-cased, verify"
    return out, None


def validate(entries):
    """Self-check the delta against the library contract. Returns errors."""
    errors = []
    seen = set()
    for e in entries:
        for k in ("clip_id", "clip_name", "character", "source",
                  "file", "file_bytes", "sha256"):
            if not e.get(k):
                errors.append(f"{e.get('clip_id')}: missing required {k}")
        if e["clip_id"] in seen:
            errors.append(f"{e['clip_id']}: duplicate clip_id in delta")
        seen.add(e["clip_id"])
        # No silent invention: every null measured field must be a named gap.
        for k in NOT_DERIVABLE:
            if e.get(k) is None and not any(k in g for g in e["measurement_gaps"]):
                errors.append(f"{e['clip_id']}: {k} is null but not in measurement_gaps")
        if e["source"] not in ("RETARGETED", "GENERATED"):
            errors.append(f"{e['clip_id']}: unexpected source label {e['source']}")
    return errors


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--mocap-index", required=True)
    ap.add_argument("--library", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--report")
    args = ap.parse_args()

    mocap = json.load(open(args.mocap_index))
    if not isinstance(mocap, list):
        sys.exit("mocap index must be a flat list of entries")
    library = json.load(open(args.library))
    if library.get("schema") != SCHEMA:
        sys.exit(f"library schema is {library.get('schema')!r}, expected {SCHEMA!r}")
    existing_pairs = {(c.get("character"), c.get("clip_name"))
                      for c in library.get("clips", [])}

    added, skipped, rejected = [], [], []
    for entry in mocap:
        out, why = convert(entry, existing_pairs)
        if out is not None:
            added.append(out)
        elif why == "already in library":
            skipped.append(entry.get("clip_id"))
        else:
            rejected.append((entry.get("clip_id"), why))

    errors = validate(added)
    delta = {
        "schema": SCHEMA,
        "delta": True,
        "produced_by": "tools/ai-animation/export/export_to_library.py",
        "base_library": {
            "generated": library.get("generated"),
            "counted_clips": library.get("clip_totals", {}).get("counted_clips"),
        },
        "source_labels_extension": {"GENERATED": GENERATED_LABEL},
        "added_entries": added,
        "skipped_existing_clip_ids": skipped,
        "rejected": [{"clip_id": c, "reason": r} for c, r in rejected],
        "merge_rule": (
            "Append added_entries to the library's clips[] and each "
            "character's clip_ids, update clip_totals, and close each "
            "entry's measurement_gaps only with values measured from the "
            "GLB itself (see animation-library 'How to add a clip'). "
            "Entries with open measurement_gaps are format-valid but not "
            "yet countable as finished clips."),
    }
    with open(args.out, "w") as f:
        json.dump(delta, f, indent=1, ensure_ascii=False)

    by_char = collections.Counter(e["character"] for e in added)
    by_src = collections.Counter(e["source"] for e in added)
    gap_fields = collections.Counter(
        g.split(" ")[0] for e in added for g in e["measurement_gaps"])
    lines = [
        "# Export report — export_to_library.py",
        "",
        f"- Mocap index entries read: {len(mocap)}",
        f"- Exported as library entries: {len(added)} "
        f"({', '.join(f'{k}: {v}' for k, v in sorted(by_src.items()))})",
        f"- By character: {', '.join(f'{k}: {v}' for k, v in sorted(by_char.items()))}",
        f"- Skipped (already in library): {len(skipped)} {skipped}",
        f"- Rejected: {len(rejected)}",
        f"- Open measurement gaps across exported entries: "
        f"{', '.join(f'{k} x{v}' for k, v in sorted(gap_fields.items()))}",
        f"- Validation errors: {len(errors)}",
    ]
    for e in errors:
        lines.append(f"  - ERROR: {e}")
    report = "\n".join(lines) + "\n"
    if args.report:
        with open(args.report, "w") as f:
            f.write(report)
    print(report)
    if errors:
        print("VALIDATION FAILED", file=sys.stderr)
        return 1
    print(f"Delta written to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
