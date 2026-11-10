# EVIDENCE HUNT — Angel Fernandez profile / 3/4 face evidence (2026-11-09)

**Owner order (2026-11-09 ~20:29 CST):** "Google them and also u have fer page judge get them urself" —
source her profile / 3/4 photos from her own public pages instead of asking the owner to send them,
judge them with the stack's own instruments, and only then re-fit (v4).

**Verdict: NO QUALIFYING FRAME FOUND. Fit v4 NOT run — running it on this material would add
frontal-class or unsolvable evidence and cannot move the 3/4 gate.** This is a measured dead end
with one precisely-specified unlock (§3), not a shrug.

The gate this hunt serves (from PR #151 / COMPOSITE.md): the v3 fit's 3/4 gate is 3.99% because the
entire held evidence set contains exactly ONE 3/4 face frame (482_f003, own identity-solve residual
4.00 mm). A new frame moves the gate only if it is a true 3/4/profile view (|yaw| ≥ 35°) whose
identity solve is meaningfully better than 4.00 mm. Held frontal solves: 2.42 mm (f0002),
1.78 mm (f0004).

## 1. Sources searched (all hers, all public, reference-class rule held)

Only content she published herself on her own pages. Leak aggregators were identified in search
results (seracchi.com, simpcity mirrors, rmfscrubs.x-shops.com, karan.ashikagroup.com) and were
**never opened or acquired from** — excluded by the standing reference-class rule.

| Source | Route | Yield |
|---|---|---|
| Instagram @angelferrnandezz (5,300,883 followers, verified, 385 posts) | instagram-cli (linked account) + hatch-zeitgeist thumbnails | 69 posts enumerated (2 pages), 66 poster thumbnails screened on contact sheets |
| Instagram @sixsevenbabe (her 2nd account, ~390K) | instagram-cli + zeitgeist | 40 posts (all reels), thumbnails screened |
| Instagram @the67latina (her 3rd account, ~251K) | instagram-cli | 1 post visible via the connector |
| Threads @angelferrnandezz | web search + zeitgeist | Her 2024-12-24 rotating showcase post (front/side/back) found; poster frame only |
| Facebook "AngelFerrnandezz" | facebook-cli | **403 "Profile Not Accessible"** — the connector reads friends only; she is not a friend on the linked account. Documented, not retried. |
| TikTok @sixsevenbabe / @angelferrnandezz0 | web search | Accounts exist (streamrecorder trackers); same poster-only wall as Instagram for bytes |
| YouTube | web search | Her own channel @angelferrnandezzz has **0 public videos**; all "biography" videos are third-party compilations — excluded as sources |
| Owner-held screenshots (5 Google-Images grabs of her TikTok/Threads/X/Facebook posts) | local files | Re-judged as evidence (§2, mirror shot) |

## 2. Candidates judged (MediaPipe Face Landmarker 1.1.0 + the repo's vendored GNM solver, stock settings)

Full table: `judge.json` beside this report. Headlines:

- **The one true profile still** — tile 1 of her carousel /p/DdblTz8oG1C/ (side view, chin up):
  the Face Landmarker detects **no face** on the full thumbnail, the tight tile, flipped, rotated,
  or 2×-upscaled (4 variants). No landmarks → no identity solve exists. Face is also small in frame
  with hair across the cheek/jaw line.
- **Her Threads rotating showcase (2024-12-24)** provably contains true profile frames (the post's
  own summary lists front pose → side profile → back view) — but only its frontal poster frame is
  reachable; the video bytes are blocked (§3).
- **Mirror look-back photo** (her Facebook Coca-Cola shot, owner-held): detected, yaw **+9.0°** —
  frontal class, not 3/4; afro occludes both jaw contours; solve 2.97 mm frontal-class. No depth gain.
- **Beauty close-up poster** (reel DAOh46CJU5e): yaw +3.8° (roll −32.5° is the drama, not yaw);
  solve **11.42 mm** (braids across the face + beauty-filter smoothing; coefficient saturated). Unusable.
- **Talking-head poster** (reel DfaMFhRzcw4, same setting family as held video 457): yaw +1.8°,
  solve **5.80 mm** — worse than the held frontals. Adds nothing.
- **Mild-3/4 talking poster** (reel DfYjWggTBZN): no face detected on the poster frame at all.
- **66 thumbnails screened** across her accounts: overwhelmingly full-body frontal height-comparison
  content, faces 20–60 px. Nothing else at 3/4/profile at usable size. Two identity exclusions:
  /p/DcZfpAAicIY/ (Na'vi face paint) is a **different woman** (the excluded video-61 person), and one
  afro-wig costume thumbnail is another performer.

## 3. The unlock — video bytes (exact browser-lane spec)

Every non-browser route returns metadata + poster thumbnails only, verified 2026-11-09 by two
independent lanes: instagram-cli (`social_posts_v1` has no media-URL field), hatch-zeitgeist
(`media: null`), social.search (`media: null`), yt-dlp latest (Instagram: "empty media response"
logged-out; Threads URL unsupported).

**A live-browser lane in the logged-in Muse browser can close this in one pass:** open each reel
below, play it, capture the .mp4 CDN URL the page plays, download, and hand the files to this
workdir (`~/workspace/_angel-evidence-20261109/vids/`). Priority targets:

1. **Threads DD-1Tr5phuT** (https://www.threads.com/@angelferrnandezz/post/DD-1Tr5phuT) — rotating
   showcase; contains true profile frames by construction.
2. **IG reel DfYjWggTBZN** (mild-3/4 talking head) and **DfipZHqJmmZ** (66 s talking video — the
   longest; head turns across a minute of footage are the richest 3/4 source).
3. **IG reel DeX7bCZpz64** (30.6 s).

The moment any of these files lands, the staged pipeline runs unchanged: MediaPipe-track every
frame → keep |yaw| 35–90° frames → per-frame identity solve (fit_multiview_v3, stock solver) →
any frame solving meaningfully under 4.00 mm enters fit v4 → re-gate front (must stay ≤ 1.97%)
and 3/4 (target: beat 3.79%) on the PR #131/#151 matched cameras → params v4 + GATE-REPORT-V4 +
updated composite sheets → PR → merge → readback.

## 4. Standing conclusion for the fit line

The 3/4 evidence ceiling is confirmed from the public side as well as the held side: her public
posting pattern is frontal full-body content; the only true-profile still on her own pages is
below the landmarker envelope, and the profile-bearing videos sit behind the logged-in browser
wall. **482_f003 remains the only 3/4 face frame in existence for this fit until the §3 browser
pass runs.** No fit-v4 numbers are claimed, because none were honestly producible.
