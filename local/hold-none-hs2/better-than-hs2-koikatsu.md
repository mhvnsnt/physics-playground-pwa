# Better than HS2 / Koikatsu — what Physique Lab needs to beat

Plain-language comparison. HS2 (Honey Select 2) and Koikatsu Party are
PC-only adult character games with a famous modding scene. Physique Lab is
a private, adults-only physics sandbox. The goal is not to copy their games
— it is to take what their modding scene does well, rebuild it as original
code, and beat it where it is weak: on the phone, with live physics, and
with models Jay actually wants.

No game files, mod files, or copied mod code were used for this document.
It compares systems and ideas only.

## The two sides, in simple words

| Area | HS2 / Koikatsu today | Physique Lab goal |
|---|---|---|
| Where it runs | Windows PC, needs a gaming PC | Phone first, plus PC — tap and rotate on screen |
| Character maker | Very deep sliders, outfits, cross-combine | Same depth, but phone-friendly sliders |
| Studio / posing | Pose, camera, lights, scene saves on PC | Same, plus tap to pose on the phone |
| Mods | BepInEx plugins, Sideloader zipmods, KKManager | Same ideas, rebuilt as original code (this folder) |
| Physics | Mostly baked / preset jiggle settings | Live jiggle and softbody, reacting as you move |
| Models | Slim-leaning defaults, community thick mods | Thick adult models as first-class, not an afterthought |
| Skeleton | Each game has its own rig | One universal skeleton, so a pose works on any model |

## System by system

### 1. Plugin loader (their BepInEx)
Their idea: small add-ons that plug into the game, in a set order, and can
be turned on and off. Their weakness: PC-only, and a bad plugin can break
the game. Physique Lab beats it by: safe failure built in — one bad plugin
is recorded and skipped, the rest keep running.
**Wired here:** `plugin-loader.js`. **Still open:** a phone UI for
turning plugins on/off, and a real plugin store (no repack mirrors).

### 2. Core API (their KKAPI / HS2API)
Their idea: one shared set of hooks so mods can talk to the character
maker and the studio without breaking each other. Their weakness: it only
exists inside their games. Physique Lab beats it by: a small, documented
hook list that works in the maker, the studio, and the physics lab alike.
**Wired here:** hook pattern in `plugin-loader.js`, maker/studio data
shapes. **Still open:** the full hook list, written down and tested
against a real model — a bigger API surface than this first version.

### 3. Zipmod loading (their Sideloader)
Their idea: drop a zip in a folder and it overlays new clothes, hair, and
textures without touching the base game files. Physique Lab keeps exactly
that safety rule — base files are never overwritten — and adds a plain
conflict report that names the file, the mods fighting over it, and the
winner.
**Wired here:** `mod-manager.js`. **Still open:** actually unpacking a
zip safely on the phone (this version lists zips, it does not unpack
them), and a preview before applying a mod.

### 4. Mod manager (their KKManager)
Their idea: scan the mods folder, list everything, check versions, update.
Physique Lab keeps the scan, list, and version check, and drops the risky
part: no downloading from repack mirrors, no auto-install.
**Wired here:** `mod-manager.js`. **Still open:** update install as a
separate, user-confirmed step from sources Jay approves himself.

### 5. HF-Patch (their all-in-one patcher)
Their idea: one patch that sets up the game, its mods, and fixes. This is
tied to a commercial game Jay may or may not own, so it is **not** part
of this pull-in. It stays a separate, user-confirmed step for his own
owned game only, if he ever asks for it.
**Still open:** nothing in this folder. Do not assume ownership.

### 6. Character maker
Their idea: sliders for body and face, morphs, outfits you can unlock and
mix across sets. Physique Lab matches it with sliders, morphs, unlock
rules, and cross-combine — any unlocked piece in its own slot, whatever
set it came from — and beats it on thick builds: build, bust, waist, and
hips sliders are core, not a mod.
**Wired here:** `character-maker/`. **Still open:** phone UI wired to a
live 3D preview, and a thick-model preset pack.

### 7. Studio
Their idea: pose templates, per-part keys, camera, lighting, scene saves.
Physique Lab matches all of that in `studio/` and beats it by being
tap-first: pick a pose template, tweak one joint, move the camera with a
finger, save the scene.
**Wired here:** `studio/`. **Still open:** tap-to-pose on a live model,
timeline/animation in the studio (poses are static in this version).

### 8. Physics — the biggest gap to beat
Their physics is mostly preset: set a jiggle value, watch it wobble the
same way. Physique Lab's edge is live physics: softbody and jiggle that
react to how you actually move the model, in real time, on the phone.
**Wired here:** nothing yet — physics lives in the main Physique Lab app,
not this modding layer. **Still open:** this is the headline gap. Until
live jiggle/softbody is shown moving on a phone, HS2 / Koikatsu still win
on polish, even if Physique Lab wins on the idea.

### 9. Universal skeleton
Their poses only work in their own games. Physique Lab's edge: one
skeleton shape, so a pose template, an animation, or a physics setup made
once works on every model — thick, slim, human, or anthropomorphic.
**Wired here:** pose templates use generic joint names
(`leftArm`, `spine`, …), not any game's bone names. **Still open:**
retargeting real animations onto that skeleton, proven on a real model.

### 10. Phone-first touch: tap and rotate
They have no phone version at all. Physique Lab wins by default if it
ships tap to select, drag to rotate/orbit, and pinch to zoom — like
Prisma 3D-style interaction, built from public UX patterns, not copied
code. **Still open:** this modding layer has no touch UI yet; the maker
UI pattern (`maker-ui.html`) is a starting sketch, not a working app.

### 11. Performance on a phone
Their models can be very heavy (hundreds of megabytes, over a million
triangles in some community cases). A phone cannot carry that. Physique
Lab beats it by: body-mesh-only phone versions, level-of-detail, and
honest triangle counts before a model is called "phone-ready".
**Still open:** automatic phone-size versions of each model; nothing in
this folder measures a mesh.

## Gap map — wired vs still open

| Gap | Status |
|---|---|
| Plugin loader with safe failure | Wired — `plugin-loader.js` |
| Mod scan, list, version check, conflict report | Wired — `mod-manager.js` |
| Character maker schema, sliders, morphs, unlock, cross-combine | Wired — `character-maker/` |
| Studio poses, camera, lights, scene save/load | Wired — `studio/` |
| File structure: mods / plugins / chara | Wired — `file-structure.md` |
| Live jiggle / softbody physics on phone | Still open — main app work |
| Universal skeleton retargeting, proven on a real model | Still open |
| Tap / rotate phone interaction, wired to a live model | Still open |
| Phone-size model versions + measured performance | Still open |
| Studio timeline / animation (not just static poses) | Still open |
| Plugin on/off UI + approved-source update install | Still open |
| Full core API surface (KKAPI-sized, original) | Still open |
| HF-Patch for an owned game | Separate user-confirmed step only, not assumed |

## Bottom line

On paper, this folder already matches HS2 / Koikatsu where it matters
most for modding: plugins, zipmods, a manager, a maker, and a studio,
all rebuilt as original code with safer rules (no base overwrites, no
bad-plugin crashes, no repack downloads). Where Physique Lab must still
win — live physics on a phone, one skeleton for every model, and tap and
rotate that actually works on a real thick model — the work is still in
front of it, and this document says so plainly instead of claiming it.
