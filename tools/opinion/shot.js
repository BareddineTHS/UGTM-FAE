// usage: node tools/opinion/shot.js /tmp/card.html "/tmp/<file>.jpg"   (size is read from the page: 1080x1350 or 1200x630)
const {chromium}=require('playwright');const [,,inp,out]=process.argv;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:1350}});
await p.goto('file://'+inp,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
const s=await p.evaluate(()=>({w:document.body.offsetWidth,h:document.body.offsetHeight}));
const wide=s.w===1200;await p.setViewportSize({width:s.w,height:s.h});
const ctx=await b.newContext({viewport:{width:s.w,height:s.h},deviceScaleFactor:wide?1:2});const q=await ctx.newPage();
await q.goto('file://'+inp,{waitUntil:'networkidle'});await q.evaluate(()=>document.fonts.ready);await q.waitForTimeout(300);
const over=await q.evaluate(()=>{const i=document.querySelector('.in');return i.scrollHeight>i.clientHeight+2});
if(over)console.error('WARNING: text is too long, pick a shorter quote');
await q.screenshot({path:out,type:'jpeg',quality:wide?82:90});await b.close()})();
