import json, os, glob
base=os.path.expanduser("~/workspace/video-mocap")
fm=os.path.join(base,"face-mocap")
outdir=os.path.expanduser("~/workspace/backfill-work/reports")
idx=json.load(open(os.path.expanduser("~/workspace/mocap-library/MASTER-INDEX.json")))
notes={n["n"]: n for n in json.load(open(os.path.join(base,"motion-notes.json")))["videos"] if n.get("n") is not None}
done=[]; mism=[]
for v in idx["videos"]:
    try: num=int(v["video"])
    except: continue
    if num>130 or v.get("status")!="TRACKED": continue
    note=notes.get(num, {})
    summ=None
    for pat in [f"v{num:03d}_*summary.json", f"v{num}_*summary.json"]:
        fs=sorted(glob.glob(os.path.join(fm,pat)))
        if fs: summ=json.load(open(fs[0])); break
    pose=None
    for pat in [f"v{num}-*_pose.csv", f"v{num:02d}-*_pose.csv", f"v{num}_pose.csv", f"v{num:03d}*_pose.csv"]:
        fs=sorted(glob.glob(os.path.join(base,pat)))
        if fs:
            with open(fs[0]) as f: pose=sum(1 for _ in f)-1
            break
    if pose is None and num in (1,2,3,4,5):
        pose="present (descriptive filename, see face-mocap-index.md)"
    face_rate = summ.get("face_detect_rate") if summ else None
    pose_rate = summ.get("pose_detect_rate") if summ else None
    if face_rate is None: cls="unknown"
    elif face_rate>=0.5: cls="FULL face (>=50% sampled frames)"
    elif face_rate>0: cls="PARTIAL face (>0%, <50%)"
    else: cls="NO face frames (face not visible in sampled frames — not a missing file)"
    thin = " THIN POSE (<70% sampled detection — detector-limited, not re-run)." if (pose_rate is not None and pose_rate<0.70) else ""
    if v.get("canonical_url") and note.get("canonical") and v["canonical_url"]!=note["canonical"]:
        mism.append(num)
    md=f"""# Video {num} — backfill report (compiled 2026-11-04, corrected match by video number)

Owner: {note.get("owner","")} | Share: {note.get("share","")} | Canonical: {note.get("canonical","")}
Status: TRACKED. Duration: {note.get("duration_s","")} s, fps: {note.get("fps","")}, file: {note.get("file","")}.
{"NOTE: the master index entry for this video carries a different share/canonical link; the values above come from the original motion-notes record matched by video number, and the index mismatch is flagged for correction, not silently copied." if num in mism else ""}

## Content (from the original motion-notes record for this video number — nothing invented here)
Label: {note.get("label","")}
Caption: {note.get("caption","")}
Motion: {note.get("motion","")}

## Tracks on disk (existing, untouched by this backfill unless noted below)
- Body pose CSV: {pose} data rows (original pass, sampled every 2nd frame).
- Face / eye / lip / hands / body-params: sampled every 3rd frame (~10 fps, max 640 px wide)
  from the back-catalog pass, with a summary JSON in face-mocap/.
  Sampled frames: {summ.get("sampled_frames") if summ else "?"}, face detection rate: {face_rate},
  pose detection rate: {pose_rate}, hands rate: {summ.get("hands_any_rate") if summ else "?"}.
- Face class: {cls}.{thin}
- Face file in the sampled pass is a DERIVED table (blink, gaze, brow, jaw, pucker) — it does
  NOT contain the 478-landmark face mesh or the 52 blendshape categories. Full-frame mesh +
  blendshapes were added in this backfill ONLY for the 30 face-rich videos (face rate >=50%);
  this video {"IS" if (face_rate is not None and face_rate>=0.5) else "is NOT"} in that set.

## Honesty rules carried forward
- All values are MediaPipe-derived 2D estimates, NOT ARKit/Rokoko/face-suit, NOT cm, NOT 3D depth.
- Widths are normalised/pixel units only; circumferences are pi x width proxies, NOT tape measures.
- Jiggle figures are detrended-motion PROXIES, NOT measured tissue displacement.
- No values are filled in where a part is not visible. No tongue channel exists in these tracks;
  a tongue layer would need a tongueOut-capable tracker or hand-authored motion, never faked.
- No retarget is claimed from these CSVs; they are tracking data, not playable clips.
"""
    open(os.path.join(outdir,f"video{num:03d}_REPORT.md"),"w").write(md)
    j={"video":num,"owner":note.get("owner"),"share_url":note.get("share"),"canonical_url":note.get("canonical"),
       "label":note.get("label"),"caption":note.get("caption"),"motion":note.get("motion"),
       "duration_s":note.get("duration_s"),"fps":note.get("fps"),"file":note.get("file"),
       "pose_rows_sampled":pose,"face_sampled":summ,"face_class":cls,
       "index_link_mismatch": num in mism,
       "backfill":"compiled report 2026-11-04 from original motion-notes record matched by video number; full-frame face mesh+blendshapes added only if face-rich (>=50%)"}
    json.dump(j, open(os.path.join(outdir,f"video{num:03d}_motion_notes.json"),"w"), indent=1)
    done.append(num)
print("reports rewritten:", len(done))
print("index-link mismatches (index canonical != motion-notes canonical):", mism)
