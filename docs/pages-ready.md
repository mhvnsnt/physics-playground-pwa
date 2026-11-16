# Pages readiness — ready to serve, link still owed by Jay's Settings step

What is ready:
- index.html at repo root (static PWA, no build step).
- Service worker cache: physics-playground-v22 (read back from repo sw.js).
- Served labs present: lab-biomech.js (Lae'zel Biomechanics), lab-original-viewer.js (Original Viewer), plus all earlier labs; no broken served-file list was found in the files checked for this job.
- Local serve check route: python3 -m http.server, then http://127.0.0.1:8000/ (service worker needs http, not file://).

What Jay must do (his repo, his Settings — the connector cannot do this):
- GitHub repo Settings > Pages > Build and deployment > Source: "Deploy from a branch" > Branch: main, folder: / (root) > Save.
- The link GitHub then shows on that same Settings page is the verified deployable link.

Do NOT present mhvnsnt.github.io/physics-playground-pwa as live until that URL is read back from GitHub Settings and verified to load (Lab tab, Original Viewer listed). That verification is still owed.
