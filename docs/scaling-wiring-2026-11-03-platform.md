# Add-ons & Worlds — summary

This lab lets you load your own Physique Lab add-ons, read how VRM avatars are meant to move between apps, and build a private world of your own, all with no model loaded and in plain words.

## Controls

- Add-on list box — paste or type an add-on list (name, version, and what it adds: pose, prop, lab, or slider).
- Load this add-on — loads the list, or shows a plain message if it cannot be read or an item is missing.
- Use sample add-on — puts a sample add-on in the box that loads cleanly.
- Show a missing-item example — loads a sample that names its missing item by name instead of crashing.
- Loaded add-ons list and missing-item report area — show what loaded and, by name, what is missing.
- VRM interchange panel — explains what a VRM file carries (humanoid bone map, expressions, first-person settings) and what Physique Lab would need (the same 21-job bone map).
- World name, object, light, and rule boxes with Add object, Add light, and Add rule buttons.
- World brightness slider — changes the brightness number shown for the world being built.
- Save this world — saves the world you built as a record and lists it with its objects, lights, and rules.
- Private-only note — shown in the panel: private only, no public server, no public gallery.

## Tests

8 tests passed with `node --test` (valid manifest loads, sample loads cleanly, missing asset named by name without throwing, malformed JSON is a plain error, version is required, world add-object round-trips, VRM checklist marks loading as untested, panel builds with no Lab.ui and no model loaded).

## Not done

- VRM loading UNTESTED — interchange documented only. No VRM file has been tested in this task, so VRM loading must not be counted as working until a real VRM file is tested.
- No push to GitHub was made, no phone test was run, and no model, plugin, or world file beyond the sample and the records made in the panel is claimed to exist.
