# Working Method

Working method for this project: source material is used only as a construction kit — tools, pipelines, resources, materials, environments, props, rig systems and conventions — and anything proprietary (characters, character names, logos or branding) is replaced with my own original material.

This file is the standing method as of 2026-11-05 (Jay). It overrides Muse-style workarounds. Agents must follow it.

## 1. Start from the first thing the player sees

Work forward from the first screen, in the order a player actually uses the game. Character select, then the live character, then touch, physics, maker, and studio. Finish each step. No empty stubs. No placeholder presented as done.

## 2. Real source files, not rebuilt copies

- Character models come from their SmutBase project (or other already-collected) **base blend files**, loaded as-is in Blender.
- If the original loads textured, rigged, and intact, it is the source of truth. Do not re-rig, re-skin, or rebuild materials on that original. Phone/GLB copies are derived from it, never a replacement.
- Models are not a bug and not an excuse. If a GLB is a T-pose, frozen, clay, or missing textures, the export/pipeline broke it. Fix the export from the original file.
- Keep hashes, creator, licence, and project URL with each model. One SmutBase download at a time. Model binaries stay out of public repos.

## 3. Real game files plus industry-standard software — not hand-tooled stand-ins

- Open and measure real studio games for how they work (character select, maker sliders, idle vs rest pose, pose libraries, scene flow, timing). Rebuild that behavior in this project's own code, on this project's own models.
- Use industry-standard apps and **their real project/app files**: current Blender LTS (`.blend`), Unreal Engine (`.uproject`, Control Rig, IK Retargeter — not Unity), official glTF / FBX / USD export, Diffeomorphic for Daz content Jay owns, Mixamo or the project's own mocap library for retarget sources.
- Do not invent a JavaScript breathing driver, a name-based "idle" guess, or a "not playable" gate as a substitute for those tools.
- Do not copy commercial game characters, logos, dialogue, art, meshes, or animation files into this repo. Do not paste verbatim commercial code. Open-licensed bases (Lyra, Godot, Three.js, Jolt, Ren'Py, and similar, licence per file) may be adapted fully into Jay's universe.

## 4. Animation — measure the clip, then fix the file

- Never pick an idle just because the clip is named "idle." Read the clip data: do the bones move, and are the arms in a rest/T-pose?
- A T-pose or zero-motion clip is a **failed export**. The fix is in Blender or Unreal, on the original rig: use the file's own actions if they exist; if the original blend has no actions, retarget a real clip from the project's animation/mocap library onto that rig and export again.
- QA may reject a bad export. QA may not reject the character, hide them from play, or fall back to a different character as the product behavior.
- A breathing or sway layer can polish a clip that already moves. It cannot be the only life on a frozen clip.

## 5. Same path for every model

Qhala, Adri, Kiriko, and every other collected character use this same path. One broken Muse conversion does not make that model "not playable." Get the original file working in the player's first screen.

## 6. Proof

Show the model moving in the real lab/game — picture or video of the actual screen — not a paragraph about a guard or a plan. Say plainly what the original file has versus what a derived copy dropped.

## Live World player-facing rule (2026-11-05)

Nothing player-facing in Live World v6 looks like a fullscreen text log. People = left-rail portrait cards. Digest = small newspaper card. Reactions/moods = body + compact chips. Needs = autonomy, not a Sims babysitting death loop.

