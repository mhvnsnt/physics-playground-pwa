# Website recovery — sequence + 2026-11-03 headed re-check update

## Required sequence (in order, no skipping)

1. **Verify GitHub HEAD.** `list_commits` on `mhvnsnt/physics-playground-pwa`,
   branch main. Current verified HEAD (2026-11-03):
   `002fb48bb3256eb17cab0642190d04b75031bcca`, "Live fix 2026-11-03:
   bright working main menu, no emoji, no broken avatar, WebGL loss
   handling, cache v46".
2. **Verify Vercel's deployment source commit matches GitHub HEAD.**
   A GitHub commit does NOT prove Vercel serves that commit. Check the
   deployment's source commit, then the served `sw.js` cache string.
3. **Force a clean rebuild if stale.** Redeploy WITHOUT the existing
   build cache if the deployment is stale. Vercel CLI: `vercel --force`
   (officially supported for redeployment without existing build cache).
   ONLY with Jay's go-ahead for a redeploy. Hobby plan, no paid plan.
   Free resources (Vercel docs): deployment troubleshooting, deployment
   management, Vercel CLI.
4. **Verify the production domain.** Check the actual HTML, JavaScript
   assets, response headers, and rendered menu on
   https://physics-playground-pwa.vercel.app — in a headed browser,
   not from a code test alone.
5. **Regression test.** Old emoji menu gone, new menu works on mobile
   AND desktop. **No menu is fixed until the live domain passes.**

## Stale-service-worker warning (proven twice)

- 2026-11-03 14:40 check measured stale pre-perf code: perf landed
  14:39, check started 14:40, Vercel had not deployed yet, and the old
  service worker (cache-first v43/v44, `ignoreSearch: true`) kept serving
  old index + viewer + menus.
- 2026-11-03 ~15:22 re-check: the first two tabs in that browser profile
  STILL showed the OLD dark boot/menu from the previously registered
  service worker; a fresh `index.html` tab then served new v46 bright
  shell. **A user phone may need a fresh tab/reload to get v46; an old
  service worker can still show the old menu until then.** Always
  verify with a fresh tab, and tell Jay to reload / fresh-tab if he
  still sees the old menu.

## Headed re-check result, 2026-11-03 ~15:22 (parent-supplied, incorporated)

- **DEPLOYMENT FRESHNESS: PASS.** Live domain now serves cache v46
  (`sw.js` "physics-playground-v46", shell includes `lab-mainmenu-v2.js`,
  bright-SVG version #e8eef6, dark text, white buttons, inline SVG,
  no emoji, initials avatars, no `<img>` tags).
- **Bright shell → bright menu: PASS.** Play, Character Select,
  Studio/Maker, Settings, white/blue buttons, SVG icons, bright bottom
  nav, no emoji, no broken avatar, no dark full-screen menu, no
  Scarlett auto-load.
- **Character Select: PASS.** Bright grid, favorites, blue initials
  avatars intact, Qhala → "Qhala — In the app", large Q avatar + Play.
- **Play Qhala: PASS.** Status "Loading Qhala…" → "Qhala loaded",
  "Qhala — 11 meshes, 0 clips", figure rendered on grid floor, no error,
  no Retry needed.
- **Models rows tappable, nothing covered: PASS.** Favorites including
  "3. Qhala — In the app" fully visible, floating Menu + bottom nav do
  not cover, tapping Qhala re-triggered loading → Qhala loaded, figure
  rendered.
- **Settings update check: PASS.** Quality Medium, Sound On, Touch hints
  On, "Check for app update" → "Update checked. If a new version
  arrived, reload the page to use it.", no error, Save & back returned
  to menu.
- **REMAINING GAP — Bottom nav Lab: PARTIAL / NOT VERIFIED for
  town/world.** Both bottom-nav Lab and bright-menu Lab correctly switch
  to the Lab tab, Qhala remains loaded/rendered there, BUT the
  "Physics labs" list is EMPTY (no lab buttons at all) after picking
  Qhala, so no town/world lab could be started and no world figures or
  D-pad were seen. The Lab picker says "Pick a model, then a lab to
  begin." — the lab list never populates.
- **Status: website recovery is NOT complete.** The menu/Play fix is
  proven live, but the Lab list + world are owed. Next step: fix Lab
  list population (find why the list renders empty after a model is
  picked — lazy-load group, lab registry, or picker wiring), then
  re-check town/world/D-pad. Do NOT mark website recovery complete
  until Lab list + world pass.

## Owed list (website recovery)

- [ ] Fix Lab list population after a model is picked.
- [ ] Headed re-check: Lab tab → lab buttons present → start a lab →
      town/world renders, figures walk + dwell, D-pad moves player.
- [ ] Regression: menu/Play/Settings/Models checks above still pass
      after the Lab fix (fresh tab, v46+).
- [ ] Real-phone test by Jay on the live link after deploy (models
      stay device-only; served favorites show "No model yet" until loaded).
