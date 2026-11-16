# MIS-PULL GUARDRAILS — durable record (W18)

**Lane:** W18 · **Date:** 2026-11-16 · **Status:** durable record — every future pull lane runs the identity check below before pulling anything named like a model in this line.
**Rule (owner law, carried):** archive.org is checked first for any game acquisition; licence never gates studying a method; paid tools are methods reference only. This file adds the identity check: **character → author → base → source file, in that order**. A name match alone is never a pull.

## G-1 — Overwatch Kiriko ≠ our Kiriko

- **Our Kiriko:** DAZ Genesis 8 Female, original by **SultryRenders**, source `Kiriko Blacked.blend` + textures (169 MB), served `examples/kiriko/Kiriko.glb` (5,286,424 B). Profile: "Original / normal Kiriko (SultryRenders) — NOT the Kiriko curvy version". Licence: not recorded in repo records — do not assume one. (R6 §2; inventory.)
- **The other Kiriko:** **Overwatch 2's Kiriko** — fan conversions by other authors under the same "Kiriko for G8F" name. Verified instances: DAZcharm "OW2 Kiriko Morphs for G8F" (Patreon-gated, incl. "Rainy Days" edition) and Ryselle-Chan's free OW2 Kiriko outfit (DeviantArt, Blender 3.3 rebuild fitted for G8F via Transfer Utility).
- **Why it bites:** a search for "Kiriko for Genesis 8 Female" returns the Overwatch character first. Pulling it would put the wrong face/body on our Kiriko.
- **Allowed use of the Overwatch material:** NONE as a pack for our Kiriko. The Ryselle-Chan outfit is kept ONLY as (a) a clothing-fit method reference (Transfer Utility worked example) and (b) proof of the collision. Its morphs/shape must never be applied to our Kiriko.
- **Identity check before any Kiriko pull:** author must be SultryRenders (or the G8F platform itself — base morphs, JCMs, expressions). If the author is DAZcharm / Ryselle-Chan / any Overwatch fan author, STOP — wrong character.

## G-2 — Outer Worlds Parvati ≠ our Megami / Parvati

- **Our Megami:** SmutBase **Parvati** source via Western Heart, Tekken base **Jun Kazama**. Source blend census: 469 bones / 474 morphs (475 key blocks incl. base), 55 meshes, 66 objects, 123 packed textures (PRs #194/#197, release `megami-source-parvati-20261116`). Served `examples/megami/Megami.glb` (18,562,548 B, 54 joints). Face/glam hub: GNM face, lash v7, afro v2. Moveset `content/movesets/megami.json` (304 moves).
- **The other Parvati:** **Parvati Holcomb, The Outer Worlds** — DAZ character "Parvati Holcomb for Genesis 8 and 8.1 Female", commissioned by Legofan, CP DAZ Patreon post (LOGIN-GATED — join to access).
- **Why it bites:** a search for "Parvati for G8F" returns the Outer Worlds character. Pulling it would put a different character's face/body on Megami.
- **Identity check before any Megami/Parvati pull:** source must be SmutBase Parvati via Western Heart (Jun Kazama base). If the author is CP DAZ / Legofan, or the name is "Parvati Holcomb", STOP — wrong character.

## G-3 — Same-name traps (not the same character, not a pack)

| Trap | What it actually is | Why it is listed |
|---|---|---|
| "Mae Okyra Sexy Anime" $10 (Cults3d/Thangs, 3D Forge) | STL 3D-print file | Same name as our Mae Okyra (baloonyboi, SmutBase, CC BY-NC-ND 4.0, 969 morphs). Authorship link unverified; STL, not a rig/morph pack. NOT-RANKABLE as a pack. |
| "Kiriko curvy version" (HentaicoreR18, Ultimate Kiriko) | Different Kiriko variant | Our Kiriko is explicitly NOT the curvy version (R6 §2). Do not substitute. |
| DAZcharm "OW2 Kiriko Morphs for G8F" (Patreon) | Overwatch Kiriko morphs | See G-1. Patreon-gated. |
| CP DAZ "Parvati Holcomb" (Patreon) | Outer Worlds Parvati | See G-2. Patreon-gated. |
| Face Transfer 2 ($49.95) | Genesis 9 ONLY | Kiriko is Genesis 8 — she needs Face Transfer Unlimited (v1), not v2 (D-MAP §9B). Both paid, methods-only; likeness-authoring, not a live driver. |
| Vendor GFC numbers (Face Controls) | GFC 01–45 ≠ Ekman AU numbers | Mapping is by name + CMU FACS table, never by number (Spec A §A.2). GFC 13 Dimpler ≈ AU 14; GFC 40 Blink ≈ AU 45. |

## G-4 — The identity check (run it, log it, before every pull)

1. **Character:** whose face/body is this, by the source's own description? (Our Kiriko = SultryRenders original; our Megami = SmutBase Parvati / Jun Kazama.)
2. **Author:** who made it? (Must match the recorded author or the platform itself.)
3. **Base:** what base/topology? (G8F for Kiriko; Parvati graft for Megami; author rig for Vielra/Mae/Da'Ree — a G8 pack never goes on a non-Genesis rig.)
4. **Source file:** what file, what size/hash, where did it come from? (In-repo copies are the pullable copies for Vielra/Mae/Da'Ree/Megami-source; the DAZ base .duf is the only external file W0/W12/W14 still need.)
5. If any answer contradicts the record above, **STOP and report the mismatch** — do not pull, do not apply, do not "try it and see".

## Sources

- R6 §2 (Kiriko name collision), R6 §5 (Parvati name collision), R6 §4 (Mae Okyra STL note), R6 §7 O8 (Ryselle-Chan), R6 §9.5 (name collisions).
- STACK-RANKED §0 (mis-pull risks carried), §3.2/§3.5 (Kiriko/Megami gaps).
- D-MAP §9B (Face Transfer v1-vs-v2 correction).
- TOP-FIVE-RANKING.md (PR #204 — Megami #5, Da'Ree alternate #5, measured).
