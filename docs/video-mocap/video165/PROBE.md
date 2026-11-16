# Video 165 — PROBE ONLY (no full track; do not mark TRACKED)

## File facts (verified with ffprobe + sha256sum)
- File: `v165.mp4` — 1,034,488,314 B, H.264, 1280×720 (landscape), ~29.96 fps,
  8,703.915 s = 2 h 25 m 04 s, SHA-256 `7475ebca…` (full hash in parent job records).
- Share: https://www.facebook.com/share/r/1NrxzSbtDY/ , reel 1114873091443769.
- Recovered via FDown.vn public link box (highest direct MP4, 720P HD); 1080P was render-only.
- At ~30 fps this file holds roughly 261,000 frames. Full every-frame mocap was NOT run
  in this job (see recommendation below).

## What it actually is (sampled frame checks, NOT a full watch)
Sampled at t = 0, 300, 900, 1800, 3600, 5400, 7200, 8700 s (frames in `probe_frames/`).
Every sampled frame shows the same kind of content throughout the whole duration:

- A **full-length 3D-animated drama** with Vietnamese subtitles burned in, watermark
  "VTB: SUMIO" on screen, and a small round creator avatar in the top-left corner.
- Animated (rendered, not live-action) characters: a long-black-haired woman and several
  men, in dialogue scenes indoors (hotel corridor, rooms) and outdoors (garden path,
  poolside seating), plus stylised shots (overhead umbrellas, extreme eye close-up).
- Content is dialogue/drama throughout the sampled points — no fitness, posing,
  dance, or gym content appears in any sampled frame.

## Mismatch flag — read before using this file
- This video arrived in a batch of five links sent in a Bodiedbyshibbbsss (fitness
  creator) context, and its four batch-mates (163, 164, 166, 167) are short vertical
  reels. Video 165 is a 2 h 25 m landscape animated drama — it does not match that
  batch's shape or content at all.
- Two possible explanations, neither proven: (a) the reel itself reposts a full
  episode, or (b) FDown resolved the share link to a different long video than the
  reel Jay meant. **Do not present this file as "the 165 reel" without Jay confirming
  it is what he meant to send.** The original FAILED record (yt-dlp "Cannot parse
  data") is preserved below, and this file is kept on disk as recovered-but-unverified
  content, NOT as a tracked mocap video.

## Recommendation
- **Do NOT run full every-frame mocap on this file as-is.** ~261,000 frames of
  MediaPipe tracking would produce very large CSVs for animated drama dialogue,
  which is outside the body/face-reference purpose of this library, and the file's
  identity as "video 165" is itself unverified.
- If Jay confirms this long drama IS what he meant: track it **sampled, not
  every-frame** (e.g. face/pose at ~5–10 fps on dialogue segments only, or on a
  Jay-chosen segment), and label it ANIMATED-DRAMA, not a body reference.
- If Jay says it is NOT what he meant: keep the file quarantined as a
  mis-resolution, re-attempt video 165 via its reel link, and do not count 165
  as recovered.

## Original failure (preserved from FAILED.md)
- yt-dlp failed on share, canonical reel, and mobile-watch forms with
  `[facebook] 1114873091443769: Cannot parse data`. No owner/caption was returned.
- FDown recovery route: public link box only, no login, no private-video tool.

## Limits
- Probe only: sampled frames, no full track, no retarget, no cm measurements,
  no ARKit/Rokoko claims. Nothing pushed.
