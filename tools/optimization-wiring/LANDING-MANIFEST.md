# LANDING-MANIFEST — optimization wiring (for the land-everything job)

Source: ~/workspace/optimization-wiring/ — staged only, NOT pushed by the wiring job.
Repo destination (suggested): tools/optimization-wiring/ in mhvnsnt/physics-playground-pwa (private).
All files are text, each under 100 MB — no splitting needed. Verify each file by SHA-256 after push.
This manifest file itself is excluded from its own table (a file cannot contain its own hash); hash it separately at landing time.

| File | Bytes | SHA-256 |
|------|-------|---------|
| README.md | 5616 | 372f48be637bf05147e1e8596d5174ebb8d036078e12f81bbf3318658b7c38d4 |
| gpu/kaggle_gpu_check.py | 1512 | cc6598f8c2e9d6c09e3e033d4901b1306fdf1264845ea9b0d7ca2cfdecbf6fe2 |
| gpu/render_on_gpu.py | 2950 | 94271c3cfa4672e5d2baec2372acf32b4841f0024c3679db0ade1fe4826b5157 |
| scripts/blender_queue.sh | 1037 | 34a5cdd59e823face43251b3ee2dbbc27fb6f488162a7b1f30459de486ff1b00 |
| scripts/download_route.py | 3045 | 62edd8b1e394ff6a0f3c4326dea292b0a0420739998df95400772d0aecdf1c54 |
| scripts/glb_optimize.py | 2008 | 43ef269aeb09b21fe967db65af431eadc7cf4340433766892f4cd623b938b619 |
| scripts/index_atomic.py | 3119 | 65d25cd305f5850a652e47f35bbb3602930efa75eb220dfe3210f4f7d54baa92 |
| scripts/push_chunk.sh | 1511 | 90ff4c28b453c5067acd32ef1a524a56f7151deb6c6ee484d579485a765e9f04 |
| scripts/render_chunk.py | 3971 | af914b05fcfc75ec55371932a8d8dca69eb3048550dffbc43ce83ec2735dcfd1 |
| scripts/scene_split.py | 2500 | 5b350455fcedd869451684b728689e778db5d7fb014e6aac709d6e2ae3f8abb6 |
| scripts/senses_actuators.js | 3340 | 53fcc2395a6e3453984d5444eaf0e5d86005d8399fc47a1afc568a1679f857a5 |
| scripts/split_piece.py | 2861 | 073aeb85ca7903828e4d00fec50c19021952488f4c9b95a9fd39ab88911a5f1e |
| tests/run_tests.sh | 3813 | 564be6a92af7d5a3f8ef4d2988a6e67863c6e423a7da543636e2d52e530eedad |
| tools/blender.md | 1288 | 0e45720a454cfe85fa47dfa7ae7f70cf80bb44f3f110a2728083d3b7721330d0 |
| tools/colab-gpu.md | 838 | c334eaf2403793f8c9c06f2efa6c6a8403062533d0a881beee2bf01dfd294f27 |
| tools/ffmpeg.md | 829 | 2060823aa56efcf4879218681396f06f2b5186c8c74cf69cfc41c4d79f873a9f |
| tools/flock-queue.md | 835 | 60c3ba34a0f7f54d2a69a200d6b09568b7433fd5bc2df6f63cd38a7e917ba1fe |
| tools/git-chunk-push.md | 935 | 3f8ba258ed0072ff8b5c52f0c2ccc0bc0369b31669bc34c8bd71aca3fe3582f2 |
| tools/kaggle-gpu.md | 1699 | 78b488b866a5138792c5a316ebba20b65ac550ad773e1a945dfdc6e3e93d52e4 |
| tools/mediapipe.md | 890 | d8460f3decf862546fa47cfadea858420dc12452cd5009f0ffbb4314abd7da8c |
| tools/meshopt-gltfpack.md | 930 | 0424c015ca10b22227c89d9439a69a1ddba7ffbc1c23259d13d7dab8f0e64d91 |
| tools/opencv.md | 637 | cf4acc1d2a82eaabc838cb3feb36faaed4f6b25b68eff1f8d01f802e3a5b0ba3 |
| tools/pyscenedetect.md | 942 | 7c164eff6ecb88dd9f7ae132754f17641d17240684b396152511d8d8daf67024 |
| tools/senses-actuators.md | 1725 | 65469a3a503087350b7eb8726903fe254e7861b2a97ae0e4dc5be9b78ef6f290 |
| tools/threejs.md | 543 | 386eea33ec685ca5be2bc74b02408771aec5838683388075b3ee79c50ca103c3 |
| tools/yt-dlp.md | 870 | 9ca2af285585dc6b6fca8a6f8f1b1b0d9cc9c4b36f6a742a2f1dcbe53eb6c858 |

NOT included: Blender itself (~/workspace/blender/, 1.9 GB — the land-everything job handles it in split pieces with reassembly hash), Wiggle Bones addon, or any model/video file. Tests: bash tests/run_tests.sh — 21/21 PASS at staging time (2026-11-04).
