# TRUE PHONE-SIZED PROOF — repeatable procedure (staged, not run)

Status: NOT-PROVEN-LIVE. The headed v53 check was desktop-width only,
with no phone viewport control and no true cache clear, so full-bleed
phone glass overlay is still unconfirmed. This procedure is what the
parent's headed browser job (script: `phone-proof.mjs` in this folder)
or Jay on his real phone must run. A claim without the evidence below
is not proof.

## A. Automated headed run (parent browser job)

1. Run, with the deploy URL passed in by the parent (never baked in):
   `node phone-proof.mjs <BASE_URL> "Pixel 7" ./phone-proof-out`
   Repeat with `"iPhone 14"` if the first device passes — one device is
   a pass for that device only, not for "phones".
2. The script uses a FRESH Playwright browser context for every run:
   no cookies, no storage, no previously registered service worker.
   That is the cache clear the v53 check lacked. Resizing a desktop
   browser window is NOT a substitute: it changes no viewport
   emulation, no touch, no device pixel ratio, no user agent.
3. Phone viewport sizes used (Playwright device presets):
   - Pixel 7: 412 x 915, touch on, device scale factor 2
   - iPhone 14: 390 x 844, touch on
   - Galaxy S22: 360 x 740, touch on
   (The repo's own `e2e/smoke.mjs` already uses 390 x 844 with
   `isMobile: true, hasTouch: true` — the v53 headed check did not.)
4. Freshness proof, in order, before any UI claim:
   - Fetch `sw.js` from the same origin and read its cache name from
     the served text (`physics-playground-vNN`). Record the number.
   - Confirm the page is controlled by a service worker
     (`navigator.serviceWorker.controller` present) whose script is
     that `sw.js`.
   - If the served cache name is not the expected new version, STOP:
     that is a stale worker, not a code bug — do not re-push the patch.
5. Checklist (every line must pass in `phone-proof.json`):
   - [ ] Bright menu visible first (not a bare Models/Lab shell)
   - [ ] Glass panels over a VISIBLE world (world behind the glass,
         not a black canvas, not a stub canvas)
   - [ ] Lab tab auto-enters Live World v6
   - [ ] Bottom nav works: Home / Pick / Fight / Studio / Close
   - [ ] Settings opens as a glass panel over the world
   - [ ] No "STUB SCENE" text as the front end
   - [ ] No pink "Menus v3" button
   - [ ] No "Labs are still loading" as the front end
   - [ ] Served models show live (from served `content/models-data.js`)
   - [ ] Adri / Kiriko honestly device-only until their GLBs are
         landed and verified served — a menu name alone is not proof
   - [ ] In-world switch bar `#v6SwitchBar` present, reading
         "Playing as … · Switch to …" (gap-fill item 1, after staging)
6. Evidence that counts: `phone-proof.json` (all pass) + screenshots
   `01-bright-menu.png`, `02-glass-over-world.png`,
   `03-settings-glass.png` at phone viewport, + a short video of a
   D-pad move and a switch-bar switch. A text claim, a desktop
   screenshot, or a screenshot without the sw.js cache-name check
   does NOT count.

## B. Jay's real phone (manual, same checklist)

1. Fully close the browser app (not just the tab), then reopen it —
   a backgrounded tab keeps the old service worker.
2. If the old shell still shows after the new version is confirmed
   served (step A4): clear site data for the site (Chrome: Site
   settings → Clear & reset; Safari: Settings → Safari → Advanced →
   Website Data → remove the site), then reload. That is the phone
   equivalent of the fresh context.
3. Walk the same checklist as §A5 and send screenshots/video in chat
   (not a viewer link): bright menu, glass over world, Lab auto-enter,
   bottom nav, Settings as glass, switch bar. Note the time sent, so
   it can be matched to the served version.
4. Known limit, stated plainly: a phone screenshot alone cannot prove
   which service-worker version served the page. Phone proof is only
   complete when paired with the §A4 sw.js check for the same deploy.

## C. What this procedure does NOT prove

- It does not prove a model is served (that needs the GLB's own HTTP
  200 + byte size, per file, after landing).
- It does not prove D-pad hold, 3D tap poke, or building push-out —
  those need the headed steps in the gap-fill report (items 1–2) run
  against the staged patch after it lands, not against v53.
