# Character Maker — Research Note (Group 1, 2026-11-04)

## Best-in-class reference: Honey Select 2 (Illusion, 2020) — chara maker

How it actually works (observed from guides, wiki, and hands-on descriptions):

- **Hundreds of sliders, non-destructive.** HS2's maker governs everything from
  facial bone structure to fingertip proportions (guides quote 300+ body sliders
  alone). Editing never breaks animations or clothing fit, because clothing
  auto-scales to the dialled body.
- **Character card vs Coordinate card are separate saves.** The body/personality
  ("chara card") is saved apart from the wardrobe ("coordinate card"). A .png chara
  file embeds all slider data as metadata, so a picture IS the character file.
- **Personality is a system, not a label.** HS2 has 14 personalities, each with its
  own voice actress; after personality you set Mindset in three parts: Traits (8
  options, pick one or none), Mentality (how she feels about the player — it SHIFTS
  during play based on your actions, and shifting it is the game's objective), and
  sexual traits (10 options). Mentality has 7 types (common, favor, enjoyment,
  servitude, aversion, damage, dependence) and 4 interaction families (love, hate,
  dominance, pleasure) with 3 levels each. Personality changes how she moves,
  speaks, blushes, and responds in Hotel mode.
- **Maker is the game loop's front door.** You make the woman you want, then the
  game is about what she does with you. Our island maker copies the structure
  (body card + outfit card + personality + shifting mentality) with our own
  profiles, traits, and lines — no HS2 sliders, values, voices, or text copied.

## Wired to OUR models — verified facts only
- **Adri:** bone-driven Genesis/Daz-style face (137 face bones, 18 tongue bones)
  + original-only morphs. Original blend `Adrii_v5.2.blend`: Adri Mesh carries
  557 shape keys, 135 face-named (`facs_*`, e.g. `facs_cbs_JawOpen_div2`,
  `facs_bs_TongueOut`). **Phone GLB carries 0 morph targets** — morphs cannot
  drive the phone model as shipped. Adri's "Body Shape" system is recorded in
  MEMORY, but no enumerated body-morph name list exists on disk: body morph NAMES
  are OWED (exact file named in `src/maker.mjs` OWED list), never guessed.
- **Kiriko (original):** Genesis (123 face bones) + Rigify (~134) two-rig original;
  19 unique tongue bones. Original main mesh: 415 shape keys, only 9 face-named
  (`eJCMSmileFullFace_HD_div2` etc.) — the 415 are mostly BODY morphs, and the
  body names are OWED. Face is bone-driven.
- **Qhala:** Rigify, 695 face bones main rig, 94 unique tongue bones, lip segments
  01–05 per side. Phone GLB: 36 morph targets max per primitive (body 34, head 36),
  **names NOT enumerated** — OWED. Face is bone-led; morphs are secondary.
- **Measured bodies** (model-measurements-work/results): Adri 1.813 m, bust 0.778 /
  waist 0.773 / hip 1.385 m; Kiriko 1.813 m, 1.821 / 0.968 / 1.678 m; Qhala
  1.797 m, 0.720 / 1.020 / 3.761 m. Maker defaults come from these, not guesses.
  (Kiriko/Qhala perimeters are mesh-slice perimeters as measured — see those files.)

## What we took, what we did not take
- Took: slider/morph catalogue structure, separate chara + coordinate cards,
  personality + shifting mentality, expression sets (our 52-shape ARKit map).
- Did not take: any HS2 code, slider values, voice, dialogue, or character data.
  Daz Genesis morphs themselves are NOT redistributable into a build without a
  Daz Interactive Licence per product (see WIRED.md BLOCKED) — private use only.
