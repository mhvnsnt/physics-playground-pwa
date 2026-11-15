#!/usr/bin/env python3
"""Drive livelink_receiver.py over recorded_52_test.json and report.

Writes:
  - mapped_controls.json: one mapped generic-control dict per frame
  - TEST-REPORT.md: pass/fail per control group, plus overall result

Checks (all against the known synthetic segments in test_data_gen.py):
  - recording: 90 frames, strictly increasing frame numbers, every value
    in [0.0, 1.0], exactly 52 values per frame.
  - jaw: jaw.open peaks >= 0.80 in frames 15-29, and is <= 0.05 in the
    neutral segments (0-14 and 75-89).
  - mouth: mouth.pucker peaks >= 0.80 in frames 30-44.
  - brows: brows.innerUp peaks >= 0.70 in frames 45-59.
  - eyes: no eye control exceeds 0.05 anywhere (the synthetic file never
    drives the eyes, so any eye movement would be a mapper fault).
  - cheeks: no cheek control exceeds 0.05 anywhere (same reason).
  - nose: no nose control exceeds 0.05 anywhere (same reason).
  - tongue: tongue.extension peaks >= 0.90 in frames 60-74, is <= 0.05
    outside that segment, AND the tongue group contains exactly one
    control (extension) -- no shape, direction or curl key may appear.

Exit code 0 if every group passes, 1 otherwise. No live phone is involved.
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from livelink_receiver import (  # noqa: E402
    flatten_controls,
    map_frame,
    read_recorded_file,
    validate_recording,
)

RECORDED = HERE / "recorded_52_test.json"
MAPPED_OUT = HERE / "mapped_controls.json"
REPORT_OUT = HERE / "TEST-REPORT.md"

NEUTRAL = list(range(0, 15)) + list(range(75, 90))


def group_max(mapped, group, control, frames):
    vals = [mapped[f]["controls"][group][control] for f in frames]
    return max(vals) if vals else 0.0


def main():
    frames = read_recorded_file(RECORDED)
    errors, warnings = validate_recording(frames)

    mapped = []
    for frame_no, values in frames:
        grouped = map_frame(values)
        mapped.append({
            "frame": frame_no,
            "controls": grouped,
            "flat": flatten_controls(grouped),
        })
    MAPPED_OUT.write_text(json.dumps(mapped, indent=2), encoding="utf-8")

    results = {}

    results["recording"] = (
        len(frames) == 90 and not errors,
        f"{len(frames)} frames, {len(errors)} validation errors, "
        f"{len(warnings)} warnings"
        + (f"; first error: {errors[0]}" if errors else ""),
    )

    jaw_peak = group_max(mapped, "jaw", "open", range(15, 30))
    jaw_neutral = max(
        group_max(mapped, "jaw", "open", range(0, 15)),
        group_max(mapped, "jaw", "open", range(75, 90)),
    )
    results["jaw"] = (
        jaw_peak >= 0.80 and jaw_neutral <= 0.05,
        f"jaw.open peak frames 15-29 = {jaw_peak:.3f} (need >= 0.80); "
        f"neutral max = {jaw_neutral:.3f} (need <= 0.05)",
    )

    pucker_peak = group_max(mapped, "mouth", "pucker", range(30, 45))
    results["mouth"] = (
        pucker_peak >= 0.80,
        f"mouth.pucker peak frames 30-44 = {pucker_peak:.3f} (need >= 0.80)",
    )

    brow_peak = group_max(mapped, "brows", "innerUp", range(45, 60))
    results["brows"] = (
        brow_peak >= 0.70,
        f"brows.innerUp peak frames 45-59 = {brow_peak:.3f} (need >= 0.70)",
    )

    eye_max = max(
        max(mapped[f]["controls"]["eyes"].values()) for f in range(90))
    results["eyes"] = (
        eye_max <= 0.05,
        f"max eye control over all 90 frames = {eye_max:.3f} "
        "(need <= 0.05; synthetic file never drives eyes)",
    )

    cheek_max = max(
        max(mapped[f]["controls"]["cheeks"].values()) for f in range(90))
    results["cheeks"] = (
        cheek_max <= 0.05,
        f"max cheek control over all 90 frames = {cheek_max:.3f} "
        "(need <= 0.05; synthetic file never drives cheeks)",
    )

    nose_max = max(
        max(mapped[f]["controls"]["nose"].values()) for f in range(90))
    results["nose"] = (
        nose_max <= 0.05,
        f"max nose control over all 90 frames = {nose_max:.3f} "
        "(need <= 0.05; synthetic file never drives nose)",
    )

    tongue_peak = group_max(mapped, "tongue", "extension", range(60, 75))
    tongue_outside = max(
        group_max(mapped, "tongue", "extension", range(0, 60)),
        group_max(mapped, "tongue", "extension", range(75, 90)),
    )
    tongue_keys = set()
    for entry in mapped:
        tongue_keys.update(entry["controls"]["tongue"].keys())
    tongue_only_extension = tongue_keys == {"extension"}
    results["tongue"] = (
        tongue_peak >= 0.90 and tongue_outside <= 0.05
        and tongue_only_extension,
        f"tongue.extension peak frames 60-74 = {tongue_peak:.3f} "
        f"(need >= 0.90); outside segment max = {tongue_outside:.3f} "
        f"(need <= 0.05); tongue controls present = {sorted(tongue_keys)} "
        "(must be exactly ['extension']; no shape/direction/curl)",
    )

    overall = all(ok for ok, _ in results.values())
    lines = [
        "# Face / tongue receiver -- test report",
        "",
        "**Input:** `recorded_52_test.json` -- SYNTHETIC TEST DATA only "
        "(generated by `test_data_gen.py`, 90 frames: neutral -> wide jaw "
        "open -> pucker -> brow raise -> tongueOut ramp -> neutral).",
        "",
        "**No live phone test happened.** No iPhone, no TrueDepth camera "
        "and no Live Link Face app were used. See `LIMITS.md`.",
        "",
        "## Result per control group",
        "",
        "| Group | Result | Detail |",
        "|-------|--------|--------|",
    ]
    for group in ["recording", "jaw", "mouth", "brows", "eyes", "cheeks",
                  "nose", "tongue"]:
        ok, detail = results[group]
        lines.append(f"| {group} | {'PASS' if ok else 'FAIL'} | {detail} |")
    lines += [
        "",
        f"## Overall: {'PASS' if overall else 'FAIL'}",
        "",
        f"Output: `mapped_controls.json` ({len(mapped)} mapped frames).",
        "",
    ]
    if warnings:
        lines.append("Warnings:")
        lines += [f"- {w}" for w in warnings]
        lines.append("")
    if errors:
        lines.append("Validation errors:")
        lines += [f"- {e}" for e in errors]
        lines.append("")
    REPORT_OUT.write_text("\n".join(lines), encoding="utf-8")

    for group in ["recording", "jaw", "mouth", "brows", "eyes", "cheeks",
                  "nose", "tongue"]:
        ok, detail = results[group]
        print(f"{group}: {'PASS' if ok else 'FAIL'} -- {detail}")
    print(f"OVERALL: {'PASS' if overall else 'FAIL'}")
    print(f"Wrote {MAPPED_OUT} and {REPORT_OUT}")
    return 0 if overall else 1


if __name__ == "__main__":
    sys.exit(main())
