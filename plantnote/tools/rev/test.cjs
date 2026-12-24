// node test.js <port> <search term>
const {chromium}=require('playwright');(async()=>{const port=process.argv[2],q=process.argv[3];
const b=await chromium.launch();const p=await b.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto(`http://localhost:${port}/`);await p.waitForTimeout(1500);
const before=await p.evaluate(()=>localStorage.getItem('plant-water-v1'));
await p.evaluate(()=>{const k='plant-water-v1';const v=localStorage.getItem(k);if(!v)localStorage.setItem(k,JSON.stringify({plants:[]}))});
await p.reload();await p.waitForTimeout(1500);
const persist=await p.evaluate(()=>localStorage.getItem('plant-water-v1')!==null);
await p.click('text=식물 찾기');await p.fill('#q',q);await p.waitForTimeout(2000);
const first=await p.evaluate(q=>document.body.innerText.split(q).length-1,q);
console.log(JSON.stringify({before:!!before,persist,first,errs}));await b.close()})();
