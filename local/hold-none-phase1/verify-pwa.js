// Static verification for the Phase 1 PWA — run: node verify-pwa.js
// This checks syntax (via node --check, run separately) plus structure:
// every view, button, and handler the flow needs must exist in the files.
// It is NOT a live browser test. A live browser run is still required
// (see verification-checklist.md) before Phase 1 can be called done.
const fs = require("fs");
const path = require("path");
const dir = path.join(__dirname, "pwa");
const html = fs.readFileSync(path.join(dir, "index.html"), "utf8");
const js = fs.readFileSync(path.join(dir, "app.js"), "utf8");
const css = fs.readFileSync(path.join(dir, "styles.css"), "utf8");
let fails = 0;
function check(name, ok) {
  console.log((ok ? "PASS" : "FAIL") + " — " + name);
  if (!ok) fails++;
}
const views = ["boot", "menu", "select", "tutorial", "sandbox", "maker", "settings"];
views.forEach(v => check("view exists: " + v, html.includes('id="view-' + v + '"')));
["btnPlay", "bootContinue", "pickBtn", "pokeBtn", "tutFinish", "tutSavePose", "savePoseBtn", "physBtn", "makerSave", "settingsForm"].forEach(id =>
  check("element exists: " + id, html.includes('id="' + id + '"')));
["preview", "sandboxPreview", "tutStage", "stage"].forEach(id =>
  check("stage/preview exists: " + id, html.includes('id="' + id + '"')));
check("Play routes via tutorial-first logic", js.includes("btnPlay") && js.includes("tutDone < 5"));
check("Tutorial has all 5 steps", ["move", "poke", "jiggle", "camera", "savepose"].every(s => html.includes('data-step="' + s + '"')));
check("First goal has all 4 steps", ["model", "animation", "physics", "pose"].every(s => html.includes('data-goal="' + s + '"')));
check("Goal-complete banner logic", js.includes("First sandbox goal complete"));
check("Tap vs drag split (short tap = poke, drag = rotate)", js.includes("moved") && js.includes("doPoke") && js.includes("rotateBy"));
check("Spring jiggle physics demo", js.includes("jiggleVel") && js.includes("physicsOn"));
check("Save pose writes goal + storage", js.includes("state.goal.pose = true") && js.includes("chimera-phase1-v1"));
check("Greyed-out roster entry blocked", js.includes("loaded") && js.includes("cannot be picked"));
check("Main menu has Play / Character Select / Studio-Maker / Settings", html.includes("Character Select") && html.includes("Studio / Maker") && html.includes("Settings") && html.includes(">Play<"));
check("No Lyra asset reference in PWA", !/LyraGame|B_Lyra|ShooterCore|Manny|Quinn/.test(js) && !/\.uasset|\.umap/.test(html + js));
check("CSS non-empty", css.length > 500);
check("JS references only HTML ids that exist (spot set)", ["view-boot", "view-menu", "view-select", "view-tutorial", "view-sandbox", "view-maker", "view-settings", "hud-left", "hud-center", "hud-right", "goalBanner", "tutProgress"].every(id => html.includes('id="' + id + '"')));
console.log(fails === 0 ? "\nALL STATIC CHECKS PASSED (live browser run still required)" : "\n" + fails + " CHECK(S) FAILED");
process.exit(fails === 0 ? 0 : 1);
