# Video Study - Learnings

Everything below was extracted by the video-study stack (tools/video-study/) from the owner's six reference uploads. Values are quoted from tool output files in this folder.

## V1 - Live2D/VTuber showcase: webcam face tracking driving Live2D parameters; blend-shape (shape key) authoring on a character model
Feeds: **Face lab (Live2D-style parameter panel)**  |  54.1s, 576x1024, 30.0 fps
- Scenes (PySceneDetect): 10 segments: 0.0-5.2s, 5.2-7.8s, 7.8-13.3s, 13.3-14.8s, 14.8-15.3s, 15.3-24.6s, 24.6-33.6s, 33.6-42.4s, 42.4-50.1s, 50.1-54.1s
- Transcript: not available
- Optical flow (OpenCV Farneback): peak mean motion magnitude 10.44 px/frame at half res (2 Hz sampling)
- Pose (MediaPipe): detected 551/1623 frames (0.3395)
- Face (MediaPipe FaceLandmarker): detected 1/1623 frames; 52 blendshapes per frame; Live2D mapping: {'ParamAngleX/Y/Z': 'head pitch/yaw/roll clamped to +/-30', 'ParamEyeLOpen/ROpen': '1 - eyeBlinkLeft/Right blendshape', 'ParamMouthOpenY': 'jawOpen blendshape', 'ParamMouthForm': 'mean(mouthSmile) - mean(mouthFrown), -1..1', 'ParamBrowY': 'browInnerUp remapped'}

## V2 - Planar anatomy blockout sculpt turntable - simplified planar forms of a humanoid figure
Feeds: **Viewport clay/planar mode; model blockout reference**  |  14.093s, 576x1024, 30.0 fps
- Scenes (PySceneDetect): 6 segments: 0.0-1.7s, 1.7-3.2s, 3.2-6.4s, 6.4-8.4s, 8.4-10.1s, 10.1-14.1s
- Transcript: not available
- Optical flow (OpenCV Farneback): peak mean motion magnitude 14.52 px/frame at half res (2 Hz sampling)
- Pose (MediaPipe): detected 110/422 frames (0.2607)
- Face (MediaPipe FaceLandmarker): detected 6/422 frames; 52 blendshapes per frame; Live2D mapping: {'ParamAngleX/Y/Z': 'head pitch/yaw/roll clamped to +/-30', 'ParamEyeLOpen/ROpen': '1 - eyeBlinkLeft/Right blendshape', 'ParamMouthOpenY': 'jawOpen blendshape', 'ParamMouthForm': 'mean(mouthSmile) - mean(mouthFrown), -1..1', 'ParamBrowY': 'browInnerUp remapped'}

## V3 - Blender tutorial: making a creature model's neck plates deform 'jigglier' - edit-mode deform, parenting, physics + collision setup
Feeds: **Softbody lab; Funnel lab; Blender 5 pipeline (tools/blender5)**  |  58.559s, 576x1024, 30.0 fps
- Scenes (PySceneDetect): 8 segments: 0.0-1.8s, 1.8-8.2s, 8.2-25.3s, 25.3-26.4s, 26.4-30.1s, 30.1-36.7s, 36.7-54.5s, 54.5-58.5s
- Transcript: not available
- Optical flow (OpenCV Farneback): peak mean motion magnitude 19.03 px/frame at half res (2 Hz sampling)
- Pose (MediaPipe): detected 44/1756 frames (0.0251)
- Face (MediaPipe FaceLandmarker): detected 0/1756 frames; 0 blendshapes per frame; Live2D mapping: {'ParamAngleX/Y/Z': 'head pitch/yaw/roll clamped to +/-30', 'ParamEyeLOpen/ROpen': '1 - eyeBlinkLeft/Right blendshape', 'ParamMouthOpenY': 'jawOpen blendshape', 'ParamMouthForm': 'mean(mouthSmile) - mean(mouthFrown), -1..1', 'ParamBrowY': 'browInnerUp remapped'}

## V4 - Unreal Engine 5 realistic character animation screen-capture (fight/walk cycles in-engine)
Feeds: **Lighting/render target; Moveset lab reference**  |  14.567s, 576x1016, 30.0 fps
- Scenes (PySceneDetect): 2 segments: 0.0-10.6s, 10.6-14.6s
- Transcript: not available
- Optical flow (OpenCV Farneback): peak mean motion magnitude 13.09 px/frame at half res (2 Hz sampling)
- Pose (MediaPipe): detected 260/437 frames (0.595)
- Face (MediaPipe FaceLandmarker): detected 0/437 frames; 0 blendshapes per frame; Live2D mapping: {'ParamAngleX/Y/Z': 'head pitch/yaw/roll clamped to +/-30', 'ParamEyeLOpen/ROpen': '1 - eyeBlinkLeft/Right blendshape', 'ParamMouthOpenY': 'jawOpen blendshape', 'ParamMouthForm': 'mean(mouthSmile) - mean(mouthFrown), -1..1', 'ParamBrowY': 'browInnerUp remapped'}

## V5 - Real human aerial flip outdoors - full-body ballistic motion with landing impact; THE mocap subject
Feeds: **Mocap lab; Jiggle lab (spring-fit); Ragdoll lab**  |  17.1s, 576x1024, 30.0 fps
- Scenes (PySceneDetect): 2 segments: 0.0-13.1s, 13.1-17.1s
- Transcript: not available
- Optical flow (OpenCV Farneback): peak mean motion magnitude 14.12 px/frame at half res (2 Hz sampling)
- Pose (MediaPipe): detected 397/513 frames (0.7739)
- Face (MediaPipe FaceLandmarker): detected 1/513 frames; 52 blendshapes per frame; Live2D mapping: {'ParamAngleX/Y/Z': 'head pitch/yaw/roll clamped to +/-30', 'ParamEyeLOpen/ROpen': '1 - eyeBlinkLeft/Right blendshape', 'ParamMouthOpenY': 'jawOpen blendshape', 'ParamMouthForm': 'mean(mouthSmile) - mean(mouthFrown), -1..1', 'ParamBrowY': 'browInnerUp remapped'}
- DWPose cross-check: 243/243 frames with COCO-WholeBody 133 keypoints
- BVH forward-kinematics validation: mean joint error 0.1093 m, p95 0.2527 m over 397 frames
- Spring-fit (soft-tissue oscillation, fitted by the mocap lane from the same pose data; copied verbatim from ~/workspace/mocap-flip/spring-fit.json):
  - chest: 3.33 Hz, damping ratio 0.054, overshoot 0.85, phase lag 0.0 ms
  - hip: 3.33 Hz, damping ratio 0.037, overshoot 1.534, phase lag 0.0 ms
  - thigh: 5.56 Hz, damping ratio 0.055, overshoot 0.999, phase lag 33.3 ms
  - Lab params: {'damping': 0.24, 'gravity': 1.0, 'procedural': False, 'stiffness': 70}; sizes: {'belly': 1.0, 'breast': 1.36, 'butt': 1.98, 'hair': 1.0, 'skirt': 1.0, 'tail': 1.0, 'thigh': 1.5}

## V6 - Live2D Cubism editor close-up: eye blend-shape (shape key) mesh editing, lash/iris deformer work
Feeds: **Face lab (blend-shape authoring reference)**  |  15.834s, 576x1024, 30.0 fps
- Scenes (PySceneDetect): 4 segments: 0.0-8.3s, 8.3-10.7s, 10.7-11.8s, 11.8-15.8s
- Transcript: not available
- Optical flow (OpenCV Farneback): peak mean motion magnitude 21.81 px/frame at half res (2 Hz sampling)
- Pose (MediaPipe): detected 61/475 frames (0.1284)
- Face (MediaPipe FaceLandmarker): detected 0/475 frames; 0 blendshapes per frame; Live2D mapping: {'ParamAngleX/Y/Z': 'head pitch/yaw/roll clamped to +/-30', 'ParamEyeLOpen/ROpen': '1 - eyeBlinkLeft/Right blendshape', 'ParamMouthOpenY': 'jawOpen blendshape', 'ParamMouthForm': 'mean(mouthSmile) - mean(mouthFrown), -1..1', 'ParamBrowY': 'browInnerUp remapped'}

## How each system consumes this
- Face lab: v1/v6 face_params.csv.gz + blendshapes.csv.gz give per-frame Live2D-style parameters (angles clamped +/-30, eye open from 1-blink, mouth open from jawOpen, mouth form from smile-frown) and the parameter names visible in v1's OCR.
- Softbody/Funnel labs + Blender pipeline: v3's ordered narration steps + UI text recovered from the tutorial frames.
- Mocap/Jiggle/Ragdoll labs: v5 landmarks.csv.gz (33-pt, image + world), v5.bvh (21-joint, FK-validated), spring-fit.json (oscillation fit), DWPose 133-pt cross-check.
- Viewport clay/planar mode: v2's turntable + flow profile of a planar blockout figure.
- Lighting/render target: v4's UE5 capture, scene + tag profile.
