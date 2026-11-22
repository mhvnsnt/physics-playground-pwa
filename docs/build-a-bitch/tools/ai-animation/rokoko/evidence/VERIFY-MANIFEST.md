# Verify manifest — AI-mocap survey evidence (2026-11-16)

The `verify-ai-mocap/` folder from the realism-stack delta: the AI-mocap
options survey + verification log (lane-ai-mocap, 2026-11-16) that ranks
Rokoko Vision Spec A first of 6 systems. This manifest records every
file's bytes + sha256 as streamed from the delta tar, so the evidence
can be re-verified without re-pulling the 133 MB tar.

## Provenance

- Delta release: `realism-stack-20261116-delta` (repo `mhvnsnt/physics-playground-pwa`)
- Delta tar: 139,459,170 bytes, sha256
  `9d388825cc1e29d6da5f53541df2832f52e2a2195540aafc1cdb243c7e735039`
  (combined sha256 verified == manifest, 2026-11-22)
- Delta tar parts: part-00 asset id 757888898 (104,857,600 B,
  sha `488b801b…`); part-01 asset id 757895153 (34,856,960 B,
  sha `cec83229…`)
- Tar entries total: 231. `verify-ai-mocap/` members: 44 (43 files + 1
  directory entry). Re-streamed + re-listed 2026-11-22 (Lane D
  successor); every sha256 below was computed from the streamed bytes.
- Full survey report: `lane-ai-mocap-report.md` (39,610 B, sha256
  `eaa78f6baa63c1092bbe93fccc85700c00fc2a07eeffb134c0d86b3f9e8bc87f`)
  in the same delta tar (top level, next to `DELTA-README.md`).

## Files (43)

| File | Bytes | sha256 |
|---|---|---|
| `verify.sh` | 2315 | `5d15ca4edab86bf7fabe56ac3d28ece0ecb49c0f1ea285e507cd5b3a46360844` |
| `verify-log.md` | 6186 | `0358a88c475fd47f54e8a81dd5df22d1639329f3ff4d726d2caa81bc8ac0dfa3` |
| `mdm.json` | 6296 | `24d8504ce41ea3eea4446f92e91b0d7ac5f8d1abb8f09d953b1d54c2e69d856e` |
| `motiongpt.json` | 7407 | `48227e5efd84771274f181f18e8bd47816a080b91ef39d76c66e6065f5dd0130` |
| `t2mgpt.json` | 132 | `a298fd3d1a255b0eb21a952212460852e05ba9721d3445fb42d7ad054d88f94a` |
| `humanml3d.json` | 6000 | `03272dfac6e115b51127c79b1d454a89bf34111cc69ae93ba5b4c8fdd6881538` |
| `momask.json` | 5665 | `590727fe07a8df3095746f989333c1ac8869d9530f3a4d728fbb6a1ab3ca1289` |
| `cascadeur-gh.json` | 106 | `edbd0367cec893df36f67acb56c3aa23810be28850977c35e0fedaf64aad286b` |
| `deepmotion-home.bin` | 11390 | `9218c58024d84e0e082ad1baf69b061d6906b2b8799dd362ee26ea654f3ed41b` |
| `deepmotion-pricing.bin` | 12249 | `ad4e04a771525639207d5c648d667bf8cd3c0417457db89168631b9ee4fe2470` |
| `plask-home.bin` | 143162 | `4232be87a5fa79483406eef9ae883ea2991e6efdb5c03fbb7c833b97e77d6e69` |
| `plask-pricing.bin` | 54105 | `25dbdccc84c765129d2e7519d337e555ddcd09887e51f497c9ad12d12f25751d` |
| `moveai-home.bin` | 36685 | `2ee36df31203d62b5769a38bc41b98c6422809407a6f28b410a85aa328b6480a` |
| `moveai-pricing.bin` | 906 | `90c032f35272ba1a7aa93027ab635e6610d4f24cf9e53c0624d00f065d7c7e7d` |
| `radical-home.bin` | 396 | `c4cacdfa4f7db10b1e7cde96e9e2704d47f147f1f0e30e1cf67ad2dfe8d47a21` |
| `radical-pricing.bin` | 396 | `aac260d289b0c83b76606b1d950023e4fd64457ac94f4d90134a1ce4f7168b73` |
| `kinetix-home.bin` | 450360 | `856a9eb9f61a77929466a6b02b0e2ee1c1b538c9671ed40f67e113b5ee00a555` |
| `rokoko-home.bin` | 210260 | `9914914654badcb238dabf405f9e1008f6b8753f49f0b566398e10f338ac6167` |
| `rokoko-create.bin` | 108979 | `902c0ad90f07106cb1c57642ef8c193bcdbeeeb111e090b06e57530e774edbf9` |
| `cascadeur-home.bin` | 192497 | `36c7e59dfd837c6af0c4bae5e1269bb54f0fbe4369e94bd87138950899421810` |
| `cascadeur-plans.bin` | 457805 | `f9b442c5f1bcf58e97986e1ac8e117b2ee8ab0932a384fdd196b79487af7557d` |
| `mixamo-home.bin` | 36699 | `9daa5a50c3ec9aa249950a9f96c2a7034dbbffa961eba1cd6c21cfefcf4239de` |
| `hf-motiongpt.bin` | 41 | `65842e3d84e6b7f62a470c85204e80b953bb8f944e9b69813130a9d7f3eaa1d8` |
| `hf-mdm.bin` | 824 | `54fd3bfc7efef17408ec306cc3a370874470ff84521b4b8eb19f9014f394e034` |
| `deepmotion-home2.bin` | 58916 | `b2e7783de371e665e32a52d10c8178718fa2f4a17cb34ec02bceca12778438db` |
| `deepmotion-pricing2.bin` | 60170 | `2614ee007c2d8b09ff4643910e404853a3bcfb8224d4fa9769add5b888ac740d` |
| `moveai-pricing2.bin` | 906 | `90c032f35272ba1a7aa93027ab635e6610d4f24cf9e53c0624d00f065d7c7e7d` |
| `rokoko-pricing.bin` | 281173 | `d6248d7a73598d6d3b2e66efc164205f2078c6af3ca046534f2ceb8274e44eef` |
| `kinetix-pricing.bin` | 163434 | `b02b4a7622b39dd299522e8efb2ef090fe2965753516408a0681d7bd4708dde0` |
| `plask-docs.bin` | 107 | `1865e206729a4c311174a79c5d82a3d13c15a6bfc3a33b61c0e1106e522ca27e` |
| `radical-autodesk.bin` | 398 | `2b14548e8ab297075cea505bd6e103216473d3323a7dd37e637b8227d1e5bc75` |
| `mdm-readme.md` | 19035 | `1b9f65d9043cad306ba7529809d609a6c223756791c843f5b1eebf50f2959786` |
| `motiongpt-readme.md` | 28206 | `db8936103d83dca0bbf81fe2a07fffddad224eba1a88545e08ab312d75843605` |
| `humanml3d-readme.md` | 8767 | `8ae7bb56481ef1c549ff23353f900a747a809a0d9fb5dca44a8150a44438c221` |
| `momask-readme.md` | 12060 | `4521f53c3d31d30709e9bd1cc6b24ff09ab90863685f512d64b9bc38ccc5d4e4` |
| `gh-search-t2mgpt.json` | 31785 | `5e5de524db6b4d5e033ec84e7638357ccefe4a94c9804573d3648123d2c21f66` |
| `gh-search-motiongpt.json` | 31993 | `8a80dd5f763472bd27b677df90b5d2e3286ca4b555a57ab3ab237cddcb7c44be` |
| `t2mgpt-readme.md` | 8800 | `1c196315f6670aedbf11faaf9dc4cbc59e3e188cbacaf46cfde5eb48585cf658` |
| `moveai-one.bin` | 906 | `90c032f35272ba1a7aa93027ab635e6610d4f24cf9e53c0624d00f065d7c7e7d` |
| `moveai-docs.bin` | 102522 | `575f314af04133b709da11cf2a9eb6a7a6e6b6ccc9da1885a0f3ac57bbd6d943` |
| `plask-tos.bin` | 18789 | `cfa9f7d774b32f41ee98d0cb3662e3b812810130d26e2d7306533213aebb9d95` |
| `deepmotion-tos.bin` | 23278 | `8e84e0a141d92dee2bbe6ecdc81c5d44bc9de8128bdf3593c91b030471a8909a` |
| `rokoko-vision-docs.bin` | 5491 | `70b51d69d7687e9c69e6d734930a1081e65ce16787bfb3d7c2758de181d46541` |

## Notes

- Only `verify-log.md` is landed as a file in this folder alongside
  this manifest — the `.bin` raw page captures and GitHub API JSONs
  stay in the delta release (listed here by hash so they can be
  re-fetched and re-verified from the tar). Landing 2.4 MB of raw
  captures into git adds nothing the log + manifest do not already
  prove.
- One honest discrepancy, recorded not smoothed: the log's
  `momask-readme HTTP=404 bytes=14` line refers to the raw-GitHub
  fetch of `EricGuo5513/MoMask` (a 1-star stub — NOT the paper repo),
  while the tar's `momask-readme.md` is 12,060 B. The 12,060 B file
  is what the tar holds; its sha256 is listed above.
- `rokoko-vision-docs` fetched HTTP=403 (Cloudflare challenge page)
  in the 2026-11-16 run — the Rokoko Vision docs were never captured
  as readable text. The Spec A runbook is built from the survey
  report + pricing/home captures, not from those docs.
