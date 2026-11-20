import { chromium } from 'playwright';
const out = process.argv[2];
const b = await chromium.launch({ executablePath: process.env.CHROME_PATH, args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport:{width:412,height:915} });
// Screenshots are diagnostic artifacts, not assertions: the Models tab
// runs a live WebGL viewer, and screenshotting it under SwiftShader can
// hang past Playwright's 30 s default (killed a run at nav-models.png
// after every nav check had passed). Same tolerant helper as smoke.mjs.
const shot = n => p.screenshot({ path: out + '/' + n + '.png', timeout: 120000 }).catch(e => console.log('WARN | screenshot ' + n + ' | ' + String(e).slice(0, 80)));
const errs=[]; p.on('pageerror',e=>errs.push(String(e))); p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
await p.goto('http://127.0.0.1:8123/');
const r = [];
r.push(['default tab models', await p.isVisible('#tab-models')]);
r.push(['demos/drills not in nav', !(await p.isVisible('.tab-btn[data-tab="tab-demos"]')) && !(await p.isVisible('.tab-btn[data-tab="tab-drills"]'))]);
// BOOT GATE (lab-mainmenu-v2.js): the v2 boot screen sits over the
// top-left viewport until dismissed, and its "Go to the app" button
// covers the archive cards — dismiss it like a real user before any
// clicks. (The two visibility checks above run first: they need no
// clicks, so the boot panel does not affect them, and 'default tab
// models' still reads the true default before dismissal switches tabs.)
if (await p.locator('#pl2-boot-app').count()) { await p.click('#pl2-boot-app'); await p.waitForTimeout(300); }
await p.click('.tab-btn[data-tab="tab-archive"]'); await shot('nav-archive');
await p.click('.archive-card[data-goto="tab-demos"]'); r.push(['archive->demos', await p.isVisible('#world')]);
await p.waitForTimeout(800); await shot('nav-demos');
await p.click('#tab-demos [data-goto="tab-archive"]'); r.push(['demos back->archive', await p.isVisible('#tab-archive')]);
await p.click('.archive-card[data-goto="tab-drills"]'); r.push(['archive->drills', await p.isVisible('#drillList')]);
await p.click('#tab-drills [data-goto="tab-archive"]'); await p.click('#tab-archive [data-goto="tab-models"]');
r.push(['archive back->models', await p.isVisible('#viewer')]);
r.push(['title', await p.title()]);
await shot('nav-models');
console.log(JSON.stringify(r), 'errors', errs.slice(0,3));
await b.close();
if (errs.length || r.some(x => x[1] === false)) process.exit(1);
