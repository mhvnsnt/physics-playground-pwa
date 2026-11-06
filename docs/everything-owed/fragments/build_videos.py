#!/usr/bin/env python3
"""Build ~/workspace/everything-owed/fragments/videos.json (read-only sweep)."""
import json, re

IDX = '/home/hatch/workspace/mocap-library/MASTER-INDEX.json'
OUT = '/home/hatch/workspace/everything-owed/fragments/videos.json'
VM = '/home/hatch/workspace/video-mocap'
WS = '/home/hatch/workspace'

idx = json.load(open(IDX))
entries = []

def add(id_, title, video_number, owner, reel_id, share_url, status, error,
        sources, next_step, owner_job="UNOWNED", needs_jay=False):
    entries.append({
        "id": id_, "category": "video", "title": title,
        "video_number": video_number, "owner": owner or "",
        "reel_id": reel_id or "", "share_url": share_url or "",
        "status": status, "error": error or "",
        "sources": sources, "next_step": next_step,
        "owner_job": owner_job, "needs_jay": needs_jay,
    })

def reel_from_url(u):
    if not u: return ""
    m = re.search(r'reel/(\d+)', u)
    if m: return m.group(1)
    m = re.search(r'/videos/(\d+)', u)
    if m: return m.group(1)
    m = re.search(r'viewkey=([A-Za-z0-9]+)', u)
    if m: return m.group(1)
    m = re.search(r'status/(\d+)', u)
    if m: return m.group(1)
    return ""

# ---- share URLs known from FAILED.md where the index has none ----
SHARE_FILL = {
    155: "https://www.facebook.com/share/v/19xjrmudgC/",
    165: "https://www.facebook.com/share/r/1NrxzSbtDY/",
    167: "https://www.facebook.com/share/r/1FJHvdGFpQ/",
    212: "https://www.facebook.com/share/r/1EKk9b4umf/",
    390: "https://www.facebook.com/share/1ENTXfvNn6/",
    391: "https://www.facebook.com/reel/26826713750359432/?mibextid=9drbnH&s=yWDuG2&fs=e",
}

# ---- A. All 143 FAILED entries in MASTER-INDEX.json ----
fails = [v for v in idx['videos'] if v.get('status') == 'FAILED']
for v in fails:
    n = v.get('video')  # None for Anjela tile 152
    owner = v.get('owner') or ""
    err = (v.get('download_error') or "").strip()
    share = v.get('share_url') or SHARE_FILL.get(n, "")
    canon = v.get('canonical_url') or ""
    reel = reel_from_url(canon)
    srcs = [f"{WS}/mocap-library/MASTER-INDEX.json"]
    if isinstance(n, int):
        srcs.append(f"{VM}/video{n}/FAILED.md")
    if n == 44:
        reel = "3269914576536422"  # from error string; index canonical_url is a shared placeholder
        add("video-044", "Video 44 — FAILED, FDown says private; user-upload candidate proven to be video 173's file, not 44",
            44, "PRTY DEPT.", reel, share, "FAILED_PRIVATE_FDOWN",
            "yt-dlp: [facebook] 3269914576536422: Cannot parse data. FDown browser route flags the reel as private. "
            "User-upload candidate (SHA 25d35c55...) proven byte-identical to video 173's FDown file, NOT video 44. "
            "Private-video tool never used. Index canonical_url 2146447042923797 is a shared placeholder (41 entries share it).",
            srcs + [f"{WS}/video-downloader/FB-DOWNLOADER-LOG.md"],
            "jay-decision-private-route", needs_jay=True)
        continue
    if n == 165:
        add("video-165", "Video 165 — index FAILED but FDown file on disk UNVERIFIED (2h25m animated drama, identity unconfirmed)",
            165, "", reel, share, "FAILED_INDEX_BUT_FILE_ON_DISK_UNVERIFIED",
            "yt-dlp: [facebook] 1114873091443769: Cannot parse data. FDown-recovered v165.mp4 (1,034,488,314 B, 2h25m04s, "
            "H.264 1280x720) is a Vietnamese-subtitled 3D-animated drama (watermark VTB: SUMIO), sampled frames only — "
            "does not match its Bodiedbyshibbbsss batch-mates (short vertical reels). Do NOT present as the 165 reel "
            "without Jay confirming it is what he meant; do NOT run full every-frame mocap as-is.",
            srcs + [f"{VM}/video165/PROBE.md"],
            "jay-confirm-identity", needs_jay=True)
        continue
    if n == 167:
        add("video-167", "Video 167 — FAILED, Cannot parse data (share+reel+mobile)",
            167, "", reel, share, "FAILED",
            "yt-dlp: [facebook] 1178595101325712: Cannot parse data (all three forms). "
            "FDown 720p attempts outcome unknown (per parent brief; not in FAILED.md). Not video 44.",
            srcs, "fdown-browser-360p-or-jay-takeover")
        continue
    if n == 390:
        add("video-390", "Video 390 — FAILED, share resolves to Melanin Beauties profile page, no reel ID",
            390, "Melanin Beauties", "", share, "FAILED_NO_REEL_ID",
            "ERROR: Unsupported URL: https://www.facebook.com/people/Melanin-Beauties/61557026456870/ — "
            "yt-dlp cannot download a profile page; no specific reel/post ID recoverable unauthenticated.",
            srcs, "live-browser-pass-to-identify-shared-post-or-jay-sends-direct-reel")
        continue
    if n == 391:
        add("video-391", "Video 391 — FAILED, Cannot parse data; FDown also says private (per parent brief)",
            391, "", reel, share, "FAILED",
            "[facebook] 26826713750359432: Cannot parse data (reel + mobile-watch + full URL). "
            "Parent brief: FDown also says private.",
            srcs, "fdown-browser-queue")
        continue
    if n in (392, 393, 394, 395, 396):
        add(f"video-{n}", f"Video {n} — Acts-25 lane 5 (winking) FAILED, Pornhub provider block",
            n, owner, reel, f"https://www.pornhub.com/view_video.php?viewkey={reel}",
            "FAILED_PORNHUB_BLOCK", err,
            srcs + [f"{WS}/acts-25-work/ACTS25-STUDY.md",
                    f"{WS}/acts-25-work/lane5-winking_FDOWN-LIST.md",
                    f"{WS}/acts-25-work/lane5-winking_INDEX-UPDATE.md"],
            "live-browser-download-pornhub-viewkey")
        continue
    if n == 430:
        add("video-430", "Video 430 — Acts-25 lane 4 (gaping) FAILED; replacement viewkey 69898be39a045 also failed; next candidate 6805b241ab3bf unvetted",
            430, owner, reel, f"https://www.pornhub.com/view_video.php?viewkey={reel}",
            "FAILED_PORNHUB_BLOCK", err + " Replacement 69898be39a045: No video formats found / HTTP 474. "
            "Candidate 6a29ff546a611 probed dead (redirection/login). Candidate 6805b241ab3bf probe hit PhantomJS-not-found, unvetted.",
            srcs + [f"{WS}/acts-25-work/ACTS25-STUDY.md",
                    f"{WS}/acts-25-work/lane4-gaping_INDEX-UPDATE.md"],
            "live-browser-pass-replacement-gaping-clip")
        continue
    if n is None:
        add("video-anjela-tile152", "Miss Anjela grid tile 152 — FAILED, unnumbered (number 333 belongs to a different reel)",
            None, "Miss Anjela", reel, "", "FAILED_UNNUMBERED",
            "[facebook] 955226590476760: Cannot parse data (reel + mobile-watch). "
            "File under video333 is hash-proven to be reel 1468037598494392 (Calypsodreamsss), not tile 152.",
            srcs + [f"{VM}/miss-anjela-38-174-batch-summary.md"],
            "fdown-browser-queue")
        continue
    # generic index FAILED (mostly Miss Anjela + 155/212)
    tile = v.get('grid_tile')
    title = f"Video {n} — FAILED, Cannot parse data"
    if tile is not None:
        title += f" (Miss Anjela grid tile {tile})"
    add(f"video-{n:03d}", title, n, owner, reel, share, "FAILED", err,
        srcs + ([f"{VM}/miss-anjela-38-174-batch-summary.md"] if owner == "Miss Anjela" else []),
        "fdown-browser-queue")

# ---- B. Batch15 duplicate-number FAILEDs (same reels as recovered 362/363/365/367/371/375) ----
BATCH15_DUP = [
    (376, "1633995028468906", "https://www.facebook.com/share/r/14sn4whtRVP/", 362),
    (377, "915484651531130", "https://www.facebook.com/share/r/1JCPbsn782/", 363),
    (379, "127354398202548", "https://www.facebook.com/share/v/14vnLatrUf2/", 365),
    (381, "1605145504690598", "https://www.facebook.com/share/r/1ETRcTJCHA/", 367),
    (385, "961645320106160", "https://www.facebook.com/share/r/1EjGa16P4Q/", 371),
    (389, "1800611914686298", "https://www.facebook.com/reel/1800611914686298", 375),
]
for n, reel, share, orig in BATCH15_DUP:
    add(f"video-{n}", f"Video {n} — FAILED but DUPLICATE number: same reel {reel} already recovered + tracked as video {orig} (FDown browser)",
        n, "", reel, share, "FAILED_DUPLICATE_OF_RECOVERED",
        f"[facebook] {reel}: Cannot parse data (all forms). Batch15 re-sent the 361-375 link set under new numbers 376-389; "
        f"the reel was recovered via FDown and is tracked as video {orig}. No download is owed for this number.",
        [f"{VM}/video{n}/FAILED.md", f"{VM}/batch15/FDOWN-LIST.md",
         f"{VM}/video{orig}/RECOVERED.md", f"{WS}/video-downloader/FB-DOWNLOADER-LOG.md"],
        "parent-decision-duplicate-numbers")

# ---- C. Newest failures 458/460/461/463 (not in index) ----
add("video-458", "Video 458 — FAILED, Cannot parse data (share+reel+mobile)",
    458, "", "2160721151498542", "https://www.facebook.com/share/r/19dceSqwaQ/", "FAILED",
    "[facebook] 2160721151498542: Cannot parse data (all three forms).",
    [f"{VM}/video458/FAILED.md", f"{VM}/batch-2026-11-05-7fb/INDEX-UPDATE.md"], "fdown-browser-queue")
add("video-460", "Video 460 — FAILED, Cannot parse data / connection errors",
    460, "", "1151587437405513", "https://www.facebook.com/share/r/1Myjh6RqkS/", "FAILED",
    "share: Cannot parse data; reel: Remote end closed connection without response; m.facebook: IncompleteRead (111489 bytes read).",
    [f"{VM}/video460/FAILED.md", f"{VM}/batch-2026-11-05-7fb/INDEX-UPDATE.md"], "fdown-browser-queue")
add("video-461", "Video 461 — FAILED, Cannot parse data (share+reel+mobile)",
    461, "", "1709689324159984", "https://www.facebook.com/reel/1709689324159984?mibextid=9drbnH&s=yWDuG2&fs=e", "FAILED",
    "[facebook] 1709689324159984: Cannot parse data (all three forms). Sent as a reel link, not a share link.",
    [f"{VM}/video461/FAILED.md", f"{VM}/batch-4-links-20261105/INDEX-UPDATE.md"], "fdown-browser-queue")
add("video-463", "Video 463 — FAILED, X post by bedras, api.x.com hangs (guest-token timeout)",
    463, "bedras", "2118032735096787387", "https://x.com/bedras/status/2118032735096787387", "FAILED_X_API_TIMEOUT",
    "yt-dlp: guest token download timed out (api.x.com hangs from this VM). gallery-dl: api.x.com read timed out, KeyError 'guest_token'. "
    "No sign-in, no cookies, no bypass used.",
    [f"{VM}/video463/FAILED.md", f"{VM}/batch-4-links-20261105/INDEX-UPDATE.md"], "live-browser-pass-on-x-post")

# ---- D. Video 398 (Acts-25 lane 2, not in index) ----
add("video-398", "Video 398 — Acts-25 lane 2 (oral) owed; MilaMuse beach oral 590 s, CLI loops v1-v4 exhausted, 154 MB partial retained",
    398, "MilaMuse", "696621e464761", "https://www.pornhub.com/view_video.php?viewkey=696621e464761",
    "FAILED_PORNHUB_BLOCK_PARTIAL_RETAINED",
    "HTTP 474 / redirection / 'No video formats found' / 'Unable to extract title' (alternating). Partial v398.mp4.part 154 MB (frag 68/148) retained. "
    "One 240p download and three full HLS downloads succeeded earlier, so the block is intermittent, not a paywall.",
    [f"{VM}/video398/CLAIM.txt", f"{WS}/acts-25-work/ACTS25-STUDY.md",
     f"{WS}/acts-25-work/lane2-oral_INDEX-UPDATE.md", f"{WS}/acts-25-work/lane2_retry4.log"],
    "live-browser-download-pornhub-viewkey-or-jay-sends-link")

# ---- E. Lane-4 window follow-ups + 407 full-file decision ----
add("video-429-window", "Video 429 — window-tracked only (f10800-13002); frames 0-10799 NOT TRACKED, owed as follow-up (file on disk)",
    429, "alexbreecooper", "6655b74aa52b0", "https://www.pornhub.com/view_video.php?viewkey=6655b74aa52b0",
    "TRACKED_WINDOW_FOLLOWUP_OWED",
    "Prep/toy-handling frames 0-10799 untracked. No download needed — v429.mp4 on disk.",
    [f"{WS}/acts-25-work/ACTS25-STUDY.md", f"{VM}/video429/REPORT.md"], "retrack-remaining-frames-from-disk-mp4")
add("video-431-window", "Video 431 — window-tracked only (f450-3600); frames 0-449 and 3601-16884 NOT TRACKED, owed as follow-up (file on disk)",
    431, "apocalypsex369", "6529cffdd2a65", "https://www.pornhub.com/view_video.php?viewkey=6529cffdd2a65",
    "TRACKED_WINDOW_FOLLOWUP_OWED",
    "Frames 0-449 and 3601-16884 untracked. No download needed — v431.mp4 on disk.",
    [f"{WS}/acts-25-work/ACTS25-STUDY.md", f"{VM}/video431/REPORT.md"], "retrack-remaining-frames-from-disk-mp4")
add("video-432-window", "Video 432 — window-tracked only (f450-3600); frames 0-449 and 3601-18654 NOT TRACKED, owed as follow-up (file on disk)",
    432, "NowFaceBaby", "65c3a36c60f52", "https://www.pornhub.com/view_video.php?viewkey=65c3a36c60f52",
    "TRACKED_WINDOW_FOLLOWUP_OWED",
    "Frames 0-449 and 3601-18654 untracked (incl. floor kneeling sequence from ~t=300 s). "
    "No wide-hold episode visible in-window; free hold display, if any, lies in the untracked remainder. No download needed — v432.mp4 on disk.",
    [f"{WS}/acts-25-work/ACTS25-STUDY.md", f"{VM}/video432/REPORT.md"], "retrack-remaining-frames-from-disk-mp4")
add("video-407-full", "Video 407 — excerpt-tracked only (60 s @127.4 s); full v407.mp4 ABSENT, byte-identical copy exists as v433.mp4",
    407, "", "6625b094ec412", "https://www.pornhub.com/view_video.php?viewkey=6625b094ec412",
    "TRACKED_EXCERPT_FULL_FILE_MISSING",
    "v433.mp4 is byte-identical to the v2 407 source (SHA-256 923de6935924709cbdf190e91160d3b3cddc9b0f8386d083404a85d76dd6bce2, "
    "64,202,052 B, 637 s). Only v407-excerpt.mp4 survives. Recovery from the v433 copy is a parent decision — not taken, no re-download done.",
    [f"{WS}/stars-research/STARS-V2-EXPANDED-INDEX-UPDATE.md", f"{WS}/stars-research/CLIPS-V2-LANES.md"],
    "parent-decision-copy-v433-to-v407")

# ---- F. Acts-25 lanes 1 + 3 (no clips sourced) ----
add("acts25-lane1-5clips", "Acts-25 lane 1 (dildo insertion, solo) — 0 of 5 tracked; no verifiable free public links found, no numbers assigned",
    None, "", "", "", "OWED_NO_SOURCE_LINK",
    "Source-blocked, not tracker-blocked. Searches returned only review/aggregator/leak pages (rejected); Pornhub search not supported by "
    "installed yt-dlp (no pornhubsearch scheme); ManyVids/Clips4Sale free previews are browse-only; no Jay-sent link supplied. "
    "Big-toy shapes (Flint, Ika, Chance, Stan, Tempestt, Orochi, Nøkken + knotted/horse/tentacle/oversized/inflatable) belong inside the 5.",
    [f"{WS}/acts-25-work/ACTS25-STUDY.md", f"{WS}/acts-25-work/lane1-dildo_INDEX-UPDATE.md"],
    "jay-send-links-or-live-browser-pornhub-pass", needs_jay=True)
for n in (402, 403, 404, 405, 406):
    add(f"acts25-lane3-{n}", f"Acts-25 lane 3 (anal extreme insertion) — video {n} reserved, no clip sourced (0 of 5 tracked)",
        n, "", "", "", "RESERVED_NO_CLIP_SOURCED",
        "Reservation only (CLAIM.txt). No verifiable free public link found; Pornhub listing probe hit login/redirect (HTTP 410) from this VM; "
        "no Jay-sent link supplied. Number must be kept on arrival.",
        [f"{VM}/video{n}/CLAIM.txt", f"{WS}/acts-25-work/ACTS25-STUDY.md",
         f"{WS}/acts-25-work/lane3-anal-extreme_INDEX-UPDATE.md", f"{WS}/acts-25-work/lane3-FDOWN-LIST.md"],
        "jay-send-links-or-live-browser-pornhub-pass", needs_jay=True)

# ---- G. Stars v2 owed lanes (Part C consolidated list) ----
STARS_VERTICAL = [
    ("stars-a1-backgrounds", "Stars v2 §A1 backgrounds/motions — OWED, one clip per background per act, face visible (no clip on disk for any listed performer)",
     "Ebony: Moriah Mills, Ebony Mystique, Skyy Black, Luna Lark; Latina: Angelina Castro, Marica Hase, Vannessa; Asian: Maria Nagai, Asa Akira, Sakura Man; "
     "Indian: Priya Rai, Sunny Leone, Anri Okita; White: Mandi May, Anri Okita, Maria Nagai, Aria Giovanni; Biracial: Layla Love; Asian-Pacific: Serebi Ryohka, Asa Akira."),
    ("stars-a2-gaping", "Stars v2 §A2 gaping — OWED remaining: held-gap WITH release on camera; pulse gaping; vaginal gaping; oral gaping; same-subject repeat take",
     "407/428/429/431/432 tracked do not cover these. Performer-first: Candela X, Ellen Betsy, Claudia Adams (by public lists, not yet collected)."),
    ("stars-a3-squirting", "Stars v2 §A3 squirting — OWED: 3-2 face+spasm pairing; 3-3 multiple squirts one take; 3-4 paired; 3-5 squirting+ahegao; build-up peak AND post-peak in frame, no cut at peak; repeat take",
     "408 excerpt (3-1) has face 5/1711, so no face pairing is tracked. Performer-first: Mia Malkova, Riley Reid, Adriana Chechik, Lexi Belle, Abella Danger, Gina Valentina."),
    ("stars-a4-watersports", "Stars v2 §A4 watersports/urine drinking — OWED: 4-1 solo full clip face layer; 4-2 partner full clip face layer; 4-4 watersports+cum swapping continuous chain, face visible; 4-5 pissing play with named sub-variant",
     "409 excerpt (4-3) tracked only. No performer claimed for any of these by a collected clip."),
    ("stars-a5a-gagging", "Stars v2 §A5A gagging/deepthroat — OWED, one clip with usable face layer for the full act (jaw-open plateau + gag-response timing + head/neck pitch)",
     "434 segment proves the rhythm lane only (jawOpen max 0.246). Performer-first: Candela X."),
    ("stars-a5b-vomiting", "Stars v2 §A5B vomiting/emetophilia — OWED, NO confirmed performer",
     "Shock-video names (Latifa, Raquel, Leslie, Mary Castro) and horror art-film names (Regan Fox, Filthina Pig / LucyFur Dahmer) are NOT accepted as performers. "
     "Needs one verifiable clip from a public source with the name attached to a person on camera."),
    ("stars-a6-gangbang", "Stars v2 §A6 gangbang — OWED, one clip with usable face layer (face-forward through a position change; lead + 3+ partners)",
     "No gangbang clip tracked. Performer-first: Aria Giovanni, Adriana Chechik, Mia Malkova, Riley Reid, Abella Danger, Gina Valentina, Lexi Belle."),
    ("stars-a7-dp", "Stars v2 §A7 DP — OWED, one clip with usable face layer and two-rhythm timing (lead + one partner, separate tracks)",
     "Performer-first: Adriana Chechik, Candela X (by public lists, not yet collected)."),
    ("stars-a8-dap", "Stars v2 §A8 DAP — OWED, no clip on disk; one clip with two-anal-rhythm timing (lead + two anal partner tracks, separate)",
     "Performer-first: Adriana Chechik (2014 film Gangbang Me — DAP reference by public lists, not yet collected)."),
    ("stars-a9-triple-pen", "Stars v2 §A9 triple penetration — OWED, no clip on disk; one clip with three-rhythm timing (lead + three partner tracks, separate, segment-split per position change)",
     "No performer claimed."),
    ("stars-a10-triple-anal", "Stars v2 §A10 triple anal — OWED, performer UNCONFIRMED (Candela X entry WEAK, not trusted; Adriana Chechik stronger list-level candidate, still OWED)",
     "Needs one verifiable clip from a public source with the name attached to a person on camera. A list-level candidate does NOT convert the lane to TRACKED."),
    ("stars-a11-big-toys", "Stars v2 §A11 big toys — OWED, one clip per shape class (Knot, Bulge, Ball-knot, Textured, Big-diameter, Extreme-diameter), slow insertion timing visible",
     "Toy names (Flint, Ika, Chance, Stan, Tempestt, Orochi, Nøkken) are a table only; no performer claimed; no clip on disk."),
    ("stars-a12-odd-insert", "Stars v2 §A12 odd insertions — OWED, one clip per sub-variant (12-1 vaginal hand/fist, 12-2 anal hand/fist, 12-3 everyday-object, 12-4 non-penetrative object framing, 12-5 toy-held object, 12-6 object+fluid chain)",
     "433 fisting segment does NOT prove any of these (hand out of frame for the whole segment). Performer-first for 12-1/12-2: Ellen Betsy, Claudia Adams."),
    ("stars-a13-ahegao", "Stars v2 §A13 ahegao/lewd face — OWED, one clip per combination with trackable face layer (C1 classic, C2 tongue, C3 open-mouth, C4 dazed, Torogao, Double Peace, ahegao+squirting)",
     "No clip on disk has jawOpen >0.9 with eyeballs-up >0.9 together; tongue is never tracked. Performer-first: Lana Rhodes, Riley Reid."),
    ("stars-a14-crosslane", "Stars v2 §A14 cross-lane map — OWED, one clip per transfer family (M1 vaginal-hold, M2 fluid-chain, M3 face-build, M4 multiple-events, M5 group), each carrying TWO lanes at once",
     "No two-lane clip is on disk yet."),
]
for id_, title, err in STARS_VERTICAL:
    add(id_, title, None, "", "", "", "OWED_NO_CLIP_ON_DISK", err,
        [f"{WS}/stars-research/STARS-V2-EXPANDED.md", f"{WS}/stars-research/CLIPS-V2-LANES.md"],
        "jay-send-links-or-live-browser-pass")

STARS_HORIZ = [
    ("stars-b1-fisting", "Stars v2 §B1 fisting — OWED: solo/paired clip, hand visible for full ramp, 10+ s, held beat 2+ s; vaginal hand-phase; anal hand-phase",
     "433 segment tracked but hand out of frame, does NOT prove the lane. Performer-first: Ellen Betsy, Claudia Adams."),
    ("stars-b2-deepthroat", "Stars v2 §B2 deepthroat/face-fucking — OWED: face-forward clip, face visible full act, jaw-open plateau 2+ s, gag-response spike + recovery; partner-rhythm clip; throat-training framing",
     "434 segment is rhythm only (jawOpen max 0.246). Performer-first: Candela X."),
    ("stars-b3-creampie", "Stars v2 §B3 creampie — OWED: face-visible continuous take through peak, hold 2+ s, slow withdrawal; internal-finish + slow-withdrawal; multiple-finish, segment-split per finish",
     "435 segment is pose hold/decay only, face 0."),
    ("stars-b4-bukkake", "Stars v2 §B4 bukkake — OWED: face-forward clip, receiving face visible full sequence, 3+ finish events with visible face response between events; seated/reclined; standing",
     "436 segment is group framing only, face 0."),
    ("stars-b5-rimming", "Stars v2 §B5 rimming/anilingus — OWED: receiving-prone clip, head-oscillation readable 10+ s; receiving standing bent-forward; giving-subject head-timing (slow vs rhythmic)",
     "437 segment tracked (best face peaks of the horizontal pass) but sub-variants still owed."),
    ("stars-b6-pegging", "Stars v2 §B6 pegging — OWED: separate frontal clip with female face visible; female-active fast rhythm; receiving reclined",
     "438 segment is side-view proof angle, face 0. Same clip cannot serve the DP lane (§A7)."),
    ("stars-b7-prostate", "Stars v2 §B7 prostate play — OWED: 20+ s continuous face-visible slow-build; paired partner-led slow; toy-assisted small-prop slow-rhythm",
     "439 segment is hand phase only, face 8/300."),
    ("stars-b8-sounding", "Stars v2 §B8 sounding — OWED: hand+face together clip (hand steady full insertion, face visible for response); solo hand-led; paired hand-led; slow depth-ramp",
     "440 segment is hands-led only, face 0."),
    ("stars-b9-bondage", "Stars v2 §B9 bondage/restraint — OWED: standing held-posture (full body, 10+ s, face visible part of hold); reclined held-posture; hogtie-style folded; rope-restraint; cuff/strap-restraint",
     "441 segment is seated held posture only."),
    ("stars-b10-impact", "Stars v2 §B10 impact play — OWED: clip with receiving face visible for per-event response (5+ strike events + decay); spanking; flogging; repeated-rhythm with tempo shift (slow to fast)",
     "442 segment is pose series only, face 0. System level only — no force, no implement detail beyond the category name, no how-to."),
    ("stars-b11-breathplay", "Stars v2 §B11 breath play — CATEGORY ONLY, no clip kind defined, no how-to, no performer; nothing owed beyond the category name",
     "If Jay sends a clip in this category it is logged as OWED with its source only, and the parent decides the next step."),
    ("stars-b12-feet", "Stars v2 §B12 feet/foot worship — OWED, one clip per sub-variant on its own framing: soles; arches; toes/toe spread; foot worship (hands+face around foot); foot presentation in posing/walk",
     "443 segment is a foot moment only."),
    ("stars-b13-lactation", "Stars v2 §B13 lactation — OWED: paired chest-focused framing; solo chest-focused posing/jiggle-timing; chest-forward thick build, jiggle timing readable 10+ s, face visible part",
     "444 segment is pumping setup only."),
    ("stars-b14-pregnant", "Stars v2 §B14 pregnant — OWED: full-body walk (belly-forward posture, 10+ s); seated/reclined posing; paired framing (belly-forward, two-person, lead track only)",
     "445 segment is posing only."),
    ("stars-b15-muscle", "Stars v2 §B15 muscle women — OWED, no clip on disk; one clip per sub-variant: posing/flex holds (2+ s); walk (tension-led, 10+ s); paired framing (muscular lead); wrestling-adjacent posing (posture only)",
     "Reserved numbers 446 (muscle-women) hold only a CLAIM.txt; no clip sourced."),
    ("stars-b16-femdom", "Stars v2 §B16 femdom — OWED, no clip on disk; dominant subject full posture + face visible 10+ s, gaze shift + hand-phase change; femdom POV; verbal femdom (audio-led, face+gaze)",
     "Performer-first: Anri Okita (femdom-style posture by public lists, not yet collected). Reserved number 447 (femdom) holds only a CLAIM.txt."),
    ("stars-b17-cuckolding", "Stars v2 §B17 cuckolding — OWED, no clip on disk; watcher face AND posture visible full act framing, 20+ s, 2+ visible reaction shifts; watcher-seated; watcher-standing",
     "Reserved number 448 (cuckolding) holds only a CLAIM.txt."),
    ("stars-b18-voyeur", "Stars v2 §B18 voyeur — OWED, no clip on disk; voyeur framing (distance/angle/partial occlusion visible), walk or posing readable 10+ s; voyeur walk; voyeur act-framing (lead track only)",
     "Reserved number 449 (voyeur) holds only a CLAIM.txt."),
    ("stars-b19-public", "Stars v2 §B19 public/outdoor — OWED, no clip on disk; outdoor/public-setting clip, setting visible, walk or posing cycle 10+ s; outdoor walk; public act-framing (lead track only)",
     "Reserved number 450 (public-outdoor) holds only a CLAIM.txt."),
    ("stars-b20-cosplay", "Stars v2 §B20 cosplay — OWED, no clip on disk; costume + character visible, posing or walk cycle 10+ s; character-posing (held posture); cosplay face-work",
     "Performer-first: Maria Nagai (cosplay framing by public lists, not yet collected). Reserved number 451 (cosplay) holds only a CLAIM.txt."),
    ("stars-b21-joi", "Stars v2 §B21 JOI — OWED, no clip on disk; face-forward speaking to camera, jaw+gaze+hand-gesture beat, 20+ s, 3+ instruction cues; JOI with countdown timing; JOI paired with solo act (segment-split)",
     "Reserved number 452 (joi) holds only a CLAIM.txt."),
    ("stars-b22-asmr", "Stars v2 §B22 erotic ASMR — OWED, no clip on disk; face-forward whisper/soft speech, quiet face readable 20+ s, slow blink rate; close-mic hand-sounds (slow); roleplay ASMR",
     "Reserved number 453 (erotic-asmr) holds only a CLAIM.txt."),
    ("stars-b23-facesitting", "Stars v2 §B23 facesitting/ass worship — OWED, no clip on disk; seated subject full posture + at least one face visible 10+ s; seated facesitting; reclined facesitting; ass-worship (posing + hand phase around rear, no seat)",
     "No clip on disk."),
    ("stars-b24-strapon", "Stars v2 §B24 strap-on (non-pegging framing) — OWED, no clip on disk; one clip per sub-variant (solo posing; lesbian framing; paired framing), prop + handling hand visible full sequence, 10+ s",
     "No clip on disk."),
    ("stars-b25-tease", "Stars v2 §B25 tease & denial/edging — OWED, no clip on disk; one continuous take with 2+ build-and-stop cycles, face visible full ramp and decay; solo; paired",
     "No clip on disk."),
    ("stars-b26-wetmessy", "Stars v2 §B26 wet & messy/food play — OWED, no clip on disk; hand application + face response both visible 10+ s; food-play; cake-sitting (seated posture + weight shift)",
     "No clip on disk."),
    ("stars-b27-latex", "Stars v2 §B27 latex/leather gear — OWED, no clip on disk; full-body clip, gear visible unoccluded, walk or posing cycle 10+ s; latex; leather; gear + femdom-framing (separate mocap, lead track is dominant subject)",
     "No clip on disk."),
    ("stars-b28-pov", "Stars v2 §B28 POV framing — OWED, no clip on disk; one clip per sub-variant (POV posing; POV solo act; POV paired framing), true POV (camera at subject eye level, subject addressing camera), face + posture readable 10+ s",
     "No clip on disk."),
    ("stars-b29-bbw", "Stars v2 §B29 BBW/PAWG build lane — OWED, no clip on disk; one clip per sub-variant (BBW posing; BBW walk/hip sway; PAWG posing/bounce; BBW paired framing), full-body, thick build unoccluded, 10+ s, bounce timing readable",
     "Performer-first: Moriah Mills, Ebony Mystique, Skyy Black, Luna Lark (by public lists, not yet collected)."),
    ("stars-b30-threesome", "Stars v2 §B30 threesome/FFM group framing — OWED, no clip on disk; all three subjects visible, lead hip-centre travel readable along one axis, 10+ s per segment, segment boundary at every position change; FFM; threesome-posing (posture-led)",
     "Performer-first: Mandi May (threesome framing by public lists, not yet collected)."),
    ("stars-b31-milf", "Stars v2 §B31 MILF/mature thick — OWED, no clip on disk; full-body clip, mature thick subject, walk or posing cycle 10+ s, hold 2+ s; mature posing (long holds); mature walk (slow cycle); mature paired-framing",
     "No clip on disk."),
]
for id_, title, err in STARS_HORIZ:
    status = "CATEGORY_ONLY_NOTHING_OWED" if id_ == "stars-b11-breathplay" else "OWED_NO_CLIP_ON_DISK"
    add(id_, title, None, "", "", "", status, err,
        [f"{WS}/stars-research/STARS-V2-EXPANDED.md", f"{WS}/stars-research/CLIPS-HORIZONTAL.md"],
        "jay-send-links-or-live-browser-pass")

# ---- H. Reservations + number gap ----
add("stars-reserved-410-422", "Stars v2 lanes — numbers 410-422 reserved, folders hold only CLAIM.txt, no clips sourced",
    None, "", "", "", "RESERVED_NO_CLIP_SOURCED",
    "13 reserved numbers (Stars-v2 lanes mocap, parent task 6c3a8c09). Sibling cleanup removed the claim dirs once mid-run; recreated. "
    "Nothing tracked, nothing owed beyond the reservation itself.",
    [f"{WS}/stars-research/STARS-V2-EXPANDED-INDEX-UPDATE.md"], "sourcing-when-clips-arrive")
add("stars-reserved-446-453", "Stars v2 horizontal categories — numbers 446-453 reserved, folders hold only CLAIM.txt, no clips sourced",
    None, "", "", "", "RESERVED_NO_CLIP_SOURCED",
    "8 reserved numbers (muscle-women 446, femdom 447, cuckolding 448, voyeur 449, public-outdoor 450, cosplay 451, joi 452, erotic-asmr 453). "
    "Renumbered from 407-427 / 420-427 after the sibling clips-v2-lanes job claimed 407-422. Nothing tracked.",
    [f"{WS}/stars-research/STARS-V2-EXPANDED-INDEX-UPDATE.md"], "sourcing-when-clips-arrive")
add("numbers-423-427-gap", "Numbers 423-427 — no folder, no index entry, no CLAIM found; unaccounted gap",
    None, "", "", "", "NUMBER_GAP_NO_FOLDER_NO_CLAIM",
    "423-427 appear in no disk folder, no MASTER-INDEX entry, and no CLAIM.txt found by search. "
    "They sit between the Stars-v2 410-422 reservation and the Acts-25 lane-4 428-432 reservation.",
    [f"{WS}/mocap-library/MASTER-INDEX.json"], "parent-decision-assign-or-leave-gap")

# ---- I. Scruppy97 ----
SCRUPPY_ATTEMPTED = [
    ("1924116086179393746", "front bounce loop"),
    ("1920842595514650878", "back-view rear bounce/sway"),
    ("1917256929379864938", "lean-forward-and-return cycle"),
    ("1915791019846598738", "seated torso bounce"),
    ("1895142351938703601", "one more front or rear loop"),
]
for sid, kind in SCRUPPY_ATTEMPTED:
    add(f"scruppy97-{sid}", f"Scruppy97 X post {sid} — FAILED, api.x.com hangs (age-restricted account, guest-token timeout)",
        None, "Scruppy97", sid, f"https://x.com/Scruppy97/status/{sid}",
        "FAILED_X_API_TIMEOUT",
        f"Kind: {kind}. yt-dlp: guest-token read timeout (api.x.com hangs from this VM). Syndication API: 'No video could be found in this tweet' "
        "(age-restricted media not exposed unauthenticated). Tweet page HTML: poster frame only, zero video_info/variants/mp4. "
        "No sign-in, no cookies, no leak/aggregation site, no guessed URLs.",
        [f"{WS}/scruppy97-work/SCRUPPY97-5-VIDEOS.md"],
        "jay-browser-takeover-or-send-files", needs_jay=True)
add("scruppy97-12-unattempted", "Scruppy97 — 12 further X video posts found by browser pass, NOT attempted (0 downloaded of 17 total)",
    None, "Scruppy97", "", "", "OWED_NOT_ATTEMPTED",
    "Unattempted status IDs: 1919061719831171191, 1915439617861378137, 1865763515581047221, 1871241412634919243, 1826595235767763021, "
    "1950220125782618438, 1851046628616024377, 1866467841756811724, 1825854394828558770, 1838032156515279096, 1873396384130556271, 1887173586978263502. "
    "Same api.x.com block is expected; no retry of the same failing forms is scheduled.",
    [f"{WS}/scruppy97-work/SCRUPPY97-5-VIDEOS.md"],
    "jay-browser-takeover-or-send-files", needs_jay=True)

# ---- J. TeraBox share ----
add("terabox-1024terabox-16files", "TeraBox share (Jay's own folder 'physics playground mocap') — 0 of 16 files downloaded, both browser routes failed",
    None, "Jay (own share)", "", "https://1024terabox.com/s/1bWVz_Nf2ZDGYeRg3zXAhLw",
    "FAILED_SHARE_OWNER_BLOCK",
    "16 files, 31.1 MB total: 5 mp4s, 3 gifs, 8 jpegs. Route 1 (share page): 'You cannot save your own resources' — the signed-in account OWNS "
    "the share, so TeraBox will not let it re-download its own files. Route 2 (own drive): 'Download files to PC client' prompt produced no file; "
    "single-file download produced nothing; mp4 preview player error 'Unable to connect to the Internet'. No workaround attempted. "
    "Durations/resolutions of the mp4s remain UNKNOWN (no file on disk).",
    [f"{WS}/memory/2026-11-04.md"],
    "jay-takeover-live-browser-or-phone-app-upload", needs_jay=True)

# ---- K. Anjela tiles 1-37 (unlisted) ----
add("anjela-tiles-1-37", "Miss Anjela grid tiles 1-37 — unlisted: 0 entries in MASTER-INDEX.json, no reel IDs on file (33 FAILED per parent brief, NOT verified from files)",
    None, "Miss Anjela", "", "", "UNLISTED_NO_REEL_IDS",
    "Index grid_tile range is 38-174 only (136 entries; tile 44 excluded as duplicate of video 173). Tiles 1-37 have no index entry, no folder, "
    "and no reel ID in any file found by this sweep. The '33 FAILED' count comes from the parent brief only and could not be verified.",
    [f"{WS}/mocap-library/MASTER-INDEX.json", f"{VM}/miss-anjela-38-174-batch-summary.md"],
    "enumerate-tiles-1-37-reel-ids-from-profile-grid-then-fdown-queue")

# ---- L. Tracked on disk but NOT in the index (reconciliation gap, not downloads) ----
TRACKED_UNINDEXED = [
    (378, "https://www.facebook.com/share/r/1DSMNRjxjt/", "1410348454540184", "", "batch15"),
    (380, "https://www.facebook.com/share/r/1CJD3i25o6/", "1109673922045884", "", "batch15"),
    (382, "https://www.facebook.com/share/r/1CVbFBADy3/", "1421948686271666", "", "batch15"),
    (383, "https://www.facebook.com/share/r/1DtpbERPqZ/", "1983113892608936", "", "batch15"),
    (384, "https://www.facebook.com/share/r/14yohSiZr3u/", "2244926882737722", "", "batch15"),
    (386, "https://www.facebook.com/reel/4906840122883481", "4906840122883481", "", "batch15"),
    (387, "https://www.facebook.com/share/r/1CG2onGcaX/", "1557688869716926", "", "batch15"),
    (388, "https://www.facebook.com/reel/1092520250427696", "1092520250427696", "", "batch15"),
    (454, "https://www.facebook.com/share/r/1ag6an3eqj/", "1144628908090085", "Karilicous Lilicous", "7fb"),
    (455, "https://www.facebook.com/share/r/1S6YUCFHDG/", "876978048737558", "SexyBaka Cosplays", "7fb"),
    (456, "https://www.facebook.com/share/r/189nErh5Pk/", "1083020301008052", "Chimocurves", "7fb"),
    (457, "https://www.facebook.com/share/r/1Ycr3HsfMW/", "1451430239779948", "AngelFerrnandezz", "7fb"),
    (459, "https://www.facebook.com/share/v/1FiW4LRNm5/", "1395426556005690", "Twinadime", "7fb"),
    (462, "https://www.facebook.com/share/r/17pz8iVjN9/", "1110514021801528", "Neenahbtch", "4link"),
]
for n, share, reel, owner, batch in TRACKED_UNINDEXED:
    add(f"video-{n}-unindexed", f"Video {n} — TRACKED on disk (mp4 + REPORT + CSVs) but NOT in MASTER-INDEX.json (index gap, not a download)",
        n, owner, reel, share, "TRACKED_ON_DISK_NOT_IN_INDEX",
        f"Full deeper mocap on disk in video{n}/ with INDEX-UPDATE entry filed (batch {batch}) but never appended to the master index. "
        f"Note: batch15 numbers 378-388 are DUPLICATE numbers for the same reels already tracked as 361-375 — the index must not gain "
        f"a second TRACKED entry for the same reel; parent decision needed (alias vs drop duplicate numbers).",
        [f"{VM}/video{n}/REPORT.md", f"{VM}/video{n}/INDEX-UPDATE.md"] if n < 400 else
        [f"{VM}/video{n}/REPORT.md", f"{VM}/batch-2026-11-05-7fb/INDEX-UPDATE.md"] if batch == "7fb" else
        [f"{VM}/video{n}/REPORT.md", f"{VM}/batch-4-links-20261105/INDEX-UPDATE.md"],
        "index-reconciliation-append-or-parent-duplicate-decision")

json.dump(entries, open(OUT, 'w'), indent=1)
print("entries:", len(entries))
import collections
print(collections.Counter(e['status'] for e in entries))
print("needs_jay:", sum(1 for e in entries if e['needs_jay']))
print(collections.Counter(e['next_step'] for e in entries))
# dedupe check on id
ids = [e['id'] for e in entries]
print("dup ids:", [i for i in set(ids) if ids.count(i) > 1])
# reel dedupe check (excluding empty + grouped)
reels = collections.Counter(e['reel_id'] for e in entries if e['reel_id'])
print("dup reels within fragment:", {k: v for k, v in reels.items() if v > 1})
