# BROWSER QUEUE — realism stack (per AGENTS.md BROWSER-QUEUE LAW)

Checks that need the live browser (login, JS, download button). Each entry: exact URL + what must be confirmed. The parent runs browser checks; lanes never claim a site is down from a fetch error alone, and never leave an item UNVERIFIED forever.

## 1. Mixamo — https://www.mixamo.com
Confirm: the site loads, a download works, and which clip packs are available (run/dance especially). Text fetch returns only "Loading Mixamo" (JS app). Would likely jump to #1 for clip volume once confirmed.

## 2. SOFA Framework — https://www.sofa-framework.org/
Confirm: the site loads, download links work, version + licence (LGPL OpenCore). Direct fetch failed 2026-11-16 (no HTTP status — resolvable public URL required / upstream fetch failed). Would rank ~#10 as the real-time soft-tissue engine if verified.

## 3. HRA CDN GLB URLs — https://cdn.humanatlas.io/digital-objects/ref-organ/united-female/v1.10/assets/3d-vh-f-united.glb and https://cdn.humanatlas.io/digital-objects/ref-organ/united-male/v1.10/assets/3d-vh-m-united.glb
Confirm with a direct HEAD/GET: the files exist and download (357 MB female / 230 MB male). Search-corroborated only; portal page is a client-rendered shell (no extractable content). Do not build on these URLs until a GET succeeds.

## 4. SmutBase author pages (BigGreen) — https://smutba.se/project/848e8446-73d7-4fd5-a9a4-58ebedb0d231/ (Essi) and https://smutba.se/project/2db7a088-b20e-4ec4-9998-b85d6d59ea82/ (Poppy)
Confirm: pages load, current .blend downloads available (Essi's hip/thigh spring is the high-mass jiggle test case). Direct fetch blocked by policy in this environment (not proven down).

## 5. Softbody PRO 3.0.0 — https://www.patreon.com/MadihsonNSFW/posts/softbody-pro-3-0-163563142
Confirm: whether the file downloads without login/follow (page + $0 price verified by lane (6); lane (10b) could not re-find the page via search — single-source verification, needs a second confirmation + hands-on test). Features per vendor post (XPBD, Pinch/Grab, Squish/Compression Wrinkles/Contact Marks) are unconfirmed by independent test.

## 6. Autodesk Flow Studio (ex-RADiCAL) — https://radicalmotion.com/ (redirects to Autodesk Flow Studio) [AI-mocap lane 2026-11-16]
Confirm: free plan terms, whether AI Motion Capture exports FBX/BVH or USD-only, credit cost per second, licence/commercial terms. curl returns 403 Access Denied (Autodesk edge); browser.open page text says USD export only, pricing templates unrendered. Would rank only if FBX/BVH + commercial terms verify.

## 7. Kinetix Studio status — https://www.kinetix.tech/ + https://studio.kinetix.tech/ [AI-mocap lane 2026-11-16]
Confirm: does Kinetix Studio (video→FBX/glTF) still exist anywhere, or is the company video-generation-only now (homepage is Kamo-1 video generation)? studio/app subdomains fail DNS from curl. If Studio is gone, Kinetix is closed as a mocap source.

## 8. Move.ai in-app pricing — https://www.move.ai/ (account → plan selector) [AI-mocap lane 2026-11-16]
Confirm: current Move One tiers + credit amounts + whether the free tier has any processing credits; iOS-app-only vs web upload. Official /pricing and /move-one URLs both 404 (verified twice); third-party sources conflict ($15/$50/$250 vs $18/$48/$225/$490).

## 9. DeepMotion pricing table ($ amounts) — https://www.deepmotion.com/pricing-animate3d [AI-mocap lane 2026-11-16]
Confirm: Starter/Innovator/Professional/Studio $ amounts (JS table; curl could not read them) + SayMotion free-plan limits. Licence already confirmed from own FAQ (Freemium non-commercial).

## 10. Plask ToS, commercial scope — https://plask.ai/ (footer → Terms of Service; /terms-of-service path 404s) [AI-mocap lane 2026-11-16]
Confirm: exact commercial-use wording for the Freemium plan; record the sentence verbatim. "Subscribers own the IP" is ToS-summary only; free-tier commercial gating reported in some ToS versions.
