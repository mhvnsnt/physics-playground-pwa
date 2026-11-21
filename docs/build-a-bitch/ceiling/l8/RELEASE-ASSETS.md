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
