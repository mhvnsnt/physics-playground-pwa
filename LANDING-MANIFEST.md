# LANDING MANIFEST — land-everything restart, 2026-11-04

Repo: mhvnsnt/physics-playground-pwa (private). Base verified before
every group: HEAD = origin/main = aad9108 (the mdown commit) at start;
no push approval card appeared during this run (all pushes by git CLI
as mhvnsnt). Previous land job errored on a transport error with no
final report and no commits; its staging tree at
~/workspace/land-everything/stage/ was reused where valid and
re-verified (Blender pieces 25/25 + total hash; gameplay tests 62/0;
Toybox total 13,269,396 B; MASTER-INDEX identical to current).
Cache: v55 -> v56 in group 3 (lab-menus-v6-world.js is precached).

## What was NOT landed, deliberately
- mdown FDown-style enhancement: NOT landed (success path unproven on
  shell reels 135/136/142). Landed mdown stays pattern-only.
- PR #41 / #42 / #43: NOT merged. PR #41's reconciled workflows were
  staged in gap-fill but need e2e re-run + actually-green CI first;
  the ~510 MB Cloudflare size warning stands before #41 ever merges.
- lab/lab-menus-v3.js: NOT deleted (integrated rebuild owns UI
  unification; deleting it here could break the live entry).
- Jay-rejected proof: the clean-UI CSS-silhouette prototype and the
  own-character v1 ORIGINAL-01 blend/proof are NOT in this landing.
  Own-character group is docs/scripts only, flagged as such.
- Video 155: its staged FAILED.md was EXCLUDED — 155 was recovered via
  FDown (69,876,685 B, actual 1080x1920) and its mocap was still
  running at landing time; its records land with its completed mocap.
- In-flight partials, commercial game files/art/code, leaked material,
  FDown branding/endpoints/private-video route: none landed.
- Licences: none invented. Where no licence was recorded, the commit
  says so ("licence not recorded"); Toybox Coke texture caveat and
  the 5 unconfirmed PR #19/#20 settlements are in their commit
  messages (see group 7).
- FACS wiring (new order recorded in MEMORY.md during this run, "land
  via the land job once proven"): NOT in this landing — it was not in
  this job's group list and is not proven/staged here. It needs its
  own proven package before any land job takes it.

## Per-group files (bytes + SHA-256, working-tree bytes at landing)
## 1. Clean-UI layout rules — commit 8959a8a (5 files)
- docs/clean-ui/BEFORE-AFTER.md — 6088 B — sha256 6c9eef9dff26f6ee5fa39e7362d163bb5def3ee942782ece1b697423e7bfa834
- docs/clean-ui/MANIFEST.md — 4065 B — sha256 7d05d27aa8f8f65ccc12aee73516c048ddef294e867275b74a6407901633060f
- docs/clean-ui/RESEARCH.md — 6444 B — sha256 ac42c2a961f9cd43ef1af202e4c661bd48509c239f2b60aac2980666b4250aaf
- lab/clean-ui.css — 7111 B — sha256 c88ebc92e33a9b2cf77f21e33e6f769d8a33c3ea8143b89a189fe75cb3ce4669
- lab/clean-ui.js — 3196 B — sha256 a6c0f5f3ffac9abe65bd45021d4c98dab59826910e79f9a2ca09515d746646c7
  group total (working-tree files): 26904 B

## 2. Gameplay build (unwired) — commit 9a30c97 (18 files)
- docs/gameplay-build/characters.json — 17801 B — sha256 1e24ab9c9eb31ac46f813c4446a604009b620751366698149b8a2aa9273d91dd
- docs/gameplay-build/free-tools-wiring.md — 3534 B — sha256 af077e3615552390dbd5b76473dac9596e86963bf5b02ad5d3c748549057b396
- docs/gameplay-build/gameplay-headline-check.mjs — 829 B — sha256 34792f346892b7d74fd4781b2c4d0662859af628bc1b65da343decd769fede6e
- docs/gameplay-build/headed-procedure.md — 3597 B — sha256 f8cd0fc64ce0f21f935c01a161689a07cbc10815052d8c31e61ca42ce414d4a6
- docs/gameplay-build/mocap-library-index.json — 1316 B — sha256 620d677d17e9ee0dab8bbe553b47d6c522896d754c183524a4def2f88b057bc4
- docs/gameplay-build/physics-profiles.json — 1529 B — sha256 c8cbf9911ab63d5c496d0ed514c9b5d37885bea3aaa9e7bc10b4e31c7ef7e626
- docs/gameplay-build/retarget-plans.json — 4082 B — sha256 c6cc3cb65a5874a769fcefe821f00711570879d99abf3468e6f5e2cb76d0eb47
- lab/gameplay-blend.js — 2398 B — sha256 9f2a27c7f870e8630d18b45139106fa75f9f88b349b3570186144c072c631644
- lab/gameplay-haptics.js — 1876 B — sha256 3f887ed95c1d005bd34bf610829425a0795a9777594945ec45d38128f97edfbf
- lab/gameplay-physics.js — 2328 B — sha256 1e2c98afdb1854d1f41b5cc7c96064f995729fb6bc03c22796cac4ff27ea2475
- lab/gameplay-preview.js — 1685 B — sha256 f40de87e0a90e99a5968c27f78c43008b299e5ffbdcf87830a308422cda94059
- lab/gameplay-pushout.js — 2738 B — sha256 089d0ea5cb1553886bf7048c92e293e0b65f9ba77bce768b66ad2574de50a20b
- lab/gameplay-save.js — 1728 B — sha256 c48382ee91164fe816caa4721a3d9512e5dc084366cfd2caf29aef94b80d971f
- lab/gameplay-senses.js — 1927 B — sha256 60229ce88f58373b47400505df4e201e85f63b1781e7a0023538c3e785bcbad0
- lab/gameplay-switch.js — 2299 B — sha256 897ed6d1d0dd1411cc3fdfaa638e92da02a2f1cae7274ba00de4358246b6ce82
- lab/gameplay-touch.js — 2123 B — sha256 7fae0f8a283b77621f6217a61b30f6a1345202bd0454af6dced3168022f7597f
- lab/gameplay-world.js — 6939 B — sha256 0d504cd5fa55ba560b3f95ccc4e2439462f15c244b9c7ea8de2ce144589d6a9c
- tests/gameplay.test.cjs — 8452 B — sha256 0c84b69be12efffbea86b2b387024a19f0489a00ab933c8bd554506e888f7a2b
  group total (working-tree files): 67181 B

## 3. Gap-fill v6 world + cache v56 — commit fb8989b (3 files)
- docs/gap-fill/phone-proof-procedure.md — 4393 B — sha256 c72918576f053392dae4d3e2c10b8fd5a60425b23d83b371a59bd4063c851d17
- lab/lab-menus-v6-world.js — 86653 B — sha256 698bb423e6b122c6ea6e1b4547fcb0b988a4cd32bd415e445358803b009441a4
- sw.js — 3918 B — sha256 9378bb879de5cda61038559338a6c12264ac53b55f2d3217aafb2a8de6b2f764
  group total (working-tree files): 94964 B

## 4. Toybox GLBs — commit 01bdf7d (14 files)
- docs/gap-fill/toybox-manifest.md — 7706 B — sha256 45978a71616614a17e3919d8cfcb7c76b81ba1a6d8d19c982c0e8d1c50177465
- examples/toys/BaseballBat_phone.glb — 11300208 B — sha256 e0a06d79f4d3bfa2ed6f2f0f407fe7173d256975c4250f9ef45c78ce599bfc0d
- examples/toys/BenWa_phone.glb — 53448 B — sha256 464a7ed9137ef55935628f206be93f7c1431801cd1014a37ed99fb54c9ee6a6c
- examples/toys/CokeBottle_phone.glb — 129816 B — sha256 dcab63dc9dc693e035785fc197af87210eceafb3b349bf968e5b363eaf4aa23c
- examples/toys/CokeCan_phone.glb — 81520 B — sha256 b09b0ebd50cb91bb804389a757a69fd4db0bfce1b1bedec32bee87271c2dfece
- examples/toys/Corncob_phone.glb — 171016 B — sha256 677d2e17e987ea82b06866a87865408417e83ba2dc08cb74412d052af1d39307
- examples/toys/DoggyDong_phone.glb — 317124 B — sha256 eb9535f60f9b3c332fb74025bb89d42dc205ea0e39019d59f63383cda8d16af9
- examples/toys/DoubleEnder_phone.glb — 71200 B — sha256 a6c6bd69c7bfa260840ac444078728039eafb9a10a7b73c1f6842bbe85fdd141
- examples/toys/FloorDildo_phone.glb — 146500 B — sha256 ac44b97d215092d4762de1f4f1a2aa120f95966ce8fa85a1d9040bebabaf4218
- examples/toys/HairBrush_phone.glb — 50136 B — sha256 65775f5901b0c447c1fb1f733d6f785b889954898e0a92f95cc2deec24105e9b
- examples/toys/HorseDilder_phone.glb — 98200 B — sha256 4460d79b7685a15b28450da9663a2cdca22defb2ea6333fca2c2beed89246a78
- examples/toys/LubeTube_phone.glb — 173580 B — sha256 fde104722864629c56be2548e8fd233594b456885f176aeb92c3fcdf994af080
- examples/toys/MagicWand_phone.glb — 74592 B — sha256 0423bcd12c4ede09e23742d8cc43dac4f827294c9fd2246d59d166ef34f05765
- examples/toys/Sharpie_phone.glb — 602056 B — sha256 4302b96c6b5ae3d7ac833c2015b7fc4b6a1982efb5062837035a3c532a14091b
  group total (working-tree files): 13277102 B

## 5. Deep-research docs — commit 181b3ab (12 files)
- docs/deep-research/60fps-pipeline.md — 1398 B — sha256 73016b8452b7662cdf4eeb314cc6c820cadb60eb76f705cc82539695a9af90b3
- docs/deep-research/MANIFEST.md — 2135 B — sha256 49f5b69a3d9365b80ce0e5aa57eeb2788b6aa302a7d2f497e05fbd84c752c66a
- docs/deep-research/REPORT.md — 13036 B — sha256 37eb445334eb7fbe3151e556b4de41bb0b164331a2f5ea43dc7122ff3eb31636
- docs/deep-research/TOP-10.md — 3897 B — sha256 c9183b9d38e2dde796cb149e1637f5e76c6c0945cb2bd644efeba157aa199a0e
- docs/deep-research/area-a-softbody.md — 56228 B — sha256 a375d34e92370e66017e6c7c24c30ed5e0e61edd7a6afab54d7ecb7eeb45e127
- docs/deep-research/area-b-mocap-retarget.md — 53821 B — sha256 8724f4b85270e67125dcb91517b78dccf7e69de2cf6b90fbfb621dae75c4574c
- docs/deep-research/area-c-gamesystems.md — 48332 B — sha256 30e0dcd9ca83118d81ae9ed62b854ecdc4dee4369cab97443ff18bf86c0820f6
- docs/deep-research/area-d-rendering-tools.md — 26257 B — sha256 382e332232e391a0e1269e614f7fdaff65e4dbd8af982e3c38581fb1ced5cd9c
- docs/deep-research/export-pipeline.md — 2379 B — sha256 1627e2c8aceeaea12a2bce0e4da0f65d19673147c3472cafc604fc62a9205d42
- docs/deep-research/kiriko-belly-params.json — 2389 B — sha256 b25648525f50a953de50987bab5da000ca96daf99f2f07a4ddc2aa49f98ec851
- docs/deep-research/staged-patch-outlines.md — 1950 B — sha256 dda4e1b051ff0c6c9e44f671402d6ad8b51d724be8282b3f86cb623b56602736
- docs/deep-research/top-tools-audit.md — 21573 B — sha256 16397de55b0f068bc0761afc2ff14f930058f9fc787b3d924c8868c7ae888a77
  group total (working-tree files): 233395 B

## 6. Mocap-library docs + scripts — commit 4652eeb (11 files)
- docs/mocap-library/CLIPS-README.md — 1226 B — sha256 99dd31958eb3c956d0ee481b8578219b1a6784d62ffbafb06ff65ffa5cce1f5d
- docs/mocap-library/MASTER-INDEX.json — 250892 B — sha256 91837aaf5ba01a3ea224128c03ff74987af6f32e97c9dd3debaaf262f504accc
- docs/mocap-library/MASTER-INDEX.md — 20412 B — sha256 07a54805da4ca81aa09ecccafc2a5c0cb301c61ca5351ad418dff808504bf945
- docs/mocap-library/REPORT.md — 10867 B — sha256 fcfa0843069cb4e35140ad7c263915d67f3bc72f784843602626bb6e37d83931
- docs/mocap-library/build_index.py — 9828 B — sha256 ddd1a5982d513a5556a2ebf604e52bfe5debafb04e86affe687fdc4744233169
- docs/mocap-library/library.json — 158183 B — sha256 fdcc847f596224f5b19989ee5e4180a47ac7640bd16ea734d4df3c11339ef188
- docs/mocap-library/render_test.py — 3495 B — sha256 534873beb7c4696879155884c1085738cd3a2d339413c4c6b4aed3ebaf193ef8
- docs/mocap-library/render_test_eevee.py — 3477 B — sha256 b88dc677487164187c1ae1566cd35fea8ebec452f6cdb35a3e898eff8ca615a1
- docs/mocap-library/render_test_workbench.py — 3449 B — sha256 4d26a8708132b5635781b9cf4f93a5e8ceac7a4da2268af13778eed8ed34413f
- docs/mocap-library/world-building-research.md — 5920 B — sha256 5f24dce7e846c0f2d126069485a4ec6924ec5a6b3a0ca287d8baa9fb0ac1cf77
- docs/mocap-library/world-building-wiring.json — 2149 B — sha256 8e38bf883b2b5bb0af782980f4dfaeb202eb32dcb468bf1d846dee04718e26bc
  group total (working-tree files): 469898 B

## 7. Reconciled AGENTS.md + SOUL.md — commit a41881a (2 files)
- AGENTS.md — 10925 B — sha256 e400000737835f17c09dc89d21b2f387ac8a674c3aae9c9888fcc0bebe26c5d5
- SOUL.md — 2556 B — sha256 015ed50a39e1374420fcb052d8e9925b5b3ecefa534cb11c0ed48a5a453244a1
  group total (working-tree files): 13481 B

## 8. Own-character / rig-motion / face-tongue docs + scripts — commit e56a16f (20 files)
- docs/face-tongue/LIMITS.md — 7373 B — sha256 d43006654dc6cbe6f37bbad23455dde9f88f9c569f0315d588f8dafdac8ffe97
- docs/face-tongue/TEST-REPORT.md — 1377 B — sha256 bd070f1ee98eedac2c602ed6dcbb7cd128252dfa965f70b1575882b9996fe214
- docs/face-tongue/ark52.json — 7364 B — sha256 b50402652a331ab8247e600901d2db1821cbdcb271b0daba0ce4fb1ab5cf5a01
- docs/face-tongue/livelink_receiver.py — 15921 B — sha256 5ec7569fe82713bd64d412af8bf3e47dd76fcbc250d37eb05f9eae40e10d3e7a
- docs/face-tongue/mapped_controls.json — 284864 B — sha256 a62c4af0d2246620ffbedaaa0a877e41fe9f3c608f8bb10c6a4662f648345c66
- docs/face-tongue/mediapipe-tongueout-report.md — 8339 B — sha256 5ce9b4eb5275e60487ec01b7c40d5a9e9a3dbed715a718a90b6827027b002054
- docs/face-tongue/recorded_52_test.json — 68001 B — sha256 50d90e926bbee2330884ea0d19afbbcbf4a232aca27b011ee9fa09e45f72d8d9
- docs/face-tongue/test_data_gen.py — 4477 B — sha256 b169a94058753e9bbc6bf3396d2a3b058afa29ded3ce053e434c48f267b1436c
- docs/face-tongue/test_receiver.py — 6707 B — sha256 664f368e10152752a39c10a02e57bdff50aed202132b98bc301882c958d0847e
- docs/own-character/PIPELINE.md — 10317 B — sha256 250dee4cf02d8edc6ddf789a10d3ab48d42cf442c1dd8ab019aec9a4b09aaaeb
- docs/own-character/README.md — 2644 B — sha256 319debe520b1e12ae27e5ad4d4232aa6eac253c2642c27cfb380c5d222bc2079
- docs/own-character/TEARDOWN.md — 10444 B — sha256 0c0ea9c89dc91cac06cde78f40ebbe3f82731e90ab367dbd16ee00e71ac436a2
- docs/own-character/build_original_01.py — 12261 B — sha256 ab208e9494791c050d904caad46ca0628d72285201637467ad033d7b4e257016
- docs/own-character/inspect_pond.py — 2030 B — sha256 ee426d58cd067a119b7ee6f47715ab3d9c03b8ab85d0661594ab14517c98f8ae
- docs/own-character/pond_inspect.json — 9093 B — sha256 e9a2e6c70ce2704233f837dfdda58ee05317fb90dbf7eeaad462cd78ba252e05
- docs/own-character/qhala_inventory.json — 182556 B — sha256 41acb7d2e9bf433b83e63b0ff19d98ceb6223f95785abaf39d29f0d00012c0fc
- docs/own-character/render_original_01_video.py — 908 B — sha256 128970a24d1854fb7296d3656959c05167eaae6dcd3907ae98c0fce920484a50
- docs/rig-motion/RIG-MOTION-REPORT.md — 16651 B — sha256 db1da2e1b675c75e50af7151e356f582001be3c6cb86cc0fafd6b3754bf55839
- docs/rig-motion/pose_idle.py — 18482 B — sha256 41f43b2592fc58c6ec03517226a5ac27a95cb7691e1dbadcae02df051ba04d9d
- docs/rig-motion/run_rigmotion.sh — 2238 B — sha256 9cb7d6827b0f48fbb36e66a851bbd1cf12111862867821b931dca8ad076e07d0
  group total (working-tree files): 672047 B

## 9. Video-mocap text records — commit 04fbd6c (315 files)
- docs/video-mocap/BLENDER_STUDY.md — 10945 B — sha256 d8eb9814060eb97a03401cb2f7463d743ace1a6a2c2dee08cbbfb5daed371d15
- docs/video-mocap/face-mocap/track_deep.py — 19623 B — sha256 950bd6200fb085dc6fb4022bcdf8453656e0f85039e0b2bedd4f1f68f1b8a350
- docs/video-mocap/retarget/track_full.py — 4052 B — sha256 edd93e6de8210c83ace8598ea111e72e8aa1658eb979dda718833432ff36b57f
- docs/video-mocap/video-mocap/track.py — 2946 B — sha256 5b47f12c8a6426f3ad7fb6dac6bc2a7594cf184a7c7ab662d8925ba1094bc361
- docs/video-mocap/video006/RECOVERED.md — 2014 B — sha256 fba2688f283e444a50243cbe46a8b5c9ff56b051e1db3d27f13021366ccf47ab
- docs/video-mocap/video006/REPORT.md — 4256 B — sha256 0420ef71e609ee69d2c70217c883b9394f03fe837d6a1ea2badcaaafb6e2919e
- docs/video-mocap/video006/track006.py — 13785 B — sha256 0f6195140532053917d2cf18e152d81a8349f1ea1bf9fa27f83562b6d4877403
- docs/video-mocap/video006/video006_motion_notes.json — 2079 B — sha256 c29da78187eb1d67f3310d8fc335d809e03eca6f3e9c536160ef85aad39d534a
- docs/video-mocap/video007/RECOVERED.md — 1787 B — sha256 22f4a6402931e0b91aed87ae3c69d174c08345bbbb2f76c0f4b40d66365ca2fd
- docs/video-mocap/video007/REPORT.md — 3965 B — sha256 39d084267216ad7ce8787c520f790c872fdcda7595f73da67fbf43d3b3bc300e
- docs/video-mocap/video007/track007.py — 13785 B — sha256 3b6210531daee53eadd524d2deaff274669588b71c9659a0668d4ce9e332cc5a
- docs/video-mocap/video007/video007_motion_notes.json — 1975 B — sha256 bd91ef9c4d905f91ab95d6a92e3a050ed700d4b70f68af955d6d877aec592553
- docs/video-mocap/video008/RECOVERED.md — 1788 B — sha256 bf214d0a360e4a0d81d8c252e6012e1c043bc25b3bb92f278c4504ce3f60650d
- docs/video-mocap/video008/REPORT.md — 4159 B — sha256 6abdd225c8e100787fc5a8163cc87d433aa767b9786f7eb9b4cb5cc1612dc887
- docs/video-mocap/video008/track008.py — 13785 B — sha256 41d4224054c707aca6fd817a0e82c2e80733f9bf8343e628495d2af56c3d10f4
- docs/video-mocap/video008/video008_motion_notes.json — 2031 B — sha256 8492f52dec03c7964fcd9a83404f1a3583778be36fc86205fd4d04c1d6dc051b
- docs/video-mocap/video011/RECOVERED.md — 1788 B — sha256 8f1b6f9e275eab08df1d871da9cce95c7784a53365f9f6687237eb034ae91c0d
- docs/video-mocap/video011/REPORT.md — 4114 B — sha256 2150605459d080de82b37b3ec8511cc2fa06cb174948cf268af5e8bdf436134e
- docs/video-mocap/video011/track011.py — 13786 B — sha256 151666bb6e9d2282d3f3f808e96a4b554c015cb3c823837db34793ab70869593
- docs/video-mocap/video011/video011_motion_notes.json — 2017 B — sha256 f28de1c396c5f9df02f5b7fd8461781a6c30f9a6a85986153fd00f6e4db404aa
- docs/video-mocap/video012/RECOVERED.md — 1791 B — sha256 f492315503f393c13279bb24ed087eaa41ff997475a3af5f795e84b7e9318df5
- docs/video-mocap/video012/track012.py — 13786 B — sha256 dd9e2cfba8eca7738ce55e5889f733ce0bf3a3a6c88b5f0823a6041c812e03db
- docs/video-mocap/video013/RECOVERED.md — 1789 B — sha256 659d147a5331c021b0fe85bde7e88e66ec088f9639231cad97fc48b685ff6405
- docs/video-mocap/video013/track013.py — 13786 B — sha256 0ea94390f70afb65d4eb0b25198ccfeac0af99dd4366580fd6ca7784e213a62d
- docs/video-mocap/video016/RECOVERED.md — 1873 B — sha256 ac5366cbec0ae93cf2e9b04c8ad7a7f06a94b60f10cecbcabbdd538ec9e30d68
- docs/video-mocap/video016/track016.py — 13786 B — sha256 c2341325c3304df75f62cfb3747d1d72f01949daef997a90e812a68624a56bed
- docs/video-mocap/video017/RECOVERED.md — 1867 B — sha256 0a3a567afa73b904dfda89ce11c8896deff47053f613a6e46b5b0077b5104eb8
- docs/video-mocap/video017/track017.py — 13786 B — sha256 4d001543ee7abca7948c823fc6168d010c5577db04f09b7d907eb6806f788fd4
- docs/video-mocap/video023/RECOVERED.md — 1876 B — sha256 b4747138c4789e1e586d178d885c36786bb4519ead3bea38dddc98cd28966064
- docs/video-mocap/video023/track023.py — 13786 B — sha256 4b2b112d99464ff7bbb2611abe425b452664e004a4acc96840e42b61b719130f
- docs/video-mocap/video026/RECOVERED.md — 1872 B — sha256 b328253847bb72b35b89448724b8d57e1ee29e4b8b452f0282a9c20c4917095b
- docs/video-mocap/video026/track026.py — 13786 B — sha256 3cb34c618845671ddb366ad3a3688a376a938620c71e043e340d5ff8445ec86d
- docs/video-mocap/video027/RECOVERED.md — 1871 B — sha256 e7d1e9005184c765a37ba893a409b8506012ab6ecc6ebc93e9a0f1572c069c28
- docs/video-mocap/video027/track027.py — 13786 B — sha256 9008c5655f708b04298e4f3564f632ea78de370a31a5eb8a5fe577d5d654e832
- docs/video-mocap/video029/RECOVERED.md — 1792 B — sha256 12e170ede712e85d9b33fbaa2420155c42040991672da0e072ae3c0f73063f8d
- docs/video-mocap/video029/track029.py — 13786 B — sha256 43faeb497c052e8552fe003095ca992c91bd9e2ed3ee9120f7c4b86cdd9b1adb
- docs/video-mocap/video030/track030.py — 13894 B — sha256 b4af98f0cced72f546ee4d33de708942e462d303b77ab128bdf9fc9c7e01a617
- docs/video-mocap/video031/RECOVERED.md — 1025 B — sha256 338dc12551ace54b0c7cbd23e23d1d7be07eb8cd5665136a9ee560cd517f901d
- docs/video-mocap/video031/REPORT.md — 4409 B — sha256 98501f02cacfaa896c6a218e4de3b1eb6d66f4fafd5a9d7908638e5c2d2696e5
- docs/video-mocap/video031/track031.py — 13894 B — sha256 2dcd0e9194abc759fc4d975b8baeb41e75e505db9d29478673202b386f181d22
- docs/video-mocap/video031/video031_motion_notes.json — 2451 B — sha256 568a4e14493aa64fc245e6818ce68fe1797d86c76b65626906fe73099377d3e9
- docs/video-mocap/video032/RECOVERED.md — 1111 B — sha256 35f9c3fe2f09245b942c714a911b570da384660b6ad11d50a3175230d9233d94
- docs/video-mocap/video032/REPORT.md — 4569 B — sha256 875ad637a3cbf4a8987dfcec3ba8e40c91b01006f71d6595c58c795471352d12
- docs/video-mocap/video032/track032.py — 13894 B — sha256 f1d05d6d5dec40f082bc66e98f680a1f5638e55b583426ff7ff3ba1ac4836fe1
- docs/video-mocap/video032/video032_motion_notes.json — 2547 B — sha256 da22d7e7a4a2461976b0016518ab8acc86cb6aff04e8b9e7eaf3b5bb1ef625c7
- docs/video-mocap/video033/track033.py — 13894 B — sha256 fd4aac004cdd39fd76e5e4c54abd59dfd8491e39fb7f1c34f129f20b89861e40
- docs/video-mocap/video034/RECOVERED.md — 1111 B — sha256 cb8f5459628ad454641962d5b613c9e6cc4138a1a04682d3834fcf1040feb9ef
- docs/video-mocap/video034/REPORT.md — 4357 B — sha256 fbb210182f4c7942240a5923444fd9db30c8cf7c85c1d90f7ff182ece6ce59b6
- docs/video-mocap/video034/track034.py — 13894 B — sha256 13587712961d58be6ce96d0367e9d044fe159f8c7ae44ad8a9cda56ae9991fc8
- docs/video-mocap/video034/video034_motion_notes.json — 2368 B — sha256 00256fa8a1102eb1c30c7a40025de4ba9050b45940c18e86c1ab30ec3e8b3529
- docs/video-mocap/video035/RECOVERED.md — 1011 B — sha256 8430a2bc610789e136a0a7f3715c89376aca2f2c84f6c92dfa0a69657a2045ca
- docs/video-mocap/video035/REPORT.md — 4373 B — sha256 bf948d335c5ad74143ee9c3a37690b48fc78eb87fb17eb57f35d333fc4d73e22
- docs/video-mocap/video035/track035.py — 13894 B — sha256 dda625963e6cbb065fe466615a08c51437e186827930eb1b04c5102202f4ea9e
- docs/video-mocap/video035/video035_motion_notes.json — 2418 B — sha256 20f9ba2a00168438b64909c94c38c2d3871ce08fb2e1e9858787f820b9f63d82
- docs/video-mocap/video040/RECOVERED.md — 977 B — sha256 8c3b1239d191c4c5e77626a8741ed4601e31f75ece6771a388031215b6206854
- docs/video-mocap/video040/REPORT.md — 4314 B — sha256 cb35ae96fa9bcf037a8b881111ee3e9778bfe7ea75bda82a72972582470a073b
- docs/video-mocap/video040/track040.py — 13894 B — sha256 b1463af65e6e0b5280dec8fd03aa9d84519753886cbbd17335a31a2d5ca217a5
- docs/video-mocap/video040/video040_motion_notes.json — 2433 B — sha256 58903bd73fb7a4ac463bf8982ae211249d688302b45d9948482af09915e027d8
- docs/video-mocap/video041/track041.py — 13894 B — sha256 48a77159190bcfce4b0c9fffe6eedc4af89949ba84f05d830bece8a9b3d291b4
- docs/video-mocap/video042/RECOVERED.md — 980 B — sha256 bf48b6cf5711b44eca7910a3a766647acec8b4d5289662ad7317a8953bb19e09
- docs/video-mocap/video042/REPORT.md — 4457 B — sha256 bcb3532c61686897fd087c1840714df2c513b26e0514d2c0a337ec72f35c4510
- docs/video-mocap/video042/track042.py — 13894 B — sha256 92413b166fd2f5265e8d47029ba31a731fc8aa3e0fcbaf50caace64e2b422106
- docs/video-mocap/video042/video042_motion_notes.json — 2453 B — sha256 f2568c0b2e4af5957a78cd4e4e648eb164659f96a16e93b616f74215eede4ee3
- docs/video-mocap/video045/RECOVERED.md — 979 B — sha256 eaa93b0f626add4135e4db821e8571a571e6646de70fb189253cb24550a159bf
- docs/video-mocap/video045/REPORT.md — 4311 B — sha256 1c3c2e9f6bb26d1ae2692695017d3a558c36ce458049d0b90b53389d6d0aedea
- docs/video-mocap/video045/track045.py — 13894 B — sha256 ec8dfe4b6356da55219c80f5b6df4a895bc227618c9446a9318835b11adc7d78
- docs/video-mocap/video045/video045_motion_notes.json — 2383 B — sha256 982c2eb213b297ce22d16e385b23f98104433ddd2ce78f778b632810291a9354
- docs/video-mocap/video046/RECOVERED.md — 977 B — sha256 f97439bbf7d1f3eace55cb822884379759c73dfb0efaef167678e8057f40e7fb
- docs/video-mocap/video046/REPORT.md — 4326 B — sha256 9fd45854dd9100a60be53f5b0c4fa56a34c8e54faa8d23223752d30e22e9febc
- docs/video-mocap/video046/track046.py — 13894 B — sha256 aed4b24542cd21ba075151e3153d77317eb7c0f856228a9222a50afab786e379
- docs/video-mocap/video046/video046_motion_notes.json — 2463 B — sha256 d8c13620e2f5f26174239dafd8ce505a9397f1bcf3ac744e9efbdd82d3678af6
- docs/video-mocap/video047/track047.py — 13894 B — sha256 3f80d9d20a1d39abebda9bb0d2d1a94769b12cf73ed288d73534e602c702c44b
- docs/video-mocap/video048/RECOVERED.md — 1110 B — sha256 8ca35a484d055d1e01d8e464d79c59f1f11845e0059f5555da842c0f5de28c18
- docs/video-mocap/video048/REPORT.md — 4263 B — sha256 26f72dd63abe4cc0efad5fa893ae43f04b35001d0f7560d297c1b916b21a8507
- docs/video-mocap/video048/track48.py — 13940 B — sha256 dfe53fccd5a4ce646b1718251432efa7fb9cd3580d97f95851db1c75a400702d
- docs/video-mocap/video048/video48_motion_notes.json — 2303 B — sha256 617ea6c82b31ddf7466128f35db10d20f4972520c8ad84891222ebe92c51ee31
- docs/video-mocap/video049/RECOVERED.md — 1108 B — sha256 e14e07ea712af5628c34df2c0b612f13483582697674251b29629cf862847902
- docs/video-mocap/video049/REPORT.md — 4222 B — sha256 c0622c079bac77a55dbd0c9caf6fdf8310baf19ba064672baf2948a5a919dcd4
- docs/video-mocap/video049/track49.py — 13940 B — sha256 ea0121f3cf6693304a9a966e432c8211afe5653adef9f6720765d24f3174f6fb
- docs/video-mocap/video049/video49_motion_notes.json — 2281 B — sha256 6d524d6ce70372cec33ef359dd6099ddee0f4444057829527e1389542e4a14ec
- docs/video-mocap/video051/RECOVERED.md — 1134 B — sha256 3cbdae0b22edc324abde49099c9976961f2fb649d04b8e56fada8aba2a48b829
- docs/video-mocap/video051/REPORT.md — 4281 B — sha256 14b1ac834f4d085833505f09c3e53c1a83ab0a1efc51e4da3148853a8f81b2b6
- docs/video-mocap/video051/track51.py — 13940 B — sha256 8f9564ac6ed74893815d685b463e824cb28513295a2c567b382ff9c5a4fbde4d
- docs/video-mocap/video051/video51_motion_notes.json — 2314 B — sha256 8baefbf2939ef7b9f0e259c72db676e0832517a34e44688253c62d669222218b
- docs/video-mocap/video052/track52.py — 13940 B — sha256 b4c2564f32dfa5f9b6e4b7f7be28b7e514e894bdef258d05d3e7036e70441424
- docs/video-mocap/video099/RECOVERED.md — 1585 B — sha256 4a7e9b29c1b7c852ef58fb1f1aca8cf1cb03c4cc781a7edf1b066c55468d7357
- docs/video-mocap/video099/REPORT.md — 5059 B — sha256 aed071464437591671be53983206be37eee0478bfc7b975f8884f1b61a1de07b
- docs/video-mocap/video099/track99.py — 13685 B — sha256 c17f911b3f803a1a6b8fbb9e5b19b88c56bd139d85c1b3399c626c87fc649323
- docs/video-mocap/video099/video99_motion_notes.json — 2756 B — sha256 7f0ef8413f3b4d2cae6c90c298b4e404d6c9f61ae449f0601650e40bc786e329
- docs/video-mocap/video111/RECOVERED.md — 1585 B — sha256 f1ae5245b02237ce4499b20fdffefef839c655ec9ffd7d1a99fd8c14a6d66636
- docs/video-mocap/video111/REPORT.md — 5002 B — sha256 d8f6ef1d7525e1a277bff8535c7e7b859302cdc712e880e22f1f515297166e2e
- docs/video-mocap/video111/track111.py — 13693 B — sha256 e40baa71b134fa448cf872aacf9fee241c3499cf21d6a4ea21b9baf54b6defcf
- docs/video-mocap/video111/video111_motion_notes.json — 2612 B — sha256 4484ba2f5bf7b4f248b499e3004945cd5dcedf85d20aa92fd8bb33536d04fecf
- docs/video-mocap/video112/RECOVERED.md — 1585 B — sha256 8f1db506fe028ad301873ea5497ea332e71d2de53bec9604c0b98ca3500320ed
- docs/video-mocap/video112/REPORT.md — 4949 B — sha256 d0363dc2bcd088e77e19282f737cad49492aff7098c14782d86e36a2cd032561
- docs/video-mocap/video112/track112.py — 13693 B — sha256 e472cd4cb817ec7b97627c8d97d7c97bb2686fccec21c80ebe83b20dc0fac005
- docs/video-mocap/video112/video112_motion_notes.json — 2685 B — sha256 1bf645c45ee8db3f49b4ac2ec5c531f16e35343e8af00446353f294352473d72
- docs/video-mocap/video113/RECOVERED.md — 1585 B — sha256 c003dd2e1e242f1cc798bc0fab0a4a54c7bb2be3bf82fc5d8d1132b0c4081029
- docs/video-mocap/video113/REPORT.md — 5308 B — sha256 642efc1c11acdd55bad8b3aaabe6a9aa3725e6a1db025bd48c4a5957e3265f07
- docs/video-mocap/video113/track113.py — 13693 B — sha256 c12340c1cdd2fb8134e48a3965cc1a84be424a2b802eb5debab081daa5f31340
- docs/video-mocap/video113/video113_motion_notes.json — 2888 B — sha256 9ce53b14fca10a36bf10bf50a7ba5efe8cd4f3d9cfdf4558e30f81592559c7cd
- docs/video-mocap/video119/RECOVERED.md — 1582 B — sha256 76e5a6f8d68ba615b2e25e33e9d54772ce0d8c5b35faa75a4b3961593c0bf001
- docs/video-mocap/video119/REPORT.md — 5020 B — sha256 1a06d47036f22a043a2b4b2b8e49c0f08f867eba89b0e06c1fa1c1e07fc56371
- docs/video-mocap/video119/track119.py — 13693 B — sha256 457b0090ee79ee07e4f599f40131c37e7b6eb7e715fbf0d50f0d28fe9b4d2fd8
- docs/video-mocap/video119/video119_motion_notes.json — 2711 B — sha256 8e176ad82baf36e453c10f558903c4fae2a54652dd8011512f4d13c48fc0c74e
- docs/video-mocap/video120/RECOVERED.md — 1590 B — sha256 69fccb80fc031dcdb12d1909716d3ff004fdcd7154ffec7b2df2178c868725e9
- docs/video-mocap/video120/REPORT.md — 5142 B — sha256 221d6ea46870225d1d5b4e418c2c907d4943768de234d95ff14cc742c167c5b6
- docs/video-mocap/video120/track120.py — 13693 B — sha256 0044dc307ea869dbc066ba912d2fb1602bcb9194de013daec753b971bdd0997f
- docs/video-mocap/video120/video120_motion_notes.json — 2746 B — sha256 270929ac49566bf3b8681a0bd34d1c03496f4a65990871220cad9fe4ed86f976
- docs/video-mocap/video121/RECOVERED.md — 1585 B — sha256 9779cb68efe1c754a3233b3d8552283ad64c62966ab8b922e7a23e2205c9c6c8
- docs/video-mocap/video121/REPORT.md — 5028 B — sha256 f6aabbbdf70d5caedc73f0cda453fdff373fee733559d82e2c664b8cb55a8995
- docs/video-mocap/video121/track121.py — 13693 B — sha256 572a4ba78895ba0570ebfccf4e8d6d024dbe1b8ea6ef71a2df89589db3053e5f
- docs/video-mocap/video121/video121_motion_notes.json — 2679 B — sha256 0fa7ef2b11d5a73991eebb70264f483a8b87f5960045c094c47870dda796456d
- docs/video-mocap/video124/RECOVERED.md — 1585 B — sha256 6644ec917868039c85e4a0dd95f872aa03a1d1407f6feec7684e98a3f1b46b17
- docs/video-mocap/video124/REPORT.md — 5044 B — sha256 37a240b4b118a3761761f37c2c46bf06ad363bcb55976e2effb59f57771d538b
- docs/video-mocap/video124/track124.py — 13693 B — sha256 6c90db8888ba26ab52492a8f14bd579f8801d4d2615d481bf3ceb63e6db96fb4
- docs/video-mocap/video124/video124_motion_notes.json — 2637 B — sha256 99c59b5b049d765ea334aeaf5e0e8bcac07fde3d9c0a6ac499529f301c7a57bd
- docs/video-mocap/video126/RECOVERED.md — 1583 B — sha256 74423735ea475747a1cdd9fae99af55f66f7976b56146939590f92addd217483
- docs/video-mocap/video126/REPORT.md — 4791 B — sha256 e496959d3100715cbbe85d355bc5e3ebfa84f4cd831b7187dc10ddaac84a9adc
- docs/video-mocap/video126/track126.py — 13693 B — sha256 a62bf9728c0b7d13e5ca6bf1f69269176077f69481306a224256d842d0b91245
- docs/video-mocap/video126/video126_motion_notes.json — 2561 B — sha256 aa26be53ec9ac8d293a5ccb32a15cd9b9d1d0016e5b3de1e56d339dc54055e2b
- docs/video-mocap/video128/track128.py — 13693 B — sha256 5bfd361eb84ee957ea363565842692a9ef18ced6392854bd0003c62c8f576973
- docs/video-mocap/video131/REPORT.md — 9684 B — sha256 82f61c66877735a826ed73c3cb6c88ac8e5d7c7166b0d88d3923d94e8b9a9b9e
- docs/video-mocap/video131/track131.py — 13749 B — sha256 d83c2f3609089f4e0d80c46493e404ac5fc7aef976f7c1cb4db6627c559e29f9
- docs/video-mocap/video131/video131_motion_notes.json — 4630 B — sha256 68bac9d7cb40084f132e388a8667392941775b05b62662c1908913aaa2f84d85
- docs/video-mocap/video132/REPORT.md — 11280 B — sha256 a383274b11193466df6ae87fa08bdd04f214c01c58e0b508865479e3d2758f88
- docs/video-mocap/video132/track132.py — 13749 B — sha256 00b9424ab38d2aaf4c253c1ebdef74e21a81d460bfe2bd79f902c849699a4f1f
- docs/video-mocap/video132/video132_motion_notes.json — 3307 B — sha256 94ee6afdfc643f2b3d3a240f5558660d469087ef933d53dc82bc0360221d3545
- docs/video-mocap/video133/REPORT.md — 5042 B — sha256 545ca1bcc1dbff9304d3cd0b513c14ff2df3a3ba35cf898cb09f300fb96f7c93
- docs/video-mocap/video133/track133.py — 13744 B — sha256 ad656ad1aae7431d4c27cdfe8a53613ca12c9bdab24429750f461490927376a0
- docs/video-mocap/video133/video133_motion_notes.json — 1998 B — sha256 c59256e01fed281c97260df2639b4d58c8c3a43b7835ab8c63532ce53200659e
- docs/video-mocap/video134/REPORT.md — 5077 B — sha256 88e2d55461da6156b1b69b55f68d6dbe01cfdde85ac6db61a722d3d8e51718cf
- docs/video-mocap/video134/track134.py — 13749 B — sha256 7186dfb94252bd5e0251939290949b2221d6831c5be2bb9cef26a4275f51cd7c
- docs/video-mocap/video134/video134_motion_notes.json — 2146 B — sha256 35153a6edefecf6595eb1c66eced44e53e1b3485353d90ccc34454da413cdfc9
- docs/video-mocap/video135/RECOVERED.md — 1175 B — sha256 474d62d5a8ac960200328861b90f6f626d1926c8f046fcd910954e8bf1730977
- docs/video-mocap/video135/REPORT.md — 4760 B — sha256 908934ba938c6cb300264c629c93ba384499059194c4b34b8583211af2c50f36
- docs/video-mocap/video135/track135.py — 13975 B — sha256 6e1dd3bedcf32d63783c0b14a832948da25e552a17228ea95cc67533def05d37
- docs/video-mocap/video135/video135_motion_notes.json — 2392 B — sha256 9f13f8e0c3201689a69b58601dfb782e525a448eccb50c30f52fceb267b2cb8b
- docs/video-mocap/video136/RECOVERED.md — 1175 B — sha256 37aabf1d6bfdc75c6f959dc8dcdaf4a8a66a32700ec742cfeb753627fe8835fb
- docs/video-mocap/video136/REPORT.md — 5162 B — sha256 40a2574ca6eb19f8e210030bfdf40316a585c1f4b191b2adf4843a9d3a370d09
- docs/video-mocap/video136/track136.py — 13975 B — sha256 d126b303575219e0133407eade939e6581c055d78fc1b40fa1f6fedb57f67d82
- docs/video-mocap/video136/video136_motion_notes.json — 2625 B — sha256 f1b618c90ac80bf55c15bd81c6c53976854b158611e620dc46b2015293b43abe
- docs/video-mocap/video137/REPORT.md — 7748 B — sha256 b5c92f98fa5a86dbe84ef8f56a9856b78c0e194e2920de93b241fc74829f9724
- docs/video-mocap/video137/track137.py — 13980 B — sha256 fc2a640693a1a7e92ff26631219b2d46de9a779467dc818545a6321b84fba096
- docs/video-mocap/video137/video137_motion_notes.json — 3030 B — sha256 90537f9d112fa4f7ffd433db9ab5c7fbe4ca0c8e7b448c20e9b888c425311e24
- docs/video-mocap/video138/REPORT.md — 4055 B — sha256 d03f3f4a0fe40d3d5d77843713d0c40677441d1e1b86ab99de60679895a4908e
- docs/video-mocap/video138/track138.py — 13857 B — sha256 61f705803661176e6ceaea6a2497df280a8526acbe7dbae103236153d74749d1
- docs/video-mocap/video138/video138_motion_notes.json — 1164 B — sha256 87c8daa3af02893fc3a483bc485fae3cd80b377770c34e8cb6ee374a9fa5422e
- docs/video-mocap/video139/REPORT.md — 4116 B — sha256 6c57f8f5f76ceddf6ff1bab08f38354cb2d203044dbcf5d0ec11e3acfd7e65ac
- docs/video-mocap/video139/track139.py — 13857 B — sha256 6898af048080f8a600a4ed1aea81bf11abf07a5955a166c4ef70cb51a4af9845
- docs/video-mocap/video139/video139_motion_notes.json — 1052 B — sha256 9c34cece061e0b8c3f2678663c7307d1210097eaf6e0c2661e559a08b810dadb
- docs/video-mocap/video140/REPORT.md — 3503 B — sha256 44372ebf7630de50d733aa213a0ef11b78f3028745c1fdf9df848542c82c0365
- docs/video-mocap/video140/track140.py — 13857 B — sha256 fd968f9fcff624979f6905732a4b4cb1706acf15253ac03acd5a0af43241267e
- docs/video-mocap/video140/video140_motion_notes.json — 1023 B — sha256 a2171b3d70fef2cc7d2888d772c547f67676ee898c57a5f44b2f5ee27314ab32
- docs/video-mocap/video141/REPORT.md — 4327 B — sha256 5be5b2fac51f78b4f4203c91a82473bcc98a53e8fe52e0645d09502caff83000
- docs/video-mocap/video141/track141.py — 13857 B — sha256 41a04bbc59b1d1195cdce71081a4d0e1bd1492fc0de1fd51371c3e40ac6df774
- docs/video-mocap/video141/video141_motion_notes.json — 1082 B — sha256 f45d90fdaf4296ce09833a23e62ca25d3048635daee4e3bc47d1e9b941800311
- docs/video-mocap/video142/RECOVERED.md — 1303 B — sha256 5d88bf46b1d60656df1044e5f90c16cf9cda884de0168cc002df9f4be7afce0d
- docs/video-mocap/video142/REPORT.md — 4970 B — sha256 8c734819eef77c7764c614d7f406069520e95c035d52383b9ccbff38905b6f8a
- docs/video-mocap/video142/track142.py — 13975 B — sha256 e11b0e82710c7eb801e76411ae28068b26386ddfb6d347bb45855ee304e2b34d
- docs/video-mocap/video142/video142_motion_notes.json — 2494 B — sha256 93abca580f9256fa0a26ee71aec2cf9df8bd2f0f421a9c10c90a9962425d57fc
- docs/video-mocap/video143/REPORT.md — 7638 B — sha256 6c1a2766cf7e4192815d6da4c4b626840ed297fa3c967f3540a36beb14cad352
- docs/video-mocap/video143/track143.py — 13964 B — sha256 e986ff07e44b60a8f095dbb921487b1f59716adee53289b43c1f795384988bad
- docs/video-mocap/video143/video143_motion_notes.json — 3541 B — sha256 aaac8d8a1b4338dcdaf5f4461eb8ff8de185bf2ac9f7a21f094d07a40e033583
- docs/video-mocap/video144/REPORT.md — 6806 B — sha256 f43e1ec3f7e21e95613687016f97b8f13829f044615238037f42a4b9fa360637
- docs/video-mocap/video144/track144.py — 13876 B — sha256 bb40a0944573a6d363a69875a5fdfe175fa83cacae1136e18773ba7314fed2ed
- docs/video-mocap/video144/video144_motion_notes.json — 3543 B — sha256 c287657fa38b3d1fd047656f4a31e2a63c86bbbc774273671d06d40637b58054
- docs/video-mocap/video145/REPORT.md — 6841 B — sha256 e00f51046ab5a038a836c1bc675c74aa275c19834c1f636c66873c89dc540062
- docs/video-mocap/video145/track145.py — 13912 B — sha256 39139f1e84e0b9549f3d111bd683da9958770b60ff74de21d3a07d778414acc9
- docs/video-mocap/video145/video145_motion_notes.json — 4296 B — sha256 75fb7b9f2dec018070ab1845170f7c453cdf0423eaba8c4c644d64d873c51b4e
- docs/video-mocap/video146/RECOVERED.md — 1479 B — sha256 5e3e75b5d0bcae173883f955d10ab005a63f965fc56e56c210155a9e2b59fe0b
- docs/video-mocap/video146/REPORT.md — 7033 B — sha256 412703180e8f170be74f7c9b45c01cc76c6b66ec439d2331e8872c1df3d94d40
- docs/video-mocap/video146/track146.py — 13973 B — sha256 31dcd5fb6853d033bddcae4be9cd312b7992376f6dab8b9d1f43b897d29020ce
- docs/video-mocap/video146/video146_motion_notes.json — 2571 B — sha256 f2cca7e35de6c37b4815794cdc7d190485486552248091a01ca9141d73a802f4
- docs/video-mocap/video147/OVERLAYS.md — 1678 B — sha256 26217986b15eb86851a8c4dbf43fe9a1035201171dd0a8e520682ca1fa8e5217
- docs/video-mocap/video147/REPORT.md — 4519 B — sha256 39e402e3c44a7d5173bcd66dc160feeb59900e9a5d04a2980133e8274d9dba99
- docs/video-mocap/video147/track147.py — 13978 B — sha256 4c5d7e1f374ea730d1223e4ad1f81de22044120597741223ff89b1962917cd21
- docs/video-mocap/video147/video147_motion_notes.json — 1260 B — sha256 4fc6428d4025897c1203061c5f6d43ce6ab425df9689409bdb3f4a4f604d21c1
- docs/video-mocap/video148/RECOVERED.md — 1004 B — sha256 edfd5baa0c31f85e000adc4ed33870a8b7761d96cd23e63d5aefed69a52d69f1
- docs/video-mocap/video148/REPORT.md — 5311 B — sha256 6485a20a081d3eafbc4cb3e34c6b5db7c909149b9f4ed81a47eb6265a58a4332
- docs/video-mocap/video148/track148.py — 13659 B — sha256 fe56b5f2e14d0a0c9e15e540fde575e9b1bcea5041075bb2e9b2ddd3ad4dff21
- docs/video-mocap/video148/video148_motion_notes.json — 2358 B — sha256 8098ddc11e7ff17935a9a8d77ac49c816a91348d7bcae503ebad560fac032acf
- docs/video-mocap/video149/OVERLAYS.md — 1688 B — sha256 b0546c837553684ea8f5e7aedec51ce2824d2fd9a06fd879fca6bab58bf22bd4
- docs/video-mocap/video149/REPORT.md — 4762 B — sha256 a5b54a8c73ad377bc9f687bb89932219a793bfa2426c97fb31926f75561c8786
- docs/video-mocap/video149/track149.py — 13664 B — sha256 6488ed642756f97b4082a37505f0d10f7700fc09074f05482a20ed292d81b1b0
- docs/video-mocap/video149/video149_motion_notes.json — 1664 B — sha256 b8530094408430720ac35a5761d691ada020b857cd3d34a929072c7188b65613
- docs/video-mocap/video150/REPORT.md — 5351 B — sha256 ba91a0cb530e345b18644558205def4841ace63a1a5a8a8a04452eab1d1503f1
- docs/video-mocap/video150/track150.py — 13978 B — sha256 aff8d813b6759a4d6de9e57e005737b5e402975b7fcf30692dd570499e93e1a9
- docs/video-mocap/video150/video150_motion_notes.json — 1675 B — sha256 f245fc03f4d1389327acf88baa0a4330a84b90845d2b9fea421c0e09f5279474
- docs/video-mocap/video151/REPORT.md — 5490 B — sha256 876b0eac0a578220effcae54bca255f31bd400679419f0d82f2d202dccaa588f
- docs/video-mocap/video151/track151.py — 14033 B — sha256 3ba2edc01dbfe11e8ab0eeddb88c83003514ecadd6b2b2802b31a9fed85e5fa0
- docs/video-mocap/video151/video151_motion_notes.json — 2447 B — sha256 94dd6132ca48f15aa30d0d86058cb557b61b2ab218a09d043c4f6f87d905df8e
- docs/video-mocap/video152/REPORT.md — 4743 B — sha256 bf55f2e8d68bec613fabfc87860e59ed3b54f22af933a09c9957759019cbeee8
- docs/video-mocap/video152/track152.py — 13978 B — sha256 c23ac93ee5eebc675c9f4a49c9d1caa4ddb75655f0b833da522979b6390784f3
- docs/video-mocap/video152/video152_motion_notes.json — 2216 B — sha256 c7bdc1132faa4e3a2b77769acfe6286c519bf34585bfc0a359e4c24a322a2b15
- docs/video-mocap/video153/REPORT.md — 7484 B — sha256 ce3c012e919bd73da0fd848c81c08e05190d5b5317630194b51514c36f33bb16
- docs/video-mocap/video153/track153.py — 13878 B — sha256 fba4df2b15a0a3d5a192eb51ccc502c14965ea3d55adddc53ff6c50e35f33ba2
- docs/video-mocap/video153/video153_motion_notes.json — 2883 B — sha256 d494db0116b1a78374659b4e1d8943e41afbe5ff9fc3d4bd6f888b8a94612b5d
- docs/video-mocap/video154/REPORT.md — 6456 B — sha256 946cb56e0e1edba1ff38f701fa7d672f2d37a65ad6e0719468fc48d4a5e36b82
- docs/video-mocap/video154/track154.py — 13978 B — sha256 db4d9131e45c8a91f205c95f8dfe359cfb3ee0825681dd3d1e337beb0e9d1ad8
- docs/video-mocap/video154/video154_motion_notes.json — 2874 B — sha256 fb5916896229b598c1744fccbc93fc4f28b96d785421776b8920e62ee03ae4c8
- docs/video-mocap/video156/REPORT.md — 6082 B — sha256 eb023b6dd3d72ed7554929ec1aa340ae6cd932f26ecd53a202242a93ff4d44b4
- docs/video-mocap/video156/track156.py — 13978 B — sha256 e0153fdbcc92c2550bd01c6b63a14f97949c57ece53875a33e0a0860c4928665
- docs/video-mocap/video156/video156_motion_notes.json — 2768 B — sha256 9d22790f54c1cb9066e11499862353f2e1071d29038b05b5a0cc2a0af432b3e4
- docs/video-mocap/video157/REPORT.md — 5676 B — sha256 7b87c7fbe76231e7e9e9c8a93f33b4ea690af7b441a4e3774c8874cfbde86027
- docs/video-mocap/video157/track157.py — 13984 B — sha256 4db62dc5fb09104414b5a30d2cca6a96d8b60291d7538819277fb90d56b1bd0d
- docs/video-mocap/video157/video157_motion_notes.json — 1987 B — sha256 b9e8a191e8df6c0b23f324ef4ae9ef906844f08385961772446840444479ea8f
- docs/video-mocap/video158/REPORT.md — 6184 B — sha256 f7e8cc422a5dfe3e78d9caf978b365c4a96e17bc47f6ce1c999ee9a2d8f3d8d4
- docs/video-mocap/video158/track158.py — 13984 B — sha256 2c26a63bb9ca2e43cf9466a16daec126a0615b68f2c9a180feb68bc61b541e35
- docs/video-mocap/video158/video158_motion_notes.json — 2008 B — sha256 76e54a90fb8c61a5edb15d98b324a08f51781d30d99f2ef6b8b76dd45131b992
- docs/video-mocap/video159/REPORT.md — 6748 B — sha256 d724befd980ee39a8dfc038b8095ebffb2fce3aa3f2152099c948ef831f6f589
- docs/video-mocap/video159/track159.py — 13984 B — sha256 5eb8bb62590d9bc98bff3729ca89a1e56f29a2bae003dd7bf90b2e5f60b09c59
- docs/video-mocap/video159/video159_motion_notes.json — 1919 B — sha256 189aa136110d2144e668033bee4ac9952d07d97a9eae9e05f34722002fdeb781
- docs/video-mocap/video160/REPORT.md — 5738 B — sha256 c380415f7376fe15fc1c43560fabaf14c466f8bc5fb6148e5f69a8eb20c26db0
- docs/video-mocap/video160/track160.py — 13765 B — sha256 c1bcd1bff175c026ed720a39e621949a3ccebce759fbe92dd2ea585b287f8eb1
- docs/video-mocap/video160/video160_motion_notes.json — 2373 B — sha256 e8ac4750a08bfcad89144ff93346be982924598a922414c9c5bd03c7e38999f0
- docs/video-mocap/video161/REPORT.md — 5803 B — sha256 c00f14843adcbd0f151a0667fb81e75dc78eca5efe14c43ff9fa2d2c3a38d17c
- docs/video-mocap/video161/track161.py — 13818 B — sha256 18ad4f902f655097722feec2fcb7d591738ba0e389207abaef02299b1c752a2e
- docs/video-mocap/video161/video161_motion_notes.json — 2595 B — sha256 64889a4520e2f3995a018c715e5bc20d34d8a7e61fb9c93ba565bd0853249151
- docs/video-mocap/video162/REPORT.md — 5792 B — sha256 7197a2a68e4bb8edd709d62804491bd9548a765c2ad122648537160d658a2b0c
- docs/video-mocap/video162/track162.py — 13776 B — sha256 256bac0cd6e147cff39b02472b83e2f9805aa87bef4893bcd3d669a6457c004f
- docs/video-mocap/video162/video162_motion_notes.json — 2720 B — sha256 1924d4eac3425b888e6d0e6eb6a8846a17e9da2f66da7687886e45f2f1eba935
- docs/video-mocap/video163/FAILED.md — 1131 B — sha256 15c08290ce2d93f16636972931d231a0add29b0c4487e8e6d500fdde026bf921
- docs/video-mocap/video163/track163.py — 13973 B — sha256 d47c3e112ef5a7d059160906fe60f1671f9e520a3869664eee2180ca49adfee5
- docs/video-mocap/video164/FAILED.md — 901 B — sha256 1ba4c9ba6d55d2b44d39422f8a5d9d4cb25384c3002d9f551f7784684b510820
- docs/video-mocap/video164/track164.py — 13973 B — sha256 6a5cee5becacc622fdfd6e6378e7045af043b4c7f40d46670b9e8b7f57745f25
- docs/video-mocap/video165/FAILED.md — 901 B — sha256 c565fafd726be6ff9a19db0543d6c49322fd203e91069346e6a8b9bc826dbd1d
- docs/video-mocap/video166/FAILED.md — 901 B — sha256 1c543029c54f9c72a1e0b2b8f757447e1d610033362481351037b5d1b29547f4
- docs/video-mocap/video166/track166.py — 13973 B — sha256 e42458650878f7e1935225c8cbb32f0e7733d3925b649521161e25c8fbd52896
- docs/video-mocap/video167/FAILED.md — 901 B — sha256 0887162a64859acda26529045345f767cc67fe8615856f30787f4413da6268d7
- docs/video-mocap/video168/OVERLAYS.md — 1999 B — sha256 a7c1b9e6f43bb272efee8f506e501af31134f4765d270e38e3b0fcb6b489f7ba
- docs/video-mocap/video168/REPORT.md — 6230 B — sha256 e9cb9aa1222089853316f1f087a9741b3d6f97870d2c820177fa85b524f199d5
- docs/video-mocap/video168/track168.py — 13973 B — sha256 25b7538fc68ac11618644aaca2d726189230202f8c15ac1866fc9878e50ba202
- docs/video-mocap/video168/video168_motion_notes.json — 2460 B — sha256 4898277a06aacb9b636668ea50efcd8ca1c68789350a5e5657318dbaca16b6fe
- docs/video-mocap/video169/REPORT.md — 4399 B — sha256 0d30de536e1e41f9f8a18183b35f9a6763b59da022bfd42b31dfa425fb13575b
- docs/video-mocap/video169/track169.py — 13978 B — sha256 fd997797943327dd3517c630575d5ba78b7399704914d94265af4ba07947d210
- docs/video-mocap/video169/video169_motion_notes.json — 1417 B — sha256 480d411d1df21049fb408b12ac54d4c5f75bc611d918ddc904c23a30ae254330
- docs/video-mocap/video170/REPORT.md — 4598 B — sha256 ae99c90dd0aa1884b9eed2104cf70ddde00be767c459ed7de648e228e74755fe
- docs/video-mocap/video170/track170.py — 13978 B — sha256 2cbb91320e59eab19f1e0c61d4504c203bd7d5df2a7c332d5a8912f9313bd1f6
- docs/video-mocap/video170/video170_motion_notes.json — 1276 B — sha256 592151c7092497d987ea1432de34ed5e01aa88a1aebe2dd7154631bc9b8fd2d8
- docs/video-mocap/video171/OVERLAYS.md — 3447 B — sha256 ae330fc535c5b6fabd1bc0c2e3b83d61a9118007505d0009fa67c90440b69787
- docs/video-mocap/video171/RECOVERED.md — 3591 B — sha256 fc6d32148e04469d6b769eab1e8aa4807bd19ae9277ce9221d531702781e5e63
- docs/video-mocap/video171/REPORT.md — 8367 B — sha256 448945456f6d29b960facb5b90c2dd761c000181c3b45d1fbe5394d3e1deea8e
- docs/video-mocap/video171/track171.py — 13973 B — sha256 05888aeee4a6670e4725094b3ed8fe968dc2240c9d308086c9a13fd607fd564f
- docs/video-mocap/video171/video171_motion_notes.json — 2503 B — sha256 1b348f8db39e04ea1f7af843a1e7dcbccb78d32d6b6102be69e1d874f88a3966
- docs/video-mocap/video172/FAILED.md — 692 B — sha256 a8be3a6d3a464ce9a9cb446d141c6c04fd0574cea5aa48354b02f690a0d45bf6
- docs/video-mocap/video172/RECOVERED.md — 7614 B — sha256 6802771b8140c81a0732cc495aa6d31db6149055b2d0653de99f86bf552d97d4
- docs/video-mocap/video172/REPORT.md — 7286 B — sha256 b197e676d32b27cf11fb9688224b25513f8e882dae40cf18572ba8f8595864ed
- docs/video-mocap/video172/track172.py — 13659 B — sha256 838ad0bfd0fcf7c438454a87d19c95c593c7bf13362ace27db0c822c3085cb27
- docs/video-mocap/video172/video172_motion_notes.json — 1507 B — sha256 b11c1b72321a24b93e268d5d47fd86c2d9eb15ecb1e1e18a47e28281fa4ccf7b
- docs/video-mocap/video173/FAILED.md — 694 B — sha256 0ab2555771a06bae43bd323a0347083ba84a284451366c6943bcd8ed96a5513a
- docs/video-mocap/video173/RECOVERED.md — 4419 B — sha256 da2b23d7c7a021cfb1f30fadc3bf28d7f86c69d9146fe49b54bf4ec1b5d8350d
- docs/video-mocap/video173/REPORT.md — 6449 B — sha256 2380a2126f876e807cc5a8f5670b3a1cede0b3f32b1a035b6af9f5e925a9947e
- docs/video-mocap/video173/track173.py — 13684 B — sha256 b50426b3b3e7d26e98fb50d0d78aab29a55bee73de600fdf2206a1abbd66fbe8
- docs/video-mocap/video173/video173_motion_notes.json — 2733 B — sha256 c684fd729a9d9e5ad3f84655f86cf8fdc072256cfd6e1f68e7b47f9c05857869
- docs/video-mocap/video174/FAILED.md — 512 B — sha256 37f90186ed0379c8970355cc569df98cb6cdbbffbd6e43db84e1f34525f4658d
- docs/video-mocap/video175/FAILED.md — 512 B — sha256 2b4bc0ac42d6225bf93d860fa32225720c19e5bd8c44283ee0b6c1369c289846
- docs/video-mocap/video176/FAILED.md — 512 B — sha256 f03ba489cde1f057e8db5861f271f9e5bbb9759ea0dca40978ff461790955437
- docs/video-mocap/video177/FAILED.md — 512 B — sha256 5fbd370947478f9960dc9932f4b14e001863a03e27f4cbae0a041efe26b9e116
- docs/video-mocap/video178/FAILED.md — 512 B — sha256 eebcf5384c432fd7ce6562e7e307959eb486e89fda4fc8e03a7208432845774b
- docs/video-mocap/video179/REPORT.md — 4447 B — sha256 87a463c1d6e0c3aa79b49820c814bbb509fd4c2d809edc33cbdd97e506dec187
- docs/video-mocap/video179/track179.py — 13973 B — sha256 3cb3aa2d00e95ffb0125406cdd2da5e3a17a362d053579be024188fa99184579
- docs/video-mocap/video179/video179_motion_notes.json — 1211 B — sha256 33a33f252f825aa330668a706a8469f136e37ac44848912c87bcc50246bc7807
- docs/video-mocap/video180/FAILED.md — 512 B — sha256 3229f7935ed2c5925fdc133c406a8f1ebe7a7c063b493d3ac500f3c2c08df262
- docs/video-mocap/video181/FAILED.md — 512 B — sha256 9c41c455c4a5719e51678283c21e3aa37fd5bad8f3bfc16c340fb9f191dab643
- docs/video-mocap/video182/FAILED.md — 512 B — sha256 2c40155dedffbb53b24aae4a901f4eddc3b1c7a362636b5345e815d5efc9f3a7
- docs/video-mocap/video183/REPORT.md — 4145 B — sha256 ea89a3889785018f2c0d80ecd48d286a7c070abd69aececf60c9b46837911541
- docs/video-mocap/video183/track183.py — 13973 B — sha256 e357302a6cbad8623df956628af6eec42d7b6d1b2af269f86e86e67be5b1ada8
- docs/video-mocap/video183/video183_motion_notes.json — 1191 B — sha256 f45d945c4012864afed4fe1a03cb0ed93c0389ee5bdad9710955e529973ef919
- docs/video-mocap/video184/FAILED.md — 514 B — sha256 a2b5790b1738f27320e60bccf55e4a8ad4e05f1f2f9c8a9c65aff610a529b06f
- docs/video-mocap/video185/FAILED.md — 512 B — sha256 d0c0b1ac3b4f28bbae09a0e438bb7bd0b1e755cb258df233a495510c2bdbb469
- docs/video-mocap/video186/FAILED.md — 512 B — sha256 bf624110ad5ef38c4dc71d992604ca48f6015305c0979f7e8f9b005953e3dd5c
- docs/video-mocap/video187/FAILED.md — 512 B — sha256 9abd3a8b78d670328c1563bcbff72b54af89a7396990ec7ca563de08ef20c6ea
- docs/video-mocap/video188/FAILED.md — 512 B — sha256 ef303d736e6de4a72a9522d0979f6cb00b0ce2e76b5883b34efe30638ffdb1a3
- docs/video-mocap/video189/FAILED.md — 511 B — sha256 8407cde9ae614c7d6014ce276dfc3de4655dac7918db1ccd02f5c00689f646d1
- docs/video-mocap/video190/FAILED.md — 513 B — sha256 b30a22185eeaa7dc48fdf376b0e85e9b0d174fd0b071adcd7940b475e62a8b79
- docs/video-mocap/video191/FAILED.md — 513 B — sha256 d369031eb5e2dbdbe0bdc1c940cb68b9a6ac318a77564eb96dbaf17455751f2b
- docs/video-mocap/video192/FAILED.md — 513 B — sha256 4504febe058b1e74c431ab4e03940b77e02ac5a4e175fe20b48f60dffb72e919
- docs/video-mocap/video193/FAILED.md — 511 B — sha256 d6b5faf6c1a7dd25a9d50a1e2fd55a88929351cb5e8b1fb47df2ad4db3367de1
- docs/video-mocap/video194/FAILED.md — 513 B — sha256 ddda0b146f3ef5d826686d5f33fecdd061559e36173439ba9d77343ec0589730
- docs/video-mocap/video195/FAILED.md — 513 B — sha256 563abdd7381ab964b6ab47e6501021c16f533fcb8fa5a2b2edc479d2e10a9368
- docs/video-mocap/video196/REPORT.md — 3935 B — sha256 4b9a59907617e205e73d0bf291f364ffff530869de45b385d603fabdcbb7c78e
- docs/video-mocap/video196/track196.py — 13973 B — sha256 38e5bbb004b189b71af1978c236d2437c6cf962985e33ce03cf8edd63c0f685d
- docs/video-mocap/video196/video196_motion_notes.json — 1183 B — sha256 ad40856aaab8d651b8ef257636d3aa7a2f530245f9ce0c5207a04c392ced2de4
- docs/video-mocap/video197/FAILED.md — 513 B — sha256 9c55b6b70c2abd18b86e6af658e7f3f079df99b3dc16529b80a0e2a87e2f73c7
- docs/video-mocap/video198/FAILED.md — 513 B — sha256 8b66466c786fd9650a5ce075f056ecbfb2b1da602717c1adfdf59efb3a5eb589
- docs/video-mocap/video199/FAILED.md — 513 B — sha256 be8649c96cdd48749c3f0c58ca6c1c74b318250815e073f7888c1016976c4c21
- docs/video-mocap/video200/FAILED.md — 511 B — sha256 7afe182143c4449af11ba61e984338d5a55b2d3a46ef128d9348f4183c69cea6
- docs/video-mocap/video201/REPORT.md — 3722 B — sha256 5abdaeaff9e0f98cfde748eb90270e55d6f490c035eb035128bcf58dd9e0c6b0
- docs/video-mocap/video201/track201.py — 13973 B — sha256 5bfa8a0cd7974047af67cc794e6d9f5b3fc5c4f0380ab140ce415b434b3c8936
- docs/video-mocap/video201/video201_motion_notes.json — 1153 B — sha256 7dd5ad5bc61d51342dc241c6c011001fca32bf0b59fffb544552d5aa4bbdf4f2
- docs/video-mocap/video202/FAILED.md — 513 B — sha256 bb1c8bdbe771c6f632e1356aedce8a0b9b7a207ce31941a78fd40f62b9ef912f
- docs/video-mocap/video203/FAILED.md — 513 B — sha256 c3418c808f89dab820f784f8775c5809fa7dd6a9beb3e1b92a9c34ffc12e6ee6
- docs/video-mocap/video204/FAILED.md — 513 B — sha256 beed33c727b5aa8492e56251810f022acb4cc604d6c1b6c8698f3fd032c89422
- docs/video-mocap/video205/FAILED.md — 513 B — sha256 a61f790b0024acb97b3be4ea4f332b7ae01d8c8eb69651f9752fd8fa53384147
- docs/video-mocap/video206/FAILED.md — 513 B — sha256 8b5652c0a1ef437a1d401f79d111f04dfadffdeaf7c210e54eddb008cde31cb2
- docs/video-mocap/video207/FAILED.md — 513 B — sha256 faab61138ab602f8dae4228eea6d12de796d07c45094053a59c1b09cb28a531e
- docs/video-mocap/video208/FAILED.md — 513 B — sha256 55fbecf8c4987a915a726b35d6c01f8f63c6d4cc86c66fbf4410bd4c0fc2ae89
- docs/video-mocap/video209/FAILED.md — 513 B — sha256 4b1695ab42dc538a2f72f332e76787f3c813870462d41afa4483ef61a8358ecc
- docs/video-mocap/video210/FAILED.md — 513 B — sha256 e4272a8835e918daa64ec814436a6ce2d3668b6a99b5b3243da7221b0fc7ee42
- docs/video-mocap/video211/track211.py — 13954 B — sha256 6066140f383eccd56511fb1ece1f5fa2d46a2201bae6c18ef7e637c0d7f902be
- docs/video-mocap/video212/FAILED.md — 489 B — sha256 4519555c7e82dfc7dce83a6bf5aa430315f0e20063dcebdd923d48d559de4085
- docs/video-mocap/video213/track213.py — 13954 B — sha256 e481085802de1da8a4b166d3d3c16b5868cd6f48043f534c25f14084fc5e05f7
- docs/video-mocap/video214/track214.py — 13954 B — sha256 7e0823beef36c139cb673e0c0f3a82ff1cb8e731970fc52a3b714ee5a9c303ab
- docs/video-mocap/video215/track215.py — 13954 B — sha256 0092f0e792beae1bb226944908eb86e989415053c385effd878a02c66792b760
- docs/video-mocap/video216/track216.py — 13954 B — sha256 9fc313df415b1deb10ab8afb1f2c79e674d8fa2b8f19527cc60097eb48766d23
- docs/video-mocap/video217/track217.py — 13954 B — sha256 50249477ff51d03c12ee8088e5029add2585da6e8b0b47380bf3e46c634abeb0
- docs/video-mocap/video218/track218.py — 13954 B — sha256 4c65a1428394baf6a6d01342d2a23441b8992df5e5cff653f63afa88d4b8b8e5
- docs/video-mocap/video250/REPORT.md — 6201 B — sha256 2cccb50641f232885fa94e6306ffde9d434890613c426b25c08cd7d65a2f66e7
- docs/video-mocap/video250/track250.py — 13973 B — sha256 c3857a4e26bd725ee62dff67c3eb2cd758fc181c2ace6c8927677fd753f69972
- docs/video-mocap/video250/video250_motion_notes.json — 1169 B — sha256 c8cd2912016ec1e786c52525e96f890738710adaefb76ccf80b0d205dbed486b
- docs/video-mocap/video44/CORRECTION.md — 1359 B — sha256 63871ecd15cb9885c1109a88c4c17c440f62b836f0d57fcd1ccfe33538f85286
- docs/video-mocap/video44/REPORT.md — 6139 B — sha256 a5583f577dae81010c2255256201b8021048aad8b577bad8be2dbd7bf778b226
- docs/video-mocap/video44/track44.py — 13677 B — sha256 1877bc9f779d8bd1a289e5cb1ca344c3405000a2f2aa5125873835d4df7e70e5
- docs/video-mocap/video44/video44_motion_notes.json — 2733 B — sha256 c684fd729a9d9e5ad3f84655f86cf8fdc072256cfd6e1f68e7b47f9c05857869
  group total (working-tree files): 1916408 B

## 10. Optimization wiring — commit 36c1b33 (27 files)
- tools/optimization-wiring/LANDING-MANIFEST.md — 3383 B — sha256 824dde7af69b5667fa554496071cba5bef959143ecfd40dbf1177284b80ca468
- tools/optimization-wiring/README.md — 5616 B — sha256 372f48be637bf05147e1e8596d5174ebb8d036078e12f81bbf3318658b7c38d4
- tools/optimization-wiring/gpu/kaggle_gpu_check.py — 1512 B — sha256 cc6598f8c2e9d6c09e3e033d4901b1306fdf1264845ea9b0d7ca2cfdecbf6fe2
- tools/optimization-wiring/gpu/render_on_gpu.py — 2950 B — sha256 94271c3cfa4672e5d2baec2372acf32b4841f0024c3679db0ade1fe4826b5157
- tools/optimization-wiring/scripts/blender_queue.sh — 1037 B — sha256 34a5cdd59e823face43251b3ee2dbbc27fb6f488162a7b1f30459de486ff1b00
- tools/optimization-wiring/scripts/download_route.py — 3045 B — sha256 62edd8b1e394ff6a0f3c4326dea292b0a0420739998df95400772d0aecdf1c54
- tools/optimization-wiring/scripts/glb_optimize.py — 2008 B — sha256 43ef269aeb09b21fe967db65af431eadc7cf4340433766892f4cd623b938b619
- tools/optimization-wiring/scripts/index_atomic.py — 3119 B — sha256 65d25cd305f5850a652e47f35bbb3602930efa75eb220dfe3210f4f7d54baa92
- tools/optimization-wiring/scripts/push_chunk.sh — 1511 B — sha256 90ff4c28b453c5067acd32ef1a524a56f7151deb6c6ee484d579485a765e9f04
- tools/optimization-wiring/scripts/render_chunk.py — 3971 B — sha256 af914b05fcfc75ec55371932a8d8dca69eb3048550dffbc43ce83ec2735dcfd1
- tools/optimization-wiring/scripts/scene_split.py — 2500 B — sha256 5b350455fcedd869451684b728689e778db5d7fb014e6aac709d6e2ae3f8abb6
- tools/optimization-wiring/scripts/senses_actuators.js — 3340 B — sha256 53fcc2395a6e3453984d5444eaf0e5d86005d8399fc47a1afc568a1679f857a5
- tools/optimization-wiring/scripts/split_piece.py — 2861 B — sha256 073aeb85ca7903828e4d00fec50c19021952488f4c9b95a9fd39ab88911a5f1e
- tools/optimization-wiring/tests/run_tests.sh — 3813 B — sha256 564be6a92af7d5a3f8ef4d2988a6e67863c6e423a7da543636e2d52e530eedad
- tools/optimization-wiring/tools/blender.md — 1288 B — sha256 0e45720a454cfe85fa47dfa7ae7f70cf80bb44f3f110a2728083d3b7721330d0
- tools/optimization-wiring/tools/colab-gpu.md — 838 B — sha256 c334eaf2403793f8c9c06f2efa6c6a8403062533d0a881beee2bf01dfd294f27
- tools/optimization-wiring/tools/ffmpeg.md — 829 B — sha256 2060823aa56efcf4879218681396f06f2b5186c8c74cf69cfc41c4d79f873a9f
- tools/optimization-wiring/tools/flock-queue.md — 835 B — sha256 60c3ba34a0f7f54d2a69a200d6b09568b7433fd5bc2df6f63cd38a7e917ba1fe
- tools/optimization-wiring/tools/git-chunk-push.md — 935 B — sha256 3f8ba258ed0072ff8b5c52f0c2ccc0bc0369b31669bc34c8bd71aca3fe3582f2
- tools/optimization-wiring/tools/kaggle-gpu.md — 1699 B — sha256 78b488b866a5138792c5a316ebba20b65ac550ad773e1a945dfdc6e3e93d52e4
- tools/optimization-wiring/tools/mediapipe.md — 890 B — sha256 d8460f3decf862546fa47cfadea858420dc12452cd5009f0ffbb4314abd7da8c
- tools/optimization-wiring/tools/meshopt-gltfpack.md — 930 B — sha256 0424c015ca10b22227c89d9439a69a1ddba7ffbc1c23259d13d7dab8f0e64d91
- tools/optimization-wiring/tools/opencv.md — 637 B — sha256 cf4acc1d2a82eaabc838cb3feb36faaed4f6b25b68eff1f8d01f802e3a5b0ba3
- tools/optimization-wiring/tools/pyscenedetect.md — 942 B — sha256 7c164eff6ecb88dd9f7ae132754f17641d17240684b396152511d8d8daf67024
- tools/optimization-wiring/tools/senses-actuators.md — 1725 B — sha256 65469a3a503087350b7eb8726903fe254e7861b2a97ae0e4dc5be9b78ef6f290
- tools/optimization-wiring/tools/threejs.md — 543 B — sha256 386eea33ec685ca5be2bc74b02408771aec5838683388075b3ee79c50ca103c3
- tools/optimization-wiring/tools/yt-dlp.md — 870 B — sha256 9ca2af285585dc6b6fca8a6f8f1b1b0d9cc9c4b36f6a742a2f1dcbe53eb6c858
  group total (working-tree files): 53627 B

## 11a. Wiggle Bones 1.1.2 — commit e10e33b (2 files)
- tools/wiggle-bones/LICENSE — 35129 B — sha256 605e9047a563c5c8396ffb18232aa4304ec56586aee537c45064c6fb425e44ad
- tools/wiggle-bones/wiggle_2.py — 57189 B — sha256 7333687ae3b6fd20feae8afda649faed1d99bc7b98e92622a8993c09061deac1
  group total (working-tree files): 92318 B

## 11b. Blender 5.2.0 LTS split archive — commit c1b1853..ad7579d (23 files)
(Parts 00-01 + BLENDER-README.txt landed in commit c1b1853, group 1a; listed here for completeness.)
- tools/blender-5.2.0/BLENDER-README.txt — 4326 B — sha256 ee410e55c513070082daafc5cdd2b21e9af2d75ffc20b805b825a5fb0af3f4d2
- tools/blender-5.2.0/blender-5.2.0-linux-x64.tar.xz.part00 — 15728640 B — sha256 f7bafbaf765602641916d6bf5de200b67f1217a05a213a444aa2aed525772323
- tools/blender-5.2.0/blender-5.2.0-linux-x64.tar.xz.part01 — 15728640 B — sha256 7a27eacc9325b354373c074b73036c1784a00beaece65822bd715378991aae5c
- tools/blender-5.2.0/blender-5.2.0-linux-x64.tar.xz.part02 — 15728640 B — sha256 32eeb8368b39f9d2cd494fe5b973a38cb2e481448cbfb03f9e40e8281e8de60e
- tools/blender-5.2.0/blender-5.2.0-linux-x64.tar.xz.part03 — 15728640 B — sha256 7802909b6f18f1a09ec7570fc58e317308f04951277f812349997bf6a0d88363
- tools/blender-5.2.0/blender-5.2.0-linux-x64.tar.xz.part04 — 15728640 B — sha256 1f36c6e8dc69bd231bfee0d79459ef5ed026e5e81904e40f4cb3de84561da2af
- tools/blender-5.2.0/blender-5.2.0-linux-x64.tar.xz.part05 — 15728640 B — sha256 a39699294bc64b3171f9a1c302c105e86a29dd719330aec103efdeef201a15df
- tools/blender-5.2.0/blender-5.2.0-linux-x64.tar.xz.part06 — 15728640 B — sha256 09eccd917c6d3baa878af291ad914a8bf67af42fa3fc30a200c360866778f915
- tools/blender-5.2.0/blender-5.2.0-linux-x64.tar.xz.part07 — 15728640 B — sha256 ff90837fb187dd9b239577464480a511b4c8e55b36846618a8803e0c956851ab
- tools/blender-5.2.0/blender-5.2.0-linux-x64.tar.xz.part08 — 15728640 B — sha256 42e11f6793e4a8936b5c1f4165083998950189302aa9f58ef89cde50cf895310
- tools/blender-5.2.0/blender-5.2.0-linux-x64.tar.xz.part09 — 15728640 B — sha256 1b8d200b02b762ca8070773fc3ec049ee6746847da6d28e8802fad2da153382a
- tools/blender-5.2.0/blender-5.2.0-linux-x64.tar.xz.part10 — 15728640 B — sha256 f60e3a217b4a4c1eba23af86bf168323e6337429c95048170eba82f95ef4283e
- tools/blender-5.2.0/blender-5.2.0-linux-x64.tar.xz.part11 — 15728640 B — sha256 887923aaf4c018fad0b5adb9341d0defb459a47f03aa7d97a1bc2ddc235a1f84
- tools/blender-5.2.0/blender-5.2.0-linux-x64.tar.xz.part12 — 15728640 B — sha256 52d566d79e392e176b0d1ed067d514bb1dbb62e3dc449d0fb20af64bc8365df7
- tools/blender-5.2.0/blender-5.2.0-linux-x64.tar.xz.part13 — 15728640 B — sha256 617b456d32615ba30ca6f999b63090d0b9fcd79d8f85f8a37f292446a7545f0a
- tools/blender-5.2.0/blender-5.2.0-linux-x64.tar.xz.part14 — 15728640 B — sha256 7afcc711408763c8691032096249f8f20d3cd34733c7d05ae69d411f85e55802
- tools/blender-5.2.0/blender-5.2.0-linux-x64.tar.xz.part15 — 15728640 B — sha256 18bac10c90f37cb4181292b34c728bae4fc719c5611203c5090cad011e5de600
- tools/blender-5.2.0/blender-5.2.0-linux-x64.tar.xz.part16 — 15728640 B — sha256 1efaae08ff29a44a10a779664a67b0871a416abc9f0d13cbf7ab512b953073c1
- tools/blender-5.2.0/blender-5.2.0-linux-x64.tar.xz.part17 — 15728640 B — sha256 981ae455ab7bb1da1593a9b0f09b6b7eba75ee0c2f60336efb4ba0a0ee2fcf77
- tools/blender-5.2.0/blender-5.2.0-linux-x64.tar.xz.part18 — 15728640 B — sha256 88b1da6d4d2a45cc3b647e18a14de2bbb9b859bcd26a31c888d3079858b05a12
- tools/blender-5.2.0/blender-5.2.0-linux-x64.tar.xz.part19 — 15728640 B — sha256 60264347aa4fb1ef04d781025188ee86c5636ad12fc26c7635cdb6b1270f350d
- tools/blender-5.2.0/blender-5.2.0-linux-x64.tar.xz.part20 — 15728640 B — sha256 5776f9ec1bb7d64d722c0d0f093056ecade254cb95426b49ce93cc17b0effbab
- tools/blender-5.2.0/blender-5.2.0-linux-x64.tar.xz.part21 — 15728640 B — sha256 10c02643cc0d350b2a278c306210d45146f3c70272662ebb644e640ee22e97fd
- tools/blender-5.2.0/blender-5.2.0-linux-x64.tar.xz.part22 — 15728640 B — sha256 dfe66a57b469271f9385990ea90986cbb9b82b420ddc1c4b3872e0347fc740ca
- tools/blender-5.2.0/blender-5.2.0-linux-x64.tar.xz.part23 — 15728640 B — sha256 028b844b68bd6903c382976219e5752f09092a0d90347df83c4c5e35ba72af58
- tools/blender-5.2.0/blender-5.2.0-linux-x64.tar.xz.part24 — 6953868 B — sha256 098590997988c31cbc9cb29041b24bea43d4038094165f792b11d116744864e4
  group total (working-tree files): 352983948 B


## Side-chat land + stage + wire — 2026-11-04 (staged first, then landed, in that order)

Base: main e31a74c, working tree clean. Repo: mhvnsnt/physics-playground-pwa (private).
All items below are text / code / docs / JSON / scripts only. No videos, no images,
no GLBs, no .blend files, no model downloads, no cookies, no keys in this batch.
No item is called landed without a commit below; the manifest commit itself is
reported separately in the job handoff (it cannot list its own SHA inside itself).

### 1. Fullstack wiring — commit a7b6a52

Research + wiring for video references, jiggle/volume/mass, top 10 free tools.

- docs/fullstack-wiring/JIGGLE-VOLUME-MASS.md — 8091 B — sha256 e7235ec5d374945bfa3375f8a24eb52db5e14e198fe1fa57b2eb4944b2a5af63
- docs/fullstack-wiring/LANDING-MANIFEST.md — 6329 B — sha256 bbb70129d9e35ba83b86219cb5ef5f628c10ddb176d73a83bd7c50df391853a8
- docs/fullstack-wiring/PIPELINE.md — 7555 B — sha256 eef29ecdc3b0428e3a8daa0e3a4daf99f122caf102835c9e3a1e3b07c4dc6ba3
- docs/fullstack-wiring/README.md — 5269 B — sha256 014fdab6514284c00f6708a4dd197a1b2043bb32fbd25274a04d7cf73d8f112c
- docs/fullstack-wiring/TOP10.md — 8195 B — sha256 2fcfa568505a2b229b43d3c238cd4e686dc70477f484f8722c731d40c69c1dfd
- docs/fullstack-wiring/VIDEO-REFERENCES.md — 10926 B — sha256 b30a3181293620b340f2a394dd917cd9184a11dedbe85a6bee208d802151743a
- docs/fullstack-wiring/config/blocked.json — 3282 B — sha256 e36081254b203228ea9fbfbda9b23f1a207f8b054c47454395d6b4aacfe107b5
- docs/fullstack-wiring/config/tools.json — 10119 B — sha256 40eb5c4fabe0b34c75bb4307ffef24c92b4abd22da3a2ac69c25fbeeeb115eeb
- docs/fullstack-wiring/orientation_audit.jsonl — 17891 B — sha256 8358450fbdc65b15964a3498c5a5a4a49fa0cc78e9f9f58bcd7f27b49011e02c
- docs/fullstack-wiring/orientation_audit_par.jsonl — 8447 B — sha256 8cbda123f5efbd83b20442d3913489e2cd58ed061c74ccdfb41e98daa1a2cd87
- docs/fullstack-wiring/scripts/audit_orient.py — 1599 B — sha256 cdc75734f4bcd7d931edc9fc243b116d8c9d695253495050eabe1ca19eff0729
- docs/fullstack-wiring/scripts/audit_orient_par.py — 1968 B — sha256 2f216df85531ca2267117ca3af44097156a4d6873ca5e6df171691879763b713
- docs/fullstack-wiring/scripts/check_orientation.py — 1632 B — sha256 21b20fbb560a9bedbc1744f47ff1ba98fed76e587dcd82460c5e595d123ae2fd
- docs/fullstack-wiring/scripts/depth_proxy.py — 1815 B — sha256 e2e8ae06ec3eca6881695a0d5577de468d1160cbd9e5d0c2a0814602666920d6
- docs/fullstack-wiring/scripts/install_free_tools.sh — 2600 B — sha256 048b52bb50b56a161774acf80ff6cbb0349c42687870b12f4836ed6366152de0
- docs/fullstack-wiring/scripts/jiggle_volume_mass.py — 5879 B — sha256 348537373d0ff096587ecf36dd8bf9e1781aed3d98ac15c9c18cc5abb1efbd43
- docs/fullstack-wiring/tests/test_fullstack.py — 3598 B — sha256 7b347e7b1a066bda6906563ca69b67886b8e1981ae0192dca3c24f3dc44ba2ea
  group total: 105195 B, 17 files

### 2. Mature faces/acts — commit 8a9ba72

System-level technical language only, no erotica, no graphic detail beyond technical names.

- docs/mature-faces-actions/ACTS-CATALOG.md — 39076 B — sha256 269f88d0628a45a800a31eb357332e84bb0bc8754041dbdc2cf6bcfd7f03d707
- docs/mature-faces-actions/CATALOG.md — 20115 B — sha256 4a54af70e6a350978666cddbb9b57d4cb6b3ff490883afb25e9077c7632bfc02
- docs/mature-faces-actions/COVERAGE.md — 7473 B — sha256 3bb2ff9a95816ccec40252a032ad4044a321447937ed102b23dbd86626920269
- docs/mature-faces-actions/SOURCES-ACTS.md — 15190 B — sha256 be2eb86e9ce4d17cb70d6629ad87fc5a6a25d85fc46feaf00c797aa1a8e9d1c8
- docs/mature-faces-actions/SOURCES.md — 11545 B — sha256 87500b0fea9a1e74c8bdbf2f0f0bd367631b5454adbc9a70e63161b8a3aad9a0
  group total: 93399 B, 5 files

### 3. Face/tongue mappings + blink — commit f8dd87d

ARKit 52 mappings + blink map from real tracked eyelid data.

- docs/face-tongue/BLINK-MAP.md — 8494 B — sha256 4a27217dd956cb63d0bcabaab651013fe9a9531723098724fea77561823ee3dd
- docs/face-tongue/mappings/SUMMARY.md — 8834 B — sha256 180d219d771edf4d71239de592015dd29ac1bff63b9ea2218f0f1f0d1302d3f5
- docs/face-tongue/mappings/_gen.py — 80715 B — sha256 c4d25ed4c5c8ca38a055f2a8f904f1dfd8d0f63713b2d29394c4b0c3e3761e4a
- docs/face-tongue/mappings/adri.json — 14691 B — sha256 2770dd7d787442ba95897877cdf049fd060c9a540176441ef7b3b946c8f7841d
- docs/face-tongue/mappings/adri.md — 12144 B — sha256 e8779fc42995ac602c01caa51f1342e853a74e3b5c71bc0b7a5e83511b903aea
- docs/face-tongue/mappings/daldri.json — 12138 B — sha256 c534d3a02005db84a65ef9320fafcb5ab8ed1d71b4f02bf30e0c66579cf6ea11
- docs/face-tongue/mappings/daldri.md — 9743 B — sha256 0791e75a6eee13ecba7ad571f8028e6819bc87038bdd893544fdffb74286ecfa
- docs/face-tongue/mappings/jessy.json — 11262 B — sha256 fc873eb5a7cabbb5b67a2919dc0a64d600feb9ceec36bbe3a185440e57a37716
- docs/face-tongue/mappings/jessy.md — 9395 B — sha256 534e8c1e7b1071ff71d4ebca1ab41dd4aa00e8a5207852715878c9a39adae1a7
- docs/face-tongue/mappings/kasumi.json — 11408 B — sha256 bb1937738f418a68c3e66cade0527f5ebbea65477a1427010f3f00eb4707a54c
- docs/face-tongue/mappings/kasumi.md — 9012 B — sha256 98ae7bb49f2e85287ce9eef3f6555f83946bf09a432316cfbbe5900a59d0843d
- docs/face-tongue/mappings/kiriko-original.json — 16184 B — sha256 1b3186189fb8277035a5d88f18af669dcc4830c391667c1acb067881cda2bf8d
- docs/face-tongue/mappings/kiriko-original.md — 13476 B — sha256 3dd79687454681feab83f3489a475da3fa7c5ffaf54671ff02515d4db8b963ee
- docs/face-tongue/mappings/madelyn.json — 9950 B — sha256 c3bbc54d877c303eafc9efb17d48ef5c3d7852e315c48f12b94e6c7a5f5c5b46
- docs/face-tongue/mappings/madelyn.md — 8144 B — sha256 ad158296918549a87228c8f213d548934c74ca2841fbbd9059fe3d4c5ed7e22b
- docs/face-tongue/mappings/pond.json — 14415 B — sha256 54bf246234a8b627396f3e21c3130df8f4308dd4722e9a4696262b76fc361357
- docs/face-tongue/mappings/pond.md — 11748 B — sha256 3839352733bd96273028190ff125f92e37aca8f0dc08557fddc1ae727f017285
- docs/face-tongue/mappings/qhala.json — 21081 B — sha256 7c93422cc69105db9a647e995fd495f078468cd79573be4fc5034736b342fa53
- docs/face-tongue/mappings/qhala.md — 17678 B — sha256 31b4252210b1c20b86929cb18fdd5f3bbcd410657e1f9330c74639a03b61006e
- docs/face-tongue/mappings/rahkasa.json — 14658 B — sha256 a937c628a5dd1efe5db2a0b2be94b25938f3059e3f93c8493e27dc275ed31d44
- docs/face-tongue/mappings/rahkasa.md — 12093 B — sha256 bbd38b79beef7ef1ada0096486b3067659cb75edf61739b2d4bdc636b70a996e
  group total: 327263 B, 21 files

### 4. Toolchain verification, Scruppy97 stills study, stars research — commit 9afa469

Verified toolchain versions, stills study only (no images), 25-name research list (docs only).

- docs/scruppy97-stills-study.md — 6232 B — sha256 4349d0ac6f20d590045302ca1c3b4e3c96db0c83f58151f486faadeb4cd84d73
- docs/stars-research-2026-11-04.md — 4854 B — sha256 a44d578c4070398395e9cf4e67798ab795db9a65f4105064aee40fd5451f3c30
- docs/toolchain-verification-2026-11-04.md — 4930 B — sha256 63fed48afd7b3241d5a4a14a7f5fbc09160ed0c5d0363bb26286d1ffd8be8c40
  group total: 16016 B, 3 files

Batch total: 541873 B, 46 files, 4 content commits.

### Tests (local, before pushing)

- Fullstack: `PYTHONDONTWRITEBYTECODE=1 python3 docs/fullstack-wiring/tests/test_fullstack.py` — 9 tests, OK.
- Repo syntax test: `node --test tests/syntax.test.mjs` — 511 pass, 0 fail (includes new JSONs).
- Repo full test list on Node 24 locally: 539 pass, 1 fail, pre-existing:
  tests/gameplay.test.cjs requires `../stage/lab/gameplay-touch.js`, which is not in
  this clone; it failed the same way on the clean tree before staging.
- GitHub Actions CI (Node 20, e2e smoke) and Cloudflare Pages deploy run on push
  and are NOT verifiable locally; their result is pending after push, NOT claimed green here.

### Deliberately NOT landed in this batch, and why

- Raw videos, raw gif/jpeg stills of real performers, original .blend files, model
  downloads, cookies, keys, passwords, textures alone: never landed, per the job rules
  and the repo .gitignore (which also excludes *.png, *.jpg, *.blend, *.glb, *.mp4).
- Phone GLBs: none landed in this batch; no per-file GLB inventory was verified for
  this batch, so none is claimed. Served-GLB download limit (anyone with the link can
  download a served GLB) is recorded in the parent handoff, not hidden.
- Sandbox toolchain branch chore/sandbox-toolchain-roadmap-20261104 and draft PRs
  #44 / #46 / #47: NOT in this clone, NOT verified, NOT claimed landed. Their
  reported content is listed only in docs/toolchain-verification-2026-11-04.md as
  reported-by-parent, with verified versions replacing pasted versions where they differ.
- Blender 4.3.2, yt-dlp 2025.04.30, ffmpeg 7.1.5, MediaPipe 1.2.2 from the pasted
  report: NOT used. Verified here: ffmpeg 8.1.2, yt-dlp 2026.10.26, OpenCV 5.0.0,
  Python 3.12.3, Node 24.22.1 locally; Blender not on PATH; MediaPipe pip 1.2.0
  installed but import fails on NumPy 1.x vs 2.5.4 — a blocker, not ignored.
- Scruppy97 gif mocap: NOT done, because the 10 files are single-frame JPEG stills,
  not animated gifs (verified with `file` + Pillow). Study notes only are landed;
  authored motion is labelled authored and separate from tracked data in that doc.

### Owed / blocked — staged inventory only, do NOT land until ready

- Facebook 15-link batch (side-chat agent f3fb25b7): share codes 19z4ToNdUR,
  14sn4whtRVP, 1JCPbsn782, 1DSMNRjxjt, 14vnLatrUf2, 1CJD3i25o6, 1ETRcTJCHA,
  1CVbFBADy3, 1DtpbERPqZ, 14yohSiZr3u, 1EjGa16P4Q, reel 4906840122883481,
  1CG2onGcaX, reel 1092520250427696, reel 1800611914686298. Land their tracks only
  after that job reports TRACKED with CSV row counts.
- 25 thick adult stars research: docs only in docs/stars-research-2026-11-04.md.
  0 star videos verified collected; all motion owed; retarget to Adri first, then
  Kiriko original, owed pending a real tracked clip.
- Qhala back video, Adri face video, Kiriko face video, Live Dev Mode panel, world
  content with real models: all still owed, no video/panel file exists to land.
  Stills are NOT landed as videos.
- Deploy / start-flow: still running per parent; nothing in this batch is claimed
  live or playable on a phone.


## Side-chat land — Facebook batch 361–375 (2026-11-04, landed from afdc957)

- Files: `docs/video-mocap/batch-361-375.md` (11,657 B),
  `docs/video-mocap/batch-361-375.json` (15 entries, 9 TRACKED / 6 FAILED).
- Tracked, docs/index only: 361, 364, 366, 368, 369, 370, 372, 373, 374 —
  per-video share + canonical URL, source mp4 filename + size + SHA-256,
  codec / dimensions / fps / duration / frames, pose / face / hands counts,
  motion label, segments, and motion-notes summary. Source REPORT.md,
  motion-notes JSONs, and CSVs stay on disk under
  `~/workspace/video-mocap/videoNNN/`; they are NOT in this repo.
- Video 370 is landed as MONTAGE, frame-exact shot split OWED, never as a
  single continuous take. Its 4 visible shots (mirror selfie; food-container
  non-person cutaway, kept and labelled; second person back view placing
  sticky notes; shadow walk outdoors) are described in system-level terms.
- Failed, owed, never claimed tracked: 362 (1633995028468906), 363
  (915484651531130), 365 (user video 127354398202548, not a reel), 367
  (1605145504690598), 371 (961645320106160), 375 (1800611914686298) —
  all yt-dlp "Cannot parse data" on all pinned forms; remaining route is a
  live-browser / FDown browser download (separate parent job).
- Master index: NOT overwritten here. Reconciliation must APPEND the 15
  entries in `batch-361-375.json` to `~/workspace/mocap-library/MASTER-INDEX.json`
  and recompute totals from the list; do not paste totals over a newer total.
- NOT in this landing: no raw videos, images, .blend files, GLBs, keys, or
  cookies; no retarget to Adri / Kiriko original for this batch; no claim
  that anything in this batch is live or playable on a phone; Scruppy97
  gif work is separate and is NOT in this landing.

## Side-chat land — Facebook batch 362–375 recovered (2026-11-04, landed from 56f3c4e)

- Files: `docs/video-mocap/batch-362-375-recovered.md`,
  `docs/video-mocap/batch-362-375-recovered.json` (6 entries, FAILED → TRACKED),
  plus a recovery-update section appended to `docs/video-mocap/batch-361-375.md`.
- Recovered, docs/index only: 362 (748 frames, pose 397, face 8, hands 355),
  363 (491 frames, pose 320, face 53, hands 250, two segments — posing/turning
  then a non-person mannequin cutaway, kept and labelled), 365 (556 frames,
  pose 535, face 0, hands 25; user video 127354398202548, NOT a reel),
  367 (578 frames, pose 578, face 576, hands 578), 371 (372 frames, pose 363,
  face 136, hands 240), 375 (1,879 frames, pose 1,877, face 0, hands 711).
  Per-video share + canonical URL, source mp4 filename + size + SHA-256,
  codec / dimensions / fps / duration / frames, pose / face / hands counts,
  motion label, segments, and recovery route. Source REPORT.md, RECOVERED.md,
  motion-notes JSONs, and CSVs stay on disk under
  `~/workspace/video-mocap/videoNNN/`; they are NOT in this repo.
- Recovery route (all 6): FDown.vn public link box, live-browser route,
  highest DIRECT MP4. 1080P was Render-only, not counted. No login, no
  private-video tool, no paywall bypass, no yt-dlp retry. Actual pixels are
  ffprobe values, never the FDown quality label. Video 365 nuance, stated
  plainly: FDown's share link said "private video, use the Private Video
  Downloader tool" — that tool was NOT used; the canonical user-video link
  in the same public box succeeded. No private-video bypass is claimed.
- History preserved: batch 361–375's original FAILED status for these 6 is
  NOT rewritten as if it never happened; this landing records FAILED →
  RECOVERED, with each original "Cannot parse data" error preserved
  verbatim in the local RECOVERED.md files.
- Master index: NOT overwritten here. Reconciliation must APPEND the 6
  entries in `batch-362-375-recovered.json`, flipping status FAILED →
  TRACKED, and recompute totals from the list; do not paste totals over a
  newer total.
- NOT in this landing: no raw videos, images, .blend files, GLBs, keys, or
  cookies; no retarget to Adri / Kiriko original for this batch; no claim
  that anything in this batch is live or playable on a phone; video 370's
  frame-exact shot split is a separate follow-up and is NOT in this landing.
