// Chimera Phase 1 first-run flow — original code, written fresh for this page.
// No Lyra code, art, or textures are used here. No model file is loaded:
// the preview is a simple canvas figure drawn in this file, so the flow
// (boot -> menu -> select -> tutorial -> first sandbox goal) can be
// tested without any model, engine, or download.
// Flow order is enforced by state, not just by links: Play goes to the
// tutorial until the tutorial is finished, then to the sandbox.
const views = ["boot", "menu", "select", "tutorial", "sandbox", "maker", "settings"];
let stack = ["boot"], current = "boot";
function showView(name, push) {
  if (push === undefined) push = true;
  if (views.indexOf(name) === -1) return;
  document.querySelectorAll(".view").forEach(function (v) { v.classList.remove("active"); });
  document.querySelectorAll(".tab").forEach(function (t) { t.classList.toggle("active", t.dataset.view === name); });
  document.getElementById("view-" + name).classList.add("active");
  current = name;
  if (push && stack[stack.length - 1] !== name) stack.push(name);
}
document.querySelectorAll(".tab").forEach(function (t) { t.addEventListener("click", function () { showView(t.dataset.view); }); });
document.querySelectorAll("[data-go]").forEach(function (b) { b.addEventListener("click", function () { showView(b.dataset.go); }); });
function goBack() { if (stack.length > 1) { stack.pop(); showView(stack[stack.length - 1], false); } }
document.addEventListener("keydown", function (e) {
  const dlg = document.getElementById("dialog");
  if (!dlg.classList.contains("hidden")) { if (e.key === "Escape") dlg.classList.add("hidden"); return; }
  if (e.key === "Escape") { goBack(); return; }
  if (current === "select") {
    if (e.key === "ArrowRight") rotateBy(15);
    if (e.key === "ArrowLeft") rotateBy(-15);
    if (e.key === "Enter") pickFocused();
  }
  if (current === "tutorial" && e.key.indexOf("Arrow") === 0) markTutorial("move", "Moved with an arrow key.");
  if (current === "sandbox" && e.key.indexOf("Arrow") === 0) rotateBy(10);
});

// ---- Saved first-run state (this device only) ----
const STORE_KEY = "chimera-phase1-v1";
const SETTINGS_KEY = "chimera-phase1-settings";
function loadState() {
  try {
    const s = JSON.parse(localStorage.getItem(STORE_KEY) || "null");
    if (s) return s;
  } catch (e) {}
  return { adult: false, character: "", tutorial: {}, goal: {}, savedPose: null, pokes: 0 };
}
let state = loadState();
function saveState() {
  try { localStorage.setItem(STORE_KEY, JSON.stringify(state)); } catch (e) {}
  refreshProgress();
}
function refreshProgress() {
  const tutDone = Object.keys(state.tutorial).filter(function (k) { return state.tutorial[k]; }).length;
  const goalDone = ["model", "animation", "physics", "pose"].filter(function (k) { return state.goal[k]; }).length;
  document.getElementById("progressText").textContent =
    "Character: " + (state.character || "none yet") + " | Tutorial: " + tutDone + " of 5 | First goal: " + goalDone + " of 4";
  document.getElementById("tutProgress").textContent = tutDone + " of 5 done";
  document.getElementById("tutFinish").disabled = tutDone < 5;
  renderTutorialList(); renderGoalList(); renderHud();
}
function renderTutorialList() {
  document.querySelectorAll("#tutList li").forEach(function (li) {
    li.querySelector(".tutState").textContent = state.tutorial[li.dataset.step] ? "Done ✓" : "Not done";
  });
}
function renderGoalList() {
  document.querySelectorAll("#goalList li").forEach(function (li) {
    li.querySelector(".goalState").textContent = state.goal[li.dataset.goal] ? "Done ✓" : "Not done";
  });
  const all = ["model", "animation", "physics", "pose"].every(function (k) { return state.goal[k]; });
  document.getElementById("goalBanner").textContent = all
    ? "First sandbox goal complete! You picked a model, picked an animation, tested physics, and saved a pose."
    : "";
}
function renderHud() {
  document.getElementById("hud-left").textContent = "Character: " + (state.character || "—");
}

// ---- Roster (same order as the earlier pattern page: Kiriko, Adri, Qhala first) ----
const roster = [
  { name: "Kiriko", loaded: true, note: "First in roster order." },
  { name: "Adri", loaded: true, note: "Top favourite in the taste board." },
  { name: "Qhala", loaded: true, note: "Third in roster order." },
  { name: "Kasumi", loaded: true, note: "Roster." },
  { name: "Helen Parr", loaded: true, note: "Roster." },
  { name: "Hilde", loaded: true, note: "Roster." },
  { name: "Neroticus base", loaded: true, note: "Roster base model." },
  { name: "Example — not loaded here", loaded: false, note: "Shows greyed out. Picking is blocked, page does not crash." }
];
let focus = 0, angle = 0, zoom = 1, pokes = 0;
let physicsOn = true, pose = "Idle", jiggle = 0, jiggleVel = 0;
let totalRotated = 0, zoomChanged = false;

function renderSelect() {
  const r = roster[focus];
  document.getElementById("selectName").textContent = r.name;
  document.getElementById("selectNote").textContent = r.note + (r.loaded ? "" : " Model not loaded here.");
  document.getElementById("angleOut").textContent = Math.round(angle) + "°";
  document.getElementById("zoomOut").textContent = Math.round(zoom * 100) + "%";
  document.getElementById("pokeOut").textContent = pokes;
  const ul = document.getElementById("rosterList"); ul.innerHTML = "";
  roster.forEach(function (r2, i) {
    const li = document.createElement("li"); const b = document.createElement("button");
    b.textContent = r2.name + (r2.loaded ? "" : " — not loaded"); b.disabled = !r2.loaded;
    b.addEventListener("click", function () { focus = i; renderSelect(); });
    li.appendChild(b); ul.appendChild(li);
  });
  const sel = document.getElementById("makerChar"); sel.innerHTML = "";
  roster.filter(function (r2) { return r2.loaded; }).forEach(function (r2) {
    const o = document.createElement("option"); o.textContent = r2.name; sel.appendChild(o);
  });
}
function rotateBy(deg) {
  angle = (angle + deg + 360) % 360; totalRotated += Math.abs(deg); renderSelect();
  if (totalRotated >= 30) markTutorial("camera", "Camera rotated 30° or more in total.");
  drawPreview(document.getElementById("preview"));
  drawPreview(document.getElementById("sandboxPreview"));
}
function doPoke(source) {
  pokes++; state.pokes = pokes;
  // Spring jiggle: a poke adds bounce, the spring pulls it back. This is
  // the visible "physics react" — it is a demo spring, not a real body model.
  if (physicsOn) { jiggleVel += 14; markTutorial("jiggle", "Poked with physics ON — figure bounced back."); markGoal("physics"); }
  markTutorial("poke", "Poked the figure.");
  document.getElementById("selectMsg").textContent = "Poke! (" + source + ") Physics is " + (physicsOn ? "ON, so the figure bounces back." : "OFF, so there is no bounce.");
  document.getElementById("labMsg").textContent = document.getElementById("selectMsg").textContent;
  renderSelect(); saveState();
}
function pickFocused() {
  const r = roster[focus];
  if (!r.loaded) { document.getElementById("selectNote").textContent = "That model is not loaded here, so it cannot be picked."; return; }
  state.character = r.name; state.goal.model = true;
  document.getElementById("selectMsg").textContent = "Picked: " + r.name + ".";
  saveState(); showView("tutorial");
}
document.getElementById("pickBtn").addEventListener("click", pickFocused);
document.getElementById("pokeBtn").addEventListener("click", function () { doPoke("Poke button"); });
document.getElementById("rotLeft").addEventListener("click", function () { rotateBy(-15); });
document.getElementById("rotRight").addEventListener("click", function () { rotateBy(15); });
document.getElementById("zoomInBtn").addEventListener("click", function () { zoom = Math.min(2, zoom + 0.25); zoomChanged = true; markTutorial("camera", "Camera zoom changed."); renderSelect(); drawPreview(document.getElementById("preview")); });
document.getElementById("zoomOutBtn").addEventListener("click", function () { zoom = Math.max(0.5, zoom - 0.25); zoomChanged = true; markTutorial("camera", "Camera zoom changed."); renderSelect(); drawPreview(document.getElementById("preview")); });

// ---- Canvas preview: simple drawn figure, rotates and bounces (no model file) ----
function drawPreview(canvas) {
  if (!canvas) return;
  const ctx = canvas.getContext("2d"); if (!ctx) return;
  const w = canvas.width, h = canvas.height;
  ctx.clearRect(0, 0, w, h);
  ctx.fillStyle = "#1c1c28"; ctx.fillRect(0, 0, w, h);
  ctx.save();
  ctx.translate(w / 2, h / 2);
  ctx.scale(zoom, zoom);
  ctx.rotate(angle * Math.PI / 180);
  // Bounce: jiggle stretches the figure a little, then settles back.
  const squash = 1 + jiggle * 0.02;
  ctx.scale(2 - squash > 0 ? (1 / Math.sqrt(squash)) : 1, squash);
  ctx.fillStyle = "#e8b4c8";
  ctx.beginPath(); ctx.arc(0, -90, 28, 0, Math.PI * 2); ctx.fill(); // head
  ctx.beginPath(); ctx.ellipse(0, 0, 42, 62, 0, 0, Math.PI * 2); ctx.fill(); // body
  ctx.fillStyle = "#8a6a7a";
  ctx.fillRect(-58, -30, 18, 90); ctx.fillRect(40, -30, 18, 90); // arms
  ctx.fillRect(-30, 55, 20, 90); ctx.fillRect(10, 55, 20, 90); // legs
  ctx.restore();
  ctx.fillStyle = "#f2f2f5"; ctx.font = "16px system-ui";
  ctx.fillText(state.character || "No character picked yet", 12, 24);
  ctx.fillText("Pose: " + pose + "  •  Physics: " + (physicsOn ? "On" : "Off"), 12, h - 12);
}
function tick() {
  // Spring back to rest: velocity decays, jiggle returns to 0.
  if (physicsOn) { jiggleVel *= 0.90; jiggle += jiggleVel * 0.16; jiggle *= 0.92; }
  else { jiggle *= 0.8; jiggleVel = 0; }
  if (Math.abs(jiggle) < 0.05) jiggle = 0;
  drawPreview(document.getElementById("preview"));
  drawPreview(document.getElementById("sandboxPreview"));
  requestAnimationFrame(tick);
}

// ---- Drag = rotate, short tap = poke (shared helper for canvas + stages) ----
function attachDragTap(el, onDrag, onTap) {
  let startX = null, startY = null, moved = false;
  el.addEventListener("pointerdown", function (e) { startX = e.clientX; startY = e.clientY; moved = false; });
  el.addEventListener("pointermove", function (e) {
    if (startX === null) return;
    const dx = e.clientX - startX;
    if (Math.abs(dx) > 8) { moved = true; onDrag(dx); startX = e.clientX; }
  });
  el.addEventListener("pointerup", function () {
    if (startX !== null && !moved) onTap();
    startX = null;
  });
  el.addEventListener("wheel", function (e) {
    e.preventDefault();
    zoom = Math.max(0.5, Math.min(2, zoom + (e.deltaY < 0 ? 0.1 : -0.1)));
    zoomChanged = true; markTutorial("camera", "Camera zoom changed with the wheel.");
    renderSelect();
  }, { passive: false });
}
attachDragTap(document.getElementById("preview"), function (dx) { rotateBy(dx * 0.4); }, function () { doPoke("tap on preview"); });
attachDragTap(document.getElementById("sandboxPreview"), function (dx) { rotateBy(dx * 0.4); }, function () { doPoke("tap on sandbox preview"); });
function stageDrag(dx) { rotateBy(dx * 0.4); markTutorial("move", "Dragged the stage."); }
attachDragTap(document.getElementById("tutStage"), stageDrag, function () { doPoke("tap on tutorial stage"); });
attachDragTap(document.getElementById("stage"), stageDrag, function () { doPoke("tap on sandbox stage"); });

// ---- Tutorial + goal state ----
function markTutorial(step, msg) {
  if (!state.tutorial[step]) { state.tutorial[step] = true; saveState(); }
  if (msg) document.getElementById("tutMsg").textContent = msg;
}
function markGoal(key) { if (!state.goal[key]) { state.goal[key] = true; saveState(); } }
function savePose(where) {
  state.savedPose = { character: state.character || "none yet", pose: pose, at: new Date().toISOString() };
  state.goal.pose = true;
  markTutorial("savepose", "Pose saved: " + pose + ".");
  saveState();
  document.getElementById("tutMsg").textContent = "Pose saved (" + where + "): " + pose + ".";
  document.getElementById("labMsg").textContent = "Pose saved (" + where + "): " + pose + " for " + (state.character || "no character yet") + ".";
}
document.getElementById("tutSavePose").addEventListener("click", function () { savePose("tutorial"); });
document.getElementById("savePoseBtn").addEventListener("click", function () { savePose("sandbox"); });
document.getElementById("tutFinish").addEventListener("click", function () { showView("sandbox"); });
document.querySelectorAll("[data-pose]").forEach(function (b) {
  b.addEventListener("click", function () {
    pose = b.dataset.pose; markGoal("animation");
    document.getElementById("hud-center").textContent = "Animation: " + pose;
    document.getElementById("labMsg").textContent = "Animation: " + pose + " (named step in this demo — a real clip plays in the full game).";
    saveState();
  });
});
function togglePhysics(btn, labelEl) {
  physicsOn = !physicsOn;
  btn.textContent = "Physics: " + (physicsOn ? "On" : "Off");
  document.getElementById("hud-right").textContent = "Physics: " + (physicsOn ? "On" : "Off");
}
document.getElementById("tutPhysBtn").addEventListener("click", function (e) { togglePhysics(e.target); });
document.getElementById("physBtn").addEventListener("click", function (e) { togglePhysics(e.target); });
document.getElementById("physReset").addEventListener("click", function () {
  jiggle = 0; jiggleVel = 0;
  document.getElementById("labMsg").textContent = "Physics reset to the safe default.";
});

// ---- Play routing: tutorial first, sandbox after ----
document.getElementById("btnPlay").addEventListener("click", function () {
  const tutDone = Object.keys(state.tutorial).filter(function (k) { return state.tutorial[k]; }).length;
  if (tutDone < 5) { showView("tutorial"); document.getElementById("menuMsg").textContent = "Tutorial first — finish the 5 steps, then the sandbox opens."; }
  else { showView("sandbox"); }
});

// ---- Boot ----
let bootPct = 0;
const bootTimer = setInterval(function () {
  bootPct = Math.min(100, bootPct + 20);
  document.getElementById("bootFill").style.width = bootPct + "%";
  document.getElementById("bootMsg").textContent = bootPct < 100 ? "Getting ready… " + bootPct + "%" : "Ready. Confirm 18+ to continue.";
  if (bootPct >= 100) { clearInterval(bootTimer); document.getElementById("bootContinue").disabled = false; }
}, 250);
document.getElementById("bootContinue").addEventListener("click", function () {
  const ok = confirm("This is a private adults-only project. Confirm you are 18 or older to continue?");
  if (!ok) return;
  state.adult = true; saveState(); showView("menu");
});
document.getElementById("resetAll").addEventListener("click", function () {
  try { localStorage.removeItem(STORE_KEY); } catch (e) {}
  state = loadState(); pokes = 0; angle = 0; zoom = 1; totalRotated = 0;
  renderSelect(); refreshProgress();
  document.getElementById("bootMsg").textContent = "Saved first-run progress cleared. Start again from the main menu.";
  showView("menu");
});

// ---- Maker ----
document.getElementById("makerBounce").addEventListener("input", function (e) {
  document.getElementById("makerBounceOut").textContent = e.target.value;
});
document.getElementById("makerSave").addEventListener("click", function () {
  const ch = document.getElementById("makerChar").value;
  const ps = document.getElementById("makerPose").value;
  state.character = ch; state.goal.model = true; pose = ps; state.goal.pose = true;
  state.savedPose = { character: ch, pose: ps, bounce: document.getElementById("makerBounce").value, at: new Date().toISOString() };
  saveState();
  document.getElementById("makerMsg").textContent = "Saved setup: " + ch + " — " + ps + ". This also counts as your saved pose.";
});

// ---- Settings (this device only) ----
const form = document.getElementById("settingsForm");
try {
  const saved = JSON.parse(localStorage.getItem(SETTINGS_KEY) || "null");
  if (saved) Object.keys(saved).forEach(function (k) {
    const f = form.elements.namedItem(k); if (!f) return;
    if (f.type === "checkbox") f.checked = saved[k]; else f.value = saved[k];
  });
} catch (e) {}
form.addEventListener("submit", function (e) {
  e.preventDefault(); const data = {};
  new FormData(form).forEach(function (v, k) { data[k] = v; });
  form.querySelectorAll('input[type="checkbox"]').forEach(function (c) { data[c.name] = c.checked; });
  try { localStorage.setItem(SETTINGS_KEY, JSON.stringify(data)); } catch (e) {}
  document.getElementById("settingsMsg").textContent = "Settings saved on this device.";
});
document.getElementById("resetSettings").addEventListener("click", function () {
  form.reset();
  try { localStorage.removeItem(SETTINGS_KEY); } catch (e) {}
  document.getElementById("settingsMsg").textContent = "Settings reset to defaults.";
});

// ---- Start ----
if (state.adult) { showView("menu", false); stack = ["menu"]; }
renderSelect(); refreshProgress(); tick();
window.chimeraPhase1 = { showView: showView, state: state };
