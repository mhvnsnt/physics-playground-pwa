# Unreal Editor on Linux — attempt report (2026-11-02, Jay's Lyra)

## Jay was right
Unreal Editor DOES run natively on Linux. The old "Windows/macOS only" claim was wrong and is withdrawn.
Real routes: pre-compiled Linux zip from Epic, or a source build from Epic's GitHub.
Launch, once installed: `Engine/Binaries/Linux/UnrealEditor`

## What I actually tried
1. Verified VM specs with real commands (see below).
2. Checked Epic's Linux page via text fetch: https://www.unrealengine.com/en-US/linux
   Result: "Epic Account Required — The page you are trying to reach requires an Epic account."
   No download link, no zip URL, no version list was visible without signing in.
3. Checked for an existing Editor on this VM: none found. No `~/.config/Epic`, no UnrealEditor binary.
4. Did NOT download a pirated build, did NOT bypass Epic sign-in, did NOT use any credential from chat.
5. Did NOT attempt a source compile — that needs 32 GB+ RAM (see blockers). No launch was attempted because there is no binary to launch. I am NOT claiming the Editor is running.

## Verified VM specs (2026-11-02)
- OS: Ubuntu 24.04.5 LTS, kernel 7.0.0-39-generic, glibc 2.39 (meets the 2.35+ note)
- CPU: 4 vCPUs, AMD EPYC 9D25
- RAM: 7.7 GB total, ~5.3–5.6 GB available at check time, 0 swap, swappiness 60
- Disk: /home/hatch 144 GB free (150 GB volume, 4% used) — disk is NOT the blocker
- GPU: NONE. No /dev/kvm, no lspci GPU entry, no nvidia-smi, no vulkaninfo, no Vulkan ICDs. Mesa libGL exists (software rendering only). Xvfb is installed, but that gives a fake display, not a GPU.
- Tools: gcc + make + git present; clang, Wine, QEMU NOT installed. (Note: Epic's own toolchain uses its own modified clang via Setup.sh, so system clang alone would not be enough for a source build anyway.)
- Lyra skeleton on disk: ~/workspace/lyra-5.8-skeleton/Lyra.uproject, EngineAssociation "5.8", labelled "SKELETON ONLY — NOT a converted Lyra project. Real conversion must run in a UE 5.8 Editor." — so there is no real Lyra project on this VM to open yet.

## Blockers, in order
1. **Epic sign-in gate (first blocker).** The pre-compiled Linux download requires an Epic account sign-in. Jay must sign in to Epic himself (in a browser task) and download the Linux zip, or authorise that download. No legitimate zip URL is publicly exposed.
2. **RAM (hard blocker for actually running it).** Published guidance: 16 GB minimum, 32 GB recommended (32–64 GB for source builds). This VM has 7.7 GB total and 0 swap. The Editor is known to OOM / crash during shader compilation on low-RAM machines. A pre-compiled binary might *start*, but opening a full Lyra project with shader compilation on 7.7 GB, no swap, no GPU is very likely to OOM (exit 137-style) or hang — the same OOM pattern seen earlier on this VM.
3. **GPU (hard blocker for usable editing).** No dedicated GPU, no Vulkan device. Editor needs a Vulkan 1.2+ GPU (4 GB VRAM minimum, 8 GB+ recommended). Software rendering will not give a usable Lyra editing experience.
4. **Lyra version mismatch.** Jay's fork mhvnsnt/Lyra is UE 5.3 with real Content/; his mhvnsnt/UnrealEngine fork has Samples/Games/Lyra/Lyra.uproject but NO Content/. The 5.3 → 5.8 upgrade still needs a real 5.8 Editor and a fresh 5.8 Lyra (from Fab/Launcher), which on Linux has no native Launcher — Fab access on Linux is via the same Epic Linux page / third-party managers, also gated.

## What Jay needs to do next (real routes, in order)
A. **Fastest real route: Jay's own PC.** If Jay has a Windows/Mac PC with 16–32 GB RAM and a real GPU, open mhvnsnt/Lyra there in the Epic Launcher / UE 5.8 Editor. That is the only route where "open Lyra in the Editor now" is actually possible today.
B. **Cloud Windows PC with GPU/RAM** (needs Jay's separate approval, not paid yet): a cloud PC with at least 32 GB RAM, 8+ cores, a dedicated GPU with 8 GB+ VRAM, 250 GB+ NVMe — then install UE 5.8 + Lyra from Fab/Launcher there.
C. **Cloud Linux VM with GPU/RAM** (alternative to B, still needs Jay's approval): same specs as B, on Linux, then Jay signs in to Epic, downloads the Linux pre-compiled zip, extracts it, and runs `Engine/Binaries/Linux/UnrealEditor`. Even then, Lyra 5.8 from Fab still needs to be obtained — Linux has no native Epic Launcher.
D. **Do NOT do on this VM:** do not start a source compile here (32 GB+ needed, would OOM, 4–8 hours even on a good machine), do not download a pirated / third-party UE zip, do not use any pasted Epic/Sketchfab credential.

## Bottom line for Jay (plain words)
Jay, you were right — Unreal Editor does work on Linux, I was wrong to say Windows/Mac only. I tried: this Linux machine is the right *kind* of machine (Ubuntu, new enough glibc), but it is too small and it has no graphics card, and Epic will not even show the Linux download until you sign in to your Epic account. So I could not honestly get the Editor open here. The real way to open Lyra in the Editor is on a bigger machine with a graphics card — your own PC if you have one, or a cloud PC — and the first step there is you signing in to Epic and getting the 5.8 Lyra. Nothing was pushed to any public repo, and no Lyra Content was copied into the phone app.
