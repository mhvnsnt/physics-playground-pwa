# S3 — FSMP Physics XML Format (study lane)

Scope: only the files named in the brief were read. Base dir below is
`~/workspace/_ceiling-100-20261116/build/w10-fsmp/src/`.

## 0. What is NOT in the clones — read this first

- **No physics XML example exists in the tree.** `fsmp/configs/configsPresets/`
  contains only JSON runtime presets (`Default`, `Reasonable`, `Performance`,
  `Quality`, `Debug` — see §6). There is no breast-chain or any other `.xml`
  physics file under `fsmp/` (the only `.xml` files are the `fomod` installer
  `ModuleConfig.xml`/`info.xml`, not physics). The annotated example in §2 is
  therefore reconstructed from the element vocabulary proven by the
  Validator code — it is schema-consistent, not copied from an example.
- **No XSD or Schematron file exists on disk anywhere under the ceiling
  tree** (`find` for `*.xsd`, `*.sch`, `hdtSMP64*` returns nothing). The
  authoritative schema is loaded at runtime from the game data dir
  (see §5). Consequence: the complete per-element child-field inventory
  (e.g. every scalar child of `<bone>`) **cannot be closed from the listed
  files alone** — §1 lists only fields proven by code in scope, and flags
  the rest as `XSD-ONLY` (obtain `hdtSMP64.xsd` to finish). Nothing below is
  guessed: unproven fields are marked, not invented.
- The two `XmlReader` implementations are the same conversion code on two
  parser backends (§3); the value-conversion difference the brief asked to
  check for **does not exist**.

## 1. Schema (as provable from the listed files)

### 1.1 Document & root
- One document per physics file. Root element: **`<system>`**
  (proven by `hdtTemplateDefaults.cpp:494` — the analyser looks for a child
  named `system`; SCH violation example path `/system[1]/bone[1]/linearDamping[1]`
  in `hdtSCHValidator.h`).
- Element/attribute names are matched **namespace-stripped** (`XmlLocalName`),
  so a namespace prefix (the SCH regexes use `f:`) is ignored.
- Before validation the runtime expands **`<pattern>` macros**
  (`Validator/Utils/hdtPhysicsXmlSource.h`: `readAndExpandPhysicsXml` runs
  `expandPatterns` from `Patterns/hdtPatternLibrary.h` /
  `hdtXmlPatternExpander.h`; validators parse the expanded document, and a
  source-map translates line numbers back to the author's file). Patterns are
  a preprocessing/macro layer, distinct from templates (§4).

### 1.2 Top-level child element families (proven by `hdtValidatorFamily.h:familyForNode`)
| Tag | Family | Notes |
|---|---|---|
| `<bone>` | Bone | one simulated bone; `name` attribute = skeleton bone name |
| `<per-triangle-shape>` | PerTriangle | collision shape built per mesh triangle |
| `<per-vertex-shape>` | PerVertex | collision shape built per mesh vertex |
| `<generic-constraint>` | Generic | 6-DOF constraint between two bodies |
| `<stiffspring-constraint>` | StiffSpring | spring constraint between two bodies |
| `<conetwist-constraint>` | ConeTwist | cone-twist (ball-socket + twist limit) constraint |
| `<constraint-group>` | (group) | container grouping constraints; the inert-bone walk recurses into it |
| `<bone-default>`, `<per-triangle-shape-default>`, `<per-vertex-shape-default>`, `<generic-constraint-default>`, `<stiffspring-constraint-default>`, `<conetwist-constraint-default>` | same family as base tag | **template/default nodes**, §4 |

### 1.3 Attributes proven in scope
- `name` — on `<bone>` and on `*-default` nodes: the bone name / template name.
  Bone-name matching is **case-folded** (`ToLowerAscii`, like BSFixedString);
  a second top-level `<bone>` with the same folded name is inert/skipped
  ("Bone X already exists, skipped").
- `template` — on a concrete node: name of the `*-default` template it inherits from.
- `extends` — on a `*-default` node: name of the parent template it inherits from.
- `bodyA`, `bodyB` — on `generic-` / `stiffspring-` / `conetwist-constraint`:
  the two bone names the constraint joins. First mention of a bone name
  (by `<bone>`, by a constraint `bodyA`/`bodyB`, or by a shape collision
  reference) creates the bone; later `<bone>` declarations of that name are inert.
- `bone` — attribute on a child element inside a shape/constraint context
  (used in template-redundancy keys as `field@boneName`); and collision
  references are **text content**, not attributes (below).

### 1.4 Child elements proven in scope
- **Transform** (value type `transform`, used by `centerOfMassTransform` and
  by frame tags): children `<basis>` (quaternion, attrs `x y z w`),
  `<basis-axis-angle>` (attrs `x y z angle`), `<origin>` (vector3, attrs
  `x y z`). Default = identity rotation `0,0,0,1` + origin `0,0,0`
  (`makeTransformDefaultKey`). `readTransform()` also proves these three
  tag names in both XmlReaders.
- **Frames** (Generic + ConeTwist constraints only): `<frameInA>`,
  `<frameInB>`, `<frameInLerp>`. Only the **last** frame tag in a node is
  effective; earlier ones are shadowed. `<frameInLerp>` children:
  `<translationLerp>`, `<rotationLerp>` (scalars 0–1). Runtime default is
  FrameInB; `frameInLerp` of `1,1` is equivalent to a full FrameInB identity.
- **Collision lists** (per-triangle / per-vertex shapes):
  `<can-collide-with-tag>`, `<no-collide-with-tag>`,
  `<can-collide-with-bone>`, `<no-collide-with-bone>` — **text content** is
  the tag name / bone name. Replace semantics: writing ANY of these four
  wipes the whole inherited collision list; only the ones written here survive.
  Plain `<tag>` **adds** to the inherited list instead.
- **Damping** (overloaded by family — same tag, different type):
  `<linearDamping>`, `<angularDamping>` — **scalar** text for `Bone`,
  **vector3** (`x y z` attrs) for constraints. (Explicit in
  `normalizedValueForField`.)
- **Bone field**: `<centerOfMassTransform>` (transform type, default identity).
- **ConeTwist limits** (aliases canonicalised — all spellings below mean the
  same field; use the canonical one when authoring):
  `limitZ` = `coneLimit` = `swingSpan1`; `limitY` = `planeLimit` = `swingSpan2`;
  `limitX` = `twistLimit` = `twistSpan`.
- **Value types in the XSD** (from `hdtXSDSchemaModel.h:TypeConstraint` and
  `normalizedValueForField`): `float` (scalar text), `boolean` (text),
  `integer` (text), `vector3` (`x y z` attrs), `transform` (children above),
  `lerp` (`translationLerp`/`rotationLerp` children). Plus XSD inline
  enumerations (string-valued elements with a fixed allowed set) and
  `xsd:key` / `xsd:unique` / `xsd:keyref` cross-references.
- **XSD-ONLY (not provable from listed files — finish from `hdtSMP64.xsd`):**
  the full child list of `<bone>` (mass, gravity factor, stiffness, etc.),
  of each shape (radius/margin, mesh binding), and of each constraint
  (linear/angular limits, spring stiffness/damping, breaking thresholds),
  required-vs-optional status per child, and the enum value sets. The XSD
  model code proves these *exist* as `requiredAttrs`, `allowedChildren`,
  `elementEnums`, `keyDefs`/`keyRefDefs` — it does not enumerate them.

### 1.5 Wind
Wind is **not** a physics-XML element in the listed files. It is a runtime
global in `configs.json` §6 (`wind.enabled`, `windStrength`,
`distanceForNoWind`, `distanceForMaxWind`) — see §6 for the Skyrim-only part.

## 2. Minimal annotated example (reconstructed — breast chain)

No preset XML exists, so this is written from the proven vocabulary (§1).
It is a two-bone breast chain: a root bone constrained to the chest, one
child bone, one cone-twist limit, one per-vertex collision shape. Every tag
used below is proven in §1; scalar bone children beyond the proven ones are
deliberately omitted (XSD-ONLY).

```xml
<?xml version="1.0" encoding="utf-8"?>
<system>                                              <!-- root element -->
  <!-- Template: shared defaults for every breast bone in this file. -->
  <!-- *-default nodes are NOT simulated; they are inheritance sources. -->
  <bone-default name="breast-bone">                   <!-- name = template name -->
    <linearDamping>0.5</linearDamping>               <!-- scalar text (Bone family) -->
    <centerOfMassTransform>                           <!-- transform child -->
      <basis x="0" y="0" z="0" w="1"/>                <!-- quaternion, normalised by reader -->
      <origin x="0" y="0" z="0"/>                     <!-- vector3 attrs x/y/z -->
    </centerOfMassTransform>
  </bone-default>

  <!-- Concrete bone: name = skeleton bone name (case-insensitive match). -->
  <!-- template="breast-bone" inherits every child above unless overridden. -->
  <bone name="NPC L Breast" template="breast-bone">
    <linearDamping>0.8</linearDamping>               <!-- override: wins over template -->
  </bone>
  <bone name="NPC L Breast02" template="breast-bone"/>

  <!-- Cone-twist constraint: bodyA/bodyB name the two bones it joins. -->
  <conetwist-constraint bodyA="NPC L Breast" bodyB="NPC L Breast02">
    <limitZ>0.6</limitZ>                              <!-- cone/swing limit, radians -->
    <limitY>0.6</limitY>                              <!-- plane/swing limit, radians -->
    <limitX>0.4</limitX>                              <!-- twist limit, radians -->
    <frameInB>                                        <!-- last frame tag wins -->
      <basis x="0" y="0" z="0" w="1"/>
      <origin x="0" y="0" z="0"/>
    </frameInB>
  </conetwist-constraint>

  <!-- Per-vertex collision shape. Collision refs are TEXT, not attributes. -->
  <per-vertex-shape>
    <can-collide-with-bone>NPC L Breast</can-collide-with-bone>
    <no-collide-with-bone>NPC Spine2</no-collide-with-bone>
  </per-vertex-shape>
</system>
```

Notes on the example: (a) `NPC L Breast` / `NPC L Breast02` are the
conventional Skyrim breast-bone names — in our port they must be replaced by
the target skeleton's bone names (§6). (b) A real shipped file would also
carry the XSD-ONLY bone scalars (mass etc.) — add them once the XSD is in
hand. (c) `<tag>` (additive) vs the four `can-/no-collide-with-*` tags
(replace) — do not mix them up; a repeated replace-tag is NOT redundant.

## 3. Value conversion rules (XmlReader — the JS reader must reproduce these exactly)

Both files: `fsmp/src/XmlReader.cpp` and
`bodyslide/src/physics/hdt/XmlReader.cpp`. **The three converters are
byte-identical in both files** (same code, same comments). The only
differences are the parser backend and error handling (see end of §3).

Common pre-step: **trim ASCII whitespace** (`TrimAsciiWhitespace`) first —
`std::from_chars` rejects surrounding spaces, so trimming is load-bearing,
not cosmetic. All three converters throw a `std::string` on failure
(`"not a float value"`, `"not a int value"`, `"not a boolean"`); the JS
reader should throw on the same inputs, not coerce or return NaN/0.

### 3.1 `convertFloat`
1. Trim ASCII whitespace.
2. **Decimal comma: only the FIRST `,` is replaced with `.`** (`s.find(",")`
   + single replace). `"1,5"` → `1.5`; `"1,5,2"` still fails (second comma
   remains, `from_chars` rejects it). This is a locale-tolerance hack, not a
   thousands-separator rule.
3. **Leading `+` is skipped** (one char) because `from_chars` does not accept
   it. `"-"` is handled natively by `from_chars`.
4. Parse with `std::from_chars` (float) and require **full consumption**
   (`ptr == end`, `ec == 0`); any trailing junk fails. Accepts decimal and
   scientific notation as `from_chars` does; **no hex float, no `inf`/`nan`
   literals** (those fail `from_chars` for float).
5. JS equivalent: `trim → replace first ',' with '.' → strip one leading '+' →
   Number(s)` with a strict full-match check (reject `""`, trailing junk,
   `Infinity`/`NaN` spellings). Note `Number("1,5")` is NaN, so the comma step
   must happen before conversion; `parseFloat` must NOT be used (it accepts
   trailing junk).

### 3.2 `convertInt`
1. Trim, then strip **one leading `+`**.
2. Radix detection on the trimmed string **before** stripping the prefix:
   - prefix `"0x"` (exact, lowercase only — `"0X"` is NOT detected, and the
     `x` then fails decimal parsing) → base 16, skip 2 chars.
   - else if length > 1 and first char is `'0'` → base 8, skip 1 char
     (so `"010"` = 8, `"08"` fails — `8` is not an octal digit, and
     `"0"` alone stays decimal 0 since length is 1).
   - else base 10.
   Note the `+` strip happens on `begin` but the `0x`/leading-`0` test uses
   the string `s` — for `"+0x10"`, `s` starts with `+`, so neither prefix
   matches and it parses as decimal → fails on `x`. Reproduce that quirk:
   test the prefix on the **unstripped** trimmed string.
3. `std::from_chars` with the radix, full consumption required; overflow
   fails (`std::errc::result_out_of_range`).
4. JS equivalent: replicate the prefix test on the trimmed, `+`-unstripped
   string; `parseInt(s, 16|8|10)` after slicing the prefix, then verify the
   whole remainder was consumed and the value fits a 32-bit signed int
   (C++ `int`). Do NOT use `Number()` (it treats `0x` correctly but `010`
   as decimal 10, and accepts `0X`).

### 3.3 `convertBool`
- Trim, then exact match only: `"true"` or `"1"` → true; `"false"` or `"0"`
  → false. **Everything else throws** — no `"True"`, `"TRUE"`, `"yes"`,
  `"on"`, `""`. Case-sensitive.

### 3.4 Composite readers (both files, identical)
- `readVector3()`: attrs `x`, `y`, `z` via `getAttributeAsFloat`; missing
  attribute throws `"missing attribute : x"` etc.
- `readQuaternion()`: attrs `x y z w`; a zero-length quaternion becomes
  identity `(0,0,0,1)`; otherwise **normalised**.
- `readAxisAngle()`: attrs `x y z angle`; zero axis → axis `(1,0,0)`,
  angle `0`; otherwise axis normalised, angle in **radians**
  (`btQuaternion::setRotation`).
- `readTransform()`: loops children; `<basis>` → rotation (quaternion),
  `<basis-axis-angle>` → rotation, `<origin>` → origin; ends at the parent
  EndTag; default identity. Unknown children are silently skipped (loop
  only acts on the three names).
- `readText()/readFloat()/readInt()/readBool()`: advance to the text node,
  convert, then `skipCurrentElement()`.
- `getAttribute(name)` throws `"missing attribute : <name>"` if absent;
  `getAttribute(name, def)` returns `def` instead.
- `skipCurrentElement()`: depth-counted skip to the matching EndTag.
  `nextStartElement()`: advance until the next StartTag.

### 3.5 Backend differences (NOT value conversion)
- **FSMP** (`fsmp/src/XmlReader.cpp`): streaming pull parser over
  `Xml::Inspector` (`XmlInspector/CharactersReader.hpp`); `EmptyElementTag`
  is synthesised into a StartTag followed by an EndTag via `isEmptyStart`.
  No encoding conversion, no error-message API.
- **BodySlide** (`bodyslide/.../XmlReader.cpp`): DOM parser over tinyxml2;
  **UTF-16 files are converted to UTF-8** (BOM `FF FE` little-endian /
  `FE FF` big-endian, surrogate pairs combined, other encodings passed
  through untouched, BOM skipped by tinyxml2); comments/declarations/PIs
  skipped; exposes `HasError()` / `GetErrorMessage()` (with line number).
  Whole file is `#ifdef USE_BULLET`-gated.
- JS reader implication: reproduce the §3.1–3.4 converters exactly; support
  UTF-16 input with BOM detection (BodySlide behaviour) and empty-element
  synthesis (FSMP behaviour).

## 4. Templates, bone naming, collider references

### 4.1 Templates (inheritance / override)
- A `*-default` node is a **named template** when it has a `name` attribute,
  an **unnamed (family-wide) default** when it has none. Families (§1.2) are
  independent: a `bone-default` never applies to a constraint.
- Concrete nodes reference a template with `template="<name>"`; a default
  node chains to a parent with `extends="<name>"`. Chains resolve
  transitively (`extends` → … → unnamed family default → SCH-derived
  defaults → hardcoded fallbacks: identity transforms, zero vectors,
  FrameInB, `linearDamping`/`angularDamping` `0,0,0` on Generic).
- **Override rule**: a child written on the concrete node wins over the
  inherited value for that field; a child equal to the effective default is
  redundant (the validator can strip it — `RemoveTemplateRedundantChildren`).
  **Exceptions** (do NOT strip, do NOT treat as redundant):
  - the four collision-list tags (§1.4) — replace semantics, so re-writing
    one is a real change;
  - frame tags — only the **last** `frameInA`/`frameInB`/`frameInLerp` is
    effective; earlier ones are shadowed, not merely redundant;
  - ConeTwist aliases (§1.4) are canonicalised before comparison.
- **Defaults come from the Schematron**: the validator lazy-loads the
  `redundant-default-values` pattern from `hdtSMP64.sch` and extracts
  field→default pairs from rule `context` XPath predicates (boolean
  `normalize-space(.)='…'`, vector3 `number(@x)=… and number(@y)=… and
  number(@z)=…`, scalar `number(.)=…`). The `.sch` is therefore not only a
  validator — it is the **source of default values**. A template with no
  `extends` still inherits the SCH defaults.
- **Unused defaults are dead code**: `RemoveUnusedDefaultNodes` drops
  top-level `*-default` nodes no later template/inheritance use references
  (named ones by `template`/`extends` name, unnamed ones by family use).
- **`<pattern>` macros** (§1.1) are a separate, earlier expansion step, not
  template inheritance.

### 4.2 Bone naming
- `<bone name="…">` names a skeleton bone. Matching is **case-folded**
  (lower-cased like BSFixedString). The engine creates a bone at the **first**
  mention in document order — a `<bone>` element, a constraint's
  `bodyA`/`bodyB`, or a shape's `can-/no-collide-with-bone` text — and every
  later `<bone>` with the same folded name is skipped as inert. Bone
  declarations are therefore order-sensitive; a duplicate is silently inert,
  not an error.

### 4.3 Colliders referencing bones
- Shapes (`per-triangle-shape`, `per-vertex-shape`) reference bones by
  **text content** of `<can-collide-with-bone>` / `<no-collide-with-bone>`
  (bone name as text), and by tag strings in `<can-collide-with-tag>` /
  `<no-collide-with-tag>`. There is no bone attribute on shapes in the
  proven vocabulary. Constraints reference bones by `bodyA`/`bodyB`
  attributes (§1.3).

## 5. XSD / Schematron validator — where it lives, what it validates

- **No `.xsd`/`.sch` file ships in the clones.** Paths are constants in
  `fsmp/src/Validator/Config/hdtValidatorPaths.h` (relative to the game
  working dir):
  - `data/skse/plugins/hdtSkinnedMeshConfigs/hdtSMP64.xsd`
  - `data/skse/plugins/hdtSkinnedMeshConfigs/hdtSMP64.sch`
  These files must be obtained from an FSMP install / the FSMP release
  (they are runtime data, not source). The validator **skips silently** when
  the XSD is absent: `XSDValidationResult.schemaSkipped = true`,
  `isValid` stays `true` — absence of the schema is reported as valid, not
  as an error. Do not mistake a pass for a validation.
- **Code** (all under `fsmp/src/Validator/`):
  - `Validators/hdtXSDValidator.h` (+ `.cpp`) — `ValidatePhysicsXMLWithXSD`:
    required attributes (`PhysicsSchema.requiredAttrs`, from
    `xs:attribute use="required"`), enum values (`elementEnums`, inline
    anonymous simpleTypes), cross-references (`keyDefs`/`keyRefDefs` from
    `xsd:key`/`unique`/`keyref`), allowed children. Exposes
    `GetSchemaAllowedChildren()` / `GetSchemaKnownElements()` for the
    improver. Schema loaded once, `std::call_once`, cached.
  - `Validators/hdtSCHValidator.h` (+ `.cpp`) — `ValidatePhysicsXMLWithSchematron`:
    compiled XPath rules from the `.sch`; each violation carries
    `xmlPath`, `location` (e.g. `/system[1]/bone[1]/linearDamping[1]`),
    `message`, `role` (`SCHRole::Warning` / `Error`), 1-based `line`.
    Rules loaded once from disk, cached.
  - `Parser/hdtXSDSchemaParser.h` (+ `.cpp`) — `ParsePhysicsSchemaFromXSD`:
    populates `PhysicsSchema` (`Schema/hdtXSDSchemaModel.h`): `rootTag`,
    `requiredAttrs`, `allowedChildren`, `knownElements`,
    `elementTextConstraints` / `elementAttrConstraints` (from
    `xs:restriction` min/max facets; base types Any/Float/Boolean/Integer),
    `elementEnums`, key/keyref defs. **No type or element names are
    hardcoded** — everything is driven by the XSD at load time.
  - `Parser/hdtSCHSchemaParser.h` (+ `.cpp`) — parses the `.sch` into
    `CompiledSchema` (`Schema/hdtSCHSchemaModel.h`): `CompiledRule`
    = absolute, namespace-stripped, document-rooted XPath + message + role.
  - `hdtAssetValidator.h` (+ `.cpp`) — top-level asset validator that runs
    the four validators over one shared `readAndExpandPhysicsXml` result
    (XSD, SCH, NIF structure, NIF bone-ref). The other two validators are
    NIF/mesh validators, not XML-schema validators:
    `Validators/hdtNIFStructureValidator.cpp`,
    `Validators/hdtNIFBoneRefValidator.cpp`,
    `Validators/hdtNIFPhysicsXMLExtractor.cpp` (extracts the physics XML
    embedded in a NIF), plus `Schema/hdtNifSchema.*`,
    `Parser/hdtNIFBinaryParser.*`, `Improvers/hdtNIF*`.
  - `Utils/hdtTemplateDefaults.*` — template/default analysis (§4) and the
    SCH-default extraction (§4.1); `Utils/hdtXMLUtils.h`,
    `Utils/hdtPhysicsXmlSource.h` (shared read+pattern-expand seam).
- **Top-level rules the XSD enforces** (structural, from the model code):
  root tag must be `system`; only `knownElements` may appear; each element
  only the `allowedChildren` from its content model
  (`xs:choice`/`xs:all`/`xs:sequence`); required attributes present; text
  and attribute values within their `TypeConstraint` (type + min/max
  inclusive); enum elements within their allowed set; key/keyref integrity
  (referenced names exist). The Schematron adds cross-field rules on top
  (including the `redundant-default-values` pattern that doubles as the
  default-value source).

## 6. configs.json + presets (runtime config — NOT physics XML)

`fsmp/configs/configs.json` (36 lines) and the five presets in
`fsmp/configs/configsPresets/` are **JSON runtime settings**, not per-model
physics. Sections: `smp` (engine), `solver` (Bullet), `wind` (global),
`validation` (`mods-dir`, only in `configs.json`, empty string).

| Key (configs.json default) | Meaning |
|---|---|
| `smp.logLevel` 0 | verbosity (Debug preset: 4) |
| `smp.backupNodeByName` [] | bone names to back up (configs.json only) |
| `smp.disableSMPHairWhenWigEquipped` true | hide simulated hair under a wig |
| `smp.hideSMPHairWhenInvisible` false | hide simulated hair when invisible |
| `smp.clampRotations` true; `smp.rotationSpeedLimit` 10.0 | clamp bone rotation speed |
| `smp.unclampedResets` true; `smp.unclampedResetAngle` 130.0 | reset when rotation exceeds angle (deg) |
| `smp.useRealTime` true | use real time, not game time |
| `smp.minCullingDistance` 500.0 | cull physics beyond this distance |
| `smp.autoAdjustMaxSkeletons` true; `smp.maximumActiveSkeletons` 5 | active-skeleton budget |
| `smp.budgetMs` 3.0 | ms budget per frame |
| `smp.sampleSize` 1 | solver sampling |
| `smp.disable1stPersonViewPhysics` true | off in 1st person |
| `smp.skipDeadActors` false | (configs.json only) skip dead actors |
| `smp.minScreenSizePercent` 0.0 | (configs.json only) cull by screen size |
| `solver.numIterations` 16; `solver.erp` 0.2; `solver.min-fps` 60; `solver.maxSubSteps` 4 | Bullet solver |
| `wind.enabled` true; `wind.windStrength` 2.0; `wind.distanceForNoWind` 50.0; `wind.distanceForMaxWind` 2000.0 | global wind, distance-faded |
| `validation.mods-dir` "" | (configs.json only) mods dir for validation |

Preset deltas vs Default (all share `numIterations`/`erp`/`min-fps` shape
unless noted): **Performance** — `maximumActiveSkeletons` 5,
`budgetMs` 2.8, `numIterations` 8, `maxSubSteps` 1;
**Reasonable** — `maximumActiveSkeletons` 10, `budgetMs` 4.0,
`disable1stPersonViewPhysics` false, `distanceForMaxWind` 2500;
**Quality** — `maximumActiveSkeletons` 60, `budgetMs` 5.0,
`disable1stPersonViewPhysics` false, `numIterations` 32;
**Debug** — `logLevel` 4, `maximumActiveSkeletons` 20, `budgetMs` 5.0,
`disable1stPersonViewPhysics` false, `numIterations` 20, `maxSubSteps` 3,
`windStrength` 4.0.

## 7. Skyrim-only items to drop or replace in the port

Proven from the listed files (narrow claim — actor/weather internals live in
files outside this lane's scope, e.g. `ActorManager`/`WeatherManager`, and
were NOT read):

- **Drop / replace — bone names.** Physics XMLs name Skyrim skeleton bones
  (`NPC L Breast`-style names in real files). Our port must bind to the
  target skeleton's bone names; the format itself is bone-name-agnostic.
- **Drop — `disableSMPHairWhenWigEquipped`, `hideSMPHairWhenInvisible`.**
  Wig/equipment/invisibility are Skyrim actor-equipment concepts; no
  equivalent in our engine unless we define one.
- **Drop — `disable1stPersonViewPhysics`, `skipDeadActors`,
  `minScreenSizePercent`, `minCullingDistance`.** First-person view, dead
  actors, and screen-size culling are Skyrim/game-camera concepts.
  (Culling distance itself can be re-imagined as a generic LOD distance,
  but the actor-tied semantics go.)
- **Replace — wind.** `wind.*` in `configs.json` is a global, distance-faded
  wind driven in Skyrim by weather (`WeatherManager` exists in the FSMP
  tree but was out of scope). Keep the shape (enabled/strength/distance
  fade) but drive it from our own environment, not Skyrim weather.
- **Replace — `validation.mods-dir`.** A Skyrim mod-directory path; point
  it at our asset root or drop it.
- **Drop — `backupNodeByName`.** A Skyrim node-backup list; only keep if our
  engine has an equivalent node-restore need.
- **Keep — everything else in §6** (`logLevel`, rotation clamp/reset,
  `useRealTime`, skeleton budget, `budgetMs`, `sampleSize`, Bullet solver
  keys) is engine-generic.
- **Not verifiable from listed files (flag for another lane):** the
  `defaultBBPs` name mapping (`hdtDefaultBBP.*`, not in scope) and any
  actor/weather queries inside the physics-XML loader (e.g. per-actor
  config selection). The XmlReader and Validator files contain **no**
  actor, weather, race, or gender references — the format layer is clean;
  the Skyrim coupling sits above it in the loader/manager layer.

## 8. Open items for the next lane
1. Obtain `hdtSMP64.xsd` + `hdtSMP64.sch` from an FSMP install/release and
   close the §1.5 field inventory (bone/shape/constraint children, enums,
   required flags, default values).
2. Obtain one real shipped physics XML (e.g. a breast preset from an FSMP
   mod) to replace the reconstructed §2 example with a verbatim one.
3. Confirm the `defaultBBPs` mapping and per-actor config selection from
   `hdtDefaultBBP.*` / `ActorManager.*` (out of this lane's scope).
