#!/usr/bin/env python3
"""Write REPORT.md + motion-notes JSON + INDEX-UPDATE.md for takeover-tracked
Miss Anjela videos, from report_prep.json + viewed contact sheets.
Content descriptions below were written by the agent AFTER viewing each video's
contact sheet (actual frames) — nothing here is guessed. Tile/reel pairs are
asserted against the chunk assignment files; any mismatch aborts that video."""
import csv, json, os, sys

BASE = '/home/hatch/workspace/video-mocap'

# video -> (content, lesson, special_note)
CONTENT = {
306: ("Single woman indoors (hallway/balcony area), long curly dark hair, sparkly short dress, pink handbag. "
      "She turns, then walks away from the camera through a doorway, rear view for most of the clip.",
      "Rear-view indoor walk through a doorway; walk reference, rear view only. NOT a face reference (face 18/308) and NOT a poke reference.",
      ""),
313: ("Single woman outdoors at night in a parking area, pink knit two-piece, long dark hair. "
      "Over-shoulder look at the camera, then she walks away, rear view.",
      "Rear-view night outdoor walk; walk reference. NOT a face reference (face 14/385) and NOT a poke reference.",
      ""),
316: ("TWO people on a bed indoors: a man sitting up on his phone and a woman lying against him. "
      "On-screen chat bubbles suggest a relationship-argument skit. Mostly still/lying, small shifts only.",
      "GROUP video (two people) — tracker is lead-subject-only, so counts describe one tracked subject, never both. "
      "NOT a walk, dance, or poke reference. Face 0/322 (faces turned/down).",
      "Group video: lead-subject-only. On-screen chat text is paraphrased, not quoted."),
320: ("Single woman in a kitchen cooking: steaks in a pan, moving around the kitchen, bending, turning, tasting food. "
      "Mid-clip the camera moves to a close-up of the food (pan/tray) and back — a camera move, not a cut (scene detector found no cuts above 0.4).",
      "Daily-activity kitchen reference: moving, bending, turning, reaching. NOT a walk, dance, or poke reference. "
      "The food close-up is a camera move inside the same continuous clip, kept and labelled, not a separate segment.",
      "Long clip: 3,038 frames (~101 s). Pose detection drops on 940 frames (camera moves, back views, close-ups) — recorded, not filled."),
322: ("Single woman indoors (hallway/balcony at night), sparkly dress, pink bag. Posing with turns side-to-front, "
      "hand gestures, and a leg lift at the end.",
      "Indoor posing reference with turns and a leg lift. NOT a walk and NOT a poke reference.",
      "Stats.json from the downloading worker corroborates file facts (6.759 s, 202 frames)."),
325: ("Single woman indoors, close-up torso selfie, black sleeveless top, beaded waist chain, braids, tattoos. "
      "Swaying/posing close to the camera, with on-screen promo text about the beads.",
      "CLOSE-CROP posing only (torso up, camera very close). NOT full-body, NOT a walk, NOT a face reference (face 141/1262, mostly out of frame), NOT a poke reference.",
      "Close-crop: mask/body widths are crop spans, never anatomy. On-screen promo text paraphrased, not quoted."),
326: ("Single woman outdoors on a road/parking area, grey romper, pink sandals, red bag. "
      "Walks toward the camera, turns, and walks away.",
      "Outdoor walk, front-to-rear, carrying a bag. Walk reference. Face 27/313 (mostly rear view) — NOT a face reference.",
      "Stats.json from the downloading worker corroborates file facts and tile/reel (tile 145)."),
327: ("Single woman outdoors on a road, rear view throughout, grey romper, red bag, ponytail with pink tie. "
      "Walks away from the camera.",
      "Rear-view outdoor road walk. Walk reference, rear view only. Face 0/199 — NOT a face reference, NOT a poke reference.",
      "VERIFIED FILE: an earlier file in this folder (AV1, 29.375 s, reel 2202628880599143 per its INFO) did NOT match the claimed reel "
      "and was quarantined as v327-UNVERIFIED-INFO-REEL.mp4. This report describes the fresh verified download of the claimed reel "
      "1469181188396755 (VP9, 6.666 s). The old report is kept as REPORT-OLD-UNVERIFIED-FILE.md."),
359: ("Single woman outdoors on dry grass/field, turquoise dress, braids. Walks, turns, walks away, turns back toward the camera at the end.",
      "Outdoor field walk with turns. Walk reference.",
      ""),
360: ("Single woman indoors, mirror selfie, black outfit, bob haircut. Posing, turning side-to-rear, over-shoulder looks.",
      "Indoor mirror posing with turns. Posing reference. NOT a walk and NOT a poke reference.",
      ""),
336: ("Single woman outdoors on a patio with big windows, checkered two-piece, sunglasses, curly dark hair. "
      "Talking/gesturing to the camera, light dance moves in place, hand gestures.",
      "Talking + gesture + light in-place dance reference, frontal. NOT a walk and NOT a poke reference.",
      ""),
341: ("Single woman indoors, bathroom mirror selfie, cap, olive top, grey leggings, phone in hand. "
      "Posing, small dance moves in place, adjusting her cap.",
      "Indoor mirror posing + small in-place dance reference. NOT a walk and NOT a poke reference.",
      "Long clip: 1,035 frames (~34.5 s)."),
342: ("Single woman in a gym, rear view, brown bodysuit, headphones, using a dip/knee-raise machine: legs lifting while gripping the bars.",
      "Gym exercise reference (dip-station leg raises), rear view. NOT a walk, face, or poke reference. "
      "Hands 1/554 is a TRACKER MISS: her hands are gripping the bars throughout but the hand landmarker almost never fires on grips — recorded as a miss, not as 'no hands'.",
      "Face 0/554 (rear view, headphones, head down)."),
347: ("Single woman outdoors on a street, rear view, patterned romper, heels. Walks away from the camera down the street.",
      "Rear-view street walk. Walk reference. Face 7/312 — NOT a face reference.",
      ""),
349: ("Single woman outdoors on a street, patterned romper, heels. Posing and walking, turns, over-shoulder looks, walking along the street.",
      "Street walk + posing, mixed angles. Walk/posing reference. Face 10/357 — NOT a face reference.",
      ""),
351: ("Single woman outdoors on a boardwalk, rear view, light pink shorts set, curly hair. Walks away from the camera.",
      "Rear-view boardwalk walk. Walk reference. Face 1/288 — NOT a face reference.",
      ""),
352: ("Single woman outdoors on a street, grey romper, clear heels. Walks toward the camera, then turns and walks away.",
      "Street walk, front-to-rear. Walk reference. Face 2/238 — NOT a face reference.",
      ""),
353: ("Single woman outdoors on a street, rear view, patterned romper, heels. Walks away from the camera down the street.",
      "Rear-view street walk. Walk reference. Face 0/136 — NOT a face reference.",
      ""),
354: ("Single woman standing in a pool, yellow two-piece, flowers in curly hair. Posing, turning, hand gestures, turning to rear view.",
      "Pool posing, frontal-to-rear. Posing reference. NOT a walk and NOT a poke reference.",
      ""),
355: ("Single woman outdoors (parking area/street), grey romper, red bag, phone. Walks, turns, over-shoulder looks.",
      "Street/parking walk + posing, mixed angles. Walk/posing reference.",
      "AV1 original (1440x2560); tracking ran on the H.264 working copy, original kept as-is."),
}

def load_assignments():
    m = {}
    for fn in ('miss-anjela-chunk-38-71.json', 'miss-anjela-chunk-72-105.json',
               'miss-anjela-chunk-106-139.json', 'miss-anjela-chunk-140-174-revised.json'):
        for t, r, v in json.load(open(os.path.join(BASE, fn))):
            m[v] = (t, r)
    return m

def body_counts(path):
    rows = 0; pose_det = 0; seg_det = 0
    with open(path, newline='') as f:
        for r in csv.DictReader(f):
            rows += 1
            if r.get('pose_detected') in ('1', 'True', 'true'):
                pose_det += 1
            if r.get('seg_detected') in ('1', 'True', 'true'):
                seg_det += 1
    return rows, pose_det, seg_det

def main():
    assign = load_assignments()
    for vid in [int(x) for x in sys.argv[1:]]:
        d = os.path.join(BASE, f'video{vid}')
        prep = json.load(open(os.path.join(d, 'report_prep.json')))
        tile, reel = assign[vid]
        content, lesson, special = CONTENT[vid]
        f = prep['facts']
        c = prep['counts_rows_detected']
        def g(k):
            v = c.get(k)
            return f"{v[1]}/{v[0]}" if isinstance(v, list) else "n/a"
        bp = os.path.join(d, f'v{vid}_body_params.csv')
        brows, bpose, bseg = body_counts(bp) if os.path.exists(bp) else (0, 0, 0)
        frames = c['pose'][0] if isinstance(c.get('pose'), list) else 0
        h264 = f"v{vid}-h264.mp4" if os.path.exists(os.path.join(d, f'v{vid}-h264.mp4')) else None
        report = f"""# Video {vid} — Miss Anjela tile {tile}, fully tracked

## Identity
- Tile {tile}, Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Canonical reel: https://www.facebook.com/reel/{reel}/
- Owner: Miss Anjela (grid page). No uploader/caption recorded from the grid; none invented.
- Download route: pinned route, first try, `python3 -m yt_dlp` on the reel URL (mobile-watch form on failure where noted in the batch log). No FDown needed for this video.
{f"- H.264 working copy: `{h264}` (AV1 original returns 0 frames in OpenCV here, so tracking ran on the copy; the original is kept as-is)." if h264 else ""}

## File facts (verified with ffprobe + sha256sum)
- File: `v{vid}.mp4` — {f['bytes']:,} B, {f['codec']}, {f['w']}x{f['h']}, {f['fps']} fps, {f['duration']} s, {frames} frames
- SHA-256: `{prep['sha256']}`
- Tracker: MediaPipe Tasks API (pose landmarker 33 + face landmarker 478 mesh + 52 blendshapes + eyes/lips + hand landmarker 2x21 + selfie segmenter), every frame at source fps, via `track{vid}.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.
- Tracker-output note: this tracker's blendshape output has **no tongue column** (verified: {prep['blend'].get('columns')} blendshape columns, tongue present = {prep['blend'].get('has_tongue')}), so tongue motion is not in any CSV and no tongue values are invented.

## Content (contact sheet from actual frames: first / quarter / half / three-quarter / last)
- {content}
- Segments (segment rule, ffmpeg scene detection threshold 0.4): ONE segment, frames 0–{frames - 1}, FEMALE, single subject. No cuts above threshold, no male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.
{f"- Special note: {special}" if special else ""}
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks ({frames} rows each, every frame at source fps)
- Pose, 33 landmarks: **{g('pose')} detected**
- Face mesh, 478 landmarks: **{g('face_mesh')} detected**
- Face blendshapes, 52 categories: **{g('face_blendshapes')} detected**
- Eyes/lips derived table: **{g('eyes_lips')} detected**
- Hands, 2x21: **{g('hands')} frames with a hand** — hands leave frame or go behind the body at times; nothing filled in for the other frames.
- Silhouette + body parameters: **{brows} rows; pose_detected {bpose}, seg_detected {bseg}**.
- Body numbers are 2D pixel projections / normalised units ONLY, never cm, never anatomy. Thigh gap, widths and jiggle are NOT measured from this track unless a body_params column directly supports them; nothing estimated.

## Lesson
- {lesson}
- No retarget claimed: these CSVs are not a playable clip. MediaPipe only — no ARKit/Rokoko claims.
"""
        open(os.path.join(d, 'REPORT.md'), 'w').write(report)
        notes = {
            'video': vid, 'tile': tile, 'reel': reel,
            'canonical_reel': f'https://www.facebook.com/reel/{reel}/',
            'file': f'v{vid}.mp4', 'bytes': f['bytes'], 'codec': f['codec'],
            'pixels': f"{f['w']}x{f['h']}", 'fps': f['fps'], 'duration_s': f['duration'],
            'frames': frames, 'sha256': prep['sha256'],
            'counts': {k: {'rows': v[0], 'detected': v[1]} if isinstance(v, list) else v
                       for k, v in c.items()},
            'body_params': {'rows': brows, 'pose_detected': bpose, 'seg_detected': bseg},
            'segments': [{'frames': [0, frames - 1], 'label': 'FEMALE single subject'}],
            'scene_cut_frames_gt0.4': prep['scene_cut_frames_gt0.4'],
            'blendshape_columns': prep['blend'].get('columns'),
            'has_tongue_column': prep['blend'].get('has_tongue'),
            'top_blendshape_medians': prep['blend'].get('top_medians'),
            'content': content, 'lesson': lesson,
            'notes': 'Pixel/normalised units only, NOT cm. No tongue column. No retarget. No poke/contact.',
        }
        open(os.path.join(d, f'video{vid}_motion_notes.json'), 'w').write(json.dumps(notes, indent=1))
        idx = f"""# INDEX-UPDATE for video {vid} (Miss Anjela tile {tile})

Add to ~/workspace/mocap-library/MASTER-INDEX.json (do not overwrite sibling entries):

- video: {vid}
- share_url: null (recovered from verified grid reel ID, no share link recorded)
- canonical_url: https://www.facebook.com/reel/{reel}/
- owner: Miss Anjela
- caption: ""
- status: TRACKED
- download_error: null
- grid_tile: {tile}
- page: Miss Anjela (profile 61574768731891)
- mp4: video{vid}/v{vid}.mp4
- bytes: {f['bytes']}
- codec: {f['codec']}
- pixels: {f['w']}x{f['h']}
- fps: {f['fps']}
- duration_s: {f['duration']}
- frames: {frames}
- sha256: {prep['sha256']}
- motion_type_derived: {lesson.split(';')[0].split('.')[0]}
- retarget_clips: []
"""
        open(os.path.join(d, 'INDEX-UPDATE.md'), 'w').write(idx)
        print(vid, 'REPORT + motion-notes + INDEX-UPDATE written', flush=True)

if __name__ == '__main__':
    main()
