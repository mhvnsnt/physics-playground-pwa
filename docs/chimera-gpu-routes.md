# Chimera GPU routes — Colab, Kaggle, and other cheap GPU options

Plain simple language. Private, adults only, consensual. Nothing here signs
anyone up, buys anything, or uses Jay's logins. Jay signs in himself, on his
own accounts, if he picks one of these.

## The one thing to get straight first

Muse itself does NOT need a GPU. Muse runs in the cloud. The GPU is for
Jay's own local work: a local AI model, MediaPipe camera work, Blender
renders, and Unreal Editor / Lyra work. So "GPU for Muse" is the wrong
question — the right question is "GPU for Jay's machine-side jobs."

## Why this VM is blocked today

- This Linux VM: 7.7 GB RAM, no GPU, no KVM.
- Unreal Editor wants, at minimum, about 16 GB RAM and a real GPU with
  about 8 GB of video memory, and for comfortable work 32 GB RAM and a
  16 GB card (sources disagree on exact numbers — see the table notes).
  On Linux it also wants Vulkan drivers.
- The Epic Linux download is gated behind an Epic sign-in, so even the
  download step needs Jay in person. A GPU machine is the real blocker,
  not the download link.
- So: a notebook GPU can help with short, headless jobs. It is NOT a
  guaranteed Unreal Editor window. That distinction runs through every
  row below.

## What "GUI vs headless" means here

- **Headless build:** Unreal compiles a project and packages it with no
  window open. This is the realistic notebook/cloud use: run a command,
  get a build out, copy the build somewhere safe before the session ends.
- **Editor GUI:** the full Unreal Editor window — viewport, menus,
  clicking around, Lyra screens. That needs a real desktop, a GPU that
  can draw to a screen, and a way to see that screen (remote desktop or
  a cloud PC). Notebooks do not give you that out of the box. Tricks
  exist (virtual screen + VNC), but they are fragile, slow, and not
  something to plan a project around.
- **Blender:** headless Blender (renders, exports, Rigify scripts run
  from the command line) works fine on a notebook GPU. The Blender
  window itself has the same desktop problem as the Editor.

## The routes, one by one

### 1. Google Colab — free tier

- GPU: T4, about 15–16 GB video memory. Sometimes a P100 at quiet times.
  Not guaranteed — at busy times you may get CPU only.
- System RAM: about 12 GB (about 25 GB on some paid/high-memory setups).
- Session: about 12 hours maximum, about 90 minutes idle disconnect.
  In practice many free sessions end sooner (4–6 hours is commonly
  reported), and heavy users get throttled to CPU-only for a day.
- Weekly amount: not published by Google. Third-party guides put it
  around 15–30 GPU hours a week, and it shrinks when you use a lot.
- Storage: the machine's disk is wiped when the session ends. The way
  to keep work is to mount Google Drive and copy results out before
  the session ends. Drive free space is 15 GB unless Jay already pays
  for more.
- Cost: $0 free. Colab Pro is about $10/month, Pro+ about $50/month —
  NOT bought here, listed only so Jay can compare later.
- Sign-in Jay does himself: his Google account.
- Good for Chimera: local LLM inference (quantized models up to about
  7B), LoRA fine-tuning, MediaPipe-style camera/pose experiments,
  Blender headless renders and exports, Unreal headless packaging
  attempts (if the project fits in ~12 GB RAM — Lyra is big, so this
  is a "try it small first" job, not a promise).
- NOT good for: the Unreal Editor window, anything that must stay up
  24/7, any job longer than one session, anything that cannot be
  re-run from a saved checkpoint.
- 24/7? No.

### 2. Kaggle notebooks — free tier

- GPU: one P100 (16 GB) OR two T4s together (about 32 GB total).
  This matches Jay's pasted note: dual T4 up to 32 GB video memory.
- System RAM: about 29 GB on GPU notebooks — noticeably more than
  Colab free, and the closest free option to Unreal's RAM needs.
- Session: up to 12 hours for GPU notebooks (9 hours for TPU).
- Weekly amount: about 30 GPU hours a week, plus about 20 TPU hours,
  resetting weekly. Kaggle shows your own quota in your account, so
  this is the free quota you can actually plan around.
- Storage: 20 GB of saved disk in the working folder survives between
  sessions. That is small for Unreal (engine + Lyra + project is far
  bigger) — plan on keeping only scripts, small builds, and models
  there, and pulling the big stuff from elsewhere each session.
- Internet: one guide reports no internet access during Kaggle GPU
  sessions. Treat that as a check-before-you-plan item: if downloads
  are blocked in a GPU session, fetch files in a CPU session first,
  or keep them in the 20 GB saved folder.
- Cost: $0, no card. GPU/TPU unlock after phone verification.
- Sign-in Jay does himself: his Kaggle account + phone verification.
- Good for Chimera: the best free notebook for planned GPU work —
  bigger RAM than Colab, a visible weekly quota, dual-T4 video memory.
  Local LLM work, MediaPipe, Blender headless, and Unreal headless
  packaging attempts (again, try small first; the 20 GB saved disk is
  the real squeeze for Lyra).
- NOT good for: the Unreal Editor window, 24/7 running, storing a
  whole Unreal engine install between sessions.
- 24/7? No.

### 3. Lightning AI (Studios) — free tier

- GPU: T4 (16 GB), L4 (24 GB), A10G and bigger cards on paid/credit
  use. Free reports disagree (see below) — check the pricing page on
  the day, because this one moves.
- Free amount: reports disagree, and that disagreement is the honest
  answer: one current pricing tracker says up to 30 starter credits
  (5 on sign-up, 25 more after adding a card), roughly 80 GPU hours
  on interruptible (spot) machines, with credits expiring after
  12 months; older guides say about 15 credits a month, about
  22 hours on a T4. Do NOT plan a project around the bigger number
  until Jay's own account shows it.
- Session: a free Studio restarts every 4 hours. Your files survive
  (see storage), but a running job does not — checkpoint often.
- Storage: persistent disk that survives between sessions. Current
  trackers say a 200 GB cap on free (older guides say 50–100 GB);
  only the first 10 GB is free of storage charges above that.
  This is Lightning's real edge over Colab/Kaggle: your setup stays.
- Cost: $0 free tier. Paid Pro is about $20/month plus metered GPU
  time on top — NOT bought here. On-demand GPU rates reported in
  late 2026 run from about $0.55/hour (T4) up to about $1.85/hour
  (A100 80 GB) and higher for H100/H200.
- Sign-in Jay does himself: his Lightning account; a phone number is
  required at sign-up; the extra 25 credits ask for a card on file.
  Jay decides that himself — no card is added by Muse.
- Good for Chimera: a persistent workspace for AI-agent work, local
  LLM experiments, and Blender headless jobs, without re-setting up
  every session. The 4-hour restart still rules out long single jobs.
- NOT good for: the Unreal Editor window (same desktop problem),
  24/7 running (restarts every 4 hours), storing a full Unreal +
  Lyra install for free (watch the storage cap and charges).
- 24/7? No — restarts every 4 hours, even though the disk persists.

### 4. RunPod / Vast.ai — cheap rented GPU boxes (paid, Jay decides)

- GPU: RTX 3090 / 4090 with 24 GB video memory are the usual cheap
  picks. Typical prices reported in late 2026: 3090 about
  $0.20–$0.24/hour, 4090 about $0.34–$0.47/hour typical (cheapest
  listings lower, about $0.11–$0.20/hour spot on Vast). A100 80 GB
  about $0.71–$1.39/hour. Prices move hourly on Vast (a marketplace
  of independent hosts) and are steadier on RunPod.
- System RAM / disk: you pick the box size, so this is the first
  option where 32 GB+ RAM and a big disk are simply a choice, not a
  fight with a free tier.
- Session: as long as you pay. Stop the box and billing stops (plus
  storage charges if you keep the disk). This is the closest cheap
  route to a real PC you can leave running — but it is NOT free, and
  a box left running 24/7 at $0.34/hour is about $250/month, so
  "leave it on" needs a real budget decision by Jay.
- Storage: persistent volumes are available; check the per-GB price
  before keeping a big Unreal install there.
- Cost: paid only. A 5-hour 4090 session is roughly $2–$4 at typical
  rates. NOT bought here — Jay signs up and funds it himself if he
  wants it.
- Sign-in Jay does himself: his RunPod / Vast account and payment.
  On Vast, vet the host (reliability and disk speed vary by listing)
  instead of picking the cheapest number alone.
- Good for Chimera: the first option where a full Linux desktop +
  Unreal Editor window is actually plausible (rented box, root
  access, install a desktop and reach it by remote desktop/VNC), plus
  headless Unreal builds with enough RAM and disk, Blender renders,
  and local LLM serving for a session. Also the best "try Unreal on
  Linux for one evening" option: rent, build, save the build out,
  stop the box.
- NOT good for: free use, or 24/7 use without a budget. Vast's
  cheapest hosts can also vanish or slow down — spot/interruptible
  boxes can be reclaimed.
- 24/7? Yes, if Jay pays for it. Not free.

### 5. Modal — $30/month free credits (serverless, not a PC)

- What it is: serverless GPU functions, billed per second, scaling
  to zero. It is NOT a desktop and NOT a notebook you sit in.
- GPU rates reported for 2026: T4 about $0.59/hour, L4 about
  $0.80/hour, A10 about $1.10/hour, A100 80 GB about $2.50/hour,
  H100 about $3.95/hour, plus CPU and memory billed on top.
- Free amount: $30 of compute credits a month on the Starter plan.
  At the rates above that is roughly 50 hours of T4, 37 hours of
  L4, or 12 hours of A100 80 GB — before CPU/memory charges eat
  some of it. One honest caveat from the guides: Modal's own pages
  do not itemize exactly which line items the credit covers, and a
  payment method on file is required to use Modal even on the free
  plan. Jay decides that himself.
- Session: functions run, then scale to zero. No 24/7 desktop, no
  Editor window, no persistent machine to leave running.
- Storage: volumes billed about $0.09/GiB/month, first 1 TiB free on
  Starter per one tracker — check on the day.
- Cost: $0 Starter plan, $30/month credit included. Team is
  $250/month — NOT bought here.
- Sign-in Jay does himself: his Modal account.
- Good for Chimera: burst jobs written in Python — run a model,
  process a video, run a Blender or packaging script as a function,
  pay only for seconds used. Good for Jay's AI-agent work that fits
  in functions.
- NOT good for: Unreal Editor GUI, Lyra as a desktop project, any
  job that needs a screen, a long interactive session, or a machine
  that stays up.
- 24/7? No — it scales to zero by design. That is a feature for
  burst jobs, not a PC replacement.

### 6. Windows 365 / cloud Windows PC — the Editor-GUI route (already noted)

- This was already the standing answer for Aura AI and Unreal on
  Windows: a cloud Windows PC (Windows 365 low tiers were quoted
  around $25–$28/month, NOT paid, needs Jay's separate purchase
  approval). It is the honest GUI route for the Unreal Editor and
  for Aura (which has no Linux version and whose Unreal–Windows
  downloads were shown disabled / "Download unavailable").
- It is NOT a free GPU route, and a low-tier cloud PC may not have
  a strong GPU — check the GPU on the exact tier before buying,
  because a cloud PC without a real GPU does not fix the Editor
  problem either.

## Comparison table

| Route | GPU / video memory | System RAM | Session limit | Storage that survives | Cost | Editor window? | 24/7? |
|---|---|---|---|---|---|---|---|
| Colab free | T4 ~15–16 GB | ~12 GB | ~12 h max, ~90 min idle, often shorter | No — Drive mount only | $0 | No | No |
| Kaggle free | P100 16 GB or 2× T4 ~32 GB | ~29 GB | ~12 h | 20 GB working folder | $0 | No | No |
| Lightning free | T4 16 GB / L4 24 GB | varies by Studio | Studio restarts every 4 h | Yes, persistent disk (cap disputed: 50–200 GB) | $0 (credits disputed: ~15/mo or up to 30 starter) | No | No |
| RunPod / Vast | 3090/4090 24 GB, A100 80 GB | you pick (32 GB+ possible) | as long as you pay | Yes, paid volumes | ~$0.20–$0.47/h typical for 24 GB cards | Plausible on a rented box + remote desktop (not out of the box) | Only if paid |
| Modal Starter | T4/L4/A100/H100, per-second | per function | functions scale to zero | volumes, check price | $0 + $30/mo credit (payment method on file required) | No | No |
| Windows 365 cloud PC | check the tier's GPU | check the tier | subscription | yes | ~$25–$28/mo low tiers quoted, NOT paid | Yes — this is the GUI route | If subscribed |

Numbers above are third-party guide figures checked in November 2026,
not provider guarantees. Every provider changes limits without notice,
so Jay should check the provider's own page on the day he signs in.
Where guides disagreed (Lightning credits/storage, Colab weekly hours),
both numbers are shown instead of picking one.

## What each route can actually do for Chimera

### (a) Jay's AI-agent work (local LLM / MediaPipe / Blender)

- Best free starting pair: **Kaggle first, Colab second.** Kaggle's
  visible 30-hour weekly quota and 29 GB RAM make it the plannable
  one; Colab adds 15–30 more hours when it is available. Together
  guides put them at up to about 60 free GPU hours a week.
- Best free persistent workspace: **Lightning AI** — the disk and
  setup survive, so Jay is not re-installing every session. The
  4-hour restart means checkpointing is still mandatory.
- Best burst option: **Modal's $30/month credit** for Python
  functions — about 50 T4-hours or 37 L4-hours a month before
  CPU/memory charges.
- Best session option when free hours run out: **a rented 4090 for
  a few hours** (about $2–$4 for 5 hours) beats buying hardware for
  occasional work.
- What none of them give for free: a machine that stays up 24/7
  serving a local model. For that, Jay either pays for a rented box
  (about $250/month at 4090 rates if left on all month — do the
  maths before leaving anything on) or uses a hosted API instead
  of self-hosting.

### (b) Unreal Editor / Lyra work

- **Editor window: none of the free notebook routes.** Colab,
  Kaggle, Lightning, and Modal do not give you an Unreal Editor
  window out of the box. Anyone who says "just run Unreal in
  Colab" is skipping the desktop, the GPU display, and the RAM/disk
  problems.
- **Headless builds: possible to attempt, not guaranteed.** Kaggle
  is the most plausible free attempt (29 GB RAM, dual T4), then
  Colab. Both are squeezed by session length and by disk: a full
  Unreal engine + Lyra project is far bigger than Kaggle's 20 GB
  saved folder or Colab's wiped disk, so the build setup has to be
  scripted and re-run each session, with only the finished build
  copied out. Lyra is big — try a small test project first, not
  Lyra, and measure before promising anything.
- **Realistic Editor route, in order:** (1) a rented Linux GPU box
  (RunPod/Vast) with a desktop reached by remote desktop, for a
  session at a time; (2) a cloud Windows PC (Windows 365 or
  equivalent) if Jay wants Windows + Aura + Editor together, after
  checking that tier actually has a GPU; (3) a local PC with a real
  GPU, if Jay gets one later. No route here is free AND a full
  Editor AND persistent.
- **Epic sign-in still needed:** whichever machine Jay picks, the
  Epic Linux download / GitHub-linked engine access is gated behind
  his Epic sign-in. That step is his, in person, on that machine.

## Recommended order for Jay (no purchase, no sign-up by Muse)

1. **This week, free:** Kaggle (phone-verified) for planned GPU
   sessions + Colab for overflow. Use them for local LLM,
   MediaPipe, and Blender headless work first — those fit notebooks.
2. **If setup repetition gets painful:** Lightning AI free Studio,
   for the persistent disk. Watch the 4-hour restart and check the
   credit/storage numbers on Jay's own account page.
3. **For one Unreal evening:** rent a RunPod/Vast 4090 box for a few
   hours (Jay funds it himself), try a small headless Unreal build
   first, then try a desktop/Editor session on the same box. Save
   the build out, stop the box. Do NOT leave it running 24/7
   without budgeting it.
4. **For burst Python jobs:** Modal Starter's $30/month credit,
   once Jay is happy putting a payment method on file (required
   even for the free plan, per the guides).
5. **For a real Editor GUI long-term:** a cloud Windows PC tier
   with a confirmed GPU, or a local GPU PC — both need Jay's
   separate purchase approval, and neither is bought here.

## What was NOT done here

- No account was created, no paid tier was signed up for, no
  credential was used, no Colab/Kaggle limit was bypassed.
- No Unreal build was run on any of these routes in this job — the
  table is an evaluation from published guides, not a tested build.
  The first real test is step 3 above: a small headless build on a
  rented box, measured, before anyone claims Lyra builds there.
- No limit above is treated as a provider promise. Providers change
  free tiers without notice; Jay checks his own account page on the
  day.

## Sources (guides checked November 2026, third-party — not provider guarantees)

- Colab free: T4 ~15–16 GB, ~12 GB RAM, ~12 h session, ~90 min idle.
- Kaggle: ~30 GPU h/week, P100 or 2× T4, ~29 GB RAM, ~12 h session,
  20 GB saved disk.
- Lightning AI: free credits and storage caps disputed between
  guides (see row above); Studio restarts every 4 hours.
- RunPod/Vast: 3090 ~$0.20–$0.24/h, 4090 ~$0.34–$0.47/h typical,
  late-2026 marketplace snapshots.
- Modal: $30/month Starter credit; T4 ~$0.59/h, L4 ~$0.80/h,
  A100 80 GB ~$2.50/h, H100 ~$3.95/h, per-second billing.
- Unreal on Linux: minimum about 16 GB RAM + Vulkan GPU with about
  8 GB video memory; comfortable about 32 GB RAM + 16 GB card;
  100 GB+ disk for an installed build, 250 GB+ for source builds.
