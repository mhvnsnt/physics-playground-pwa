#!/usr/bin/env python3
"""ONE retry pass for videos whose only failure was a transient NETWORK error
(IncompleteRead / Remote end closed connection) — NOT for Cannot-parse-data
verdicts, which are never retried here.
Reads batch59_100_results.json, re-runs the full driver flow (process_one from
batch59_100_resume) for each network-failed video, and UPDATES its entry in
place (no duplicates). Saves after each video.
Usage: python3 retry_net.py
"""
import json, os, sys
BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
import batch59_100_resume as drv

RESULTS = os.path.join(BASE, "batch59_100_results.json")
NET_MARKERS = ("IncompleteRead", "Remote end closed connection")

def main():
    data = json.load(open(RESULTS))
    by_video = {r["video"]: r for r in data}
    links = {n: u for n, u, s in drv.LINKS}
    targets = []
    for rec in data:
        if rec["status"] == "download_failed" and any(m in (rec.get("error") or "") for m in NET_MARKERS):
            targets.append(rec["video"])
    print(f"retry targets (network failures only): {targets}", flush=True)
    for n in targets:
        slug = f"v{n}"
        print(f"\n=== RETRY {n} {links[n]} ===", flush=True)
        try:
            rec = drv.process_one(n, links[n], slug)
        except Exception as e:
            import traceback; traceback.print_exc()
            rec = {"video": n, "share": links[n], "slug": slug, "status": "failed",
                   "error": f"retry driver exception: {e}"[:400]}
        by_video[n] = rec
        data = [by_video[r["video"]] if r["video"] in by_video else r for r in data]
        # keep original order by video number for readability of new entries only if needed
        json.dump(data, open(RESULTS, "w"), indent=1)
        print(f"  RETRY RESULT {n}: {rec['status']}", flush=True)
    print("\nRETRY DONE")

if __name__ == "__main__":
    main()
