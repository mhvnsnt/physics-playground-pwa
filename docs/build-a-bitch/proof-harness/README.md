# Proof harness — textured W17-style proof shoots

`shoot_proof.py` renders one proof video per model: walk + knee + elbow +
hand, at 1280×720 / 24 fps, with the model's real embedded textures.
It is the upgraded replacement for the grey 640×480 @ 6 fps Workbench
harness (`shoot_w17.py`); the camera lessons from the six W17 re-shoots
are built in. The binding standard is `../proof-standard.md`.

## Run

```bash
blender -b --factory-startup -noaudio --python shoot_proof.py -- \
    <MODEL> <WALK_GLB> <WALK_ANIM_SUBSTR> <TOOLS_BLEND> <TOOLS_JSON> \
    <HANDS_GLB> <OUT_DIR> [--skip-knee] [--engine workbench|eevee]
```

Then assemble at 24 fps:

```bash
ffmpeg -y -framerate 24 -i <OUT_DIR>/frames/f%04d.png \
    -c:v libx264 -pix_fmt yuv420p -crf 18 <video>.mp4
```

- `MODEL` is the short name (`kiriko`, `vielra`, `mae-okyra`, `daree`,
  `megami-served`, `megami-v25`). It selects the knee garment-hide map
  and the `<model>-fans.json` armature pick.
- `--skip-knee` omits the knee segment (used while a knee fix is pending
  in another lane — the segment is recorded as HELD in `shoot.json`).
- `--engine eevee` switches to EEVEE; default is Workbench TEXTURE.
  Measured on the GPU-less VM: EEVEE 53.7 s/frame vs Workbench TEXTURE
  6.3 s/frame at 1280×720, no texture gain — use EEVEE only on a GPU.

## Segments

walk 48f (sampled across the action) + knee 12f (0/60/90/full × 3 holds)
+ elbow 9f (0/45/90 × 3 holds) + hand 12f (hook take, tracked) = 81f,
~3.4 s at 24 fps. Knee is skipped with `--skip-knee` (69f, ~2.9 s).

## Gates (all recorded in `<OUT_DIR>/shoot.json`)

- **Textures:** Workbench `color_type = TEXTURE` + grey world; the
  textured-material count is reported per section.
- **Framing:** every target point is projected into camera space and the
  camera is moved away until all points sit inside the [0.06, 0.94]
  margins. Walk points are EVALUATED MESH vertices across the take (bone
  unions lie on Rigify rigs — MCH/IK bones sit up to 1.4 m off the body);
  joints use the bone chain at rest + full bend + a 0.25 m cube around
  the pivot. Camera lessons: walk dist starts at 1.7× height; joints
  pivot = child bone head at rest, dist 1.3, front + joint's own side,
  knee in side profile; hand 0.45 m, front + hand's own side, re-aimed
  at the posed hand every frame.
- **Clean frame:** Rigify helpers (`cs_*`, `Icosphere`) are deleted from
  the render scene and reported. A mesh over 100k verts is deleted ONLY
  when it has no armature modifier AND no material slots (throwaway
  strand junk); real model parts carry materials and survive — the old
  bare size cut deleted Kiriko's real 217,796-vert hair mesh and her
  proof rendered bald.
- **Garment-hidden knees:** the knee-covering garments are hidden for the
  knee segment only (Da'Ree `GoddessDress`, Vielra `maid set1`) and
  restored after; the hide is recorded.

## Notes

- Large hair/strand meshes: a >100k-vert mesh is deleted from the RENDER
  scene only when it has no armature modifier AND no materials
  (throwaway strand junk). A real hair mesh with an armature modifier
  and materials (e.g. Kiriko's 217,796-vert hair) stays and is deformed
  every frame — that costs render time, but deleting it deletes the
  model's hair from the proof, which is a fidelity defect, not a saving.
- The walk head-tilt on Kiriko's LAFAN1 clip and Mae's arms-out stance
  are clip/retarget properties, visible in the original W17 proofs too —
  the harness proves the systems, it does not fix the clips.
