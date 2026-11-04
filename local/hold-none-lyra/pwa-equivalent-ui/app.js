// Original pattern code for Physique Lab menus. No Lyra code, art, or textures are used here.
// Self-contained: the labs register and roster below are embedded in this file on purpose,
// so index.html works opened straight from a folder (file://) with no server and no fetch.
// The same data is mirrored in labs-register.json and templates/ for reuse by the parent.
// Views work as a stack: only the top view / dialog handles keys; background views ignore them.
const views=["menu","models","wheel","lab","town","fight","settings","credits"];
let stack=["menu"], current="menu";
function showView(name, push=true){
  if(!views.includes(name)) return;
  document.querySelectorAll(".view").forEach(v=>v.classList.remove("active"));
  document.querySelectorAll(".tab").forEach(t=>t.classList.toggle("active", t.dataset.view===name));
  document.getElementById("view-"+name).classList.add("active");
  current=name; if(push && stack[stack.length-1]!==name) stack.push(name);
}
document.querySelectorAll(".tab").forEach(t=>t.addEventListener("click",()=>showView(t.dataset.view)));
document.querySelectorAll("[data-go]").forEach(b=>b.addEventListener("click",()=>showView(b.dataset.go)));
function goBack(){ if(stack.length>1){ stack.pop(); showView(stack[stack.length-1], false); } }
document.addEventListener("keydown",e=>{
  const dlg=document.getElementById("dialog");
  if(!dlg.classList.contains("hidden")){ if(e.key==="Escape") dlg.classList.add("hidden"); return; }
  if(e.key==="Escape") goBack();
  if(current==="wheel"){ if(e.key==="ArrowRight") spin(1); if(e.key==="ArrowLeft") spin(-1); if(e.key==="Enter") pickFocused(); }
});
// Labs register (embedded; mirror in labs-register.json).
const labs=[
  {id:"lab-menu", name:"Main menu lab", view:"menu", status:"pattern demo — works on this page"},
  {id:"lab-models", name:"Model menu lab", view:"models", status:"pattern demo — works on this page"},
  {id:"lab-wheel", name:"Character wheel lab", view:"wheel", status:"pattern demo — works on this page"},
  {id:"lab-lab", name:"Lab (poses / physics) lab", view:"lab", status:"pattern demo — pose + physics controls work; no model file loaded here"},
  {id:"lab-town", name:"Town (clock / needs) lab", view:"town", status:"pattern demo — works on this page"},
  {id:"lab-fight", name:"Fight lab", view:"fight", status:"pattern demo — works on this page"},
  {id:"lab-settings", name:"Settings lab", view:"settings", status:"pattern demo — saves to this browser only"},
  {id:"lab-templates", name:"Animation template lab", view:"lab", status:"pattern demo — see Template buttons in Lab; full templates in ../templates/"},
];
const labsEl=document.getElementById("labsRegister");
labs.forEach(l=>{ const li=document.createElement("li"); const b=document.createElement("button");
  b.textContent=l.name+" — "+l.status; b.addEventListener("click",()=>showView(l.view)); li.appendChild(b); labsEl.appendChild(li); });
// Adults-only confirm (pattern page gate; the real game keeps its own gate).
let adult=false;
document.getElementById("ageBtn").addEventListener("click",()=>{
  adult=confirm("This is a private adults-only project. Confirm you are 18 or older to continue?");
  document.getElementById("ageState").textContent = adult ? "Confirmed 18+" : "Not confirmed";
});
// Roster: Kiriko, Adri, Qhala first, then roster. Missing = greyed out, cannot be picked.
const roster=[
  {name:"Kiriko", loaded:true, note:"First in roster order."},
  {name:"Adri", loaded:true, note:"Top favourite in the taste board."},
  {name:"Qhala", loaded:true, note:"Third in roster order."},
  {name:"Kasumi", loaded:true, note:"Roster."},
  {name:"Helen Parr", loaded:true, note:"Roster."},
  {name:"Hilde", loaded:true, note:"Roster."},
  {name:"Neroticus base", loaded:true, note:"Roster base model."},
  {name:"Example — not loaded here", loaded:false, note:"Shows greyed out. Picking is blocked, page does not crash."},
];
let focus=0;
const wheel=document.getElementById("wheel"), focusName=document.getElementById("focusName"), focusNote=document.getElementById("focusNote");
function setCharacter(name){
  document.getElementById("hud-left").textContent="Character: "+name;
  document.getElementById("modelMsg").textContent="Picked: "+name+" — lab stage would now load that character in the real game.";
  document.getElementById("labMsg").textContent="Picked: "+name+" — lab stage would now load that character in the real game.";
}
function renderWheel(){
  wheel.innerHTML="";
  roster.forEach((r,i)=>{
    const d=document.createElement("div"); d.className="wheel-item"+(i===focus?" focus":"")+(r.loaded?"":" missing");
    d.textContent=r.name;
    const ang=(i-focus)*45, rad=ang*Math.PI/180;
    d.style.transform=`translate(${Math.sin(rad)*105}px, ${-Math.cos(rad)*105}px) translate(-50%,-50%)`;
    d.addEventListener("click",()=>{ focus=i; renderWheel(); renderList(); });
    wheel.appendChild(d);
  });
  focusName.textContent=roster[focus].name; focusNote.textContent=roster[focus].note+(roster[focus].loaded?"":" Model not loaded here.");
  document.getElementById("hud-left").textContent="Character: "+roster[focus].name;
}
function renderList(){
  const ul=document.getElementById("rosterList"); ul.innerHTML="";
  roster.forEach((r,i)=>{ const li=document.createElement("li"); const b=document.createElement("button");
    b.textContent=r.name+(r.loaded?"":" — not loaded"); b.disabled=!r.loaded;
    b.addEventListener("click",()=>{ focus=i; renderWheel(); }); li.appendChild(b); ul.appendChild(li); });
}
function renderModels(filter){
  const grid=document.getElementById("modelGrid"); grid.innerHTML="";
  const q=(filter||"").toLowerCase();
  roster.filter(r=>r.name.toLowerCase().includes(q)).forEach(r=>{
    const b=document.createElement("button"); b.className="card"; b.disabled=!r.loaded;
    b.innerHTML="<strong>"+r.name+"</strong><span>"+(r.loaded?r.note:"Not loaded here — cannot be picked.")+"</span>";
    b.addEventListener("click",()=>{ setCharacter(r.name); showView("lab"); });
    grid.appendChild(b);
  });
  if(!grid.children.length) grid.innerHTML="<p class='note'>No roster name matches that search.</p>";
}
document.getElementById("modelSearch").addEventListener("input",e=>renderModels(e.target.value));
function spin(dir){ focus=(focus+dir+roster.length)%roster.length; renderWheel(); renderList(); }
function pickFocused(){
  if(!roster[focus].loaded){ document.getElementById("focusNote").textContent="That model is not loaded here, so it cannot be picked."; return; }
  setCharacter(roster[focus].name); showView("lab");
}
document.getElementById("pickBtn").addEventListener("click",pickFocused);
let startX=null;
wheel.addEventListener("pointerdown",e=>{ startX=e.clientX; });
wheel.addEventListener("pointerup",e=>{ if(startX===null) return; const dx=e.clientX-startX; if(Math.abs(dx)>24) spin(dx>0?1:-1); startX=null; });
renderWheel(); renderList(); renderModels("");
// Lab: pose + physics pattern controls, touch orbit demo, template viewer.
let physicsOn=true, pose="Idle";
document.querySelectorAll("[data-pose]").forEach(b=>b.addEventListener("click",()=>{ pose=b.dataset.pose; document.getElementById("hud-center").textContent="Pose: "+pose; document.getElementById("labMsg").textContent="Pose: "+pose+" (pattern demo — real clip plays in the full game)."; }));
document.querySelectorAll("[data-template]").forEach(b=>b.addEventListener("click",()=>{
  const t=b.dataset.template;
  const out = t==="idle"
    ? "IDLE template (see ../templates/animation-idle.json)\nLoop: 2.0 s, loops cleanly, returns to same pose.\nKeys: 0.0 s rest, 0.5 s breath in (chest up a little), 1.0 s rest, 1.5 s breath out, 2.0 s = 0.0 s.\nChains: hips (root, stays still) -> spine -> chest -> head; arms hang, slight sway; legs still, knees soft."
    : "WALK template (see ../templates/animation-walk.json)\nLoop: 1.0 s = 2 steps, left then right, loops cleanly.\nKeys: 0.00 s left foot forward, 0.25 s passing (both feet under hips), 0.50 s right foot forward, 0.75 s passing, 1.00 s = 0.00 s.\nChains: hips bob down on passing, up on step; legs alternate; arms swing opposite to legs; spine stays tall, head looks forward.";
  document.getElementById("templateOut").textContent=out;
  document.getElementById("labMsg").textContent="Template shown below. Build on top of it in keys and parts — see ../templates/README.md.";
}));
document.getElementById("physBtn").addEventListener("click",e=>{ physicsOn=!physicsOn; e.target.textContent="Physics: "+(physicsOn?"On":"Off"); document.getElementById("hud-right").textContent="Physics: "+(physicsOn?"On":"Off"); });
document.getElementById("physReset").addEventListener("click",()=>{ document.getElementById("labMsg").textContent="Physics reset to the safe default for "+roster[focus].name+"."; });
document.getElementById("pauseBtn").addEventListener("click",()=>{ document.getElementById("labMsg").textContent="Paused. Press Pause again in the real game to resume."; });
const stage=document.getElementById("stage"); let dragging=false, lx=0, rot=0;
stage.addEventListener("pointerdown",e=>{ dragging=true; lx=e.clientX; });
stage.addEventListener("pointermove",e=>{ if(!dragging) return; rot+=(e.clientX-lx)*0.5; lx=e.clientX; });
stage.addEventListener("pointerup",()=>{ dragging=false; document.getElementById("labMsg").textContent="Rotated the stage view (pattern demo). Tap on a model in the real game to interact with it."; });
// Town: clock + needs pattern.
let hour=8; const clamp=(v)=>Math.max(0,Math.min(100,v));
document.getElementById("clockBtn").addEventListener("click",()=>{ hour=(hour+1)%24; document.getElementById("clock").textContent=String(hour).padStart(2,"0")+":00"; });
document.querySelectorAll("[data-need]").forEach(b=>b.addEventListener("click",()=>{
  const n=b.dataset.need, e=document.getElementById("needEnergy"), m=document.getElementById("needMood"), h=document.getElementById("needHunger");
  if(n==="eat"){ h.value=clamp(+h.value+25); e.value=clamp(+e.value-5); }
  if(n==="rest"){ e.value=clamp(+e.value+25); }
  if(n==="talk"){ m.value=clamp(+m.value+20); document.getElementById("dialogue").textContent="“Hey — good to see you.” (Fresh dialogue line, written for this pattern page.)"; }
}));
// Fight: attack / block / dodge pattern.
let hpYou=100, hpOpp=100, blocking=false;
function fightUpdate(msg){ document.getElementById("hpYou").value=hpYou; document.getElementById("hpOpp").value=hpOpp; document.getElementById("fightMsg").textContent=msg; if(hpOpp<=0) document.getElementById("fightMsg").textContent="You win this round. Press Rematch to play again."; if(hpYou<=0) document.getElementById("fightMsg").textContent="Opponent wins this round. Press Rematch to play again."; }
document.getElementById("atkBtn").addEventListener("click",()=>{ if(hpOpp<=0||hpYou<=0) return; hpOpp=clamp(hpOpp-12); const back=Math.random()<0.5?10:0; hpYou=clamp(hpYou-(blocking?0:back)); blocking=false; fightUpdate("You attack. Opponent health: "+hpOpp+"."); });
document.getElementById("blkBtn").addEventListener("click",()=>{ blocking=true; fightUpdate("You block — the next hit is stopped."); });
document.getElementById("dodBtn").addEventListener("click",()=>{ hpYou=clamp(hpYou+2); fightUpdate("You dodge and recover a little."); });
document.getElementById("resetFight").addEventListener("click",()=>{ hpYou=100; hpOpp=100; blocking=false; document.getElementById("round").textContent="1"; fightUpdate("Rematch — both fighters back to full health."); });
// Settings: saved on this device only.
const form=document.getElementById("settingsForm");
try{ const saved=JSON.parse(localStorage.getItem("physique-lab-pattern-settings")||"null"); if(saved){ Object.entries(saved).forEach(([k,v])=>{ const f=form.elements.namedItem(k); if(!f) return; if(f.type==="checkbox") f.checked=v; else f.value=v; }); } }catch(e){}
form.addEventListener("submit",e=>{ e.preventDefault(); const data={}; new FormData(form).forEach((v,k)=>{ data[k]=v; }); form.querySelectorAll('input[type="checkbox"]').forEach(c=>{ data[c.name]=c.checked; }); try{ localStorage.setItem("physique-lab-pattern-settings", JSON.stringify(data)); }catch(e){} document.getElementById("settingsMsg").textContent="Settings saved on this device."; });
document.getElementById("resetSettings").addEventListener("click",()=>{ form.reset(); try{ localStorage.removeItem("physique-lab-pattern-settings"); }catch(e){} document.getElementById("settingsMsg").textContent="Settings reset to defaults."; });
function ask(text, onYes){ document.getElementById("dialogText").textContent=text; document.getElementById("dialog").classList.remove("hidden"); document.getElementById("dialogYes").onclick=()=>{ document.getElementById("dialog").classList.add("hidden"); onYes&&onYes(); }; document.getElementById("dialogNo").onclick=()=>document.getElementById("dialog").classList.add("hidden"); }
window.physiqueLabAsk=ask;
