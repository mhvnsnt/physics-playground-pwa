# STORAGE MANIFEST — Megami face/body line (2026-11-10)

Owner order (2026-11-10 ~17:06 CST): everything on local disk for this line is staged in the
repos; disk is a cache, not storage. This manifest is the pull-back index for the line's
workdirs. Rule applied per file: store → byte-identical verify (GitHub asset `digest` ==
locally computed sha256) → pull-back spot check → only then clear local, logged in
`~/workspace/agent-ops/disk-cleanup-log.md`.

## Stores

| Store | Repo / release | State |
|---|---|---|
| A | `mhvnsnt/physics-playground-pwa` release **`megami-facebody-20261110`** (draft) | graft, V1 builds, keys, support bundles |
| B | `mhvnsnt/western-heart` release **`megami-pilot2-20261108`** (draft, id 438670232) | body GLBs v2–v5, attire |

Generic pull-back: `gh release download <tag> --repo <repo> --pattern <asset-name>`
Draft releases require an authenticated `gh` (owner account) — same as the pilot2 precedent.

## Build of record — v21 (seat-fix landed 2026-11-10, PRs #176/#178)

`megami-angel-graft-v21.glb` (65,676,016 B, sha256 95d73b8b…, md5 56aa1d9af153880c91626de986573d99)
supersedes the v2 graft as the build of record. It is stored on release A, full pull-back
verified, and its local build copy is cleared. The v2 graft GLB (md5 9d71bf3b…) is also stored
on release A as the history of record — the tattoo audit (PR #175) ran on it — and its local
copy is cleared now that the seat-fix lane has released the base. The active carryover lane
(`_v21-carryover-afro-20261110/`, excluded from this sweep) holds its own working copy of v21.

## Release A — `megami-facebody-20261110` (physics-playground-pwa)

| Asset | Bytes | sha256 | Was (local path) | Local |
|---|---|---|---|---|
| megami-angel-graft-v21.glb | 65,676,016 | 95d73b8b3624a725538ebd385579ead485b59c1fe1efbbde4adc47fb099f6dc6 (md5 56aa1d9af153880c91626de986573d99) | _graft-seat-fix-20261110/build/ | cleared (pull-back verified) |
| graft_stage1_v21.npz | 3,594,692 | 29f4d0e621be2d8f139b5bbeae978adf4f94c91651f6652a0da4299d20de8d1e | _graft-seat-fix-20261110/build/graft_stage1.npz | cleared |
| graft_stage2_v21.npz | 5,101,034 | de19f62f59503d9a425981e122648208e7377d613296dc1ba821d81079f9063d | _graft-seat-fix-20261110/build/graft_stage2.npz | cleared |
| graft_stage1_s0848_rejected.npz | 3,594,692 | 1089110bd26bd1181082235dc03bcc47144eb559560d5ace34eb89a884d32d36 | _graft-seat-fix-20261110/build/ | cleared |
| graft-seat-fix-support-20261110.tar.gz | 51,266,481 | 3cb6e6d756e4eee1db9bc93b296a98ebff6fc11c615a31b3698bc898f21ca171 | whole _graft-seat-fix-20261110/ (incl. v21 GLB, second copy) | bundle stored; remainder kept |
| megami-angel-graft-v2.glb | 65,925,164 | c05589801f39ae164439916a96b2e1a557c73963c92089af6647cdd1bcfc39fe (md5 9d71bf3b9d6801ea9787021b84f12891) | _face-body-v2-20261110/ | cleared (stored; tattoo-audit history of record) |
| graft_stage1.npz | 3,594,692 | f29f7f649b6ccb33cfe32db32c30cc3830cf5853645d2c3cd3f23176ccfe638c | _face-body-v2-20261110/ | cleared |
| graft_stage2.npz | 5,101,034 | 45a770cd9ba453ae6889bfcac3e19d528fdad8b4430c940d0403185bf2cf74bd | _face-body-v2-20261110/ | cleared |
| megami-angel-v3head-full.glb | 140,295,304 | 0d4d2174e737dedcb833f4fbe135117b987b1152f6bc987e670512e2f3483418 | _face-body-afro-20261110/ | cleared |
| head_v3_full.glb | 140,270,320 | 8473fdc77633d1cec7e5d24fd4c5466c9a2ab976019de7983bdb6aab12c58d31 | _face-body-afro-20261110/ | cleared |
| afro_seated.glb | 81,320,784 | 77a3d059d7e1930665a1335d871951d71b81f80b29e8a97aa5ad881efeefa5d5 | _face-body-afro-20261110/ | cleared |
| megami-angel-v3head-noafro.glb | 58,974,748 | 0ec8fed5943268a2d29566264c4e0ff809808b84b891cd20ada3f9a5713bb88e | _face-body-afro-20261110/ | cleared |
| head_v3_noafro.glb | 58,949,764 | 026049ffc2a80a0905f00eda416d9ede89905634691a3926fdbbd00dd784bfdb | _face-body-afro-20261110/ | cleared |
| glb_v3_c3.glb | 58,774,349 | dead4da9390a41a9b379a3329871c6f2ae4bcfb9588325bee4fa31a7459b9c41 | _face-body-afro-20261110/ | cleared |
| glb_v5key.glb | 58,774,249 | 579cbe6c345ab805acd9ab2d6d4f7db1b68fbd02b6a83c37b82d9806650fa924 | _face-body-afro-20261110/ | cleared |
| lashes_v8_onbody.glb | 200,772 | 0208ee33cacd32c0da2e926ecdd095cc8220671c449f3b64306fa757bfc9d741 | _face-body-afro-20261110/ | cleared |
| uv_position.npz | 9,923,799 | 470ffd041ed48e5b96ca636ff1709adceaab3620371652bcd80915ce51424e68 | _gnmglam-20261109/work/build/ | cleared |
| face_landmarker.task | 3,758,596 | 64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff | _gnmglam-20261109/work/ | cleared |
| v4_body_blender.npz | 1,466,268 | 1969228e1f7b0c15d4d5a39253f99a2e104077f2edf64520d48055fb423722cb | _megami-rebuild-20261109/results/ | cleared |
| field_body.npz | 1,326,716 | f29dfbd4bf3fbd787233f544867377c9b7bb8cf4ba516b669579619698652532 | _megami-rebuild-20261109/results/ | cleared |
| field_body_v2.npz | 1,326,716 | a7eec5da729bcac152197402435a283b949fe86651009670125d16b2ab9b68e9 | _megami-rebuild-20261109/results/ | cleared |
| field_body_v4.npz | 1,326,716 | 4fdd135698a3c8aa93db3254352afa08ebbcde562afe938451558bd21dc1ec48 | _megami-rebuild-20261109/results/ | cleared |
| field_body_v5.npz | 1,326,716 | 8e7fd2b8b67b2034e0abd07083374e65c812df25c0826e3f03da659e5190860d | _megami-rebuild-20261109/results/ | cleared |
| face-body-v2-support-20261110.tar.gz | 45,208,645 | aa619bfa266271cfafd925491c461d05178d25a6075315f65d2530e86de48778 | whole _face-body-v2-20261110/ (65 files, incl. restored graft GLB) | bundle stored; sources kept* |
| face-body-afro-v1-support-20261110.tar.gz | 17,018,620 | 42c5cc1a01b3f9857a84037bff0c0fa0f0afa9d1dd680e3d033ee0e05c51b72f | whole _face-body-afro-20261110/ (76 files, post-GLB-clear state) | bundle stored; sources kept* |
| megami-rebuild-support-20261110.tar.gz | 39,190,504 | aa524deec0c8f411346d4e6b6c89ed3103497f90016e239a417ac8d572108f35 | whole _megami-rebuild-20261109/ (217 files, post-GLB-clear state) | bundle stored; sources kept* |
| gnmglam-support-20261110.tar.gz | 172,185,513 | cdbd1b0f2d669f6a91cb4cb405d99212fbb921a8beb1bc98de676a06f5b4cdeb | whole _gnmglam-20261109/ (459 files) | bundle stored; sources kept* |
| SHA256SUMS.txt | 446 | — | the four bundles above | — |

\* Support bundles were snapshotted and hash-verified on the release, with a full pull-back
\+ listing check on the largest (gnmglam, 459 files). The local workdir remainders were
**kept, not cleared**, this pass: they are small next to the binaries, they carry the lanes'
checkpoint/progress files and readback copies, and the tattoo/seat-fix work was still landing
against this line the same day. Clearing them is a follow-up once the line is quiet — the
bundles make it safe to do so at any time (restore: download bundle → `sha256sum -c` →
`tar -xzf`).

Key assets inside the gnmglam bundle (also the PP repo's own record via PRs #149/#164–#169):
`work/lashseat/lashes_glam_v8.glb` sha256 43edf69f11fa7f344d25a5fb80ea36213fa670ce54cf7a9508d859d08070865b ·
`lashes_glam_v7.glb` c8da0f61229cae46e66f6f509572cb4a86a4062490e6909088c8492d306aac96 ·
`lashes_glam_v6.glb` 2dbced386bfe521210b0a5d0fdec96938eff05dab30d1a940d73ba5f85479007 ·
`_face-body-v2-20261110/pp/lashes_glam_v8.glb` is the same bytes as v8 (43edf69f…).

## Release B — `megami-pilot2-20261108` (western-heart, draft)

Pre-existing assets verified against local copies by digest (no re-upload needed):

| Asset | Bytes | sha256 | Local |
|---|---|---|---|
| megami-angel-pilot2-v2.glb | 59,108,496 | 2d8e8e378bc0d67b089f9cda9a608f79ef5e0fc562622d1b807ed255d50b5513 | cleared (was _megami-rebuild-20261109/glb/) |
| megami-angel-pilot2-v3.glb | 59,095,772 | 47e0c6dfaec4afc6a799a2999813672d3a204abd3f17d7c938efb6f3788d67e5 | cleared |
| megami-angel-pilot2-v4.glb | 59,095,940 | c82aa47a9fae80bd2701d633893c9b260c302a7d64dadb4d42428631d85bf216 | cleared |
| megami-angel-pilot2-v5.glb | 59,095,872 | 07d4bacc47a4bf6c1cdc6830e141167099e8aeb781876b716a4eca388b8ab000 | cleared |
| attire1-v4.glb | 41,998,310 | e57abfff39eca3b56387a568714dd48817004335f013d93c5302bb85f8d311dd | cleared (uploaded this pass) |
| megami-angel-pilot2.glb / -v2fix / -gnmface-v2 / pilot2-tattoo-base | — | digests on the release | never local in these workdirs |

Note: local `glb_v3_c3.glb` (58,774,349 B) is **not** the release's `megami-angel-gnmface-v2.glb`
(58,774,357 B) — 8 bytes apart, different files; both are stored (glb_v3_c3 on release A).

## Freed this pass

1,047,314,631 B (≈ 999 MiB) of local binaries cleared after verification across the five
workdirs (four original + seat-fix). Workdir sizes after: _face-body-v2 8.6 MB ·
_face-body-afro 17 MB · _megami-rebuild 69 MB (grew post-snapshot from another lane's writes;
its snapshot state is bundle-covered) · _gnmglam 173 MB (bundle-covered, kept) ·
_graft-seat-fix 11 MB. System disk during the sweep: 116 G → 119 G used — other lanes were
writing concurrently; this line's own contribution was ~1.05 GB freed.

Verification notes: every individual asset above was verified by GitHub's asset `digest`
(sha256) against the locally computed hash before clearing. Full pull-backs were completed
for the graft v2 GLB, the v21 GLB, and the gnmglam support bundle (sha256 + listing, 511
entries) — the first gnmglam pull-back attempt died mid-download and its partial file was
discarded and re-downloaded, never trusted. The v21 stage npz files differ from v2's
same-named files; they were uploaded under `_v21` asset names so the v2 record is untouched.
