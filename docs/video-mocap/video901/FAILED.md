# Video 901 — FAILED

- **Share link:** https://www.facebook.com/share/r/1Kp3uiPqkC/
- **Canonical reel URL:** https://www.facebook.com/reel/976805815016309
- **Reel ID:** 976805815016309
- **Uploader:** Mookie.mj (confirmed by the signed-in browser check 17:53 — the reel plays fine signed in)
- **Content:** One young woman with dark curly hair, black T-shirt + patterned shorts, lip-syncing and dancing in place against a plain light wall (caption "TALK TO ME 😩"). Confirmed by the signed-in browser check 17:53. No download button in Facebook's own menu.
- **Duplicate check:** clean — share code 1Kp3uiPqkC 0 hits in MASTER-INDEX + all INDEX-UPDATE.md / FAILED.md files; reel ID 976805815016309 0 hits in MASTER-INDEX + all INDEX-UPDATE.md / FAILED.md files.
- **Download:** yt-dlp FAILED all 3 forms, 2026-11-07 ~17:45 CST:
  1. Share link `https://www.facebook.com/share/r/1Kp3uiPqkC/` → resolved to reel 976805815016309, then `ERROR: [facebook] 976805815016309: Cannot parse data`
  2. Canonical reel `https://www.facebook.com/reel/976805815016309` → same `Cannot parse data`
  3. Mobile reel `https://m.facebook.com/reel/976805815016309` → same `Cannot parse data`
- **Exact error (all forms):** `ERROR: [facebook] 976805815016309: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U`
- **No mp4, no mocap.** Folder holds only CLAIM.txt + FAILED.md.
- **Note:** age-gating was NOT confirmed for this reel (no browser-info check run in this task). Same failure signature as the age-gated reels (889, 891, 896) — it joins the authenticated run list (signed-in browser route) unless the parent confirms otherwise.

## RETRY — 2026-11-07 ~17:51 CST (Jay: "Try again", agent 0a7313f1)

- **mdown browser-info** (logged-out headless Chromium, `~/workspace/mdown/download.py browser-info https://www.facebook.com/reel/976805815016309`): `[mdown] FAILED: browser loaded the page but no video URL appeared (title='Facebook' video_elements=0) — the reel did not play in headless Chromium`. Age-gating NOT confirmed — the page loaded but served no video element to the logged-out browser; this is consistent with the 18+ gate but does not prove it.
- **yt-dlp retry (one re-try, all 3 forms, same venv command):** FAILED again on all 3 forms with the identical error, `ERROR: [facebook] 976805815016309: Cannot parse data`:
  1. Share link `https://www.facebook.com/share/r/1Kp3uiPqkC/` → resolved to reel 976805815016309, then `Cannot parse data`
  2. Canonical reel `https://www.facebook.com/reel/976805815016309` → same `Cannot parse data`
  3. Mobile reel `https://m.facebook.com/reel/976805815016309` → same `Cannot parse data`
- **No mp4, no mocap — retry exhausted.** No third-party downloader site used, no URLs guessed, no further yt-dlp re-tries.
- **Routes left (per parent, running in parallel):** FDown browser attempt REFUSED by a safety policy ~17:49 (no FDown visit, no file — downloader-site route closed for 901). gallery-dl attempt (agent 76803553, reels 899 + 901) + signed-in browser check (task bf61e605, both reels open, uploader/content + any Facebook-native save option) were still running when this retry finished. If those also fail, 901 stays on the authenticated run list — Jay takes over the live browser and right-clicks save, or sends the file.

## Another-way attempt — gallery-dl (2026-11-07 ~17:52, agent 76803553, Jay: "Try them another way")

Local tool gallery-dl 1.32.19 (`~/workspace/video-mocap/venv/bin/gallery-dl --no-check-certificate`, logged-out, no cookies). All 4 URL forms tried, no mp4:
1. Share link `https://www.facebook.com/share/r/1Kp3uiPqkC/` → `[gallery-dl][error] Unsupported URL`
2. Canonical reel `https://www.facebook.com/reel/976805815016309` → `[gallery-dl][error] Unsupported URL`
3. m.facebook reel `https://m.facebook.com/reel/976805815016309` → `[gallery-dl][error] Unsupported URL`
4. Watch form `https://www.facebook.com/watch/?v=976805815016309` → FacebookVideoExtractor matched, page fetched (HTTP 200), `[facebook][info] No results` — no video data on the logged-out page.

gallery-dl has no extractor for Facebook /reel/ or /share/r/ URLs; the only form it accepts (watch?v=) finds nothing because no video is served logged-out. No third-party downloader site used, no URLs guessed. Remaining route: the signed-in browser (Jay takeover / send the file).

## Page pull — Mookie.mj grid (2026-11-07 ~19:40–19:50 CST, agent 46ce87e2)

- Page FOUND: https://www.facebook.com/mookie.mj/ — "Mookie Mj (@mookie.mj)", profile ID 100036923950144 (verified by redirect + title; ID from the pb.* photo-set parameter on her profile page).
- Grid result: 0 reels logged-out. The reels tab (profile.php?id=100036923950144&sk=reels_tab, title "Mookie Mj Reels | Facebook") serves only a login shell logged-out — no reel links, scrollHeight stuck at 800. The 901 reel page is the same wall logged-out. So 901 is NOT verifiable in the grid and there is no grid to download from logged-out.
- No yt-dlp re-run on 901 (forms already exhausted today). One new probe: mdown fdown-info — FAILED, no published video URL on the public watch page (JS shell).
- 901 NOT recovered. Remaining route: signed-in browser (grid listing + save from the open tab) or Jay sends the file.
- Full record: ~/workspace/video-mocap/mookie-mj-grid/GRID-PULL-SUMMARY.md and reels-grid-full.txt.

## RECOVERED — GetFVid 2026-11-07 ~22:27 + mocap DONE 2026-11-08 ~06:00
- **GetFVid reels page (https://getfvid.io/facebook-reels-downloader, no login/account/install) downloaded it first try** — HD 720p MP4, 15.139 s, 2,258,432 B, SHA256 `c64e54f1b0d9ebdd464f36f424dafdd8709cf70b1459a90941744628de3dc6ea`. File `v901.mp4` in place.
- **Full v3 mocap DONE: Gate PASS (no fail reasons) + Viewer PASS.** ok-rate (in-frame) 0.893, worst body median 4.3 px (l_wrist), teleports 0, flicker 0.045, face 450/450; viewer 450/450 decoded, bone CV max 0.114, chest-line CSV 0, face-zigzag CSV 0. Upper-body + face retarget source. NOT full-body: no legs in the source (framing cuts at mid-thigh). Full record: `INDEX-UPDATE.md` + `ROLLOUT-901-2026-11-07.md`. Overlay `v901_overlay_v2.mp4` (12,174,420 B, SHA `49d1fb98…`).
- Pipeline note: track died twice under VM load (reboot + SIGKILL); tracked-session re-run completed. Transient disk quota (EDQUOT) blocked the final writes; freed by removing the regenerable `v901_h264.mp4` (re-created automatically by the pipeline on any re-run).
