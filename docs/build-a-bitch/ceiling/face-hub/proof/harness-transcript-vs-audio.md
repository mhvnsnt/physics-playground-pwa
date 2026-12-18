# MediaPipe accuracy harness — report

- recorded: `track-transcript.json` | render: `track-audio.json`
- fps 30, frames compared 192, best offset 0 frames (0s)
- overall: mean MAE **0.0437**, mean RMSE 0.1254, worst track browDownLeft (0.3478), verdict **PASS** — 42 PASS / 7 WARN / 3 FAIL of 52
- landmarks: unavailable — recorded take carries no landmark tracks

| channel | MAE | RMSE | max | p95 | verdict |
|---|---:|---:|---:|---:|---|
| eyeBlinkLeft | 0 | 0 | 0 | 0 | PASS |
| eyeLookDownLeft | 0 | 0 | 0 | 0 | PASS |
| eyeLookInLeft | 0 | 0 | 0 | 0 | PASS |
| eyeLookOutLeft | 0 | 0 | 0 | 0 | PASS |
| eyeLookUpLeft | 0 | 0 | 0 | 0 | PASS |
| eyeSquintLeft | 0 | 0 | 0 | 0 | PASS |
| eyeWideLeft | 0.1043 | 0.1663 | 0.4462 | 0.3752 | WARN |
| eyeBlinkRight | 0 | 0 | 0 | 0 | PASS |
| eyeLookDownRight | 0 | 0 | 0 | 0 | PASS |
| eyeLookInRight | 0 | 0 | 0 | 0 | PASS |
| eyeLookOutRight | 0 | 0 | 0 | 0 | PASS |
| eyeLookUpRight | 0 | 0 | 0 | 0 | PASS |
| eyeSquintRight | 0 | 0 | 0 | 0 | PASS |
| eyeWideRight | 0.1043 | 0.1663 | 0.4462 | 0.3752 | WARN |
| jawForward | 0 | 0 | 0 | 0 | PASS |
| jawLeft | 0 | 0 | 0 | 0 | PASS |
| jawRight | 0 | 0 | 0 | 0 | PASS |
| jawOpen | 0.3372 | 0.4066 | 0.8436 | 0.7995 | FAIL |
| mouthClose | 0.02 | 0.079 | 0.4819 | 0.1493 | PASS |
| mouthFunnel | 0.0375 | 0.139 | 0.6415 | 0.5043 | PASS |
| mouthPucker | 0.0633 | 0.1849 | 0.8151 | 0.5629 | PASS |
| mouthLeft | 0 | 0 | 0 | 0 | PASS |
| mouthRight | 0 | 0 | 0 | 0 | PASS |
| mouthSmileLeft | 0.1014 | 0.2163 | 0.691 | 0.6094 | WARN |
| mouthSmileRight | 0.1014 | 0.2163 | 0.691 | 0.6094 | WARN |
| mouthFrownLeft | 0 | 0 | 0 | 0 | PASS |
| mouthFrownRight | 0 | 0 | 0 | 0 | PASS |
| mouthDimpleLeft | 0 | 0 | 0 | 0 | PASS |
| mouthDimpleRight | 0 | 0 | 0 | 0 | PASS |
| mouthStretchLeft | 0.0782 | 0.1462 | 0.3974 | 0.3654 | PASS |
| mouthStretchRight | 0.0782 | 0.1462 | 0.3974 | 0.3654 | PASS |
| mouthRollLower | 0.0235 | 0.0782 | 0.4193 | 0.2139 | PASS |
| mouthRollUpper | 0 | 0 | 0 | 0 | PASS |
| mouthShrugLower | 0 | 0 | 0 | 0 | PASS |
| mouthShrugUpper | 0 | 0 | 0 | 0 | PASS |
| mouthPressLeft | 0.0145 | 0.0593 | 0.3527 | 0.1144 | PASS |
| mouthPressRight | 0.0145 | 0.0593 | 0.3527 | 0.1144 | PASS |
| mouthLowerDownLeft | 0 | 0 | 0 | 0 | PASS |
| mouthLowerDownRight | 0 | 0 | 0 | 0 | PASS |
| mouthUpperUpLeft | 0 | 0 | 0 | 0 | PASS |
| mouthUpperUpRight | 0 | 0 | 0 | 0 | PASS |
| browDownLeft | 0.3478 | 0.3482 | 0.35 | 0.35 | FAIL |
| browDownRight | 0.3478 | 0.3482 | 0.35 | 0.35 | FAIL |
| browInnerUp | 0.1283 | 0.2033 | 0.5454 | 0.4585 | WARN |
| browOuterUpLeft | 0.1162 | 0.1848 | 0.4958 | 0.4168 | WARN |
| browOuterUpRight | 0.1162 | 0.1848 | 0.4958 | 0.4168 | WARN |
| cheekPuff | 0 | 0 | 0 | 0 | PASS |
| cheekSquintLeft | 0.0607 | 0.1269 | 0.3474 | 0.3324 | PASS |
| cheekSquintRight | 0.0607 | 0.1269 | 0.3474 | 0.3324 | PASS |
| noseSneerLeft | 0 | 0 | 0 | 0 | PASS |
| noseSneerRight | 0 | 0 | 0 | 0 | PASS |
| tongueOut | 0.0141 | 0.0535 | 0.2875 | 0.1562 | PASS |
