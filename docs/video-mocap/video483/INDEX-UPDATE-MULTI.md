# INDEX-UPDATE — video 483 MULTI-PERSON re-track (TRACKED)

Do NOT edit MASTER-INDEX.json directly. Merge via the index reconciliation process.
This is an ADDITION to INDEX-UPDATE.md (lead-only track) — it does not replace it.
The lead-only results are kept, labelled as such.

```json
[
  {
    "video": 483,
    "multi_track": true,
    "multi_method": "YOLOv8-pose + ByteTrack, conf 0.35, imgsz 640; stable identity by anchor trajectory (f30) + outfit/hair colour; continuity pick",
    "multi_status": "TRACKED_PARTIAL",
    "multi_overlay": "overlays/v483_overlay_multi.mp4",
    "multi_report": "REPORT-MULTI.md",
    "multi_csv": "v483_pose_multi.csv",
    "multi_per_person_csvs": ["v483_pose_multi_W1.csv", "v483_pose_multi_W2.csv", "v483_pose_multi_W3.csv", "v483_pose_multi_W4.csv", "v483_pose_multi_W5.csv", "v483_pose_multi_W6.csv", "v483_pose_multi_REF.csv"],
    "multi_regions_csv": "v483_body_regions_multi.csv"
  }
]
```

- 483 MULTI: six women tracked as separate people (W1 red, W2 green, W3 blue/Iyo,
  W4 cyan, W5 magenta, W6 yellow-orange) + referee as REF (not drawn). MediaPipe
  could not do this clip (person detector caps at 3-4 in the wide shot); YOLO
  was the fix. Overlay: overlays/v483_overlay_multi.mp4 (H.264, 1708x932,
  945f, 31.5 s) + 5 stills (f0/f210/f450/f690/f900). No title bar, no text, no
  face points, only keypoints conf >= 0.5, bone-length gate, display-only
  3-frame smoothing.
- Coverage per person (detected / 945): W1 127, W2 82, W3 216, W4 335, W5 55,
  W6 84, REF 805. Gate: REF PASS; all six women FAIL on coverage (< 0.5) —
  the pile-up defeats full tracking (honest result, see REPORT-MULTI.md).
  W3 has ZERO teleports (max jump 137.7 px) after removing the referee
  contamination (S57) from her ropes track.
- Per segment: opening f0-90 all six 43-82/90; Devil's Kiss f90-400 W4 142/310,
  W1 45/310, W6 41/310, W2 15/310, W3 0, W5 0; recovery f400-690 W3 158/290,
  W4 135/290; hold f690-900 W3 5/210 only (the two hold women are merged into
  one YOLO detection, bt252/bt207, and cannot be split); end f900-945 W2 12/45.
- Body regions (per person): buttocks_visible W1 45, W2 15, W3 0, W4 142,
  W5 0, W6 41 — CORRECTS the lead-only module flag (buttocks 0/945 was a
  module miss; buttocks are clearly visible in the bent-over segment).
- Retarget: W4 best overall (recovery f400-528 first); W3 best recovery
  (f474-580) + ropes (f655-699); Devil's Kiss W4/W1/W6; hold = PAIR track
  S53/S56 (bt207) as a two-person motion, not a single woman. Face: none.
