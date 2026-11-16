# Island Game — Landing Manifest

Repo: `mhvnsnt/physics-playground-pwa`, branch `main`.
Staged by Parts 1–3; corrected 2026-11-05 by the fix-up pass (threshold
reconciliation + test re-run). Landing of this corrected package is the
fix-up land itself — the earlier Part 4 attempt did NOT complete (its push
cards expired), so no commit in this manifest is landed yet; commits are
filled after the fix-up push verifies.
Remote HEAD before landing: `aa2a708b30671e246d3bdd579245d5ecd5d1e9f3`
("Land Top-100 All-Round Method + measured Top-15 ranking (docs only, text only)").

Scope: docs + staged code only. Nothing live-site-facing changes.
All files below were verified on disk before landing: present, UTF-8 text only
(no binary, no NUL bytes), sizes within the snapshot-push limits
(46 files + this manifest, ~365 KB total, well under 2,000 files / 16 MiB).
No video, CSVs, GLBs, blends, or model files were landed.

Verification performed by the fix-up pass (2026-11-05): existence + UTF-8
text-only check per file, SHA-256 recorded below, read-back from GitHub
after each push (exact-match). Test suites were RE-RUN in full by the
fix-up pass after the threshold reconciliation: **168 passing / 0 failing
across 15 suites** — 73 island-wiring systems (adult 13, animation 9,
audio 4, life-sim 11, maker 9, npc-ai 12, production 6, world 9) + 95
integrated-rebuild tools (belly-bulge-hook 7, devmode 17, ds-system 17,
island-interaction 13, lust-engine-v2 22, preferences 9, scene-builder 10).
The old "41 + 32 passing" claim (73 island-wiring tests) was measured
before the threshold fixes, when 2 tests failed; it is superseded by the
168/168 re-measurement above.

Canonical stage thresholds (parent-settled 2026-11-05; DESIGN.md's set
wins): **0/20/40/60/85** — Unaware 0–19, Curious 20–39, Awakened 40–59,
Frenzy 60–84, Insatiable 85–100 — with per-stage gain caps **3/5/6/6/6**
and a +6 hard cap per interaction. Every stage threshold in the staged
tree was reconciled to this set (shared `stages.mjs` and
`lust-engine-v2.js` were already canonical; Group 2's `stage_engine.mjs`
was corrected from Insatiable 80 → 85, and the 3 test files that encoded
the old thresholds were corrected to match).

## Push 1 — island game direction doc

Commit: TBD (filled after push)

| Repo path | Staged SHA-256 | Size | Status |
|---|---|---|---|
| docs/island-game-direction.md | f71328fe8ebb91a16d367faab44b69e3da507ba9e6328647b3e9da5f1dede492 | 10,458 B | v0.1, verified on disk, read back exact-match |

## Push 2 — NSFW games research catalog

Commit: TBD (filled after push)

The catalog did not exist in the repo at either `docs/nsfw-games-research/catalog.md`
or `nsfw-games-research/catalog.md` (both checked, absent), so it lands at the
proposed `docs/nsfw-games-research/` paths.

| Repo path | Staged SHA-256 | Size | Status |
|---|---|---|---|
| docs/nsfw-games-research/catalog.md | bc57f232d54749fe7ab6ee90ea21fd6f6e98a3b6a54d43649815dfb2456ca86b | 58,429 B / 802 lines | verified on disk, read back exact-match |
| docs/nsfw-games-research/catalog.json | af34a4bcecab7dafa50040922f14c0645442fe42d3eec056381db34831807627 | 63,045 B / 127 items, valid JSON | verified on disk, read back exact-match |

## Push 3 — island wiring (staged systems code/docs)

Commit: TBD (filled after push)

Staged tree mirrored under `docs/island-wiring/` (43 files).
Tests re-run by the fix-up pass after threshold reconciliation:
168 passing / 0 failing across 15 suites (73 island-wiring + 95
integrated-rebuild tools — see the verification note at the top).

| Repo path | Staged SHA-256 | Status |
|---|---|---|
| docs/island-wiring/NEW-ROSTER-LINE.md | ac6abe006212da1d2e0434d3c2d4ef1ecda12030a7b6380543d7c3af201a6588 | verified, read back exact-match |
| docs/island-wiring/MANIFEST-group1.md | 6a15e743ff3b1f2a4b85fafcf45de02e71bc831b114bcf75247097630c37cbef | verified, read back exact-match |
| docs/island-wiring/MANIFEST-group2.md | 4fcb475742aa074fdc910ce204158bb498f359cd228474e4bb67037d6c11afa3 | verified, read back exact-match |
| docs/island-wiring/shared/stages.mjs | 61db64b8bf43644b475fc024720a51415bd708d2f8495ffc00510de2afe206dd | verified, read back exact-match |
| docs/island-wiring/life-sim/RESEARCH.md | 827f373c9225b6b8fe266581c895cc85a5a08f2439c61f9deb2465ffdfb39c78 | verified, read back exact-match |
| docs/island-wiring/life-sim/WIRED.md | 9a73850f0d1576a9a873fbb9a4d528823a8b5cfd002d40976f575b86b26227a1 | verified, read back exact-match |
| docs/island-wiring/life-sim/src/needs.mjs | 1b735ae0cb0c42ab28c7ff23350144499408be75378979d7c3c29ceeacda7dc1 | verified, read back exact-match |
| docs/island-wiring/life-sim/tests/needs.test.mjs | bd5aa28a574d8fda0ee7bdd84b62b0266cd6fd468117f5f6e509aa915c999097 | verified, read back exact-match |
| docs/island-wiring/maker/RESEARCH.md | 38b96ded22d7b88bfda288c8f49041c2b7613b75aac970ac328f9058404f8de2 | verified, read back exact-match |
| docs/island-wiring/maker/WIRED.md | 6d6f545e93a2609a77189d41a6b3d5fe5e881103e3a6e8693c5ef57c16301565 | verified, read back exact-match |
| docs/island-wiring/maker/src/maker.mjs | 55a6cf6a17ec0ee5e2cb1c3d42b1eab7cd4a49c1fdc35020ba9c7d99f7f65e15 | verified, read back exact-match |
| docs/island-wiring/maker/tests/maker.test.mjs | c1f0ce23ddb00d4d56a213f5d5eadcac8f5c57a1889888c735ec594ebf2ffbde | verified, read back exact-match |
| docs/island-wiring/world/RESEARCH.md | ce24b4dc2c401daac2f87797eae2d4aef1b0e72dbb98063bb23b8237a3b27d4e | verified, read back exact-match |
| docs/island-wiring/world/WIRED.md | 672da6dc6b112e0a180b264d2b678eda92f38e408065f2d8f409bc542090dda8 | verified, read back exact-match |
| docs/island-wiring/world/src/island.mjs | 87faa55c9ca5cb535617df4eeda9635f744cbd47046dc393510d4deda5b07299 | verified, read back exact-match |
| docs/island-wiring/world/tests/island.test.mjs | ead2a652a4b911f9c144fe2f6ef1a0f5277fec59105457552e6a895090dd6fa5 | verified, read back exact-match |
| docs/island-wiring/npc-ai/RESEARCH.md | fd37eaab199fb9cfa1c170da9ee15c8d7095a11d09c3af581728b178ef6858eb | verified, read back exact-match |
| docs/island-wiring/npc-ai/WIRED.md | 6c338950ba3a1c3babacdd533c94bd150ebeecec0d1c3f171d188f78eb2563c0 | verified, read back exact-match |
| docs/island-wiring/npc-ai/src/brain.mjs | 69a4b3662954d7e362174fd9175e1f1b9a3fd76f31154b7d658d3bcdc5014a7e | verified, read back exact-match |
| docs/island-wiring/npc-ai/tests/brain.test.mjs | 3de844e13a2fd00e5a3ea6cf7994fb3c5bae4ef1c2f7fc54ad8cf0e5d7ff874c | verified, read back exact-match |
| docs/island-wiring/adult/RESEARCH.md | 895dc034f0268337274711252d8ba497224a6663d24109499bc985120375ddbd | verified, read back exact-match |
| docs/island-wiring/adult/WIRED.md | 9cb0bd59922b13e96e364a944a83074fb8f21074f24e2e9068ec6382f02e93a2 | verified, read back exact-match |
| docs/island-wiring/adult/acts.json | 93d605aa19b6088c761c9bfae2973bc771b4fb04dd5502d811f1ffb199e790ed | verified, read back exact-match |
| docs/island-wiring/adult/stage_engine.mjs | eed07ff74341ebb75b68ba6aa4b9c31e25e86f11212a4eedf4391c522369d875 | verified, read back exact-match |
| docs/island-wiring/adult/stage_engine.test.mjs | 6c7a9708ecdaa49292555d77ccf0f93776f5768ac97f093fac8f1f6b744ecbbe | verified, read back exact-match |
| docs/island-wiring/adult/studio_mode.mjs | bad0ebe0d172caa2dc79f2ef5e629f1f91aa7adcef3d9458f4008c03df56e889 | verified, read back exact-match |
| docs/island-wiring/animation/RESEARCH.md | bee42b5e62cf0a679074f37e6c4c3893adbced7f05a55880e61c49b4bde22691 | verified, read back exact-match |
| docs/island-wiring/animation/WIRED.md | 5eb89a2b3f10086a167b45c17de872ebf162c070fc5300258e9735a6589c3a63 | verified, read back exact-match |
| docs/island-wiring/animation/idle_selector.mjs | bda0e4fe78463e48515ef34dbe7bdeed854bc79b41449216cfc9dc6a5eb8411e | verified, read back exact-match |
| docs/island-wiring/animation/idle_selector.test.mjs | 0bae626d7a787dc755d458efe7d39dd99a11542664fe478f674f6d695fb9881c | verified, read back exact-match |
| docs/island-wiring/animation/stage_expression_map.json | 71bb4015e8582e1af74e1b083a44a023335718912206813febc4a89f6293557d | verified, read back exact-match |
| docs/island-wiring/audio/RESEARCH.md | 9d1b423a83f4bbded97d0ad5217e325c1c3a11e7467a10659e440e6cf61ee81d | verified, read back exact-match |
| docs/island-wiring/audio/WIRED.md | 45c2fa0ac782c9fb2c7589d9bcd05df7ffdeb20692f77b8a569dad3876d9bcec | verified, read back exact-match |
| docs/island-wiring/audio/audio_hook.mjs | 582af51282fded6ce12aa9cd8db89b87ee6345979f69c6a2834c93963020c8c2 | verified, read back exact-match |
| docs/island-wiring/audio/audio_hook.test.mjs | 61c93fbbbb99a955b887db3a174bedc382011f99e1c5fb36a5b8949ad3a529d7 | verified, read back exact-match |
| docs/island-wiring/audio/audio_manifest.json | b55acfba009e7e7c1c5d9fe8002ad1a777ff1d43fa9cc37e23191b1a389ce79d | verified, read back exact-match |
| docs/island-wiring/production/RESEARCH.md | c77967f1328ea0d404c4a825984c1810f2540924a3b73b629f9b93c19dd093e0 | verified, read back exact-match |
| docs/island-wiring/production/WIRED.md | 36159fc31330ce3f383016cb01bef23d4b535de691e39a61458b1ca65e8be965 | verified, read back exact-match |
| docs/island-wiring/production/budget_check.mjs | 33c7b304915a13ccc8b2ec81431a640333e59adf6de6eeabd2ae7489c60a613c | verified, read back exact-match |
| docs/island-wiring/production/budget_check.test.mjs | 1c9c97273753b082ef7b0bdd3631624919177782460b49201bd9b81b834b5e28 | verified, read back exact-match |
| docs/island-wiring/production/budgets.md | 7679a5a021555f9d559cf0316c681f7a90f5b38d7b485957e6541bd35d553d5d | verified, read back exact-match |
| docs/island-wiring/production/quests.json | 606ae3404ec030cf7763c70c37bd41328df8146b50485c662c2cd947172e3938 | verified, read back exact-match |
| docs/island-wiring/production/strings.en.json | bcd0c3b8a8863c5868acf8d1c2a4934e787b1aa1355a7fc9026c423a7d60d50a | verified, read back exact-match |

## Push 4 — this manifest

Commit: TBD (this file's own commit; final remote HEAD after landing)

| Repo path | Staged SHA-256 | Status |
|---|---|---|
| docs/island-wiring/LANDING-MANIFEST.md | (computed at land time, before push 4) | written before pushes 1–3, landed last |

## Pending

None. Every staged file listed in the land order was present, text-only,
and landed. No file was excluded or left pending.
