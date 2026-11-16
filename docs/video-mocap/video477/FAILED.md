# Video 477 — FAILED (yt-dlp, first-try route only)

- Share: https://www.facebook.com/share/r/1Dd84m6FaD/
- Canonical reel: https://www.facebook.com/reel/1731261551500969/
- Reel ID: 1731261551500969
- Tried, all without login/cookie/browser:
  1. Share form: https://www.facebook.com/share/r/1Dd84m6FaD/
  2. Reel form: https://www.facebook.com/reel/1731261551500969/
  3. Mobile-watch form: https://m.facebook.com/watch/?v=1731261551500969
     (and https://www.facebook.com/watch/?v=1731261551500969)
- Exact error (all forms):
  `[facebook] 1731261551500969: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U`
- yt-dlp version checked: 2026.10.26 — already the latest available; an update will not fix this.
- No file downloaded. No URL guessed. No retry of the same forms.
- Next route: FDown browser job (parent to arrange — generic subagent cannot do browser work) or Jay uploading the file himself. No private-video tool, no login.
- Duplicate check: share code 1Dd84m6FaD NOT in ~/workspace/mocap-library/MASTER-INDEX.json; reel ID 1731261551500969 NOT in MASTER-INDEX.json. This is a NEW video (assigned number 477; 476 belongs to the earlier refused attempt, reel 1659202622580287).
- Jay's question (unanswered until a file exists): "This good for mocap and makin a model of her and everything else" — cannot be answered from the link alone; needs the video file.

## FDown browser attempt — FAILED (2026-11-06 ~02:00)
- FDown (fdown.net) returned its "private video" verdict TWICE on reel 1731261551500969 (error=private page), after Cloudflare Turnstile cleared on the second browser. No download links shown, no file landed.
- Note: FDown's "private" verdict has been WRONG repeatedly (videos 464/469/475 all public) — this verdict is not proof the reel is private, only that FDown could not fetch it.
- Next route: try another public downloader site (getfvid.com) via browser; fallback = Jay upload / browser takeover.

## getfvid.com + downvideo.net browser attempts — FAILED (2026-11-06 ~02:03)
- getfvid.com: DNS does not resolve (ERR_NAME_NOT_RESOLVED on both getfvid.com and www.getfvid.com) — site never loaded.
- downvideo.net: site loaded, reCAPTCHA passed (green check), Download clicked — returned error=private: "We were unable to detect the video. This video might be private and not public."
- ALL ROUTES EXHAUSTED: yt-dlp all forms, FDown x2, getfvid (dead), downvideo (private verdict). Remaining: Jay upload or Jay browser takeover.
