# Lyra objects inventory — mhvnsnt/Lyra, UE 5.3, read by path

Plain simple language. Private use only. This subagent did NOT push to
GitHub — the parent pushes.

## How this inventory was made, and its limits (read first)

- **Source:** repo `mhvnsnt/Lyra`, read with the GitHub read tool
  `get_file_contents`, directory by directory, on 2026-11-02.
- **Version proof:** `Lyra.uproject` was read as text. Its
  `EngineAssociation` is **`5.3`**, and its modules are `LyraGame`
  (Runtime) and `LyraEditor` (Editor). That is the version this
  inventory describes — not 5.8, not a guess.
- **Licence line proof:** `README.md` was read as text. It says Lyra
  Starter Game is a UE5 sample with two modes, Expanse (team
  deathmatch) and Convolution (control point), with Manny and Quinn as
  playable mannequins — and it ends: **"UE-Only Content - Licensed for
  Use Only with Unreal Engine-based Products."**
- **What "read" means here:** directory listings give exact paths and
  names. `.uasset` and `.umap` files are binary, so their *inside*
  settings (damage numbers, timings, mesh details) were NOT read and
  are NOT claimed here. No Lyra project was opened in the Unreal
  Editor on this VM, so no object is described from an Editor view.
- **What was NOT fully listed:** the deepest leaves under
  Mesh / Materials / Textures / Sounds / Animations folders inside
  weapon and mannequin folders, and inside
  `Plugins/LyraExampleContent/Content/` (MSPresets / Materials /
  Megascans). Those folders were confirmed to exist; their individual
  files are not enumerated here, and no name is invented for them.
- **Verdict words used below:**
  - **Kept as-is in Unreal** = use the Lyra object itself, in the
    Unreal project only. Never copy it into the phone lab / PWA.
  - **Pattern in PWA** = do NOT copy the object. Rebuild only its
    *shape* (what the player does, what number changes) in our own
    phone-lab code.
  - **Not used in Phase 1** = leave it out for now, with the reason.
    "Not used" never means "deleted from Lyra" — Lyra stays untouched.

## Root and core

| Object (exact path actually listed) | What it is, in plain words | Chimera verdict |
|---|---|---|
| `Lyra.uproject` (EngineAssociation 5.3) | The project file itself. | Kept as-is in Unreal. The Chimera Unreal skeleton is a separate 5.8 plan; this 5.3 file is not edited here. |
| `README.md` | Lyra description + UE-Only licence line (see above). | Reference only. The licence line is the reason for the Unreal-only rule. |
| `Content/B_LyraGameInstance.uasset`, `Content/B_LyraGameMode.uasset` | Game start-up and base game-mode objects. | Kept as-is in Unreal. Pattern in PWA: a single start-up + mode object is our own menu code. |
| `Content/DefaultGameData.uasset`, `Content/DefaultGame_Label.uasset` | Default game data. | Kept as-is in Unreal. Not used in Phase 1 in the PWA (our data is our own JSON templates). |
| `Content/System/TransitionMap.umap` | The map shown while loading between places. | Kept as-is in Unreal. Pattern in PWA: a simple loading screen. |
| `Content/System/Experiences/B_LyraDefaultExperience.uasset` | The default experience (which rules + pawns + input load). | Kept as-is in Unreal. Pattern in PWA: our mix layer picking which systems load. |
| `Content/System/Playlists/DA_Frontend.uasset`, `DA_ExamplePlaylist.uasset` | Front-end + example playlists (which experiences are offered). | Kept as-is in Unreal. Pattern in PWA: our menu-structure list of places/modes. |
| `Content/System/Teams/TeamDA_Blue.uasset`, `TeamDA_Green.uasset`, `TeamDA_Red.uasset`, `TeamDA_Yellow.uasset` | Four team definitions. | Kept as-is in Unreal (two-team and four-team set-ups also exist in GameFeatures, below). Pattern in PWA: team colour + standing, our own data. |
| `Content/System/FrontEnd/B_LyraFrontEnd_Experience.uasset`, `Content/System/FrontEnd/Maps/L_LyraFrontEnd.umap`, `Content/System/FrontEnd/T_UI_BackdropPlaceholder_Mat.uasset` | Front-end experience, its map, and a backdrop material. | Kept as-is in Unreal. Pattern in PWA: our own front-end screen + backdrop. |
| `Content/System/DefaultEditorMap/` (folder listed) | Editor default map folder. | Not used in Phase 1 (editor-only). |
| `Source/LyraGame/` (folders listed: AbilitySystem, Animation, Audio, Camera, Character, Cosmetics, Development, Equipment, Feedback, GameFeatures, GameModes, Hotfix, Input, Interaction, Inventory, Messages, Performance, Physics, Player, Replays, Settings, System, Teams, Tests, UI, Weapons) | The C++ code that makes Lyra work. | Kept as-is in Unreal. Never copied into the PWA — the PWA rebuilds shapes in JavaScript. |
| `Config/` (DefaultEngine.ini, DefaultGame.ini, DefaultInput.ini, DefaultGameplayTags.ini, plus Android / IOS / Linux / Mac / Windows folders) | Project settings. | Kept as-is in Unreal. The earlier Chimera Unreal skeleton already maps frame classes from the 5.3 config; no config value is re-claimed here. |

## Weapons — the guns and items Jay asked about

Core weapon objects in `Content/Weapons/`:

| Object | Plain words | Chimera verdict |
|---|---|---|
| `Content/Weapons/B_Weapon.uasset` | Base weapon object. | Kept as-is in Unreal. Pattern in PWA: a weapon = item + fire action + cooldown + ammo number. |
| `Content/Weapons/GA_Weapon_Fire.uasset`, `GA_Weapon_AutoReload.uasset`, `GA_Weapon_ReloadMagazine.uasset` | Fire, auto-reload, and magazine-reload abilities. | Kept as-is in Unreal. Pattern in PWA: tap = fire, reload = timed action, auto-reload when empty. |
| `Content/Weapons/Pistol/` — `GA_Weapon_Reload_Pistol.uasset`, `GE_Damage_Pistol.uasset`, plus Animations / Materials / Mesh / Textures folders | Pistol: reload ability + pistol damage effect + its look/sound folders. | Kept as-is in Unreal. **This is the Chimera Phase 1 sidearm in Unreal.** Pattern in PWA: tap fire, small damage number, reload timer. |
| `Content/Weapons/Rifle/` — Animations / Materials / Mesh / Sounds / Textures folders (no single fire/damage file listed at this level; the full rifle set lives in ShooterCore, below) | Rifle look/sound/animation folders. | Kept as-is in Unreal. Full rifle ability set: see ShooterCore rifle row below. |
| `Content/Weapons/Shotgun/` — Animations / Materials / Mesh / Texture folders | Shotgun look/animation folders. | Kept as-is in Unreal. Full shotgun ability set: see ShooterCore shotgun row below. |
| `Content/Weapons/Grenade/` — Material / Mesh / Textures folders | Grenade look folders. | Kept as-is in Unreal. Full grenade set: see ShooterCore grenade row below. |
| `Content/Weapons/Healthpack/` — Material / Mesh / Texture folders | Health pickup look folders. | Kept as-is in Unreal. Pattern in PWA: walk over a pickup, health goes up. |
| `Content/Weapons/Spawnpad/` — Material / Mesh / Texture folders | Weapon spawn pad look folders. | Kept as-is in Unreal. Pattern in PWA: a marked spot where a weapon/item appears. |
| `Content/Weapons/Generic/` — Materials / Textures folders | Shared weapon look folders. | Kept as-is in Unreal. |
| `Content/Weapons/Tests/B_ShootingTarget.uasset`, `GE_HugeHealthTarget.uasset`, `ShootingTarget_AbilitySet.uasset`, `ShootingTarget_PawnData.uasset` | A test target dummy + its big-health effect + ability set + pawn data. | Kept as-is in Unreal. Pattern in PWA: our lab already has test targets/dummies as its own code — do not import this dummy. |

ShooterCore weapon sets in `Plugins/GameFeatures/ShooterCore/Content/Weapons/`
(the complete, usable sets):

| Object | Plain words | Chimera verdict |
|---|---|---|
| `Weapons/B_WeaponInstance_Base.uasset`, `Weapons/GE_Damage_Melee.uasset`, `Weapons/WID_InstantHeal.uasset` | Base weapon instance, melee damage effect, instant-heal item definition. | Kept as-is in Unreal. Melee damage is the bridge to Branch A hand combat; instant-heal is the bridge to health pickups. Pattern in PWA for both. |
| `Weapons/Pistol/` — `B_Pistol.uasset`, `B_WeaponInstance_Pistol.uasset`, `GA_Weapon_Fire_Pistol.uasset`, `AbilitySet_ShooterPistol.uasset`, `ID_Pistol.uasset`, `WID_Pistol.uasset`, `WeaponPickupData_Pistol.uasset`, `W_AmmoCounter_Pistol.uasset`, `W_Reticle_Pistol.uasset`, `GCN_Weapon_Pistol_Fire.uasset` | The full pistol: pawn, instance, fire ability, ability set, item definition, weapon item definition, pickup data, ammo counter, reticle, fire cue. | Kept as-is in Unreal. **Phase 1 Unreal gun #1.** Pattern in PWA: fire button + ammo number + reticle dot, our own code. |
| `Weapons/Rifle/` — `B_Rifle.uasset`, `B_WeaponInstance_Rifle.uasset`, `GA_Weapon_Fire_Rifle_Auto.uasset`, `GA_Weapon_Reload_Rifle.uasset`, `AbilitySet_ShooterRifle.uasset`, `ID_Rifle.uasset`, `WID_Rifle.uasset`, `WeaponPickupData_Rifle.uasset`, `W_AmmoCounter_Rifle.uasset`, `W_Reticle_Rifle.uasset`, `GCN_Weapon_Rifle_Fire.uasset`, `GE_Damage_RifleAuto.uasset` | The full rifle, including auto-fire and reload abilities and auto damage effect. | Kept as-is in Unreal. **Phase 1 Unreal gun #2.** Pattern in PWA: hold-to-fire auto shape, our own code. |
| `Weapons/Shotgun/` — `B_Shotgun.uasset`, `B_WeaponInstance_Shotgun.uasset`, `GA_Weapon_Fire_Shotgun.uasset`, `GA_Weapon_Reload_Shotgun.uasset`, `GA_Weapon_Reload_NetShooter.uasset`, `AbilitySet_ShooterShotgun.uasset`, `ID_Shotgun.uasset`, `WID_Shotgun.uasset`, `WeaponPickupData_Shotgun.uasset`, `W_AmmoCounter_Shotgun.uasset`, `W_Reticle_Shotgun.uasset`, `GCN_Weapon_Shotgun_Fire.uasset`, `GE_Damage_Shotgun.uasset` | The full shotgun, including its reload abilities and damage effect. | Kept as-is in Unreal. **Phase 1 Unreal gun #3.** Pattern in PWA: one big spread hit + longer reload, our own code. |
| `Weapons/Grenade/` — `Curve_GrenadeDamage.uasset`, `GCN_Grenade_Detonate.uasset`, `GE_Damage_Grenade.uasset`, `GE_Grenade_Cooldown.uasset`, `W_GrenadeCooldown.uasset` | Grenade: damage curve, detonate cue, damage effect, cooldown effect + cooldown widget. | Kept as-is in Unreal. **Phase 1 Unreal thrown item.** Pattern in PWA: throw, timer, area effect, cooldown — our own code. |
| `Weapons/NetShooter_PROTO/` (folder listed, contents not enumerated here) | A prototype net-shooter folder. | Not used in Phase 1 — prototype, and its contents were not listed in this job, so nothing about it is claimed. Check in the Editor before any use. |
| `Items/HealthPickup/`, `Items/HealthPickup_Unused/`, `Items/PhysicsCube/` (folders listed) | Health pickup, an unused health pickup variant, and a physics cube item. | Kept as-is in Unreal for the used health pickup. The `_Unused` variant is not used in Phase 1 (unused by name). Physics cube is a test toy, not a Chimera item — pattern only (pick up a cube, throw it). |
| `Item/B_CubeHat.uasset`, `Item/B_HealPickup.uasset` | A cube hat item and a heal pickup. | Kept as-is in Unreal. Cube hat: not used in Phase 1 (a joke/test cosmetic). Heal pickup: Phase 1 health item in Unreal; pattern in PWA. |

C++ behind weapons, in `Source/LyraGame/Weapons/` (files actually listed):
`LyraWeaponInstance`, `LyraRangedWeaponInstance`, `LyraGameplayAbility_RangedWeapon`,
`LyraWeaponSpawner`, `LyraWeaponStateComponent`, `LyraDamageLogDebuggerComponent`,
`LyraWeaponDebugSettings`, `InventoryFragment_ReticleConfig` (each as `.cpp` + `.h`).
Verdict: kept as-is in Unreal. The spawner + state + reticle shape is the
pattern for the PWA quick-bar: spawn a weapon at a pad, track its state,
show its reticle/ammo — rebuilt, not copied.

## Characters, abilities, and movement

| Object | Plain words | Chimera verdict |
|---|---|---|
| `Content/Characters/Character_Default.uasset` | Default character. | Kept as-is in Unreal. |
| `Content/Characters/Heroes/B_Hero_Default.uasset`, `B_SimpleHeroPawn.uasset`, `M_SimpleHeroPawn.uasset` | Default hero, simple hero pawn, simple hero pawn material. | Kept as-is in Unreal. Simple hero is the test pawn shape; Chimera characters are our own models/cards, not these pawns, in the PWA. |
| `Content/Characters/Heroes/SimplePawnData/SimplePawnData.uasset`, `EmptyPawnData/DefaultPawnData_EmptyPawn.uasset` | Pawn data for the simple pawn and for an empty pawn. | Kept as-is in Unreal. Pattern in PWA: a character card = pawn data (look + abilities + input), our own JSON. |
| `Content/Characters/Cosmetics/B_Manny.uasset`, `B_Quinn.uasset`, `B_MannequinPawnCosmetics.uasset`, `B_PickRandomCharacter.uasset`, `B_TinplateUE4.uasset`, `M_TeamColorBasic.uasset` | Manny, Quinn, mannequin cosmetics, pick-random-character, a UE4 tinplate cosmetic, team-colour material. | Kept as-is in Unreal. **Manny/Quinn are demo pawns only** — they are not Chimera characters and are never copied into the PWA. Pick-random is a pattern: our character wheel picks from our own roster. |
| `Content/Characters/Heroes/Mannequin/` — Animations / Materials / Meshes / Rig / Textures folders; `Mannequin_UE4/` (folder listed) | The mannequin's animation, look, mesh, rig, and texture folders. | Kept as-is in Unreal. The rig folder is the retarget reference shape for our own models in Unreal — our models are retargeted *to* this skeleton shape in the Editor; the mannequin mesh itself is not a Chimera character. |
| `Content/Characters/Heroes/PhysMat_Player.uasset`, `PhysMat_Player_WeakSpot.uasset` | Player physics materials, including a weak-spot variant. | Kept as-is in Unreal. Not used in Phase 1 in the PWA (our physics materials are our own lab settings). |
| `Content/Characters/Cameras/CM_ThirdPerson.uasset`, `CM_ThirdPerson_Death.uasset`, `ThirdPersonOffsetCurve.uasset`, `ThirdPersonDeathOffsetCurve.uasset` | Third-person camera + death camera + their offset curves. | Kept as-is in Unreal. Pattern in PWA: orbit camera + a death/fall camera offset, our own code. |
| `Content/Characters/Heroes/Abilities/GA_Hero_Jump.uasset`, `GA_Hero_Death.uasset`, `GA_Hero_Heal.uasset`, `GA_AbilityWithWidget.uasset`, `AN_Melee.uasset`, `AN_Reload.uasset`, `W_JumpTouchButton.uasset`, `W_CrouchTouchButton.uasset` | Jump, death, heal, widget abilities; melee and reload animation notifies; jump and crouch touch buttons. | Kept as-is in Unreal. **Melee notify + heal + jump are Phase 1 Unreal abilities.** Pattern in PWA: jump button, heal action, melee hit moment — our own code. |
| `Plugins/GameFeatures/ShooterCore/Content/Game/AbilitySet_ShooterHero.uasset`, `B_Hero_ShooterMannequin.uasset`, `HeroData_ShooterGame.uasset`, `TagRelationships_ShooterHero.uasset`, `B_QuickBarComponent.uasset`, `GA_QuickbarSlots.uasset` | Shooter hero ability set, shooter mannequin hero, hero data, tag relationships, quick-bar component, quick-bar slots ability. | Kept as-is in Unreal. The quick bar is the item/weapon bar shape for Chimera in Unreal; pattern in PWA (slots 1–4, our own code). |
| `Plugins/GameFeatures/ShooterCore/Content/Game/Melee/GA_Melee.uasset`, `W_MeleeTouchButton.uasset` | Melee ability + melee touch button. | Kept as-is in Unreal. **This is the Unreal hand-strike button shape.** Pattern in PWA: a strike button + hit moment, from our combat template. |
| `Plugins/GameFeatures/ShooterCore/Content/Game/Dash/GA_Hero_Dash.uasset`, `W_DashCooldown.uasset`, `W_DashTouchButton.uasset` | Dash ability + cooldown widget + touch button. | Kept as-is in Unreal. Pattern in PWA: dash = short fast move + cooldown, our own code. |
| `Plugins/GameFeatures/ShooterCore/Content/Game/Emote/GA_Emote.uasset`, `W_EmoteTouchButton.uasset` | Emote ability + touch button. | Kept as-is in Unreal. Pattern in PWA: emote = a wave/dance template triggered by a button. |
| `Plugins/GameFeatures/ShooterCore/Content/Game/Respawn/GA_AutoRespawn.uasset`, `GA_SpawnEffect.uasset`, `GE_SpawnIn.uasset`, `W_RespawnTimer.uasset` | Auto-respawn, spawn effect, spawn-in effect, respawn timer widget. | Kept as-is in Unreal. Pattern in PWA: respawn timer + spawn back in the world, our own code. |
| `Source/LyraGame/Character/` — `LyraCharacter`, `LyraCharacterWithAbilities`, `LyraHeroComponent`, `LyraPawn`, `LyraPawnData`, `LyraPawnExtensionComponent`, `LyraHealthComponent`, `LyraCharacterMovementComponent` (each `.cpp` + `.h`) | Character, hero, pawn, pawn data, health, and movement code. | Kept as-is in Unreal. Health component shape is the pattern for PWA health (a number + heal + damage). |
| `Source/LyraGame/AbilitySystem/` — `LyraAbilitySet`, `LyraAbilitySystemComponent`, `LyraGameplayAbilityTargetData_SingleTargetHit`, plus Abilities / Attributes / Executions / Phases folders | Ability system code: sets, components, single-target hit data. | Kept as-is in Unreal. Pattern in PWA: an ability = a named action with a cost, a cooldown, and an effect — our own data shape. |

## Input — how the player tells the game what to do

| Object | Plain words | Chimera verdict |
|---|---|---|
| `Content/Input/InputData_Hero.uasset`, `InputData_SimplePawn.uasset` | Input data for the hero and the simple pawn. | Kept as-is in Unreal. Pattern in PWA: one input-data list per character type, our own code. |
| `Content/Input/Actions/` — `IA_Move.uasset`, `IA_Look_Mouse.uasset`, `IA_Look_Stick.uasset`, `IA_Jump.uasset`, `IA_Crouch.uasset`, `IA_AutoRun.uasset`, `IA_Weapon_Fire.uasset`, `IA_Weapon_Fire_Auto.uasset`, `IA_Weapon_Reload.uasset`, `IA_Ability_Dash.uasset`, `IA_Ability_Heal.uasset` | Every base input action: move, look (mouse/stick), jump, crouch, auto-run, fire, auto-fire, reload, dash, heal. | Kept as-is in Unreal. **These are the Phase 1 Unreal actions for Chimera.** Pattern in PWA: left stick = move, right drag = look, buttons = jump/crouch/fire/reload/dash/heal. |
| `Content/Input/Mappings/IMC_Default.uasset`, `IMC_Default_KBM.uasset` | Default input mappings, including keyboard+mouse. | Kept as-is in Unreal. Pattern in PWA: our own mapping table (gesture → action). |
| `Content/Input/Settings/` (folder listed) | Input settings folder. | Kept as-is in Unreal. |
| `Plugins/GameFeatures/ShooterCore/Content/Input/` — Abilities / Actions / Components / Mappings / Settings folders + `W_TouchRegion_Left.uasset` | Shooter input folders + left touch region widget. | Kept as-is in Unreal. Left touch region + the HUD touch regions below are the phone-control shape. |
| `Plugins/GameFeatures/ShooterExplorer/Content/Input/` — Abilities / Actions / Mappings folders | Explorer input folders. | Kept as-is in Unreal. Pattern in PWA: explorer actions are walk + interact, our own code. |
| `Source/LyraGame/Input/` (folder listed) | Input code folder. | Kept as-is in Unreal. |

## UI / HUD / menus / settings

| Object | Plain words | Chimera verdict |
|---|---|---|
| `Content/UI/W_OverallUILayout.uasset`, `B_CommonInputData.uasset`, `B_LyraFrontendStateComponent.uasset`, `B_LyraUIPolicy.uasset`, `DT_UniversalActions.uasset` | Overall UI layout, common input data, front-end state, UI policy, universal actions table. | Kept as-is in Unreal. Pattern in PWA: our own layout + menu-structure template. |
| `Content/UI/Hud/` — `W_DefaultHUDLayout.uasset`, `W_Healthbar.uasset`, `W_LyraGameMenu.uasset`, `W_ActionTouchButton.uasset`, `W_ActionTouchButton_MobileOnly.uasset`, `W_OnScreenJoystick_Left.uasset`, `W_OnScreenJoystick_Right.uasset`, `W_OpenMenuTouchButton.uasset`, `W_TouchRegion_Base.uasset`, `W_TouchRegion_Right.uasset`, plus Art / Textures folders | Default HUD, health bar, game menu, action touch buttons, on-screen joysticks (left/right), open-menu button, touch regions. | Kept as-is in Unreal. **This is the Phase 1 Unreal phone HUD shape.** Pattern in PWA: left joystick, right touch region, health bar, action buttons — our own HTML/CSS, not these widgets. |
| `Content/UI/Menu/` — `W_LyraFrontEnd.uasset`, `W_LyraStartup.uasset`, `W_LyraMenuButton.uasset`, `W_LyraMenuButton_Modal.uasset`, `W_LyraTileButton.uasset`, `W_LyraExperienceTileButton.uasset`, `W_LyraArrowButton.uasset`, `W_BuildConfiguration.uasset`, `W_UserLoginButton.uasset`, `W_UserWatermark.uasset`, `W_TouchCloseButton.uasset`, `LyraScrollBox.uasset`, `MI_UI_TitleMaterial.uasset`, plus Art / Experiences / Replays folders | Front-end screen, start-up screen, menu/tile/experience buttons, build config widget, login button, watermark, touch close button, scroll box, title material. | Kept as-is in Unreal. Pattern in PWA: our own front-end + menu buttons + experience tiles (places/modes as tiles). Note: **character select is NOT in vanilla Lyra** — the character wheel is ours, and is not claimed to be any object here. |
| `Content/UI/FrontEnd/W_FrontEndHUDLayout.uasset` | Front-end HUD layout. | Kept as-is in Unreal. Pattern in PWA: front-end layout template. |
| `Content/UI/Settings/` — `W_LyraSettingScreen.uasset`, `W_SettingsPanel.uasset`, `W_GameSettingsDetailView.uasset`, `DT_SaveActions.uasset`, `GameSettingRegistryVisuals.uasset`, `SettingsDescriptionStyles.uasset`, `SettingsDescriptionWarningStyes.uasset` (spelling as listed), plus Editors / Extensions / Media / Screens folders | Settings screens, panel, detail view, save-actions table, registry visuals, description styles. | Kept as-is in Unreal. Pattern in PWA: our settings-structure template (groups, types, defaults, save rule). |
| `Content/UI/Credits/`, `Foundation/`, `Indicators/`, `PerfStats/` (folders listed) | Credits, foundation UI, indicators, performance stats folders. | Kept as-is in Unreal. Not used in Phase 1 in the PWA except as a pattern (credits screen, indicators). |
| `Plugins/GameFeatures/ShooterCore/Content/UserInterface/` (folder listed), `ControlPoint/UI/` (folder), `Elimination/UI/` (folder) | Shooter UI, control-point UI, elimination UI folders. | Kept as-is in Unreal. Pattern in PWA: scoreboard / leaderboard widgets, our own code. |
| `Plugins/GameFeatures/ShooterExplorer/Content/UserInterface/` (folder listed), `TopDownArena/Content/UserInterface/` (folder listed) | Explorer UI and arena UI folders. | Kept as-is in Unreal. Not used in Phase 1 in the PWA beyond the menu pattern. |

## Damage, heal, cues, effects, feedback

| Object | Plain words | Chimera verdict |
|---|---|---|
| `Content/GameplayEffects/Damage/` — `GE_Damage_Basic_Instant.uasset`, `GE_Damage_Basic_Periodic.uasset`, `GE_Damage_Basic_SetByCaller.uasset`, `GameplayEffectParent_Damage_Basic.uasset` | Basic damage effects: instant, over-time, set-by-caller, and their parent. | Kept as-is in Unreal. Pattern in PWA: damage = a number + instant-or-over-time flag, our own data. |
| `Content/GameplayEffects/Heal/` — `GE_Heal_Instant.uasset`, `GE_Heal_Periodic.uasset`, `GE_Heal_SetByCaller.uasset`, `GameplayEffectParent_Heal.uasset` | Basic heal effects, same four shapes. | Kept as-is in Unreal. Pattern in PWA: heal = a number + instant-or-over-time flag. |
| `Content/GameplayEffects/GE_BlockAbilityInput.uasset`, `GE_DynamicTag.uasset`, `GE_HeroDash_Cooldown.uasset`, `GE_IsPlayer.uasset`, plus `GE_GameplayCueTest_Burst.uasset`, `GE_GameplayCueTest_BurstLatent.uasset`, `GE_GameplayCueTest_Looping.uasset` | Block-input effect, dynamic tag effect, dash cooldown, is-player marker, and three test cue effects. | Kept as-is in Unreal. Test cue effects: not used in Phase 1 (tests only). |
| `Content/GameplayCueNotifies/` — `GCNL_Character_DamageTaken.uasset`, `GCN_Character_Heal.uasset`, `GCN_Weapon_Impact.uasset`, `GCNL_Widget_Base.uasset`, `I_GameplayCueWidget.uasset`, plus `GCN_Test_Burst.uasset`, `GCN_Test_BurstLatent.uasset`, `GCNL_Test_Looping.uasset` | Damage-taken, heal, and weapon-impact cues; widget base + widget interface; three test cues. | Kept as-is in Unreal. Pattern in PWA: a cue = flash / sound / number pop on hit or heal, our own code. Test cues: not used in Phase 1. |
| `Content/Environments/Gameplay/` — `B_GameplayEffectPad.uasset`, `B_GameplayEffectPad_Child_Healing.uasset`, `AS_InstantHeal.uasset`, `GE_GameplayEffectPad_Damage.uasset`, `GE_GameplayEffectPad_Heal.uasset`, `M_AdjustablePadColor.uasset` | Effect pads: a pad that applies an effect, a healing child pad, instant-heal ability set, damage/heal pad effects, adjustable pad colour material. | Kept as-is in Unreal. **Healing pad is a Phase 1 Unreal place object** (stand on it, heal). Pattern in PWA: a marked floor spot that heals or hurts, our own code. |
| `Content/Effects/` — AnimationNotifies / Blueprints / Camera / Curves / EffectTypes / MaterialFunctions / Materials / Meshes / NiagaraModules / Particles / Physics / Textures folders | The shared effects library. | Kept as-is in Unreal. Not enumerated file-by-file in this job (see limits). Pattern in PWA: hit spark / heal glow as simple visual feedback, our own code. |
| `Content/Feedback/CameraShakes/`, `Haptics/` (folders listed) | Camera shake + haptics feedback folders. | Kept as-is in Unreal. Pattern in PWA: a small shake + a phone buzz on hit, our own code. |
| `Content/Audio/` — AttenuationPresets / Blueprints / Classes / Concurrency / Effects / Impulses / MetaSounds / Modulation / SoundWaves / Sounds / Submixes folders + `DYN_LowMultibandDynamics.uasset` | The audio library. | Kept as-is in Unreal. Not enumerated file-by-file here. Pattern in PWA: hit/heal/pickup sounds, our own or CC0 sounds, never Lyra audio files in the PWA. |
| `Content/PhysicsMaterials/PM_Character.uasset`, `PM_Concrete.uasset`, `PM_Glass.uasset` | Character, concrete, and glass physics materials. | Kept as-is in Unreal. Not used in Phase 1 in the PWA. |

## Game Features — the five Lyra modes / packs

### ShooterCore (`Plugins/GameFeatures/ShooterCore/`)

Folders listed: Config, Content, Resources, Source; plugin file
`ShooterCore.uplugin`. Content folders: Accolades, Blueprint, Bot,
Camera, ControlPoint, Effects, Elimination, Experiences, Game,
GameplayCues, Input, Item, Items, Maps, System, UserInterface, Weapon,
Weapons.

| Object | Plain words | Chimera verdict |
|---|---|---|
| `Content/Experiences/B_LyraShooterGame_ControlPoints.uasset`, `B_ShooterGame_Elimination.uasset`, `LAS_ShooterGame_SharedInput.uasset`, `LAS_ShooterGame_StandardComponents.uasset`, `LAS_ShooterGame_StandardHUD.uasset`, plus Phases/ folder | Control-points experience, elimination (team deathmatch) experience, shared input, standard components, standard HUD action sets. | Kept as-is in Unreal. **These two experiences are the Phase 1 Unreal match modes** — Convolution = control points, Expanse = elimination, per the README. Pattern in PWA: a match = a rules object (score to win, respawn, teams), our own data. |
| `Content/Experiences/Phases/` (folder listed) | Match phase folders. | Kept as-is in Unreal. Pattern in PWA: warm-up → playing → post-game phases, our own data (TopDownArena spells this out, below). |
| `Content/Maps/L_ShooterGym.umap` | The shooter gym test map. | Kept as-is in Unreal. **Phase 1 Unreal training place.** Pattern in PWA: a gym place with dummies, our own scene. |
| `Content/Game/B_TeamSetup_TwoTeams.uasset`, `B_TeamSpawningRules.uasset`, `B_TeamColor_DeviceProperty.uasset`, `B_ShooterGameScoring_Base.uasset`, `B_HandleShooterReplays.uasset` | Two-team set-up, team spawning rules, team-colour property, base scoring, replay handling. | Kept as-is in Unreal. Two-team set-up + base scoring are Phase 1 Unreal match pieces. Replays: not used in Phase 1. |
| `Content/ControlPoint/AbilitySet_ControlPoint.uasset`, `B_ControlPointScoring.uasset`, `B_MusicManagerComponent_ControlPoint.uasset`, `GA_ShowLeaderboard_CP.uasset`, plus AI/ and UI/ folders | Control-point ability set, scoring, music manager, show-leaderboard ability. | Kept as-is in Unreal. Control-point scoring is the Convolution mode piece. |
| `Content/Elimination/AbilitySet_Elimination.uasset`, `B_TeamDeathMatchScoring.uasset`, `B_MusicManagerComponent_Elimination.uasset`, `GA_ShowLeaderboard_TDM.uasset`, plus UI/ folder | Elimination ability set, team-deathmatch scoring, music manager, show-leaderboard ability. | Kept as-is in Unreal. Team-deathmatch scoring is the Expanse mode piece. |
| `Content/Bot/B_AI_Controller_LyraShooter.uasset`, `B_ShooterBotSpawner.uasset`, plus BT/, EQS/, Services/ folders + `EQS_Tester.uasset` | Shooter bot controller, bot spawner, behaviour-tree / environment-query / service folders. | Kept as-is in Unreal. Bots are Phase 1 Unreal opponents for solo play. Pattern in PWA: a simple bot = move toward player + use a move on a timer, our own code — not Lyra's behaviour trees. |
| `Content/Blueprint/`, `Camera/`, `Accolades/`, `Effects/`, `GameplayCues/`, `System/` (folders listed) | Shooter blueprint, camera, accolades, effects, gameplay-cue, and system folders. | Kept as-is in Unreal. Not enumerated file-by-file here. Accolades: not used in Phase 1. |

### ShooterMaps (`Plugins/GameFeatures/ShooterMaps/`)

Plugin file `ShooterMaps.uplugin`. Content folders: GameplayCues, Items,
LevelSequence, Maps, Meshes, System, `__ExternalActors__`,
`__ExternalObjects__`, plus `ShooterMaps.uasset` and
`ShooterMaps_Label.uasset`.

| Object | Plain words | Chimera verdict |
|---|---|---|
| `Content/Maps/L_Expanse.umap`, `L_Expanse_Blockout.umap` | Expanse map + its blockout version. | Kept as-is in Unreal. **Phase 1 Unreal team-deathmatch map.** |
| `Content/Maps/L_Convolution_Blockout.umap` | Convolution blockout map. | Kept as-is in Unreal. **Phase 1 Unreal control-point map** (blockout = early layout, not final art — said plainly). |
| `Content/Maps/L_FiringRange_WP.umap` | Firing-range map. | Kept as-is in Unreal. **Phase 1 Unreal gun-practice place.** |
| `Content/Maps/L_ShooterFrontendBackground.umap` | Shooter front-end background map. | Kept as-is in Unreal. |
| `Content/Items/Backgrounds/` (folder listed) | Background items folder. | Kept as-is in Unreal. Not used in Phase 1 in the PWA. |

### ShooterExplorer (`Plugins/GameFeatures/ShooterExplorer/`)

Plugin file `ShooterExplorer.uplugin`. Content folders: Blueprint, Game,
Input, Interact, Items, Maps, Meshes, System, UserInterface, plus
`ShooterExplorer.uasset`.

| Object | Plain words | Chimera verdict |
|---|---|---|
| `Content/Maps/L_InteractionTestMap.umap`, `L_InventoryTestMap.umap` | Interaction test map + inventory test map. | Kept as-is in Unreal. **These are the Unreal proof that walk-up interact + inventory work** — the pattern Chimera's town interaction is built from. Not Chimera places themselves. |
| `Content/Blueprint/B_Hero_Explorer.uasset` | Explorer hero. | Kept as-is in Unreal. Pattern in PWA: an explorer hero = walk + interact, our own code. |
| `Content/Interact/GA_Interaction_Collect.uasset`, `GA_Interaction_Sit.uasset` | Collect interaction + sit interaction abilities. | Kept as-is in Unreal. **Sit is the Branch B chair pattern; collect is the Branch E gather pattern.** Pattern in PWA: walk up, press, sit / collect — our own code. |
| `Content/Items/B_InteractableChair.uasset`, `B_InteractableRock.uasset`, `TestID_Rock.uasset`, `TestID_Tree.uasset` | Interactable chair, interactable rock, rock test ID, tree test ID. | Kept as-is in Unreal. **Chair = sit spot, rock/tree = gather spots, as patterns.** Never copied into the PWA as assets; our town has its own chair/rock/tree objects. |
| `Content/Game/HeroData_Explorer.uasset` | Explorer hero data. | Kept as-is in Unreal. Pattern in PWA: hero data = character card, our own JSON. |

### TopDownArena (`Plugins/GameFeatures/TopDownArena/`)

Plugin file `TopDownArena.uplugin`. Content folders: Game, GameplayCues,
Maps, System, UserInterface, plus `TopDownArena.uasset` and
`TopDownArena_Label.uasset`.

| Object | Plain words | Chimera verdict |
|---|---|---|
| `Content/Maps/L_TopDownArenaGym.umap`, `L_TopDown_LocalMultiplayer.umap` | Top-down arena gym + local-multiplayer map. | Kept as-is in Unreal. **Top-down view is a Phase 2 idea, not Phase 1** — Chimera Phase 1 is third-person + phone orbit, so these maps are reference only for now. |
| `Content/Game/AbilitySet_Arena.uasset`, `B_Hero_Arena.uasset`, `HeroData_Arena.uasset`, `InputData_Arena.uasset`, `B_TeamSetup_FourTeams.uasset`, `GA_ArenaHero_Death.uasset`, `CM_ArenaFramingCamera.uasset` | Arena ability set, arena hero, hero data, input data, four-team set-up, arena death ability, arena framing camera. | Kept as-is in Unreal. Four-team set-up: not used in Phase 1 (Phase 1 is two-team + solo). Framing camera: pattern for a top-down camera, if that view is ever added. |
| `Content/Game/Modes/` — `B_TopDownArena_GameComponent_Base.uasset`, `B_TopDownArena_GameComponent_Lives.uasset`, `B_TopDownArena_GameComponent_SpawnLocalPlayers.uasset`, `GE_Warmup.uasset`, `Phase_Warmup.uasset`, `Phase_Playing.uasset`, `Phase_PostGame.uasset` | Arena mode components (base, lives, spawn local players), warm-up effect, and the three match phases. | Kept as-is in Unreal. The three phases are the **pattern for every Chimera match** in any branch: warm-up → playing → post-game. |
| `Content/Game/Pickups/` — `B_TopDownArena_Pickup.uasset`, `GET_ArenaPickup_Base.uasset`, `GE_AdditionalHeart.uasset`, `GE_BombCountUp.uasset`, `GE_BombRangeUp.uasset`, `GE_MoveSpeedUp.uasset`, plus `T_BombCountUp.uasset`, `T_BombRangeUp.uasset`, `T_HeartUp.uasset`, `T_SpeedUp.uasset` | Arena pickup + base pickup effect + heart / bomb-count / bomb-range / speed pickups + their textures. | Kept as-is in Unreal. Pattern in PWA: a pickup = a small stat-up (health, speed, count), our own data. |
| `Content/Game/Powerups/` — `GE_Stat_BombCount.uasset`, `GE_Stat_FireRange.uasset`, `GE_Stat_MoveSpeed.uasset` | Arena stat powerups: bomb count, fire range, move speed. | Kept as-is in Unreal. Pattern in PWA: a stat-up pickup, our own data. |
| `Content/Game/Bombs/` — `B_Bomb_Base.uasset`, `B_Bomb_Standard.uasset`, `GA_DropBomb.uasset`, `GE_Damaged_By_Bomb.uasset`, `GE_DecrementBombsRemaining.uasset`, `GE_IncrementBombsRemaining.uasset`, `Cue_DropBomb.uasset`, `DropBomb_Montage.uasset`, `Explosion22.uasset`, `ExplosionFireballCue.uasset`, `BombPulseTime.uasset`, `TestCurveAtlas.uasset`, `M_Bomb.uasset`, `M_Fireball.uasset` | Bomb base + standard bomb, drop-bomb ability, bomb damage + count effects, drop cue, drop montage, explosion cues, pulse-time curve, test curve atlas, bomb + fireball materials. | Kept as-is in Unreal. **Not used in Phase 1 as a Chimera weapon** — bombs are a top-down arena mechanic, and Chimera Phase 1 thrown play is the grenade (above). Pattern only: drop → timer → area effect. |
| `Content/Game/Effects/`, `Environment/`, `MapsGenerator/` (folders listed) | Arena effects, environment, and map-generator folders. | Kept as-is in Unreal. Map generator: not used in Phase 1 (Chimera places are hand-listed, not generated). |
### ShooterTests (`Plugins/GameFeatures/ShooterTests/`)

Plugin file `ShooterTests.uplugin`. Content folders: Blueprint, Input,
Maps, System, plus `ShooterTests.uasset`; Source folder listed.
Verdict: **not used in Phase 1 as Chimera content** — test content.
Kept as-is in Unreal for Lyra's own tests only.

### LyraExampleContent (`Plugins/LyraExampleContent/`)

Plugin file `LyraExampleContent.uplugin`. Content folders: MSPresets,
Materials, Megascans.
Verdict: **not used in Phase 1** — example materials / Megascans
presets are Lyra sample art, not Chimera art, and their individual
files were not enumerated here. Do not pull Megascans art into
Chimera without a separate licence check.

### Other plugins (folders listed, contents not enumerated here)

`Plugins/AsyncMixin/`, `CommonGame/`, `CommonLoadingScreen/`,
`CommonUser/`, `GameFeatures/`, `GameSettings/`, `GameSubtitles/`,
`GameplayMessageRouter/`, `LyraExtTool/`, `ModularGameplayActors/`,
`PocketWorlds/`, `UIExtension/` — these are the shared Unreal plugin
layers Lyra runs on. Verdict: kept as-is in Unreal, as part of Lyra.
They are not Chimera features and are not adapted into the PWA.

### Other C++ folders (actually listed, not detailed file-by-file)

`Source/LyraGame/Animation/`, `Audio/`, `Camera/`, `Cosmetics/`,
`Feedback/`, `Hotfix/`, `Messages/`, `Performance/`, `Physics/`
(`LyraCollisionChannels.h`, `PhysicalMaterialWithTags.cpp/.h`),
`Replays/`, `Settings/`, `System/`, `Teams/` (team subsystem, team info,
team creation, team statics), `Tests/`, `UI/`, `Player/` (player
controller, player state, spawning manager, player start, bot
controller, cheat manager, debug camera), `GameFeatures/`,
`Development/`.
Verdict: kept as-is in Unreal. The team subsystem + player spawning
manager are the Unreal shapes behind teams and respawn; the PWA
rebuilds only the shape (team list, spawn point list) in its own code.

## What Chimera takes from Lyra, in one list

**Kept as-is in Unreal, Phase 1:**
Pistol, rifle, shotgun, grenade; fire / reload / auto-reload abilities;
melee ability + melee touch button; dash + emote + heal + jump +
auto-respawn; health bar + joysticks + touch regions + front-end +
settings screens; two-team set-up + scoring; Expanse (elimination) and
Convolution (control points) experiences; Expanse, Convolution blockout,
firing range, and shooter gym maps; healing pads + health pickups;
shooter bots for solo play; Manny/Quinn as demo pawns only.

**Pattern only in the PWA (never the Lyra asset):**
Fire/reload/ammo/reticle; melee strike + dash + heal + jump; health +
damage + heal numbers; quick bar + inventory + weapon spawner + pickup
spots; sit + collect interactions; chair/rock/tree as place objects;
match phases (warm-up → playing → post-game); team colour + standing;
HUD layout + menu tiles + settings groups; camera orbit + fall camera.

**Not used in Phase 1, with reason:**
Top-down arena maps/modes/bombs (wrong camera view for Phase 1);
four-team set-up (Phase 1 is two-team + solo); test targets, test cues,
test maps, ShooterTests (test-only); cube hat (test cosmetic);
NetShooter prototype (prototype, contents not listed here);
LyraExampleContent / Megascans (sample art, separate licence check
needed); replays + accolades (nice-to-have, not core play);
`_Unused` health pickup (unused by name).

## Paths this inventory could NOT list (stated limit)

- Anything deeper than the folders named above (individual mesh,
  material, texture, sound, and animation files inside weapon,
  mannequin, audio, and effects folders) was not enumerated, because
  this job listed directories level by level and stopped at those
  folders. A future inventory job can list one such folder at a time
  and append exact filenames — it must not guess them.
- The inside settings of any `.uasset` / `.umap` (numbers, references,
  blueprint graphs) were not read, because those files are binary and
  this VM has no Unreal Editor. Any claim about an internal Lyra value
  would be invented, so none is made here.
