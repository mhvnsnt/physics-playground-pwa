# Sent-URLs audit — every model, toy and environment URL Jay sent

**Audit date: 2026-11-05. Staged only — nothing pushed, nothing live.**
Machine-readable copy: `SENT-URLS-ALL.json` in this same folder.

## Counting rule

A URL counts as "sent" only if it appears **verbatim in a user message in the chat history** (mined from the message store, 2026-11-02 12:54 CST to 2026-11-05 07:37 CST) or is recorded verbatim in a workspace record with a named source. Deduped by exact URL — Jay re-sends links, so re-sends count once. **No name was invented**: a URL with no recoverable title is listed with its URL and "name not recorded". Categories for the 186 come from the SmutBase page title itself (keyword-based, approximate — the title list is printed in full so any wrong call can be seen).

## Headline totals

| Bucket | Count |
|---|---:|
| SmutBase project URLs Jay sent in chat (all Nov 2) | **186** |
| SmutBase URLs in repo records but NOT in the mined chat (the 33 core-collection URLs) | **33** |
| SmutBase URLs found only in workspace records (agent search / browser tasks, not Jay-pasted) | **28** |
| **Distinct SmutBase project URLs known in total** | **247** |
| Sketchfab model URL sent in chat (wolf rig) | 1 |
| TeraBox shares sent in chat | 3 |
| Facebook video links sent in chat (unique share codes / reel IDs — videos, not models) | 219 |
| Named items in the repo todo (queue v2, 200 rows) | 200 |
| Toy rows in the toys queue (35 rows, 30 unique names) | 35 |
| Environment slots in the env queue (5 named, 5 unnamed) | 10 |
| Unique characters served on the site (the "38") | **38** |

**The 186 is NOT the total. It was only ever the count of the SmutBase URLs in Jay's Nov 2 chat messages.** The chat holds 186 SmutBase URLs and the repo holds 33 more core-collection URLs that never appear in the mined chat text, plus 28 more that only exist in workspace records. 247 distinct SmutBase URLs are known in total — and the repo todo still names 151 items whose URL was never recovered at all.

## Per-day breakdown (chat-mined)

| Day | SmutBase URLs sent | Anything else sent |
|---|---|---|
| **Nov 1** | **0 found** | — |
| **Nov 2** | **186** (15 messages: 15:17 ×1, 17:48 ×5, 12 batches 18:00–18:46 incl. the 62-link Batch L at 18:43, 21:29 ×1) | Sketchfab wolf rig (15:00), 2 TeraBox shares (16:17, 16:23), 1 share.google (Sketchfab), YouTube HS2/Koikatsu modding video |
| **Nov 3** | **0** | FDown link (07:55), G2A + LEWDzone game-list research links (11:45) — no model/toy/env URLs |
| **Nov 4** | **0** | FDown link (08:49), TeraBox 16-file share (21:47) — no SmutBase URLs |
| **Nov 5** | **0** | X bedras link (video 463, FAILED) — no SmutBase URLs |

**Nov 1: no record found anywhere.** There is no 2026-11-01 daily memory file, no message in the store before Nov 2 12:54 CST, and no Nov 1 URL in any workspace file. The conversation starts Nov 2. If Jay sent links on Nov 1, they are in no record this audit can reach — possibly a different session or app, or Nov 2 misremembered as Nov 1. This audit does not invent Nov 1 sends.

## Where the "38" comes from

`content/models.json` at remote HEAD `e008a96` has **52 entries**:

- 40 character rows, of which 2 are duplicate-variant rows (**Kiriko full**, **Qhala complete**), leaving **38 unique characters** — that is the "38" Jay sees.
- 8 toys/props (HTST, OWTBP, Speculum, Fusta, CandyShop candycorn, Cum Geometry v3, AnalHook, Milking machine v1.03)
- 3 animation rigs (UAL Mannequin, KayKit Knight, Business Man)
- 1 environment (Town square lot)

History: the file had 40 entries until commit `213b7719` (2026-11-04 12:51 UTC, "12 newly landed GLBs (40 to 52 entries)"), which added Adri, Kiriko, Kiriko full, Qhala complete, Daldri, Astra, Rahkasa, Milking machine v1.03, Conduit, Melanie Hazelton, Kasumi, Chun-li Summer.

## The funnel — sent vs downloaded vs landed vs served

| Stage | Count |
|---|---:|
| Distinct SmutBase URLs known (chat 186 + repo 33 + workspace 28) | 247 |
| Named items in the repo todo (queue v2) | 200 |
| Queue-v2 items DOWNLOADED | 32 / 200 |
| Queue-v2 items with a URL recovered at all | 49 / 200 (151 URL NOT RECOVERED) |
| 186 chat URLs whose page was visited in a browser task | 180 / 186 (6 never opened) |
| 186 chat URLs with a file on disk tied to the URL in a record | 14 (13 served in models.json + Toybox 13 GLBs; Lae'zel + Chun-li Summer are inside the 13, via queue overlap) |
| 186 chat URLs served in models.json | 13 |
| 33 repo-only URLs served in models.json | 9 (Adri, Qhala, Daldri, Conduit, Melanie, Kasumi, Jessy, Astra, Build-A-Bod; Kiriko served too despite queue status NOT DOWNLOADED — see list) |
| 28 workspace-only URLs served in models.json | 1 (Spooki) |
| All-models-fix audit rows | 31 |
| Full-bones audit rows | 37 |
| models.json entries | 52 |
| **Unique characters served** | **38** |

In plain words: **247 SmutBase URLs are known, 32 of the 200 todo items were ever downloaded, and 38 unique characters are served.** The gap is not one missing batch — it is 151 todo items whose URL was never recovered, 168 todo items never downloaded, and 172 of the 186 chat URLs with no file on disk tied to the URL in any record. Browser downloads hold 214 files (6.67 GB) across 14 sessions, mostly from the 186, but there is no per-URL download ledger, so a per-URL "downloaded" verdict cannot be given from filenames alone.

## Dead pages — and the UUID near-miss (important)

Only **2 pages are genuinely dead** ("Page not Found" in a browser manifest):

- https://smutba.se/project/a3f502c0-9faa-4f82-b71d-fd6c2f5c2558/ (Rigged Vulva and Anus - Page not Found in browser manifest; NOT in the 186, near-duplicate of 186 URL ...4a1d, which was never visited)
- https://smutba.se/project/b9ddbbbd-93f6-4664-a6e3-a93b72ed8a79/ (Filled Condom Rig 1.6 - Page not Found in browser manifest; NOT in the 186, near-duplicate of 186 URL ...a3b6, which was never visited)

Neither dead URL is in the 186. Both are near-duplicates of 186 URLs, differing only in UUID group 3 (...4f82 vs ...4a1d, ...a6e3 vs ...a3b6). The browser sessions visited the dead variants and never opened the 186-listed variants — so the 186-listed versions' live/dead status is still unknown.

Two more "dead" reports turned out to be **mistranscribed URLs**, not dead projects:

- Batch L recorded efb8cb06-90ac-419b-b70d-733abdf3ae5 (35 chars, truncated) as dead; the 186 lists efb8cb06-90ac-419b-b70d-733abdf3ae5c (Monster dildo), which is LIVE and was visited.
- Batch L recorded a1c29e71-581f-4f86-8c76-c50bdfa90833 as dead; the 186 lists a1c29e71-581f-4b93-b356-3d386558a253 (Inflatable Anal Beads), which is LIVE and was visited.
- Memory 2026-11-03 says "cumulative dead pages in the 186-URL set is now 4" - on re-check, 2 of the 4 are these mistranscriptions (live pages), and the other 2 (4f82, a6e3) are not in the 186 at all. So the 186 itself has ZERO confirmed dead pages; the 2 genuinely dead pages sit outside it.

Bottom line: **the 186 itself has zero confirmed dead pages.** Do not delete or re-download on the dead variants alone — open the 186-listed URLs first.

## Toys — the Nov 1–3 gap Jay flagged

The toys Jay sent in chat that never landed are the **35 named toy rows** in the toys queue (`~/workspace/toys-environments-queue-2026-11-03/queue.json`): **0 URLs recovered, 0 downloaded, 0 wired** in that file as of 2026-11-03. The 186 chat batch is also mostly toys by title (64 toy/prop, 9 tool/shader, 8 prop/other, 103 character, 2 unknown — see list below). What actually landed as toys: the **Toybox** (14 source files, 13 phone GLBs in the repo, but NOT registered in models.json, so not on the site menu) and the 8 props in models.json (HTST, OWTBP, Speculum, Fusta, CandyShop candycorn, Cum Geometry v3, AnalHook, Milking machine).

Environments: **10 slots, 0 URLs, 0 downloaded** — 5 named (Infected_Heart Boxing Ring, Concert Stage, Sandy Beach, Stony Beach, Mucki's House) and 5 with neither name nor URL recovered. The queue doc records all 10 as "sent by Jay, source record not found in searched files, needs Jay to re-send".

---

## LIST 1 — The 186 SmutBase URLs Jay sent in chat (Nov 2)

Sorted by page title. Status: SERVED = in models.json; LANDED = Toybox GLBs in repo but not in models.json; NOT DOWNLOADED = no file on disk tied to this URL in any record (the page was visited for 180 of 186, but a visit is not a download).

| # | Title (from SmutBase page) | Category | Visited | Status | URL |
|---|---|---|---|---|---|
| 1 | [Judgment series Model Duo] Mikiko Sadamoto (and Masaharu Kaito) Remake | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/19424922-d1c7-411f-913f-86cbd42f8ce9/ |
| 2 | [NULL] 2.0 | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/a5729604-86e4-4cb4-9093-d162a2aca0f3/ |
| 3 | [Overwatch] Pharah v2.0 for Blender 2.79 | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/ef1e3c65-af73-4ade-b710-c0f071aba470/ |
| 4 | [Subverse] Dildos and Dicks pack | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/4eb0463c-c129-4f86-a1af-415996c3c01a/ |
| 5 | [Subverse] OrgasMachine | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/27646c65-24e0-4fb6-a3b7-128ba9ea319d/ |
| 6 | [Updated] Green Onahole | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/c50247d8-8b95-427d-9c31-cd5e2db622df/ |
| 7 | A Bag Of Baginas: Animatable Vaginas | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/d5571a7a-452e-4889-800f-43f94f87dd6c/ |
| 8 | Ahsoka Tano | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/fd342d64-bd10-4930-92af-a2d324a992ff/ |
| 9 | All Cyberpunk Adult Toys | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/0d5b3cad-db29-4192-a80c-6665afded931/ |
| 10 | Allay (Minecraft) | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/1f55f80d-1dce-41af-b255-208eb9edb8fa/ |
| 11 | Amy rose | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/6359722a-b57a-44ce-a12d-030db79f5162/ |
| 12 | Amy the Hedgehog [v2 Revision] | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/924aaee0-cf3d-414e-a3c0-7d9e39d68768/ |
| 13 | Amy Wong (Futurama) | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/9d4a4ad2-f778-41ed-9804-5a81379b821b/ |
| 14 | Anal Candle Holder | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/234b3298-c0ff-441d-890e-fd18ab31120c/ |
| 15 | anal prolapse V2 | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/759a5d7f-9671-4bc9-995e-1fcbcdfbc4c6/ |
| 16 | Android 18 | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/7596ab76-08a6-4502-b832-b94f786c587d/ |
| 17 | Android sex toy | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/655695c1-fc3b-4bec-ac32-cdf76a0ddede/ |
| 18 | Auto-Dick Penis Cock Rigging Tool | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/f7c22e2a-06bb-410f-9bc2-93e7fb073b8c/ |
| 19 | Bag Of Baginas - Cloud Rigged | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/2e516c02-665e-4f8e-86af-4094670bf4de/ |
| 20 | Baloonyboi Teeth And Tongue Mesh Pack | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/042f1e40-d6e5-40e5-ba28-966258c46442/ |
| 21 | Barbell - Animal Junk Pack (For Blender) | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/1fdf479c-82ac-46e0-9f27-7c0091d10f4e/ |
| 22 | Batarian dual donger | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/9bb5d6c2-ad1d-47e4-88f7-f9890428302e/ |
| 23 | BDSM Vinny Collection | model (character) | yes | SERVED (models.json) | https://smutba.se/project/a668c913-6ddc-4cc0-9bc8-471012984dd8/ |
| 24 | Bowling Pin | prop/other | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/372dd045-4ba9-459e-8373-1f8f468cabd6/ |
| 25 | CandyShop - Procedural Sweets | tool/shader | yes | SERVED (models.json) | https://smutba.se/project/af030cfb-cad9-44e4-8329-a63065def798/ |
| 26 | Carnage - Marvel Tokon | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/d12b7390-43a3-4e47-af41-50739d9fbcd5/ |
| 27 | Celebrator Vibe | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/01c24748-92fd-41c1-ae98-c2b91e7f7390/ |
| 28 | Charmcaster (ben 10 omniverse) | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/4bf26af3-7be6-4b6b-a426-d148ff6d69ee/ |
| 29 | Cheelai | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/60df5075-1809-4768-9c25-1b578c99270e/ |
| 30 | Chel v1.1 | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/58e13114-abb4-414e-997c-9645b2620dd6/ |
| 31 | Chun-li Summer Outfit | model (character) | NO | SERVED (models.json) | https://smutba.se/project/dbcad576-a02a-4573-ae7e-6ae8558d6c80/ |
| 32 | CLAYTON BAD DRAGON TOY | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/9335aace-ceb0-4e77-806d-affdce784036/ |
| 33 | Cock Insert Brush | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/eadd3e3c-0672-4e32-bb84-fc0c6945bec2/ |
| 34 | Colette Tatou 2.0 by Gladiatus13 (HWM) | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/b2d88909-3268-45ae-ae6a-fee833dd8548/ |
| 35 | Core Chan (Chernobyl) | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/7e6e6c47-40ea-4bcf-b839-9d94b5f0fcd5/ |
| 36 | coyote box | prop/other | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/95921ac6-1333-4254-bf4f-7679b2a214ac/ |
| 37 | Cream The Rabbit W/ Rouge Suit | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/dc96c23d-d46b-4b41-a9d2-2230fe104624/ |
| 38 | Cum Bucket Semen Shader Cumpilation | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/e4cdfda3-3805-4cb6-85ca-2002e70ed9f2/ |
| 39 | Cum Geometry - Fill your tank or spread with cum (Geometry Nodes) | toy/prop | yes | SERVED (models.json) | https://smutba.se/project/5893adc6-32af-49d5-a246-ef0ac1aebddc/ |
| 40 | Cum launcher (Geometry nodes) | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/2ea643ca-9b5f-4a7b-8d87-0178e4cd50ce/ |
| 41 | Dara-San | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/864de61e-e81f-406e-8922-018106660026/ |
| 42 | dildo bat | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/46004756-3467-4e8d-ae07-7bebacb2f435/ |
| 43 | Dipsy - Slendytubbies - [Buhonero] | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/2c85c19f-1a4d-45a5-a631-34ac88ff226d/ |
| 44 | Dolphin Dildo | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/51a7c620-f75f-4de0-b1d2-4dc873098699/ |
| 45 | Domina 1.0 - Overwatch (by Dzooworks & Memz) | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/80a1c99e-9ec7-43fc-90d8-b1b8c6eec861/ |
| 46 | Double Dildo (Splined) | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/0d7bf5c2-f0b3-40c7-ab53-905be03f156b/ |
| 47 | Dragon Ball - Chi-Chi and Videl REMAKE - BF version | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/d4202291-c3b9-488c-bc81-6d05795923d1/ |
| 48 | Dynamesh Vaginas | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/e97931ae-456b-4447-ab8d-3c72575b549e/ |
| 49 | Filled Condom Rig 1.6 for Blender | model (character) | NO | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/b9ddbbbd-93f6-4664-a3b6-863cd5fe4e31/ |
| 50 | Fist Dildo | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/15252643-74d2-4b11-a683-17f362059678/ |
| 51 | Fitness ball [v.0.1.2025] | prop/other | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/f01604d8-0204-4c12-a15b-584f0032b723/ |
| 52 | Fluid Painter NSFW | tool/shader | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/91fca296-c230-459e-b745-00ae0fed1684/ |
| 53 | Fox Tail Butt Plug | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/3f699c38-8633-43cc-bfa9-405edb816ef8/ |
| 54 | Genshin Impact elemental buttplugs | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/be7546e2-0aff-4ae5-8aef-87b19cf85c87/ |
| 55 | Ghostface Female (Fortnite Style) by Vibinz_Art | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/b3c4a569-79e4-444b-bf8d-8edae2bfe3f8/ |
| 56 | Glass sex toys | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/aca6f201-01da-4916-82d1-8bbdb6330653/ |
| 57 | Glassy Dildo by NightySix3D | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/f4edeaaa-9ac2-415f-9317-ba99fc938f4e/ |
| 58 | Grave The Day Bundle / Fortnite | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/a6b1430c-b76c-4aa7-bc69-e67f4f67450c/ |
| 59 | Grussy | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/30afe1f3-dacb-4923-9ded-5cd352c32641/ |
| 60 | Gwen Stacy (Marvel) | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/371f85f7-005c-4049-8908-8dcc1b3c4bfa/ |
| 61 | Gwendolyn | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/3ff4ef1b-ffd4-42e5-b633-106b5c2bd59d/ |
| 62 | Halloween Props | prop/other | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/4c275aa6-02e7-471d-a252-df5c6d06b0a0/ |
| 63 | Halloween Themed Sex Toys | toy/prop | yes | SERVED (models.json) | https://smutba.se/project/2098bb65-aefa-41ee-93f2-f95dd1f593fd/ |
| 64 | Hara - OC | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/bc72dec4-49c2-4c1a-b448-8c639955dd18/ |
| 65 | Hellraiser BDSM props | prop/other | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/2f45c38d-6d60-4990-9be9-9c414423d147/ |
| 66 | Hobkobbo's Restraints Props | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/19facdd1-c536-4c51-a679-2fc4aff7b757/ |
| 67 | Hornet (Seytunu) | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/63c7a656-fea0-4f92-bd4e-a7150293674e/ |
| 68 | Horse Cock (add another one to the pile) | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/65d03072-feaa-4e0a-9fa5-8be8b45db2db/ |
| 69 | HorseCock Dildo Flared | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/01c9a46d-dd73-4706-a861-fb5294a48a84/ |
| 70 | Human Cage | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/43f42334-24fa-48c5-8105-329bd7f0e778/ |
| 71 | Illuminate Crusher (Helldivers 2) | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/ccb16f76-48eb-4525-92f7-8ac1a0bbc743/ |
| 72 | Inflatable Anal Beads | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/a1c29e71-581f-4b93-b356-3d386558a253/ |
| 73 | Inflating Plug/Dildo | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/b3265047-0507-48bc-a204-ae9c25f7d50d/ |
| 74 | Interrupting Octopus' Milking Machine | toy/prop | yes | SERVED (models.json) | https://smutba.se/project/f708291d-f53d-4c70-9b31-709caa20b22a/ |
| 75 | JawSFM - Edith Up (Rayman origins) (Fixed) | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/3eb9aebe-064c-4402-b719-291c4e8665df/ |
| 76 | K'Ino | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/92af050d-a6fe-40d4-a441-ca9e104f8b52/ |
| 77 | K3RF: An NSFW Edit | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/8911f734-f969-45b4-b157-d6c2159dab35/ |
| 78 | Kabal Penis | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/9502b782-0944-4e67-b97a-1342fc6e1ff9/ |
| 79 | KabalMystic-Styled King Spade | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/6c7054c3-37bc-45df-9533-3e0d6c1ce7ff/ |
| 80 | KaiRouge | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/aabb9494-e7b3-452c-98bd-6eac61ca5a63/ |
| 81 | Kefla (Scrag Style) | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/f0804c60-946b-4be2-8192-1e33f950d3c2/ |
| 82 | KinoPeach/Wii-fit trainer | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/8fe5624b-66f0-4eef-9e71-9a93cde58781/ |
| 83 | KM Eve and Evan Probe | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/7219066e-6545-462a-af20-e9e8b8cf8ea1/ |
| 84 | KM Gengar | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/9baf37b5-42c6-4650-b083-65ae352277f2/ |
| 85 | KM Rouge (eXcito Proportions Mod) | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/678586ae-f5b9-40f4-8af2-d97f3c1d911a/ |
| 86 | Kyoka Jiro IK+rigify | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/89aa2e17-ddda-48bc-b6fb-69a697bfbe20/ |
| 87 | Laa Laa - Slendytubbies - [Buhonero] | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/443f9681-3448-4eb0-aa6f-ad5bdf533461/ |
| 88 | Lae'zel - (Baldur's Gate 3) | model (character) | NO | SERVED (models.json) | https://smutba.se/project/d441579f-a611-42d9-bfa8-40f50984387d/ |
| 89 | Lestya | model (character) | yes | SERVED (models.json) | https://smutba.se/project/47db3ed6-3b3d-4813-8d17-cd0a43992d5d/ |
| 90 | Lien-Da | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/7e08f456-ff8a-482e-8325-32eff11f10c9/ |
| 91 | Magical handcuffs/Cock ring | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/240b051f-11c2-4f1f-bbf3-4591c6fe745b/ |
| 92 | Magicum Vibrator (HXMc400) + Audio Pack | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/aad883f6-ac49-4fff-815e-9459206b55d9/ |
| 93 | male utimate "Kirill Volkov" WHITEBULL project (OC) | model (character) | yes | SERVED (models.json) | https://smutba.se/project/57e9921b-aaf7-46c4-aff2-850e5c5c3e48/ |
| 94 | Marl Baroque - M Series | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/83f56b6f-65ac-4e7f-a105-8548dbac271f/ |
| 95 | Mass Effect Lube Pack | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/b3e778e5-1d17-4387-9219-38d09d996545/ |
| 96 | Meggy Spletzer(SMG4) | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/7489dd1c-7a98-4bfd-9827-bf2ca1f29ddd/ |
| 97 | Mei - Overwatch(10 skins) | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/47f89590-ae69-420a-a6ea-d4991ab71b10/ |
| 98 | Miasma by BlueRender3D | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/d32a1f86-4d26-48fd-a581-e707764bfb4a/ |
| 99 | Micro-Portals | prop/other | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/aa7f63bd-81c7-4f86-8c76-c50bdfa90833/ |
| 100 | Mina Ashido IK+rigify | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/66512a86-c3c9-4760-8a75-6fa5ec5605a0/ |
| 101 | Miss Danger | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/f2a325e4-c37e-4ab7-a75a-079497a6cd16/ |
| 102 | momo yaoyorozu IK+rigify | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/70abed17-ad86-44ef-ba8f-55a6384ab0a9/ |
| 103 | Monster dildo | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/efb8cb06-90ac-419b-b70d-733abdf3ae5c/ |
| 104 | Monster Dildos Pack | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/03898b72-fad1-47ff-b3ec-87217bf7d543/ |
| 105 | Mortal Kombat 11 - Mileena V1.1.3 | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/b7c6a094-c84d-46d4-9f61-d7a713f2b841/ |
| 106 | Naoe Fujibayashi | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/bb104c9f-243a-46e9-a582-1e7cb61a24ea/ |
| 107 | NaughTyRig (Penetrator update) | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/c278fcf4-1ab6-4ceb-be57-8231a4e7fad7/ |
| 108 | NEW VERSION! Bulma and Maron - Dragon Ball Z | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/c0c7b602-ea0a-46e0-9aed-32c6d8e1111a/ |
| 109 | Nidalee (Wild Rift) | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/7a1d75b9-1607-4ad1-a22b-b13a88b59394/ |
| 110 | Nipple Clamp (Vice Style) | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/6a0a36a4-84a5-4fdb-ba40-ed7e2384cbe3/ |
| 111 | Nyanlathotep (Sucker for Love) | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/943ca25b-3240-4bb8-94a9-06056a5853a7/ |
| 112 | Nyotengu v1.2 | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/d9bb21fc-0408-42c5-b43d-55b67087a556/ |
| 113 | O'Pai | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/7d67b259-0d6a-4d8e-97bd-e1ca4fad61ac/ |
| 114 | Oh my toy | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/b4e15718-f3fe-46ed-b65b-7adad4ef992c/ |
| 115 | OneBarPrison | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/e0b8cfdb-c09e-4187-aad4-c8db2e5a7bbc/ |
| 116 | Overwatch models used in D.va does Overwatch - 12 futas, 1 female all with particle hair | tool/shader | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/736d2598-5184-4386-8e73-5c1e5a7f8af7/ |
| 117 | Overwatch Themed Butt Plugs | toy/prop | yes | SERVED (models.json) | https://smutba.se/project/e487e6fc-c5fe-416e-b0be-c8280ef4d93e/ |
| 118 | Particle: fluid with metaball & Dynamic paint | tool/shader | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/3de0f87d-f222-4087-b0ce-75123fcec635/ |
| 119 | PeaBlaze - OC (PVZ) | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/0936a6d4-4ffc-4084-b795-0fd2ae819fda/ |
| 120 | Pear of Anguish | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/79f4c7e1-6692-44df-bb65-1191f32c02d5/ |
| 121 | Po - Slendytubbies - [Buhonero] | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/a3fa38f3-0a37-40c6-a6e3-a93b72ed8a79/ |
| 122 | Princess Peach Touring Outfit - Mario Kart World | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/bdcabd2f-57cf-4b20-83a9-ead947590061/ |
| 123 | Procedural Material Fishnet with Deformation - Public Release | tool/shader | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/e4d981a7-d7a5-48a9-9f96-6b6bd28130db/ |
| 124 | Procedural Semen for Eevee | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/999ed454-a12a-40e2-a181-10a2f3558930/ |
| 125 | Punishment Pack 1 | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/ebbb89a8-c75b-4370-b8e0-4e4273b661f7/ |
| 126 | PVZ PeaBlaze - 3D Model (18+) | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/da6448eb-9c95-4f60-9fa7-cf459efc2a29/ |
| 127 | Quick Sticky Strings | tool/shader | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/36fdff29-b2b0-498a-b774-740bc0d7ac15/ |
| 128 | Rahkasa (darkcoconutx) [V1.1] | model (character) | yes | SERVED (models.json) | https://smutba.se/project/af750653-20af-4872-b3cb-e132b6464b1e/ |
| 129 | Razzle | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/0fbcdf31-83bb-4fcf-bc06-bccca41029dd/ |
| 130 | RE2 Themed Butt Plugs | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/0c1b08e8-253c-4f72-bb3f-2b0d21f29f46/ |
| 131 | Ready-to-Serve Nipple Pack in 7 Flavors for Blender 2.8 | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/2a51679a-bf1d-459b-b602-0d4f9607c282/ |
| 132 | Rigged IK/FK Dildo | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/462f0b4d-f7d9-479a-abc4-1625b5e47302/ |
| 133 | Rigged Vulva and Anus | model (character) | NO | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/a3f502c0-9faa-4a1d-b71d-fd6c2f5c2558/ |
| 134 | Roe | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/9e2e97b7-e4a7-43cc-ac97-fd357ba81019/ |
| 135 | ROKMC-Chan | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/d4c21fc2-11ab-443a-837b-1041c57bc9a9/ |
| 136 | Roku - God of Nothing (V2.0) | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/22e11cea-6850-46b6-8f44-736f3ef7eb32/ |
| 137 | rouge the bat | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/423a6de8-9bdd-4821-81ac-037f53ca64a2/ |
| 138 | Rouge the Bat | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/792dc32c-5150-4b21-8de6-15aabb5c672f/ |
| 139 | Rouge The Onahole | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/9cae32e6-eba9-4474-803d-b247100d7c44/ |
| 140 | Rumi Usagiyama (Mirko) | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/5854307d-c397-4f33-b5f4-28514d4e0df4/ |
| 141 | Rumi Usagiyama IK+rigify | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/3b60c2cb-19b6-405c-aea1-7f1c447dcc57/ |
| 142 | Saliva&Sticky stuff | tool/shader | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/d7203d91-522b-4f9c-a8cc-0124ad33a0c5/ |
| 143 | Saliva&Sticky Stuff 2 | tool/shader | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/bcbffb69-d0d3-4ed2-b8b4-c21f1c56c94d/ |
| 144 | Servant-Chan - Helldivers 2 | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/4b4c4dc4-34aa-4b50-b93e-2c28a770a5c9/ |
| 145 | Sex Machines | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/c2db0595-c3e5-40c7-83a6-6a6991c5787c/ |
| 146 | She Hulk Futa+Female [NinNinja] | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/6879ef52-462c-4a98-be17-17cdebc09a56/ |
| 147 | Silicone sex toys | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/9fd30523-f438-498c-80c5-56d03f432250/ |
| 148 | Simple Syringe | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/97ea688c-a86f-4400-ba4f-533647056ed7/ |
| 149 | Sonic The Fighters - Honey The Cat (Stylized) | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/cad83fc7-9b64-4ca8-9555-3e49b281049c/ |
| 150 | spikeDk | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/b9a68c99-ebb6-4932-9dd6-1f03bf8f634f/ |
| 151 | Sprite Plushie | prop/other | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/b67a5222-b684-4166-81c3-d52a69fa1e10/ |
| 152 | Strapless Strap-On Dildos | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/e39d9aa1-005c-4a5a-9a85-a936939f2df8/ |
| 153 | Sugar by Dr. Drigg | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/c7470967-94a7-4baf-aa28-22b050038334/ |
| 154 | Sugar by Vibinz_Art | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/1bda9513-f405-4a1c-b975-d39a3a287245/ |
| 155 | Summer Festival V1.5 | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/b40098d6-9b7f-4adc-9ab3-fb817fc9dc76/ |
| 156 | Sybian | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/e1a47946-56fc-46b6-80b3-185673bcd12b/ |
| 157 | T-series Droid Lady - Full Collection | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/0ec79a2c-f2b6-4906-80f9-ca0b7ae2c90b/ |
| 158 | The Biker Couple | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/68d21f89-f51a-4940-9bc3-33014da57ca1/ |
| 159 | The Boss (Metal Gear) Model Remake + 1 Custom Outfit | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/5e6c2f0d-612d-49ad-9517-4deea68164ff/ |
| 160 | Thicc Miss Circle (Blender 4.3) | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/1d8355fa-d8cb-4f41-9414-94a3f9568407/ |
| 161 | Thog (Futurama) | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/c81af644-9867-4749-9afe-5aa8ce1c41b8/ |
| 162 | Tickle Chair | prop/other | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/d3e1d40c-69be-4242-9047-4d9e7e5505ca/ |
| 163 | Tinky Winky - Slendytubbies - [Buhonero] | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/10667cda-7627-43cc-90d3-04fc23f5ab80/ |
| 164 | Toru Hagakure IK+rigify | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/8a9fa8d0-72c0-4848-b359-7b82016bf73f/ |
| 165 | Toybox: Rigged Insertables | toy/prop | yes | LANDED IN REPO (Toybox GLBs, not in models.json) | https://smutba.se/project/d97102bc-f55b-4ff4-abef-fda120463ea5/ |
| 166 | Tristana | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/4705d664-fb1a-46d2-a5d6-e257af0d3188/ |
| 167 | Tsuyu asui IK+rigify | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/22968842-8e37-460c-a3b6-223f1c34a6bd/ |
| 168 | Turanga Leela (Futurama) | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/7c9c31e9-3a81-476d-b167-0fb1a021991b/ |
| 169 | TwistingToxic's Desert Gobbo | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/1303358b-3070-4643-a1f5-e79436b83566/ |
| 170 | Ultimate Cum Library v2 | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/623b84b7-7fe0-4a74-92b1-e28b1695fbbc/ |
| 171 | Ultimate Cum Pack By YudaJuda | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/4e25feb8-1105-423d-9c0f-b3fd53b9ea28/ |
| 172 | Ultimate Plug | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/580481b1-b4fa-4e20-98ad-4b84cd78f11a/ |
| 173 | Uterus and Vaginal Canal from NightySix3D | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/fe292788-de09-4461-8f19-1da0afe4adb3/ |
| 174 | Vaginal Speculum | toy/prop | yes | SERVED (models.json) | https://smutba.se/project/cc036eb5-c08e-4e54-be2e-07dc831aa530/ |
| 175 | Vags Retopo | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/39361394-c1c5-4470-8d03-8e78d93ba4af/ |
| 176 | Venus 5000 | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/49b2203b-5ba2-4898-92b9-d5a9ce1dc742/ |
| 177 | Vibro Egg V2 | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/54057f53-aff0-447a-aa81-2a414966effc/ |
| 178 | Wartenberg Neuro Pin Wheel | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/e03e0eda-ff91-4f38-88ee-30820113218e/ |
| 179 | Wetness Shader | tool/shader | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/69ba5c81-9caa-46fd-9302-71001800a118/ |
| 180 | Widowmaker - Spider v4.6 | model (character) | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/b47d2b44-c636-4732-814d-dadd49dfb65a/ |
| 181 | Widowmaker's buttplug | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/19f91fe5-c0d3-40e3-a6cb-4029197266e1/ |
| 182 | X-ray vagina | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/4cea0a3f-61b9-432a-92b2-bbb141c2db35/ |
| 183 | Yeah!-Chan | model (character) | yes | SERVED (models.json) | https://smutba.se/project/92e60645-c90b-4737-8a94-98bf8f004147/ |
| 184 | Yozik anal balls | toy/prop | yes | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/f5b82366-3977-4c2d-9228-a99089f330ec/ |
| 185 | name not recorded | unknown (no title) | NO | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/8dee9a2f-5bbd-4c5d-aa8c-2b05d794a609/ |
| 186 | name not recorded | unknown (no title) | NO | NOT DOWNLOADED (no file on disk tied to this URL in any record) | https://smutba.se/project/db4a9a52-926c-4b29-a4f1-ae0b3e734528/ |

---

## LIST 2 — The 33 SmutBase URLs in repo records but NOT in the mined chat

Core-collection URLs (favorites and the SmutBase-13 / taste-board / batch-3 sets). These never appear in the mined chat text — they come from the repo todo/queue. Whether Jay sent them in chat before the message store starts (Nov 2 12:54 CST), sent them as screenshots, or agents recovered them by SmutBase search is NOT established from the files — the queue doc only says each URL was "recovered verbatim from an existing record".

| Name | Queue status | Served? | URL |
|---|---|---|---|
| Adri | DOWNLOADED | YES | https://smutba.se/project/e371196e-c8ac-4c48-b9ee-a73450bc474e/ |
| Amazon (Dragon's Crown) | NOT DOWNLOADED | no | https://smutba.se/project/4b1f26cb-2c7a-471b-89cb-6aaeb51019fc/ |
| Astra (Valorant) | DOWNLOADED | YES | https://smutba.se/project/eac7dd0a-873b-4f16-9da0-b7cdac399445/ |
| Bangalore (Apex) | NOT DOWNLOADED | no | https://smutba.se/project/e09f74b3-a9c8-4b6e-8e26-c4f7763829cc/ |
| Blue Diamond | NOT DOWNLOADED | no | https://smutba.se/project/f8436d7e-ada1-4b5f-bd0d-c06288ac0021/ |
| Build-A-Bod Female only | DOWNLOADED | YES | https://smutba.se/project/0b8ceb43-a258-4dbf-b867-e07d500f2d70/ |
| Bulma (lacoux3d) | NOT DOWNLOADED | no | https://smutba.se/project/ebcb24ea-390e-4603-841d-10340977180c/ |
| Conduit | DOWNLOADED | YES | https://smutba.se/project/a575b642-a674-4afe-936b-e2cba9fdc7d7/ |
| Da'ree | NOT DOWNLOADED | no | https://smutba.se/project/f4d5b5ea-6366-47b3-a410-484784a69e2f/ |
| Daldri 2.0 | DOWNLOADED | YES | https://smutba.se/project/4c4e873f-ffe1-4322-bd23-b671b06ac848/ |
| Farnese thicc (small file only) | NOT DOWNLOADED | no | https://smutba.se/project/a83f70d2-5efc-478d-ab74-3a784458437d/ |
| Halloween Special | NOT DOWNLOADED | no | https://smutba.se/project/ead15e47-2bc7-4a25-8fd2-39fbc724cbba/ |
| Helen Parr | NOT DOWNLOADED | no | https://smutba.se/project/26ac3ae3-33a2-4501-b425-e4b2413e9de6/ |
| Hilde | NOT DOWNLOADED | no | https://smutba.se/project/967ea55c-9d51-44a6-a829-994d2dc2bc01/ |
| Jessy 2.0 | DOWNLOADED | YES | https://smutba.se/project/19f608d9-7740-4659-9043-8a2d323db8a5/ |
| Junker Queen (latest only) | NOT DOWNLOADED | no | https://smutba.se/project/82e52f32-fa21-409e-a88d-58533264095c/ |
| Kasumi | DOWNLOADED | YES | https://smutba.se/project/f608229b-c1c6-4ee5-bfdd-1181774fd04e/ |
| Kiriko, original (SultryRenders) | NOT DOWNLOADED | YES - see note | https://smutba.se/project/7ab30c08-4df9-446f-a256-db30c6bfe71e/ | — Queue status is NOT DOWNLOADED, but Kiriko IS served in models.json (Kiriko + Kiriko full rows). Queue note: its file may duplicate #189 Kiriko Blacked - check before any re-download.
| Lifeline (Apex) | NOT DOWNLOADED | no | https://smutba.se/project/f3e9b667-04e6-4907-bdb0-79e2c5ba7262/ |
| Lily | NOT DOWNLOADED | no | https://smutba.se/project/e81f0dce-95c0-48b1-a7c3-b1d3d4438799/ |
| Melanie Hazelton | DOWNLOADED | YES | https://smutba.se/project/53d11e6b-83c5-4113-a923-3caed1ff571b/ |
| Minthara | NOT DOWNLOADED | no | https://smutba.se/project/d9f8b457-16b7-4206-bd88-1700603b3ea8/ |
| Nasira | NOT DOWNLOADED | no | https://smutba.se/project/980f9590-6251-4f90-a5b7-639544b674b0/ |
| Nico Robin | NOT DOWNLOADED | no | https://smutba.se/project/6aeadf7a-9be6-4285-ad47-a0c1abfeb6f6/ |
| Nxyara | NOT DOWNLOADED | no | https://smutba.se/project/0f45faeb-d1c5-4d01-be68-08f12d3ca1a7/ |
| Qhala Blender Upgrade 1.1 | DOWNLOADED | YES | https://smutba.se/project/4c7cfba9-6c9e-47ac-a450-8bd7cda0a52e/ |
| Roxanne Wolf | NOT DOWNLOADED | no | https://smutba.se/project/1a2773b7-8d58-49a7-aece-a250b74238d1/ |
| Sheva Alomar (main file only) | NOT DOWNLOADED | no | https://smutba.se/project/affd62a4-5c29-4603-b579-f98a7c91e8c0/ |
| Thicc Videl | NOT DOWNLOADED | no | https://smutba.se/project/99d607a4-5c19-4c2d-b033-16734171a7f0/ |
| Torin (Thicc Torin + IK Rig) | NOT DOWNLOADED | no | https://smutba.se/project/678fb578-0c8e-4c37-935e-4ff38901d52f/ |
| Ultimate Kiriko, curvy file only | NOT DOWNLOADED | no | https://smutba.se/project/5c11fba8-1a0f-4b8e-a132-1ed48f64382a/ |
| Valkyrie | NOT DOWNLOADED | no | https://smutba.se/project/d8436093-950b-4671-b29d-13a607067340/ |
| Vo | NOT DOWNLOADED | no | https://smutba.se/project/20bf8157-3e5d-4770-ad60-a96c9629d3f3/ |

---

## LIST 3 — The 28 SmutBase URLs found only in workspace records (NOT Jay-pasted chat links)

Found by agents via SmutBase search (rapper search, Bulma+proportions search, animations search) or in browser-task records. Not sent by Jay as chat links.

| Name | Found in | URL |
|---|---|---|
| Hachishakusama | snapshot-titles.json (agent page visit) | https://smutba.se/project/0c334c57-f442-4f72-8fa0-969bac18a790/ |
| Grace | snapshot-titles.json (agent page visit) | https://smutba.se/project/11766c7f-a4d0-4671-b155-9dc3c062da88/ |
| Quiet [Metal Gear Solid V: The Phantom Pain] | snapshot-titles.json (agent page visit) | https://smutba.se/project/16a55ae3-966f-4d3f-aee3-f3b3f946b8b9/ |
| Roku, God of Nothing (original, gifdoozer) - DOWNLOADED 2026-11-04, 662,500,365 B, hash-unverified vs site | memory/2026-11-04.md (browser task 562e1295, SmutBase search find) | https://smutba.se/project/28cddf28-acbe-4b4f-8dab-9af05b71fe5a/ |
| Rupee - Nikke | snapshot-titles.json (agent page visit) | https://smutba.se/project/4108c4d8-a969-427a-be10-2b98a8ccbf4b/ |
| Ashley Graham Customized - Resident Evil 4 | snapshot-titles.json (agent page visit) | https://smutba.se/project/41ebe010-c0a1-4722-b2e0-2e153f8e378c/ |
| Robin ZZZ - Blender 3.6/4.2+ | snapshot-titles.json (agent page visit) | https://smutba.se/project/4e40f585-9568-49d2-abbf-f6aa2f6bb6de/ |
| [Final Fantasy VII Remake] Tifa Lockhart - Version 4 | snapshot-titles.json; memory 2026-11-02 (Bulma+proportions search, NOT downloaded - job stopped at Kyoko) | https://smutba.se/project/69f7b6db-7e04-4d2d-8841-2df8840ecc63/ |
| Haley (in progress) | snapshot-titles.json (animations search 2026-11-03) | https://smutba.se/project/73b2c4e3-b9e8-4f21-a23e-81303171f125/ |
| Amethyst (OctoStash, Steven Universe gem, pink) - Jay said "get that pink one there too" 2026-11-02 while looking at the batch-1 browser tab | memory/2026-11-02.md | https://smutba.se/project/740b9db9-aa30-475b-a4ae-8a791fc15267/ |
| Kyoko Katana | snapshot-titles.json; memory 2026-11-02 (Bulma+proportions search - download BLOCKED at CAPTCHA/CDN, not on disk) | https://smutba.se/project/82dde8ec-ed2f-422d-b9d4-12611c373a83/ |
| Lara Croft - Survivor (G8, Diffeomorphic, Blender 5.1+) | snapshot-titles.json (agent page visit) | https://smutba.se/project/922aff2c-37fe-4d6a-9dad-01cdbe6f39d2/ |
| Gadget base (Octostash Gwen Martin lineage) - provenance-only reference, not downloaded | nsfw-physics-animation-library.md | https://smutba.se/project/9973a9da-c315-4695-aa1e-1a03a0bc5c59/ |
| Batch L dead-page string - almost certainly a MISTRANSCRIPTION: the 186 lists the near-identical a1c29e71-581f-4b93-b356-3d386558a253, which is LIVE (Inflatable Anal Beads, visited in a browser manifest). Do not treat the 4f86 string as a separate dead project without a browser check. | memory/2026-11-02.md (Batch L job 7f77393b) | https://smutba.se/project/a1c29e71-581f-4f86-8c76-c50bdfa90833/ |
| Rigged Vulva and Anus - DEAD, "Page not Found" in browser manifest (near-duplicate of 186 URL a3f502c0-9faa-4a1d-...) | browser manifest + memory/2026-11-03.md | https://smutba.se/project/a3f502c0-9faa-4f82-b71d-fd6c2f5c2558/ |
| Ultimate D.Va - Overwatch | snapshot-titles.json (animations search 2026-11-03) | https://smutba.se/project/a8294404-5b31-4d76-87ef-499e37421a3f/ |
| Dame Aylin the Nightsong - (Baldur's gate 3) | snapshot-titles.json (agent page visit) | https://smutba.se/project/a8401aba-669a-466e-9422-2522c40e75e3/ |
| Female rig used in an animation loop (RuRu / RuRu3DX) - provenance-only reference, not downloaded | nsfw-physics-animation-library.md | https://smutba.se/project/b5bfefd3-6bb1-4291-b2a9-4f68a8006ed4/ |
| Spooki The Busty Ghost Aunt [Hyper Breast Model] (GuacamoleMuffler OC) - DOWNLOADED 2026-11-02, 8.9 MB; served in models.json as Spooki | memory/2026-11-02.md (Bulma+proportions retry) | https://smutba.se/project/b6a58440-7b80-4c28-9cff-7b510cb5c19d/ |
| Filled Condom Rig 1.6 for Blender - DEAD, "Page not Found" in browser manifest (near-duplicate of 186 URL b9ddbbbd-93f6-4664-a3b6-...) | browser manifest + memory/2026-11-03.md | https://smutba.se/project/b9ddbbbd-93f6-4664-a6e3-a93b72ed8a79/ |
| Cissia | snapshot-titles.json (agent page visit) | https://smutba.se/project/c4d17798-d24b-48dc-b4c6-5f1fe2ec4912/ |
| Gadriel (BG3 Angel) | snapshot-titles.json (agent page visit) | https://smutba.se/project/c53057b4-0ec1-45fd-8969-a5534dcbcbc5/ |
| Ayane | snapshot-titles.json (animations search 2026-11-03) | https://smutba.se/project/ccd7daf7-eb93-400e-a0df-4e67d874e58e/ |
| Melusine - FGO | snapshot-titles.json (agent page visit) | https://smutba.se/project/d68000c1-6782-4329-b515-0784d28218cc/ |
| Megan Fox (TheDirtDen, CC BY-NC-ND 4.0, 527 MB) - found by rapper search, NOT downloaded, not a rapper | memory/2026-11-02.md (rapper search) | https://smutba.se/project/de721ed2-e9df-40e1-b683-7e3cf6242268/ |
| She-Hulk | snapshot-titles.json (agent page visit) | https://smutba.se/project/e4930e84-76ab-4974-8543-4b1a37d7465f/ |
| Definitive Arcee - Transformers Prime (V1.4) | snapshot-titles.json (agent page visit) | https://smutba.se/project/e7428115-a5ec-4ee3-b86c-ebe2cb47804a/ |
| Lady Annalie (My Dystopian Robot Girlfriend) - DOWNLOADED 2026-11-02, 43.7 MB; NOT in models.json (downloaded only, never served) | memory/2026-11-02.md (Bulma+proportions retry) | https://smutba.se/project/f1e809ef-be7b-49e2-bf4e-592f01436e4e/ |

---

## LIST 4 — Toys: 35 named rows, 0 URLs recovered

Source: `~/workspace/toys-environments-queue-2026-11-03/queue.json`. All 35 are NOT DOWNLOADED in that file. (Toybox T6 is the exception in reality: its 14 files were downloaded and 13 GLBs landed — the queue file still says NOT DOWNLOADED.)

| Lane | Name | Status | URL |
|---|---|---|---|
| T1 | Simple Dildo / Vibrator (item 22) | NOT DOWNLOADED | URL NOT RECOVERED |
| T2 | Hitachi Magic Wand (item 20) | NOT DOWNLOADED | URL NOT RECOVERED |
| T3 | dildo bat (item 29) | NOT DOWNLOADED | URL NOT RECOVERED |
| T4 | Just Handcuffs (item 11) | NOT DOWNLOADED | URL NOT RECOVERED |
| T5 | Rigged IK/FK Dildo (item 26) | NOT DOWNLOADED | URL NOT RECOVERED |
| T6 | Toybox: Rigged Insertables | NOT DOWNLOADED | URL NOT RECOVERED |
| T7 | The Collective Fleshlight | NOT DOWNLOADED | URL NOT RECOVERED |
| T8 | BDSM Vinny Collection | NOT DOWNLOADED | URL NOT RECOVERED |
| T9 | Good Dragon Dongers | NOT DOWNLOADED | URL NOT RECOVERED |
| T10 | Rectal Trifecta: Rigged Anal Insertables | NOT DOWNLOADED | URL NOT RECOVERED |
| T11 | Demon Dildo and Onahole | NOT DOWNLOADED | URL NOT RECOVERED |
| T12 | Interrupting Octopus' Milking Machine | NOT DOWNLOADED | URL NOT RECOVERED |
| T13 | Real Fake Vagina V1.1.3 - Rigged | NOT DOWNLOADED | URL NOT RECOVERED |
| T14 | Sex Toys | NOT DOWNLOADED | URL NOT RECOVERED |
| T15 | Overwatch Buttplug for Blender | NOT DOWNLOADED | URL NOT RECOVERED |
| T16 | Just Handcuffs | NOT DOWNLOADED | URL NOT RECOVERED |
| T17 | Cyberpunk 2077 Fleshlight | NOT DOWNLOADED | URL NOT RECOVERED |
| T18 | Lewd Toys Pack | NOT DOWNLOADED | URL NOT RECOVERED |
| T19 | Rigged Spreader bar (Updated by Crute) | NOT DOWNLOADED | URL NOT RECOVERED |
| T20 | alice chastity devices - captus. | NOT DOWNLOADED | URL NOT RECOVERED |
| T21 | Lara's butt plug | NOT DOWNLOADED | URL NOT RECOVERED |
| T22 | IK/FK Hybrid Dildo Rig | NOT DOWNLOADED | URL NOT RECOVERED |
| T23 | All Cyberpunk Adult Toys | NOT DOWNLOADED | URL NOT RECOVERED |
| T24 | Glass sex toys | NOT DOWNLOADED | URL NOT RECOVERED |
| T25 | Hitachi Magic Wand | NOT DOWNLOADED | URL NOT RECOVERED |
| T26 | Magicum Vibrator (HXMc400) + Audio Pack | NOT DOWNLOADED | URL NOT RECOVERED |
| T27 | Simple Dildo / Vibrator | NOT DOWNLOADED | URL NOT RECOVERED |
| T28 | Halloween Themed Sex Toys | NOT DOWNLOADED | URL NOT RECOVERED |
| T29 | Sex Machine | NOT DOWNLOADED | URL NOT RECOVERED |
| T30 | Silicone sex toys | NOT DOWNLOADED | URL NOT RECOVERED |
| T31 | Rigged IK/FK Dildo | NOT DOWNLOADED | URL NOT RECOVERED |
| T32 | Sex Machines | NOT DOWNLOADED | URL NOT RECOVERED |
| T33 | Mercy Dildo Broom | NOT DOWNLOADED | URL NOT RECOVERED |
| T34 | dildo bat | NOT DOWNLOADED | URL NOT RECOVERED |
| T35 | Monster Dildos Pack | NOT DOWNLOADED | URL NOT RECOVERED |

### Toybox — the 13 landed items (source: Toybox: Rigged Insertables, crute, CC BY-SA 4.0)

- BaseballBat
- BenWa
- CokeBottle
- CokeCan
- Corncob
- DoggyDong
- DoubleEnder
- FloorDildo
- HairBrush
- HorseDilder
- LubeTube
- MagicWand
- Sharpie

Source URL: https://smutba.se/project/d97102bc-f55b-4ff4-abef-fda120463ea5/
Note: Toybox: Rigged Insertables, creator crute, CC BY-SA 4.0 (per 2026-11-03 search note). 14 source .blend files; 13 work blends in ~/workspace/gap-fill-work/work/toybox/ (BaseballBat, BenWa, CokeBottle, CokeCan, Corncob, DoggyDong, DoubleEnder, FloorDildo, HairBrush, HorseDilder, LubeTube, MagicWand, Sharpie); 13 phone GLBs landed in repo (13,269,396 B) but NOT registered in content/models.json, so not on the site menu.

---

## LIST 5 — Environments: 10 slots, 0 URLs, 0 downloaded

| Lane | Name | Status | URL |
|---|---|---|---|
| E1 | Infected_Heart — Boxing Ring | NOT DOWNLOADED | URL NOT RECOVERED |
| E2 | Infected_Heart — Concert Stage | NOT DOWNLOADED | URL NOT RECOVERED |
| E3 | Infected_Heart — Sandy Beach | NOT DOWNLOADED | URL NOT RECOVERED |
| E4 | Infected_Heart — Stony Beach | NOT DOWNLOADED | URL NOT RECOVERED |
| E5 | Mucki's House | NOT DOWNLOADED | URL NOT RECOVERED |
| E6 | NOT RECOVERED | NOT DOWNLOADED | URL NOT RECOVERED |
| E7 | NOT RECOVERED | NOT DOWNLOADED | URL NOT RECOVERED |
| E8 | NOT RECOVERED | NOT DOWNLOADED | URL NOT RECOVERED |
| E9 | NOT RECOVERED | NOT DOWNLOADED | URL NOT RECOVERED |
| E10 | NOT RECOVERED | NOT DOWNLOADED | URL NOT RECOVERED |

---

## LIST 6 — The repo todo: all 200 queue-v2 names

Source: `~/workspace/get-them-all-100-queue-v2/queue.json`. 32 DOWNLOADED, 168 NOT DOWNLOADED, 151 URL NOT RECOVERED. This is the list Jay's "way more than 38" points at: most of these names were never given a URL in any record, so they could never be downloaded.

| # | Name | Status | URL |
|---|---|---|---|
| 1 | Grussy rig_tools | NOT DOWNLOADED | URL NOT RECOVERED |
| 2 | Wetness Shader node group only | DOWNLOADED | URL NOT RECOVERED |
| 3 | CandyShop candycorn | DOWNLOADED | URL NOT RECOVERED |
| 4 | Cum Geometry v3 | DOWNLOADED | URL NOT RECOVERED |
| 5 | Fishnet Material | NOT DOWNLOADED | URL NOT RECOVERED |
| 6 | CandyShop lollipop | NOT DOWNLOADED | URL NOT RECOVERED |
| 7 | Toybox: Rigged Insertables | NOT DOWNLOADED | https://smutba.se/project/d97102bc-f55b-4ff4-abef-fda120463ea5/ |
| 8 | NaughTyRig | NOT DOWNLOADED | https://smutba.se/project/c278fcf4-1ab6-4ceb-be57-8231a4e7fad7/ |
| 9 | Speculum | DOWNLOADED | URL NOT RECOVERED |
| 10 | CandyShop candycane | NOT DOWNLOADED | URL NOT RECOVERED |
| 11 | CandyShop popsicle | NOT DOWNLOADED | URL NOT RECOVERED |
| 12 | GoldenThumbs Feminine Humanoid Base Mesh | DOWNLOADED | https://opengameart.org/content/feminine-humanoid-base-mesh |
| 13 | [NULL] 2.0 | NOT DOWNLOADED | URL NOT RECOVERED |
| 14 | Fusta | DOWNLOADED | URL NOT RECOVERED |
| 15 | Yeah!-Chan gal | DOWNLOADED | URL NOT RECOVERED |
| 16 | Overwatch Themed Butt Plugs (OWTBP) | DOWNLOADED | URL NOT RECOVERED |
| 17 | Yeah!-Chan boy file | DOWNLOADED | URL NOT RECOVERED |
| 18 | Laa Laa (Slendytubbies) | NOT DOWNLOADED | URL NOT RECOVERED |
| 19 | Metaball Squirt (metaballFluid_Squirt_v1.01) | NOT DOWNLOADED | URL NOT RECOVERED |
| 20 | Nyotengu v1.2 | NOT DOWNLOADED | https://smutba.se/project/d9bb21fc-0408-42c5-b43d-55b67087a556/ |
| 21 | Dipsy (Slendytubbies) | NOT DOWNLOADED | URL NOT RECOVERED |
| 22 | Rouge The Onahole | NOT DOWNLOADED | URL NOT RECOVERED |
| 23 | Tinky Winky (Slendytubbies) | NOT DOWNLOADED | URL NOT RECOVERED |
| 24 | Nico Robin | NOT DOWNLOADED | https://smutba.se/project/6aeadf7a-9be6-4285-ad47-a0c1abfeb6f6/ |
| 25 | K3RF (extra textures landed; main file missing) | NOT DOWNLOADED | URL NOT RECOVERED |
| 26 | Build-A-Bod Female only | DOWNLOADED | https://smutba.se/project/0b8ceb43-a258-4dbf-b867-e07d500f2d70/ |
| 27 | Metaball cum | NOT DOWNLOADED | URL NOT RECOVERED |
| 28 | Teeth and Tongue Mesh Pack | NOT DOWNLOADED | URL NOT RECOVERED |
| 29 | Kabal Penis | NOT DOWNLOADED | URL NOT RECOVERED |
| 30 | Po (Slendytubbies) | NOT DOWNLOADED | URL NOT RECOVERED |
| 31 | Amy rose (leonite) | NOT DOWNLOADED | URL NOT RECOVERED |
| 32 | Widowmaker Spider v4.6 | NOT DOWNLOADED | https://smutba.se/project/b47d2b44-c636-4732-814d-dadd49dfb65a/ |
| 33 | Rumi Usagiyama IK+Rigify (leonite) | NOT DOWNLOADED | URL NOT RECOVERED |
| 34 | Fluid Painter NSFW | NOT DOWNLOADED | https://smutba.se/project/91fca296-c230-459e-b745-00ae0fed1684/ |
| 35 | Core Chan | NOT DOWNLOADED | URL NOT RECOVERED |
| 36 | Spooki | DOWNLOADED | URL NOT RECOVERED |
| 37 | Allay Minecraft | NOT DOWNLOADED | URL NOT RECOVERED |
| 38 | Dr. Drigg Fortnite Female Base | NOT DOWNLOADED | URL NOT RECOVERED |
| 39 | Halloween Themed Sex Toys (HTST) | DOWNLOADED | URL NOT RECOVERED |
| 40 | Halloween Themed Sex Toys 2 (HTST2) | DOWNLOADED | URL NOT RECOVERED |
| 41 | Rahkasa | DOWNLOADED | URL NOT RECOVERED |
| 42 | Halloween Themed Sex Toys 3 (HTST3) | NOT DOWNLOADED | URL NOT RECOVERED |
| 43 | rouge the bat (leonite) | NOT DOWNLOADED | URL NOT RECOVERED |
| 44 | Thicc Miss Circle | NOT DOWNLOADED | URL NOT RECOVERED |
| 45 | Astra (Valorant) | DOWNLOADED | https://smutba.se/project/eac7dd0a-873b-4f16-9da0-b7cdac399445/ |
| 46 | Human Cage | NOT DOWNLOADED | URL NOT RECOVERED |
| 47 | Mina Ashido | NOT DOWNLOADED | URL NOT RECOVERED |
| 48 | Charmcaster | NOT DOWNLOADED | URL NOT RECOVERED |
| 49 | Edith Up | NOT DOWNLOADED | URL NOT RECOVERED |
| 50 | Ultimate Cum Library v2 | NOT DOWNLOADED | https://smutba.se/project/623b84b7-7fe0-4a74-92b1-e28b1695fbbc/ |
| 51 | Honey The Cat Stylized | NOT DOWNLOADED | URL NOT RECOVERED |
| 52 | Halloween Themed Sex Toys 4 (HTST4) | NOT DOWNLOADED | URL NOT RECOVERED |
| 53 | KM Eve and Evan Probe | NOT DOWNLOADED | URL NOT RECOVERED |
| 54 | Nicole (thick hourglass) | NOT DOWNLOADED | URL NOT RECOVERED |
| 55 | King Spade | NOT DOWNLOADED | URL NOT RECOVERED |
| 56 | Domina 1.0 | NOT DOWNLOADED | https://smutba.se/project/80a1c99e-9ec7-43fc-90d8-b1b8c6eec861/ |
| 57 | Jessy 2.0 | DOWNLOADED | https://smutba.se/project/19f608d9-7740-4659-9043-8a2d323db8a5/ |
| 58 | Tsunade | NOT DOWNLOADED | URL NOT RECOVERED |
| 59 | Roxanne Wolf | NOT DOWNLOADED | https://smutba.se/project/1a2773b7-8d58-49a7-aece-a250b74238d1/ |
| 60 | Tsuyu Asui | NOT DOWNLOADED | URL NOT RECOVERED |
| 61 | The Wolf + Rig, Werewolf version (GLB) | DOWNLOADED | URL NOT RECOVERED |
| 62 | The Wolf + Rig, Women's version | DOWNLOADED | URL NOT RECOVERED |
| 63 | Milking machine v1.03 | DOWNLOADED | URL NOT RECOVERED |
| 64 | Milking machine v1.02 | DOWNLOADED | URL NOT RECOVERED |
| 65 | Kyoko | NOT DOWNLOADED | URL NOT RECOVERED |
| 66 | Lady Annalie (Ann v1.11 Public) | DOWNLOADED | URL NOT RECOVERED |
| 67 | KM Gengar | NOT DOWNLOADED | URL NOT RECOVERED |
| 68 | Kyoka Jiro | NOT DOWNLOADED | URL NOT RECOVERED |
| 69 | Blender Studio Human Base Meshes (female only) | DOWNLOADED | https://www.blender.org/download/demo-files/#assets |
| 70 | Rumi Usagiyama / Mirko (kirigame_5) | NOT DOWNLOADED | URL NOT RECOVERED |
| 71 | Carnage Marvel Tokon | NOT DOWNLOADED | URL NOT RECOVERED |
| 72 | Amy the Hedgehog v2 | NOT DOWNLOADED | URL NOT RECOVERED |
| 73 | Harley Quinn G&M | NOT DOWNLOADED | URL NOT RECOVERED |
| 74 | Danica | NOT DOWNLOADED | URL NOT RECOVERED |
| 75 | Helen Parr | NOT DOWNLOADED | https://smutba.se/project/26ac3ae3-33a2-4501-b425-e4b2413e9de6/ |
| 76 | Momo Yaoyorozu IK+Rigify | NOT DOWNLOADED | URL NOT RECOVERED |
| 77 | Cheelai | NOT DOWNLOADED | URL NOT RECOVERED |
| 78 | Yor Forger + Bond | NOT DOWNLOADED | URL NOT RECOVERED |
| 79 | Meggy Spletzer | NOT DOWNLOADED | URL NOT RECOVERED |
| 80 | Cream The Rabbit W/ Rouge Suit | NOT DOWNLOADED | URL NOT RECOVERED |
| 81 | Farnese thicc (small file only) | NOT DOWNLOADED | https://smutba.se/project/a83f70d2-5efc-478d-ab74-3a784458437d/ |
| 82 | Miasma | NOT DOWNLOADED | URL NOT RECOVERED |
| 83 | KM Rouge Proportions Mod | NOT DOWNLOADED | URL NOT RECOVERED |
| 84 | Kirill Volkov | NOT DOWNLOADED | URL NOT RECOVERED |
| 85 | Lifeline (Apex) | NOT DOWNLOADED | https://smutba.se/project/f3e9b667-04e6-4907-bdb0-79e2c5ba7262/ |
| 86 | Torin (Thicc Torin + IK Rig) | NOT DOWNLOADED | https://smutba.se/project/678fb578-0c8e-4c37-935e-4ff38901d52f/ |
| 87 | Android 18 | NOT DOWNLOADED | URL NOT RECOVERED |
| 88 | PVZ PeaBlaze | NOT DOWNLOADED | URL NOT RECOVERED |
| 89 | Servant-Chan | NOT DOWNLOADED | URL NOT RECOVERED |
| 90 | Tickle Chair | NOT DOWNLOADED | URL NOT RECOVERED |
| 91 | Makima | NOT DOWNLOADED | URL NOT RECOVERED |
| 92 | Marge Simpson | NOT DOWNLOADED | URL NOT RECOVERED |
| 93 | Thicc Videl | NOT DOWNLOADED | https://smutba.se/project/99d607a4-5c19-4c2d-b033-16734171a7f0/ |
| 94 | Daldri 2.0 | DOWNLOADED | https://smutba.se/project/4c4e873f-ffe1-4322-bd23-b671b06ac848/ |
| 95 | Qhala Blender Upgrade 1.1 | DOWNLOADED | https://smutba.se/project/4c7cfba9-6c9e-47ac-a450-8bd7cda0a52e/ |
| 96 | Robot Policewoman | NOT DOWNLOADED | URL NOT RECOVERED |
| 97 | KaiRouge | NOT DOWNLOADED | URL NOT RECOVERED |
| 98 | Amazon (Dragon's Crown) | NOT DOWNLOADED | https://smutba.se/project/4b1f26cb-2c7a-471b-89cb-6aaeb51019fc/ |
| 99 | O'Pai | NOT DOWNLOADED | URL NOT RECOVERED |
| 100 | Roku God of Nothing | NOT DOWNLOADED | URL NOT RECOVERED |
| 101 | Amethyst (the pink one, v1.0.1) | NOT DOWNLOADED | URL NOT RECOVERED |
| 102 | Sheva Alomar (main file only) | NOT DOWNLOADED | https://smutba.se/project/affd62a4-5c29-4603-b579-f98a7c91e8c0/ |
| 103 | KinoPeach / Wii-fit trainer | NOT DOWNLOADED | https://smutba.se/project/8fe5624b-66f0-4eef-9e71-9a93cde58781/ |
| 104 | spikeDk | NOT DOWNLOADED | URL NOT RECOVERED |
| 105 | Ghostface Female | NOT DOWNLOADED | URL NOT RECOVERED |
| 106 | Shego | NOT DOWNLOADED | URL NOT RECOVERED |
| 107 | Meriem | NOT DOWNLOADED | URL NOT RECOVERED |
| 108 | Hilde | NOT DOWNLOADED | https://smutba.se/project/967ea55c-9d51-44a6-a829-994d2dc2bc01/ |
| 109 | Kiriko, original (SultryRenders) | NOT DOWNLOADED | https://smutba.se/project/7ab30c08-4df9-446f-a256-db30c6bfe71e/ |
| 110 | Kiriko Blacked | DOWNLOADED | URL NOT RECOVERED |
| 111 | Halloween Special | NOT DOWNLOADED | https://smutba.se/project/ead15e47-2bc7-4a25-8fd2-39fbc724cbba/ |
| 112 | Naoe Fujibayashi | NOT DOWNLOADED | URL NOT RECOVERED |
| 113 | Ultimate Kiriko, curvy file only | NOT DOWNLOADED | https://smutba.se/project/5c11fba8-1a0f-4b8e-a132-1ed48f64382a/ |
| 114 | Sigrid | NOT DOWNLOADED | URL NOT RECOVERED |
| 115 | Sable Ward (main only) | NOT DOWNLOADED | URL NOT RECOVERED |
| 116 | Minthara | NOT DOWNLOADED | https://smutba.se/project/d9f8b457-16b7-4206-bd88-1700603b3ea8/ |
| 117 | She Hulk Futa+Female (NinNinja) | NOT DOWNLOADED | URL NOT RECOVERED |
| 118 | Rouge the Bat (nottanj) | NOT DOWNLOADED | URL NOT RECOVERED |
| 119 | Nxyara | NOT DOWNLOADED | https://smutba.se/project/0f45faeb-d1c5-4d01-be68-08f12d3ca1a7/ |
| 120 | Pharah v2.0 | NOT DOWNLOADED | https://smutba.se/project/ef1e3c65-af73-4ade-b710-c0f071aba470/ |
| 121 | MPFB system assets | DOWNLOADED | https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip |
| 122 | Anal Candle Holder | NOT DOWNLOADED | URL NOT RECOVERED |
| 123 | Blue Diamond | NOT DOWNLOADED | https://smutba.se/project/f8436d7e-ada1-4b5f-bd0d-c06288ac0021/ |
| 124 | Da'ree | NOT DOWNLOADED | https://smutba.se/project/f4d5b5ea-6366-47b3-a410-484784a69e2f/ |
| 125 | K/DA Ahri | NOT DOWNLOADED | URL NOT RECOVERED |
| 126 | Cydney | NOT DOWNLOADED | URL NOT RECOVERED |
| 127 | Tifa (main file only) | NOT DOWNLOADED | URL NOT RECOVERED |
| 128 | D.va set (Overwatch models used in D.va does Overwatch) | NOT DOWNLOADED | https://smutba.se/project/736d2598-5184-4386-8e73-5c1e5a7f8af7/ |
| 129 | Colette Tatou 2.0 | NOT DOWNLOADED | URL NOT RECOVERED |
| 130 | Summer Festival Sombra | NOT DOWNLOADED | URL NOT RECOVERED |
| 131 | Bangalore (Apex) | NOT DOWNLOADED | https://smutba.se/project/e09f74b3-a9c8-4b6e-8e26-c4f7763829cc/ |
| 132 | Thog | NOT DOWNLOADED | URL NOT RECOVERED |
| 133 | K'Ino | NOT DOWNLOADED | URL NOT RECOVERED |
| 134 | Bellara | NOT DOWNLOADED | URL NOT RECOVERED |
| 135 | Adri | DOWNLOADED | https://smutba.se/project/e371196e-c8ac-4c48-b9ee-a73450bc474e/ |
| 136 | Kasumi | DOWNLOADED | https://smutba.se/project/f608229b-c1c6-4ee5-bfdd-1181774fd04e/ |
| 137 | Melanie Hazelton | DOWNLOADED | https://smutba.se/project/53d11e6b-83c5-4113-a923-3caed1ff571b/ |
| 138 | Lien-Da | NOT DOWNLOADED | URL NOT RECOVERED |
| 139 | Lae'zel (BG3) | DOWNLOADED | https://smutba.se/project/d441579f-a611-42d9-bfa8-40f50984387d/ |
| 140 | Follie | NOT DOWNLOADED | URL NOT RECOVERED |
| 141 | Leifang | NOT DOWNLOADED | URL NOT RECOVERED |
| 142 | Mesa Heirloom | NOT DOWNLOADED | URL NOT RECOVERED |
| 143 | Dame Aylin, normal ONLY | NOT DOWNLOADED | URL NOT RECOVERED |
| 144 | Ashe | NOT DOWNLOADED | URL NOT RECOVERED |
| 145 | Nasira | NOT DOWNLOADED | https://smutba.se/project/980f9590-6251-4f90-a5b7-639544b674b0/ |
| 146 | Dara-San | NOT DOWNLOADED | https://smutba.se/project/864de61e-e81f-406e-8922-018106660026/ |
| 147 | Junker Queen (latest only) | NOT DOWNLOADED | https://smutba.se/project/82e52f32-fa21-409e-a88d-58533264095c/ |
| 148 | Bulma (lacoux3d) | NOT DOWNLOADED | https://smutba.se/project/ebcb24ea-390e-4603-841d-10340977180c/ |
| 149 | Elsa Firebox | NOT DOWNLOADED | URL NOT RECOVERED |
| 150 | Hong Meiling BF | NOT DOWNLOADED | URL NOT RECOVERED |
| 151 | Chun-li Summer | DOWNLOADED | https://smutba.se/project/dbcad576-a02a-4573-ae7e-6ae8558d6c80/ |
| 152 | Bulma NEW V2 + Old (banchouforte) | NOT DOWNLOADED | URL NOT RECOVERED |
| 153 | Nicole Watterson | NOT DOWNLOADED | URL NOT RECOVERED |
| 154 | Chi-Chi and Videl REMAKE | NOT DOWNLOADED | URL NOT RECOVERED |
| 155 | Conduit | DOWNLOADED | https://smutba.se/project/a575b642-a674-4afe-936b-e2cba9fdc7d7/ |
| 156 | Valkyrie | NOT DOWNLOADED | https://smutba.se/project/d8436093-950b-4671-b29d-13a607067340/ |
| 157 | Amy Wong | NOT DOWNLOADED | URL NOT RECOVERED |
| 158 | Mei (Overwatch) | NOT DOWNLOADED | URL NOT RECOVERED |
| 159 | She-Hulk (Digital Hell) | NOT DOWNLOADED | URL NOT RECOVERED |
| 160 | Vo | NOT DOWNLOADED | https://smutba.se/project/20bf8157-3e5d-4770-ad60-a96c9629d3f3/ |
| 161 | Yennefer | NOT DOWNLOADED | URL NOT RECOVERED |
| 162 | Mileena | NOT DOWNLOADED | URL NOT RECOVERED |
| 163 | Widowmaker All-in-One | NOT DOWNLOADED | URL NOT RECOVERED |
| 164 | Mercy All-in-One | NOT DOWNLOADED | URL NOT RECOVERED |
| 165 | Symmetra | NOT DOWNLOADED | URL NOT RECOVERED |
| 166 | Yoruichi | NOT DOWNLOADED | URL NOT RECOVERED |
| 167 | Jessica Rabbit | NOT DOWNLOADED | URL NOT RECOVERED |
| 168 | Ahsoka Tano | NOT DOWNLOADED | URL NOT RECOVERED |
| 169 | Lily | NOT DOWNLOADED | https://smutba.se/project/e81f0dce-95c0-48b1-a7c3-b1d3d4438799/ |
| 170 | Crusher | NOT DOWNLOADED | URL NOT RECOVERED |
| 171 | Hara | NOT DOWNLOADED | URL NOT RECOVERED |
| 172 | Droid Lady | NOT DOWNLOADED | URL NOT RECOVERED |
| 173 | Marl | NOT DOWNLOADED | URL NOT RECOVERED |
| 174 | PeaBlaze (Batch B) | NOT DOWNLOADED | URL NOT RECOVERED |
| 175 | Leela | NOT DOWNLOADED | URL NOT RECOVERED |
| 176 | Kefla | NOT DOWNLOADED | URL NOT RECOVERED |
| 177 | Biker Couple | NOT DOWNLOADED | URL NOT RECOVERED |
| 178 | Miss Danger | NOT DOWNLOADED | URL NOT RECOVERED |
| 179 | Hornet | NOT DOWNLOADED | URL NOT RECOVERED |
| 180 | The Boss Remake | NOT DOWNLOADED | URL NOT RECOVERED |
| 181 | ROKMC-Chan | NOT DOWNLOADED | URL NOT RECOVERED |
| 182 | Slaanesh prop | NOT DOWNLOADED | URL NOT RECOVERED |
| 183 | Desert Gobbo | NOT DOWNLOADED | URL NOT RECOVERED |
| 184 | Sugar (Batch E) | NOT DOWNLOADED | URL NOT RECOVERED |
| 185 | Toru Hagakure | NOT DOWNLOADED | URL NOT RECOVERED |
| 186 | Hellraiser props | NOT DOWNLOADED | URL NOT RECOVERED |
| 187 | Grave bundle | NOT DOWNLOADED | URL NOT RECOVERED |
| 188 | Nyanlathotep | NOT DOWNLOADED | URL NOT RECOVERED |
| 189 | Hobkobbo props | NOT DOWNLOADED | URL NOT RECOVERED |
| 190 | Princess Peach Touring | NOT DOWNLOADED | URL NOT RECOVERED |
| 191 | Mikiko/Kaito Duo | NOT DOWNLOADED | URL NOT RECOVERED |
| 192 | Sugar Dr. Drigg | NOT DOWNLOADED | URL NOT RECOVERED |
| 193 | Quick Sticky Strings | NOT DOWNLOADED | URL NOT RECOVERED |
| 194 | Tristana | NOT DOWNLOADED | URL NOT RECOVERED |
| 195 | Nidalee | NOT DOWNLOADED | URL NOT RECOVERED |
| 196 | Thick Female base (Sketchfab) | NOT DOWNLOADED | URL NOT RECOVERED |
| 197 | Thick females base (Sketchfab) | NOT DOWNLOADED | URL NOT RECOVERED |
| 198 | Low Poly Female (Sketchfab) | NOT DOWNLOADED | URL NOT RECOVERED |
| 199 | Nicki Minaj (Sketchfab) | NOT DOWNLOADED | URL NOT RECOVERED |
| 200 | Megan Thee Stallion Avatar (Sketchfab) | NOT DOWNLOADED | URL NOT RECOVERED |

---

## Other URLs Jay sent in chat (not models/toys/envs)

- **Facebook videos:** 219 unique share codes / reel IDs (videos for mocap, not models). Tracked in `~/workspace/mocap-library/MASTER-INDEX.json` (376 entries, 241 tracked / 135 failed).
- **TeraBox shares:**
  - https://1024terabox.com/s/1OzAuisCmjj4nrYzd61dfXQ (2026-11-02 16:17)
  - https://1024terabox.com/s/1zsJWKg3jrTFw_4tSeKbi7A (2026-11-02 16:23)
  - https://1024terabox.com/s/1bWVz_Nf2ZDGYeRg3zXAhLw (2026-11-04 21:47; 16 files, 31.1 MB: 5 mp4, 3 gif, 8 jpeg; 0/16 downloaded, both routes failed)
- **Sketchfab:**
  - https://sketchfab.com/3d-models/the-wolf-rig-blender-womens-version-35c8a811537a4969860f2629357100f8 (2026-11-02 15:00; served in models.json as Wolf womens / Wolf werewolf)
- **Google share links (research, not models):**
  - https://share.google/zsGhk3Hfx6n0ytYI4 (2026-11-02 15:00, with the Sketchfab wolf link)
  - https://share.google/HsrLA9siqQ56ZGxjI (2026-11-03 07:55, FDown)
  - https://share.google/xFXsJdTlzhmOLhLKu (2026-11-03 11:45, G2A game list)
  - https://share.google/UsizqHpIJHQOlIa5u (2026-11-03 11:45, LEWDzone game list)
  - https://share.google/GYZ8NT13LzHDMKGSQ (2026-11-03 11:45, game-list research)
  - https://share.google/nBBwjXG8ZcmH4gIDw (2026-11-03 11:45, game-list research)
  - https://share.google/XA6JJZkCsu8GttZic (2026-11-04 08:49, FDown)
- **Other:**
  - https://x.com/bedras/status/2118032735096787387 (2026-11-05, video 463, FAILED)
  - https://www.masturhub.com/videos/109026/cute-girl-gets-turned-on-by-a-cucumber-and-giving-it-a-blowjob-like-it-s-your-dick/ (cucumber object mocap, TRACKED)
  - https://www.youtube.com/watch?v=6Ubmg-NUPaU (Honey Select 2 / Koikatsu modding video, research link inside a pasted research dump, 2026-11-02)

---

## What is missing where (plain summary)

1. **151 todo items have a name but no URL** (queue v2). They cannot be downloaded until the URL is recovered or Jay re-sends it. List 6 above names all of them.
2. **172 of the 186 chat URLs have no file on disk tied to the URL in any record.** Their pages were visited (180/186) but a visit is not a download. The browser-downloads folder holds 214 files (6.67 GB) from the Nov 3–4 sessions, mostly from this set, but with no per-URL ledger.
3. **35 named toys, 0 URLs, 0 downloaded.** Only the Toybox (13 GLBs) and the 8 props in models.json ever landed as toys.
4. **10 environment slots, 0 URLs, 0 downloaded.** 5 named, 5 not even named.
5. **24 of the 33 core-collection URLs are NOT DOWNLOADED** — including Nico Robin, Roxanne Wolf, Helen Parr, Torin, Thicc Videl, Minthara, Nxyara, Junker Queen, Bulma (lacoux3d), Valkyrie, Vo, Lily, Hilde, Nasira, Farnese, Sheva Alomar, Lifeline, Bangalore, Amazon, Blue Diamond, Da'ree, Ultimate Kiriko (curvy), Halloween Special.
6. **The 186 has zero confirmed dead pages.** The 2 genuinely dead pages sit outside it (near-duplicate UUIDs); 2 more "dead" reports were mistranscribed URLs whose real pages are live.
7. **Nov 1 sends: no record found anywhere.** Nothing in the message store, memory, or workspace predates Nov 2 12:54 CST.

## Sources

- runtime.messages (PostgreSQL) - user messages 2026-11-02 12:54 CST to 2026-11-05 07:37 CST
- ~/workspace/failed-unverified-2026-11-03/smutbase-user-sent.json
- ~/workspace/get-all-in-work/smutbase-download-queue.json + smutbase-inventory.md
- ~/workspace/get-them-all-100-queue-v2/queue.json + queue.md
- ~/workspace/toys-environments-queue-2026-11-03/queue.json
- ~/workspace/failed-unverified-2026-11-03/snapshot-titles.json
- ~/workspace/.hatch-browser/snapshots/*/manifest.json (1,944 manifests)
- ~/memory/2026-11-02.md, 2026-11-03.md, 2026-11-04.md, ~/memory/bank/world.md
- GitHub mhvnsnt/physics-playground-pwa content/models.json @ e008a96 and @ 96aef375
- ~/workspace/browser_downloads (14 sessions, 214 files)
- ~/workspace/all-models-fix/audit/full-bones-skin-texture-audit.json (37 rows)
- ~/workspace/nsfw-physics-animation-library.md
