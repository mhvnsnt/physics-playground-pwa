# Start flow — what is done, what is owed (staged)

Live files untouched. Nothing here is claimed live or playable on a phone
until the gate at the bottom passes.

## Items from the pasted report, checked against the staged build

| Item | State in staged build |
|---|---|
| Working default pick | PARTLY. `modules/roster-data.js` lists Adri first in Jay's favorites order and `PLAYABLE` is derived from that list, but the staged `index.html` has no explicit default-pick code (no `default pick` string found) and no tutorial/first-goal code. Next step: on first boot with no save, load Adri's viewport automatically and record that choice — one line of wiring, then a headed check. |
| "The PhysiqueLab typo" | UNLOCATED as a literal string. Both titles read `Physique Lab` (live `index.html`, staged `index.html`), and `PhysiqueLab` appears only as JS global names (`window.PhysiqueLab…`), which is normal code naming, not a player-visible typo. Before landing any typo fix, verify the exact string against PR #44's branch (`docs/start-flow-research-20261103`) — do NOT invent a typo fix. |
| Live menu model | DONE in staging: `modules/select-world.js` `SelectViewport` — a live 3D character idling on her own idle/life clip, carousel swaps instantly, no T-pose resting state. Proof via local capture is a separate running job; this package does not re-prove it. |
| Live minis | PARTLY. Live-side `lab/lab-live-minis.js` exists in the repo clone, and the staged select viewport is the same pattern at full size. A headed minis check (minis actually moving, not stills) is owed with the live-URL test below. |
| 5-step tutorial | SPEC ONLY (not built): (1) move, (2) orbit, (3) poke, (4) open Studio, (5) save. Each step is a small glass hint over the live world with a Skip button; completing all five marks tutorial done in localStorage. No step blocks play. |
| First goal | SPEC ONLY (not built): one small completable task after the tutorial — meet a neighbour, place a Toybox prop, or take a Studio photo. Completing it writes the first save slot. |
| Tested on the live URL at 390×844 | NOT DONE. This is the gate. |

## The gate (all must pass before "live/playable" is claimed)

1. Open the live URL at 390×844 (phone size).
2. Boot → Adri loads by default, live and moving (not a still, not T-pose).
3. Tutorial 5 steps run, each skippable, game visible behind every hint.
4. First goal completes and writes a save.
5. Menu never covers the whole world; closing any window returns to the
   live scene.

Until then: staged only. The deploy/CI work in `plans/deploy-ci.md` is
what carries a passing build to that URL.
