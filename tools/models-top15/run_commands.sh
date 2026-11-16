#!/bin/bash
# STAGED ONLY — DO NOT RUN in the prep pass. Run ONE command at a time, and
# only when a Blender slot is free (ONE Blender at a time on this VM).
# Step 0 first (per model, once): --bone-check, then a 1-frame face test
# still (blink / jawOpen / smile) before any full bake is accepted.
# Step 1: bake .blend + JSON per clip (commands below).
# Step 2 (NOT staged here — render pass writes it): Cycles video render,
# bright plain background, denoised, >=32 samples, full body in frame.
BLENDER=~/workspace/blender/blender-5.2.0-linux-x64/blender
SCRIPT=~/workspace/models-do-top15/scripts/retarget_top15.py
MAP=~/workspace/face-tongue-wiring/mappings
VM=~/workspace/video-mocap
OUT=~/workspace/models-do-top15/out

# --- Step 0: bone checks (one per model) ---
# $BLENDER --background ~/workspace/real-model-demo-v2/_adri/Adrii_v5.2.blend --python $SCRIPT -- --bone-check --model adri --mapping $MAP/adri.json
# $BLENDER --background ~/workspace/all-models-fix/kiriko/kiriko_work.blend --python $SCRIPT -- --bone-check --model kiriko-original --mapping $MAP/kiriko-original.json
# $BLENDER --background ~/workspace/pond-boots-work/pond_boots_work.blend --python $SCRIPT -- --bone-check --model pond --mapping $MAP/pond.json

# --- Adri (hide: Bottom, Bottom.001, Bra, Dress, Top, Pantie, Pastie, Necklace, Plane; plus all GZM_*/WGT-* helpers — see STATUS.md) ---
# 301 posing+sway
$BLENDER --background ~/workspace/real-model-demo-v2/_adri/Adrii_v5.2.blend --python $SCRIPT -- --model adri --pose $VM/video301/v301_pose.csv --face $VM/video301/v301_face_blendshapes.csv --hands $VM/video301/v301_hands.csv --mapping $MAP/adri.json --hide "Bottom,Bottom.001,Bra,Dress,Top,Pantie,Pastie,Necklace,Plane" --action RETARGETED_TOP15_v301_adri --out-blend $OUT/v301-adri.blend --out-json $OUT/v301-adri.json
# 139 talking+sway (longest: 3715 frames)
$BLENDER --background ~/workspace/real-model-demo-v2/_adri/Adrii_v5.2.blend --python $SCRIPT -- --model adri --pose $VM/video139/v139_pose.csv --face $VM/video139/v139_face_blendshapes.csv --hands $VM/video139/v139_hands.csv --mapping $MAP/adri.json --hide "Bottom,Bottom.001,Bra,Dress,Top,Pantie,Pastie,Necklace,Plane" --action RETARGETED_TOP15_v139_adri --out-blend $OUT/v139-adri.blend --out-json $OUT/v139-adri.json
# 027 doorway dance
$BLENDER --background ~/workspace/real-model-demo-v2/_adri/Adrii_v5.2.blend --python $SCRIPT -- --model adri --pose $VM/video027/v027_pose.csv --face $VM/video027/v027_face_blendshapes.csv --hands $VM/video027/v027_hands.csv --mapping $MAP/adri.json --hide "Bottom,Bottom.001,Bra,Dress,Top,Pantie,Pastie,Necklace,Plane" --action RETARGETED_TOP15_v027_adri --out-blend $OUT/v027-adri.blend --out-json $OUT/v027-adri.json
# 070 hip sway, hands on hair
$BLENDER --background ~/workspace/real-model-demo-v2/_adri/Adrii_v5.2.blend --python $SCRIPT -- --model adri --pose $VM/video070/v070_pose.csv --face $VM/video070/v070_face_blendshapes.csv --hands $VM/video070/v070_hands.csv --mapping $MAP/adri.json --hide "Bottom,Bottom.001,Bra,Dress,Top,Pantie,Pastie,Necklace,Plane" --action RETARGETED_TOP15_v070_adri --out-blend $OUT/v070-adri.blend --out-json $OUT/v070-adri.json
# 098 red hair dance/posing
$BLENDER --background ~/workspace/real-model-demo-v2/_adri/Adrii_v5.2.blend --python $SCRIPT -- --model adri --pose $VM/video098/v098_pose.csv --face $VM/video098/v098_face_blendshapes.csv --hands $VM/video098/v098_hands.csv --mapping $MAP/adri.json --hide "Bottom,Bottom.001,Bra,Dress,Top,Pantie,Pastie,Necklace,Plane" --action RETARGETED_TOP15_v098_adri --out-blend $OUT/v098-adri.blend --out-json $OUT/v098-adri.json

# --- Original Kiriko (hide: PS Panty Mesh, Mask; plus all GZM_*/WGT-* helpers) ---
# 386 hip sway/body roll
$BLENDER --background ~/workspace/all-models-fix/kiriko/kiriko_work.blend --python $SCRIPT -- --model kiriko-original --pose $VM/video386/v386_pose.csv --face $VM/video386/v386_face_blendshapes.csv --hands $VM/video386/v386_hands.csv --mapping $MAP/kiriko-original.json --hide "PS Panty Mesh,Mask" --action RETARGETED_TOP15_v386_kiriko --out-blend $OUT/v386-kiriko.blend --out-json $OUT/v386-kiriko.json
# 341 mirror dance
$BLENDER --background ~/workspace/all-models-fix/kiriko/kiriko_work.blend --python $SCRIPT -- --model kiriko-original --pose $VM/video341/v341_pose.csv --face $VM/video341/v341_face_blendshapes.csv --hands $VM/video341/v341_hands.csv --mapping $MAP/kiriko-original.json --hide "PS Panty Mesh,Mask" --action RETARGETED_TOP15_v341_kiriko --out-blend $OUT/v341-kiriko.blend --out-json $OUT/v341-kiriko.json
# 151 mirror posing/pout, face
$BLENDER --background ~/workspace/all-models-fix/kiriko/kiriko_work.blend --python $SCRIPT -- --model kiriko-original --pose $VM/video151/v151_pose.csv --face $VM/video151/v151_face_blendshapes.csv --hands $VM/video151/v151_hands.csv --mapping $MAP/kiriko-original.json --hide "PS Panty Mesh,Mask" --action RETARGETED_TOP15_v151_kiriko --out-blend $OUT/v151-kiriko.blend --out-json $OUT/v151-kiriko.json
# 111 horror-doll costume posing — MOTION ONLY, model nude (segment check first: see STATUS.md)
$BLENDER --background ~/workspace/all-models-fix/kiriko/kiriko_work.blend --python $SCRIPT -- --model kiriko-original --pose $VM/video111/v111_pose.csv --face $VM/video111/v111_face_blendshapes.csv --hands $VM/video111/v111_hands.csv --mapping $MAP/kiriko-original.json --hide "PS Panty Mesh,Mask" --action RETARGETED_TOP15_v111_kiriko --out-blend $OUT/v111-kiriko.blend --out-json $OUT/v111-kiriko.json
# 136 lying face/expression, face-heavy
$BLENDER --background ~/workspace/all-models-fix/kiriko/kiriko_work.blend --python $SCRIPT -- --model kiriko-original --pose $VM/video136/v136_pose.csv --face $VM/video136/v136_face_blendshapes.csv --hands $VM/video136/v136_hands.csv --mapping $MAP/kiriko-original.json --hide "PS Panty Mesh,Mask" --action RETARGETED_TOP15_v136_kiriko --out-blend $OUT/v136-kiriko.blend --out-json $OUT/v136-kiriko.json

# --- Pond (hide: suit, boots, gloves, Body_mask.dmx, Body_belt.dmx, Body_google.dmx — nude, see STATUS.md for why boots/goggles come OFF) ---
# 034 lip-sync+sway
$BLENDER --background ~/workspace/pond-boots-work/pond_boots_work.blend --python $SCRIPT -- --model pond --pose $VM/video034/v034_pose.csv --face $VM/video034/v034_face_blendshapes.csv --hands $VM/video034/v034_hands.csv --mapping $MAP/pond.json --hide "suit,boots,gloves,Body_mask.dmx,Body_belt.dmx,Body_google.dmx" --action RETARGETED_TOP15_v034_pond --out-blend $OUT/v034-pond.blend --out-json $OUT/v034-pond.json
# 295 boat posing turns
$BLENDER --background ~/workspace/pond-boots-work/pond_boots_work.blend --python $SCRIPT -- --model pond --pose $VM/video295/v295_pose.csv --face $VM/video295/v295_face_blendshapes.csv --hands $VM/video295/v295_hands.csv --mapping $MAP/pond.json --hide "suit,boots,gloves,Body_mask.dmx,Body_belt.dmx,Body_google.dmx" --action RETARGETED_TOP15_v295_pond --out-blend $OUT/v295-pond.blend --out-json $OUT/v295-pond.json
# 333 bedroom posing/hip sway
$BLENDER --background ~/workspace/pond-boots-work/pond_boots_work.blend --python $SCRIPT -- --model pond --pose $VM/video333/v333_pose.csv --face $VM/video333/v333_face_blendshapes.csv --hands $VM/video333/v333_hands.csv --mapping $MAP/pond.json --hide "suit,boots,gloves,Body_mask.dmx,Body_belt.dmx,Body_google.dmx" --action RETARGETED_TOP15_v333_pond --out-blend $OUT/v333-pond.blend --out-json $OUT/v333-pond.json
# 029 talking+gesturing
$BLENDER --background ~/workspace/pond-boots-work/pond_boots_work.blend --python $SCRIPT -- --model pond --pose $VM/video029/v029_pose.csv --face $VM/video029/v029_face_blendshapes.csv --hands $VM/video029/v029_hands.csv --mapping $MAP/pond.json --hide "suit,boots,gloves,Body_mask.dmx,Body_belt.dmx,Body_google.dmx" --action RETARGETED_TOP15_v029_pond --out-blend $OUT/v029-pond.blend --out-json $OUT/v029-pond.json
# 354 pool posing turns
$BLENDER --background ~/workspace/pond-boots-work/pond_boots_work.blend --python $SCRIPT -- --model pond --pose $VM/video354/v354_pose.csv --face $VM/video354/v354_face_blendshapes.csv --hands $VM/video354/v354_hands.csv --mapping $MAP/pond.json --hide "suit,boots,gloves,Body_mask.dmx,Body_belt.dmx,Body_google.dmx" --action RETARGETED_TOP15_v354_pond --out-blend $OUT/v354-pond.blend --out-json $OUT/v354-pond.json
