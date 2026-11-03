# Linux fix for Windows-only apps — Aura AI and Daz Studio
## For Jay, on mobile only, no Windows machine

**Plain version first:** you do NOT need a Windows PC in your house to get real Windows work done. You need one of two things: (1) a Windows computer *in the cloud* that you rent and open from your phone, or (2) skip the Windows app entirely and do the same job with a Linux-native tool. The cloud route is the only one that gives you the *real* Aura and the *real* Daz Studio. The Linux-native route is free and works here, but it does NOT give you Aura's editor plugin, and it only gives you Daz *content* in Blender, not Daz Studio itself.

**Nothing was downloaded or installed in this check.** No Aura installer, no Daz installer, no pirated Windows, no sign-in bypass. This is a research + VM check only.

---

## 0. This VM, measured — not guessed

Checked 2026-11-02 on this Linux VM:

- OS: Ubuntu 24.04.5 LTS (Noble), kernel Linux 7.0.0-39-generic, x86_64
- RAM: **7.7 GB total, 6.6 GB used, only ~1.1–1.2 GB available, 0 B swap**
- CPU: **4 vCPUs**, AMD EPYC 9D25, 1 socket, 4 cores, 1 thread/core
- CPU virtualisation flags: **no vmx/svm flag in the guest cpuinfo**
- Disk: **146 GB free** of 150 GB on /home/hatch — disk is fine, RAM is not
- GPU: **none detected** — no lspci GPU info, no glxinfo renderer
- Wine: **not installed** — apt candidate wine 9.0~repack-4build3 exists in Ubuntu noble/universe
- QEMU/KVM: **not installed** — apt candidate qemu-system-x86 1:8.2.2 exists; **/dev/kvm does NOT exist, no kvm module listed**
- Bottles, Lutris, VirtualBox: **none installed**

Why that matters, in plain words: this VM can run Blender, a web lab, and headless tools. It cannot comfortably run a second full Windows computer *inside* itself, and it cannot run a 3D editor that needs a real graphics card. Any fix that says "just run Windows here" has to get past RAM (7.7 GB, ~1.1 GB free), no GPU, and no KVM — that is the blocker for options 2 and 3 below.

---

## 1. Aura AI 1.2.4 — why there is no Linux installer

Official Aura docs (tryaura.dev/documentation/quick-start, checked 2026-11-02):

- Install options are only: **Unreal Engine - Windows, Unreal Engine - Windows (Fab), or Unreal Engine - macOS**. Unity options are likewise Windows `.exe` or macOS `.dmg` only.
- **Platform support: on Windows, Aura supports UE 5.4–5.8. On macOS (Apple Silicon), Aura supports UE 5.7 and 5.8 only.**
- Aura is installed as a **plugin at the engine level** — e.g. install for UE 5.6, it works in any 5.6 project; upgrade to 5.7 and you must run the installer for 5.7 too.
- **The publicly available version of Aura is NOT compatible with source builds of Unreal Engine.** Source-build compatibility is Enterprise only. That matters here: the only Linux Unreal route that would otherwise work (a source build from the Epic fork) is exactly the route public Aura does NOT support.
- Jay's account, from earlier sign-in: signed in as fmmg.mars@gmail.com via Google, Free Plan expiring Nov 16 (re-check before relying on it), Aura 1.2.4 for Unreal–Windows, installer NOT downloaded, no Unreal project changed, no Aura work shown yet.

So "no Linux installer" is not an oversight to work around with a download link — it is the vendor's supported-platform list, and the plugin hooks into a Windows/macOS editor build.

### Ranked Aura fixes, industry-standard order

#### Rank 1 — Cloud Windows PC + remote desktop from your phone (RECOMMENDED, only real-Aura route)
- **What:** rent a dedicated Windows computer in the cloud (Microsoft Windows 365 Cloud PC, or Azure Virtual Desktop, or a comparable desktop-as-a-service such as V2 Cloud / Citrix DaaS / Nutanix Frame). You open it from your Android phone with a remote-desktop / browser client. The cloud PC runs Windows, Unreal 5.8, and Aura 1.2.4 for real. No physical PC, no Windows licence to buy separately for Windows 365 (it is included in the subscription — check the tier at checkout).
- **Why it ranks first:** it is the vendor-supported path, it needs no RAM/GPU from this VM, it works from a phone, and it is the same pattern studios use for remote artists.
- **Feasibility here:** YES, as a service — it does not run on this VM at all, so the 7.7 GB / no-GPU limits do not apply. You still need a decent phone internet connection for remote desktop, and Unreal Editor in the cloud will feel slower than local, especially without a GPU tier.
- **Cost (check at checkout, do not pay on a stale listing):** third-party comparisons in 2026 put Windows 365 at roughly $25–$28/user/month for low tiers, up to $765 for high GPU tiers; Azure Virtual Desktop is pay-as-you-go for compute + storage, not a flat fee; V2 Cloud was listed around $40/month in one comparison. A GPU tier for Unreal Editor will be at the expensive end — a CPU-only tier will run the editor, but slowly, and will not render well.
- **Needs from Jay:** (1) a Microsoft account + payment method for the cloud PC subscription (Jay's decision, separate approval before any purchase), (2) pick a tier — CPU-only to start, GPU tier only if Editor rendering is too slow, (3) Aura sign-in (already have: Google sign-in, fmmg.mars@gmail.com — re-check plan expiry Nov 16), (4) Unreal 5.8 install inside the cloud PC + Lyra claim in Epic/Fab if not already in the library, (5) Aura 1.2.4 installer for Unreal–Windows, run inside the cloud PC for UE 5.8.
- **Exact next steps:** 1) Jay picks Windows 365 Business (simplest, no Azure/Intune setup) vs Azure Virtual Desktop (cheaper if managed, needs Azure setup). 2) Create the Cloud PC, connect from the phone. 3) Inside it: install Epic Launcher → Unreal 5.8 → claim Lyra Starter Game for 5.8 → download Aura 1.2.4 (Unreal–Windows) → run installer for 5.8 → open the Lyra 5.8 project → first Aura task. 4) Muse then works *through* that cloud PC's Unreal/Aura output, not by installing Aura here.

#### Rank 2 — Aura Autopilot, open-source (NOT a replacement for Aura main)
- **What:** Aura Autopilot (github.com/ramenvr/autopilot, Apache-2.0, launched 30 Oct 2026) is Ramen's open-source *game playtester*: an editor plugin + local agent service that plays a game with real inputs and writes a test report. It works with an Aura plan, your own API keys, or Claude Code / Codex. It is a *feature inside* Aura 1.0, and also a standalone open-source project.
- **Why it is NOT a replacement:** Autopilot tests a game that already exists. Aura main *builds* things in the editor — code, Blueprints, assets, refactors, with a docked/headless/IDE agent. Autopilot does not give you Aura's build agent, its engine-level plugin, or its Unreal/Unity project editing. Calling it "Aura for Linux" would be wrong.
- **Platform truth:** Autopilot's own install guide says it needs a Windows or macOS computer for the editor plugin (Unreal 5.4–5.8, Unity 6, Godot 4.7+). One review notes bubblewrap on Linux for running model-written code in a sandbox — that is a sandbox detail for code execution, NOT a Linux editor/plugin installer. So Autopilot does not solve the Linux-Editor problem either, unless the game being tested is Godot (see Rank 4).
- **Feasibility here:** PARTIAL, for Godot only — see Rank 4. For Unreal, it still needs a Windows/macOS editor, same as Aura main.
- **Warning, from a 2026-11-01 review:** run sharing is ON by default and sends recordings, screenshots, agent traces and, for MCP runs, the user's agent conversation to app.tryaura.dev (redacted first). Turn sharing OFF before pointing it at an unreleased game. It also needs a TypeSafe Jev key or an Aura account, plus a model provider key/plan.
- **Needs from Jay:** a decision to use Autopilot *as a playtester* (not as Aura), sharing turned off, and — for Unreal — still a Windows/macOS editor (Rank 1).

#### Rank 3 — Wine / Bottles / Proton for the Aura .exe (TRY, but expect failure — NOT recommended as the plan)
- **What:** Wine is a compatibility layer (not an emulator, not a VM) that lets some Windows programs run on Linux. Bottles is a friendly Wine manager. Proton is Valve's Wine fork for games. The industry-standard test is: install Wine, create a fresh prefix, run the installer, see if the app launches.
- **Why it is ranked low for Aura:** Aura is not a simple standalone .exe — it is an *engine-level Unreal plugin* that hooks into a Windows/macOS Unreal Editor build. There is no Windows Unreal Editor running under Wine here to hook into, and no public report found in this check of Aura 1.2.4 running under Wine. Even if the installer launched, the plugin would have no supported editor to attach to.
- **Feasibility here:** LOW. Wine is not installed (apt candidate 9.0 exists, installable), disk is fine, but RAM is ~1.1 GB free and there is no GPU — and the missing piece is not Wine, it is a supported Windows Unreal Editor. Do not spend days on this route before Rank 1.
- **Needs from Jay:** nothing except permission to *test* Wine install + Aura installer launch (no purchase, no sign-in bypass). If the installer does not launch or the plugin has no editor, stop and go to Rank 1 — do not keep forcing it.
- **Exact test steps (only if Jay wants this tried):** `sudo apt install wine` → `wine --version` → fresh prefix `WINEPREFIX=~/wine-aura winecfg` → run Aura 1.2.4 .exe in that prefix → report: installer launched? plugin listed? editor detected? If any answer is no, the test fails and Rank 1 is the route.

#### Rank 4 — Windows VM on this VM via QEMU/KVM/VirtualBox (BLOCKED on this VM — do NOT attempt as the plan)
- **What:** run a full Windows virtual machine inside this Linux VM, then run Unreal + Aura inside that Windows VM.
- **Why it is blocked here:** (1) /dev/kvm does not exist and no kvm module is listed, and the guest cpuinfo shows no vmx/svm flag — so hardware virtualisation is not exposed to this VM, and QEMU would fall back to slow software emulation. (2) RAM: 7.7 GB total, ~1.1 GB free, 0 swap — a Windows VM + Unreal Editor needs at least 8–16 GB *for the guest alone*, before the host. (3) No GPU — Unreal Editor in a VM without GPU passthrough (which this VM cannot offer) will be unusable for real editing. (4) Windows licence: a VM needs a legitimate Windows licence — no pirated Windows, ever.
- **Feasibility here:** NO, not on this VM as configured. It would only become feasible on a different host with KVM exposed, 16+ GB RAM free, and a GPU.
- **Needs from Jay:** a different host, or Rank 1 instead. Do not buy a Windows licence for this VM.

#### Rank 5 — Keep doing Unreal work here without Aura, Aura only in the cloud (the honest split)
- **What:** this VM keeps doing what it already does well — Blender 5.2, PWA lab, docs, bone maps, retarget data, Godot, glTF, tests — and Aura work happens only in the Rank 1 cloud PC, when it exists. Muse does NOT pretend Aura ran here.
- **Feasibility here:** YES, today, no new install needed.
- **Needs from Jay:** accept that split until Rank 1 exists, or pick Rank 1.

---

## 2. Daz Studio — same workarounds, plus a Linux-native route that actually works

Official position: **Daz Studio is free, proprietary software for Windows and macOS only. There is no Linux build.** Forum reports have Daz Studio 4.x running under Lutris-managed Wine, with DIM installing content in the same prefix, and Iray GPU rendering working for *some* users on nvidia-libs with wine-staging 10.9/10.14. Daz Studio 6 did NOT run under Lutris/Wine as of the 2025 reports found. That is "unsupported Wine", not a supported Linux version.

Jay's Daz state, from earlier: daz3d.com/get_studio shows only email + password, **no Google sign-in button**. A saved login for fmmg.mars@gmail.com was submitted and Daz rejected it ("Login failed"). Google login is NOT a Daz login. Account NOT created, no installer downloaded, nothing bought. Verified free without sign-in: Genesis 8 Starter Essentials (SKU 42071) and Genesis 9 Starter Essentials (SKU 86958). Jay still needs to either enter the correct Daz login in Secure Vault (never in chat) or confirm registering a new Daz account.

### Ranked Daz fixes

#### Rank 1 — Diffeomorphic in Blender, no Daz Studio at all (RECOMMENDED, Linux-native, free)
- **What:** Diffeomorphic (free, GPL-2.0+, Blender 4.2+) imports Daz Genesis figures directly from a Daz content library into Blender. A third-party pipeline measured on Linux in Sept 2026: Genesis 9 Starter Essentials (SKU 86958), downloaded by hand in a browser, installed as a library folder, then a headless Blender script imported it in under 6 seconds (body 25,182 verts, 138 bones, 1,114 morphs), with FACS controllers, morph sets, character presets, clothing/hair merged into the figure's rig, and a pose preset — all without opening Daz Studio, rendering through Blender's EEVEE on CPU.
- **Can Daz content be used in Blender without running Daz Studio at all? YES, with two limits:** (1) you still need the Daz *content files* themselves — the `.dsf`/`.duf` library — which come from Daz Install Manager or a manual download, and you must legally own / have claimed that content (Genesis 8/9 Starter Essentials are free with Studio download / Daz Base membership). Diffeomorphic does NOT give you Daz content for free, and it does NOT bypass Daz's store. (2) The *preferred* Diffeomorphic workflow is to export a `.dbz` from Daz Studio first, to bake morphs — but the same docs note you can also load a figure from the Daz library without opening Daz Studio, using the "morphed fitting" option. So: content first (legal download), then Blender import — Daz Studio is optional for base figures, required only if you need a `.dbz` bake or Daz-only features (dForce, Iray, Daz-only morph baking).
- **What it does NOT give you:** Daz Studio itself, its store/installer UI, dForce simulation, Iray rendering, or the official Daz-to-Unreal Bridge (that bridge runs inside Daz Studio, so it is Windows/macOS only too). For this project, Blender + Diffeomorphic + Rigify + Wiggle 2 is the working lane, and Daz-to-Unreal is a later, cloud-PC step if needed.
- **Licence note, plainly:** a distributed game needs a Daz Interactive Licence per product; a private, non-distributed test does not clear publishing. Renders may ship; the 3D data needs an Interactive Licence. Check the per-product licence at download, do not assume Starter Essentials = game licence.
- **Feasibility here:** YES. Blender 5.2 is already verified on this VM. Diffeomorphic itself is NOT yet installed here — that is the next install step, not a blocker.
- **Needs from Jay:** (1) Daz account decision — correct Daz login via Secure Vault, or confirm registering a new Daz account (the earlier fmmg.mars@gmail.com login was rejected by Daz, and Google sign-in is not a Daz sign-in). (2) Claim/download Genesis 8 Starter Essentials (start with 8/8.1 — biggest library, most SmutBase Genesis models are G8) and/or Genesis 9 Starter Essentials, by hand in a browser, into a local library folder. (3) Permission to install Diffeomorphic in Blender here (free, GPL).
- **Exact next steps:** 1) Jay resolves the Daz account. 2) Download Genesis 8 Starter Essentials + Diffeomorphic add-on. 3) Install Diffeomorphic in Blender 5.2, point it at the local Daz library folder. 4) Headless test: import Genesis 8 base, count verts/bones/morphs, export GLB + FBX, apply Rigify + Wiggle 2 recipe, measure one jiggle chain. 5) Only then call the Daz lane "wired" — not before.

#### Rank 2 — Cloud Windows PC (same Rank 1 as Aura — real Daz Studio)
- Same cloud PC as Aura Rank 1 can also run real Daz Studio + Daz Install Manager + official Daz-to-Unreal Bridge. If Jay already rents a cloud PC for Aura, Daz Studio rides on the same machine at no extra licence cost (Daz Studio app itself is free; content is per-product).
- Feasibility: YES, as a service, same cost/connection caveats as Aura Rank 1.
- Needs from Jay: same cloud PC decision + Daz account decision as above.

#### Rank 3 — Wine / Lutris for Daz Studio 4.x (TRY, unsupported, Daz 6 likely fails)
- Forum reports: Daz Studio 4.x under Lutris-managed Wine, DIM in the same prefix, Iray for some nvidia users. Daz Studio 6 did not run under Lutris/Wine in 2025 reports. This VM has no GPU, so Iray GPU rendering would not work here even if the app launched; CPU rendering (3Delight) is the fallback.
- Feasibility here: LOW-MEDIUM for 4.x UI, LOW for 6, and no GPU rendering. Try only after Rank 1 (Diffeomorphic) is working, or if Jay specifically needs a Daz Studio feature Diffeomorphic cannot do.
- Needs from Jay: permission to test Wine + Daz Studio 4.x install, Daz account for DIM/content.

#### Rank 4 — Windows VM on this VM (BLOCKED, same as Aura Rank 4)
- Same blockers: no /dev/kvm, no vmx/svm, 7.7 GB RAM (~1.1 GB free), no GPU, plus a legitimate Windows licence needed. Do NOT attempt as the plan.

---

## 3. "Delilah and Aura" — Delilah is UNIDENTIFIED, do not assume

Jay said "Delilah and Aura install". **No Delilah install is on record in MEMORY.md or in the workspace** — a grep for "delilah" (case-insensitive) over ~/workspace/*.md and ~/MEMORY.md returned no hits in this check.

Two most likely readings, **without assuming one**:

1. **Daz Studio, misheard / mistyped as "Delilah".** This fits the sentence: "Delilah and Aura" are the two Windows-only installs Jay wants on Linux, and Daz Studio is the other Windows-only app already in progress (Daz account, Genesis, Diffeomorphic). If this is the reading, the fix is Section 2 above — Diffeomorphic first, cloud PC second.
2. **A model / tool actually named Delilah.** For example, a character, a SmutBase project, a Blender add-on, or another app named Delilah that Jay has mentioned elsewhere but is not in the saved record. If this is the reading, Muse needs one identifier from Jay — a link, a project name, or what Delilah *is* (model? app? tool?) — before any install can be attempted, because there is no Delilah file, link, or licence on record to install from.

**What Jay needs to answer (one line):** is "Delilah" Daz Studio, or something else named Delilah — and if something else, what is it / link it? Do NOT install anything called Delilah until that is answered.

---

## 4. Ranked fix list, all together

| Rank | Fix | Gives you | Feasible here? | Needs from Jay |
|---|---|---|---|---|
| 1A | Cloud Windows PC (Windows 365 / AVD) + remote desktop from phone | Real Aura 1.2.4 + real Unreal 5.8 + real Daz Studio | Yes, as a service | Cloud subscription decision + payment (separate approval), Aura sign-in re-check, Epic/Fab Lyra claim, Daz account |
| 1B | Diffeomorphic in Blender, no Daz Studio | Genesis 8/9 in Blender, Rigify, Wiggle 2, FBX/GLB out | Yes, on this VM | Daz account decision, Genesis Starter Essentials download, permission to install Diffeomorphic |
| 2 | Aura Autopilot open-source | Playtesting only, NOT Aura's build agent | Partial (Godot only here; Unreal still needs Win/Mac editor) | Decision to use it as a tester, sharing OFF, model/API key |
| 3 | Wine / Bottles test | Maybe a Windows .exe launches | Low for Aura, low-medium for Daz 4.x, no GPU | Permission to test only; stop if installer/editor does not work |
| 4 | Windows VM on this VM | Full Windows inside Linux | NO — no KVM, no vmx/svm, 7.7 GB RAM, no GPU | Different host, or Rank 1 instead |
| 5 | Split work (no Aura here, Blender/PWA here) | Everything except Aura/Daz Studio | Yes, today | Accept the split until Rank 1 exists |

---

## 5. What still needs Jay, in order

1. **Delilah = Daz, or something else?** One-line answer, or a link, before any Delilah install.
2. **Cloud PC decision:** Windows 365 Business vs Azure Virtual Desktop, tier (CPU-only to start), and separate purchase approval — no purchase made in this check.
3. **Daz account:** correct Daz login via Secure Vault, or confirm registering a new Daz account. Never a password in chat. The earlier Google login does not work for Daz.
4. **Aura sign-in re-check:** Free Plan expiring Nov 16 — confirm it is still valid before relying on it in a cloud PC.
5. **Genesis download:** Genesis 8 Starter Essentials first (SKU 42071), Genesis 9 (SKU 86958) second, by hand in a browser, into a local library folder — then Diffeomorphic can be installed and tested here.
6. **Sign-in browsers:** Jay asked to pull up all sign-in browsers so he can sign into all of them himself — that is a parent-agent browser task (generic subagents cannot operate a live browser). The sign-ins waiting are: TeraBox (Wolf zip + share 1), Sketchfab (+ email confirmation for restricted filter), Daz, BlendSwap, Mixamo Adobe ID, Epic/Fab (Lyra claim), and Aura (re-check). Do NOT request a new Secure Vault card for TeraBox — one is already in chat.

---

## Sources (checked 2026-11-02)

- Aura Quick Start, tryaura.dev/documentation/quick-start — install options Windows/macOS only, UE 5.4–5.8 Windows / 5.7–5.8 macOS Apple Silicon, engine-level plugin, public Aura NOT compatible with source builds.
- Aura Autopilot launch, BusinessWire / GamesBeat, 30 Oct 2026 — open-source playtester, Unreal/Unity/Godot, Aura 1.0 on Windows and Mac.
- Aura Autopilot review, anchorterminal.com, 1 Nov 2026 — Apache-2.0, Python agent service 0.1.0, needs TypeSafe/Aura account + model key, run sharing ON by default, bubblewrap on Linux is a sandbox detail only.
- Daz Genesis reference, github.com/Xander-Rudolph/game-asset-engine, docs/reference/daz-genesis.md — Daz Studio Windows/macOS only, Linux only under unsupported Wine, Daz Studio 4.x under Lutris/Wine reports, Daz Studio 6 did not run under Lutris/Wine (2025), Diffeomorphic headless import of Genesis 9 in Blender 4.5.9 in under 6 s, no Daz Studio needed for that import.
- Diffeomorphic / Daz-to-Blender bridge, daz3d.com forums — Bridge requires opening the file in Daz Studio first; Diffeomorphic does NOT need to open in Daz Studio first for a figure load (morphed fitting option), preferred workflow is a .dbz export from Daz Studio to bake morphs.
- Cloud PC comparisons, geekflare / send.win / apporto, 2026 — Windows 365 flat per-user, Azure Virtual Desktop pay-as-you-go, Windows 365 Business needs no Azure/Intune setup.
- VM checks, this VM, 2026-11-02 — free, nproc, lscpu, df, which wine/qemu, /dev/kvm, apt-cache policy, grep Delilah (no hits).
