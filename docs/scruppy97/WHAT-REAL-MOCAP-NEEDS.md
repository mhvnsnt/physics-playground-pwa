# What true video mocap needs for Scruppy97 — and what stills can never give

## The one-sentence rule

Stills alone cannot become mocap. A still has one frame; mocap needs frames over
time. No re-labelling, upscaling, or frame-blending of these 10 JPEGs turns them
into a track, and this job claims none of that.

## Exact link kind Jay should send

One real moving-video link, sent by Jay, for each motion form wanted:

- A Facebook share link (`facebook.com/share/r/...`) or a Facebook reel link
  (`facebook.com/reel/<id>`), OR a TikTok link, OR a direct link to a public
  video page — the same kinds of links Jay already sends for other videos.
- NOT a still image, NOT a screenshot, NOT a file named `.gif` that is actually
  a JPEG, NOT a link to a stills gallery, NOT a leaked-content aggregation page.
- One link per motion form is better than one long compilation: (a) front bounce
  / direct-camera clip, (b) back-view bounce clip, (c) lean-and-return clip if
  it is a separate clip. Group compilations get split per the segment rule
  (cuts = separate mocaps, labelled), so a compilation costs extra splitting work.

## What the video itself must show (so the track is usable)

- Actually moving video, at least ~5 seconds per motion form, one subject.
- Front form: face visible, head-and-shoulders or torso in frame, camera fixed
  or slow — so face blendshapes, blink timing, and head bob can be tracked.
- Back form: full torso + hips in frame, camera fixed, subject facing away —
  so hip sway/bounce cycle, spine arch, and weight shift can be tracked.
  A rear close-up that crops the legs cannot give leg motion; that stays owed.
- Well-lit, frontal or rear (not extreme side), no heavy filter that breaks
  the face detector (the masked extreme close-up pattern in video 214 gave
  face 0/334 — that is the failure mode to avoid).

## Pipeline once the link arrives (standard, already proven on other videos)

1. Duplicate-check: share code AND reel ID against the master index and all
   claim files — Jay re-sends often, and a re-send is tracked once.
2. Pinned route: yt-dlp first; "Cannot parse data" on all forms = FAILED with
   reel ID + exact error, then the authorised FDown browser route — never a
   private-video route, never a paywall/sign-in bypass, never a guessed URL.
3. Verify: ffprobe (real pixels, real fps, real frame count — labels are not
   trusted), H.264 working copy if the original is AV1 (OpenCV reads 0 AV1 frames).
4. Track, full deeper set: body pose, face blendshapes, eyes, lips, hands,
   body parameters, jiggle proxies — with not-visible recorded, never invented,
   and no tongue column invented (tongue stays authored until a tracker model
   that outputs it is verified).
5. Report + motion notes + CSVs in a new video folder, then retarget: Adri
   first, original Kiriko second — the same order as the authored sequence.

## What Jay gets back from stills alone (this job, already staged here)

- STUDY.md: per-still system-level study.
- MEME-MOTION.md: meme-motion definition + tracker-channel map.
- AUTHORED-SEQUENCE.md/.json: labelled authored pose flow, 5.0 s loop.
- MAPPING-ADRI-KIRIKO.md: exact face controls per model + gaps.
- This file: the exact next step.

Nothing in this folder is video mocap, and nothing here should be quoted as if
it were. When the real link arrives, the authored sequence is replaced by
measured values beat by beat, and the replacement is logged as such.
