# Follow-up: full workflow, file types, sharing, retargeting — notes

Read via web index, 2026-11-03. System-level wording only. No sign-in, no purchase, no download.

## Blender
- Action = raw keyframe container (bone transforms + shape-key values by frame); only one Action actively evaluated at a time in standard Action mode. NLA strips are non-destructive, reusable, trimmable, loopable, blendable arrangements of Actions; bake NLA compositions back to Actions for export.
  Source: https://mocaponline.com/blogs/mocap-news/blender-nla-editor-guide
- Mocap import: FBX (File > Import > FBX, Automatic Bone Orientation, Ignore Leaf Bones) or BVH (Motion Capture, scale 0.01 for cm data such as CMU). Never retarget before fixing scale/axis. Retarget by bone-name mapping dictionary {target: source}, copy rotations for all bones, location only for root/hip; or Copy Rotation constraints + Bake Action with visual keying, or ARP Remap / Rokoko tools.
  Sources: https://mocaponline.com/blogs/mocap-news/blender-motion-capture-guide ; https://github.com/TerminalSkills/skills/blob/main/skills/blender-motion-capture/SKILL.md ; https://www.quickmagic.ai/Learning/software/Video-to-Blender-Animation-Complete-Workflow-with-QuickMagic
- Pose Library: pose asset = one-frame Action in Asset Browser (Blender 3.0+); one asset can hold slots for two or more armatures, so a two-character pose can be one asset. Append Actions with the model or expression actions will not show. (From prior research; Blender manual pose-library page cited in report.)
- Cleanup checklist after retarget: foot slide (timed IK / planted-foot keys), jitter (selective Graph Editor smoothing), twisted shoulders/wrists (retarget-pose correction / rotation offsets), floating/sinking (root adjustment), clipping (weights / corrective shapes).
  Source: https://www.quickmagic.ai/Learning/software/Video-to-Blender-Animation-Complete-Workflow-with-QuickMagic

## Daz Studio
- Native: .DUF (DSON User File) for scenes, poses, character presets, animated pose presets; .DSF for product/asset data (geometry, morphs). Save via File > Save As > Scene or Pose Preset. aniMate2 aniBlocks are clip objects on the aniMate timeline (sub-tracks for partial body/face); bake to Studio Timeline for keyframe editing (KeyMate/GraphMate). BVH/PZ2 can be converted to aniBlocks via Create aniBlock from Studio Keyframes. Mixamo FBX needs Bone-to-Hip conversion for hip translation in aniMate.
  Sources: http://ut1-webvirt-wiki.daz3d.com/doku.php/public/software/dson_importer/poser/userguide/dson_content_conversion/tutorials/convert_posess_to_duf/start ; https://www.daz3d.com/forums/discussion/49893/aniblocks-pivot-points-parenting-the-joys-of-animating-in-daz-studio ; https://www.daz3d.com/forums/discussion/32444/getting-animate-2-and-keymate (prior research)
- Sharing: Daz content is Daz-owned under the Daz licence; a scene .DUF that references purchased products does not transfer those products to another user. Interactive Licence needed for interactive/distributed 3D use (see main report).

## Koikatsu / Chara Studio (pattern + owned-copy rules)
- Characters and scenes are .png files with embedded data (not plain images): character cards in UserData/chara/female (or male), scenes in UserData/studio/scene. Output renders also .png in UserData/cap. Loading a scene requires the same game version, mods and assets or content will be missing/wrong.
  Sources: https://gist.github.com/AX-MMD/d5310fd935bc6d65653b2d059921091e ; https://ricedigital.co.uk/koikatsu-chara-studio/
- Workflow: Add character (spawns T-pose) > Anim > Animations preset > FK/IK posing, hand poses, maps/items/props, camera presets (clapperboards) > Timeline plugin keyframes characters/items/cameras/blendshapes/effects. ShalltyUtils Animation Baking converts an Anim preset into Timeline animation.
- Status: PATTERN-ONLY for an original sandbox; running Chara Studio or loading its .png cards/scenes requires a legally owned copy of Koikatsu (Steam version noted in secondary sources) plus its mod framework. Do not extract or redistribute game files.

## Honey Select 2 / Studio Neo (pattern + owned-copy rules)
- Scenes are .png files: HS2 Studio scenes in UserData/Studio/Scene (per one secondary source) and Studio Neo scenes in UserData/studioneo (BetterSceneLoader: UserData/studioneo/BetterSceneLoader, subfolders = categories, order.txt controls order). Shared poses are .dat files in UserData/studioneo/Pose. Audio in UserData/Audio. HS2 Studio Neo V2 scene data is not compatible with the main game or with iOS, per a secondary creator page; Neo and original Studio scenes are not mutually compatible.
  Sources: https://www.patreon.com/MijiMoonHS2 ; https://keelhauled.github.io/HSPlugins/
- Workflow: Workspace layer list > select character > Anim presets (P_M/F_Number naming in guides) > FK/IK posing (HSPE alternative) > Timeline plugin (HSPlugins) keyframes FK/IK, cameras, items; Timeline Autogen generates keyframes from a built-in animation. Toolbaker HS2: Animation Ripper (built-in animation -> editable IK/FK keyframes; blendshapes/physics not all capturable), Keyframe Copy between characters.
- Status: PATTERN-ONLY for an original sandbox; running Studio Neo or loading its .png scenes/.dat poses requires a legally owned copy of HS2. Do not extract or redistribute game files.

## VR / VRM
- VRM Animation (.vrma) is glTF 2.0 + VRMC_vrm_animation extension: humanoid bone animation (mapped by named Humanoid bone, rotation transformed to destination VRM), expression-weight animation, gaze direction. One .vrma can be reused across VRM models.
  Source: https://vrm.dev/en/vrma/
- Warudo Motion Recorder exports FBX (skeleton + blendshapes, experimental), BVH (skeleton only), or WANIM (skeleton + blendshapes + triggered expressions; Warudo playback only).
  Source: https://docs.warudo.app/zh/docs/assets/motion-recorder
- VRM Posing Desktop: .vrma support, pose presets, pose loops (first/last pose matched), props/backgrounds, .mp4 export, Steam Workshop pose sharing, VMC protocol. (Prior research; Steam page cited in report.)

## Retargeting, in one paragraph
Retargeting is a bone-name + rest-pose + scale mapping, not a file conversion. Steps: (1) import source armature, fix units/axes and apply transforms; (2) set both rigs to a matching retarget pose (usually T/A-pose); (3) map source bones to target bones by name or by chain (spine, arm, leg, head, fingers); (4) copy rotations (location only for root/hip), optionally via IK chains for feet/hands; (5) bake to the target rig's own Action/clip; (6) clean feet, jitter, clipping, expression channels. Name-mapping tools: ARP Remap, Rokoko retargeter, Blender Retarget extension (5.0+), Unreal IK Rig + IK Retargeter (chains + retarget pose), Unity Humanoid avatar mapping. VRM/.vrma avoids manual naming because both sides use the standard Humanoid bone map; Genesis <-> Rigify/Mixamo/UE Manny always needs an explicit map.
