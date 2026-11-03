import { chromium } from 'playwright';
const out = process.argv[2];
const b = await chromium.launch({ executablePath: process.env.CHROME_PATH, args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport:{width:412,height:915} });
const errs=[]; p.on('pageerror',e=>errs.push(String(e))); p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
await p.goto('http://127.0.0.1:8123/');
// Same startup-screen entry as smoke.mjs: the new main menu (v46) covers
// the tab bar until its own "Go to the app" control is used. Clicking a
// tab through that overlay times out on the overlay, not on navigation.
await p.waitForSelector('#pl2-boot-app, #plGoApp', { timeout: 10000 }).catch(() => {});
const goApp = p.locator('#pl2-boot-app, #plGoApp').first();
if (await goApp.count()) { await goApp.click(); await p.waitForTimeout(500); }
const r = [];
r.push(['default tab models', await p.isVisible('#tab-models')]);
r.push(['demos/drills not in nav', !(await p.isVisible('.tab-btn[data-tab="tab-demos"]')) && !(await p.isVisible('.tab-btn[data-tab="tab-drills"]'))]);
await p.click('.tab-btn[data-tab="tab-archive"]'); await p.screenshot({path:out+'/nav-archive.png'});
await p.click('.archive-card[data-goto="tab-demos"]'); r.push(['archive->demos', await p.isVisible('#world')]);
await p.waitForTimeout(800); await p.screenshot({path:out+'/nav-demos.png'});
await p.click('#tab-demos [data-goto="tab-archive"]'); r.push(['demos back->archive', await p.isVisible('#tab-archive')]);
await p.click('.archive-card[data-goto="tab-drills"]'); r.push(['archive->drills', await p.isVisible('#drillList')]);
await p.click('#tab-drills [data-goto="tab-archive"]'); await p.click('#tab-archive [data-goto="tab-models"]');
r.push(['archive back->models', await p.isVisible('#viewer')]);
r.push(['title', await p.title()]);
await p.screenshot({path:out+'/nav-models.png'});
console.log(JSON.stringify(r), 'errors', errs.slice(0,3));
await b.close();
if (errs.length || r.some(x => x[1] === false)) process.exit(1);
