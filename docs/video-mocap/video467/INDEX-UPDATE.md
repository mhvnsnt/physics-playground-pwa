# INDEX-UPDATE — video 467 (TRACKED)

Do NOT edit MASTER-INDEX.json directly. Merge this entry via the index reconciliation process.

```json
{
  "video": 467,
  "share_url": "https://www.facebook.com/share/r/1BJBrTZW4H/",
  "canonical_url": "https://www.facebook.com/reel/1865689641073547/",
  "owner": "Christine Thornton",
  "caption": "you a bahd ahh bihh bestie! #mamacookie #fuckdepression",
  "status": "TRACKED",
  "download_error": null,
  "motion_type_derived": "walk_talk_pose",
  "mp4": "v467.mp4",
  "retarget_clips": []
}
```

- Reel ID 1865689641073547. Share code 1BJBrTZW4H. Duplicate check: 0 matches for share code and reel ID.
- File: v467.mp4, 8,723,687 B, AV1 1440x2560, 30 fps, 13.733 s, 412 frames, SHA-256 f5f9caf25f01d9fd91b8bff48189a0f6049e0a7b61339d152c331c8a97318d87.
- Tracking source: v467_h264.mp4 (H.264 working copy, 412 frames verified equal; original AV1 retained).
- Coverage: pose 381/412, face 360/412 (after lock-on re-track; was 330), hands 93/412, seg 412/412.
- Lock-on: face FLAGGED 0/30 opening → backward warm-start (seed f60): face 0→30/30 opening, 330→360/412 clip; pose PASS 30/30; opening hands 0/30 genuinely not visible. Now PASS both channels. Originals kept as *.pre-lockon.
- Face peaks (TRUE frame numbers): mouthPucker 0.9986 @f82, jawOpen 0.9149 @f73, browInnerUp 0.9423 @f326, mouthSmileRight 0.8052 @f210.
- Body regions: v467_body_regions.csv + summary JSON. One oscillation burst (~2.41 Hz, peak f84–87). Buttocks/cleavage NOT VISIBLE.
- Overlay: overlays/v467_overlay.mp4 (412f, ffprobe-verified) + 5 stills.
- Full record: video467_motion_notes.json, segments.json, REPORT.md, v467_lockon_report.json.
- NOTE FOR PARENT: the shared csv_counts helper reports a detected-row index as "frame" in blendshape maxima — wrong when detection is sparse. 467's peaks were recomputed with true frame numbers (maxima467_true.json). The same bug may affect other videos' reported peak frames where face detection is sparse; 466 had no face so it is unaffected.
