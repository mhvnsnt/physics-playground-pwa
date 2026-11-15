# GRE — finding: NOT FOUND as a repo, folder, or project

Plain simple language. This file reports exactly what was checked. Nothing was invented.

## Short answer

**There is no repo named GRE in Jay's account in this audit.**

- `search_repositories` with query `GRE user:mhvnsnt` = **0 results**.
- `mhvnsnt/GRE` = **404** (already known from the task, confirmed by the 0-result search).
- The verified full list (`search_repositories user:mhvnsnt`, total **154**) contains **no repo
  with GRE in its name**. The closest name matches are none — no GRE, no Gre, no G.R.E. repo name.
- No folder or file named GRE was found in the roots that were actually read (see below).

## Why code search for "GRE" looks big and means nothing

- `search_code` with query `user:mhvnsnt GRE` = **918 hits**.
- `search_code` with query `GRE repo:mhvnsnt/Bannon` = **874 hits**.
- Almost all of those are the letters "gre" inside other words, for example:
  - `mhvnsnt/Bannon` — `claude-plugins-official-main/external_plugins/greptile/README.md`
    (Greptile, a code-review tool — not GRE).
  - `mhvnsnt/Bannon` — `AGENTS.md` ("MERGE GATE", "green" — the letters g-r-e inside words).
  - `mhvnsnt/Bannon` — `native/README.md`, `unreal/README.md`, and many `docs/game-soul/*.md`
    files (again, "gre" inside ordinary words).
- Code search matches substrings, not whole words. A high hit count for "GRE" does **not**
  prove a GRE project exists.

## Places actually checked for a GRE branch, folder, project, or file

1. **Repo search** — `search_repositories "GRE user:mhvnsnt"` = 0. Full 154 list = no GRE name.
2. **Bannon root** — read in full, **231 entries**. No entry named GRE. Entries that sound
   close but are not GRE: `imports/` (a folder), `patch_kinetic_dom.cjs`, `fix_imports.cjs`.
   Bannon does have a real folder `imports/kinetic-sandbox/` (16 entries, see below) — that is
   the kinetic sandbox, not GRE.
3. **Physics-sandbox-playground- root** — read in full, **38 entries**. No GRE entry.
4. **drive-storage, google-drive-repo, scarlett-work-archive, madelyn-work-archive roots** —
   read in full. No GRE entry. scarlett/madelyn roots have only 2 files each (see characters file).
5. **Bannon kinetic-sandbox path** — this path **does exist** and was read:
   - `mhvnsnt/Bannon` — `imports/kinetic-sandbox/patch_controls.js`
     (downloaded, SHA abd645eecdfba65db42621613ca4ae8ec59e9c97).
   - `mhvnsnt/Bannon` — `imports/kinetic-sandbox/` contains 16 entries:
     `.env.example`, `.gitignore`, `README.md`, `fix_consts.ts`, `fix_declarations.ts`,
     `fix_disabled.ts`, `fix_hooks.ts`, `index.html`, `metadata.json`, `package-lock.json`,
     `package.json`, `patch_controls.cjs`, `patch_controls.js`, `src`, `tsconfig.json`,
     `vite.config.ts`.
   - Note: `patch_controls.js` is a script that edits `src/components/ControlsPanel.tsx`
     (it collapses "THE VAULT" section). It is a patch script, not a clean library — pull the
     control-panel idea and rewrite it clean, do not paste the patch script verbatim.
   - The same `patch_controls.js` / `patch_controls.cjs` pair also sits at the root of
     `mhvnsnt/Funnel-and-rod-fully-interactive-physics-biomechanics-simulator-`.
   - `search_code "patch_controls user:mhvnsnt"` = 0, because code search does not index
     every file the same way. The file exists anyway — it was read directly by path.
6. **Bannon imports folder** — read: `MANIFEST.md`, `bannonengine`, `codedummy`, `incoming`,
   `kinetic-sandbox-v2`, `kinetic-sandbox`, `m-craft-v2`, `m-craft`, `modly`. No GRE folder.
7. **Branches and releases** — NOT verified. `list_branches` and `list_releases` are not in
   the reviewed read-only tool set, so a branch named GRE (if one existed) could not be checked
   by this audit. That is a stated limit, not proof a GRE branch exists.

## What GRE could still be (guesses only — do not treat as findings)

- A branch name, a local folder that was never pushed, a project name inside another repo's
  docs, or a name Jay remembers from a different account or a local drive.
- None of those can be confirmed from the 154 repos with the read tools available here.

## What the parent needs from Jay (one question)

- Where did Jay last see GRE? A repo name, a file name, a screen, or a link would let the
  parent check that exact place. Until then: **GRE is not found, do not wire a GRE repo in.**
