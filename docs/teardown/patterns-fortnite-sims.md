# Pattern List — Fortnite / Lyra + The Sims 4 (Pattern-Only)

Short list for builders. Full specs, acceptance tests, and caveats live in
`docs/teardown-fortnite-lyra.md` and `docs/teardown-sims4.md`.
Nothing here copies a commercial game file, asset, or code. PWA patterns are
own web code; Lyra/Unreal patterns stay in the Unreal lane only and never
feed Lyra Content into the PWA.

## Fortnite / Lyra patterns

| Pattern | Parameters | Physique Lab mapping |
|---|---|---|
| Experience Card Select (F1) | `id, title, description, labId, sessionType: solo\|practice\|showcase, characterIds[], tags[]` | Main-menu lab: mode-select cards → lobby |
| Ready-Gated Lobby (F2) | `modeId, characterId, ready: boolean, cameraMode: "showcase-orbit"` | Character select + showcase labs |
| Fixed-Corner HUD Layout (F3) | `statusCorner: top-left, pauseCorner: top-right, slotsCorner: bottom-centre, feedCorner: top-right-below-pause, promptRule: in-range-only` | Every lab's HUD, owned by main-menu lab |
| Blended Camera Mode (F4) | `distance, heightOffset, shoulderOffset, fov, lagSpeed, blendTimeSeconds (0.25–0.5), collision: pull-in`; modes: `follow, showcase-orbit, inspect-orbit, face-closeup` | Inspect, showcase, originalviewer, fight, moveset |
| Activatable Panel Stack (F5) | `stack[], suspendGameplayInput: true, restoreOnResume: true` | Main-menu lab pause + settings |
| Persisted Settings Profile (F6) | `video.quality, audio.masterVolume/muted, input.touchRotate/tapToInteract, accessibility.largeText/reducedMotion` | Settings in main-menu lab, applied by all labs |
| Fading Event Feed (F7) | `maxLines: 5, fadeAfterSeconds: 4, newestFirst: true` | Save, touch, fight, moveset labs |
| PWA / Unreal Split (F8, licence guard) | PWA = own web code only; Unreal = own Experience/Game Feature content only, UE-Only | Main-menu lab (PWA) vs. mhvnsnt/Lyra fork (Unreal only) |

## Sims 4 patterns

| Pattern | Parameters | Physique Lab mapping |
|---|---|---|
| Needs Component (S1) | 6 needs (bladder, fun, hunger, hygiene, energy, social), each `value 0–100, decayPerSimMinute, lowWarningAt: 25, criticalAt: 10`; moodlets `{label, moodEffect, expiresAtSimTime}` | HUD life panel in main-menu lab, fed by touch/inspect/face |
| Single Clock Service (S2) | `{simMinutes, speed: 0\|1\|2\|3, paused}`; schedule `{activityId, startMinute, endMinute, days[]}` | Main-menu lab HUD clock; all labs read it, none owns a second clock |
| Cancellable Action Queue (S3) | `{actionId, targetId, durationSimMinutes, effects: {needs, skills, relationships}, cancellable: true}` | Touch lab, fight/moveset labs, face lab |
| Pair Relationship Record (S4) | Per pair `{friendship: -100–100, romance: -100–100, lastInteractionSimTime, met}`; decay grace period (e.g. 3 sim-days) | Character select + collection (relationship panel) |
| Skill Progression Record (S5) | `{skillId, level, progressToNext: 0–100, xpPerAction, dailyCap}`; major 1–10, minor 1–5 | Moveset, fight, face, morph labs |
| Two-Bag Inventory + Ledger (S6) | Personal bag + household bag `itemIds[]`; funds `balance`; ledger `{type: buy\|sell\|bill\|earn, amount, label, simTime}` | Collection lab + save lab |
| Lot Record + Catalogue (S7) | Lot `{dimensions, rooms[], objects[]}`; object `{catalogId, position, rotation, roomId}`; catalogue `{id, name, roomTags[], functionTags[], price, actions[]}` | New “House” tab in main-menu lab; showcase camera for dollhouse view |
| Studio Record + Capture Record (S8) | Studio `{backdropId, lights: {key, fill, rim}, poseId, expressionId, characterId, outfitId}`; capture `{studio, timestamp, fileRef, type: still\|clip}` | Face/morph/rig (pose source), collection (gallery), showcase (framing) |
| Collapsed Technical Section (S9) | `technicalSection: {default: closed, maxCount: 1}` | Every new panel in S1–S8; main view stays clean/professional, never terminal-style |

## Shared rule across both games

State is the source of truth; the HUD only displays it. Every pattern ships
with working code + visible UI + persistence + a runnable acceptance test,
or it is marked “in progress” — never “done” as a stub.
