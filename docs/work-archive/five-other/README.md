# Godot 4 lane — pattern only, NOT a shipped game

- Engine: Godot 4.5 stable (MIT), verified here: `Godot_v4.5-stable_linux.x86_64 --version` → `4.5.stable.official.876b29033`.
- Godot binary is NOT landed (130 MB editor binary stays in `five-other/godot-bin/` locally, not in any repo landing list).
- `project.godot` + `main.tscn` + `character_controller.gd` + `bone_map.gd` are own-build GDScript. The scene uses a placeholder capsule, no creator model file.
- Vital.sandbox (ov-studio/Vital.sandbox, GPL-3.0, Godot 4.5, C++17 + Lua, client/server split, full physics surface, Lua resource lifecycle) was studied from its public README only. No Vital code, Lua, or asset is copied here, and Vital is NOT adult out of the box — its pattern (resource lifecycle, physics surface, client/server split) is what transfers, not its content.
- Canonical map: 21 jobs, same jobs as Physique Lab's universal skeleton. Extra chains (tail, ears, hair, breast, butt, thigh, belly) are hand-mapped per character type.
- NOT DONE: Godot editor run with a real model, Android export, Vital GDExtension build, solver-match test against the PWA Verlet rope (Godot spring here is a prototype approximation).
