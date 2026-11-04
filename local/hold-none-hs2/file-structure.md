# Physique Lab modding file structure

Plain version of how mods, plugins, and characters are laid out. This is a
pattern taken from how HS2 / Koikatsu modding is organised in general —
folders for mods, plugins, and character cards — rebuilt with original
Physique Lab formats. No game files, no game folders, no copied code.

```
physique-lab/
  mods/                          # Sideloader-style overlay mods (pattern only)
    example-outfit/
      manifest.json              # id, name, version, files[], requires[]
      textures/top.png           # overlay file — never overwrites base files
    example-outfit.zipmod.json   # sidecar manifest for a .zipmod file
    example-outfit.zipmod        # zip itself; listed, not executed, by mod-manager.js
  plugins/                       # BepInEx-style plugins (pattern only)
    my-plugin/
      index.js                   # exports a plugin object for plugin-loader.js
      plugin.json                # id, name, version, loadAfter[]
  chara/                         # character cards — ORIGINAL format only
    adri-like-example.json       # physique-lab-card-v1 (see character-maker/schema.json)
  studio/
    scenes/my-scene.json         # physique-lab-scene-v1 (see studio/studio.js)
```

## Rules

1. **Base files are never overwritten.** A mod lists overlay paths in its
   manifest. If two mods claim the same path, the mod manager reports a
   conflict and the last one in load order wins for that path only.
2. **A mod without a manifest is not loaded.** It is listed as unknown so
   the user can see it, but nothing inside it runs.
3. **A plugin that throws is disabled, not fatal.** See plugin-loader.js:
   errors are recorded and the rest of the app keeps running.
4. **Character cards are Physique Lab cards only.**
   `physique-lab-card-v1` is not an HS2 or Koikatsu card and will not load
   in those games. The reverse is also true: this system does not read
   HS2 / Koikatsu cards.
5. **No downloads from repack mirrors, ever.** The mod manager only
   reports that a newer version exists in a catalogue the user supplies.
   Getting that newer version is a separate, user-confirmed step.
6. **Adults only.** All content in this system is for consenting adults.
