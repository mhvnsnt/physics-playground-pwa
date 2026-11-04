# GitHub Pages check — no connector operation exists, Settings step is Jay's

## Answer in one line

There is **no supported GitHub connector operation** to turn on GitHub Pages
for `mhvnsnt/physics-playground-pwa`. It was **not** attempted through the
connector, because there is nothing to attempt — and no live Pages URL is
claimed anywhere in this job.

## How this was checked

1. Read the connector doc: `/opt/hatch/connectors/github/CONNECTOR.md`.
   It lists the reviewed read tools (`get_file_contents`, `get_issue`,
   `get_me`, `get_pull_request`, `get_pull_request_files`,
   `get_pull_request_status`, `list_commits`, `list_issues`,
   `list_pull_requests`, `search_code`, `search_issues`,
   `search_repositories`, `search_users`) and says every other tool goes
   through `call-tool` with fresh approval.
2. Ran `/opt/hatch/bin/github list-tools` (2026-11-03, connected as the user's
   GitHub identity) and read the full live tool catalogue: 40 tools covering
   branches, files, pull requests, issues, releases, collaborators and search.
   **None** of them enables Pages, sets a Pages source branch/folder, creates
   a Pages site, or changes repository settings. There is no `enable_pages`,
   `create_pages_site`, `update_repository` or settings tool in the catalogue.
   File tools (`create_or_update_file`, `push_files`) can put files in the
   repo, but they cannot flip the Pages switch — Pages source is a repository
   setting, not a file.
3. Verified the repo itself is otherwise Pages-ready (see below). The missing
   piece is only the Settings switch, which belongs to Jay as the repo owner.

## What Jay must do (exact step, his repo, his Settings)

1. Open the repo `mhvnsnt/physics-playground-pwa` on GitHub.
2. **Settings > Pages > Build and deployment > Source: "Deploy from a branch".**
3. **Branch: `main`, folder: `/` (root).**
4. **Save.**
5. GitHub then shows the deployed link on that same Settings page. **That link,
   read back from the Settings page, is the verified link.** Until it is read
   back and loaded (Lab tab, Original Viewer listed), do not present any
   `github.io` address as live.

## Pages-ready evidence (live repo HEAD, read back 2026-11-03)

- `index.html` at the repo root, static PWA, no build step.
- `sw.js` cache `physics-playground-v26`, and its ASSETS list includes
  `lab/lab.js`, `lab/lab-biomech.js`, `lab/lab-original-viewer.js` and the
  other served labs (verified by file read, SHA
  `44b0f3ca9442d2472bb3a924e9b38473e004231e`).
- Viewport meta in live `index.html`:
  `width=device-width, initial-scale=1, viewport-fit=cover` — phone-ready.
- Live `Lab.order` ends `… 'biomech', 'showcase', 'originalviewer'` — both
  the Biomechanics lab and the Original Viewer lab are served labs at HEAD.
- Key files verified present at HEAD by connector read (SHA on file):
  `lab/lab.js` (`0fa61e75…`), `lab/lab-original-viewer.js` (`97fca67f…`),
  `lab/lab-biomech.js` (`5b150a7a…`), `lab/lab-jiggle.js`,
  `lab/lab-softbody.js`, `content/profiles/laezel.json`,
  `content/models-data.js`, `manifest.json`, `styles.css`, `app.js`.

## Sequence (2026-11-03 correction)

Deployable build FIRST, then the phone test. Jay cannot do the phone live test
until this build is up, so the phone test is **not** reported as done here —
see `phone-viewport-smoke.md`, where it is marked "pending deployable build,
then Jay's step". The parent's single repo push (this job does NOT push) plus
Jay's Settings step above are the two remaining moves before that test.
