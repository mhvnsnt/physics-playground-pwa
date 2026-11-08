# FB 15-link batch — log
Links in order (deduplicated as sent):
1. 19z4ToNdUR — DUPLICATE of video361 (reel 1892207201939646), already tracked, NOT re-tracked.
2. 14sn4whtRVP — video376 (claimed)
3. 1JCPbsn782
4. 1DSMNRjxjt
5. 14vnLatrUf2 (share/v)
6. 1CJD3i25o6
7. 1ETRcTJCHA
8. 1CVbFBADy3
9. 1DtpbERPqZ
10. 14yohSiZr3u
11. 1EjGa16P4Q
12. reel 4906840122883481
13. 1CG2onGcaX
14. reel 1092520250427696
15. reel 1800611914686298
Rule: INDEX-UPDATE.md per video, never edit MASTER-INDEX.json directly. FAILED = FDown list.

## Download results (verified by ffprobe + SHA)
- 376 FAILED reel 1633995028468906; 377 FAILED reel 915484651531130; 379 FAILED video 127354398202548; 381 FAILED reel 1605145504690598; 385 FAILED reel 961645320106160; 389 FAILED reel 1800611914686298.
- Downloaded: 378 reel 1410348454540184 AV1 1440x2560 15.6s 3625976B SHA 82f379aa...; 380 reel 1109673922045884 AV1 1080x1920 14.93s 7320687B SHA d19ba78b...; 382 reel 1421948686271666 AV1 1080x1920 22.01s 6896454B SHA 45e1495a...; 383 reel 1983113892608936 AV1 1080x1920 6.13s 1627310B SHA 9c048041...; 384 reel 2244926882737722 AV1 720x1280 9.97s 1761847B SHA 919ca0df...; 386 reel 4906840122883481 (as sent) SHA a3a8d3d7...; 387 reel 1557688869716926 VP9 720x1280 SHA ebd6427b...; 388 reel 1092520250427696 AV1 576x1024 SHA 22aff5f9....
- Script-bug note: the first download script's fallback reused the previous video's reel; video379 briefly held a copy of 378's file. That file was deleted; 379 is FAILED, not tracked. All other files were verified genuine by their own redirect/format lines.

## Final tally (2026-11-05)
- 15 links: 1 duplicate (link 1 = video361, not re-tracked), 6 FAILED (376, 377, 379, 381, 385, 389 — clean FDown list in FDOWN-LIST.md), 8 tracked with full deeper mocap + REPORT + motion notes + INDEX-UPDATE + jiggle/volume proxies (378, 380, 382, 383, 384, 386, 387, 388).
- Corrections made during the batch (recorded in the REPORTs, not hidden): (1) download-script fallback bug briefly put 378's file in 379's folder — deleted, 379 is FAILED; (2) scene-cut parser first used showinfo "n:" (output count / duration artefacts) — all cuts re-derived by pts_time; 382's real cut is 94 (not 512), 380's real cut is 394 (not "single take"); 378/383 confirmed single-take, 384 is an 8-segment montage; (3) jiggle script now gates pose series by median landmark visibility >= 0.5 — extrapolated hip series are marked NOT usable; (4) 387's first tracker run died on a transient cv2 import error — re-run tracked all 538 frames.
- MASTER-INDEX.json NOT edited directly (sibling batches writing concurrently; index held 351 entries at last check). Consolidated entries in batch15/INDEX-UPDATE-ALL.md + per-video INDEX-UPDATE.md files.
- No Blender render in this job. No retarget claimed anywhere. No cm measurements. No tongue column invented. Nothing pushed.
