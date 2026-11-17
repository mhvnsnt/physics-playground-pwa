# VIDEO LIBRARY — every video, every URL, every file

Owner rule (2026-11-17 ~07:00 EST): **every URL he sends gets logged here — video + URL + profile + file on disk — so there is always an easy way back to every video. Never ask him to find a video manually when I have five ways to reach it.**

Built 2026-11-17 from three mined sources: the repo downloader log + MASTER-INDEX (429 numbered videos), chat transcripts (104 URLs), and on-disk files + workdirs (150 rows). UNKNOWN means a record does not state it — nothing in this file was guessed, no URL was constructed.

## Counts
- §A — numbered mocap-library videos (FB-DOWNLOADER-LOG + MASTER-INDEX): **429** (271 TRACKED, 147 FAILED, + 11 log-only)
- §B — owner-sent & evaluated videos from chats: **105** (104 from transcripts + 1 workdir-found YouTube tutorial)
- §C — on-disk renders / proofs / films with no source URL: **128** (own productions; full hash + duration tables)
- Distinct videos in this library: **662**
- Fully matched to a source URL: §A 429 (all have share and/or reel ID except the 12 + 172 gap cases in §A) + §B 105 + 16 your_files renders derived from §B sources (15 waddle + 1 Katyana).

## How to find a video
1. Search this file for the reel ID, share code, performer name, or filename.
2. A share link (`facebook.com/share/r/<code>/`) resolves to a canonical reel (`facebook.com/reel/<id>/`) — both forms are listed on each row where known.
3. Raw files live under `~/workspace/video-mocap/videoNNN/`, `~/workspace/_glute-study-20261108/`, `~/workspace/_fb-reels-2-20261109/videos/`, or `~/workspace/your_files/`.
4. If it is not in this file, check §D (source pools) — the Facebook saved collections are the pools, and the video is probably saved in one of them.

## Source pools — Facebook saved collections (the "URL pools")
Not a file. The owner's SAVED COLLECTIONS on his Real M. Heavensent Facebook account, read live via facebook-cli 2026-11-17. Each pool is a pointer, not a row — page it with `facebook-cli saved list --collection-id <id> --type reel|video`.

| Pool | Collection ID | Items |
|---|---|---|
| Art | 1136616824678291 | 7,495 |
| For Later | 125224862484164 | 3,426 |
| Crafts | 369309021409079 | 1,786 |
| Wrestling | 1108143454192295 | 1,344 |
| Favorites | 129198282086822 | 841 |
| dwerk and giggle | 1634141741592461 | 676 |
| Figures | 1138013757871931 | 331 |
| Food | 1136616591344981 | 206 |
| Tcg | 1140253914314582 | 153 |
| Music | 327141122292536 | 18 |
| D | 367947824878532 | 17 |
| Fashion | 1142090244130949 | 12 |
| Ari | 1186310976375542 | 11 |
| Work outs | 1142419647431342 | 6 |
| Survival | 1143850410621599 | 3 |
| Biness | 1186127293060577 | 2 |
| Parenting | 1143843550622285 | 1 |
| Jewelry | 1137953844544589 | 1 |

Cross-references between sections: the waddle source (§B F2) is disk-verified in §B-verification §1; the Katyana reel (§B F1) is disk-verified in §B-verification §2 (its source file was found on disk despite the stale FAILED.md); FB reels A/B (§B F6/F7) are disk-verified in §B-verification §3. The 15 waddle-derived renders and the Katyana performance render in §C are outputs of §B F2 / F1, not separate sources.

---

# §A — Numbered mocap-library videos (FB-DOWNLOADER-LOG + MASTER-INDEX)

## Sources (fetched live from main, mhvnsnt/physics-playground-pwa, 2026-11-17)
- `tools/video-downloader/FB-DOWNLOADER-LOG.md` — 167 lines. The numbered Jay videos + fixed-downloader diagnosis/proof.
- `docs/mocap-library/MASTER-INDEX.md` — 216 lines, 27,619 B. Readable tables + reconciliation notes (FDown 47-video batch; 2026-11-05 restart; fb-batch-361-375; folders 376+ audit). NOTE: `tools/video-downloader/MASTER-INDEX.md` does NOT exist (404) — the master index lives at `docs/mocap-library/MASTER-INDEX.md` (+ `.json`).
- `docs/mocap-library/MASTER-INDEX.json` — 567,999 B, 418 entries (271 TRACKED, 147 FAILED). Authoritative for share/canonical/error/size/sha fields; the .md tables truncate errors and omit URLs for tracked videos.
- `docs/mocap-library/index/fb-batch-361-375-INDEX-UPDATE.md` — 15 append-ready entries with full share/canonical/size/sha256/frames/track counts.
- `docs/mocap-library/index/fb-batch-362-375-recovered-summary.json` + `docs/video-mocap/batch-362-375-recovered.json` — FDown recovery of 362/363/365/367/371/375 (size + SHA-256 + track counts; JSON `video_sha256` is null for these six, so SHAs here come from the recovery files).
- Local copies: NO local copy of FB-DOWNLOADER-LOG.md or MASTER-INDEX exists under ~/workspace/physics-playground-pwa/ (sparse clone holds only index.html/sw.js at tools/video-downloader/) or ~/workspace/video-mocap/ (holds only reel-1671531537709193). All values below come from the gh api fetches above.

## Method + honesty notes
- One section per video, field list exactly as briefed. UNKNOWN is used wherever a source does not record the field — nothing was guessed, no URL was constructed, nothing was downloaded, Facebook was not paged.
- Numeric ID rule: digits from the canonical reel URL, else `recovered_reel_id`, else the `[facebook] NNN:` id in the yt-dlp error string. For the 41 PRTY DEPT. entries the canonical URL in the index is a stamped/corrupted duplicate (reel 2146447042923797) — the true id is taken from the error string and the corruption is flagged in the row.
- Raw-file paths: bare `vNNN.mp4` in the index means `~/workspace/video-mocap/videoNNN/vNNN.mp4` (the log/index convention); paths are as-recorded, NOT verified on disk by this lane — on-disk verification is the disk lane's job.
- Tracked-data location likewise follows the index/log convention (`~/workspace/video-mocap/videoNNN/` with REPORT.md + motion-notes JSON + CSVs); this lane did not list those folders.
- Log line refs are to the fetched FB-DOWNLOADER-LOG.md (167 lines).

## Counts
- Rows in this file: 429 (418 MASTER-INDEX entries + 11 log-only videos absent from the index: 477, 478, 2505, 2507, 2508, 2513, 2514, 2515, 2516, 2517, 2518). One of the 418 index entries has video: null (Miss Anjela grid tile 152, reel 955226590476760, FAILED) — it is rowed last as video-UNKNOWN-miss-anjela-grid-152.
- MASTER-INDEX.json totals: 418 entries — 271 TRACKED, 147 FAILED. Recovered via FDown/browser after an initial yt-dlp failure: 58 entries.
- INDEX INTEGRITY FLAG (carried from MASTER-INDEX.md, not fixed here): 41 entries carry owner "PRTY DEPT." + identical canonical reel 2146447042923797 — that cannot be correct for all of them. Those owner/canonical fields were NOT overwritten; a separate audit against the original failed-list records is owed before trusting them.

## Gaps: share links with no resolvable reel ID, and vice versa (computed from MASTER-INDEX.json)
- Facebook share link but NO resolvable Facebook reel/video ID: video-29, video-31, video-154, video-156, video-211, video-213, video-214, video-215, video-216, video-217, video-218, video-390 (12 entries: 29, 31 — TRACKED, recovered via FDown; canonical is the corrupted stamped 2146447042923797 and the [generic] timeout error carries no reel id, so only the share code survives; 154, 156, 211, 213, 214, 215, 216, 217, 218 — TRACKED, share only, canonical blank/null; 390 — FAILED, share resolves to a profile page, not a video, no reel ID recoverable). Non-Facebook IDs are NOT in this class: Pornhub entries carry a viewkey, XVideos 433–445 carry a source_id, 459 carries a watch?v= id, 463 carries an X status id — see their rows.
- Reel/video ID but NO share link: 172 entries (list: 174, 175, 176, 177, 178, 179, 180, 181, 182, 183, 184, 185, 186, 187, 188, 189, 190, 191, 192, 193, 194, 195, 196, 197, 198, 199, 200, 201, 202, 203, 204, 205, 206, 207, 208, 209, 210, 219, 220, 221, 222, 223, 224, 225, 226, 227, 228, 229, 230, 231, 232, 233, 234, 235, 236, 237, 238, 239, 240, 241, 242, 243, 244, 245, 246, 247, 248, 249, 251, 252, 253, 254, 255, 256, 257, 258, 259, 260, 261, 262, 263, 264, 265, 266, 267, 268, 269, 270, 271, 272, 273, 274, 275, 276, 277, 278, 279, 280, 281, 282, 283, 284, 285, 286, 287, 288, 289, 290, 291, 292, 293, 294, 295, 296, 297, 298, 299, 300, 301, 302, 303, 304, 305, 306, 307, 308, 309, 310, 311, 312, 313, 314, 315, 316, 317, 318, 319, 320, 321, 322, 323, 324, 325, 326, 327, 334, 335, 336, 337, 338, 339, 340, 341, 342, 343, 344, 345, 346, 347, 348, 349, 350, 351, 352, 353, 354, 355, 356, 357, 358, 359, 360). Mostly the Miss Anjela set (174–210, canonical only) plus other canonical-only entries. (The unnumbered Miss Anjela grid-152 entry also has a reel id and no share; it is not in this count.)
- NEITHER share link NOR any resolvable ID: none — 0 entries. The XVideos 20 s segments 433–445 carry an XVideos source_id as their dedup key (in each row), so they are not ID-less; every other entry has a share link, a reel/video id, or a platform id.
- Log-only videos with a share link but no reel ID in the log: 2516 (share 1F7gG86sXA only); 2507, 2508, 2514, 2515 have neither share nor reel ID recorded in the log.

---
## video-1

- slug: video-1
- title/caption: Tasha Philips | motion: Spine stretch / forward bend + backward arch
- profile/performer: Tasha Philips
- share URL: https://www.facebook.com/share/r/14toBTCGsQo/
- canonical URL: https://www.facebook.com/reel/28926721340333884
- numeric ID: 28926721340333884 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video001/v001.mp4; SHA-256: UNKNOWN (not recorded in index)
- tracked-data location: ~/workspace/video-mocap/video001/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: adri: v01-adri-retarget.glb (95361120 B, sha256 4f5b4554a0d5…); kiriko: v01-kiriko-retarget.glb (42572028 B, sha256 b9e856bd01df…); laezel: v01-laezel-retarget.glb (12670608 B, sha256 5447b3f788dc…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 1; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-2

- slug: video-2
- title/caption: makyia00 | motion: Hip/glute jiggle, front view
- profile/performer: makyia00
- share URL: https://www.facebook.com/share/r/1HiqJAyKfH/
- canonical URL: https://www.facebook.com/reel/28873707832282597
- numeric ID: 28873707832282597 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video002/v002.mp4; SHA-256: UNKNOWN (not recorded in index)
- tracked-data location: ~/workspace/video-mocap/video002/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: adri: v02-adri-retarget.glb (90677748 B, sha256 a0820d7cf451…); kiriko: v02-kiriko-retarget.glb (40826400 B, sha256 10063feb139e…); laezel: v02-laezel-retarget.glb (9330552 B, sha256 230fc2a0be47…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 2; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-3

- slug: video-3
- title/caption: Calypsodreamsss | motion: Mocap jiggle
- profile/performer: Calypsodreamsss
- share URL: https://www.facebook.com/share/r/1A2kjqtFeP/
- canonical URL: https://www.facebook.com/reel/1771480213931507
- numeric ID: 1771480213931507 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video003/v003.mp4; SHA-256: UNKNOWN (not recorded in index)
- tracked-data location: ~/workspace/video-mocap/video003/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: adri: v03-adri-retarget.glb (89379324 B, sha256 cffc08819cfc…); kiriko: v03-kiriko-retarget.glb (40338840 B, sha256 24506306ebf4…); laezel: v03-laezel-retarget.glb (8402108 B, sha256 c148a1aedfa2…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 3; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-4

- slug: video-4
- title/caption: Step From Anywhere | motion: Group dance step (lead dancer only in pose track)
- profile/performer: Step From Anywhere
- share URL: https://www.facebook.com/share/r/1EwxRRGK57/
- canonical URL: https://www.facebook.com/reel/1488115353190514
- numeric ID: 1488115353190514 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video004/v004.mp4; SHA-256: UNKNOWN (not recorded in index)
- tracked-data location: ~/workspace/video-mocap/video004/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: adri: v04-adri-retarget.glb (92685364 B, sha256 6f85639aa9bf…); kiriko: v04-kiriko-retarget.glb (41572612 B, sha256 e0e6f92910be…); laezel: v04-laezel-retarget.glb (10771112 B, sha256 431e49057c94…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 4; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-5

- slug: video-5
- title/caption: Aida Ortiz | motion: Hip openers
- profile/performer: Aida Ortiz
- share URL: https://www.facebook.com/share/r/1CBpNmA9oy/
- canonical URL: https://www.facebook.com/reel/1011471464799521
- numeric ID: 1011471464799521 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video005/v005.mp4; SHA-256: UNKNOWN (not recorded in index)
- tracked-data location: ~/workspace/video-mocap/video005/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: adri: v05-adri-retarget.glb (108936632 B, sha256 bf32e1d1b734…); kiriko: v05-kiriko-retarget.glb (47594244 B, sha256 2097949c5a8d…); laezel: v05-laezel-retarget.glb (22389792 B, sha256 d79a51be487e…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 5; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-6

- slug: video-6
- title/caption: Daphaney Ramera — Add my backup page babes - Daphaney God #nofilterdaph #rantswithdaph #calistheticswithdaph #explore
- profile/performer: Daphaney Ramera
- share URL: https://www.facebook.com/share/r/19cRHmRgeg/
- canonical URL: https://www.facebook.com/reel/1590163615644842
- numeric ID: 1590163615644842 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video006/v006.mp4; 6271613 B; SHA-256: 768b7eb2f13ed10d193b537b0e1b19d26e2ec63778b349b9f8fea751345a64f3
- tracked-data location: ~/workspace/video-mocap/video006/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=1874, face_mesh=3, blendshapes=3, eyes_lips=3, hands_frames=18, body_params_rows=1920
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): yt-dlp 2026.10.26: [facebook] 1590163615644842: Cannot parse data (share, canonical reel, and m.facebook.com/watch URLs all tried). Share link decodes via linked Facebook account to the same canonical reel, post is public, owner confirmed — the video data itself does not parse in yt-dlp. No file, no pose track, no motion notes — NOT faked. Next route: user-uploaded file or live-browser download.
- sources: MASTER-INDEX.json entry video 6; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-7

- slug: video-7
- title/caption: Calypsodreamsss
- profile/performer: Calypsodreamsss
- share URL: https://www.facebook.com/share/r/19mM1N9zJU/
- canonical URL: https://www.facebook.com/reel/1264619046745775
- numeric ID: 1264619046745775 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video007/v007.mp4; 1563860 B; SHA-256: af298b20759f10f1cc84d661fa2b3490947e505e8456862a5be6b2fca4bb9e16
- tracked-data location: ~/workspace/video-mocap/video007/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=294, face_mesh=0, blendshapes=0, eyes_lips=0, hands_frames=289, body_params_rows=294
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): yt-dlp: [facebook] 1264619046745775: Cannot parse data (share, canonical, m.facebook all tried). Public post confirmed via linked account. No file, no pose track — NOT faked.
- sources: MASTER-INDEX.json entry video 7; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-8

- slug: video-8
- title/caption: Sasha Yogasha — I trust the terms and conditions are clear. #sasha #truth #hipmobility #mobility #flexibility
- profile/performer: Sasha Yogasha
- share URL: https://www.facebook.com/share/r/14vT9bsKy1i/
- canonical URL: https://www.facebook.com/reel/1396628965729038
- numeric ID: 1396628965729038 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video008/v008.mp4; 3576254 B; SHA-256: 35fbabb1ae8db6c242655b89355e21a11c7d6fafb8500ec9310a15059bcf1f66
- tracked-data location: ~/workspace/video-mocap/video008/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=781, face_mesh=0, blendshapes=0, eyes_lips=0, hands_frames=62, body_params_rows=781
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): yt-dlp: [facebook] 1396628965729038: Cannot parse data (share, canonical, m.facebook all tried). Public post confirmed via linked account. No file, no pose track — NOT faked.
- sources: MASTER-INDEX.json entry video 8; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-9

- slug: video-9
- title/caption: Calypso Hampton
- profile/performer: Calypso Hampton
- share URL: https://www.facebook.com/share/r/19aZbZB4Uc/
- canonical URL: https://www.facebook.com/reel/1882834913126504
- numeric ID: 1882834913126504 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video009/v009.mp4; SHA-256: 83e3c0a687fa1fe53b1aee365fa73e7e3ae042b3bf4a7940907f6c026ac9bd79
- tracked-data location: ~/workspace/video-mocap/video009/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=271
- render/output files: adri: v09-adri-retarget.glb (92259328 B, sha256 39e65d8ffbee…); kiriko: v09-kiriko-retarget.glb (41411896 B, sha256 8168247adab9…); laezel: v09-laezel-retarget.glb (10464080 B, sha256 3f348c0ab906…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 9; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-10

- slug: video-10
- title/caption: Tahilah Carroll Carroll — You take care of business. Let's take care of the body that carries you through it. These 2 movements help improve sp...
- profile/performer: Tahilah Carroll Carroll
- share URL: https://www.facebook.com/share/r/1Cdqgz3tYD/
- canonical URL: https://www.facebook.com/reel/2332075257551227
- numeric ID: 2332075257551227 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video010/v010.mp4; SHA-256: ab93f1c65d8d98ad6760a6fa6219762cbe69a56116c53b835486844eadc797ce
- tracked-data location: ~/workspace/video-mocap/video010/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=142
- render/output files: adri: v10-adri-retarget.glb (89723136 B, sha256 546184dbfa9a…); kiriko: v10-kiriko-retarget.glb (40471200 B, sha256 24176c48a056…); laezel: v10-laezel-retarget.glb (8645564 B, sha256 17c67d0444bb…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 10; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-11

- slug: video-11
- title/caption: Melissa Coleman
- profile/performer: Melissa Coleman
- share URL: https://www.facebook.com/share/r/18gvwTU3MU/
- canonical URL: https://www.facebook.com/reel/1129657642937575
- numeric ID: 1129657642937575 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video011/v011.mp4; 1457459 B; SHA-256: 687de31a7ae62e9a483abfd65063dd6bb9ccea73e66cc3b1ad7afa114a73826e; (H.264, 720x1280, 30 fps, 9.285 s, 275 frames)
- tracked-data location: ~/workspace/video-mocap/video011/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=275, face_mesh=0, blendshapes=0, eyes_lips=0, hands_frames=275, body_params_rows=275
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): yt-dlp: [facebook] 1129657642937575: Cannot parse data (share, canonical, m.facebook all tried). Public post confirmed via linked account. No file, no pose track — NOT faked.
- sources: MASTER-INDEX.json entry video 11; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-12

- slug: video-12
- title/caption: Daphaney Ramera — No wall necessary #nofilterdaph #calisthetics #calistheticswithdaph #fyp #explore did you miss me? I been going live on Facebook and onlyfans add me there. Link in bio
- profile/performer: Daphaney Ramera
- share URL: https://www.facebook.com/share/v/19hfbEfmLL/
- canonical URL: https://www.facebook.com/reel/2034997660513504
- numeric ID: 2034997660513504 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video012/v122.mp4; 14398645 B; SHA-256: 016484202f125ae4d4613ad027b0ff9bbb3e1e47461bd67ef7101bdae7aa00e8; (H.264, 720x1280, 30 fps, 161.9 s, 4857 frames)
- tracked-data location: ~/workspace/video-mocap/video012/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=4780, face_mesh=94, blendshapes=94, eyes_lips=94, hands_frames=880, body_params_rows=4857
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): yt-dlp: [facebook] 2034997660513504: Cannot parse data (share, canonical, m.facebook all tried). Public post confirmed via linked account. No file, no pose track — NOT faked.
- sources: MASTER-INDEX.json entry video 12; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-13

- slug: video-13
- title/caption: Daphaney Ramera — Body butter - this butter is stripper approved and smells so good. $15 a jar. Dm me to purchase #nofilterdaph #withdaph #bodybutter #sale
- profile/performer: Daphaney Ramera
- share URL: https://www.facebook.com/share/r/1A1pWrfqoM/
- canonical URL: https://www.facebook.com/reel/1510582674212967
- numeric ID: 1510582674212967 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video013/v013.mp4; 7914767 B; SHA-256: 4248ab0f02db41d3a2e725bd7f4e6f9febffab40f2898f3123e80b63ee336ba7
- tracked-data location: ~/workspace/video-mocap/video013/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=1218, face_mesh=65, blendshapes=65, eyes_lips=65, hands_frames=669, body_params_rows=1319
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): yt-dlp: [facebook] 1510582674212967: Cannot parse data (share, canonical, m.facebook all tried). Public post confirmed via linked account. No file, no pose track — NOT faked.
- sources: MASTER-INDEX.json entry video 13; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-14

- slug: video-14
- title/caption: Tatiana Isa — Doliooo
- profile/performer: Tatiana Isa
- share URL: https://www.facebook.com/share/r/1CPphNAHgJ/
- canonical URL: https://www.facebook.com/reel/2398885673980970
- numeric ID: 2398885673980970 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video014/v014.mp4; SHA-256: 563ad7798a80f19d40c8a8aa8e993e06fab613dc4bcfc0501e8e7310ec8b7a5f
- tracked-data location: ~/workspace/video-mocap/video014/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=91
- render/output files: adri: v14-adri-retarget.glb (88801908 B, sha256 af6618ddf93d…); kiriko: v14-kiriko-retarget.glb (40125796 B, sha256 63f08a15fc93…); laezel: v14-laezel-retarget.glb (7490060 B, sha256 864accf9eae3…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 14; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-15

- slug: video-15
- title/caption: Anna Fernandes
- profile/performer: Anna Fernandes
- share URL: https://www.facebook.com/share/r/1EELB8h41z/
- canonical URL: https://www.facebook.com/reel/1427995002348430
- numeric ID: 1427995002348430 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video015/v015.mp4; SHA-256: e78c2b7b5ca51eccc1a56049a7c9893a1f4d6756f9fb474b10813a41392d5b1e
- tracked-data location: ~/workspace/video-mocap/video015/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=154
- render/output files: kiriko: v15-kiriko-retarget.glb (40426576 B, sha256 b302c08a9fc4…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 15; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-16

- slug: video-16
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1M4fDqKGX6/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 1040538555493062 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video016/v016.mp4; 10676892 B; SHA-256: 7b4863d4d7ef48bdd89e39d9f3029592be3351967586516f3723a7a1d0ebfd64
- tracked-data location: ~/workspace/video-mocap/video016/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=2154, face_mesh=1961, blendshapes=1961, eyes_lips=1961, hands_frames=251, body_params_rows=2154
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 1040538555493062: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 16; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-17

- slug: video-17
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/18pz6pA87D/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 1782113012955625 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video017/v017.mp4; 5279345 B; SHA-256: 9f1fa5d93aae7dfc5687b250175b9f1a9f660ff1a0430ee9d6ae61c2aeb
- tracked-data location: ~/workspace/video-mocap/video017/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=1730, face_mesh=184, blendshapes=184, eyes_lips=184, hands_frames=1035, body_params_rows=1739
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 1782113012955625: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 17; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-18

- slug: video-18
- title/caption: The Mafiaa Edge
- profile/performer: The Mafiaa Edge
- share URL: https://www.facebook.com/share/r/14tbhYzWzTZ/
- canonical URL: https://www.facebook.com/reel/1422121986239793
- numeric ID: 1422121986239793 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video018/v018.mp4; SHA-256: c5199634393548aa3394e3f924279e4a5668c759944a527204626cdae9cb7177
- tracked-data location: ~/workspace/video-mocap/video018/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=916
- render/output files: kiriko: v18-kiriko-retarget.glb (46039956 B, sha256 9d1d8ab6075c…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 18; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-19

- slug: video-19
- title/caption: Calypsodreamsss — I doing the customs now I was sick 😭😭😭 let me live
- profile/performer: Calypsodreamsss
- share URL: https://www.facebook.com/share/r/1M8pXcd5wk/
- canonical URL: https://www.facebook.com/reel/1683095939851692
- numeric ID: 1683095939851692 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video019/v019.mp4; SHA-256: 5f227202ecef9f421f445e850528382ab1fc652f3de175c4eede83f551f9998c
- tracked-data location: ~/workspace/video-mocap/video019/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=195
- render/output files: kiriko: v19-kiriko-retarget.glb (40815396 B, sha256 4c8816b9d4d8…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 19; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-20

- slug: video-20
- title/caption: Johnnitta Jackson — Thank you Baybee
- profile/performer: Johnnitta Jackson
- share URL: https://www.facebook.com/reel/4574113789514481/?mibextid=9drbnH&s=yWDuG2&fs=e
- canonical URL: https://www.facebook.com/reel/4574113789514481
- numeric ID: 4574113789514481 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video020/v020.mp4; SHA-256: a4eb160dc457b41e2835da534cd9e2d5a16d9a1dd276cb774f64bc180ddb214d
- tracked-data location: ~/workspace/video-mocap/video020/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=339
- render/output files: kiriko: v20-kiriko-retarget.glb (41894452 B, sha256 07f939611c36…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 20; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-21

- slug: video-21
- title/caption: ThatGirl  — DAY 17 🔥💪🏽 A day behind on posting because I’ve been traveling, but don’t get it twisted, WE STILL LOCKED INNNN! 😮‍💨🤣💪🏽 Comment “NOVEMBER” to join the next challenge! 🔒
- profile/performer: ThatGirl 
- share URL: https://www.facebook.com/share/r/19PDD5yfxs/
- canonical URL: https://www.facebook.com/reel/1641742700689166
- numeric ID: 1641742700689166 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video021/v021.mp4; SHA-256: ec6692a4e456a70854e6ae64731747f35d774cd2854f48c41389d04d8ac257ab
- tracked-data location: ~/workspace/video-mocap/video021/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=233
- render/output files: kiriko: v21-kiriko-retarget.glb (41143492 B, sha256 47c77ad85ea6…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 21; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-22

- slug: video-22
- title/caption: Briana Young — You like monkeys ?🙈 🐒 #TheBrianaShow💅
- profile/performer: Briana Young
- share URL: https://www.facebook.com/share/v/19y7UQGQNx/
- canonical URL: https://www.facebook.com/reel/1535159241742969
- numeric ID: 1535159241742969 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video022/v022.mp4; SHA-256: 81b43999b077732f342be3d38d818093b49d1bce272e7fe5f62dc689408fe2d4
- tracked-data location: ~/workspace/video-mocap/video022/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=2553
- render/output files: kiriko: v22-kiriko-retarget.glb (44219940 B, sha256 1bddca81e9a3…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 22; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-23

- slug: video-23
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1EECR6gXxE/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 1406876701350483 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video023/v023.mp4; 1222843 B; SHA-256: b4005c15b998d5ef1e7773a7cc698d7dab29f032c3402a17d349220907e0b3f5
- tracked-data location: ~/workspace/video-mocap/video023/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=307, face_mesh=0, blendshapes=0, eyes_lips=0, hands_frames=202, body_params_rows=307
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 1406876701350483: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 23; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-24

- slug: video-24
- title/caption: Ke� — Cook This Delicious Simple Shrimp Recipe With Me 🍤🤤🔥My Way! • • #cookingwithkeke #shrimp #shrimprecipe #foodie #easydinner
- profile/performer: Ke�
- share URL: https://www.facebook.com/share/r/1HYAMpSHsD/
- canonical URL: https://www.facebook.com/reel/941436048318454
- numeric ID: 941436048318454 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video024/v024.mp4; SHA-256: c54d287a656e7eaf6196551e12335ff9636f2686edb7c54c60400f8eefd1d6a0
- tracked-data location: ~/workspace/video-mocap/video024/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=880
- render/output files: kiriko: v24-kiriko-retarget.glb (42344008 B, sha256 ccee66509195…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 24; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-25

- slug: video-25
- title/caption: Tahilah Carroll Carroll — Hip mobility exercises for women | Hip internal & external rotation | Groin & lower-back mobility How well do your hips actually move? 👀 This controlled hip rotation works on hip mobility, internal an …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: Tahilah Carroll Carroll
- share URL: https://www.facebook.com/share/r/19Frud889h/
- canonical URL: https://www.facebook.com/reel/1769980990989639
- numeric ID: 1769980990989639 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video025/v025.mp4; SHA-256: 986b84eaab657b0eded4ea0ef2e208066b08ea5ee0671476dccc80bca5d964c1
- tracked-data location: ~/workspace/video-mocap/video025/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=164
- render/output files: kiriko: v25-kiriko-retarget.glb (40647916 B, sha256 b8ac2bee5ed0…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 25; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-26

- slug: video-26
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1B8cTft2Ee/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 1417578293571570 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video026/v026.mp4; 5762613 B; SHA-256: 4cce5f60c8c822d962cf1a5d64fc97ffc5e2674e457f20a70a0aebfd84ed7bc3
- tracked-data location: ~/workspace/video-mocap/video026/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=812, face_mesh=38, blendshapes=38, eyes_lips=38, hands_frames=438, body_params_rows=823
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 1417578293571570: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 26; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-27

- slug: video-27
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1D9z6qB5dH/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 1087746660515924 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video027/v027.mp4; 2064778 B; SHA-256: a01cfa3a43929679b80a97a9e08112323650a553dfd75860ea4227aca142505a
- tracked-data location: ~/workspace/video-mocap/video027/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=276, face_mesh=273, blendshapes=273, eyes_lips=273, hands_frames=197, body_params_rows=276
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 1087746660515924: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 27; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-28

- slug: video-28
- title/caption: Jada Mone't — Finally cleaning up the chlorophyll 😭#hypnoticjada
- profile/performer: Jada Mone't
- share URL: https://www.facebook.com/share/v/14u11QaNTiv/
- canonical URL: https://www.facebook.com/reel/1636764947513105
- numeric ID: 1636764947513105 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video028/v028.mp4; SHA-256: 2a898b0be9a4642c5525aa992799c883e89493be480651d4f99ba6caa8b0bc00
- tracked-data location: ~/workspace/video-mocap/video028/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=2688
- render/output files: kiriko: v28-kiriko-retarget.glb (48105784 B, sha256 fb9ddf494f46…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 28; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-29

- slug: video-29
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1DfwBbEQtn/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: UNKNOWN
- raw file on disk: path: ~/workspace/video-mocap/video029/v029.mp4; 1726300 B; SHA-256: 3352f5027515c491ed40cd6f1905afb3f5a692ff8dee0080eadf444fae537c6d
- tracked-data location: ~/workspace/video-mocap/video029/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=255, face_mesh=225, blendshapes=225, eyes_lips=225, hands_frames=250, body_params_rows=265
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [generic] 1DfwBbEQtn: Unable to download webpage: timed out (caused by TransportError('timed out'))
- sources: MASTER-INDEX.json entry video 29; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-30

- slug: video-30
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/reel/723574550742664/?mibextid=9drbnH&s=yWDuG2&fs=e
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 723574550742664 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video030/v030.mp4; 148957489 B; SHA-256: d650e505efa2414a3ad647f1190da5ecbbdd6c70c7b1c47f3507c9f33c4b8d22
- tracked-data location: ~/workspace/video-mocap/video030/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=5836, face_mesh=106, blendshapes=106, eyes_lips=106, hands_frames=898, body_params_rows=7030
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 723574550742664: Unable to download webpage: timed out (caused by TransportError('timed out'))
- sources: MASTER-INDEX.json entry video 30; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-31

- slug: video-31
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1AAU9fsJtE/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: UNKNOWN
- raw file on disk: path: ~/workspace/video-mocap/video031/v031.mp4; 6352821 B; SHA-256: ded74dc0de414c29794f052cff1fda96e6f1d7c7040c4f340083e59b68c09511
- tracked-data location: ~/workspace/video-mocap/video031/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=232, face_mesh=0, blendshapes=0, eyes_lips=0, hands_frames=158, body_params_rows=406
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [generic] 1AAU9fsJtE: Unable to download webpage: timed out (caused by TransportError('timed out'))
- sources: MASTER-INDEX.json entry video 31; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-32

- slug: video-32
- title/caption: PRTY DEPT. — On-screen text throughout: 'It's Monday!'
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1Db6nao268/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 1577149444079318 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video032/v032.mp4; 5933007 B; SHA-256: 688508023a159a8860eea4cdaf44c926b27af991f79694d42ef264501d559c53
- tracked-data location: ~/workspace/video-mocap/video032/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=609, face_mesh=0, blendshapes=0, eyes_lips=0, hands_frames=76, body_params_rows=614
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 1577149444079318: Unable to download webpage: Remote end closed connection without response (caused by TransportError('Remote end closed connection without response'))
- sources: MASTER-INDEX.json entry video 32; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-33

- slug: video-33
- title/caption: Sariah Brown — If you want to get paid, click the link https://contracted.ai/interview/4?ref=VGMXW41Z
- profile/performer: Sariah Brown
- share URL: https://www.facebook.com/share/v/19wjFGWRTX/
- canonical URL: https://www.facebook.com/reel/1428713222743780
- numeric ID: 1428713222743780 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video033/v033.mp4; 20637801 B; SHA-256: 4eba5af3ccb9a36516b33e3e9d58480271aecc27d781bf930bae70c88c41a33a
- tracked-data location: ~/workspace/video-mocap/video033/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=3563, face_mesh=226, blendshapes=226, eyes_lips=226, hands_frames=1594, body_params_rows=6182
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 1428713222743780: Unable to download webpage: 177631 bytes read (caused by <IncompleteRead: 177631 bytes read>); please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 33; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-34

- slug: video-34
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1CWkJoWdqS/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 2977444842597724 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video034/v034.mp4; 2541021 B; SHA-256: dd7739c77ae82f3d6e734226983469d600a9da73734cec8a568f46bb4de02261
- tracked-data location: ~/workspace/video-mocap/video034/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=292, face_mesh=292, blendshapes=292, eyes_lips=292, hands_frames=290, body_params_rows=292
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 2977444842597724: Unable to download webpage: Remote end closed connection without response (caused by TransportError('Remote end closed connection without response'))
- sources: MASTER-INDEX.json entry video 34; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-35

- slug: video-35
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/reel/1240589228184482/?mibextid=9drbnH&s=yWDuG2&fs=e
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 1240589228184482 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video035/v035.mp4; 7547336 B; SHA-256: e426792d856d6a2f83f965887e6c288835ea4d81be33a20ea88b8f71d17c2f72
- tracked-data location: ~/workspace/video-mocap/video035/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=863, face_mesh=31, blendshapes=31, eyes_lips=31, hands_frames=16, body_params_rows=1240
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 1240589228184482: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 35; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-36

- slug: video-36
- title/caption: Princess Ahkeebha Ali — #Pole #poledancing #poledance #polechallenge #poletricks #poledancenation #poledancelove
- profile/performer: Princess Ahkeebha Ali
- share URL: https://www.facebook.com/reel/4662834820705628/?mibextid=9drbnH&s=yWDuG2&fs=e
- canonical URL: https://www.facebook.com/reel/4662834820705628
- numeric ID: 4662834820705628 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video036/v036.mp4; SHA-256: beb5bba75af40d24d41bc54f9eae2fcaeb0d329b7fc9650b595ed1f307d723df
- tracked-data location: ~/workspace/video-mocap/video036/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=555
- render/output files: kiriko: v36-kiriko-retarget.glb (43302756 B, sha256 87a865938b92…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 36; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-37

- slug: video-37
- title/caption: Damali.Mwende
- profile/performer: Damali.Mwende
- share URL: https://www.facebook.com/share/r/1A7Rmv4gBJ/
- canonical URL: https://www.facebook.com/reel/1150753670733396
- numeric ID: 1150753670733396 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video037/v037.mp4; SHA-256: b1d46bd763fb6382b77c423dd072b26fa79f3633f7b3a218c9961c577731b443
- tracked-data location: ~/workspace/video-mocap/video037/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=128
- render/output files: kiriko: v37-kiriko-retarget.glb (40392528 B, sha256 7852b8563ece…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 37; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-38

- slug: video-38
- title/caption: Fredo Bang — Ma’am, you are the meal🤣🤣🤣🤣🤣
- profile/performer: Fredo Bang
- share URL: https://www.facebook.com/share/r/1HChsvhWkQ/
- canonical URL: https://www.facebook.com/reel/1374617470755631
- numeric ID: 1374617470755631 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video038/v038.mp4; SHA-256: 8d7e8a4d9f210737be8cb7a8f54883efaf0bf3c98363e8bc6b00655601f57579
- tracked-data location: ~/workspace/video-mocap/video038/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=225
- render/output files: kiriko: v38-kiriko-retarget.glb (41083440 B, sha256 ecc312642880…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 38; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-39

- slug: video-39
- title/caption: alexa lee — when i say cutting szn is strict- it’s STRICTTTTT .
- profile/performer: alexa lee
- share URL: https://www.facebook.com/share/r/1A3ebPFwXe/
- canonical URL: https://www.facebook.com/reel/1106554302306473
- numeric ID: 1106554302306473 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video039/v039.mp4; SHA-256: 7b58b7cc71cee7e2ac9d06d07e32b5da164a452ad7e05622c90fec4dcc562312
- tracked-data location: ~/workspace/video-mocap/video039/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=105
- render/output files: kiriko: v39-kiriko-retarget.glb (40087472 B, sha256 bfb0c8b625bf…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 39; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-40

- slug: video-40
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1DWiQADCov/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 201716421827779 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video040/v040.mp4; 1958463 B; SHA-256: edd91c9cc432659f58db1915090bda825b37cd03cdedfdf73091acc70e79e945
- tracked-data location: ~/workspace/video-mocap/video040/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=364, face_mesh=22, blendshapes=22, eyes_lips=22, hands_frames=2, body_params_rows=428
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 201716421827779: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 40; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-41

- slug: video-41
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1Cjp9BABBw/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 273697292215987 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video041/v041.mp4; 8769604 B; SHA-256: 2d7180df66bf19727f62d42da04f6b2b2edcbd4857c31a6223dd7cadce312a73
- tracked-data location: ~/workspace/video-mocap/video041/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=454, face_mesh=45, blendshapes=45, eyes_lips=45, hands_frames=444, body_params_rows=953
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 273697292215987: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 41; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-42

- slug: video-42
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1EtcFthoVa/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 1337550523479988 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video042/v042.mp4; 2321141 B; SHA-256: 23ca7b18d447ca96850ee2884c6590fd020b516ab9a4c6a209f86e3923f93847
- tracked-data location: ~/workspace/video-mocap/video042/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=565, face_mesh=2, blendshapes=2, eyes_lips=2, hands_frames=0, body_params_rows=672
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 1337550523479988: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 42; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-43

- slug: video-43
- title/caption: Sha Rackks — Really I Wanna Know ??? 😂😂 #fyp
- profile/performer: Sha Rackks
- share URL: https://www.facebook.com/share/r/1FAjMm7BLH/
- canonical URL: https://www.facebook.com/reel/708614886833446
- numeric ID: 708614886833446 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video043/v043.mp4; SHA-256: 1d5858e32313fd08db427f437770cd7e9f4b72fe0079c7cd0e1d3304bb1d1e57
- tracked-data location: ~/workspace/video-mocap/video043/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=225
- render/output files: kiriko: v43-kiriko-retarget.glb (40714372 B, sha256 af245b42e3f6…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 43; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-44

- slug: video-44
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1CskxjfySA/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 3269914576536422 (yt-dlp error string)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — ERROR: [facebook] 3269914576536422: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 44; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-45

- slug: video-45
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1FVzUB6qZH/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 3081168382086204 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video045/v045.mp4; 1696362 B; SHA-256: 03a2894dcc1daa109c299e3edf5778b51bc399d2a8011f43bf35c806e12f0234
- tracked-data location: ~/workspace/video-mocap/video045/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=381, face_mesh=17, blendshapes=17, eyes_lips=17, hands_frames=265, body_params_rows=381
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 3081168382086204: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 45; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-46

- slug: video-46
- title/caption: PRTY DEPT. — On-screen text: 'When you know who's behind them fake pages'
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1FFTZLSoQA/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 865640553077419 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video046/v046.mp4; 3235391 B; SHA-256: a59892a9e6aa99acfee5348e40e032556d37550ec42fe3d9198d1833c845a81e
- tracked-data location: ~/workspace/video-mocap/video046/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=200, face_mesh=112, blendshapes=112, eyes_lips=112, hands_frames=69, body_params_rows=207
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 865640553077419: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 46; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-47

- slug: video-47
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/murdamurda.williams.2025/videos/1625948772130944/?mibextid=9drbnH&s=yWDuG2&fs=e
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 1625948772130944 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video047/v047.mp4; 10594869 B; SHA-256: 01136331d9536053238e70d414c49c13f7c48c1efaa52e90592c21ca8a7f815a
- tracked-data location: ~/workspace/video-mocap/video047/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=348, face_mesh=1, blendshapes=1, eyes_lips=1, hands_frames=450, body_params_rows=939
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 1625948772130944: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 47; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-48

- slug: video-48
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1LReJP36n6/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 2576833822705709 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video048/v048.mp4; 1732557 B; SHA-256: 1bb6091e916c134809c98b7eb926bbb6773f8504abb49f88a72cee58b1493258
- tracked-data location: ~/workspace/video-mocap/video048/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=990, face_mesh=710, blendshapes=710, eyes_lips=710, hands_frames=330, body_params_rows=1393
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 2576833822705709: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 48; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-49

- slug: video-49
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1CZhGjbJuu/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 2011705146085502 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video049/v049.mp4; 2583999 B; SHA-256: bae87cec2f1854054c529f0c3f14d22ebf8ae86d32bab53fa5ffa34a9fb09f89
- tracked-data location: ~/workspace/video-mocap/video049/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=537, face_mesh=536, blendshapes=536, eyes_lips=536, hands_frames=0, body_params_rows=537
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 2011705146085502: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 49; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-50

- slug: video-50
- title/caption: Kasha Vannessa Johnson — Todays reminder to shake that ass 🍑 trust me it always makes things feel better 😂😂😂
- profile/performer: Kasha Vannessa Johnson
- share URL: https://www.facebook.com/share/r/1EEoxsuFZ9/
- canonical URL: https://www.facebook.com/reel/7927963057247935
- numeric ID: 7927963057247935 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video050/v050.mp4; SHA-256: da16b8ab9553b596f380e3fa4b50c4939721a4d1526092d494a5fbb915955edf
- tracked-data location: ~/workspace/video-mocap/video050/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=1192
- render/output files: kiriko: v50-kiriko-retarget.glb (47974772 B, sha256 5f87b668069a…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 50; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-51

- slug: video-51
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1CanyCCRwn/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 1700013287305335 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video051/v051.mp4; 9568406 B; SHA-256: baa61b2f7872a08cfdee3d6737bbb7b112e42b484fcb37795ca7655f563b6455
- tracked-data location: ~/workspace/video-mocap/video051/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=2614, face_mesh=10, blendshapes=10, eyes_lips=10, hands_frames=480, body_params_rows=3053
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 1700013287305335: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 51; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-52

- slug: video-52
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/v/1DANcEqDz2/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 893416328381821 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video052/v052.mp4; 16323554 B; SHA-256: b11b859335e0cef22181deadf17c5d1d29c284f98b50b5e7bf19164af72aeded
- tracked-data location: ~/workspace/video-mocap/video052/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=2047, face_mesh=1276, blendshapes=1276, eyes_lips=1276, hands_frames=1565, body_params_rows=2154
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 893416328381821: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 52; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-53

- slug: video-53
- title/caption: Twerk for life  mama Africa — 😩😩😩
- profile/performer: Twerk for life  mama Africa
- share URL: https://www.facebook.com/share/v/1C8akqX2PP/
- canonical URL: https://www.facebook.com/reel/1545159307061302
- numeric ID: 1545159307061302 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video053/v053.mp4; SHA-256: a9493b34932bc02bdf236941108b7f7b5b97e8fb85042f1152b5f5ed0721b4a9
- tracked-data location: ~/workspace/video-mocap/video053/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=175
- render/output files: kiriko: v53-kiriko-retarget.glb (40728676 B, sha256 462b57a975d1…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 53; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-54

- slug: video-54
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1DfGBXvD34/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 2545098445947587 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video054/v054.mp4; 2015851 B; SHA-256: 8c30de84b378e97f046524685cd9879ed9623ad3b8a52f228e1b826a1015031f
- tracked-data location: ~/workspace/video-mocap/video054/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=448, face_mesh=0, blendshapes=0, eyes_lips=0, hands_frames=48, body_params_rows=450
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 2545098445947587: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 54; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-55

- slug: video-55
- title/caption: Meghan Miller — Twerk around the clubbbb🕺🏻🕺🏻 #music #dance #shakeitup #shaking #twerking #club #vibes #fblifestyle
- profile/performer: Meghan Miller
- share URL: https://www.facebook.com/share/r/1Ey8psQ7D7/
- canonical URL: https://www.facebook.com/reel/1355662103221083
- numeric ID: 1355662103221083 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video055/v055.mp4; SHA-256: 36e851f6e3f3c6afdd1ca29db2cda44bcea917db40608a6c324692e05b221ea4
- tracked-data location: ~/workspace/video-mocap/video055/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=200
- render/output files: kiriko: v55-kiriko-retarget.glb (40891208 B, sha256 d4c49d8552d7…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 55; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-56

- slug: video-56
- title/caption: Leaira Roberts — 🤠 Heauxdown Twerk Tabata Soulaira Studios CC for deets @highlight
- profile/performer: Leaira Roberts
- share URL: https://www.facebook.com/share/r/1FWFNMCyqg/
- canonical URL: https://www.facebook.com/reel/802318819104121
- numeric ID: 802318819104121 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video056/v056.mp4; SHA-256: dcc5f9ddccd1c2a8ca5d1d4fd6910c893b6a0d115c861ec5d8a5d05c94ea2a47
- tracked-data location: ~/workspace/video-mocap/video056/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=889
- render/output files: kiriko: v56-kiriko-retarget.glb (45846528 B, sha256 ed4f1d2fa609…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 56; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-57

- slug: video-57
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1A7RyNaJjK/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 683417310993857 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video057/v057.mp4; 1415773 B; SHA-256: 8cca4d523bb5c32410f87d934d19fe29f36e514e47e024bc55eedbded67352c0
- tracked-data location: ~/workspace/video-mocap/video057/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=236, face_mesh=0, blendshapes=0, eyes_lips=0, hands_frames=0, body_params_rows=255
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 683417310993857: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 57; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-58

- slug: video-58
- title/caption: 𝑮𝒓𝒐𝒐𝒗𝒆𝒔 𝑻𝒘𝒆𝒓𝒌 — @ron_gtc @karen romero58
- profile/performer: 𝑮𝒓𝒐𝒐𝒗𝒆𝒔 𝑻𝒘𝒆𝒓𝒌
- share URL: https://www.facebook.com/share/r/1MsVXvsk9i/
- canonical URL: https://www.facebook.com/reel/165905586613561
- numeric ID: 165905586613561 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video058/v058.mp4; SHA-256: 0808c92de22fbf9ed6959a23004daefa9252d9d3e2631f5db68801fddd44ddcc
- tracked-data location: ~/workspace/video-mocap/video058/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=193
- render/output files: kiriko: v58-kiriko-retarget.glb (40857412 B, sha256 6ac96989c2fd…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 58; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-59

- slug: video-59
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/19e7Jx8LVQ/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 1072109028837727 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video059/v059.mp4; 2377822 B; SHA-256: 13bb4caec9c67f48b9dc7517f35b29a2bfbe9b95af4d1ae0dbefb71c9c8955eb
- tracked-data location: ~/workspace/video-mocap/video059/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=450, face_mesh=0, blendshapes=0, eyes_lips=0, hands_frames=378, body_params_rows=450
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 1072109028837727: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 59; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-60

- slug: video-60
- title/caption: Cristian dennis — Megan Thee Stallion love u down i don’t think any Halloween party will ever top this night i had w/ Chicas Divertidas Tequila so i’m posting this again 👏🏾😭 couldn’t make it hottieween this year but ta …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: Cristian dennis
- share URL: https://www.facebook.com/share/r/1CBpE9bf4p/
- canonical URL: https://www.facebook.com/reel/2694596507666111
- numeric ID: 2694596507666111 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video060/v060.mp4; SHA-256: 7a2f36abcbc8aeb8764083b4e2b36fcc47fff63bf2c8cfad64ff460406785049
- tracked-data location: ~/workspace/video-mocap/video060/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=448
- render/output files: adri: v60-adri-retarget.glb (93227256 B, sha256 04935df1f323…); kiriko: v60-kiriko-retarget.glb (41772852 B, sha256 bad671787c9f…); laezel: v60-laezel-retarget.glb (11147012 B, sha256 c5739d927eac…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 60; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-61

- slug: video-61
- title/caption: Angel Fernandez — Would you betray the human race for a Na’vi?
- profile/performer: Angel Fernandez
- share URL: https://www.facebook.com/share/r/19ab3LTCDJ/
- canonical URL: https://www.facebook.com/reel/2038557120190112
- numeric ID: 2038557120190112 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video061/v061.mp4; SHA-256: 84ee985fe9ad11b4b5ef0d386c7a792547a698a0287b15a0ecde1b07bb2cec76
- tracked-data location: ~/workspace/video-mocap/video061/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=105
- render/output files: adri: v61-adri-retarget.glb (89073488 B, sha256 c16104dc0c2b…); kiriko: v61-kiriko-retarget.glb (40226640 B, sha256 f0398c88d4a0…); laezel: v61-laezel-retarget.glb (7877580 B, sha256 c636c4d6678a…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 61; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-62

- slug: video-62
- title/caption: 重谷 ほたる — 短パンパンポリス👮
- profile/performer: 重谷 ほたる
- share URL: https://www.facebook.com/share/r/1HSrNFdgT7/
- canonical URL: https://www.facebook.com/reel/2340165373392450
- numeric ID: 2340165373392450 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video062/v062.mp4; SHA-256: 849ea6f5d1100d83c2ce1475c82b4f6be83e13d7ebb414a95e3ac654b86647cf
- tracked-data location: ~/workspace/video-mocap/video062/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=228
- render/output files: adri: v62-adri-retarget.glb (91302100 B, sha256 977027260ac9…); kiriko: v62-kiriko-retarget.glb (41057668 B, sha256 c145c0ca149f…); laezel: v62-laezel-retarget.glb (9774508 B, sha256 8fb2a0e89365…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 62; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-63

- slug: video-63
- title/caption: Ke� — Cook A Chicken Caesar Wrap 🤤🥗 MY Way ! #Reels #fyp #lunchideas #EasyMeals
- profile/performer: Ke�
- share URL: https://www.facebook.com/share/r/1CiofutqyH/
- canonical URL: https://www.facebook.com/reel/28260292573656815
- numeric ID: 28260292573656815 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video063/v063.mp4; SHA-256: 4f1439837c102182c2b79cd15b7c33ad2645ec7b67cac42d5cec525b902fd7d6
- tracked-data location: ~/workspace/video-mocap/video063/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=871
- render/output files: adri: v63-adri-retarget.glb (89861196 B, sha256 3f9e64382ef5…); kiriko: v63-kiriko-retarget.glb (40514484 B, sha256 516647d8d0d8…); laezel: v63-laezel-retarget.glb (8743336 B, sha256 985d8df479f0…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 63; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-64

- slug: video-64
- title/caption: Calypsodreamsss
- profile/performer: Calypsodreamsss
- share URL: https://www.facebook.com/share/r/1De2JTxjup/
- canonical URL: https://www.facebook.com/reel/1845763316782789
- numeric ID: 1845763316782789 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video064/v064.mp4; SHA-256: f25ce5d9cb8704f841b2d08b8da898803974a5bbb7d5e6f708e10ed9fc6b8934
- tracked-data location: ~/workspace/video-mocap/video064/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=292
- render/output files: adri: v64-adri-retarget.glb (92662528 B, sha256 bba6010c4cbe…); kiriko: v64-kiriko-retarget.glb (41555876 B, sha256 a7a64302e991…); laezel: v64-laezel-retarget.glb (10745316 B, sha256 7b69705d662f…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 64; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-65

- slug: video-65
- title/caption: therealredkokaine
- profile/performer: therealredkokaine
- share URL: https://www.facebook.com/share/r/1dA1m4ffUn/
- canonical URL: https://www.facebook.com/reel/2660515561049255
- numeric ID: 2660515561049255 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video065/v065.mp4; SHA-256: cf40acd83a7796ddde9ac18929e9589fd4386781b65dc208e42de98aa006cf9b
- tracked-data location: ~/workspace/video-mocap/video065/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=138
- render/output files: adri: v65-adri-retarget.glb (89703936 B, sha256 fa7afc1deff1…); kiriko: v65-kiriko-retarget.glb (40462260 B, sha256 aa61c215b9bd…); laezel: v65-laezel-retarget.glb (8635400 B, sha256 2db72ee96d54…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 65; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-66

- slug: video-66
- title/caption: Jane Doee — No costume? Throw on some lingerie 😭🤣
- profile/performer: Jane Doee
- share URL: https://www.facebook.com/share/r/19qYsUaPwc/
- canonical URL: https://www.facebook.com/reel/1119673113874947
- numeric ID: 1119673113874947 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video066/v066.mp4; SHA-256: 52fc335d8fc6b85c11e7eebebd9c1711cce9aabbf6932ce1f9e2ec008a4c174c
- tracked-data location: ~/workspace/video-mocap/video066/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=179
- render/output files: adri: v66-adri-retarget.glb (90401328 B, sha256 e729c616eb2e…); kiriko: v66-kiriko-retarget.glb (40721508 B, sha256 b393c6dab3db…); laezel: v66-laezel-retarget.glb (9127260 B, sha256 522dc78b384c…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 66; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-67

- slug: video-67
- title/caption: Das.573
- profile/performer: Das.573
- share URL: https://www.facebook.com/share/r/1TNsLmKmw6/
- canonical URL: https://www.facebook.com/reel/1584509443028200
- numeric ID: 1584509443028200 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video067/v067.mp4; SHA-256: d8f507a3ce5140b6adc2f8f1a227fd7ae5a26f5ef4f314ae21d883d6dba03121
- tracked-data location: ~/workspace/video-mocap/video067/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=225
- render/output files: adri: v67-adri-retarget.glb (91373292 B, sha256 d0b82db57413…); kiriko: v67-kiriko-retarget.glb (41089076 B, sha256 0dce369740af…); laezel: v67-laezel-retarget.glb (9822848 B, sha256 7b799d20587a…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 67; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-68

- slug: video-68
- title/caption: Lisa August
- profile/performer: Lisa August
- share URL: https://www.facebook.com/share/r/1c3YeaiwjP/
- canonical URL: https://www.facebook.com/reel/1593213035760391
- numeric ID: 1593213035760391 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video068/v068.mp4; SHA-256: 77d397d20a538b5abeeef264ce0d39fa13e23ba0a2226c03fd838ef924982133
- tracked-data location: ~/workspace/video-mocap/video068/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=131
- render/output files: adri: v68-adri-retarget.glb (89571324 B, sha256 2f064190614b…); kiriko: v68-kiriko-retarget.glb (40412296 B, sha256 1025440eefdb…); laezel: v68-laezel-retarget.glb (8534272 B, sha256 944ef3bdd3f0…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 68; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-69

- slug: video-69
- title/caption: C0y0 — Love catching a vibe at the grocery store 💜 #VibeCheck #chud #trollvideo #dancereels #reelsvideoシ #reelsviral #facebookreelsviral #facebookvideo
- profile/performer: C0y0
- share URL: https://www.facebook.com/share/r/19qVmKUMJW/
- canonical URL: https://www.facebook.com/reel/1094127063615262
- numeric ID: 1094127063615262 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video069/v069.mp4; SHA-256: ac31ae016563cae37a74a8e124afe72e354c8f69db4d66bcf83350831bd79d76
- tracked-data location: ~/workspace/video-mocap/video069/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=117
- render/output files: adri: v69-adri-retarget.glb (89267124 B, sha256 73d2239b4602…); kiriko: v69-kiriko-retarget.glb (40298056 B, sha256 a45e40bf4cbc…); laezel: v69-laezel-retarget.glb (8148616 B, sha256 77ea46a5e9e4…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 69; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-70

- slug: video-70
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1Ch58rrL6r/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 1130322939383143 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video070/v070.mp4; 654067 B; SHA-256: 7c2f1174df713d9e705193263f3c6697d01ad9b63409d6f58e792f7737cb22fa
- tracked-data location: ~/workspace/video-mocap/video070/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=259, face_mesh=259, blendshapes=259, eyes_lips=259, hands_frames=187, body_params_rows=259
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 1130322939383143: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 70; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-71

- slug: video-71
- title/caption: Bounce Back Body — It’s Monday! Let’s Work! All gas no EXCUSES! Day 1 is TODAY. Auntie With The Abs — let's work. DAY 1: Weighted Core + Stability 3 sets of each. Rest 45–60 seconds between sets. Controlled reps, brace  …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: Bounce Back Body
- share URL: https://www.facebook.com/share/r/183frjCBah/
- canonical URL: https://www.facebook.com/reel/1453764726896775
- numeric ID: 1453764726896775 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video071/v071.mp4; SHA-256: d7cf6c9a4d2e34c22c516016dc80e43f4d02fd35d510dc9f33c9bad3c4d87d45
- tracked-data location: ~/workspace/video-mocap/video071/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=942
- render/output files: adri: v71-adri-retarget.glb (105128672 B, sha256 55e1428fa057…); kiriko: v71-kiriko-retarget.glb (46181572 B, sha256 93b46a00f7cc…); laezel: v71-laezel-retarget.glb (19655204 B, sha256 91adc77a02fa…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 71; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-72

- slug: video-72
- title/caption: Chimocurves — #tbt❤️ #bahamas 🇧🇸
- profile/performer: Chimocurves
- share URL: https://www.facebook.com/share/v/1EbRrrUqCr/
- canonical URL: https://www.facebook.com/reel/1382425698281462
- numeric ID: 1382425698281462 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video072/v072.mp4; SHA-256: acca6316617aeff68817f1c0de7ec32a4da0702c463fcff6a79373c2e89cc256
- tracked-data location: ~/workspace/video-mocap/video072/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=548
- render/output files: adri: v72-adri-retarget.glb (97129744 B, sha256 9929a5859a51…); kiriko: v72-kiriko-retarget.glb (43224724 B, sha256 4c1336c2bfaa…); laezel: v72-laezel-retarget.glb (13939756 B, sha256 80da50a59c17…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 72; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-73

- slug: video-73
- title/caption: Ashleigh Summers — #lsuhoco
- profile/performer: Ashleigh Summers
- share URL: https://www.facebook.com/share/r/1DfSB1sNAx/
- canonical URL: https://www.facebook.com/reel/1597438874789543
- numeric ID: 1597438874789543 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video073/v073.mp4; SHA-256: 0c7956233090e13dd846e4f837955a903e5dc052e6989ed3f169264d41a1b0c4
- tracked-data location: ~/workspace/video-mocap/video073/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=132
- render/output files: adri: v73-adri-retarget.glb (89590512 B, sha256 49ffd7dcd060…); kiriko: v73-kiriko-retarget.glb (40416660 B, sha256 13470585bdb3…); laezel: v73-laezel-retarget.glb (8551352 B, sha256 463dd7406a69…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 73; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-74

- slug: video-74
- title/caption: jaylapage
- profile/performer: jaylapage
- share URL: https://www.facebook.com/share/r/19iVtqCyoD/
- canonical URL: https://www.facebook.com/reel/28793932290215020
- numeric ID: 28793932290215020 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video074/v074.mp4; SHA-256: ff0a5dd93330209415aae9beb0bb4207957d56c38be89b1d4f814edaa6fa6e3a
- tracked-data location: ~/workspace/video-mocap/video074/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=75
- render/output files: adri: v74-adri-retarget.glb (88300044 B, sha256 ded832f4c96f…); kiriko: v74-kiriko-retarget.glb (39940164 B, sha256 cd51357c4f41…); laezel: v74-laezel-retarget.glb (6774468 B, sha256 609fbcf1dfe6…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 74; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-75

- slug: video-75
- title/caption: Bby6lckk — #BBY6LCKK
- profile/performer: Bby6lckk
- share URL: https://www.facebook.com/share/r/1DzgMPVX6i/
- canonical URL: https://www.facebook.com/reel/1029563322884181
- numeric ID: 1029563322884181 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video075/v075.mp4; SHA-256: d5d048d7709aaa02504556a2565c6a3efad891953ef1e08737d2945aa83d27f6
- tracked-data location: ~/workspace/video-mocap/video075/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=203
- render/output files: adri: v75-adri-retarget.glb (90665728 B, sha256 f309d8234d79…); kiriko: v75-kiriko-retarget.glb (40815396 B, sha256 0c1028a8b8b0…); laezel: v75-laezel-retarget.glb (9319240 B, sha256 8adbe5fb926b…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 75; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-76

- slug: video-76
- title/caption: D’anna Stewart — Me and October with my Christmas tree already up 😌🎄 I love this 9 foot tree. It comes with the lights attached and it was super simple to put up! Link here ➡️➡️➡️ https://link.amazon/B0jadaC84
- profile/performer: D’anna Stewart
- share URL: https://www.facebook.com/share/r/19cZEHysKG/
- canonical URL: https://www.facebook.com/reel/1967331244228899
- numeric ID: 1967331244228899 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video076/v076.mp4; SHA-256: 51e498bc4c3ec32a3c49f44561f6cf356dd396b5a9c43e3dc776b9c6e4b1c7f1
- tracked-data location: ~/workspace/video-mocap/video076/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=333
- render/output files: kiriko: v76-kiriko-retarget.glb (41822344 B, sha256 d23ea224de5c…); laezel: v76-laezel-retarget.glb (11266472 B, sha256 02e51ec6fe7f…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 76; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-77

- slug: video-77
- title/caption: Galleryofalysee — Sorry yall this my last time doing this dance😭😭😂😂 I need to learn another #viralreelschallenge
- profile/performer: Galleryofalysee
- share URL: https://www.facebook.com/share/r/1KfTD4X7PX/
- canonical URL: https://www.facebook.com/reel/1528629989314883
- numeric ID: 1528629989314883 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video077/v077.mp4; SHA-256: 0fa4030f4c40b79a1dff9687edb5011e87015330c52ac233c278e79fdc6e8f66
- tracked-data location: ~/workspace/video-mocap/video077/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=218
- render/output files: adri: v77-adri-retarget.glb (91247200 B, sha256 b46c8ec82bce…); kiriko: v77-kiriko-retarget.glb (41031732 B, sha256 395d4e1b0ad9…); laezel: v77-laezel-retarget.glb (9730600 B, sha256 5829a0c2ce86…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 77; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-78

- slug: video-78
- title/caption: Samarafrancca — (:
- profile/performer: Samarafrancca
- share URL: https://www.facebook.com/share/r/19uni1pyH1/
- canonical URL: https://www.facebook.com/reel/1999272040767365
- numeric ID: 1999272040767365 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video078/v078.mp4; SHA-256: 68cd743670d6ca12a722e1762af0ed046ff6ff66b4fed3b3745f5afcec3e3054
- tracked-data location: ~/workspace/video-mocap/video078/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=88
- render/output files: kiriko: v78-kiriko-retarget.glb (40097584 B, sha256 ade3a8a6b4f5…); laezel: v78-laezel-retarget.glb (7381464 B, sha256 d943408e3830…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 78; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-79

- slug: video-79
- title/caption: Clara Frank — Proper hip relaxation helps relieve stress #fypシ #viralreelschallenge
- profile/performer: Clara Frank
- share URL: https://www.facebook.com/share/r/1JMfvqW64k/
- canonical URL: https://www.facebook.com/reel/926583847053429
- numeric ID: 926583847053429 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video079/v079.mp4; SHA-256: 8a73e6f7cde3a85780028a69ab6ab290f3688c8157bfdabd5b26a2ca5ef13bd6
- tracked-data location: ~/workspace/video-mocap/video079/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=517
- render/output files: kiriko: v79-kiriko-retarget.glb (43174660 B, sha256 fdac42d9d49b…); laezel: v79-laezel-retarget.glb (13837272 B, sha256 16278f58a83c…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 79; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-80

- slug: video-80
- title/caption: Maids Made
- profile/performer: Maids Made
- share URL: https://www.facebook.com/share/r/1CCDAwiQcZ/
- canonical URL: https://www.facebook.com/reel/1122940893554031
- numeric ID: 1122940893554031 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video080/v080.mp4; SHA-256: 1f7279e30834ae718c3837a5bcb43f21001e05125b58f2563f856a6dab3f40ed
- tracked-data location: ~/workspace/video-mocap/video080/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=201
- render/output files: adri: v80-adri-retarget.glb (90912780 B, sha256 708f3da44e70…); kiriko: v80-kiriko-retarget.glb (40914612 B, sha256 c6f9df578dc7…); laezel: v80-laezel-retarget.glb (9494952 B, sha256 f2680f075d23…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 80; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-81

- slug: video-81
- title/caption: Lewa.janay — I’m gonna keep shinning🤩 #calisthenics #gymgirly #strongwomen #manifestation #letsgo
- profile/performer: Lewa.janay
- share URL: https://www.facebook.com/share/r/1JpmnNi5N9/
- canonical URL: https://www.facebook.com/reel/1631999781780507
- numeric ID: 1631999781780507 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video081/v081.mp4; SHA-256: 3e60db4e89b06054f05a4179191fd54ef2905a3b1767b708a652ac527a34b9f9
- tracked-data location: ~/workspace/video-mocap/video081/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=121
- render/output files: adri: v81-adri-retarget.glb (89379324 B, sha256 0fd6a4050f7a…); kiriko: v81-kiriko-retarget.glb (40340896 B, sha256 dc3806fa11b8…); laezel: v81-laezel-retarget.glb (8398964 B, sha256 425b1b193f07…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 81; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-82

- slug: video-82
- title/caption: MsTee
- profile/performer: MsTee
- share URL: https://www.facebook.com/share/r/19py9iAZ5C/
- canonical URL: https://www.facebook.com/reel/4449437865327778
- numeric ID: 4449437865327778 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video082/v082.mp4; SHA-256: cf2f84e34a40249f5821f9fbf71b97b0bc597129c54e9f87a142b346470e3159
- tracked-data location: ~/workspace/video-mocap/video082/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=519
- render/output files: adri: v82-adri-retarget.glb (97033608 B, sha256 e9625932f2ee…); kiriko: v82-kiriko-retarget.glb (43195296 B, sha256 38a78b0471b2…); laezel: v82-laezel-retarget.glb (13864708 B, sha256 cce99987fd8f…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 82; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-83

- slug: video-83
- title/caption: The Mafiaa Edge
- profile/performer: The Mafiaa Edge
- share URL: https://www.facebook.com/share/r/18a1fuFoGL/
- canonical URL: https://www.facebook.com/reel/1426433096136836
- numeric ID: 1426433096136836 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video083/v083.mp4; SHA-256: e84e408b1ab97234abe1db711daa3444582cdb825a987fb74e32b45705d828d2
- tracked-data location: ~/workspace/video-mocap/video083/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=164
- render/output files: adri: v83-adri-retarget.glb (90202840 B, sha256 6e29d90e5f6e…); kiriko: v83-kiriko-retarget.glb (40644516 B, sha256 f39f8ad33663…); laezel: v83-laezel-retarget.glb (8988064 B, sha256 0b36daf5a1b3…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 83; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-84

- slug: video-84
- title/caption: Bby3miily
- profile/performer: Bby3miily
- share URL: https://www.facebook.com/share/r/1Euz9XSB9S/
- canonical URL: https://www.facebook.com/reel/976574302182330
- numeric ID: 976574302182330 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video084/v084.mp4; SHA-256: 0bc71e9e504141e3185dd09c19b0509b3ef3845e56930a885c0f6f1bf3ea4d2f
- tracked-data location: ~/workspace/video-mocap/video084/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=149
- render/output files: adri: v84-adri-retarget.glb (89901516 B, sha256 1464344b03cf…); kiriko: v84-kiriko-retarget.glb (40537464 B, sha256 d22d1921d423…); laezel: v84-laezel-retarget.glb (8772656 B, sha256 1d6cc81c492e…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 84; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-85

- slug: video-85
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1DrPUnbgwk/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 2288844618622801 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video085/v085.mp4; 2437941 B; SHA-256: 3b50cc885db2fdff1e47ba48416da7d990e435142faa1e94f17968d80cf8fe25
- tracked-data location: ~/workspace/video-mocap/video085/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=272, face_mesh=88, blendshapes=88, eyes_lips=88, hands_frames=224, body_params_rows=272
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 2288844618622801: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 85; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-86

- slug: video-86
- title/caption: GorgeousRain Cannon — “No relationship, no stress, no explanations. Just vibes and my way. 💅🏽” “Single by choice, spoiled by me, and enjoying every minute of it. 🥂”
- profile/performer: GorgeousRain Cannon
- share URL: https://www.facebook.com/share/r/19qc6pRCmr/
- canonical URL: https://www.facebook.com/reel/1670300617811346
- numeric ID: 1670300617811346 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video086/v086.mp4; SHA-256: 658b00910a8fabe4a25c3e6b0e7eef6375802ddd6d7a72bcbb0773cf16f24458
- tracked-data location: ~/workspace/video-mocap/video086/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=60
- render/output files: adri: v86-adri-retarget.glb (88098900 B, sha256 86210e9acfeb…); kiriko: v86-kiriko-retarget.glb (39903432 B, sha256 e412cfdb8a76…); laezel: v86-laezel-retarget.glb (6629216 B, sha256 f28177383299…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 86; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-87

- slug: video-87
- title/caption: Janyshialaashay — . #viral #Trend #TikTok #dance #for you
- profile/performer: Janyshialaashay
- share URL: https://www.facebook.com/share/r/19rRtYhkDX/
- canonical URL: https://www.facebook.com/reel/1803289613924696
- numeric ID: 1803289613924696 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video087/v087.mp4; SHA-256: 15e026e6cbe7d01e5242f0bf46d94350f40c5c00b306ef361e5b9ad7582892c0
- tracked-data location: ~/workspace/video-mocap/video087/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=140
- render/output files: adri: v87-adri-retarget.glb (89745924 B, sha256 072efead0540…); kiriko: v87-kiriko-retarget.glb (40473636 B, sha256 9a3743a56b6f…); laezel: v87-laezel-retarget.glb (8659264 B, sha256 2b683986bf05…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 87; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-88

- slug: video-88
- title/caption: Bria Loren — Been putting in WORK lately 💪🏽🔥 But I’ve been thinking… what if I let y’all train with me FREE for 7 days? 👀 Would you be down? 👇🏽 #fypシ゚viralシ #gymmotivation #facebookreelsviral
- profile/performer: Bria Loren
- share URL: https://www.facebook.com/share/r/1GjnZfd8bR/
- canonical URL: https://www.facebook.com/reel/1606131361003439
- numeric ID: 1606131361003439 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video088/v088.mp4; SHA-256: e22b92adc95aa4e95d658fb3daa25edd8c168081c6894fb684dff993b3d83355
- tracked-data location: ~/workspace/video-mocap/video088/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=484
- render/output files: adri: v88-adri-retarget.glb (96360784 B, sha256 c6bfc513bf50…); kiriko: v88-kiriko-retarget.glb (42938644 B, sha256 6ae817757732…); laezel: v88-laezel-retarget.glb (13390272 B, sha256 d14a52f1d9a3…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 88; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-89

- slug: video-89
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/19dUf6WV5c/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 1712752400462329 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video089/v089.mp4; 1502652 B; SHA-256: 0c818c1c5a7349d9bb5841134571d9073984a85b70a5e22b4fcbe9e87b8c9839
- tracked-data location: ~/workspace/video-mocap/video089/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=191, face_mesh=83, blendshapes=83, eyes_lips=83, hands_frames=111, body_params_rows=191
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 1712752400462329: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 89; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-90

- slug: video-90
- title/caption: Ke� — Cook Some Pork Chops With Me 😋🔥🍛My Way! • • • #porkchops #dinnerideas #cookingwithkeke #fyp #foodie #pork #greenbeans
- profile/performer: Ke�
- share URL: https://www.facebook.com/share/r/1DVXD1391g/
- canonical URL: https://www.facebook.com/reel/2179604859634338
- numeric ID: 2179604859634338 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video090/v090.mp4; SHA-256: e760573962c1617677b5e79503f00760fe861cd9bb8557e61860388f0f4b629f
- tracked-data location: ~/workspace/video-mocap/video090/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=860
- render/output files: adri: v90-adri-retarget.glb (91266408 B, sha256 2d47b529fc08…); kiriko: v90-kiriko-retarget.glb (41043348 B, sha256 36d6c05e170e…); laezel: v90-laezel-retarget.glb (9749792 B, sha256 10f4ab15ac70…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 90; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-91

- slug: video-91
- title/caption: makyia00
- profile/performer: makyia00
- share URL: https://www.facebook.com/share/r/1d1UAr5UfX/
- canonical URL: https://www.facebook.com/reel/1439020435082422
- numeric ID: 1439020435082422 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video091/v091.mp4; SHA-256: 5f647b781e6016b9a7b141fa895f96e9ba109a04d03331fca014af22a1983097
- tracked-data location: ~/workspace/video-mocap/video091/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=154
- render/output files: adri: v91-adri-retarget.glb (89972584 B, sha256 9331b3c24036…); kiriko: v91-kiriko-retarget.glb (40559076 B, sha256 5accccda3735…); laezel: v91-laezel-retarget.glb (8821724 B, sha256 f0ca8eefcd05…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 91; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-92

- slug: video-92
- title/caption: hearteyesfordez
- profile/performer: hearteyesfordez
- share URL: https://www.facebook.com/share/r/1DjcP48isj/
- canonical URL: https://www.facebook.com/reel/1363477589284678
- numeric ID: 1363477589284678 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video092/v092.mp4; SHA-256: 672ab1df6e0f6cdc421e9a577bb6038200923729b99fc3ccc612c80053a33b17
- tracked-data location: ~/workspace/video-mocap/video092/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=75
- render/output files: adri: v92-adri-retarget.glb (88492804 B, sha256 61af9c14da29…); kiriko: v92-kiriko-retarget.glb (40012564 B, sha256 9baaf6ed7b6a…); laezel: v92-laezel-retarget.glb (7046656 B, sha256 9ed13252adae…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 92; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-93

- slug: video-93
- title/caption: academia.kig
- profile/performer: academia.kig
- share URL: https://www.facebook.com/share/r/1Cq8DNJXKT/
- canonical URL: https://www.facebook.com/reel/1870191620824724
- numeric ID: 1870191620824724 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video093/v093.mp4; SHA-256: dace95f5553fdaa444e0f1eb5d84f868c2de28ef8b0da45de67bbbb3ab4cd1f9
- tracked-data location: ~/workspace/video-mocap/video093/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=951
- render/output files: adri: v93-adri-retarget.glb (105317068 B, sha256 75681e6c2739…); kiriko: v93-kiriko-retarget.glb (46290680 B, sha256 ebb346986984…); laezel: v93-laezel-retarget.glb (19806292 B, sha256 38f684632654…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 93; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-94

- slug: video-94
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1FHisv1PVp/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 4504925726392306 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video094/v094.mp4; 1113814 B; SHA-256: 5e75cadd7e920181d51fba55d21e782de350ce6a003e3243bc6cef722824a292
- tracked-data location: ~/workspace/video-mocap/video094/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=229, face_mesh=44, blendshapes=44, eyes_lips=44, hands_frames=188, body_params_rows=230
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 4504925726392306: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 94; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-95

- slug: video-95
- title/caption: Porshafitness — Beginner guide to glutes! #gym #motivation
- profile/performer: Porshafitness
- share URL: https://www.facebook.com/share/r/1DXMxfT1hk/
- canonical URL: https://www.facebook.com/reel/4634380256780711
- numeric ID: 4634380256780711 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video095/v095.mp4; SHA-256: 7237cc1da709db951c362f5bcef7664cd595fa2572f4c06a6798ee587d43397d
- tracked-data location: ~/workspace/video-mocap/video095/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=277
- render/output files: adri: v95-adri-retarget.glb (92304504 B, sha256 f81a98d3cff9…); kiriko: v95-kiriko-retarget.glb (41429556 B, sha256 dbaaf85234e9…); laezel: v95-laezel-retarget.glb (10488144 B, sha256 e38cafdc7326…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 95; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-96

- slug: video-96
- title/caption: Porshafitness — Save this to help with hip mobility! #inspiration
- profile/performer: Porshafitness
- share URL: https://www.facebook.com/share/r/1HZYTF72M8/
- canonical URL: https://www.facebook.com/reel/2393081031447892
- numeric ID: 2393081031447892 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video096/v096.mp4; SHA-256: 2bf009d7bf8f2cf5ffeef2212abe12bbf3a30fbccadc9b119159c5da6e0d70af
- tracked-data location: ~/workspace/video-mocap/video096/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=312
- render/output files: adri: v96-adri-retarget.glb (92958136 B, sha256 942e8b810c5f…); kiriko: v96-kiriko-retarget.glb (41672740 B, sha256 65c5916a45e7…); laezel: v96-laezel-retarget.glb (10954848 B, sha256 fedb622c897d…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 96; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-97

- slug: video-97
- title/caption: Kalemlikesalem — day 50 🚫🍾😇
- profile/performer: Kalemlikesalem
- share URL: https://www.facebook.com/share/r/1E2pryQGJg/
- canonical URL: https://www.facebook.com/reel/2179181603033637
- numeric ID: 2179181603033637 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video097/v097.mp4; SHA-256: 713ece5ae354efb7cc9b86fc2f58e74b74a6f80764a08e54d44114ae805bcf20
- tracked-data location: ~/workspace/video-mocap/video097/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=350
- render/output files: adri: v97-adri-retarget.glb (93765544 B, sha256 073bb1f20b6c…); kiriko: v97-kiriko-retarget.glb (41961716 B, sha256 5bc54283edba…); laezel: v97-laezel-retarget.glb (11531368 B, sha256 98fd5971bdd5…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 97; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-98

- slug: video-98
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1LufuqBzKZ/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 1647423987394831 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video098/v098.mp4; 1298635 B; SHA-256: d1271fe4b5ac45be1b70080bcbac57cc706f6f5af11748655baaf0c9130271a4
- tracked-data location: ~/workspace/video-mocap/video098/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=319, face_mesh=307, blendshapes=307, eyes_lips=307, hands_frames=235, body_params_rows=319
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 1647423987394831: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 98; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-99

- slug: video-99
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1Fx1QPPjnD/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 28969319499330908 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video099/v99.mp4; 11136405 B; SHA-256: 82ce40b1df3ae338f771bfd03d7da814dbd7db338dc754dd116d62858c536b9f
- tracked-data location: ~/workspace/video-mocap/video099/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=985, face_mesh=3, blendshapes=3, eyes_lips=3, hands_frames=125, body_params_rows=1544
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 28969319499330908: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 99; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-100

- slug: video-100
- title/caption: jeseiii
- profile/performer: jeseiii
- share URL: https://www.facebook.com/share/r/1H9gYJQc7c/
- canonical URL: https://www.facebook.com/reel/1972678663351278
- numeric ID: 1972678663351278 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video100/v100.mp4; SHA-256: 3d4f40af183322a768a58b5a10051c61a093df32e087a9e2168dce0d85945ae8
- tracked-data location: ~/workspace/video-mocap/video100/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=201
- render/output files: adri: v100-adri-retarget.glb (90915312 B, sha256 acb529b22d88…); kiriko: v100-kiriko-retarget.glb (40908748 B, sha256 20c673165b5b…); laezel: v100-laezel-retarget.glb (9500016 B, sha256 7b38c795593c…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 100; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-101

- slug: video-101
- title/caption: Happiness Zungu — Don’t forget to skip 🌸 same girl different days and outfits #fypシ゚viralシ #skippingropechallenge #trendingreelsvideo #gymlifefitnessmotivation
- profile/performer: Happiness Zungu
- share URL: https://www.facebook.com/share/r/1CoqZvGWj4/
- canonical URL: https://www.facebook.com/reel/1092117246692825
- numeric ID: 1092117246692825 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video101/v101.mp4; SHA-256: 4eec0f54ec721b3d2cf299004262cbcbefdb3cd721965898d9528cd33471ea55
- tracked-data location: ~/workspace/video-mocap/video101/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=379
- render/output files: adri: v101-adri-retarget.glb (94323028 B, sha256 e21e4ebf0372…); kiriko: v101-kiriko-retarget.glb (42172840 B, sha256 e3595cada938…); laezel: v101-laezel-retarget.glb (11929416 B, sha256 c6af62224f5e…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 101; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-102

- slug: video-102
- title/caption: Debbi Cuestas — 🎄😍 Ya se acerca la Navidad y yo ya ando buscando mi árbol. ¡Creo que por fin encontré el indicado! ❤️🎄 Poco a poco les voy a ir compartiendo cómo voy decorando mi casita para esta Navidad. 🥰✨ Cuéntenm …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: Debbi Cuestas
- share URL: https://www.facebook.com/share/r/18cgnfVMzm/
- canonical URL: https://www.facebook.com/reel/1110325171866079
- numeric ID: 1110325171866079 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video102/v102.mp4; SHA-256: 446b96d6ac3ec38a2554b53534a087ec8f8f0e971aeb4c1acc1fee5d2d2e4b7b
- tracked-data location: ~/workspace/video-mocap/video102/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=709
- render/output files: adri: v102-adri-retarget.glb (100678104 B, sha256 723a95da970a…); kiriko: v102-kiriko-retarget.glb (44556652 B, sha256 8c03e4e9815a…); laezel: v102-laezel-retarget.glb (16472792 B, sha256 52ce3e2cd4fd…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 102; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-103

- slug: video-103
- title/caption: pigxmilk
- profile/performer: pigxmilk
- share URL: https://www.facebook.com/share/r/1HGw4JRfex/
- canonical URL: https://www.facebook.com/reel/2268872380345180
- numeric ID: 2268872380345180 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video103/v103.mp4; SHA-256: b4589dec0a09af1e35d8960d8825fb11c5c7ff2606f5098279a9c9e4131548f4
- tracked-data location: ~/workspace/video-mocap/video103/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=136
- render/output files: adri: v103-adri-retarget.glb (89667328 B, sha256 44cb1d36425f…); kiriko: v103-kiriko-retarget.glb (40443404 B, sha256 826afe18eef5…); laezel: v103-laezel-retarget.glb (8604464 B, sha256 1725e82775a3…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 103; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-104

- slug: video-104
- title/caption: Twinadime — Was uncle Lou wrong yall
- profile/performer: Twinadime
- share URL: https://www.facebook.com/share/r/1CcibRPcT4/
- canonical URL: https://www.facebook.com/reel/1243956607913855
- numeric ID: 1243956607913855 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video104/v104.mp4; SHA-256: 58883e0a35d8f8054cdb5056989f6ad804513f529639ca7e2d9b8457fc304fee
- tracked-data location: ~/workspace/video-mocap/video104/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=856
- render/output files: adri: v104-adri-retarget.glb (100129236 B, sha256 49e820fde62c…); kiriko: v104-kiriko-retarget.glb (44348896 B, sha256 4153de3c6e66…); laezel: v104-laezel-retarget.glb (16074780 B, sha256 7ab3716dd5d3…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 104; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-105

- slug: video-105
- title/caption: Miyah Tucker — HELL YEAAA actually. Time for mama to get my body back for the fourth time 😭
- profile/performer: Miyah Tucker
- share URL: https://www.facebook.com/reel/2340032860147156/?mibextid=9drbnH&s=yWDuG2&fs=e
- canonical URL: https://www.facebook.com/reel/2340032860147156
- numeric ID: 2340032860147156 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video105/v105.mp4; SHA-256: 4c0f2f7ac60539dfe6d0ae3e971457004e7b56af5db545606e1470c186fa9e29
- tracked-data location: ~/workspace/video-mocap/video105/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=173
- render/output files: adri: v105-adri-retarget.glb (90375532 B, sha256 a426ce8db38f…); kiriko: v105-kiriko-retarget.glb (40714372 B, sha256 c8e4b16efbe7…); laezel: v105-laezel-retarget.glb (9115756 B, sha256 fcc93656407c…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 105; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-106

- slug: video-106
- title/caption: Apôtre Benithe — Hi
- profile/performer: Apôtre Benithe
- share URL: https://www.facebook.com/share/r/1CkhNLvhHv/
- canonical URL: https://www.facebook.com/reel/1753811652389538
- numeric ID: 1753811652389538 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video106/v106.mp4; SHA-256: 7724a016282972ef60a939f1f570062a61007a94bb99538fcda6d18340982c74
- tracked-data location: ~/workspace/video-mocap/video106/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=234
- render/output files: adri: v106-adri-retarget.glb (91537200 B, sha256 23d93d2eeba9…); kiriko: v106-kiriko-retarget.glb (41147704 B, sha256 f6cce18bfa12…); laezel: v106-laezel-retarget.glb (9923756 B, sha256 473c2481a1ad…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 106; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-107

- slug: video-107
- title/caption: Scoobynero — Meat wey you steal dey sweet pass the one wey dem give you.
- profile/performer: Scoobynero
- share URL: https://www.facebook.com/reel/995716220232161/?mibextid=9drbnH&s=yWDuG2&fs=e
- canonical URL: https://www.facebook.com/reel/995716220232161
- numeric ID: 995716220232161 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video107/v107.mp4; SHA-256: ab5f29f1b641b057665aeded2da1bd8e3b570e452c7f18f03942cc8162f50c6e
- tracked-data location: ~/workspace/video-mocap/video107/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=653
- render/output files: adri: v107-adri-retarget.glb (96283872 B, sha256 94914eff7c1c…); kiriko: v107-kiriko-retarget.glb (42910020 B, sha256 0cf9d821b228…); laezel: v107-laezel-retarget.glb (13343108 B, sha256 c9d4015bd351…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 107; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-108

- slug: video-108
- title/caption: Nathalyjay — Del café, por si acaso” ☕️
- profile/performer: Nathalyjay
- share URL: https://www.facebook.com/share/r/1E1FLUi6Qt/
- canonical URL: https://www.facebook.com/reel/4415779752007297
- numeric ID: 4415779752007297 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video108/v108.mp4; SHA-256: b033791f28a6fa0b7f836c04519a2f03b8161e1000203351d50ed4c74d01a93c
- tracked-data location: ~/workspace/video-mocap/video108/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=109
- render/output files: adri: v108-adri-retarget.glb (89147500 B, sha256 4b15369ef964…); kiriko: v108-kiriko-retarget.glb (40255216 B, sha256 adc8b78228d2…); laezel: v108-laezel-retarget.glb (7983108 B, sha256 a999bbcaff7d…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 108; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-109

- slug: video-109
- title/caption: Lanie K
- profile/performer: Lanie K
- share URL: https://www.facebook.com/share/r/19YtuDwqgD/
- canonical URL: https://www.facebook.com/reel/1832349637943005
- numeric ID: 1832349637943005 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video109/v109.mp4; SHA-256: d82a0804a68dd801e7f368ee5acc8d29010c1ab09770355fbd3139151637b404
- tracked-data location: ~/workspace/video-mocap/video109/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=672
- render/output files: adri: v109-adri-retarget.glb (99879324 B, sha256 162ff82737cf…); kiriko: v109-kiriko-retarget.glb (44244968 B, sha256 54579c2e6169…); laezel: v109-laezel-retarget.glb (15915276 B, sha256 4632b5e4137e…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 109; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-110

- slug: video-110
- title/caption: LoviNia
- profile/performer: LoviNia
- share URL: https://www.facebook.com/share/r/18eY2eMKMm/
- canonical URL: https://www.facebook.com/reel/2309848346478022
- numeric ID: 2309848346478022 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video110/v110.mp4; SHA-256: 8c9127f92599207a13ac678e51557d320202fd2609e9f901cfa2a26e0c3a8393
- tracked-data location: ~/workspace/video-mocap/video110/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=146
- render/output files: adri: v110-adri-retarget.glb (89861200 B, sha256 69b592d59c8f…); kiriko: v110-kiriko-retarget.glb (40516356 B, sha256 cef572af4346…); laezel: v110-laezel-retarget.glb (8741464 B, sha256 a0553a373e06…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 110; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-111

- slug: video-111
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1CrJr67a3n/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 1417213137274107 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video111/v111.mp4; 3748474 B; SHA-256: bd2dec7712746402734382c728008fd88170a92c320a4efdeadf49c7a67eee25
- tracked-data location: ~/workspace/video-mocap/video111/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=373, face_mesh=353, blendshapes=353, eyes_lips=353, hands_frames=264, body_params_rows=376
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 1417213137274107: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 111; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-112

- slug: video-112
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1F5BX2R5GB/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 1126034766576225 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video112/v112.mp4; 3883330 B; SHA-256: 220b35b9fda8edea5c2a6392a611062abe0df9e5529ef6bdbac6c79fa8738d7d
- tracked-data location: ~/workspace/video-mocap/video112/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=525, face_mesh=58, blendshapes=58, eyes_lips=58, hands_frames=184, body_params_rows=588
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 1126034766576225: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 112; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-113

- slug: video-113
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1Cgov41whe/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 3700306950138753 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video113/v113.mp4; 1156107 B; SHA-256: b4bf81be48742dd127d1a00e0b195903e8ba71d3ed75d16641c29b569351bccb
- tracked-data location: ~/workspace/video-mocap/video113/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=355, face_mesh=0, blendshapes=0, eyes_lips=0, hands_frames=0, body_params_rows=355
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 3700306950138753: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 113; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-114

- slug: video-114
- title/caption: Regina Jackson — It’s time to pull out the real deal Jeans for this cool weather! What’s your favorite jeans? #wrangler #levis #bodacious
- profile/performer: Regina Jackson
- share URL: https://www.facebook.com/share/r/1Gh3PSfG73/
- canonical URL: https://www.facebook.com/reel/1828785818437034
- numeric ID: 1828785818437034 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video114/v114.mp4; SHA-256: d7647657e8ebd2cd7c718d950f9a72121331f1d01752614a32a04811631c6121
- tracked-data location: ~/workspace/video-mocap/video114/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=386
- render/output files: adri: v114-adri-retarget.glb (94457608 B, sha256 5b394ee84d42…); kiriko: v114-kiriko-retarget.glb (42235336 B, sha256 36a8d181bc4e…); laezel: v114-laezel-retarget.glb (12030252 B, sha256 0e0c4475f424…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 114; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-115

- slug: video-115
- title/caption: C0y0 — SHAKE DAT SHI #reelsviralシ #reelsvideo #facebookviral #facebookreels #blowthisupformeb
- profile/performer: C0y0
- share URL: https://www.facebook.com/share/r/1FsKfJih2f/
- canonical URL: https://www.facebook.com/reel/2277810249754110
- numeric ID: 2277810249754110 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video115/v115.mp4; SHA-256: 3388ab28919cc9febe99012f6b383101c4987817e20454050c504d63ccf4b85e
- tracked-data location: ~/workspace/video-mocap/video115/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=133
- render/output files: adri: v115-adri-retarget.glb (89435320 B, sha256 5765fdd4ec70…); kiriko: v115-kiriko-retarget.glb (40359716 B, sha256 ceb69a78261f…); laezel: v115-laezel-retarget.glb (8441672 B, sha256 e03af2376b22…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 115; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-116

- slug: video-116
- title/caption: JoJo K. Marshall — Happy Halloween 👮🏽‍♀️🚔🚔🚔🚔🚔
- profile/performer: JoJo K. Marshall
- share URL: https://www.facebook.com/share/r/19D3bxjwJh/
- canonical URL: https://www.facebook.com/reel/1126861963285926
- numeric ID: 1126861963285926 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video116/v116.mp4; SHA-256: cba6138f8b356403e8c3bace380401b72c038db8c6817595bc98db1a42232691
- tracked-data location: ~/workspace/video-mocap/video116/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=226
- render/output files: adri: v116-adri-retarget.glb (91395328 B, sha256 d6b8de3c5a4d…); kiriko: v116-kiriko-retarget.glb (41083128 B, sha256 fcce56fc684a…); laezel: v116-laezel-retarget.glb (9837468 B, sha256 4b092b507a10…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 116; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-117

- slug: video-117
- title/caption: Ifyouknowmeblockorleave
- profile/performer: Ifyouknowmeblockorleave
- share URL: https://www.facebook.com/share/r/18wGPcN9i9/
- canonical URL: https://www.facebook.com/reel/2170389513600532
- numeric ID: 2170389513600532 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video117/v117.mp4; SHA-256: e863322b68cd66012d29023b2e8cf44ffb250b68cfc781ef978f62bc69b381e1
- tracked-data location: ~/workspace/video-mocap/video117/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=135
- render/output files: adri: v117-adri-retarget.glb (89646372 B, sha256 7d9892cc0f8e…); kiriko: v117-kiriko-retarget.glb (40442580 B, sha256 52f6d54f7832…); laezel: v117-laezel-retarget.glb (8590748 B, sha256 d971527421bb…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 117; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-118

- slug: video-118
- title/caption: Callmeboots Mane — Call me . : 🤣 TikTok : @jayythickness #comedy #comedyreels #viralreelsシ
- profile/performer: Callmeboots Mane
- share URL: https://www.facebook.com/share/r/19kHJd1dK4/
- canonical URL: https://www.facebook.com/reel/1818020829404051
- numeric ID: 1818020829404051 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video118/v118.mp4; SHA-256: 87eb97193b446f226499af9849860f932ec278d3c3dea88888b6c63a81c2b34d
- tracked-data location: ~/workspace/video-mocap/video118/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=292
- render/output files: adri: v118-adri-retarget.glb (90130168 B, sha256 61750c85d4ff…); kiriko: v118-kiriko-retarget.glb (40616036 B, sha256 06b72b5977fd…); laezel: v118-laezel-retarget.glb (8937344 B, sha256 0d654243672d…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 118; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-119

- slug: video-119
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1A1K9fPQUD/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 914326901646400 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video119/v119.mp4; 746013 B; SHA-256: 26fef854e3677a7221b924023cec1411da92c541d2c1bea377e03d350f7fec94
- tracked-data location: ~/workspace/video-mocap/video119/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=150, face_mesh=0, blendshapes=0, eyes_lips=0, hands_frames=0, body_params_rows=300
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 914326901646400: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 119; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-120

- slug: video-120
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1F1NCvnYxm/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 28754778424150337 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video120/v120.mp4; 593479 B; SHA-256: 88064a6081634d4adb64f940c3f47c776e2a2924f8aa3a7da12d204116a090ba
- tracked-data location: ~/workspace/video-mocap/video120/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=0, face_mesh=0, blendshapes=0, eyes_lips=0, hands_frames=0, body_params_rows=211
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 28754778424150337: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 120; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-121

- slug: video-121
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1bkBhne9tU/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 4276275436017171 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video121/v121.mp4; 2259938 B; SHA-256: d6bba041b6ffb299c83b9f64abf874de64422dc3afc21ea35da4719e35ad5717
- tracked-data location: ~/workspace/video-mocap/video121/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=315, face_mesh=0, blendshapes=0, eyes_lips=0, hands_frames=312, body_params_rows=315
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 4276275436017171: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 121; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-122

- slug: video-122
- title/caption: Thealmondxmilk
- profile/performer: Thealmondxmilk
- share URL: https://www.facebook.com/share/r/19XiuK5YvE/
- canonical URL: https://www.facebook.com/reel/1141531531613570
- numeric ID: 1141531531613570 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video122/v122.mp4; SHA-256: d03e7ebd22206b0f3faa52421a8b9c794fea4ee734b95c08ac83895c6327f61a
- tracked-data location: ~/workspace/video-mocap/video122/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=199
- render/output files: adri: v122-adri-retarget.glb (90857712 B, sha256 293a0ec075cd…); kiriko: v122-kiriko-retarget.glb (40886584 B, sha256 64ef4f6ba920…); laezel: v122-laezel-retarget.glb (9456348 B, sha256 be8b6310da5e…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 122; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-123

- slug: video-123
- title/caption: Kikicheea — Comment a gift using the number 6! . Six more days until I release my song “POWER” 🩷
- profile/performer: Kikicheea
- share URL: https://www.facebook.com/share/r/19JH8d7MH3/
- canonical URL: https://www.facebook.com/reel/980785555071872
- numeric ID: 980785555071872 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video123/v123.mp4; SHA-256: 6a331256093ac967f8ec299638714b8beeb728e4fae58644269cac154c323987
- tracked-data location: ~/workspace/video-mocap/video123/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=261
- render/output files: adri: v123-adri-retarget.glb (91112632 B, sha256 bb5de53f091a…); kiriko: v123-kiriko-retarget.glb (40988800 B, sha256 c0634a6cb530…); laezel: v123-laezel-retarget.glb (9634616 B, sha256 c7f729af76e2…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 123; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-124

- slug: video-124
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1EEtJuWxiY/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 2288308415238571 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video124/v124.mp4; 4341641 B; SHA-256: 7d016f787fd5f58ca4b062c1f2d5ac4969ecc01b0505f75f11e8b4eccf9f74d7
- tracked-data location: ~/workspace/video-mocap/video124/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=809, face_mesh=0, blendshapes=0, eyes_lips=0, hands_frames=383, body_params_rows=812
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 2288308415238571: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 124; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-125

- slug: video-125
- title/caption: DreamThru Sinz — I’m on my 💩 today 😂😝
- profile/performer: DreamThru Sinz
- share URL: https://www.facebook.com/share/r/1Dt2U1aBAv/
- canonical URL: https://www.facebook.com/reel/1692986882438936
- numeric ID: 1692986882438936 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video125/v125.mp4; SHA-256: eec2b86cfa2350e02d931c328460710061eb66da8795775b68a7e5317e73a5c2
- tracked-data location: ~/workspace/video-mocap/video125/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=1120
- render/output files: adri: v125-adri-retarget.glb (107167948 B, sha256 1ec98eb0c953…); kiriko: v125-kiriko-retarget.glb (46971812 B, sha256 ea685984fdcb…); laezel: v125-laezel-retarget.glb (21112280 B, sha256 3e45257d1987…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 125; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-126

- slug: video-126
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/19qPTYjV7s/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 1586461559152700 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video126/v126.mp4; 735298 B; SHA-256: b53b6cffb1c0ef2d4aa27c79720e8bc1cf2299845e1ac910f49c6ece2f581967
- tracked-data location: ~/workspace/video-mocap/video126/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=104, face_mesh=0, blendshapes=0, eyes_lips=0, hands_frames=2, body_params_rows=107
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 1586461559152700: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 126; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-127

- slug: video-127
- title/caption: Bianca Samone — | Direct Link: https://amzlink.to/az02EtoAakwJu The fit, the stretch, the way they sit on the thighs! YES 😂 I’m 5’7 | 180lbs | Medium #AmazonStorefront #AmazonMustHave #WorkoutShorts #Activewear
- profile/performer: Bianca Samone
- share URL: https://www.facebook.com/share/r/1T12q6nFVK/
- canonical URL: https://www.facebook.com/reel/1683659932695359
- numeric ID: 1683659932695359 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video127/v127.mp4; SHA-256: 2fdac0aad3ca7a8cb4ff3d8f23e6fdb88219ee13fc47c5f8854baed452453c16
- tracked-data location: ~/workspace/video-mocap/video127/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=198
- render/output files: adri: v127-adri-retarget.glb (90860208 B, sha256 8d44a950ed87…); kiriko: v127-kiriko-retarget.glb (40890664 B, sha256 7ae940d349be…); laezel: v127-laezel-retarget.glb (9456348 B, sha256 5f735adc0b30…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 127; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-128

- slug: video-128
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1CuGqvmZoZ/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 4601740230147509 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video128/v128.mp4; 2275974 B; SHA-256: c6fae8c783f9fec014f03fa6adc377fcac87c449aeccaa430171ae051b712356
- tracked-data location: ~/workspace/video-mocap/video128/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=256, face_mesh=135, blendshapes=135, eyes_lips=135, hands_frames=33, body_params_rows=351
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 4601740230147509: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 128; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-129

- slug: video-129
- title/caption: Dé Shaun — Rob da scene like David Ruffin 😭🤣🤣🤣#explore #reels #comedy
- profile/performer: Dé Shaun
- share URL: https://www.facebook.com/share/r/1BxtschKVG/
- canonical URL: https://www.facebook.com/reel/1753482362403441
- numeric ID: 1753482362403441 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video129/v129.mp4; SHA-256: 32c4335f38d828a6338209481bd66bce7c4e10d5f952d719b8b5d6f92b5c70e8
- tracked-data location: ~/workspace/video-mocap/video129/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=450
- render/output files: adri: v129-adri-retarget.glb (88607936 B, sha256 e811d256923e…); kiriko: v129-kiriko-retarget.glb (40055480 B, sha256 cde441d11e40…); laezel: v129-laezel-retarget.glb (7214328 B, sha256 1c07896fb9c3…)
- status: TRACKED
- sources: MASTER-INDEX.json entry video 129; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-130

- slug: video-130
- title/caption: PRTY DEPT.
- profile/performer: PRTY DEPT.
- share URL: https://www.facebook.com/share/r/1DsLTdsscA/
- canonical URL: https://www.facebook.com/reel/2146447042923797/ [CORRUPT in index — stamped value 2146447042923797; true reel id taken from error/recovered_reel_id, see integrity flag in MASTER-INDEX.md]
- numeric ID: 2146447042923797 (recovered_reel_id (index))
- raw file on disk: path: ~/workspace/video-mocap/video130/v130.mp4; 1847681 B; SHA-256: 9b679678c5c23e434302e4e7ddc8d9f2f1af199c58bcc0bb300b9ec84c34d97f
- tracked-data location: ~/workspace/video-mocap/video130/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); tracks: pose=379, face_mesh=373, blendshapes=373, eyes_lips=373, hands_frames=190, body_params_rows=380
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (live-browser download, no login, no private-video tool) 2026-11-04; full deeper mocap | original error (preserved): ERROR: [facebook] 2146447042923797: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 130; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-131

- slug: video-131
- title/caption: Barli Banks — PMS Can't Stop The Lip Combo
- profile/performer: Barli Banks
- share URL: https://www.facebook.com/share/r/1FHqwP7rjk/
- canonical URL: https://www.facebook.com/reel/2062705517715882
- numeric ID: 2062705517715882 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video131/v131.mp4; SHA-256: eced1b6fd70cb613f6c1cb0f601ab310ac9504f010f265e352909b07bba58424
- tracked-data location: ~/workspace/video-mocap/video131/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=366
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 131; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-132

- slug: video-132
- title/caption: Charity Jacob Fitness — Full body mobility and flexibility stretch
- profile/performer: Charity Jacob Fitness
- share URL: https://www.facebook.com/share/r/17q6ivRhgx/
- canonical URL: https://www.facebook.com/reel/1115542341072794
- numeric ID: 1115542341072794 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video132/v132.mp4; SHA-256: 13b48eb1b697c2ee1e5515f99610e47d0bb8cba69f5d9b8de3096792f2a8bcac
- tracked-data location: ~/workspace/video-mocap/video132/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=512
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 132; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-133

- slug: video-133
- title/caption: Dylan Brooks — Create a soft, jiggly belly for Snorlax using Cloth + Surface Deform in Blender
- profile/performer: Dylan Brooks
- share URL: https://www.facebook.com/share/r/1FzTJZSCVe/
- canonical URL: https://www.facebook.com/reel/1313908164140329
- numeric ID: 1313908164140329 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video133/v133.mp4; SHA-256: ff9ea3f8f2403b5c1996f5eb18bdd7183785c9499d2f37ac2a20fbeb3eb508e9
- tracked-data location: ~/workspace/video-mocap/video133/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=1413
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 133; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05); FB-DOWNLOADER-LOG.md L37 (lesson: share bouncing to login can still work); MASTER-INDEX.md notes (Blender tutorial screen recording, METHOD_ONLY)

## video-134

- slug: video-134
- title/caption: Dylan Brooks — Give Pikachu a soft, squishy belly using Cloth + Surface Deform in Blender
- profile/performer: Dylan Brooks
- share URL: https://www.facebook.com/share/r/19gjY581Sx/
- canonical URL: https://www.facebook.com/reel/1011406481986427
- numeric ID: 1011406481986427 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video134/v134.mp4; SHA-256: c2c31321356797b229cd52a24e3ecede70be277aafc0b193c2d38399afc1fec6
- tracked-data location: ~/workspace/video-mocap/video134/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=1617
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 134; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05); FB-DOWNLOADER-LOG.md L37 (lesson); MASTER-INDEX.md notes (Blender tutorial screen recording, METHOD_ONLY)

## video-135

- slug: video-135
- title/caption: Fit With Marylyn — Different ways of Arching
- profile/performer: Fit With Marylyn
- share URL: https://www.facebook.com/share/r/1C7D9qPhVg/
- canonical URL: https://www.facebook.com/reel/1642391704295605
- numeric ID: 1642391704295605 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video135/v135.mp4; 3721508 B; SHA-256: a7e73107ba98b8eda707b666bb228a26258afebea87b8763df94824336f2e14b
- tracked-data location: ~/workspace/video-mocap/video135/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown browser download 2026-11-04 (public link box, highest MP4 quality; yt-dlp had failed with Cannot parse data — original error kept in download_error) | original error (preserved): yt-dlp 2026.10.26: [facebook] 1642391704295605: Cannot parse data (share link, canonical reel URL, and m.facebook.com/watch URL all tried). Share link redirected to the canonical reel first, then parse failed.
- sources: MASTER-INDEX.json entry video 135; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05); FB-DOWNLOADER-LOG.md L39, L75, L101, L108, L131; MASTER-INDEX.md merge note (FDown 47-video batch, recovered 2026-11-04)

## video-136

- slug: video-136
- title/caption: Monique Allen — I'm a little afraid
- profile/performer: Monique Allen
- share URL: https://www.facebook.com/share/r/1A1WdyKrtA/
- canonical URL: https://www.facebook.com/reel/1489495192724219
- numeric ID: 1489495192724219 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video136/v136.mp4; 1165800 B; SHA-256: 4b8d9f575980a53968d90ae60a8f739da5b725456e22394f33275c003e985f97
- tracked-data location: ~/workspace/video-mocap/video136/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown browser download 2026-11-04 (public link box, highest MP4 quality; yt-dlp had failed with Cannot parse data — original error kept in download_error) | original error (preserved): yt-dlp 2026.10.26: [facebook] 1489495192724219: Cannot parse data (share link, canonical reel URL, and m.facebook.com/watch URL all tried). Share link redirected to the canonical reel first, then parse failed.
- sources: MASTER-INDEX.json entry video 136; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05); FB-DOWNLOADER-LOG.md L39, L75, L101, L108, L131; MASTER-INDEX.md merge note (FDown 47-video batch, recovered 2026-11-04)

## video-137

- slug: video-137
- title/caption: jaylapage
- profile/performer: jaylapage
- share URL: https://www.facebook.com/share/r/1CYeoNyqAe/
- canonical URL: https://www.facebook.com/reel/988760227643747
- numeric ID: 988760227643747 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video137/v137.mp4; 1359349 B; SHA-256: e7e7ad385ed7827afdefad90b175d65539bdcf7b47e981eaa125dd01cf20800c; (VP9, 720x1280, 30 fps, 6.084 s, 182 frames)
- tracked-data location: ~/workspace/video-mocap/video137/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 137; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05); FB-DOWNLOADER-LOG.md L114–123

## video-138

- slug: video-138
- title/caption: IamSugar — Stomach Vacuum for Core Control & Strength.
- profile/performer: IamSugar
- share URL: https://www.facebook.com/share/r/1KWJrVpZKU/
- canonical URL: https://www.facebook.com/reel/1763472528203376
- numeric ID: 1763472528203376 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video138/v138.mp4; 5701393 B; SHA-256: d8f043f203290323ef6278d4882b86913b529911bd0c240d78674d961e855890; (AV1, 1080x1920, 30 fps, 26.112 s, 783 frames)
- tracked-data location: ~/workspace/video-mocap/video138/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json | H.264 copy made (OpenCV reads 0 frames from AV1) — FB-DOWNLOADER-LOG.md
- status: TRACKED
- sources: MASTER-INDEX.json entry video 138; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05); FB-DOWNLOADER-LOG.md L124–132 (batch header L124, entry L126)

## video-139

- slug: video-139
- title/caption: Miyah Tucker — Pregnancy test time, 9dpo
- profile/performer: Miyah Tucker
- share URL: https://www.facebook.com/share/r/1DxTangxff/
- canonical URL: https://www.facebook.com/reel/1060039072398011
- numeric ID: 1060039072398011 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video139/v139.mp4; 19447651 B; SHA-256: 1f87e2753d2594209ae90e4821af84d71205f22f7170e62ca7db82bebc04ee31; (AV1, 1080x1920, 30 fps, 123.833 s, 3715 frames)
- tracked-data location: ~/workspace/video-mocap/video139/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json | H.264 copy made (OpenCV reads 0 frames from AV1) — FB-DOWNLOADER-LOG.md
- status: TRACKED
- sources: MASTER-INDEX.json entry video 139; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05); FB-DOWNLOADER-LOG.md L124–132 (entry L127)

## video-140

- slug: video-140
- title/caption: ItsWynter — It's not fake
- profile/performer: ItsWynter
- share URL: https://www.facebook.com/share/r/19Xddh3F42/
- canonical URL: https://www.facebook.com/reel/1653532349453827
- numeric ID: 1653532349453827 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video140/v140.mp4; 2947227 B; SHA-256: e83e148cff6355c6332ecb23793187e41c86a832a2449efd265a6abd0acdd0bb; (AV1, 576x1024, 29.97 fps, 22.289 s, 668 frames)
- tracked-data location: ~/workspace/video-mocap/video140/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json | H.264 copy made (OpenCV reads 0 frames from AV1) — FB-DOWNLOADER-LOG.md
- status: TRACKED
- sources: MASTER-INDEX.json entry video 140; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05); FB-DOWNLOADER-LOG.md L124–132 (entry L128)

## video-141

- slug: video-141
- title/caption: Krisavia Curry — 🍫🎂
- profile/performer: Krisavia Curry
- share URL: https://www.facebook.com/share/r/1RwYJe9L4v/
- canonical URL: https://www.facebook.com/reel/1432313972142052
- numeric ID: 1432313972142052 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video141/v141.mp4; 26741782 B; SHA-256: bf5806dc2f28b13207cc0d3d4d022236d63ac7f09715a91d38d3147eef04318f; (AV1, 1080x1920, 30 fps, 78.433 s, 2353 frames)
- tracked-data location: ~/workspace/video-mocap/video141/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json | H.264 copy made (OpenCV reads 0 frames from AV1) — FB-DOWNLOADER-LOG.md
- status: TRACKED
- sources: MASTER-INDEX.json entry video 141; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05); FB-DOWNLOADER-LOG.md L124–132 (entry L129)

## video-142

- slug: video-142
- title/caption: UNKNOWN — Right Mobility Stretch (on-screen text; owner unknown)
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1DX9zU9x75/
- canonical URL: https://www.facebook.com/reel/1099140799782558
- numeric ID: 1099140799782558 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video142/v142.mp4; 1766685 B; SHA-256: bbe5a722faa7bcab1a0b4ac2622aee777c154ea20cbc688919d2ae8219a06647
- tracked-data location: ~/workspace/video-mocap/video142/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown browser download 2026-11-04 (public link box, highest MP4 quality; yt-dlp had failed with Cannot parse data — original error kept in download_error) | original error (preserved): [facebook] 1099140799782558: Cannot parse data
- sources: MASTER-INDEX.json entry video 142; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05); FB-DOWNLOADER-LOG.md L75, L124, L130–131; MASTER-INDEX.md merge note (FDown 47-video batch, recovered 2026-11-04)

## video-143

- slug: video-143
- title/caption: cristongue22 — 60K views · 1.6K reactions | cristongue22 on Reels (no separate caption returned)
- profile/performer: cristongue22
- share URL: https://www.facebook.com/share/r/1A8Fy7XG3Y/
- canonical URL: https://www.facebook.com/reel/4480599305526589
- numeric ID: 4480599305526589 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video143/v143.mp4; 4943684 B; SHA-256: fc7dddc68e2b89f1647c8974b2b74ce50dad35aa055890c2e7a1c536bdd78d77
- tracked-data location: ~/workspace/video-mocap/video143/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 143; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-144

- slug: video-144
- title/caption: Inari Kira — Moving how the music makes me feel
- profile/performer: Inari Kira
- share URL: https://www.facebook.com/share/r/1EmCxgEBsV/
- canonical URL: https://www.facebook.com/reel/3747944782026953
- numeric ID: 3747944782026953 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video144/v144.mp4; 11523333 B; SHA-256: cd94bb5487bcd579f67d977e39b55ad23d9daa45106e589d7e53a7d0171476ea
- tracked-data location: ~/workspace/video-mocap/video144/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 144; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-145

- slug: video-145
- title/caption: jaylapage — 40 reactions | jaylapage on Reels (no separate caption returned)
- profile/performer: jaylapage
- share URL: https://www.facebook.com/share/r/1efxkCsx4e/
- canonical URL: https://www.facebook.com/reel/1742646736838695
- numeric ID: 1742646736838695 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video145/v145.mp4; 2892810 B; SHA-256: 4b9a7f3a9f452c1b0f441c3a0b845234015e60d9297312b2cb2cddf20d26dc21
- tracked-data location: ~/workspace/video-mocap/video145/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 145; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-146

- slug: video-146
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1CdChVfCMq/
- canonical URL: https://www.facebook.com/reel/1071891122560675
- numeric ID: 1071891122560675 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video146/v146.mp4; 4719430 B; SHA-256: 73927c9b93b8dfec2cb4abd2b7f25ea47a9e4168de798917149c2c44b9a4a2ef
- tracked-data location: ~/workspace/video-mocap/video146/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown browser download 2026-11-04 | original error (preserved): [facebook] 1071891122560675: Cannot parse data
- sources: MASTER-INDEX.json entry video 146; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-147

- slug: video-147
- title/caption: Girls black sweet
- profile/performer: Girls black sweet
- share URL: https://www.facebook.com/share/r/19x3bYwC3Q/
- canonical URL: https://www.facebook.com/reel/931879729441817
- numeric ID: 931879729441817 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video147/v147.mp4; 1194954 B; SHA-256: 9d84c00da806b4c7714ffe1fd9bb6ce483dadfc111f9018bf964510a4f7b32a1
- tracked-data location: ~/workspace/video-mocap/video147/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 147; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-148

- slug: video-148
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/19KRsqipcc/
- canonical URL: https://www.facebook.com/reel/2343893973067769
- numeric ID: 2343893973067769 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video148/v148.mp4; 2050390 B; SHA-256: a9e55ac54bb6e8d9c6ee4c55b5543a75fd0ccca00fa655d803c9a9e0e27a88a2
- tracked-data location: ~/workspace/video-mocap/video148/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — original yt-dlp error preserved in index: [facebook] 2343893973067769: Cannot parse data (share, canonical reel, and m.facebook.com/watch?v= all tried, 2026-11-04)
- sources: MASTER-INDEX.json entry video 148; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-149

- slug: video-149
- title/caption: SexyBaka Cosplays — Good boy #goviral #explorepage #teasers #reelsviral
- profile/performer: SexyBaka Cosplays
- share URL: https://www.facebook.com/reel/1613820493564318?mibextid=9drbnH&s=yWDuG2&fs=e
- canonical URL: https://www.facebook.com/reel/1613820493564318
- numeric ID: 1613820493564318 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video149/v149.mp4; 1580639 B; SHA-256: a4e0057aa78b7476e6c3e77821fd5c9166660fd602049acc98c07cde4546800f
- tracked-data location: ~/workspace/video-mocap/video149/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 149; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-150

- slug: video-150
- title/caption: Joan Matah — Something for today while doing make over #longtongue #tonguetwister #facebookviral #trendingnow
- profile/performer: Joan Matah
- share URL: https://www.facebook.com/share/r/18nzTvsvSS/
- canonical URL: https://www.facebook.com/reel/1736697534738435
- numeric ID: 1736697534738435 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video150/v150.mp4; 3512093 B; SHA-256: bda28e44409966efe046844550c535b7a6b55f6e460567ab8d7f165646324064
- tracked-data location: ~/workspace/video-mocap/video150/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 150; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-151

- slug: video-151
- title/caption: Mercedes Demon
- profile/performer: Mercedes Demon
- share URL: https://www.facebook.com/share/r/1E9gLuXzMR/
- canonical URL: https://www.facebook.com/reel/905729965203817
- numeric ID: 905729965203817 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video151/v151.mp4; 1345348 B; SHA-256: 3017f1eff6ad5f6b87b376a12282173ece59e419e3326f74d426d27d390114c5
- tracked-data location: ~/workspace/video-mocap/video151/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 151; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-152

- slug: video-152
- title/caption: Mercedes Demon
- profile/performer: Mercedes Demon
- share URL: https://www.facebook.com/share/r/18gBkaFD2C/
- canonical URL: https://www.facebook.com/reel/785076393863606
- numeric ID: 785076393863606 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video152/v152.mp4; 1474265 B; SHA-256: ac39e1f08f0ad6afec0eef69591b808c022c857ee8fddc6fed9271c92f749b79
- tracked-data location: ~/workspace/video-mocap/video152/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 152; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-153

- slug: video-153
- title/caption: DreamThru Sinz
- profile/performer: DreamThru Sinz
- share URL: https://www.facebook.com/share/r/1A7e96JJds/
- canonical URL: https://www.facebook.com/reel/1837778697672730
- numeric ID: 1837778697672730 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video153/v153.mp4; 21218702 B; SHA-256: 5a0ba21e0c0f5ee50ce8913a926a1aefba774913b4a7f4057391e8be9067b761
- tracked-data location: ~/workspace/video-mocap/video153/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 153; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-154

- slug: video-154
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1CMzM1UAJT/
- canonical URL: UNKNOWN (not recorded in index)
- numeric ID: UNKNOWN
- raw file on disk: path: ~/workspace/video-mocap/video154/v154.mp4; 15329159 B; SHA-256: 96c7cfa9e350cb63cc35bbf794b0efc80313671b32c10f8f92187b15f8fe5535; (44.089 s, 1321 frames)
- tracked-data location: ~/workspace/video-mocap/video154/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 154; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-155

- slug: video-155
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/v/19xjrmudgC/
- canonical URL: https://www.facebook.com/reel/1163742515790188/
- numeric ID: 1163742515790188 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1163742515790188: Cannot parse data (share, canonical reel, and m.facebook.com/watch URLs all tried)
- sources: MASTER-INDEX.json entry video 155; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-156

- slug: video-156
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1CDqT6bMJS/
- canonical URL: UNKNOWN (not recorded in index)
- numeric ID: UNKNOWN
- raw file on disk: path: ~/workspace/video-mocap/video156/v156.mp4; 14308583 B; SHA-256: 9426db7e8f18e80a7c80271432d2aefa155cc9e69460b7e42177da9a9bbb409d; (24.133 s, 724 frames)
- tracked-data location: ~/workspace/video-mocap/video156/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 156; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-157

- slug: video-157
- title/caption: Barli Banks — Me And This Mask Had A Good Run #BarliBanks #SkincareRoutine #BeautyContent #SelfCare #SkincareReels
- profile/performer: Barli Banks
- share URL: https://www.facebook.com/share/r/1RMLbLfyfg/
- canonical URL: https://www.facebook.com/reel/1417427847193020/
- numeric ID: 1417427847193020 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video157/v157.mp4; 3087775 B; SHA-256: 66f4882b383600696d94f5210f2d7956d2193bf20463f3fc55b6723d10a0153e; (15.045 s, 451 frames)
- tracked-data location: ~/workspace/video-mocap/video157/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 157; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-158

- slug: video-158
- title/caption: cristongue22
- profile/performer: cristongue22
- share URL: https://www.facebook.com/share/r/1CF6ZoGFTU/
- canonical URL: https://www.facebook.com/reel/1622075515956941/
- numeric ID: 1622075515956941 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video158/v158.mp4; 3838561 B; SHA-256: 28b5879c9bd4ff478681bac31aab54c2542e945a831569199b915043f18902c5; (9.963 s, 298 frames)
- tracked-data location: ~/workspace/video-mocap/video158/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 158; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-159

- slug: video-159
- title/caption: Calypsodreamsss — Get up and play with me
- profile/performer: Calypsodreamsss
- share URL: https://www.facebook.com/share/r/1EBFc22hqJ/
- canonical URL: https://www.facebook.com/reel/3411759922317796/
- numeric ID: 3411759922317796 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video159/v159.mp4; 6318805 B; SHA-256: c717a5986fca036bb8d245bdb06c69cfbc62c40f56fcc9c80e7439d39f43a9f7; (18.519 s, 555 frames)
- tracked-data location: ~/workspace/video-mocap/video159/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 159; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-160

- slug: video-160
- title/caption: hilami2
- profile/performer: hilami2
- share URL: https://www.facebook.com/share/r/19WEHaNzUi/
- canonical URL: https://www.facebook.com/reel/1728595301591473/
- numeric ID: 1728595301591473 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video160/v160.mp4; 2046103 B; SHA-256: bf118aeb4e49b3ee5be3f7a384dc6311375c0c40ca47b09b3c0fd8d709a242af; (8.477 s, 254 frames)
- tracked-data location: ~/workspace/video-mocap/video160/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 160; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-161

- slug: video-161
- title/caption: Canelita — La mejor vitamina D3 del sol para tu piel
- profile/performer: Canelita
- share URL: https://www.facebook.com/share/r/14vjQLtcvMc/
- canonical URL: https://www.facebook.com/reel/4357878797796944/
- numeric ID: 4357878797796944 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video161/v161.mp4; 10778739 B; SHA-256: d63c083f5a99aac45437dfa3da79e9d06884a58b99fcc351b2211082527c01cd; (26.609 s, 798 frames)
- tracked-data location: ~/workspace/video-mocap/video161/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 161; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-162

- slug: video-162
- title/caption: cristongue22
- profile/performer: cristongue22
- share URL: https://www.facebook.com/share/r/1JEGV2cBPy/
- canonical URL: https://www.facebook.com/reel/28739839949008686/
- numeric ID: 28739839949008686 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video162/v162.mp4; 2834391 B; SHA-256: c4930b8db4c5801d76890ed04560dadc02f9e73f; (16.167 s, 485 frames)
- tracked-data location: ~/workspace/video-mocap/video162/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 162; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-163

- slug: video-163
- title/caption: UNKNOWN | motion: FEMALE single-subject, garage bent-over posing/movement on bars, front-to-side turn
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1ADYhF21ZP/
- canonical URL: https://www.facebook.com/reel/1478702627455120/
- numeric ID: 1478702627455120 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video163/v163.mp4; 2767590 B; SHA-256: a44ef72623c80ba0f9784c3864e41448cfaf82dc195a1a335be79c66af4212fe; (25.0 fps, 33.55 s, 837 frames)
- tracked-data location: ~/workspace/video-mocap/video163/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — original yt-dlp error preserved in index: ERROR: [facebook] 1478702627455120: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 163; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-164

- slug: video-164
- title/caption: UNKNOWN | motion: FEMALE single-subject, rear-view mini-trampoline bounce/step with hip sway, pink room
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/19UTAYesSw/
- canonical URL: https://www.facebook.com/reel/2143240119612149/
- numeric ID: 2143240119612149 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video164/v164.mp4; 9993186 B; SHA-256: 9b8f689b0893a6ad7d0b75dde6e2d91b3e0e401fba74d6b4f9fef9a046899869; (30.0 fps, 59.14 s, 1770 frames)
- tracked-data location: ~/workspace/video-mocap/video164/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — original yt-dlp error preserved in index: ERROR: [facebook] 2143240119612149: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 164; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-165

- slug: video-165
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1NrxzSbtDY/
- canonical URL: https://www.facebook.com/reel/1114873091443769/
- numeric ID: 1114873091443769 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — ERROR: [facebook] 1114873091443769: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 165; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-166

- slug: video-166
- title/caption: UNKNOWN | motion: FEMALE single-subject, bent-over bars posing with hip movement, pink room
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1YiMtzceJo/
- canonical URL: https://www.facebook.com/reel/1866677831364735/
- numeric ID: 1866677831364735 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video166/v166.mp4; 2974697 B; SHA-256: f22c2df2b2a01559240922805ab1c1375a87e7e764fe9625c3132f766332bec9; (30.0 fps, 19.2 s, 574 frames)
- tracked-data location: ~/workspace/video-mocap/video166/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — original yt-dlp error preserved in index: ERROR: [facebook] 1866677831364735: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 166; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-167

- slug: video-167
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1FJHvdGFpQ/
- canonical URL: https://www.facebook.com/reel/1178595101325712/
- numeric ID: 1178595101325712 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — ERROR: [facebook] 1178595101325712: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
- sources: MASTER-INDEX.json entry video 167; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-168

- slug: video-168
- title/caption: Ahegao
- profile/performer: Ahegao
- share URL: https://www.facebook.com/share/r/1HvF4kkaPX/
- canonical URL: https://www.facebook.com/reel/1039527053946510/
- numeric ID: 1039527053946510 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video168/v168.mp4; 3650381 B; SHA-256: f2919c104d9d2ef4c5c26a92a4cd138ec7e47cf69572ceef0aa7d34eeb0d2bd9
- tracked-data location: ~/workspace/video-mocap/video168/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 168; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-169

- slug: video-169
- title/caption: Tahilah Carroll Carroll — Strong Fit Curvy — hip/groin/back/pelvis mobility and strength coaching post (summarised)
- profile/performer: Tahilah Carroll Carroll
- share URL: https://www.facebook.com/share/r/1CFAHgsMgr/
- canonical URL: https://www.facebook.com/reel/1756870512278251
- numeric ID: 1756870512278251 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video169/v169.mp4; 2758362 B; SHA-256: 279b4c6268307c339666424e7edbc93dcc98cd50b028b1f4fbd12c6269de11
- tracked-data location: ~/workspace/video-mocap/video169/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 169; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-170

- slug: video-170
- title/caption: Elisa Fonseca — E essa aqui #viralvideo
- profile/performer: Elisa Fonseca
- share URL: https://www.facebook.com/share/r/1F5m4TyaGt/
- canonical URL: https://www.facebook.com/reel/28752000871123725
- numeric ID: 28752000871123725 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video170/v170.mp4; 3842127 B; SHA-256: 34f711445853413b819f148f09872502e5637cd91f33571b0ec4083973cabd23
- tracked-data location: ~/workspace/video-mocap/video170/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 170; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-171

- slug: video-171
- title/caption: UNKNOWN | motion: TWO-PART COMPILATION: part 1 woman outdoors rear close-up bent over, red car behind; part 2 man in construction gear dancing/gesturing
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/19xtmrf6ns/
- canonical URL: https://www.facebook.com/reel/3245392315646869/
- numeric ID: 3245392315646869 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video171/v171.mp4; 2195338 B; SHA-256: e10d3e38af5ccbeca0d5096d878765e4ae2a05def4d32bd9642b4fb75553626e; (30.0 fps, 15.671 s, 468 frames)
- tracked-data location: ~/workspace/video-mocap/video171/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box (parent browser job, no login, no private-video tool) | original error (preserved): [facebook] 3245392315646869: Cannot parse data
- sources: MASTER-INDEX.json entry video 171; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-172

- slug: video-172
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1MqbiP4cbd/
- canonical URL: https://www.facebook.com/reel/986196760739060/
- numeric ID: 986196760739060 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video172/v172.mp4; 2303579 B; SHA-256: e7ad2abead2d61358b80128ef1771b5459d6dc0fde540cc377d575f9e64bea74; (17.633 s, 529 frames)
- tracked-data location: ~/workspace/video-mocap/video172/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — original yt-dlp error preserved in index: [facebook] Cannot parse data (share, canonical reel, and m.facebook.com/watch URLs all tried)
- sources: MASTER-INDEX.json entry video 172; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-173

- slug: video-173
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1NFhEP7Eud/
- canonical URL: https://www.facebook.com/reel/1338301478279506/
- numeric ID: 1338301478279506 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video173/v173.mp4; 735155 B; SHA-256: 25d35c55d2ca369fd310c907702beb0553bc184b5012ba7acdefdddcc59bf842; (3.203 s, 92 frames)
- tracked-data location: ~/workspace/video-mocap/video173/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — original yt-dlp error preserved in index: [facebook] Cannot parse data (share, canonical reel, and m.facebook.com/watch URLs all tried)
- sources: MASTER-INDEX.json entry video 173; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-174

- slug: video-174
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1360052019388227/
- numeric ID: 1360052019388227 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1360052019388227: Cannot parse data
- sources: MASTER-INDEX.json entry video 174; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-175

- slug: video-175
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2197882304500507/
- numeric ID: 2197882304500507 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 2197882304500507: Cannot parse data
- sources: MASTER-INDEX.json entry video 175; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-176

- slug: video-176
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2377123519728484/
- numeric ID: 2377123519728484 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 2377123519728484: Cannot parse data
- sources: MASTER-INDEX.json entry video 176; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-177

- slug: video-177
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1650970696557106/
- numeric ID: 1650970696557106 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1650970696557106: Cannot parse data
- sources: MASTER-INDEX.json entry video 177; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-178

- slug: video-178
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1102484312633803/
- numeric ID: 1102484312633803 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1102484312633803: Cannot parse data
- sources: MASTER-INDEX.json entry video 178; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-179

- slug: video-179
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/942600658730855/
- numeric ID: 942600658730855 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video179/v179.mp4; SHA-256: UNKNOWN (not recorded in index)
- tracked-data location: ~/workspace/video-mocap/video179/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 179; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-180

- slug: video-180
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1462286519330798/
- numeric ID: 1462286519330798 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1462286519330798: Cannot parse data
- sources: MASTER-INDEX.json entry video 180; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-181

- slug: video-181
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1562887709206654/
- numeric ID: 1562887709206654 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1562887709206654: Cannot parse data
- sources: MASTER-INDEX.json entry video 181; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-182

- slug: video-182
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1818564269461104/
- numeric ID: 1818564269461104 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1818564269461104: Cannot parse data
- sources: MASTER-INDEX.json entry video 182; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-183

- slug: video-183
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1512386474280182/
- numeric ID: 1512386474280182 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video183/v183.mp4; SHA-256: UNKNOWN (not recorded in index)
- tracked-data location: ~/workspace/video-mocap/video183/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 183; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-184

- slug: video-184
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/29160330800265350/
- numeric ID: 29160330800265350 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 29160330800265350: Cannot parse data
- sources: MASTER-INDEX.json entry video 184; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-185

- slug: video-185
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1622987725565977/
- numeric ID: 1622987725565977 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1622987725565977: Cannot parse data
- sources: MASTER-INDEX.json entry video 185; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-186

- slug: video-186
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1504236776095530/
- numeric ID: 1504236776095530 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1504236776095530: Cannot parse data
- sources: MASTER-INDEX.json entry video 186; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-187

- slug: video-187
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1183158160966401/
- numeric ID: 1183158160966401 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1183158160966401: Cannot parse data
- sources: MASTER-INDEX.json entry video 187; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-188

- slug: video-188
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1031644306617543/
- numeric ID: 1031644306617543 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1031644306617543: Cannot parse data
- sources: MASTER-INDEX.json entry video 188; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-189

- slug: video-189
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/999940086481031/
- numeric ID: 999940086481031 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 999940086481031: Cannot parse data
- sources: MASTER-INDEX.json entry video 189; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-190

- slug: video-190
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1436829601868339/
- numeric ID: 1436829601868339 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1436829601868339: Cannot parse data
- sources: MASTER-INDEX.json entry video 190; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-191

- slug: video-191
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2295672447888657/
- numeric ID: 2295672447888657 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 2295672447888657: Cannot parse data
- sources: MASTER-INDEX.json entry video 191; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-192

- slug: video-192
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1873236180755017/
- numeric ID: 1873236180755017 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1873236180755017: Cannot parse data
- sources: MASTER-INDEX.json entry video 192; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-193

- slug: video-193
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/999974582445579/
- numeric ID: 999974582445579 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 999974582445579: Cannot parse data
- sources: MASTER-INDEX.json entry video 193; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-194

- slug: video-194
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1437313147878743/
- numeric ID: 1437313147878743 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1437313147878743: Cannot parse data
- sources: MASTER-INDEX.json entry video 194; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-195

- slug: video-195
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1460271849374719/
- numeric ID: 1460271849374719 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1460271849374719: Cannot parse data
- sources: MASTER-INDEX.json entry video 195; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-196

- slug: video-196
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1171546378867083/
- numeric ID: 1171546378867083 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video196/v196.mp4; SHA-256: UNKNOWN (not recorded in index)
- tracked-data location: ~/workspace/video-mocap/video196/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 196; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-197

- slug: video-197
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1460124282747659/
- numeric ID: 1460124282747659 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1460124282747659: Cannot parse data
- sources: MASTER-INDEX.json entry video 197; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-198

- slug: video-198
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/4215638415400038/
- numeric ID: 4215638415400038 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 4215638415400038: Cannot parse data
- sources: MASTER-INDEX.json entry video 198; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-199

- slug: video-199
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/3806539946166895/
- numeric ID: 3806539946166895 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 3806539946166895: Cannot parse data
- sources: MASTER-INDEX.json entry video 199; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-200

- slug: video-200
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2119374928943591/
- numeric ID: 2119374928943591 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 2119374928943591: Cannot parse data
- sources: MASTER-INDEX.json entry video 200; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-201

- slug: video-201
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1331296662346767/
- numeric ID: 1331296662346767 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video201/v201.mp4; SHA-256: UNKNOWN (not recorded in index)
- tracked-data location: ~/workspace/video-mocap/video201/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 201; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-202

- slug: video-202
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1863837511420630/
- numeric ID: 1863837511420630 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1863837511420630: Cannot parse data
- sources: MASTER-INDEX.json entry video 202; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-203

- slug: video-203
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2178180956412110/
- numeric ID: 2178180956412110 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 2178180956412110: Cannot parse data
- sources: MASTER-INDEX.json entry video 203; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-204

- slug: video-204
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1671401051006971/
- numeric ID: 1671401051006971 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1671401051006971: Cannot parse data
- sources: MASTER-INDEX.json entry video 204; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-205

- slug: video-205
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2339928466856028/
- numeric ID: 2339928466856028 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 2339928466856028: Cannot parse data
- sources: MASTER-INDEX.json entry video 205; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-206

- slug: video-206
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2423746941787507/
- numeric ID: 2423746941787507 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 2423746941787507: Cannot parse data
- sources: MASTER-INDEX.json entry video 206; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-207

- slug: video-207
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1016103161518630/
- numeric ID: 1016103161518630 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1016103161518630: Cannot parse data
- sources: MASTER-INDEX.json entry video 207; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-208

- slug: video-208
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2454365415384127/
- numeric ID: 2454365415384127 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 2454365415384127: Cannot parse data
- sources: MASTER-INDEX.json entry video 208; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-209

- slug: video-209
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1345502374272589/
- numeric ID: 1345502374272589 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1345502374272589: Cannot parse data
- sources: MASTER-INDEX.json entry video 209; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-210

- slug: video-210
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1106482985706741/
- numeric ID: 1106482985706741 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1106482985706741: Cannot parse data
- sources: MASTER-INDEX.json entry video 210; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-211

- slug: video-211
- title/caption: UNKNOWN | motion: FEMALE single-subject, tilted-camera face close-up, pout -> tongue-out (visible, NOT tracked) -> pout/smile
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1F3uY7URAf/
- canonical URL: UNKNOWN (not recorded in index)
- numeric ID: UNKNOWN
- raw file on disk: path: ~/workspace/video-mocap/video211/v211.mp4; 2621379 B; SHA-256: e96296b1393e9bc13a56d7d61b760d214e8f864fe7caf26790d50d95bc9f69d5; (5.505 s, 165 frames)
- tracked-data location: ~/workspace/video-mocap/video211/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=165
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 211; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-212

- slug: video-212
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1EKk9b4umf/
- canonical URL: https://www.facebook.com/reel/1657509882752616/
- numeric ID: 1657509882752616 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1657509882752616: Cannot parse data (all three forms: share, canonical reel, m.facebook.com/watch?v=)
- sources: MASTER-INDEX.json entry video 212; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-213

- slug: video-213
- title/caption: UNKNOWN | motion: FEMALE single-subject, head-and-shoulders selfie, tongue-out (visible, NOT tracked) -> hand wave -> closed-eye sustained smile -> finger-to-chin
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1K4J7iGBMu/
- canonical URL: UNKNOWN (not recorded in index)
- numeric ID: UNKNOWN
- raw file on disk: path: ~/workspace/video-mocap/video213/v213.mp4; 1544655 B; SHA-256: 9bb5da0bb325e6b047803ae66ee781b79ed20d634dda7cbc370b2c98a7646f20; (5.062 s, 128 frames)
- tracked-data location: ~/workspace/video-mocap/video213/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=128
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 213; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-214

- slug: video-214
- title/caption: UNKNOWN | motion: FEMALE single-subject, extreme close-up with pink chin/jaw mask, eye open/close + lip movement visible but NOT tracked
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1d8A2mf3z1/
- canonical URL: UNKNOWN (not recorded in index)
- numeric ID: UNKNOWN
- raw file on disk: path: ~/workspace/video-mocap/video214/v214.mp4; 2126079 B; SHA-256: 675c71fab31110dd28b65018588eedc95ab1187b22c8d088c4645c46d3d7e0fd; (11.133 s, 334 frames)
- tracked-data location: ~/workspace/video-mocap/video214/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=332
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 214; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-215

- slug: video-215
- title/caption: UNKNOWN | motion: FEMALE single-subject, head-and-shoulders selfie, pout -> side-eye glance -> wide-eyed smile -> smiling side glance
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1EtVv4MtCn/
- canonical URL: UNKNOWN (not recorded in index)
- numeric ID: UNKNOWN
- raw file on disk: path: ~/workspace/video-mocap/video215/v215.mp4; 4600460 B; SHA-256: 59a0ded9e35c08f98bbbfde3bbe8e7a2f0714758ca5826cf957f737f66c3b39d; (19.457 s, 583 frames)
- tracked-data location: ~/workspace/video-mocap/video215/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=583
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 215; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-216

- slug: video-216
- title/caption: UNKNOWN | motion: FEMALE single-subject, black-and-white filter head-and-shoulders selfie, talking + sustained broad smile + hand wave at lens edge
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/18o4MnsF48/
- canonical URL: UNKNOWN (not recorded in index)
- numeric ID: UNKNOWN
- raw file on disk: path: ~/workspace/video-mocap/video216/v216.mp4; 1478102 B; SHA-256: d1588201805b29f772637beb65f4a3d41d5e8c99cf81dc7b32e78ca698e11839; (5.505 s, 148 frames)
- tracked-data location: ~/workspace/video-mocap/video216/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=148
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 216; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-217

- slug: video-217
- title/caption: UNKNOWN | motion: FEMALE single-subject, side/front-side arched-back couch pose, over-shoulder look, eyes closing, hand to hip, strong pout beat
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1BXRv8d1VN/
- canonical URL: UNKNOWN (not recorded in index)
- numeric ID: UNKNOWN
- raw file on disk: path: ~/workspace/video-mocap/video217/v217.mp4; 1501685 B; SHA-256: 4456048c040d5ef1e445fbe6d21ca7b9c09be70bc2d3e83ab40681bc0dde79ed; (5.989 s, 178 frames)
- tracked-data location: ~/workspace/video-mocap/video217/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=169
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 217; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-218

- slug: video-218
- title/caption: UNKNOWN | motion: FEMALE single-subject (lead only), one continuous gym take, circling camera: walk-in + sit-down ~0-~250 (seated confirmed f250) -> seated lat-pulldown reps ~250 …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1CE44KHj5S/
- canonical URL: UNKNOWN (not recorded in index)
- numeric ID: UNKNOWN
- raw file on disk: path: ~/workspace/video-mocap/video218/v218.mp4; 8152389 B; SHA-256: 71f0685458274d0db6b8096fadb4d1244c6cf31499e37b89885afdd66bc03b85; (52.963 s, 1588 frames)
- tracked-data location: ~/workspace/video-mocap/video218/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=1537
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 218; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-219

- slug: video-219
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1108249912054849/
- numeric ID: 1108249912054849 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1108249912054849: Cannot parse data
- sources: MASTER-INDEX.json entry video 219; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-220

- slug: video-220
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1129991876194145/
- numeric ID: 1129991876194145 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1129991876194145: Cannot parse data
- sources: MASTER-INDEX.json entry video 220; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-221

- slug: video-221
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2101540044083301/
- numeric ID: 2101540044083301 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 2101540044083301: Cannot parse data
- sources: MASTER-INDEX.json entry video 221; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-222

- slug: video-222
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2001877487154842/
- numeric ID: 2001877487154842 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 2001877487154842: Cannot parse data
- sources: MASTER-INDEX.json entry video 222; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-223

- slug: video-223
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1123957403348467/
- numeric ID: 1123957403348467 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1123957403348467: Cannot parse data
- sources: MASTER-INDEX.json entry video 223; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-224

- slug: video-224
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1844772533384690/
- numeric ID: 1844772533384690 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1844772533384690: Cannot parse data
- sources: MASTER-INDEX.json entry video 224; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-225

- slug: video-225
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1136110399202543/
- numeric ID: 1136110399202543 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1136110399202543: Cannot parse data
- sources: MASTER-INDEX.json entry video 225; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-226

- slug: video-226
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1883118073066155/
- numeric ID: 1883118073066155 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1883118073066155: Cannot parse data
- sources: MASTER-INDEX.json entry video 226; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-227

- slug: video-227
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2189948298263036/
- numeric ID: 2189948298263036 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video227/v227.mp4; SHA-256: fa34a96df85a47de545255757fac7d1deb37e6ccfc09b35a0c6cb9bcf136bf59; (vp9, 30.0 fps, 24.267 s, 728 frames)
- tracked-data location: ~/workspace/video-mocap/video227/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 227; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-228

- slug: video-228
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1581518930414755/
- numeric ID: 1581518930414755 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1581518930414755: Cannot parse data
- sources: MASTER-INDEX.json entry video 228; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-229

- slug: video-229
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2204772866752891/
- numeric ID: 2204772866752891 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 2204772866752891: Cannot parse data
- sources: MASTER-INDEX.json entry video 229; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-230

- slug: video-230
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1429908862635913/
- numeric ID: 1429908862635913 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1429908862635913: Cannot parse data
- sources: MASTER-INDEX.json entry video 230; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-231

- slug: video-231
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1131312122815196/
- numeric ID: 1131312122815196 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1131312122815196: Cannot parse data
- sources: MASTER-INDEX.json entry video 231; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-232

- slug: video-232
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1628173652114444/
- numeric ID: 1628173652114444 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1628173652114444: Cannot parse data
- sources: MASTER-INDEX.json entry video 232; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-233

- slug: video-233
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1796869311259822/
- numeric ID: 1796869311259822 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video233/v233.mp4; SHA-256: ce467e84b0bafa66564cfe70519580aacb913571d2954a0487b6530220c7d323; (vp9, 30.0 fps, 15.211 s, 456 frames)
- tracked-data location: ~/workspace/video-mocap/video233/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 233; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-234

- slug: video-234
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/39915524478060935/
- numeric ID: 39915524478060935 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video234/v234.mp4; SHA-256: 723580372a9f6f4ee7b3dd1f8e3e8f7456cf25d41a98df702b4a3350b6503fab; (vp9, 24.0 fps, 13.625 s, 327 frames)
- tracked-data location: ~/workspace/video-mocap/video234/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 234; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-235

- slug: video-235
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1862935108398061/
- numeric ID: 1862935108398061 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1862935108398061: Cannot parse data
- sources: MASTER-INDEX.json entry video 235; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-236

- slug: video-236
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2209196290000219/
- numeric ID: 2209196290000219 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 2209196290000219: Cannot parse data
- sources: MASTER-INDEX.json entry video 236; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-237

- slug: video-237
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1671433814628984/
- numeric ID: 1671433814628984 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1671433814628984: Cannot parse data
- sources: MASTER-INDEX.json entry video 237; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-238

- slug: video-238
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1101499469192749/
- numeric ID: 1101499469192749 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video238/v238.mp4; SHA-256: eb277a8853681333f2b186bf41b66881595cdb8218ce82a065df04ba9b99cfa4; (vp9, 30.0 fps, 6.767 s, 203 frames)
- tracked-data location: ~/workspace/video-mocap/video238/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 238; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-239

- slug: video-239
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1101709635814767/
- numeric ID: 1101709635814767 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1101709635814767: Cannot parse data
- sources: MASTER-INDEX.json entry video 239; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-240

- slug: video-240
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2182536522474651/
- numeric ID: 2182536522474651 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video240/v240.mp4; SHA-256: 72ec310b4f6f007c82e69fd730d9a934c9724762aa64669b3540e8603b90c088; (vp9, 30.0 fps, 7.269 s, 214 frames)
- tracked-data location: ~/workspace/video-mocap/video240/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 240; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-241

- slug: video-241
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1107403115214398/
- numeric ID: 1107403115214398 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1107403115214398: Cannot parse data
- sources: MASTER-INDEX.json entry video 241; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-242

- slug: video-242
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/28831675093165314/
- numeric ID: 28831675093165314 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 28831675093165314: Cannot parse data
- sources: MASTER-INDEX.json entry video 242; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-243

- slug: video-243
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1831624081505590/
- numeric ID: 1831624081505590 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1831624081505590: Cannot parse data
- sources: MASTER-INDEX.json entry video 243; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-244

- slug: video-244
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1851009712909896/
- numeric ID: 1851009712909896 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1851009712909896: Cannot parse data
- sources: MASTER-INDEX.json entry video 244; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-245

- slug: video-245
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1870857097275073/
- numeric ID: 1870857097275073 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1870857097275073: Cannot parse data
- sources: MASTER-INDEX.json entry video 245; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-246

- slug: video-246
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2318265125602624/
- numeric ID: 2318265125602624 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video246/v246.mp4; SHA-256: a4533ff8ce581902f19e4ad4b11cdab15b99365feb0118724afee15a7fa8ab7d; (vp9, 30.0 fps, 8.333 s, 250 frames)
- tracked-data location: ~/workspace/video-mocap/video246/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 246; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-247

- slug: video-247
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1090622203605140/
- numeric ID: 1090622203605140 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1090622203605140: Cannot parse data
- sources: MASTER-INDEX.json entry video 247; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-248

- slug: video-248
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1433045974994829/
- numeric ID: 1433045974994829 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1433045974994829: Cannot parse data
- sources: MASTER-INDEX.json entry video 248; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-249

- slug: video-249
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1816499582995022/
- numeric ID: 1816499582995022 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video249/v249.mp4; SHA-256: cc4e89bff8f0107b60a34b79de4b9cd2d64cdbf3a12c3477440409fdebbd70e1; (vp9, 30.0 fps, 10.3 s, 309 frames)
- tracked-data location: ~/workspace/video-mocap/video249/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 249; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-250

- slug: video-250
- title/caption: Melissa Coleman | motion: FEMALE single-subject, indoor rear/side posing with over-shoulder look, turn to front at end
- profile/performer: Melissa Coleman
- share URL: https://www.facebook.com/share/r/1EJ1kxDdQw/
- canonical URL: https://www.facebook.com/reel/1453891306717644/
- numeric ID: 1453891306717644 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video250/v250.mp4; 1069580 B; SHA-256: 070c8f51a8aa88ba6a42814d3e4c14254d8025b2b1b7c809ed50507cf2b16633; (30.0 fps, 10.833 s, 325 frames)
- tracked-data location: ~/workspace/video-mocap/video250/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 250; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-251

- slug: video-251
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1678318120387794/
- numeric ID: 1678318120387794 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video251/v251.mp4; SHA-256: 4e7099d695fa4513dfe4648f9a06e15e60586ae82b5bd3f7f673417e0b177549; (vp9, 30.0 fps, 18.167 s, 545 frames)
- tracked-data location: ~/workspace/video-mocap/video251/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 251; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-252

- slug: video-252
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2328025737774106/
- numeric ID: 2328025737774106 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 2328025737774106: Cannot parse data
- sources: MASTER-INDEX.json entry video 252; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-253

- slug: video-253
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1789659665585621/
- numeric ID: 1789659665585621 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1789659665585621: Cannot parse data
- sources: MASTER-INDEX.json entry video 253; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-254

- slug: video-254
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1101159069300851/
- numeric ID: 1101159069300851 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1101159069300851: Cannot parse data
- sources: MASTER-INDEX.json entry video 254; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-255

- slug: video-255
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1779348283134853/
- numeric ID: 1779348283134853 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1779348283134853: Cannot parse data
- sources: MASTER-INDEX.json entry video 255; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-256

- slug: video-256
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1576284067515990/
- numeric ID: 1576284067515990 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video256/v256.mp4; SHA-256: 8f0166a9e4b917d86c2e20ca355b34d72b97bb594b19526ec54abb4797c96744; (vp9, 30.0 fps, 14.467 s, 434 frames)
- tracked-data location: ~/workspace/video-mocap/video256/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 256; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-257

- slug: video-257
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/28451202344582688/
- numeric ID: 28451202344582688 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 28451202344582688: Cannot parse data
- sources: MASTER-INDEX.json entry video 257; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-258

- slug: video-258
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/4638960433029420/
- numeric ID: 4638960433029420 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 4638960433029420: Cannot parse data
- sources: MASTER-INDEX.json entry video 258; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-259

- slug: video-259
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/3537094796451917/
- numeric ID: 3537094796451917 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video259/v259.mp4; SHA-256: eb2a823d2d7a399d1837d4019fd9ff4bf5e369ba141dfbb2bc8cde21fd90c548; (vp9, 30.0 fps, 5.533 s, 166 frames)
- tracked-data location: ~/workspace/video-mocap/video259/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 259; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-260

- slug: video-260
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1791458998774381/
- numeric ID: 1791458998774381 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1791458998774381: Cannot parse data
- sources: MASTER-INDEX.json entry video 260; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-261

- slug: video-261
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1966681057625861/
- numeric ID: 1966681057625861 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1966681057625861: Cannot parse data
- sources: MASTER-INDEX.json entry video 261; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-262

- slug: video-262
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/4680431112277530/
- numeric ID: 4680431112277530 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 4680431112277530: Cannot parse data
- sources: MASTER-INDEX.json entry video 262; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-263

- slug: video-263
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/977429344827356/
- numeric ID: 977429344827356 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 977429344827356: Cannot parse data
- sources: MASTER-INDEX.json entry video 263; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-264

- slug: video-264
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1470516681646766/
- numeric ID: 1470516681646766 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1470516681646766: Cannot parse data
- sources: MASTER-INDEX.json entry video 264; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-265

- slug: video-265
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1432079678312917/
- numeric ID: 1432079678312917 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1432079678312917: Cannot parse data
- sources: MASTER-INDEX.json entry video 265; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-266

- slug: video-266
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/3430751627312452/
- numeric ID: 3430751627312452 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 3430751627312452: Cannot parse data
- sources: MASTER-INDEX.json entry video 266; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-267

- slug: video-267
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1689097729218014/
- numeric ID: 1689097729218014 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1689097729218014: Cannot parse data
- sources: MASTER-INDEX.json entry video 267; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-268

- slug: video-268
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1101601382480019/
- numeric ID: 1101601382480019 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video268/v268.mp4; SHA-256: eb367e33aee6a2755755595d3ee1b39b32e13cd0e4a97bbbb6c3ea144ac21d2e; (h264, 30.0 fps, 9.033 s, 271 frames)
- tracked-data location: ~/workspace/video-mocap/video268/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 268; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-269

- slug: video-269
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1424140196542260/
- numeric ID: 1424140196542260 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1424140196542260: Cannot parse data
- sources: MASTER-INDEX.json entry video 269; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-270

- slug: video-270
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1773521743923724/
- numeric ID: 1773521743923724 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1773521743923724: Cannot parse data
- sources: MASTER-INDEX.json entry video 270; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-271

- slug: video-271
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1795205648266996/
- numeric ID: 1795205648266996 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video271/v271.mp4; SHA-256: 79f00ce61ddcaac399be8e42591c2cea940976f63a879549e137890079a26f2a; (vp9, 30.0 fps, 7.7 s, 231 frames)
- tracked-data location: ~/workspace/video-mocap/video271/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 271; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-272

- slug: video-272
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1126879620030435/
- numeric ID: 1126879620030435 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1126879620030435: Cannot parse data
- sources: MASTER-INDEX.json entry video 272; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-273

- slug: video-273
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1095686653450680/
- numeric ID: 1095686653450680 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1095686653450680: Cannot parse data
- sources: MASTER-INDEX.json entry video 273; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-274

- slug: video-274
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1423653939345970/
- numeric ID: 1423653939345970 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1423653939345970: Cannot parse data
- sources: MASTER-INDEX.json entry video 274; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-275

- slug: video-275
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1667937665044345/
- numeric ID: 1667937665044345 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1667937665044345: Cannot parse data
- sources: MASTER-INDEX.json entry video 275; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-276

- slug: video-276
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/28886980987635368/
- numeric ID: 28886980987635368 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 28886980987635368: Cannot parse data
- sources: MASTER-INDEX.json entry video 276; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-277

- slug: video-277
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1673876851042921/
- numeric ID: 1673876851042921 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video277/v277.mp4; SHA-256: 7191655d1ffe74db3dfca0fb93c192d05d0b7cc09a942efa5433b045c857a8cf; (vp9, 29.99 fps, 4.635 s, 139 frames)
- tracked-data location: ~/workspace/video-mocap/video277/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 277; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-278

- slug: video-278
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1090605853753392/
- numeric ID: 1090605853753392 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1090605853753392: Cannot parse data
- sources: MASTER-INDEX.json entry video 278; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-279

- slug: video-279
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1407523261088487/
- numeric ID: 1407523261088487 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video279/v279.mp4; SHA-256: 3fe3c5ac25e0de9f66559e0c6eecc6168ea05fb0f717a54d349b94a8c95a095b; (vp9, 30.0 fps, 6.333 s, 190 frames)
- tracked-data location: ~/workspace/video-mocap/video279/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 279; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-280

- slug: video-280
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/4633787010186063/
- numeric ID: 4633787010186063 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 4633787010186063: Cannot parse data
- sources: MASTER-INDEX.json entry video 280; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-281

- slug: video-281
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1151890627338624/
- numeric ID: 1151890627338624 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1151890627338624: Cannot parse data
- sources: MASTER-INDEX.json entry video 281; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-282

- slug: video-282
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1096925289892509/
- numeric ID: 1096925289892509 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video282/v282.mp4; SHA-256: 8c47586f76064edb826053e70c0a23b2ec8e6ee5fbb80626d43ba11cbd704c17; (vp9, 30.0 fps, 9.1 s, 273 frames)
- tracked-data location: ~/workspace/video-mocap/video282/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 282; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-283

- slug: video-283
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1845847609904502/
- numeric ID: 1845847609904502 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1845847609904502: Cannot parse data
- sources: MASTER-INDEX.json entry video 283; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-284

- slug: video-284
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1634118831506575/
- numeric ID: 1634118831506575 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1634118831506575: Cannot parse data
- sources: MASTER-INDEX.json entry video 284; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-285

- slug: video-285
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1138961221826164/
- numeric ID: 1138961221826164 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video285/v285.mp4; SHA-256: 6192dc022d85223710b4b5294c2f2d6deffd705b694a971afc3a44a76e92e0d3; (vp9, 24.0 fps, 7.917 s, 190 frames)
- tracked-data location: ~/workspace/video-mocap/video285/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 285; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-286

- slug: video-286
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2353778955158991/
- numeric ID: 2353778955158991 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 2353778955158991: Cannot parse data
- sources: MASTER-INDEX.json entry video 286; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-287

- slug: video-287
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1590081319450850/
- numeric ID: 1590081319450850 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1590081319450850: Cannot parse data
- sources: MASTER-INDEX.json entry video 287; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-288

- slug: video-288
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1585448123331256/
- numeric ID: 1585448123331256 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1585448123331256: Cannot parse data
- sources: MASTER-INDEX.json entry video 288; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-289

- slug: video-289
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1650052530181025/
- numeric ID: 1650052530181025 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1650052530181025: Cannot parse data
- sources: MASTER-INDEX.json entry video 289; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-290

- slug: video-290
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2188537505340655/
- numeric ID: 2188537505340655 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 2188537505340655: Cannot parse data
- sources: MASTER-INDEX.json entry video 290; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-291

- slug: video-291
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1132093589507670/
- numeric ID: 1132093589507670 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1132093589507670: Cannot parse data
- sources: MASTER-INDEX.json entry video 291; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-292

- slug: video-292
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1133546005843252/
- numeric ID: 1133546005843252 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video292/v292.mp4; SHA-256: 8a42cce7b439bfeb2a54136aa7cb562073259a5fa5fc33e77a7027b61c39fa74; (VP9, 30 fps, 5.412 s, 162 frames)
- tracked-data location: ~/workspace/video-mocap/video292/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 292; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-293

- slug: video-293
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1096730413332921/
- numeric ID: 1096730413332921 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1096730413332921: Cannot parse data
- sources: MASTER-INDEX.json entry video 293; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-294

- slug: video-294
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2327949221077663/
- numeric ID: 2327949221077663 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 2327949221077663: Cannot parse data
- sources: MASTER-INDEX.json entry video 294; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-295

- slug: video-295
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2825968561133402/
- numeric ID: 2825968561133402 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video295/v295.mp4; SHA-256: 2e04e1202ea4404211f3ed0b0bb6f0bb6bca951f0026ff05d167b6835d751a48; (VP9, 30 fps, 3.067 s, 92 frames)
- tracked-data location: ~/workspace/video-mocap/video295/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 295; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-296

- slug: video-296
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1456340083093683/
- numeric ID: 1456340083093683 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1456340083093683: Cannot parse data
- sources: MASTER-INDEX.json entry video 296; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-297

- slug: video-297
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/27607284808948041/
- numeric ID: 27607284808948041 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 27607284808948041: Cannot parse data
- sources: MASTER-INDEX.json entry video 297; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-298

- slug: video-298
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2875635362811364/
- numeric ID: 2875635362811364 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 2875635362811364: Cannot parse data
- sources: MASTER-INDEX.json entry video 298; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-299

- slug: video-299
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1926518152050559/
- numeric ID: 1926518152050559 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1926518152050559: Cannot parse data
- sources: MASTER-INDEX.json entry video 299; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-300

- slug: video-300
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1578433140722357/
- numeric ID: 1578433140722357 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1578433140722357: Cannot parse data
- sources: MASTER-INDEX.json entry video 300; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-301

- slug: video-301
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/4622089704786874/
- numeric ID: 4622089704786874 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video301/v301.mp4; SHA-256: c3c1d2c832374e6dbed875ac4cd9d943b0ae63d1baec1ecf8d81a994a9bf4b2b; (VP9, 30 fps, 17.433 s, 523 frames)
- tracked-data location: ~/workspace/video-mocap/video301/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 301; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-302

- slug: video-302
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2234435347477356/
- numeric ID: 2234435347477356 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 2234435347477356: Cannot parse data
- sources: MASTER-INDEX.json entry video 302; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-303

- slug: video-303
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1616285449967141/
- numeric ID: 1616285449967141 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1616285449967141: Cannot parse data
- sources: MASTER-INDEX.json entry video 303; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-304

- slug: video-304
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/976502255502092/
- numeric ID: 976502255502092 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 976502255502092: Cannot parse data
- sources: MASTER-INDEX.json entry video 304; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-305

- slug: video-305
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1085397417448442/
- numeric ID: 1085397417448442 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1085397417448442: Cannot parse data
- sources: MASTER-INDEX.json entry video 305; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-306

- slug: video-306
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1113742304503259/
- numeric ID: 1113742304503259 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video306/v306.mp4; SHA-256: 65490fe2c266bb13db9fc4140ba6eb912979dbf1eaf2bf111270ccefd054ae2c; (vp9, 30.0 fps, 10.288 s, 308 frames)
- tracked-data location: ~/workspace/video-mocap/video306/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 306; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-307

- slug: video-307
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1497390858866366/
- numeric ID: 1497390858866366 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1497390858866366: Cannot parse data
- sources: MASTER-INDEX.json entry video 307; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-308

- slug: video-308
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1083668947873024/
- numeric ID: 1083668947873024 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1083668947873024: Cannot parse data
- sources: MASTER-INDEX.json entry video 308; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-309

- slug: video-309
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1053001377745380/
- numeric ID: 1053001377745380 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1053001377745380: Cannot parse data
- sources: MASTER-INDEX.json entry video 309; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-310

- slug: video-310
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/29868540406069944/
- numeric ID: 29868540406069944 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 29868540406069944: Cannot parse data
- sources: MASTER-INDEX.json entry video 310; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-311

- slug: video-311
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2142045370019804/
- numeric ID: 2142045370019804 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 2142045370019804: Cannot parse data
- sources: MASTER-INDEX.json entry video 311; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-312

- slug: video-312
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2391977454924869/
- numeric ID: 2391977454924869 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 2391977454924869: Cannot parse data
- sources: MASTER-INDEX.json entry video 312; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-313

- slug: video-313
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1690898059749037/
- numeric ID: 1690898059749037 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video313/v313.mp4; SHA-256: aa68c5ddb9e67fe0ea80fed8321388829d04f16877cf72e02cf53945822b6c06; (vp9, 30.0 fps, 12.833 s, 385 frames)
- tracked-data location: ~/workspace/video-mocap/video313/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 313; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-314

- slug: video-314
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/991255067386391/
- numeric ID: 991255067386391 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 991255067386391: Cannot parse data
- sources: MASTER-INDEX.json entry video 314; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-315

- slug: video-315
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1607629320301286/
- numeric ID: 1607629320301286 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1607629320301286: Cannot parse data
- sources: MASTER-INDEX.json entry video 315; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-316

- slug: video-316
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1651222303384844/
- numeric ID: 1651222303384844 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video316/v316.mp4; SHA-256: b4d8391541d1e05227faf388a1d141c06c848e7dda89facc018e867d9820220a; (vp9, 30.0 fps, 10.733 s, 322 frames)
- tracked-data location: ~/workspace/video-mocap/video316/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 316; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-317

- slug: video-317
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/992730753838312/
- numeric ID: 992730753838312 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 992730753838312: Cannot parse data
- sources: MASTER-INDEX.json entry video 317; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-318

- slug: video-318
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2976047006080061/
- numeric ID: 2976047006080061 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 2976047006080061: Cannot parse data
- sources: MASTER-INDEX.json entry video 318; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-319

- slug: video-319
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1105612415780963/
- numeric ID: 1105612415780963 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1105612415780963: Cannot parse data
- sources: MASTER-INDEX.json entry video 319; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-320

- slug: video-320
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1473214901291983/
- numeric ID: 1473214901291983 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video320/v320.mp4; SHA-256: fa31c54aedabaeee25a269f2af192693b46ff5954158cce714635f107c951f99; (vp9, 30.0 fps, 101.267 s, 3038 frames)
- tracked-data location: ~/workspace/video-mocap/video320/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 320; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-321

- slug: video-321
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2510019186169368/
- numeric ID: 2510019186169368 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 2510019186169368: Cannot parse data
- sources: MASTER-INDEX.json entry video 321; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-322

- slug: video-322
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/3259745020892201/
- numeric ID: 3259745020892201 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video322/v322.mp4; SHA-256: 4e0b3ab315837989a37a116aee32b063e4b24579aa36d695e1bfbd79e0055003; (vp9, 30.0 fps, 6.759 s, 202 frames)
- tracked-data location: ~/workspace/video-mocap/video322/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 322; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-323

- slug: video-323
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1814899472850697/
- numeric ID: 1814899472850697 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1814899472850697: Cannot parse data
- sources: MASTER-INDEX.json entry video 323; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-324

- slug: video-324
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1406562161683525/
- numeric ID: 1406562161683525 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1406562161683525: Cannot parse data
- sources: MASTER-INDEX.json entry video 324; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-325

- slug: video-325
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2332635360805528/
- numeric ID: 2332635360805528 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video325/v325.mp4; SHA-256: cf622d35d9bbdef6bd4c03b9f32d987ad42a8018a6bed7691a171f4f05fb52b6; (vp9, 30.0 fps, 42.067 s, 1262 frames)
- tracked-data location: ~/workspace/video-mocap/video325/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 325; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-326

- slug: video-326
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2950417048656003/
- numeric ID: 2950417048656003 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video326/v326.mp4; SHA-256: 6c3af0a4a4dfe72e17d8a62d56327aa5fc99fe6082a947507090f6cd98e1e831; (vp9, 30.0 fps, 10.474 s, 313 frames)
- tracked-data location: ~/workspace/video-mocap/video326/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 326; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-327

- slug: video-327
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1469181188396755/
- numeric ID: 1469181188396755 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video327/v327.mp4; SHA-256: f9aa99b013355d0d3c791b4a291338a78d439ad546db710037cb68ef1d36e897; (vp9, 29.97 fps, 6.666 s, 199 frames)
- tracked-data location: ~/workspace/video-mocap/video327/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 327; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-328

- slug: video-328
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1EwavnDAfe/
- canonical URL: https://www.facebook.com/reel/1654666319389272/
- numeric ID: 1654666319389272 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video328/v328.mp4; SHA-256: UNKNOWN (not recorded in index)
- tracked-data location: ~/workspace/video-mocap/video328/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 328; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-329

- slug: video-329
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1JFrvjM1hZ/
- canonical URL: https://www.facebook.com/reel/2032184864133837/
- numeric ID: 2032184864133837 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video329/v329.mp4; 18727183 B; SHA-256: 54ffcb95cf5e9f7a032fe7ebc1c02ccc3cb52f7ef73ba6030aa9847acaf6fd6f
- tracked-data location: ~/workspace/video-mocap/video329/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 329; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-330

- slug: video-330
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1JPZyAP69Q/
- canonical URL: https://www.facebook.com/reel/1458490847340003/
- numeric ID: 1458490847340003 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video330/v330.mp4; 1707459 B; SHA-256: 3013692bb1ce1fbc430333a7fceb80caf71c52d255cb39da63247d7d5224e52a
- tracked-data location: ~/workspace/video-mocap/video330/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 330; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-331

- slug: video-331
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/19yCHtY9ix/
- canonical URL: https://www.facebook.com/reel/3623478867815018/
- numeric ID: 3623478867815018 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video331/v331.mp4; 6305451 B; SHA-256: 8ff042d3615a24200b8c0ac801b941b92bf2975acb8dd48143ec25dd3155c0c7
- tracked-data location: ~/workspace/video-mocap/video331/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 331; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-332

- slug: video-332
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1Ew6Xw24Fs/
- canonical URL: https://www.facebook.com/reel/1867124917587844/
- numeric ID: 1867124917587844 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video332/v332.mp4; 1265400 B; SHA-256: 468d3ae45c178afae0823758a1c581c86eef5cdca4b3646127840849798ecd04
- tracked-data location: ~/workspace/video-mocap/video332/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 332; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-333

- slug: video-333
- title/caption: Calypsodreamsss
- profile/performer: Calypsodreamsss
- share URL: https://www.facebook.com/share/r/1EPUHSJatN/
- canonical URL: https://www.facebook.com/reel/1468037598494392/
- numeric ID: 1468037598494392 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video333/v333.mp4; SHA-256: e47199916dc6663436a5273b9a51bd89aa9c1ad1efa21f5ac6698824c4f8691d; (av1, 30.0 fps, 3.4 s, 102 frames)
- tracked-data location: ~/workspace/video-mocap/video333/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 333; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-334

- slug: video-334
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1756135669010759/
- numeric ID: 1756135669010759 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1756135669010759: Cannot parse data
- sources: MASTER-INDEX.json entry video 334; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-335

- slug: video-335
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2356285041860525/
- numeric ID: 2356285041860525 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 2356285041860525: Cannot parse data
- sources: MASTER-INDEX.json entry video 335; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-336

- slug: video-336
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1102514022142449/
- numeric ID: 1102514022142449 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video336/v336.mp4; SHA-256: 9fe9d6cb599b0bb85a80ca3d04663ff0e6314a6c55f7cfe9f77c0b5380cd51a3; (h264, 30.0 fps, 13.0 s, 390 frames)
- tracked-data location: ~/workspace/video-mocap/video336/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 336; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-337

- slug: video-337
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1439175294792986/
- numeric ID: 1439175294792986 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1439175294792986: Cannot parse data
- sources: MASTER-INDEX.json entry video 337; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-338

- slug: video-338
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1751867316082118/
- numeric ID: 1751867316082118 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1751867316082118: Cannot parse data
- sources: MASTER-INDEX.json entry video 338; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-339

- slug: video-339
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/921190417460421/
- numeric ID: 921190417460421 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 921190417460421: Cannot parse data
- sources: MASTER-INDEX.json entry video 339; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-340

- slug: video-340
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1283964474810336/
- numeric ID: 1283964474810336 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1283964474810336: Cannot parse data
- sources: MASTER-INDEX.json entry video 340; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-341

- slug: video-341
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2178885306397359/
- numeric ID: 2178885306397359 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video341/v341.mp4; SHA-256: a0b3bc97709e2a588d53d2b5891d7680b1f150c1b3f0f13c38932e88c6d2be34; (vp9, 30.0 fps, 34.53 s, 1035 frames)
- tracked-data location: ~/workspace/video-mocap/video341/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 341; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-342

- slug: video-342
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/28372519665773939/
- numeric ID: 28372519665773939 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video342/v342.mp4; SHA-256: 699554e94f7d8d0a91507f38f009d4c865d4c99dbf2cfab5f568a9b80a20cd87; (vp9, 30.0 fps, 18.467 s, 554 frames)
- tracked-data location: ~/workspace/video-mocap/video342/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 342; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-343

- slug: video-343
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1075563008569902/
- numeric ID: 1075563008569902 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1075563008569902: Cannot parse data
- sources: MASTER-INDEX.json entry video 343; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-344

- slug: video-344
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1082236717850416/
- numeric ID: 1082236717850416 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1082236717850416: Cannot parse data
- sources: MASTER-INDEX.json entry video 344; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-345

- slug: video-345
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/28503706502603609/
- numeric ID: 28503706502603609 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 28503706502603609: Cannot parse data
- sources: MASTER-INDEX.json entry video 345; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-346

- slug: video-346
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1465054368845043/
- numeric ID: 1465054368845043 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1465054368845043: Cannot parse data
- sources: MASTER-INDEX.json entry video 346; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-347

- slug: video-347
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2192957624982299/
- numeric ID: 2192957624982299 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video347/v347.mp4; SHA-256: d3c12d794189fc797ffd87b89a93c32595fbab2670cbf84014f9648f2a5b8ff1; (vp9, 30.0 fps, 10.427 s, 312 frames)
- tracked-data location: ~/workspace/video-mocap/video347/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 347; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-348

- slug: video-348
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/955995317057859/
- numeric ID: 955995317057859 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 955995317057859: Cannot parse data
- sources: MASTER-INDEX.json entry video 348; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-349

- slug: video-349
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/934060835966943/
- numeric ID: 934060835966943 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video349/v349.mp4; SHA-256: 4d49f70d651c40e7b984592acafae7fe967ef27f068db39106c6413701bb2202; (vp9, 30.0 fps, 11.913 s, 357 frames)
- tracked-data location: ~/workspace/video-mocap/video349/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 349; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-350

- slug: video-350
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2636944266722751/
- numeric ID: 2636944266722751 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 2636944266722751: Cannot parse data
- sources: MASTER-INDEX.json entry video 350; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-351

- slug: video-351
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1857750071854605/
- numeric ID: 1857750071854605 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video351/v351.mp4; SHA-256: 9ee7e1a3e3a436264cb5dcf2e8b4a39a0f870c5b91a4d28a7f77ef5a38e63e29; (vp9, 30.0 fps, 9.638 s, 288 frames)
- tracked-data location: ~/workspace/video-mocap/video351/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 351; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-352

- slug: video-352
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1069480559385632/
- numeric ID: 1069480559385632 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video352/v352.mp4; SHA-256: 483e36ad653528bd61a81827d0bfa8d17868651e8587f5daa048f153a6d1428a; (vp9, 29.97 fps, 7.966 s, 238 frames)
- tracked-data location: ~/workspace/video-mocap/video352/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 352; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-353

- slug: video-353
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1619857743183724/
- numeric ID: 1619857743183724 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video353/v353.mp4; SHA-256: 1ba1c5aba2fdaf15bb81551ebc06bc94e82cd043000060fa0a0098d594033b15; (vp9, 30.0 fps, 4.533 s, 136 frames)
- tracked-data location: ~/workspace/video-mocap/video353/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 353; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-354

- slug: video-354
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2074640796494835/
- numeric ID: 2074640796494835 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video354/v354.mp4; SHA-256: 5fa0a90c69131561fed5681104c397310288f5411c2f794b5d5a0e4df7bbfc51; (vp9, 30.0 fps, 17.811 s, 533 frames)
- tracked-data location: ~/workspace/video-mocap/video354/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 354; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-355

- slug: video-355
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1733428204610723/
- numeric ID: 1733428204610723 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video355/v355.mp4; SHA-256: 5aed548ba1a0ab96d7bbe94c38ecc37a31873518ea8291291eaa21f27b979441; (av1, 30.0 fps, 8.152 s, 244 frames)
- tracked-data location: ~/workspace/video-mocap/video355/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 355; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-356

- slug: video-356
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1081431368218107/
- numeric ID: 1081431368218107 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1081431368218107: Cannot parse data
- sources: MASTER-INDEX.json entry video 356; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-357

- slug: video-357
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/2183125893086830/
- numeric ID: 2183125893086830 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 2183125893086830: Cannot parse data
- sources: MASTER-INDEX.json entry video 357; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-358

- slug: video-358
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1782045853015815/
- numeric ID: 1782045853015815 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1782045853015815: Cannot parse data
- sources: MASTER-INDEX.json entry video 358; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-359

- slug: video-359
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/1437763628301439/
- numeric ID: 1437763628301439 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video359/v359.mp4; SHA-256: 048fa9297c3fdf4d815638602e43801a916f3de163419855fe700010b48083f8; (vp9, 30.0 fps, 7.92 s, 237 frames)
- tracked-data location: ~/workspace/video-mocap/video359/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 359; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-360

- slug: video-360
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/3365552886950822/
- numeric ID: 3365552886950822 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video360/v360.mp4; SHA-256: 801fdebee91c6cd1a62c4e1bbb4dcca0ee2095647483e6793cbbb3795e48f329; (vp9, 30.0 fps, 9.173 s, 275 frames)
- tracked-data location: ~/workspace/video-mocap/video360/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job)
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 360; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-361

- slug: video-361
- title/caption: UNKNOWN | motion: FEMALE single-subject, head-and-shoulders selfie indoors, talking / pout / smile, camera tilts sideways late. Body below chest NOT in frame.
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/19z4ToNdUR/
- canonical URL: https://www.facebook.com/reel/1892207201939646/
- numeric ID: 1892207201939646 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video361/v361.mp4; 1345762 B; SHA-256: 6639a1a6ce9b5a60e622de57baeb4af01c13f56463133f2035edb4ab9d5cdad2; (6.409 s, 188 frames)
- tracked-data location: ~/workspace/video-mocap/video361/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=188
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 361; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05); FB-DOWNLOADER-LOG.md L134–140; fb-batch-361-375-INDEX-UPDATE.md (repo docs/mocap-library/index/); fb-batch-361-375-INDEX-UPDATE.md (share/canonical/size/sha/frames/track counts)

## video-362

- slug: video-362
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/14sn4whtRVP/
- canonical URL: https://www.facebook.com/reel/1633995028468906/
- numeric ID: 1633995028468906 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video362/v362.mp4; 2481272 B; SHA-256: bcb9d6d852d4ec922fe1a2ba00cb750cfac3d202cab6724cae836d209538b75e; (h264, 576x1024, 25.0 fps, 29.954 s, 748 frames)
- tracked-data location: ~/workspace/video-mocap/video362/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=397
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box, highest DIRECT MP4 (Render-only 1080P not counted); no login, no private-video tool, no yt-dlp retry | original error (preserved): [facebook] 1633995028468906: Cannot parse data
- sources: MASTER-INDEX.json entry video 362; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05); FB-DOWNLOADER-LOG.md L134–140; fb-batch-361-375-INDEX-UPDATE.md; fb-batch-362-375-recovered-summary.json; docs/video-mocap/batch-362-375-recovered.json

## video-363

- slug: video-363
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1JCPbsn782/
- canonical URL: https://www.facebook.com/reel/915484651531130/
- numeric ID: 915484651531130 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video363/v363.mp4; 7513919 B; SHA-256: 84c6201aa1534a0d17481b920b3f4920700bcc3b010c4002a04a412f2762e9c7; (h264, 720x1280, 25.0 fps, 19.734 s, 491 frames)
- tracked-data location: ~/workspace/video-mocap/video363/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=320
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box, highest DIRECT MP4 (Render-only 1080P not counted); no login, no private-video tool, no yt-dlp retry | original error (preserved): [facebook] 915484651531130: Cannot parse data
- sources: MASTER-INDEX.json entry video 363; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05); FB-DOWNLOADER-LOG.md L134–140; fb-batch-361-375-INDEX-UPDATE.md; fb-batch-362-375-recovered-summary.json; docs/video-mocap/batch-362-375-recovered.json

## video-364

- slug: video-364
- title/caption: UNKNOWN | motion: FEMALE single-subject, head-and-shoulders indoors, eating a hot dog / pizza dog (on-screen text: 'Whatcha know about a pizza dog?'). Oral: wide jaw open, bite,  …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1DSMNRjxjt/
- canonical URL: https://www.facebook.com/reel/1410348454540184/
- numeric ID: 1410348454540184 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video364/v364.mp4; 2071032 B; SHA-256: b4d008f062e70337fd47231ebbd3fd615b610600ebf0ae58c68b80e97d0a5935; (15.624 s, 468 frames)
- tracked-data location: ~/workspace/video-mocap/video364/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=468
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 364; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05); FB-DOWNLOADER-LOG.md L134–140; fb-batch-361-375-INDEX-UPDATE.md; fb-batch-361-375-INDEX-UPDATE.md (share/canonical/size/sha/frames/track counts)

## video-365

- slug: video-365
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/v/14vnLatrUf2/
- canonical URL: https://www.facebook.com/steve.yell.1/videos/127354398202548/
- numeric ID: 127354398202548 (yt-dlp error string)
- raw file on disk: path: ~/workspace/video-mocap/video365/v365.mp4; 3448786 B; SHA-256: 95aef7e22a450731c03d5852c7fb823f0ce93ad062beca7254ced143ba46a8e9; (h264, 640x800, 30.0 fps, 18.83 s, 556 frames)
- tracked-data location: ~/workspace/video-mocap/video365/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=535
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box, highest DIRECT MP4 (Render-only 1080P not counted); no login, no private-video tool, no yt-dlp retry | original error (preserved): [facebook] 127354398202548: Cannot parse data
- sources: MASTER-INDEX.json entry video 365; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05); FB-DOWNLOADER-LOG.md L134–140; fb-batch-361-375-INDEX-UPDATE.md; fb-batch-362-375-recovered-summary.json; docs/video-mocap/batch-362-375-recovered.json

## video-366

- slug: video-366
- title/caption: UNKNOWN | motion: FEMALE single-subject, full-body dance in a bathroom, leopard outfit, black bonnet, holding an orange cup, arm swings and hip movement, close-up to camera at th …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1CJD3i25o6/
- canonical URL: https://www.facebook.com/reel/1109673922045884/
- numeric ID: 1109673922045884 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video366/v366.mp4; 4914347 B; SHA-256: 22ae37179f810bcb8cd2cc0fc1b05150ef2651b971f55ba2541a9283d6491d68; (14.933 s, 448 frames)
- tracked-data location: ~/workspace/video-mocap/video366/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=448
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 366; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05); FB-DOWNLOADER-LOG.md L134–140; fb-batch-361-375-INDEX-UPDATE.md; fb-batch-361-375-INDEX-UPDATE.md (share/canonical/size/sha/frames/track counts)

## video-367

- slug: video-367
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1ETRcTJCHA/
- canonical URL: https://www.facebook.com/reel/1605145504690598/
- numeric ID: 1605145504690598 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video367/v367.mp4; 3085043 B; SHA-256: abbcef90b83afa5d2e7341ed2560104baa6be32ea6b7346d0510840f664270ea; (h264, 720x1280, 30.0 fps, 19.267 s, 578 frames)
- tracked-data location: ~/workspace/video-mocap/video367/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=578
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box, highest DIRECT MP4 (Render-only 1080P not counted); no login, no private-video tool, no yt-dlp retry | original error (preserved): [facebook] 1605145504690598: Cannot parse data
- sources: MASTER-INDEX.json entry video 367; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05); FB-DOWNLOADER-LOG.md L134–140; fb-batch-361-375-INDEX-UPDATE.md; fb-batch-362-375-recovered-summary.json; docs/video-mocap/batch-362-375-recovered.json

## video-368

- slug: video-368
- title/caption: UNKNOWN | motion: FEMALE single-subject, gym dumbbell squat + overhead press, front camera then back camera, purple gym equipment.
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1CVbFBADy3/
- canonical URL: https://www.facebook.com/reel/1421948686271666/
- numeric ID: 1421948686271666 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video368/v368.mp4; 5857885 B; SHA-256: 947217d51df63858d71e920dbcfb38480da0a24983abfb3650c42284db666daa; (22.033 s, 661 frames)
- tracked-data location: ~/workspace/video-mocap/video368/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=661
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 368; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05); FB-DOWNLOADER-LOG.md L134–140; fb-batch-361-375-INDEX-UPDATE.md; fb-batch-361-375-INDEX-UPDATE.md (share/canonical/size/sha/frames/track counts)

## video-369

- slug: video-369
- title/caption: UNKNOWN | motion: FEMALE single-subject, back-to-camera squat hold indoors, on-screen text about training 30 minutes 3-5x a week. Face NOT VISIBLE, hands NOT DETECTED.
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1DtpbERPqZ/
- canonical URL: https://www.facebook.com/reel/1983113892608936/
- numeric ID: 1983113892608936 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video369/v369.mp4; 1209025 B; SHA-256: 45e45432536796b3f7b2f8f20e52e71835cd6e8768d9fefd5d3845b4752c7732; (6.133 s, 184 frames)
- tracked-data location: ~/workspace/video-mocap/video369/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=184
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 369; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05); FB-DOWNLOADER-LOG.md L134–140; fb-batch-361-375-INDEX-UPDATE.md; fb-batch-361-375-INDEX-UPDATE.md (share/canonical/size/sha/frames/track counts)

## video-370

- slug: video-370
- title/caption: UNKNOWN | motion: FEMALE-led 10-shot montage (frame-exact split, SHOTS.md): mirror selfie x3, outdoor street walk back view, food-container cutaways x3 (NON-PERSON, kept), back v …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/14yohSiZr3u/
- canonical URL: https://www.facebook.com/reel/2244926882737722/
- numeric ID: 2244926882737722 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video370/v370.mp4; 2512347 B; SHA-256: c4b08fef752e367f58b527a7cfb4f53a1db02773c68c6db3bbe37973cbffe70a; (9.967 s, 299 frames)
- tracked-data location: ~/workspace/video-mocap/video370/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=201
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 370; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05); FB-DOWNLOADER-LOG.md L134–140; fb-batch-361-375-INDEX-UPDATE.md; MASTER-INDEX.md reconciliation note (MONTAGE, 10 shots); fb-batch-361-375-INDEX-UPDATE.md (share/canonical/size/sha/frames/track counts)

## video-371

- slug: video-371
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1EjGa16P4Q/
- canonical URL: https://www.facebook.com/reel/961645320106160/
- numeric ID: 961645320106160 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video371/v371.mp4; 2001280 B; SHA-256: 7fb4353a0936a08a41ab2edfc045081b85eaa3304832081cb59be700cb58eff9; (h264, 720x1280, 30.0 fps, 12.4 s, 372 frames)
- tracked-data location: ~/workspace/video-mocap/video371/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=363
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box, highest DIRECT MP4 (Render-only 1080P not counted); no login, no private-video tool, no yt-dlp retry | original error (preserved): [facebook] 961645320106160: Cannot parse data
- sources: MASTER-INDEX.json entry video 371; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05); FB-DOWNLOADER-LOG.md L134–140; fb-batch-361-375-INDEX-UPDATE.md; fb-batch-362-375-recovered-summary.json; docs/video-mocap/batch-362-375-recovered.json

## video-372

- slug: video-372
- title/caption: UNKNOWN | motion: FEMALE single-subject, full-body dance indoors, white t-shirt, black waist trainer / shorts, arms up, hip movement, hand to hair.
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/reel/4906840122883481?mibextid=9drbnH&s=yWDuG2&fs=e
- canonical URL: https://www.facebook.com/reel/4906840122883481/
- numeric ID: 4906840122883481 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video372/v372.mp4; 5572133 B; SHA-256: 5f437ef5221181f262af6260378d717e6ff3c6680ef8a24241374499fa0abe15; (15.045 s, 451 frames)
- tracked-data location: ~/workspace/video-mocap/video372/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=451
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 372; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05); FB-DOWNLOADER-LOG.md L134–140; fb-batch-361-375-INDEX-UPDATE.md; fb-batch-361-375-INDEX-UPDATE.md (share/canonical/size/sha/frames/track counts)

## video-373

- slug: video-373
- title/caption: UNKNOWN | motion: FEMALE single-subject, face close-up talking, glasses, white top with red hearts, tongue-out visible in early frames (reference only, NOT tracked), smile and ey …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1CG2onGcaX/
- canonical URL: https://www.facebook.com/reel/1557688869716926/
- numeric ID: 1557688869716926 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video373/v373.mp4; 4533414 B; SHA-256: 983068ecb9af1a21a80d9892f0bcc5340928c8ddff11b864084d30c1f002d92f; (20.338 s, 538 frames)
- tracked-data location: ~/workspace/video-mocap/video373/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=536
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 373; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05); FB-DOWNLOADER-LOG.md L134–140; fb-batch-361-375-INDEX-UPDATE.md; fb-batch-361-375-INDEX-UPDATE.md (share/canonical/size/sha/frames/track counts)

## video-374

- slug: video-374
- title/caption: UNKNOWN | motion: FEMALE single-subject, axe throwing venue, striped top, beige pants, back-to-camera throw at target, then walk to target.
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/reel/1092520250427696?mibextid=9drbnH&s=yWDuG2&fs=e
- canonical URL: https://www.facebook.com/reel/1092520250427696/
- numeric ID: 1092520250427696 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video374/v374.mp4; 1875102 B; SHA-256: 03c8ecaf677c0ebe35f5067bfadf18360d37f81cc3c2b4861769b49e7e70652f; (7.895 s, 233 frames)
- tracked-data location: ~/workspace/video-mocap/video374/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=226
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 374; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05); FB-DOWNLOADER-LOG.md L134–140; fb-batch-361-375-INDEX-UPDATE.md; fb-batch-361-375-INDEX-UPDATE.md (share/canonical/size/sha/frames/track counts)

## video-375

- slug: video-375
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/reel/1800611914686298?mibextid=9drbnH&s=yWDuG2&fs=e
- canonical URL: https://www.facebook.com/reel/1800611914686298/
- numeric ID: 1800611914686298 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video375/v375.mp4; 11445221 B; SHA-256: 2a91e78ca087a868237bfda567c7a906e9aa9de908b845b07783df826abaca43; (h264, 720x1280, 30.0 fps, 62.761 s, 1879 frames)
- tracked-data location: ~/workspace/video-mocap/video375/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=1877
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED — recovered via: FDown.vn public link box, highest DIRECT MP4 (Render-only 1080P not counted); no login, no private-video tool, no yt-dlp retry | original error (preserved): [facebook] 1800611914686298: Cannot parse data
- sources: MASTER-INDEX.json entry video 375; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05); FB-DOWNLOADER-LOG.md L134–140; fb-batch-361-375-INDEX-UPDATE.md; fb-batch-362-375-recovered-summary.json; docs/video-mocap/batch-362-375-recovered.json

## video-390

- slug: video-390
- title/caption: Melanin Beauties
- profile/performer: Melanin Beauties
- share URL: https://www.facebook.com/share/1ENTXfvNn6/
- canonical URL: https://www.facebook.com/people/Melanin-Beauties/61557026456870/
- numeric ID: UNKNOWN
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — ERROR: Unsupported URL: https://www.facebook.com/people/Melanin-Beauties/61557026456870/...
- sources: MASTER-INDEX.json entry video 390; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-391

- slug: video-391
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/reel/26826713750359432/?mibextid=9drbnH&s=yWDuG2&fs=e
- canonical URL: https://www.facebook.com/reel/26826713750359432/
- numeric ID: 26826713750359432 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 26826713750359432: Cannot parse data
- sources: MASTER-INDEX.json entry video 391; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-392

- slug: video-392
- title/caption: TheLocdGoddesss
- profile/performer: TheLocdGoddesss
- share URL: https://www.pornhub.com/view_video.php?viewkey=677d0428104a5
- canonical URL: https://www.pornhub.com/view_video.php?viewkey=677d0428104a5
- numeric ID: Pornhub viewkey 677d0428104a5
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — ERROR: [PornHub] 677d0428104a5: Redirection detected; the video may be deleted or require login
- sources: MASTER-INDEX.json entry video 392; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-393

- slug: video-393
- title/caption: Marissa Sweet
- profile/performer: Marissa Sweet
- share URL: https://www.pornhub.com/view_video.php?viewkey=64fa0315d7a66
- canonical URL: https://www.pornhub.com/view_video.php?viewkey=64fa0315d7a66
- numeric ID: Pornhub viewkey 64fa0315d7a66
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — ERROR: unable to download video data: HTTP Error 474: Client Error
- sources: MASTER-INDEX.json entry video 393; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-394

- slug: video-394
- title/caption: daddysfav_x
- profile/performer: daddysfav_x
- share URL: https://www.pornhub.com/view_video.php?viewkey=6803eb991af23
- canonical URL: https://www.pornhub.com/view_video.php?viewkey=6803eb991af23
- numeric ID: Pornhub viewkey 6803eb991af23
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — ERROR: [PornHub] 6803eb991af23: This video is not available from your location due to geo restriction
- sources: MASTER-INDEX.json entry video 394; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-395

- slug: video-395
- title/caption: LovelyLittleLady92
- profile/performer: LovelyLittleLady92
- share URL: https://www.pornhub.com/view_video.php?viewkey=68608ccdb04ee
- canonical URL: https://www.pornhub.com/view_video.php?viewkey=68608ccdb04ee
- numeric ID: Pornhub viewkey 68608ccdb04ee
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — ERROR: unable to download video data: HTTP Error 474: Client Error
- sources: MASTER-INDEX.json entry video 395; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-396

- slug: video-396
- title/caption: Hanifasexy
- profile/performer: Hanifasexy
- share URL: https://www.pornhub.com/view_video.php?viewkey=6625203ca632a
- canonical URL: https://www.pornhub.com/view_video.php?viewkey=6625203ca632a
- numeric ID: Pornhub viewkey 6625203ca632a
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — ERROR: unable to download video data: HTTP Error 474: Client Error
- sources: MASTER-INDEX.json entry video 396; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-397

- slug: video-397
- title/caption: MilaMuse | motion: Acts-25 lane 2 (sucking/oral), clip O-1 of 5. Tracked sub-window 360.0-435.0 s (75 s) of a 588.19 s source; one continuous oral close-up take; female lead, face …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: MilaMuse
- share URL: https://www.pornhub.com/view_video.php?viewkey=69cad5cce0494
- canonical URL: https://www.pornhub.com/view_video.php?viewkey=69cad5cce0494
- numeric ID: Pornhub viewkey 69cad5cce0494
- raw file on disk: path: ~/workspace/video-mocap/video397/v397.mp4; 3777128 B; SHA-256: 0a3d49f4ec604fcc376f8cf95d2404af4b70a15868177e9de53675aa8c216b91; (75.07 s, 2252 frames)
- tracked-data location: ~/workspace/video-mocap/video397/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=2252
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 397; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-399

- slug: video-399
- title/caption: MilaMuse | motion: Acts-25 lane 2 (sucking/oral), clip O-3. Face blurred in source (face mesh 1/2100 — occlusion in source, not a tracker failure); pose, hands and body parameters …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: MilaMuse
- share URL: https://www.pornhub.com/view_video.php?viewkey=68c5ed056a97f
- canonical URL: https://www.pornhub.com/view_video.php?viewkey=68c5ed056a97f
- numeric ID: Pornhub viewkey 68c5ed056a97f
- raw file on disk: path: ~/workspace/video-mocap/video399/v399.mp4; 38749399 B; SHA-256: f7909358df007064c1292a4c3fcaf440aa4a6dad798b6c14360433c9681c5195; (70.03 s, 2100 frames)
- tracked-data location: ~/workspace/video-mocap/video399/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=2092
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 399; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-400

- slug: video-400
- title/caption: MilaMuse | motion: Acts-25 lane 2 (sucking/oral), clip O-4. Face occluded in source (face mesh 0/2100 — occlusion in source, not a tracker failure); pose, hands and body parameter …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: MilaMuse
- share URL: https://www.pornhub.com/view_video.php?viewkey=68ad11a28c968
- canonical URL: https://www.pornhub.com/view_video.php?viewkey=68ad11a28c968
- numeric ID: Pornhub viewkey 68ad11a28c968
- raw file on disk: path: ~/workspace/video-mocap/video400/v400.mp4; 23566386 B; SHA-256: 86faede0b81aaddb8b86d854a39672cd3e4d5f3db4950e9a7c0e9297121fd8bf; (70.03 s, 2100 frames)
- tracked-data location: ~/workspace/video-mocap/video400/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=2037
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 400; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-401

- slug: video-401
- title/caption: Kris Baumer | motion: Acts-25 lane 2 (sucking/oral), clip O-5. 45 s tracked clip; face 742/1350.
- profile/performer: Kris Baumer
- share URL: https://www.pornhub.com/view_video.php?viewkey=6ad860c54f0dd
- canonical URL: https://www.pornhub.com/view_video.php?viewkey=6ad860c54f0dd
- numeric ID: Pornhub viewkey 6ad860c54f0dd
- raw file on disk: path: ~/workspace/video-mocap/video401/v401.mp4; 37409763 B; SHA-256: 17a6a84587ccf9096a220214a29d886714fbb6888360b7a3ddd9c8a830fca327; (45.03 s, 1350 frames)
- tracked-data location: ~/workspace/video-mocap/video401/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=1334
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 401; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-407

- slug: video-407
- title/caption: UNKNOWN | motion: Stars-v2 lane gaping (Pornhub verified-uploader library). 60 s excerpt at 20% in (127.4 s) of a 636.99 s source; pose 1145/1799, face 1/1799. DRAFT: contact-she …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: UNKNOWN
- share URL: https://www.pornhub.com/view_video.php?viewkey=6625b094ec412
- canonical URL: https://www.pornhub.com/view_video.php?viewkey=6625b094ec412
- numeric ID: Pornhub viewkey 6625b094ec412
- raw file on disk: path: ~/workspace/video-mocap/video407/v407-excerpt.mp4; 6092989 B; SHA-256: 848f37e9fad2fdbd686babd78359d5ab8a21ddd06ffd300f550b4b6202e1dc48; (60.0 s, 1799 frames)
- tracked-data location: ~/workspace/video-mocap/video407/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=1145
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 407; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-408

- slug: video-408
- title/caption: Fanny squirting | motion: Stars-v2 lane squirting (Pornhub verified-uploader library). 60 s excerpt at 20% in (125.0 s) of a 624.93 s source; pose 1472/1711, face 5/1711. DRAFT: contact- …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: Fanny squirting
- share URL: https://www.pornhub.com/view_video.php?viewkey=6ab18221a900a
- canonical URL: https://www.pornhub.com/view_video.php?viewkey=6ab18221a900a
- numeric ID: Pornhub viewkey 6ab18221a900a
- raw file on disk: path: ~/workspace/video-mocap/video408/v408-excerpt.mp4; 13432096 B; SHA-256: ad0c2604acd19b5cb4f012b8fc25f92558da8f58f7c396ed0e7aa7e31d050fac; (60.08 s, 1711 frames)
- tracked-data location: ~/workspace/video-mocap/video408/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=1472
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 408; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-409

- slug: video-409
- title/caption: UNKNOWN | motion: Stars-v2 lane urine drinking / watersports (Pornhub verified-uploader library). 60 s excerpt at 20% in (94.5 s) of a 472.29 s source; pose 1679/1802, face 1304/ …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: UNKNOWN
- share URL: https://www.pornhub.com/view_video.php?viewkey=6a36b29b9c335
- canonical URL: https://www.pornhub.com/view_video.php?viewkey=6a36b29b9c335
- numeric ID: Pornhub viewkey 6a36b29b9c335
- raw file on disk: path: ~/workspace/video-mocap/video409/v409-excerpt.mp4; 63026139 B; SHA-256: a212c38ae87936c880a0962f0cfff1b2c83cf19017cd27a3d21b756380f419e2; (60.13 s, 1802 frames)
- tracked-data location: ~/workspace/video-mocap/video409/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=1679
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 409; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-428

- slug: video-428
- title/caption: Rodrigo Amor | motion: Acts-25 lane 4 (gaping). Whole 123.17 s file tracked; pose 3405/3695, face 1900/3695, hands 1524/3695.
- profile/performer: Rodrigo Amor
- share URL: https://www.pornhub.com/view_video.php?viewkey=6754b41548543
- canonical URL: https://www.pornhub.com/view_video.php?viewkey=6754b41548543
- numeric ID: Pornhub viewkey 6754b41548543
- raw file on disk: path: ~/workspace/video-mocap/video428/v428.mp4; 54256437 B; SHA-256: 72aede1ae39ed4f9d38e2a0fd2119457c022a5bb574fb653dea16418dac72e01; (123.17 s, 3695 frames)
- tracked-data location: ~/workspace/video-mocap/video428/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=3405
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 428; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-429

- slug: video-429
- title/caption: alexbreecooper | motion: Acts-25 lane 4 (gaping). Tracked window 2202 rows (source frames 10800-13001 of 13002); frames 0-10799 (prep/toy handling) NOT TRACKED, labelled, owed. Pose 204 …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: alexbreecooper
- share URL: https://www.pornhub.com/view_video.php?viewkey=6655b74aa52b0
- canonical URL: https://www.pornhub.com/view_video.php?viewkey=6655b74aa52b0
- numeric ID: Pornhub viewkey 6655b74aa52b0
- raw file on disk: path: ~/workspace/video-mocap/video429/v429.mp4; 132931172 B; SHA-256: 808bccfdbf6c0a05ace54184d2ae52b66bcf1dde8a1cc7e998d21dfc82029c00; (73.4 s, 2202 frames)
- tracked-data location: ~/workspace/video-mocap/video429/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=2041
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 429; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-430

- slug: video-430
- title/caption: Ksu Colt
- profile/performer: Ksu Colt
- share URL: https://www.pornhub.com/view_video.php?viewkey=66a46f529f2fb
- canonical URL: https://www.pornhub.com/view_video.php?viewkey=66a46f529f2fb
- numeric ID: Pornhub viewkey 66a46f529f2fb
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — ERROR: unable to download video data: HTTP Error 474: Client Error
- sources: MASTER-INDEX.json entry video 430; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-431

- slug: video-431
- title/caption: apocalypsex369 | motion: Acts-25 lane 4 (gaping). Tracked window 3150 rows; intro frames 0-449 and remainder 3601-16884 NOT TRACKED, labelled, owed. Pose 2008/3150, face 385/3150.
- profile/performer: apocalypsex369
- share URL: https://www.pornhub.com/view_video.php?viewkey=6529cffdd2a65
- canonical URL: https://www.pornhub.com/view_video.php?viewkey=6529cffdd2a65
- numeric ID: Pornhub viewkey 6529cffdd2a65
- raw file on disk: path: ~/workspace/video-mocap/video431/v431.mp4; 145970975 B; SHA-256: b140d9363025a40f2dc4b909c0c01d81abc03dff5bcfa246519090addbc26fa0; (105.0 s, 3150 frames)
- tracked-data location: ~/workspace/video-mocap/video431/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=2008
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 431; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-432

- slug: video-432
- title/caption: NowFaceBaby | motion: Acts-25 lane 4 (gaping). Tracked window 3150 rows (best face coverage in the lane); intro frames 0-449 and remainder 3601-18654 NOT TRACKED, labelled, owed. Pos …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: NowFaceBaby
- share URL: https://www.pornhub.com/view_video.php?viewkey=65c3a36c60f52
- canonical URL: https://www.pornhub.com/view_video.php?viewkey=65c3a36c60f52
- numeric ID: Pornhub viewkey 65c3a36c60f52
- raw file on disk: path: ~/workspace/video-mocap/video432/v432.mp4; 113240296 B; SHA-256: 376165c5a2218dd8f825dcbed22dc177d7484c931a7d0de9494c1d34dde488bf; (105.0 s, 3150 frames)
- tracked-data location: ~/workspace/video-mocap/video432/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=2973
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 432; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-433

- slug: video-433
- title/caption: UNKNOWN | motion: Stars-v2 horizontal category fisting (XVideos public free video page). Tracked 20 s segment 300.0-320.0 s of a 637 s source, sampled every 2nd frame; pose 44/30 …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: UNKNOWN
- share URL: UNKNOWN (not recorded in index)
- canonical URL: UNKNOWN (not recorded in index)
- numeric ID: XVideos source_id oltilec0d02
- raw file on disk: path: ~/workspace/video-mocap/video433/v433_seg.mp4; 2092205 B; SHA-256: da6745396198bfa23a8563ebe895648a5c872286c85768a6c4f8583ab7aca954; (20.0 s, 300 frames)
- tracked-data location: ~/workspace/video-mocap/video433/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=44
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 433; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-434

- slug: video-434
- title/caption: UNKNOWN | motion: Stars-v2 horizontal category deepthroat (XVideos public free video page). Tracked 20 s segment 200.0-220.0 s of a 1037 s source, sampled every 2nd frame; pose 2 …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: UNKNOWN
- share URL: UNKNOWN (not recorded in index)
- canonical URL: UNKNOWN (not recorded in index)
- numeric ID: XVideos source_id opvekdo01d7
- raw file on disk: path: ~/workspace/video-mocap/video434/v434_seg.mp4; 1887186 B; SHA-256: d4a24c33c0bc73490e5afbf9706cc56ba61f6cca4f00152841d1c151c0400199; (20.0 s, 250 frames)
- tracked-data location: ~/workspace/video-mocap/video434/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=250
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 434; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-435

- slug: video-435
- title/caption: UNKNOWN | motion: Stars-v2 horizontal category creampie (XVideos public free video page). Tracked 20 s segment 340.0-360.0 s of a ? s source, sampled every 2nd frame; pose 250/25 …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: UNKNOWN
- share URL: UNKNOWN (not recorded in index)
- canonical URL: UNKNOWN (not recorded in index)
- numeric ID: XVideos source_id upuadbb16e7
- raw file on disk: path: ~/workspace/video-mocap/video435/v435_seg.mp4; 1132284 B; SHA-256: ab9695bd64425c2c3719598d9ecfe1cc91b11d6957585ddc63bfde989fd6a35e; (20.0 s, 250 frames)
- tracked-data location: ~/workspace/video-mocap/video435/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=250
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 435; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-436

- slug: video-436
- title/caption: UNKNOWN | motion: Stars-v2 horizontal category bukkake (XVideos public free video page). Tracked 20 s segment 210.0-230.0 s of a ? s source, sampled every 2nd frame; pose 225/300 …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: UNKNOWN
- share URL: UNKNOWN (not recorded in index)
- canonical URL: UNKNOWN (not recorded in index)
- numeric ID: XVideos source_id ooudulha58e
- raw file on disk: path: ~/workspace/video-mocap/video436/v436_seg.mp4; 4978134 B; SHA-256: 759eefe4184c881fa275922881e14b89fac912dd51d60dacfdfda6fe7462489a; (20.0 s, 300 frames)
- tracked-data location: ~/workspace/video-mocap/video436/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=225
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 436; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-437

- slug: video-437
- title/caption: UNKNOWN | motion: Stars-v2 horizontal category rimming-anilingus (XVideos public free video page). Tracked 20 s segment 370.0-390.0 s of a ? s source, sampled every 2nd frame; po …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: UNKNOWN
- share URL: UNKNOWN (not recorded in index)
- canonical URL: UNKNOWN (not recorded in index)
- numeric ID: XVideos source_id omdpffcea41
- raw file on disk: path: ~/workspace/video-mocap/video437/v437_seg.mp4; 2940708 B; SHA-256: 26bbe861616dcefacd15e3cb1d3606917b8deeafcc9969559b08814f7030c638; (20.0 s, 250 frames)
- tracked-data location: ~/workspace/video-mocap/video437/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=242
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 437; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-438

- slug: video-438
- title/caption: UNKNOWN | motion: Stars-v2 horizontal category pegging (XVideos public free video page). Tracked 20 s segment 540.0-560.0 s of a ? s source, sampled every 2nd frame; pose 250/250 …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: UNKNOWN
- share URL: UNKNOWN (not recorded in index)
- canonical URL: UNKNOWN (not recorded in index)
- numeric ID: XVideos source_id oommfdp25d0
- raw file on disk: path: ~/workspace/video-mocap/video438/v438_seg.mp4; 2134583 B; SHA-256: ced3517d8be8143a1a51d2ca253b602ca5b06b2bf515dba2bc81f9433931ff2f; (20.0 s, 250 frames)
- tracked-data location: ~/workspace/video-mocap/video438/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=250
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 438; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-439

- slug: video-439
- title/caption: UNKNOWN | motion: Stars-v2 horizontal category prostate-play (XVideos public free video page). Tracked 20 s segment 5.0-25.0 s of a ? s source, sampled every 2nd frame; pose 298/ …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: UNKNOWN
- share URL: UNKNOWN (not recorded in index)
- canonical URL: UNKNOWN (not recorded in index)
- numeric ID: XVideos source_id omviehe128e
- raw file on disk: path: ~/workspace/video-mocap/video439/v439_seg.mp4; 2287166 B; SHA-256: c5bff22d89f780e86a5407dda4fe5209a001f7ce02477376aef22c3b95520c59; (20.0 s, 300 frames)
- tracked-data location: ~/workspace/video-mocap/video439/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=298
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 439; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-440

- slug: video-440
- title/caption: UNKNOWN | motion: Stars-v2 horizontal category sounding (XVideos public free video page). Tracked 20 s segment 200.0-220.0 s of a 341 s source, sampled every 2nd frame; pose 87/3 …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: UNKNOWN
- share URL: UNKNOWN (not recorded in index)
- canonical URL: UNKNOWN (not recorded in index)
- numeric ID: XVideos source_id kdbhufo6ef7
- raw file on disk: path: ~/workspace/video-mocap/video440/v440_seg.mp4; 1198094 B; SHA-256: 52bb4039ca19d6815ffc563c36646a7fd95235f96de8c0d538e85e61261fe9f1; (20.0 s, 300 frames)
- tracked-data location: ~/workspace/video-mocap/video440/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=87
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 440; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-441

- slug: video-441
- title/caption: UNKNOWN | motion: Stars-v2 horizontal category bondage-restraint (XVideos public free video page). Tracked 20 s segment 600.0-620.0 s of a ? s source, sampled every 2nd frame; po …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: UNKNOWN
- share URL: UNKNOWN (not recorded in index)
- canonical URL: UNKNOWN (not recorded in index)
- numeric ID: XVideos source_id kfeiacdbc8e
- raw file on disk: path: ~/workspace/video-mocap/video441/v441_seg.mp4; 1536754 B; SHA-256: f4692fcb86477b7fd2c00b474be7b9c53210550068bbcda75f773f4f8f5b805f; (20.0 s, 300 frames)
- tracked-data location: ~/workspace/video-mocap/video441/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=294
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 441; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-442

- slug: video-442
- title/caption: UNKNOWN | motion: Stars-v2 horizontal category impact-play-spanking (XVideos public free video page). Tracked 20 s segment 565.0-585.0 s of a ? s source, sampled every 2nd frame; …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: UNKNOWN
- share URL: UNKNOWN (not recorded in index)
- canonical URL: UNKNOWN (not recorded in index)
- numeric ID: XVideos source_id omhuede3bc6
- raw file on disk: path: ~/workspace/video-mocap/video442/v442_seg.mp4; 1763948 B; SHA-256: 15a7fc474b55a50205c31eaed09e5564a62796c0aaa546ea128dcebcae1837ac; (20.0 s, 285 frames)
- tracked-data location: ~/workspace/video-mocap/video442/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=283
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 442; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-443

- slug: video-443
- title/caption: UNKNOWN | motion: Stars-v2 horizontal category feet-foot-worship (XVideos public free video page). Tracked 20 s segment 120.0-140.0 s of a ? s source, sampled every 2nd frame; po …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: UNKNOWN
- share URL: UNKNOWN (not recorded in index)
- canonical URL: UNKNOWN (not recorded in index)
- numeric ID: XVideos source_id ouapvub25f1
- raw file on disk: path: ~/workspace/video-mocap/video443/v443_seg.mp4; 1730342 B; SHA-256: 614bee5f8a7f7ab0b5db58ac63d5d31e6b4fc0d0607fc70365ebfd8193ac0d0a; (20.0 s, 250 frames)
- tracked-data location: ~/workspace/video-mocap/video443/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=250
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 443; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-444

- slug: video-444
- title/caption: UNKNOWN | motion: Stars-v2 horizontal category lactation (XVideos public free video page). Tracked 20 s segment 160.0-180.0 s of a ? s source, sampled every 2nd frame; pose 257/3 …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: UNKNOWN
- share URL: UNKNOWN (not recorded in index)
- canonical URL: UNKNOWN (not recorded in index)
- numeric ID: XVideos source_id oltpolb7d55
- raw file on disk: path: ~/workspace/video-mocap/video444/v444_seg.mp4; 2500961 B; SHA-256: 7bee7ae749b017618bc4eabb6c95707c8e720015be7c68fd873f18cb72df0a94; (20.0 s, 300 frames)
- tracked-data location: ~/workspace/video-mocap/video444/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=257
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 444; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-445

- slug: video-445
- title/caption: UNKNOWN | motion: Stars-v2 horizontal category pregnant (XVideos public free video page). Tracked 20 s segment 300.0-320.0 s of a ? s source, sampled every 2nd frame; pose 250/25 …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: UNKNOWN
- share URL: UNKNOWN (not recorded in index)
- canonical URL: UNKNOWN (not recorded in index)
- numeric ID: XVideos source_id kfofcvoac70
- raw file on disk: path: ~/workspace/video-mocap/video445/v445_seg.mp4; 1487401 B; SHA-256: ee5f4b371be3bf65ba71d970ad94bf70af9bc771c8772cd2c7e7b3eae39e608d; (20.0 s, 250 frames)
- tracked-data location: ~/workspace/video-mocap/video445/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=250
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 445; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-454

- slug: video-454
- title/caption: Karilicous Lilicous | motion: FEMALE single-subject, outdoors at a pool/waterpark, pink bikini top + lavender shorts, walking toward camera holding a drink, talking/posing; camera follows, e …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: Karilicous Lilicous
- share URL: https://www.facebook.com/share/r/1ag6an3eqj/
- canonical URL: https://www.facebook.com/reel/1144628908090085/
- numeric ID: 1144628908090085 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video454/v454.mp4; 2929173 B; SHA-256: f997c5b8d511827b69fa06d7f9e026a9ec4044ba90f71ee135fa11a35b48be6b; (18.364 s, 547 frames)
- tracked-data location: ~/workspace/video-mocap/video454/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=547
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 454; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-455

- slug: video-455
- title/caption: SexyBaka Cosplays | motion: FEMALE single-subject, indoors kitchen, red curly hair, black spider-web bodysuit, talking / lip-sync to camera with on-screen text ('okay?', 'To be told, I pro …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: SexyBaka Cosplays
- share URL: https://www.facebook.com/share/r/1S6YUCFHDG/
- canonical URL: https://www.facebook.com/reel/876978048737558/
- numeric ID: 876978048737558 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video455/v455.mp4; 2242753 B; SHA-256: 53e72dd3fd84ac63792e7c4797982454b0ac2047d72122d5bc95e5b5464a7ef6; (10.308 s, 309 frames)
- tracked-data location: ~/workspace/video-mocap/video455/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=309
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 455; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-456

- slug: video-456
- title/caption: Chimocurves | motion: FEMALE-led GROUP, gym, lead subject (grey top, blue patterned leggings) back-to-camera standing/talking; two other women nearby (one in black, one in dark blue  …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: Chimocurves
- share URL: https://www.facebook.com/share/r/189nErh5Pk/
- canonical URL: https://www.facebook.com/reel/1083020301008052/
- numeric ID: 1083020301008052 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video456/v456.mp4; 5159963 B; SHA-256: 90889fba54b4bdad88f786110759aa2e971b0f50ed89be1c6feea748988d58e0; (31.867 s, 956 frames)
- tracked-data location: ~/workspace/video-mocap/video456/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=956
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 456; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-457

- slug: video-457
- title/caption: AngelFerrnandezz | motion: FEMALE single-subject, seated indoors, white Under Armour t-shirt, talking to camera, hands on lap/thighs, smiling/laughing through much of the clip; on-screen  …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: AngelFerrnandezz
- share URL: https://www.facebook.com/share/r/1Ycr3HsfMW/
- canonical URL: https://www.facebook.com/reel/1451430239779948/
- numeric ID: 1451430239779948 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video457/v457.mp4; 1563875 B; SHA-256: 4b573cec522ca6bfdd1d5ed985a90915229e33a8422bcd34b380cc55e76fb6ad; (13.606 s, 408 frames)
- tracked-data location: ~/workspace/video-mocap/video457/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=408
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 457; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-458

- slug: video-458
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/19dceSqwaQ/
- canonical URL: https://www.facebook.com/reel/2160721151498542/
- numeric ID: 2160721151498542 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 2160721151498542: Cannot parse data
- sources: MASTER-INDEX.json entry video 458; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-459

- slug: video-459
- title/caption: Twinadime | motion: FEMALE-led, outdoors in a suburban front yard, lead subject (floral sports bra, tan shorts) pushing a lawn mower, pausing to talk/gesture at the camera (hands o …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: Twinadime
- share URL: https://www.facebook.com/share/v/1FiW4LRNm5/
- canonical URL: https://www.facebook.com/watch/?v=1395426556005690
- numeric ID: 1395426556005690 (watch?v= id (not a reel))
- raw file on disk: path: ~/workspace/video-mocap/video459/v459.mp4; 79501085 B; SHA-256: 6909431f0c33fc1cd72a089350a9327964d036a70da2f81131a090fedf8dc9d3; (191.864 s, 5754 frames)
- tracked-data location: ~/workspace/video-mocap/video459/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=5754
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 459; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-460

- slug: video-460
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1Myjh6RqkS/
- canonical URL: https://www.facebook.com/reel/1151587437405513/
- numeric ID: 1151587437405513 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1151587437405513: Cannot parse data
- sources: MASTER-INDEX.json entry video 460; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-461

- slug: video-461
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/reel/1709689324159984?mibextid=9drbnH&s=yWDuG2&fs=e
- canonical URL: https://www.facebook.com/reel/1709689324159984/
- numeric ID: 1709689324159984 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 1709689324159984: Cannot parse data (all three forms: share, canonical reel, m.facebook.com/watch?v=)
- sources: MASTER-INDEX.json entry video 461; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-462

- slug: video-462
- title/caption: Neenahbtch | motion: FEMALE single-subject, indoors in front of a white door / mirror, long blonde wavy hair, brown long-sleeve bodysuit, posing and turning to camera — hand on hip, …[truncated in this row; full caption in MASTER-INDEX.json]
- profile/performer: Neenahbtch
- share URL: https://www.facebook.com/share/r/17pz8iVjN9/
- canonical URL: https://www.facebook.com/reel/1110514021801528/
- numeric ID: 1110514021801528 (canonical reel URL)
- raw file on disk: path: ~/workspace/video-mocap/video462/v462.mp4; 1820747 B; SHA-256: 07dc9cba0159d2f1f1181196715e793a35da5b62bb021cd97637823257a71439; (10.285 s, 298 frames)
- tracked-data location: ~/workspace/video-mocap/video462/ — REPORT.md + motion-notes JSON + CSVs (per index/log convention; on-disk verification is the disk lane's job); pose_rows=298
- render/output files: none recorded in MASTER-INDEX.json
- status: TRACKED
- sources: MASTER-INDEX.json entry video 462; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-463

- slug: video-463
- title/caption: bedras
- profile/performer: bedras
- share URL: https://x.com/bedras/status/2118032735096787387
- canonical URL: https://x.com/bedras/status/2118032735096787387
- numeric ID: X status 2118032735096787387
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [twitter] 2118032735096787387: Unable to download JSON metadata — guest token read timed out (api.x.com hangs from this VM); gallery-dl: api.x.com read timed out, KeyError 'guest_token'
- sources: MASTER-INDEX.json entry video 463; MASTER-INDEX.md readable tables + reconciliation notes (2026-11-05)

## video-477

- slug: video-477
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1Dd84m6FaD/
- canonical URL: https://www.facebook.com/reel/1731261551500969/
- numeric ID: 1731261551500969
- raw file on disk: none — no file ever obtained
- tracked-data location: ~/workspace/video-mocap/video477/FAILED.md (log L141, L144)
- render/output files: none
- status: FAILED — "Cannot parse data" on all pinned forms (share + reel + mobile-watch, both watch variants); yt-dlp 2026.10.26 already latest. FDown browser FAILED 2026-11-06 ~02:00 — 'private video' verdict x2 (Cloudflare cleared on 2nd browser). getfvid DNS dead; downvideo 'private' verdict after CAPTCHA pass. ALL ROUTES EXHAUSTED — remaining: Jay upload / browser takeover.
- sources: FB-DOWNLOADER-LOG.md L141–144; absent from MASTER-INDEX.json (duplicate check clean: share code + reel ID both absent)

## video-478

- slug: video-478
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/19v4WEYcxV/
- canonical URL: https://www.facebook.com/reel/28967171242933634/
- numeric ID: 28967171242933634
- raw file on disk: none — no file ever obtained
- tracked-data location: ~/workspace/video-mocap/video478/FAILED.md (log L152)
- render/output files: none
- status: FAILED — yt-dlp pinned forms (share, reel, m-watch, www-watch, reel ?s=cl): ALL "Cannot parse data". FDown browser pass: REFUSED by safety policy before doing anything (no visit, no verdict, no file). gallery-dl 1.32.19: share/reel "Unsupported URL"; watch URLs "No results". Background run: plain yt-dlp SSL error; --no-check-certificate HTTP 403. Remaining: Jay upload or Jay browser takeover.
- sources: FB-DOWNLOADER-LOG.md L146–152; absent from MASTER-INDEX.json (share + reel absent)

## video-2505

- slug: video-2505
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1FUthFZEC5/
- canonical URL: https://www.facebook.com/reel/1446125364033395/
- numeric ID: 1446125364033395
- raw file on disk: none — no file ever obtained (download attempted to /tmp/2505dl)
- tracked-data location: ~/workspace/video-mocap/video2505/FAILED.md + CLAIM.txt (log L159)
- render/output files: none
- status: FAILED — yt-dlp pinned forms (share link, canonical reel URL): BOTH "Cannot parse data" (reel 1446125364033395). mdown logged-out mode FAILED — yt-dlp "Cannot parse data"; fdown_style_resolve: no published video URL on the public watch page (JS shell); browser_resolve: reel is age-gated (18+), Facebook requires a login — no video served to a logged-out browser. Remaining: GetFVid browser route (parent job). Same three forms not to be retried in a loop.
- sources: FB-DOWNLOADER-LOG.md L154–160; absent from MASTER-INDEX.json (share code + reel ID absent from MASTER-INDEX, all FAILED.md, all INDEX-UPDATE.md)

## video-2507

- slug: video-2507
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: UNKNOWN (not recorded in log)
- canonical URL: UNKNOWN (not recorded in log)
- numeric ID: UNKNOWN
- raw file on disk: UNKNOWN — GetFVid browser task was still running when the fixed-downloader order landed; outcome not recorded in the log
- tracked-data location: UNKNOWN
- render/output files: UNKNOWN
- status: UNKNOWN / PENDING — GetFVid browser task still running when the 2026-11-08 fixed-downloader order landed; it is NOT re-run; 2507 waits on the fixed downloader. No file, no error recorded in the log.
- sources: FB-DOWNLOADER-LOG.md L166–167; absent from MASTER-INDEX.json

## video-2508

- slug: video-2508
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: UNKNOWN (not recorded in log)
- canonical URL: UNKNOWN (not recorded in log)
- numeric ID: UNKNOWN
- raw file on disk: UNKNOWN (path/bytes/hash not recorded in the log)
- tracked-data location: UNKNOWN — tracked-data location not recorded in the log
- render/output files: UNKNOWN
- status: DOWNLOADED — public reel, downloaded first try via yt-dlp (log L164–166: 'Public reels DO download first try (2508, 2515, 2516)'). File facts not recorded in the log.
- sources: FB-DOWNLOADER-LOG.md L164–167; absent from MASTER-INDEX.json

## video-2513

- slug: video-2513
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: UNKNOWN (not recorded in log)
- canonical URL: https://www.facebook.com/reel/2187626708488718/
- numeric ID: 2187626708488718
- raw file on disk: none — no file
- tracked-data location: ~/workspace/video-mocap/video2513/FAILED.md (log L166)
- render/output files: none
- status: FAILED — all four forms tried, all "Cannot parse data" (fixed downloader proof run 2026-11-08 ~18:00 UTC). GATED — the fixed downloader cannot get it; next step: signed-in session (Jay's explicit say) or Jay sending the file.
- sources: FB-DOWNLOADER-LOG.md L164–167; absent from MASTER-INDEX.json

## video-2514

- slug: video-2514
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: UNKNOWN (not recorded in log)
- canonical URL: UNKNOWN (not recorded in log)
- numeric ID: UNKNOWN
- raw file on disk: UNKNOWN (path/bytes/hash not recorded in the log)
- tracked-data location: UNKNOWN — tracked-data location not recorded in the log
- render/output files: UNKNOWN
- status: DOWNLOADED via GetFVid before the 2026-11-08 fixed-downloader order — the last one; the order stands from 2513/2517/2518 on. File facts not recorded in the log.
- sources: FB-DOWNLOADER-LOG.md L166–167; absent from MASTER-INDEX.json

## video-2515

- slug: video-2515
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: UNKNOWN (not recorded in log)
- canonical URL: UNKNOWN (not recorded in log)
- numeric ID: UNKNOWN
- raw file on disk: UNKNOWN (path/bytes/hash not recorded in the log)
- tracked-data location: UNKNOWN — tracked-data location not recorded in the log
- render/output files: UNKNOWN
- status: DOWNLOADED — public reel, downloaded direct via yt-dlp the same day (log L166: '2515 + 2516 downloaded direct via yt-dlp the same day (public reels) — do not re-download'). File facts not recorded in the log.
- sources: FB-DOWNLOADER-LOG.md L164–167; absent from MASTER-INDEX.json

## video-2516

- slug: video-2516
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: https://www.facebook.com/share/r/1F7gG86sXA/
- canonical URL: UNKNOWN (not recorded in the log)
- numeric ID: UNKNOWN
- raw file on disk: none — dry-run only, no file written (log L165)
- tracked-data location: UNKNOWN — tracked-data location not recorded in the log
- render/output files: UNKNOWN
- status: DOWNLOADED (public reel) — repo copy of the fixed downloader run from the repo path, dry-run on public reel 2516 (share 1F7gG86sXA): extraction OK, no file written. Also listed with 2515 as downloaded direct via yt-dlp the same day — do not re-download.
- sources: FB-DOWNLOADER-LOG.md L164–167; absent from MASTER-INDEX.json

## video-2517

- slug: video-2517
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: UNKNOWN (not recorded in log)
- canonical URL: https://www.facebook.com/reel/2323952078171654/
- numeric ID: 2323952078171654
- raw file on disk: none — no file
- tracked-data location: ~/workspace/video-mocap/video2517/FAILED.md (log L166)
- render/output files: none
- status: FAILED — all four forms tried, all "Cannot parse data" (fixed downloader proof run 2026-11-08 ~18:00 UTC). GATED — the fixed downloader cannot get it; next step: signed-in session (Jay's explicit say) or Jay sending the file. The running 2517 GetFVid task was stopped by the parent when the fixed-downloader order landed.
- sources: FB-DOWNLOADER-LOG.md L163–167; absent from MASTER-INDEX.json

## video-2518

- slug: video-2518
- title/caption: UNKNOWN
- profile/performer: UNKNOWN
- share URL: UNKNOWN (not recorded in log)
- canonical URL: https://www.facebook.com/reel/2021556311764844/
- numeric ID: 2021556311764844
- raw file on disk: none — no file
- tracked-data location: ~/workspace/video-mocap/video2518/FAILED.md (log L166)
- render/output files: none
- status: FAILED — all four forms tried, all "Cannot parse data" (fixed downloader proof run 2026-11-08 ~18:00 UTC). GATED — the fixed downloader cannot get it; next step: signed-in session (Jay's explicit say) or Jay sending the file.
- sources: FB-DOWNLOADER-LOG.md L164–167; absent from MASTER-INDEX.json

## video-UNKNOWN-miss-anjela-grid-152

- slug: video-UNKNOWN (MASTER-INDEX.json entry with video: null; Miss Anjela grid tile 152, page 'Miss Anjela (profile 61574768731891)')
- title/caption: Miss Anjela
- profile/performer: Miss Anjela
- share URL: UNKNOWN (not recorded in index)
- canonical URL: https://www.facebook.com/reel/955226590476760/
- numeric ID: 955226590476760 (canonical reel URL)
- raw file on disk: none — no file (FAILED / never downloaded)
- tracked-data location: none — no file, no track, no clip (MASTER-INDEX.md failed table)
- render/output files: none recorded in MASTER-INDEX.json
- status: FAILED — [facebook] 955226590476760: Cannot parse data
- sources: MASTER-INDEX.json entry with video: null (position 351 in the videos list; grid_tile 152); MASTER-INDEX.md reconciliation notes

---

# §B — Owner-sent & evaluated videos (chat transcripts)

## Totals

- Distinct video URLs: **104**
- Facebook: **33** (15 owner-sent, 18 assistant-sent/owner-approved)
- YouTube: **69** (35 owner-sent/owner-identified, 34 assistant-sent/owner-approved)
- Instagram: **2** (assistant-found candidates for an owner ask)
- TikTok: **0**

---

## FACEBOOK — owner-sent

### F1 — Katyana cheek-pull / tongue reel
- URL: https://www.facebook.com/share/r/19UGr9EA1M/ → canonical https://www.facebook.com/reel/1671531537709193
- Date sent: 2026-11-08 ~21:40–21:47 CST (sent twice)
- Sent by: owner
- Owner's words: "Need this mocapped"
- What it is: 13 s vertical close-up by creator Katyana — chin on hand → finger pulls cheek out, wide grin, very long tongue extended and wagged. FACE + TONGUE mocap subject, not body. Downloaded 2026-11-09 via browser route at 720p after repo downloader failed ("Cannot parse data", PR #64/#65).
- Video ID: 1671531537709193
- Sources: memory/2026-11-08.md#L7868, memory/2026-11-09.md#L55, #L70, #L4093, #L1171; PP/BAB side chat

### F2 — squishyymama leg-day waddle (GLUTE PHYSICS BAR)
- URL: https://www.facebook.com/share/r/1JXi1wyQcc/ ; also sent as https://www.facebook.com/reel/2430215264052490/
- Date sent: 2026-11-08 ~22:13 CST (share link); direct reel link re-sent 2026-11-17 ~07:01 EST in both side chats
- Sent by: owner
- Owner's words: "u need ass moving at least this good in my physics in all my repos"
- What it is: "How I be walking around the gym on leg day", by squishyymama, posted 2026-11-05. Leg-day waddle skit, glutes swaying/bouncing/flexing through a walking gait with side/back turns; circular semi-spin butt-isolation performance. Raw file on disk `~/workspace/_glute-study-20261108/reel.mp4`, 188 frames, 6.29 s. Standing quality bar for ALL soft-body/glute physics in ALL repos.
- Video ID: 2430215264052490
- Sources: memory/2026-11-08.md#L7933, #L8125, #L8245; memory/2026-11-17.md#L2932; PP/BAB chat turns 1877730f / 3497a710, BAB chat turns 47adedad / f3417a0a

### F3 — Reel to mocap, content UNKNOWN
- URL: https://www.facebook.com/share/r/1bG4vQepWU/ → canonical https://www.facebook.com/reel/1695079522145293/
- Date sent: 2026-11-09 ~15:35 CST; owner re-sent 2026-11-10 ("Here's another video to mocap")
- Sent by: owner
- Owner's words: "Here's another video to mocap"
- What it is: UNKNOWN — decoded to reel 1695079522145293; no content description recorded. Acquire+mocap lane launched 2026-11-09 (workdir `~/workspace/_reel-1695079522145293/`), pending at flush.
- Video ID: 1695079522145293
- Sources: memory/2026-11-09.md#L5157; memory/2026-11-10.md#L89

### F4 — Reel "And get this", content UNKNOWN
- URL: https://www.facebook.com/share/r/1FurLux3UQ/
- Date sent: 2026-11-09 ~14:19 CST
- Sent by: owner
- Owner's words: "And get this"
- What it is: UNKNOWN — acquire + mocap-track ordered; lane b76ff3ea launched, neither reel identified or downloaded yet at flush. NOTE: the FB reels finisher the same day landed reels 1057776333934361 (ANN Contortion Art) and 1103774702571620 (D'LAI reaction duet) — these are plausibly F4/F5 but the share-link→reel mapping is NOT recorded, so they are listed separately (F6/F7).
- Video ID: not decoded in any record
- Sources: memory/2026-11-09.md#L4797

### F5 — Reel "And this", content UNKNOWN
- URL: https://www.facebook.com/share/r/1Hm8KVaqsm/
- Date sent: 2026-11-09 ~14:19 CST
- Sent by: owner
- Owner's words: "And this"
- What it is: UNKNOWN — same as F4. See F4 note re F6/F7.
- Video ID: not decoded in any record
- Sources: memory/2026-11-09.md#L4797

### F6 — ANN Contortion Art reel
- URL: https://facebook.com/reel/1057776333934361
- Date sent: 2026-11-09 (owner reel batch; landed by FB reels finisher, PR #146 merged)
- Sent by: owner (batch; see F4 note on mapping uncertainty)
- Owner's words: (batch order "And get this" / "And this" — mapping to this reel unrecorded)
- What it is: ANN Contortion Art, posted 2026-10-31. VP9 1080×1920, 30 fps, 11.435 s. Tracked 343 frames — pose/hands 343/343, face 0/343 (face down-turned/small). Suits BODY layer.
- Video ID: 1057776333934361
- Sources: memory/2026-11-09.md#L5338

### F7 — D'LAI reaction duet reel
- URL: https://facebook.com/reel/1103774702571620
- Date sent: 2026-11-09 (owner reel batch; landed by FB reels finisher, PR #146 merged)
- Sent by: owner (batch; see F4 note on mapping uncertainty)
- Owner's words: (batch order "And get this" / "And this" — mapping to this reel unrecorded)
- What it is: D'LAI reaction duet, posted 2026-11-08. AV1 1440×2560, 30 fps, 48.467 s. Tracked 1,454 frames — pose 99.8%, face 96.2%, hands 50.0%; jawOpen max 0.658, mouthSmile ~0.95. Suits FACE layer; widest measured jaw source (exceeds Katyana reel).
- Video ID: 1103774702571620
- Sources: memory/2026-11-09.md#L5338

### F8 — Lio Rush / Cipher expression reference reel
- URL: https://www.facebook.com/share/v/19SQuTVvic/ → https://www.facebook.com/reel/1463752412522247/
- Date sent: 2026-10-09
- Sent by: owner
- Owner's words: (supplied as visual reference for Cipher/Lio Rush expressions, mannerisms, antics, gags)
- What it is: Lio Rush reel — intense nose-to-nose setup, extreme whites-of-eyes roll with mouth agape, full-body snapback, startled palms-out pose, rubbery jaw/lip work, springy bounce, prank setup → absurd sell → victory pose. Study notes at `~/workspace/voice-clone-work/cipher/lio-rush-study-notes.md`.
- Video ID: 1463752412522247
- Sources: memory/2026-10-09.md#L464

### F9 — zurihart.milk goth catgirl dance reel (→ Valerie / Zuri Hart)
- URL: https://www.facebook.com/share/r/18hvi5BCsr/ → https://www.facebook.com/reel/2628568687656180/
- Date sent: 2026-11-11 14:16 CST
- Sent by: owner
- Owner's words: "Need a character based on her too."
- What it is: zurihart.milk, posted 2026-11-09 06:35, 1,249 likes / 45 comments. Woman with voluminous curly black hair, black gothic outfit (corset, sheer lace sleeves, short pleated skirt, sheer stockings, tall boots) doing anime catgirl dance/persona ("ohayo gozaimasu", "nya", "ara ara"); on-screen text "one man's cringe is another man's treasure." Became Dream Girl character Valerie / Zuri Hart. Dossier: `docs/research/ZURIHART-MILK-2026-11-11.md`.
- Video ID: 2628568687656180
- Sources: memory/2026-11-11.md#L5107, #L5434

### F10 — zurihart.milk second reel (car selfie)
- URL: https://facebook.com/reel/1140833648319260
- Date sent: 2026-11-11 (found during Valerie research, owner-ordered discovery)
- Sent by: assistant-found (owner-ordered research into her accounts)
- Owner's words: (owner ordered Google/image/Linktree discovery on her)
- What it is: zurihart.milk, 2026-11-07 — car selfie, yellow-and-navy striped polo, gold 'T' pendant, gold rings. Text-verified only, no still saved, FB login-walls direct fetch.
- Video ID: 1140833648319260
- Sources: memory/2026-11-11.md#L6596

### F11 — Crazy Rari "Duck and Cover" (Dream Girl quality bar)
- URL: https://www.facebook.com/share/v/1AEKi6QE6Y/
- Date sent: 2026-11-13 01:25 CT (with 3 screenshots)
- Sent by: owner
- Owner's words: "Video right here is a good example of the FPS and the frames per second and the drawings per second and I want the background moving and the quality of our show but like in our universe language"
- What it is: Showrunner TV, "Crazy Rari" S1 E1 "Duck and Cover", 97.4 s. Measured: 24.0 fps, 1280×720, 2,337 frames, ~46 cuts (~1 per 2.1 s), DPS ~12.5/s effective (action bursts 20–24/s, still holds 0–5/s). Study staged to branch `docs/crazy-rari-study`.
- Video ID: not in URL (share/v link; canonical reel ID not recorded)
- Sources: memory/2026-11-13.md#L1555, #L1859, #L2134, #L3102

### F12 — Caridescent "just a happy lil guy" reel
- URL: https://www.facebook.com/share/r/1M98sZxCCf/ → https://facebook.com/reel/1871257910561358/
- Date sent: 2026-11-14 ~13:33 CT
- Sent by: owner
- Owner's words: "Study this"
- What it is: Caridescent, posted 2026-11-13 10:00 CT, 121K reactions, 956 comments, 5.6K shares. NOT animation: 30 s live-action macro video, one continuous shot — real silver fineliner pen and tiny ink doodle on warm-white paper; pen slowly descends to boop the doodle's hair spike (~0:27), near-seamless loop. Lessons: restraint, timing-as-physics, hair as one silhouette, loop design.
- Video ID: 1871257910561358
- Sources: memory/2026-11-14.md#L6805, #L6855

### F13 — Reel for Rigify, content UNKNOWN
- URL: https://www.facebook.com/share/r/1K9Bg1Xq7c/
- Date sent: 2026-11-14 ~17:48 CT
- Sent by: owner
- Owner's words: "use this also and rigify if u can"
- What it is: UNKNOWN — fetch/watch pending at flush; lane b4fea181 (workdir `~/workspace/_fb-reel-rigify-20261114/`) to study it and apply Blender Rigify (likely to Tammy's base fix, on a copy only).
- Video ID: not decoded in any record
- Sources: memory/2026-11-14.md#L8926, #L9245

### F14 — Theory voice reference reel (Niya Jae / Theory)
- URL: https://www.facebook.com/reel/980595241288694/
- Date sent: 2026-10-09 (owner-supplied voice reference candidate 1/2)
- Sent by: owner
- Owner's words: (supplied as Theory's voice reference; owner listened and confirmed it sounds like Niya Jae/Theory)
- What it is: Facebook reel whose audio was extracted as Theory's confirmed voice reference. 12 s reference segment saved at `~/workspace/voice-clone-work/theory/theory-voice-ref.m4a`. Candidate 2/2 was NOT a speaking reference (crunching/camera sounds only).
- Video ID: 980595241288694
- Sources: memory/2026-10-09.md#L830

### F15 — Filip Zieba "jester maxxing" reel
- URL: https://www.facebook.com/share/r/ (share link; decoded to reel 736139899525350 by Filip Zieba — share-link code not recorded, only the reel ID)
- Date sent: 2026-11-10
- Sent by: owner
- Owner's words: "I feel like I need to do this."
- What it is: "jester maxxing" reel by Filip Zieba — medieval court jester as licensed truth-teller; Stańczyk named; caption "Few will understand, even fewer will put this lost esoteric wisdom to use".
- Video ID: 736139899525350
- Sources: memory/2026-11-10.md#L2554

## FACEBOOK — assistant-sent, owner-approved

Standing basis: owner directed the Wizard Gang / TRIPPEDD page runners to keep posting without per-post approval (2026-10-09), and later "Make all those posts"; TRIPPEDD drafts posted on explicit "Post em" (2026-10-19). All are published page reels.

### F16 — Wizard Gang launch pilot reel
- URL: https://facebook.com/reel/2077538232905719/
- Date: 2026-10-08 ~15:03 CDT
- Sent by: assistant-sent, owner-approved ("start running the page")
- What it is: LAUNCH / "THE COUNCIL RISES" — verified 50 s 16:9 pilot, published to Wizard Gang Page.
- Video ID: 2077538232905719
- Sources: memory/2026-10-08.md#L1436

### F17 — ECHO scene drop reel
- URL: https://facebook.com/reel/1692992309089042/
- Date: 2026-10-09
- Sent by: assistant-sent, owner-approved (autonomous runner)
- What it is: 4.77 s clip cut from EP01 concat (16.0–20.75 s, Echo's spray-can pilot shot).
- Video ID: 1692992309089042
- Sources: memory/2026-10-09.md#L612, #L840

### F18 — Concrete Dragon gameplay reel
- URL: https://facebook.com/reel/1824435765556593/
- Date: 2026-10-09
- Sent by: assistant-sent, owner-approved (autonomous runner)
- What it is: 20 s vertical gameplay reel, captured from real build; voice: first-person dev, price $4.99, no date promised.
- Video ID: 1824435765556593
- Sources: memory/2026-10-09.md#L620

### F19 — HOLLOW robe spotlight reel
- URL: https://facebook.com/reel/2685925768493059/
- Date: 2026-10-10
- Sent by: assistant-sent, owner-approved (autonomous runner)
- What it is: HOLLOW robe spotlight, 4.4 s EP01 cut (27.2–31.6 s). Caption "Sit. #WizardGang".
- Video ID: 2685925768493059
- Sources: memory/2026-10-10.md#L761

### F20 — Concrete Dragon commerce reel
- URL: https://facebook.com/reel/1401175388897967/
- Date: 2026-10-10
- Sent by: assistant-sent, owner-approved (autonomous runner)
- What it is: Commerce reel, real captured combat footage, $4.99 + itch link in caption.
- Video ID: 1401175388897967
- Sources: memory/2026-10-10.md#L853

### F21 — Cipher "Paper, Who Needs Paper?" reel
- URL: https://facebook.com/reel/2707381089680953/
- Date: 2026-10-10
- Sent by: assistant-sent, owner-approved (owner-titled, owner-authorized promo)
- What it is: 20 s Cipher C4 money-scene clip. Caption hashtags #WizardGang #HeSeesYou #TRIPPEDD #IndieAnimation #Cartoon. Owner's own in-app post of it hit 219 views.
- Video ID: 2707381089680953
- Sources: memory/2026-10-10.md#L1583, #L1735; memory/2026-10-11.md#L1236

### F22 — KIKO robe spotlight reel
- URL: https://facebook.com/reel/945558018237350/
- Date: 2026-10-11
- Sent by: assistant-sent, owner-approved (autonomous runner)
- What it is: KIKO robe spotlight, 6.8 s EP01 cut (243.6–250.4 s). Caption "Case notes. Arrived late again… #WizardGang #Kiko".
- Video ID: 945558018237350
- Sources: memory/2026-10-11.md#L801

### F23 — Wizard Gang title card (sound version) reel
- URL: https://facebook.com/reel/1637696227948391/
- Date: 2026-10-10
- Sent by: assistant-sent, owner-approved (owner requested soundscape version)
- What it is: 10 s Wizard Gang title card with ocean/underwater sounds, seagulls, sparkly magical sounds.
- Video ID: 1637696227948391
- Sources: memory/2026-10-10.md#L1546

### F24 — Wizard Gang title card (silent version) reel
- URL: https://facebook.com/reel/1012017028566637/
- Date: 2026-10-10
- Sent by: assistant-sent, owner-approved (earlier version; superseded by F23, not reported deleted)
- What it is: Original 10 s Wizard Gang title card, silent.
- Video ID: 1012017028566637
- Sources: memory/2026-10-10.md#L1546

### F25 — ASHES robe spotlight reel
- URL: https://facebook.com/reel/1090818013925567/
- Date: 2026-10-12
- Sent by: assistant-sent, owner-approved (autonomous runner)
- What it is: ASHES robe spotlight, EP01 cut 5.0–10.8 s. Caption "The council does not explain itself. It declares. Red is mine. The grin stays. #WizardGang".
- Video ID: 1090818013925567
- Sources: memory/2026-10-12.md#L1008

### F26 — STATIC scene drop reel
- URL: https://facebook.com/reel/2162065507727903/
- Date: 2026-10-15
- Sent by: assistant-sent, owner-approved (autonomous runner; owner later corrected clip-source: cut from unfinished base, not finished dialogue v10 — CLIP SOURCE LAW resulted)
- What it is: 6.0 s 1920×1080 cut (218–224 s) from wizard-gang-ep01-16x9.mp4 (unfinished base, no dialogue). Caption "Yo. Static talkin… Episode 1 is OUT."
- Video ID: 2162065507727903
- Sources: memory/2026-10-15.md#L1855, #L2776

### F27 — LOTI commercial reel (duplicate, owner said keep it)
- URL: https://facebook.com/reel/1845841940185097/
- Date: 2026-10-15
- Sent by: assistant-sent, owner-approved after the fact (owner confirmed "It's a duplicate", then "Keep it" / "It has views")
- What it is: 60.6 s LOTI commercial (YouTube version: commercial + disclaimer card + leprechaun end card), post 122097119823515720 on TRIPPEDD page. Duplicate of an earlier LOTI reel; kept because it has views.
- Video ID: 1845841940185097
- Sources: memory/2026-10-15.md#L2822, #L3540, #L4098

### F28 — ONYX scene drop reel
- URL: https://facebook.com/reel/1422702010065445/
- Date: 2026-10-19
- Sent by: assistant-sent, owner-approved (autonomous runner; cut from FINISHED EP01 release)
- What it is: 7 s 1920×1080 cut (198.0–205.0 s, cards-table beat) from finished EP01 release. Caption "The cards do not lie. I do not talk. #WizardGang".
- Video ID: 1422702010065445
- Sources: memory/2026-10-19.md#L2334, #L2995

### F29 — TRIPPEDD bump 01 reel ("Post em")
- URL: https://facebook.com/reel/2022539212013575/
- Date: 2026-10-19 ~11:58 CDT
- Sent by: assistant-sent, owner-approved (owner: "Post em")
- What it is: Network hype bump, bump-01-stay-trippedd-5s.mp4, TRIPPEDD page.
- Video ID: 2022539212013575
- Sources: memory/2026-10-19.md#L3003, #L3407

### F30 — TRIPPEDD bump 07 reel ("Post em")
- URL: https://facebook.com/reel/1656869325959326/
- Date: 2026-10-19 ~11:58 CDT
- Sent by: assistant-sent, owner-approved (owner: "Post em")
- What it is: Show drops bump, bump-07-wg-promo-15s.mp4, TRIPPEDD page.
- Video ID: 1656869325959326
- Sources: memory/2026-10-19.md#L3004, #L3408

### F31 — Wizard Gang EP01 full episode reel
- URL: https://facebook.com/reel/1641822914221172/
- Date: 2026-10-13 night
- Sent by: assistant-sent, owner-approved (owner posted EP01 himself overnight 10-14 as well; this is the page reel)
- What it is: Full EP01 as a Facebook Reel on the Wizard Gang page, 1920×1080, 300.16 s (5:01), source wizard-gang-ep01-16x9.mp4.
- Video ID: 1641822914221172
- Sources: memory/2026-10-14.md#L665

### F32 — LOTI commercial Facebook reel
- URL: https://facebook.com/reel/1078018345051746/
- Date: 2026-10-11 ~22:10–22:13 CDT
- Sent by: assistant-sent, owner-approved (owner-directed publish)
- What it is: "Luck Of The Irish™" LOTI commercial posted natively to the TRIPPEDD page as a Reel. Reached 60 views in first 24 h.
- Video ID: 1078018345051746
- Sources: memory/2026-10-11.md#L2292, #L2354

### F33 — William Carlin podcast clip (Aaron Ruben voice ref)
- URL: https://www.facebook.com/boyd.heimer/videos/1293639998553840
- Date: 2026-10-09
- Sent by: assistant-found (owner-asked voice research on William/Aaron Ruben)
- Owner's words: (owner asked for a real William speaking reference)
- What it is: 37.7 s on-camera clip from his podcast "Whatever Time It Is with William Carlin". Audio extracted; ~15.2 s speech. Saved `~/workspace/voice-clone-work/aaron-ruben/william-podcast-video.mp4`.
- Video ID: 1293639998553840
- Sources: memory/2026-10-09.md#L955

---

## YOUTUBE — owner-sent / owner-identified

### Y1 — lizznull "Rigging process" Short
- URL: https://youtube.com/shorts/NQhB1ejZB_c
- Date sent: 2026-11-14 ~11:22 CT
- Sent by: owner
- Owner's words: (sent as a new Short to study; same lens — realism not amount, procedural = orbs/cubes visual)
- What it is: lizznull (@lizznull, 29.3K), "Rigging process", 0:41, 285K views. Spine2D mesh-rigging screen recording, NOT Blender, NOT finished animation. Workflow reference only.
- Video ID: NQhB1ejZB_c
- Sources: memory/2026-11-14.md#L5288, #L5387

### Y2 — Blender quality-bar Short 1
- URL: https://youtube.com/shorts/5KhF1xGkE0U
- Date sent: 2026-11-14 (before ~10:07 CT batch)
- Sent by: owner
- Owner's words: "Study this and this channel bro your work in Blender should be this good at least… your work in Blender is too procedural and amateur looking."
- What it is: UNKNOWN in detail — one of two Shorts setting the Blender smooth-human-movement bar (V4-and-up smooth real movement, "looks like a person on video not a choppy flip book"). Browser task fe8c33e5 assigned to watch both + study the channel.
- Video ID: 5KhF1xGkE0U
- Sources: memory/2026-11-14.md#L4720, #L4722

### Y3 — Blender quality-bar Short 2
- URL: https://youtube.com/shorts/a4jivYYAjR8
- Date sent: 2026-11-14 (same batch as Y2)
- Sent by: owner
- Owner's words: "this should help to like cuz what you're doing pretty much is going to take you to the V4 and up level to like smooth real movement and animation that looks like a person on video not a choppy flip book."
- What it is: UNKNOWN in detail — second Short in the Blender quality-bar batch.
- Video ID: a4jivYYAjR8
- Sources: memory/2026-11-14.md#L4721, #L4722

### Y4 — Andy channel Short ("He's right here")
- URL: https://youtube.com/shorts/kjAifMyTqHE
- Date sent: 2026-11-14 ~11:26 CT
- Sent by: owner
- Owner's words: "He's right here"
- What it is: Andy channel video — 3D models alive with thoughts/minds in Blender, making their own clothes; the 3D bar for the show. Part of the six-video Andy set (Y4–Y9).
- Video ID: kjAifMyTqHE
- Sources: memory/2026-11-14.md#L5371

### Y5 — Andy channel video 1
- URL: https://youtu.be/Xp71seXO2WI
- Date sent: 2026-11-14 ~11:26 CT
- Sent by: owner
- Owner's words: "we got to use this channel to help us build this show… they got their 3D models to kind of be alive and have like thoughts and minds in Blender… making their own clothes and stuff… wire up all the top level things we can find to get to this level"
- What it is: Andy channel — the 3D bar; alive 3D (and better 2D) Blender models.
- Video ID: Xp71seXO2WI
- Sources: memory/2026-11-14.md#L5357, #L5371

### Y6 — Andy channel video 2
- URL: https://youtu.be/Eyh-858BsZ4
- Date sent: 2026-11-14 ~11:26 CT
- Sent by: owner
- Owner's words: "These right here too"
- What it is: Andy channel, part of the six-video set. Content not individually described.
- Video ID: Eyh-858BsZ4
- Sources: memory/2026-11-14.md#L5371

### Y7 — Andy channel video 3 (fourth-wall break)
- URL: https://youtu.be/O7tlBcS3Oac
- Date sent: 2026-11-14 ~11:26 CT
- Sent by: owner
- Owner's words: "Pretty much just like this feels like their characters are anime 3D characters inside of Blender trying to escape Blender or trying to jump out of the computer… ours is going to feel like they're trying to break out of the fourth wall of the manga or the anime sometimes"
- What it is: Andy channel — characters as anime 3D characters inside Blender trying to escape; the sometimes-fourth-wall-break model for Dream Girl.
- Video ID: O7tlBcS3Oac
- Sources: memory/2026-11-14.md#L5357, #L5358, #L5371

### Y8 — Andy channel video 4
- URL: https://youtu.be/4bWhzdTMAkE
- Date sent: 2026-11-14 ~11:26 CT
- Sent by: owner
- Owner's words: "These right here too"
- What it is: Andy channel, part of the six-video set. Content not individually described.
- Video ID: 4bWhzdTMAkE
- Sources: memory/2026-11-14.md#L5357, #L5371

### Y9 — Andy channel video 5
- URL: https://youtu.be/bX6M7gT58fw
- Date sent: 2026-11-14 ~11:26 CT
- Sent by: owner
- Owner's words: "These right here too"
- What it is: Andy channel, part of the six-video set. Content not individually described.
- Video ID: bX6M7gT58fw
- Sources: memory/2026-11-14.md#L5357, #L5371

### Y10 — 2AM reverse-engineering video ("sixth video")
- URL: https://youtu.be/9hNmJYqKQys
- Date sent: 2026-11-14 ~16:49 CT
- Sent by: owner
- Owner's words: "Hold on, this feels illegal!" / "do this one too — and ACTUALLY GO USE IT"
- What it is: "Hack ANY 3D Art Style w/ this Reverse Engineering Method!" by 2AM, 7.3K likes, 157K views, Jan 19 2026. Method demoed on the Lynae model (Wuthering Waves). Key rule from comments: human faces are NOT symmetrical — asymmetry improves appeal. Applied to Tammy's face/base.
- Video ID: 9hNmJYqKQys
- Sources: memory/2026-11-14.md#L8527, #L8529

### Y11 — AJStudios water-balloon physics Short
- URL: https://youtube.com/shorts/gNPGigqD_mM
- Date: 2026-11-14 (rewatched 13:13–13:15 CT after owner's correction)
- Sent by: owner
- Owner's words: (owner's correction: it IS a drawing tutorial FOR animation)
- What it is: AJStudios, "The physics or water balloons", 1:20. Drawing tutorial, NOT an animation clip: no animated motion in the drawing itself — balloon never wobbles/morphs; only the artist's hand, new lines appearing, text overlays, jump cuts. Standing use: static-shape analogy only (droop under gravity, support pushes up, volume conserved wide-and-low).
- Video ID: gNPGigqD_mM
- Sources: memory/2026-11-14.md#L6802

### Y12 — "Classic Cartoons in Blender" Short (Youpie Toons)
- URL: https://youtube.com/shorts/DCzXpBqt558
- Date sent: 2026-10-11 ~02:05 CDT
- Sent by: owner
- Owner's words: "Pull in everything to do with this to help u"
- What it is: "Classic Cartoons in Blender" by Youpie Toons (@youp_zondag), 61 s. Blender Grease Pencil process for 1930s–40s rubber-hose cartoons. Breakdown filed at `production/TRIPPEDD_EP01/reference/goodville/grease-pencil-vintage-techniques.md`. yt-dlp bot-blocked; breakdown via live browser.
- Video ID: DCzXpBqt558
- Sources: memory/2026-10-11.md#L286, #L649

### Y13 — MONTREALITY LAYERS Ep 1 (Pen & Pixel)
- URL: https://youtu.be/tVz2IAAxttE
- Date sent: 2026-10-11
- Sent by: owner
- Owner's words: (shared for the techniques/artists to be pulled in for covers "in video and animations" too)
- What it is: MONTREALITY's LAYERS episode "The Design Process behind 20,000 Iconic Album Covers" — Shawn Brauch, Pen & Pixel co-founder (Master P, Snoop Dogg, Lil Wayne covers; Photoshop bling-era practical effects). Owner: "Yes I love Shawn branch work and pen & pixel work."
- Video ID: tVz2IAAxttE
- Sources: memory/2026-10-11.md#L1471, #L1768

### Y14 — "Cartoon Network is open source now" (joeybar)
- URL: https://youtu.be/xBJ8PEAlhmk
- Date: 2026-10-12
- Sent by: owner
- Owner's words: (asked if "Cartoon Network is open source now" is true + how to pull it in)
- What it is: joeybar video; NO legitimate source found — no CN/WB open-source release; tags (leak/drama/exposed) + "going through some bibles" suggest skit/commentary on leaked show bibles, still copyrighted WB material. Nothing pulled in.
- Video ID: xBJ8PEAlhmk
- Sources: memory/2026-10-12.md#L542

### Y15 — Tekken 8 character select screen animations
- URL: https://youtu.be/sNfyczu7s-0
- Date sent: 2026-10-18
- Sent by: owner
- Owner's words: (ordered: find a way to watch it)
- What it is: "Tekken 8 - All Character Select Screen Animations (DLC Included)". Could NOT be watched (4 attempts: yt-dlp bot-blocked, browser.open HTTP 429, browser DB error + interrupted). Owner's 5 screenshots + verbal spec carried the brief.
- Video ID: sNfyczu7s-0
- Sources: memory/2026-10-18.md#L2064, #L2471

### Y16 — "Ghost Surf Rock" (Cape Jones outro/action music)
- URL: https://youtu.be/J80l9fD5RA4
- Date sent: 2026-10-15 ~22:37–22:38 EDT
- Sent by: owner
- Owner's words: (owner's link; outro music AND action/fight-scene music)
- What it is: "Ghost Surf Rock" by Loyalty Freak Music. Cape Jones outro + action/fight music, Scooby-Doo chase-scene style. yt-dlp bot-blocked; owner sent the MP3 himself — saved `~/workspace/cape-jones-build/ghost-surf-rock.mp3` (246.7 s).
- Video ID: J80l9fD5RA4
- Sources: memory/2026-10-15.md#L4589, #L4739

### Y17 — "Uzi Shoulder" (M. Heaven Sent ft. Bill $aber)
- URL: https://youtu.be/JqJnQ-AJ7wQ
- Date: 2026-10-12/13 (EP01 outro music)
- Sent by: owner
- Owner's words: (owner's own track; sent the MP3 directly in chat after yt-dlp was bot-blocked)
- What it is: "Uzi Shoulder" by the owner and Bill $aber. EP01 outro music, 4:55 to end, trimmed from 0:13.
- Video ID: JqJnQ-AJ7wQ
- Sources: memory/2026-10-12.md#L2532; memory/2026-10-13.md#L332

### Y18 — Chimera emulator video, content UNKNOWN
- URL: https://youtu.be/7VLjgvqCaPg
- Date sent: 2026-10-13
- Sent by: owner
- Owner's words: (sent to "add into the chimera emulator")
- What it is: UNKNOWN — browser fetch and browser task both failed to identify the video; owner was asked what it is about; awaiting his description at flush.
- Video ID: 7VLjgvqCaPg
- Sources: memory/2026-10-13.md#L1504

### Y19 — SquishyFX Fat Jiggle
- URL: https://youtu.be/uXpUckdw0Xo
- Date sent: 2026-11-16 ~09:19 EST
- Sent by: owner
- Owner's words: (owner-sent SquishyFX refs; "Fat Jiggle")
- What it is: SquishyFX "Fat Jiggle" demo. SquishyFX is PAID — no purchase list; best free versions first (RitTools, JiggleGen, Goo Physics, Softbody PRO) + clean-room own fat jiggle/ripple/slap wave. NO-DOWNGRADE / TOPOLOGY-FLOOR rule attached.
- Video ID: uXpUckdw0Xo
- Sources: memory/2026-11-16.md#L4112

### Y20 — SquishyFX Ripple
- URL: https://youtu.be/VfhFlsRk6kk
- Date sent: 2026-11-16 ~09:19 EST
- Sent by: owner
- Owner's words: (owner-sent SquishyFX refs; "Ripple")
- What it is: SquishyFX "Ripple" demo. Same treatment as Y19.
- Video ID: VfhFlsRk6kk
- Sources: memory/2026-11-16.md#L4112

### Y21 — Beard video #3 (new)
- URL: https://youtu.be/lmZzeLOQGEM
- Date sent: 2026-10-14 (owner-sent link; video uploaded Sep 23, 2026, 3:03)
- Sent by: owner
- Owner's words: (owner's NEW beard video, not one of the old hits)
- What it is: Owner's new beard video. Title set by owner: "I Shave my whole beard off in 1 (One) Piece (Again)". Packaged per the hit formula from Y22/Y23.
- Video ID: lmZzeLOQGEM
- Sources: memory/2026-10-14.md#L668

### Y22 — Beard hit #1
- URL: https://youtu.be/KdWJhmarlVM (ID from research note; full URL form not in record)
- Date: 2026-10-14 (researched as owner's top video)
- Sent by: owner (his video; top hit)
- Owner's words: (owner's video — hit formula source)
- What it is: "I shave my whole beard off in 1 piece", 17,159 views, May 9 2025. Hit formula: plain sentence-case title, no caps/emoji/hashtags; one-sentence description; 3-panel triptych thumbnail, ZERO text; ~4:20 runtime.
- Video ID: KdWJhmarlVM
- Sources: memory/2026-10-14.md#L669

### Y23 — Beard hit #2
- URL: https://youtu.be/jAEdaEogXo8 (ID from research note; full URL form not in record)
- Date: 2026-10-14 (researched as owner's top video)
- Sent by: owner (his video; top hit)
- Owner's words: (owner's video — hit formula source)
- What it is: Beard shave video "(Again)", 11,837 views, May 27 2025. Same hit formula as Y22.
- Video ID: jAEdaEogXo8
- Sources: memory/2026-10-14.md#L669

### Y24 — "Why Hollywood Abandoned 2D Animation (And How Japan Perfected It)"
- URL: https://www.youtube.com/watch?v=yv_Y9Ll2zbI
- Date: 2026-11-12 (identified by browser task; owner was watching / listed topics)
- Sent by: owner-identified (owner's topic list; browser matched it word-for-word)
- Owner's words: (owner listed topics incl. specialized panel work, inking, screen tones, Shonen Jump storytelling)
- What it is: Class Creatives (52.3K subs) with Hobbes Sakuga, 10:41, premiered 2026-07-30. Chapters incl. 2D Pencil Tests, 3D Planning, Dandadan, Background Painting (7:40), Genga (8:34). Core finding: 3D animators plan with 2D first.
- Video ID: yv_Y9Ll2zbI
- Sources: memory/2026-11-12.md#L3208

### Y25 — "Why Western Art Schools Can't Teach Anime (Inside Japan's 2D Pipeline)"
- URL: https://www.youtube.com/watch?v=78XJu2mpBmY
- Date: 2026-11-12 ~09:09 CST
- Sent by: owner
- Owner's words: "exactly stuff that I'm trying to go for" — "get EVERYTHING it talks about into our pipeline"
- What it is: Class Creatives + Hobbes Sakuga, 12:53. Cells hand-inked from pencil tests, multiplane camera, hand-cut rain streaks (Mononoke), Xerox cell technique, painting the back of the cel, directors hand-draw storyboards with key poses, rotoscope/video reference (Cowboy Bebop / Bruce Lee), "3D art as the structure, but the 2D becomes the soul". ACTION RHYTHM named from it: broken/glitchy rhythm in action (hold before the hit, snap, unexpected beat).
- Video ID: 78XJu2mpBmY
- Sources: memory/2026-11-12.md#L3210, #L3596

### Y26 — "Hollywood Killed 2D. It's Coming Back Anyway" (MrBooone)
- URL: https://www.youtube.com/watch?v=7a9MzuQ3Xlk
- Date: 2026-11-12 (found in research of owner's topic list)
- Sent by: assistant-found (owner's Gumball topic)
- Owner's words: (owner's topic list included Gumball)
- What it is: MrBooone, 14:28 — the viral James Baxter Gumball scene ("every frame carried weight, momentum, and personality... like liquid energy"); no Gumball production pipeline/files described, only the scene's craft. Gumball was NOT in Y24/Y25.
- Video ID: 7a9MzuQ3Xlk
- Sources: memory/2026-11-12.md#L3213

### Y27 — "How Studio Orange Cheats 3D to Look Like 2D Anime"
- URL: https://www.youtube.com/watch?v=W117QR-9OHc
- Date: 2026-11-12 ~08:35 CST
- Sent by: owner (video he was watching)
- Owner's words: "pretty much exactly what we're going for"
- What it is: Class Creatives with Hobbes Sakuga. Covers Beastars, Trigun Stampede, Land of the Lustrous. "Camera-O-Matic Techniques" is a real chapter at 01:53. Core methods: refuse the frame rate on purpose (hold ~3 frames, snap), model "wrong on purpose" (normals pushed for flat light), 2D animators inside the 3D production drawing guide animation. Primary reference for the Studio Orange pull-in.
- Video ID: W117QR-9OHc
- Sources: memory/2026-11-12.md#L3379, #L3506

### Y28 — Sanji Nai-Chien "AI Animation Pipeline"
- URL: https://www.youtube.com/watch?v=JFTe5fbERGg
- Date: 2026-11-12 ~10:28–10:33 CT
- Sent by: owner
- Owner's words: (pointed to it — his cartoons look consistent/like a real show, not AI slop)
- What it is: "AI Animation Pipeline: How I Make Cartoons 100% With AI" by Sanji Nai-Chien. Pipeline: art direction/refs first → cast from identity+style refs → character sheet as single source of truth → asset library → voices as reusable assets → one-sentence scene idea expanded by his Claude Skill into timestamped production prompt. Skill file downloaded free from his description Drive link (`cartoon-scene-builder.skill`).
- Video ID: JFTe5fbERGg
- Sources: memory/2026-11-12.md#L4330, #L4332

### Y29 — Kumo "How to make Anime girl in Blender"
- URL: https://www.youtube.com/watch?v=NZQtsomXNNo
- Date: 2026-11-12 ~17:53 CT
- Sent by: owner (method video for Tammy rebuild)
- Owner's words: (LIVE-WATCH RULE: follow the Kumo video step by step IN ORDER)
- What it is: Kumo "How to make Anime girl in Blender" (+ Shonzo videos). Method for the Tammy rebuild: build ON the v4 base, fix only what's broken (weld chest loop 84 edges + waist loop 58 edges, densify neck), keep proportions + shading (light-responding toon, NOT flat Emission) + likeness.
- Video ID: NZQtsomXNNo
- Sources: memory/2026-11-12.md#L7206, #L7631

### Y30 — Convertible Burt, Honor Among Thieves podcast
- URL: https://www.youtube.com/watch?v=Hzz5azVpFn0
- Date: 2026-11-12 ~22:14 CT
- Sent by: owner (Vert Burt research)
- Owner's words: (studied for the Vert Burt character)
- What it is: "Miami Kingpin Convertible Burt's Rise to Power on Miami's Deadliest Street" (Honor Among Thieves podcast, Nelson Rodriguez Jr. interviews Convertible Burt, ~1.5 h). Real name Richard Simmons, Liberty City, Miami; Delta 88 convertible; crown tattoo, gold teeth, round glasses.
- Video ID: Hzz5azVpFn0
- Sources: memory/2026-11-12.md#L8995

### Y31 — Convertible Burt, Hood Archives
- URL: https://www.youtube.com/watch?v=uFBjMkSWJEY
- Date: 2026-11-12 ~22:14 CT
- Sent by: owner (Vert Burt research)
- Owner's words: (studied for the Vert Burt character)
- What it is: Hood Archives "Convertible Burt: The Real Miami Legend that Rick Ross Shouted Out in 'Hustlin''".
- Video ID: uFBjMkSWJEY
- Sources: memory/2026-11-12.md#L8995

### Y32 — "The Animation of Guilty Gear Xrd & Dragon Ball FighterZ"
- URL: https://www.youtube.com/watch?v=kZsboyfs-L4 (ID from research note; full URL form not in record)
- Date: 2026-11-12 ~08:49 CST
- Sent by: owner
- Owner's words: (how Arc System Works "fakes 2D and 3D" — "pull it in and wire up ALL of it")
- What it is: Arc System Works animation video (Guilty Gear Xrd / Dragon Ball FighterZ). Techniques owner named: 3D that keeps the charm of 2D, full camera control, resolution stays high, vertex data + vertex colors for cel shading. Primary source identified: GDC 2015 talk (Y33).
- Video ID: kZsboyfs-L4
- Sources: memory/2026-11-12.md#L3425, #L3580

### Y33 — GDC 2015 "Guilty Gear Xrd's Art Style" (Junya C. Motomura)
- URL: https://youtu.be/yhGjCzxJV3E
- Date: 2026-11-12 (identified in chat research for Y32)
- Sent by: assistant-found (owner's ArcSys ask)
- Owner's words: (owner's ArcSys video ask; this is the primary source found)
- What it is: GDC 2015 talk by ArcSys technical artist Junya C. Motomura, "Guilty Gear Xrd's Art Style: The X Factor Between 2D and 3D". Core: "kill everything 3D" — hi-res 2D-sprite look, limited animation, character-specific lighting, hand-keyed cutscenes, handcrafted face normals, frames deliberately cut, 3D camera cutaways, ~400–600 bones per character.
- Video ID: yhGjCzxJV3E
- Sources: memory/2026-11-12.md#L3425, #L3581

### Y34 — MLC "The MLC Toolbox" webinar recording
- URL: https://www.youtube.com/watch?v=HWu0mgrl1xo
- Date: 2026-11-16 ~09:12 EST (research lane delivered)
- Sent by: assistant-found (owner asked how much of the three webinars' content is online)
- Owner's words: (owner asked how much of the webinar content can be found on the internet)
- What it is: Nov 5 "The MLC Toolbox: Match, Manage & Maximize" — full recording on YouTube.
- Video ID: HWu0mgrl1xo
- Sources: memory/2026-11-16.md#L4041, #L4246

### Y35 — MLC "Q&A for Publishers and Administrators" recording
- URL: https://www.youtube.com/watch?v=iwf79s5qq3o
- Date: 2026-11-16 ~09:12 EST (research lane delivered)
- Sent by: assistant-found (owner asked how much of the webinar content is online)
- Owner's words: (same ask as Y34)
- What it is: Nov 10 "Q&A for Publishers and Administrators" — full recording on YouTube. Live-only value is asking his own questions.
- Video ID: iwf79s5qq3o
- Sources: memory/2026-11-16.md#L4042, #L4247

## YOUTUBE — assistant-sent, owner-approved (published uploads)

All published to the Marsnetwork YouTube channel (@marsnetwork9335) under owner direction / standing viral-upload law, unless noted. Deleted uploads are noted — they are still URLs the owner used.

### Y36 — Concrete Dragon cinematic trailer
- URL: https://youtu.be/IoEoFouve9I
- Date: 2026-10-09 (uploaded; featured trailer on itch.io)
- Sent by: assistant-sent, owner-approved
- What it is: Concrete Dragon cinematic trailer. Public; playlist "Concrete Dragon" leads with it.
- Video ID: IoEoFouve9I
- Sources: memory/2026-10-09.md#L1262; memory/2026-10-12.md#L152

### Y37 — Concrete Dragon character showcase
- URL: https://youtu.be/LRqf_0hC1kE
- Date: 2026-10-09
- Sent by: assistant-sent, owner-approved
- What it is: Concrete Dragon character showcase.
- Video ID: LRqf_0hC1kE
- Sources: memory/2026-10-09.md#L1262

### Y38 — Concrete Dragon boss showcase
- URL: https://youtu.be/XylqwoaeR0g
- Date: 2026-10-09
- Sent by: assistant-sent, owner-approved
- What it is: Concrete Dragon boss showcase.
- Video ID: XylqwoaeR0g
- Sources: memory/2026-10-09.md#L1262

### Y39 — Concrete Dragon moves/combat showcase
- URL: https://youtu.be/uyJd8gF9HBk
- Date: 2026-10-09
- Sent by: assistant-sent, owner-approved
- What it is: Concrete Dragon moves/combat showcase.
- Video ID: uyJd8gF9HBk
- Sources: memory/2026-10-09.md#L1262

### Y40 — Concrete Dragon gameplay angles
- URL: https://youtu.be/9Jv7sYSj_d4
- Date: 2026-10-09
- Sent by: assistant-sent, owner-approved
- What it is: Concrete Dragon gameplay angles.
- Video ID: 9Jv7sYSj_d4
- Sources: memory/2026-10-09.md#L1262

### Y41 — Concrete Dragon hype ad 1
- URL: https://youtu.be/VtNWfz5_F3s
- Date: 2026-10-09
- Sent by: assistant-sent, owner-approved
- What it is: Concrete Dragon hype ad 1.
- Video ID: VtNWfz5_F3s
- Sources: memory/2026-10-09.md#L1262

### Y42 — Concrete Dragon hype ad 2
- URL: https://youtu.be/3kE5bLhVLOU
- Date: 2026-10-09
- Sent by: assistant-sent, owner-approved
- What it is: Concrete Dragon hype ad 2.
- Video ID: 3kE5bLhVLOU
- Sources: memory/2026-10-09.md#L1262

### Y43 — Trippy Drippy Wizard font commercial
- URL: https://youtu.be/drxODQnnpY8
- Date: 2026-10-10 00:19 CDT
- Sent by: assistant-sent, owner-approved
- What it is: "Trippy Drippy Wizard — Custom Drippy Font Pack (Official Commercial)", 0:10, public, Film & Animation.
- Video ID: drxODQnnpY8
- Sources: memory/2026-10-10.md#L68

### Y44 — TRIPPEDD network card Short (DELETED in cleanup)
- URL: https://youtu.be/RZ4FgEvG9w0
- Date: 2026-10-10 ~01:20 CDT (deleted 2026-10-10 in duplicate cleanup)
- Sent by: assistant-sent, owner-approved (owner-directed overnight YouTube posting; later deleted as a lower-viewed duplicate ident)
- What it is: "TRIPPEDD — Official Network Card" Short.
- Video ID: RZ4FgEvG9w0
- Sources: memory/2026-10-10.md#L192, #L966

### Y45 — TRIPPEDD NETWORK ident Short (DELETED in cleanup)
- URL: https://youtu.be/qH0CcUNac0c
- Date: 2026-10-10 ~01:20 CDT (deleted 2026-10-10 in duplicate cleanup)
- Sent by: assistant-sent, owner-approved
- What it is: "TRIPPEDD NETWORK — Official Ident" Short.
- Video ID: qH0CcUNac0c
- Sources: memory/2026-10-10.md#L193, #L966

### Y46 — TRIPPEDD network ID card Short (DELETED in cleanup)
- URL: https://youtu.be/HU-8uaoKJnE
- Date: 2026-10-10 ~03:13 CDT (deleted 2026-10-10 in duplicate cleanup)
- Sent by: assistant-sent, owner-approved
- What it is: "TRIPPEDD — Network ID Card" Short.
- Video ID: HU-8uaoKJnE
- Sources: memory/2026-10-10.md#L361, #L966

### Y47 — TRIPPEDD NETWORK ID card Short (DELETED in cleanup)
- URL: https://youtu.be/UBJnYzoPYUQ
- Date: 2026-10-10 ~03:13 CDT (deleted 2026-10-10 in duplicate cleanup)
- Sent by: assistant-sent, owner-approved
- What it is: "TRIPPEDD NETWORK — Network ID Card" Short.
- Video ID: UBJnYzoPYUQ
- Sources: memory/2026-10-10.md#L362, #L966

### Y48 — "TRIPPEDD 🌀 #shorts" (kept)
- URL: https://youtube.com/shorts/FLniC6ztdS4
- Date: 2026-10-10
- Sent by: assistant-sent, owner-approved (owner-directed; kept in cleanup — 20 views, one of the two distinct cards retained)
- What it is: "TRIPPEDD 🌀 #shorts" card Short.
- Video ID: FLniC6ztdS4
- Sources: memory/2026-10-10.md#L663, #L966

### Y49 — "TRIPPEDD NETWORK 🌀 Official Ident #shorts" (kept)
- URL: https://youtube.com/shorts/H_g6tQa-SQg
- Date: 2026-10-10
- Sent by: assistant-sent, owner-approved (kept in cleanup — 18 views)
- What it is: "TRIPPEDD NETWORK 🌀 Official Ident #shorts".
- Video ID: H_g6tQa-SQg
- Sources: memory/2026-10-10.md#L663, #L966

### Y50 — Block Burner font commercial
- URL: https://youtu.be/2KPj63AM5DQ
- Date: 2026-10-10
- Sent by: assistant-sent, owner-approved (owner explicitly approved posting the rebuilt commercial)
- What it is: "Block Burner — Custom Street Font Pack (Official Commercial)", 10 s, public.
- Video ID: 2KPj63AM5DQ
- Sources: memory/2026-10-10.md#L669

### Y51 — Bush font commercial (mural cut)
- URL: https://youtu.be/YKy35a1VpEM
- Date: 2026-10-10
- Sent by: assistant-sent, owner-approved (owner chose the mural cut, not the drive-by)
- What it is: "Bush — Custom Handmade Font Pack (Official Commercial)", 10 s Off the Wall mural-background cut, public.
- Video ID: YKy35a1VpEM
- Sources: memory/2026-10-10.md#L1395

### Y52 — Hollow "Sit. #WizardGang"
- URL: https://youtu.be/qDKV3fDgeiM
- Date: 2026-10-10 (published after checks passed; owner chose "Wait for the checks, then publish")
- Sent by: assistant-sent, owner-approved
- What it is: 4.4 s Hollow clip, title "Sit. #WizardGang", public.
- Video ID: qDKV3fDgeiM
- Sources: memory/2026-10-10.md#L820, #L1002

### Y53 — Ashes "All 9 #WizardGang"
- URL: https://youtu.be/_91oLjh8YTM
- Date: 2026-10-10 ~17:13 CDT
- Sent by: assistant-sent, owner-approved
- What it is: "All 9 #WizardGang" — Ashes rig test v4, one continuous acting beat. Owner called it "Perfect."
- Video ID: _91oLjh8YTM
- Sources: memory/2026-10-10.md#L1354, #L1533

### Y54 — Wizard Gang title card (sound version)
- URL: https://youtu.be/jSfUA-KV-qw
- Date: 2026-10-10
- Sent by: assistant-sent, owner-approved (owner requested the soundscape version)
- What it is: "Wizard Gang Title Card — Trippy Animated Intro #WizardGang", 0:11, ocean/underwater sounds, seagulls, sparkly magical sounds, custom thumbnail. Replaced the deleted silent version Y55.
- Video ID: jSfUA-KV-qw
- Sources: memory/2026-10-10.md#L1544, #L1732

### Y55 — Wizard Gang title card (silent, DELETED)
- URL: https://youtu.be/wxdFlUttpEQ
- Date: 2026-10-10 (permanently deleted, replaced by Y54)
- Sent by: assistant-sent, owner-approved
- What it is: Original silent "Title Card #WizardGang" upload, deleted and replaced.
- Video ID: wxdFlUttpEQ
- Sources: memory/2026-10-10.md#L1544, #L1732

### Y56 — Cipher "Paper, Who Needs Paper? #WizardGang"
- URL: https://youtu.be/NrxNT9bNOvM
- Date: 2026-10-10 ~23:48 CDT
- Sent by: assistant-sent, owner-approved (owner-authorized promo; owner ❤️'d the line)
- What it is: 20 s Cipher C4 money-scene clip, public, Film & Animation, 15 tags incl. #HeSeesYou.
- Video ID: NrxNT9bNOvM
- Sources: memory/2026-10-10.md#L1734

### Y57 — LOTI "Luck Of The Irish™"
- URL: https://youtu.be/GG7kuDoWnew
- Date: 2026-10-11 ~22:10–22:13 CDT
- Sent by: assistant-sent, owner-approved (owner-directed publish)
- What it is: "Luck Of The Irish™" LOTI commercial, public, copyright check clean. 60 views in first 24 h.
- Video ID: GG7kuDoWnew
- Sources: memory/2026-10-11.md#L2292, #L2353

### Y58 — Kiko "Encore Anyway" MIX-v3 (unlisted)
- URL: https://youtu.be/q1rV-QTX1cs
- Date: 2026-10-12
- Sent by: assistant-sent, owner-approved (owner approved MIX-v3 strongly: "I love it. I almost cried again at the end.")
- What it is: "Encore Anyway" MIX-v3, unlisted, 14 tags, description left empty for owner. NOT deleted when v5 (Y59) went up.
- Video ID: q1rV-QTX1cs
- Sources: memory/2026-10-12.md#L2309, #L2509

### Y59 — Kiko "Encore Anyway" MIX-v5 (unlisted)
- URL: https://youtu.be/h8yE7G4LCFQ
- Date: 2026-10-12 evening
- Sent by: assistant-sent, owner-approved
- What it is: "Encore Anyway" MIX-v5 (158 s, MIX-v3 + 5 s BLACK title card ending), unlisted, 16 tags. Owner wrote the full description himself. Final cut.
- Video ID: h8yE7G4LCFQ
- Sources: memory/2026-10-12.md#L2512

### Y60 — Wizard Gang EP01, 540p (unlisted)
- URL: https://youtu.be/LEeXH8IieLc
- Date: 2026-10-13
- Sent by: assistant-sent, owner-approved (owner: "That's it, that's the episode"; description approved "Yes")
- What it is: "WIZARD GANG Episode 1. #WIZARDGANG", 540p preview, unlisted. Duplicate of Y61; owner has not decided on deleting it.
- Video ID: LEeXH8IieLc
- Sources: memory/2026-10-13.md#L1434, #L1546

### Y61 — Wizard Gang EP01, 1080p (unlisted)
- URL: https://youtu.be/1kdxhKfUHOI
- Date: 2026-10-13
- Sent by: assistant-sent, owner-approved (owner-approved description; owner wanted the 540p thumbnail on it)
- What it is: "WIZARD GANG Episode 1. #WIZARDGANG", 1080p (67 MB CRF30 re-encode), unlisted, AI-disclosure Yes.
- Video ID: 1kdxhKfUHOI
- Sources: memory/2026-10-13.md#L1434, #L1546

### Y62 — Concrete Dragon Short 1
- URL: https://youtube.com/shorts/dKpwIO7hNh0
- Date: 2026-10-10 ~11:59 CDT
- Sent by: assistant-sent, owner-approved (five authorized CD Shorts, published public)
- What it is: Concrete Dragon gameplay Short (one of five).
- Video ID: dKpwIO7hNh0
- Sources: memory/2026-10-10.md#L958

### Y63 — Concrete Dragon Short 2
- URL: https://youtube.com/shorts/23VDKDFW398
- Date: 2026-10-10 ~11:59 CDT
- Sent by: assistant-sent, owner-approved
- What it is: Concrete Dragon gameplay Short (one of five).
- Video ID: 23VDKDFW398
- Sources: memory/2026-10-10.md#L958

### Y64 — Concrete Dragon Short 3
- URL: https://youtube.com/shorts/8p7_0y3OdPo
- Date: 2026-10-10 ~11:59 CDT
- Sent by: assistant-sent, owner-approved
- What it is: Concrete Dragon gameplay Short (one of five).
- Video ID: 8p7_0y3OdPo
- Sources: memory/2026-10-10.md#L958

### Y65 — Concrete Dragon Short 4
- URL: https://youtube.com/shorts/HvWT39L_POc
- Date: 2026-10-10 ~11:59 CDT
- Sent by: assistant-sent, owner-approved
- What it is: Concrete Dragon gameplay Short (one of five).
- Video ID: HvWT39L_POc
- Sources: memory/2026-10-10.md#L958

### Y66 — Concrete Dragon Short 5
- URL: https://youtube.com/shorts/nx0HYKUKIuA
- Date: 2026-10-10 ~11:59 CDT
- Sent by: assistant-sent, owner-approved
- What it is: Concrete Dragon gameplay Short (one of five).
- Video ID: nx0HYKUKIuA
- Sources: memory/2026-10-10.md#L958

### Y67 — Cape Jones EP01 "Pilot Jones" Short (owner-posted)
- URL: https://youtube.com/shorts/K6d8jTT8W7U
- Date: 2026-10-25 07:37 CDT
- Sent by: owner-posted himself
- Owner's words: (owner posted EP01 himself, tagged #CapeJones #Trippedd #Cartoon)
- What it is: "Pilot Jones" — Cape Jones EP01 v2 splice-fixed 60 fps final, 2:47, vertical. Owner then asked why it went up as a Short; full-video version (v2 + 16 s outro, 182.97 s) was built and released (GitHub release ep01-full-video-20261025) for him to upload as a regular video — upload unconfirmed.
- Video ID: K6d8jTT8W7U
- Sources: memory/2026-10-25.md#L2540, #L3448, #L6063

### Y68 — "IT IS WHAT IT IS: Night of the Werewolf" trailer
- URL: https://youtu.be/3-LK1WlqH9s
- Date: 2026-10-10 (confirmed released)
- Sent by: assistant-sent, owner-approved (TRIPPEDD-universe short film, MarsNetwork production)
- What it is: "IT IS WHAT IT IS: Night of the Werewolf" trailer. Starring Marquis Whitacre (M. Heaven$ent) & Tyneshia Hall, directed by Marquis.
- Video ID: 3-LK1WlqH9s
- Sources: memory/2026-10-10.md#L665; memory/2026-11-01.md#L378

### Y69 — "IT IS WHAT IT IS: Night of the Werewolf" full film
- URL: https://youtu.be/8bJvelCTLpA
- Date: 2026-10-10 (confirmed released)
- Sent by: assistant-sent, owner-approved
- What it is: "IT IS WHAT IT IS: Night of the Werewolf" full film.
- Video ID: 8bJvelCTLpA
- Sources: memory/2026-10-10.md#L665; memory/2026-11-01.md#L378

---

## INSTAGRAM — assistant-found candidates (owner ask)

### I1 — 80 Level Kensyouen_Y fight reel (candidate)
- URL: https://www.instagram.com/reel/DIS5LDHvzao/
- Date: 2026-11-14 ~12:14 CT (found by lane; owner asked 2026-11-14 ~12:14 CT for the April fight video)
- Sent by: assistant-found (owner asked to find the actual Kensyouen_Y fight video)
- Owner's words: (owner described the fight: girls fighting, tearing up the UI)
- What it is: 80 Level Instagram reel 2025-04-11 — CANDIDATE for the Kensyouen_Y "Animation+Animator vs. Another Animation" fight; NOT verified it actually shows the fight (description shows green girl acting while pink stays static, may be a different clip). Follow-up lane spawned to find the actual video.
- Video ID: DIS5LDHvzao
- Sources: memory/2026-11-14.md#L5796

### I2 — BlenderHub Kensyouen_Y fight reel (candidate)
- URL: https://www.instagram.com/reel/DWvpQ5GDxIS/
- Date: 2026-11-14 ~12:14 CT
- Sent by: assistant-found (same owner ask as I1)
- Owner's words: (same as I1)
- What it is: BlenderHub reel, captioned "Two Anime Girls Throwing UI Elements at Each Other" — candidate for the same Kensyouen_Y fight video; frame-by-frame verification pending at flush.
- Video ID: DWvpQ5GDxIS
- Sources: memory/2026-11-14.md#L5796

---

## GAPS / UNKNOWNS (do not guess)

- F3 (reel 1695079522145293), F4 (share 1FurLux3UQ), F5 (share 1Hm8KVaqsm), F13 (share 1K9Bg1Xq7c): content not recorded anywhere — needs a live Facebook read to identify.
- F4/F5 ↔ F6/F7 mapping: the finisher landed two reels from the same day's batch but the share-link→reel mapping was never recorded — verify before merging rows.
- Y18 (youtu.be/7VLjgvqCaPg): owner sent for the chimera emulator; fetch failed, content unknown, owner was asked.
- Y2/Y3 (Shorts 5KhF1xGkE0U, a4jivYYAjR8) and Y6/Y8/Y9 (Andy set): individual video contents not described in any record — browser-study results were pending at flush.
- Y22/Y23 full youtu.be URLs: only video IDs appear in the record (KdWJhmarlVM, jAEdaEogXo8); the `https://youtu.be/<id>` form is the standard construction, flagged as such.
- Y32 full URL: only the ID kZsboyfs-L4 appears in the record.
- Main chat: `chat.read_messages` failed twice (daemon execution timeout), so main-chat URLs here rest on memory records only. A live main-chat page (20 turns, newest first) is still owed if the parent wants it re-attempted.
- No TikTok video URL appears in any record searched (only the @boyd.heimer profile, which is not a video).

---

## §B-verification — on-disk verification for §B videos (disk lane, 2026-11-17)

Hashes below were computed in the disk lane with sha256sum/md5sum + ffprobe on the file on disk.

## §1 TEMPLATE ROW — Waddle source (Facebook reel 2430215264052490)

- slug: `waddle-source-squishyymama-2430215264052490`
- title/caption: "How I be walking around the gym on leg day"
- profile/performer: squishyymama / performer Adri
- share URL: UNKNOWN (no share link recorded in STUDY.md)
- canonical URL: https://www.facebook.com/reel/2430215264052490
- numeric ID: 2430215264052490
- raw file on disk: `~/workspace/_glute-study-20261108/reel.mp4`, 2,409,537 B, md5 `5450c221ae0e4b8495445723a2d73bf4`, sha256 `a6be577bf31f98944df39cf1bed4ffef092194ec2106cf2d8e0fed1f2e1e96c9` (verified in this lane; matches the md5 `5450c221…` in MEMORY.md)
- ffprobe (verified in this lane): AV1, 1440×2560, 29.97 fps, 6.272940 s, 188 frames
- tracked-data location: `~/workspace/_glute-study-20261108/` — `landmarks.json` (1,159,647 B, MediaPipe Pose Landmarker heavy, 188/188 frames), `series.npz` (30,460 B), `series2.npz` (19,248 B), `frames/` (188 PNGs, verified count), `pose_landmarker.task` (30,664,242 B model), scripts `track.py` / `analyze.py` / `analyze2.py` / `chart.py`
- render/output files: `proof-chart.png` (381,019 B, hip-height/pelvis-tilt/hip-vs-shoulder plots + landmark-annotated frame strip), `contact.png` (2,318,373 B)
- status: downloaded (yt-dlp 2026.10.26, merged MP4; Facebook connector post-read route FAILED with HTTP 404 per STUDY.md) + tracked 188/188 + measured. Posted 2026-11-05.
- sources: `~/workspace/_glute-study-20261108/STUDY.md` (full record); `~/workspace/_video-library-20261117/CHECKPOINT.md` (template row)

---

## §2 Katyana source reel (Facebook reel 1671531537709193) — source file FOUND on disk

- slug: `katyana-reel-1671531537709193`
- title/caption: UNKNOWN (no caption recorded; described as: 13 s vertical close-up — cheek pull, then long tongue extended and wagged)
- profile/performer: Katyana
- share URL: https://www.facebook.com/share/r/19UGr9EA1M/
- canonical URL: https://www.facebook.com/reel/1671531537709193
- numeric ID: 1671531537709193
- raw file on disk: `~/workspace/_adri-performance-20261108/src/reel.mp4`, 976,856 B, sha256 `245d4106597ca4f65b87702e63aa0e9af57e2af0c5a1b48d4d9c4d66f83ea4f6` (computed in this lane; md5 not recorded — sha256 only). ffprobe: H.264, 576×1024, AAC, duration 13.188934 s (note: DELTA-REPORT says 391 frames @ 30 fps = 13.03 s; ffprobe duration reads 13.189 s — both recorded as measured, discrepancy NOT resolved).
- tracked-data location: `~/workspace/_adri-performance-20261108/` — `track/` subdir + `source_jaw_tongue.json` / `source_measurements.json` / `tracked_v2.json` per source_jaw_tongue.md (MediaPipe Face Landmarker, 478 landmarks, 391 frames); jaw/tongue measurements in `~/workspace/_fb-reels-2-20261109/repo/docs/build-a-bitch/tools/performance-retarget/face-hand/examples/katyana-adri/source_jaw_tongue.md` + `DELTA-REPORT.md`. NOTE: the per-frame JSON files were named by the record but their presence on disk in that workdir was NOT individually verified in this lane.
- render/output files: our Adri render `~/workspace/your_files/adri-katyana-performance-20261108.mp4` (see §5 katyana group); `BLOCKED-download.md` in the same workdir records the original download attempts.
- status: DOWNLOADED (file exists — this CONTRADICTS the `~/workspace/video-mocap/reel-1671531537709193/FAILED.md` note 'No file exists', which predates the file landing; how/when it landed is UNKNOWN from the records checked — the 2026-11-08 browser route was BLOCKED and the remaining routes were owner-takeover or owner-upload). Tracked + measured (jaw max 44.5°, pull-beat mouth height median 0.731 IOD).
- sources: `~/workspace/_fb-reels-2-20261109/repo/tools/video-downloader/FB-DOWNLOADER-LOG.md` (2026-11-08 entry); `~/workspace/_fb-reels-2-20261109/repo/docs/build-a-bitch/tools/performance-retarget/face-hand/examples/katyana-adri/DELTA-REPORT.md` + `source_jaw_tongue.md`; `~/workspace/_adri-performance-20261108/BLOCKED-download.md`

---

## §3 FB reels 2 — reel A (ANN Contortion Art) + reel B (D'LAI)

### §3a Reel A — 1057776333934361

- slug: `reelA-ann-contortion-1057776333934361`
- title/caption: UNKNOWN (no caption recorded; content: standing one-hand/one-leg contortion backbend balance on a mat, holding the raised foot, head down)
- profile/performer: ANN Contortion Art
- share URL: https://www.facebook.com/share/r/1FurLux3UQ/
- canonical URL: https://www.facebook.com/reel/1057776333934361
- numeric ID: 1057776333934361
- raw file on disk: `~/workspace/_fb-reels-2-20261109/videos/reelA_1057776333934361.mp4`, 2,742,765 B, md5 `15496b1a9bfefc9aa5a1a8a26ec45e4f`, sha256 `72f47b7a41eb5177506e5d7748569727967a772c6a3738ce1b16ed9b41ee7fba` (verified in this lane; MATCHES STATUS.md `72f47b7a…7fba`)
- ffprobe (verified in this lane): VP9, 1080×1920, 30 fps, 11.435 s, AAC
- tracked-data location: `~/workspace/_fb-reels-2-20261109/tracked/` — `reelA_1057776333934361_pose.npz` (249,554 B), `_hands.npz` (157,216 B), `_face.npz` (3,041 B), `_tracking_summary.json` (353 B): 343 frames, pose 343/343, hands 343/343, face 0/343 (honest zero — head down/small). Frames: `framesA/` (11 PNGs, f01–f11, sample frames only). ALSO landed in repo: `docs/build-a-bitch/tools/performance-retarget/tracked/2026-11-09/` on main (see §7).
- render/output files: UNKNOWN (no render file in this workdir)
- status: downloaded (yt-dlp 2026.08.19 on canonical URL) + tracked. Posted 2026-10-31. Landed via PR #146 (merge 2a57ada0), readback 10/10.
- sources: `~/workspace/_fb-reels-2-20261109/STATUS.md`; `~/workspace/_fb-reels-2-20261109/logs/decode_A.json` (post read 2026-11-09T14:21:34-06:00); FB-DOWNLOADER-LOG.md (2026-11-09 entry)

### §3b Reel B — 1103774702571620

- slug: `reelB-dlai-duet-1103774702571620`
- title/caption: UNKNOWN (no caption recorded; content: reaction duet — woman with braids, 'CIAO' overlay, extreme mouth/jaw-opening tricks close-up, cut with D'LAI reacting, hand on cheek, commentary)
- profile/performer: D'LAI (duet partner: woman with braids, name UNKNOWN)
- share URL: https://www.facebook.com/share/r/1Hm8KVaqsm/
- canonical URL: https://www.facebook.com/reel/1103774702571620
- numeric ID: 1103774702571620
- raw file on disk (archival): `~/workspace/_fb-reels-2-20261109/videos/reelB_1103774702571620.mp4`, 20,427,683 B, md5 `33de4dcb0a7754aebb3b06fe268506af`, sha256 `30d586c4fc992dc1dcc20d6008acce8d6ff3e8f6fd03982acb51c97884f683a0` (verified in this lane; MATCHES STATUS.md `30d586c4…3a0`)
- raw file on disk (working copy): `~/workspace/_fb-reels-2-20261109/videos/reelB_1103774702571620_h264.mp4`, 6,416,526 B, md5 `ebff3d655f70bb0bfc1b486048a35fbb`, sha256 `9787327f33afd524178f0443a21c95f92568b36653200f9fe0bb56993f4c6f1a` (verified in this lane; MATCHES STATUS.md `9787327f…3a0`) — H.264 540×960 transcode made because OpenCV cannot decode AV1 on this VM; tracking ran on this copy.
- ffprobe (verified in this lane): archival AV1 1440×2560, 30 fps, 48.466667 s, AAC; working copy H.264 540×960, 30 fps, 48.466667 s, AAC
- tracked-data location: `~/workspace/_fb-reels-2-20261109/tracked/` — `reelB_1103774702571620_pose.npz` (1,062,613 B), `_hands.npz` (171,495 B), `_face.npz` (7,625,936 B), `_tracking_summary.json` (873 B): 1,454 frames from the H.264 copy, pose 99.8%, face 96.2%, hands 50.0%; jawOpen max 0.658 / p95 0.397; mouthSmile L/R max ~0.95. Frames: `framesB/` (12 PNGs, f01–f12, sample frames only). ALSO landed in repo: `docs/build-a-bitch/tools/performance-retarget/tracked/2026-11-09/` on main (see §7).
- render/output files: UNKNOWN (no render file in this workdir)
- status: downloaded (yt-dlp 2026.08.19 on canonical URL) + tracked. Posted 2026-11-08. Landed via PR #146 (merge 2a57ada0), readback 10/10.
- sources: `~/workspace/_fb-reels-2-20261109/STATUS.md`; `~/workspace/_fb-reels-2-20261109/logs/decode_B.json` (post read 2026-11-09T14:21:39-06:00); FB-DOWNLOADER-LOG.md (2026-11-09 entry)

---

## §4 video-mocap — FAILED reel 1671531537709193 (same reel as §2 Katyana source)

- slug: `video-mocap-reel-1671531537709193-FAILED`
- title/caption: UNKNOWN (described: cheek pull, then long tongue extended and wagged — face/tongue mocap subject; creator Katyana, 13 s vertical close-up)
- profile/performer: Katyana
- share URL: https://www.facebook.com/share/r/19UGr9EA1M/
- canonical URL: https://www.facebook.com/reel/1671531537709193
- numeric ID: 1671531537709193
- raw file on disk: NONE in this dir — `~/workspace/video-mocap/` contains exactly one entry: subdir `reel-1671531537709193/` holding only `FAILED.md` (1,035 B). No video file, no frames, no tracked data here.
- tracked-data location: NONE here. (Tracked data for this reel lives under §2: `~/workspace/_adri-performance-20261108/`.)
- render/output files: NONE here. (Our render is `~/workspace/your_files/adri-katyana-performance-20261108.mp4`, §5 katyana group.)
- status: FAILED at the time of the note (tried 2026-11-08 ~21:47–21:55 CST, pinned downloader yt-dlp 2026.08.19: `ERROR: [facebook] 1671531537709193: Cannot parse data` on every pinned form; /videos/ form HTTP 404). Remaining route per FAILED.md: live-browser download (FDown) or owner upload/takeover. **SUPERSEDED IN PART: the source file DOES now exist on disk at `~/workspace/_adri-performance-20261108/src/reel.mp4` (§2) — the FAILED.md 'No file exists' statement is stale; how/when the file landed is UNKNOWN from records checked.**
- sources: `~/workspace/video-mocap/reel-1671531537709193/FAILED.md`; FB-DOWNLOADER-LOG.md 2026-11-08 browser-route entry (BLOCKED, no download)

---


## §6 Workdirs with video studies — URL/ID grep (`.md` files only, 223 files searched)

Searched `~/workspace/_proof-quality-upgrade-20261116/` and `~/workspace/_ceiling-100-20261116/` (223 .md files) for `facebook.com`, `youtu.be`, `youtube.com`, `instagram.com`, `reel/<digits>`, `/share/r/`.

### §6a YouTube tutorial reference (1 hit — the ONLY external video URL in either workdir)

- slug: `youtube-vam-ui-tutorial-VyBZjB_cm_Y`
- title/caption: VaM UI tutorial (TOC: "Mouth Collision Trigger") — a REFERENCE link, not a performance source
- profile/performer: UNKNOWN (YouTube uploader not named in the record)
- share URL: UNKNOWN
- canonical URL: https://www.youtube.com/watch?v=VyBZjB_cm_Y
- numeric ID: UNKNOWN (YouTube video ID VyBZjB_cm_Y)
- raw file on disk: NONE (never downloaded; link only)
- tracked-data location: NONE
- render/output files: NONE
- status: reference link only, not a source video
- sources: `~/workspace/_ceiling-100-20261116/research/R2-tongue-collision.md:185`

### §6b Waddle references in the same workdirs (no new source URL)

- The waddle is referenced in both workdirs ONLY as the local tracked clip: `~/workspace/_proof-quality-upgrade-20261116/diagnosis/DIAGNOSIS.md` (W5 waddle stick-figure diagnostic), `p4-waddle-rerender/CHECKPOINT.md` (re-render of `adri-waddle-before-after-20261116.mp4` from the v2 textured stack `~/workspace/_adri-waddle-v2-20261109/src/`, anim2.json solve, 188 frames), and `~/workspace/_ceiling-100-20261116/build/w5-mocap-pipeline/` (`PROOF.md`, `CHECKPOINT.md` — raw/cleaned waddle metrics, `adri-waddle-before-after-20261116.mp4`). No Facebook/YouTube URL or reel ID for the waddle appears in these .md files — the URL lives in §1 (STUDY.md).
- No `facebook.com`, `youtu.be`, `instagram.com`, `share/r/` or `reel/<digits>` hit anywhere else in the 223 .md files. The R2 file also cites a Patreon/DeviantArt/GitHub reference list (VaM tongue-collision posts) — none of them are video sources for the library, so they are not rowed here; the full list is in R2-tongue-collision.md lines ~175–195.

---


## §7 Repo tracked dir — `docs/build-a-bitch/tools/performance-retarget/tracked/` on main (mhvnsnt/physics-playground-pwa)

Listed live via `gh api .../contents/.../tracked` in this lane. Top level holds exactly ONE dated subdir:

- `2026-11-09/` (dir) — the FB-reels-2 landing (PR #146, merge 2a57ada0). Contents (9 files):
  - `README.md` (3,043 B)
  - `reelA_1057776333934361_pose.npz` (249,554 B), `_hands.npz` (157,216 B), `_face.npz` (3,041 B), `_tracking_summary.json` (353 B)
  - `reelB_1103774702571620_pose.npz` (1,062,613 B), `_hands.npz` (171,495 B), `_face.npz` (7,625,936 B), `_tracking_summary.json` (873 B)
  - Source videos are NOT in git (archive rule) — they stay on disk at `~/workspace/_fb-reels-2-20261109/videos/` (§3).
- No other dated subdirs exist under `tracked/` on main as of this listing. (The waddle + Katyana tracked data live in local workdirs only — §1, §2 — not in this repo dir.)

---


---

# §C — On-disk renders / proofs / films with no source URL (own productions)

## §5 your_files — all 144 .mp4 files (hash + duration computed in this lane)

Paths are relative to `~/workspace/your_files/`. Every sha256 + duration below was computed in this lane (sha256sum + ffprobe). Source URL is UNKNOWN for every file except the waddle-derived renders (source = waddle reel 2430215264052490 via the tracked motion) and the Katyana performance render (source = Katyana reel 1671531537709193 via DELTA-REPORT). All other files are our own renders/proofs/films — no external source video exists for them in any record checked.

### §5-waddle Waddle renders (derived from the waddle source reel) (15 files)

Source: waddle source reel 2430215264052490 (squishyymama) — these are renders of the tracked motion from that reel (188 frames @ 29.97 fps, 6.2729 s; W5 mocap-cleanup PROOF.md + P4 checkpoint name the waddle tracked clip as their input). Duration 6.2729 s on every file matches the source reel exactly. Status: our renders, not source downloads.

| file | bytes | duration (s) | sha256 |
|---|---|---|---|
| `adri-waddle-before-after-20261116.mp4` | 202192 | 6.272940 | `3d6442f663596d45fdab233d6c3abfc406491fb057a4cd1a817343191acaba88` |
| `adri-waddle-perf-solo-20261117.mp4` | 352760 | 6.272940 | `c0f175a38b684469e41cfaa23c04ff1007423cd523267f527df09366249f23a9` |
| `adri-waddle-perf-vs-source-20261117.mp4` | 760641 | 6.272940 | `5f7273582d416af7ec97fc5b493afcf549c7fcf0098c060a7923be25dacd6b61` |
| `adri-waddle-reel-motion-20261108.mp4` | 434732 | 6.266667 | `633f5ab8d5c8a7c99a3ec819d0fc0c254b1768013279cff399144b3b0c00e4fc` |
| `adri-waddle-sidebyside-v2-20261109.mp4` | 1801119 | 6.272933 | `59c1de4b05569c503d82ab24d518424212b2526705dff8400e8e2b9281da7264` |
| `adri-waddle-sidebyside-v3-20261109.mp4` | 1770209 | 6.272933 | `9b5f8f8e192b6d4fbe20b8f925ca18bb552631e21bc20d71383908675e22e389` |
| `adri-waddle-sidebyside-v4-20261109.mp4` | 1945351 | 6.272933 | `d712d9a3949cdb73109a27030980a46efbc49707f8d126e782c9d6b4fa73a2d7` |
| `adri-waddle-sidebyside-v5-20261109.mp4` | 1838194 | 6.272933 | `15e7d00cee3d0952869182aa6ea57ebb03ea90faacc2c3eb940044ccb8cdce5d` |
| `adri-waddle-textured-before-after-20261116.mp4` | 683525 | 6.272940 | `4cf439f80be346b4a3b977f36a33481b29e511e6fc7bbb357f5a2cf553044d2d` |
| `adri-waddle-v2-solo-20261109.mp4` | 375559 | 6.272933 | `f538777b070bbd3e59b3b5fc5910d34e0c2fd3c79b142eb4c28d1b817c59e874` |
| `adri-waddle-v3-solo-20261109.mp4` | 364081 | 6.272933 | `45c14b2f497e05f8ec3c864a232e2cbe3893ad270bebb6c67044c91589d31861` |
| `adri-waddle-v4-solo-20261109.mp4` | 497929 | 6.272933 | `0c8987dfa556bfdfed5c51f72f786670bf0a6a40d8c60122aaefbe23e1e6208e` |
| `adri-waddle-v5-solo-20261109.mp4` | 371251 | 6.272933 | `5aac33a749893abfbca4e8d1053392ea3d311b66a018988ed662e8ab051a4006` |
| `waddle-v3-sidebyside-resend.mp4` | 1770209 | 6.272933 | `9b5f8f8e192b6d4fbe20b8f925ca18bb552631e21bc20d71383908675e22e389` |
| `waddle-v3-solo-resend.mp4` | 364081 | 6.272933 | `45c14b2f497e05f8ec3c864a232e2cbe3893ad270bebb6c67044c91589d31861` |

### §5-lifecut Life Cut films (own productions, no external source URL) (4 files)

Source: UNKNOWN (no external video URL — these are films rendered in-house from the Adri/Kiriko rigs; workdir ~/workspace/_adri-biofilm-20261108/life-cut-v2/ no longer exists on disk). Hashes below were VERIFIED against the in-folder reports: v1 c06a4a48… matches, v2 68da2a3d… matches its report, v2-fixed (v2.1) eb7030d9… matches, v2.2 1ab243fb… matches. Status: delivered films; v2.2 is the film of record (garments removed per owner order 2026-11-16).

| file | bytes | duration (s) | sha256 |
|---|---|---|---|
| `adri-biology-life-cut-20261109.mp4` | 2799138 | 61.200000 | `c06a4a4804adae92dd081df64dfe5527f00de35aa2dd0b368910fdae7caf58ce` |
| `adri-biology-life-cut-v2-fixed.mp4` | 4690283 | 104.400000 | `eb7030d9cea864e0296f8e2070b0102f3159ba82cbc43d509496d4a89183ebbb` |
| `adri-biology-life-cut-v2.2-nogarments.mp4` | 2831101 | 104.400000 | `1ab243fb7f81711c98b3c445f89940bcc833ff965492cd6739cdbd9c56dd05c8` |
| `adri-biology-life-cut-v2.mp4` | 4272985 | 104.400000 | `68da2a3dcf44784f223b1b3064257db146beca78955180444fded8d3b9fa5c38` |

### §5-katyana Katyana performance render (Adri performs the Katyana reel) (1 files)

Source: Katyana reel 1671531537709193 — record: DELTA-REPORT.md in ~/workspace/_fb-reels-2-20261109/repo/docs/build-a-bitch/tools/performance-retarget/face-hand/examples/katyana-adri/ states 'Source: Katyana reel 1671531537709193, 391 frames @ 30 fps'. Share URL https://www.facebook.com/share/r/19UGr9EA1M/ ; canonical https://www.facebook.com/reel/1671531537709193 . The source file itself is on disk at ~/workspace/_adri-performance-20261108/src/reel.mp4 (see §2). This your_files file is our Adri render of it (13.033 s = 391 frames @ 30 fps).

| file | bytes | duration (s) | sha256 |
|---|---|---|---|
| `adri-katyana-performance-20261108.mp4` | 1734222 | 13.033333 | `2ab0fd51828c19df72d08dd693a46dd0b6f177cfae427c61b456e66d125fcc4e` |

### §5-tongue-physics Contact-tongue / physics renders (13.033 s performance) (12 files)

Source: UNKNOWN — no file/record in the workdirs checked names a source URL for these files. Note (measured, not guessed): all are 13.033333 s, the same duration as the Katyana performance render; adri-physics-side-by-side-20261109.mp4 is BYTE-IDENTICAL to adri-contact-tongue-upgrade-2026-11-09-side-by-side.mp4 (same size 5,064,142 B, same sha256 52a1c0ba…), and adri-physics-solo-20261109.mp4 is BYTE-IDENTICAL to adri-contact-tongue-upgrade-2026-11-09-solo.mp4 (2,923,653 B, d4168514…). They are duplicate copies under two names, not two renders.

| file | bytes | duration (s) | sha256 |
|---|---|---|---|
| `adri-contact-tongue-upgrade-2026-11-09-side-by-side.mp4` | 5064142 | 13.033333 | `52a1c0ba1196e2180e40b519bbcc7938bae8924b98e270554714874f0b99dbe6` |
| `adri-contact-tongue-upgrade-2026-11-09-solo.mp4` | 2923653 | 13.033333 | `d41685149551c93cf6e66d5fca633b9989fa1cd2c66643d4d333270fa8c3e883` |
| `adri-physics-side-by-side-20261109.mp4` | 5064142 | 13.033333 | `52a1c0ba1196e2180e40b519bbcc7938bae8924b98e270554714874f0b99dbe6` |
| `adri-physics-solo-20261109.mp4` | 2923653 | 13.033333 | `d41685149551c93cf6e66d5fca633b9989fa1cd2c66643d4d333270fa8c3e883` |
| `adri-physics-v2-side-by-side.mp4` | 3070975 | 13.033333 | `e0c24fcb03e3d2fe7552b5046e95bff3737cfb6ff4d016b6f39dc1287765953a` |
| `adri-physics-v2-solo.mp4` | 1039114 | 13.033333 | `ab8baed7eb2011725bbbe4c7e3412473715de7d4f9b53e32430274b087e39948` |
| `adri-physics-v2-wide-side-by-side.mp4` | 3068026 | 13.033333 | `d8ae9f9b6519b3c94f1e8ef8ddee4834dbc7a9aa72b3fa2e01513bfd140d411f` |
| `adri-physics-v2-wide-solo.mp4` | 983265 | 13.033333 | `c27657176fd0a86eeacf83157735283e98fd048e743955566ac0dd2533642380` |
| `adri-physics-v3-side-by-side.mp4` | 4288147 | 13.033333 | `d11426362f68b3fa8a3986d646a6aceda765fe65f8adf1a7fdd51958b4d71667` |
| `adri-physics-v3-solo.mp4` | 2245931 | 13.033333 | `5ef91e0454880005518d0fb6216a16f348897a1c61dfa764abb557cfab96c5b0` |
| `adri-physics-v3-wide-side-by-side.mp4` | 3487099 | 13.033333 | `eb5222a704c7b3fd00820730f88649cc281c484b3e16b674a168f26df5d9720f` |
| `adri-physics-v3-wide-solo.mp4` | 1451237 | 13.033333 | `7f73bc1589370ae78a2c50ff608c473814628645ecd4d070e6b52bbcbafbcae2` |

### §5-facekeys Face-keys cycle (1 files)

Source: UNKNOWN — no record in the workdirs checked names a source URL. Our render/proof file.

| file | bytes | duration (s) | sha256 |
|---|---|---|---|
| `adri-face-keys-cycle-20261108.mp4` | 528137 | 41.800000 | `4a3774a0e7c92b61ed8811e49e48805c038da6261ba389832963d2255fe922e6` |

### §5-roster Roster-proof fight renders (49 files) (47 files)

Source: UNKNOWN — no record in the workdirs checked names a source URL for any of these. Game-engine fight-proof renders (one per fighter, 20261103). Status: proofs, not source videos.

| file | bytes | duration (s) | sha256 |
|---|---|---|---|
| `roster-proof/aotsuki-fight-20261103.mp4` | 1083063 | 7.350000 | `749e67df3766b30b8936ac86fca210b573032d70d2e1cb6b5e75befc99fdafed` |
| `roster-proof/awapop-fight-20261103.mp4` | 850321 | 5.750000 | `504adf0892d5ae5f9950d8c441972db333670a4baacbd7179e01b0e061d50e29` |
| `roster-proof/baek-master-white-fight-20261103.mp4` | 1236325 | 5.350000 | `1f7f13810b389a05ad9cd3bff3ad26242efe2f6297023eeccfaecdffe316b6f0` |
| `roster-proof/bruno-fight-20261103.mp4` | 905057 | 6.600000 | `c513c74186770fca83b6b5f37710162786c3d70a88f106bb55a5047f13ac6098` |
| `roster-proof/buffalo-bill-fight-20261103.mp4` | 661390 | 4.350000 | `b14f8a6e27a431833a4bfd2dc9308b0ed4a8d467b7311cb9b1ddca8b31dc6d90` |
| `roster-proof/burger-fight-20261103.mp4` | 905172 | 6.100000 | `b5658b4c49aeb8e0e0d7faa45aa05b6a5bc877ea86e1965ec4c44e0ac4edb8c8` |
| `roster-proof/cainelias-fight-20261103.mp4` | 615462 | 5.600000 | `e0d4fe1e50c9d90878489c5714b87d3d4dd8f4279431266aeacfcdbcdb272f4c` |
| `roster-proof/charger-fight-20261103.mp4` | 565050 | 4.500000 | `67e47ca3702d21de328697964b74191bfaa82793e407827355a6bf8a58a99c51` |
| `roster-proof/chatur-fight-20261103.mp4` | 231068 | 2.500000 | `76e09ed5aa2836ac9fd9550f953afdcbc9a2e5b212f7bfdc93aa6f77d935be0f` |
| `roster-proof/chordz-fight-20261103.mp4` | 878494 | 6.650000 | `41b984bf95771fc8317df49c40f22aa0d7aa204f02d660b4adbca7cb7b07f39b` |
| `roster-proof/cyborgx-fight-20261103.mp4` | 1297797 | 5.050000 | `757e25b285f375ca1385428c536c048865f77cb684b40e28b51116ae6738a013` |
| `roster-proof/deathfang-fight-20261103.mp4` | 1083063 | 7.700000 | `7df2d06fb6685404babaf3aa2147b027c4f336e452f74a98995a3bac913223ad` |
| `roster-proof/demonio-fight-20261103.mp4` | 815474 | 5.050000 | `76359b6e750bf19d53cf5875b7dbb8399316a4768b9986089daab82c4db1798d` |
| `roster-proof/diablo-fight-20261103.mp4` | 776234 | 4.950000 | `31ef8f96acbcc95493cde96317436bc84abeb0a1743623eabb654ff584f8a951` |
| `roster-proof/dio-fight-20261103-alt.mp4` | 436790 | 4.550000 | `ebbc17136cb55e8b647f6a249cc6fef322d69bd437555b04f44a8b4d59f5d7f4` |
| `roster-proof/dio-fight-20261103.mp4` | 615565 | 4.550000 | `469aeb7b67f68962793fc5c5d4aeeda4475ba9c72cdca312f0b7735c84a8b6ad` |
| `roster-proof/docfrank-fight-20261103.mp4` | 970526 | 7.850000 | `ae5054ff8edfa122c399745d3a656befe817d075b7846e5ae3745e587cef1754` |
| `roster-proof/dorowani-fight-20261103.mp4` | 939501 | 5.900000 | `4e591fad7218117fcb3b1edc66d1b5289eb539f8e8dc2aa3f19be0485560a4ee` |
| `roster-proof/dxmmii-patchwork-fight-20261103.mp4` | 789563 | 5.350000 | `5181bcad740b292bb0ee26249019c7053c1158a734fdf62da3b04f64591afadf` |
| `roster-proof/gashadokuro-fight-20261103.mp4` | 577065 | 5.050000 | `5be6084d0a615763d8fbc4e6b80e20404e4e052d94c24f49ed615e6965124160` |
| `roster-proof/kinpo-fight-20261103.mp4` | 777544 | 5.300000 | `6a2830ffa739c22d647c456eaaff77e9c0ba2b28f83c62bae6766c5b1c646e71` |
| `roster-proof/koreshi-fight-20261103.mp4` | 647931 | 5.000000 | `2f4eb8efcf5fa2cb7aa9efaeb496f36a8f26a92b9ca81a684b6fe7dc09a99509` |
| `roster-proof/kronos-fight-20261103.mp4` | 799327 | 5.350000 | `bbef088bedabb154691f2f185dea6137a75bab78a6a768782176de48f515bf47` |
| `roster-proof/mariposa-monarch-fight-20261103.mp4` | 895163 | 4.450000 | `fda960688c8595c40271f0c5d08a0ded34ef84edd284c2a758c70b2806d635e3` |
| `roster-proof/megami-fight-20261103.mp4` | 678972 | 4.250000 | `7d52e8477e129a0638461180e46a69bab46404a5815073dc82662a14b1a2f063` |
| `roster-proof/menajerii-fight-20261103.mp4` | 638737 | 4.250000 | `e4c60355a4e1888552c72d0cd6290db1710ee9c0aafe104e263d950ee1566e1d` |
| `roster-proof/negativo-fight-20261103.mp4` | 595265 | 4.550000 | `d690f156f9959e44a20c093704470be260e53b1855e60a1143db276ea683ef6b` |
| `roster-proof/pantera-fight-proof-20261103-fixed2.mp4` | 1951794 | 13.500000 | `a94a708203230d01d7f866978cbc2a45d83467a842b1c43262d10d2f86defff7` |
| `roster-proof/phantom-fight-20261103.mp4` | 928860 | 4.950000 | `406dc2fe80ee76df247a352dd6c83640efe5b0e0f5fa6a31db5c337a74636b2b` |
| `roster-proof/purplerain-fight-20261103.mp4` | 691820 | 4.950000 | `97c627059db4179baa6092a8e92bcfe8bb54217399707daa8b5cd36abf50b922` |
| `roster-proof/rave-fight-20261103.mp4` | 780812 | 4.550000 | `c8b57e0bed27f266db769181cec1008e30baa48cc425184e9cc12d6839a2b431` |
| `roster-proof/ryuji-rock-fight-20261103.mp4` | 775315 | 4.550000 | `020507725baabf99d61195bbf21485a60007f37b6ac83e7401d5540b85c9eb85` |
| `roster-proof/sakura-fight-20261103.mp4` | 798593 | 4.850000 | `c1cc398b67fb5adf3f3491986432ebe4bc367c79f0426a34cc134d1943dde9ad` |
| `roster-proof/samura1-fight-20261103.mp4` | 776590 | 4.900000 | `9ac2428ab513418e2ea837c10965eae9f3b9542e0698fd038463aefe52dd3c08` |
| `roster-proof/scimitar-fight-20261103.mp4` | 913004 | 5.150000 | `fd918505477530b2a0d4b84936ffc7171cc04ea152d9dc97c8fac5089c8584c0` |
| `roster-proof/silvertongue-fight-20261103.mp4` | 850622 | 4.450000 | `7feaf3c06bd8188a0d2cacc6f758744ee85c407963b98a7ae242884d85de0f93` |
| `roster-proof/skull-fight-20261103.mp4` | 869738 | 4.950000 | `36f94fcd3bbb015f247a30e03566a8ef2fa47c3879ddc8af3010ea55384098ba` |
| `roster-proof/slice-fight-20261103.mp4` | 734286 | 4.450000 | `313800d982a8e03eecb374683c487455d43c064daafbc42c0ff0fca442fc7ccd` |
| `roster-proof/star-fight-20261103.mp4` | 1071144 | 5.050000 | `ab1ac926183b536ed80f50546ea8c7545db0b42c64a1b26c0bcc321b381ffd46` |
| `roster-proof/thor-fight-20261103.mp4` | 721384 | 5.450000 | `87f145d727ead3808ff5317d64076d230395692884fb494fcfc0cbd86c80ea5f` |
| `roster-proof/tobi-fight-20261103.mp4` | 929790 | 4.350000 | `591a1f8c5955c0e8e49de334e558fc9cac32838837064581c119137f8bdf3c35` |
| `roster-proof/torch-fight-20261103.mp4` | 933476 | 5.000000 | `24741c3b75c3c990fa2a71c13d90b19ecd9a6ee3b2513ef67e20056176cd97e3` |
| `roster-proof/vainabel-fight-20261103.mp4` | 695960 | 5.750000 | `6d9b9fb20e1b13ead2a8a9ee8e2b14875e5f1786679a87c434abae39e43b740b` |
| `roster-proof/waterfall-fight-20261103.mp4` | 727360 | 4.550000 | `b8c3f9c08c0e11ca71b659b7206cd499eef4bb36a18b2a2a74d8b6c4c78cecbf` |
| `roster-proof/yukihyo-fight-20261103.mp4` | 826723 | 4.450000 | `57c7f4783bfbc2247911cd39bb6e8f1aec118a78afc60801a2044eca3b37f954` |
| `roster-proof/zen-fight-20261103.mp4` | 173983 | 2.500000 | `ecb35b8652971063243fc4a3236a243abbecb4cd2228f3c71898558947cbbc5f` |
| `roster-proof/zui-fight-20261103.mp4` | 1082852 | 5.750000 | `f875f2b7036dd370cc951780addcb9e076f0a87b7baed08640ea7aa6b12bd2ab` |

### §5-sqfx SquishyFX proofs (incl. backup-prefix copies) (32 files)

Source: UNKNOWN — no record in the workdirs checked names a source URL. Blender/web jiggle proofs, 20261116. The two backup-prefix files are separate files (different hashes from the same-named your_files v2 proofs).

| file | bytes | duration (s) | sha256 |
|---|---|---|---|
| `backup-prefix/sqfx-megami-v25-proof-v2-20261116.mp4` | 94151 | 8.000000 | `b98a272536cc92dfed232831652fb977092095c24be5d0354bea92978a3db030` |
| `backup-prefix/sqfx-scarlett-proof-v2-20261116.mp4` | 224869 | 8.000000 | `3592252e8f54188b126463316d5116f9d3c0e92942c7a537a9e2434628c02f0f` |
| `sqfx-adri-3b-proof-20261116.mp4` | 63401 | 4.000000 | `cef75110782b4248925387fd5242dcca5d7882f8a7b3c6650e31fb921558bd2a` |
| `sqfx-adri-3b-proof-v2-20261116.mp4` | 192330 | 8.000000 | `69d5fefe0e76071d5784767b62d6cca3130e23a8b6581a1db5f92ddd446098ca` |
| `sqfx-adri-proof-20261116.mp4` | 30293 | 4.000000 | `0c5ec54559b453e76e0dadea462777434d0341a88d820207088fbf4d82af5e60` |
| `sqfx-adri-proof-v2-20261116.mp4` | 103173 | 8.000000 | `094ca0bd8b9ad8a9f508217af5d45c0ab0c621abdd3047f13365a8fc5679a4d9` |
| `sqfx-jiggle-test-sphere-20261116.mp4` | 29497 | 4.000000 | `5db709e91b6956de6233caeecfcb2550f4513add8f9f213eea8507b4031a0d9b` |
| `sqfx-kiriko-3b-proof-20261116.mp4` | 23962 | 4.000000 | `8a74f0f574ed62ae687efbc2d0f50df24c96beeee3c423380d02c209f45789af` |
| `sqfx-kiriko-3b-proof-v2-20261116.mp4` | 109537 | 8.000000 | `a7c48a50f4ff01e9622b4250869208b57897fbb3447b6d5f209ec9662c3d6f20` |
| `sqfx-kiriko-proof-20261116.mp4` | 27024 | 4.000000 | `c8dd145b8bcb2e95afa3bcddb123177b51e052d7c7085c4409e8c07c04caa511` |
| `sqfx-kiriko-proof-tuned-20261116.mp4` | 25995 | 4.000000 | `ef6ad2df2829674c3c35a0e3675beeccb5430775ed28789f3ec92a3c5860a7e4` |
| `sqfx-kiriko-proof-v2-20261116.mp4` | 123286 | 8.000000 | `7fe99c901e1dd0a91b0acadac37008c6473211ae7b5422aa6672a5852d5fa02d` |
| `sqfx-madelyn-proof-20261116.mp4` | 20227 | 4.000000 | `872b49c15275418a68638df3535c37bb00f979cf5b1c6123ee204fd4f5f9ab35` |
| `sqfx-madelyn-proof-v2-20261116.mp4` | 67538 | 8.000000 | `909ca62abb67b1d134662f50e4ec9d16d51a9a9fdf04f9c421c91dee288cba0a` |
| `sqfx-megami-3b-proof-20261116.mp4` | 19885 | 4.000000 | `27dd266b8560e6f0ea06fdebb6335340919d783547dd18ff6d96ef8a240062ec` |
| `sqfx-megami-3b-proof-v2-20261116.mp4` | 61100 | 8.000000 | `ae55e7f83b2901b4f9e8ad68aab85190dca1efb592f0facba83eb48c1456e855` |
| `sqfx-megami-v25-proof-20261116.mp4` | 22129 | 4.000000 | `048432f159b5ce284fa7b6f4fe54dcef14212cd563da94cef71118817a1b9ca8` |
| `sqfx-megami-v25-proof-v2-20261116.mp4` | 90835 | 8.000000 | `7b80cf037231fe2d84d5b4990e3dc942265211f3053148c13c29515714d6257c` |
| `sqfx-native-b2-adri-glute-slap-20261116.mp4` | 55484 | 3.000000 | `9ca8f48ed59294afef4fce774c4e9f1f7da6a063c9289120f6292d95de15111a` |
| `sqfx-native-b2-adri-glute-slap-v2-20261116.mp4` | 165477 | 6.000000 | `baf4d8768c63a69a3dfdf68513764a489c20a80e8e9a687c6f67c769610055b4` |
| `sqfx-native-b2-kiriko-glute-slap-20261116.mp4` | 42875 | 3.000000 | `24f028e1f7398fe616179a2561e7c6b80cf8abc7aee38cc8639e552a8a0ad1af` |
| `sqfx-native-b2-kiriko-glute-slap-v2-20261116.mp4` | 117901 | 6.000000 | `e534bfbf2451bc0c6a390aada139a34b41ce6f6527e177edbc08f383b02ef15c` |
| `sqfx-native-b2-madelyn-glute-slap-20261116.mp4` | 71964 | 3.000000 | `12c91bb3910e1fd61161c56d934c99ce0ff09386f17cc3dc5d2be6a831d83ca2` |
| `sqfx-native-b2-madelyn-glute-slap-v2-20261116.mp4` | 146114 | 6.000000 | `4a9fe605dd4326d4017e3c1a8aaa7a6c6403794f64d98cfe4023569e46a19ea0` |
| `sqfx-native-b2-megami-served-glute-slap-20261116.mp4` | 40058 | 3.000000 | `107dee713252dfde89e95232bb664a51932cd34986b63176aac5275559aeaef4` |
| `sqfx-native-b2-megami-v25-glute-slap-20261116.mp4` | 188334 | 3.000000 | `d2c77395ff8c960fbc58ac2aa39e3ae84f30c6795b506f8ca5ead95b9b684537` |
| `sqfx-native-b2-megami-v25-glute-slap-v2-20261116.mp4` | 370318 | 6.000000 | `7ac5b82ba070d3d458e88c143b6bb62fbe7d976e157354cee22d8c8a37c47c2b` |
| `sqfx-native-b2-scarlett-glute-slap-20261116.mp4` | 70445 | 3.000000 | `f8da0f4957efc33535d28bf35df69adc86479a6860ff383378c756e8ab016c59` |
| `sqfx-native-b2-scarlett-glute-slap-v2-20261116.mp4` | 139288 | 6.000000 | `451c2d03fb2f68ad66efddbbe058f413c82b9f07efa4200d062ac6d4a5ca4b34` |
| `sqfx-scarlett-proof-20261116.mp4` | 54806 | 4.000000 | `8a17ee2a159ba93aad940237a3bbdd5f352a52d9993f30dc0a21f24c7cfb3f69` |
| `sqfx-scarlett-proof-tuned-20261116.mp4` | 63043 | 4.000000 | `1405997ae6794b348b892a3b3d40e1fb17c5e4a66f142dc192b588de6aed1215` |
| `sqfx-scarlett-proof-v2-20261116.mp4` | 221635 | 8.000000 | `fcf111b7f54e28f20c3cbf5615a9a805b70c639f5c877aa4e8ac8fe2b4731f6c` |

### §5-w17tools W17 / W18c / owner-fix proof + tool videos (25 files)

Source: UNKNOWN — no record in the workdirs checked names a source URL. Joint-fix and proof renders, 20261116–20261117. Note (measured): w17-elbowfix-megami-v25-resend-20261117a.mp4 is BYTE-IDENTICAL to w17-elbowfix-megami-v25-20261117.mp4 (same size 202,094 B, same sha256 9ca3e523…).

| file | bytes | duration (s) | sha256 |
|---|---|---|---|
| `adri-arm-torso-w9-sbs-20261116.mp4` | 85809 | 2.000000 | `d99908e0cebc4a37d5d756a93f6fd04dd1ee60d53b56d8cb9c2e41eb63292d46` |
| `adri-cheek-tent-w7-sbs-20261116.mp4` | 3011145 | 8.033333 | `7f41606de1d86b3f31e7e74d0c54ef04629f38da7bea2dfe9987b2728c365eee` |
| `adri-fans-joints-w18c-tool3-20261116.mp4` | 179813 | 10.000000 | `3167c42250957c7c9dcd853e18112bba3be53a02a9f6fe99547173ce120f63fb` |
| `adri-hook-hands-before-after-20261116.mp4` | 587006 | 13.033008 | `53991ed5fd75a525c0e120058128740236077e6195a692e77a0cc45e8e501741` |
| `adri-knee-corrective-w18c-tool1-20261116.mp4` | 106265 | 6.000000 | `70e0a7b8fed1da0539267167838481991c3035c76fdb7719c1567ff87160a75d` |
| `adri-lafan1-w11-sbs-20261116.mp4` | 607617 | 27.966667 | `99aa4461b3ef8bad18774402f6860e85d3a9235faa1d5bacff932f2ad134e55c` |
| `adri-tongue-slide-w8-sbs-20261116.mp4` | 126699 | 2.000000 | `aba2684178e86129e9167ff1abab3b2b4ae629e212f3243790b6596803f92f56` |
| `adri-twist-secondary-w18c-tool2-20261116.mp4` | 188046 | 10.000000 | `46ef306e14505c65ca64f488a67f0fe1ab313fd2b58f1416dba99c4688a4b07c` |
| `w17-elbowfix-megami-v25-20261117.mp4` | 202094 | 3.375000 | `9ca3e523e004e7889dc678dc4f21582b473f84bdf8a7df0b8bfa6b421b648561` |
| `w17-elbowfix-megami-v25-resend-20261117a.mp4` | 202094 | 3.375000 | `9ca3e523e004e7889dc678dc4f21582b473f84bdf8a7df0b8bfa6b421b648561` |
| `w17-kneefix-mae-okyra-20261116.mp4` | 174650 | 3.375000 | `2d01300a912366b123713afa2545326001d247cde2160890eab57fb225661246` |
| `w17-kneefix-megami-v25-20261116.mp4` | 198647 | 3.375000 | `154c148d39a49bc303474e1688536d3955ce9ecc818df582b69b29b97c5f5dd4` |
| `w17-mae-knee-patch-20261117.mp4` | 173928 | 3.375000 | `aba62b8c99186aff360a4a15b91108d1f7cfaf0d6239635ef024e02c1d118ee6` |
| `w17-proof-daree-20261116.mp4` | 104041 | 6.166667 | `0fce6495173e41cc939072dbb4686d1221d9ec6310741294787f32bc64ce6b2c` |
| `w17-proof-kiriko-20261116.mp4` | 134277 | 6.166667 | `40d3bc3f4517e1dc9958fcba48143214f5c1a88cda5daa48350046cdc0bf9a2b` |
| `w17-proof-mae-okyra-20261116.mp4` | 128149 | 6.166667 | `32fe836876de9832b74f497943fc5a391209e936d8b08eb6c91f4e38f45a7958` |
| `w17-proof-megami-served-20261116.mp4` | 385468 | 5.166667 | `96b9d4d38cc436fb459f7c1a95d3c8aed72bb1ef7514a5c013435599eced450e` |
| `w17-proof-megami-v25-20261116.mp4` | 192001 | 6.166667 | `22c87558736eff1ff64f72fd0621b68366f241961fd22b6ff30b5a594dac7ad1` |
| `w17-proof-vielra-20261116.mp4` | 97055 | 6.166667 | `4141fa23369173b2ccc58445240e9edb103b6a57a6664d2c7e47af91e2271c9a` |
| `w17-reshoot-daree-textured-20261116-knee-obscured.mp4` | 736805 | 3.375000 | `cdc7e6324c2bf7c8bc09e62b9a68a086162d7fbf8da59699a917fb429f1d9b3a` |
| `w17-reshoot-daree-textured-20261116.mp4` | 708249 | 3.375000 | `6671454858b11ad17da77fe4d0c8c2dd9e0aa166cb7bad50a1d847463e37d726` |
| `w17-reshoot-kiriko-textured-20261116-BALD-superseded.mp4` | 332001 | 3.375000 | `4d536d1c06dc873f4f57dcfbe1d9b521a410ba51105d405ff135a24a1f7f2018` |
| `w17-reshoot-kiriko-textured-20261116.mp4` | 319125 | 3.375000 | `64aa98160cc01fa781cfaa23e2eb349b6a27d8d892113fc3e9d7fc4664fbcacc` |
| `w17-reshoot-mae-okyra-textured-20261116.mp4` | 571661 | 2.875000 | `1d5a421d56efe57b0e8988cf0fc8b607a731a0038aa6ac0c98b3895e2cab2ac8` |
| `w17-reshoot-vielra-textured-20261116.mp4` | 414859 | 3.375000 | `8be8ddf64fa606837684880971f1049d0e8e404cac9e698246eff44aff279036` |

### §5-afro Megami afro proofs (2 files)

Source: UNKNOWN — no record in the workdirs checked names a source URL. Afro/hair proof renders.

| file | bytes | duration (s) | sha256 |
|---|---|---|---|
| `angel-megami-v22-afro-proof-20261110.mp4` | 1942604 | 8.000000 | `052cd94d0a69231d71c2e79fc4167b2af2138872b791d1398e4769567a270b99` |
| `angel-megami-v25-afro-proof.mp4` | 1906576 | 8.000000 | `e4ceaf77dde7cf7836b1875a52fe4e5b545d1f96d0c65413a800e0ae2862e78a` |

### §5-other Other your_files videos (5 files)

Source: UNKNOWN — no record in the workdirs checked names a source URL. Includes Cape Jones dance proof (2D rig work), Mae walk proof, Megami served-walk proof, three-bodies proof, Vielra face-driven proof.

| file | bytes | duration (s) | sha256 |
|---|---|---|---|
| `cape-jones-dance-proof/cj-dance-proof-2d-v2-tweaked-r3.mp4` | 86700886 | 75.789002 | `1a5a20bdb821bc72c5820063645d9d744df99ca6bb9781d6544ac83170748a27` |
| `mae-okyra-walk1-proof-w16-20261116.mp4` | 759785 | 23.000000 | `b3eeddf65f96635e6f515399846d126a0cb1e93adc1d439dc1e137708116293a` |
| `megami-served-walk-v2-proof-20261117.mp4` | 610136 | 6.041667 | `d00b47b90ca54886066e1449f900f4bb56c61dc6729747723d99d088758debca` |
| `three-bodies-proof-20261116.mp4` | 661706 | 15.100000 | `98500000f992f463f1ee8f7fccabce8085ad73e9b46fde89c9bde569bb703564` |
| `vielra-face-driven-proof-20261116.mp4` | 720699 | 20.900000 | `d25211544c57e2a06448a0ae1ad8ad623105905aa0297de8e8ef8f70501da34e` |

---


## Videos NOT matched to a URL (named, with where I looked)

Looked in: `~/workspace/_glute-study-20261108/STUDY.md`, `~/workspace/_fb-reels-2-20261109/STATUS.md` + `logs/` + `tracked/` + repo-copy `FB-DOWNLOADER-LOG.md` + `tracked/2026-11-09/README.md` + `face-hand/examples/katyana-adri/`, `~/workspace/video-mocap/reel-1671531537709193/FAILED.md`, `~/workspace/_adri-performance-20261108/` (BLOCKED-download.md, DELTA-REPORT via repo copy), `~/workspace/_proof-quality-upgrade-20261116/` + `~/workspace/_ceiling-100-20261116/` (223 .md files grepped for facebook/youtube/instagram/reel IDs), and the three Life Cut reports in your_files. No other workdir records were consulted — if a source URL lives in a chat transcript or a downloader log outside these dirs, it is the downloader/chats lanes' catch, not this lane's.

### A. your_files videos with NO source URL in any record checked (128 files)

These are our own renders/proofs/films. Grouped; full hash+duration for each is in §5.

**Life Cut films (4, own productions):** adri-biology-life-cut-20261109.mp4 (v1), adri-biology-life-cut-v2.mp4, adri-biology-life-cut-v2-fixed.mp4 (v2.1), adri-biology-life-cut-v2.2-nogarments.mp4 (v2.2, film of record).

**Contact-tongue / physics (12):** adri-contact-tongue-upgrade-2026-11-09-side-by-side.mp4, adri-contact-tongue-upgrade-2026-11-09-solo.mp4, adri-physics-side-by-side-20261109.mp4, adri-physics-solo-20261109.mp4, adri-physics-v2-side-by-side.mp4, adri-physics-v2-solo.mp4, adri-physics-v2-wide-side-by-side.mp4, adri-physics-v2-wide-solo.mp4, adri-physics-v3-side-by-side.mp4, adri-physics-v3-solo.mp4, adri-physics-v3-wide-side-by-side.mp4, adri-physics-v3-wide-solo.mp4. (12 files.)

**Face-keys (1):** adri-face-keys-cycle-20261108.mp4

**Roster-proof fights (47):** all files under `roster-proof/` — aotsuki, awapop, baek-master-white, bruno, buffalo-bill, burger, cainelias, charger, chatur, chordz, cyborgx, deathfang, demonio, diablo, dio (+ dio-alt), docfrank, dorowani, dxmmii-patchwork, gashadokuro, kinpo, koreshi, kronos, mariposa-monarch, megami, menajerii, negativo, pantera-fight-proof-fixed2, phantom, purplerain, rave, ryuji-rock, sakura, samura1, scimitar, silvertongue, skull, slice, star, thor, tobi, torch, vainabel, waterfall, yukihyo, zen, zui (all `*-fight-20261103.mp4`).

**SquishyFX proofs (32 incl. backup-prefix):** sqfx-adri-3b-proof, sqfx-adri-3b-proof-v2, sqfx-adri-proof, sqfx-adri-proof-v2, sqfx-jiggle-test-sphere, sqfx-kiriko-3b-proof, sqfx-kiriko-3b-proof-v2, sqfx-kiriko-proof, sqfx-kiriko-proof-tuned, sqfx-kiriko-proof-v2, sqfx-madelyn-proof, sqfx-madelyn-proof-v2, sqfx-megami-3b-proof, sqfx-megami-3b-proof-v2, sqfx-megami-v25-proof, sqfx-megami-v25-proof-v2, sqfx-native-b2-adri-glute-slap, sqfx-native-b2-adri-glute-slap-v2, sqfx-native-b2-kiriko-glute-slap, sqfx-native-b2-kiriko-glute-slap-v2, sqfx-native-b2-madelyn-glute-slap, sqfx-native-b2-madelyn-glute-slap-v2, sqfx-native-b2-megami-served-glute-slap, sqfx-native-b2-megami-v25-glute-slap, sqfx-native-b2-megami-v25-glute-slap-v2, sqfx-native-b2-scarlett-glute-slap, sqfx-native-b2-scarlett-glute-slap-v2, sqfx-scarlett-proof, sqfx-scarlett-proof-tuned, sqfx-scarlett-proof-v2 (all `*-20261116.mp4`), plus `backup-prefix/sqfx-megami-v25-proof-v2-20261116.mp4` and `backup-prefix/sqfx-scarlett-proof-v2-20261116.mp4`.

**W17/W18c + owner-fix tools/proofs (25):** adri-arm-torso-w9-sbs-20261116.mp4, adri-cheek-tent-w7-sbs-20261116.mp4, adri-fans-joints-w18c-tool3-20261116.mp4, adri-hook-hands-before-after-20261116.mp4, adri-knee-corrective-w18c-tool1-20261116.mp4, adri-lafan1-w11-sbs-20261116.mp4, adri-tongue-slide-w8-sbs-20261116.mp4, adri-twist-secondary-w18c-tool2-20261116.mp4, w17-elbowfix-megami-v25-20261117.mp4, w17-elbowfix-megami-v25-resend-20261117a.mp4, w17-kneefix-mae-okyra-20261116.mp4, w17-kneefix-megami-v25-20261116.mp4, w17-mae-knee-patch-20261117.mp4, w17-proof-daree-20261116.mp4, w17-proof-kiriko-20261116.mp4, w17-proof-mae-okyra-20261116.mp4, w17-proof-megami-served-20261116.mp4, w17-proof-megami-v25-20261116.mp4, w17-proof-vielra-20261116.mp4, w17-reshoot-daree-textured-20261116.mp4, w17-reshoot-daree-textured-20261116-knee-obscured.mp4, w17-reshoot-kiriko-textured-20261116.mp4, w17-reshoot-kiriko-textured-20261116-BALD-superseded.mp4, w17-reshoot-mae-okyra-textured-20261116.mp4, w17-reshoot-vielra-textured-20261116.mp4. (25 files.)

**Afro proofs (2):** angel-megami-v22-afro-proof-20261110.mp4, angel-megami-v25-afro-proof.mp4

**Other (5):** cape-jones-dance-proof/cj-dance-proof-2d-v2-tweaked-r3.mp4, mae-okyra-walk1-proof-w16-20261116.mp4, megami-served-walk-v2-proof-20261117.mp4, three-bodies-proof-20261116.mp4, vielra-face-driven-proof-20261116.mp4

Group tallies above match the §5 tables exactly (4 + 12 + 1 + 47 + 32 + 25 + 2 + 5 = 128 unmatched). The §5 tables list every file exactly once and are authoritative.

### B. Matched to a URL but with NO downloadable file at the recorded location

- Reel 1671531537709193 (Katyana): `~/workspace/video-mocap/` holds only FAILED.md — no file there. The file DOES exist elsewhere (§2), so the video itself is matched; only the video-mocap location is empty.

### C. Byte-identical duplicates found (measured, worth deduping at assembly — not deleted)

- `adri-physics-side-by-side-20261109.mp4` == `adri-contact-tongue-upgrade-2026-11-09-side-by-side.mp4` (sha256 52a1c0ba…)
- `adri-physics-solo-20261109.mp4` == `adri-contact-tongue-upgrade-2026-11-09-solo.mp4` (sha256 d4168514…)
- `w17-elbowfix-megami-v25-resend-20261117a.mp4` == `w17-elbowfix-megami-v25-20261117.mp4` (sha256 9ca3e523…)
- `waddle-v3-sidebyside-resend.mp4` == `adri-waddle-sidebyside-v3-20261109.mp4` (sha256 9b5f8f8e…); `waddle-v3-solo-resend.mp4` == `adri-waddle-v3-solo-20261109.mp4` (sha256 45c14b2f…)

---

# §D — Gaps & open items (videos that could NOT be fully matched)

## Could not be matched to a URL — named (from the disk lane)
- **128 your_files renders/proofs/films** (§C, named in full above): Life Cut films (4), contact-tongue/physics (12), face-keys cycle (1), roster-proof fights (47), SquishyFX proofs (32), W17/W18c tools/proofs (25), afro proofs (2), other (5). These are our own renders — no external source video exists for them in any record checked. They are in this library so they can be found by filename + hash, not by URL.

## Unknown content — needs a live read (from the chats lane)
- F3 (reel 1695079522145293), F4 (share 1FurLux3UQ), F5 (share 1Hm8KVaqsm), F13 (share 1K9Bg1Xq7c), Y18 (youtu.be/7VLjgvqCaPg) — URLs are recorded in §B but what the videos show is UNKNOWN.
- F4/F5 ↔ F6/F7 mapping UNVERIFIED: shares "And get this" / "And this" may be the ANN Contortion (F6) / D'LAI duet (F7) reels, but no record states the mapping. Verify before merging.

## Index integrity (from the downloader lane, carried not fixed)
- 41 MASTER-INDEX entries carry owner "PRTY DEPT." + identical canonical reel 2146447042923797 (stamped/corrupted duplicate). True reel IDs were recovered from error strings / `recovered_reel_id` where available; video-29 and video-31 are unrecoverable from the index (share code only).
- 12 entries have a share link but no resolvable reel ID (video-29, 31, 154, 156, 211, 213, 214, 215, 216, 217, 218, 390); 172 have a reel ID but no share link (mostly the Miss Anjela set 174–210).

## Still owed
- Main-chat live page: `chat.read_messages` on the main chat failed twice (daemon timeout) — main-chat URLs in §B rest on memory records only. Re-page when the daemon is healthy.
- video-2507 is UNKNOWN/pending (its GetFVid task was still running when the fixed-downloader order landed), not FAILED.
- 2514/2515/2508 are recorded DOWNLOADED in the log but with no file facts (path/bytes/hash UNKNOWN in the log).

## Sources for this file
- `tools/video-downloader/FB-DOWNLOADER-LOG.md` + `docs/mocap-library/MASTER-INDEX.md` / `MASTER-INDEX.json` (repo main, fetched 2026-11-17).
- Chat transcripts: PP/BAB side chat 57f66fac, BAB side chat 3bbcfe70, main chat 7d0fd043 (memory records + bounded live reads).
- On-disk: `~/workspace/_glute-study-20261108/`, `~/workspace/_fb-reels-2-20261109/`, `~/workspace/video-mocap/`, `~/workspace/your_files/`, `~/workspace/_proof-quality-upgrade-20261116/`, `~/workspace/_ceiling-100-20261116/`.
- Facebook saved collections via facebook-cli, 2026-11-17 (18 collections above).
- Mining workdir: `~/workspace/_video-library-20261117/` (rows-downloader.md, rows-chats.md, rows-disk.md, CHECKPOINT.md).
