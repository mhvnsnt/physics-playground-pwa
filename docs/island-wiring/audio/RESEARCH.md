# Audio — research note (island game, Group 2)

Staged only. Manifest + links + licence only. No audio files were downloaded
in this job; downloads are a separate step.

## 1. Best-in-class reference per system

### 1a. Ambient island audio — how the best games do it
**Observed pattern (open-world games, MGI-style island included):** ambience
is layered beds, not one loop: a *base bed* per area (waves at the beach,
still water at the lake, birds in the forest, village murmur in the village)
plus a *time bed* (crickets at night) plus *one-shots* (footsteps per surface,
splashes, UI clicks). Beds are seamless loops of 2–5 minutes, crossfaded on
area change; one-shots fire on events (step cadence, entering water). The
beds are field recordings, not music — no voices, no sudden loud events.
**What we wired:** `audio_manifest.json` — 12 slots (5 area/time beds,
3 one-shots, breath + ocean synth beds, voice route), each with trigger,
loop length, where to find a free file, and licence. **What we did NOT do:**
download any file. Every file slot is OWED until a specific file is verified
on its own page and staged.

### 1b. Voice / breathing — system-level only
**How the best do it:** voice lines are recorded or synthesized per line,
then lip-sync drives the mouth (ARKit jawOpen/mouth shapes at 60 Hz; see
animation RESEARCH.md §1b). Breathing in intimate scenes is usually a
procedural layer (filtered noise + slow gain LFO) whose rate follows the
character's state, because a recorded breath loop never matches the scene's
tempo. **What we wired:** `audio_hook.mjs` — `breathParams(stage)` returns
a Web Audio node-graph description (noise + low sine + breath LFO, cycle =
60/breaths-per-minute, depth growing Unaware→Insatiable) and `oceanParams()`
returns a brown-noise swell bed for the beach until a real waves file lands.
No voice lines exist yet; the voice route is TTS (below), and no character
voice is chosen.

## 2. Free libraries — licence per source (verified from the sources' own terms)

| Source | What it offers | Licence | Cost | Fit for this game |
|---|---|---|---|---|
| Freesound.org | Huge community library; filter by CC0 | Per sound: CC0 / CC BY / CC BY-NC — **CC0 only** for us (CC BY needs a credit line; CC BY-NC rejected) | Free, free account to download | Primary source for beds + one-shots |
| Pixabay Sound | Sound effects incl. ocean/forest | Pixabay Licence (free, no attribution required) | Free | Secondary source for beds |
| OpenGameArt | CC0 SFX packs (e.g. Fantozzi footsteps, "100 CC0 SFX") | CC0 | Free | Footsteps + one-shots |
| Mixkit | 12 ocean + 105 water + forest sounds | Mixkit Sound Effects Free Licence | Free | Beds |
| BBC Sound Effects | 16,000+ archive sounds (dawn chorus, rivers, storms) | **RemArc — personal, educational, research use ONLY** | Free for personal use | **REJECTED for a distributed build** — reference only, never shipped |
| Sonniss GDC bundles | Professional SFX bundles released yearly for GDC | Royalty-free EULA: commercial use, no attribution, **no redistribution of raw files** (ship mixed/converted only) | Free | Fallback for beds/one-shots if CC0 gaps remain |
| Web Audio API (synthesis) | Procedural beds from code (filtered noise, LFOs) | Own code; no third-party file | Free | WIRED now — breath + ocean beds |

## 3. Free voice synthesis — licence per engine (checked 2026-11-04)

| Engine | What it is | Licence | Cost | Fit |
|---|---|---|---|---|
| Piper TTS (OHF-Voice, ex-Rhasspy) | Fast neural TTS, fully offline, CPU-friendly, ~21–137 MB per voice, 53 languages | Engine GPL-3.0; **each voice's dataset licence varies** — some voices are research-only (e.g. Lessac) and must be checked per voice | Free | Best pick for offline lines; voice choice per character TBD |
| Kokoro-82M | Small (82M) multilingual TTS, good all-rounder | Apache-2.0 | Free | Alternative; easy to run |
| Coqui TTS (community-maintained) | Full TTS toolkit, training + fine-tuning | Code MPL-2.0; **XTTS-v2 weights are CPML non-commercial only** | Free | Toolkit, not the voice — XTTS-v2 weights rejected for any commercial use |
| Chatterbox (MIT) | Voice cloning usable commercially | MIT | Free | Cloning route — but cloning a real person's voice is NOT planned; character voices would be original |
| ElevenLabs (free tier) | Cloud TTS, best quality | Free tier limits (characters/month) | Free tier, then paid | NOT wired — cloud dependency + metered free tier; local engines first |
| eSpeak NG | Robotic system voices | GPL-3.0 | Free | Last-resort fallback only |

**Decision:** Piper (or Kokoro) offline, per-character voice TBD by the
design doc, no voice cloning of real people, no cloud TTS. Voice lines are
generated from the production string table (`systems/production/strings.en.json`),
so localization and voice stay in step.

## 4. Top-10 tools / patterns for THIS system

| # | Tool / pattern | What it does here | Licence | Cost |
|---|---|---|---|---|
| 1 | Freesound.org (CC0 filter) | Primary ambience/one-shot source | CC0 per file (verify each) | Free |
| 2 | Pixabay Sound | Secondary beds | Pixabay Licence | Free |
| 3 | OpenGameArt CC0 SFX | Footsteps + one-shots | CC0 | Free |
| 4 | Web Audio API (native browser) | Procedural breath + ocean beds, crossfades, 3D-ish volume by distance | Browser API (W3C) | Free |
| 5 | Piper TTS | Offline voice lines | GPL-3.0 engine; per-voice licence | Free |
| 6 | Kokoro-82M | Offline voice lines (alternative) | Apache-2.0 | Free |
| 7 | Sonniss GDC bundles | Fallback professional SFX | Royalty-free EULA | Free |
| 8 | Mixkit | Ocean/forest beds | Mixkit Free Licence | Free |
| 9 | ffmpeg (8.1.2, verified on this VM) | Convert staged files to OGG + M4A, trim seamless loops, loudness-match beds | GPL/LGPL (tool) | Free |
| 10 | Howler.js (MIT) | Web audio playback (sprites, fades, spatial volume) if the PWA outgrows raw Web Audio | MIT | Free |

Nothing paid. Items 1–3 and 7 have no files staged yet (OWED); items 4 and 9
are WIRED/REUSED now.
