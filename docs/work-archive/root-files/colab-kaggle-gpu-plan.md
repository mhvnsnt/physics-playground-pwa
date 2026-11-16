# Colab / Kaggle GPU plan — Jay's Chimera / Lyra project

Plain-language go-plan. No payment, no sign-in as Jay, no bypassing limits,
no Epic download without Jay's own Epic sign-in, no credential from chat.

## Why we need this at all

- This VM (Muse's Linux machine): Ubuntu 24.04.5, 4 vCPUs,
  7.7 GB RAM total, 0 swap, no GPU, no Vulkan device.
- Unreal Editor on Linux is real. Launch, once installed, is:
  `Engine/Binaries/Linux/UnrealEditor`
- Unreal's own bar is high: 32 GB RAM recommended, a real GPU with
  8 GB+ VRAM recommended, Vulkan on Linux.
  Minimums are lower (8 GB RAM, 8 GB VRAM in some docs), but Lyra
  shader compilation is exactly the kind of work that runs out of
  memory on a small machine.
- Epic's Linux download page is gated, verified 2026-11-02:
  https://www.unrealengine.com/en-US/linux
  Result, verbatim: "Epic Account Required — The page you are
  trying to reach requires an Epic account."
  There is no public zip link to guess. Jay must sign in to Epic
  himself and download it. Muse will not use any credential pasted
  in chat, and will not download a pirated / third-party engine zip.
- Lyra on this VM right now is only a skeleton:
  `~/workspace/lyra-5.8-skeleton/Lyra.uproject`, EngineAssociation
  "5.8", labelled "SKELETON ONLY — NOT a converted Lyra project."
  There is no real Lyra project here to open yet. Jay's real forks:
  `mhvnsnt/Lyra` (UE 5.3, real Content/) and `mhvnsnt/UnrealEngine`
  (Samples/Games/Lyra/Lyra.uproject, no Content/).
  A real 5.3 -> 5.8 Lyra conversion still needs a real 5.8 Editor
  and a fresh 5.8 Lyra from Fab / Launcher.

Bottom line: Colab / Kaggle give us a *real GPU to test with*.
They do NOT, by themselves, give us a persistent, full GUI
Unreal Editor machine. Treat them as GPU test machines first.

## 1. Google Colab — free tier (try this first)

What the free tier actually is, from 2026 guides (re-check on
Google's own page before planning around a number — limits change):

- GPU: usually a Tesla T4, 16 GB VRAM. Not guaranteed — at peak
  times you may get CPU-only, or a different card.
- System RAM: about 12 GB free tier (high-memory runtimes and
  paid tiers go higher). This is the big mismatch: 12 GB is well
  under Unreal's 32 GB recommended.
- Disk: about 100-110 GB ephemeral. Everything on the Colab VM
  disappears when the session ends, unless you save it to Drive.
- Session: up to about 12 hours max, about 90 minutes idle
  disconnect, heavy users get throttled to CPU-only for 24 hours.
  No SSH on the free tier. No guaranteed GPU.
- Persistence: Google Drive mount only. Free Drive is 15 GB —
  that is NOT enough for a full Unreal engine (tens of GB) plus
  Lyra. So: engine lives on ephemeral disk each session,
  project files, logs, and small outputs live on Drive.
  Re-downloading / re-extracting the engine each session is
  expected on free Colab, and is a real cost in time.
- Internet: on, in a normal notebook. That is why Colab is first:
  you can download things you are entitled to, inside the session.

Paid tiers, listed only so Jay can decide — NOT purchased here:
- Colab Pro, about $10/month in the guides: 24-hour sessions,
  priority T4 / P100, about 25-32 GB RAM.
- Colab Pro+, about $50/month: V100 / A100 (40 GB), about
  52 GB RAM, background execution.
- Do NOT buy these unless Jay says so, in chat, by name.

What actually works on Colab:
- Headless checks: YES, this is the honest first test.
  `nvidia-smi`, RAM / disk checks, engine version check,
  `UnrealEditor-Cmd` commandlets, cooking a small project,
  `-nullrhi` (no GPU, no rendering) and `-RenderOffscreen`
  (GPU rendering, needs Vulkan) — in that order, smallest first.
- Full GUI Editor: HACKY, not clean. Community Colab RDP /
  noVNC / cloudflared-tunnel setups exist, but they are a hack:
  lag, mouse / viewport problems in Unreal over VNC are well
  documented (TigerVNC propagates keys better than some clients,
  but orbiting / dragging in the viewport is still flaky over
  remote desktop), session timeouts kill the desktop, and
  running a full desktop long-term is not what Colab is sold for.
  Do not rely on Colab VNC as "the Editor". Use it only as a
  short look-see, if at all, and never with a default root /
  no-password login, and never on a public tunnel.

## 2. Kaggle Notebooks — free tier (try this second)

What Kaggle actually is, from Kaggle's own docs as reported
in 2026 guides:

- GPU quota: up to 30 GPU hours per week, resets weekly,
  "sometimes higher depending on demand". This is a visible
  quota you can plan around, unlike Colab's unpublished quota.
- GPU choice: one Tesla P100 (16 GB) OR two Tesla T4s
  (2 x 16 GB). Note: Unreal rendering uses one GPU — two T4s
  do NOT give you 32 GB of rendering VRAM for the Editor.
- System RAM: about 29-30 GB on GPU notebooks, 4 CPU cores.
  This is much closer to Unreal's 32 GB recommended than
  Colab free's 12 GB, and is Kaggle's main advantage here.
- Disk: 20 GB auto-saved in `/kaggle/working`. That is NOT
  enough for a full Unreal engine either. Persistence is via
  Kaggle Datasets (attach as inputs), not via a live disk.
- Session: up to 12 hours execution for CPU / GPU notebooks
  (some guides say 9 hours for committed runs), 9 hours for TPU.
- "Save & Run All" keeps running with the browser closed —
  better than Colab for a long headless job.
- Phone verification gates BOTH GPU access and notebook
  internet access. Until the account is verified, a notebook
  may silently boot CPU-only and fail downloads.
- Internet: a per-notebook setting. ON in a normal editor
  notebook (after phone verification). OFF in some competition
  / submission runs. For our job, Jay must set Internet: ON,
  or the Epic download cannot happen inside the notebook.
- No root, no SSH, no desktop / VNC. Kaggle is a managed
  notebook kernel. GUI Editor is NOT a Kaggle route.

What actually works on Kaggle:
- Headless checks and headless builds: YES, and with better
  RAM than Colab free, this is the better headless candidate.
- GUI Editor: NO. Do not plan a Kaggle VNC Editor.

Kaggle's catch for Unreal: to use it, the engine zip would
have to be attached as a Kaggle Dataset, or downloaded inside
an Internet-ON notebook after Jay's Epic sign-in — and then
re-attached / re-downloaded each week, because 20 GB of
working output will not hold a full engine + Lyra + cache.
Plan for that, do not pretend Kaggle persists the engine.

## 3. Other free / cheap GPU routes (only if genuinely free)

- Lightning AI, free plan: reported 15-30 credits/month,
  roughly 22-80 T4 hours depending on the guide, a real
  terminal / IDE-like Studio, persistent storage, but Studios
  restart about every 4 hours on free, and credits expire.
  This is the most promising *persistent Linux terminal*
  candidate, after Colab / Kaggle. Card requirement at signup
  must be verified live before relying on it. Do NOT sign
  Jay up.
- Paperspace Gradient, free tier: reported M4000 (8 GB VRAM),
  5 GB storage, 6-hour sessions, public projects in some
  reports. NOT suitable for UE5 Lyra: 8 GB VRAM is the bare
  minimum, the card is old (2015-era), and 5 GB storage is
  far too small. Skip Paperspace free for Lyra.
- Modal, Hugging Face ZeroGPU, SageMaker Studio Lab:
  small free credits / minutes, or closed to new signups
  (SageMaker Studio Lab closed to new signups July 2026 in
  one guide). Not Lyra Editor routes. Do not plan on them.
- Paid GPU rentals (Vast.ai, RunPod, Lambda, Paperspace Pro,
  etc.): real persistent GPU VMs, but paid, hourly. NOT
  started here. Jay decides, by name, if he wants one.

## 4. Recommended order (free only)

1. Colab free — first headless test. Easiest Drive mount,
   internet on, fastest to try.
2. Kaggle — second headless test, better RAM, if Colab
   OOMs or throttles.
3. Lightning AI free — third, if Jay wants a persistent
   terminal / Studio to keep trying in.
4. Jay's own PC, or a paid cloud PC with GPU + 32 GB+ RAM —
   the ONLY clean route for full GUI Lyra editing today.
   Jay decides, by name. Not purchased here.

## 5. Step-by-step Colab notebook plan Jay runs himself

Muse cannot run Jay's Colab for him, and cannot sign in as
him. Jay runs the notebook, pastes the log output back here,
Muse reads it and tells him what it means. That is the loop.

### Jay does — sign-ins and clicks, in order

1. In his own browser, sign in to Google with his own account
   (the one he wants Colab / Drive on). Open
   colab.research.google.com, New notebook.
2. Runtime -> Change runtime type -> Hardware accelerator: GPU.
   Do NOT pick TPU for Unreal. If it offers CPU-only, stop,
   wait / try off-peak, and tell Muse — do not keep retrying
   in a loop that burns quota.
3. Mount Drive, in a cell, with the normal Colab Drive mount
   prompt. Approve it himself, in his browser. Muse never
   sees his Google password or token. Do NOT paste any token
   into chat or into a shared notebook.
4. Separately, in his own browser, sign in to Epic Games
   himself, go to https://www.unrealengine.com/en-US/linux
   and download the Linux Unreal Engine zip he is entitled
   to. Upload that zip himself to a private Drive folder,
   for example `Drive/UnrealEngine-Linux/` — do NOT share
   that folder publicly, do NOT put Lyra Content or model
   files in a public folder.
   - If Epic shows a different version than 5.8, stop and
     tell Muse the exact version shown. Do NOT download a
     different version and hope it matches Lyra.
   - Do NOT download any engine zip from a third-party /
     pirated mirror. If Epic will not show a download, that
     is the blocker, and Muse reports it as such.
5. Back in Colab, run the cells below, in order, one at a
   time. After each cell, save the output. If a cell fails,
   stop, paste the last lines of output back to Muse, and
   do not keep pushing the same failing command.

### Notebook cells — what to run, in order

Cell 0 — prove the GPU and the machine (do this first, every time):
```
!nvidia-smi
!free -h
!df -h
!uname -a
!ls /content/drive/MyDrive/UnrealEngine-Linux/ 2>&1 | head -20
```
Pass mark: a real NVIDIA GPU line (T4 or similar), RAM
around 12 GB on Colab free, disk around 100 GB, and the
engine zip listed in Drive. If there is no GPU, stop.

Cell 1 — extract, only if Cell 0 passed and the zip is in Drive:
```
# Copy the zip from Drive to ephemeral disk, then unzip.
# Replace FILENAME with the exact zip name Jay downloaded.
# This takes a long time. Do not close the tab.
!cp "/content/drive/MyDrive/UnrealEngine-Linux/FILENAME.zip" /content/
!unzip -q /content/FILENAME.zip -d /content/UnrealEngine
!ls /content/UnrealEngine/Engine/Binaries/Linux/ | head -30
```
Pass mark: `UnrealEditor` (and `UnrealEditor-Cmd` where
present) listed under `Engine/Binaries/Linux/`. If extraction
runs out of disk, stop — that is a real limit, not a bug to
work around by deleting system files.

Cell 2 — headless version check (first Unreal test, no project):
```
!/content/UnrealEngine/Engine/Binaries/Linux/UnrealEditor --version 2>&1 | head -50
```
Or, if `--version` is not accepted on that build, the
equivalent headless check Muse will confirm from the log:
```
!/content/UnrealEngine/Engine/Binaries/Linux/UnrealEditor-Cmd -help 2>&1 | head -50
```
Pass mark: a version string / help output, exit code 0,
no OOM kill. Save the full log to Drive:
```
!cp -r /content/logs /content/drive/MyDrive/UnrealEngine-Linux/logs/ 2>/dev/null || echo "no logs folder yet"
```
If this OOMs (exit 137, "Killed", out-of-memory), stop.
That proves Colab free RAM is not enough for even a
version check, and the next step is Kaggle, not retrying
the same cell.

Cell 3 — headless project check, skeleton only (do NOT claim
this is Lyra):
```
# Copy ONLY the skeleton .uproject Jay already has, not a
# real Lyra Content folder, into the session, then try a
# headless, no-rendering check first:
!/content/UnrealEngine/Engine/Binaries/Linux/UnrealEditor-Cmd /content/Lyra.uproject -nullrhi -run=... 2>&1 | tail -100
```
Note: the exact commandlet after `-run=` depends on the
engine build and must be confirmed from the Cell 2 help
output. Do NOT invent a commandlet name. If Muse has not
confirmed it from Jay's log, Jay should paste the help
output first and wait for the confirmed command.
Pass mark: the project loads headlessly without OOM, and
the log shows the project name and engine association.
This does NOT prove Lyra 5.8 works — it proves the engine
can load a skeleton project headlessly on this GPU machine.

Cell 4 — only after Cells 0-3 pass: try a real Lyra project.
This needs, in order: (a) a real 5.8 Lyra project from Fab /
Launcher, or (b) Jay's 5.3 Lyra fork converted in a 5.8
Editor. Neither exists on this VM yet. Do NOT try to
convert Lyra by editing the .uproject version number by
hand and calling it done — that is a skeleton trick, not
a conversion. If Jay gets a real 5.8 Lyra project, upload
that project folder himself to Drive, and Muse will give
him the exact headless cook / build command for it, in
this order: `-nullrhi` check, then `-RenderOffscreen`
(Vulkan GPU render) check, then GUI only on a machine
that can actually run a GUI.

### What Muse does

- Reads Jay's pasted logs, tells him in plain words what
  passed / failed, and what the next cell is.
- Gives him the confirmed commandlet / cook command only
  after seeing his engine's help output — no guessing.
- Keeps the Chimera job going in parallel: PWA labs, models,
  menus, physics, and the permanent checklist, which do NOT
  wait on the Editor.
- Does NOT sign in to Google, Epic, Colab, or Kaggle as Jay.
- Does NOT pay for Colab Pro / Pro+, Kaggle, Lightning,
  Paperspace, or any cloud PC, unless Jay says so by name.
- Does NOT bypass Colab / Kaggle session, quota, internet,
  or phone-verification limits, and does NOT use a
  keep-alive / anti-idle trick to fake a longer session.
- Does NOT put engine zips, Lyra Content, or model files
  in a public repo or a public Drive folder.

### What will be tested first

1. Headless version check — not GUI. This is the cheapest,
   fastest proof the engine runs at all on that GPU machine.
2. Headless skeleton project load with `-nullrhi` — proves
   a project can load without a display.
3. Headless GPU render with `-RenderOffscreen` — proves
   Vulkan + the T4 actually render, still without a GUI.
4. GUI Editor — LAST, and only on a machine that passes
   1-3 AND has enough RAM and a persistent display. On
   Colab free, GUI is a short look-see via VNC at best, not
   the working method. On Kaggle, GUI is not a route at all.

### Blocks that remain, even if Colab / Kaggle work

- Epic sign-in: Jay must do it himself. No way around it
  for a legitimate Linux engine download.
- RAM: Colab free 12 GB vs 32 GB recommended. Kaggle
  ~30 GB is closer, but still not a guarantee for full Lyra
  shader compilation, which is the heaviest step.
- Persistence: neither Colab free nor Kaggle persists a
  full engine install. Expect re-download / re-extract
  each session, and budget quota accordingly.
- Lyra 5.8: a fresh 5.8 Lyra still has to come from Fab /
  Launcher, which has no native Linux Launcher. On Linux,
  that step is also gated by Epic sign-in, and may need
  Jay's own PC or a cloud PC to obtain cleanly.
- GUI editing: the only clean GUI route today is Jay's
  own PC (16-32 GB RAM, real GPU) or a paid cloud PC
  (32 GB+ RAM, 8 GB+ VRAM GPU, 250 GB+ disk), Jay's
  decision, not purchased here.
- Private only: engine, Lyra Content, and Chimera models
  stay in Jay's private Drive / private repo. Nothing
  from this plan goes to a public repo or a public folder.

## Sources checked for this plan (2026 guides, re-check live)

- Colab free: T4 16 GB VRAM, ~12 GB RAM, ~100 GB ephemeral
  disk, 12-hour max session, ~90-minute idle disconnect,
  GPU not guaranteed, Drive mount for persistence.
- Kaggle: 30 GPU hours/week, P100 (16 GB) or 2x T4,
  ~29-30 GB RAM, 20 GB saved working disk, 12-hour sessions,
  phone verification gates GPU + internet, Internet is a
  per-notebook setting.
- Unreal Linux: binary builds via Epic's Linux page (gated),
  or source build via Epic's GitHub (Setup.sh,
  GenerateProjectFiles.sh, make, modified clang, do not
  run as root). Headless modes: commandlet, `-nullrhi`
  (no GPU, no rendering), `-RenderOffscreen` (GPU rendering,
  needs Vulkan). GUI over VNC / Remote Desktop is known
  to work but with mouse / viewport lag and issues.
- Unreal requirements: 32 GB RAM recommended, 8 GB+ VRAM
  recommended, Vulkan on Linux, quad-core 2.5 GHz+.

## Next step for Jay (one line)

Sign in to Google, open a Colab GPU notebook, run Cell 0
above, and paste the `nvidia-smi` + `free -h` output back
here. Everything after that follows from that one log.
