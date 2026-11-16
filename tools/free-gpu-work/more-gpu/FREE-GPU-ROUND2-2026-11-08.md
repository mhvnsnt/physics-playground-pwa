# Free GPU — Round 2: more GPU somewhere else (2026-11-08)

**Bottom line:** there IS more free GPU, but no new route is as good as Kaggle/Colab
on paper. The honest order is: **(1) probe Kaggle first** — one cheap test decides
whether its 7 session deaths were a quota that has now reset or account-level
throttling; **(2) Lightning AI Studios is the best NEW route** — private workspace,
no card to sign up, T4 available, but the no-card free-credit amount is disputed
(5–30 credits) and must be verified on the account page at signup; **(3) retry
Colab tomorrow** when its quota resets. Paperspace is a weak last resort with an
unresolved privacy conflict. Everything else checked is dead or card-blocked.

**Important — read before launching the 2504 GPU notebook:** the CPU 2504 resume
is ALREADY RUNNING (launched ~10:50, PID 77780, at f210/1971, ~4.3 s/f,
remaining ~2–4 h, checkpoints every 30 frames). Do NOT run the GPU 2504 notebook
in parallel with it — that would double-track the same frames. The GPU 2504
package below is the **cutover/speedup option** (a clean cutover is possible from
any 30-frame checkpoint) and the route for 894 + 507 after 2504 finishes. The
cutover decision is the parent's, not this report's. The Blender tail-motion
notebook has no such conflict — the local tail agent has still not produced an
mp4 (checked 16:50 UTC), so the GPU render is still job #1 in the render queue.

## Ranked list

| Rank | Route | GPU | Free allowance | Session limit | Private? | Verdict |
|---|---|---|---|---|---|---|
| 1 — probe first | **Kaggle** (existing Mars FMMG account) | 2× T4 16 GB or 1× P100 16 GB | 30 GPU hrs/week, resets weekly | 12 h | YES — private notebooks | **SUSPECT, probe decides.** Best terms if alive. |
| 2 — best new | **Lightning AI Studios** (new account) | T4 16 GB / L4 24 GB / A10G | Credits disputed: 5 no-card to 30 incl. 25 behind a card (card NOT allowed) | Studio restarts every 4 h | YES — private workspace | **Usable now.** Verify credit balance at signup. |
| 3 — tomorrow | **Google Colab free** (existing Mars FMMG) | T4 16 GB (not guaranteed) | Unpublished, dynamic | 12 h max, idle ~90 min | YES — private notebook | Quota exhausted today; retry after reset (~tomorrow). |
| 4 — last resort | **Paperspace Gradient** (DigitalOcean) | M4000 8 GB (2015 card) | Free machine, 5 GB storage | 6 h (some sources say 12 h auto-shutdown) | **CONFLICTING — unresolved** | Only for RTMW video files IF privacy confirms; too weak for big renders. |
| 5 — verify only | **Saturn Cloud** | T4 | Disputed: 30 hrs/mo vs 10 hrs/mo vs NO free tier | n/a | Private account | Likely dead; do not plan on it. |

## 1. Kaggle — probe first (best terms, suspect health)

- **Terms (verified Oct 2026, vendor pages via Runpeek):** 2× NVIDIA T4 (16 GB each)
  or 1× P100 (16 GB), 4 CPU cores, 29 GB RAM, 20 GB saved output in
  `/kaggle/working`, sessions up to 12 h, internet OFF by default (must turn ON),
  notebooks keep running with the tab closed. Quota 30 GPU hrs/week, resets weekly.
- **Reset day — genuinely disputed:** Kaggle forum answer + runbook say Saturday
  00:00 UTC; other guides say Sunday or Monday. Today is Sunday Nov 8.
- **Why suspect:** 7 session deaths Nov 6–7 (sessions dying at ~5–9 min, throttling
  worse each time). The 7th death was Nov 7 ~09:05 CST (15:05 UTC) — AFTER the
  claimed Saturday 00:00 UTC reset — so a Saturday reset did NOT fix it. That
  points at account/session-level throttling, not just weekly quota. If the reset
  is Sunday/Monday, it may not have happened yet.
- **Probe (cheap, decisive):** run `kaggle_rtmw_2504.ipynb` probe cell only
  (30 frames, ~2 min of GPU). If it tracks at ≤2.0 s/f, Kaggle is alive and takes
  the whole queue (30 hrs/week covers 2504 + 894 + 507 + renders). If the session
  dies again, Kaggle is throttled at the account level and the queue moves to
  Lightning.
- **Privacy:** private notebooks, YES. No new sign-in — existing Mars FMMG account.
- **Cost of the jobs if alive:** 2504 remainder ~10 min GPU; 894 ~7 min; 507 ~1 min;
  renders at T4 speed.

## 2. Lightning AI Studios — best NEW route (package built)

- **Terms (vendor pricing page + Oct 2026 consolidated guide):** T4 (16 GB), L4
  (24 GB), A10G, up to H200. 1 free Studio, restarts every 4 h, up to 2 concurrent
  GPUs, persistent storage (200 GB per one source). Sign-up needs no card;
  **phone verification unlocks the free credits.**
- **Free credits — THREE-WAY CONFLICT, flagged honestly:**
  - Lightning's pricing page: "up to 80 free GPU hours to start"; Free plan card:
    "up to 30 credits"; their own table: 75 hrs on a T4 / 31 on an L4 / 10 on an
    A100 40 GB (30 credits at spot rates).
  - Usage-pricing tracker: the grant is one-time — **5 credits on registration +
    25 MORE for adding a card** (card is NOT allowed, so no-card = 5 credits).
  - A third source: "monthly top-up to 15 credits, expires at month-end."
  - **Planning number without a card: 5 credits.** At on-demand T4 $0.55/hr that
    is ~9 hrs; on interruptible/spot (up to 80% off) ~45 hrs. Even the worst case
    covers the immediate queue: 2504 RTMW ~10 min, tail-motion Eevee render
    ~30–60 min, 894/507 ~10 min. What it does NOT cover is multi-hour renders
    (Kimiko full 160-frame, Adri walk) — those stay on Kaggle/Colab when available.
  - **Verify at signup:** check the credit balance on the account page BEFORE
    planning any multi-hour job. If the balance shows 30, the queue is comfortable;
    if it shows 5, spend it only on the short jobs.
- **Privacy:** private workspace, YES — a Studio is a private dev environment;
  nothing is public unless shared. Safe for model files.
- **Workflow:** full JupyterLab environment (not just a notebook runner) — pip
  installs, file upload/download via the Files panel, terminal. GPU choice at
  Studio creation: pick **T4** (cheapest, proven for RTMW + Blender).
- **Sign-in needed from Jay:** one Google one-tap in the browser (Mars FMMG Gmail)
  or email signup, then a phone-verification code for the free credits. No card,
  no password in chat. The parent runs this through the browser's secure sign-in
  flow.
- **4-hour restart:** the Studio restarts every 4 h; files persist on the Studio
  disk, but the RUNNING job does not survive — download results before the restart.
  All three jobs in the package fit inside one 4-hour window.

## 3. Google Colab free — retry tomorrow

- **Terms:** T4 16 GB (not guaranteed), 12 h max sessions, idle disconnect ~90 min,
  files vanish at session end, quota unpublished and dynamic.
- **Status:** quota exhausted today (2026-11-08 ~10:39) after the 897 pilot consumed
  it; 4 retries failed with "Cannot connect to a GPU backend... usage limits".
  Retry when it resets (typically next day). Packages already exist
  (`rtmw-colab-phase2/`, `colab_blender_render.ipynb`).
- **Privacy:** private notebook, YES.

## 4. Paperspace Gradient — last resort, privacy UNRESOLVED

- **Terms (DigitalOcean docs, verified Jul 2026):** free GPU machine M4000 (8 GB,
  2015 Maxwell card) + free CPU machine, 5 GB storage, 6-hour sessions (some
  sources say 12-hour auto-shutdown), queue times. No card stated for signup.
- **Privacy CONFLICT:** DigitalOcean's own pricing docs say free machines are
  "for Notebooks in private workspaces" — private YES. But several secondary
  sources say free-tier notebooks are PUBLIC and private needs Pro ($8/mo) /
  Growth ($39/mo). **Do NOT upload private blends until the parent checks the
  actual workspace in the browser.** Usable only for RTMW video files (less
  sensitive) if privacy confirms — and even then the M4000 is ~4–5× slower than a
  T4.
- **Verdict:** do not plan on it; a signup check is the only way to settle it.

## 5. Saturn Cloud — likely dead

- Older sources say 30 GPU hrs/mo (T4) or 10 GPU hrs/mo; a pricing tracker
  captured Nov 2, 2026 says **NO free tier at all** (usage-based $0.09/compute
  hour + $0.20/GB/mo storage). The free tier may have been removed. Do not plan
  on it; a signup check would settle it, but it is behind Lightning and Kaggle.

## Dead / blocked — no further action

| Route | Why it is out |
|---|---|
| Google Cloud $300 trial | Card required AND GPUs explicitly BLOCKED on trial accounts ("you can't add GPUs to your VM instances" while in Free Trial). Not a GPU route. |
| Azure $200 trial | Card required; no GPU guarantee on the trial. |
| Modal ($30/mo credit) | Payment method required on file — BLOCKED, needs Jay's separate approval. |
| Beam | Free credit withdrawn Sept 2026. Dead. |
| SageMaker Studio Lab | CLOSED to new signups 2026-07-30. Dead (a consolidated Oct 2026 guide still lists it — that listing is stale for new accounts). |
| Hugging Face ZeroGPU | ~5 min/day, Gradio Spaces only, public demos. Cannot run Blender or a track. |
| JarvisLabs | No free tier, no free trial — paid from ₹500 top-up by card. |
| Intel Tiber | Gaudi / Data Center GPU Max, NOT CUDA — Blender Cycles GPU and ONNX Runtime have no provider for it. |
| Oracle free tier | Ampere A1 CPU only; no free GPU VMs. |
| RunPod / Vast.ai / Lambda / OVHcloud | Paid rentals / trials needing a card (Lambda 1-hr trial + OVHcloud $200 trial card/privacy unverified). |
| Thunder Compute | US students only. |
| SheepIt / commercial farm trials | Public by design — blocked for private files without Jay's per-file OK. |
| Radeon Cloud / Datalore / Deepnote / AMD Developer Cloud | No verified free CUDA GPU notebook route found in this pass (ROCm / CPU-only / application-gated). Not pursued further. |

## What changed since the Nov 3–5 research

- **Kaggle:** was "first choice, 30 hrs/week". Now SUSPECT after 7 deaths; reset day
  disputed (Sat vs Sun vs Mon). The Nov 7 death after the claimed Saturday reset
  is new evidence the throttle may be account-level.
- **Lightning AI:** was listed as "free tier unclear". Now the top NEW route, with
  the credit amount still disputed (5 no-card vs 30 with card).
- **Saturn Cloud:** was "30 hrs/mo free". Now likely dead (Nov 2 tracker: no free tier).
- **SageMaker Studio Lab:** was a live option in older lists. Closed to new signups
  Jul 30, 2026 — dead.
- **Beam:** was a credit option. Credit withdrawn Sept 2026 — dead.
- **Colab:** was "second choice". Now quota-exhausted today; retry tomorrow.

## The launch package (ready to go)

Directory: `~/workspace/free-gpu-work/more-gpu/` — built by `build_more_gpu.py`
(re-runnable; validates every notebook: nbformat parse + Python parse of code
cells + no `/content/` or `google.colab` leftovers).

| File | What it is |
|---|---|
| `lightning_rtmw_2504.ipynb` (7 cells) | RTMW 2504 resume on Lightning: f171 checkpoint, 4 persons, 1800 frames left, probe bar ≤2.0 s/f, same 33-file SHA verify table as Phase 2. WORKDIR `/teamspace/studios/this_studio/rtmw2504`. |
| `kaggle_rtmw_2504.ipynb` (7 cells) | Same 2504 job on Kaggle (probe-first). WORKDIR `/kaggle/working`, internet ON, notebook Private. |
| `lightning_blender_tail.ipynb` (9 cells) | Daldri tail-motion GPU render on Lightning: probe 4 stills first, then full 96 frames Eevee on GPU (Cycles-GPU variant in a comment), assemble mp4, ffprobe, cleanup after download. WORKDIR `/teamspace/studios/this_studio/tailjob`. |
| `render_daldri_tail_motion_gpu.py` | GPU-adapted tail script — only 3 changes vs the local script: paths from env vars, Cycles device GPU + CUDA devices enabled (local script hard-codes CPU), Eevee unchanged. |
| `daldri_tail_motion.blend.parta/b/c` | The tail-motion working-copy blend (110,699,853 B, SHA `5ac3c769…`) split into 3 × ~40 MB parts — browser grants cap at ~80 MB a batch, so grant 2 parts then 1. Notebook reassembles + SHA-verifies. Reassembly verified on disk. |
| `assemble_video.py` (copy from free-gpu-work) | Frame-sequence → mp4 assembler used by the tail notebook. |
| `more_gpu_manifest.json` | Sizes + SHA256 for every package file (browser-grant checklist). |

**Fix carried over from the Colab notebook:** the Phase-2 2504 full-run cell
referenced undefined `total`/`resume` in its final print — both are now defined
(`total=1971, resume=171`) in the Lightning and Kaggle notebooks.

**Uploads for the Lightning RTMW job:** the same 33 Phase-2 files (~27.0 MB)
from `~/workspace/free-gpu-work/rtmw-colab-phase2/` — sizes + SHAs unchanged,
verify cell identical.

**Render queue (GPU side, per Jay's split — model videos to GPU, mocaps to CPU):**
1. Daldri tail motion — IF the local agent has not finished it (checked 16:50 UTC:
   no mp4 yet; the notebook header says check again before rendering).
2. Adri 454 walk resume from frame 396 (video stalled at f361–395; needs a watched
   full mp4 before it is called fixed).
3. Kimiko v151 full 160-frame render (not started).

## Sign-in the parent needs from Jay

- **Lightning AI (top new pick):** one Google one-tap in the browser with the Mars
  FMMG Gmail (or email signup), plus a phone-verification code to unlock the free
  credits. No card, no password in chat. This is the ONLY new sign-in needed.
- **Kaggle probe:** no new sign-in — existing Mars FMMG account.
- **Colab retry:** no new sign-in — existing Mars FMMG account.

## Sources (Nov 2026, checked 2026-11-08)

- Runpeek, "Free GPU for deep learning (2026): 8 options and their real limits",
  published 2026-10-30, quotas/prices "from each provider's own pages"
  (Kaggle, Colab FAQ, Lightning AI pricing, Studio Lab docs, Modal pricing,
  Paperspace/DigitalOcean docs, HF ZeroGPU docs, GCP + Azure trial pages).
- Lightning AI usage-pricing tracker (grant structure: 5 on registration + 25 for
  a card; T4 $0.55/hr on-demand; interruptible up to 80% off; Studio restarts
  every 4 h; 200 GB storage; 2 concurrent GPUs).
- Kaggle efficient-GPU-usage guide (30 hrs/week, weekly reset) + Kaggle forum
  answer (Saturday 00:00 UTC reset) — reset day conflicts with other guides
  (Sunday / Monday).
- Paperspace/DigitalOcean pricing docs (free M4000, private workspaces) vs
  third-party reviews (free notebooks public, private needs Pro) — unresolved.
- PricingSaaS Saturn Cloud capture Nov 2, 2026 (no free tier).
- Google Cloud free-trial docs (GPUs blocked on trial accounts).
- Local state: `~/workspace/free-gpu-work/` (README, GPU-SOURCES.md, Phase-2
  package), `~/workspace/daldri-work/daldri_tail_motion.blend`
  (110,699,853 B, SHA `5ac3c76965dee8f78e53996cb3b0d534095bf465a15c935d8eb1f39bf78ca373`),
  CPU 2504 resume running (MEMORY.md 2026-11-08 ~10:50).
