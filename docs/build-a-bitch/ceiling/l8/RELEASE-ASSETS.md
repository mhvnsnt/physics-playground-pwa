# L8 — Release assets (tag `l8-lafan1-motbin`, release id 448804783)

GLBs and proof videos land as release assets, not in the PR tree
(owner DIRECT-TO-REPO law, 2026-11-17). All 16 GLBs were verified by
pull-back sha256 + size on 2026-11-20 (L8d); all 13 mp4s on the release were
verified by pull-back sha256 + size on 2026-11-21 (L8e).

## GLBs (16)

| File | Bytes | sha256 |
|---|---|---|
| LAFAN1_walk1_Vielra.glb | 21096500 | 36c666e182954622691540f2d6d2aa80d0a5f50c031a53f8431229cc50a80ff9 |
| LAFAN1_run1_Vielra.glb | 21096500 | e013d6e0c916850d3cca6ab4956ad43e3d6c5b56a6448a8ddde1b14efcd94f2c |
| LAFAN1_sprint1_Vielra.glb | 21050028 | dd483f1cc411e119a1c36158035e50b603fac03f14f01c3fc8faead1ec2b009f |
| LAFAN1_dance1_Vielra.glb | 21096500 | 8c4cf6aeccad554c822920dd46758d6cc8afac206e6381fb1187bb4c0071533d |
| LAFAN1_walk1_DaRee.glb | 14569820 | 1831f9fe2a7a7e66eaf3bdd9f5750066a138e754124efecf9598974e534b982e |
| LAFAN1_run1_DaRee.glb | 14569820 | db8e8bcc034c7529e3c4f0466a47cab5e3d8af2de411e51aee4d1ac38865c080 |
| LAFAN1_sprint1_DaRee.glb | 14523348 | f7495d5a04d8b3d8e7cdd301c21b8bebf87be8faaa16db7e384d682b577a2096 |
| LAFAN1_dance1_DaRee.glb | 14569820 | cab38db9dc1e71361215c037f366844f54260ecbc9ecaca8f8782f0b7feac344 |
| LAFAN1_walk1_MegamiV25.glb | 62323612 | 17d4b6d9f3bef1283953a1d047d6766e2d1edb72ee3629c6142e5c16aea405be |
| LAFAN1_run1_MegamiV25.glb | 62323612 | a5035a5300074d6588d407a06c7c84838342f2ad29f1da3cba2e3a56b898b0ec |
| LAFAN1_sprint1_MegamiV25.glb | 62277144 | d2659ceced4dc997f41b336a4d85bc0373c0021a01109ab94848ea4487212b8e |
| LAFAN1_dance1_MegamiV25.glb | 62323616 | fbecae6e9cf7c8aa02d24bd63f5604d32a112c025dbcb7e6c44f6dabf8928029 |
| LAFAN1_walk1_Adri.glb | 14573604 | 1efda1159223923550ff059d916263ffd61c007ad3b5de5952fab2f34d0d5dc3 |
| LAFAN1_run1_Adri.glb | 14573604 | ab4230369831b97bf2b35ccdfc62608bf4540ea186f1757de300fcaeb7c15826 |
| LAFAN1_sprint1_Adri.glb | 14544428 | b4db1fb61a013a9207e0c92c4256636885dad5ff3930239fdc62e0157cf3c8a1 |
| LAFAN1_dance1_Adri.glb | 14573608 | 35c7b43e95bfba6bf85482692e42024afab4980d40a0e698158e1239e0dcebbd |

Walk/run/dance share byte sizes per model (same node counts) but the
animation sampler data differs per clip — verified distinct 4/4 per model
(L8c, full animation-data sha256).

## Proof videos (uploaded as they land)

All mp4s below were verified by pull-back sha256 + size from the release on
2026-11-21 (L8e). Sizes/shas are the CURRENT release assets, not the shoot log.

| File | Bytes | sha256 | Own-eyes verdict |
|---|---|---|---|
| Adri-lafan1-reel.mp4 | 607617 | 99aa4461b3ef8bad18774402f6860e85d3a9235faa1d5bacff932f2ad134e55c | W11: ALL 4 CLIPS PASS |
| Vielra-walk1-front34.mp4 | 568857 | c5903f79774477473e0de3598b4ef0c8fb049b4cfef053da2c6dddcc9f0d0725 | PASS (L8c, whole clip) |
| Vielra-run1-front34.mp4 | 640485 | f152f0269a0989150db168856b9764b374af9a9333e36d0b91ee01794ec353c9 | PASS (L8d, 5 frames f0000/f0036/f0072/f0108/f0144) |
| Vielra-sprint1-front34.mp4 | 512944 | ad3b6f91a36e54322d7eb9976b688d0204dcf72d063212d208e911df0bb9b385 | PASS (L8d, frames f0012/f0030/f0060/f0072) |
| Vielra-dance1-front34.mp4 | 854111 | 445e725ce02af2fcf99ac36f783e04e3ffefc7ba84a6afc184f489935ba2a2f2 | PASS (L8e, re-rendered + re-verified; old 855,064 B mp4 superseded) |
| Vielra-lafan1-reel.mp4 | 2573975 | 1226e4c5066a8e229409afe26068b9ab074a6975d85f07eab98dd4b291cb136b | reel uploaded (clips all PASS) |
| DaRee-walk1-front34.mp4 | 425405 | fabcc8e76f2e6bf061aee95511f5861e2fa114545dff579f8b277295acf57e02 | PASS (L8e, fixed framing) |
| DaRee-run1-front34.mp4 | 375003 | de0d3ed382f647d3970b6fb1ff8a18f969675d38dbfddae7261e20f9c7d5b3f8 | PASS (L8e, fixed framing) |
| DaRee-sprint1-front34.mp4 | 294547 | 1356fc5d29bd7f33dd6d107207bcf644c67178758aa972745affeab851154825 | PASS (L8e, fixed framing) |
| DaRee-dance1-front34.mp4 | — | — | NO PROOF — 92/145 frames, no mp4 (batch tail lost to wall) |
| MegamiV25-walk1-front34.mp4 | — | — | NO PROOF — 0/145 frames, no mp4 (batch tail lost to wall) |
| MegamiV25-run1-front34.mp4 | — | — | NO PROOF — 0/145 frames, no mp4 (batch tail lost to wall) |
| MegamiV25-sprint1-front34.mp4 | — | — | NO PROOF — 0/73 frames, no mp4 (batch tail lost to wall) |
| MegamiV25-dance1-front34.mp4 | — | — | NO PROOF — 0/145 frames, no mp4 (never had one) |
| DaRee-lafan1-reel.mp4 | — | — | SKIPPED (dance1 mp4 missing) |
| MegamiV25-lafan1-reel.mp4 | — | — | SKIPPED (all 4 clip mp4s missing) |

## Superseded mp4s still on the release (NOT proof — do not cite)

These 5 mp4s were shot before the framing fix (single-mesh bbox; head clipped
or out of frame). They were judged FAIL on framing only and are superseded by
the fixed-framing re-shoots above (or, for DaRee-dance1 / MegamiV25, by nothing
yet — a future re-shoot must replace them). Shas recorded from pull-back
2026-11-21 so they can be identified and deleted on replacement.

| File | Bytes | sha256 |
|---|---|---|
| DaRee-dance1-front34.mp4 (old, bad framing) | 939187 | 73bfb80c15559e27363e8eeaec4dc177261bf78c021d112a19ca75957dc0b340 |
| MegamiV25-walk1-front34.mp4 (old, bad framing) | 624644 | 105d9544cb5589a0ae07127efd750d06cf464cf8d5df42050e96fbb49183c51f |
| MegamiV25-run1-front34.mp4 (old, bad framing) | 703096 | 200607c0b31a1f470c55dd668b7e81485861b633b85411a7a051c8dd510fc119 |
| MegamiV25-sprint1-front34.mp4 (old, bad framing) | 659800 | 7e122a7b4ddb897b6a9f8d74b5e799d1eb71eb382b5d5c4def6e4ba56e0399c4 |

## Side-knee stills (16)

Own-eyes knee-direction gate: 16/16 PASS (L8e, 2026-11-21) — every flexed knee
folds backward (heel toward buttock), no hyperextension. Numeric backup: hinge-axis
test on the GLBs, all CORRECT (walk1 + run1, both legs, max flexion). Camera side
per model (the four models do not share a world facing): Vielra/Adri -Y, DaRee +X,
MegamiV25 -X. Two DaRee walk1 stills first rendered front-on from the wrong side,
were judged FAIL, and were re-shot from +X (the bad ones were NOT uploaded; they
sit in /tmp only as `*-badY`). All 16 below verified on the release by size
(`gh release view` 2026-11-21); shas are the uploaded PNGs.

| File | Bytes | sha256 | Own-eyes verdict |
|---|---|---|---|
| Vielra-walk1-L124-side-knee.png | 948076 | 556530e9bf25b886dbc5cd3d1871c59f075a47b41c102cdb11c21b453f8392da | PASS (L8e) |
| Vielra-walk1-R016-side-knee.png | 949215 | c3b8c33c5bd03f0bbe05b47652e0f7a9f03086eaec8857a4962403083c1082f2 | PASS (L8e) |
| Vielra-run1-L080-side-knee.png | 932119 | 608b292a9faadfbd582f8a1c8349f5311ada47e87d2c80c6a914b77dbc6a5926 | PASS (L8e) |
| Vielra-run1-R092-side-knee.png | 921306 | a2df17e684930d48f0cfe03b2c196c4b3bbe91e3f6670c4ac7c0c10b5ce53eed | PASS (L8e) |
| DaRee-walk1-L124-side-knee.png | 1123900 | f101c23e5854fed0eae3137d0ccbb3367ca75b66ab25c58e7ce68eaab19ffef0 | PASS (L8e, +X re-shoot) |
| DaRee-walk1-R016-side-knee.png | 1122059 | 49b28f61de6138ff1efb7cf069d29d46d9f4b5e015442b8bf78d516331c7191b | PASS (L8e, +X) |
| DaRee-run1-L080-side-knee.png | 1110763 | ac4bf5c7d3a183c32faef1990bc5de3c3cd644f353d7a6c82b62a4d0aaf21c34 | PASS (L8e, +X) |
| DaRee-run1-R092-side-knee.png | 1110228 | 3ebdf0ea631316aa28bcc43bb84ecbcef5372fb46f06c27f4ce25dee1865ec26 | PASS (L8e, +X) |
| MegamiV25-walk1-L124-side-knee.png | 962359 | 38de93fbbd72051ce95551979cd85b8d0787190a34fe81118e5f3df271d6e13e | PASS (L8e, -X) |
| MegamiV25-walk1-R016-side-knee.png | 953427 | ca8fd349097a6f9a6157a7c6f8c2b272668da1dbdc2995cfbbc2470aed674135 | PASS (L8e, -X) |
| MegamiV25-run1-L080-side-knee.png | 989838 | b30f3a6d376fcfc8220e6336033aad083e58509cf679967e3877a111e2e2745d | PASS (L8e, -X) |
| MegamiV25-run1-R092-side-knee.png | 1012497 | 2ce5821a8a98a0f4265fafb7a49c980ca2a562e22bd4567a4c880b62cb7ff83e | PASS (L8e, -X) |
| Adri-walk1-L124-side-knee.png | 915993 | 1235b96f1274e5c0df77f85d91f4946da1bcdf9ad2626a9123fd30b6196628c5 | PASS (L8e) |
| Adri-walk1-R016-side-knee.png | 925324 | ee1b028decc30721b6dd7908a906d50e714ddd1507d9ba51e88c6fd21f28529d | PASS (L8e) |
| Adri-run1-L080-side-knee.png | 919469 | f972bf59650bd7c6a261d39cf27e75fd936be206b95eee3716b2791fdfc7dff4 | PASS (L8e) |
| Adri-run1-R092-side-knee.png | 918787 | ff19eafea0465dc0cc635f8da7f7b6e08678b3e173ad46486d722eae5c258ccb | PASS (L8e) |
